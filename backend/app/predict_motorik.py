import json
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageOps
import torch
import torch.nn as nn
from torchvision import models, transforms

MODEL_DIR = Path(__file__).resolve().parent.parent / "ml_models" / "pure_dl"
_CACHE = None

LABEL_DESKRIPSI = {
    "BB": "Belum Berkembang",
    "MB": "Mulai Berkembang",
    "BSH": "Berkembang Sesuai Harapan",
    "BSB": "Berkembang Sangat Baik",
}


class Tahap2MLPReg(nn.Module):
    """MLP Regresi Tahap 2 (5 -> 12 -> 4) dengan output skor kontinu [1.0, 4.0]."""

    def __init__(self, in_dim: int = 5, hidden_dim: int = 12):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.25),
            nn.Linear(hidden_dim, 4),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return 1.0 + 3.0 * torch.sigmoid(self.net(x))


class Tahap2MLPBiner(nn.Module):
    """MLP Klasifikasi Biner Tahap 2 (5 -> 12 -> 1) untuk status Ya/Tidak."""

    def __init__(self, in_dim: int = 5, hidden_dim: int = 12):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.30),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


def _buat_model_mobilenetv2(num_classes: int = 3) -> nn.Module:
    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(0.35),
        nn.Linear(in_features, 128),
        nn.ReLU(),
        nn.Dropout(0.25),
        nn.Linear(128, num_classes),
    )
    return model


def _angka_ke_label(v: float) -> str:
    if v < 1.5:
        return "BB"
    if v < 2.5:
        return "MB"
    if v < 3.5:
        return "BSH"
    return "BSB"


def _pad_ke_persegi(img_pil: Image.Image, fill=(255, 255, 255)) -> Image.Image:
    w, h = img_pil.size
    sisi = max(w, h)
    pad_kiri = (sisi - w) // 2
    pad_atas = (sisi - h) // 2
    return ImageOps.expand(
        img_pil,
        border=(pad_kiri, pad_atas, sisi - w - pad_kiri, sisi - h - pad_atas),
        fill=fill,
    )


def _buat_variasi_tta(img_pil: Image.Image):
    gray_sq = _pad_ke_persegi(img_pil.convert("L").convert("RGB"))
    w, h = gray_sq.size
    m = max(2, int(0.04 * w))
    zoom_in = gray_sq.crop((m, m, w - m, h - m))
    b = max(4, int(0.08 * w))
    zoom_out = ImageOps.expand(gray_sq, border=(b, b, b, b), fill=(255, 255, 255))
    interp = getattr(Image, "Resampling", Image).BILINEAR
    return [
        gray_sq,
        gray_sq.rotate(4, resample=interp, fillcolor=(255, 255, 255)),
        gray_sq.rotate(-4, resample=interp, fillcolor=(255, 255, 255)),
        zoom_in,
        zoom_out,
    ]


def get_dl_models():
    """Singleton loader untuk 5 fold MobileNetV2 + 2 MLP Tahap 2 + Scaler JSON."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    scaler_path = MODEL_DIR / "scaler_tahap2_solo.json"
    reg_path = MODEL_DIR / "tahap2_mlp_reg_solo.pth"
    bin_path = MODEL_DIR / "tahap2_mlp_biner_solo.pth"
    info_path = MODEL_DIR / "model_info_grayscale.json"

    for req in (scaler_path, reg_path, bin_path, info_path):
        if not req.exists():
            raise FileNotFoundError(f"Berkas model Pure DL tidak ditemukan: {req}")

    with open(scaler_path, "r", encoding="utf-8") as f:
        scaler_cfg = json.load(f)
    with open(info_path, "r", encoding="utf-8") as f:
        s1_info = json.load(f)

    img_size = int(s1_info.get("img_size", 224))
    val_transform = transforms.Compose([
        transforms.Lambda(lambda im: im.convert("L").convert("RGB")),
        transforms.Lambda(_pad_ke_persegi),
        transforms.Resize((img_size, img_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    models_s1 = []
    for fold_no in range(1, 6):
        w_path = MODEL_DIR / f"mobilenetv2_tahap1_gray_fold{fold_no}.pth"
        if not w_path.exists():
            raise FileNotFoundError(f"Bobot Tahap 1 fold {fold_no} tidak ditemukan: {w_path}")
        m = _buat_model_mobilenetv2(num_classes=3).to(device)
        m.load_state_dict(torch.load(w_path, map_location=device, weights_only=True))
        m.eval()
        models_s1.append(m)

    in_dim = len(scaler_cfg["fitur_kol"])
    m_reg = Tahap2MLPReg(in_dim=in_dim, hidden_dim=int(scaler_cfg.get("reg_hidden_dim", 12))).to(device)
    m_reg.load_state_dict(torch.load(reg_path, map_location=device, weights_only=True))
    m_reg.eval()

    m_bin = Tahap2MLPBiner(in_dim=in_dim, hidden_dim=int(scaler_cfg.get("bin_hidden_dim", 12))).to(device)
    m_bin.load_state_dict(torch.load(bin_path, map_location=device, weights_only=True))
    m_bin.eval()

    _CACHE = {
        "device": device,
        "val_transform": val_transform,
        "models_s1": models_s1,
        "m_reg": m_reg,
        "m_bin": m_bin,
        "scaler_mean": np.array(scaler_cfg["scaler_mean"], dtype=np.float32),
        "scaler_scale": np.array(scaler_cfg["scaler_scale"], dtype=np.float32),
        "aspek_nama": scaler_cfg.get("aspek_nama", ["Pegangan", "Tekanan", "Koordinasi", "Kelancaran Garis"]),
    }
    return _CACHE


def _decode_image_to_bgr(image_bytes: bytes) -> Optional[np.ndarray]:
    """Decode bytes citra ke BGR, meratakan alpha transparan di atas latar kertas putih."""
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_UNCHANGED)
    if img is None:
        return None
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.ndim == 3 and img.shape[2] == 4:
        alpha = img[:, :, 3:4].astype(np.float32) / 255.0
        bgr = img[:, :, :3].astype(np.float32)
        white_bg = np.full_like(bgr, 255.0)
        blended = bgr * alpha + white_bg * (1.0 - alpha)
        return np.clip(blended, 0, 255).astype(np.uint8)
    return img[:, :, :3]


def _deteksi_kotak_goresan(img_bgr: np.ndarray, max_boxes: int = 8):
    h, w = img_bgr.shape[:2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    mask = ((gray < 205) | (hsv[:, :, 1] > 42)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    ink_ratio = float(np.mean(mask > 0))
    if ink_ratio < 0.0005:
        return [], ink_ratio

    kx = max(23, int(w * 0.038))
    ky = max(7, int(h * 0.010))
    dilated = cv2.dilate(mask, np.ones((ky, kx), np.uint8), iterations=1)
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    kandidat = []
    for cnt in contours:
        x, y, bw, bh = cv2.boundingRect(cnt)
        if bw < 0.05 * w and bh < 0.05 * h:
            continue
        if bw * bh < 0.004 * w * h:
            continue
        if bw > 0.55 * w and bh > 0.55 * h:
            mx, my = x + bw // 2, y + bh // 2
            ov_x, ov_y = int(0.05 * bw), int(0.05 * bh)
            for sx0, sy0, sx1, sy1 in [
                (x, y, min(w, mx + ov_x), min(h, my + ov_y)),
                (max(0, mx - ov_x), y, min(w, x + bw), min(h, my + ov_y)),
                (x, max(0, my - ov_y), min(w, mx + ov_x), min(h, y + bh)),
                (max(0, mx - ov_x), max(0, my - ov_y), min(w, x + bw), min(h, y + bh)),
            ]:
                sub_m = mask[sy0:sy1, sx0:sx1]
                if sub_m.size > 0 and np.mean(sub_m > 0) > 0.005:
                    kandidat.append((sx0, sy0, sx1, sy1, (sx1 - sx0) * (sy1 - sy0)))
            continue

        pad_x, pad_y = int(0.012 * w), int(0.012 * h)
        x0, y0 = max(0, x - pad_x), max(0, y - pad_y)
        x1, y1 = min(w, x + bw + pad_x), min(h, y + bh + pad_y)
        kandidat.append((x0, y0, x1, y1, (x1 - x0) * (y1 - y0)))

    kandidat.sort(key=lambda b: b[4], reverse=True)
    terpilih = []
    for box in kandidat:
        x0, y0, x1, y1, area = box
        tumpang = False
        for tx0, ty0, tx1, ty1, tarea in terpilih:
            ix0, iy0 = max(x0, tx0), max(y0, ty0)
            ix1, iy1 = min(x1, tx1), min(y1, ty1)
            if ix1 > ix0 and iy1 > iy0 and ((ix1 - ix0) * (iy1 - iy0)) / min(area, tarea) > 0.55:
                tumpang = True
                break
        if not tumpang:
            terpilih.append(box)
        if len(terpilih) >= max_boxes:
            break

    return [(b[0], b[1], b[2], b[3]) for b in terpilih], ink_ratio


def _resolve_task_type(tipe_tugas: Optional[str]) -> tuple[str, float]:
    tugas_str = str(tipe_tugas or "Lembar Kerja Tulisan").strip()
    is_tugas_gambar = 1.0 if tugas_str.lower() in ("aktivitas gambar", "gambar", "1", "true") else 0.0
    label_tugas = "Aktivitas Gambar" if is_tugas_gambar == 1.0 else "Lembar Kerja Tulisan"
    return label_tugas, is_tugas_gambar


def _fallback_kosong(usia_bulan: float = 45.0, tipe_tugas: Optional[str] = "Lembar Kerja Tulisan"):
    label_tugas, is_tugas_gambar = _resolve_task_type(tipe_tugas)
    return {
        "kesimpulan": "Belum Sesuai [Tidak]",
        "status": "Coretan Tidak Terdeteksi",
        "kategori": "BB",
        "kategori_label": "Coretan Belum Terdeteksi",
        "confidence": 0.0,
        "alasan_klinis": "Gambar tidak memiliki kontras yang cukup atau goresan pensil tidak terdeteksi.",
        "saran_guru": "Pastikan foto atau scan lembar kerja cukup terang dan goresan pensil terlihat jelas.",
        "kesimpulan_menulis": {
            "sesuai": False,
            "jawaban": "Tidak",
            "confidence": 0.0,
            "alasan": "Coretan lembar kerja tidak terdeteksi dengan jelas.",
        },
        "kesimpulan_menggambar": {
            "sesuai": False,
            "jawaban": "Tidak",
            "confidence": 0.0,
            "alasan": "Coretan lembar kerja tidak terdeteksi dengan jelas.",
        },
        "indikator": {},
        "indikator_klinis_table": [],
        "tahap1_profil": {
            "p_coretan": 0.0,
            "p_gambar": 0.0,
            "p_tulisan": 0.0,
            "jumlah_kotak": 0,
            "usia_bulan": float(usia_bulan) if usia_bulan and usia_bulan > 0 else 45.0,
            "tipe_tugas": label_tugas,
            "is_tugas_gambar": is_tugas_gambar,
        },
    }


def predict_motorik_siswa(
    image_bytes: bytes,
    usia_bulan: float = 45.0,
    tipe_tugas: Optional[str] = "Lembar Kerja Tulisan",
):
    """
    Inferensi 3 Model Pure Deep Learning:
    1. Tahap 1: MobileNetV2 Grayscale + TTA (5-Fold Ensemble) -> [p_coretan, p_gambar, p_tulisan]
    2. Tahap 2 Regresi: Tahap2MLPReg (5 -> 12 -> 4) -> 4 skor (BB/MB/BSH/BSB)
    3. Tahap 2 Biner: Tahap2MLPBiner (5 -> 12 -> 1) -> status Ya/Tidak
    """
    img_bgr = _decode_image_to_bgr(image_bytes)
    if img_bgr is None:
        return _fallback_kosong(usia_bulan, tipe_tugas)

    # Bersihkan margin bayangan scanner tipis (2.5% tepi) agar aman untuk foto kamera/scan langsung
    h0, w0 = img_bgr.shape[:2]
    my, mx = int(h0 * 0.025), int(w0 * 0.025)
    img_clean = img_bgr.copy()
    if my > 0 and mx > 0:
        img_clean[:my, :] = 255
        img_clean[h0 - my:, :] = 255
        img_clean[:, :mx] = 255
        img_clean[:, w0 - mx:] = 255

    boxes, ink_ratio = _deteksi_kotak_goresan(img_clean, max_boxes=8)
    if ink_ratio < 0.0005:
        return _fallback_kosong(usia_bulan, tipe_tugas)

    img_rgb = cv2.cvtColor(img_clean, cv2.COLOR_BGR2RGB)
    if len(boxes) == 0:
        boxes = [(0, 0, w0, h0)]

    bundle = get_dl_models()
    device = bundle["device"]
    val_tf = bundle["val_transform"]

    box_probs, areas = [], []
    with torch.no_grad():
        for x0, y0, x1, y1 in boxes:
            crop_pil = Image.fromarray(img_rgb[y0:y1, x0:x1])
            batch = torch.stack([val_tf(v) for v in _buat_variasi_tta(crop_pil)]).to(device)
            fold_preds = [
                torch.softmax(m(batch), dim=1).mean(dim=0).cpu().numpy()
                for m in bundle["models_s1"]
            ]
            box_probs.append(np.mean(fold_preds, axis=0))
            areas.append((x1 - x0) * (y1 - y0))

    w_area = np.array(areas, dtype=np.float32)
    w_area = w_area / w_area.sum()
    prob_page = (np.array(box_probs, dtype=np.float32) * w_area[:, None]).sum(axis=0)

    usia_val = float(usia_bulan) if usia_bulan and usia_bulan > 0 else 45.0
    label_tugas, is_tugas_gambar = _resolve_task_type(tipe_tugas)

    fitur_5 = np.array([[
        float(prob_page[0]),
        float(prob_page[1]),
        float(prob_page[2]),
        usia_val,
        is_tugas_gambar,
    ]], dtype=np.float32)

    x_std = (fitur_5 - bundle["scaler_mean"]) / bundle["scaler_scale"]
    x_t = torch.tensor(x_std, dtype=torch.float32, device=device)

    with torch.no_grad():
        skor_4 = bundle["m_reg"](x_t).cpu().numpy()[0]
        prob_tidak = float(torch.sigmoid(bundle["m_bin"](x_t)).cpu().item())

    p_coretan = round(float(prob_page[0]) * 100.0, 1)
    p_gambar = round(float(prob_page[1]) * 100.0, 1)
    p_tulisan = round(float(prob_page[2]) * 100.0, 1)

    indikator_table = []
    for nama_aspek, val in zip(bundle["aspek_nama"], skor_4):
        kat = _angka_ke_label(float(val))
        indikator_table.append({
            "indikator": nama_aspek,
            "skor": round(float(val), 2),
            "kategori": kat,
            "capaian": kat,
            "label": LABEL_DESKRIPSI[kat],
        })

    rerata_skor = float(np.mean(skor_4))
    kat_umum = _angka_ke_label(rerata_skor)
    is_ya = prob_tidak < 0.5
    conf_pct = round((1.0 - prob_tidak if is_ya else prob_tidak) * 100.0, 1)

    alasan_goresan = (
        f"Komposisi goresan terdeteksi: Tulisan {p_tulisan}%, "
        f"Gambar {p_gambar}%, Coretan {p_coretan}% (dari {len(boxes)} area goresan)."
    )
    alasan_umum = (
        f"{alasan_goresan} Rata-rata 4 indikator motorik berada pada kategori "
        f"{kat_umum} ({LABEL_DESKRIPSI[kat_umum]}, skor {rerata_skor:.2f}/4.00)."
    )
    saran_guru = (
        "Pertahankan stimulasi motorik halus lewat latihan menulis berpola dan menggambar terarah."
        if kat_umum in ("BSH", "BSB")
        else "Berikan latihan bertahap seperti meremas plastisin, menebalkan garis lurus/lengkung, dan latihan posisi pegangan tripod."
    )

    return {
        "kesimpulan": "Sesuai Usia [Ya]" if is_ya else "Belum Sesuai [Tidak]",
        "status": f"Capaian {kat_umum} ({LABEL_DESKRIPSI[kat_umum]})",
        "kategori": kat_umum,
        "kategori_label": LABEL_DESKRIPSI[kat_umum],
        "confidence": conf_pct,
        "alasan_klinis": alasan_umum,
        "saran_guru": saran_guru,
        "kesimpulan_menulis": {
            "sesuai": is_ya,
            "jawaban": "Ya" if is_ya else "Tidak",
            "confidence": conf_pct,
            "alasan": alasan_goresan,
        },
        "kesimpulan_menggambar": {
            "sesuai": is_ya,
            "jawaban": "Ya" if is_ya else "Tidak",
            "confidence": conf_pct,
            "alasan": alasan_goresan,
        },
        "indikator": {
            "pegangan": indikator_table[0],
            "tekanan": indikator_table[1],
            "koordinasi": indikator_table[2],
            "kelancaran_garis": indikator_table[3],
        },
        "indikator_klinis_table": indikator_table,
        "tahap1_profil": {
            "p_coretan": p_coretan,
            "p_gambar": p_gambar,
            "p_tulisan": p_tulisan,
            "jumlah_kotak": len(boxes),
            "usia_bulan": usia_val,
            "tipe_tugas": label_tugas,
            "is_tugas_gambar": is_tugas_gambar,
        },
    }
