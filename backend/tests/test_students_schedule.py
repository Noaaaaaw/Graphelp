import os
from datetime import date, timedelta

from app import dependencies, models, schemas
from app.routers import classes, students
from app.services import assessment_service


def _create_class_and_student(db, guru_user, class_name: str, student_name: str, birth: date, gender: str = "P"):
    cls_dict = classes.create_class(
        schemas.ClassCreate(name=class_name, academic_year="2026/2027"),
        current_user=guru_user,
        db=db,
    )
    owned_cls = dependencies.get_owned_class(class_id=cls_dict["id"], current_user=guru_user, db=db)
    st_dict = students.create_student(
        cls=owned_cls,
        data=schemas.StudentCreate(
            name=student_name,
            absence_number=1,
            birth_date=birth,
            gender=gender,
        ),
        db=db,
    )
    return cls_dict, st_dict


def test_create_student_generates_invitation_code_and_age_months(db, guru_user):
    birth = date.today() - timedelta(days=int(48 * 30.4375))
    _, st = _create_class_and_student(db, guru_user, "TK B Bintang", "Alya", birth, "P")

    assert st["invitation_code"].startswith("GRH-")
    assert len(st["invitation_code"]) == 10
    assert 47.0 <= st["age_months"] <= 49.0


def test_reminder_statuses_computed_accurately(db, guru_user):
    _, st_dict = _create_class_and_student(db, guru_user, "TK A", "Dika", date(2022, 3, 1), "L")
    st_obj = db.query(models.Student).filter(models.Student.id == st_dict["id"]).first()
    today = date.today()

    assert assessment_service.compute_reminder_info(st_obj, today)["status"] == "belum_dijadwalkan"

    st_obj.next_assessment_date = today - timedelta(days=2)
    assert assessment_service.compute_reminder_info(st_obj, today)["status"] == "jatuh_tempo"

    st_obj.next_assessment_date = today + timedelta(days=5)
    assert assessment_service.compute_reminder_info(st_obj, today)["status"] == "segera"

    st_obj.next_assessment_date = today + timedelta(days=20)
    assert assessment_service.compute_reminder_info(st_obj, today)["status"] == "terjadwal"


def test_delete_student_removes_physical_handwriting_file(
    db, guru_user, temp_handwriting_dir
):
    _, st = _create_class_and_student(db, guru_user, "TK A", "Rina", date(2022, 4, 1), "P")
    img_file = os.path.join(temp_handwriting_dir, "tes_hapus_siswa.png")
    with open(img_file, "wb") as f:
        f.write(b"fake_image_data")

    db.add(
        models.Assessment(
            student_id=st["id"],
            age_months=48.0,
            kategori="BSH",
            kesimpulan="Sesuai Usia [Ya]",
            status="Capaian BSH (Berkembang Sesuai Harapan)",
            confidence=90.0,
            image_path="/uploads/handwriting/tes_hapus_siswa.png",
            result_json="{}",
        )
    )
    db.commit()

    owned_st = dependencies.get_owned_student(student_id=st["id"], current_user=guru_user, db=db)
    students.delete_student(student=owned_st, db=db)
    assert not os.path.exists(img_file)
    assert db.query(models.Assessment).count() == 0


def test_delete_class_removes_all_class_handwriting_files(
    db, guru_user, temp_handwriting_dir
):
    cls, st = _create_class_and_student(db, guru_user, "TK B", "Riko", date(2022, 4, 1), "L")
    img_file = os.path.join(temp_handwriting_dir, "tes_hapus_kelas.jpg")
    with open(img_file, "wb") as f:
        f.write(b"fake_image_data")

    db.add(
        models.Assessment(
            student_id=st["id"],
            age_months=48.0,
            kategori="BSH",
            kesimpulan="Sesuai Usia [Ya]",
            status="Capaian BSH (Berkembang Sesuai Harapan)",
            confidence=88.0,
            image_path="/uploads/handwriting/tes_hapus_kelas.jpg",
            result_json="{}",
        )
    )
    db.commit()

    owned_cls = dependencies.get_owned_class(class_id=cls["id"], current_user=guru_user, db=db)
    classes.delete_class(cls=owned_cls, db=db)
    assert not os.path.exists(img_file)
    assert db.query(models.Student).count() == 0
