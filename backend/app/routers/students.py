from datetime import datetime, timezone
from fastapi import APIRouter

from .. import models, schemas
from ..dependencies import DBDep, GuruDep, OwnedClassDep, OwnedStudentDep
from ..services.assessment_service import (
    build_student_progress_payload,
    count_due_students,
    delete_handwriting_file,
    format_student_dict,
    generate_unique_invitation_code,
)

router = APIRouter(tags=["students"])


@router.get("/classes/{class_id}/students", response_model=schemas.ClassStudentsResponse)
def list_class_students(
    cls: OwnedClassDep,
    current_user: GuruDep,
    db: DBDep,
):
    dirty = False
    for st in cls.students or []:
        if not st.invitation_code:
            st.invitation_code = generate_unique_invitation_code(db)
            dirty = True
    if dirty:
        db.commit()

    sorted_students = sorted(
        cls.students or [],
        key=lambda s: (s.absence_number if s.absence_number is not None else 999999, (s.name or "").lower()),
    )
    student_items = [format_student_dict(st) for st in sorted_students]

    return {
        "id": cls.id,
        "name": cls.name,
        "academic_year": cls.academic_year,
        "school_name": current_user.school_name or "",
        "student_count": len(student_items),
        "due_assessment_count": count_due_students(cls.students or []),
        "students": student_items,
    }


@router.post("/classes/{class_id}/students", response_model=schemas.StudentItemResponse)
def create_student(
    cls: OwnedClassDep,
    data: schemas.StudentCreate,
    db: DBDep,
):
    inv_code = generate_unique_invitation_code(db)
    new_student = models.Student(
        class_id=cls.id,
        absence_number=data.absence_number,
        name=data.name,
        birth_date=data.birth_date,
        gender=data.gender,
        invitation_code=inv_code,
        assessment_interval_days=30,
        created_at=datetime.now(timezone.utc),
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return format_student_dict(new_student)


@router.put("/students/{student_id}", response_model=schemas.StudentItemResponse)
def update_student(
    student: OwnedStudentDep,
    data: schemas.StudentUpdate,
    db: DBDep,
):
    student.name = data.name
    student.absence_number = data.absence_number
    student.birth_date = data.birth_date
    student.gender = data.gender
    if not student.invitation_code:
        student.invitation_code = generate_unique_invitation_code(db)
    db.commit()
    db.refresh(student)

    return format_student_dict(student)


@router.delete("/students/{student_id}", response_model=schemas.MessageResponse)
def delete_student(
    student: OwnedStudentDep,
    db: DBDep,
):
    file_paths = [a.image_path for a in (student.assessments or []) if a.image_path]
    db.delete(student)
    db.commit()
    for path in file_paths:
        delete_handwriting_file(path)
    return {"message": "Data siswa beserta riwayat asesmennya berhasil dihapus."}


@router.put("/students/{student_id}/schedule", response_model=schemas.StudentItemResponse)
def update_student_schedule(
    student: OwnedStudentDep,
    data: schemas.StudentScheduleUpdate,
    db: DBDep,
):
    student.next_assessment_date = data.next_assessment_date
    if data.assessment_interval_days:
        student.assessment_interval_days = data.assessment_interval_days
    db.commit()
    db.refresh(student)
    return format_student_dict(student)


@router.get("/students/{student_id}/progress", response_model=schemas.StudentProgressResponse)
def get_student_progress(
    student: OwnedStudentDep,
    db: DBDep,
):
    if not student.invitation_code:
        student.invitation_code = generate_unique_invitation_code(db)
        db.commit()
        db.refresh(student)
    return build_student_progress_payload(student)
