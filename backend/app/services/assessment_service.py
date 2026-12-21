import io
import os
import json
import uuid
import secrets
from datetime import datetime, date, timezone
from typing import List, Optional

from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from .. import models

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "uploads"))
HANDWRITING_DIR = os.path.join(UPLOAD_DIR, "handwriting")
os.makedirs(HANDWRITING_DIR, exist_ok=True)

INVITATION_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}

KATEGORI_LABELS = {
    "BB": "Belum Berkembang",
    "MB": "Mulai Berkembang",
    "BSH": "Berkembang Sesuai Harapan",
    "BSB": "Berkembang Sangat Baik",
}

KATEGORI_SCORES = {
    "BB": 1,
    "MB": 2,
    "BSH": 3,
    "BSB": 4,
}


def generate_unique_invitation_code(db: Session) -> str:
    for _ in range(25):
        suffix = "".join(secrets.choice(INVITATION_ALPHABET) for _ in range(6))
        code = f"GRH-{suffix}"
        exists = db.query(models.Student).filter(models.Student.invitation_code == code).first()
        if not exists:
            return code
    return f"GRH-{uuid.uuid4().hex[:6].upper()}"


def compute_reminder_info(student: models.Student, ref_date: Optional[date] = None) -> dict:
    if ref_date is None:
        ref_date = date.today()
    interval = student.assessment_interval_days or 30
    next_dt = student.next_assessment_date
    if not next_dt:
        return {
            "status": "belum_dijadwalkan",
            "label": "Belum Dijadwalkan",
            "next_assessment_date": None,
            "days_remaining": None,
            "interval_days": interval,
        }

    days_remaining = (next_dt - ref_date).days
    next_str = next_dt.isoformat()
    if days_remaining < 0:
        overdue = abs(days_remaining)
        return {
            "status": "jatuh_tempo",
            "label": f"Waktunya Asesmen Ulang (Terlewat {overdue} hari)",
            "next_assessment_date": next_str,
            "days_remaining": days_remaining,
            "interval_days": interval,
        }
    if days_remaining == 0:
        return {
            "status": "jatuh_tempo",
            "label": "Waktunya Asesmen Ulang (Hari Ini)",
            "next_assessment_date": next_str,
            "days_remaining": 0,
            "interval_days": interval,
        }
    if days_remaining <= 7:
        return {
            "status": "segera",
            "label": f"Segera ({days_remaining} hari lagi)",
            "next_assessment_date": next_str,
            "days_remaining": days_remaining,
            "interval_days": interval,
        }
    return {
        "status": "terjadwal",
        "label": f"Terjadwal ({days_remaining} hari lagi)",
        "next_assessment_date": next_str,
        "days_remaining": days_remaining,
        "interval_days": interval,
    }


def compute_delta_status(prev_assessment: Optional[models.Assessment], new_kategori: str, new_confidence: float) -> str:
    if prev_assessment is None:
        return "Asesmen Awal"
    old_score = KATEGORI_SCORES.get(prev_assessment.kategori, 0)
    new_score = KATEGORI_SCORES.get(new_kategori, 0)
    if new_score > old_score:
        return "Meningkat"
    if new_score < old_score:
        return "Menurun"
    prev_conf = float(prev_assessment.confidence or 0.0)
    if new_confidence - prev_conf >= 3.0:
        return "Meningkat"
    if prev_conf - new_confidence >= 3.0:
        return "Menurun"
    return "Stabil"


def extract_indikator_scores(parsed_json: dict, fallback_kat: str = "MB") -> dict:
    fallback_score = KATEGORI_SCORES.get(fallback_kat, 2)
    scores = {
        "kestabilan_goresan": fallback_score,
        "kontrol_tekanan": fallback_score,
        "proporsi_spasial": fallback_score,
        "kontinuitas_garis": fallback_score,
    }
    table = parsed_json.get("indikator_klinis_table") or []
    key_map = [
        ("stabil", "kestabilan_goresan"),
        ("tekanan", "kontrol_tekanan"),
        ("proporsi", "proporsi_spasial"),
        ("spasial", "proporsi_spasial"),
        ("kontinuitas", "kontinuitas_garis"),
    ]
    for idx, row in enumerate(table):
        if not isinstance(row, dict):
            continue
        kat = str(row.get("kategori") or row.get("capaian") or "").strip().upper()
        sc = KATEGORI_SCORES.get(kat)
        if not sc:
            continue
        title = str(row.get("indikator") or row.get("nama") or "").lower()
        matched_key = None
        for substr, target_key in key_map:
            if substr in title:
                matched_key = target_key
                break
        if not matched_key and idx < 4:
            ordered_keys = ["kestabilan_goresan", "kontrol_tekanan", "proporsi_spasial", "kontinuitas_garis"]
            matched_key = ordered_keys[idx]
        if matched_key:
            scores[matched_key] = sc
    return scores


def validate_uploaded_image(image: UploadFile, file_bytes: bytes, label_context: str = "siswa") -> str:
    ext = os.path.splitext(image.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS or (image.content_type and image.content_type.lower() not in ALLOWED_CONTENT_TYPES):
        raise HTTPException(
            status_code=400,
            detail=f"Format berkas '{image.filename}' untuk {label_context} tidak didukung. Harap unggah gambar JPG, JPEG, PNG, atau WEBP.",
        )
    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=400,
            detail=f"Berkas '{image.filename}' kosong. Harap unggah gambar yang valid.",
        )
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Ukuran berkas '{image.filename}' untuk {label_context} melebihi batas maksimum 5 MB ({len(file_bytes) / (1024 * 1024):.2f} MB).",
        )
    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            img.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        raise HTTPException(
            status_code=400,
            detail=f"Berkas '{image.filename}' bukan gambar yang valid atau berkas rusak.",
        )
    return ext


def delete_handwriting_file(image_path: Optional[str]) -> None:
    if not image_path:
        return
    filename = os.path.basename(image_path.strip())
    if not filename:
        return
    base_dir = os.path.realpath(HANDWRITING_DIR)
    target = os.path.realpath(os.path.join(base_dir, filename))
    try:
        if os.path.commonpath([base_dir, target]) == base_dir and os.path.isfile(target):
            os.remove(target)
    except (OSError, ValueError):
        pass


def calculate_age_months(birth_date: date, ref_date: Optional[date] = None) -> float:
    if ref_date is None:
        ref_date = date.today()
    if not birth_date or birth_date > ref_date:
        return 0.0
    months = (ref_date.year - birth_date.year) * 12 + (ref_date.month - birth_date.month)
    day_diff = ref_date.day - birth_date.day
    age_in_months = round(months + (day_diff / 30.4375), 1)
    return max(0.0, age_in_months)


def count_due_students(students: List[models.Student]) -> int:
    cnt = 0
    for st in students or []:
        rem = compute_reminder_info(st)
        if rem["status"] in ("jatuh_tempo", "segera"):
            cnt += 1
    return cnt


def format_student_dict(student: models.Student) -> dict:
    age_months = calculate_age_months(student.birth_date)
    sorted_assessments = sorted(
        student.assessments or [],
        key=lambda a: (a.created_at or datetime.min.replace(tzinfo=timezone.utc), a.id or 0),
        reverse=True,
    )
    total_assessments = len(sorted_assessments)
    last_assessment = None
    if sorted_assessments:
        latest = sorted_assessments[0]
        kat_label = KATEGORI_LABELS.get(latest.kategori, "")
        if latest.result_json:
            try:
                parsed = json.loads(latest.result_json)
                kat_label = parsed.get("kategori_label") or kat_label
            except (json.JSONDecodeError, TypeError, ValueError):
                pass
        tanggal_str = latest.created_at.strftime("%Y-%m-%d %H:%M") if latest.created_at else ""
        seq_num = latest.sequence_number or total_assessments
        period_lbl = latest.period_label or f"Asesmen Ke-{seq_num}"
        delta_st = latest.delta_status or ("Asesmen Awal" if total_assessments == 1 else "Stabil")
        last_assessment = {
            "id": latest.id,
            "kategori": latest.kategori,
            "kategori_label": kat_label,
            "tanggal": tanggal_str,
            "created_at": latest.created_at.isoformat() if latest.created_at else "",
            "confidence": latest.confidence,
            "kesimpulan": latest.kesimpulan,
            "sequence_number": seq_num,
            "period_label": period_lbl,
            "delta_status": delta_st,
        }

    reminder = compute_reminder_info(student)

    return {
        "id": student.id,
        "class_id": student.class_id,
        "absence_number": student.absence_number,
        "name": student.name,
        "gender": student.gender,
        "birth_date": student.birth_date.isoformat() if student.birth_date else "",
        "age_months": age_months,
        "invitation_code": student.invitation_code or "",
        "next_assessment_date": student.next_assessment_date.isoformat() if student.next_assessment_date else None,
        "assessment_interval_days": student.assessment_interval_days or 30,
        "total_assessments": total_assessments,
        "parent_count": len(student.parent_links or []),
        "reminder": reminder,
        "last_assessment": last_assessment,
    }


def format_assessment_history_item(a: models.Assessment, student: models.Student, seq_fallback: int = 1) -> dict:
    parsed = {}
    if a.result_json:
        try:
            parsed = json.loads(a.result_json)
        except (json.JSONDecodeError, TypeError, ValueError):
            parsed = {}

    tanggal_str = a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else parsed.get("tanggal", "")
    kategori_label = parsed.get("kategori_label") or KATEGORI_LABELS.get(a.kategori, "")
    seq_num = a.sequence_number or parsed.get("sequence_number") or seq_fallback
    period_lbl = a.period_label or parsed.get("period_label") or f"Asesmen Ke-{seq_num}"
    delta_st = a.delta_status or parsed.get("delta_status") or ("Asesmen Awal" if seq_num == 1 else "Stabil")
    notes_str = a.teacher_notes if a.teacher_notes is not None else parsed.get("teacher_notes", "")

    return {
        "id": a.id,
        "assessment_id": a.id,
        "student_id": student.id,
        "student_name": student.name,
        "absence_number": student.absence_number,
        "gender": student.gender,
        "age_months": a.age_months,
        "age": a.age_months,
        "kategori": a.kategori,
        "kategori_label": kategori_label,
        "kesimpulan": a.kesimpulan,
        "status": a.status,
        "confidence": a.confidence,
        "image_path": a.image_path,
        "image_url": a.image_path,
        "tanggal": tanggal_str,
        "created_at": a.created_at.isoformat() if a.created_at else "",
        "sequence_number": seq_num,
        "period_label": period_lbl,
        "delta_status": delta_st,
        "teacher_notes": notes_str or "",
        "alasan_klinis": parsed.get("alasan_klinis", ""),
        "saran_guru": parsed.get("saran_guru", ""),
        "indikator": parsed.get("indikator", {}),
        "indikator_klinis_table": parsed.get("indikator_klinis_table", []),
        "kesimpulan_menulis": parsed.get("kesimpulan_menulis", {}),
        "kesimpulan_menggambar": parsed.get("kesimpulan_menggambar", {}),
    }


def build_student_progress_payload(student: models.Student) -> dict:
    student_dict = format_student_dict(student)
    cls = student.school_class
    teacher = cls.user if cls else None

    sorted_asc = sorted(
        student.assessments or [],
        key=lambda a: (a.created_at or datetime.min.replace(tzinfo=timezone.utc), a.id or 0),
    )

    progress_series = []
    history_desc = []
    for idx, a in enumerate(sorted_asc, start=1):
        item = format_assessment_history_item(a, student, seq_fallback=idx)
        history_desc.append(item)
        parsed = {}
        if a.result_json:
            try:
                parsed = json.loads(a.result_json)
            except (json.JSONDecodeError, TypeError, ValueError):
                parsed = {}
        ind_scores = extract_indikator_scores(parsed, fallback_kat=a.kategori)
        progress_series.append({
            "assessment_id": a.id,
            "sequence_number": item["sequence_number"],
            "period_label": item["period_label"],
            "tanggal": item["tanggal"],
            "age_months": a.age_months,
            "kategori": a.kategori,
            "kategori_label": item["kategori_label"],
            "kategori_score": KATEGORI_SCORES.get(a.kategori, 2),
            "confidence": a.confidence,
            "delta_status": item["delta_status"],
            "indikator_scores": ind_scores,
        })

    history_desc.reverse()

    first_kat = progress_series[0]["kategori"] if progress_series else None
    latest_kat = progress_series[-1]["kategori"] if progress_series else None
    latest_delta = progress_series[-1]["delta_status"] if progress_series else "Belum Ada Data"

    summary = {
        "total_assessments": len(progress_series),
        "first_kategori": first_kat,
        "latest_kategori": latest_kat,
        "latest_delta_status": latest_delta,
        "next_assessment_date": student_dict["next_assessment_date"],
        "reminder": student_dict["reminder"],
    }

    class_info = {
        "id": cls.id if cls else None,
        "name": cls.name if cls else "",
        "academic_year": cls.academic_year if cls else "",
        "school_name": (teacher.school_name if teacher and teacher.school_name else ""),
        "teacher_name": (teacher.username if teacher else ""),
    }

    return {
        "student": student_dict,
        "class_info": class_info,
        "summary": summary,
        "progress_series": progress_series,
        "assessments": history_desc,
    }
