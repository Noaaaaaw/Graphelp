# Fitur Sistem Graphelp

Dokumen ini merangkum seluruh fitur yang telah diimplementasikan pada **Graphelp** berdasarkan kode frontend (`frontend/src/`) dan backend (`backend/app/`) terkini.

---

## 1. Ringkasan Status Fitur

| Kelompok | Fitur | Status | Modul Utama |
|---|---|---|---|
| **Autentikasi & Akun** | Registrasi akun (`guru` / `public`) dengan verifikasi OTP email | ✅ Aktif | `auth.py`, `utils.py`, `RegisterPage.jsx`, `VerifyOtpPage.jsx` |
| **Autentikasi & Akun** | Login JWT Bearer (`HS256`) & penanganan sesi kedaluwarsa otomatis | ✅ Aktif | `auth.py`, `dependencies.py`, `config/api.js`, `LoginPage.jsx` |
| **Autentikasi & Akun** | Lupa & reset kata sandi dengan verifikasi OTP email | ✅ Aktif | `auth.py`, `ForgotPasswordPage.jsx`, `VerifyOtpForgotPage.jsx`, `ResetPasswordPage.jsx` |
| **Manajemen Kelas (Guru)** | Buat, lihat, ubah, dan hapus kelas beserta tahun ajaran | ✅ Aktif | `routers/classes.py`, `ClassListPage.jsx` |
| **Manajemen Siswa (Guru)** | Buat, lihat, cari, ubah, dan hapus siswa; hitung usia bulan otomatis; kode unik `GRH-XXXXXX` | ✅ Aktif | `routers/students.py`, `assessment_service.py`, `ClassDetailPage.jsx` |
| **Asesmen Motorik Halus** | Penilaian siswa via **Unggah Foto** atau **Tulis Langsung di Kanvas** (mendukung *drawing tablet* / stylus) + catatan observasi guru + animasi loading progres (`LoadingResult.jsx`) | ✅ Aktif | `routers/assessments.py`, `predict_motorik.py`, `HandwritingCanvas.jsx`, `LoadingResult.jsx`, `ClassDetailPage.jsx`, `StudentProgressPage.jsx` |
| **Laporan & Time-Series** | Grafik perkembangan berkala (garis & batang), perbandingan 4 indikator klinis, `delta_status`, dan cetak/unduh laporan **PDF** | ✅ Aktif | `routers/students.py`, `StudentProgressView.jsx`, `AssessmentResult.jsx`, `printAssessment.js` |
| **Pengingat Evaluasi** | Penjadwalan otomatis (+30 hari bawaan, dapat diatur 1–365 hari) & banner pengingat siswa jatuh tempo | ✅ Aktif | `routers/classes.py` (`/reminders`), `routers/students.py`, `ClassListPage.jsx`, `StudentProgressPage.jsx` |
| **Portal Orang Tua** | Klaim multi-anak menggunakan kode `GRH-XXXXXX`, lihat grafik & riwayat perkembangan, lepas tautan anak | ✅ Aktif | `routers/parent.py`, `ParentChildrenPage.jsx`, `ParentChildProgressPage.jsx` |
| **Analisis Cepat** | Analisis cepat motorik halus tanpa membuat data kelas (Unggah Foto, Menulis Manual di Kanvas, Pindai Kamera) | ✅ Aktif | `routers/legacy.py` (`/analyze-handwriting`), `analyzepage.jsx`, `resultspage.jsx` |
| **Antarmuka & Lokalisasi** | Pengganti bahasa Indonesia / Inggris (`react-i18next`), sistem notifikasi Toast, desain responsif *Academic Clean Navy-Teal* | ✅ Aktif | `i18n/id.json`, `i18n/en.json`, `LanguageSwitcher.jsx`, `Toast.jsx`, `style/tokens.css` |

---

## 2. Detail Fitur per Modul

### 2.1 Autentikasi, Keamanan OTP, dan Peran Pengguna
- **Dua Peran Pengguna:**
  - **Guru (`guru`):** Mengelola kelas, daftar siswa, menjalankan asesmen motorik halus, mengatur jadwal evaluasi berkala, mencetak laporan PDF, dan membagikan Kode Anak ke orang tua. Saat registrasi menyertakan Nama Sekolah, Email Sekolah, dan Nomor Pengajar/NUPTK/NIP.
  - **Orang Tua / Publik (`public`):** Memantau perkembangan satu atau lebih anak menggunakan Kode Anak (`GRH-XXXXXX`) serta menggunakan halaman analisis cepat.
- **Keamanan OTP & Password:**
  - Kode OTP 6 digit dibangkitkan secara kriptografis (`secrets.randbelow`), dikirim melalui Gmail SMTP SSL (port 465), memiliki masa berlaku **10 menit**, batas maksimal **5 kali percobaan**, dan diverifikasi menggunakan `secrets.compare_digest`.
  - Password di-hash menggunakan `Passlib` (`pbkdf2_sha256` / `bcrypt`).
- **Kontrol Akses (RBAC & Ownership Check):**
  - Seluruh endpoint kelas, siswa, dan asesmen dilindungi oleh dependency `GuruDep` (`require_role("guru")`) serta pemeriksaan kepemilikan (`get_owned_class` dan `get_owned_student`), sehingga guru hanya dapat mengakses data miliknya sendiri.
  - Akun orang tua hanya dapat melihat data siswa yang sudah tertaut dengan akunnya di tabel `parent_students`.

### 2.2 Manajemen Kelas dan Siswa (Peran Guru)
- **Folder Kelas (`/student`):**
  - Menampilkan daftar kelas milik guru lengkap dengan tahun ajaran, jumlah siswa, dan lencana jumlah siswa yang perlu dinilai ulang.
  - Menampilkan banner **Pengingat Evaluasi Berkala** apabila terdapat siswa dengan status pengingat *Segera* (`<= 7 hari`) atau *Jatuh Tempo* (`<= 0 hari`).
- **Data Siswa (`/student/:classId`):**
  - Penambahan dan pengeditan data siswa dengan validasi nama, nomor absen positif, jenis kelamin (`L`/`P`), serta tanggal lahir tidak di masa depan.
  - Pembuatan **Kode Anak Unik (`GRH-XXXXXX`)** secara otomatis untuk setiap siswa beserta tombol salin sekali klik.
  - Penghapusan kelas atau siswa secara otomatis membersihkan data turunan terkait melalui konfigurasi `cascade="all, delete-orphan"`.

### 2.3 Asesmen Motorik Halus & Metode Input
- **Metode Masukan Lembar Kerja:**
  1. **Unggah Foto:** Mendukung *drag-and-drop* atau pilih berkas gambar (`JPG`, `JPEG`, `PNG`, `WEBP`, maksimal `5 MB`, diverifikasi konten gambarnya menggunakan Pillow).
  2. **Tulis Langsung di Kanvas (`HandwritingCanvas.jsx`):** Kanvas digital berbasis *Pointer Events* dengan `touch-action: none`, mendukung mouse, layar sentuh, maupun **drawing tablet / stylus** (seperti XP-Pen). Dilengkapi pilihan pena/penghapus, pengatur ketebalan garis, tombol bersihkan kanvas, serta ekspor PNG otomatis dengan ruang margin atas agar aman dari pemangkasan kop lembar kerja.
  3. **Pindai Kamera (pada halaman `/analyze`):** Mengambil foto lembar kerja langsung dari kamera perangkat dengan panduan bingkai fokus.
- **Parameter & Validasi Asesmen Siswa:**
  - Memvalidasi rentang usia standar PAUD (**24–96 bulan**) berdasarkan tanggal lahir siswa.
  - Mendeteksi komposisi tulisan, gambar, dan coretan secara otomatis melalui model Tahap 1 serta mendukung **Catatan Observasi Guru**.
- **Keluaran Hasil Penilaian AI (`predict_motorik.py`):**
  - Kategori capaian: **BB** (*Belum Berkembang*), **MB** (*Mulai Berkembang*), **BSH** (*Berkembang Sesuai Harapan*), atau **BSB** (*Berkembang Sangat Baik*).
  - Status kesesuaian usia (*Sesuai Usia [Ya]* / *Belum Sesuai [Tidak]*) beserta tingkat keyakinan (*confidence*).
  - Rincian skor dan kategori pada **4 indikator motorik halus**:
    1. Stabilitas Goresan dan Genggaman
    2. Kontrol Tekanan Alat Tulis
    3. Koordinasi Mata dan Proporsi Geometris
    4. Kontinuitas Goresan Garis
  - Profil proporsi goresan Tahap 1 (*Tulisan*, *Gambar*, *Coretan*), alasan penilaian, dan saran stimulasi bagi guru serta orang tua.

### 2.4 Pemantauan Berkala (*Time-Series*), Pengingat, dan Cetak PDF
- **Perhitungan Perkembangan Otomatis (`delta_status`):** Setiap asesmen baru diberi nomor urut periode (`Asesmen Ke-N`) dan dibandingkan dengan periode sebelumnya untuk menentukan status **Asesmen Awal**, **Meningkat**, **Stabil**, atau **Menurun**.
- **Visualisasi Grafik (`/student/:classId/siswa/:studentId`):** Menyajikan grafik perkembangan *time-series* (mode Garis maupun Batang) serta tabel perbandingan 4 indikator klinis antarperiode.
- **Pengaturan Jadwal Evaluasi:** Setiap selesai asesmen, sistem otomatis menjadwalkan evaluasi berikutnya (`+30 hari` secara bawaan). Guru dapat mengubah tanggal berikutnya maupun interval siklus (`1–365 hari`) melalui modal **Atur Jadwal**.
- **Ekspor Laporan PDF (`printAssessment.js`):** Guru maupun orang tua dapat mencetak atau menyimpan laporan hasil asesmen per periode dalam format PDF yang rapi.

### 2.5 Portal Pemantauan Orang Tua (`/my-children`)
- Orang tua menautkan anak menggunakan **Kode Anak (`GRH-XXXXXX`)** dari guru dan memilih label hubungan (*Orang Tua*, *Ayah*, *Ibu*, atau *Wali*).
- Satu akun orang tua dapat memantau lebih dari satu anak sekaligus, melihat jadwal evaluasi berikutnya, membuka grafik perkembangan dan riwayat penilaian tiap periode (`/my-children/:studentId`), serta memutus tautan kapan saja tanpa menghapus data siswa di sekolah.
