import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from "react";
import { useTranslation } from "react-i18next";

function PencilIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 20h9" />
            <path d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
        </svg>
    );
}

function EraserIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21" />
            <path d="M22 21H7" />
            <path d="m5 11 9 9" />
        </svg>
    );
}

function TrashIcon() {
    return (
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="3 6 5 6 21 6" />
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
        </svg>
    );
}

const HandwritingCanvas = forwardRef(function HandwritingCanvas({ onChangeHasDrawn, className = "", height = 420 }, ref) {
    const { t } = useTranslation();
    const containerRef = useRef(null);
    const canvasRef = useRef(null);
    const ctxRef = useRef(null);
    const isDrawingRef = useRef(false);
    const [isActiveDrawing, setIsActiveDrawing] = useState(false);
    const [hasDrawn, setHasDrawn] = useState(false);
    const [tool, setTool] = useState("pen");
    const [lineWidth, setLineWidth] = useState(3);

    useEffect(() => {
        const container = containerRef.current;
        const canvas = canvasRef.current;
        if (!container || !canvas) return;

        const setupCanvas = () => {
            const { clientWidth, clientHeight } = container;
            if (!clientWidth || !clientHeight) return;

            const dpr = window.devicePixelRatio || 1;
            const prevCanvas = document.createElement("canvas");
            const hadContent = canvas.width > 0 && canvas.height > 0;
            if (hadContent) {
                prevCanvas.width = canvas.width;
                prevCanvas.height = canvas.height;
                const prevCtx = prevCanvas.getContext("2d");
                prevCtx.drawImage(canvas, 0, 0);
            }

            canvas.width = clientWidth * dpr;
            canvas.height = clientHeight * dpr;
            const ctx = canvas.getContext("2d");
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.scale(dpr, dpr);
            ctx.lineCap = "round";
            ctx.lineJoin = "round";
            ctxRef.current = ctx;

            if (hadContent) {
                ctx.drawImage(prevCanvas, 0, 0, clientWidth, clientHeight);
            }
        };

        setupCanvas();
        window.addEventListener("resize", setupCanvas);
        return () => window.removeEventListener("resize", setupCanvas);
    }, []);

    function getPos(e) {
        const rect = canvasRef.current.getBoundingClientRect();
        return { x: e.clientX - rect.left, y: e.clientY - rect.top };
    }

    function handlePointerDown(e) {
        const ctx = ctxRef.current;
        if (!ctx) return;
        canvasRef.current.setPointerCapture(e.pointerId);
        isDrawingRef.current = true;
        setIsActiveDrawing(true);

        ctx.globalCompositeOperation = tool === "eraser" ? "destination-out" : "source-over";
        ctx.strokeStyle = "#1e293b";
        ctx.lineWidth = tool === "eraser" ? lineWidth * 4 : lineWidth;

        const { x, y } = getPos(e);
        ctx.beginPath();
        ctx.moveTo(x, y);
    }

    function handlePointerMove(e) {
        if (!isDrawingRef.current) return;
        const ctx = ctxRef.current;
        const { x, y } = getPos(e);
        ctx.lineTo(x, y);
        ctx.stroke();
        if (tool === "pen" && !hasDrawn) {
            setHasDrawn(true);
            onChangeHasDrawn?.(true);
        }
    }

    function handlePointerUp() {
        isDrawingRef.current = false;
        setIsActiveDrawing(false);
    }

    function handleClear() {
        const ctx = ctxRef.current;
        const canvas = canvasRef.current;
        if (!ctx || !canvas) return;
        const dpr = window.devicePixelRatio || 1;
        ctx.clearRect(0, 0, canvas.width / dpr, canvas.height / dpr);
        setHasDrawn(false);
        onChangeHasDrawn?.(false);
    }

    useImperativeHandle(ref, () => ({
        clear: handleClear,
        hasContent: () => hasDrawn,
        exportAsFile: (filename = "tulis-langsung.png") => {
            return new Promise((resolve, reject) => {
                const canvas = canvasRef.current;
                if (!canvas || !hasDrawn) {
                    resolve(null);
                    return;
                }

                // Tambahkan latar putih solid + ruang kosong 18% di atas
                // agar aman dari pemangkasan kop lembar kerja (15% atas) di backend OpenCV.
                const exportCanvas = document.createElement("canvas");
                const srcW = canvas.width;
                const srcH = canvas.height;
                const topPad = Math.round(srcH * 0.22);
                exportCanvas.width = srcW;
                exportCanvas.height = srcH + topPad;

                const eCtx = exportCanvas.getContext("2d");
                eCtx.fillStyle = "#ffffff";
                eCtx.fillRect(0, 0, exportCanvas.width, exportCanvas.height);
                eCtx.drawImage(canvas, 0, topPad);

                exportCanvas.toBlob((blob) => {
                    if (!blob) {
                        reject(new Error("Gagal mengekspor gambar kanvas."));
                        return;
                    }
                    resolve(new File([blob], filename, { type: "image/png" }));
                }, "image/png");
            });
        },
    }));

    return (
        <div className={`gc-handwriting-wrap ${className}`.trim()}>
            <div
                className={`signature-pad gc-modal-signature-pad ${isActiveDrawing ? "active-drawing" : ""}`}
                ref={containerRef}
                style={{ height }}
            >
                <canvas
                    ref={canvasRef}
                    className="signature-canvas"
                    onPointerDown={handlePointerDown}
                    onPointerMove={handlePointerMove}
                    onPointerUp={handlePointerUp}
                    onPointerLeave={handlePointerUp}
                />
                {!hasDrawn && (
                    <div className="signature-placeholder">
                        {t("analyze.pad.placeholder")}
                    </div>
                )}
            </div>

            <div className="signature-toolbar-bar">
                <button
                    type="button"
                    className={`tool-btn ${tool === "pen" ? "active" : ""}`}
                    onClick={() => setTool("pen")}
                    aria-label={t("analyze.pad.pen")}
                    title={t("analyze.pad.pen")}
                >
                    <PencilIcon />
                </button>

                <button
                    type="button"
                    className={`tool-btn ${tool === "eraser" ? "active" : ""}`}
                    onClick={() => setTool("eraser")}
                    aria-label={t("analyze.pad.eraser")}
                    title={t("analyze.pad.eraser")}
                >
                    <EraserIcon />
                </button>

                <div className="size-slider-wrap">
                    <span className="size-dot size-dot-sm" />
                    <input
                        type="range"
                        min="1"
                        max="8"
                        step="1"
                        value={lineWidth}
                        onChange={(e) => setLineWidth(Number(e.target.value))}
                        className="size-slider"
                        aria-label={t("analyze.pad.size")}
                    />
                    <span className="size-dot size-dot-lg" />
                </div>

                <span className="color-swatch" aria-hidden="true" />

                <button
                    type="button"
                    className="tool-btn tool-btn-danger"
                    onClick={handleClear}
                    disabled={!hasDrawn}
                    aria-label={t("analyze.pad.clearAll")}
                    title={t("analyze.pad.clearAll")}
                >
                    <TrashIcon />
                </button>
            </div>
        </div>
    );
});

export default HandwritingCanvas;
