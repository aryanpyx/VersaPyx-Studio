import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionSegmentSpec, resolveMediaSrc } from "./types";

export interface GamingShortVerticalProps {
  [key: string]: unknown;
  clip_id: string;
  clip_index: number;
  total_clips: number;
  width: number;
  height: number;
  fps: number;
  duration_sec: number;
  layout: "split_facecam" | "fullscreen_reframe" | string;
  hook_title: string;
  hook_tag: string;
  facecamPath?: string | null;
  gameplayPath: string;
  audioPath: string;
  assetBaseUrl?: string;
  captions: CaptionSegmentSpec[];
}

const FONT_HEAD = "'Space Grotesk', 'Nirmala UI', Inter, system-ui, sans-serif";
const FONT_BODY = "'Inter', 'Nirmala UI', system-ui, sans-serif";

export const GamingShortVertical: React.FC<GamingShortVerticalProps> = ({
  clip_index,
  total_clips,
  layout,
  hook_title,
  hook_tag,
  facecamPath,
  gameplayPath,
  audioPath,
  assetBaseUrl,
  captions,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const nowSec = frame / fps;

  const facecamSrc = resolveMediaSrc(facecamPath || undefined, assetBaseUrl);
  const gameplaySrc = resolveMediaSrc(gameplayPath, assetBaseUrl);
  const audioSrc = resolveMediaSrc(audioPath, assetBaseUrl);

  const isSplit = layout === "split_facecam" && Boolean(facecamSrc);

  // Subtle continuous kinetic push-in so static HUD feels alive without dizzying zoom
  const camZoom = interpolate(frame, [0, durationInFrames], [1.0, 1.035], {
    extrapolateRight: "clamp",
  });
  const gameZoom = interpolate(frame, [0, durationInFrames], [1.0, 1.04], {
    extrapolateRight: "clamp",
  });

  // Opening 3.1s Viral Hook Badge animation (snaps in, holds crisply, exits smoothly)
  const hookSpring = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 220, mass: 0.75 },
  });
  const hookFadeOut = interpolate(nowSec, [2.75, 3.25], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const hookOpacity = Math.min(hookSpring, hookFadeOut);
  const hookScale = interpolate(hookSpring, [0, 1], [0.88, 1.0]);

  const activeCap = captions.find((c) => nowSec >= c.start_sec && nowSec <= c.end_sec);
  const capSpring = activeCap
    ? spring({
        frame: Math.max(0, Math.round((nowSec - activeCap.start_sec) * fps)),
        fps,
        config: { damping: 16, stiffness: 280, mass: 0.7 },
      })
    : 0;
  const capY = interpolate(capSpring, [0, 1], [10, 0]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#070910", overflow: "hidden" }}>
      {audioSrc && <Audio src={audioSrc} />}

      {isSplit ? (
        <>
          {/* TOP PANEL: Techno Gamerz Facecam Inset (1080 x 620) */}
          <div
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              width: 1080,
              height: 620,
              overflow: "hidden",
            }}
          >
            {facecamSrc && (
              <OffthreadVideo
                src={facecamSrc}
                muted
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${camZoom})`,
                }}
              />
            )}
            {/* Subtle top/bottom vignette for clean neon seam contrast */}
            <div
              style={{
                position: "absolute",
                inset: 0,
                background:
                  "linear-gradient(180deg, rgba(6,8,14,0.18) 0%, rgba(0,0,0,0) 24%, rgba(6,8,14,0.32) 100%)",
              }}
            />
          </div>

          {/* BOTTOM PANEL: GTA 6 Gameplay Vertical Action Crop (1080 x 1296) */}
          <div
            style={{
              position: "absolute",
              top: 624,
              left: 0,
              width: 1080,
              height: 1296,
              overflow: "hidden",
            }}
          >
            {gameplaySrc && (
              <OffthreadVideo
                src={gameplaySrc}
                muted
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${gameZoom})`,
                }}
              />
            )}
            {/* Subtle lower scrim to help Reels/Shorts bottom UI & keep contrast rich */}
            <div
              style={{
                position: "absolute",
                inset: 0,
                background:
                  "linear-gradient(180deg, rgba(6,8,14,0.22) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 76%, rgba(6,8,14,0.45) 100%)",
              }}
            />
          </div>

          {/* VICE CITY NEON DIVIDER SEAM */}
          <div
            style={{
              position: "absolute",
              top: 618,
              left: 0,
              width: 1080,
              height: 6,
              background: "linear-gradient(90deg, #FF2E93 0%, #FFD60A 52%, #00E5FF 100%)",
              boxShadow: "0 0 22px rgba(255, 46, 147, 0.72)",
              zIndex: 15,
            }}
          />
        </>
      ) : (
        <AbsoluteFill>
          {gameplaySrc && (
            <OffthreadVideo
              src={gameplaySrc}
              muted
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                transform: `scale(${gameZoom})`,
              }}
            />
          )}
        </AbsoluteFill>
      )}

      {/* SERIES TAG PILL — left side right above seam, safely away from face */}
      <div
        style={{
          position: "absolute",
          top: isSplit ? 566 : 112,
          left: 28,
          display: "inline-flex",
          alignItems: "center",
          gap: 10,
          background: "rgba(9, 12, 20, 0.82)",
          border: "1.5px solid rgba(255, 255, 255, 0.22)",
          padding: "7px 16px",
          borderRadius: 999,
          zIndex: 25,
        }}
      >
        <span
          style={{
            width: 10,
            height: 10,
            borderRadius: 999,
            backgroundColor: "#FF2E93",
            boxShadow: "0 0 10px #FF2E93",
          }}
        />
        <span
          style={{
            fontFamily: FONT_HEAD,
            fontSize: 21,
            fontWeight: 800,
            color: "#F8FAFC",
            letterSpacing: "0.06em",
          }}
        >
          GTA 6 • CLIP {clip_index}/{total_clips}
        </span>
      </div>

      {/* OPENING VIRAL HOOK BADGE (0.0s -> 3.2s) — right below neon seam */}
      {hookOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            top: isSplit ? 652 : 210,
            left: 56,
            right: 56,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            opacity: hookOpacity,
            transform: `scale(${hookScale})`,
            zIndex: 35,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              background: "#FF2E93",
              color: "#FFFFFF",
              fontFamily: FONT_HEAD,
              fontSize: 20,
              fontWeight: 800,
              letterSpacing: "0.1em",
              padding: "5px 16px",
              borderRadius: 999,
              marginBottom: -12,
              zIndex: 2,
              boxShadow: "0 6px 18px rgba(255,46,147,0.45)",
            }}
          >
            {hook_tag}
          </div>
          <div
            style={{
              background: "rgba(8, 10, 18, 0.90)",
              border: "2.5px solid #FFD60A",
              borderRadius: 20,
              padding: "18px 28px 14px",
              boxShadow: "0 18px 40px rgba(0, 0, 0, 0.65)",
              maxWidth: 920,
              textAlign: "center",
            }}
          >
            <span
              style={{
                fontFamily: FONT_HEAD,
                fontSize: 38,
                fontWeight: 900,
                color: "#FFD60A",
                lineHeight: 1.2,
              }}
            >
              {hook_title}
            </span>
          </div>
        </div>
      )}

      {/* VIRAL KARAOKE CAPTIONS — positioned in Reels/Shorts safe lower-mid zone
          (y ~ 1340..1460, well above bottom UI >=1540 and clear of right-side icons) */}
      {activeCap && (
        <div
          style={{
            position: "absolute",
            left: "7%",
            right: "13%",
            bottom: "24%",
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
            transform: `translateY(${capY}px)`,
            opacity: capSpring,
            zIndex: 40,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              flexWrap: "wrap",
              justifyContent: "center",
              gap: "8px 14px",
              background: "rgba(8, 10, 17, 0.84)",
              backdropFilter: "blur(8px)",
              border: "2px solid rgba(255, 255, 255, 0.16)",
              borderRadius: 18,
              padding: "14px 24px",
              boxShadow: "0 14px 36px rgba(0, 0, 0, 0.60)",
            }}
          >
            {(activeCap.words && activeCap.words.length > 0
              ? activeCap.words
              : activeCap.text.split(/\s+/).map((w, i) => ({
                  word: w,
                  start_sec: activeCap.start_sec,
                  end_sec: activeCap.end_sec,
                  highlight: i % 2 === 0,
                }))
            ).map((w, idx) => {
              const isSpoken = nowSec >= w.start_sec && nowSec <= w.end_sec + 0.12;
              const color = isSpoken ? "#FFD60A" : w.highlight ? "#00E5FF" : "#FFFFFF";
              const scale = isSpoken ? 1.11 : 1.0;
              return (
                <span
                  key={`${activeCap.index}-${idx}`}
                  style={{
                    fontFamily: FONT_BODY,
                    fontSize: 44,
                    fontWeight: 900,
                    lineHeight: 1.22,
                    color,
                    transform: `scale(${scale})`,
                    display: "inline-block",
                    textShadow: "0 3px 10px rgba(0,0,0,0.92)",
                  }}
                >
                  {w.word}
                </span>
              );
            })}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
