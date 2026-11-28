"""Agent 06: Professional Colourist Agent.

Generates skin-tone-preserving 3D .cube LUTs for 8 curated grading presets,
computes shot-to-shot exposure & white balance matching, and produces FFmpeg filter chains.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np

from engine.hardware import ROOT_DIR
from engine.models import MediaAssetReport, TimelineSpec

LUT_DIR = ROOT_DIR / "assets" / "luts"

COLOR_PRESET_SPECS: dict[str, dict[str, Any]] = {
    "cinematic-teal-and-orange": {
        "name": "Cinematic Teal & Orange",
        "shadow_rgb": (-0.05, 0.015, 0.065),
        "mid_rgb": (0.015, 0.0, -0.015),
        "high_rgb": (0.065, 0.02, -0.045),
        "contrast": 1.12,
        "saturation": 1.08,
        "gamma": 0.98,
        "skin_protect": 0.72,
    },
    "warm-nostalgic-film": {
        "name": "Warm Nostalgic Film",
        "shadow_rgb": (0.025, 0.01, -0.025),
        "mid_rgb": (0.03, 0.015, -0.02),
        "high_rgb": (0.045, 0.025, -0.03),
        "contrast": 1.06,
        "saturation": 0.96,
        "gamma": 1.03,
        "skin_protect": 0.85,
    },
    "dark-luxury": {
        "name": "Dark Luxury",
        "shadow_rgb": (-0.03, -0.025, -0.015),
        "mid_rgb": (-0.01, -0.01, 0.0),
        "high_rgb": (0.02, 0.015, 0.0),
        "contrast": 1.18,
        "saturation": 0.92,
        "gamma": 0.94,
        "skin_protect": 0.8,
    },
    "clean-commercial": {
        "name": "Clean Commercial",
        "shadow_rgb": (0.0, 0.0, 0.005),
        "mid_rgb": (0.008, 0.008, 0.004),
        "high_rgb": (0.015, 0.015, 0.015),
        "contrast": 1.06,
        "saturation": 1.05,
        "gamma": 1.02,
        "skin_protect": 0.9,
    },
    "documentary": {
        "name": "Documentary",
        "shadow_rgb": (-0.01, 0.0, 0.012),
        "mid_rgb": (0.0, 0.0, 0.0),
        "high_rgb": (0.01, 0.008, 0.0),
        "contrast": 1.05,
        "saturation": 0.95,
        "gamma": 1.0,
        "skin_protect": 0.92,
    },
    "vintage": {
        "name": "Vintage Film",
        "shadow_rgb": (0.02, 0.025, 0.01),
        "mid_rgb": (0.025, 0.01, -0.02),
        "high_rgb": (0.04, 0.02, -0.035),
        "contrast": 1.04,
        "saturation": 0.86,
        "gamma": 1.05,
        "skin_protect": 0.78,
    },
    "modern-technology": {
        "name": "Modern Technology",
        "shadow_rgb": (-0.03, -0.005, 0.045),
        "mid_rgb": (-0.01, 0.005, 0.02),
        "high_rgb": (0.0, 0.015, 0.035),
        "contrast": 1.1,
        "saturation": 1.04,
        "gamma": 0.99,
        "skin_protect": 0.82,
    },
    "high-contrast-event-recap": {
        "name": "High-Contrast Event Recap",
        "shadow_rgb": (-0.035, -0.01, 0.04),
        "mid_rgb": (0.01, 0.0, -0.005),
        "high_rgb": (0.04, 0.015, -0.02),
        "contrast": 1.15,
        "saturation": 1.12,
        "gamma": 0.97,
        "skin_protect": 0.8,
    },
}


def _rgb_to_hue_deg(r: float, g: float, b: float) -> tuple[float, float]:
    mx = max(r, g, b)
    mn = min(r, g, b)
    d = mx - mn
    sat = d / mx if mx > 1e-6 else 0.0
    if d < 1e-6:
        return 0.0, 0.0
    if mx == r:
        h = ((g - b) / d) % 6.0
    elif mx == g:
        h = ((b - r) / d) + 2.0
    else:
        h = ((r - g) / d) + 4.0
    return (h * 60.0) % 360.0, sat


def generate_cube_lut(preset_id: str, size: int = 17) -> Path:
    """Generate a skin-tone-protected .cube 3D LUT file for the given grading preset."""
    spec = COLOR_PRESET_SPECS.get(preset_id, COLOR_PRESET_SPECS["clean-commercial"])
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LUT_DIR / f"{preset_id}.cube"

    sh = spec["shadow_rgb"]
    md = spec["mid_rgb"]
    hi = spec["high_rgb"]
    protect = float(spec.get("skin_protect", 0.8))

    lines = [
        f'TITLE "{spec["name"]}"',
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    # .cube iterates R fastest, then G, then B
    for bi in range(size):
        b = bi / (size - 1)
        for gi in range(size):
            g = gi / (size - 1)
            for ri in range(size):
                r = ri / (size - 1)
                luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
                w_sh = max(0.0, 1.0 - luma * 2.0)
                w_hi = max(0.0, (luma - 0.5) * 2.0)
                w_md = max(0.0, 1.0 - w_sh - w_hi)

                hue, sat = _rgb_to_hue_deg(r, g, b)
                # Skin-tone hue centered around 26 deg (range 8..48 deg)
                dist = min(abs(hue - 26.0), 360.0 - abs(hue - 26.0))
                skin_mask = math.exp(-((dist / 16.0) ** 2)) * min(1.0, sat * 2.5)
                strength = 1.0 - protect * 0.7 * skin_mask

                dr = (sh[0] * w_sh + md[0] * w_md + hi[0] * w_hi) * strength
                dg = (sh[1] * w_sh + md[1] * w_md + hi[1] * w_hi) * strength
                db = (sh[2] * w_sh + md[2] * w_md + hi[2] * w_hi) * strength

                nr = max(0.0, min(1.0, r + dr))
                ng = max(0.0, min(1.0, g + dg))
                nb = max(0.0, min(1.0, b + db))
                lines.append(f"{nr:.6f} {ng:.6f} {nb:.6f}")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def ensure_all_luts() -> dict[str, str]:
    """Generate all 8 grading preset .cube LUT files."""
    return {pid: str(generate_cube_lut(pid)) for pid in COLOR_PRESET_SPECS}


def build_clip_color_filter(
    preset_id: str,
    asset: MediaAssetReport | None = None,
    overrides: dict[str, Any] | None = None,
) -> tuple[str, str]:
    """Return (ffmpeg_vf_string, cube_lut_path) including shot-to-shot exposure/highlight matching."""
    spec = COLOR_PRESET_SPECS.get(preset_id, COLOR_PRESET_SPECS["clean-commercial"])
    lut_path = str(generate_cube_lut(preset_id))

    brightness_corr = 0.0
    contrast = float(spec["contrast"])
    saturation = float(spec["saturation"])
    gamma = float(spec["gamma"])

    if asset is not None:
        # Shot-to-shot matching toward balanced 0.48 mean luminance + highlight/shadow recovery
        delta = 0.48 - asset.brightness_mean
        brightness_corr = max(-0.14, min(0.14, delta * 0.45))
        if asset.exposure_status == "overexposed":
            gamma = max(0.85, gamma - 0.06)
        elif asset.exposure_status == "underexposed":
            gamma = min(1.18, gamma + 0.08)

    if overrides:
        brightness_corr += float(overrides.get("exposure", 0.0)) * 0.15
        contrast = float(overrides.get("contrast", contrast))
        saturation = float(overrides.get("saturation", saturation))

    eq = f"eq=brightness={brightness_corr:.3f}:contrast={contrast:.3f}:saturation={saturation:.3f}:gamma={gamma:.3f}"
    return eq, lut_path


def apply_color_grading(timeline: TimelineSpec, assets: list[MediaAssetReport]) -> TimelineSpec:
    """Attach concrete LUT paths and shot-matched FFmpeg eq filters to all timeline clips."""
    ensure_all_luts()
    by_path = {a.path: a for a in assets}
    for clip in timeline.clips:
        asset = by_path.get(clip.asset_path or "")
        preset_id = str(clip.color_grade.get("preset") or timeline.color_preset)
        vf, lut_path = build_clip_color_filter(preset_id, asset, clip.color_grade)
        clip.color_grade["ffmpegFilter"] = vf
        clip.color_grade["lutPath"] = lut_path
    return timeline
