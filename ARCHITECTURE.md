# Arsitektur Sistem Graphelp

Dokumen ini menjelaskan arsitektur aktual **Graphelp** — aplikasi web berbasis kecerdasan buatan untuk pemantauan dan penilaian perkembangan motorik halus anak usia PAUD (24–96 bulan) melalui citra lembar kerja menulis dan menggambar.

---

## 1. Gambaran Umum Arsitektur

Graphelp menerapkan arsitektur **client-server modular** berbasis web:

- **Frontend (SPA React 19 + Vite 8):** Mengelola antarmuka pengguna dua bahasa (Indonesia & Inggris), navigasi berbasis peran (*Guru* dan *Orang Tua/Publik*), input lembar kerja (unggah berkas gambar, tulis langsung di kanvas interaktif termasuk dukungan *drawing tablet*/stylus, serta pindai kamera), visualisasi grafik perkembangan berkala (*time-series*), dan pencetakan laporan PDF.
- **Backend (FastAPI + SQLAlchemy 2.0):** Menyediakan REST API yang terorganisasi ke dalam layer `routers/`, `services/`, dan `dependencies.py`. Backend menangani autentikasi JWT + OTP email, kontrol akses berbasis peran (RBAC) dan pemeriksaan kepemilikan data (*ownership check*), validasi berkas gambar, pemanggilan model AI motorik halus, serta migrasi skema database non-destruktif saat startup.
- **Database (SQLite Lokal & MySQL Server VPS):** Menggunakan **SQLite** (`backend/graphelp.db` dengan `PRAGMA foreign_keys=ON`) untuk pengembangan lokal, dan **MySQL** (melalui driver `pymysql` dengan `charset=utf8mb4`, `pool_pre_ping=True`, dan `pool_recycle=240`) untuk deployment produksi di server VPS.
- **Komponen Sistem Cerdas (`predict_motorik.py` — Pipeline Hybrid 2 Tahap `pure_dl`):** Menggabungkan segmentasi area goresan berbasis OpenCV dengan ensemble **MobileNetV2 Grayscale (5-Fold)** pada Tahap 1 dan **ExtraTrees (ExtraTreesRegressor & ExtraTreesClassifier 4 Fitur)** pada Tahap 2 untuk menilai 4 indikator motorik halus ke dalam kategori **BB, MB, BSH, BSB** beserta kesimpulan kesesuaian usia.

Seluruh endpoint API dan aset statis didaftarkan pada root (`/`) sekaligus prefix `/graphelp` agar aplikasi dapat berjalan langsung di localhost maupun di balik reverse proxy sub-path kampus (`/graphelp/`).

---

## 2. Diagram Arsitektur

```mermaid
flowchart LR
    subgraph Client["Browser Pengguna (Guru / Orang Tua)"]
        FE["React 19 + Vite 8 SPA<br/>React Router 7 + i18next"]
        CANVAS["HandwritingCanvas<br/>(Mouse / Touch / Drawing Tablet)"]
        API_CFG["config/api.js<br/>(getApiUrl & authFetch JWT)"]
        FE --> CANVAS
        FE --> API_CFG
    end

    subgraph Server["FastAPI Backend (backend/app/)"]
        MAIN["main.py<br/>Lifespan, CORS, Static & SPA Serving"]
        AUTH["auth.py & dependencies.py<br/>JWT HS256, RBAC & Ownership"]
        ROUTERS["routers/<br/>classes, students, assessments, parent, legacy"]
        SVC["services/assessment_service.py<br/>Validasi Gambar, Kode GRH-XXXXXX,<br/>Delta Status & Pengingat"]
        PRED["predict_motorik.py<br/>OpenCV ROI + PyTorch pure_dl"]
        UTIL["utils.py<br/>OTP Kriptografis & SMTP"]

        MAIN --> AUTH
        MAIN --> ROUTERS
        ROUTERS --> AUTH
        ROUTERS --> SVC
        SVC --> PRED
        ROUTERS --> PRED
        AUTH --> UTIL
    end

    DB[("Database SQLAlchemy<br/>SQLite (Lokal) / MySQL (VPS)")]
    MODELS[["ml_models/pure_dl/<br/>MobileNetV2 5-Fold + MLP Tahap 2"]]
    UPLOADS[["backend/uploads/handwriting/<br/>Penyimpanan Citra Lembar Kerja"]]
    SMTP["Gmail SMTP SSL<br/>Port 465"]

    API_CFG -- "HTTP/JSON & Multipart FormData<br/>Authorization: Bearer <JWT>" --> MAIN
    ROUTERS --> DB
    AUTH --> DB
    SVC --> UPLOADS
    PRED --> MODELS
    UTIL --> SMTP
```

---

## 3. Struktur Modul Backend (`backend/app/`)

| File / Modul | Tanggung Jawab Utama |
|---|---|
| `main.py` | Inisialisasi aplikasi FastAPI, konfigurasi CORS, migrasi skema non-destruktif (`ensure_classroom_schema()`), mounting direktori `/uploads`, registrasi seluruh router pada `/` dan `/graphelp`, serta penyajian statis build React (`frontend/dist`) dengan proteksi *path traversal* (`_safe_spa_response`). |
| `database.py` | Pembuatan `engine` dan `SessionLocal` SQLAlchemy. Otomatis mengaktifkan `PRAGMA foreign_keys=ON` pada SQLite lokal, atau mengaktifkan connection pooling (`pool_pre_ping=True`, `pool_recycle=240`, `pool_size=10`, `max_overflow=5`, `charset=utf8mb4`) saat `DATABASE_URL` menggunakan skema `mysql+pymysql://`. |
| `models.py` | Definisi 7 tabel ORM SQLAlchemy (`users`, `classes`, `students`, `assessments`, `parent_students`, `analysis_sessions`, `student_analysis_results`) dengan panjang `String(N)` eksplisit, `utf8mb4_unicode_ci` untuk MySQL, relasi `cascade="all, delete-orphan"`, dan composite index. |
| `schemas.py` | Skema validasi request dan serialisasi response berbasis Pydantic v2 (`Field`, `EmailStr`, `field_validator`). |
| `dependencies.py` | Dependency injection FastAPI (`DBDep`, `CurrentUserDep`, `GuruDep`) serta verifikasi kepemilikan data kelas (`get_owned_class`) dan siswa (`get_owned_student`) menggunakan eager loading (`selectinload` / `joinedload`) untuk mencegah N+1 query. |
| `auth.py` | Endpoint autentikasi (`/send-otp-register`, `/register-with-otp`, `/login`, `/forgot-password/send-otp`, `/forgot-password/reset`), pembuatan/verifikasi token JWT (`HS256`), hashing password (`pbkdf2_sha256` & `bcrypt`), dan `require_role()`. |
| `utils.py` | Pembuatan OTP 6 digit kriptografis (`secrets.randbelow`), penyimpanan OTP sementara dengan masa berlaku 10 menit (`OTP_EXPIRY_SECONDS = 600`), batas maksimal 5 percobaan (`OTP_MAX_ATTEMPTS = 5`), perbandingan waktu-konstan (`secrets.compare_digest`), dan pengiriman email via SMTP SSL Gmail. |
| `routers/classes.py` | CRUD kelas milik guru (`GET/POST /classes`, `PUT/DELETE /classes/{class_id}`) dan ringkasan pengingat evaluasi berkala (`GET /reminders`). |
| `routers/students.py` | CRUD siswa dalam kelas (`GET/POST /classes/{class_id}/students`, `PUT/DELETE /students/{student_id}`), pengaturan siklus jadwal asesmen (`PUT /students/{student_id}/schedule`), dan pengambilan laporan progres lengkap (`GET /students/{student_id}/progress`). |
| `routers/assessments.py` | Pembuatan asesmen motorik halus siswa (`POST /students/{student_id}/assessments`), riwayat asesmen per siswa (`GET /students/{student_id}/assessments`), dan analisis batch siswa (`POST /analyze-students`). |
| `routers/parent.py` | Portal orang tua/publik: klaim anak lewat kode undangan `GRH-XXXXXX` (`POST /parent/children/claim`), daftar anak yang dipantau (`GET /parent/children`), detail progres anak (`GET /parent/children/{student_id}/progress`), dan lepas tautan (`DELETE /parent/children/{student_id}`). |
| `routers/legacy.py` | Endpoint analisis cepat satu/banyak gambar (`POST /analyze-handwriting`) yang memanggil `predict_motorik_siswa()` serta riwayat sesi analisis (`GET /analysis-history`, `GET /analysis-history/{session_id}`). |
| `services/assessment_service.py` | Logika domain asesmen: validasi berkas gambar menggunakan Pillow (format JPG/JPEG/PNG/WEBP, maks 5 MB), generator kode unik `GRH-XXXXXX`, perhitungan `delta_status` (*Asesmen Awal*, *Meningkat*, *Stabil*, *Menurun*), status pengingat (*belum_dijadwalkan*, *terjadwal*, *segera*, *jatuh_tempo*), dan perakitan payload grafik *time-series*. |
| `predict_motorik.py` | Modul inferensi AI motorik halus 2 tahap (OpenCV + PyTorch MobileNetV2 5-Fold + MLP Tahap 2). |

---

## 4. Pipeline AI Penilaian Motorik Halus (`predict_motorik.py`)

1. **Pra-pemrosesan Citra & Deteksi Goresan (OpenCV + Pillow):**
   - Membaca gambar input, memperbaiki orientasi EXIF, membatasi dimensi maksimum ke `1200 px`, dan memangkas `15%` area kop atas lembar kerja agar teks judul/identitas tidak ikut terdeteksi sebagai goresan anak.
   - Mengonversi citra ke *grayscale*, menerapkan *Gaussian blur*, *adaptive thresholding*, dan dilasi morfologi untuk menemukan *bounding box* area goresan (*Region of Interest* / ROI).
2. **Tahap 1 — Klasifikasi Jenis Goresan (Ensemble MobileNetV2 5-Fold):**
   - Setiap potongan ROI dinormalisasi ke ukuran `224x224` dan diprediksi oleh 5 model `mobilenetv2_tahap1_gray_fold1..5.pth`.
   - Menghasilkan distribusi proporsi `p_coretan`, `p_gambar`, dan `p_tulisan` pada lembar kerja.
3. **Tahap 2 — Penilaian Indikator & Kesesuaian Usia (ExtraTrees 4 Fitur — `joblib`):**
   - Vektor 4 fitur `[p_coretan, p_gambar, p_tulisan, usia_bulan]` distandardisasi menggunakan `scaler_tahap2_4fitur.joblib` (metadata konfigurasi pada `meta_tahap2_4fitur.json`, tanpa memerlukan input pemilih jenis lembar kerja manual).
   - **`tahap2_et_reg_4fitur.joblib` (`ExtraTreesRegressor`):** Memprediksi skor kontinu `[1.0, 4.0]` untuk 4 indikator klinis motorik halus:
     1. *Stabilitas Goresan dan Genggaman* (`pegangan`)
     2. *Kontrol Tekanan Alat Tulis* (`tekanan`)
     3. *Koordinasi Mata dan Proporsi Geometris* (`koordinasi`)
     4. *Kontinuitas Goresan Garis* (`kelancaran_garis`)
   - Skor dipetakan ke kategori standar PAUD: **BB** (`< 1.5`), **MB** (`< 2.5`), **BSH** (`< 3.5`), dan **BSB** (`>= 3.5`).
   - **`tahap2_et_biner_4fitur.joblib` (`ExtraTreesClassifier`):** Menghasilkan probabilitas kesesuaian perkembangan terhadap usia (**Sesuai Usia [Ya]** atau **Belum Sesuai [Tidak]**) beserta persentase `confidence`, narasi alasan penilaian, dan rekomendasi stimulasi untuk guru/orang tua.

---

## 5. Skema Database & Relasi (`models.py`)

```mermaid
erDiagram
    USERS ||--o{ CLASSES : "memiliki (guru)"
    USERS ||--o{ PARENT_STUDENTS : "memantau (orang tua)"
    USERS ||--o{ ANALYSIS_SESSIONS : "menjalankan"
    CLASSES ||--o{ STUDENTS : "berisi"
    STUDENTS ||--o{ ASSESSMENTS : "memiliki riwayat"
    STUDENTS ||--o{ PARENT_STUDENTS : "ditautkan ke"
    ANALYSIS_SESSIONS ||--o{ STUDENT_ANALYSIS_RESULTS : "menyimpan detail"
```

| Tabel | Fungsi Utama | Relasi & Indeks Penting |
|---|---|---|
| `users` | Menyimpan akun `guru` dan `public` (orang tua), hash password, serta informasi sekolah guru. | `username` (unique), `email` (unique). |
| `classes` | Menyimpan folder kelas yang dibuat oleh guru (`name`, `academic_year`). | FK `user_id -> users.id`; composite index `(user_id, created_at)`. |
| `students` | Menyimpan profil siswa PAUD, `birth_date`, `invitation_code` (`GRH-XXXXXX`), dan jadwal asesmen berikutnya. | FK `class_id -> classes.id`; unique `invitation_code`; composite index `(class_id, absence_number)`. |
| `assessments` | Menyimpan setiap periode hasil asesmen motorik halus siswa (`kategori`, `kesimpulan`, `confidence`, `image_path`, `result_json`, `sequence_number`, `delta_status`, `teacher_notes`). | FK `student_id -> students.id`; composite index `(student_id, created_at)`. |
| `parent_students` | Tabel penghubung *many-to-many* antara akun orang tua dan siswa yang dipantau (`relationship_label`). | FK `parent_id -> users.id`, FK `student_id -> students.id`; unique constraint `(parent_id, student_id)`. |
| `analysis_sessions` & `student_analysis_results` | Menyimpan sesi dan item hasil analisis cepat dari endpoint `/analyze-handwriting`. | FK `user_id -> users.id`, FK `session_id -> analysis_sessions.id`. |

---

## 6. Struktur Modul Frontend (`frontend/src/`)

- **`App.jsx` & `main.jsx`:** Konfigurasi `BrowserRouter` (mendukung `BASE_URL` dinamis untuk `/` maupun `/graphelp/`), `ToastProvider`, dan inisialisasi i18n.
- **`config/api.js`:** Satu sumber konfigurasi URL API (`getApiUrl`) dan wrapper `authFetch` yang otomatis menyisipkan `Authorization: Bearer <token>` serta menangani sesi kedaluwarsa (`HTTP 401`).
- **`Auth/`:** `LoginPage.jsx`, `RegisterPage.jsx`, `VerifyOtpPage.jsx`, `ForgotPasswordPage.jsx`, `VerifyOtpForgotPage.jsx`, `ResetPasswordPage.jsx`.
- **`pages/`:**
  - `homepage.jsx` — Beranda informasi Graphelp dan panduan pengambilan gambar.
  - `ClassListPage.jsx` (`/student`) — Daftar folder kelas guru & banner pengingat evaluasi berkala.
  - `ClassDetailPage.jsx` (`/student/:classId`) — Daftar siswa per kelas, salin kode anak `GRH-XXXXXX`, dan modal asesmen (Unggah Foto / Tulis Langsung di Kanvas).
  - `StudentProgressPage.jsx` (`/student/:classId/siswa/:studentId`) — Profil perkembangan siswa, grafik *time-series* 4 indikator, pengaturan jadwal pengingat, dan cetak laporan PDF.
  - `ParentChildrenPage.jsx` (`/my-children`) — Portal orang tua untuk menautkan kode anak dan memantau daftar anak.
  - `ParentChildProgressPage.jsx` (`/my-children/:studentId`) — Detail grafik perkembangan dan rekomendasi stimulasi anak untuk orang tua.
  - `analyzepage.jsx` (`/analyze`) & `resultspage.jsx` (`/analyze/result`) — Analisis cepat 3 metode input (Unggah Foto, Menulis Manual di Kanvas, Pindai Kamera).
- **`components/`:** `Layout.jsx`, `Header.jsx`, `Navbar.jsx`, `Footer.jsx`, `HandwritingCanvas.jsx` (kanvas berbasis *Pointer Events* + `touch-action: none` untuk mouse, layar sentuh, dan *drawing tablet*), `AssessmentResult.jsx`, `StudentProgressView.jsx`, `LanguageSwitcher.jsx`, `Toast.jsx`, `AuthBackdrop.jsx`.
- **`i18n/` & `style/`:** Kamus dwibahasa (`id.json`, `en.json`) dan token desain *Academic Clean Navy-Teal* (`tokens.css`, `styles.css`, `component.css`, `auth.css`, `studentpage.css`, `assasment.css`, `results.css`).
