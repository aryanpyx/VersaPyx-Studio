"""Agent 01: Creative Director Agent.

Parses natural-language briefs, selects optimal presets, establishes visual identity,
and produces structured shot-by-shot storyboards with cohesive pacing and typography.
"""
from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import Any

from engine.models import CreativeBriefPlan, MediaAssetReport, StoryboardScene
from integrations.py.unslop_bridge import is_product_site_promo, sanitize_promo_copy, select_unslop_tokens
from presets import get_preset, load_all_presets


PRESET_KEYWORDS: dict[str, list[str]] = {
    "hackathon-aftermovie": ["hackathon", "aftermovie", "hack", "builders", "judging", "winners", "osen", "coding event"],
    "tech-event-recap": ["tech event", "conference", "keynote", "summit", "symposium", "meetup recap"],
    "cinematic-event-highlights": ["cinematic event", "gala", "highlights", "awards night", "festival"],
    "instagram-reels": ["reel", "instagram", "ig", "vertical reel"],
    "youtube-shorts": ["short", "shorts", "youtube short", "yt short"],
    "youtube-documentary": ["documentary", "docu", "deep dive", "story of", "mini doc"],
    "product-launch-film": ["launch", "product reveal", "flagship", "unveil", "hardware reveal"],
    "website-explainer": ["website", "web app", "landing page", "site tour", "browser"],
    "saas-product-demo": ["saas", "software demo", "dashboard", "workflow demo", "platform demo"],
    "corporate-promo": ["corporate", "company", "enterprise", "brand film", "agency"],
    "startup-pitch": ["pitch", "investor", "seed round", "traction", "startup"],
    "fashion-ad": ["fashion", "lookbook", "apparel", "streetwear", "runway", "editorial ad"],
    "travel-cinematic": ["travel", "trip", "drone", "mountain", "beach", "vlog cinematic"],
    "podcast-highlights": ["podcast", "episode", "host", "guest", "clip"],
    "educational-explainer": ["tutorial", "explain", "educational", "course", "lesson", "diagram"],
    "animated-poster": ["poster", "flyer", "announcement card", "square loop"],
    "logo-reveal": ["logo reveal", "sting", "intro bumper", "brand intro"],
    "community-event-promo": ["community", "invite", "promo", "register", "rsvp", "meetup promo"],
    "interview-video": ["interview", "q&a", "founder talk", "testimonial"],
    "high-energy-music-montage": ["montage", "beat drop", "hype", "music edit", "fast cuts"],
}


def parse_prompt_constraints(prompt: str) -> dict[str, Any]:
    """Extract duration, resolution, fps, aspect ratio, language, and brand hints from prompt."""
    low = prompt.lower()

    duration: float | None = None
    m_dur = re.search(r"(\d{1,3})\s*(?:-?\s*(?:second|seconds|sec|s)\b)", low)
    if m_dur:
        duration = float(max(4, min(300, int(m_dur.group(1)))))

    aspect_ratio: str | None = None
    if "9:16" in low or "vertical" in low or "reel" in low or "short" in low:
        aspect_ratio = "9:16"
    elif "1:1" in low or "square" in low:
        aspect_ratio = "1:1"
    elif "16:9" in low or "landscape" in low or "widescreen" in low:
        aspect_ratio = "16:9"

    resolution = "1080p"
    if "4k" in low or "2160p" in low:
        resolution = "4k"
    elif "1440p" in low or "2k" in low:
        resolution = "1440p"
    elif "720p" in low:
        resolution = "720p"

    fps: int | None = None
    m_fps = re.search(r"(\d{2})\s*fps", low)
    if m_fps and int(m_fps.group(1)) in {24, 30, 60}:
        fps = int(m_fps.group(1))

    language = "en"
    if "hinglish" in low:
        language = "hinglish"
    elif "hindi" in low:
        language = "hi"

    brand_name = "FilmCraft"
    m_brand = re.search(r"(?:animated|finish with|brand|for)\s+(?:an\s+)?(?:animated\s+)?([A-Z][A-Za-z0-9_-]{1,20})(?:\s+logo|\b)", prompt)
    if m_brand:
        candidate = m_brand.group(1).strip()
        if candidate.lower() not in {"create", "use", "start", "show", "animated"}:
            brand_name = candidate

    return {
        "duration": duration,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "fps": fps,
        "language": language,
        "brand_name": brand_name,
    }


def select_preset_for_prompt(prompt: str, requested_preset: str | None = None) -> dict[str, Any]:
    """Select the best FilmCraft preset based on explicit choice or prompt intent."""
    if requested_preset and requested_preset != "auto":
        return get_preset(requested_preset)
    low = prompt.lower()
    best_id = "hackathon-aftermovie"
    best_score = 0
    for pid, keywords in PRESET_KEYWORDS.items():
        score = sum(2 if " " in kw else 1 for kw in keywords if kw in low)
        if score > best_score:
            best_score = score
            best_id = pid
    if best_score == 0:
        # Fallback by aspect/content clues
        if "demo" in low or "app" in low:
            best_id = "saas-product-demo"
        elif "launch" in low or "product" in low:
            best_id = "product-launch-film"
        elif "doc" in low:
            best_id = "youtube-documentary"
        else:
            best_id = "cinematic-event-highlights"
    return get_preset(best_id)


def _extract_narrative_beats(prompt: str, preset: dict[str, Any], target_dur: float) -> list[dict[str, str]]:
    """Derive narrative beats from the prompt or preset template."""
    low = prompt.lower()
    if "hackathon" in low or preset["id"] == "hackathon-aftermovie":
        beats = [
            {"role": "hook", "title": "BUILD THE FUTURE", "subtitle": "Opening Moments", "lt_title": "THE ARENA", "lt_sub": "Arrival & Kickoff"},
            {"role": "venue", "title": "IDEAS IN MOTION", "subtitle": "Teams Assemble", "lt_title": "HACKATHON FLOOR", "lt_sub": "High-Momentum Collaboration"},
            {"role": "build", "title": "CODE. ITERATE. SHIP.", "subtitle": "Deep Build Sprint", "lt_title": "BUILDING LIVE", "lt_sub": "Prototypes Coming Alive"},
            {"role": "mentor", "title": "GUIDED BY BUILDERS", "subtitle": "Mentor Reviews", "lt_title": "MENTORSHIP & FEEDBACK", "lt_sub": "Sharpening Every Pitch"},
            {"role": "judging", "title": "DEMO STAGE", "subtitle": "Final Evaluations", "lt_title": "JUDGING ROUND", "lt_sub": "Live Product Demos"},
            {"role": "winners", "title": "WINNERS CROWNED", "subtitle": "Applause & Celebration", "lt_title": "CHAMPIONS", "lt_sub": "Celebrating Top Teams"},
            {"role": "outro", "title": "", "subtitle": "Powered by Innovation", "lt_title": "", "lt_sub": ""},
        ]
    elif is_product_site_promo(prompt, preset["id"]):
        words = [sanitize_promo_copy(w.strip(",.!?\"'")) for w in prompt.split() if len(w) > 3]
        clean_words = [w for w in words if w][:4]
        headline = " ".join(clean_words) if clean_words else preset["name"]
        beats = [
            {"role": "hook", "title": headline, "subtitle": preset["name"], "lt_title": "Overview", "lt_sub": "Product context"},
            {"role": "context", "title": "How it works", "subtitle": "Real workflow in view", "lt_title": "Interface walkthrough", "lt_sub": "Core navigation and structure"},
            {"role": "action", "title": "Built for clarity", "subtitle": "Focused execution", "lt_title": "Key capability", "lt_sub": "Measured output and precision"},
            {"role": "climax", "title": "Ready to ship", "subtitle": "Verified in production", "lt_title": "Production result", "lt_sub": "Consistent speed and craft"},
            {"role": "outro", "title": "", "subtitle": preset["name"], "lt_title": "", "lt_sub": ""},
        ]
        for b in beats:
            for k in ("title", "subtitle", "lt_title", "lt_sub"):
                b[k] = sanitize_promo_copy(b[k], is_short_label=(k != "subtitle"))
    else:
        # Generic 5-part narrative arc tailored to prompt keywords
        words = [w.strip(",.!?\"'") for w in prompt.split() if len(w) > 3][:6]
        headline = " ".join(words[:3]).upper() if words else preset["name"].upper()
        beats = [
            {"role": "hook", "title": headline, "subtitle": preset["category"], "lt_title": "OPENING", "lt_sub": "Visual Hook"},
            {"role": "context", "title": "THE STORY UNFOLDS", "subtitle": "Setting the Scene", "lt_title": "CONTEXT", "lt_sub": preset["name"]},
            {"role": "action", "title": "CORE MOMENTS", "subtitle": "Precision in Action", "lt_title": "HIGHLIGHTS", "lt_sub": "Momentum & Craft"},
            {"role": "climax", "title": "PEAK IMPACT", "subtitle": "Built to Stand Out", "lt_title": "CLIMAX", "lt_sub": "Defining Frame"},
            {"role": "outro", "title": "", "subtitle": preset["name"], "lt_title": "", "lt_sub": ""},
        ]

    # Trim or expand beats to keep reasonable shot count for target_dur
    if target_dur <= 18 and len(beats) > 5:
        beats = [beats[0], beats[2], beats[4], beats[-2], beats[-1]]
    elif target_dur >= 45 and len(beats) < 8:
        # Duplicate build/action showcase beats for extra visual coverage
        extra = dict(beats[2])
        extra["role"] = "broll_showcase"
        extra["title"] = ""
        extra["lt_title"] = "Product walkthrough" if is_product_site_promo(prompt, preset["id"]) else "BEHIND THE SCENES"
        beats.insert(3, extra)
    return beats


def create_creative_plan(
    prompt: str,
    assets: list[MediaAssetReport],
    preset_id: str | None = None,
    aspect_ratio: str | None = None,
    resolution: str | None = None,
    fps: int | None = None,
    duration_sec: float | None = None,
    language: str | None = None,
    color_preset: str | None = None,
    project_id: str | None = None,
) -> CreativeBriefPlan:
    """Create a complete Creative Director brief and storyboard."""
    parsed = parse_prompt_constraints(prompt)
    preset = select_preset_for_prompt(prompt, preset_id)

    final_dur = float(duration_sec or parsed["duration"] or preset["targetDurationSec"])
    final_dur = max(6.0, min(300.0, final_dur))
    final_ar = aspect_ratio or parsed["aspect_ratio"] or preset["defaultAspectRatio"]
    final_res = resolution or parsed["resolution"] or "1080p"
    final_fps = int(fps or parsed["fps"] or preset["defaultFps"])
    if final_fps not in {24, 30, 60}:
        final_fps = 30
    final_lang = language or parsed["language"] or "en"
    final_color = color_preset or preset["colorGrading"]["presetId"]
    brand_name = sanitize_promo_copy(parsed["brand_name"]) or "FilmCraft"
    is_promo = is_product_site_promo(prompt, preset["id"])
    unslop_cfg = select_unslop_tokens(prompt, preset["id"], brand_name, existing_palette=dict(preset["palette"])) if is_promo else None
    out_palette = dict(unslop_cfg["palette"]) if unslop_cfg else dict(preset["palette"])
    out_typography = {**dict(preset["typography"]), **unslop_cfg["typography"]} if unslop_cfg else dict(preset["typography"])
    visual_dir = (
        f"Unslop UI Craft ({unslop_cfg['ramp']}/{unslop_cfg['theme']}): {unslop_cfg['direction']['character']} — {preset['name']}"
        if unslop_cfg
        else f"{preset['name']} — {preset['description']}"
    )

    # Find logo asset if uploaded
    logos = [a for a in assets if a.kind == "logo"]
    logo_path = logos[0].path if logos else None

    # Filter usable visual assets ranked by quality score (non-duplicate, non-blurry preferred)
    visuals = [a for a in assets if a.kind in {"video", "image"} and a.usable and a.duplicate_of is None]
    if not visuals:
        visuals = [a for a in assets if a.kind in {"video", "image"}]
    visuals.sort(key=lambda a: (1 if a.kind == "video" else 0, a.quality_score), reverse=True)

    beats = _extract_narrative_beats(prompt, preset, final_dur)
    outro_dur = min(3.2, max(1.8, float(preset["compositionRules"].get("logoOutroSec", 2.5))))
    if final_dur < 12.0:
        outro_dur = min(2.0, final_dur * 0.22)

    body_dur = max(2.0, final_dur - outro_dur)
    # Build more granular shots if we have many visuals and long duration
    avg_shot = float(preset["pacing"].get("avgShotDurationSec", 2.0))
    desired_body_shots = max(len(beats) - 1, min(max(len(visuals), len(beats) - 1), int(round(body_dur / max(0.9, avg_shot)))))
    shot_dur = body_dur / max(1, desired_body_shots)

    motions = ["ken-burns-in", "pan-right", "ken-burns-out", "pan-left"]
    transitions = [preset["transitions"]["primary"], preset["transitions"]["secondary"], "cross-dissolve"]

    scenes: list[StoryboardScene] = []
    cur_t = 0.0
    for idx in range(desired_body_shots):
        beat = beats[min(idx, len(beats) - 2)]
        asset = visuals[idx % len(visuals)] if visuals else None
        is_first = idx == 0
        source_in = 0.0
        if asset and asset.kind == "video" and asset.duration_sec > shot_dur + 0.5:
            if asset.key_moments_sec:
                km = asset.key_moments_sec[0]
                source_in = max(0.0, min(asset.duration_sec - shot_dur, km - shot_dur * 0.35))
            else:
                source_in = min(asset.duration_sec - shot_dur, (idx * 0.7) % max(0.1, asset.duration_sec - shot_dur))

        scenes.append(
            StoryboardScene(
                scene_id=f"scene_{idx + 1:02d}",
                index=idx,
                role=beat["role"],
                title_text=beat["title"] if (is_first or idx % 2 == 0) else "",
                subtitle_text=beat["subtitle"] if is_first else "",
                lower_third_title=beat["lt_title"] if (idx > 0 and idx % 2 == 1) else "",
                lower_third_subtitle=beat["lt_sub"] if (idx > 0 and idx % 2 == 1) else "",
                start_sec=round(cur_t, 3),
                duration_sec=round(shot_dur, 3),
                asset_id=asset.asset_id if asset else None,
                asset_path=asset.path if asset else None,
                asset_kind=asset.kind if asset else "synthetic",
                source_in_sec=round(source_in, 3),
                source_out_sec=round(source_in + shot_dur, 3),
                speed=1.0,
                camera_motion=motions[idx % len(motions)],
                motion_template=preset["motionStyle"]["kineticTitlePreset"],
                transition_in="fade-in" if is_first else transitions[idx % len(transitions)],
                vfx_profile=preset["motionStyle"]["vfxProfile"],
                sfx_cue="riser" if is_first else ("whoosh" if idx % 2 == 1 else "none"),
                use_manim=("diagram" in prompt.lower() or "chart" in prompt.lower() or preset["id"] == "educational-explainer") and idx == 1,
                use_blender=("3d" in prompt.lower() and idx == 0),
                notes=f"Aligned to {preset['name']} beat '{beat['role']}'",
            )
        )
        cur_t += shot_dur

    # Outro brand/logo reveal scene
    outro_beat = beats[-1]
    outro_title = brand_name if is_promo else brand_name.upper()
    scenes.append(
        StoryboardScene(
            scene_id=f"scene_{len(scenes) + 1:02d}_outro",
            index=len(scenes),
            role="outro",
            title_text=outro_title,
            subtitle_text=outro_beat.get("subtitle") or "Created with VersaPyx Studio",
            start_sec=round(cur_t, 3),
            duration_sec=round(max(1.2, final_dur - cur_t), 3),
            asset_id=logos[0].asset_id if logos else None,
            asset_path=logo_path,
            asset_kind="logo" if logo_path else "brand-card",
            camera_motion="ken-burns-out",
            motion_template="brand-sting-lockup",
            transition_in="cross-dissolve" if is_promo else "luma-flash-dissolve",
            vfx_profile=preset["motionStyle"]["vfxProfile"],
            sfx_cue="impact",
            use_blender=("3d" in prompt.lower() and "logo" in prompt.lower()),
            notes="Final animated brand/logo lockup",
        )
    )

    return CreativeBriefPlan(
        project_id=project_id or f"fc_{uuid.uuid4().hex[:8]}",
        prompt=prompt,
        preset_id=preset["id"],
        target_audience="Creators, technical builders, and social/event audiences",
        visual_direction=visual_dir,
        narrative_arc=[s.role for s in scenes],
        target_duration_sec=round(sum(s.duration_sec for s in scenes), 3),
        aspect_ratio=final_ar,  # type: ignore[arg-type]
        resolution=final_res,  # type: ignore[arg-type]
        fps=final_fps,  # type: ignore[arg-type]
        language=final_lang,
        color_preset=final_color,
        brand_name=brand_name,
        logo_path=logo_path,
        palette=out_palette,
        typography=out_typography,
        scenes=scenes,
    )
