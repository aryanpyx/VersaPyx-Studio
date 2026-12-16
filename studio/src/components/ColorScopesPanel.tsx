import React, { useEffect, useRef, useState } from "react";
import { Palette, Sliders, Sparkles } from "lucide-react";
import { ColorPreset } from "../api";
import { TimelineClipSpec } from "@compositions/types";

interface ColorScopesPanelProps {
  selectedClip: TimelineClipSpec | null;
  globalColorPreset: string;
  colorPresets: ColorPreset[];
  previewImageUrl?: string | null;
  onUpdateClipColor: (patch: Record<string, number | string>) => void;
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
  const scopeCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const [scopeSourceLabel, setScopeSourceLabel] = useState("Estimated from grade controls");
  const cg = (selectedClip?.color_grade || {}) as Record<string, number | string>;
  const exposure = Number(cg.exposure ?? 0);
  const contrast = Number(cg.contrast ?? 1);
  const saturation = Number(cg.saturation ?? 1);
  const temperature = Number(cg.temperature ?? 0);
  const tint = Number(cg.tint ?? 0);
  const highlights = Number(cg.highlights ?? 0);
  const shadows = Number(cg.shadows ?? 0);
  const vignette = Number(cg.vignette ?? 0.15);

  // Sample real RGB pixel histogram & luma waveform when an image preview URL exists
  useEffect(() => {
    const canvas = scopeCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const drawSyntheticFallback = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#070b12";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      for (let gx = 0; gx < 3; gx++) {
        ctx.strokeStyle = "rgba(148,163,184,0.12)";
        ctx.strokeRect(gx * (canvas.width / 3), 0, canvas.width / 3, canvas.height);
      }
      const colors = ["#ef4444", "#22c55e", "#38bdf8"];
      colors.forEach((col, chIdx) => {
        ctx.strokeStyle = col;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        const segW = canvas.width / 3;
        const baseX = chIdx * segW;
        for (let i = 0; i < 32; i++) {
          const x = baseX + (i / 31) * segW;
          const level = Math.max(0.06, Math.min(0.92, 0.45 + exposure * 0.25 + (chIdx === 0 ? temperature * 0.2 : chIdx === 2 ? -temperature * 0.2 : tint * 0.15) * 0.8 + Math.sin(i * 0.45 + chIdx) * 0.16 * contrast));
          const y = canvas.height - level * canvas.height;
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      });
      setScopeSourceLabel("Estimated (no raster image loaded)");
    };

    if (!previewImageUrl || /\.(mp4|mov|webm|mkv)(\?|$)/i.test(previewImageUrl)) {
      drawSyntheticFallback();
      return;
    }

    let cancelled = false;
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      if (cancelled) return;
      try {
        const off = document.createElement("canvas");
        off.width = 96;
        off.height = 54;
        const octx = off.getContext("2d");
        if (!octx) return drawSyntheticFallback();
        octx.filter = `brightness(${Math.max(0.2, 1 + exposure * 0.6)}) contrast(${contrast}) saturate(${saturation})`;
        octx.drawImage(img, 0, 0, off.width, off.height);
        const px = octx.getImageData(0, 0, off.width, off.height).data;
        const binsR = new Float32Array(32);
        const binsG = new Float32Array(32);
        const binsB = new Float32Array(32);
        for (let i = 0; i < px.length; i += 4) {
          binsR[Math.min(31, px[i] >> 3)] += 1;
          binsG[Math.min(31, px[i + 1] >> 3)] += 1;
          binsB[Math.min(31, px[i + 2] >> 3)] += 1;
        }
        const total = Math.max(1, px.length / 4);
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#070b12";
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        const drawChannel = (bins: Float32Array, chIdx: number, color: string) => {
          const segW = canvas.width / 3;
          const baseX = chIdx * segW;
          ctx.fillStyle = color;
          ctx.strokeStyle = color;
          const maxBin = Math.max(0.01, ...Array.from(bins)) / total;
          for (let b = 0; b < 32; b++) {
            const norm = Math.min(1, (bins[b] / total) / maxBin);
            const barH = Math.max(2, norm * (canvas.height - 6));
            const x = baseX + (b / 32) * segW;
            ctx.fillRect(x, canvas.height - barH, Math.max(1.5, segW / 34), barH);
          }
        };
        drawChannel(binsR, 0, "rgba(239, 68, 68, 0.85)");
        drawChannel(binsG, 1, "rgba(34, 197, 94, 0.85)");
        drawChannel(binsB, 2, "rgba(56, 189, 248, 0.85)");
        setScopeSourceLabel("Live RGB Parade (sampled frame pixels)");
      } catch {
        drawSyntheticFallback();
      }
    };
    img.onerror = () => {
      if (!cancelled) drawSyntheticFallback();
    };
    img.src = previewImageUrl;
    return () => {
      cancelled = true;
    };
  }, [previewImageUrl, exposure, contrast, saturation, temperature, tint]);

  const sliders: Array<{ key: string; label: string; min: number; max: number; step: number; val: number }> = [
    { key: "exposure", label: "Exposure", min: -0.8, max: 0.8, step: 0.02, val: exposure },
    { key: "contrast", label: "Contrast", min: 0.6, max: 1.6, step: 0.02, val: contrast },
    { key: "saturation", label: "Saturation", min: 0.0, max: 1.8, step: 0.02, val: saturation },
    { key: "temperature", label: "Temperature (Warm/Cool)", min: -1.0, max: 1.0, step: 0.05, val: temperature },
    { key: "tint", label: "Tint (Green/Magenta)", min: -1.0, max: 1.0, step: 0.05, val: tint },
    { key: "highlights", label: "Highlights", min: -1.0, max: 1.0, step: 0.05, val: highlights },
    { key: "shadows", label: "Shadows", min: -1.0, max: 1.0, step: 0.05, val: shadows },
    { key: "vignette", label: "Vignette", min: 0.0, max: 0.8, step: 0.02, val: vignette },
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {/* Live RGB Parade Scope */}
      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10, fontWeight: 700, color: "var(--text-muted)", marginBottom: 6 }}>
          <span>LIVE VIDEO SCOPES</span>
          <span style={{ color: "var(--accent-cyan)" }}>{scopeSourceLabel}</span>
        </div>
        <canvas
          ref={scopeCanvasRef}
          width={300}
          height={86}
          style={{ width: "100%", height: 86, borderRadius: 8, border: "1px solid var(--border-subtle)", display: "block" }}
        />
      </div>

      {/* Global 3D LUT Selector */}
      <div className="card" style={{ marginBottom: 0 }}>
        <strong style={{ fontSize: 11.5, display: "flex", alignItems: "center", gap: 6, marginBottom: 6 }}>
          <Palette size={13} color="#38bdf8" /> Master 3D LUT (.cube)
        </strong>
        <select className="select" value={globalColorPreset} onChange={(e) => onUpdateGlobalLut(e.target.value)}>
          {colorPresets.map((cp) => (
            <option key={cp.id} value={cp.id}>{cp.name}</option>
          ))}
        </select>
      </div>

      {/* Color Grading Wheels & Tone Sliders */}
      <div className="card" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <strong style={{ fontSize: 11.5, display: "flex", alignItems: "center", gap: 6 }}>
            <Sliders size={13} color="#fbbf24" /> {selectedClip ? `Clip Grade (${selectedClip.clip_id})` : "Select a Clip"}
          </strong>
          {selectedClip && (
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
                  vignette: 0.15,
                })
              }
            >
              <Sparkles size={11} /> Reset
            </button>
          )}
        </div>
        {sliders.map((sl) => (
          <div key={sl.key} style={{ marginBottom: 7 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10, color: "var(--text-muted)", marginBottom: 2 }}>
              <span>{sl.label}</span>
              <span style={{ fontFamily: "JetBrains Mono, monospace", color: "var(--text-main)" }}>{sl.val.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min={sl.min}
              max={sl.max}
              step={sl.step}
              disabled={!selectedClip}
              value={sl.val}
              onChange={(e) => onUpdateClipColor({ [sl.key]: Number(e.target.value) })}
              style={{ width: "100%" }}
            />
          </div>
        ))}
      </div>
    </div>
  );
};
