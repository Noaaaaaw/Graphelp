import os
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

OTP_EXPIRY_SECONDS = 600  # 10 menit
OTP_MAX_ATTEMPTS = 5

otp_storage = {}


def generate_otp() -> str:
    return str(secrets.randbelow(900000) + 100000)


def store_otp(email: str, otp_code: str, purpose: str, ttl_seconds: int = OTP_EXPIRY_SECONDS) -> None:
    otp_storage[email] = {
        "code": otp_code,
        "type": purpose,
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds),
        "attempts": 0,
    }


def verify_and_consume_otp(
    email: str,
    otp_code: str,
    purpose: str,
    max_attempts: int = OTP_MAX_ATTEMPTS,
) -> bool:
    stored = otp_storage.get(email)
    if not stored or stored.get("type") != purpose:
        return False

    expires_at = stored.get("expires_at")
    if expires_at and datetime.now(timezone.utc) > expires_at:
        otp_storage.pop(email, None)
        return False

    if stored.get("attempts", 0) >= max_attempts:
        otp_storage.pop(email, None)
        return False

    if not secrets.compare_digest(str(stored.get("code", "")), str(otp_code)):
        stored["attempts"] = stored.get("attempts", 0) + 1
        if stored["attempts"] >= max_attempts:
            otp_storage.pop(email, None)
        return False

    otp_storage.pop(email, None)
    return True


def send_otp_email(to_email: str, otp_code: str, purpose: str = "Registrasi"):
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_PASSWORD")

    if not sender_email or not sender_password:
        raise Exception("Konfigurasi SMTP_EMAIL atau SMTP_PASSWORD di .env belum terisi!")

    msg = EmailMessage()
    msg["Subject"] = f"Kode OTP {purpose} - Graphhelp"
    msg["From"] = sender_email
    msg["To"] = to_email
    msg.set_content(
        f"Halo,\n\nKode OTP Anda untuk {purpose} adalah: {otp_code}\n"
        f"Kode ini berlaku selama 10 menit. Jangan berikan kode ini kepada siapapun."
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)
