from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app import auth, models, schemas, utils


def test_otp_is_stored_and_registration_succeeds(db, captured_otp):
    auth.send_otp_register(schemas.OTPRequest(email="calon_guru@sekolah.id"), db)
    stored = utils.otp_storage.get("calon_guru@sekolah.id")

    assert stored is not None
    assert len(captured_otp["code"]) == 6
    assert stored["type"] == "register"
    assert stored["attempts"] == 0
    assert stored["expires_at"] > datetime.now(timezone.utc)

    res = auth.register_with_otp(
        schemas.UserRegister(
            username="calon_guru",
            email="calon_guru@sekolah.id",
            password="password_kuat_123",
            role="guru",
            school_name="TK Melati",
        ),
        otp=captured_otp["code"],
        db=db,
    )
    assert res["message"] == "Registrasi berhasil!"
    assert "calon_guru@sekolah.id" not in utils.otp_storage
    created = db.query(models.User).filter(models.User.username == "calon_guru").first()
    assert created is not None and created.password != "password_kuat_123"


def test_expired_otp_is_rejected_and_cleaned(db, guru_user, captured_otp):
    auth.send_otp_forgot(schemas.OTPRequest(email=guru_user.email), db)
    utils.otp_storage[guru_user.email]["expires_at"] = datetime.now(timezone.utc) - timedelta(seconds=10)

    with pytest.raises(HTTPException) as exc_info:
        auth.reset_password(
            schemas.ResetPasswordRequest(
                email=guru_user.email,
                otp=captured_otp["code"],
                new_password="baru12345",
            ),
            db=db,
        )

    assert exc_info.value.status_code == 400
    assert "kadaluarsa" in exc_info.value.detail.lower()
    assert guru_user.email not in utils.otp_storage


def test_otp_brute_force_5_attempts_burns_token(db, guru_user, captured_otp):
    auth.send_otp_forgot(schemas.OTPRequest(email=guru_user.email), db)

    for _ in range(5):
        with pytest.raises(HTTPException) as exc_info:
            auth.reset_password(
                schemas.ResetPasswordRequest(
                    email=guru_user.email,
                    otp="000000",
                    new_password="baru12345",
                ),
                db=db,
            )
        assert exc_info.value.status_code == 400

    assert guru_user.email not in utils.otp_storage

    # Meskipun percobaan ke-6 memakai kode yang tadinya benar, OTP sudah hangus
    with pytest.raises(HTTPException) as exc_after:
        auth.reset_password(
            schemas.ResetPasswordRequest(
                email=guru_user.email,
                otp=captured_otp["code"],
                new_password="baru12345",
            ),
            db=db,
        )
    assert exc_after.value.status_code == 400


def test_duplicate_username_rejected_with_400(db, guru_user, captured_otp):
    auth.send_otp_register(schemas.OTPRequest(email="unik_baru@sekolah.id"), db)

    with pytest.raises(HTTPException) as exc_info:
        auth.register_with_otp(
            schemas.UserRegister(
                username=guru_user.username,
                email="unik_baru@sekolah.id",
                password="password123",
            ),
            otp=captured_otp["code"],
            db=db,
        )

    assert exc_info.value.status_code == 400
    assert "username" in exc_info.value.detail.lower()


def test_login_issues_valid_jwt_and_rejects_wrong_password(db, guru_user):
    form_ok = SimpleNamespace(username=guru_user.username, password="rahasia123")
    login_res = auth.login(form_data=form_ok, db=db)

    assert "access_token" in login_res
    current = auth.get_current_user(token=login_res["access_token"], db=db)
    assert current.id == guru_user.id and current.role == "guru"

    form_bad = SimpleNamespace(username=guru_user.username, password="salah_password")
    with pytest.raises(HTTPException) as exc_info:
        auth.login(form_data=form_bad, db=db)
    assert exc_info.value.status_code == 401
