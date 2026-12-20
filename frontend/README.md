# Graphelp Frontend

Antarmuka pengguna berbasis **React 19 + Vite 8** untuk **Graphelp** — aplikasi pemantauan dan penilaian perkembangan motorik halus anak usia PAUD (24–96 bulan).

## Teknologi Utama

- **React 19** & **Vite 8**
- **React Router 7** (mendukung base path `/` dan `/graphelp/`)
- **i18next / react-i18next** (Bahasa Indonesia & Bahasa Inggris)
- **HTML5 Pointer Events Canvas** (`HandwritingCanvas.jsx` — mendukung mouse, layar sentuh, dan *drawing tablet* / stylus)

## Menjalankan Frontend

Pastikan menggunakan **Node.js 20+**:

```bash
npm install
npm run dev
```

Untuk membuat build produksi (`frontend/dist/`):

```bash
npm run build
```

> Untuk dokumentasi arsitektur, konfigurasi backend FastAPI, dan panduan lengkap penggunaan aplikasi, lihat [`../README.md`](../README.md) dan [`../GUIDE.md`](../GUIDE.md) pada direktori utama proyek.
