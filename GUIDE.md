# Panduan Instalasi & Deployment Developer (GUIDE)

Dokumen ini merupakan panduan teknis bagi developer untuk memasang, mengonfigurasi, menjalankan, menguji, dan men-deploy **Graphelp** pada lingkungan lokal (SQLite) maupun server VPS produksi (**MySQL**).

> Untuk panduan pemakaian aplikasi langkah demi langkah bagi Guru dan Orang Tua, lihat [`guidebook.md`](./guidebook.md).

---

## 1. Prasyarat Sistem

| Komponen | Kebutuhan |
|---|---|
| **Python** | Python 3.11+ (lokal direkomendasikan Python 3.12 / 3.13) |
| **Node.js & npm** | **Node.js 20+** (wajib untuk menjalankan dan mem-build Vite 8 pada `frontend/`) |
| **Database Lokal** | **SQLite** (otomatis dibuat di `backend/graphelp.db` tanpa instalasi server database tambahan) |
| **Database Server / VPS** | **MySQL 8.0+ / MariaDB** menggunakan driver `pymysql` (`charset=utf8mb4`) |
| **Layanan Email SMTP** | Akun Gmail dengan **App Password** aktif (16 karakter) untuk pengiriman OTP |
| **Bobot Model AI** | Direktori `backend/ml_models/pure_dl/` berisi 5 bobot `mobilenetv2_tahap1_gray_fold1..5.pth`, `model_info_grayscale.json`, serta model Tahap 2 `tahap2_et_reg_4fitur.joblib`, `tahap2_et_biner_4fitur.joblib`, `scaler_tahap2_4fitur.joblib`, dan `meta_tahap2_4fitur.json` |

---

## 2. Instalasi Lokal

1. **Clone repositori dan masuk ke folder proyek:**
   ```powershell
   git clone https://github.com/Noaaaaaw/Graphelp.git
   cd Graphelp
   ```

2. **Buat dan aktifkan virtual environment Python:**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
   *(Di Linux/macOS gunakan `source venv/bin/activate`.)*

3. **Pasang dependensi Python backend:**
   ```powershell
   pip install -r requirements.txt
   ```
   *(Jika ingin menggunakan PyTorch versi CPU ringan di server Linux, jalankan `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu` terlebih dahulu sebelum `pip install -r requirements.txt`.)*

4. **Pasang dependensi Node.js (root & frontend):**
   ```powershell
   npm install
   cd frontend
   npm install
   cd ..
   ```

---

## 3. Konfigurasi Variabel Environment (`backend/.env`)

Buat file `backend/.env` (jangan pernah di-commit ke Git):

```env
# Kosongkan atau gunakan sqlite untuk lokal (otomatis memakai backend/graphelp.db)
DATABASE_URL=sqlite:///./graphelp.db

# Untuk server VPS (MySQL via PyMySQL), gunakan format berikut:
# DATABASE_URL=mysql+pymysql://<db_user>:<db_password>@127.0.0.1:3306/<db_name>

# Kredensial Gmail SMTP untuk OTP
SMTP_EMAIL=email_anda@gmail.com
SMTP_PASSWORD=app_password_16_karakter

# Konfigurasi JWT (wajib ganti dengan string acak kuat di server produksi)
JWT_SECRET_KEY=ganti_dengan_secret_key_acak_minimal_32_karakter
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

**Variabel opsional Frontend (`frontend/.env`):**
- `VITE_API_URL`: Menentukan base URL API. Secara bawaan (`frontend/src/config/api.js`), mode development mengarah ke `http://localhost:8000` dan mode production build mengarah ke `/graphelp`.

---

## 4. Menjalankan Aplikasi di Lokal (Development)

### Opsi A — Menjalankan Backend & Frontend Sekaligus
Dari root proyek:
```powershell
npm run dev
```

### Opsi B — Menjalankan di Dua Terminal Terpisah
```powershell
# Terminal 1 — Backend FastAPI
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend Vite
cd frontend
npm run dev
```

- **Frontend Web:** `http://localhost:5173`
- **Backend API & Swagger UI:** `http://localhost:8000/docs`
- Saat startup, backend otomatis menjalankan migrasi skema non-destruktif (`ensure_classroom_schema()`) dan menampilkan `Database tables verified/created successfully.`

---

## 5. Pengujian Otomatis (Backend Tests)

Unit & integration test backend berada di `backend/tests/` (`pytest`):
```powershell
venv\Scripts\pytest backend/tests
```
Cakupan pengujian meliputi alur OTP & autentikasi (`test_auth_otp.py`), RBAC & kepemilikan data (`test_rbac_security.py`), manajemen jadwal siswa (`test_students_schedule.py`), asesmen (`test_assessments.py`), dan portal orang tua (`test_parent_portal.py`).

---

## 6. Panduan Build & Deployment ke Server VPS (MySQL)

1. **Siapkan Database MySQL di VPS:**
   Pastikan database dibuat dengan karakter set `utf8mb4`:
   ```sql
   CREATE DATABASE graphelp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   Lalu arahkan `DATABASE_URL` pada `backend/.env` di VPS ke:
   ```env
   DATABASE_URL=mysql+pymysql://<db_user>:<db_password>@127.0.0.1:3306/graphelp_db
   ```
   `backend/app/database.py` secara otomatis menerapkan `pool_pre_ping=True`, `pool_recycle=240`, `pool_size=10`, `max_overflow=5`, dan `charset=utf8mb4` untuk koneksi MySQL.

2. **Build Frontend React:**
   Jalankan di mesin dengan **Node.js 20+**:
   ```powershell
   cd frontend
   npm run build
   ```
   Hasil build statis tersimpan di `frontend/dist/`. Jika server VPS masih menggunakan Node.js versi lama (< 20), build `frontend/dist/` dilakukan di komputer lokal lalu diunggah ke `/home/<user>/project/frontend/dist/` melalui SCP/SFTP.

3. **Jalankan Backend FastAPI di VPS:**
   FastAPI secara otomatis melayani REST API sekaligus file statis `frontend/dist` pada `/` dan `/graphelp/`:
   ```bash
   cd /home/graphelp/project/backend
   /home/graphelp/project/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 3000
   ```
   *(Atau gunakan skrip manajemen layanan di VPS seperti `/home/graphelp/restart_app.sh` dan `/home/graphelp/status_app.sh`.)*

---

## 7. Penggunaan Drawing Tablet pada Kanvas Tulis Langsung

Komponen `frontend/src/components/HandwritingCanvas.jsx` menggunakan *Pointer Events* (`onPointerDown`, `onPointerMove`, `onPointerUp`) dan CSS `touch-action: none`, sehingga langsung kompatibel dengan:
- Mouse / touchpad laptop
- Layar sentuh tablet / ponsel
- **Drawing tablet USB/pen stylus** (misalnya XP-Pen Deco 640) — disarankan memasang driver resmi tablet dan mematikan opsi *Windows Ink* di pengaturan driver jika browser menampilkan lingkaran *press-and-hold* saat menulis.
