from datetime import date, timedelta
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app import dependencies, schemas
from app.routers import assessments, classes, legacy, students
from conftest import DummyUpload, make_valid_png_bytes


def _create_paud_student(db, guru_user, age_months_approx: int = 48):
    cls_dict = classes.create_class(
        schemas.ClassCreate(name="TK A Ceria", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    owned_cls = dependencies.get_owned_class(class_id=cls_dict["id"], current_user=guru_user, db=db)
    birth = date.today() - timedelta(days=int(age_months_approx * 30.4375))
    return students.create_student(
        cls=owned_cls,
        data=schemas.StudentCreate(
            name="Nadia",
            absence_number=1,
            birth_date=birth,
            gender="P",
        ),
        db=db,
    )


def test_assessment_rejects_invalid_format_and_oversized_file(
    db, guru_user, temp_handwriting_dir
):
    st = _create_paud_student(db, guru_user, age_months_approx=48)
    owned_st = dependencies.get_owned_student(student_id=st["id"], current_user=guru_user, db=db)

    with pytest.raises(HTTPException) as exc_fmt:
        assessments.create_student_assessment(
            student=owned_st,
            image=DummyUpload("dokumen.exe", "application/octet-stream", b"123"),
            db=db,
            teacher_notes=None,
        )
    assert exc_fmt.value.status_code == 400

    oversized = b"x" * (5 * 1024 * 1024 + 100)
    with pytest.raises(HTTPException) as exc_size:
        assessments.create_student_assessment(
            student=owned_st,
            image=DummyUpload("terlalu_besar.png", "image/png", oversized),
            db=db,
            teacher_notes=None,
        )
    assert exc_size.value.status_code == 400


def test_assessment_rejects_student_outside_paud_age_range(
    db, guru_user, temp_handwriting_dir
):
    st_too_young = _create_paud_student(db, guru_user, age_months_approx=12)
    owned_st = dependencies.get_owned_student(student_id=st_too_young["id"], current_user=guru_user, db=db)

    with pytest.raises(HTTPException) as exc_age:
        assessments.create_student_assessment(
            student=owned_st,
            image=DummyUpload("lembar.png", "image/png", make_valid_png_bytes()),
            db=db,
            teacher_notes=None,
        )
    assert exc_age.value.status_code == 400
    assert "24 hingga 96 bulan" in exc_age.value.detail


def test_periodic_assessments_compute_delta_status_and_schedule(
    db, guru_user, temp_handwriting_dir
):
    st = _create_paud_student(db, guru_user, age_months_approx=50)
    valid_png = make_valid_png_bytes()

    ai_mb = {
        "kesimpulan": "Belum Sesuai [Tidak]",
        "status": "Capaian MB (Mulai Berkembang)",
        "kategori": "MB",
        "kategori_label": "Mulai Berkembang",
        "confidence": 72.0,
        "alasan_klinis": "Perlu latihan kontrol goresan.",
        "saran_guru": "Latihan meremas plastisin.",
        "kesimpulan_menulis": {"sesuai": False, "jawaban": "Tidak", "confidence": 72.0},
        "kesimpulan_menggambar": {"sesuai": False, "jawaban": "Tidak", "confidence": 72.0},
    }
    ai_bsb = {
        "kesimpulan": "Sesuai Usia [Ya]",
        "status": "Capaian BSB (Berkembang Sangat Baik)",
        "kategori": "BSB",
        "kategori_label": "Berkembang Sangat Baik",
        "confidence": 88.0,
        "alasan_klinis": "Goresan stabil sesuai usia.",
        "saran_guru": "Pertahankan stimulasi.",
        "kesimpulan_menulis": {"sesuai": True, "jawaban": "Ya", "confidence": 88.0},
        "kesimpulan_menggambar": {"sesuai": True, "jawaban": "Ya", "confidence": 88.0},
    }

    owned_st1 = dependencies.get_owned_student(student_id=st["id"], current_user=guru_user, db=db)
    with patch.object(assessments, "predict_motorik_siswa", return_value=ai_mb):
        first = assessments.create_student_assessment(
            student=owned_st1,
            image=DummyUpload("asesmen1.png", "image/png", valid_png),
            db=db,
            teacher_notes="Evaluasi bulan pertama",
        )
    assert first["sequence_number"] == 1
    assert first["delta_status"] == "Asesmen Awal"

    owned_st2 = dependencies.get_owned_student(student_id=st["id"], current_user=guru_user, db=db)
    with patch.object(assessments, "predict_motorik_siswa", return_value=ai_bsb):
        second = assessments.create_student_assessment(
            student=owned_st2,
            image=DummyUpload("asesmen2.png", "image/png", valid_png),
            db=db,
            teacher_notes="Evaluasi bulan kedua",
        )
    assert second["sequence_number"] == 2
    assert second["delta_status"] == "Meningkat"
    assert second["next_assessment_date"] == (date.today() + timedelta(days=30)).isoformat()

    owned_st3 = dependencies.get_owned_student(student_id=st["id"], current_user=guru_user, db=db)
    progress = students.get_student_progress(student=owned_st3, db=db)
    scores = [pt["kategori_score"] for pt in progress["progress_series"]]
    assert scores == [2, 4]


def test_analyze_handwriting_enforces_single_valid_photo(
    db, temp_handwriting_dir
):
    with pytest.raises(HTTPException) as exc_multi:
        legacy.analyze_handwriting(
            school_name="TK",
            grade_class="A",
            absence_numbers=["1", "2"],
            student_names=["A", "B"],
            ages=["48", "48"],
            genders=["L", "L"],
            handwriting_images=[
                DummyUpload("1.png", "image/png", make_valid_png_bytes()),
                DummyUpload("2.png", "image/png", make_valid_png_bytes()),
            ],
            db=db,
        )
    assert exc_multi.value.status_code == 400
