import os
import json
import uuid
from datetime import datetime, date, timedelta, timezone
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from .. import auth, models, schemas
from ..dependencies import DBDep, OwnedStudentDep
from ..predict_motorik import predict_motorik_siswa
from ..services import assessment_service
from ..services.assessment_service import (
    calculate_age_months,
    compute_delta_status,
    format_assessment_history_item,
    generate_unique_invitation_code,
    validate_uploaded_image,
)

router = APIRouter(tags=["assessments"])


@router.post("/analyze-students", dependencies=[Depends(auth.require_role("guru"))])
def analyze_students(
    school_name: Annotated[str, Form()],
    grade_class: Annotated[str, Form()],
    absence_numbers: Annotated[List[str], Form()],
    student_names: Annotated[List[str], Form()],
    ages: Annotated[List[str], Form()],
    genders: Annotated[List[str], Form()],
    handwriting_images: Annotated[List[UploadFile], File()],
):
    if len(handwriting_images) == 0:
        raise HTTPException(status_code=400, detail="Minimal unggah 1 berkas lembar kerja siswa.")

    details = []
    for i, image in enumerate(handwriting_images):
        st_name = student_names[i] if i < len(student_names) else f"Siswa {i + 1}"

        try:
            raw_age = ages[i] if i < len(ages) else ""
            usia = float(raw_age)
        except (IndexError, ValueError, TypeError):
            raise HTTPException(
                status_code=400,
                detail=f"Usia siswa nomor {i + 1} ('{st_name}') harus berupa angka dalam satuan bulan.",
            )

        if usia < 24 or usia > 96:
            raise HTTPException(
                status_code=400,
                detail=f"Usia siswa nomor {i + 1} ('{st_name}') harus berada dalam rentang 24 hingga 96 bulan (diberikan: {usia}).",
            )

        file_bytes = image.file.read()
        validate_uploaded_image(image, file_bytes, f"siswa '{st_name}'")

        try:
            result = predict_motorik_siswa(file_bytes, usia_bulan=usia)
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail="Layanan analisis model motorik sedang tidak tersedia.",
            ) from exc

        details.append({
            "absence_number": absence_numbers[i] if i < len(absence_numbers) else str(i + 1),
            "student_name": st_name,
            "gender": genders[i] if i < len(genders) else "-",
            "age": usia,
            "kesimpulan": result["kesimpulan"],
            "status": result["status"],
            "kategori": result["kategori"],
            "kategori_label": result["kategori_label"],
            "confidence": result["confidence"],
            "alasan_klinis": result["alasan_klinis"],
            "saran_guru": result["saran_guru"],
            "indikator": result["indikator"],
            "indikator_klinis_table": result.get("indikator_klinis_table", []),
            "kesimpulan_menulis": result.get("kesimpulan_menulis", {}),
            "kesimpulan_menggambar": result.get("kesimpulan_menggambar", {}),
        })

    return {
        "school_name": school_name,
        "grade_class": grade_class,
        "total_processed": len(handwriting_images),
        "status": "Sukses",
        "details": details,
    }


@router.post("/students/{student_id}/assessments")
def create_student_assessment(
    student: OwnedStudentDep,
    image: Annotated[UploadFile, File()],
    db: DBDep,
    teacher_notes: Annotated[Optional[str], Form()] = None,
):
    file_bytes = image.file.read()
    ext = validate_uploaded_image(image, file_bytes, f"siswa '{student.name}'")

    usia = calculate_age_months(student.birth_date)
    if usia < 24 or usia > 96:
        raise HTTPException(
            status_code=400,
            detail=f"Usia siswa '{student.name}' saat ini ({usia} bulan) berada di luar rentang standar asesmen motorik halus PAUD (24 hingga 96 bulan).",
        )

    try:
        result = predict_motorik_siswa(file_bytes, usia_bulan=usia)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Layanan analisis model motorik sedang tidak tersedia.",
        ) from exc

    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(assessment_service.HANDWRITING_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(file_bytes)

    image_url = f"/uploads/handwriting/{filename}"

    now_utc = datetime.now(timezone.utc)
    tanggal_str = now_utc.strftime("%Y-%m-%d %H:%M")

    existing_asc = sorted(
        student.assessments or [],
        key=lambda a: (a.created_at or datetime.min.replace(tzinfo=timezone.utc), a.id or 0),
    )
    seq_number = len(existing_asc) + 1
    prev_assessment = existing_asc[-1] if existing_asc else None
    delta_status = compute_delta_status(prev_assessment, result["kategori"], float(result["confidence"]))
    period_label = f"Asesmen Ke-{seq_number} ({now_utc.strftime('%d %b %Y')})"
    clean_notes = (teacher_notes or "").strip()

    interval_days = student.assessment_interval_days or 30
    next_date = date.today() + timedelta(days=interval_days)
    student.next_assessment_date = next_date
    if not student.invitation_code:
        student.invitation_code = generate_unique_invitation_code(db)

    full_payload = {
        "student_id": student.id,
        "student_name": student.name,
        "absence_number": student.absence_number,
        "gender": student.gender,
        "age_months": usia,
        "age": usia,
        "sequence_number": seq_number,
        "period_label": period_label,
        "delta_status": delta_status,
        "teacher_notes": clean_notes,
        "next_assessment_date": next_date.isoformat(),
        "kesimpulan": result["kesimpulan"],
        "status": result["status"],
        "kategori": result["kategori"],
        "kategori_label": result["kategori_label"],
        "confidence": result["confidence"],
        "alasan_klinis": result["alasan_klinis"],
        "saran_guru": result["saran_guru"],
        "indikator": result.get("indikator", {}),
        "indikator_klinis_table": result.get("indikator_klinis_table", []),
        "kesimpulan_menulis": result.get("kesimpulan_menulis", {}),
        "kesimpulan_menggambar": result.get("kesimpulan_menggambar", {}),
        "image_url": image_url,
        "tanggal": tanggal_str,
        "created_at": now_utc.isoformat(),
    }

    assessment = models.Assessment(
        student_id=student.id,
        age_months=usia,
        kategori=result["kategori"],
        kesimpulan=result["kesimpulan"],
        status=result["status"],
        confidence=float(result["confidence"]),
        image_path=image_url,
        result_json=json.dumps(full_payload, ensure_ascii=False),
        sequence_number=seq_number,
        period_label=period_label,
        delta_status=delta_status,
        teacher_notes=clean_notes,
        created_at=now_utc,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    full_payload["assessment_id"] = assessment.id
    full_payload["id"] = assessment.id
    assessment.result_json = json.dumps(full_payload, ensure_ascii=False)
    db.commit()

    return full_payload


@router.get("/students/{student_id}/assessments", response_model=List[schemas.AssessmentHistoryItemResponse])
def list_student_assessments(student: OwnedStudentDep):
    sorted_asc = sorted(
        student.assessments or [],
        key=lambda a: (a.created_at or datetime.min.replace(tzinfo=timezone.utc), a.id or 0),
    )
    items = [
        format_assessment_history_item(a, student, seq_fallback=idx)
        for idx, a in enumerate(sorted_asc, start=1)
    ]
    items.reverse()
    return items
