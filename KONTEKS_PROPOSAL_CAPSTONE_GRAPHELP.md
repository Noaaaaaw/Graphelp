# 📚 Konteks Resmi Proposal Capstone — Graphelp (Graphology AI)

> **Sumber Dokumen:** `C:\Users\faiz\Documents\tgstgs\Semester 7\TahapanEnginnering\Laporan_Proposal_Proyek_Capstone_Graphology.docx`  
> **Program Studi:** Informatika — Fakultas Teknologi Industri, Universitas Trisakti (2026)  
> **Topik Proposal:** *Penerapan Graphology AI untuk skrining kemampuan motorik halus anak PAUD*

---

## 👥 1. Tim Pengembangan & Pembagian Peran

| Nama | NIM | Peran | Tanggung Jawab Utama |
|---|---|---|---|
| **Faiz Firdaus Priyanto** | `064002300005` | **Sistem Cerdas (AI / ML)** | Menentukan fitur grafomotor, membuat model *baseline*, melatih & membandingkan model (`PyTorch` / `Scikit-learn`), evaluasi *error*, dan menyiapkan model untuk integrasi API. |
| **Zulfadli Daniswara** | `064002300025` | **Rekayasa Perangkat Lunak (Back-End)** | Membangun REST API `FastAPI`, autentikasi dua *role* (`publik` & `guru`), OTP email, verifikasi bukti mengajar guru, integrasi model AI, dan database (`SQLAlchemy`). |
| **Rangga Aditya Pradana** | `064002300026` | **Rekayasa Data (Data Engineering)** | Akuisisi citra tulisan tangan dari PAUD mitra, *data cleaning* (menyingkirkan citra buram/terpotong/beresolusi rendah), manajemen anotasi guru/ahli, *feature engineering*, dan pembagian dataset berbasis identitas anak. |
| **Dave Ryano Firdaus Magenta** | `064002300039` | **Rekayasa Perangkat Lunak (Front-End)** | Membangun UI/UX `React.js` (*React Router*) untuk dashboard publik (upload foto, tulis manual, pindai kamera) dan dashboard guru (skrining multi-murid, riwayat, tren perkembangan, ekspor PDF/PNG). |

**Mitra & Validator:**
- **Guru / Pihak PAUD** (mitra riset aktual: KB Avicenna): pemahaman langsung karakteristik anak PAUD, pengguna aktif fitur riwayat kelas, dan sumber data uji coba representatif.
- **Psikolog Anak / Ahli Tumbuh Kembang:** memvalidasi rubrik & parameter analisis agar sesuai tahap perkembangan anak PAUD (bukan standar tulisan tangan dewasa).

---

## 🎯 2. Tujuan, Manfaat, & Aktor Sistem

**Tujuan Utama:**  
Mengembangkan sistem AI berbasis web/tablet untuk menganalisis tulisan tangan/goresan anak usia dini (PAUD) guna memantau perkembangan motorik halus secara cepat, objektif, dan mudah diakses oleh orang tua maupun guru.

**Dua Aktor Pengguna & Alur Operasional:**
1. **Aktor Publik (Orang Tua / Individu):**
   - Mendaftar/login → mengunggah foto, menulis langsung di kanvas layar, atau memindai kamera → melihat hasil skrining & riwayat perkembangan anaknya secara mandiri dalam bahasa awam (tanpa perlu latar belakang grafologi).
2. **Aktor Guru (Terverifikasi Sekolah & Bukti Mengajar):**
   - Mendaftar dengan verifikasi (`school_name`, `school_email`, `bukti_path`) → login → melakukan skrining murid per kelas → seluruh hasil tersimpan di dashboard riwayat (*History Page* / progres per anak), dilengkapi tren perkembangan berkala, unduhan laporan PDF/PNG, dan notifikasi/berbagi progres ke orang tua.

**Kelayakan Input Anak PAUD:**  
Karena goresan anak PAUD sering masih berupa coretan awal (*scribble*) dibanding huruf utuh, sistem mendukung 3 metode input: **Unggah Foto**, **Tulis Manual di Layar**, dan **Pindai Kamera**.

---

## 🧠 3. Kerangka *Intelligence Engineering*

### A. *Intelligence Presenting* (Pengalaman AI ke Pengguna)
- **Automate:** Otomatisasi ekstraksi fitur goresan & prediksi kesesuaian motorik usia setelah unggah gambar; dukungan laporan PDF/PNG & notifikasi orang tua pada alur guru.
- **Prompt:** Peringatan bila foto tidak terbaca/format salah, pengingat kelengkapan data wajib anak, serta tampilan *disclaimer* non-medis.
- **Organize:** Pengelompokan riwayat perkembangan dari waktu ke waktu per profil anak/kelas (*role guru* melihat muridnya, *publik* melihat anak/dirinya sendiri).
- **Annotate:** Penerjemahan prediksi model AI menjadi label status kesesuaian usia dan penjelasan fitur grafomotor dalam bahasa yang mudah dipahami orang awam.

### B. *Minimize Intelligence Flaws* (Masalah & Mitigasi Model)
1. **Kualitas citra input buruk (buram/terpotong/resolusi rendah)** → *Data cleaning*, *preprocessing* tambahan OpenCV, dan validasi penolakan gambar tidak terbaca di sistem.
2. **Variasi goresan PAUD belum berbentuk huruf jelas** → Akuisisi dataset langsung dari mitra PAUD & komparasi beberapa pendekatan model terhadap *baseline*.
3. **Parameter grafologi dewasa tidak cocok untuk PAUD** → Validasi rubrik penilaian & pendampingan anotasi oleh guru PAUD serta psikolog anak.
4. **Salah interpretasi sebagai vonis medis/psikologis** → Bahasa luaran awam + pencantuman *disclaimer* bahwa hasil hanyalah alat bantu observasi awal.

### C. *Create Data to Grow System* (Lingkar Perbaikan Berkelanjutan)
1. Sampel citra baru dari 3 metode input + metadata (`usia`, `gender`, `kelas`) disimpan terstruktur saat pengguna memakai sistem.
2. Data dianonimisasi (sesuai UU PDP + *informed consent*) → diseleksi kualitasnya → divalidasi ulang guru/ahli → *data versioning* → *retraining* berkala.

### D. *Intelligence Creation* (8 Tahap Siklus AI)
1. **Problem Framing:** Tugas klasifikasi/penilaian perkembangan motorik halus PAUD berbasis Computer Vision + Machine Learning/Deep Learning dari citra goresan + usia.
2. **Data Mastering:** Citra lembar tugas menulis/menggambar + metadata anak + fitur grafomotor + label rubrik guru/ahli.
3. **Data Exploration:** Audit kebersihan citra, variasi coretan awal PAUD, dan distribusi usia/kelas target.
4. **Model Planning:** Kombinasi `OpenCV` + `Scikit-learn` (*baseline*) dan `PyTorch` (*Deep Learning* utama) untuk menangkap pola goresan yang heterogen.
5. **Model Building & Refining:** Split dataset **berbasis identitas anak** (*anti data leakage*), *feature engineering*, *hyperparameter tuning*, *error analysis*, dan komparasi model.
6. **Communicating:** Pelaporan performa terhadap *baseline*, simulasi *end-to-end*, kepatuhan etika & UU PDP.
7. **Deployment:** Integrasi model terbaik ke REST API `FastAPI` secara *real-time* dan penyimpanan hasil ke DB relasional (`SQLAlchemy`).
8. **Monitoring & Tracking:** Evaluasi metrik & *error analysis* berkala terhadap sampel riil PAUD mitra, validasi silang dengan guru/pakar, serta *versioning* dataset.

---

## 🛠️ 4. Arsitektur Tech Stack & Keunggulan Komparatif

**Tech Stack Rancangan:**
- **Bahasa:** Python & JavaScript (React)
- **Back-End:** `FastAPI`, `SQLAlchemy` (SQLite/PostgreSQL/MySQL), `Passlib`, OTP email via `SMTP`
- **AI & CV:** `PyTorch`, `Scikit-learn`, `OpenCV`
- **Front-End:** `React.js` (`React Router`)
- **Version Control:** GitHub

**Posisi Sistem Dibanding Alternatif:**
- Lebih terstandarisasi dan cepat dibanding **penilaian manual** yang masih berupa berkas fisik tersebar.
- Berbasis **citra nyata + rubrik tervalidasi** (bukan sekadar kuesioner manual) dibanding **aplikasi umum perkembangan anak**, dengan keterlacakan riwayat digital per profil anak.

---

## ⚖️ 5. Regulasi, Etika, Risiko, & Rencana Kontingensi

### Kepatuhan Regulasi & Etika
1. **UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP):** Citra tulisan tangan dan biodata anak termasuk data pribadi sensitif → wajib *informed consent* orang tua/wali & institusi, serta anonimisasi saat digunakan untuk pelatihan ulang.
2. **Kontrol Akses Berbasis Role (RBAC):** Guru hanya boleh mengakses data murid kelas/institusinya sendiri.
3. **Disclaimer Non-Diagnosis:** Seluruh luaran wajib menyatakan sistem adalah **alat bantu pemantauan/observasi awal**, **bukan diagnosis medis atau psikologis resmi**.

### Daftar Risiko Utama & Mitigasi
- **Risiko Tinggi — Kualitas Data Anak PAUD:** Variasi coretan acak jauh berbeda dari tulisan dewasa → dataset PAUD mitra + preprocessing khusus + validasi ahli.
- **Risiko Tinggi — Privasi Data Anak:** Pengelolaan data kelompok rentan oleh publik & guru → RBAC ketat, *informed consent*, enkripsi/keamanan akses, kepatuhan UU PDP.
- **Risiko Sedang — Validitas Parameter & Salah Tafsir Hasil:** Konsultasi psikolog/guru PAUD + *disclaimer* eksplisit.
- **Risiko Sedang — Keterbatasan Sampel Anak PAUD:** Kerja sama mitra PAUD sejak awal + cadangan simulasi jika sampel terbatas.

### *Contingency Planning*
- **Plan A (Full Implementation):** Seluruh fitur (2 aktor, riwayat guru, 3 metode input, model AI) berjalan penuh.
- **Plan B (Simplified Scope):** Fokus ke fitur inti (input gambar + hasil dasar) dan menunda fitur sekunder bila terkendala data.
- **Plan C (Exploratory Study):** Jika dataset sangat terbatas, diarahkan sebagai studi eksploratif / *proof-of-concept* sampel kecil.

---

## 📅 6. Jadwal Pelaksanaan & Kebutuhan Pameran

### Lini Masa 6 Fase (Juli – 20 Desember 2026)
1. **Fase 1 (Jul – 2 Sep 2026):** Inisiasi topik, pembagian peran 4 anggota, & presentasi proposal.
2. **Fase 2 (3 – 13 Sep 2026):** Pembekalan mandiri etika/UU PDP & perancangan arsitektur modul.
3. **Fase 3 (14 Sep – 4 Okt 2026):** Akuisisi data & pengembangan tahap awal UI, API/DB, dan kerangka AI.
4. **Fase 4 (5 Okt – 1 Nov 2026):** Review Progres II, *data cleaning*, anotasi bersama guru, komparasi & *tuning* model AI, endpoint riwayat.
5. **Fase 5 (2 Nov – 6 Des 2026):** Review Progres III, simulasi data aktual, finalisasi model, API, DB, dan UI dashboard.
6. **Fase 6 (7 – 20 Des 2026):** Laporan akhir, presentasi akhir, poster/banner, dan pameran Capstone.

### Estimasi Kebutuhan Alat Demo Pameran (Total: **Rp 2.744.000**)
- Scanner Plustek MobileOffice S410 Plus: `Rp 1.674.000`
- AIMO M08F Printer Portable Thermal A4 Wireless: `Rp 974.000`
- Spidol (`Rp 30.000`), Kertas HVS (`Rp 28.000`), Kertas Thermal A4 (`Rp 21.000`), Pulpen (`Rp 17.000`).

---

## 🔄 7. Catatan Sinkronisasi Proposal → Implementasi Sistem Aktual
- **Fokus Domain Aktual:** Pada proposal awal proyek dinamai *Graphology AI* (sempat menyebut kepribadian), sedangkan pada implementasi final (**Graphelp** — Mitra **KB Avicenna**) difokuskan murni pada **asesmen kematangan motorik halus anak PAUD** (*menyingkirkan kode kepribadian/Enneagram lama*), menggunakan:
  - **Model AI Final (3 Model Pure Deep Learning):** Tahap 1 `MobileNetV2 Grayscale + TTA` (`Coretan / Gambar / Tulisan`) → Tahap 2 `Tahap2MLPReg` (`4` indikator `BB–BSB`) & `Tahap2MLPBiner` (`Ya / Tidak`).
  - **Fitur Produksi Aktif:** 3 metode input di Page Analisis, manajemen kelas & asesmen berkala di Page Kelas (`ClassDetailPage`, `StudentProgressPage`), portal orang tua via kode undangan, dan cetak laporan PDF.
