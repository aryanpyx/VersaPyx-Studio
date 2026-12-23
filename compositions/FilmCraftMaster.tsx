import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CaptionsOverlay } from "./CaptionsOverlay";
import { MotionOverlays } from "./MotionOverlays";
import { VfxParticles } from "./VfxParticles";
import { TimelineClipSpec, TimelineProps, resolveMediaSrc } from "./types";

const ClipVisual: React.FC<{
  clip: TimelineClipSpec;
  palette: Record<string, string>;
  assetBaseUrl?: string;
  durationFrames: number;
  transitionFrames: number;
  isFirst: boolean;
  exposureBoost?: number;
  muteVideoAudio?: boolean;
  voGain?: number;
}> = ({ clip, palette, assetBaseUrl, durationFrames, transitionFrames, isFirst, exposureBoost = 0, muteVideoAudio = true, voGain = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const src =
    resolveMediaSrc(clip.preparedSegmentPath, assetBaseUrl) ||
    resolveMediaSrc(clip.preview_url, assetBaseUrl) ||
    resolveMediaSrc(clip.asset_path, assetBaseUrl);

  // Smooth transition in/out without jarring black frame at t=0
  // Smooth transition opacity without black-screen dips on hard cuts / whips / zoom punches
  const transLower = (clip.transition_in || "").toLowerCase();
  const isDissolve = transLower.includes("dissolve") || transLower.includes("fade");
  const fadeIn = isFirst
    ? interpolate(frame, [0, 5], [0.85, 1], { extrapolateRight: "clamp" })
    : isDissolve
    ? interpolate(frame, [0, 6], [0.78, 1], { extrapolateRight: "clamp" })
    : 1;

  // Whip / zoom / slide transition flavor (overscaled slightly during translateX so zero dark edge shows)
  let transTransform = "";
  if (!isFirst && frame < transitionFrames) {
    const tNorm = interpolate(frame, [0, Math.max(4, transitionFrames)], [0, 1], { extrapolateRight: "clamp" });
    if (transLower.includes("zoom")) {
      transTransform = `scale(${interpolate(tNorm, [0, 1], [1.08, 1])})`;
    } else if (transLower.includes("whip") || transLower.includes("slide")) {
      transTransform = `scale(1.05) translateX(${interpolate(tNorm, [0, 1], [42, 0])}px)`;
    }
  }

  // Gentle deterministic camera motion on raw images when not pre-rendered
  let motionTransform = "";
  if (!clip.preparedSegmentPath && clip.asset_kind === "image") {
    const p = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], { extrapolateRight: "clamp" });
    if (clip.camera_motion === "ken-burns-out") {
      motionTransform = `scale(${interpolate(p, [0, 1], [1.12, 1.0])})`;
    } else if (clip.camera_motion === "pan-left") {
      motionTransform = `scale(1.1) translateX(${interpolate(p, [0, 1], [2, -2])}%)`;
    } else if (clip.camera_motion === "pan-right") {
      motionTransform = `scale(1.1) translateX(${interpolate(p, [0, 1], [-2, 2])}%)`;
    } else {
      motionTransform = `scale(${interpolate(p, [0, 1], [1.0, 1.12])})`;
    }
  }

  const combinedTransform = [
    transTransform,
    motionTransform,
    clip.motion_overlay?.scale && clip.motion_overlay.scale !== 1 ? `scale(${clip.motion_overlay.scale})` : "",
    clip.motion_overlay?.rotation ? `rotate(${clip.motion_overlay.rotation}deg)` : "",
    clip.motion_overlay?.positionX || clip.motion_overlay?.positionY
      ? `translate(${clip.motion_overlay?.positionX || 0}px, ${clip.motion_overlay?.positionY || 0}px)`
      : "",
  ]
    .filter(Boolean)
    .join(" ") || "none";

  // Live color preview approximation in Player so NLE color panel sliders respond immediately
  const cg = clip.color_grade || {};
  const exp = Number(cg.exposure ?? 0) + exposureBoost;
  const con = Number(cg.contrast ?? 1);
  const sat = Number(cg.saturation ?? 1);
  const temp = Number(cg.temperature ?? 0);
  const cssFilter = [
    `brightness(${Math.max(0.25, 1 + exp * 0.45).toFixed(2)})`,
    `contrast(${Math.max(0.4, con).toFixed(2)})`,
    `saturate(${Math.max(0, sat).toFixed(2)})`,
    temp > 0.02 ? `sepia(${Math.min(0.45, temp * 0.35).toFixed(2)})` : temp < -0.02 ? `hue-rotate(${Math.round(temp * 18)}deg)` : "",
  ]
    .filter(Boolean)
    .join(" ");
  const clipOpacity = Number(clip.motion_overlay?.opacity ?? 1);
  const bg = palette.background || "#090D16";
  const primary = palette.primary || "#FF5E1A";
  const secondary = palette.secondary || "#38BDF8";

  // Light-leak flash overlay on transition boundaries
  const showLeak = clip.vfx?.postprocessing?.lightLeak && frame < 14;
  const leakOpacity = showLeak ? interpolate(frame, [0, 5, 14], [0, 0.36, 0]) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, opacity: fadeIn * clipOpacity, overflow: "hidden", filter: cssFilter }}>
      {src && (clip.preparedSegmentPath || clip.asset_kind === "video") ? (
        <OffthreadVideo
          src={src}
          startFrom={clip.preparedSegmentPath ? 0 : Math.max(0, Math.round((clip.source_in_sec || 0) * fps))}
          playbackRate={clip.preparedSegmentPath ? 1 : Math.max(0.25, Math.min(4, Number(clip.speed || 1)))}
          muted={muteVideoAudio || Boolean((clip.vfx as Record<string, unknown> | undefined)?.muted)}
          volume={Math.max(0, Math.min(1, Number((clip.vfx as Record<string, unknown> | undefined)?.volume ?? 1) * voGain))}
          onError={() => {
            /* Graceful browser preview fallback when a raw non-H264 source awaits segment rendering */
          }}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: combinedTransform,
          }}
        />
      ) : src && clip.asset_kind === "image" ? (
        <Img
          src={src}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: combinedTransform,
          }}
        />
      ) : (
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 30% 25%, ${primary}33 0%, transparent 55%), radial-gradient(circle at 75% 75%, ${secondary}2a 0%, ${bg} 70%)`,
          }}
        />
      )}

      {/* Subtle cinematic gradient vignette for typography legibility */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(6,8,14,0.34) 0%, rgba(6,8,14,0.06) 45%, rgba(6,8,14,0.52) 100%)",
          pointerEvents: "none",
        }}
      />

      {leakOpacity > 0 && (
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 85% 15%, ${primary}cc 0%, ${secondary}55 35%, transparent 72%)`,
            mixBlendMode: "screen",
            opacity: leakOpacity,
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};

export const FilmCraftMaster: React.FC<TimelineProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const nowSec = frame / fps;

  const preparedAudioSrc = resolveMediaSrc(props.prepared_audio_url || props.preparedAudioPath, props.assetBaseUrl);
  const musicSrc = resolveMediaSrc(props.music_url || props.music_path, props.assetBaseUrl);
  const voiceoverSrc = resolveMediaSrc(props.voiceover_url || props.voiceover_path, props.assetBaseUrl);
  const exposureBoost = Number(props.vfx_global?.exposureBoost ?? 0);
  const captionScale = Number(props.vfx_global?.captionScale ?? 1);
  const voGain = Number(props.audio_mix?.voGain ?? 1);
  const musicGain = Number(props.audio_mix?.musicGain ?? 0.55);

  const activeClip = props.clips.find(
    (c) => nowSec >= c.start_sec && nowSec <= c.start_sec + c.duration_sec
  );
  const hasLowerThird = Boolean(activeClip?.motion_overlay?.lowerThirdTitle);
  const particleStyle = String(props.vfx_global?.particles || "embers");

  return (
    <AbsoluteFill style={{ backgroundColor: props.palette?.background || "#090D16" }}>
      {props.clips.map((clip, idx) => {
        const from = Math.max(0, Math.round(clip.start_sec * fps));
        const durFrames = Math.max(12, Math.round(clip.duration_sec * fps));
        return (
          <Sequence key={clip.clip_id} from={from} durationInFrames={durFrames}>
            <ClipVisual
              clip={clip}
              palette={props.palette || {}}
              assetBaseUrl={props.assetBaseUrl}
              durationFrames={durFrames}
              transitionFrames={clip.transition_frames || 10}
              isFirst={idx === 0}
              exposureBoost={exposureBoost}
              muteVideoAudio={Boolean(preparedAudioSrc || voiceoverSrc)}
              voGain={voGain}
            />
            <MotionOverlays
              overlay={clip.motion_overlay || {}}
              palette={props.palette || {}}
              typography={props.typography || {}}
              durationFrames={durFrames}
              brandName={props.brand_name || "FilmCraft"}
              logoPath={props.logo_url || props.logo_path}
              assetBaseUrl={props.assetBaseUrl}
              aspectRatio={props.aspect_ratio || "16:9"}
            />
          </Sequence>
        );
      })}

      {/* Three.js + Three.Quarks + React Postprocessing VFX layer */}
      {props.enable3DVfx !== false && (
        <VfxParticles
          width={width}
          height={height}
          accent={props.palette?.accent || "#FFD60A"}
          primary={props.palette?.primary || "#FF5E1A"}
          styleKind={particleStyle}
          bloomIntensity={Number(props.vfx_global?.bloom ?? 0.28)}
        />
      )}

      {/* Word-level synchronized captions */}
      <CaptionsOverlay
        captions={props.captions || []}
        palette={props.palette || {}}
        typography={props.typography || {}}
        aspectRatio={props.aspect_ratio || "16:9"}
        hasLowerThird={hasLowerThird}
        captionScale={captionScale}
      />

      {preparedAudioSrc ? (
        <Audio src={preparedAudioSrc} />
      ) : (
        <>
          {musicSrc && <Audio src={musicSrc} volume={Math.max(0, Math.min(1, musicGain))} />}
          {voiceoverSrc && <Audio src={voiceoverSrc} volume={Math.max(0, Math.min(1, voGain))} />}
        </>
      )}
    </AbsoluteFill>
  );
};
