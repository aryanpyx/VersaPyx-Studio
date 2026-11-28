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

export interface CraftoraHindiBeat {
  id: string;
  start_sec: number;
  duration_sec: number;
  start_frame: number;
  duration_frames: number;
  sub_segments: { start_sec: number; end_sec: number; text: string }[];
}

export interface CraftoraHindiFilmProps {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  duration_sec: number;
  total_frames: number;
  masterAudioPath?: string;
  assetBaseUrl?: string;
  beats: CraftoraHindiBeat[];
  captions: CaptionSegmentSpec[];
  assets: Record<string, string>;
}

const C = {
  paper: "#F5F3FF",
  surface: "#FFFFFF",
  ink: "#0D0E14",
  dark: "#0B0D14",
  violet: "#5B3DF5",
  violetSoft: "#EDE9FE",
  lime: "#C9F73B",
  coral: "#FF5E62",
  coralSoft: "#FFE4E6",
  muted: "#64748B",
  borderSoft: "#E2E8F0",
  renderBlue: "#46E3B7",
};

const FONT_HEAD = "'Space Grotesk', 'Nirmala UI', Inter, system-ui, sans-serif";
const FONT_BODY = "'Inter', 'Nirmala UI', system-ui, sans-serif";
const FONT_MONO = "'JetBrains Mono', monospace";

const CraftoraLogoMark: React.FC<{ size?: number }> = ({ size = 48 }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
    <defs>
      <linearGradient id="cg_hi" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor="#06B6D4" />
        <stop offset="52%" stopColor="#4F46E5" />
        <stop offset="100%" stopColor="#7C3AED" />
      </linearGradient>
    </defs>
    <path
      d="M32 4L56 17.8V26L46 20.3V21.8L32 13.8L18 21.8V42.2L32 50.2L46 42.2V38L56 43.8V46.2L32 60L8 46.2V17.8L32 4Z"
      fill="url(#cg_hi)"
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

const RenderLogoMark: React.FC<{ size?: number }> = ({ size = 56 }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
    <rect width="64" height="64" rx="16" fill="#000000" />
    <path
      d="M32 14C22.059 14 14 22.059 14 32V50H32V36C32 33.791 33.791 32 36 32H46C48.209 32 50 30.209 50 28C50 20.268 41.941 14 32 14Z"
      fill="#FFFFFF"
    />
    <circle cx="43" cy="43" r="6" fill="#46E3B7" />
  </svg>
);

const ElevenLabsLogoMark: React.FC<{ size?: number }> = ({ size = 56 }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
    <rect width="64" height="64" rx="16" fill="#0D0E14" />
    <rect x="21" y="16" width="8" height="32" rx="2.5" fill="#FFFFFF" />
    <rect x="35" y="16" width="8" height="32" rx="2.5" fill="#FFFFFF" />
  </svg>
);

const TopHeader: React.FC<{ dark?: boolean }> = ({ dark }) => (
  <div
    style={{
      position: "absolute",
      top: 30,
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
      <CraftoraLogoMark size={36} />
      <span style={{ fontFamily: FONT_HEAD, fontSize: 24, fontWeight: 800, color: dark ? "#fff" : C.ink, letterSpacing: "-0.03em" }}>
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

const PaperWorld: React.FC<{ dark?: boolean; glow?: string }> = ({ dark, glow }) => {
  const frame = useCurrentFrame();
  const dx = interpolate(Math.sin(frame * 0.025), [-1, 1], [-36, 36]);
  const dy = interpolate(Math.cos(frame * 0.02), [-1, 1], [-22, 22]);
  if (dark) {
    return (
      <AbsoluteFill style={{ backgroundColor: C.dark, overflow: "hidden" }}>
        <AbsoluteFill
          style={{
            backgroundImage: "radial-gradient(rgba(148,163,184,0.12) 1.5px, transparent 1.5px)",
            backgroundSize: "30px 30px",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: `calc(50% + ${dx}px)`,
            top: `calc(44% + ${dy}px)`,
            transform: "translate(-50%, -50%)",
            width: 980,
            height: 620,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${glow || C.violet}33 0%, ${C.lime}14 40%, transparent 72%)`,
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
          right: `${-110 + dx}px`,
          top: `${-110 + dy}px`,
          width: 720,
          height: 720,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(91,61,245,0.16) 0%, transparent 70%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: `${-130 - dx}px`,
          bottom: `${-130 - dy}px`,
          width: 640,
          height: 640,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(201,247,59,0.20) 0%, transparent 70%)",
        }}
      />
    </AbsoluteFill>
  );
};

/* ---------------- B01: HOOK ---------------- */
const Beat01Hook: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 195, mass: 0.9 } });
  const strikeStart = Math.max(40, Math.round(dur * 0.56));
  const strikeEnd = Math.max(strikeStart + 25, Math.round(dur * 0.85));
  const strikePct = interpolate(frame, [strikeStart, strikeEnd], [0, 102], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const out = interpolate(frame, [Math.max(0, dur - 10), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", paddingBottom: 64 }}>
        <div
          style={{
            width: 980,
            background: C.surface,
            border: `2.5px solid ${C.ink}`,
            boxShadow: `0 12px 0 ${C.ink}`,
            borderRadius: 28,
            padding: "36px 46px",
            transform: `translateY(${interpolate(enter, [0, 1], [34, 0])}px)`,
            opacity: enter,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 22 }}>
            <span style={{ fontFamily: FONT_MONO, fontSize: 15, fontWeight: 700, color: C.muted }}>
              github.com/team-alpha/hackathon-demo
            </span>
            <span style={{ background: C.coralSoft, color: C.coral, padding: "5px 14px", borderRadius: 999, fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800 }}>
              ARCHIVED · LAST COMMIT: SUNDAY
            </span>
          </div>

          {/* Flatlining commit strip */}
          <div style={{ display: "flex", gap: 7, marginBottom: 26 }}>
            {Array.from({ length: 24 }).map((_, i) => (
              <div
                key={i}
                style={{
                  flex: 1,
                  height: 22,
                  borderRadius: 5,
                  background: i < 4 ? C.violet : "#E2E8F0",
                  opacity: i < 4 ? 0.9 : 0.65,
                }}
              />
            ))}
          </div>

          <div style={{ position: "relative", display: "inline-block" }}>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 48, fontWeight: 800, color: C.ink, letterSpacing: "-0.03em" }}>
              Just another forgotten GitHub repo.
            </div>
            <div
              style={{
                position: "absolute",
                left: "-1%",
                top: "53%",
                height: 7,
                width: `${strikePct}%`,
                background: C.coral,
                borderRadius: 99,
                transform: "translateY(-50%) rotate(-0.6deg)",
              }}
            />
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- B02: CRAFTORA ECOSYSTEM HUB ---------------- */
const Beat02Hub: React.FC<{ dur: number; switchFrame: number }> = ({ dur, switchFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const phase2 = frame >= switchFrame;
  const s1 = spring({ frame, fps, config: { damping: 16, stiffness: 205, mass: 0.85 } });
  const s2 = spring({ frame: Math.max(0, frame - switchFrame), fps, config: { damping: 17, stiffness: 195, mass: 0.9 } });
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <TopHeader />
      {!phase2 && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 60,
            transform: `scale(${interpolate(s1, [0, 1], [1.35, 1.0])})`,
            opacity: s1,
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
              borderRadius: 30,
              padding: "28px 54px",
            }}
          >
            <CraftoraLogoMark size={84} />
            <span style={{ fontFamily: FONT_HEAD, fontSize: 80, fontWeight: 800, color: C.ink, letterSpacing: "-0.045em" }}>
              craftora
            </span>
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
            paddingBottom: 70,
            opacity: s2,
            transform: `translateY(${interpolate(s2, [0, 1], [30, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: FONT_HEAD, fontSize: 54, fontWeight: 800, color: C.ink, letterSpacing: "-0.04em", marginBottom: 34, textAlign: "center" }}>
            India&apos;s <span style={{ color: C.violet }}>Buildathon</span> Platform
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 340px)", gap: 28 }}>
            {[
              { role: "BUILDERS", desc: "Ship real sprints & build your public profile", bg: C.violetSoft, tag: C.violet },
              { role: "ORGANIZERS", desc: "Manage squads, judging & milestones cleanly", bg: "#ECFCCB", tag: "#3F6212" },
              { role: "SPONSORS", desc: "Fund pools & empower builders with credits", bg: C.coralSoft, tag: C.coral },
            ].map((item, idx) => {
              const cSpr = spring({ frame: Math.max(0, frame - switchFrame - idx * 8), fps, config: { damping: 16, stiffness: 200, mass: 0.85 } });
              return (
                <div
                  key={idx}
                  style={{
                    background: C.surface,
                    border: `2.5px solid ${C.ink}`,
                    boxShadow: `0 8px 0 ${C.ink}`,
                    borderRadius: 22,
                    padding: "28px 26px",
                    transform: `translateY(${interpolate(cSpr, [0, 1], [28, 0])}px)`,
                    opacity: cSpr,
                  }}
                >
                  <div
                    style={{
                      display: "inline-block",
                      background: item.bg,
                      color: item.tag,
                      padding: "6px 14px",
                      borderRadius: 999,
                      fontFamily: FONT_MONO,
                      fontSize: 13,
                      fontWeight: 800,
                      marginBottom: 14,
                    }}
                  >
                    {item.role}
                  </div>
                  <div style={{ fontFamily: FONT_BODY, fontSize: 20, fontWeight: 700, color: C.ink, lineHeight: 1.35 }}>
                    {item.desc}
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

/* ---------------- B03: SCALE (3,500+ BUILDERS & 34 PROGRAMS) ---------------- */
const Beat03Scale: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 17, stiffness: 195, mass: 0.9 } });
  const countEnd = Math.max(48, Math.round(dur * 0.58));
  const prog = interpolate(frame, [10, countEnd], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const bCount = Math.round(3500 * prog).toLocaleString("en-US");
  const pCount = Math.round(34 * prog);
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld dark glow={C.violet} />
      <TopHeader dark />
      <AbsoluteFill
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          paddingBottom: 60,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [36, 0])}px)`,
        }}
      >
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 32,
            width: "86%",
            maxWidth: 1380,
            background: "rgba(255,255,255,0.04)",
            border: "2px solid rgba(255,255,255,0.15)",
            borderRadius: 30,
            padding: "46px 52px",
            boxShadow: "0 24px 80px rgba(0,0,0,0.5)",
          }}
        >
          {[
            { num: bCount, plus: "+", sub: "Builders Enrolled" },
            { num: `${pCount}`, plus: "", sub: "Programmes Hosted" },
            { num: "1", plus: "", sub: "Unified Buildathon Home" },
          ].map((s, idx) => (
            <div key={idx} style={{ borderLeft: idx === 0 ? "none" : "1px solid rgba(255,255,255,0.14)", paddingLeft: idx === 0 ? 0 : 32 }}>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 84, fontWeight: 800, color: "#fff", letterSpacing: "-0.04em" }}>
                {s.num}
                {s.plus && <span style={{ color: C.lime }}>{s.plus}</span>}
              </div>
              <div style={{ fontFamily: FONT_BODY, fontSize: 22, color: "#CBD5E1", marginTop: 8 }}>{s.sub}</div>
            </div>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- B04: 24-48HR HACKATHONS WORKFLOW ---------------- */
const Beat04Hackathons: React.FC<{ dur: number; switchFrame: number }> = ({ dur, switchFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const stepDur = Math.max(24, Math.floor(Math.max(72, dur - switchFrame - 20) / 3));
  const stepIdx = frame < switchFrame ? 0 : Math.min(3, Math.floor((frame - switchFrame) / stepDur) + 1);
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const flowSteps = [
    { num: "01", title: "Team Banao", sub: "Squad roster & invites together" },
    { num: "02", title: "One-Page Approval", sub: "Host approves in one click" },
    { num: "03", title: "Project Submit", sub: "Repo, demo & pitch locked in" },
    { num: "04", title: "Transparent Judging", sub: "Open criteria & live score progress" },
  ];

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <TopHeader />
      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "14%",
          bottom: "18%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 32,
          opacity: enter,
        }}
      >
        <div style={{ textAlign: "center" }}>
          <div
            style={{
              display: "inline-flex",
              padding: "6px 18px",
              borderRadius: 999,
              background: C.lime,
              border: `2px solid ${C.ink}`,
              fontFamily: FONT_MONO,
              fontSize: 15,
              fontWeight: 800,
              color: C.ink,
              marginBottom: 14,
            }}
          >
            24 – 48 HOURS · HACKATHONS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 54, fontWeight: 800, color: C.ink, letterSpacing: "-0.04em" }}>
            From Team Setup to Open Judging
          </div>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 22, width: "100%", maxWidth: 1480 }}>
          {flowSteps.map((st, idx) => {
            const active = idx <= stepIdx;
            return (
              <div
                key={idx}
                style={{
                  background: active ? C.surface : "rgba(255,255,255,0.65)",
                  border: `2.5px solid ${active ? C.ink : C.borderSoft}`,
                  boxShadow: active ? `0 8px 0 ${idx === stepIdx ? C.violet : C.ink}` : "none",
                  borderRadius: 22,
                  padding: "26px 24px",
                  transform: `translateY(${active && idx === stepIdx ? -8 : 0}px)`,
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 }}>
                  <span style={{ fontFamily: FONT_MONO, fontSize: 15, fontWeight: 800, color: active ? C.violet : C.muted }}>
                    STEP {st.num}
                  </span>
                  <span
                    style={{
                      width: 30,
                      height: 30,
                      borderRadius: "50%",
                      background: active ? C.lime : "#E2E8F0",
                      border: `1.5px solid ${C.ink}`,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      fontWeight: 900,
                      fontSize: 15,
                    }}
                  >
                    {active ? "✓" : ""}
                  </span>
                </div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 25, fontWeight: 800, color: C.ink, marginBottom: 6 }}>
                  {st.title}
                </div>
                <div style={{ fontFamily: FONT_BODY, fontSize: 16, color: C.muted, lineHeight: 1.4 }}>{st.sub}</div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- B05: PROJECT STAYS LIVE AFTER DEMO DAY ---------------- */
const Beat05LiveProject: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 17, stiffness: 200, mass: 0.9 } });
  const pulse = interpolate(Math.sin(frame * 0.25), [-1, 1], [0.5, 1.0]);
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <TopHeader />
      <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", paddingBottom: 60 }}>
        <div
          style={{
            width: 1120,
            background: C.surface,
            border: `3px solid ${C.ink}`,
            boxShadow: `0 12px 0 ${C.ink}`,
            borderRadius: 28,
            padding: "36px 46px",
            display: "grid",
            gridTemplateColumns: "1.1fr 0.9fr",
            gap: 36,
            opacity: enter,
            transform: `translateY(${interpolate(enter, [0, 1], [34, 0])}px)`,
          }}
        >
          <div>
            <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: "#ECFCCB", border: `1.5px solid ${C.ink}`, padding: "5px 14px", borderRadius: 999, marginBottom: 16 }}>
              <span style={{ width: 9, height: 9, borderRadius: "50%", background: "#16A34A", opacity: pulse }} />
              <span style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: C.ink }}>LIVE BEYOND DEMO DAY</span>
            </div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 44, fontWeight: 800, color: C.ink, lineHeight: 1.1, letterSpacing: "-0.03em", marginBottom: 14 }}>
              Your project stays live with your team&apos;s credit.
            </div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 18, color: C.muted, lineHeight: 1.5 }}>
              Permanent project write-up, live demo links, full squad attribution — discoverable forever on Craftora.
            </div>
          </div>

          <div style={{ display: "grid", gap: 14 }}>
            {[
              { name: "Autosettle Ai", team: "CyberVipers", tag: "Editor's Pick", bg: C.violetSoft, fg: C.violet },
              { name: "FogRoute", team: "Squad Vynora", tag: "1st Place 🏆", bg: "#ECFCCB", fg: "#3F6212" },
              { name: "ChainSplit", team: "Nova Squad", tag: "Published · Live ↗", bg: C.coralSoft, fg: C.coral },
            ].map((p, i) => (
              <div
                key={i}
                style={{
                  background: C.paper,
                  border: `2px solid ${C.ink}`,
                  borderRadius: 16,
                  padding: "14px 20px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <div>
                  <div style={{ fontFamily: FONT_HEAD, fontSize: 20, fontWeight: 800, color: C.ink }}>{p.name}</div>
                  <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: C.muted }}>by {p.team}</div>
                </div>
                <span style={{ background: p.bg, color: p.fg, fontFamily: FONT_MONO, fontSize: 12, fontWeight: 800, padding: "5px 12px", borderRadius: 999 }}>
                  {p.tag}
                </span>
              </div>
            ))}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- B06: SPRINTS & MILESTONE RAIL ---------------- */
const Beat06Sprints: React.FC<{ dur: number; switchFrame: number }> = ({ dur, switchFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 195, mass: 0.9 } });
  const rFrame = Math.max(0, frame - switchFrame);
  const railSpan = Math.max(85, dur - switchFrame - 24);
  const linePct = interpolate(rFrame, [0, railSpan], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const stages = [
    { name: "Enroll", f: 0 },
    { name: "Milestone 1", f: Math.round(railSpan * 0.24) },
    { name: "Milestone 2", f: Math.round(railSpan * 0.48) },
    { name: "Stage Judged", f: Math.round(railSpan * 0.72) },
    { name: "Payout Released", f: Math.round(railSpan * 0.94) },
  ];
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld dark glow={C.lime} />
      <TopHeader dark />
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingBottom: 60, opacity: enter }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 14, fontWeight: 800, color: C.lime, letterSpacing: "0.08em", marginBottom: 12 }}>
          MULTI-WEEK FUNDED SPRINTS
        </div>
        <div style={{ fontFamily: FONT_HEAD, fontSize: 58, fontWeight: 800, color: "#fff", letterSpacing: "-0.04em", marginBottom: 38 }}>
          Clear Stages. Earn Per Milestone.
        </div>

        <div
          style={{
            width: "86%",
            maxWidth: 1440,
            background: "rgba(255,255,255,0.04)",
            border: `2px solid ${linePct > 95 ? C.lime : "rgba(255,255,255,0.16)"}`,
            borderRadius: 28,
            padding: "46px 52px 54px",
            position: "relative",
          }}
        >
          <div style={{ position: "relative", paddingTop: 10 }}>
            <div style={{ position: "absolute", top: 40, left: "8%", right: "8%", height: 5, background: "rgba(255,255,255,0.12)", borderRadius: 99 }} />
            <div
              style={{
                position: "absolute",
                top: 40,
                left: "8%",
                width: `${84 * (linePct / 100)}%`,
                height: 5,
                background: `linear-gradient(90deg, ${C.violet}, ${C.lime})`,
                borderRadius: 99,
                boxShadow: `0 0 18px ${C.lime}`,
              }}
            />
            <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", position: "relative", zIndex: 2 }}>
              {stages.map((st, idx) => {
                const active = frame >= switchFrame - 20 && rFrame >= st.f;
                return (
                  <div key={idx} style={{ display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center" }}>
                    <div
                      style={{
                        width: 62,
                        height: 62,
                        borderRadius: "50%",
                        background: active ? C.lime : "#161B26",
                        border: `3px solid ${active ? "#fff" : "rgba(255,255,255,0.22)"}`,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        color: C.ink,
                        fontFamily: FONT_HEAD,
                        fontSize: 22,
                        fontWeight: 900,
                      }}
                    >
                      {active ? "✓" : idx + 1}
                    </div>
                    <div style={{ fontFamily: FONT_HEAD, fontSize: 22, fontWeight: 800, color: active ? "#fff" : "#64748B", marginTop: 16 }}>
                      {st.name}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- B07: REWARDS & VERIFIED CERTIFICATE ---------------- */
const Beat07Rewards: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const verified = frame >= Math.max(40, Math.round(dur * 0.48));
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <TopHeader />
      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: "14%",
          bottom: "18%",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 44,
          alignItems: "center",
          opacity: enter,
        }}
      >
        <div style={{ background: "#ECFCCB", border: `2.5px solid ${C.ink}`, boxShadow: `0 10px 0 ${C.ink}`, borderRadius: 28, padding: 30 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: "#3F6212", marginBottom: 8 }}>REWARDS</div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 36, fontWeight: 800, color: C.ink, marginBottom: 22 }}>
            Locked Pools Released Stage by Stage
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
            {[
              { k: "USDC", d: "On-chain payouts" },
              { k: "₹ INR", d: "Direct bank transfers" },
              { k: "Credits", d: "Cloud & AI compute" },
              { k: "Swag", d: "Custom builder kits" },
            ].map((item, i) => (
              <div key={i} style={{ background: C.surface, border: `2px solid ${C.ink}`, borderRadius: 18, padding: "18px 20px" }}>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 28, fontWeight: 800, color: C.violet }}>{item.k}</div>
                <div style={{ fontFamily: FONT_BODY, fontSize: 15, color: C.muted, marginTop: 4 }}>{item.d}</div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ background: "#FEF9C3", border: `2.5px solid ${C.ink}`, boxShadow: `0 10px 0 ${C.ink}`, borderRadius: 28, padding: 30 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: C.coral, marginBottom: 8 }}>CREDENTIAL</div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 36, fontWeight: 800, color: C.ink, marginBottom: 22 }}>
            Plus a Verified Certificate
          </div>
          <div style={{ background: C.surface, border: `2px solid ${C.ink}`, borderLeft: `8px solid ${C.violet}`, borderRadius: 20, padding: 26 }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 800, color: C.violet }}>CERTIFICATE OF ACHIEVEMENT</div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 32, fontWeight: 800, color: C.ink, marginTop: 8 }}>Aanya Sharma</div>
            <div style={{ fontFamily: FONT_BODY, fontSize: 16, color: C.muted, marginTop: 4, marginBottom: 24 }}>
              Verified Craftora Sprint Finisher
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span
                style={{
                  padding: "8px 18px",
                  borderRadius: 999,
                  background: verified ? C.violet : "#FEF3C7",
                  color: verified ? "#fff" : "#92400E",
                  fontFamily: FONT_HEAD,
                  fontSize: 15,
                  fontWeight: 800,
                }}
              >
                {verified ? "✓ Verified Certificate" : "• Verifying..."}
              </span>
              <span style={{ fontFamily: FONT_MONO, fontSize: 14, color: C.violet, fontWeight: 700 }}>craftora.tech/verify</span>
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------------- B08: PARTNER - RENDER ---------------- */
const Beat08Render: React.FC<{ dur: number; switchFrame: number }> = ({ dur, switchFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const phase2 = frame >= switchFrame;
  const s1 = spring({ frame, fps, config: { damping: 18, stiffness: 195, mass: 0.9 } });
  const s2 = spring({ frame: Math.max(0, frame - switchFrame), fps, config: { damping: 17, stiffness: 195, mass: 0.9 } });
  const deployEnd = Math.max(55, dur - switchFrame - 18);
  const deployStep = Math.floor(interpolate(Math.max(0, frame - switchFrame), [12, deployEnd], [0, 3], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld dark glow={C.renderBlue} />
      <TopHeader dark />
      {!phase2 && (
        <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingBottom: 60, opacity: s1 }}>
          <div style={{ padding: "8px 20px", borderRadius: 999, background: "rgba(91,61,245,0.22)", border: `1px solid ${C.violet}`, fontFamily: FONT_MONO, fontSize: 14, fontWeight: 700, color: "#DDD6FE", marginBottom: 18 }}>
            ECOSYSTEM PARTNERSHIPS
          </div>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 64, fontWeight: 800, color: "#fff", textAlign: "center", letterSpacing: "-0.04em", maxWidth: 1120 }}>
            Real Tools, Not Just Opportunities.
          </div>
        </AbsoluteFill>
      )}

      {phase2 && (
        <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", paddingBottom: 60, opacity: s2 }}>
          <div
            style={{
              width: 1220,
              background: "#111521",
              border: `2.5px solid ${C.renderBlue}`,
              boxShadow: "0 24px 80px rgba(70,227,183,0.18)",
              borderRadius: 30,
              padding: "38px 46px",
              display: "grid",
              gridTemplateColumns: "1.05fr 0.95fr",
              gap: 40,
              alignItems: "center",
            }}
          >
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 22 }}>
                <RenderLogoMark size={64} />
                <div>
                  <div style={{ fontFamily: FONT_HEAD, fontSize: 42, fontWeight: 800, color: "#fff" }}>Render</div>
                  <div style={{ fontFamily: FONT_MONO, fontSize: 14, color: C.renderBlue, fontWeight: 700 }}>CLOUD DEPLOYMENT PARTNER</div>
                </div>
              </div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 32, fontWeight: 800, color: "#fff", lineHeight: 1.2, marginBottom: 22 }}>
                Deploy your live hackathon apps directly into production.
              </div>
              <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
                <span style={{ background: C.renderBlue, color: C.ink, fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 800, padding: "8px 18px", borderRadius: 999 }}>
                  ✓ Platform Credits
                </span>
                <span style={{ background: "rgba(255,255,255,0.10)", color: "#fff", border: "1px solid rgba(255,255,255,0.22)", fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 800, padding: "8px 18px", borderRadius: 999 }}>
                  ★ Special Track Prizes
                </span>
              </div>
            </div>

            <div style={{ background: "#07090F", borderRadius: 20, border: "1px solid rgba(255,255,255,0.14)", padding: 26, fontFamily: FONT_MONO, fontSize: 15, color: "#E2E8F0", lineHeight: 1.9 }}>
              <div style={{ color: "#64748B", marginBottom: 10 }}>● craftora-deploy · render.yaml</div>
              <div>$ git push origin main</div>
              <div style={{ color: C.renderBlue }}>{deployStep >= 1 ? "✓ Building container on Render..." : "..."}</div>
              <div style={{ color: C.lime }}>{deployStep >= 2 ? "✓ Credits applied ($ Craftora Track)" : ""}</div>
              <div style={{ marginTop: 8, color: "#fff", fontWeight: 800 }}>
                {deployStep >= 3 ? "🚀 LIVE: https://your-project.onrender.com" : ""}
              </div>
            </div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/* ---------------- B09: PARTNER - ELEVENLABS ---------------- */
const Beat09ElevenLabs: React.FC<{ dur: number; switchFrame: number }> = ({ dur, switchFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const phase2 = frame >= switchFrame;
  const out = interpolate(frame, [Math.max(0, dur - 8), dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: out }}>
      <PaperWorld />
      <TopHeader />
      <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", paddingBottom: 60, opacity: enter }}>
        <div
          style={{
            width: 1180,
            background: C.surface,
            border: `3px solid ${C.ink}`,
            boxShadow: `0 12px 0 ${C.ink}`,
            borderRadius: 30,
            padding: "40px 48px",
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 40,
            alignItems: "center",
          }}
        >
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 18, marginBottom: 20 }}>
              <ElevenLabsLogoMark size={64} />
              <div>
                <div style={{ fontFamily: FONT_HEAD, fontSize: 40, fontWeight: 800, color: C.ink }}>ElevenLabs</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 13, color: C.violet, fontWeight: 800 }}>VOICE AI PARTNER</div>
              </div>
            </div>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 32, fontWeight: 800, color: C.ink, lineHeight: 1.18, marginBottom: 22 }}>
              {phase2 ? "Real Tools to Build Real Products." : "Build natural conversational Voice AI experiences."}
            </div>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              <span style={{ background: C.lime, color: C.ink, border: `1.5px solid ${C.ink}`, fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 800, padding: "8px 18px", borderRadius: 999 }}>
                ✓ Voice AI Credits
              </span>
              <span style={{ background: C.violetSoft, color: C.violet, fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 800, padding: "8px 18px", borderRadius: 999 }}>
                ★ Track Prizes
              </span>
            </div>
          </div>

          {/* Animated Voice AI Spectrum + Dual Partner Summary */}
          <div style={{ background: C.ink, borderRadius: 24, padding: 28, color: "#fff" }}>
            <div style={{ fontFamily: FONT_MONO, fontSize: 13, color: C.lime, marginBottom: 16 }}>
              {phase2 ? "CRAFTORA TOOLKIT · RENDER + ELEVENLABS" : "REAL-TIME VOICE AI STREAM"}
            </div>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", height: 96, gap: 6, marginBottom: 18 }}>
              {Array.from({ length: 22 }).map((_, idx) => {
                const h = 18 + Math.abs(Math.sin(frame * 0.22 + idx * 0.45)) * 70;
                return (
                  <div
                    key={idx}
                    style={{
                      flex: 1,
                      height: h,
                      borderRadius: 99,
                      background: idx % 3 === 0 ? C.lime : C.violet,
                    }}
                  />
                );
              })}
            </div>
            <div style={{ display: "flex", gap: 12 }}>
              <span style={{ background: "rgba(255,255,255,0.1)", padding: "6px 14px", borderRadius: 10, fontFamily: FONT_MONO, fontSize: 13 }}>
                Render Credits
              </span>
              <span style={{ background: "rgba(255,255,255,0.1)", padding: "6px 14px", borderRadius: 10, fontFamily: FONT_MONO, fontSize: 13 }}>
                ElevenLabs AI
              </span>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---------------- B10: OSEN LEGACY + CTA + END LOCKUP ---------------- */
const Beat10OsenCta: React.FC<{ dur: number; switchFrame: number; assets: Record<string, string>; assetBaseUrl?: string }> = ({
  dur,
  switchFrame,
  assets,
  assetBaseUrl,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const phase = frame < switchFrame ? 0 : frame < dur - 82 ? 1 : 2;

  const s1 = spring({ frame, fps, config: { damping: 18, stiffness: 200, mass: 0.9 } });
  const countP = interpolate(frame, [10, Math.max(40, Math.min(120, switchFrame - 14))], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const s2 = spring({ frame: Math.max(0, frame - switchFrame), fps, config: { damping: 17, stiffness: 200, mass: 0.9 } });
  const s3 = spring({ frame: Math.max(0, frame - (dur - 82)), fps, config: { damping: 17, stiffness: 190, mass: 0.9 } });

  const photos = [
    resolveMediaSrc(assets.event_demoday, assetBaseUrl),
    resolveMediaSrc(assets.event_awards, assetBaseUrl),
    resolveMediaSrc(assets.event_hackathon, assetBaseUrl),
    resolveMediaSrc(assets.event_meetup, assetBaseUrl),
  ];

  return (
    <AbsoluteFill>
      <PaperWorld />
      {phase === 0 && (
        <div
          style={{
            position: "absolute",
            left: "6%",
            right: "6%",
            top: "12%",
            bottom: "18%",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            gap: 28,
            opacity: s1,
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div style={{ fontFamily: FONT_HEAD, fontSize: 48, fontWeight: 800, color: C.ink, letterSpacing: "-0.04em" }}>
              Built by <span style={{ color: C.violet }}>OSEN</span>
            </div>
            <div
              style={{
                background: C.ink,
                borderRadius: 20,
                padding: "16px 32px",
                display: "flex",
                gap: 42,
              }}
            >
              {[
                { v: `${Math.round(20 * countP)}+`, l: "Events Organized" },
                { v: `${Math.round(35 * countP)}+`, l: "Cities Reached" },
                { v: `${Math.round(200 * countP)}+`, l: "Events Supported" },
              ].map((st, i) => (
                <div key={i}>
                  <div style={{ fontFamily: FONT_HEAD, fontSize: 38, fontWeight: 800, color: C.lime }}>{st.v}</div>
                  <div style={{ fontFamily: FONT_BODY, fontSize: 14, color: "#CBD5E1" }}>{st.l}</div>
                </div>
              ))}
            </div>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 18 }}>
            {photos.map((src, i) => (
              <div
                key={i}
                style={{
                  height: 270,
                  borderRadius: 18,
                  overflow: "hidden",
                  border: `2.5px solid ${C.ink}`,
                  boxShadow: `0 6px 0 ${C.ink}`,
                  background: C.ink,
                }}
              >
                {src && <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "left top" }} />}
              </div>
            ))}
          </div>
        </div>
      )}

      {phase === 1 && (
        <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingBottom: 60, opacity: s2 }}>
          <div style={{ fontFamily: FONT_HEAD, fontSize: 52, fontWeight: 800, color: C.ink, letterSpacing: "-0.04em", marginBottom: 32 }}>
            चलो, मिलकर कुछ शानदार बनाते हैं!
          </div>
          <div style={{ display: "flex", gap: 32 }}>
            <div style={{ width: 470, background: C.violet, border: `2.5px solid ${C.ink}`, boxShadow: `0 9px 0 ${C.ink}`, borderRadius: 24, padding: "30px 34px", color: "#fff" }}>
              <div style={{ fontFamily: FONT_MONO, fontSize: 13, opacity: 0.85 }}>FOR BUILDERS</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 31, fontWeight: 800, marginTop: 10, whiteSpace: "nowrap" }}>Find your next build →</div>
            </div>
            <div style={{ width: 470, background: C.surface, border: `2.5px solid ${C.ink}`, boxShadow: `0 9px 0 ${C.ink}`, borderRadius: 24, padding: "30px 34px", color: C.ink }}>
              <div style={{ fontFamily: FONT_MONO, fontSize: 13, color: C.coral, fontWeight: 700 }}>FOR ORGANISERS</div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 31, fontWeight: 800, marginTop: 10, whiteSpace: "nowrap" }}>Host on Craftora →</div>
            </div>
          </div>
        </AbsoluteFill>
      )}

      {phase === 2 && (
        <AbsoluteFill
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            opacity: s3,
            transform: `scale(${interpolate(frame, [dur - 82, dur], [0.97, 1.015], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })})`,
          }}
        >
          <div
            style={{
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
              color: "#fff",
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

/* ---------------- MASTER HINGLISH ORCHESTRATOR ---------------- */
export const CraftoraHindiFilm: React.FC<CraftoraHindiFilmProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;

  const audioSrc = resolveMediaSrc(props.masterAudioPath, props.assetBaseUrl);
  const bm = new Map(props.beats.map((b) => [b.id, b]));
  const g = (id: string) => bm.get(id)!;

  const sw = (b: CraftoraHindiBeat, fallbackFrames: number) =>
    b.sub_segments.length > 1 ? Math.round((b.sub_segments[1].start_sec - b.start_sec) * fps) : fallbackFrames;

  const b1 = g("b01_hook");
  const b2 = g("b02_craftora_hub");
  const b3 = g("b03_scale");
  const b4 = g("b04_hackathons");
  const b5 = g("b05_live_project");
  const b6 = g("b06_sprints");
  const b7 = g("b07_rewards");
  const b8 = g("b08_render");
  const b9 = g("b09_elevenlabs");
  const b10 = g("b10_osen_cta");

  const hideCaptions = frame >= b10.start_frame + b10.duration_frames - 82;

  return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <Sequence from={b1.start_frame} durationInFrames={b1.duration_frames}>
        <Beat01Hook dur={b1.duration_frames} />
      </Sequence>
      <Sequence from={b2.start_frame} durationInFrames={b2.duration_frames}>
        <Beat02Hub dur={b2.duration_frames} switchFrame={sw(b2, 75)} />
      </Sequence>
      <Sequence from={b3.start_frame} durationInFrames={b3.duration_frames}>
        <Beat03Scale dur={b3.duration_frames} />
      </Sequence>
      <Sequence from={b4.start_frame} durationInFrames={b4.duration_frames}>
        <Beat04Hackathons dur={b4.duration_frames} switchFrame={sw(b4, 130)} />
      </Sequence>
      <Sequence from={b5.start_frame} durationInFrames={b5.duration_frames}>
        <Beat05LiveProject dur={b5.duration_frames} />
      </Sequence>
      <Sequence from={b6.start_frame} durationInFrames={b6.duration_frames}>
        <Beat06Sprints dur={b6.duration_frames} switchFrame={sw(b6, 95)} />
      </Sequence>
      <Sequence from={b7.start_frame} durationInFrames={b7.duration_frames}>
        <Beat07Rewards dur={b7.duration_frames} />
      </Sequence>
      <Sequence from={b8.start_frame} durationInFrames={b8.duration_frames}>
        <Beat08Render dur={b8.duration_frames} switchFrame={sw(b8, 160)} />
      </Sequence>
      <Sequence from={b9.start_frame} durationInFrames={b9.duration_frames}>
        <Beat09ElevenLabs dur={b9.duration_frames} switchFrame={sw(b9, 140)} />
      </Sequence>
      <Sequence from={b10.start_frame} durationInFrames={b10.duration_frames}>
        <Beat10OsenCta dur={b10.duration_frames} switchFrame={sw(b10, 360)} assets={props.assets || {}} assetBaseUrl={props.assetBaseUrl} />
      </Sequence>

      {!hideCaptions && (
        <CaptionsOverlay
          captions={props.captions || []}
          palette={{ primary: C.violet, accent: C.lime, textPrimary: "#FFFFFF" }}
          typography={{ bodyFont: FONT_BODY, captionStyle: "bold-keyword-pop" }}
          aspectRatio="16:9"
          hasLowerThird={false}
        />
      )}

      {audioSrc && <Audio src={audioSrc} volume={1.0} />}
    </AbsoluteFill>
  );
};
