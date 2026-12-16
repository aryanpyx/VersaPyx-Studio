import React, { useRef, useState } from "react";
import {
  Flag,
  Magnet,
  MousePointer2,
  Pause,
  Play,
  Plus,
  Redo2,
  Scissors,
  Trash2,
  Type,
  Undo2,
  ZoomIn,
  ZoomOut,
} from "lucide-react";
import { CaptionSegmentSpec, TimelineClipSpec } from "@compositions/types";

interface TimelineDockProps {
  projectId: string | null;
  clips: TimelineClipSpec[];
  captions?: CaptionSegmentSpec[];
  durationSec: number;
  currentSec: number;
  fps: number;
  isPlaying?: boolean;
  onTogglePlay?: () => void;
  selectedClipId: string | null;
  onSelectClip: (clipId: string) => void;
  onSeek: (sec: number) => void;
  hasMusic: boolean;
  hasCaptions: boolean;
  vfxEnabled: boolean;
  onSplitClip?: (clipId: string, atSec: number) => void;
  onTrimClip?: (clipId: string, startSec: number, durationSec: number) => void;
  onDeleteClip?: (clipId: string, ripple: boolean) => void;
  onAddTitleClip?: () => void;
  onUndo?: () => void;
  onRedo?: () => void;
  markers?: number[];
  onAddMarker?: (sec: number) => void;
}

function formatTimecode(sec: number, fps: number): string {
  const s = Math.max(0, sec);
  const mins = Math.floor(s / 60);
  const rem = Math.floor(s % 60);
  const frames = Math.floor((s % 1) * fps);
  return `${String(mins).padStart(2, "0")}:${String(rem).padStart(2, "0")}:${String(frames).padStart(2, "0")}`;
}

export const TimelineDock: React.FC<TimelineDockProps> = ({
  projectId,
  clips,
  captions = [],
  durationSec,
  currentSec,
  fps,
  isPlaying = false,
  onTogglePlay,
  selectedClipId,
  onSelectClip,
  onSeek,
  hasMusic,
  hasCaptions,
  vfxEnabled,
  onSplitClip,
  onTrimClip,
  onDeleteClip,
  onAddTitleClip,
  onUndo,
  onRedo,
  markers: externalMarkers,
  onAddMarker,
}) => {
  const [tool, setTool] = useState<"select" | "razor">("select");
  const [snapOn, setSnapOn] = useState(true);
  const [zoom, setZoom] = useState(1.0);
  const [localMarkers, setLocalMarkers] = useState<number[]>([]);
  const markers = externalMarkers ?? localMarkers;
  const dragState = useRef<{
    clipId: string;
    mode: "move" | "trim-l" | "trim-r";
    startX: number;
    origStart: number;
    origDur: number;
    trackWidth: number;
  } | null>(null);

  const safeDur = Math.max(2, durationSec);
  const playheadPct = Math.min(100, Math.max(0, (currentSec / safeDur) * 100));

  const handleRulerClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const ratio = Math.min(1, Math.max(0, (e.clientX - rect.left) / Math.max(1, rect.width)));
    onSeek(ratio * safeDur);
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!dragState.current || !onTrimClip) return;
    const d = dragState.current;
    const deltaSec = ((e.clientX - d.startX) / Math.max(100, d.trackWidth)) * safeDur;
    let nextStart = d.origStart;
    let nextDur = d.origDur;

    if (d.mode === "move") {
      nextStart = Math.max(0, d.origStart + deltaSec);
      if (snapOn && Math.abs(nextStart - currentSec) < 0.25) nextStart = currentSec;
    } else if (d.mode === "trim-r") {
      nextDur = Math.max(0.3, d.origDur + deltaSec);
    } else if (d.mode === "trim-l") {
      const clampedDelta = Math.min(d.origDur - 0.3, Math.max(-d.origStart, deltaSec));
      nextStart = d.origStart + clampedDelta;
      nextDur = d.origDur - clampedDelta;
    }
    dragState.current.origStart = nextStart;
    dragState.current.origDur = nextDur;
    dragState.current.startX = e.clientX;
    onTrimClip(d.clipId, Number(nextStart.toFixed(2)), Number(nextDur.toFixed(2)));
  };

  const handleMouseUp = () => {
    dragState.current = null;
  };

  const renderTrackClips = (trackFilter: (track: string) => boolean, accentGrad: string) =>
    clips
      .filter((c) => trackFilter(c.track || "V1"))
      .map((c) => {
        const left = (c.start_sec / safeDur) * 100;
        const width = Math.max(1.8, (c.duration_sec / safeDur) * 100);
        const selected = c.clip_id === selectedClipId;
        return (
          <div
            key={c.clip_id}
            role="button"
            tabIndex={0}
            aria-label={`Clip ${c.clip_id}, ${c.duration_sec.toFixed(1)}s`}
            className="clip-block"
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onSelectClip(c.clip_id);
              } else if ((e.key === "Delete" || e.key === "Backspace") && onDeleteClip) {
                e.preventDefault();
                onDeleteClip(c.clip_id, true);
              }
            }}
            onClick={(e) => {
              e.stopPropagation();
              onSelectClip(c.clip_id);
              if (tool === "razor" && onSplitClip) {
                const rect = (e.currentTarget.parentElement as HTMLElement).getBoundingClientRect();
                const clickSec = ((e.clientX - rect.left) / Math.max(1, rect.width)) * safeDur;
                onSplitClip(c.clip_id, Number(clickSec.toFixed(2)));
              }
            }}
            onMouseDown={(e) => {
              if (tool !== "select" || !onTrimClip) return;
              const parentW = e.currentTarget.parentElement?.getBoundingClientRect().width || 800;
              dragState.current = {
                clipId: c.clip_id,
                mode: "move",
                startX: e.clientX,
                origStart: c.start_sec,
                origDur: c.duration_sec,
                trackWidth: parentW,
              };
            }}
            title={`${c.clip_id} (${c.duration_sec.toFixed(2)}s @ ${c.speed}x) · Click with Razor to split`}
            style={{
              left: `${left}%`,
              width: `${width}%`,
              cursor: tool === "razor" ? "crosshair" : "grab",
              background: selected ? "linear-gradient(135deg, #ff5e1a, #ea580c)" : accentGrad,
              border: selected ? "1.5px solid #ffd60a" : "1px solid rgba(255,255,255,0.16)",
              boxShadow: selected ? "0 0 12px rgba(255,214,10,0.3)" : "none",
            }}
          >
            {/* Left Trim Handle */}
            <div
              className="clip-trim-handle"
              onMouseDown={(e) => {
                e.stopPropagation();
                if (!onTrimClip) return;
                const parentW = e.currentTarget.parentElement?.parentElement?.getBoundingClientRect().width || 800;
                dragState.current = {
                  clipId: c.clip_id,
                  mode: "trim-l",
                  startX: e.clientX,
                  origStart: c.start_sec,
                  origDur: c.duration_sec,
                  trackWidth: parentW,
                };
              }}
            />
            <div
              style={{
                flex: 1,
                padding: "0 5px",
                fontSize: 10,
                fontWeight: 700,
                whiteSpace: "nowrap",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
            >
              {c.motion_overlay?.title || c.motion_overlay?.lowerThirdTitle || c.motion_overlay?.role || c.clip_id}
              {c.speed !== 1 ? ` · ${c.speed}x` : ""}
            </div>
            {/* Right Trim Handle */}
            <div
              className="clip-trim-handle"
              onMouseDown={(e) => {
                e.stopPropagation();
                if (!onTrimClip) return;
                const parentW = e.currentTarget.parentElement?.parentElement?.getBoundingClientRect().width || 800;
                dragState.current = {
                  clipId: c.clip_id,
                  mode: "trim-r",
                  startX: e.clientX,
                  origStart: c.start_sec,
                  origDur: c.duration_sec,
                  trackWidth: parentW,
                };
              }}
            />
          </div>
        );
      });

  const clipUnderPlayhead = clips.find((c) => currentSec > c.start_sec + 0.2 && currentSec < c.start_sec + c.duration_sec - 0.2);

  return (
    <div className="timeline-dock" onMouseMove={handleMouseMove} onMouseUp={handleMouseUp} onMouseLeave={handleMouseUp}>
      {/* NLE Action Toolbar */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "5px 12px",
          borderBottom: "1px solid rgba(148,163,184,0.12)",
          fontSize: 11,
          gap: 8,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <strong style={{ color: "#f8fafc", letterSpacing: "0.04em", marginRight: 4 }}>NLE TIMELINE</strong>
          {onTogglePlay && (
            <button className="btn btn-icon btn-primary" onClick={onTogglePlay} title="Play / Pause (Space)">
              {isPlaying ? <Pause size={12} /> : <Play size={12} />}
            </button>
          )}
          <span style={{ fontFamily: "JetBrains Mono, monospace", color: "#38bdf8", fontWeight: 700, marginRight: 8 }}>
            {formatTimecode(currentSec, fps)} / {formatTimecode(safeDur, fps)}
          </span>

          <button className={`btn btn-icon ${tool === "select" ? "btn-primary" : ""}`} onClick={() => setTool("select")} title="Select / Move / Trim (V)">
            <MousePointer2 size={12} /> Select
          </button>
          <button className={`btn btn-icon ${tool === "razor" ? "btn-accent" : ""}`} onClick={() => setTool("razor")} title="Razor Tool (C)">
            <Scissors size={12} /> Razor
          </button>
          <button
            className="btn btn-icon"
            disabled={!projectId || !clipUnderPlayhead || !onSplitClip}
            onClick={() => clipUnderPlayhead && onSplitClip?.(clipUnderPlayhead.clip_id, currentSec)}
            title="Split clip cleanly at playhead"
          >
            Split @ Playhead
          </button>
          <button className="btn btn-icon" disabled={!projectId || !onAddTitleClip} onClick={() => onAddTitleClip?.()}>
            <Plus size={12} /> <Type size={11} /> Title
          </button>
          <button className="btn btn-icon" disabled={!projectId || !selectedClipId || !onDeleteClip} onClick={() => selectedClipId && onDeleteClip?.(selectedClipId, true)}>
            <Trash2 size={12} /> Ripple Del
          </button>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <button className={`btn btn-icon ${snapOn ? "btn-primary" : ""}`} onClick={() => setSnapOn(!snapOn)}>
            <Magnet size={11} /> Snap
          </button>
          <button
            className="btn btn-icon"
            onClick={() => {
              const sec = Number(currentSec.toFixed(2));
              if (onAddMarker) onAddMarker(sec);
              else setLocalMarkers((m) => [...m, sec]);
            }}
            title="Add Marker at Playhead"
          >
            <Flag size={11} color="#fbbf24" />
          </button>
          <button className="btn btn-icon" disabled={!projectId || !onUndo} onClick={() => onUndo?.()} title="Undo Edit">
            <Undo2 size={12} />
          </button>
          <button className="btn btn-icon" disabled={!projectId || !onRedo} onClick={() => onRedo?.()} title="Redo Edit">
            <Redo2 size={12} />
          </button>
          <button className="btn btn-icon" onClick={() => setZoom((z) => Math.max(1.0, Number((z - 0.3).toFixed(1))))}>
            <ZoomOut size={12} />
          </button>
          <button className="btn btn-icon" onClick={() => setZoom((z) => Math.min(3.5, Number((z + 0.3).toFixed(1))))}>
            <ZoomIn size={12} />
          </button>
        </div>
      </div>

      {/* Track Container (horizontally scrollable when zoomed) */}
      <div style={{ position: "relative", flex: 1, overflow: "auto", padding: "6px 12px" }}>
        <div style={{ minWidth: `${zoom * 100}%`, position: "relative" }}>
          {/* Time Ruler */}
          <div
            onClick={handleRulerClick}
            style={{
              marginLeft: 96,
              height: 20,
              background: "#111624",
              borderRadius: 4,
              position: "relative",
              cursor: "pointer",
              marginBottom: 6,
              border: "1px solid rgba(148,163,184,0.14)",
            }}
          >
            {[0, 0.2, 0.4, 0.6, 0.8, 1].map((m) => (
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
            {markers.map((mSec, idx) => (
              <div
                key={idx}
                style={{
                  position: "absolute",
                  left: `${Math.min(99, (mSec / safeDur) * 100)}%`,
                  top: 0,
                  bottom: 0,
                  width: 3,
                  background: "#fbbf24",
                }}
                title={`Marker @ ${mSec}s`}
              />
            ))}
          </div>

          <TrackRow label="V1 Picture" color="#38bdf8">
            {renderTrackClips((t) => t === "V1" || (!t.startsWith("V2") && !t.startsWith("T") && !t.startsWith("A")), "linear-gradient(135deg, #2563eb, #0284c7)")}
          </TrackRow>

          <TrackRow label="V2 Overlays" color="#c084fc">
            {renderTrackClips((t) => t === "V2", "linear-gradient(135deg, #7c3aed, #a855f7)")}
            {!clips.some((c) => c.track === "V2") && (
              <div style={{ position: "absolute", inset: "3px 8px", display: "flex", alignItems: "center", fontSize: 10, color: vfxEnabled ? "#d8b4fe" : "#64748b", pointerEvents: "none" }}>
                {vfxEnabled ? "Three.Quarks 3D VFX + Kinetic Typography Layer Active" : "V2 Overlay / B-Roll Track"}
              </div>
            )}
          </TrackRow>

          <TrackRow label="T1 Captions" color="#fbbf24">
            {captions.length > 0 ? (
              captions.map((cap, idx) => {
                const left = (cap.start_sec / safeDur) * 100;
                const width = Math.max(1.2, ((cap.end_sec - cap.start_sec) / safeDur) * 100);
                return (
                  <div
                    key={`${cap.index}-${idx}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      onSeek(cap.start_sec);
                    }}
                    title={`${cap.start_sec.toFixed(2)}s: ${cap.text}`}
                    style={{
                      position: "absolute",
                      left: `${left}%`,
                      width: `${width}%`,
                      top: 3,
                      bottom: 3,
                      borderRadius: 4,
                      background: "rgba(251, 191, 36, 0.22)",
                      border: "1px solid rgba(251, 191, 36, 0.45)",
                      color: "#fde68a",
                      fontSize: 9.5,
                      padding: "0 4px",
                      display: "flex",
                      alignItems: "center",
                      overflow: "hidden",
                      whiteSpace: "nowrap",
                      textOverflow: "ellipsis",
                      cursor: "pointer",
                    }}
                  >
                    {cap.text}
                  </div>
                );
              })
            ) : (
              <div style={{ position: "absolute", inset: "3px 8px", display: "flex", alignItems: "center", fontSize: 10, color: hasCaptions ? "#fde68a" : "#64748b", pointerEvents: "none" }}>
                {hasCaptions ? "Word-Level Synchronized Captions (Click Edit Spec -> Captions to inspect)" : "Auto-generated subtitles when speech present"}
              </div>
            )}
          </TrackRow>

          <TrackRow label="A1 / A2 Audio" color="#34d399">
            <div style={{ position: "absolute", inset: "3px 8px", display: "flex", alignItems: "center", fontSize: 10, color: hasMusic ? "#a7f3d0" : "#64748b", pointerEvents: "none" }}>
              {hasMusic ? "Audio Track Master · EBU R128 Sidechain Ducked Bed" : "Procedural CC0 Score + Embedded Clip Audio Ready"}
            </div>
          </TrackRow>

          {/* Playhead Scrub Line */}
          <div
            style={{
              position: "absolute",
              left: `calc(96px + ${playheadPct}% * (100% - 96px) / 100%)`,
              top: 2,
              bottom: 2,
              width: 2,
              background: "#ff5e1a",
              boxShadow: "0 0 10px #ff5e1a",
              pointerEvents: "none",
            }}
          />
        </div>
      </div>
    </div>
  );
};

const TrackRow: React.FC<{ label: string; color: string; children: React.ReactNode }> = ({ label, color, children }) => (
  <div style={{ display: "flex", alignItems: "center", height: 29, marginBottom: 4 }}>
    <div style={{ width: 96, fontSize: 10, fontWeight: 700, color, paddingRight: 8, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
      {label}
    </div>
    <div style={{ flex: 1, height: "100%", background: "#101420", borderRadius: 6, position: "relative", border: "1px solid rgba(148,163,184,0.1)" }}>
      {children}
    </div>
  </div>
);
