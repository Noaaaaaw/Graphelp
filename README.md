# Graphelp

Graphelp adalah aplikasi web untuk **memantau perkembangan kemampuan motorik halus anak PAUD** berdasarkan foto lembar kerja (menulis dan menggambar). Guru mengelola kelas dan siswa, mengunggah lembar kerja, lalu sistem menilai kematangan motorik halus dengan bantuan AI. Orang tua dapat memantau perkembangan anak melalui akun publik. Aplikasi terdiri atas frontend React dan backend FastAPI.

> Hasil penilaian adalah keluaran model sebagai informasi pendukung. Hasil ini bukan diagnosis profesional.

## Fitur

**Akun**
- Registrasi dengan OTP email, login (JWT), lupa dan reset password.
- Dua peran: **Guru** (`guru`) dan **Publik/Orang Tua** (`public`).

**Guru**
- Kelola kelas (nama kelas, tahun ajaran): buat, ubah, hapus.
- Kelola siswa per kelas (nama, nomor absen, tanggal lahir, jenis kelamin). Usia dihitung otomatis dalam bulan.
- Penilaian motorik halus dari foto lembar kerja, dengan catatan observasi guru.
- Hasil berupa kategori BB / MB / BSH / BSB, tingkat keyakinan AI, kesimpulan menulis dan menggambar, indikator klinis, serta rekomendasi stimulasi.
- Penilaian berkala dengan status perkembangan (Meningkat / Stabil / Menurun), grafik time-series, dan cetak laporan PDF.
- Pengingat asesmen ulang (bawaan 30 hari, bisa diatur 1–365 hari).
- Kode Anak unik (`GRH-XXXXXX`) per siswa untuk dibagikan ke orang tua.

**Orang Tua / Publik**
- Menghubungkan satu atau lebih anak dengan Kode Anak dari guru.
- Melihat grafik perkembangan, riwayat penilaian, dan rekomendasi stimulasi.

## Teknologi

| Bagian | Teknologi |
| --- | --- |
| Frontend | React 19, Vite, React Router 7, react-i18next (Indonesia / Inggris) |
| Backend | FastAPI, Uvicorn, SQLAlchemy, Pydantic |
| AI penilaian motorik | OpenCV (4 fitur biomekanik), joblib model (`model_baseline_4_fitur_bagian3.joblib`) |
| Database | SQLite (lokal), PostgreSQL (server, via `psycopg2-binary`) |
| Autentikasi | JWT Bearer, Passlib (`pbkdf2_sha256`/`bcrypt`), OTP SMTP Gmail |

## Arsitektur

```text
Browser
  └─ Frontend React (Vite)
       └─ REST + Bearer JWT ─► Backend FastAPI (app/main.py)
                                 ├─ auth.py            JWT, peran, OTP
                                 ├─ predict_motorik.py OpenCV + model joblib
                                 ├─ SQLAlchemy ─► SQLite / PostgreSQL
                                 ├─ uploads/handwriting (foto lembar kerja)
                                 └─ SMTP Gmail (OTP)
```

- Semua endpoint tersedia di path biasa dan di path berawalan `/graphelp`.
- Jika folder `frontend/dist` ada, FastAPI melayani SPA di `/` dan `/graphelp/`.
- Tabel database dibuat dan dimigrasi otomatis saat backend start.
- Akses dibatasi per kepemilikan: guru hanya mengakses kelas dan siswa miliknya, orang tua hanya mengakses anak yang sudah dihubungkan.

## Struktur Proyek

```text
Graphelp/
├── backend/
│   ├── app/
│   │   ├── main.py             # Endpoint, logika bisnis, migrasi skema, serving SPA
│   │   ├── auth.py             # JWT, peran, OTP
│   │   ├── database.py         # Engine dan sesi SQLAlchemy
│   │   ├── models.py           # Model tabel
│   │   ├── schemas.py          # Validasi Pydantic
│   │   ├── utils.py            # Pembuat dan pengirim OTP email
│   │   ├── predict_motorik.py  # Penilaian motorik halus
│   │   └── predict.py          # Model lama (Enneagram), tidak dipakai alur utama
│   ├── ml_models/              # File model
│   ├── uploads/handwriting/    # Foto yang diunggah (dibuat otomatis)
│   ├── train_and_save_model.py # Skrip pelatihan model
│   └── .env                    # Konfigurasi rahasia (tidak di-commit)
├── frontend/src/
│   ├── pages/                  # Halaman utama (kelas, siswa, laporan, monitoring)
│   ├── Auth/                   # Login, registrasi, OTP, lupa dan reset password
│   ├── components/             # Layout, Header, Navbar, Toast, tampilan hasil
│   ├── config/api.js           # Base URL API dan authFetch
│   ├── i18n/                   # id.json, en.json
│   └── utils/printAssessment.js
├── requirements.txt
├── pyproject.toml
└── package.json                # Skrip `npm run dev`
```

## Prasyarat

- Python 3.13 atau lebih baru.
- Node.js dan npm.
- File model di `backend/ml_models/`: `model_baseline_4_fitur_bagian3.joblib` (dan `best_enneagram_model.pth`, karena `predict.py` memuatnya saat di-import).
- Akun Gmail dengan App Password untuk OTP.
- **Catatan GPU:** `requirements.txt` memakai `torch` CPU-only. Untuk CUDA, pasang PyTorch sesuai panduan di pytorch.org.

## Konfigurasi

Buat `backend/.env`. Jangan pernah meng-commit file ini.

| Variabel | Fungsi | Catatan |
| --- | --- | --- |
| `DATABASE_URL` | URL koneksi SQLAlchemy | Kosong: memakai `backend/graphelp.db` (SQLite). Server: `postgresql://<user>:<password>@<host>:<port>/<db>` |
| `SMTP_EMAIL` | Akun Gmail pengirim OTP | Wajib |
| `SMTP_PASSWORD` | App Password Gmail | Wajib |
| `JWT_SECRET_KEY` | Kunci tanda tangan JWT | **Wajib diganti di production** |
| `JWT_ALGORITHM` | Algoritma JWT | Bawaan `HS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Masa berlaku token | Bawaan `1440` |

Frontend (opsional): `VITE_API_URL` untuk mengganti base URL API. Bawaan: development `http://localhost:8000`, build production `/graphelp`.

## Instalasi

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

npm install
cd frontend
npm install
cd ..
```

> `requirements.txt` belum mencantumkan `opencv-python`, `joblib`, `scikit-learn` dan `PyJWT`. Jika muncul `ModuleNotFoundError`, pasang manual: `pip install opencv-python joblib scikit-learn PyJWT`.

## Menjalankan (Development)

Dari root:

```powershell
npm run dev
```

Backend berjalan di `http://localhost:8000` (dokumentasi API di `/docs`), frontend Vite di `http://localhost:5173`. Bisa juga dijalankan terpisah:

```powershell
# Terminal 1
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload

# Terminal 2
cd frontend
npm run dev
```

## Menjalankan (Production)

1. Isi `backend/.env` (PostgreSQL, `JWT_SECRET_KEY` kuat, SMTP).
2. Build frontend: `cd frontend && npm run build`.
3. Jalankan backend tanpa `--reload`:
   ```powershell
   cd backend
   ..\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
4. Buka `http://<host>:8000/` atau `http://<host>:8000/graphelp/`.

Sebelum go-live:
- Halaman Login, Registrasi, Verifikasi OTP, Lupa Password dan Reset Password masih memakai URL `http://localhost:8000` yang tertulis langsung. Ganti ke `getApiUrl()` di `config/api.js`.
- Batasi CORS (saat ini `allow_origins=["*"]`).
- Pastikan folder `backend/uploads/` bisa ditulis dan file `.db` tidak ikut ter-deploy.

## Endpoint Utama

| Kelompok | Endpoint |
| --- | --- |
| Auth | `POST /send-otp-register`, `/register-with-otp?otp=`, `/login`, `/forgot-password/send-otp`, `/forgot-password/reset` |
| Kelas (guru) | `GET/POST /classes`, `PUT/DELETE /classes/{id}` |
| Siswa (guru) | `GET/POST /classes/{id}/students`, `PUT/DELETE /students/{id}`, `PUT /students/{id}/schedule`, `GET /students/{id}/progress`, `GET /reminders` |
| Asesmen (guru) | `POST/GET /students/{id}/assessments` (field `image`, opsional `teacher_notes`) |
| Orang tua | `POST /parent/children/claim`, `GET /parent/children`, `GET /parent/children/{id}/progress`, `DELETE /parent/children/{id}` |

Aturan penilaian: usia siswa harus 24–96 bulan, format gambar JPG/JPEG/PNG/WEBP, ukuran maksimal 5 MB.

## Panduan Singkat Pengguna

**Guru:** Daftar dengan peran **Guru** (isi Nama Sekolah, Email Sekolah, NUPTK/NIP) dan verifikasi OTP, lalu masuk. Buka menu **Siswa**, klik **+ Buat Kelas Baru**, masuk ke kelas, lalu **+ Tambah Siswa**. Klik **Mulai Penilaian**, unggah foto lembar kerja, lalu **Proses Penilaian**. Gunakan **Grafik & Riwayat** untuk melihat perkembangan dan mengatur jadwal pengingat. Bagikan **Kode Anak** ke orang tua dengan tombol **Salin**.

**Orang Tua:** Daftar dengan peran **Publik** dan masuk. Buka menu **Monitoring**, klik **+ Masukkan Kode Anak**, isi kode dari guru, lalu **Hubungkan Anak**. Klik **Lihat Laporan** untuk melihat perkembangan anak.

## Catatan Implementasi

- Menu **Analisis** (`/analyze`) dan halaman hasilnya masih ada di antarmuka. Menu itu memakai model lama (Enneagram, `predict.py`) dan bukan bagian dari fitur resmi penilaian motorik halus.
- Halaman **Riwayat** (`/history`) menampilkan sesi dari `/analyze-handwriting`. Riwayat penilaian per siswa ada di **Grafik & Riwayat**.
- `pages/StudentPage.jsx` ada di repositori tetapi tidak terdaftar di router.
- OTP disimpan di memori proses, sehingga hilang saat server restart dan belum punya masa kedaluwarsa.
- Typo `graphhelp`/`Graphhelp` masih ada di `pyproject.toml` dan subjek email di `utils.py`. Nama yang benar adalah `Graphelp`.
