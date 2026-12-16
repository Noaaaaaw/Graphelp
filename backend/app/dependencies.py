from typing import Annotated
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session, joinedload, selectinload

from . import auth, models
from .database import get_db

DBDep = Annotated[Session, Depends(get_db)]
CurrentUserDep = Annotated[models.User, Depends(auth.get_current_user)]
GuruDep = Annotated[models.User, Depends(auth.require_role("guru"))]


def get_owned_class(
    class_id: int,
    current_user: GuruDep,
    db: DBDep,
) -> models.SchoolClass:
    cls = (
        db.query(models.SchoolClass)
        .options(
            selectinload(models.SchoolClass.students).selectinload(models.Student.assessments),
            selectinload(models.SchoolClass.students).selectinload(models.Student.parent_links),
        )
        .filter(models.SchoolClass.id == class_id)
        .first()
    )
    if not cls:
        raise HTTPException(status_code=404, detail="Kelas tidak ditemukan.")
    if cls.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Akses ditolak: Kelas ini bukan milik Anda.")
    return cls


def get_owned_student(
    student_id: int,
    current_user: GuruDep,
    db: DBDep,
) -> models.Student:
    student = (
        db.query(models.Student)
        .options(
            joinedload(models.Student.school_class).joinedload(models.SchoolClass.user),
            selectinload(models.Student.assessments),
            selectinload(models.Student.parent_links),
        )
        .filter(models.Student.id == student_id)
        .first()
    )
    if not student:
        raise HTTPException(status_code=404, detail="Siswa tidak ditemukan.")
    if not student.school_class or student.school_class.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Akses ditolak: Siswa ini tidak berada di kelas milik Anda.")
    return student


OwnedClassDep = Annotated[models.SchoolClass, Depends(get_owned_class)]
OwnedStudentDep = Annotated[models.Student, Depends(get_owned_student)]
