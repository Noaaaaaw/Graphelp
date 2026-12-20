import os
import threading
from contextlib import asynccontextmanager
from datetime import datetime, date, timedelta, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.orm import selectinload

from . import auth, models
from .database import Base, SessionLocal, engine
from .predict_motorik import get_dl_models
from .routers import assessments, classes, legacy, parent, students
from .services.assessment_service import UPLOAD_DIR, generate_unique_invitation_code


def _ensure_index(conn, inspector, table_name: str, index_name: str, columns: list[str]):
    existing = {idx["name"] for idx in inspector.get_indexes(table_name)}
    if index_name not in existing:
        cols_sql = ", ".join(columns)
        conn.execute(text(f"CREATE INDEX {index_name} ON {table_name} ({cols_sql})"))


def ensure_classroom_schema():
    # Migrasi non-destruktif: buat tabel yang belum ada tanpa pernah menghapus tabel lama
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    student_cols = {c["name"] for c in inspector.get_columns("students")}
    assessment_cols = {c["name"] for c in inspector.get_columns("assessments")}

    with engine.begin() as conn:
        if "invitation_code" not in student_cols:
            conn.execute(text("ALTER TABLE students ADD COLUMN invitation_code VARCHAR(20)"))
        if "next_assessment_date" not in student_cols:
            conn.execute(text("ALTER TABLE students ADD COLUMN next_assessment_date DATE"))
        if "assessment_interval_days" not in student_cols:
            conn.execute(text("ALTER TABLE students ADD COLUMN assessment_interval_days INTEGER DEFAULT 30 NOT NULL"))

        if "sequence_number" not in assessment_cols:
            conn.execute(text("ALTER TABLE assessments ADD COLUMN sequence_number INTEGER DEFAULT 1"))
        if "period_label" not in assessment_cols:
            conn.execute(text("ALTER TABLE assessments ADD COLUMN period_label VARCHAR(100)"))
        if "delta_status" not in assessment_cols:
            conn.execute(text("ALTER TABLE assessments ADD COLUMN delta_status VARCHAR(50)"))
        if "teacher_notes" not in assessment_cols:
            conn.execute(text("ALTER TABLE assessments ADD COLUMN teacher_notes TEXT"))

        _ensure_index(conn, inspector, "analysis_sessions", "ix_analysis_sessions_user_created", ["user_id", "created_at"])
        _ensure_index(conn, inspector, "classes", "ix_classes_user_created", ["user_id", "created_at"])
        _ensure_index(conn, inspector, "students", "ix_students_class_absence", ["class_id", "absence_number"])
        _ensure_index(conn, inspector, "assessments", "ix_assessments_student_created", ["student_id", "created_at"])

    with SessionLocal() as db:
        all_students = (
            db.query(models.Student)
            .options(selectinload(models.Student.assessments))
            .all()
        )
        dirty = False
        for st in all_students:
            if not st.invitation_code:
                st.invitation_code = generate_unique_invitation_code(db)
                dirty = True
            if not st.assessment_interval_days:
                st.assessment_interval_days = 30
                dirty = True

            sorted_asc = sorted(
                st.assessments or [],
                key=lambda a: (a.created_at or datetime.min.replace(tzinfo=timezone.utc), a.id or 0),
            )
            for idx, a in enumerate(sorted_asc, start=1):
                if not a.sequence_number:
                    a.sequence_number = idx
                    dirty = True
                if not a.period_label:
                    dt_str = a.created_at.strftime("%d %b %Y") if a.created_at else ""
                    a.period_label = f"Asesmen Ke-{idx}" + (f" ({dt_str})" if dt_str else "")
                    dirty = True
                if not a.delta_status:
                    a.delta_status = "Asesmen Awal" if idx == 1 else "Stabil"
                    dirty = True

            if sorted_asc and not st.next_assessment_date:
                last_dt = sorted_asc[-1].created_at.date() if sorted_asc[-1].created_at else date.today()
                st.next_assessment_date = last_dt + timedelta(days=st.assessment_interval_days or 30)
                dirty = True

        if dirty:
            db.commit()


def _preload_ai_background():
    try:
        get_dl_models()
        print("Motorik AI models preloaded successfully.")
    except Exception as e:
        print(f"Warning: Could not preload Motorik AI models on startup: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        ensure_classroom_schema()
        print("Database tables verified/created successfully.")
    except Exception as e:
        print(f"Warning: Could not connect to database on startup: {e}")
    threading.Thread(target=_preload_ai_background, daemon=True).start()
    yield


DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://lab1.trisakti.ac.id",
]


def parse_cors_origins(raw: str) -> list[str]:
    origins: list[str] = []
    for part in (raw or "").split(","):
        cleaned = part.strip().rstrip("/")
        if cleaned and cleaned != "*" and cleaned not in origins:
            origins.append(cleaned)
    return origins


ALLOWED_CORS_ORIGINS = parse_cors_origins(os.getenv("CORS_ORIGINS", "")) or list(DEFAULT_CORS_ORIGINS)


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/graphelp/uploads", StaticFiles(directory=UPLOAD_DIR), name="graphelp_uploads")

for _router in (
    auth.router,
    classes.router,
    students.router,
    assessments.router,
    parent.router,
    legacy.router,
):
    app.include_router(_router)
    app.include_router(_router, prefix="/graphelp")


# ==========================================
# Frontend React SPA Static Serving
# ==========================================
FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))


def _safe_spa_response(full_path: str):
    dist_real = os.path.realpath(FRONTEND_DIST)
    target = os.path.realpath(os.path.join(dist_real, full_path))
    try:
        inside_dist = os.path.commonpath([dist_real, target]) == dist_real
    except ValueError:
        inside_dist = False

    if inside_dist and os.path.isfile(target):
        return FileResponse(target)

    index_file = os.path.join(dist_real, "index.html")
    if os.path.isfile(index_file):
        return FileResponse(index_file)
    return {"error": "Frontend build not found"}


if os.path.isdir(FRONTEND_DIST):
    assets_dir = os.path.join(FRONTEND_DIST, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/graphelp/assets", StaticFiles(directory=assets_dir), name="graphelp_assets")
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/graphelp/{full_path:path}")
    async def serve_graphelp_spa(full_path: str):
        return _safe_spa_response(full_path)

    @app.get("/{full_path:path}")
    async def serve_root_spa(full_path: str):
        return _safe_spa_response(full_path)

    @app.get("/graphelp")
    @app.get("/graphelp/")
    @app.get("/")
    async def serve_root_index():
        index_file = os.path.join(FRONTEND_DIST, "index.html")
        if os.path.isfile(index_file):
            return FileResponse(index_file)
        return {"message": "Graphelp API is running"}
