import os
import sys
import tempfile
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Pastikan suite pytest tetap bisa jalan di mesin/CI baru yang belum punya .env
os.environ.setdefault("JWT_SECRET_KEY", "pytest_isolated_test_secret_key_2026")

from app.database import Base
from app import auth, main, models


class DummyUpload:
    """Pengganti ringan UploadFile untuk pengujian unit tanpa membuka thread/socket."""

    def __init__(self, filename: str, content_type: str, data: bytes):
        self.filename = filename
        self.content_type = content_type
        self._data = data

    async def read(self) -> bytes:
        return self._data


def run_async(coro):
    """Menjalankan coroutine endpoint async secara sinkron untuk unit test cepat."""
    try:
        coro.send(None)
    except StopIteration as stop:
        return stop.value
    finally:
        coro.close()


@pytest.fixture()
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def temp_handwriting_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        with patch.object(main, "HANDWRITING_DIR", tmpdir):
            yield tmpdir


@pytest.fixture()
def captured_otp():
    box = {"email": None, "code": None, "purpose": None}

    def _fake_send(to_email: str, otp_code: str, purpose: str = "Registrasi"):
        box["email"] = to_email
        box["code"] = otp_code
        box["purpose"] = purpose

    with patch.object(auth, "send_otp_email", side_effect=_fake_send):
        yield box


@pytest.fixture()
def guru_user(db):
    user = models.User(
        username="guru_utama",
        email="guru_utama@sekolah.id",
        password=auth.pwd_context.hash("rahasia123"),
        role="guru",
        school_name="TK Bintang Kecil",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def other_guru_user(db):
    user = models.User(
        username="guru_lain",
        email="guru_lain@sekolah.id",
        password=auth.pwd_context.hash("rahasia123"),
        role="guru",
        school_name="TK Pelangi",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def parent_user(db):
    user = models.User(
        username="ortu_siswa",
        email="ortu@rumah.id",
        password=auth.pwd_context.hash("rahasia123"),
        role="public",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
