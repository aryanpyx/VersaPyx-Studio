export interface EasingCurve {
  bezier: [number, number, number, number];
  spring: {
    damping: number;
    stiffness: number;
    mass: number;
  };
  anticipationFrames: number;
}

export interface MotionOverlaySpec {
  title?: string;
  subtitle?: string;
  lowerThirdTitle?: string;
  lowerThirdSubtitle?: string;
  template?: string;
  easing?: string;
  role?: string;
  scale?: number;
  rotation?: number;
  opacity?: number;
  positionX?: number;
  positionY?: number;
  blendMode?: string;
  curve?: EasingCurve;
  staggerFrames?: number;
  safeMarginPct?: number;
  uiCraft?: boolean;
  unslopMode?: boolean;
  hairline?: string;
  surface?: string;
}

export interface VfxClipSpec {
  profile?: string;
  bloom?: number;
  grain?: number;
  chromatic?: number;
  particles?: {
    enabled: boolean;
    style: "embers" | "sparks" | "bokeh" | string;
    density: number;
  };
  postprocessing?: {
    bloomIntensity: number;
    chromaticAberration: number;
    filmGrain: number;
    lightLeak: boolean;
    depthOfField: boolean;
  };
}

export interface TimelineClipSpec {
  clip_id: string;
  scene_id: string;
  track: string;
  asset_path?: string | null;
  asset_kind: string;
  preparedSegmentPath?: string;
  preview_url?: string;
  start_sec: number;
  duration_sec: number;
  source_in_sec: number;
  source_out_sec: number;
  speed: number;
  camera_motion: string;
  transition_in: string;
  transition_frames: number;
  color_grade: Record<string, unknown>;
  motion_overlay: MotionOverlaySpec;
  vfx: VfxClipSpec;
  sfx_cue: string;
}

export interface CaptionWordSpec {
  word: string;
  start_sec: number;
  end_sec: number;
  speaker?: string | null;
  highlight: boolean;
}

export interface CaptionSegmentSpec {
  index: number;
  start_sec: number;
  end_sec: number;
  text: string;
  speaker?: string | null;
  words: CaptionWordSpec[];
}

export interface TimelineProps {
  [key: string]: unknown;
  project_id: string;
  width: number;
  height: number;
  fps: number;
  duration_sec: number;
  aspect_ratio: string;
  preset_id: string;
  color_preset: string;
  palette: Record<string, string>;
  typography: Record<string, unknown>;
  brand_name: string;
  logo_path?: string | null;
  logo_url?: string | null;
  music_path?: string | null;
  music_url?: string | null;
  voiceover_path?: string | null;
  voiceover_url?: string | null;
  preparedAudioPath?: string;
  prepared_audio_url?: string | null;
  audio_mix?: Record<string, unknown>;
  assetBaseUrl?: string;
  enable3DVfx?: boolean;
  clips: TimelineClipSpec[];
  captions: CaptionSegmentSpec[];
  vfx_global: Record<string, unknown>;
}

export function resolveMediaSrc(rawPath: string | null | undefined, assetBaseUrl?: string): string | null {
  if (!rawPath) return null;
  if (
    rawPath.startsWith("http://") ||
    rawPath.startsWith("https://") ||
    rawPath.startsWith("/files/") ||
    rawPath.startsWith("/api/")
  ) {
    return rawPath;
  }
  const normalized = rawPath.replace(/\\/g, "/");
  if (assetBaseUrl) {
    return `${assetBaseUrl.replace(/\/$/, "")}/file?path=${encodeURIComponent(normalized)}`;
  }
  return null;
}
