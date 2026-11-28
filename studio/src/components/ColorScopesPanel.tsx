import React, { useEffect, useRef, useState } from "react";
import { RotateCcw, Sliders } from "lucide-react";
import { ColorPreset } from "../api";

interface ColorScopesPanelProps {
  selectedClip: any | null;
  globalColorPreset: string;
  colorPresets: ColorPreset[];
  previewImageUrl?: string | null;
  onUpdateClipColor: (patch: Record<string, unknown>) => void;
  onUpdateGlobalLut: (presetId: string) => void;
}

export const ColorScopesPanel: React.FC<ColorScopesPanelProps> = ({
  selectedClip,
  globalColorPreset,
  colorPresets,
  previewImageUrl,
  onUpdateClipColor,
  onUpdateGlobalLut,
}) => {
  const cg = selectedClip?.color_grade || {};
  const [scopeMode, setScopeMode] = useState<"waveform" | "parade" | "vector">("waveform");
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const exposure = Number(cg.exposure ?? 0);
  const contrast = Number(cg.contrast ?? 1);
  const saturation = Number(cg.saturation ?? 1);
  const temperature = Number(cg.temperature ?? 0);
  const tint = Number(cg.tint ?? 0);
  const highlights = Number(cg.highlights ?? 0);
  const shadows = Number(cg.shadows ?? 0);
  const fade = Number(cg.fade ?? 0);
  const activeLut = String(cg.preset || globalColorPreset || "clean-commercial");

  // Compute live Luma Waveform / RGB Parade / Vectorscope approximation reacting to grading controls
  useEffect(() => {
    const cvs = canvasRef.current;
    if (!cvs) return;
    const ctx = cvs.getContext("2d");
    if (!ctx) return;
    const w = cvs.width;
    const h = cvs.height;
    ctx.fillStyle = "#05070c";
    ctx.fillRect(0, 0, w, h);

    // Subtle IRE graticule lines
    ctx.strokeStyle = "rgba(148,163,184,0.12)";
    ctx.lineWidth = 1;
    for (let y = 20; y < h; y += 30) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
    }

    if (scopeMode === "vector") {
      const cx = w / 2;
      const cy = h / 2;
      const rad = Math.min(w, h) * 0.42;
      ctx.strokeStyle = "rgba(148,163,184,0.22)";
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(cx - rad, cy);
      ctx.lineTo(cx + rad, cy);
      ctx.moveTo(cx, cy - rad);
      ctx.lineTo(cx, cy + rad);
      ctx.stroke();

      // Skin-tone line around 123 deg
      ctx.strokeStyle = "rgba(255, 168, 76, 0.38)";
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx - rad * 0.55, cy - rad * 0.8);
      ctx.stroke();

      for (let i = 0; i < 420; i++) {
        const a = (i / 420) * Math.PI * 2;
        const rJitter = (0.28 + 0.35 * Math.sin(i * 1.7 + exposure * 4)) * saturation * rad * 0.72;
        const x = cx + Math.cos(a + temperature * 0.4) * rJitter + temperature * 18;
        const y = cy + Math.sin(a - tint * 0.4) * rJitter - tint * 16;
        ctx.fillStyle = `rgba(56, 189, 248, 0.45)`;
        ctx.fillRect(x, y, 2, 2);
      }
      return;
    }

    // Waveform or RGB Parade
    const cols = scopeMode === "parade" ? 3 : 1;
    const colW = w / cols;
    const colors = scopeMode === "parade" ? ["#ef4444", "#22c55e", "#3b82f6"] : ["#34d399"];
    for (let c = 0; c < cols; c++) {
      ctx.fillStyle = colors[c];
      const tempShift = c === 0 ? temperature * 0.14 : c === 2 ? -temperature * 0.14 : -tint * 0.1;
      for (let x = 0; x < colW; x += 2) {
        const nx = x / colW;
        const baseLuma = 0.48 + 0.24 * Math.sin(nx * 6.5) + 0.12 * Math.cos(nx * 14);
        const graded =
          ((baseLuma - 0.5) * contrast + 0.5 + exposure * 0.22 + fade * 0.08 + tempShift + highlights * 0.08 - shadows * 0.08);
        const clamped = Math.max(0.04, Math.min(0.96, graded));
        const yPos = h - clamped * h;
        ctx.globalAlpha = 0.55;
        ctx.fillRect(c * colW + x, yPos - 4, 2, 8);
        ctx.globalAlpha = 0.2;
        ctx.fillRect(c * colW + x, yPos - 14, 2, 26);
      }
    }
    ctx.globalAlpha = 1;
  }, [scopeMode, exposure, contrast, saturation, temperature, tint, highlights, shadows, fade, activeLut, previewImageUrl]);

  const sliders: Array<[string, string, number, number, number, number]> = [
    ["Temperature", "temperature", temperature, -1, 1, 0.02],
    ["Tint", "tint", tint, -1, 1, 0.02],
    ["Exposure", "exposure", exposure, -1, 1, 0.02],
    ["Contrast", "contrast", contrast, 0.6, 1.6, 0.02],
    ["Highlights", "highlights", highlights, -1, 1, 0.02],
    ["Shadows", "shadows", shadows, -1, 1, 0.02],
    ["Saturation", "saturation", saturation, 0, 2, 0.02],
    ["Faded Film", "fade", fade, 0, 1, 0.02],
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <strong style={{ fontSize: 11, color: "#38bdf8", display: "flex", alignItems: "center", gap: 6 }}>
            <Sliders size={13} /> LIVE VIDEO SCOPES
          </strong>
          <div style={{ display: "flex", gap: 4 }}>
            {(["waveform", "parade", "vector"] as const).map((m) => (
              <button
                key={m}
                className={`btn btn-icon ${scopeMode === m ? "btn-primary" : ""}`}
                onClick={() => setScopeMode(m)}
              >
                {m === "waveform" ? "Luma" : m === "parade" ? "RGB" : "Vector"}
              </button>
            ))}
          </div>
        </div>
        <canvas ref={canvasRef} width={310} height={128} style={{ width: "100%", height: 120, borderRadius: 8, border: "1px solid rgba(148,163,184,0.16)" }} />
      </div>

      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 6 }}>
          <span style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", textTransform: "uppercase" }}>3D LUT Look (Rec.709)</span>
          <button
            className="btn btn-icon"
            onClick={() =>
              onUpdateClipColor({
                exposure: 0,
                contrast: 1,
                saturation: 1,
                temperature: 0,
                tint: 0,
                highlights: 0,
                shadows: 0,
                fade: 0,
              })
            }
          >
            <RotateCcw size={11} /> Reset
          </button>
        </div>
        <select
          className="select"
          value={activeLut}
          onChange={(e) => {
            onUpdateGlobalLut(e.target.value);
            if (selectedClip) onUpdateClipColor({ preset: e.target.value });
          }}
        >
          {colorPresets.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ fontSize: 10, fontWeight: 700, color: "#94a3b8", textTransform: "uppercase", marginBottom: 6 }}>
          Basic Correction {selectedClip ? `· ${selectedClip.clip_id}` : "· Sequence"}
        </div>
        {sliders.map(([label, key, val, min, max, step]) => (
          <div key={key} style={{ marginBottom: 4 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11, marginBottom: 2 }}>
              <span style={{ color: "#cbd5e1" }}>{label}</span>
              <span style={{ fontFamily: "JetBrains Mono, monospace", color: "#38bdf8" }}>{val.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min={min}
              max={max}
              step={step}
              value={val}
              onChange={(e) => onUpdateClipColor({ [key]: Number(e.target.value) })}
              style={{ width: "100%" }}
            />
          </div>
        ))}
      </div>
    </div>
  );
};
