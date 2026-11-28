"""Shared Pydantic data models for FilmCraft projects, media reports, storyboards, timelines, and QA."""
from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class FaceBox(BaseModel):
    x: float
    y: float
    w: float
    h: float


class MediaAssetReport(BaseModel):
    asset_id: str
    path: str
    filename: str
    kind: Literal["video", "image", "audio", "logo", "reference", "unknown"]
    width: int = 0
    height: int = 0
    orientation: Literal["landscape", "portrait", "square", "audio", "unknown"] = "unknown"
    duration_sec: float = 0.0
    fps: float = 0.0
    has_audio: bool = False
    codec: str = ""
    sharpness_score: float = 0.0
    is_blurry: bool = False
    brightness_mean: float = 0.5
    exposure_status: Literal["underexposed", "balanced", "overexposed"] = "balanced"
    camera_motion: Literal["static", "pan", "tilt", "push", "handheld", "unknown"] = "unknown"
    shake_score: float = 0.0
    scene_cuts_sec: list[float] = Field(default_factory=list)
    faces: list[FaceBox] = Field(default_factory=list)
    subject_center: tuple[float, float] = (0.5, 0.5)
    dhash: str = ""
    duplicate_of: str | None = None
    audio_rms_db: float = -60.0
    audio_peak_db: float = -60.0
    silence_ratio: float = 1.0
    key_moments_sec: list[float] = Field(default_factory=list)
    quality_score: float = 0.5
    usable: bool = True
    notes: list[str] = Field(default_factory=list)


class StoryboardScene(BaseModel):
    scene_id: str
    index: int
    role: str
    title_text: str = ""
    subtitle_text: str = ""
    lower_third_title: str = ""
    lower_third_subtitle: str = ""
    start_sec: float
    duration_sec: float
    asset_id: str | None = None
    asset_path: str | None = None
    asset_kind: str = "image"
    source_in_sec: float = 0.0
    source_out_sec: float = 0.0
    speed: float = 1.0
    camera_motion: str = "ken-burns-in"
    motion_template: str = "kinetic-title-card"
    transition_in: str = "cross-dissolve"
    vfx_profile: str = "subtle-bloom"
    sfx_cue: str = "none"
    use_manim: bool = False
    use_blender: bool = False
    notes: str = ""


class CreativeBriefPlan(BaseModel):
    project_id: str
    prompt: str
    preset_id: str
    target_audience: str
    visual_direction: str
    narrative_arc: list[str]
    target_duration_sec: float
    aspect_ratio: Literal["16:9", "9:16", "1:1"] = "16:9"
    resolution: Literal["720p", "1080p", "1440p", "4k"] = "1080p"
    fps: Literal[24, 30, 60] = 30
    language: str = "en"
    color_preset: str = "high-contrast-event-recap"
    brand_name: str = "FilmCraft"
    logo_path: str | None = None
    palette: dict[str, str] = Field(default_factory=dict)
    typography: dict[str, Any] = Field(default_factory=dict)
    scenes: list[StoryboardScene] = Field(default_factory=list)


class AudioBeatMap(BaseModel):
    audio_path: str | None = None
    source: str = "procedural"
    title: str = "Procedural Score"
    creator: str = "FilmCraft Audio Engine"
    license: str = "CC0-1.0"
    license_url: str = "https://creativecommons.org/publicdomain/zero/1.0/"
    attribution: str = "Synthesized by FilmCraft Sound Designer"
    commercial_ok: bool = True
    duration_sec: float = 0.0
    tempo_bpm: float = 120.0
    beat_times_sec: list[float] = Field(default_factory=list)
    onset_times_sec: list[float] = Field(default_factory=list)
    energy_peaks_sec: list[float] = Field(default_factory=list)


class CaptionWord(BaseModel):
    word: str
    start_sec: float
    end_sec: float
    speaker: str | None = None
    highlight: bool = False


class CaptionSegment(BaseModel):
    index: int
    start_sec: float
    end_sec: float
    text: str
    speaker: str | None = None
    words: list[CaptionWord] = Field(default_factory=list)


class TimelineClip(BaseModel):
    clip_id: str
    scene_id: str
    track: str
    asset_path: str | None = None
    asset_kind: str = "image"
    start_sec: float
    duration_sec: float
    source_in_sec: float = 0.0
    source_out_sec: float = 0.0
    speed: float = 1.0
    stabilize: bool = False
    reframe_center: tuple[float, float] = (0.5, 0.5)
    camera_motion: str = "ken-burns-in"
    transition_in: str = "cross-dissolve"
    transition_frames: int = 10
    j_cut_sec: float = 0.0
    l_cut_sec: float = 0.0
    color_grade: dict[str, Any] = Field(default_factory=dict)
    motion_overlay: dict[str, Any] = Field(default_factory=dict)
    vfx: dict[str, Any] = Field(default_factory=dict)
    sfx_cue: str = "none"


class TimelineSpec(BaseModel):
    project_id: str
    width: int
    height: int
    fps: int
    duration_sec: float
    aspect_ratio: str
    preset_id: str
    color_preset: str
    palette: dict[str, str]
    typography: dict[str, Any]
    brand_name: str
    logo_path: str | None = None
    music_path: str | None = None
    voiceover_path: str | None = None
    beat_map: AudioBeatMap = Field(default_factory=AudioBeatMap)
    clips: list[TimelineClip] = Field(default_factory=list)
    captions: list[CaptionSegment] = Field(default_factory=list)
    vfx_global: dict[str, Any] = Field(default_factory=dict)
    audio_mix: dict[str, Any] = Field(default_factory=dict)


class QAReport(BaseModel):
    passed: bool
    output_path: str
    file_size_bytes: int = 0
    width: int = 0
    height: int = 0
    fps: float = 0.0
    duration_sec: float = 0.0
    video_codec: str = ""
    audio_codec: str = ""
    black_frames_detected: int = 0
    frozen_segments: int = 0
    audio_integrated_lufs: float | None = None
    audio_true_peak_db: float | None = None
    aspect_ratio_ok: bool = True
    duration_ok: bool = True
    subtitle_sync_ok: bool = True
    qa_frames: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    repairs_applied: list[str] = Field(default_factory=list)
