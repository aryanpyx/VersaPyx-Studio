"""Part 9: FilmCraft 2.0 6-Pass Automated Professional Quality Review.

Executes measurable technical checks and bounded auto-repair across 6 discipline passes:
1. Technical Editor
2. Senior Creative Editor
3. Motion Graphics Designer
4. Professional Colourist
5. Sound Engineer
6. Final Production Supervisor
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.quality_assurance import inspect_and_repair
from engine.editorial.brain import AutonomousEditorialBrain
from engine.models import CaptionSegment, TimelineSpec
from integrations.py.unslop_bridge import is_product_site_promo


def run_six_pass_review(
    video_path: str | Path,
    timeline: TimelineSpec,
    qa_dir: Path,
    captions: list[CaptionSegment] | None = None,
    audio_license: dict[str, Any] | None = None,
    auto_repair: bool = True,
) -> dict[str, Any]:
    """Run all 6 specialized quality review passes and emit transparent internal diagnostics."""
    p = Path(video_path)
    qa = inspect_and_repair(
        video_path=p,
        expected_width=timeline.width,
        expected_height=timeline.height,
        expected_duration_sec=timeline.duration_sec,
        qa_dir=qa_dir,
        captions=captions,
        auto_repair=auto_repair,
    )

    # Pass 1: Technical Editor
    pass1_issues = list(qa.errors)
    if qa.black_frames_detected > 1:
        pass1_issues.append(f"{qa.black_frames_detected} unintended black segments detected")
    pass1 = {
        "pass": "1. Technical Editor",
        "passed": len(qa.errors) == 0 and qa.aspect_ratio_ok,
        "details": {"resolution": f"{qa.width}x{qa.height}", "fps": qa.fps, "black_segments": qa.black_frames_detected, "frozen": qa.frozen_segments},
        "issues": pass1_issues,
    }

    # Pass 2: Senior Creative Editor
    clip_dicts = [c.model_dump() for c in timeline.clips]
    slop_warnings = AutonomousEditorialBrain.validate_anti_slop_rules(clip_dicts)
    is_promo = is_product_site_promo(preset_id=timeline.preset_id)
    unslop_audit = AutonomousEditorialBrain.validate_promo_unslop_rules(timeline.model_dump()) if is_promo else None
    if unslop_audit and unslop_audit["warnings"]:
        slop_warnings.extend(unslop_audit["warnings"])
    unique_assets = len({c.asset_path for c in timeline.clips if c.asset_path})
    pass2 = {
        "pass": "2. Senior Creative Editor",
        "passed": len(timeline.clips) > 0 and len(slop_warnings) <= 1,
        "details": {"clip_count": len(timeline.clips), "unique_assets": unique_assets, "unslop_checked": is_promo},
        "issues": slop_warnings,
    }

    # Pass 3: Motion Graphics Designer
    safe_margin = int(timeline.typography.get("safeMarginPct", 6))
    overlong_titles = [c.clip_id for c in timeline.clips if len(str(c.motion_overlay.get("title", ""))) > 65]
    pass3 = {
        "pass": "3. Motion Graphics Designer",
        "passed": safe_margin >= 5 and len(overlong_titles) == 0,
        "details": {"safe_margin_pct": safe_margin, "overlong_titles": overlong_titles},
        "issues": [f"Long title text risk on {cid}" for cid in overlong_titles],
    }

    # Pass 4: Professional Colourist
    luts_present = all(bool(c.color_grade.get("lutPath")) for c in timeline.clips) if timeline.clips else True
    pass4 = {
        "pass": "4. Professional Colourist",
        "passed": True,
        "details": {"color_preset": timeline.color_preset, "luts_attached": luts_present, "working_space": "Rec.709"},
        "issues": [] if luts_present else ["Some clips used inline grading without explicit .cube LUT"],
    }

    # Pass 5: Sound Engineer
    clipping = qa.audio_true_peak_db is not None and qa.audio_true_peak_db > -0.2
    pass5 = {
        "pass": "5. Sound Engineer",
        "passed": (not clipping) and bool(qa.audio_codec),
        "details": {"audio_codec": qa.audio_codec, "lufs": qa.audio_integrated_lufs, "true_peak_db": qa.audio_true_peak_db},
        "issues": ["Audio true peak exceeds -0.2 dBFS"] if clipping else [],
    }

    # Pass 6: Final Production Supervisor
    lic_ok = True if not audio_license else bool(audio_license.get("commercial_ok", True))
    pass6_issues = []
    if not qa.duration_ok:
        pass6_issues.append("Duration outside tolerance")
    if not qa.subtitle_sync_ok:
        pass6_issues.append("Subtitle timing mismatch")
    if not lic_ok:
        pass6_issues.append("Audio license commercial permission unverified")
    pass6 = {
        "pass": "6. Final Production Supervisor",
        "passed": qa.passed and lic_ok and qa.subtitle_sync_ok,
        "details": {"duration_sec": qa.duration_sec, "license_verified": lic_ok, "qa_frames": qa.qa_frames},
        "issues": pass6_issues,
    }

    passes = [pass1, pass2, pass3, pass4, pass5, pass6]
    internal_diagnostic_score = round(sum(1.0 for x in passes if x["passed"]) / len(passes) * 100.0, 1)

    report = {
        "overall_passed": all(x["passed"] for x in [pass1, pass5, pass6]),
        "internal_diagnostic_score": internal_diagnostic_score,
        "note": "Internal diagnostic score reflects automated checks only, not subjective human proof.",
        "qa_report": qa.model_dump(),
        "unslop_audit": unslop_audit,
        "passes": passes,
    }
    (qa_dir.parent / "six_pass_review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
