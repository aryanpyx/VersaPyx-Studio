"""FilmCraft editing preset and 30-style profile registry."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PRESETS_PATH = Path(__file__).resolve().parent / "presets.json"
STYLES_30_PATH = Path(__file__).resolve().parent / "styles_30.json"


def load_all_presets() -> list[dict[str, Any]]:
    """Load all 20 FilmCraft 1.0 editing presets."""
    with PRESETS_PATH.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return list(payload.get("presets", []))


def load_style_profiles_30() -> list[dict[str, Any]]:
    """Load all 30 FilmCraft 2.0 advanced editorial style profiles."""
    if not STYLES_30_PATH.exists():
        return []
    with STYLES_30_PATH.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return list(payload.get("style_profiles", []))


def style_profile_as_preset(style: dict[str, Any]) -> dict[str, Any]:
    """Adapt a FilmCraft 2.0 style profile into the unified preset schema."""
    plat = style.get("platformRequirements", {})
    cut = style.get("cutFrequency", {})
    trans = style.get("transitionLanguage", ["cross-dissolve", "slide-wipe-ease"])
    audio = style.get("audioProfile", {})
    return {
        "id": style["id"],
        "name": style["name"],
        "category": style.get("category", "Style"),
        "description": f"{style['name']} ({style.get('narrationStyle', 'editorial')})",
        "defaultAspectRatio": plat.get("aspect", "16:9"),
        "defaultFps": int(plat.get("fps", 30)),
        "targetDurationSec": 30,
        "pacing": {
            "avgShotDurationSec": cut.get("avgShotSec", 2.0),
            "minShotSec": cut.get("minShotSec", 0.7),
            "maxShotSec": cut.get("maxShotSec", 4.0),
            "cutOnBeat": cut.get("cutOnBeat", True),
            "beatSubdivision": 1,
            "energyCurve": style.get("openingTreatment", "hook-build-resolve"),
            "speedRampEnabled": "ramp" in " ".join(trans),
        },
        "typography": {
            **style.get("typography", {}),
            "headingWeight": style.get("typography", {}).get("weight", 700),
            "captionStyle": style.get("captionAppearance", "clean-bar-highlight"),
            "safeMarginPct": 10 if plat.get("aspect") == "9:16" else 7,
        },
        "palette": style.get("palette", {}),
        "transitions": {
            "primary": trans[0] if trans else "cross-dissolve",
            "secondary": trans[1] if len(trans) > 1 else "cross-dissolve",
            "durationFrames": 10,
            "sfxCue": "whoosh",
        },
        "colorGrading": {
            "presetId": style.get("colorPreset", "clean-commercial"),
            "exposure": 0.02,
            "contrast": 1.08,
            "saturation": 1.04,
            "temperature": 0.0,
            "vignette": 0.2,
            "grainAmount": 0.05,
        },
        "motionStyle": {
            "easingProfile": style.get("animationCurves", "snapSettle"),
            "cameraMotion": style.get("cameraMovement", "ken-burns-in"),
            "kineticTitlePreset": style.get("openingTreatment", "kinetic-title"),
            "vfxProfile": style.get("graphicDensity", "subtle-bloom"),
        },
        "audioTreatment": {
            "targetLufs": audio.get("targetLufs", -14.0),
            "duckingDb": audio.get("duckingDb", -12.0),
            "musicTempoRangeBpm": [100, 128],
            "noiseReduction": True,
            "fadeInSec": 0.35,
            "fadeOutSec": 1.2,
            "preferredOpenverseQuery": audio.get("scoreStyle", "cinematic ambient"),
        },
        "compositionRules": {
            "aspectLock": "smart-reframe",
            "allowSplitScreen": True,
            "captionPosition": "bottom-safe",
            "logoOutroSec": 2.6,
            "bRollRatio": 0.6,
            "useJLCuts": True,
        },
        "styleProfile2": style,
    }


def get_preset(preset_id: str) -> dict[str, Any]:
    """Return a preset or 2.0 style profile by id or fuzzy match."""
    presets = load_all_presets()
    styles = [style_profile_as_preset(s) for s in load_style_profiles_30()]
    combined = presets + styles
    normalized = (preset_id or "").strip().lower().replace("_", "-")
    for p in combined:
        if p["id"] == normalized:
            return p
    for p in combined:
        if normalized and (normalized in p["id"] or normalized in p["name"].lower()):
            return p
    return presets[0]


def list_preset_summaries() -> list[dict[str, Any]]:
    """Return compact summaries for all 20 base presets + 30 style profiles."""
    items = []
    for p in load_all_presets():
        items.append(
            {
                "id": p["id"],
                "name": p["name"],
                "category": p["category"],
                "description": p["description"],
                "defaultAspectRatio": p["defaultAspectRatio"],
                "defaultFps": p["defaultFps"],
                "targetDurationSec": p["targetDurationSec"],
                "tier": "preset-1.0",
            }
        )
    for s in load_style_profiles_30():
        plat = s.get("platformRequirements", {})
        items.append(
            {
                "id": s["id"],
                "name": s["name"],
                "category": s.get("category", "Style 2.0"),
                "description": f"{s['name']} ({s.get('narrationStyle', 'editorial')})",
                "defaultAspectRatio": plat.get("aspect", "16:9"),
                "defaultFps": plat.get("fps", 30),
                "targetDurationSec": 30,
                "tier": "style-2.0",
            }
        )
    return items
