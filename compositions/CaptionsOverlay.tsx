import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CaptionSegmentSpec } from "./types";

interface CaptionsOverlayProps {
  captions: CaptionSegmentSpec[];
  palette: Record<string, string>;
  typography: Record<string, unknown>;
  aspectRatio: string;
  hasLowerThird: boolean;
  captionScale?: number;
}

export const CaptionsOverlay: React.FC<CaptionsOverlayProps> = ({
  captions,
  palette,
  typography,
  aspectRatio,
  hasLowerThird,
  captionScale = 1.0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;

  if (!captions || captions.length === 0) return null;
  const active = captions.find((c) => nowSec >= c.start_sec && nowSec <= c.end_sec);
  if (!active) return null;

  const styleKind = String(typography.captionStyle || "bold-keyword-pop");
  if (styleKind === "none") return null;

  const accent = palette.accent || "#FFD60A";
  const primary = palette.primary || "#38BDF8";
  const textPrimary = palette.textPrimary || "#FFFFFF";
  const fontFamily = String(typography.bodyFont || "Inter, system-ui, sans-serif");
  const isVertical = aspectRatio === "9:16";

  // Collision-safe positioning: raise captions above lower-third zone if a lower third is active
  const bottomPct = isVertical ? 14 : hasLowerThird ? 15 : 8;

  const entryProgress = spring({
    frame: Math.max(0, Math.round((nowSec - active.start_sec) * fps)),
    fps,
    config: { damping: 18, stiffness: 260, mass: 0.8 },
  });
  const translateY = interpolate(entryProgress, [0, 1], [14, 0]);
  const opacity = interpolate(entryProgress, [0, 1], [0, 1]);

  return (
    <div
      style={{
        position: "absolute",
        left: "8%",
        right: "8%",
        bottom: `${bottomPct}%`,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        pointerEvents: "none",
        transform: `translateY(${translateY}px) scale(${captionScale})`,
        transformOrigin: "center bottom",
        opacity,
        zIndex: 40,
      }}
    >
      {active.speaker && (
        <div
          style={{
            fontFamily,
            fontSize: isVertical ? 18 : 16,
            fontWeight: 700,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            color: accent,
            marginBottom: 6,
            background: "rgba(10,12,18,0.78)",
            padding: "3px 10px",
            borderRadius: 999,
          }}
        >
          {active.speaker}
        </div>
      )}
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: isVertical ? "6px 10px" : "6px 12px",
          background: "rgba(9, 11, 17, 0.78)",
          backdropFilter: "blur(10px)",
          border: "1px solid rgba(255,255,255,0.14)",
          padding: isVertical ? "12px 20px" : "10px 22px",
          borderRadius: 14,
          boxShadow: "0 14px 36px rgba(0,0,0,0.45)",
          maxWidth: isVertical ? "92%" : "78%",
        }}
      >
        {(active.words && active.words.length > 0
          ? active.words
          : active.text.split(/\s+/).map((w, i) => ({
              word: w,
              start_sec: active.start_sec,
              end_sec: active.end_sec,
              highlight: i === 0,
            }))
        ).map((w, idx) => {
          const isSpoken = nowSec >= w.start_sec && nowSec <= w.end_sec + 0.12;
          const isPast = nowSec > w.end_sec + 0.12;
          const color = isSpoken ? accent : w.highlight && isPast ? primary : textPrimary;
          const scale = isSpoken ? 1.09 : 1.0;
          return (
            <span
              key={`${active.index}-${idx}`}
              style={{
                fontFamily,
                fontSize: isVertical ? 34 : 30,
                fontWeight: isSpoken || w.highlight ? 800 : 600,
                lineHeight: 1.25,
                color,
                transform: `scale(${scale})`,
                transition: "transform 80ms ease-out",
                textShadow: isSpoken ? `0 0 18px ${accent}66` : "0 2px 8px rgba(0,0,0,0.8)",
              }}
            >
              {w.word}
            </span>
          );
        })}
      </div>
    </div>
  );
};
