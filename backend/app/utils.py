import hashlib
import hmac
import os
import secrets
import smtplib
from email.message import EmailMessage
from .database import load_project_env

load_project_env()

OTP_EXPIRE_MINUTES = 5
MAX_OTP_ATTEMPTS = 5


def generate_otp() -> str:
    return f"{secrets.randbelow(900000) + 100000:06d}"


def hash_otp(email: str, purpose: str, otp_code: str) -> str:
    normalized = f"{email.strip().lower()}:{purpose.strip().lower()}:{otp_code.strip()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def verify_otp_hash(email: str, purpose: str, otp_code: str, expected_hash: str) -> bool:
    candidate_hash = hash_otp(email, purpose, otp_code)
    return hmac.compare_digest(candidate_hash, expected_hash or "")


def send_otp_email(to_email: str, otp_code: str, purpose: str = "Registrasi"):
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")

    if not sender_email or not sender_password:
        raise Exception("Konfigurasi SMTP_EMAIL atau SMTP_PASSWORD di .env belum terisi!")

    msg = EmailMessage()
    msg["Subject"] = f"Kode OTP {purpose} - Graphelp"
    msg["From"] = sender_email
    msg["To"] = to_email
    msg.set_content(
        f"Halo,\n\n"
        f"Kode OTP Anda untuk {purpose} adalah: {otp_code}\n"
        f"Kode ini berlaku selama {OTP_EXPIRE_MINUTES} menit.\n\n"
        f"Jangan berikan kode ini kepada siapa pun."
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)