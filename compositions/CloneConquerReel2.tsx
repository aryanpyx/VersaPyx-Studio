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

export interface Reel2CaptionWord {
  word: string;
  start_sec: number;
  end_sec: number;
  highlight?: boolean;
}

export interface Reel2Caption {
  index: number;
  speaker: string;
  start_sec: number;
  end_sec: number;
  text: string;
  words: Reel2CaptionWord[];
}

export interface Reel2Segment {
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

export interface CloneConquerReel2Props {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  content_dur_sec: number;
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
  segments: Reel2Segment[];
  captions: Reel2Caption[];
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
  gold: "#EAB308",
  glassBg: "rgba(15, 24, 4, 0.78)",
  glassBorder: "rgba(163, 230, 53, 0.34)",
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
    const opacity = 0.16 + 0.22 * (0.5 + 0.5 * Math.sin(frame * 0.045 + i * 1.7));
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

/* ------------------------- VIRTUAL HUD / GRAPHIC CARDS ------------------------- */

const EntryRadarOverlay: React.FC<{
  nowSec: number;
  segDur: number;
  layers: CloneConquerReel2Props["poster_layers"];
  assetBaseUrl?: string;
}> = ({ nowSec, segDur, layers, assetBaseUrl }) => {
  const { fps } = useVideoConfig();
  const f = Math.round(nowSec * fps);
  const pop = spring({
    frame: f,
    fps,
    config: { damping: 16, stiffness: 150, mass: 0.7 },
  });
  const exitFade = interpolate(nowSec, [Math.max(0.5, segDur - 0.35), segDur], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scanY = interpolate(nowSec, [0, segDur], [18, 82]);
  const logoSrc = resolveMediaSrc(layers.osen_craftora, assetBaseUrl);

  return (
    <AbsoluteFill style={{ opacity: pop * exitFade, pointerEvents: "none" }}>
      {/* Sleek optical scan beam */}
      <div
        style={{
          position: "absolute",
          left: "6%",
          right: "6%",
          top: `${scanY}%`,
          height: 2,
          background: `linear-gradient(90deg, transparent 0%, ${THEME.lime}88 50%, transparent 100%)`,
          boxShadow: `0 0 18px ${THEME.lime}`,
          opacity: 0.55,
        }}
      />

      {/* Corner camera brackets */}
      {[
        { top: 155, left: 48, borderTop: "3px solid", borderLeft: "3px solid" },
        { top: 155, right: 48, borderTop: "3px solid", borderRight: "3px solid" },
        { bottom: 260, left: 48, borderBottom: "3px solid", borderLeft: "3px solid" },
        { bottom: 260, right: 48, borderBottom: "3px solid", borderRight: "3px solid" },
      ].map((st, idx) => (
        <div
          key={idx}
          style={{
            position: "absolute",
            width: 34,
            height: 34,
            borderColor: `${THEME.mint}AA`,
            ...st,
          }}
        />
      ))}

      {/* Dynamic Hero Opening Title Over Entrance Footage (Never hides video!) */}
      <div
        style={{
          position: "absolute",
          left: "7.5%",
          right: "7.5%",
          bottom: "15.5%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${interpolate(pop, [0, 1], [32, 0])}px)`,
        }}
      >
        <div
          style={{
            width: "100%",
            padding: "22px 26px",
            borderRadius: 22,
            background: "linear-gradient(145deg, rgba(19, 29, 3, 0.88), rgba(38, 56, 10, 0.78))",
            border: `1.5px solid ${THEME.lime}66`,
            boxShadow: "0 18px 46px rgba(0, 0, 0, 0.55)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
            textAlign: "center",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            {logoSrc && (
              <Img
                src={logoSrc}
                style={{
                  height: 30,
                  objectFit: "contain",
                  filter: "brightness(1.06)",
                }}
              />
            )}
            <span
              style={{
                padding: "4px 12px",
                borderRadius: 999,
                backgroundColor: "rgba(163, 230, 53, 0.16)",
                border: `1px solid ${THEME.lime}55`,
                fontFamily: FONT_BODY,
                fontSize: 16,
                fontWeight: 700,
                letterSpacing: "0.10em",
                color: THEME.mint,
              }}
            >
              MEDIA BYTE · SONIPAT
            </span>
          </div>

          <div
            style={{
              fontFamily: FONT_HEAD,
              fontSize: 48,
              fontWeight: 800,
              letterSpacing: "-0.02em",
              lineHeight: 1.06,
              color: THEME.cream,
              textShadow: "0 4px 16px rgba(0,0,0,0.5)",
            }}
          >
            CLONE &amp; <span style={{ color: THEME.mint }}>CONQUER</span> 2026
          </div>

          <div
            style={{
              fontFamily: FONT_BODY,
              fontSize: 21,
              fontWeight: 600,
              color: "rgba(248, 246, 235, 0.88)",
              letterSpacing: "0.02em",
            }}
          >
            Inside the Hacking Room · Builders, Projects &amp; Mindset
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SonipatHostCard: React.FC<{
  nowSec: number;
  segStart: number;
  triggers: Record<string, number>;
}> = ({ nowSec, segStart, triggers }) => {
  const { fps } = useVideoConfig();
  const rel = Math.max(0, nowSec - segStart);
  const tSonipat = Math.max(segStart + 0.5, triggers.sonipat ?? segStart + 1.5);
  const tClone = Math.max(tSonipat + 1.0, triggers.clone_conquer ?? segStart + 3.8);

  const showPin = nowSec >= tSonipat - 0.15;
  const showEvent = nowSec >= tClone - 0.15;

  const pinSpring = showPin
    ? spring({ frame: Math.round((nowSec - (tSonipat - 0.15)) * fps), fps, config: { damping: 14, stiffness: 170 } })
    : 0;
  const eventSpring = showEvent
    ? spring({ frame: Math.round((nowSec - (tClone - 0.15)) * fps), fps, config: { damping: 14, stiffness: 170 } })
    : 0;

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "6%",
        right: "6%",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 10,
        pointerEvents: "none",
      }}
    >
      {showPin && (
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            padding: "11px 20px",
            borderRadius: 16,
            background: THEME.glassBg,
            border: `1.5px solid ${THEME.glassBorder}`,
            boxShadow: "0 10px 28px rgba(0,0,0,0.4)",
            opacity: pinSpring,
            transform: `translateY(${interpolate(pinSpring, [0, 1], [-18, 0])}px)`,
          }}
        >
          {/* SVG Location Pin Icon */}
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path
              d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"
              stroke={THEME.mint}
              strokeWidth="2.2"
              fill={`${THEME.lime}33`}
            />
            <circle cx="12" cy="9" r="2.5" fill={THEME.cream} />
          </svg>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 22, fontWeight: 700, color: THEME.cream }}>
            SONIPAT · <span style={{ color: THEME.mint }}>Rishihood University</span>
          </span>
        </div>
      )}

      {showEvent && (
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            padding: "10px 20px",
            borderRadius: 14,
            background: "linear-gradient(90deg, rgba(46, 66, 9, 0.90), rgba(24, 36, 5, 0.88))",
            border: `1.5px solid ${THEME.mint}77`,
            boxShadow: "0 12px 32px rgba(0,0,0,0.45)",
            opacity: eventSpring,
            transform: `scale(${interpolate(eventSpring, [0, 1], [0.9, 1])})`,
          }}
        >
          <span style={{ fontFamily: FONT_HEAD, fontSize: 20, fontWeight: 800, color: THEME.mint, letterSpacing: "0.06em" }}>
            HACKATHON
          </span>
          <span style={{ color: "rgba(248,246,235,0.4)" }}>•</span>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 21, fontWeight: 700, color: THEME.cream }}>
            Clone &amp; Conquer · Prize Pool ₹15,000
          </span>
        </div>
      )}
    </div>
  );
};

const BuildersFloorCard: React.FC<{ nowSec: number; isBroll: boolean; triggers: Record<string, number> }> = ({
  nowSec,
  isBroll,
}) => {
  const { fps } = useVideoConfig();
  const pulse = 0.55 + 0.45 * Math.sin(nowSec * 6.5);
  return (
    <div
      style={{
        position: "absolute",
        top: "10.8%",
        left: "6%",
        right: "6%",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 10,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          padding: "12px 22px",
          borderRadius: 16,
          background: isBroll
            ? "linear-gradient(135deg, rgba(24, 38, 6, 0.88), rgba(46, 66, 9, 0.86))"
            : THEME.glassBg,
          border: `1.5px solid ${THEME.mint}66`,
          boxShadow: "0 12px 32px rgba(0,0,0,0.45)",
        }}
      >
        <div
          style={{
            width: 11,
            height: 11,
            borderRadius: "50%",
            backgroundColor: THEME.lime,
            opacity: pulse,
            boxShadow: `0 0 12px ${THEME.lime}`,
          }}
        />
        <span style={{ fontFamily: FONT_HEAD, fontSize: 22, fontWeight: 800, color: THEME.cream, letterSpacing: "0.04em" }}>
          {isBroll ? "LIVE FLOOR // BUILDERS SHIPPING PROTOTYPES" : "LET'S SEE WHAT BUILDERS ARE BUILDING →"}
        </span>
      </div>
    </div>
  );
};

const JourneyPipelineCard: React.FC<{
  nowSec: number;
  segStart: number;
  triggers: Record<string, number>;
}> = ({ nowSec, segStart, triggers }) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 16, stiffness: 150 },
  });
  const tFeedback = triggers.feedback ?? 22.0;
  const tTidbits = triggers.tidbits ?? 25.0;
  const s1Active = true;
  const s2Active = nowSec >= tFeedback - 0.1;
  const s3Active = nowSec >= tTidbits - 0.1;

  const nodes = [
    { num: "01", label: "First Hackathon", active: s1Active },
    { num: "02", label: "Mentor Feedback", active: s2Active },
    { num: "03", label: "Valuable Tidbits", active: s3Active },
  ];

  return (
    <div
      style={{
        position: "absolute",
        top: "10.6%",
        left: "5.5%",
        right: "5.5%",
        display: "flex",
        justifyContent: "center",
        opacity: pop,
        transform: `translateY(${interpolate(pop, [0, 1], [-16, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          width: "100%",
          padding: "14px 18px",
          borderRadius: 18,
          background: THEME.glassBg,
          border: `1.5px solid ${THEME.glassBorder}`,
          boxShadow: "0 12px 32px rgba(0,0,0,0.45)",
          display: "flex",
          flexDirection: "column",
          gap: 10,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, letterSpacing: "0.09em", color: THEME.mint }}>
            TEAM CONQUERORS · BUILDER JOURNEY
          </span>
          <span style={{ fontFamily: FONT_BODY, fontSize: 14, fontWeight: 600, color: "rgba(248,246,235,0.68)" }}>
            LONG-TERM ITERATION
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
          {nodes.map((n, i) => (
            <React.Fragment key={n.num}>
              <div
                style={{
                  flex: 1,
                  padding: "8px 10px",
                  borderRadius: 12,
                  backgroundColor: n.active ? "rgba(163, 230, 53, 0.22)" : "rgba(255,255,255,0.05)",
                  border: `1px solid ${n.active ? THEME.mint : "rgba(255,255,255,0.12)"}`,
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                }}
              >
                <span
                  style={{
                    fontFamily: FONT_HEAD,
                    fontSize: 15,
                    fontWeight: 800,
                    color: n.active ? THEME.greenDeep : "rgba(248,246,235,0.5)",
                    backgroundColor: n.active ? THEME.mint : "rgba(255,255,255,0.1)",
                    padding: "2px 7px",
                    borderRadius: 6,
                  }}
                >
                  {n.num}
                </span>
                <span
                  style={{
                    fontFamily: FONT_BODY,
                    fontSize: 16,
                    fontWeight: 700,
                    color: n.active ? THEME.cream : "rgba(248,246,235,0.52)",
                  }}
                >
                  {n.label}
                </span>
              </div>
              {i < nodes.length - 1 && (
                <div
                  style={{
                    width: 14,
                    height: 2,
                    backgroundColor: nodes[i + 1].active ? THEME.mint : "rgba(255,255,255,0.18)",
                  }}
                />
              )}
            </React.Fragment>
          ))}
        </div>
      </div>
    </div>
  );
};

const BandcampVirtualCard: React.FC<{
  nowSec: number;
  segStart: number;
  triggers: Record<string, number>;
}> = ({ nowSec, segStart, triggers }) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 15, stiffness: 160 },
  });
  const tBandcamp = triggers.bandcamp ?? segStart + 0.4;
  const tArtists = triggers.artists ?? tBandcamp + 1.5;
  const tCultures = triggers.music_cultures ?? tArtists + 3.0;

  const isNamed = nowSec >= tBandcamp - 0.15;
  const artistsLit = nowSec >= tArtists - 0.15;
  const culturesLit = nowSec >= tCultures - 0.15;

  const bars = Array.from({ length: 18 }, (_, idx) => {
    const wave = 0.35 + 0.65 * Math.abs(Math.sin(nowSec * (5.2 + (idx % 4) * 0.9) + idx * 0.65));
    return Math.round(10 + wave * 34);
  });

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
          background: "linear-gradient(135deg, rgba(16, 26, 4, 0.88), rgba(38, 56, 10, 0.82))",
          border: `1.5px solid ${isNamed ? THEME.mint : THEME.glassBorder}`,
          boxShadow: "0 16px 40px rgba(0, 0, 0, 0.52)",
          display: "flex",
          flexDirection: "column",
          gap: 12,
        }}
      >
        {/* Top Row: Virtual Music Platform Header + Live Waveform Equalizer */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            {/* Animated Spinning Vinyl / Waveform Badge */}
            <svg
              width="42"
              height="42"
              viewBox="0 0 42 42"
              style={{ transform: `rotate(${(nowSec * 90) % 360}deg)` }}
            >
              <circle cx="21" cy="21" r="19" fill="#1B2804" stroke={THEME.mint} strokeWidth="2.2" />
              <circle cx="21" cy="21" r="12" fill="none" stroke="rgba(248,246,235,0.28)" strokeWidth="1.2" strokeDasharray="6 4" />
              <circle cx="21" cy="21" r="5" fill={THEME.lime} />
            </svg>
            <div>
              <div style={{ fontFamily: FONT_BODY, fontSize: 14, fontWeight: 700, letterSpacing: "0.09em", color: THEME.mint }}>
                {isNamed ? "PROJECT // APP CLONE" : "CHALLENGE // PRODUCT BUILD"}
              </div>
              <div style={{ fontFamily: FONT_HEAD, fontSize: 28, fontWeight: 800, color: THEME.cream, lineHeight: 1.1 }}>
                {isNamed ? "Bandcamp Clone" : "Music Platform"}
              </div>
            </div>
          </div>

          {/* 18-Bar Reactive Equalizer Waveform */}
          <div style={{ display: "flex", alignItems: "center", gap: 3.5, height: 46 }}>
            {bars.map((h, i) => (
              <div
                key={i}
                style={{
                  width: 5,
                  height: h,
                  borderRadius: 4,
                  background: i % 2 === 0 ? THEME.mint : THEME.cream,
                  opacity: 0.9,
                }}
              />
            ))}
          </div>
        </div>

        {/* Bottom Chips: Artists & Music Cultures */}
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              flex: 1,
              padding: "7px 12px",
              borderRadius: 10,
              backgroundColor: artistsLit ? "rgba(163, 230, 53, 0.24)" : "rgba(255,255,255,0.06)",
              border: `1px solid ${artistsLit ? THEME.mint : "rgba(255,255,255,0.14)"}`,
              fontFamily: FONT_BODY,
              fontSize: 17,
              fontWeight: 700,
              color: artistsLit ? THEME.cream : "rgba(248,246,235,0.58)",
              textAlign: "center",
            }}
          >
            FOR ARTISTS
          </div>
          <span style={{ color: THEME.mint, fontWeight: 800, fontSize: 18 }}>⟷</span>
          <div
            style={{
              flex: 1.35,
              padding: "7px 12px",
              borderRadius: 10,
              backgroundColor: culturesLit ? "rgba(163, 230, 53, 0.24)" : "rgba(255,255,255,0.06)",
              border: `1px solid ${culturesLit ? THEME.mint : "rgba(255,255,255,0.14)"}`,
              fontFamily: FONT_BODY,
              fontSize: 17,
              fontWeight: 700,
              color: culturesLit ? THEME.cream : "rgba(248,246,235,0.58)",
              textAlign: "center",
            }}
          >
            DIFFERENT MUSIC CULTURES
          </div>
        </div>
      </div>
    </div>
  );
};

const UxUpgradePipelineCard: React.FC<{
  nowSec: number;
  segStart: number;
  triggers: Record<string, number>;
}> = ({ nowSec, segStart, triggers }) => {
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - segStart) * fps)),
    fps,
    config: { damping: 15, stiffness: 160 },
  });
  const tImp = triggers.improvements ?? segStart + 1.8;
  const tFriendly = triggers.user_friendly ?? tImp + 2.0;

  const uxOn = nowSec >= tImp - 0.15;
  const friendlyOn = nowSec >= tFriendly - 0.2;
  const toggleProgress = friendlyOn
    ? spring({ frame: Math.max(0, Math.round((nowSec - (tFriendly - 0.2)) * fps)), fps, config: { damping: 12, stiffness: 180 } })
    : 0;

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
          padding: "16px 20px",
          borderRadius: 20,
          background: THEME.glassBg,
          border: `1.5px solid ${THEME.mint}66`,
          boxShadow: "0 14px 36px rgba(0,0,0,0.48)",
          display: "flex",
          flexDirection: "column",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 18, fontWeight: 800, letterSpacing: "0.06em", color: THEME.mint }}>
            BANDCAMP BUILD · PRODUCT UPGRADE
          </span>
          {/* Interactive animated UX toggle */}
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, color: THEME.cream }}>
              USER-FRIENDLY UI
            </span>
            <div
              style={{
                width: 46,
                height: 24,
                borderRadius: 999,
                padding: 3,
                backgroundColor: friendlyOn ? THEME.lime : "rgba(255,255,255,0.22)",
                display: "flex",
                alignItems: "center",
              }}
            >
              <div
                style={{
                  width: 18,
                  height: 18,
                  borderRadius: "50%",
                  backgroundColor: THEME.greenDeep,
                  transform: `translateX(${interpolate(toggleProgress, [0, 1], [0, 22])}px)`,
                }}
              />
            </div>
          </div>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {[
            { title: "01 · Core Clone", on: true },
            { title: "02 · UX Improvements", on: uxOn },
            { title: "03 · User Feedbacks", on: friendlyOn },
          ].map((step) => (
            <div
              key={step.title}
              style={{
                flex: 1,
                padding: "9px 10px",
                borderRadius: 12,
                backgroundColor: step.on ? "rgba(163, 230, 53, 0.20)" : "rgba(255,255,255,0.05)",
                border: `1px solid ${step.on ? THEME.mint : "rgba(255,255,255,0.14)"}`,
                fontFamily: FONT_BODY,
                fontSize: 16,
                fontWeight: 700,
                color: step.on ? THEME.cream : "rgba(248,246,235,0.5)",
                textAlign: "center",
              }}
            >
              {step.on ? "✓ " : ""}
              {step.title}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const Confidence100Card: React.FC<{
  nowSec: number;
  triggers: Record<string, number>;
}> = ({ nowSec, triggers }) => {
  const { fps } = useVideoConfig();
  const t100 = triggers.confident_100 ?? 54.0;
  const tPrize = triggers.first_prize ?? t100 + 5.5;
  if (nowSec < t100 - 0.15) return null;

  const pop = spring({
    frame: Math.max(0, Math.round((nowSec - (t100 - 0.15)) * fps)),
    fps,
    config: { damping: 13, stiffness: 170 },
  });
  const pctFill = interpolate(nowSec, [t100 - 0.1, t100 + 0.85], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const r = 34;
  const circ = 2 * Math.PI * r;
  const dashOffset = circ * (1 - pctFill / 100);
  const prizePop =
    nowSec >= tPrize - 0.15
      ? spring({ frame: Math.max(0, Math.round((nowSec - (tPrize - 0.15)) * fps)), fps, config: { damping: 12, stiffness: 180 } })
      : 0;

  return (
    <div
      style={{
        position: "absolute",
        top: "10.8%",
        left: "6%",
        right: "6%",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 14,
        opacity: pop,
        transform: `translateY(${interpolate(pop, [0, 1], [-18, 0])}px)`,
        pointerEvents: "none",
      }}
    >
      {/* Left: Animated Radial Progress Ring 0 -> 100% */}
      <div
        style={{
          flex: 1,
          padding: "12px 18px",
          borderRadius: 20,
          background: "linear-gradient(135deg, rgba(16, 26, 4, 0.90), rgba(38, 56, 10, 0.84))",
          border: `1.5px solid ${THEME.mint}88`,
          boxShadow: "0 14px 36px rgba(0,0,0,0.5)",
          display: "flex",
          alignItems: "center",
          gap: 16,
        }}
      >
        <div style={{ position: "relative", width: 82, height: 82, flexShrink: 0 }}>
          <svg width="82" height="82" viewBox="0 0 82 82">
            <circle cx="41" cy="41" r={r} fill="none" stroke="rgba(248,246,235,0.16)" strokeWidth="7" />
            <circle
              cx="41"
              cy="41"
              r={r}
              fill="none"
              stroke={THEME.mint}
              strokeWidth="7"
              strokeLinecap="round"
              strokeDasharray={circ}
              strokeDashoffset={dashOffset}
              transform="rotate(-90 41 41)"
            />
          </svg>
          <div
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: FONT_HEAD,
              fontSize: 21,
              fontWeight: 800,
              color: THEME.cream,
            }}
          >
            {Math.round(pctFill)}%
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <span style={{ fontFamily: FONT_BODY, fontSize: 15, fontWeight: 700, letterSpacing: "0.09em", color: THEME.mint }}>
            TEAM CONQUERORS
          </span>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 27, fontWeight: 800, color: THEME.cream }}>
            100% Confident to Win
          </span>
        </div>
      </div>

      {/* Right: #1 FIRST PRIZE Spark Badge on trigger */}
      {prizePop > 0 && (
        <div
          style={{
            padding: "16px 20px",
            borderRadius: 20,
            background: "linear-gradient(135deg, #364D0B, #1B2804)",
            border: `2px solid ${THEME.gold}`,
            boxShadow: `0 0 28px rgba(234, 179, 8, 0.45)`,
            opacity: prizePop,
            transform: `scale(${interpolate(prizePop, [0, 1], [0.75, 1])})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
          }}
        >
          <span style={{ fontFamily: FONT_HEAD, fontSize: 28, fontWeight: 900, color: "#FDE047", lineHeight: 1 }}>
            #1
          </span>
          <span style={{ fontFamily: FONT_HEAD, fontSize: 16, fontWeight: 800, color: THEME.cream, letterSpacing: "0.06em" }}>
            FIRST PRIZE
          </span>
        </div>
      )}
    </div>
  );
};

/* ------------------------- ANIMATED TEAM OSEN POSTER OUTRO ------------------------- */

const TeamOsenOutroCard: React.FC<{
  layers: CloneConquerReel2Props["poster_layers"];
  assetBaseUrl?: string;
  outroFrames: number;
}> = ({ layers, assetBaseUrl, outroFrames }) => {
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

      {/* Genuine Heritage Botanical Arch Border from Poster */}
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

      {/* Structured Heritage Vertical Lockup (safely inset clear of arch notches) */}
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
        {/* Top Co-Host Lockup: OSEN | craftora */}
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

        {/* Center Hero Gratitude Headline (User Requirement #9) */}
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
            Thanks from{" "}
            <span style={{ color: THEME.mint }}>Team OSEN</span>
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

        {/* Bottom Poster Prize, Venue & Partner Lockup */}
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
          {prizeSrc && (
            <Img
              src={prizeSrc}
              style={{
                width: 320,
                objectFit: "contain",
                opacity: 0.96,
              }}
            />
          )}
          {dateVenueSrc && (
            <Img
              src={dateVenueSrc}
              style={{
                width: 520,
                objectFit: "contain",
              }}
            />
          )}
          {sponsorsSrc && (
            <Img
              src={sponsorsSrc}
              style={{
                width: 460,
                objectFit: "contain",
                opacity: 0.92,
              }}
            />
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------- MAIN REEL2 COMPOSITION ------------------------- */

export const CloneConquerReel2: React.FC<CloneConquerReel2Props> = ({
  fps,
  content_dur_sec,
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
  const contentFrames = Math.round(content_dur_sec * fps);
  const outroFrames = Math.max(60, Math.round(outro_dur_sec * fps));

  const videoSrc = resolveMediaSrc(video_path, assetBaseUrl);
  const audioSrc = resolveMediaSrc(audio_mix_path, assetBaseUrl);

  const inContent = nowSec < content_dur_sec;
  const activeSeg = segments.find((s) => nowSec >= s.start_sec && nowSec < s.end_sec) ?? segments[segments.length - 1];
  const activeCap = captions.find((c) => nowSec >= c.start_sec && nowSec < c.end_sec);

  // Subtle breathing zoom during video playback (smooth camera life without dizzy oscillation)
  const segElapsed = activeSeg ? Math.max(0, nowSec - activeSeg.start_sec) : 0;
  const segDur = activeSeg ? Math.max(0.4, activeSeg.actual_dur_sec) : 1;
  const subtleDrift = interpolate(segElapsed, [0, segDur], [1.0, 1.018], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Caption spring entrance
  const capFrame = activeCap ? Math.max(0, Math.round((nowSec - activeCap.start_sec) * fps)) : 0;
  const capSpring = activeCap
    ? spring({ frame: capFrame, fps, config: { damping: 18, stiffness: 220, mass: 0.6 } })
    : 0;
  const capY = interpolate(capSpring, [0, 1], [14, 0]);

  return (
    <AbsoluteFill style={{ backgroundColor: THEME.greenDeep }}>
      {/* Master broadcast audio track (-14 LUFS, ducked CC-BY music + SFX + restored dialogue) */}
      {audioSrc && <Audio src={audioSrc} />}

      {/* Layer 1: Continuous color-matched 60fps Video Edit */}
      <Sequence from={0} durationInFrames={contentFrames}>
        <AbsoluteFill style={{ transform: `scale(${subtleDrift})` }}>
          {videoSrc && (
            <OffthreadVideo
              src={videoSrc}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          )}
        </AbsoluteFill>
      </Sequence>

      {/* Layer 1B: Subtle top/bottom gradient legibility scrim + floating motes */}
      {inContent && (
        <AbsoluteFill
          style={{
            background:
              "linear-gradient(180deg, rgba(15,24,4,0.62) 0%, rgba(15,24,4,0.0) 19%, rgba(15,24,4,0.0) 72%, rgba(15,24,4,0.72) 100%)",
            pointerEvents: "none",
          }}
        />
      )}
      {inContent && <AmbientMotes count={10} frame={frame} tint={THEME.lime} />}

      {/* Layer 2: Persistent Sleek Header Bar (top: 4.3%, safely above heads) */}
      {inContent && (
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
      {inContent && activeSeg?.widget === "entry_radar" && (
        <EntryRadarOverlay
          nowSec={nowSec}
          segDur={activeSeg.actual_dur_sec}
          layers={poster_layers}
          assetBaseUrl={assetBaseUrl}
        />
      )}
      {inContent && activeSeg?.widget === "sonipat_host" && (
        <SonipatHostCard nowSec={nowSec} segStart={activeSeg.start_sec} triggers={triggers} />
      )}
      {inContent && (activeSeg?.widget === "builders_callout" || activeSeg?.widget === "floor_telemetry") && (
        <BuildersFloorCard
          nowSec={nowSec}
          isBroll={activeSeg.widget === "floor_telemetry"}
          triggers={triggers}
        />
      )}
      {inContent && activeSeg?.widget === "journey_card" && (
        <JourneyPipelineCard
          nowSec={nowSec}
          segStart={segments.find((s) => s.id === "c08_exp_a")?.start_sec ?? activeSeg.start_sec}
          triggers={triggers}
        />
      )}
      {inContent && (activeSeg?.widget === "bandcamp_intro" || activeSeg?.widget === "bandcamp_wave") && (
        <BandcampVirtualCard
          nowSec={nowSec}
          segStart={segments.find((s) => s.id === "c11_clone_intro")?.start_sec ?? activeSeg.start_sec}
          triggers={triggers}
        />
      )}
      {inContent && activeSeg?.widget === "ux_pipeline" && (
        <UxUpgradePipelineCard
          nowSec={nowSec}
          segStart={segments.find((s) => s.id === "c13_broll_bridge")?.start_sec ?? activeSeg.start_sec}
          triggers={triggers}
        />
      )}
      {inContent && activeSeg?.widget === "confidence_100" && (
        <Confidence100Card nowSec={nowSec} triggers={triggers} />
      )}
      {inContent && activeSeg?.widget === "wrap_badge" && (
        <div
          style={{
            position: "absolute",
            top: "10.8%",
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
              boxShadow: "0 12px 28px rgba(0,0,0,0.45)",
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
            }}
          >
            <div style={{ width: 10, height: 10, borderRadius: "50%", backgroundColor: THEME.lime }} />
            <span style={{ fontFamily: FONT_HEAD, fontSize: 21, fontWeight: 800, color: THEME.cream }}>
              TEAM CONQUERORS · CLONE &amp; CONQUER 2026
            </span>
          </div>
        </div>
      )}

      {/* Layer 4: Broadcast-Safe Synchronized Subtitles (bottom: 15.5%, never over faces) */}
      {inContent && activeCap && (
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
          {/* Speaker label tag */}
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
                const color = isHighlight
                  ? THEME.mint
                  : isSpokenOrCurrent
                  ? "#FFFFFF"
                  : "rgba(248, 246, 235, 0.78)";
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

      {/* Layer 5: Branded Heritage Animated Outro ("Thanks from Team OSEN for joining this hackathon!") */}
      <Sequence from={Math.max(0, contentFrames - 6)} durationInFrames={outroFrames + 6}>
        <TeamOsenOutroCard
          layers={poster_layers}
          assetBaseUrl={assetBaseUrl}
          outroFrames={outroFrames + 6}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
