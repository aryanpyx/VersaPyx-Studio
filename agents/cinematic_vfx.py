"""Agent 05: Cinematic VFX Agent.

Coordinates Three.js, Three.Quarks, React Postprocessing, EffectCraft, Blender 5.3,
and FFmpeg visual effects in service of story clarity.
"""
from __future__ import annotations

from pathlib import Path

from engine.hardware import HardwareProfile
from engine.models import TimelineSpec
from integrations.py.blender_runner import render_3d_title
from integrations.py.effectcraft_bridge import build_effectcraft_manifest


def apply_cinematic_vfx(
    timeline: TimelineSpec,
    hw: HardwareProfile,
    work_dir: Path,
    enable_blender_3d: bool = False,
) -> TimelineSpec:
    """Configure per-clip and global VFX layers, optional Blender 3D cards, and EffectCraft sidecar."""
    for clip in timeline.clips:
        role = clip.motion_overlay.get("role", "")
        profile = str(clip.vfx.get("profile") or "subtle-bloom")
        clip.vfx["particles"] = {
            "enabled": ("embers" in profile or "particles" in profile or "sparks" in profile or role in {"hook", "outro"}),
            "style": "embers" if "embers" in profile else ("sparks" if "sparks" in profile else "bokeh"),
            "density": 0.45 if hw.low_memory_mode else 0.75,
        }
        clip.vfx["postprocessing"] = {
            "bloomIntensity": 0.42 if role in {"hook", "climax", "outro"} else 0.22,
            "chromaticAberration": 0.0022 if ("chromatic" in profile or role == "climax") else 0.0,
            "filmGrain": float(clip.vfx.get("grain", 0.05)),
            "lightLeak": ("light-leak" in profile or "flare" in profile or role == "climax"),
            "depthOfField": ("3d" in profile or "volumetric" in profile),
        }

        if enable_blender_3d and hw.blender_path and clip.motion_overlay.get("useBlender") and not hw.low_memory_mode:
            try:
                out_3d = work_dir / "blender" / f"{clip.clip_id}_3d.mp4"
                render_3d_title(
                    blender_path=hw.blender_path,
                    brand_name=clip.motion_overlay.get("title") or timeline.brand_name,
                    out_path=out_3d,
                    width=min(1280, timeline.width),
                    height=min(720, timeline.height),
                    fps=timeline.fps,
                    duration_sec=min(3.0, clip.duration_sec),
                    accent=timeline.palette.get("accent", "#38BDF8"),
                )
                clip.asset_path = str(out_3d)
                clip.asset_kind = "video"
            except Exception as exc:
                clip.vfx["blenderFallbackReason"] = str(exc)

    # Always write an EffectCraft VFX bridge sidecar for optional EffectCraft desktop editing
    ec_path = work_dir / "effectcraft_vfx.json"
    build_effectcraft_manifest(timeline.model_dump(), ec_path)
    timeline.vfx_global["effectcraftManifest"] = str(ec_path)
    return timeline
