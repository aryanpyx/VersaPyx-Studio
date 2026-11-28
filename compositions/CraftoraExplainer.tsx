import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionsOverlay } from "./CaptionsOverlay";
import { CaptionSegmentSpec, resolveMediaSrc } from "./types";

export interface CraftoraBeatSpec {
  id: string;
  start_sec: number;
  duration_sec: number;
  start_frame: number;
  duration_frames: number;
  vo_start_sec: number;
  vo_end_sec: number;
  display_text: string;
}

export interface CraftoraExplainerProps {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  duration_sec: number;
  total_frames: number;
  masterAudioPath?: string;
  assetBaseUrl?: string;
  beats: CraftoraBeatSpec[];
  captions: CaptionSegmentSpec[];
  assets: Record<string, string>;
}

const C = {
  paper: "#F5F3FF",
  surface: "#FFFFFF",
  ink: "#0D0E14",
  darkCard: "#0C0E16",
  violet: "#5B3DF5",
  violetSoft: "#EDE9FE",
  lime: "#C9F73B",
  limeDark: "#84CC16",
  coral: "#FF5E62",
  coralSoft: "#FFE4E6",
  muted: "#64748B",
  borderSoft: "#E2E8F0",
};

const FONT_HEAD = "Space Grotesk, Inter, system-ui, sans-serif";
const FONT_BODY = "Inter, system-ui, sans-serif";
const FONT_MONO = "JetBrains Mono, monospace";

/** Crisp geometric Craftora 3D-hexagon SVG mark faithfully reproducing site branding. */
const CraftoraLogoMark: React.FC<{ size?: number }> = ({ size = 48 }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
    <defs>
      <linearGradient id="cg1" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#06B6D4" />
        <stop offset="52%" stopColor="#4F46E5" />
        <stop offset="100%" stopColor="#7C3AED" />
      </linearGradient>
    </defs>
    <path
      d="M32 4L56 17.8V26L46 20.3V21.8L32 13.8L18 21.8V42.2L32 50.2L46 42.2V38L56 43.8V46.2L32 60L8 46.2V17.8L32 4Z"
      fill="url(#cg1)"
    />
    <path d="M18 21.8L32 13.8V4L8 17.8L18 21.8Z" fill="#22D3EE" fillOpacity="0.65" />
    <path d="M8 17.8L18 21.8V42.2L8 46.2V17.8Z" fill="#4338CA" fillOpacity="0.85" />
    <path
      d="M27.5 27.5L23 32L27.5 36.5M36.5 27.5L41 32L36.5 36.5M33.5 26L30.5 38"
      stroke="#4F46E5"
      strokeWidth="3.2"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

const CraftoraWordmarkHeader: React.FC<{ subtle?: boolean; dark?: boolean }> = ({ dark }) => (
  <div
    style={{
      position: "absolute",
      top: 32,
      left: 56,
      right: 56,
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      zIndex: 35,
      pointerEvents: "none",
    }}
  >
    <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
      <CraftoraLogoMark size={38} />
      <span
        style={{
          fontFamily: FONT_HEAD,
          fontSize: 24,
          fontWeight: 800,
          letterSpacing: "-0.03em",
          color: dark ? "#FFFFFF" : C.ink,
        }}
      >
        craftora
      </span>
    </div>
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 8,
        padding: "7px 16px",
        borderRadius: 999,
        background: dark ? "rgba(255,255,255,0.08)" : C.surface,
        border: `1.5px solid ${dark ? "rgba(255,255,255,0.16)" : C.ink}`,
        fontFamily: FONT_MONO,
        fontSize: 13,
        fontWeight: 700,
        color: dark ? C.lime : C.ink,
      }}
    >
      <span style={{ width: 8, height: 8, borderRadius: "50%", background: C.lime }} />
      craftora.tech
    </div>
  </div>
);

const PaperWorld: React.FC<{ dark?: boolean; accentGlow?: string }> = ({ dark, accentGlow }) => {
  const frame = useCurrentFrame();
  const driftX = interpolate(Math.sin(frame * 0.025), [-1, 1], [-40, 40]);
  const driftY = interpolate(Math.cos(frame * 0.02), [-1, 1], [-24, 24]);

  if (dark) {
    return (
      <AbsoluteFill style={{ backgroundColor: C.darkCard, overflow: "hidden" }}>
        <AbsoluteFill
          style={{
            backgroundImage: "radial-gradient(rgba(148,163,184,0.12) 1.5px, transparent 1.5px)",
            backgroundSize: "30px 30px",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: `calc(50% + ${driftX}px)`,
            top: `calc(42% + ${driftY}px)`,
            transform: "translate(-50%, -50%)",
            width: 980,
            height: 620,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${accentGlow || C.violet}33 0%, ${C.lime}14 38%, transparent 72%)`,
            filter: "blur(36px)",
          }}
        />
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ backgroundColor: C.paper, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          backgroundImage: "radial-gradient(#D8D1F8 1.6px, transparent 1.6px)",
          backgroundSize: "28px 28px",
        }}
      />
      <div
        style={{
          position: "absolute",
          right: `${-120 + driftX}px`,
          top: `${-120 + driftY}px`,
          width: 720,
          height: 720,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(91,61,245,0.16) 0%, transparent 70%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: `${-140 - driftX}px`,
          bottom: `${-140 - driftY}px`,
          width: 660,
          height: 660,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(201,247,59,0.20) 0%, transparent 70%)",
        }}
      />
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 1: HOOK & INTRO ---------------- */
const SceneHook: React.FC<{ durFrames: number }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phase2 = frame >= 68;
  const probEnter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const probExit = interpolate(frame, [56, 70], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const strikeW = interpolate(frame, [26, 52], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const revealSpring = spring({
    frame: Math.max(0, frame - 68),
    fps,
    config: { damping: 16, stiffness: 210, mass: 0.85 },
  });
  const logoZoom = interpolate(revealSpring, [0, 1], [1.45, 1.0]);
  const exitScale = interpolate(frame, [Math.max(0, durFrames - 10), durFrames], [1, 0.94], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ transform: `scale(${exitScale})` }}>
      <PaperWorld />
      {!phase2 && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 60,
            opacity: probExit,
            transform: `translateY(${interpolate(probEnter, [0, 1], [32, 0])}px)`,
          }}
        >
          <div
            style={{
              background: C.surface,
              border: `2.5px solid ${C.ink}`,
              boxShadow: `0 10px 0 ${C.ink}`,
              borderRadius: 24,
              padding: "34px 52px",
              maxWidth: 1080,
              textAlign: "center",
              position: "relative",
            }}
          >
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 8,
                padding: "6px 14px",
                borderRadius: 999,
                background: C.coralSoft,
                color: C.coral,
                fontFamily: FONT_MONO,
                fontSize: 15,
                fontWeight: 700,
                marginBottom: 18,
              }}
            >
              SUNDAY 11:59 PM · DEMO OVER
            </div>
            <div
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 54,
                fontWeight: 800,
                color: C.ink,
                letterSpacing: "-0.04em",
                lineHeight: 1.1,
                whiteSpace: "nowrap",
                position: "relative",
              }}
            >
              Dead group chat. Forgotten repo.
              <div
                style={{
                  position: "absolute",
                  left: "-1%",
                  top: "52%",
                  height: 7,
                  width: `${strikeW * 1.02}%`,
                  background: C.coral,
                  borderRadius: 99,
                  transform: "translateY(-50%) rotate(-0.8deg)",
                }}
              />
            </div>
          </div>
        </AbsoluteFill>
      )}

      {phase2 && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 60,
            opacity: interpolate(revealSpring, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            transform: `scale(${logoZoom})`,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 24,
              background: C.surface,
              border: `3px solid ${C.ink}`,
              boxShadow: `0 12px 0 ${C.ink}`,
              borderRadius: 32,
              padding: "28px 54px",
            }}
          >
            <CraftoraLogoMark size={86} />
            <span
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 82,
                fontWeight: 800,
                letterSpacing: "-0.045em",
                color: C.ink,
              }}
            >
              craftora
            </span>
          </div>
          <div
            style={{
              marginTop: 22,
              padding: "10px 26px",
              borderRadius: 999,
              background: C.lime,
              border: `2px solid ${C.ink}`,
              fontFamily: FONT_HEAD,
              fontSize: 22,
              fontWeight: 800,
              color: C.ink,
              transform: `translateY(${interpolate(revealSpring, [0, 1], [18, 0])}px)`,
            }}
          >
            Outlast the weekend. Ship for real.
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 2: SCALE & TRACTION ---------------- */
const SceneScale: React.FC<{ durFrames: number; heroIlluSrc?: string | null }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 190, mass: 0.9 } });
  const barEnter = spring({
    frame: Math.max(0, frame - 36),
    fps,
    config: { damping: 17, stiffness: 185, mass: 0.9 },
  });
  const cardsEnter = spring({
    frame: Math.max(0, frame - 115),
    fps,
    config: { damping: 16, stiffness: 190, mass: 0.9 },
  });

  const numEase = interpolate(frame, [42, 130], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const prize = Math.round(68 * numEase);
  const builders = Math.round(3450 * numEase).toLocaleString("en-US");
  const hosted = Math.round(32 * numEase);
  const underlineW = interpolate(frame, [16, 48], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const outFade = interpolate(frame, [Math.max(0, durFrames - 8), durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: outFade }}>
      <PaperWorld />
      <CraftoraWordmarkHeader />
      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "12%",
          bottom: "15%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 30,
        }}
      >
        <div
          style={{
            textAlign: "center",
            transform: `translateY(${interpolate(enter, [0, 1], [30, 0])}px)`,
            opacity: enter,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "6px 18px",
              borderRadius: 999,
              background: C.surface,
              border: `1.5px solid ${C.borderSoft}`,
              fontFamily: FONT_BODY,
              fontSize: 16,
              fontWeight: 700,
              color: C.violet,
              marginBottom: 14,
            }}
          >
            INDIA'S BUILDATHON PLATFORM
          </div>
          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: 64,
              fontWeight: 800,
              letterSpacing: "-0.04em",
              lineHeight: 1.06,
              color: C.ink,
            }}
          >
            Your one home for every{" "}
            <span style={{ position: "relative", color: C.violet, display: "inline-block" }}>
              sprint
              <span
                style={{
                  position: "absolute",
                  left: 0,
                  bottom: -6,
                  height: 9,
                  width: `${underlineW}%`,
                  background: C.lime,
                  borderRadius: 99,
                }}
              />
            </span>{" "}
            and hackathon
          </div>
        </div>

        {/* Obsidian Stats Monolith */}
        <div
          style={{
            width: "100%",
            maxWidth: 1380,
            background: C.ink,
            borderRadius: 26,
            padding: "32px 46px",
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 24,
            boxShadow: "0 22px 54px rgba(13,14,20,0.22)",
            transform: `translateY(${interpolate(barEnter, [0, 1], [44, 0])}px)`,
            opacity: barEnter,
          }}
        >
          {[
            { val: `₹${prize}L`, plus: "+", label: "Live prize pools" },
            { val: `${builders}`, plus: "+", label: "Builders enrolled" },
            { val: `${hosted}`, plus: "", label: "Sprints & hackathons" },
            { val: "2026", plus: "", label: "National launch year" },
          ].map((stat, idx) => (
            <div
              key={idx}
              style={{
                borderLeft: idx === 0 ? "none" : "1px solid rgba(255,255,255,0.12)",
                paddingLeft: idx === 0 ? 0 : 28,
              }}
            >
              <div style={{ fontFamily: FONT_HEAD, fontSize: 58, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.03em" }}>
                {stat.val}
                {stat.plus && <span style={{ color: C.lime }}>{stat.plus}</span>}
              </div>
              <div style={{ fontFamily: FONT_BODY, fontSize: 17, color: "#94A3B8", marginTop: 4 }}>{stat.label}</div>
            </div>
          ))}
        </div>

        {/* Floating Live Programmes Pills */}
        <div
          style={{
            display: "flex",
            gap: 22,
            transform: `translateY(${interpolate(cardsEnter, [0, 1], [28, 0])}px)`,
            opacity: cardsEnter,
          }}
        >
          {[
            { title: "IETE Sprint of Code", badge: "20,000 USDC", tone: C.violetSoft, color: C.violet },
            { title: "Vayuthon 2026 · 24-Hr", badge: "₹1,00,000 Pool", tone: C.coralSoft, color: C.coral },
            { title: "Nakshatra Build-A-Thon", badge: "Live Registration", tone: "#ECFCCB", color: "#4D7C0F" },
          ].map((item, i) => (
            <div
              key={i}
              style={{
                background: C.surface,
                border: `2px solid ${C.ink}`,
                boxShadow: `0 5px 0 ${C.ink}`,
                borderRadius: 16,
                padding: "14px 22px",
                display: "flex",
                alignItems: "center",
                gap: 14,
              }}
            >
              <span style={{ fontFamily: FONT_HEAD, fontSize: 18, fontWeight: 800, color: C.ink }}>{item.title}</span>
              <span
                style={{
                  background: item.tone,
                  color: item.color,
                  fontFamily: FONT_MONO,
                  fontSize: 13,
                  fontWeight: 700,
                  padding: "4px 12px",
                  borderRadius: 999,
                }}
              >
                {item.badge}
              </span>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 3: SQUADS & LIVING PROJECTS ---------------- */
const SceneSquadsProjects: React.FC<{ durFrames: number }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const splitEnter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const clicked = frame >= 48;
  const pressScale = frame >= 45 && frame <= 49 ? 0.93 : 1.0;

  // Animated cursor glide (0 -> 45 frames glides to Approve button)
  const cursorX = interpolate(frame, [12, 42], [290, 445], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const cursorY = interpolate(frame, [12, 42], [260, 74], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const cursorOpacity = interpolate(frame, [8, 16, 62, 74], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const rightEnter = spring({
    frame: Math.max(0, frame - 82),
    fps,
    config: { damping: 17, stiffness: 195, mass: 0.9 },
  });

  const c1 = frame >= 102;
  const c2 = frame >= 122;
  const c3 = frame >= 142;

  const exitOpacity = interpolate(frame, [Math.max(0, durFrames - 8), durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: exitOpacity }}>
      <PaperWorld />
      <CraftoraWordmarkHeader />

      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "14%",
          bottom: "17%",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 44,
          alignItems: "center",
        }}
      >
        {/* Left Card: Real Squad & Approval Flow */}
        <div
          style={{
            background: C.violetSoft,
            borderRadius: 28,
            padding: 26,
            border: `2.5px solid ${C.ink}`,
            boxShadow: `0 10px 0 ${C.ink}`,
            transform: `translateX(${interpolate(splitEnter, [0, 1], [-60, 0])}px)`,
            opacity: splitEnter,
            position: "relative",
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 700, color: C.violet, marginBottom: 10 }}>
            01 · REAL SQUADS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 34, fontWeight: 800, color: C.ink, marginBottom: 18 }}>
            Roster, invites &amp; approval on one page
          </div>

          <div
            style={{
              background: C.surface,
              borderRadius: 20,
              padding: 24,
              border: `2px solid ${C.borderSoft}`,
              position: "relative",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <div
                  style={{
                    width: 48,
                    height: 48,
                    borderRadius: "50%",
                    background: C.violet,
                    color: "#fff",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontFamily: FONT_HEAD,
                    fontWeight: 800,
                    fontSize: 20,
                  }}
                >
                  NS
                </div>
                <div>
                  <div style={{ fontFamily: FONT_HEAD, fontSize: 22, fontWeight: 800, color: C.ink }}>Nova Squad</div>
                  <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: C.muted }}>3 members · Captain ready</div>
                </div>
              </div>

              <div
                style={{
                  padding: "7px 16px",
                  borderRadius: 999,
                  fontFamily: FONT_HEAD,
                  fontSize: 14,
                  fontWeight: 800,
                  background: clicked ? C.lime : "#FEF3C7",
                  color: clicked ? C.ink : "#92400E",
                  border: `1.5px solid ${clicked ? C.ink : "#F59E0B"}`,
                  transform: `scale(${pressScale})`,
                }}
              >
                {clicked ? "✓ Approved" : "Reviewing..."}
              </div>
            </div>

            <div
              style={{
                background: "#F8FAFC",
                borderRadius: 16,
                padding: 20,
                border: `1.5px solid ${clicked ? C.violet : C.borderSoft}`,
              }}
            >
              <div style={{ fontFamily: FONT_MONO, fontSize: 12, color: C.muted, marginBottom: 6 }}>NEXT STEP</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 20, fontWeight: 800, color: C.ink }}>
                Create your project
              </div>
              <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: C.muted, marginTop: 4, marginBottom: 16 }}>
                {clicked ? "Host approved the squad. Unlocked!" : "Awaiting host clearance"}
              </div>
              <div
                style={{
                  display: "inline-flex",
                  padding: "10px 22px",
                  borderRadius: 999,
                  background: clicked ? C.violet : "#CBD5E1",
                  color: "#fff",
                  fontFamily: FONT_HEAD,
                  fontSize: 15,
                  fontWeight: 800,
                }}
              >
                Create project →
              </div>
            </div>

            {/* Animated Cursor */}
            {cursorOpacity > 0 && (
              <svg
                width="30"
                height="30"
                viewBox="0 0 24 24"
                style={{
                  position: "absolute",
                  left: cursorX,
                  top: cursorY,
                  opacity: cursorOpacity,
                  transform: `scale(${pressScale})`,
                  filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.3))",
                  pointerEvents: "none",
                }}
              >
                <path d="M5 3L19 12L12 14L9 21L5 3Z" fill={C.ink} stroke="#FFFFFF" strokeWidth="1.5" />
              </svg>
            )}
          </div>
        </div>

        {/* Right Card: Persistent Living Projects */}
        <div
          style={{
            background: C.coralSoft,
            borderRadius: 28,
            padding: 26,
            border: `2.5px solid ${C.ink}`,
            boxShadow: `0 10px 0 ${C.ink}`,
            transform: `translateX(${interpolate(rightEnter, [0, 1], [60, 0])}px)`,
            opacity: rightEnter,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 700, color: C.coral, marginBottom: 10 }}>
            02 · LIVING PROJECTS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 34, fontWeight: 800, color: C.ink, marginBottom: 18 }}>
            Your build stays live after Monday
          </div>

          <div
            style={{
              background: C.surface,
              borderRadius: 20,
              padding: 24,
              border: `2px solid ${C.borderSoft}`,
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 18 }}>
              <div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 22, fontWeight: 800, color: C.ink }}>ChainSplit</div>
                <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: C.muted }}>
                  {c3 ? "Published · Live in Directory" : "Publishing write-up & demo"}
                </div>
              </div>
              <div
                style={{
                  padding: "6px 14px",
                  borderRadius: 999,
                  background: c3 ? C.lime : "#F1F5F9",
                  color: C.ink,
                  fontFamily: FONT_MONO,
                  fontSize: 13,
                  fontWeight: 700,
                }}
              >
                {c3 ? "LIVE ↗" : "DRAFT"}
              </div>
            </div>

            {[
              { done: c1, txt: "Write-up + demo link live" },
              { done: c2, txt: "Squad credited on the page" },
              { done: c3, txt: "Discoverable across Craftora" },
            ].map((row, idx) => (
              <div
                key={idx}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  padding: "11px 16px",
                  marginBottom: 10,
                  borderRadius: 12,
                  background: row.done ? "#FFF1F2" : "#F8FAFC",
                  border: `1.5px solid ${row.done ? C.coral : "#E2E8F0"}`,
                  fontFamily: FONT_BODY,
                  fontSize: 16,
                  fontWeight: 600,
                  color: row.done ? C.ink : C.muted,
                }}
              >
                <span style={{ color: row.done ? C.coral : C.muted, fontWeight: 800 }}>{row.done ? "✓" : "○"}</span>
                {row.txt}
              </div>
            ))}

            <div style={{ display: "flex", gap: 10, marginTop: 14 }}>
              <span style={{ background: C.violetSoft, color: C.violet, padding: "5px 12px", borderRadius: 999, fontSize: 13, fontWeight: 700, fontFamily: FONT_MONO }}>
                ★ Autosettle Ai · Editor's Pick
              </span>
              <span style={{ background: "#ECFCCB", color: "#3F6212", padding: "5px 12px", borderRadius: 999, fontSize: 13, fontWeight: 700, fontFamily: FONT_MONO }}>
                🏆 FogRoute · 1st Place
              </span>
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 4: THE 5-STAGE RAIL ---------------- */
const SceneRail: React.FC<{ durFrames: number }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const linePct = interpolate(frame, [20, 155], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const steps = [
    { name: "Enroll", frameAt: 20, sub: "Squad cleared" },
    { name: "Build", frameAt: 52, sub: "Shipping milestones" },
    { name: "Submit", frameAt: 84, sub: "Demo & repo locked" },
    { name: "Judged", frameAt: 116, sub: "Scored openly" },
    { name: "Paid", frameAt: 148, sub: "Pool released" },
  ];

  const completed = frame >= 152;
  const statusPill =
    frame < 52
      ? "ENROLLMENT OPEN"
      : frame < 116
      ? "SUBMISSIONS IN PROGRESS"
      : frame < 152
      ? "PAYOUTS RELEASING"
      : "SPRINT COMPLETED · $2,500 PAID OUT";

  const outFade = interpolate(frame, [Math.max(0, durFrames - 8), durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: outFade }}>
      <PaperWorld dark accentGlow={completed ? C.lime : C.violet} />
      <CraftoraWordmarkHeader dark />

      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "14%",
          bottom: "16%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 32,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [32, 0])}px)`,
        }}
      >
        <div style={{ textAlign: "center" }}>
          <div
            style={{
              display: "inline-flex",
              padding: "6px 16px",
              borderRadius: 999,
              background: "rgba(91,61,245,0.22)",
              border: `1px solid ${C.violet}`,
              fontFamily: FONT_MONO,
              fontSize: 14,
              fontWeight: 700,
              color: "#DDD6FE",
              marginBottom: 14,
            }}
          >
            THE RAIL
          </div>
          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: 64,
              fontWeight: 800,
              color: "#FFFFFF",
              letterSpacing: "-0.04em",
            }}
          >
            Every sprint, one timeline.
          </div>
        </div>

        {/* Interactive Illuminated Dark Rail Panel */}
        <div
          style={{
            width: "100%",
            maxWidth: 1480,
            background: "linear-gradient(135deg, rgba(20,23,36,0.95), rgba(10,12,19,0.98))",
            borderRadius: 30,
            border: `2px solid ${completed ? C.lime : "rgba(255,255,255,0.14)"}`,
            boxShadow: completed
              ? "0 24px 70px rgba(201,247,59,0.22)"
              : "0 24px 70px rgba(0,0,0,0.55)",
            padding: "40px 56px 52px",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 46 }}>
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 10,
                padding: "8px 18px",
                borderRadius: 999,
                background: "rgba(201,247,59,0.12)",
                border: `1px solid ${C.lime}55`,
                fontFamily: FONT_MONO,
                fontSize: 14,
                fontWeight: 800,
                color: C.lime,
              }}
            >
              <span style={{ width: 9, height: 9, borderRadius: "50%", background: C.lime }} />
              {statusPill}
            </div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 16, color: "#94A3B8" }}>
              5 Checkpoints · Live Programme Execution
            </div>
          </div>

          <div style={{ position: "relative", paddingTop: 10 }}>
            {/* Track Line */}
            <div
              style={{
                position: "absolute",
                top: 40,
                left: "8%",
                right: "8%",
                height: 4,
                background: "rgba(255,255,255,0.12)",
                borderRadius: 99,
              }}
            />
            <div
              style={{
                position: "absolute",
                top: 40,
                left: "8%",
                width: `${84 * (linePct / 100)}%`,
                height: 4,
                background: `linear-gradient(90deg, ${C.violet}, ${C.lime})`,
                borderRadius: 99,
                boxShadow: `0 0 18px ${C.lime}99`,
              }}
            />

            <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", position: "relative", zIndex: 2 }}>
              {steps.map((st, idx) => {
                const active = frame >= st.frameAt;
                const pop = active
                  ? spring({
                      frame: Math.max(0, frame - st.frameAt),
                      fps,
                      config: { damping: 14, stiffness: 220, mass: 0.7 },
                    })
                  : 0;
                return (
                  <div key={idx} style={{ display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center" }}>
                    <div
                      style={{
                        width: 62,
                        height: 62,
                        borderRadius: "50%",
                        background: active ? C.lime : "#141824",
                        border: `3px solid ${active ? "#FFFFFF" : "rgba(255,255,255,0.22)"}`,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        color: C.ink,
                        fontFamily: FONT_HEAD,
                        fontSize: 24,
                        fontWeight: 900,
                        transform: `scale(${active ? interpolate(pop, [0, 1], [0.75, 1.05]) : 1})`,
                        boxShadow: active ? `0 0 28px ${C.lime}77` : "none",
                      }}
                    >
                      {active ? "✓" : idx + 1}
                    </div>
                    <div
                      style={{
                        fontFamily: FONT_HEAD,
                        fontSize: 24,
                        fontWeight: 800,
                        color: active ? "#FFFFFF" : "#64748B",
                        marginTop: 18,
                      }}
                    >
                      {st.name}
                    </div>
                    <div style={{ fontFamily: FONT_BODY, fontSize: 15, color: active ? C.lime : "#475569", marginTop: 4 }}>
                      {st.sub}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 5: PAYOUTS & CREDENTIALS ---------------- */
const ScenePayoutsVerify: React.FC<{ durFrames: number }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftEnter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const rightEnter = spring({
    frame: Math.max(0, frame - 42),
    fps,
    config: { damping: 18, stiffness: 200, mass: 0.9 },
  });

  const poolVal = Math.round(
    interpolate(frame, [20, 92], [357, 2500], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    })
  ).toLocaleString("en-US");
  const isPaid = frame >= 88;
  const isVerified = frame >= 108;

  const outFade = interpolate(frame, [Math.max(0, durFrames - 8), durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: outFade }}>
      <PaperWorld />
      <CraftoraWordmarkHeader />

      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "14%",
          bottom: "17%",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 44,
          alignItems: "center",
        }}
      >
        {/* Left: Locked Payout Pool Card */}
        <div
          style={{
            background: "#ECFCCB",
            border: `2.5px solid ${C.ink}`,
            boxShadow: `0 10px 0 ${C.ink}`,
            borderRadius: 28,
            padding: 28,
            opacity: leftEnter,
            transform: `translateY(${interpolate(leftEnter, [0, 1], [36, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: "#3F6212", marginBottom: 8 }}>
            PAYOUTS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 36, fontWeight: 800, color: C.ink, marginBottom: 20 }}>
            Paid for the stage you cleared
          </div>

          <div
            style={{
              background: C.surface,
              borderRadius: 20,
              padding: 24,
              border: `2px solid ${C.ink}`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 20 }}>
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: "50%",
                  background: C.lime,
                  border: `1.5px solid ${C.ink}`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 20,
                }}
              >
                🏆
              </div>
              <div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 20, fontWeight: 800, color: C.ink }}>Sprint 2 Cleared</div>
                <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: C.muted }}>
                  {isPaid ? "Judging closed · payout released" : "Judging in progress · pool locked"}
                </div>
              </div>
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
              <div style={{ background: C.paper, borderRadius: 14, padding: 16 }}>
                <div style={{ fontFamily: FONT_MONO, fontSize: 12, color: C.muted }}>POOL</div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 36, fontWeight: 800, color: C.ink, marginTop: 4 }}>
                  ${poolVal}
                </div>
              </div>
              <div style={{ background: C.paper, borderRadius: 14, padding: 16 }}>
                <div style={{ fontFamily: FONT_MONO, fontSize: 12, color: C.muted }}>STATUS</div>
                <div
                  style={{
                    fontFamily: FONT_HEAD,
                    fontSize: 28,
                    fontWeight: 800,
                    color: isPaid ? "#16A34A" : "#D97706",
                    marginTop: 8,
                  }}
                >
                  {isPaid ? "Paid ✓" : "• Scoring"}
                </div>
              </div>
            </div>

            <div style={{ display: "flex", gap: 10, marginTop: 16, flexWrap: "wrap" }}>
              {["USDC", "INR", "Credits", "Swags"].map((tag) => (
                <span
                  key={tag}
                  style={{
                    padding: "5px 14px",
                    borderRadius: 999,
                    background: C.ink,
                    color: C.lime,
                    fontFamily: FONT_MONO,
                    fontSize: 13,
                    fontWeight: 700,
                  }}
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Right: Verifiable Certificate */}
        <div
          style={{
            background: "#FEF9C3",
            border: `2.5px solid ${C.ink}`,
            boxShadow: `0 10px 0 ${C.ink}`,
            borderRadius: 28,
            padding: 28,
            opacity: rightEnter,
            transform: `translateY(${interpolate(rightEnter, [0, 1], [36, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: C.coral, marginBottom: 8 }}>
            CREDENTIALS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 36, fontWeight: 800, color: C.ink, marginBottom: 20 }}>
            A credential that stays on profile
          </div>

          <div
            style={{
              background: C.surface,
              borderRadius: 20,
              padding: 26,
              border: `2px solid ${C.ink}`,
              borderLeft: `8px solid ${C.violet}`,
            }}
          >
            <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: C.violet, letterSpacing: "0.06em" }}>
              CERTIFICATE OF PARTICIPATION
            </div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 30, fontWeight: 800, color: C.ink, marginTop: 8 }}>
              Aanya Sharma
            </div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 16, color: C.muted, marginTop: 4, marginBottom: 22 }}>
              Issued for shipping at OSEN Buildathon
            </div>

            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div
                style={{
                  padding: "8px 18px",
                  borderRadius: 999,
                  background: isVerified ? C.violet : "#FEF3C7",
                  color: isVerified ? "#FFFFFF" : "#92400E",
                  fontFamily: FONT_HEAD,
                  fontSize: 15,
                  fontWeight: 800,
                }}
              >
                {isVerified ? "✓ Verified Credential" : "• Verifying hash..."}
              </div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 14, color: C.violet, fontWeight: 700 }}>
                craftora.tech/verify
              </div>
            </div>

            <div
              style={{
                marginTop: 18,
                paddingTop: 14,
                borderTop: `1px solid ${C.borderSoft}`,
                fontFamily: FONT_BODY,
                fontSize: 14,
                color: C.muted,
              }}
            >
              Download PDF · Share on LinkedIn · Public verification link
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 6: SPRINTS VS HACKATHONS & COMMUNITY ---------------- */
const SceneFormatsCommunity: React.FC<{ durFrames: number; assets: Record<string, string>; assetBaseUrl?: string }> = ({
  durFrames,
  assets,
  assetBaseUrl,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const topEnter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const gridEnter = spring({
    frame: Math.max(0, frame - 82),
    fps,
    config: { damping: 17, stiffness: 190, mass: 0.9 },
  });
  const outFade = interpolate(frame, [Math.max(0, durFrames - 8), durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const photos = [
    { src: resolveMediaSrc(assets.event_demoday, assetBaseUrl), label: "DEMO DAY" },
    { src: resolveMediaSrc(assets.event_awards, assetBaseUrl), label: "CODEBLITZ 2.0 WINNERS" },
    { src: resolveMediaSrc(assets.event_hackathon, assetBaseUrl), label: "LIVE STAGE" },
    { src: resolveMediaSrc(assets.event_meetup, assetBaseUrl), label: "CGC LANDRAN MEETUP" },
  ];

  return (
    <AbsoluteFill style={{ opacity: outFade }}>
      <PaperWorld />
      <CraftoraWordmarkHeader />

      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "12%",
          bottom: "20%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 36,
        }}
      >
        {/* Formats Comparison Strip */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 28,
            opacity: topEnter,
            transform: `translateY(${interpolate(topEnter, [0, 1], [24, 0])}px)`,
          }}
        >
          <div
            style={{
              background: C.surface,
              border: `2.5px solid ${C.ink}`,
              boxShadow: `0 7px 0 ${C.violet}`,
              borderRadius: 22,
              padding: "24px 28px",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
              <span style={{ fontFamily: FONT_HEAD, fontSize: 30, fontWeight: 800, color: C.ink }}>Sprint</span>
              <span style={{ background: C.violetSoft, color: C.violet, fontFamily: FONT_MONO, fontSize: 13, fontWeight: 700, padding: "5px 14px", borderRadius: 999 }}>
                2–12 weeks · Staged
              </span>
            </div>
            <div style={{ display: "grid", gap: 6, fontFamily: FONT_BODY, fontSize: 16, color: C.muted }}>
              <div>✓ Live product with real users · Paid per cleared milestone</div>
              <div>✓ Scored stage by stage · Project stays live on Craftora</div>
            </div>
          </div>

          <div
            style={{
              background: C.surface,
              border: `2.5px solid ${C.ink}`,
              boxShadow: `0 7px 0 ${C.ink}`,
              borderRadius: 22,
              padding: "24px 28px",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
              <span style={{ fontFamily: FONT_HEAD, fontSize: 30, fontWeight: 800, color: C.ink }}>Hackathon</span>
              <span style={{ background: C.lime, color: C.ink, fontFamily: FONT_MONO, fontSize: 13, fontWeight: 700, padding: "5px 14px", borderRadius: 999 }}>
                24–48 hours · Demo sprint
              </span>
            </div>
            <div style={{ display: "grid", gap: 6, fontFamily: FONT_BODY, fontSize: 16, color: C.muted }}>
              <div>✓ Focused weekend demo · Rapid live judging round</div>
              <div>✓ Backed by OSEN student builders nationwide</div>
            </div>
          </div>
        </div>

        {/* Real Community Photography Strip */}
        <div
          style={{
            opacity: gridEnter,
            transform: `translateY(${interpolate(gridEnter, [0, 1], [34, 0])}px)`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
            <span style={{ fontFamily: FONT_HEAD, fontSize: 26, fontWeight: 800, color: C.ink }}>
              Built by OSEN across campuses nationwide
            </span>
            <span
              style={{
                background: C.lime,
                border: `1.5px solid ${C.ink}`,
                padding: "5px 16px",
                borderRadius: 999,
                fontFamily: FONT_MONO,
                fontSize: 13,
                fontWeight: 800,
                color: C.ink,
              }}
            >
              OSEN × CRAFTORA
            </span>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 18 }}>
            {photos.map((ph, idx) => (
              <div
                key={idx}
                style={{
                  borderRadius: 18,
                  overflow: "hidden",
                  border: `2.5px solid ${C.ink}`,
                  boxShadow: `0 6px 0 ${C.ink}`,
                  background: C.ink,
                  height: 255,
                  position: "relative",
                }}
              >
                {ph.src && (
                  <Img
                    src={ph.src}
                    style={{
                      width: "100%",
                      height: "100%",
                      objectFit: "cover",
                      objectPosition: "left top",
                      transform: `scale(${interpolate(frame, [80, durFrames], [1.0, 1.06], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })})`,
                    }}
                  />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- SCENE 7: FINAL CTA & LOCKUP ---------------- */
const SceneCTA: React.FC<{ durFrames: number }> = ({ durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const ctaEnter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const endSwap = frame >= 76;
  const lockSpring = spring({
    frame: Math.max(0, frame - 76),
    fps,
    config: { damping: 17, stiffness: 190, mass: 0.9 },
  });
  const creep = interpolate(frame, [80, durFrames], [0.97, 1.015], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill>
      <PaperWorld />

      {!endSwap && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 60,
            opacity: interpolate(frame, [66, 76], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
            transform: `translateY(${interpolate(ctaEnter, [0, 1], [32, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: FONT_HEAD, fontSize: 52, fontWeight: 800, color: C.ink, letterSpacing: "-0.04em", marginBottom: 32 }}>
            Your profile carries across every build.
          </div>
          <div style={{ display: "flex", gap: 32 }}>
            <div
              style={{
                width: 470,
                background: C.violet,
                border: `2.5px solid ${C.ink}`,
                boxShadow: `0 9px 0 ${C.ink}`,
                borderRadius: 24,
                padding: "30px 34px",
                color: "#fff",
              }}
            >
              <div style={{ fontFamily: FONT_MONO, fontSize: 13, letterSpacing: "0.08em", opacity: 0.85 }}>FOR BUILDERS</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 32, fontWeight: 800, marginTop: 10, whiteSpace: "nowrap" }}>
                Find your next build →
              </div>
            </div>
            <div
              style={{
                width: 470,
                background: C.surface,
                border: `2.5px solid ${C.ink}`,
                boxShadow: `0 9px 0 ${C.ink}`,
                borderRadius: 24,
                padding: "30px 34px",
                color: C.ink,
              }}
            >
              <div style={{ fontFamily: FONT_MONO, fontSize: 13, letterSpacing: "0.08em", color: C.coral, fontWeight: 700 }}>
                FOR ORGANISERS
              </div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 32, fontWeight: 800, marginTop: 10, whiteSpace: "nowrap" }}>
                Host on Craftora →
              </div>
            </div>
          </div>
        </AbsoluteFill>
      )}

      {endSwap && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            opacity: lockSpring,
            transform: `scale(${creep})`,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              background: C.coral,
              color: "#fff",
              border: `2px solid ${C.ink}`,
              boxShadow: `0 4px 0 ${C.ink}`,
              padding: "7px 18px",
              borderRadius: 999,
              fontFamily: FONT_MONO,
              fontSize: 14,
              fontWeight: 800,
              transform: "rotate(-3deg)",
              marginBottom: 16,
            }}
          >
            MADE BY BUILDERS ✦
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <CraftoraLogoMark size={94} />
            <div style={{ fontFamily: FONT_HEAD, fontSize: 112, fontWeight: 800, letterSpacing: "-0.05em", lineHeight: 1 }}>
              <span style={{ color: C.coral }}>~/</span>
              <span style={{ color: C.violet }}>craftora</span>
            </div>
          </div>

          <div
            style={{
              marginTop: 24,
              display: "flex",
              alignItems: "center",
              gap: 16,
              padding: "10px 28px",
              borderRadius: 999,
              background: C.ink,
              color: "#FFFFFF",
              fontFamily: FONT_HEAD,
              fontSize: 24,
              fontWeight: 700,
            }}
          >
            <span style={{ color: C.lime }}>craftora.tech</span>
            <span style={{ opacity: 0.4 }}>·</span>
            <span>Built by OSEN</span>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/* ---------------- MASTER ORCHESTRATED EXPLAINER ---------------- */
export const CraftoraExplainer: React.FC<CraftoraExplainerProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;

  const audioSrc = resolveMediaSrc(props.masterAudioPath, props.assetBaseUrl);
  const beatMap = new Map(props.beats.map((b) => [b.id, b]));
  const b1 = beatMap.get("beat_01_hook")!;
  const b2 = beatMap.get("beat_02_scale")!;
  const b3 = beatMap.get("beat_03_squads_projects")!;
  const b4 = beatMap.get("beat_04_rail")!;
  const b5 = beatMap.get("beat_05_payouts_verify")!;
  const b6 = beatMap.get("beat_06_formats_community")!;
  const b7 = beatMap.get("beat_07_cta")!;

  const hideCaptionsForEndCard = nowSec >= (b7?.start_sec || 44) + 4.9;

  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <Sequence from={b1.start_frame} durationInFrames={b1.duration_frames}>
        <SceneHook durFrames={b1.duration_frames} />
      </Sequence>
      <Sequence from={b2.start_frame} durationInFrames={b2.duration_frames}>
        <SceneScale durFrames={b2.duration_frames} heroIlluSrc={resolveMediaSrc(props.assets?.hero_illustration, props.assetBaseUrl)} />
      </Sequence>
      <Sequence from={b3.start_frame} durationInFrames={b3.duration_frames}>
        <SceneSquadsProjects durFrames={b3.duration_frames} />
      </Sequence>
      <Sequence from={b4.start_frame} durationInFrames={b4.duration_frames}>
        <SceneRail durFrames={b4.duration_frames} />
      </Sequence>
      <Sequence from={b5.start_frame} durationInFrames={b5.duration_frames}>
        <ScenePayoutsVerify durFrames={b5.duration_frames} />
      </Sequence>
      <Sequence from={b6.start_frame} durationInFrames={b6.duration_frames}>
        <SceneFormatsCommunity durFrames={b6.duration_frames} assets={props.assets || {}} assetBaseUrl={props.assetBaseUrl} />
      </Sequence>
      <Sequence from={b7.start_frame} durationInFrames={b7.duration_frames}>
        <SceneCTA durFrames={b7.duration_frames} />
      </Sequence>

      {!hideCaptionsForEndCard && (
        <CaptionsOverlay
          captions={props.captions || []}
          palette={{
            primary: C.violet,
            accent: C.lime,
            textPrimary: "#FFFFFF",
          }}
          typography={{ bodyFont: FONT_BODY, captionStyle: "bold-keyword-pop" }}
          aspectRatio="16:9"
          hasLowerThird={false}
        />
      )}

      {audioSrc && <Audio src={audioSrc} volume={1.0} />}
    </AbsoluteFill>
  );
};
