"""Agent 03: Intelligent Video Editor Agent.

Builds a multi-layer beat-synchronized TimelineSpec with smart reframing, J/L cuts,
speed ramps, stabilization, freeze frames, match cuts, B-roll distribution, and transitions.
"""
from __future__ import annotations

from typing import Any

from engine.models import (
    AudioBeatMap,
    CaptionSegment,
    CreativeBriefPlan,
    MediaAssetReport,
    TimelineClip,
    TimelineSpec,
)
from integrations.py.ffmpeg_engine import aspect_resolution
from integrations.py.unslop_bridge import is_product_site_promo, sanitize_promo_copy
from presets import get_preset


def _snap_to_nearest_beat(t: float, beats: list[float], max_shift: float = 0.25) -> float:
    if not beats:
        return t
    nearest = min(beats, key=lambda b: abs(b - t))
    return nearest if abs(nearest - t) <= max_shift else t


def build_timeline(
    plan: CreativeBriefPlan,
    assets: list[MediaAssetReport],
    beat_map: AudioBeatMap,
    captions: list[CaptionSegment] | None = None,
    music_path: str | None = None,
    voiceover_path: str | None = None,
) -> TimelineSpec:
    """Assemble a non-destructive multi-track TimelineSpec from plan, media, and beats."""
    preset = get_preset(plan.preset_id)
    width, height = aspect_resolution(plan.aspect_ratio, plan.resolution)
    asset_map = {a.asset_id: a for a in assets}

    cut_on_beat = bool(preset["pacing"].get("cutOnBeat", True))
    use_jl = bool(preset["compositionRules"].get("useJLCuts", True))
    trans_frames = int(preset["transitions"].get("durationFrames", 10))
    speed_ramp_ok = bool(preset["pacing"].get("speedRampEnabled", False))
    is_promo = is_product_site_promo(plan.prompt, plan.preset_id)

    clips: list[TimelineClip] = []
    cur_t = 0.0
    total_scenes = len(plan.scenes)

    for idx, scene in enumerate(plan.scenes):
        is_last = idx == total_scenes - 1
        raw_end = cur_t + scene.duration_sec
        if cut_on_beat and not is_last and beat_map.beat_times_sec:
            snapped_end = _snap_to_nearest_beat(raw_end, beat_map.beat_times_sec, max_shift=0.22)
            dur = max(float(preset["pacing"].get("minShotSec", 0.5)), snapped_end - cur_t)
        else:
            dur = scene.duration_sec

        rep = asset_map.get(scene.asset_id or "") if scene.asset_id else None
        reframe = rep.subject_center if rep else (0.5, 0.5)
        stabilize = bool(rep and rep.shake_score > 1.75)

        speed = scene.speed
        if speed_ramp_ok and rep and rep.kind == "video" and rep.duration_sec > dur * 1.6:
            if scene.role in {"build", "broll_showcase", "action"}:
                speed = 1.25
            elif scene.role in {"climax", "winners"}:
                speed = 0.85

        j_cut = 0.3 if (use_jl and idx > 0 and not is_last and rep and rep.has_audio) else 0.0
        l_cut = 0.25 if (use_jl and not is_last and rep and rep.has_audio) else 0.0

        clips.append(
            TimelineClip(
                clip_id=f"clip_{idx + 1:02d}",
                scene_id=scene.scene_id,
                track="V1" if scene.role != "broll_showcase" else "V2",
                asset_path=scene.asset_path,
                asset_kind=scene.asset_kind,
                start_sec=round(cur_t, 3),
                duration_sec=round(dur, 3),
                source_in_sec=scene.source_in_sec,
                source_out_sec=round(scene.source_in_sec + dur * speed, 3),
                speed=round(speed, 2),
                stabilize=stabilize,
                reframe_center=reframe,
                camera_motion=scene.camera_motion,
                transition_in=scene.transition_in,
                transition_frames=trans_frames,
                j_cut_sec=j_cut,
                l_cut_sec=l_cut,
                color_grade={
                    "preset": plan.color_preset,
                    "exposure": preset["colorGrading"]["exposure"],
                    "contrast": preset["colorGrading"]["contrast"],
                    "saturation": preset["colorGrading"]["saturation"],
                    "temperature": preset["colorGrading"]["temperature"],
                    "vignette": preset["colorGrading"]["vignette"],
                },
                motion_overlay={
                    "title": sanitize_promo_copy(scene.title_text) if is_promo else scene.title_text,
                    "subtitle": sanitize_promo_copy(scene.subtitle_text) if is_promo else scene.subtitle_text,
                    "lowerThirdTitle": sanitize_promo_copy(scene.lower_third_title) if is_promo else scene.lower_third_title,
                    "lowerThirdSubtitle": sanitize_promo_copy(scene.lower_third_subtitle) if is_promo else scene.lower_third_subtitle,
                    "template": scene.motion_template,
                    "easing": "editorialEase" if is_promo else preset["motionStyle"]["easingProfile"],
                    "role": scene.role,
                    "useManim": scene.use_manim,
                    "useBlender": scene.use_blender,
                    "uiCraft": is_promo,
                    "unslopMode": is_promo,
                    "hairline": plan.palette.get("hairline", "rgba(238,240,245,0.08)"),
                    "surface": plan.palette.get("surface", "#11141c"),
                },
                vfx={
                    "profile": "clean-clarity" if is_promo else scene.vfx_profile,
                    "bloom": 0.08 if is_promo else (0.32 if "bloom" in scene.vfx_profile else 0.12),
                    "grain": 0.0 if is_promo else float(preset["colorGrading"].get("grainAmount", 0.04)),
                    "chromatic": 0.0 if is_promo else (0.002 if scene.role in {"hook", "climax"} else 0.0),
                },
                sfx_cue=scene.sfx_cue,
            )
        )
        cur_t += dur

    return TimelineSpec(
        project_id=plan.project_id,
        width=width,
        height=height,
        fps=plan.fps,
        duration_sec=round(cur_t, 3),
        aspect_ratio=plan.aspect_ratio,
        preset_id=plan.preset_id,
        color_preset=plan.color_preset,
        palette=plan.palette,
        typography=plan.typography,
        brand_name=plan.brand_name,
        logo_path=plan.logo_path,
        music_path=music_path or beat_map.audio_path,
        voiceover_path=voiceover_path,
        beat_map=beat_map,
        clips=clips,
        captions=captions or [],
        vfx_global={
            "particles": "none" if is_promo else ("embers" if "embers" in preset["motionStyle"]["vfxProfile"] else "bokeh"),
            "grain": 0.0 if is_promo else float(preset["colorGrading"].get("grainAmount", 0.05)),
            "vignette": 0.08 if is_promo else float(preset["colorGrading"].get("vignette", 0.2)),
            "bloom": 0.08 if is_promo else 0.28,
        },
        audio_mix={
            "targetLufs": preset["audioTreatment"]["targetLufs"],
            "duckingDb": preset["audioTreatment"]["duckingDb"],
            "fadeInSec": preset["audioTreatment"]["fadeInSec"],
            "fadeOutSec": preset["audioTreatment"]["fadeOutSec"],
        },
    )
