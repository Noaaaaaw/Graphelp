import os
import json
import uuid
from datetime import datetime, timezone
from typing import Annotated, List, Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import joinedload

from .. import models
from ..dependencies import DBDep, GuruDep
from ..predict_motorik import predict_motorik_siswa
from ..services import assessment_service

router = APIRouter(tags=["legacy"])


@router.post("/analyze-handwriting")
def analyze_handwriting(
    school_name: Annotated[str, Form()],
    grade_class: Annotated[str, Form()],
    absence_numbers: Annotated[List[str], Form()],
    student_names: Annotated[List[str], Form()],
    ages: Annotated[List[str], Form()],
    genders: Annotated[List[str], Form()],
    handwriting_images: Annotated[List[UploadFile], File()],
    db: DBDep,
    task_type: Annotated[Optional[str], Form()] = None,
    user_id: Annotated[Optional[int], Form()] = None,
):
    if len(handwriting_images) != 1:
        raise HTTPException(
            status_code=400,
            detail="Hanya diperbolehkan mengunggah tepat 1 foto lembar kerja per permintaan analisis.",
        )

    session_record = None
    if user_id:
        session_record = models.AnalysisSession(
            user_id=user_id,
            school_name=school_name,
            grade_class=grade_class,
            total_students=len(handwriting_images),
            created_at=datetime.now(timezone.utc),
        )
        db.add(session_record)
        db.commit()
        db.refresh(session_record)

    details = []
    for i, image in enumerate(handwriting_images):
        st_name_ctx = student_names[i] if i < len(student_names) else f"Siswa {i + 1}"
        content = image.file.read()
        ext = assessment_service.validate_uploaded_image(image, content, f"siswa '{st_name_ctx}'")
        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(assessment_service.HANDWRITING_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(content)

        try:
            usia_val = float(ages[i]) if i < len(ages) and float(ages[i]) > 0 else 45.0
        except (ValueError, IndexError):
            usia_val = 45.0

        clean_task_type = (
            task_type.strip()
            if isinstance(task_type, str) and task_type.strip()
            else None
        )
        try:
            result = predict_motorik_siswa(
                content,
                usia_bulan=usia_val,
                tipe_tugas=clean_task_type,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail="Layanan analisis model motorik sedang tidak tersedia.",
            ) from exc

        image_url = f"/uploads/handwriting/{filename}"

        absence_num = absence_numbers[i] if i < len(absence_numbers) else str(i + 1)
        st_name = student_names[i] if i < len(student_names) else f"Siswa {i + 1}"
        st_age = ages[i] if i < len(ages) else "0"
        st_gender = genders[i] if i < len(genders) else "L"

        is_sesuai = "Ya" in result.get("kesimpulan", "")
        pred_type_val = 1 if is_sesuai else 0
        type_name_val = result.get("kesimpulan", "Sesuai Usia [Ya]" if is_sesuai else "Belum Sesuai [Tidak]")
        confidence_val = float(result.get("confidence", 85.0))
        top3_data = [
            {"type": "Ya", "name": "Sesuai Usia", "prob": confidence_val if is_sesuai else round(100.0 - confidence_val, 1)},
            {"type": "Tidak", "name": "Belum Sesuai", "prob": round(100.0 - confidence_val, 1) if is_sesuai else confidence_val},
        ]
        if session_record:
            student_res = models.StudentAnalysisResult(
                session_id=session_record.id,
                absence_number=absence_num,
                student_name=st_name,
                age=st_age,
                gender=st_gender,
                pred_type=pred_type_val,
                type_name=type_name_val,
                confidence=confidence_val,
                top3=json.dumps(top3_data),
                description=result.get("alasan_klinis", ""),
                image_path=image_url,
                created_at=datetime.now(timezone.utc),
            )
            db.add(student_res)

        details.append({
            "absence_number": absence_num,
            "student_name": st_name,
            "name": f"No. {absence_num} - {st_name}",
            "kesimpulan": result["kesimpulan"],
            "status": result["status"],
            "kategori": result.get("kategori", ""),
            "kategori_label": result.get("kategori_label", ""),
            "confidence": result["confidence"],
            "alasan_klinis": result["alasan_klinis"],
            "saran_guru": result["saran_guru"],
            "indikator": result.get("indikator", {}),
            "indikator_klinis_table": result.get("indikator_klinis_table", []),
            "kesimpulan_menulis": result.get("kesimpulan_menulis", {}),
            "kesimpulan_menggambar": result.get("kesimpulan_menggambar", {}),
            "tahap1_profil": result.get("tahap1_profil", {}),
            "pred_type": pred_type_val,
            "type_name": type_name_val,
            "description": result.get("alasan_klinis", ""),
            "top3": top3_data,
            "image_url": image_url,
        })

    if session_record:
        db.commit()

    return {
        "session_id": session_record.id if session_record else None,
        "total_processed": len(handwriting_images),
        "status": "Sukses",
        "details": details,
    }


@router.get("/analysis-history")
def get_analysis_history(
    current_user: GuruDep,
    db: DBDep,
):
    sessions = (
        db.query(models.AnalysisSession)
        .filter(models.AnalysisSession.user_id == current_user.id)
        .order_by(models.AnalysisSession.created_at.desc())
        .all()
    )

    result = []
    for s in sessions:
        result.append({
            "id": s.id,
            "user_id": s.user_id,
            "school_name": s.school_name,
            "grade_class": s.grade_class,
            "total_students": s.total_students,
            "created_at": s.created_at.isoformat() if s.created_at else "",
            "date": s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else "",
            "status": "Selesai",
        })
    return result


@router.get("/analysis-history/{session_id}")
def get_analysis_history_detail(
    session_id: int,
    current_user: GuruDep,
    db: DBDep,
):
    session_record = (
        db.query(models.AnalysisSession)
        .options(joinedload(models.AnalysisSession.student_results))
        .filter(models.AnalysisSession.id == session_id)
        .first()
    )
    if not session_record:
        raise HTTPException(status_code=404, detail="Sesi analisis tidak ditemukan.")

    if session_record.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Akses ditolak: Sesi analisis ini bukan milik Anda.")

    students = []
    for st in session_record.student_results:
        top3_parsed = []
        if st.top3:
            try:
                top3_parsed = json.loads(st.top3)
            except (json.JSONDecodeError, TypeError, ValueError):
                top3_parsed = []

        students.append({
            "id": st.id,
            "absence_number": st.absence_number,
            "student_name": st.student_name,
            "age": st.age,
            "gender": st.gender,
            "pred_type": st.pred_type,
            "type_name": st.type_name,
            "confidence": st.confidence,
            "top3": top3_parsed,
            "description": st.description,
            "image_path": st.image_path,
            "created_at": st.created_at.isoformat() if st.created_at else "",
        })

    return {
        "id": session_record.id,
        "user_id": session_record.user_id,
        "school_name": session_record.school_name,
        "grade_class": session_record.grade_class,
        "total_students": session_record.total_students,
        "created_at": session_record.created_at.isoformat() if session_record.created_at else "",
        "date": session_record.created_at.strftime("%Y-%m-%d %H:%M") if session_record.created_at else "",
        "students": students,
    }
