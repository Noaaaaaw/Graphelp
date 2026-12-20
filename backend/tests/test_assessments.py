from datetime import date, timedelta
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app import main, schemas
from conftest import DummyUpload, run_async


def _create_paud_student(db, guru_user, age_months_approx: int = 48):
    cls = main.create_class(
        schemas.ClassCreate(name="TK A Ceria", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    birth = date.today() - timedelta(days=int(age_months_approx * 30.4375))
    return main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Nadia",
            absence_number=1,
            birth_date=birth,
            gender="P",
        ),
        current_user=guru_user,
        db=db,
    )


def test_assessment_rejects_invalid_format_and_oversized_file(
    db, guru_user, temp_handwriting_dir
):
    st = _create_paud_student(db, guru_user, age_months_approx=48)

    with pytest.raises(HTTPException) as exc_fmt:
        run_async(
            main.create_student_assessment(
                student_id=st["id"],
                image=DummyUpload("dokumen.exe", "application/octet-stream", b"123"),
                teacher_notes=None,
                current_user=guru_user,
                db=db,
            )
        )
    assert exc_fmt.value.status_code == 400

    oversized = b"x" * (5 * 1024 * 1024 + 100)
    with pytest.raises(HTTPException) as exc_size:
        run_async(
            main.create_student_assessment(
                student_id=st["id"],
                image=DummyUpload("terlalu_besar.png", "image/png", oversized),
                teacher_notes=None,
                current_user=guru_user,
                db=db,
            )
        )
    assert exc_size.value.status_code == 400


def test_assessment_rejects_student_outside_paud_age_range(
    db, guru_user, temp_handwriting_dir
):
    st_too_young = _create_paud_student(db, guru_user, age_months_approx=12)

    with pytest.raises(HTTPException) as exc_age:
        run_async(
            main.create_student_assessment(
                student_id=st_too_young["id"],
                image=DummyUpload("lembar.png", "image/png", b"valid_bytes"),
                teacher_notes=None,
                current_user=guru_user,
                db=db,
            )
        )
    assert exc_age.value.status_code == 400
    assert "24 hingga 96 bulan" in exc_age.value.detail


def test_periodic_assessments_compute_delta_status_and_schedule(
    db, guru_user, temp_handwriting_dir
):
    st = _create_paud_student(db, guru_user, age_months_approx=50)

    ai_perlu = {
        "kesimpulan": "Belum Sesuai [Tidak]",
        "status": "Perlu Pendampingan Latihan Motorik",
        "kategori": "Perlu Latihan",
        "kategori_label": "Perlu Pendampingan Latihan Motorik",
        "confidence": 92.0,
        "alasan_klinis": "Perlu latihan kontrol goresan.",
        "saran_guru": "Latihan meremas plastisin.",
        "kesimpulan_menulis": {"sesuai": False, "jawaban": "Tidak", "confidence": 92.0},
        "kesimpulan_menggambar": {"sesuai": False, "jawaban": "Tidak", "confidence": 88.0},
    }
    ai_sesuai_dua = {
        "kesimpulan": "Sesuai Usia [Ya]",
        "status": "Sesuai Usia (Menulis & Menggambar)",
        "kategori": "Sesuai",
        "kategori_label": "Sesuai Usia (Menulis & Menggambar)",
        "confidence": 86.0,
        "alasan_klinis": "Goresan stabil sesuai usia.",
        "saran_guru": "Pertahankan stimulasi.",
        "kesimpulan_menulis": {"sesuai": True, "jawaban": "Ya", "confidence": 86.0},
        "kesimpulan_menggambar": {"sesuai": True, "jawaban": "Ya", "confidence": 89.0},
    }

    with patch.object(main, "predict_motorik_siswa", return_value=ai_perlu):
        first = run_async(
            main.create_student_assessment(
                student_id=st["id"],
                image=DummyUpload("asesmen1.png", "image/png", b"img1"),
                teacher_notes="Evaluasi bulan pertama",
                current_user=guru_user,
                db=db,
            )
        )
    assert first["sequence_number"] == 1
    assert first["delta_status"] == "Asesmen Awal"

    # Asesmen ke-2 naik dari Perlu Latihan (conf 92%) -> Sesuai 2 aspek (conf 86%)
    with patch.object(main, "predict_motorik_siswa", return_value=ai_sesuai_dua):
        second = run_async(
            main.create_student_assessment(
                student_id=st["id"],
                image=DummyUpload("asesmen2.png", "image/png", b"img2"),
                teacher_notes="Evaluasi bulan kedua",
                current_user=guru_user,
                db=db,
            )
        )
    assert second["sequence_number"] == 2
    assert second["delta_status"] == "Meningkat"
    assert second["next_assessment_date"] == (date.today() + timedelta(days=180)).isoformat()

    progress = main.get_student_progress(student_id=st["id"], current_user=guru_user, db=db)
    scores = [pt["kategori_score"] for pt in progress["progress_series"]]
    assert scores == [2, 4]


def test_analyze_handwriting_enforces_single_valid_photo(
    db, guru_user, temp_handwriting_dir
):
    with pytest.raises(HTTPException) as exc_multi:
        run_async(
            main.analyze_handwriting(
                school_name="TK",
                grade_class="A",
                absence_numbers=["1", "2"],
                student_names=["A", "B"],
                ages=["48", "48"],
                genders=["L", "L"],
                handwriting_images=[
                    DummyUpload("1.png", "image/png", b"123"),
                    DummyUpload("2.png", "image/png", b"123"),
                ],
                current_user=guru_user,
                db=db,
            )
        )
    assert exc_multi.value.status_code == 400
