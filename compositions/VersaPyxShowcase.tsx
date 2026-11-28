import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { VfxParticles } from "./VfxParticles";

export interface VersaPyxShowcaseProps {
  width?: number;
  height?: number;
}

const COLORS = {
  bg: "#070412",
  card: "#100c20",
  violet: "#a855f7",
  cyan: "#38bdf8",
  amber: "#ff5e1a",
  gold: "#fbbf24",
  emerald: "#34d399",
  text: "#f8fafc",
  muted: "#94a3b8",
};

export const VersaPyxShowcase: React.FC<VersaPyxShowcaseProps> = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  // Seamless 3-act showcase across 135 frames (4.5s @ 30fps)
  const act1Opacity = interpolate(frame, [0, 8, 38, 46], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const act2Opacity = interpolate(frame, [42, 50, 84, 92], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const act3Opacity = interpolate(frame, [88, 96, 126, 135], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Act 1 animations
  const heroSpring = spring({ frame, fps, config: { damping: 14, stiffness: 180, mass: 0.9 } });
  const pillSpring = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 16, stiffness: 200 } });

  // Act 2 LUT wipe progress & Shorts captions
  const wipePct = interpolate(frame, [46, 82], [18, 86], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const activeWordIdx = Math.floor(Math.max(0, frame - 46) / 7) % 5;
  const words = ["AUTONOMOUS", "9:16", "SHORTS", "FACECAM", "LOCK"];

  // Act 3 waveform & 6-pass bars
  const qaSpring = spring({ frame: Math.max(0, frame - 92), fps, config: { damping: 15, stiffness: 170 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.bg,
        fontFamily: "Inter, system-ui, sans-serif",
        color: COLORS.text,
        overflow: "hidden",
      }}
    >
      {/* Dynamic Radial Glow Backdrop */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at 22% 28%, rgba(124,58,237,0.28) 0%, transparent 52%), radial-gradient(circle at 80% 72%, rgba(56,189,248,0.22) 0%, transparent 52%)",
        }}
      />

      {/* Subtle Tech Grid */}
      <AbsoluteFill
        style={{
          backgroundImage:
            "linear-gradient(rgba(168,85,247,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.06) 1px, transparent 1px)",
          backgroundSize: "40px 40px",
        }}
      />

      {/* Real Three.js + Three.Quarks + React Postprocessing Layer */}
      <VfxParticles
        width={width}
        height={height}
        primary="#a855f7"
        accent="#38bdf8"
        styleKind="embers"
        bloomIntensity={0.42}
      />

      {/* ACT 1: Kinetic Brand + Capabilities Reveal */}
      {act1Opacity > 0.01 && (
        <AbsoluteFill
          style={{
            opacity: act1Opacity,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: 40,
            zIndex: 25,
          }}
        >
          <div
            style={{
              padding: "6px 16px",
              borderRadius: 999,
              border: "1px solid rgba(56,189,248,0.45)",
              background: "rgba(56,189,248,0.12)",
              fontSize: 13,
              fontWeight: 700,
              letterSpacing: "0.14em",
              color: COLORS.cyan,
              marginBottom: 18,
              transform: `translateY(${interpolate(heroSpring, [0, 1], [18, 0])}px)`,
            }}
          >
            REMOTION 4 + THREE.QUARKS + BLENDER 5.3 + FFMPEG NVENC
          </div>

          <div
            style={{
              fontSize: 64,
              fontWeight: 900,
              letterSpacing: "-0.04em",
              lineHeight: 1.05,
              textAlign: "center",
              background: "linear-gradient(135deg, #ffffff 10%, #c084fc 55%, #38bdf8 95%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              transform: `scale(${interpolate(heroSpring, [0, 1], [0.9, 1])})`,
            }}
          >
            VERSAPYX STUDIO
          </div>

          <div
            style={{
              fontSize: 20,
              color: COLORS.muted,
              marginTop: 14,
              fontWeight: 500,
              textAlign: "center",
              transform: `translateY(${interpolate(pillSpring, [0, 1], [16, 0])}px)`,
            }}
          >
            From Single Prompt to Broadcast-Mastered Video in Minutes
          </div>

          <div
            style={{
              display: "flex",
              gap: 14,
              marginTop: 28,
              transform: `translateY(${interpolate(pillSpring, [0, 1], [22, 0])}px)`,
            }}
          >
            {[
              { label: "204 AI Skills", color: COLORS.violet },
              { label: "50 Presets & Styles", color: COLORS.cyan },
              { label: "16+ Local Voices", color: COLORS.emerald },
              { label: "6-Pass Auto QA", color: COLORS.gold },
            ].map((item) => (
              <div
                key={item.label}
                style={{
                  padding: "10px 18px",
                  borderRadius: 12,
                  background: "rgba(15, 23, 42, 0.85)",
                  border: `1px solid ${item.color}66`,
                  fontSize: 14,
                  fontWeight: 700,
                  color: item.color,
                  boxShadow: `0 0 24px ${item.color}22`,
                }}
              >
                {item.label}
              </div>
            ))}
          </div>
        </AbsoluteFill>
      )}

      {/* ACT 2: Color LUT Wipe + 9:16 Vertical Split-Facecam Engine */}
      {act2Opacity > 0.01 && (
        <AbsoluteFill
          style={{
            opacity: act2Opacity,
            display: "grid",
            gridTemplateColumns: "1.35fr 0.65fr",
            gap: 24,
            padding: 36,
            alignItems: "center",
            zIndex: 25,
          }}
        >
          {/* Left Card: 3D LUT Color Grading Live Split Comparison */}
          <div
            style={{
              height: "100%",
              borderRadius: 18,
              border: "1px solid rgba(168,85,247,0.4)",
              background: COLORS.card,
              overflow: "hidden",
              position: "relative",
              display: "flex",
              flexDirection: "column",
            }}
          >
            <div style={{ padding: "12px 18px", borderBottom: "1px solid rgba(148,163,184,0.12)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontSize: 13, fontWeight: 800, color: COLORS.text }}>8x DETERMINISTIC .CUBE 3D LUT ENGINE</span>
              <span style={{ fontSize: 11, fontWeight: 700, color: COLORS.amber }}>SKIN-TONE PROTECTED</span>
            </div>

            <div style={{ flex: 1, position: "relative", overflow: "hidden" }}>
              {/* Graded Side (Full) */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  background: "linear-gradient(135deg, #0f172a 0%, #1e1b4b 38%, #ff5e1a 100%)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <div style={{ width: 170, height: 170, borderRadius: "50%", background: "radial-gradient(circle at 35% 35%, #ffd60a, #ff5e1a 55%, #7c3aed 100%)", boxShadow: "0 0 60px rgba(255,94,26,0.55)" }} />
              </div>

              {/* Raw Flat Log Side (Clipped by wipePct) */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  clipPath: `inset(0 ${100 - wipePct}% 0 0)`,
                  background: "linear-gradient(135deg, #334155 0%, #475569 50%, #64748b 100%)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <div style={{ width: 170, height: 170, borderRadius: "50%", background: "radial-gradient(circle at 35% 35%, #cbd5e1, #94a3b8 55%, #64748b 100%)" }} />
              </div>

              {/* Wipe Line */}
              <div
                style={{
                  position: "absolute",
                  left: `${wipePct}%`,
                  top: 0,
                  bottom: 0,
                  width: 3,
                  background: COLORS.cyan,
                  boxShadow: `0 0 18px ${COLORS.cyan}`,
                }}
              />

              <div style={{ position: "absolute", top: 14, left: 14, padding: "4px 10px", borderRadius: 6, background: "rgba(0,0,0,0.72)", fontSize: 11, fontWeight: 700 }}>
                RAW LOG INPUT
              </div>
              <div style={{ position: "absolute", top: 14, right: 14, padding: "4px 10px", borderRadius: 6, background: "rgba(255,94,26,0.88)", fontSize: 11, fontWeight: 700 }}>
                TEAL &amp; ORANGE LUT
              </div>
            </div>
          </div>

          {/* Right Card: 9:16 Smart Shorts Split-Facecam Mockup */}
          <div
            style={{
              height: "100%",
              aspectRatio: "9 / 16",
              margin: "0 auto",
              borderRadius: 22,
              border: "2px solid rgba(56,189,248,0.55)",
              background: "#090d16",
              overflow: "hidden",
              display: "flex",
              flexDirection: "column",
              boxShadow: "0 18px 40px rgba(0,0,0,0.65)",
            }}
          >
            {/* Top Facecam zone */}
            <div style={{ flex: "0 0 33%", background: "linear-gradient(135deg, #1e1b4b, #312e81)", position: "relative", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <div style={{ width: 54, height: 54, borderRadius: "50%", border: "2px solid #38bdf8", background: "rgba(56,189,248,0.2)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 10, fontWeight: 800, color: "#38bdf8" }}>
                CAM
              </div>
              <div style={{ position: "absolute", top: 8, left: 8, padding: "3px 8px", borderRadius: 6, background: "#7c3aed", fontSize: 9, fontWeight: 800 }}>
                YUNET TRACKING
              </div>
            </div>
            {/* Glowing Neon Seam */}
            <div style={{ height: 4, background: "linear-gradient(90deg, #ff5e1a, #fbbf24, #38bdf8)" }} />
            {/* Gameplay / Canvas zone */}
            <div style={{ flex: 1, background: "radial-gradient(circle at 50% 45%, #164e63 0%, #090d16 80%)", position: "relative", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end", padding: 14 }}>
              <div style={{ position: "absolute", top: 14, padding: "4px 10px", borderRadius: 99, background: "rgba(0,0,0,0.65)", border: "1px solid rgba(251,191,36,0.5)", fontSize: 10, fontWeight: 800, color: COLORS.gold }}>
                9:16 REELS / SHORTS ENGINE
              </div>
              {/* Word-level Karaoke Pill */}
              <div style={{ display: "flex", flexWrap: "wrap", gap: 4, justifyContent: "center", marginBottom: 16 }}>
                {words.map((w, i) => (
                  <span
                    key={w}
                    style={{
                      padding: "3px 6px",
                      borderRadius: 5,
                      fontSize: 11,
                      fontWeight: 900,
                      background: i === activeWordIdx ? COLORS.gold : "rgba(15,23,42,0.85)",
                      color: i === activeWordIdx ? "#090d16" : "#f8fafc",
                      transform: i === activeWordIdx ? "scale(1.1)" : "scale(1)",
                    }}
                  >
                    {w}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* ACT 3: 6-Pass Automated Quality Gate + EBU R128 */}
      {act3Opacity > 0.01 && (
        <AbsoluteFill
          style={{
            opacity: act3Opacity,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            padding: "36px 56px",
            gap: 18,
            zIndex: 25,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <div style={{ fontSize: 12, fontWeight: 800, color: COLORS.emerald, letterSpacing: "0.14em" }}>BROADCAST DELIVERY VERIFICATION</div>
              <div style={{ fontSize: 34, fontWeight: 900, letterSpacing: "-0.03em" }}>6-PASS QUALITY GATE &amp; AUDIO MASTER</div>
            </div>
            <div style={{ padding: "10px 18px", borderRadius: 12, background: "rgba(52,211,153,0.14)", border: "1px solid rgba(52,211,153,0.45)", fontSize: 15, fontWeight: 800, color: COLORS.emerald }}>
              -14.0 LUFS • -1.5 dBTP
            </div>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 14 }}>
            {[
              ["01 Technical Editor", "FFprobe streams · 0 black frames", COLORS.cyan],
              ["02 Senior Creative", "Anti-slop · pacing diversity", COLORS.violet],
              ["03 Motion Designer", "Safe margins · typography bounds", COLORS.amber],
              ["04 Colourist", "Rec.709 · 3D LUT consistency", COLORS.gold],
              ["05 Sound Engineer", "Sidechain ducking · loudnorm", COLORS.emerald],
              ["06 Production Supervisor", "Subtitle sync · CC license audit", COLORS.cyan],
            ].map(([title, sub, col], idx) => {
              const barW = interpolate(qaSpring, [0, 1], [15, 100]);
              return (
                <div
                  key={title}
                  style={{
                    padding: 16,
                    borderRadius: 14,
                    background: "rgba(15, 23, 42, 0.88)",
                    border: `1px solid ${col}55`,
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, fontWeight: 800, color: col }}>
                    <span>{title}</span>
                    <span>PASS</span>
                  </div>
                  <div style={{ fontSize: 11, color: COLORS.muted, marginTop: 6, marginBottom: 10 }}>{sub}</div>
                  <div style={{ height: 5, borderRadius: 99, background: "#090d16", overflow: "hidden" }}>
                    <div style={{ width: `${Math.min(100, barW + idx * 2)}%`, height: "100%", background: col }} />
                  </div>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
