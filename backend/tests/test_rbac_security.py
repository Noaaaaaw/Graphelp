from datetime import date

import pytest
from fastapi import HTTPException

from app import auth, main, schemas


def test_rbac_blocks_non_guru_role(parent_user):
    guru_guard = auth.require_role("guru")
    with pytest.raises(HTTPException) as exc_info:
        guru_guard(current_user=parent_user)

    assert exc_info.value.status_code == 403


def test_anti_idor_prevents_other_teacher_accessing_class_and_student(
    db, guru_user, other_guru_user
):
    created_cls = main.create_class(
        schemas.ClassCreate(name="TK A Melati", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    created_st = main.create_student(
        class_id=created_cls["id"],
        data=schemas.StudentCreate(
            name="Budi",
            absence_number=1,
            birth_date=date(2022, 5, 10),
            gender="L",
        ),
        current_user=guru_user,
        db=db,
    )

    with pytest.raises(HTTPException) as exc_cls:
        main.update_class(
            class_id=created_cls["id"],
            data=schemas.ClassUpdate(name="Bajak Kelas", academic_year="2026/2027"),
            current_user=other_guru_user,
            db=db,
        )
    assert exc_cls.value.status_code in (403, 404)

    with pytest.raises(HTTPException) as exc_st:
        main.delete_student(
            student_id=created_st["id"],
            current_user=other_guru_user,
            db=db,
        )
    assert exc_st.value.status_code in (403, 404)


def test_unauthenticated_request_rejected_401(db):
    with pytest.raises(HTTPException) as exc_info:
        auth.get_current_user(token=None, db=db)
    assert exc_info.value.status_code == 401


def test_cors_whitelist_excludes_wildcard():
    assert "*" not in main.ALLOWED_CORS_ORIGINS
    assert main.parse_cors_origins("*, https://graphelp.id/") == ["https://graphelp.id"]
