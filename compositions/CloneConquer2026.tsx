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

export interface CloneConquerCaptionWord {
  word: string;
  start_sec: number;
  end_sec: number;
  highlight?: boolean;
}

export interface CloneConquerCaption {
  index: number;
  speaker: string;
  start_sec: number;
  end_sec: number;
  text: string;
  words: CloneConquerCaptionWord[];
}

export interface CloneConquerToolPill {
  label: string;
  category: string;
  start_sec: number;
  end_sec: number;
}

export interface CloneConquerSegment {
  id: string;
  speaker: string;
  role: string;
  clip_start_in_final: number;
  clip_end_in_final: number;
  actual_dur_sec: number;
  badge?: string | null;
}

export interface CloneConquer2026Props {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  intro_dur_sec: number;
  interviews_dur_sec: number;
  outro_dur_sec: number;
  duration_sec: number;
  interviews_video_path: string;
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
  segments: CloneConquerSegment[];
  captions: CloneConquerCaption[];
  tool_pills: CloneConquerToolPill[];
  assetBaseUrl?: string;
}

const THEME = {
  greenDeep: "#1B2804",
  greenMid: "#2E4209",
  greenRich: "#364D0B",
  cream: "#F8F6EB",
  sageAccent: "#A3E635",
  mintHighlight: "#BEF264",
};

const FONT_HEAD = "'Space Grotesk', 'Inter', system-ui, sans-serif";
const FONT_BODY = "'Inter', system-ui, sans-serif";

const SubtleMotes: React.FC<{ count?: number; frame: number }> = ({ count = 18, frame }) => {
  const dots = Array.from({ length: count }, (_, i) => {
    const seedX = ((i * 197 + 43) % 100) / 100;
    const baseY = ((i * 313 + 71) % 100) / 100;
    const speed = 0.0005 + (i % 5) * 0.00025;
    const yPct = ((baseY - frame * speed) % 1 + 1) % 1;
    const xPct = seedX + Math.sin(frame * 0.02 + i) * 0.012;
    const size = 3 + (i % 4) * 1.4;
    const opacity = 0.14 + 0.18 * (0.5 + 0.5 * Math.sin(frame * 0.04 + i * 1.7));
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
            boxShadow: `0 0 ${d.size * 2.5}px ${THEME.sageAccent}66`,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

const PosterBgCanvas: React.FC<{ frame: number }> = ({ frame }) => {
  const glowShift = interpolate(Math.sin(frame * 0.025), [-1, 1], [38, 52]);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% ${glowShift}%, ${THEME.greenRich} 0%, ${THEME.greenMid} 48%, ${THEME.greenDeep} 100%)`,
      }}
    >
      {/* Subtle heritage radial sheen */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 35%, rgba(248, 246, 235, 0.065) 0%, transparent 56%)`,
          pointerEvents: "none",
        }}
      />
      <SubtleMotes count={20} frame={frame} />
    </AbsoluteFill>
  );
};

const PosterIntroCard: React.FC<{
  layers: CloneConquer2026Props["poster_layers"];
  assetBaseUrl?: string;
  introFrames: number;
}> = ({ layers, assetBaseUrl, introFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const frameSrc = resolveMediaSrc(layers.frame, assetBaseUrl);
  const osenSrc = resolveMediaSrc(layers.osen_craftora, assetBaseUrl);
  const damruSrc = resolveMediaSrc(layers.damru_presents, assetBaseUrl);
  const titleSrc = resolveMediaSrc(layers.title, assetBaseUrl);
  const dateVenueSrc = resolveMediaSrc(layers.date_venue, assetBaseUrl);

  // Ornamental border reveal (clip + subtle zoom settle)
  const borderProg = spring({ frame, fps, config: { damping: 20, stiffness: 95, mass: 1.0 } });
  const containerScale = interpolate(frame, [0, introFrames], [1.025, 1.0], {
    easing: Easing.out(Easing.cubic),
    extrapolateRight: "clamp",
  });

  const reveal = (delaySec: number) => {
    const f = Math.max(0, frame - Math.round(delaySec * fps));
    const s = spring({ frame: f, fps, config: { damping: 18, stiffness: 135, mass: 0.85 } });
    return {
      opacity: interpolate(s, [0, 1], [0, 1]),
      transform: `translateY(${interpolate(s, [0, 1], [22, 0])}px) scale(${interpolate(s, [0, 1], [0.96, 1])})`,
    };
  };

  // Smooth transition out in final 0.35s into venue interview
  const fadeOut = interpolate(frame, [Math.max(10, introFrames - 20), introFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitScale = interpolate(frame, [Math.max(10, introFrames - 20), introFrames], [1.0, 1.04], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, transform: `scale(${exitScale})` }}>
      <PosterBgCanvas frame={frame} />

      <AbsoluteFill style={{ transform: `scale(${containerScale})` }}>
        {frameSrc && (
          <Img
            src={frameSrc}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "fill",
              opacity: interpolate(borderProg, [0, 1], [0, 0.96]),
              transform: `scale(${interpolate(borderProg, [0, 1], [1.04, 1])})`,
            }}
          />
        )}

        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: "270px 84px 190px",
            gap: 22,
          }}
        >
          {osenSrc && (
            <Img
              src={osenSrc}
              style={{ width: "58%", objectFit: "contain", ...reveal(0.10) }}
            />
          )}
          {titleSrc && (
            <Img
              src={titleSrc}
              style={{ width: "86%", objectFit: "contain", filter: "drop-shadow(0 8px 24px rgba(0,0,0,0.35))", ...reveal(0.26) }}
            />
          )}

          {/* Editorial Video Intro Card (introduces the media byte rather than showing only poster) */}
          <div
            style={{
              width: "92%",
              marginTop: 14,
              padding: "34px 36px",
              borderRadius: 24,
              backgroundColor: "rgba(21, 32, 5, 0.78)",
              border: "1.5px solid rgba(248, 246, 235, 0.28)",
              boxShadow: "0 20px 48px rgba(0, 0, 0, 0.40)",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              textAlign: "center",
              gap: 16,
              ...reveal(0.48),
            }}
          >
            <div
              style={{
                padding: "7px 18px",
                borderRadius: 999,
                backgroundColor: "rgba(163, 230, 53, 0.16)",
                border: "1px solid rgba(190, 242, 100, 0.45)",
                fontFamily: FONT_HEAD,
                fontSize: 20,
                fontWeight: 700,
                letterSpacing: "0.10em",
                color: THEME.mintHighlight,
              }}
            >
              MEDIA BYTE · BUILDER INTERVIEWS
            </div>

            <div
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 52,
                fontWeight: 800,
                lineHeight: 1.12,
                letterSpacing: "-0.02em",
                color: THEME.cream,
              }}
            >
              Inside the Hackathon
            </div>

            <div
              style={{
                fontFamily: FONT_BODY,
                fontSize: 29,
                fontWeight: 500,
                lineHeight: 1.38,
                color: "rgba(248, 246, 235, 0.90)",
              }}
            >
              First-hand experiences, what{" "}
              <span style={{ color: THEME.mintHighlight, fontWeight: 700 }}>participants</span>{" "}
              are building &amp; the{" "}
              <span style={{ color: THEME.mintHighlight, fontWeight: 700 }}>AI tools</span>{" "}
              behind their projects.
            </div>

            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                justifyContent: "center",
                gap: 10,
                marginTop: 6,
              }}
            >
              {["Participant Stories", "Live Builds", "Tech Stack"].map((tag) => (
                <span
                  key={tag}
                  style={{
                    fontFamily: FONT_BODY,
                    fontSize: 19,
                    fontWeight: 600,
                    color: THEME.cream,
                    padding: "6px 14px",
                    borderRadius: 999,
                    backgroundColor: "rgba(248, 246, 235, 0.08)",
                    border: "1px solid rgba(248, 246, 235, 0.18)",
                  }}
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const PosterOutroCard: React.FC<{
  layers: CloneConquer2026Props["poster_layers"];
  assetBaseUrl?: string;
  outroFrames: number;
}> = ({ layers, assetBaseUrl, outroFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const frameSrc = resolveMediaSrc(layers.frame, assetBaseUrl);
  const osenSrc = resolveMediaSrc(layers.osen_craftora, assetBaseUrl);
  const damruSrc = resolveMediaSrc(layers.damru_presents, assetBaseUrl);
  const titleSrc = resolveMediaSrc(layers.title, assetBaseUrl);
  const prizeSrc = resolveMediaSrc(layers.prize, assetBaseUrl);
  const dateVenueSrc = resolveMediaSrc(layers.date_venue, assetBaseUrl);
  const sponsorsSrc = resolveMediaSrc(layers.sponsors, assetBaseUrl);

  const fadeIn = interpolate(frame, [0, 22], [0, 1], { extrapolateRight: "clamp" });
  const pushIn = interpolate(frame, [0, outroFrames], [1.03, 1.0], {
    easing: Easing.out(Easing.cubic),
    extrapolateRight: "clamp",
  });

  const reveal = (delaySec: number) => {
    const f = Math.max(0, frame - Math.round(delaySec * fps));
    const s = spring({ frame: f, fps, config: { damping: 19, stiffness: 130, mass: 0.9 } });
    return {
      opacity: interpolate(s, [0, 1], [0, 1]),
      transform: `translateY(${interpolate(s, [0, 1], [18, 0])}px)`,
    };
  };

  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <PosterBgCanvas frame={frame + 400} />

      <AbsoluteFill style={{ transform: `scale(${pushIn})` }}>
        {frameSrc && (
          <Img
            src={frameSrc}
            style={{ width: "100%", height: "100%", objectFit: "fill", opacity: 0.98 }}
          />
        )}

        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "flex-start",
            paddingTop: "285px",
            paddingLeft: "82px",
            paddingRight: "82px",
            gap: 11,
          }}
        >
          {osenSrc && <Img src={osenSrc} style={{ width: "58%", objectFit: "contain", ...reveal(0.12) }} />}
          {damruSrc && <Img src={damruSrc} style={{ width: "68%", objectFit: "contain", ...reveal(0.28) }} />}
          {titleSrc && (
            <Img
              src={titleSrc}
              style={{ width: "84%", objectFit: "contain", filter: "drop-shadow(0 8px 24px rgba(0,0,0,0.35))", ...reveal(0.44) }}
            />
          )}
          {prizeSrc && <Img src={prizeSrc} style={{ width: "74%", objectFit: "contain", ...reveal(0.60) }} />}
          {dateVenueSrc && <Img src={dateVenueSrc} style={{ width: "76%", objectFit: "contain", ...reveal(0.76) }} />}
          {sponsorsSrc && <Img src={sponsorsSrc} style={{ width: "78%", objectFit: "contain", marginTop: 2, ...reveal(0.92) }} />}

          {/* Warm Closing Thank-You Message from Team OSEN */}
          <div
            style={{
              marginTop: 14,
              padding: "20px 30px",
              borderRadius: 18,
              backgroundColor: "rgba(21, 32, 5, 0.80)",
              border: "1.5px solid rgba(190, 242, 100, 0.36)",
              boxShadow: "0 14px 36px rgba(0, 0, 0, 0.36)",
              textAlign: "center",
              width: "90%",
              ...reveal(1.12),
            }}
          >
            <div
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 33,
                fontWeight: 700,
                lineHeight: 1.25,
                letterSpacing: "-0.01em",
                color: THEME.cream,
              }}
            >
              Thanks from{" "}
              <span style={{ color: THEME.mintHighlight, fontWeight: 800 }}>Team OSEN</span>
              <br />
              for joining this hackathon!
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CloneConquer2026: React.FC<CloneConquer2026Props> = ({
  intro_dur_sec,
  interviews_dur_sec,
  outro_dur_sec,
  interviews_video_path,
  audio_mix_path,
  poster_layers,
  segments,
  captions,
  tool_pills,
  assetBaseUrl,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;

  const introFrames = Math.round(intro_dur_sec * fps);
  const interviewsStartFrame = Math.max(0, introFrames - 18); // smooth 0.30s overlap dissolve from poster into video
  const interviewsFrames = Math.round(interviews_dur_sec * fps);
  const outroStartFrame = introFrames + interviewsFrames - 22;
  const outroFrames = Math.round(outro_dur_sec * fps) + 22;

  const videoSrc = resolveMediaSrc(interviews_video_path, assetBaseUrl);
  const audioSrc = resolveMediaSrc(audio_mix_path, assetBaseUrl);

  const inInterviewWindow = nowSec >= intro_dur_sec - 0.15 && nowSec <= intro_dur_sec + interviews_dur_sec + 0.1;

  // Active caption phrase
  const activeCap = captions.find((c) => nowSec >= c.start_sec && nowSec <= c.end_sec);
  const capAgeFrames = activeCap ? Math.max(0, Math.round((nowSec - activeCap.start_sec) * fps)) : 0;
  const capEnter = activeCap
    ? interpolate(capAgeFrames, [0, 8], [0, 1], { extrapolateRight: "clamp" })
    : 0;
  const capY = activeCap
    ? interpolate(capAgeFrames, [0, 10], [6, 0], { easing: Easing.out(Easing.cubic), extrapolateRight: "clamp" })
    : 0;

  // Active segment metadata for subtle topic badge (stays clean inside top safe margin)
  const activeSeg = segments.find((s) => nowSec >= s.clip_start_in_final && nowSec <= s.clip_end_in_final);
  const activeTool = tool_pills.find((t) => nowSec >= t.start_sec && nowSec <= t.end_sec);
  const pillAge = activeTool ? Math.max(0, Math.round((nowSec - activeTool.start_sec) * fps)) : 0;
  const pillSpring = activeTool
    ? spring({ frame: pillAge, fps, config: { damping: 17, stiffness: 200, mass: 0.7 } })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: THEME.greenDeep, overflow: "hidden" }}>
      {/* Unified Restored Dialogue + Ducked Instrumental Mix (-14 LUFS) */}
      {audioSrc && <Audio src={audioSrc} />}

      {/* Layer 1: Stabilized, Emerald-Neutral Graded 1080x1920@60fps Interview Sequence */}
      <Sequence from={introFrames} durationInFrames={interviewsFrames + 6}>
        <AbsoluteFill>
          {videoSrc && (
            <OffthreadVideo
              src={videoSrc}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          )}

          {/* Subtle green-tinted vignette & typography scrims preserving natural skin tones */}
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(180deg, rgba(22,33,5,0.48) 0%, rgba(22,33,5,0.0) 18%, rgba(22,33,5,0.0) 68%, rgba(15,23,4,0.68) 100%)",
              pointerEvents: "none",
            }}
          />
          <AbsoluteFill
            style={{
              background:
                "radial-gradient(ellipse at 50% 45%, transparent 56%, rgba(16, 26, 4, 0.34) 100%)",
              pointerEvents: "none",
            }}
          />
        </AbsoluteFill>
      </Sequence>

      {/* Layer 2: Editorial Context Header & Restrained Tech Callout Pills (strictly spoken tools) */}
      {inInterviewWindow && (
        <div
          style={{
            position: "absolute",
            top: "5.2%",
            left: "7.5%",
            right: "7.5%",
            display: "flex",
            flexDirection: "column",
            alignItems: "flex-start",
            gap: 12,
            pointerEvents: "none",
          }}
        >
          {/* Consistent Top-Left Brand + Context Pill */}
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "9px 18px",
              borderRadius: 999,
              backgroundColor: "rgba(25, 38, 6, 0.72)",
              border: "1px solid rgba(248, 246, 235, 0.20)",
              backdropFilter: "blur(8px)",
            }}
          >
            <span
              style={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                backgroundColor: THEME.sageAccent,
              }}
            />
            <span
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 21,
                fontWeight: 700,
                letterSpacing: "0.06em",
                color: THEME.cream,
              }}
            >
              CLONE &amp; CONQUER 2026
            </span>
            <span style={{ color: "rgba(248,246,235,0.45)", fontSize: 18 }}>|</span>
            <span
              style={{
                fontFamily: FONT_BODY,
                fontSize: 19,
                fontWeight: 600,
                color: THEME.sageAccent,
              }}
            >
              OSEN × Craftora
            </span>
          </div>

          {/* Speaker Context Subtitle / Topic Pill when not obstructed */}
          {activeSeg?.badge && !activeTool && (
            <div
              style={{
                padding: "7px 15px",
                borderRadius: 10,
                backgroundColor: "rgba(20, 30, 5, 0.64)",
                border: "1px solid rgba(163, 230, 53, 0.25)",
                fontFamily: FONT_BODY,
                fontSize: 20,
                fontWeight: 600,
                color: THEME.cream,
                letterSpacing: "0.01em",
              }}
            >
              {activeSeg.badge}
            </div>
          )}

          {/* Synced Spoken Technology Pill (strictly grounded in spoken words) */}
          {activeTool && (
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 10,
                padding: "9px 16px",
                borderRadius: 12,
                backgroundColor: "rgba(27, 42, 7, 0.84)",
                border: `1px solid ${THEME.sageAccent}77`,
                boxShadow: "0 8px 24px rgba(0,0,0,0.35)",
                opacity: pillSpring,
                transform: `translateY(${interpolate(pillSpring, [0, 1], [10, 0])}px)`,
              }}
            >
              <span
                style={{
                  fontFamily: FONT_BODY,
                  fontSize: 17,
                  fontWeight: 700,
                  textTransform: "uppercase",
                  letterSpacing: "0.07em",
                  color: THEME.sageAccent,
                }}
              >
                {activeTool.category}
              </span>
              <span style={{ color: "rgba(248,246,235,0.35)" }}>•</span>
              <span
                style={{
                  fontFamily: FONT_HEAD,
                  fontSize: 23,
                  fontWeight: 800,
                  color: THEME.cream,
                }}
              >
                {activeTool.label}
              </span>
            </div>
          )}
        </div>
      )}

      {/* Layer 3: Clean Modern Synchronized Subtitles inside Safe Zone (below face, above mobile bottom bar) */}
      {inInterviewWindow && activeCap && (
        <div
          style={{
            position: "absolute",
            left: "7.5%",
            right: "7.5%",
            bottom: "16.5%",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            opacity: capEnter,
            transform: `translateY(${capY}px)`,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              backgroundColor: "rgba(19, 29, 5, 0.78)",
              border: "1px solid rgba(248, 246, 235, 0.16)",
              borderRadius: 16,
              padding: "13px 24px",
              boxShadow: "0 12px 32px rgba(0, 0, 0, 0.45)",
              textAlign: "center",
              maxWidth: "94%",
            }}
          >
            <div
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 41,
                fontWeight: 700,
                lineHeight: 1.24,
                letterSpacing: "-0.01em",
                textShadow: "0 2px 8px rgba(0,0,0,0.65)",
              }}
            >
              {activeCap.words.map((w, idx) => {
                const isHighlight = Boolean(w.highlight);
                const isSpokenOrCurrent = nowSec >= w.start_sec - 0.04;
                const color = isHighlight
                  ? THEME.mintHighlight
                  : isSpokenOrCurrent
                    ? "#FFFFFF"
                    : "rgba(248, 246, 235, 0.80)";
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

      {/* Layer 4: Opening Animated Poster Intro (3.5s) */}
      <Sequence from={0} durationInFrames={interviewsStartFrame + 18}>
        <PosterIntroCard
          layers={poster_layers}
          assetBaseUrl={assetBaseUrl}
          introFrames={introFrames}
        />
      </Sequence>

      {/* Layer 5: Closing Animated Poster Outro (4.6s) */}
      <Sequence from={Math.max(0, outroStartFrame)} durationInFrames={outroFrames}>
        <PosterOutroCard
          layers={poster_layers}
          assetBaseUrl={assetBaseUrl}
          outroFrames={outroFrames}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
