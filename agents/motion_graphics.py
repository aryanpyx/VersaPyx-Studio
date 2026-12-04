"""Agent 04: Motion Graphics Agent.

Synthesizes motion design specs (easing curves from Motion Design Skill & Motionmaxxing,
kinetic typography, lower thirds, UI demos, doodles, Manim infographics) for Remotion.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR
from engine.models import TimelineSpec
from integrations.py.manim_runner import render_manim_card

# Measured bezier & spring curves grounded in LottieFiles/motion-design-skill & Tejashmakwana/motionmaxxing
MOTION_EASING_LIBRARY: dict[str, dict[str, Any]] = {
    "snapSettle": {"bezier": [0.16, 1.0, 0.3, 1.0], "spring": {"damping": 18, "stiffness": 240, "mass": 0.85}, "anticipationFrames": 3},
    "softLand": {"bezier": [0.22, 1.0, 0.36, 1.0], "spring": {"damping": 22, "stiffness": 180, "mass": 1.0}, "anticipationFrames": 2},
    "cinematicGlide": {"bezier": [0.25, 0.8, 0.25, 1.0], "spring": {"damping": 28, "stiffness": 120, "mass": 1.2}, "anticipationFrames": 0},
    "overshootPunch": {"bezier": [0.34, 1.45, 0.64, 1.0], "spring": {"damping": 13, "stiffness": 300, "mass": 0.75}, "anticipationFrames": 3},
    "editorialEase": {"bezier": [0.33, 1.0, 0.68, 1.0], "spring": {"damping": 26, "stiffness": 150, "mass": 1.05}, "anticipationFrames": 0},
    "editorialSnap": {"bezier": [0.19, 1.0, 0.22, 1.0], "spring": {"damping": 17, "stiffness": 260, "mass": 0.9}, "anticipationFrames": 2},
}


def load_motionmaxxing_moments() -> list[dict[str, Any]]:
    """Load reference motion moments from the cloned motionmaxxing repo if present."""
    p = ROOT_DIR / "integrations" / "repos" / "motionmaxxing" / "library" / "moments.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def enrich_motion_graphics(timeline: TimelineSpec, work_dir: Path, allow_manim: bool = True) -> TimelineSpec:
    """Attach concrete motion curves, staggered typography timings, and optional Manim assets."""
    moments = load_motionmaxxing_moments()
    for clip in timeline.clips:
        ui_craft = bool(clip.motion_overlay.get("uiCraft") or clip.motion_overlay.get("unslopMode"))
        easing_name = str(clip.motion_overlay.get("easing") or ("editorialEase" if ui_craft else "snapSettle"))
        if ui_craft and easing_name == "overshootPunch":
            easing_name = "editorialEase"
            clip.motion_overlay["easing"] = easing_name
        curve = MOTION_EASING_LIBRARY.get(easing_name, MOTION_EASING_LIBRARY["snapSettle"])
        clip.motion_overlay["curve"] = curve
        clip.motion_overlay["referenceCurvesLoaded"] = len(moments)
        clip.motion_overlay["staggerFrames"] = 2 if ui_craft else 3
        clip.motion_overlay["safeMarginPct"] = timeline.typography.get("safeMarginPct", 7)

        # Optionally generate a Manim animated chart/diagram card for educational/pitch scenes
        if allow_manim and clip.motion_overlay.get("useManim") and not clip.asset_path:
            try:
                mp4 = render_manim_card(
                    title=clip.motion_overlay.get("title") or timeline.brand_name,
                    subtitle=clip.motion_overlay.get("subtitle") or "Key Metrics",
                    out_dir=work_dir / "manim" / clip.clip_id,
                    accent=timeline.palette.get("accent", "#38BDF8"),
                    bg=timeline.palette.get("background", "#090D16"),
                )
                clip.asset_path = str(mp4)
                clip.asset_kind = "video"
            except Exception:
                # Non-fatal: Remotion renders the native kinetic chart card seamlessly
                clip.motion_overlay["manimFallback"] = True
    return timeline
