import os
import json
import hmac
import base64
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional, Callable
try:
    import jwt as _pyjwt
except ImportError:
    _pyjwt = None
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from .database import get_db, load_project_env
from .models import User, OTPToken
from .schemas import UserRegister, OTPRequest, ResetPasswordRequest
from .utils import (
    MAX_OTP_ATTEMPTS,
    OTP_EXPIRE_MINUTES,
    generate_otp,
    hash_otp,
    send_otp_email,
    verify_otp_hash,
)

load_project_env()

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")

JWT_SECRET_KEY = (os.getenv("JWT_SECRET_KEY") or "").strip()
if not JWT_SECRET_KEY:
    raise RuntimeError("Konfigurasi JWT_SECRET_KEY wajib diisi di dalam file backend/.env!")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login", auto_error=False)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode((segment + padding).encode("ascii"))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    if _pyjwt is not None:
        to_encode.update({"exp": expire})
        return _pyjwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

    to_encode.update({"exp": int(expire.timestamp())})
    header_b64 = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(to_encode, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(JWT_SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"


def decode_access_token(token: str) -> dict:
    if _pyjwt is not None:
        try:
            return _pyjwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        except _pyjwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesi login telah kedaluwarsa. Silakan masuk kembali.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token otentikasi tidak valid.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid token format")
        header_b64, payload_b64, sig_b64 = parts
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(JWT_SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
        actual_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            raise ValueError("Signature mismatch")
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token otentikasi tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    exp = payload.get("exp")
    if exp is not None and datetime.now(timezone.utc).timestamp() > float(exp):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi login telah kedaluwarsa. Silakan masuk kembali.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def get_current_user(token: Optional[str] = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi login belum memiliki token otorisasi. Silakan Logout lalu Login kembali.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(token)
    sub = payload.get("sub")
    if sub is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak memiliki klaim pengguna.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        user_id = int(sub)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Format identitas pengguna di dalam token tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Pengguna yang terikat pada token tidak ditemukan.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(required_role: str) -> Callable:
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Akses ditolak: Fitur ini hanya dapat diakses oleh peran '{required_role}'.",
            )
        return current_user
    return role_checker


def _normalize_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _issue_otp_token(db: Session, email: str, purpose: str, email_subject_label: str) -> None:
    clean_email = email.strip().lower()
    now_utc = datetime.now(timezone.utc)

    # Bersihkan OTP lama untuk email & tujuan yang sama serta OTP yang sudah lewat masa berlaku
    db.query(OTPToken).filter(
        (OTPToken.expires_at < now_utc)
        | ((OTPToken.email == clean_email) & (OTPToken.purpose == purpose))
    ).delete(synchronize_session=False)

    otp_code = generate_otp()
    token_row = OTPToken(
        email=clean_email,
        hashed_otp=hash_otp(clean_email, purpose, otp_code),
        purpose=purpose,
        attempts=0,
        expires_at=now_utc + timedelta(minutes=OTP_EXPIRE_MINUTES),
        created_at=now_utc,
    )
    db.add(token_row)

    try:
        send_otp_email(email.strip(), otp_code, email_subject_label)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gagal mengirim email OTP: {exc}",
        )

    db.commit()


def _verify_otp_or_400(db: Session, email: str, otp_input: str, purpose: str) -> OTPToken:
    clean_email = email.strip().lower()
    now_utc = datetime.now(timezone.utc)

    record = (
        db.query(OTPToken)
        .filter(OTPToken.email == clean_email, OTPToken.purpose == purpose)
        .order_by(OTPToken.id.desc())
        .first()
    )
    if not record:
        raise HTTPException(status_code=400, detail="Kode OTP salah atau kadaluarsa!")

    if now_utc > _normalize_utc(record.expires_at):
        db.delete(record)
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="Kode OTP sudah kadaluarsa! Silakan kirim ulang kode OTP baru.",
        )

    if (record.attempts or 0) >= MAX_OTP_ATTEMPTS:
        db.delete(record)
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="Batas percobaan OTP habis! Silakan kirim ulang kode OTP baru.",
        )

    if not verify_otp_hash(clean_email, purpose, otp_input or "", record.hashed_otp):
        record.attempts = (record.attempts or 0) + 1
        if record.attempts >= MAX_OTP_ATTEMPTS:
            db.delete(record)
            db.commit()
            raise HTTPException(
                status_code=400,
                detail=f"Kode OTP salah {MAX_OTP_ATTEMPTS} kali. Kode telah hangus, silakan kirim ulang OTP baru.",
            )
        remaining = MAX_OTP_ATTEMPTS - record.attempts
        db.commit()
        raise HTTPException(
            status_code=400,
            detail=f"Kode OTP salah! Sisa percobaan: {remaining} kali.",
        )

    return record


# 1. KIRIM OTP REGISTRASI
@router.post("/send-otp-register")
def send_otp_register(data: OTPRequest, db: Session = Depends(get_db)):
    clean_email = data.email.strip().lower()
    if db.query(User).filter(User.email.ilike(clean_email)).first():
        raise HTTPException(status_code=400, detail="Email sudah terdaftar!")

    _issue_otp_token(db, data.email, purpose="register", email_subject_label="Registrasi Akun")
    return {"message": "Kode OTP berhasil dikirim ke email!"}


# 2. VERIFIKASI & DAFTAR
@router.post("/register-with-otp")
def register_with_otp(data: UserRegister, otp: str, db: Session = Depends(get_db)):
    token_record = _verify_otp_or_400(db, data.email, otp, purpose="register")

    clean_username = data.username.strip()
    clean_email = data.email.strip().lower()
    if db.query(User).filter(User.username == clean_username).first():
        raise HTTPException(status_code=400, detail="Username sudah digunakan!")
    if db.query(User).filter(User.email.ilike(clean_email)).first():
        raise HTTPException(status_code=400, detail="Email sudah terdaftar!")

    hashed_password = pwd_context.hash(data.password)
    new_user = User(
        username=clean_username,
        email=data.email.strip(),
        password=hashed_password,
        role=data.role,
        school_name=data.school_name if data.role == "guru" else None,
        school_email=data.school_email if data.role == "guru" else None,
        bukti_path=data.bukti_path if data.role == "guru" else None
    )
    db.add(new_user)
    db.delete(token_record)
    db.commit()

    return {"message": "Registrasi berhasil!"}


# 3. LOGIN
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not pwd_context.verify(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Username atau password salah!")

    access_token = create_access_token(data={
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
    })

    return {
        "message": "Login berhasil!",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "school_name": user.school_name
        }
    }


# 4. KIRIM OTP LUPA PASSWORD
@router.post("/forgot-password/send-otp")
def send_otp_forgot(data: OTPRequest, db: Session = Depends(get_db)):
    clean_email = data.email.strip().lower()
    user = db.query(User).filter(User.email.ilike(clean_email)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Email tidak ditemukan!")

    _issue_otp_token(db, user.email, purpose="forgot", email_subject_label="Reset Password")
    return {"message": "Kode OTP reset password berhasil dikirim!"}


# 5. RESET PASSWORD
@router.post("/forgot-password/reset")
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_record = _verify_otp_or_400(db, data.email, data.otp, purpose="forgot")

    clean_email = data.email.strip().lower()
    user = db.query(User).filter(User.email.ilike(clean_email)).first()
    if not user:
        db.delete(token_record)
        db.commit()
        raise HTTPException(status_code=404, detail="Email tidak ditemukan!")

    user.password = pwd_context.hash(data.new_password)
    db.delete(token_record)
    db.commit()

    return {"message": "Password berhasil diperbarui!"}
