import { useEffect, useState } from "react";
import { createPortal } from "react-dom";

const DEFAULT_MESSAGES = [
  "Reading the handwriting…",
  "Checking stroke and spacing…",
  "Putting the results together…",
];

const STARS = [
  { x: 8, y: 12, s: 2, d: 0 },
  { x: 22, y: 70, s: 3, d: 0.8 },
  { x: 35, y: 28, s: 2, d: 1.4 },
  { x: 48, y: 88, s: 2, d: 0.3 },
  { x: 63, y: 16, s: 3, d: 1.1 },
  { x: 74, y: 62, s: 2, d: 1.9 },
  { x: 88, y: 24, s: 2, d: 0.6 },
  { x: 92, y: 80, s: 3, d: 1.6 },
  { x: 14, y: 46, s: 2, d: 2.2 },
  { x: 57, y: 52, s: 2, d: 0.9 },
];

/**
 * Props:
 *  - visible  : tampil / sembunyi
 *  - inline   : true  -> menutupi parent-nya saja (taruh di dalam modal/card)
 *               false -> fullscreen overlay (default)
 *  - messages : teks yang bergantian
 *  - interval : jeda ganti teks (ms)
 */
export default function LoadingResult({
  visible = true,
  inline = false,
  messages = DEFAULT_MESSAGES,
  interval = 2600,
}) {
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    if (!visible || messages.length < 2) return;
    const id = setInterval(() => setIdx((i) => (i + 1) % messages.length), interval);
    return () => clearInterval(id);
  }, [visible, messages.length, interval]);

  useEffect(() => {
    if (!visible) setIdx(0);
  }, [visible]);

  // kunci scroll halaman hanya untuk mode fullscreen
  useEffect(() => {
    if (!visible || inline) return;
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = prev;
    };
  }, [visible, inline]);

  if (!visible) return null;

  const content = (
    <div
      className={`al-overlay${inline ? " al-inline" : ""}`}
      role="status"
      aria-live="polite"
      aria-busy="true"
    >
      <style>{css}</style>

      {STARS.map((st, i) => (
        <span
          key={i}
          className="al-star"
          style={{
            left: `${st.x}%`,
            top: `${st.y}%`,
            width: st.s,
            height: st.s,
            animationDelay: `${st.d}s`,
          }}
        />
      ))}

      <div className="al-scene">
        <svg className="al-moon" viewBox="0 0 100 100" aria-hidden="true">
          <defs>
            <radialGradient id="alMoonGrad" cx="35%" cy="30%" r="80%">
              <stop offset="0%" stopColor="#f4f1e6" />
              <stop offset="100%" stopColor="#b9c4c2" />
            </radialGradient>
          </defs>
          <circle cx="50" cy="50" r="48" fill="url(#alMoonGrad)" />
          <circle cx="34" cy="38" r="9" fill="#a3b0ae" opacity="0.65" />
          <circle cx="64" cy="58" r="12" fill="#a3b0ae" opacity="0.55" />
          <circle cx="42" cy="70" r="5" fill="#a3b0ae" opacity="0.6" />
          <circle cx="70" cy="30" r="4" fill="#a3b0ae" opacity="0.6" />
        </svg>

        <div className="al-ring" />

        <div className="al-orbit">
          <div className="al-astro">
            <svg viewBox="0 0 64 64" aria-hidden="true">
              <rect x="10" y="26" width="14" height="22" rx="4" fill="#9fb3b1" />
              <rect x="18" y="30" width="30" height="24" rx="9" fill="#f4f1e6" />
              <rect x="40" y="34" width="14" height="8" rx="4" fill="#e3ded0" />
              <rect x="20" y="50" width="9" height="11" rx="4" fill="#e3ded0" />
              <rect x="34" y="50" width="9" height="11" rx="4" fill="#e3ded0" />
              <rect x="27" y="38" width="12" height="7" rx="2" fill="#2f7a72" />
              <circle cx="34" cy="20" r="15" fill="#f4f1e6" />
              <rect x="24" y="12" width="22" height="15" rx="7" fill="#17303f" />
              <ellipse cx="29" cy="17" rx="4" ry="2.5" fill="#5fb3a8" opacity="0.7" />
            </svg>
          </div>
        </div>
      </div>

      <p className="al-text" key={idx}>
        {messages[idx]}
      </p>
    </div>
  );

  // inline: dirender di tempatnya (di dalam modal). Fullscreen: lewat portal ke <body>.
  return inline ? content : createPortal(content, document.body);
}

const css = `
.al-overlay {
  position: fixed;
  inset: 0;
  z-index: 2147483647;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 40px;
  background: radial-gradient(ellipse at 50% 40%, #1e4455 0%, #12293a 55%, #0b1b27 100%);
}
.al-overlay.al-inline {
  position: absolute;
  z-index: 50;
  gap: 28px;
  border-radius: inherit;
  overflow: hidden;
}
.al-star {
  position: absolute;
  border-radius: 50%;
  background: #f4f1e6;
  opacity: 0.3;
  animation: al-twinkle 2.8s ease-in-out infinite;
}
.al-scene { position: relative; width: 240px; height: 240px; }
.al-inline .al-scene { width: 200px; height: 200px; }
.al-moon {
  position: absolute; top: 50%; left: 50%;
  width: 96px; height: 96px;
  transform: translate(-50%, -50%);
  filter: drop-shadow(0 0 22px rgba(95, 179, 168, 0.35));
}
.al-inline .al-moon { width: 80px; height: 80px; }
.al-ring {
  position: absolute; inset: 0; border-radius: 50%;
  border: 1.5px dashed rgba(244, 241, 230, 0.22);
}
.al-orbit { position: absolute; inset: 0; animation: al-spin 7s linear infinite; }
.al-astro {
  position: absolute; top: 0; left: 50%;
  width: 52px; height: 52px; margin: -26px 0 0 -26px;
  animation: al-spin-rev 7s linear infinite;
}
.al-astro svg {
  width: 100%; height: 100%; display: block;
  animation: al-bob 2.4s ease-in-out infinite;
}
.al-text {
  margin: 0; min-height: 1.4em;
  color: #f4f1e6; font-size: 1.05rem; font-weight: 600;
  letter-spacing: 0.01em; text-align: center;
  animation: al-fade 0.5s ease both;
}
@keyframes al-spin { to { transform: rotate(360deg); } }
@keyframes al-spin-rev { to { transform: rotate(-360deg); } }
@keyframes al-bob {
  0%, 100% { transform: translateY(-2px) rotate(-4deg); }
  50% { transform: translateY(2px) rotate(4deg); }
}
@keyframes al-twinkle { 0%, 100% { opacity: 0.15; } 50% { opacity: 0.8; } }
@keyframes al-fade {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}
@media (max-width: 480px) {
  .al-scene { width: 200px; height: 200px; }
  .al-moon { width: 80px; height: 80px; }
}
@media (prefers-reduced-motion: reduce) {
  .al-orbit, .al-astro, .al-astro svg, .al-star { animation-duration: 20s; }
  .al-text { animation: none; }
}
`;