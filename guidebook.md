# Guidebook Graphelp

Panduan resmi penggunaan pengguna (Guru & Orang Tua) serta referensi teknis aplikasi **Graphelp** untuk pemantauan perkembangan kemampuan motorik halus anak PAUD (24–96 bulan).

> **Catatan:** Hasil penilaian yang dihasilkan sistem merupakan keluaran model AI sebagai alat bantu skrining awal dan informasi pendukung pembelajaran, bukan pengganti diagnosis klinis atau psikologis profesional.

---

# BAGIAN 1 — PANDUAN PENGGUNA

## 1.1 Pengantar

Graphelp adalah aplikasi web berbasis kecerdasan buatan untuk memantau perkembangan **kemampuan motorik halus anak PAUD** melalui lembar kerja menulis dan menggambar. Terdapat dua peran pengguna utama:

| Peran | Pilihan saat daftar | Menu Utama |
|---|---|---|
| **Guru** | tombol **Guru** | Beranda, Analisis, Siswa |
| **Orang Tua / Publik** | tombol **Publik** | Beranda, Analisis, Monitoring |

Bahasa antarmuka dapat diganti kapan saja antara **Bahasa Indonesia** dan **Bahasa Inggris** melalui pemilih bahasa di bagian header/profil. Pada menu profil di kanan atas juga terdapat sapaan pengguna dan tombol **Keluar**.

[SCREENSHOT: header_menu_profil]

---

## 1.2 Membuat Akun (Registrasi dengan OTP)

1. Buka halaman **Masuk**, lalu klik tautan **Daftar disini**.
2. Pilih peran akun dengan menekan tombol **Publik** (untuk Orang Tua) atau **Guru**.
3. Lengkapi kolom formulir:
   - **Username**
   - **Email**
   - Khusus peran **Guru**, lengkapi tiga kolom tambahan: **Nama Sekolah**, **Email Sekolah**, dan **Nomor Pengajar / NUPTK / NIP**.
   - **Password** dan **Konfirmasi Password** (keduanya harus sama).
4. Klik tombol **Daftar**. Sistem mengirimkan kode OTP 6 digit ke email yang didaftarkan (berlaku selama **10 menit**, maksimal **5 kali percobaan**).
5. Pada halaman **Verifikasi OTP**, masukkan 6 digit kode OTP lalu konfirmasi.
6. Setelah berhasil, muncul notifikasi registrasi berhasil dan Anda diarahkan ke halaman **Masuk**.

[SCREENSHOT: halaman_register_publik]
[SCREENSHOT: halaman_register_guru]
[SCREENSHOT: halaman_verifikasi_otp]

---

## 1.3 Masuk dan Keluar

1. Buka halaman **Masuk**.
2. Isi **Username** dan **Password** (gunakan ikon mata untuk menampilkan/menyembunyikan sandi).
3. Klik **Masuk**. Setelah berhasil, Anda diarahkan ke **Beranda**.
4. Untuk keluar, klik menu profil di pojok kanan atas lalu pilih **Keluar**.
5. Apabila sesi token login telah berakhir (kedaluwarsa), sistem otomatis mengarahkan kembali ke halaman **Masuk**.

[SCREENSHOT: halaman_login]

---

## 1.4 Lupa Password

1. Di halaman **Masuk**, klik **Lupa Password?**.
2. Masukkan alamat **email** akun yang terdaftar lalu klik **Kirim OTP**.
3. Masukkan 6 digit kode OTP yang diterima di email pada halaman **Verifikasi OTP**.
4. Masukkan **Password** baru dan **Konfirmasi Password** baru, lalu simpan.
5. Setelah berhasil diperbarui, masuk kembali menggunakan password baru.

[SCREENSHOT: halaman_lupa_password]
[SCREENSHOT: halaman_reset_password]

---

## 1.5 Beranda & Analisis Cepat

- **Beranda (`/`):** Menampilkan penjelasan singkat mengenai Graphelp, teknologi penilaian motorik halus, panduan pengambilan foto/tulisan yang baik, serta visi dan misi aplikasi.
- **Analisis Cepat (`/analyze`):** Memungkinkan pengujian lembar kerja secara langsung menggunakan 3 metode input (**Unggah Foto**, **Menulis Manual di Kanvas**, atau **Pindai Kamera**) dengan mengisi usia anak (24–96 bulan).

[SCREENSHOT: halaman_beranda]

---

## 1.6 Panduan untuk GURU

### A. Kelola Kelas (Menu **Siswa** → Halaman "Kelas Saya")

1. **Membuat kelas baru:** Klik **+ Buat Kelas Baru**, isi **Nama Kelas** (contoh: `TK A`) dan **Tahun Ajaran** (contoh: `2026/2027`), lalu simpan.
2. **Mengubah atau menghapus kelas:** Gunakan ikon **Edit** atau **Hapus** pada kartu kelas. Menghapus kelas akan menghapus seluruh siswa beserta riwayat penilaian di dalam kelas tersebut secara permanen.
3. **Informasi kartu & pengingat:** Setiap kartu menampilkan tahun ajaran, jumlah siswa, dan lencana jumlah siswa yang perlu dinilai ulang. Jika ada siswa yang sudah mendekati atau melewati jadwal evaluasi, banner **Pengingat Evaluasi Berkala** otomatis muncul di bagian atas halaman.

[SCREENSHOT: halaman_kelas_saya]
[SCREENSHOT: modal_buat_kelas_baru]

### B. Kelola Siswa (Halaman Detail Kelas)

1. Klik salah satu kartu kelas untuk membuka daftar siswa.
2. Klik **+ Tambah Siswa**, lalu isi **Nama Lengkap Siswa**, **Nomor Absen** (angka positif minimal 1), **Jenis Kelamin** (`L` / `P`), dan **Tanggal Lahir** (tidak boleh di masa depan). Usia anak dalam bulan dihitung otomatis.
3. Setiap siswa otomatis mendapatkan **Kode Anak Unik (`GRH-XXXXXX`)**. Klik tombol **Salin** untuk membagikan kode tersebut kepada orang tua siswa.
4. Gunakan kotak pencarian untuk mencari nama siswa, ikon **Edit/Hapus** untuk memperbarui data siswa, tombol **Mulai Penilaian / Penilaian Ulang** untuk menilai lembar kerja, dan tombol **Grafik & Riwayat** untuk membuka laporan perkembangan lengkap.

[SCREENSHOT: halaman_detail_kelas_daftar_siswa]
[SCREENSHOT: modal_tambah_siswa_baru]

### C. Melakukan Penilaian Motorik Halus (Unggah Foto & Kanvas / Drawing Tablet)

1. Klik **Mulai Penilaian** atau **Penilaian Ulang** pada siswa (usia siswa harus berada dalam rentang PAUD **24–96 bulan**).
2. Pilih metode masukan lembar kerja:
   - **Unggah Foto:** Pilih atau seret foto lembar kerja berformat **JPG, JPEG, PNG, atau WEBP** (ukuran maksimal **5 MB**).
   - **Tulis Langsung di Kanvas:** Anak dapat menulis atau menggambar langsung pada area kanvas menggunakan mouse, layar sentuh, atau **drawing tablet / pena stylus** (seperti XP-Pen). Tersedia pilihan pena, penghapus, pengatur ketebalan garis, dan tombol bersihkan kanvas.
3. Isi **Catatan Observasi Guru (Opsional)** bila diperlukan (komposisi tulisan/gambar/coretan dideteksi otomatis oleh sistem).
4. Klik **Proses Penilaian**.
5. Sistem menampilkan hasil penilaian yang mencakup:
   - Kategori capaian (**BB** — *Belum Berkembang*, **MB** — *Mulai Berkembang*, **BSH** — *Berkembang Sesuai Harapan*, **BSB** — *Berkembang Sangat Baik*).
   - Kesimpulan kesesuaian usia (*Sesuai Usia* / *Belum Sesuai*) beserta **Tingkat Keyakinan AI**.
   - Rincian 4 indikator motorik halus (*Stabilitas Goresan & Genggaman*, *Kontrol Tekanan*, *Koordinasi & Proporsi Geometris*, *Kontinuitas Garis*).
   - **Alasan Penilaian**, **Rekomendasi Stimulasi**, dan tanggal **Pengingat Penilaian Berikutnya** (otomatis dijadwalkan ulang sesuai siklus, bawaan +30 hari).

[SCREENSHOT: modal_penilaian_motorik_halus]
[SCREENSHOT: modal_hasil_penilaian_motorik_halus]

### D. Grafik Perkembangan, Jadwal Pengingat, & Cetak PDF

Pada halaman **Laporan Berkala Siswa** (`/student/:classId/siswa/:studentId`), guru dapat:
- Melihat **Profil Siswa**, total periode penilaian, status perkembangan terakhir (*Asesmen Awal*, *Meningkat*, *Stabil*, atau *Menurun*), dan menyalin **Kode Anak**.
- Mengatur **Tanggal Penilaian Berikutnya** serta **Interval Siklus Evaluasi (1–365 hari)** lewat tombol **Atur Jadwal**.
- Melihat **Grafik Perkembangan Motorik Halus** (*time-series* mode Garis atau Batang) serta tabel perbandingan 4 indikator klinis antarperiode.
- Memilih periode asesmen tertentu untuk meninjau foto lembar kerja, rincian indikator, dan menekan tombol **Cetak / Unduh PDF** untuk menghasilkan laporan resmi.

[SCREENSHOT: halaman_laporan_berkala_siswa]
[SCREENSHOT: grafik_perkembangan_motorik_halus]

---

## 1.7 Panduan untuk ORANG TUA / AKUN PUBLIK (Menu **Monitoring**)

1. Masuk menggunakan akun dengan peran **Publik**, lalu buka menu **Monitoring** (`/my-children`).
2. Klik **+ Masukkan Kode Anak**, isi **Kode Anak Unik (`GRH-XXXXXX`)** yang diberikan oleh guru kelas, dan pilih hubungan dengan anak (*Orang Tua*, *Ayah*, *Ibu*, atau *Wali*).
3. Klik **Hubungkan Anak**. Satu akun orang tua dapat menautkan dan memantau **lebih dari satu anak**.
4. Klik **Lihat Laporan** pada kartu anak untuk membuka halaman perkembangan anak (`/my-children/:studentId`), melihat grafik perkembangan bulanan, riwayat hasil penilaian tiap periode, rekomendasi stimulasi di rumah, serta mengunduh laporan PDF.
5. Jika ingin melepas tautan anak dari akun, klik ikon **Putuskan Koneksi Anak** pada kartu anak (data penilaian siswa di sekolah tetap aman dan dapat dihubungkan kembali kapan saja).

[SCREENSHOT: halaman_monitoring_daftar_anak]
[SCREENSHOT: halaman_laporan_perkembangan_anak]

---

# BAGIAN 2 — REFERENSI TEKNIS & INSTALASI

## 2.1 Arsitektur Ringkas

```mermaid
flowchart LR
    U[Browser Pengguna] --> FE["Frontend React 19 + Vite 8<br/>React Router 7, react-i18next"]
    FE -- "REST + Bearer JWT" --> BE["Backend FastAPI Modular<br/>main.py, auth.py, routers/, services/"]
    BE --> DB[("SQLite (Lokal) /<br/>MySQL (Server VPS)")]
    BE --> ML["predict_motorik.py<br/>OpenCV ROI + PyTorch pure_dl<br/>(MobileNetV2 5-Fold + MLP)"]
    BE --> UP[["backend/uploads/handwriting"]]
    BE -- "SMTP SSL 465" --> MAIL[Gmail SMTP]
```

- **Autentikasi & Otorisasi:** Menggunakan JWT (`HS256`, masa berlaku bawaan 24 jam) melalui `authFetch` di `frontend/src/config/api.js`. Endpoint guru dilindungi `GuruDep` (`require_role("guru")`) serta pemeriksaan kepemilikan `get_owned_class` dan `get_owned_student`.
- **Model AI Motorik Halus (`predict_motorik.py`):** Menggunakan pipeline hybrid 2 tahap di `backend/ml_models/pure_dl/` — segmentasi area goresan OpenCV + klasifikasi goresan **MobileNetV2 Grayscale (5-Fold)** pada Tahap 1, dilanjutkan **ExtraTrees 4 Fitur (`ExtraTreesRegressor` & `ExtraTreesClassifier`)** pada Tahap 2 untuk menghasilkan skor 4 indikator motorik (`BB`/`MB`/`BSH`/`BSB`) serta status kesesuaian usia tanpa perlu memilih jenis lembar kerja secara manual.
- **Database:** Mendukung **SQLite** untuk pengembangan lokal (`PRAGMA foreign_keys=ON`) dan **MySQL** via `pymysql` untuk produksi di server VPS (`charset=utf8mb4`, `pool_pre_ping=True`, `pool_recycle=240`). Skema diverifikasi secara non-destruktif saat startup oleh `ensure_classroom_schema()`.
- **Dual Prefix & SPA Serving:** Seluruh router API dan aset statis dilayani baik pada `/` maupun `/graphelp` untuk kompatibilitas penuh di localhost dan reverse proxy server kampus.

---

## 2.2 Struktur Proyek Utama

```text
Graphelp/
├── backend/
│   ├── app/
│   │   ├── main.py                        # Entry point FastAPI, migrasi skema aman, SPA serving
│   │   ├── auth.py                        # JWT, hashing password, endpoint login/register/OTP
│   │   ├── database.py                    # Engine SQLAlchemy (SQLite lokal & MySQL produksi)
│   │   ├── dependencies.py                # Dependency injection auth, role guru, ownership check
│   │   ├── models.py                      # 7 model tabel ORM SQLAlchemy (utf8mb4)
│   │   ├── schemas.py                     # Skema validasi Pydantic v2
│   │   ├── utils.py                       # Generator OTP kriptografis (TTL 10m, maks 5x) & SMTP
│   │   ├── predict_motorik.py             # Inferensi AI motorik halus (OpenCV + PyTorch pure_dl)
│   │   ├── routers/                       # Endpoint modular: classes, students, assessments, parent, legacy
│   │   └── services/assessment_service.py # Validasi gambar Pillow, kode GRH-XXXXXX, delta & pengingat
│   ├── ml_models/pure_dl/                 # Bobot MobileNetV2 5-Fold, MLP Tahap 2, & scaler JSON
│   ├── tests/                             # Pengujian otomatis pytest
│   ├── uploads/handwriting/               # Penyimpanan citra lembar kerja
│   └── .env                               # Konfigurasi environment (tidak di-commit)
├── frontend/
│   └── src/
│       ├── Auth/                          # Halaman Login, Register, Verifikasi OTP, Lupa/Reset Password
│       ├── pages/                         # homepage, ClassListPage, ClassDetailPage, StudentProgressPage,
│       │                                  # ParentChildrenPage, ParentChildProgressPage, analyzepage, resultspage
│       ├── components/                    # Layout, Header, Navbar, Footer, HandwritingCanvas, Toast,
│       │                                  # StudentProgressView, AssessmentResult, LanguageSwitcher
│       ├── config/api.js                  # Base URL dinamis (getApiUrl) & wrapper authFetch
│       ├── i18n/                          # Terjemahan id.json & en.json
│       ├── style/                         # Design tokens & stylesheet Academic Clean Navy-Teal
│       └── utils/printAssessment.js       # Cetak/unduh laporan PDF
├── requirements.txt
└── package.json
```

---

## 2.3 Variabel Environment (`backend/.env`)

| Variabel | Fungsi | Keterangan |
|---|---|---|
| `DATABASE_URL` | URL koneksi database SQLAlchemy | **Lokal:** kosongkan atau `sqlite:///./graphelp.db`. **Server VPS (MySQL):** `mysql+pymysql://<user>:<password>@<host>:<port>/<nama_db>`. |
| `SMTP_EMAIL` | Alamat Gmail pengirim OTP | Wajib untuk registrasi & lupa password. |
| `SMTP_PASSWORD` | App Password Gmail | Wajib untuk autentikasi SMTP SSL port 465. |
| `JWT_SECRET_KEY` | Kunci tanda tangan token JWT | Wajib diisi nilai acak yang kuat di server produksi. |
| `JWT_ALGORITHM` | Algoritma JWT | Bawaan: `HS256`. |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Masa berlaku token login (menit) | Bawaan: `1440` (24 jam). |

---

## 2.4 Instalasi & Menjalankan Secara Lokal

```powershell
# 1. Buat virtual environment & instal paket backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Instal paket Node.js (butuh Node.js 20+ untuk Vite 8)
npm install
cd frontend
npm install
cd ..

# 3. Buat file backend/.env sesuai tabel di bagian 2.3, lalu jalankan:
npm run dev
```

- Frontend berjalan di `http://localhost:5173`.
- Backend berjalan di `http://localhost:8000` (Swagger UI: `http://localhost:8000/docs`).

---

## 2.5 Deployment di Server VPS (MySQL)

1. Pastikan `backend/.env` di VPS memakai `DATABASE_URL=mysql+pymysql://<user>:<password>@127.0.0.1:3306/<nama_db>` dan `JWT_SECRET_KEY` produksi.
2. Build frontend menggunakan Node.js 20+ (`cd frontend && npm run build`) sehingga menghasilkan folder `frontend/dist/` (unggah `frontend/dist/` via SCP jika server VPS memiliki Node.js < 20).
3. Aktifkan `.venv` di VPS, pasang dependensi (`pip install -r requirements.txt`), lalu jalankan/restart service FastAPI (misal melalui `/home/graphelp/restart_app.sh` pada port `3000`).

---

## 2.6 Pemecahan Masalah Cepat (Troubleshooting)

| Gejala | Penyebab Umum | Solusi |
|---|---|---|
| OTP gagal terkirim | `SMTP_EMAIL` / `SMTP_PASSWORD` belum diisi atau bukan App Password Gmail | Gunakan App Password Gmail 16 karakter di `backend/.env`. |
| Kode OTP ditolak | Kode melewati batas waktu 10 menit atau salah input >= 5 kali | Kirim ulang kode OTP baru. |
| Halaman guru menolak akses (`403`) | Akun terdaftar sebagai peran `public` | Masuk menggunakan akun dengan peran **Guru**. |
| Asesmen siswa ditolak (`400`) | Usia siswa di luar 24–96 bulan atau berkas bukan gambar valid <= 5 MB | Cek tanggal lahir siswa dan gunakan foto JPG/JPEG/PNG/WEBP <= 5 MB. |
| Drawing tablet macet / muncul lingkaran tahan klik saat menulis di kanvas | Fitur *Windows Ink* pada driver tablet memicu gestur tahan klik browser | Matikan (*uncheck*) opsi **Windows Ink** di aplikasi pengaturan driver drawing tablet. |
