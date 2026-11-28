import React, { useState } from "react";

interface BeforeAfterPreviewProps {
  rawUrl?: string | null;
  renderedUrl?: string | null;
  isVideoRaw?: boolean;
}

export const BeforeAfterPreview: React.FC<BeforeAfterPreviewProps> = ({
  rawUrl,
  renderedUrl,
  isVideoRaw,
}) => {
  const [split, setSplit] = useState(50);

  if (!renderedUrl) {
    return (
      <div style={{ padding: 18, textAlign: "center", color: "#94a3b8", fontSize: 12 }}>
        Render a project to compare the raw input asset against the final graded &amp; composited MP4.
      </div>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8, width: "100%", height: "100%" }}>
      <div
        style={{
          position: "relative",
          flex: 1,
          minHeight: 240,
          background: "#05070c",
          borderRadius: 10,
          overflow: "hidden",
          border: "1px solid rgba(148,163,184,0.2)",
        }}
      >
        <video
          src={renderedUrl}
          controls
          autoPlay
          loop
          muted
          style={{ width: "100%", height: "100%", objectFit: "contain" }}
        />
        {rawUrl && (
          <div
            style={{
              position: "absolute",
              inset: 0,
              clipPath: `inset(0 ${100 - split}% 0 0)`,
              pointerEvents: "none",
              background: "#080a0f",
            }}
          >
            {isVideoRaw ? (
              <video src={rawUrl} autoPlay loop muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
            ) : (
              <img src={rawUrl} alt="Raw Source" style={{ width: "100%", height: "100%", objectFit: "contain" }} />
            )}
          </div>
        )}
        <div
          style={{
            position: "absolute",
            left: `${split}%`,
            top: 0,
            bottom: 0,
            width: 2,
            background: "#38bdf8",
            pointerEvents: "none",
          }}
        />
        <span
          style={{
            position: "absolute",
            top: 10,
            left: 12,
            background: "rgba(0,0,0,0.7)",
            padding: "2px 8px",
            borderRadius: 99,
            fontSize: 10,
            fontWeight: 700,
          }}
        >
          BEFORE (RAW)
        </span>
        <span
          style={{
            position: "absolute",
            top: 10,
            right: 12,
            background: "rgba(255,94,26,0.85)",
            padding: "2px 8px",
            borderRadius: 99,
            fontSize: 10,
            fontWeight: 700,
          }}
        >
          AFTER (VERSAPYX MASTER)
        </span>
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 11, color: "#94a3b8" }}>
        <span>Split Compare</span>
        <input
          type="range"
          min={5}
          max={95}
          value={split}
          onChange={(e) => setSplit(Number(e.target.value))}
          style={{ flex: 1 }}
        />
        <span>{split}%</span>
      </div>
    </div>
  );
};
