from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import joinedload, selectinload

from .. import models, schemas
from ..dependencies import CurrentUserDep, DBDep
from ..services.assessment_service import build_student_progress_payload, format_student_dict

router = APIRouter(prefix="/parent", tags=["parent"])


def format_parent_child_link(link: models.ParentStudent) -> dict:
    st = link.student
    cls = st.school_class if st else None
    teacher = cls.user if cls else None
    return {
        "link_id": link.id,
        "relationship_label": link.relationship_label or "Orang Tua",
        "linked_at": link.created_at.isoformat() if link.created_at else "",
        "class_id": cls.id if cls else 0,
        "class_name": cls.name if cls else "",
        "academic_year": cls.academic_year if cls else "",
        "school_name": (teacher.school_name if teacher and teacher.school_name else ""),
        "teacher_name": (teacher.username if teacher else ""),
        "student": format_student_dict(st),
    }


@router.post("/children/claim", response_model=schemas.ParentChildItemResponse)
def claim_student_by_code(
    data: schemas.ClaimChildRequest,
    current_user: CurrentUserDep,
    db: DBDep,
):
    code = data.invitation_code.strip().upper()
    student = db.query(models.Student).filter(models.Student.invitation_code == code).first()
    if not student:
        raise HTTPException(
            status_code=404,
            detail="Kode anak tidak ditemukan. Pastikan kode unik yang dimasukkan sesuai dengan kode dari guru.",
        )

    existing_link = (
        db.query(models.ParentStudent)
        .filter(
            models.ParentStudent.parent_id == current_user.id,
            models.ParentStudent.student_id == student.id,
        )
        .first()
    )
    if existing_link:
        raise HTTPException(
            status_code=400,
            detail=f"Data siswa '{student.name}' sudah terhubung dengan akun Anda.",
        )

    new_link = models.ParentStudent(
        parent_id=current_user.id,
        student_id=student.id,
        relationship_label=data.relationship_label or "Orang Tua",
        created_at=datetime.now(timezone.utc),
    )
    db.add(new_link)
    db.commit()
    db.refresh(new_link)

    return format_parent_child_link(new_link)


@router.get("/children", response_model=List[schemas.ParentChildItemResponse])
def list_parent_children(
    current_user: CurrentUserDep,
    db: DBDep,
):
    links = (
        db.query(models.ParentStudent)
        .options(
            joinedload(models.ParentStudent.student)
            .joinedload(models.Student.school_class)
            .joinedload(models.SchoolClass.user),
            selectinload(models.ParentStudent.student).selectinload(models.Student.assessments),
            selectinload(models.ParentStudent.student).selectinload(models.Student.parent_links),
        )
        .filter(models.ParentStudent.parent_id == current_user.id)
        .order_by(models.ParentStudent.created_at.desc(), models.ParentStudent.id.desc())
        .all()
    )
    return [format_parent_child_link(lnk) for lnk in links if lnk.student is not None]


@router.get("/children/{student_id}/progress", response_model=schemas.StudentProgressResponse)
def get_parent_child_progress(
    student_id: int,
    current_user: CurrentUserDep,
    db: DBDep,
):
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
        raise HTTPException(status_code=404, detail="Data siswa tidak ditemukan.")

    link = (
        db.query(models.ParentStudent)
        .filter(
            models.ParentStudent.parent_id == current_user.id,
            models.ParentStudent.student_id == student.id,
        )
        .first()
    )
    if not link:
        raise HTTPException(
            status_code=403,
            detail="Akses ditolak: Siswa ini belum terhubung ke akun Anda. Silakan masukkan Kode Anak terlebih dahulu.",
        )

    return build_student_progress_payload(student)


@router.delete("/children/{student_id}", response_model=schemas.MessageResponse)
def unlink_parent_child(
    student_id: int,
    current_user: CurrentUserDep,
    db: DBDep,
):
    link = (
        db.query(models.ParentStudent)
        .filter(
            models.ParentStudent.parent_id == current_user.id,
            models.ParentStudent.student_id == student_id,
        )
        .first()
    )
    if not link:
        raise HTTPException(status_code=404, detail="Tautan data anak tidak ditemukan pada akun Anda.")

    db.delete(link)
    db.commit()
    return {"message": "Data anak berhasil dilepas dari daftar pantauan akun Anda."}
