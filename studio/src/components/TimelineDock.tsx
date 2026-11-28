import React from "react";
import { TimelineClipSpec } from "@compositions/types";

interface TimelineDockProps {
  clips: TimelineClipSpec[];
  durationSec: number;
  currentSec: number;
  fps: number;
  selectedClipId: string | null;
  onSelectClip: (clipId: string) => void;
  onSeek: (sec: number) => void;
  hasMusic: boolean;
  hasCaptions: boolean;
  vfxEnabled: boolean;
}

export const TimelineDock: React.FC<TimelineDockProps> = ({
  clips,
  durationSec,
  currentSec,
  selectedClipId,
  onSelectClip,
  onSeek,
  hasMusic,
  hasCaptions,
  vfxEnabled,
}) => {
  const safeDur = Math.max(1, durationSec);
  const playheadPct = Math.min(100, Math.max(0, (currentSec / safeDur) * 100));

  const handleRulerClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const ratio = Math.min(1, Math.max(0, (e.clientX - rect.left) / Math.max(1, rect.width)));
    onSeek(ratio * safeDur);
  };

  return (
    <div className="timeline-dock">
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "6px 14px",
          borderBottom: "1px solid rgba(148,163,184,0.12)",
          fontSize: 11,
          color: "#94a3b8",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <strong style={{ color: "#f8fafc", letterSpacing: "0.04em" }}>MULTI-TRACK TIMELINE</strong>
          <span style={{ fontFamily: "JetBrains Mono, monospace" }}>
            {currentSec.toFixed(2)}s / {safeDur.toFixed(2)}s
          </span>
        </div>
        <span>{clips.length} clips · Click ruler to scrub</span>
      </div>

      <div style={{ position: "relative", flex: 1, overflowY: "auto", padding: "6px 12px" }}>
        {/* Time ruler */}
        <div
          onClick={handleRulerClick}
          style={{
            marginLeft: 92,
            height: 20,
            background: "#111622",
            borderRadius: 4,
            position: "relative",
            cursor: "pointer",
            marginBottom: 6,
            border: "1px solid rgba(148,163,184,0.12)",
          }}
        >
          {[0, 0.25, 0.5, 0.75, 1].map((m) => (
            <span
              key={m}
              style={{
                position: "absolute",
                left: `${m * 95}%`,
                top: 2,
                fontSize: 10,
                fontFamily: "JetBrains Mono, monospace",
                color: "#64748b",
              }}
            >
              {(m * safeDur).toFixed(1)}s
            </span>
          ))}
        </div>

        {/* Video Track V1 */}
        <TrackRow label="V1 Picture" color="#38bdf8">
          {clips.map((c) => {
            const left = (c.start_sec / safeDur) * 100;
            const width = Math.max(2, (c.duration_sec / safeDur) * 100);
            const selected = c.clip_id === selectedClipId;
            return (
              <div
                key={c.clip_id}
                onClick={() => {
                  onSelectClip(c.clip_id);
                  onSeek(c.start_sec);
                }}
                title={`${c.scene_id} (${c.duration_sec.toFixed(2)}s) · ${c.camera_motion}`}
                style={{
                  position: "absolute",
                  left: `${left}%`,
                  width: `${width}%`,
                  top: 2,
                  bottom: 2,
                  borderRadius: 5,
                  padding: "3px 6px",
                  fontSize: 10,
                  fontWeight: 600,
                  overflow: "hidden",
                  whiteSpace: "nowrap",
                  textOverflow: "ellipsis",
                  cursor: "pointer",
                  background: selected
                    ? "linear-gradient(135deg, #ff5e1a, #ea580c)"
                    : "linear-gradient(135deg, #1d4ed8, #0284c7)",
                  border: selected ? "1px solid #ffd60a" : "1px solid rgba(255,255,255,0.15)",
                }}
              >
                {c.motion_overlay?.title || c.motion_overlay?.role || c.clip_id}
              </div>
            );
          })}
        </TrackRow>

        {/* Motion / VFX Track V2 */}
        <TrackRow label="V2 VFX / Type" color="#a855f7">
          <div
            style={{
              position: "absolute",
              inset: "3px 0",
              borderRadius: 5,
              background: vfxEnabled ? "rgba(168, 85, 247, 0.28)" : "rgba(71, 85, 105, 0.25)",
              border: "1px dashed rgba(192,132,252,0.45)",
              display: "flex",
              alignItems: "center",
              paddingLeft: 8,
              fontSize: 10,
              color: "#e9d5ff",
            }}
          >
            {vfxEnabled ? "Remotion Kinetic Typography + Three.Quarks Particles + Postprocessing" : "VFX Layer Muted"}
          </div>
        </TrackRow>

        {/* Captions Track */}
        <TrackRow label="T1 Captions" color="#fbbf24">
          <div
            style={{
              position: "absolute",
              inset: "3px 0",
              borderRadius: 5,
              background: hasCaptions ? "rgba(251, 191, 36, 0.22)" : "rgba(71, 85, 105, 0.18)",
              border: "1px solid rgba(251, 191, 36, 0.35)",
              display: "flex",
              alignItems: "center",
              paddingLeft: 8,
              fontSize: 10,
              color: "#fde68a",
            }}
          >
            {hasCaptions ? "WhisperX Word-Timed Captions Active" : "Auto-generated when speech or script present"}
          </div>
        </TrackRow>

        {/* Audio Track */}
        <TrackRow label="A1 Soundtrack" color="#10b981">
          <div
            style={{
              position: "absolute",
              inset: "3px 0",
              borderRadius: 5,
              background: hasMusic ? "rgba(16, 185, 129, 0.24)" : "rgba(71, 85, 105, 0.2)",
              border: "1px solid rgba(52, 211, 153, 0.4)",
              display: "flex",
              alignItems: "center",
              paddingLeft: 8,
              fontSize: 10,
              color: "#a7f3d0",
            }}
          >
            {hasMusic ? "Beat-Synced Score + EBU R128 Loudnorm + Ducking" : "Procedural CC0 Score Ready"}
          </div>
        </TrackRow>

        {/* Global Playhead line */}
        <div
          style={{
            position: "absolute",
            left: `calc(92px + ${playheadPct}% * (100% - 104px) / 100%)`,
            top: 4,
            bottom: 4,
            width: 2,
            background: "#ff5e1a",
            boxShadow: "0 0 8px #ff5e1a",
            pointerEvents: "none",
          }}
        />
      </div>
    </div>
  );
};

const TrackRow: React.FC<{ label: string; color: string; children: React.ReactNode }> = ({
  label,
  color,
  children,
}) => (
  <div style={{ display: "flex", alignItems: "center", height: 28, marginBottom: 4 }}>
    <div
      style={{
        width: 92,
        fontSize: 10,
        fontWeight: 600,
        color,
        paddingRight: 8,
        whiteSpace: "nowrap",
        overflow: "hidden",
        textOverflow: "ellipsis",
      }}
    >
      {label}
    </div>
    <div
      style={{
        flex: 1,
        height: "100%",
        background: "#111520",
        borderRadius: 5,
        position: "relative",
        border: "1px solid rgba(148,163,184,0.1)",
      }}
    >
      {children}
    </div>
  </div>
);
