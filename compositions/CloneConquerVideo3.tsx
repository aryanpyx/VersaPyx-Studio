import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { resolveMediaSrc } from "./types";

export interface Video3CaptionWord {
  word: string;
  start_sec: number;
  end_sec: number;
  highlight?: boolean;
}

export interface Video3Caption {
  index: number;
  speaker: string;
  start_sec: number;
  end_sec: number;
  text: string;
  words: Video3CaptionWord[];
}

export interface Video3Segment {
  id: string;
  group_id: string;
  source: string;
  grade: string;
  start_sec: number;
  end_sec: number;
  actual_dur_sec: number;
  chapter: string;
  badge?: string | null;
  widget?: string | null;
}

export interface CloneConquerVideo3Props {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  intro_dur_sec: number;
  interviews_dur_sec: number;
  outro_dur_sec: number;
  duration_sec: number;
  video_path: string;
  audio_mix_path: string;
  poster_original_path: string;
  poster_layers: {
    frame: string;
    osen_craftora: string;
    damru_presents: string;
    title: string;
    prize: string;
    date_venue: string;
    sponsors: string;
  };
  segments: Video3Segment[];
  captions: Video3Caption[];
  triggers: Record<string, number>;
  assetBaseUrl?: string;
}

const THEME = {
  greenDeep: "#131D03",
  greenDark: "#1B2804",
  greenMid: "#2E4209",
  greenRich: "#364D0B",
  cream: "#F8F6EB",
  lime: "#A3E635",
  mint: "#BEF264",
  amber: "#FBBF24",
  glassBg: "rgba(15, 24, 4, 0.80)",
  glassBorder: "rgba(163, 230, 53, 0.36)",
};

const FONT_HEAD = "'Space Grotesk', 'Inter', system-ui, sans-serif";
const FONT_BODY = "'Inter', system-ui, sans-serif";

const AmbientMotes: React.FC<{ count?: number; frame: number; tint?: string }> = ({
  count = 16,
  frame,
  tint = THEME.lime,
}) => {
  const dots = Array.from({ length: count }, (_, i) => {
    const seedX = ((i * 197 + 43) % 100) / 100;
    const baseY = ((i * 313 + 71) % 100) / 100;
    const speed = 0.00055 + (i % 5) * 0.00022;
    const yPct = (((baseY - frame * speed) % 1) + 1) % 1;
    const xPct = seedX + Math.sin(frame * 0.025 + i) * 0.015;
    const size = 2.8 + (i % 4) * 1.4;
    const opacity = 0.14 + 0.2 * (0.5 + 0.5 * Math.sin(frame * 0.045 + i * 1.7));
    return { xPct, yPct, size, opacity };
  });

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {dots.map((d, idx) => (
        <div
          key={idx}
          style={{
            position: "absolute",
            left: `${d.xPct * 100}%`,
            top: `${d.yPct * 100}%`,
            width: d.size,
            height: d.size,
            borderRadius: "50%",
            backgroundColor: THEME.cream,
            opacity: d.opacity,
            boxShadow: `0 0 ${d.size * 3}px ${tint}88`,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

/* ------------------------- INTRO CARD (VIDEO TOPIC + BRANDING) ------------------------- */

const HeritageIntroCard: React.FC<{
  layers: CloneConquerVideo3Props["poster_layers"];
  assetBaseUrl?: string;
  introFrames: number;
}> = ({ layers, assetBaseUrl, introFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const exitFade = interpolate(frame, [Math.max(10, introFrames - 12), introFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const crestPop = spring({ frame: Math.max(0, frame - 2), fps, config: { damping: 16, stiffness: 140 } });
  const topicPop = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 14, stiffness: 130 } });
  const metaPop = spring({ frame: Math.max(0, frame - 20), fps, config: { damping: 16, stiffness: 140 } });
  const glowShift = interpolate(Math.sin(frame * 0.04), [-1, 1], [35, 55]);

  const frameSrc = resolveMediaSrc(layers.frame, assetBaseUrl);
  const osenSrc = resolveMediaSrc(layers.osen_craftora, assetBaseUrl);
  const titleSrc = resolveMediaSrc(layers.title, assetBaseUrl);

  return (
    <AbsoluteFill
      style={{
        opacity: exitFade,
        background: `radial-gradient(ellipse at 50% ${glowShift}%, ${THEME.greenRich} 0%, ${THEME.greenMid} 48%, ${THEME.greenDeep} 100%)`,
      }}
    >
      <AmbientMotes count={22} frame={frame} tint={THEME.mint} />

      {frameSrc && (
        <Img
          src={frameSrc}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "fill",
            opacity: interpolate(frame, [0, 14], [0.45, 0.96], { extrapolateRight: "clamp" }),
          }}
        />
      )}

      <AbsoluteFill
        style={{
          padding: "164px 98px 144px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "space-between",
          textAlign: "center",
        }}
      >
        <div
          style={{
            opacity: crestPop,
            transform: `translateY(${interpolate(crestPop, [0, 1], [-18, 0])}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
          }}
        >
          {osenSrc && (
            <Img
              src={osenSrc}
              style={{
                width: 420,
                objectFit: "contain",
                filter: "drop-shadow(0 8px 20px rgba(0,0,0,0.45))",
              }}
            />
          )}
          <div
            style={{
              padding: "6px 18px",
              borderRadius: 999,
              backgroundColor: "rgba(163, 230, 53, 0.16)",
              border: `1px solid ${THEME.mint}66`,
              fontFamily: FONT_BODY,
              fontSize: 17,
              fontWeight: 700,
              letterSpacing: "0.10em",
              color: THEME.mint,
            }}
          >
            MEDIA BYTE · BUILDER PERSPECTIVE
          </div>
        </div>

        {/* Dedicated Intro of This Video (User Requirement #9) */}
        <div
          style={{
            opacity: topicPop,
            transform: `scale(${interpolate(topicPop, [0, 1], [0.92, 1])})`,
            padding: "30px 26px",
            borderRadius: 26,
            background: "linear-gradient(145deg, rgba(19, 29, 3, 0.78), rgba(46, 66, 9, 0.62))",
            border: `1.5px solid ${THEME.mint}66`,
            boxShadow: "0 20px 54px rgba(0, 0, 0, 0.48)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
            width: "100%",
          }}
        >
          <div style={{ fontFamily: FONT_HEAD, fontSize: 56, fontWeight: 800, color: THEME.cream, lineHeight: 1.08 }}>
            THE <span style={{ color: THEME.mint }}>6–7 HOUR</span> SPRINT
          </div>
          <div style={{ fontFamily: FONT_BODY, fontSize: 25, fontWeight: 600, color: "rgba(248, 246, 235, 0.90)", lineHeight: 1.35 }}>
            How rapid building challenges developers to think and execute faster.
          </div>
        </div>

        <div
          style={{
            opacity: metaPop,
            transform: `translateY(${interpolate(metaPop, [0, 1], [16, 0])}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 12,
          }}
        >
          {titleSrc && (
            <Img
              src={titleSrc}
              style={{
                width: 480,
                objectFit: "contain",
                opacity: 0.94,
              }}
            />
          )}
          <div style={{ fontFamily: FONT_BODY, fontSize: 19, fontWeight: 700, color: THEME.mint, letterSpacing: "0.08em" }}>
            29 NOV 2026 · RISHIHOOD UNIVERSITY, SONIPAT
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------- SCENE-SYNCED VIRTUAL WIDGETS ------------------------- */

const ExperiencePillsCard: React.FC<{ nowSec: number; segStart: number; triggers: Record<string, number> }> = ({
  nowSec,
  segStart,
  triggers,
}) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 15, stiffness: 170 },
  });
  const tNew = triggers.nayi ?? segStart + 2.2;
  const newLit = nowSec >= tNew - 0.15;

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "5.5%",
        right: "5.5%",
        display: "flex",
        justifyContent: "center",
        gap: 12,
        opacity: pop,
        transform: `translateY(${interpolate(pop, [0, 1], [-16, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      {[
        { tag: "EXPERIENCE", val: "✓ Enjoyed the Hackathon", on: true },
        { tag: "GROWTH", val: "✓ Nayi Cheezein Seekhi", on: newLit },
      ].map((p) => (
        <div
          key={p.tag}
          style={{
            flex: 1,
            padding: "12px 16px",
            borderRadius: 16,
            background: p.on ? "linear-gradient(135deg, rgba(24,38,6,0.90), rgba(46,66,9,0.82))" : THEME.glassBg,
            border: `1.5px solid ${p.on ? THEME.mint : "rgba(255,255,255,0.16)"}`,
            boxShadow: "0 10px 28px rgba(0,0,0,0.45)",
          }}
        >
          <div style={{ fontFamily: FONT_BODY, fontSize: 14, fontWeight: 700, letterSpacing: "0.08em", color: THEME.mint }}>
            {p.tag}
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 21, fontWeight: 800, color: p.on ? THEME.cream : "rgba(248,246,235,0.55)" }}>
            {p.val}
          </div>
        </div>
      ))}
    </div>
  );
};

const TimeCompareHudCard: React.FC<{ nowSec: number; segStart: number; triggers: Record<string, number> }> = ({
  nowSec,
  segStart,
  triggers,
}) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 14, stiffness: 160 },
  });
  const t6 = triggers.six_hrs ?? segStart + 2.0;
  const t12 = triggers.twelve_hrs ?? segStart + 5.5;
  const rapidProgress = interpolate(nowSec, [t6 - 0.1, t6 + 1.0], [0, 54], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const normalProgress = interpolate(nowSec, [t12 - 0.2, t12 + 0.9], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "5.5%",
        right: "5.5%",
        opacity: pop,
        transform: `translateY(${interpolate(pop, [0, 1], [-18, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          padding: "16px 20px",
          borderRadius: 20,
          background: THEME.glassBg,
          border: `1.5px solid ${THEME.mint}66`,
          boxShadow: "0 16px 40px rgba(0,0,0,0.52)",
          display: "flex",
          flexDirection: "column",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, letterSpacing: "0.09em", color: THEME.mint }}>
            TIME LIMIT COMPARISON
          </span>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 700, color: THEME.cream }}>
            RAPID FORMAT ADVANTAGE
          </span>
        </div>

        {/* Bar 1: Clone & Conquer 6-7 hrs */}
        <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <span style={{ fontFamily: FONT_HEAD, fontSize: 19, fontWeight: 800, color: THEME.mint }}>
              ⚡ Clone &amp; Conquer
            </span>
            <span style={{ fontFamily: FONT_HEAD, fontSize: 20, fontWeight: 800, color: THEME.cream }}>
              6–7 Hours
            </span>
          </div>
          <div style={{ height: 12, borderRadius: 999, backgroundColor: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
            <div style={{ width: `${Math.max(12, rapidProgress)}%`, height: "100%", borderRadius: 999, background: `linear-gradient(90deg, ${THEME.lime}, ${THEME.mint})` }} />
          </div>
        </div>

        {/* Bar 2: Standard 12-13 hrs */}
        <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <span style={{ fontFamily: FONT_BODY, fontSize: 17, fontWeight: 700, color: "rgba(248,246,235,0.75)" }}>
              Standard Hackathon
            </span>
            <span style={{ fontFamily: FONT_BODY, fontSize: 18, fontWeight: 700, color: "rgba(248,246,235,0.78)" }}>
              12–13 Hours
            </span>
          </div>
          <div style={{ height: 10, borderRadius: 999, backgroundColor: "rgba(255,255,255,0.10)", overflow: "hidden" }}>
            <div style={{ width: `${Math.max(10, normalProgress)}%`, height: "100%", borderRadius: 999, backgroundColor: "rgba(248,246,235,0.48)" }} />
          </div>
        </div>
      </div>
    </div>
  );
};

const SolveFlowCard: React.FC<{ nowSec: number; segStart: number; triggers: Record<string, number> }> = ({
  nowSec,
  segStart,
  triggers,
}) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 15, stiffness: 160 },
  });
  const tSolve = triggers.solve ?? segStart + 2.0;
  const tExp = triggers.experience ?? tSolve + 2.8;

  const nodes = [
    { num: "01", label: "Tight Time Box", on: true },
    { num: "02", label: "Fast Problem Solving", on: nowSec >= tSolve - 0.15 },
    { num: "03", label: "+Solving Experience", on: nowSec >= tExp - 0.15 },
  ];

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "5.5%",
        right: "5.5%",
        opacity: pop,
        transform: `translateY(${interpolate(pop, [0, 1], [-16, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          padding: "14px 18px",
          borderRadius: 18,
          background: THEME.glassBg,
          border: `1.5px solid ${THEME.glassBorder}`,
          boxShadow: "0 12px 32px rgba(0,0,0,0.46)",
          display: "flex",
          flexDirection: "column",
          gap: 10,
        }}
      >
        <div style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, letterSpacing: "0.09em", color: THEME.mint }}>
          RAPID SPRINT OUTCOME
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          {nodes.map((n, i) => (
            <React.Fragment key={n.num}>
              <div
                style={{
                  flex: 1,
                  padding: "8px 10px",
                  borderRadius: 12,
                  backgroundColor: n.on ? "rgba(163, 230, 53, 0.22)" : "rgba(255,255,255,0.05)",
                  border: `1px solid ${n.on ? THEME.mint : "rgba(255,255,255,0.14)"}`,
                  display: "flex",
                  alignItems: "center",
                  gap: 7,
                }}
              >
                <span
                  style={{
                    fontFamily: FONT_HEAD,
                    fontSize: 14,
                    fontWeight: 800,
                    color: n.on ? THEME.greenDeep : "rgba(248,246,235,0.5)",
                    backgroundColor: n.on ? THEME.mint : "rgba(255,255,255,0.1)",
                    padding: "2px 6px",
                    borderRadius: 6,
                  }}
                >
                  {n.num}
                </span>
                <span style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, color: n.on ? THEME.cream : "rgba(248,246,235,0.52)" }}>
                  {n.label}
                </span>
              </div>
              {i < nodes.length - 1 && (
                <div style={{ width: 10, height: 2, backgroundColor: nodes[i + 1].on ? THEME.mint : "rgba(255,255,255,0.2)" }} />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
};

const SprintModeToggleCard: React.FC<{ nowSec: number; triggers: Record<string, number>; activeWidget: string }> = ({
  nowSec,
  triggers,
  activeWidget,
}) => {
  const isExecution = activeWidget === "execution_card";
  const tJaldi = triggers.jaldi_exec ?? 46.5;
  const rapidOn = isExecution || nowSec >= (triggers.aaraam ?? 42.0) + 1.4;
  const barWidth = isExecution
    ? interpolate(nowSec, [tJaldi - 0.6, tJaldi + 0.9], [48, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 52;

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "5.5%",
        right: "5.5%",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          padding: "16px 20px",
          borderRadius: 20,
          background: THEME.glassBg,
          border: `1.5px solid ${rapidOn ? THEME.mint : THEME.glassBorder}`,
          boxShadow: "0 14px 36px rgba(0,0,0,0.48)",
          display: "flex",
          flexDirection: "column",
          gap: 11,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 17, fontWeight: 800, letterSpacing: "0.06em", color: THEME.mint }}>
            {isExecution ? "FAST EXECUTION UNDER TIME CONSTRAINT" : "PACING COMPARISON"}
          </span>
          <div style={{ padding: "4px 12px", borderRadius: 999, backgroundColor: rapidOn ? "rgba(163,230,53,0.24)" : "rgba(255,255,255,0.1)", border: `1px solid ${rapidOn ? THEME.mint : "rgba(255,255,255,0.2)"}`, fontFamily: FONT_HEAD, fontSize: 15, fontWeight: 800, color: rapidOn ? THEME.mint : THEME.cream }}>
            {rapidOn ? "⚡ RAPID SPRINT" : "RELAXED PACE"}
          </div>
        </div>

        <div style={{ display: "flex", gap: 10 }}>
          <div style={{ flex: 1, padding: "9px 12px", borderRadius: 12, backgroundColor: !rapidOn ? "rgba(255,255,255,0.12)" : "rgba(255,255,255,0.04)", border: `1px solid ${!rapidOn ? THEME.cream : "rgba(255,255,255,0.12)"}`, fontFamily: FONT_BODY, fontSize: 16, fontWeight: 700, color: !rapidOn ? THEME.cream : "rgba(248,246,235,0.5)", textAlign: "center" }}>
            Long Build · Aaraam Se
          </div>
          <div style={{ flex: 1.15, padding: "9px 12px", borderRadius: 12, backgroundColor: rapidOn ? "rgba(163,230,53,0.22)" : "rgba(255,255,255,0.04)", border: `1px solid ${rapidOn ? THEME.mint : "rgba(255,255,255,0.12)"}`, fontFamily: FONT_BODY, fontSize: 16, fontWeight: 700, color: rapidOn ? THEME.cream : "rgba(248,246,235,0.5)", textAlign: "center" }}>
            ⚡ Problem Statement ➔ Jaldi Kaam
          </div>
        </div>

        {isExecution && (
          <div style={{ height: 8, borderRadius: 999, backgroundColor: "rgba(255,255,255,0.12)", overflow: "hidden" }}>
            <div style={{ width: `${barWidth}%`, height: "100%", borderRadius: 999, background: `linear-gradient(90deg, ${THEME.lime}, ${THEME.mint})` }} />
          </div>
        )}
      </div>
    </div>
  );
};

/* ------------------------- ANIMATED TEAM OSEN POSTER OUTRO ------------------------- */

const TeamOsenOutroCard: React.FC<{
  layers: CloneConquerVideo3Props["poster_layers"];
  assetBaseUrl?: string;
}> = ({ layers, assetBaseUrl }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardFade = interpolate(frame, [0, 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const crestSpin = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 16, stiffness: 130 } });
  const thanksPop = spring({ frame: Math.max(0, frame - 14), fps, config: { damping: 15, stiffness: 120 } });
  const lockupPop = spring({ frame: Math.max(0, frame - 26), fps, config: { damping: 16, stiffness: 130 } });
  const glowShift = interpolate(Math.sin(frame * 0.03), [-1, 1], [36, 54]);

  const frameSrc = resolveMediaSrc(layers.frame, assetBaseUrl);
  const osenSrc = resolveMediaSrc(layers.osen_craftora, assetBaseUrl);
  const titleSrc = resolveMediaSrc(layers.title, assetBaseUrl);
  const prizeSrc = resolveMediaSrc(layers.prize, assetBaseUrl);
  const dateVenueSrc = resolveMediaSrc(layers.date_venue, assetBaseUrl);
  const sponsorsSrc = resolveMediaSrc(layers.sponsors, assetBaseUrl);

  return (
    <AbsoluteFill
      style={{
        opacity: cardFade,
        background: `radial-gradient(ellipse at 50% ${glowShift}%, ${THEME.greenRich} 0%, ${THEME.greenMid} 48%, ${THEME.greenDeep} 100%)`,
      }}
    >
      <AmbientMotes count={24} frame={frame} tint={THEME.mint} />

      {frameSrc && (
        <Img
          src={frameSrc}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "fill",
            opacity: interpolate(frame, [0, 22], [0.4, 0.96], { extrapolateRight: "clamp" }),
          }}
        />
      )}

      <AbsoluteFill
        style={{
          padding: "164px 96px 136px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "space-between",
          textAlign: "center",
        }}
      >
        <div
          style={{
            opacity: crestSpin,
            transform: `translateY(${interpolate(crestSpin, [0, 1], [-18, 0])}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
          }}
        >
          {osenSrc && (
            <Img
              src={osenSrc}
              style={{
                width: 420,
                objectFit: "contain",
                filter: "drop-shadow(0 8px 20px rgba(0,0,0,0.45))",
              }}
            />
          )}
          <div
            style={{
              padding: "6px 18px",
              borderRadius: 999,
              backgroundColor: "rgba(163, 230, 53, 0.16)",
              border: `1px solid ${THEME.mint}66`,
              fontFamily: FONT_BODY,
              fontSize: 17,
              fontWeight: 700,
              letterSpacing: "0.09em",
              color: THEME.mint,
            }}
          >
            THANK YOU FOR BEING PART OF THE BUILD
          </div>
        </div>

        <div
          style={{
            opacity: thanksPop,
            transform: `scale(${interpolate(thanksPop, [0, 1], [0.92, 1])})`,
            padding: "28px 26px",
            borderRadius: 24,
            background: "linear-gradient(145deg, rgba(19, 29, 3, 0.72), rgba(46, 66, 9, 0.56))",
            border: `1.5px solid ${THEME.mint}55`,
            boxShadow: "0 20px 54px rgba(0, 0, 0, 0.45)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 16,
            width: "100%",
          }}
        >
          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: 47,
              fontWeight: 800,
              lineHeight: 1.15,
              color: THEME.cream,
              letterSpacing: "-0.02em",
              textShadow: "0 4px 18px rgba(0,0,0,0.5)",
            }}
          >
            Thanks from <span style={{ color: THEME.mint }}>Team OSEN</span>
            <br />
            for joining this hackathon!
          </div>

          {titleSrc && (
            <Img
              src={titleSrc}
              style={{
                width: 520,
                objectFit: "contain",
                opacity: 0.95,
                filter: "drop-shadow(0 6px 16px rgba(0,0,0,0.45))",
              }}
            />
          )}
        </div>

        <div
          style={{
            opacity: lockupPop,
            transform: `translateY(${interpolate(lockupPop, [0, 1], [20, 0])}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
          }}
        >
          {prizeSrc && <Img src={prizeSrc} style={{ width: 320, objectFit: "contain", opacity: 0.96 }} />}
          {dateVenueSrc && <Img src={dateVenueSrc} style={{ width: 520, objectFit: "contain" }} />}
          {sponsorsSrc && <Img src={sponsorsSrc} style={{ width: 460, objectFit: "contain", opacity: 0.92 }} />}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------- MAIN VIDEO 3 COMPOSITION ------------------------- */

export const CloneConquerVideo3: React.FC<CloneConquerVideo3Props> = ({
  fps,
  intro_dur_sec,
  interviews_dur_sec,
  outro_dur_sec,
  video_path,
  audio_mix_path,
  poster_layers,
  segments,
  captions,
  triggers,
  assetBaseUrl,
}) => {
  const frame = useCurrentFrame();
  const nowSec = frame / Math.max(1, fps);
  const introFrames = Math.max(30, Math.round(intro_dur_sec * fps));
  const bodyFrames = Math.max(60, Math.round(interviews_dur_sec * fps));
  const outroFrames = Math.max(60, Math.round(outro_dur_sec * fps));
  const bodyEndSec = intro_dur_sec + interviews_dur_sec;

  const videoSrc = resolveMediaSrc(video_path, assetBaseUrl);
  const audioSrc = resolveMediaSrc(audio_mix_path, assetBaseUrl);

  const inBody = nowSec >= intro_dur_sec && nowSec < bodyEndSec;
  const activeSeg = segments.find((s) => nowSec >= s.start_sec && nowSec < s.end_sec) ?? segments[segments.length - 1];
  const activeCap = captions.find((c) => nowSec >= c.start_sec && nowSec < c.end_sec);

  const segElapsed = activeSeg ? Math.max(0, nowSec - activeSeg.start_sec) : 0;
  const segDur = activeSeg ? Math.max(0.4, activeSeg.actual_dur_sec) : 1;
  const subtleDrift = interpolate(segElapsed, [0, segDur], [1.0, 1.018], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const capFrame = activeCap ? Math.max(0, Math.round((nowSec - activeCap.start_sec) * fps)) : 0;
  const capSpring = activeCap ? spring({ frame: capFrame, fps, config: { damping: 18, stiffness: 220, mass: 0.6 } }) : 0;
  const capY = interpolate(capSpring, [0, 1], [14, 0]);

  return (
    <AbsoluteFill style={{ backgroundColor: THEME.greenDeep }}>
      {audioSrc && <Audio src={audioSrc} />}

      {/* Layer 1: Continuous color-matched 60fps Video Body */}
      <Sequence from={introFrames} durationInFrames={bodyFrames + 8}>
        <AbsoluteFill style={{ transform: `scale(${subtleDrift})` }}>
          {videoSrc && <OffthreadVideo src={videoSrc} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />}
        </AbsoluteFill>
      </Sequence>

      {/* Layer 1B: Scrim + subtle atmospheric particles */}
      {inBody && (
        <AbsoluteFill
          style={{
            background: "linear-gradient(180deg, rgba(15,24,4,0.62) 0%, rgba(15,24,4,0.0) 19%, rgba(15,24,4,0.0) 72%, rgba(15,24,4,0.72) 100%)",
            pointerEvents: "none",
          }}
        />
      )}
      {inBody && <AmbientMotes count={10} frame={frame} tint={THEME.lime} />}

      {/* Layer 2: Persistent Header Bar */}
      {inBody && (
        <div
          style={{
            position: "absolute",
            top: "4.3%",
            left: "5.5%",
            right: "5.5%",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 16px",
              borderRadius: 999,
              backgroundColor: "rgba(15, 24, 4, 0.78)",
              border: "1px solid rgba(248, 246, 235, 0.22)",
              boxShadow: "0 8px 20px rgba(0,0,0,0.35)",
            }}
          >
            <div style={{ width: 9, height: 9, borderRadius: "50%", backgroundColor: THEME.lime }} />
            <span style={{ fontFamily: FONT_HEAD, fontSize: 19, fontWeight: 800, color: THEME.cream, letterSpacing: "0.05em" }}>
              CLONE &amp; CONQUER 2026
            </span>
            <span style={{ color: "rgba(248,246,235,0.38)" }}>|</span>
            <span style={{ fontFamily: FONT_BODY, fontSize: 18, fontWeight: 700, color: THEME.mint }}>
              OSEN × Craftora
            </span>
          </div>

          {activeSeg && (
            <div
              style={{
                padding: "8px 14px",
                borderRadius: 999,
                backgroundColor: "rgba(28, 43, 7, 0.84)",
                border: `1px solid ${THEME.lime}55`,
                fontFamily: FONT_BODY,
                fontSize: 15,
                fontWeight: 700,
                letterSpacing: "0.06em",
                color: THEME.mint,
              }}
            >
              {activeSeg.chapter}
            </div>
          )}
        </div>
      )}

      {/* Layer 3: Scene-Synced Virtual HUDs & Graphic Visualizations */}
      {inBody && activeSeg?.widget === "experience_pills" && (
        <ExperiencePillsCard nowSec={nowSec} segStart={activeSeg.start_sec} triggers={triggers} />
      )}
      {inBody && activeSeg?.widget === "time_compare_hud" && (
        <TimeCompareHudCard nowSec={nowSec} segStart={activeSeg.start_sec} triggers={triggers} />
      )}
      {inBody && activeSeg?.widget === "solve_flow" && (
        <SolveFlowCard
          nowSec={nowSec}
          segStart={segments.find((s) => s.id === "c02c_broll_floor")?.start_sec ?? activeSeg.start_sec}
          triggers={triggers}
        />
      )}
      {inBody && activeSeg?.widget === "rapid_badge" && (
        <div
          style={{
            position: "absolute",
            bottom: "25.8%",
            left: "6%",
            right: "6%",
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              padding: "11px 22px",
              borderRadius: 16,
              background: THEME.glassBg,
              border: `1.5px solid ${THEME.mint}66`,
              boxShadow: "0 12px 30px rgba(0,0,0,0.45)",
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
            }}
          >
            <div style={{ width: 10, height: 10, borderRadius: "50%", backgroundColor: THEME.lime }} />
            <span style={{ fontFamily: FONT_HEAD, fontSize: 21, fontWeight: 800, color: THEME.cream }}>
              ⚡ RAPID CODING × RAPID BUILDING HACKATHON
            </span>
          </div>
        </div>
      )}
      {inBody && (activeSeg?.widget === "sprint_toggle" || activeSeg?.widget === "execution_card") && (
        <SprintModeToggleCard nowSec={nowSec} triggers={triggers} activeWidget={activeSeg.widget} />
      )}

      {/* Layer 4: Broadcast Subtitles */}
      {inBody && activeCap && (
        <div
          style={{
            position: "absolute",
            left: "7%",
            right: "7%",
            bottom: "15.5%",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            opacity: capSpring,
            transform: `translateY(${capY}px)`,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              marginBottom: 8,
              padding: "4px 14px",
              borderRadius: 999,
              backgroundColor: "rgba(27, 42, 7, 0.88)",
              border: `1px solid ${THEME.lime}55`,
              fontFamily: FONT_BODY,
              fontSize: 16,
              fontWeight: 700,
              letterSpacing: "0.06em",
              color: THEME.mint,
              textTransform: "uppercase",
            }}
          >
            {activeCap.speaker}
          </div>

          <div
            style={{
              backgroundColor: "rgba(15, 24, 4, 0.82)",
              border: "1px solid rgba(248, 246, 235, 0.18)",
              borderRadius: 18,
              padding: "13px 24px",
              boxShadow: "0 14px 34px rgba(0, 0, 0, 0.50)",
              textAlign: "center",
              maxWidth: "95%",
            }}
          >
            <div
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 40,
                fontWeight: 700,
                lineHeight: 1.24,
                letterSpacing: "-0.01em",
                textShadow: "0 2px 8px rgba(0,0,0,0.7)",
              }}
            >
              {activeCap.words.map((w, idx) => {
                const isHighlight = Boolean(w.highlight);
                const isSpokenOrCurrent = nowSec >= w.start_sec - 0.04;
                const color = isHighlight ? THEME.mint : isSpokenOrCurrent ? "#FFFFFF" : "rgba(248, 246, 235, 0.78)";
                return (
                  <span
                    key={`${w.word}-${idx}`}
                    style={{
                      color,
                      marginRight: idx < activeCap.words.length - 1 ? 10 : 0,
                      display: "inline-block",
                    }}
                  >
                    {w.word}
                  </span>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Layer 5A: Dedicated Video Topic + Poster Intro */}
      <Sequence from={0} durationInFrames={introFrames + 12}>
        <HeritageIntroCard layers={poster_layers} assetBaseUrl={assetBaseUrl} introFrames={introFrames} />
      </Sequence>

      {/* Layer 5B: Heritage Closing Outro ("Thanks from Team OSEN for joining this hackathon!") */}
      <Sequence from={Math.max(0, introFrames + bodyFrames - 6)} durationInFrames={outroFrames + 6}>
        <TeamOsenOutroCard layers={poster_layers} assetBaseUrl={assetBaseUrl} />
      </Sequence>
    </AbsoluteFill>
  );
};
