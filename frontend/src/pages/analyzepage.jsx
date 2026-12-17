import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { authFetch, extractErrorMessage } from "../config/api";
import HandwritingCanvas from "../components/HandwritingCanvas";
import LoadingResult from "../components/LoadingResult";

function CloudUploadIcon() {
    return (
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M16 16l-4-4-4 4" />
            <path d="M12 12v9" />
            <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3" />
        </svg>
    );
}

function CameraIcon() {
    return (
        <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2Z" />
            <circle cx="12" cy="13" r="4" />
        </svg>
    );
}

function UploadTabIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 3v12" />
            <path d="m7 8 5-5 5 5" />
            <path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" />
        </svg>
    );
}

function PencilTabIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="m18 2 4 4-13 13H5v-4Z" />
            <path d="m14.5 5.5 4 4" />
        </svg>
    );
}

function CameraTabIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2Z" />
            <circle cx="12" cy="13" r="3.2" />
        </svg>
    );
}

function XIcon() {
    return (
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
            <path d="M18 6 6 18" />
            <path d="m6 6 12 12" />
        </svg>
    );
}

function RotateIcon() {
    return (
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M3 12a9 9 0 0 1 15.3-6.4L21 8" />
            <path d="M21 3v5h-5" />
            <path d="M21 12a9 9 0 0 1-15.3 6.4L3 16" />
            <path d="M3 21v-5h5" />
        </svg>
    );
}

function AstronautIcon() {
    return (
        <svg width="56" height="72" viewBox="0 0 56 72" fill="none">
            <rect x="6" y="26" width="10" height="24" rx="4" fill="#c7cdd6" stroke="#9aa3af" strokeWidth="1" />
            <rect x="40" y="26" width="10" height="24" rx="4" fill="#c7cdd6" stroke="#9aa3af" strokeWidth="1" />
            <path d="M14 30 C6 34 4 44 10 50" stroke="#f4f6f8" strokeWidth="9" strokeLinecap="round" fill="none" />
            <circle cx="10" cy="50" r="5.5" fill="#e8734a" />
            <path d="M42 30 C50 34 52 44 46 50" stroke="#f4f6f8" strokeWidth="9" strokeLinecap="round" fill="none" />
            <circle cx="46" cy="50" r="5.5" fill="#e8734a" />
            <path d="M22 56 C20 62 20 66 22 70" stroke="#f4f6f8" strokeWidth="9" strokeLinecap="round" fill="none" />
            <path d="M34 56 C36 62 36 66 34 70" stroke="#f4f6f8" strokeWidth="9" strokeLinecap="round" fill="none" />
            <ellipse cx="22" cy="70" rx="6" ry="4" fill="#2f6f6b" />
            <ellipse cx="34" cy="70" rx="6" ry="4" fill="#2f6f6b" />
            <rect x="12" y="24" width="32" height="34" rx="16" fill="#f4f6f8" stroke="#d7dce2" strokeWidth="1.5" />
            <rect x="20" y="34" width="16" height="12" rx="4" fill="#e8734a" />
            <circle cx="24" cy="40" r="1.6" fill="#fff" />
            <circle cx="32" cy="40" r="1.6" fill="#6fe0bc" />
            <circle cx="28" cy="16" r="15" fill="#f4f6f8" stroke="#d7dce2" strokeWidth="1.5" />
            <circle cx="28" cy="16" r="11" fill="url(#astroGlass)" />
            <ellipse cx="24" cy="11" rx="3.5" ry="2.4" fill="rgba(255,255,255,0.75)" />
            <defs>
                <radialGradient id="astroGlass" cx="35%" cy="30%" r="75%">
                    <stop offset="0%" stopColor="#bfe3f7" />
                    <stop offset="55%" stopColor="#5fa8d3" />
                    <stop offset="100%" stopColor="#2c5f82" />
                </radialGradient>
            </defs>
        </svg>
    );
}

function SpaceshipIcon() {
    return (
        <svg width="60" height="60" viewBox="0 0 60 60" fill="none">
            <defs>
                <linearGradient id="flameGrad" x1="30" y1="46" x2="30" y2="60" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#ffdd8a" />
                    <stop offset="60%" stopColor="#f2a05a" />
                    <stop offset="100%" stopColor="#e8734a" />
                </linearGradient>
                <radialGradient id="winGrad" cx="35%" cy="30%" r="75%">
                    <stop offset="0%" stopColor="#bfe3f7" />
                    <stop offset="60%" stopColor="#3d8783" />
                    <stop offset="100%" stopColor="#1e4c48" />
                </radialGradient>
            </defs>
            <path d="M30 46 C26 52 26 58 30 60 C34 58 34 52 30 46Z" fill="url(#flameGrad)" />
            <path d="M30 4 C40 14 42 28 40 42 L20 42 C18 28 20 14 30 4Z" fill="#f4f6f8" stroke="#d7dce2" strokeWidth="1.5" />
            <path d="M30 4 C34 9 36 15 36.5 20 L23.5 20 C24 15 26 9 30 4Z" fill="#e8734a" />
            <circle cx="30" cy="24" r="6" fill="url(#winGrad)" stroke="#fff" strokeWidth="1.5" />
            <path d="M20 42 L10 52 L20 50Z" fill="#2f6f6b" />
            <path d="M40 42 L50 52 L40 50Z" fill="#2f6f6b" />
            <rect x="20" y="38" width="20" height="5" rx="2" fill="#e3e8ec" />
        </svg>
    );
}

function CheckIcon() {
    return (
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
            <path d="M20 6 9 17l-5-5" />
        </svg>
    );
}

function tipIcon(type) {
    switch (type) {
        case "sun":
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <circle cx="12" cy="12" r="4" />
                    <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" />
                </svg>
            );
        case "paper":
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                    <path d="M14 2v6h6" />
                    <line x1="8" y1="13" x2="16" y2="13" />
                    <line x1="8" y1="17" x2="16" y2="17" />
                </svg>
            );
        case "pencil":
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="m18 2 4 4-13 13H5v-4Z" />
                </svg>
            );
        case "focus":
            return (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M3 8V5a2 2 0 0 1 2-2h3" />
                    <path d="M16 3h3a2 2 0 0 1 2 2v3" />
                    <path d="M21 16v3a2 2 0 0 1-2 2h-3" />
                    <path d="M8 21H5a2 2 0 0 1-2-2v-3" />
                    <circle cx="12" cy="12" r="3" />
                </svg>
            );
        default:
            return null;
    }
}

function photoTipIcon(type) {
    const common = { width: 26, height: 26, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 2, strokeLinecap: "round", strokeLinejoin: "round" };
    switch (type) {
        case "sun":
            return (
                <svg {...common}>
                    <circle cx="12" cy="12" r="4" />
                    <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" />
                </svg>
            );
        case "pencil":
            return (
                <svg {...common}>
                    <path d="m18 2 4 4-13 13H5v-4Z" />
                    <path d="m14.5 5.5 4 4" />
                </svg>
            );
        case "ruler":
            return (
                <svg {...common}>
                    <path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0Z" />
                    <path d="m14.5 12.5 2-2" />
                    <path d="m11.5 9.5 2-2" />
                    <path d="m8.5 6.5 2-2" />
                    <path d="m17.5 15.5 2-2" />
                </svg>
            );
        case "phone":
            return (
                <svg {...common}>
                    <rect x="6" y="2" width="12" height="20" rx="3" />
                    <path d="M12 18h.01" />
                </svg>
            );
        case "camera":
            return (
                <svg {...common}>
                    <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2Z" />
                    <circle cx="12" cy="13" r="4" />
                </svg>
            );
        default:
            return null;
    }
}

const PHOTO_TIPS = [
    { icon: "pencil", color: "photo-tip-pencil", key: "pencil" },
    { icon: "ruler", color: "photo-tip-ruler", key: "ruler" },
    { icon: "phone", color: "photo-tip-phone", key: "phone" },
    { icon: "sun", color: "photo-tip-sun", key: "sun" },
];

const TABS = [
    { id: "foto", icon: <UploadTabIcon /> },
    { id: "manual", icon: <PencilTabIcon /> },
    { id: "kamera", icon: <CameraTabIcon /> },
];

const TIPS = [
    { icon: "sun", color: "tip-green", key: "light" },
    { icon: "paper", color: "tip-coral", key: "paper" },
    { icon: "pencil", color: "tip-yellow", key: "lines" },
    { icon: "focus", color: "tip-navy", key: "clear" },
];

const STAR_COUNT = 24;

function CameraView({ onClose, onCapture }) {
    const { t } = useTranslation();
    const videoRef = useRef(null);
    const streamRef = useRef(null);
    const [captured, setCaptured] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        let active = true;

        async function startCamera() {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({
                    video: { facingMode: "environment" },
                    audio: false,
                });
                if (!active) {
                    stream.getTracks().forEach((track) => track.stop());
                    return;
                }
                streamRef.current = stream;
                if (videoRef.current) {
                    videoRef.current.srcObject = stream;
                    await videoRef.current.play();
                }
            } catch (err) {
                setError(t("analyze.camera.error"));
            }
        }

        startCamera();

        return () => {
            active = false;
            streamRef.current?.getTracks().forEach((track) => track.stop());
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    function handleShutter() {
        const video = videoRef.current;
        if (!video || !video.videoWidth) return;
        const size = Math.min(video.videoWidth, video.videoHeight);
        const canvas = document.createElement("canvas");
        canvas.width = size;
        canvas.height = size;
        const ctx = canvas.getContext("2d");
        const sx = (video.videoWidth - size) / 2;
        const sy = (video.videoHeight - size) / 2;
        ctx.drawImage(video, sx, sy, size, size, 0, 0, size, size);
        setCaptured(canvas.toDataURL("image/png"));
    }

    return (
        <div className="camera-card-wrap">
            <div className="camera-card">

                <button type="button" className="camera-close" onClick={onClose} aria-label={t("analyze.camera.close")}>
                    <XIcon />
                </button>

                {error && (
                    <div className="camera-error">
                        <CameraTabIcon />
                        <p>{error}</p>
                    </div>
                )}

                {!error && !captured && (
                    <video ref={videoRef} className="camera-video" muted playsInline />
                )}

                {captured && (
                    <img src={captured} alt={t("analyze.camera.scanAlt")} className="camera-video" />
                )}

                {!error && (
                    <div className="camera-controls">
                        {!captured ? (
                            <button
                                type="button"
                                className="camera-shutter"
                                onClick={handleShutter}
                                aria-label={t("analyze.camera.shutter")}
                            />
                        ) : (
                            <>
                                <button
                                    type="button"
                                    className="camera-btn camera-btn-ghost"
                                    onClick={() => setCaptured(null)}
                                >
                                    <RotateIcon />
                                    {t("analyze.camera.retake")}
                                </button>
                                <button
                                    type="button"
                                    className="camera-btn camera-btn-solid"
                                    onClick={() => onCapture(captured)}
                                >
                                    <CheckIcon />
                                    {t("analyze.camera.use")}
                                </button>
                            </>
                        )}
                    </div>
                )}

            </div>
        </div>
    );
}

function fileToDataUrl(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(reader.error);
        reader.readAsDataURL(file);
    });
}

function AnalysisContextControls({ usiaBulan, setUsiaBulan, tipeTugas, setTipeTugas, t, idPrefix }) {
    return (
        <div className="analyze-context-grid">
            <div className="analyze-context-field">
                <label htmlFor={`${idPrefix}-age`}>{t("analyze.ageLabel")}</label>
                <input
                    id={`${idPrefix}-age`}
                    type="number"
                    min={24}
                    max={96}
                    className="analyze-context-input"
                    value={usiaBulan}
                    onChange={(e) => setUsiaBulan(e.target.value)}
                    onBlur={() => {
                        const n = Number(usiaBulan);
                        if (!n || Number.isNaN(n)) {
                            setUsiaBulan("45");
                        } else {
                            setUsiaBulan(String(Math.min(96, Math.max(24, Math.round(n)))));
                        }
                    }}
                />
                <span className="analyze-context-hint">{t("analyze.ageHint")}</span>
            </div>

            <div className="analyze-context-field">
                <label>{t("analyze.taskTypeLabel")}</label>
                <div className="analyze-task-pills" role="group" aria-label={t("analyze.taskTypeLabel")}>
                    <button
                        type="button"
                        className={`analyze-task-pill ${tipeTugas === "Lembar Kerja Tulisan" ? "active" : ""}`}
                        onClick={() => setTipeTugas("Lembar Kerja Tulisan")}
                    >
                        {t("analyze.taskTypeWriting")}
                    </button>
                    <button
                        type="button"
                        className={`analyze-task-pill ${tipeTugas === "Aktivitas Gambar" ? "active" : ""}`}
                        onClick={() => setTipeTugas("Aktivitas Gambar")}
                    >
                        {t("analyze.taskTypeDrawing")}
                    </button>
                </div>
            </div>
        </div>
    );
}

function AnalyzePage() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const [activeTab, setActiveTab] = useState("foto");
    const [fileName, setFileName] = useState("");
    const [fileObj, setFileObj] = useState(null);
    const [usiaBulan, setUsiaBulan] = useState("45");
    const [tipeTugas, setTipeTugas] = useState("Lembar Kerja Tulisan");
    const [isLoading, setIsLoading] = useState(false);
    const [hasDrawn, setHasDrawn] = useState(false);
    const [isDragging, setIsDragging] = useState(false);
    const [cameraOpen, setCameraOpen] = useState(false);
    const [capturedPhoto, setCapturedPhoto] = useState(null);
    const fileInputRef = useRef(null);
    const canvasRef = useRef(null);

    function handleFileSelect(file) {
        if (file) {
            setFileName(file.name);
            setFileObj(file);
        }
    }

    function handleDrop(e) {
        e.preventDefault();
        setIsDragging(false);
        const file = e.dataTransfer.files?.[0];
        handleFileSelect(file);
    }

    function CheckIcon({ size = 26 }) {
        return (
            <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
                <path d="M20 6 9 17l-5-5" />
            </svg>
        );
    }

    async function analyzeFile(file) {
        if (!file) return;
        setIsLoading(true);

        const validAge = Math.min(96, Math.max(24, Number(usiaBulan) || 45));
        const formData = new FormData();
        formData.append("school_name", "-");
        formData.append("grade_class", "-");
        formData.append("absence_numbers", "1");
        formData.append("student_names", "Anda");
        formData.append("ages", String(validAge));
        formData.append("genders", "L");
        formData.append("task_type", tipeTugas);
        formData.append("handwriting_images", file);

        try {
            const response = await authFetch("/analyze-handwriting", {
                method: "POST",
                body: formData,
            });
            const data = await response.json().catch(() => ({}));
            if (response.ok) {
                const result = data.details?.[0];
                if (!result) {
                    alert(t("analyze.errEmpty"));
                } else {
                    const image = await fileToDataUrl(file);
                    navigate("/analyze/result", { state: { result, image } });
                }
            } else {
                alert(extractErrorMessage(data, t("analyze.errFailed")));
            }
        } catch (error) {
            console.error("Error:", error);
            alert(t("analyze.errServer"));
        } finally {
            setIsLoading(false);
        }
    }

    // Tab Upload Foto
    function handleAnalyze() {
        return analyzeFile(fileObj);
    }

    // Tab Tulis Manual: kanvas diekspor jadi PNG berlatar putih
    async function handleAnalyzeManual() {
        if (!hasDrawn) return;
        try {
            const file = await canvasRef.current?.exportAsFile("tulis-manual.png");
            if (!file) {
                alert(t("analyze.errEmpty"));
                return;
            }
            await analyzeFile(file);
        } catch (error) {
            console.error("Canvas export error:", error);
            alert(t("analyze.errFailed"));
        }
    }

    // Tab Scan Kamera: data URL hasil jepretan diubah jadi File
    async function handleAnalyzeCamera() {
        if (!capturedPhoto) return;
        try {
            const blob = await (await fetch(capturedPhoto)).blob();
            const file = new File([blob], "scan-kamera.png", { type: blob.type || "image/png" });
            await analyzeFile(file);
        } catch (error) {
            console.error("Camera photo error:", error);
            alert(t("analyze.errFailed"));
        }
    }

    return (
        <main className="analyze-page">
             <LoadingResult
                 visible={isLoading}
                 messages={[
                    t("analyze.loading.step1", "Reading the handwriting…"),
                    t("analyze.loading.step2", "Checking stroke and spacing…"),
                    t("analyze.loading.step3", "Putting the results together…"),
                ]}
            />
            {/* Hero */}
            <section className="analyze-hero">
                {/* starfield */}
                {Array.from({ length: STAR_COUNT }, (_, i) => (
                    <span key={i} className={`az-star az-star-${i + 1}`}></span>
                ))}
                {/* extra planets */}
                <span className="az-planet az-planet-4"></span>
                <span className="az-planet az-planet-5"></span>
                <span className="az-planet az-planet-6"></span>
                {/* astronaut */}
                <span className="az-astronaut az-astronaut-1"><AstronautIcon /></span>
                {/* spaceship */}
                <span className="az-spaceship az-spaceship-1"><SpaceshipIcon /></span>
                {/* planets */}
                <span className="az-planet az-planet-1"></span>
                <span className="az-planet az-planet-2"></span>
                <span className="az-planet az-planet-3"></span>
                {/* bintang jatoh*/}
                <span className="az-meteor az-meteor-1">
                    <span className="az-meteor-line"></span>
                </span>
                <span className="az-meteor az-meteor-2">
                    <span className="az-meteor-line"></span>
                </span>
                <span className="az-meteor az-meteor-3">
                    <span className="az-meteor-line"></span>
                </span>
                {/* orbit rings */}
                <span className="hero-ring-a"></span>
                <span className="hero-ring-b"></span>
                <h1>{t("analyze.heroTitle")}</h1>
                <p>{t("analyze.heroDesc")}</p>
                <div className="hero-flow">
                    <span className="hero-flow-icon">
                        <CloudUploadIcon />
                    </span>
                    <span className="hero-flow-line" />
                    <span
                        className="hero-flow-icon hero-flow-icon-alt hero-flow-icon-pending"
                        style={{ background: "rgba(255, 255, 255, 0.12)", color: "rgba(255, 255, 255, 0.5)", border: "1.5px dashed rgba(255, 255, 255, 0.35)" }}
                    >
                        <CheckIcon size={24} />
                    </span>
                </div>
            </section>

            {/* Layout 2 kolom: input (kiri) + tips (kanan) */}
            <div className="analyze-layout">

                {/* Input card */}
                <section className="analyze-card analyze-card-main">
                    <span className="analyze-card-badge">
                        {t("analyze.inputBadge")}
                    </span>
                    <section className="analyzed-doom">

                        {/* Judul + hint (ikut tab aktif), di ATAS tab bar */}
                        <div className="analyze-panel" key={activeTab}>
                            <h2>{t(`analyze.tabMeta.${activeTab}.title`)}</h2>
                            <p className="analyze-panel-hint">{t(`analyze.tabMeta.${activeTab}.hint`)}</p>
                        </div>

                        {/* Tab bar horizontal */}
                        <div className="analyze-tabs">
                            {TABS.map((tab) => (
                                <button
                                    key={tab.id}
                                    type="button"
                                    className={`analyze-tab ${activeTab === tab.id ? "active" : ""}`}
                                    onClick={() => setActiveTab(tab.id)}
                                >
                                    {tab.icon}
                                    {t(`analyze.tabs.${tab.id}`)}
                                </button>
                            ))}
                        </div>

                        {/* ---------- Tab: Upload Foto ---------- */}
                        {activeTab === "foto" && (
                            <div className="analyze-panel">
                                <div
                                    className={`dropzone ${isDragging ? "dragging" : ""}`}
                                    onClick={() => fileInputRef.current?.click()}
                                    onDragOver={(e) => {
                                        e.preventDefault();
                                        setIsDragging(true);
                                    }}
                                    onDragLeave={() => setIsDragging(false)}
                                    onDrop={handleDrop}
                                >
                                    <span className="dropzone-icon">
                                        <CameraIcon />
                                    </span>
                                    <p className="dropzone-text">
                                        {fileName ? (
                                            <span className="dropzone-filename">{fileName}</span>
                                        ) : (
                                            t("analyze.dropHint")
                                        )}
                                    </p>
                                    <input
                                        ref={fileInputRef}
                                        type="file"
                                        accept="image/*"
                                        className="dropzone-input"
                                        onChange={(e) => handleFileSelect(e.target.files?.[0])}
                                    />
                                </div>
                                <AnalysisContextControls
                                    usiaBulan={usiaBulan}
                                    setUsiaBulan={setUsiaBulan}
                                    tipeTugas={tipeTugas}
                                    setTipeTugas={setTipeTugas}
                                    t={t}
                                    idPrefix="foto"
                                />
                                <button
                                    type="button"
                                    className="analyze-submit"
                                    disabled={!fileName || isLoading}
                                    onClick={handleAnalyze}
                                >
                                    {isLoading ? t("analyze.analyzing") : t("analyze.continue")}
                                </button>
                            </div>
                        )}

                        {/* ---------- Tab: Tulis Manual ---------- */}
                        {activeTab === "manual" && (
                            <div className="analyze-panel">
                                <HandwritingCanvas ref={canvasRef} onChangeHasDrawn={setHasDrawn} />
                                <AnalysisContextControls
                                    usiaBulan={usiaBulan}
                                    setUsiaBulan={setUsiaBulan}
                                    tipeTugas={tipeTugas}
                                    setTipeTugas={setTipeTugas}
                                    t={t}
                                    idPrefix="manual"
                                />
                                <button
                                    type="button"
                                    className="analyze-submit"
                                    disabled={!hasDrawn || isLoading}
                                    onClick={handleAnalyzeManual}
                                >
                                    {isLoading ? t("analyze.analyzing") : t("analyze.continue")}
                                </button>
                            </div>
                        )}

                        {/* ---------- Tab: Scan Kamera ---------- */}
                        {activeTab === "kamera" && (
                            <div className="analyze-panel">
                                {!cameraOpen && !capturedPhoto && (
                                    <>
                                        <div className="dropzone dropzone-camera">
                                            <span className="dropzone-icon">
                                                <CameraIcon />
                                            </span>
                                            <p className="dropzone-text">
                                                {t("analyze.camera.enable")}
                                            </p>
                                        </div>
                                        <button
                                            type="button"
                                            className="analyze-submit"
                                            onClick={() => setCameraOpen(true)}
                                        >
                                            {t("analyze.camera.open")}
                                        </button>
                                    </>
                                )}
                                {cameraOpen && (
                                    <CameraView
                                        onClose={() => setCameraOpen(false)}
                                        onCapture={(img) => {
                                            setCapturedPhoto(img);
                                            setCameraOpen(false);
                                        }}
                                    />
                                )}
                                {capturedPhoto && !cameraOpen && (
                                    <>
                                        <div className="camera-card-wrap">
                                            <div className="camera-card camera-card-static">
                                                <img src={capturedPhoto} alt={t("analyze.camera.scanAlt")} className="camera-video" />
                                                <button
                                                    type="button"
                                                    className="camera-close"
                                                    onClick={() => setCapturedPhoto(null)}
                                                    aria-label={t("analyze.camera.removePhoto")}
                                                >
                                                    <XIcon />
                                                </button>
                                            </div>
                                        </div>
                                        <AnalysisContextControls
                                            usiaBulan={usiaBulan}
                                            setUsiaBulan={setUsiaBulan}
                                            tipeTugas={tipeTugas}
                                            setTipeTugas={setTipeTugas}
                                            t={t}
                                            idPrefix="kamera"
                                        />
                                        <button
                                            type="button"
                                            className="analyze-submit"
                                            disabled={!capturedPhoto || isLoading}
                                            onClick={handleAnalyzeCamera}
                                        >
                                            {isLoading ? t("analyze.analyzing") : t("analyze.continue")}
                                        </button>
                                    </>
                                )}
                            </div>
                        )}
                    </section>
                </section>

                {/* Sidebar kanan: tips + contoh foto */}
                <div className="analyze-side">

                    {/* Tips hasil akurat */}
                    <aside className="analyze-card">
                        <span className="analyze-card-badge">
                            {t("analyze.tipsBadge")}
                        </span>
                        <div className="tip-grid">
                            {TIPS.map((tip) => (
                                <div key={tip.key} className={`tip-box ${tip.color}`}>
                                    <span className="tip-icon">
                                        {tipIcon(tip.icon)}
                                    </span>
                                    <div>
                                        <h3>{t(`analyze.tips.${tip.key}.title`)}</h3>
                                        <p>{t(`analyze.tips.${tip.key}.desc`)}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </aside>

                    {/* Tips foto tulisan tangan */}
                    <aside className="analyze-card">
                        <span className="analyze-card-badge">
                            {t("analyze.photoTipsBadge")}
                        </span>
                        <div className="photo-tip-grid">
                            {PHOTO_TIPS.map((tip) => (
                                <div key={tip.key} className={`photo-tip ${tip.color}`}>
                                    <span className="photo-tip-icon">
                                        {photoTipIcon(tip.icon)}
                                    </span>
                                    <div>
                                        <h3>{t(`analyze.photoTips.${tip.key}.title`)}</h3>
                                        <p>{t(`analyze.photoTips.${tip.key}.desc`)}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </aside>

                </div>

            </div>
        </main>
    );
}

export default AnalyzePage;