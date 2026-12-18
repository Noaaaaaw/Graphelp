# Graphelp

Graphelp adalah aplikasi web berbasis kecerdasan buatan untuk **memantau dan menilai perkembangan motorik halus anak usia PAUD (24–96 bulan)** berdasarkan citra lembar kerja menulis dan menggambar. Guru mengelola kelas dan siswa, mengunggah foto atau menggunakan kanvas tulis langsung (mendukung *drawing tablet* / pena stylus), lalu sistem memprediksi capaian motorik halus anak. Orang tua dapat memantau perkembangan anaknya secara berkala menggunakan Kode Anak unik.

> Hasil penilaian yang ditampilkan merupakan keluaran model AI sebagai informasi pendukung skrining awal, bukan pengganti diagnosis klinis atau profesional.

---

## Fitur Utama

- **Autentikasi & Keamanan Akun:** Registrasi dan reset password dengan verifikasi OTP email kriptografis (berlaku 10 menit, maks 5 percobaan), login JWT Bearer (`HS256`), serta pemisahan peran **Guru** (`guru`) dan **Orang Tua / Publik** (`public`).
- **Manajemen Kelas & Siswa (Guru):** Kelola kelas per tahun ajaran, kelola data siswa (usia bulan dihitung otomatis), dan pembuatan Kode Anak unik (`GRH-XXXXXX`) otomatis untuk orang tua.
- **Asesmen Motorik Halus Multi-Input:** Mendukung **Unggah Foto** (`JPG`/`JPEG`/`PNG`/`WEBP`, maks 5 MB) maupun **Tulis Langsung di Kanvas** (`HandwritingCanvas.jsx` — mendukung mouse, layar sentuh, dan *drawing tablet* seperti XP-Pen), dilengkapi deteksi jenis goresan otomatis dan catatan observasi guru.
- **Hasil & Grafik Perkembangan Berkala:** Kategori capaian PAUD (**BB / MB / BSH / BSB**), skor 4 indikator motorik halus, status perkembangan antarperiode (*Asesmen Awal*, *Meningkat*, *Stabil*, *Menurun*), grafik *time-series* (garis & batang), pengingat evaluasi otomatis (siklus bawaan 30 hari, dapat diatur 1–365 hari), serta cetak/unduh laporan **PDF**.
- **Portal Pemantauan Orang Tua:** Klaim satu atau lebih anak menggunakan Kode Anak (`GRH-XXXXXX`), pantau grafik perkembangan bulanan, lihat saran stimulasi di rumah, dan cetak laporan PDF.
- **Dwibahasa:** Mendukung Bahasa Indonesia dan Bahasa Inggris (`react-i18next`).

---

## Teknologi

| Bagian | Teknologi |
|---|---|
| **Frontend** | React 19, Vite 8, React Router 7, `react-i18next` (ID / EN) |
| **Backend** | FastAPI (modular `routers/` & `services/`), Uvicorn, SQLAlchemy 2.0, Pydantic v2 |
| **Sistem Cerdas (AI)** | OpenCV (deteksi ROI goresan) + Hybrid `pure_dl` (Ensemble PyTorch MobileNetV2 Grayscale 5-Fold Tahap 1 + ExtraTrees 4 Fitur `joblib` Tahap 2) |
| **Database** | **SQLite** (pengembangan lokal) & **MySQL** via `pymysql` (`utf8mb4`, produksi server VPS) |
| **Autentikasi & Email** | JWT Bearer (`PyJWT`), `Passlib` (`pbkdf2_sha256` / `bcrypt`), Gmail SMTP SSL (port 465) |

---

## Struktur Proyek

```text
Graphelp/
├── backend/
│   ├── app/
│   │   ├── main.py                        # Entry point FastAPI, migrasi skema non-destruktif, SPA serving
│   │   ├── auth.py                        # JWT, hashing password, endpoint login/register/OTP
│   │   ├── database.py                    # Engine SQLAlchemy (SQLite lokal & MySQL VPS)
│   │   ├── dependencies.py                # Dependency injection auth, RBAC guru, & ownership check
│   │   ├── models.py                      # 7 tabel ORM SQLAlchemy
│   │   ├── schemas.py                     # Validasi input/output Pydantic v2
│   │   ├── utils.py                       # Generator OTP kriptografis & pengirim email SMTP
│   │   ├── predict_motorik.py             # Pipeline AI motorik halus 2 tahap (OpenCV + PyTorch)
│   │   ├── routers/                       # classes, students, assessments, parent, legacy
│   │   └── services/assessment_service.py # Validasi gambar, kode GRH-XXXXXX, delta_status, pengingat
│   ├── ml_models/pure_dl/                 # Bobot MobileNetV2 5-Fold & MLP Tahap 2
│   ├── tests/                             # Unit & integration test (pytest)
│   └── uploads/handwriting/               # Penyimpanan foto lembar kerja (dibuat otomatis)
├── frontend/src/
│   ├── Auth/                              # Halaman Login, Register, OTP, Lupa & Reset Password
│   ├── pages/                             # Halaman Kelas, Siswa, Progres, Portal Orang Tua, Analisis
│   ├── components/                        # Layout, Header, Navbar, HandwritingCanvas, Toast, Grafik
│   ├── config/api.js                      # Base URL API dinamis & helper authFetch
│   ├── i18n/                              # Kamus bahasa id.json & en.json
│   ├── style/                             # Stylesheet & design tokens Academic Clean Navy-Teal
│   └── utils/printAssessment.js           # Utilitas cetak laporan PDF
├── ARCHITECTURE.md                        # Dokumentasi arsitektur & skema database
├── FEATURES.md                            # Daftar lengkap fitur sistem
├── GUIDE.md                               # Panduan instalasi developer & deployment VPS
├── guidebook.md                           # Buku panduan pengguna (Guru & Orang Tua) & teknis
├── requirements.txt
└── package.json
```

---

## Memulai Cepat (Development Lokal)

1. **Siapkan environment Python & paket Node.js (membutuhkan Node.js 20+):**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

   npm install
   cd frontend
   npm install
   cd ..
   ```

2. **Buat file `backend/.env`:**
   ```env
   DATABASE_URL=sqlite:///./graphelp.db
   SMTP_EMAIL=email_anda@gmail.com
   SMTP_PASSWORD=app_password_gmail
   JWT_SECRET_KEY=isi_secret_key_acak_minimal_32_karakter
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
   ```
   *(Untuk server produksi/VPS dengan **MySQL**, gunakan `DATABASE_URL=mysql+pymysql://<user>:<password>@127.0.0.1:3306/<nama_db>`.)*

3. **Jalankan aplikasi:**
   ```powershell
   npm run dev
   ```
   - Frontend: `http://localhost:5173`
   - Backend API & Swagger UI: `http://localhost:8000/docs`

---

## Dokumentasi Lengkap

- **[ARCHITECTURE.md](./ARCHITECTURE.md)** — Detail arsitektur modular, alur pipeline AI 2 tahap (`pure_dl`), dan ERD 7 tabel database.
- **[FEATURES.md](./FEATURES.md)** — Daftar fitur lengkap per peran pengguna dan metode input.
- **[GUIDE.md](./GUIDE.md)** — Panduan instalasi lokal, pengujian `pytest`, dan deployment produksi MySQL di server VPS.
- **[guidebook.md](./guidebook.md)** — Panduan pemakaian aplikasi langkah demi langkah untuk Guru dan Orang Tua.
