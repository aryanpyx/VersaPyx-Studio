import React from "react";
import { Composition } from "remotion";
import { CraftoraExplainer, CraftoraExplainerProps } from "./CraftoraExplainer";
import { CraftoraHindiFilm, CraftoraHindiFilmProps } from "./CraftoraHindiFilm";
import { CloneConquer2026, CloneConquer2026Props } from "./CloneConquer2026";
import { CloneConquerReel2, CloneConquerReel2Props } from "./CloneConquerReel2";
import { CloneConquerVideo3, CloneConquerVideo3Props } from "./CloneConquerVideo3";
import { FilmCraftMaster } from "./FilmCraftMaster";
import { GamingShortVertical, GamingShortVerticalProps } from "./GamingShortVertical";
import { VersaPyxShowcase } from "./VersaPyxShowcase";
import { TimelineProps } from "./types";

const DEFAULT_PROPS: TimelineProps = {
  project_id: "demo",
  width: 1920,
  height: 1080,
  fps: 30,
  duration_sec: 15,
  aspect_ratio: "16:9",
  preset_id: "hackathon-aftermovie",
  color_preset: "high-contrast-event-recap",
  palette: {
    primary: "#FF5E1A",
    secondary: "#00E5FF",
    accent: "#FFD60A",
    background: "#0A0C12",
    surface: "#141824",
    textPrimary: "#F8FAFC",
    textMuted: "#94A3B8",
  },
  typography: {
    headingFont: "Inter, system-ui, sans-serif",
    bodyFont: "Inter, system-ui, sans-serif",
    headingWeight: 800,
    trackingEm: -0.04,
    captionStyle: "bold-keyword-pop",
    safeMarginPct: 6,
  },
  brand_name: "FilmCraft",
  clips: [
    {
      clip_id: "clip_01",
      scene_id: "scene_01",
      track: "V1",
      asset_kind: "synthetic",
      start_sec: 0,
      duration_sec: 15,
      source_in_sec: 0,
      source_out_sec: 15,
      speed: 1,
      camera_motion: "ken-burns-in",
      transition_in: "fade-in",
      transition_frames: 10,
      color_grade: {},
      motion_overlay: {
        role: "hook",
        title: "FILMCRAFT STUDIO",
        subtitle: "Autonomous Motion Engine",
      },
      vfx: {
        profile: "subtle-embers-bloom",
        particles: { enabled: true, style: "embers", density: 0.6 },
      },
      sfx_cue: "none",
    },
  ],
  captions: [],
  vfx_global: { particles: "embers", grain: 0.05, vignette: 0.2, bloom: 0.28 },
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="FilmCraftMaster"
        component={FilmCraftMaster}
        durationInFrames={450}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={DEFAULT_PROPS}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 30);
          const dur = Number(props.duration_sec || 15);
          return {
            durationInFrames: Math.max(30, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1920),
            height: Number(props.height || 1080),
          };
        }}
      />
      <Composition
        id="CraftoraExplainer"
        component={CraftoraExplainer}
        durationInFrames={1518}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          project_id: "craftora_marketing",
          width: 1920,
          height: 1080,
          fps: 30,
          duration_sec: 50.6,
          total_frames: 1518,
          beats: [
            { id: "beat_01_hook", start_sec: 0, duration_sec: 4.9, start_frame: 0, duration_frames: 147, vo_start_sec: 0.45, vo_end_sec: 4.24, display_text: "" },
            { id: "beat_02_scale", start_sec: 4.9, duration_sec: 8.7, start_frame: 147, duration_frames: 261, vo_start_sec: 5.25, vo_end_sec: 12.96, display_text: "" },
            { id: "beat_03_squads_projects", start_sec: 13.6, duration_sec: 7.567, start_frame: 408, duration_frames: 227, vo_start_sec: 13.95, vo_end_sec: 20.52, display_text: "" },
            { id: "beat_04_rail", start_sec: 21.167, duration_sec: 7.733, start_frame: 635, duration_frames: 232, vo_start_sec: 21.517, vo_end_sec: 28.19, display_text: "" },
            { id: "beat_05_payouts_verify", start_sec: 28.9, duration_sec: 7.833, start_frame: 867, duration_frames: 235, vo_start_sec: 29.25, vo_end_sec: 36.03, display_text: "" },
            { id: "beat_06_formats_community", start_sec: 36.733, duration_sec: 7.467, start_frame: 1102, duration_frames: 224, vo_start_sec: 37.083, vo_end_sec: 43.55, display_text: "" },
            { id: "beat_07_cta", start_sec: 44.2, duration_sec: 6.4, start_frame: 1326, duration_frames: 192, vo_start_sec: 44.55, vo_end_sec: 49.14, display_text: "" },
          ],
          captions: [],
          assets: {},
        } as CraftoraExplainerProps}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 30);
          const dur = Number(props.duration_sec || 50.6);
          return {
            durationInFrames: Math.max(30, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1920),
            height: Number(props.height || 1080),
          };
        }}
      />
      <Composition
        id="CraftoraHindiFilm"
        component={CraftoraHindiFilm}
        durationInFrames={3393}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          project_id: "craftora_hindi_marketing",
          width: 1920,
          height: 1080,
          fps: 30,
          duration_sec: 113.1,
          total_frames: 3393,
          beats: [],
          captions: [],
          assets: {},
        } as CraftoraHindiFilmProps}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 30);
          const dur = Number(props.duration_sec || 113.1);
          return {
            durationInFrames: Math.max(30, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1920),
            height: Number(props.height || 1080),
          };
        }}
      />
      <Composition
        id="GamingShortVertical"
        component={GamingShortVertical}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          clip_id: "clip_01",
          clip_index: 1,
          total_clips: 5,
          width: 1080,
          height: 1920,
          fps: 30,
          duration_sec: 30.0,
          layout: "split_facecam",
          hook_title: "GTA 6 Viral Highlight",
          hook_tag: "VICE CITY • STREAM CLIP",
          facecamPath: "",
          gameplayPath: "",
          audioPath: "",
          captions: [],
        } as GamingShortVerticalProps}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 30);
          const dur = Number(props.duration_sec || 30.0);
          return {
            durationInFrames: Math.max(30, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1080),
            height: Number(props.height || 1920),
          };
        }}
      />
      <Composition
        id="VersaPyxShowcase"
        component={VersaPyxShowcase}
        durationInFrames={135}
        fps={30}
        width={960}
        height={540}
        defaultProps={{ width: 960, height: 540 }}
      />
      <Composition
        id="CloneConquer2026"
        component={CloneConquer2026}
        durationInFrames={3540}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          project_id: "clone_conquer_2026",
          width: 1080,
          height: 1920,
          fps: 60,
          intro_dur_sec: 3.5,
          interviews_dur_sec: 51.0,
          outro_dur_sec: 4.6,
          duration_sec: 59.1,
          interviews_video_path: "",
          audio_mix_path: "",
          poster_original_path: "",
          poster_layers: {
            frame: "",
            osen_craftora: "",
            damru_presents: "",
            title: "",
            prize: "",
            date_venue: "",
            sponsors: "",
          },
          segments: [],
          captions: [],
          tool_pills: [],
        } as CloneConquer2026Props}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 60);
          const dur = Number(props.duration_sec || 59.1);
          return {
            durationInFrames: Math.max(60, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1080),
            height: Number(props.height || 1920),
          };
        }}
      />
      <Composition
        id="CloneConquerReel2"
        component={CloneConquerReel2}
        durationInFrames={Math.round(72.13 * 60)}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          project_id: "clone_conquer_reel2",
          width: 1080,
          height: 1920,
          fps: 60,
          content_dur_sec: 67.53,
          outro_dur_sec: 4.6,
          duration_sec: 72.13,
          video_path: "",
          audio_mix_path: "",
          poster_original_path: "",
          poster_layers: {
            frame: "",
            osen_craftora: "",
            damru_presents: "",
            title: "",
            prize: "",
            date_venue: "",
            sponsors: "",
          },
          segments: [],
          captions: [],
          triggers: {},
        } as CloneConquerReel2Props}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 60);
          const dur = Number(props.duration_sec || 72.13);
          return {
            durationInFrames: Math.max(60, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1080),
            height: Number(props.height || 1920),
          };
        }}
      />
      <Composition
        id="CloneConquerVideo3"
        component={CloneConquerVideo3}
        durationInFrames={Math.round(55.5 * 60)}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          project_id: "clone_conquer_video3",
          width: 1080,
          height: 1920,
          fps: 60,
          intro_dur_sec: 3.3,
          interviews_dur_sec: 47.6,
          outro_dur_sec: 4.6,
          duration_sec: 55.5,
          video_path: "",
          audio_mix_path: "",
          poster_original_path: "",
          poster_layers: {
            frame: "",
            osen_craftora: "",
            damru_presents: "",
            title: "",
            prize: "",
            date_venue: "",
            sponsors: "",
          },
          segments: [],
          captions: [],
          triggers: {},
        } as CloneConquerVideo3Props}
        calculateMetadata={({ props }) => {
          const fps = Number(props.fps || 60);
          const dur = Number(props.duration_sec || 55.5);
          return {
            durationInFrames: Math.max(60, Math.round(dur * fps)),
            fps,
            width: Number(props.width || 1080),
            height: Number(props.height || 1920),
          };
        }}
      />
    </>
  );
};
