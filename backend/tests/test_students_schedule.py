import os
from datetime import date, timedelta

from app import main, models, schemas


def test_create_student_generates_invitation_code_and_age_months(db, guru_user):
    cls = main.create_class(
        schemas.ClassCreate(name="TK B Bintang", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    birth = date.today() - timedelta(days=int(48 * 30.4375))
    st = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Alya",
            absence_number=1,
            birth_date=birth,
            gender="P",
        ),
        current_user=guru_user,
        db=db,
    )

    assert st["invitation_code"].startswith("GRH-")
    assert len(st["invitation_code"]) == 10
    assert 47.0 <= st["age_months"] <= 49.0


def test_reminder_statuses_computed_accurately(db, guru_user):
    cls = main.create_class(
        schemas.ClassCreate(name="TK A", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    st_dict = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Dika",
            absence_number=2,
            birth_date=date(2022, 3, 1),
            gender="L",
        ),
        current_user=guru_user,
        db=db,
    )
    st_obj = db.query(models.Student).filter(models.Student.id == st_dict["id"]).first()
    today = date.today()

    assert main.compute_reminder_info(st_obj, today)["status"] == "belum_dijadwalkan"

    st_obj.next_assessment_date = today - timedelta(days=2)
    assert main.compute_reminder_info(st_obj, today)["status"] == "jatuh_tempo"

    st_obj.next_assessment_date = today + timedelta(days=5)
    assert main.compute_reminder_info(st_obj, today)["status"] == "segera"

    st_obj.next_assessment_date = today + timedelta(days=20)
    assert main.compute_reminder_info(st_obj, today)["status"] == "terjadwal"


def test_delete_student_removes_physical_handwriting_file(
    db, guru_user, temp_handwriting_dir
):
    cls = main.create_class(
        schemas.ClassCreate(name="TK A", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    st = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Rina",
            absence_number=1,
            birth_date=date(2022, 4, 1),
            gender="P",
        ),
        current_user=guru_user,
        db=db,
    )
    img_file = os.path.join(temp_handwriting_dir, "tes_hapus_siswa.png")
    with open(img_file, "wb") as f:
        f.write(b"fake_image_data")

    db.add(
        models.Assessment(
            student_id=st["id"],
            age_months=48.0,
            kategori="Sesuai",
            kesimpulan="Sesuai Usia [Ya]",
            status="Sesuai Usia (Menulis & Menggambar)",
            confidence=90.0,
            image_path="/uploads/handwriting/tes_hapus_siswa.png",
            result_json="{}",
        )
    )
    db.commit()

    main.delete_student(student_id=st["id"], current_user=guru_user, db=db)
    assert not os.path.exists(img_file)
    assert db.query(models.Assessment).count() == 0


def test_delete_class_removes_all_class_handwriting_files(
    db, guru_user, temp_handwriting_dir
):
    cls = main.create_class(
        schemas.ClassCreate(name="TK B", academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    st = main.create_student(
        class_id=cls["id"],
        data=schemas.StudentCreate(
            name="Riko",
            absence_number=1,
            birth_date=date(2022, 4, 1),
            gender="L",
        ),
        current_user=guru_user,
        db=db,
    )
    img_file = os.path.join(temp_handwriting_dir, "tes_hapus_kelas.jpg")
    with open(img_file, "wb") as f:
        f.write(b"fake_image_data")

    db.add(
        models.Assessment(
            student_id=st["id"],
            age_months=48.0,
            kategori="Sesuai",
            kesimpulan="Sesuai Usia [Ya]",
            status="Sesuai Usia (Menulis & Menggambar)",
            confidence=88.0,
            image_path="/uploads/handwriting/tes_hapus_kelas.jpg",
            result_json="{}",
        )
    )
    db.commit()

    main.delete_class(class_id=cls["id"], current_user=guru_user, db=db)
    assert not os.path.exists(img_file)
    assert db.query(models.Student).count() == 0
