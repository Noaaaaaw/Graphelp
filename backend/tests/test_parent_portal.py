from datetime import date

import pytest
from fastapi import HTTPException

from app import main, schemas


def _seed_two_students(db, guru_user):
    cls = main.create_class(
        schemas.ClassCreate(name="TK A", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    s1 = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Fajar",
            absence_number=1,
            birth_date=date(2022, 2, 15),
            gender="L",
        ),
        current_user=guru_user,
        db=db,
    )
    s2 = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Salsa",
            absence_number=2,
            birth_date=date(2022, 6, 20),
            gender="P",
        ),
        current_user=guru_user,
        db=db,
    )
    return s1, s2


def test_parent_claim_valid_code_and_reject_duplicate_claim(db, guru_user, parent_user):
    s1, _ = _seed_two_students(db, guru_user)

    claimed = main.claim_student_by_code(
        schemas.ClaimChildRequest(
            invitation_code=s1["invitation_code"],
            relationship_label="Ibu",
        ),
        current_user=parent_user,
        db=db,
    )
    assert claimed["student"]["id"] == s1["id"]
    assert claimed["relationship_label"] == "Ibu"

    with pytest.raises(HTTPException) as exc_dup:
        main.claim_student_by_code(
            schemas.ClaimChildRequest(invitation_code=s1["invitation_code"]),
            current_user=parent_user,
            db=db,
        )
    assert exc_dup.value.status_code == 400


def test_parent_claim_invalid_code_returns_404(db, parent_user):
    with pytest.raises(HTTPException) as exc_not_found:
        main.claim_student_by_code(
            schemas.ClaimChildRequest(invitation_code="GRH-XXXXXX"),
            current_user=parent_user,
            db=db,
        )
    assert exc_not_found.value.status_code == 404


def test_parent_can_only_view_linked_child_progress(db, guru_user, parent_user):
    s1, s2 = _seed_two_students(db, guru_user)
    main.claim_student_by_code(
        schemas.ClaimChildRequest(invitation_code=s1["invitation_code"]),
        current_user=parent_user,
        db=db,
    )

    progress_ok = main.get_parent_child_progress(
        student_id=s1["id"],
        current_user=parent_user,
        db=db,
    )
    assert progress_ok["student"]["name"] == "Fajar"

    # Mengakses ID anak lain (s2) yang belum diklaim harus ditolak 403
    with pytest.raises(HTTPException) as exc_forbidden:
        main.get_parent_child_progress(
            student_id=s2["id"],
            current_user=parent_user,
            db=db,
        )
    assert exc_forbidden.value.status_code == 403


def test_parent_unlink_child_removes_access(db, guru_user, parent_user):
    s1, _ = _seed_two_students(db, guru_user)
    main.claim_student_by_code(
        schemas.ClaimChildRequest(invitation_code=s1["invitation_code"]),
        current_user=parent_user,
        db=db,
    )
    assert len(main.list_parent_children(current_user=parent_user, db=db)) == 1

    main.unlink_parent_child(student_id=s1["id"], current_user=parent_user, db=db)
    assert len(main.list_parent_children(current_user=parent_user, db=db)) == 0
