"""Part 14: FilmCraft Persistent Production Memory.

Stores local user-approved preferences, transitions, fonts, brand colors, narrator settings,
project settings, and past feedback locally without claiming AI model retraining.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

MEMORY_PATH = ROOT_DIR / "projects" / "production_memory.json"


def _default_memory() -> dict[str, Any]:
    return {
        "schema_version": "2.0",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "preferred_transitions": ["cross-dissolve", "whip-pan-blur"],
        "preferred_fonts": {"heading": "Space Grotesk", "body": "Inter"},
        "brand_colors": {"primary": "#FF5E1A", "secondary": "#38BDF8", "accent": "#FFD60A"},
        "preferred_narrator": {"provider": "kokoro", "voice": "af_heart", "language": "en", "speed": 1.0},
        "common_durations_sec": [15, 30, 45, 60],
        "successful_templates": [],
        "user_feedback": [],
        "known_editing_errors": [],
        "project_history_summary": [],
    }


def load_production_memory() -> dict[str, Any]:
    if not MEMORY_PATH.exists():
        mem = _default_memory()
        save_production_memory(mem)
        return mem
    try:
        return json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
    except Exception:
        return _default_memory()


def save_production_memory(memory: dict[str, Any]) -> Path:
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    memory["updated_at"] = datetime.now(timezone.utc).isoformat()
    MEMORY_PATH.write_text(json.dumps(memory, indent=2), encoding="utf-8")
    return MEMORY_PATH


def record_project_outcome(
    project_id: str,
    preset_id: str,
    duration_sec: float,
    brand_colors: dict[str, str] | None = None,
    qa_passed: bool = True,
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    """Persist approved local project preferences and QA feedback for future runs."""
    mem = load_production_memory()
    if brand_colors:
        mem["brand_colors"].update({k: v for k, v in brand_colors.items() if k in {"primary", "secondary", "accent"}})
    mem["project_history_summary"].append(
        {
            "project_id": project_id,
            "preset_id": preset_id,
            "duration_sec": duration_sec,
            "qa_passed": qa_passed,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    mem["project_history_summary"] = mem["project_history_summary"][-50:]
    if qa_passed and preset_id not in mem["successful_templates"]:
        mem["successful_templates"].append(preset_id)
    if warnings:
        for w in warnings[:5]:
            if w not in mem["known_editing_errors"]:
                mem["known_editing_errors"].append(w)
    save_production_memory(mem)
    return mem


def add_user_feedback(note: str, approved: bool = True, preferences: dict[str, Any] | None = None) -> dict[str, Any]:
    mem = load_production_memory()
    mem["user_feedback"].append(
        {
            "note": note,
            "approved": approved,
            "preferences": preferences or {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    if approved and preferences:
        if "narrator" in preferences:
            mem["preferred_narrator"].update(preferences["narrator"])
        if "brand_colors" in preferences:
            mem["brand_colors"].update(preferences["brand_colors"])
        if "transitions" in preferences:
            mem["preferred_transitions"] = list(preferences["transitions"])
    save_production_memory(mem)
    return mem
