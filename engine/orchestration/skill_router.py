"""Dynamic Skill Router loading SKILL_REGISTRY.json and choosing skills per project."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engine.hardware import HardwareProfile, ROOT_DIR, detect_hardware

SKILL_REGISTRY_PATH = ROOT_DIR / "SKILL_REGISTRY.json"


def load_skill_registry() -> dict[str, Any]:
    if not SKILL_REGISTRY_PATH.exists():
        return {"skills": [], "count": 0}
    return json.loads(SKILL_REGISTRY_PATH.read_text(encoding="utf-8"))


def select_skills_for_brief(
    prompt: str,
    duration_sec: float = 30.0,
    has_speech: bool = False,
    has_reference: bool = False,
    hw: HardwareProfile | None = None,
) -> list[str]:
    """Dynamically route only the skills needed for the current brief and hardware profile."""
    hw = hw or detect_hardware()
    low = prompt.lower()

    selected = [
        "filmcraft-master-director",
        "filmcraft-creative-brief-analysis",
        "filmcraft-storyboard-generation",
        "filmcraft-media-ingestion",
        "filmcraft-footage-quality-ranking",
        "filmcraft-intelligent-rough-cut",
        "filmcraft-colour-management",
        "filmcraft-loudness-mastering",
        "filmcraft-visual-quality-inspection",
        "filmcraft-audio-quality-inspection",
        "filmcraft-master-export",
    ]

    if duration_sec >= 600:
        selected.extend([
            "filmcraft-long-form-director",
            "filmcraft-chapter-generation",
            "filmcraft-chunk-based-rendering",
            "filmcraft-checkpoint-recovery",
            "filmcraft-context-memory",
        ])
    if has_reference or "reference" in low:
        selected.append("filmcraft-reference-style-analysis")
    if has_speech or any(k in low for k in ["voice", "narrat", "hindi", "hinglish", "caption", "subtitle", "srt", "framecap", "interview", "podcast"]):
        selected.extend([
            "filmcraft-word-level-captions",
            "filmcraft-animated-subtitles",
            "filmcraft-audio-ducking",
        ])
        if any(k in low for k in ["framecap", "caption studio", "subtitle editor", "edit captions", "srt"]):
            selected.append("framecap")
        if any(k in low for k in ["hindi", "hinglish"]):
            selected.append("filmcraft-hinglish-narration" if "hinglish" in low else "filmcraft-hindi-voice-generation")
        if any(k in low for k in ["zonos", "zonos3", "voice clone", "speech edit"]):
            selected.append("zonos3-mini")
    if any(k in low for k in ["title", "typography", "logo", "launch", "aftermovie", "explainer", "saas"]):
        selected.extend(["filmcraft-kinetic-typography", "filmcraft-lower-third-design", "filmcraft-logo-animation"])
    import re
    def _has(term: str) -> bool:
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", low))

    if any(_has(k) for k in ["unslop", "product", "site", "website", "saas", "landing", "promo", "dashboard", "ui", "redesign"]):
        selected.extend(["unslop", "filmcraft-ui-animation"])
    if any(k in low for k in ["lemo", "opuscar", "procedural film", "ink wash", "blueprint", "whiteboard", "chalkboard", "risograph", "ukiyo", "pixel rpg", "diorama"]):
        selected.append("lemo-opuscar")
    if any(_has(k) for k in ["reel", "short", "9:16", "vertical", "1:1"]):
        selected.append("filmcraft-smart-reframing")
    if any(_has(k) for k in ["yt-dlp", "ytdlp", "download video", "download audio", "youtube", "youtu.be", "twitch", "bilibili", "kick", "fetch url"]):
        selected.append("yt-dlp")
    if any(_has(k) for k in ["youtube", "youtu.be", "livestream", "live stream", "clip", "autoclip", "opusclip", "insta", "shorts", "reels", "tiktok", "douyin", "twitch"]):
        selected.extend(["filmcraft-youtube-livestream-clipper", "youtube-clipper", "autoclip", "lxgic-clipper", "openshorts", "clipsai"])
    if any(k in low for k in ["postiz", "schedule", "crosspost", "social media", "publish"]):
        selected.append("postiz")
    if any(k in low for k in ["3d", "blender"]) and not hw.low_memory_mode:
        selected.append("filmcraft-blender")
    if hw.nvenc_h264:
        selected.append("filmcraft-gpu-rendering")
    else:
        selected.append("filmcraft-cpu-rendering")

    return list(dict.fromkeys(selected))
