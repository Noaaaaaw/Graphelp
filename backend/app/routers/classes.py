from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter
from sqlalchemy.orm import selectinload

from .. import models, schemas
from ..dependencies import DBDep, GuruDep, OwnedClassDep
from ..services.assessment_service import (
    count_due_students,
    delete_handwriting_file,
    format_student_dict,
)

router = APIRouter(tags=["classes"])


@router.get("/classes", response_model=List[schemas.ClassResponse])
def list_classes(
    current_user: GuruDep,
    db: DBDep,
):
    classes = (
        db.query(models.SchoolClass)
        .options(selectinload(models.SchoolClass.students))
        .filter(models.SchoolClass.user_id == current_user.id)
        .order_by(models.SchoolClass.created_at.desc(), models.SchoolClass.id.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "user_id": c.user_id,
            "name": c.name,
            "academic_year": c.academic_year,
            "school_name": current_user.school_name or "",
            "student_count": len(c.students or []),
            "due_assessment_count": count_due_students(c.students or []),
            "created_at": c.created_at.isoformat() if c.created_at else "",
        }
        for c in classes
    ]


@router.post("/classes", response_model=schemas.ClassResponse)
def create_class(
    data: schemas.ClassCreate,
    current_user: GuruDep,
    db: DBDep,
):
    new_cls = models.SchoolClass(
        user_id=current_user.id,
        name=data.name,
        academic_year=data.academic_year,
        created_at=datetime.now(timezone.utc),
    )
    db.add(new_cls)
    db.commit()
    db.refresh(new_cls)

    return {
        "id": new_cls.id,
        "user_id": new_cls.user_id,
        "name": new_cls.name,
        "academic_year": new_cls.academic_year,
        "school_name": current_user.school_name or "",
        "student_count": 0,
        "due_assessment_count": 0,
        "created_at": new_cls.created_at.isoformat() if new_cls.created_at else "",
    }


@router.put("/classes/{class_id}", response_model=schemas.ClassResponse)
def update_class(
    cls: OwnedClassDep,
    data: schemas.ClassUpdate,
    current_user: GuruDep,
    db: DBDep,
):
    cls.name = data.name
    cls.academic_year = data.academic_year
    db.commit()
    db.refresh(cls)

    return {
        "id": cls.id,
        "user_id": cls.user_id,
        "name": cls.name,
        "academic_year": cls.academic_year,
        "school_name": current_user.school_name or "",
        "student_count": len(cls.students or []),
        "due_assessment_count": count_due_students(cls.students or []),
        "created_at": cls.created_at.isoformat() if cls.created_at else "",
    }


@router.delete("/classes/{class_id}", response_model=schemas.MessageResponse)
def delete_class(
    cls: OwnedClassDep,
    db: DBDep,
):
    file_paths = [
        a.image_path
        for st in (cls.students or [])
        for a in (st.assessments or [])
        if a.image_path
    ]
    db.delete(cls)
    db.commit()
    for path in file_paths:
        delete_handwriting_file(path)
    return {"message": "Kelas beserta seluruh data siswa dan asesmennya berhasil dihapus."}


@router.get("/reminders")
def get_teacher_reminders(
    current_user: GuruDep,
    db: DBDep,
):
    classes = (
        db.query(models.SchoolClass)
        .options(
            selectinload(models.SchoolClass.students).selectinload(models.Student.assessments),
            selectinload(models.SchoolClass.students).selectinload(models.Student.parent_links),
        )
        .filter(models.SchoolClass.user_id == current_user.id)
        .order_by(models.SchoolClass.created_at.desc(), models.SchoolClass.id.desc())
        .all()
    )
    due_items = []
    jatuh_tempo_count = 0
    segera_count = 0

    for cls in classes:
        for st in cls.students or []:
            st_dict = format_student_dict(st)
            rem = st_dict["reminder"]
            if rem["status"] in ("jatuh_tempo", "segera"):
                if rem["status"] == "jatuh_tempo":
                    jatuh_tempo_count += 1
                else:
                    segera_count += 1
                due_items.append({
                    "class_id": cls.id,
                    "class_name": cls.name,
                    "academic_year": cls.academic_year,
                    "student": st_dict,
                })

    due_items.sort(
        key=lambda x: (
            x["student"]["reminder"]["days_remaining"]
            if x["student"]["reminder"]["days_remaining"] is not None
            else 999999
        )
    )

    return {
        "jatuh_tempo_count": jatuh_tempo_count,
        "segera_count": segera_count,
        "total_perlu_perhatian": jatuh_tempo_count + segera_count,
        "items": due_items,
    }
