"""AI Orchestration Engine for VersaPyx Studio.

Maps natural-language instructions to enabled workspace skills, constructs DAG
execution plans with hardware budget estimates, asks clarifying questions when
required inputs are missing, and gates sensitive/external/destructive actions
behind explicit user approval records in SQLite.
"""
from __future__ import annotations

import re
import time
import uuid
from typing import Any

from engine.db import (
    create_approval,
    get_approval,
    get_project,
    list_assets_db,
    list_skills_db,
    log_execution,
)
from engine.hardware import detect_hardware, estimate_render_budget
from engine.orchestration.skill_router import select_skills_for_brief
from engine.orchestration.workflow_engine import execute_workflow


_URL_RE = re.compile(r"https?://[^\s<>'\"]+", re.IGNORECASE)


def _has_word(text: str, word: str) -> bool:
    return bool(re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", text))


def analyze_instruction(
    instruction: str,
    *,
    project_id: str | None = None,
    inputs: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyze a natural-language request into an actionable, safety-gated plan."""
    text = (instruction or "").strip()
    low = text.lower()
    in_map = dict(inputs or {})
    hw = detect_hardware()

    selected = select_skills_for_brief(text)
    enabled_skills = {s["id"]: s for s in list_skills_db() if s.get("enabled", True)}
    active_skills = [sid for sid in selected if sid in enabled_skills]
    skipped_disabled = [sid for sid in selected if sid not in enabled_skills]

    clarifications: list[str] = []
    urls_in_text = _URL_RE.findall(text)
    provided_url = str(in_map.get("url") or (urls_in_text[0] if urls_in_text else "")).strip()

    needs_url = any(_has_word(low, k) for k in ["yt-dlp", "youtube", "youtu.be", "twitch", "bilibili", "kick", "download video", "livestream"])
    if needs_url and not provided_url:
        clarifications.append("Please provide a source HTTP/YouTube/stream URL in `url` or inside your instruction.")

    proj_assets = list_assets_db(limit=50)
    proj_meta = get_project(project_id) if project_id else None
    wants_local_edit = any(_has_word(low, k) for k in ["render", "cut", "edit", "export", "grade", "clip"]) and not needs_url
    if wants_local_edit and project_id and not proj_assets and not in_map.get("input_path"):
        clarifications.append(f"Project '{project_id}' has no indexed assets yet. Upload or specify `input_path` before rendering.")

    approval_reasons: list[str] = []
    if any(_has_word(low, k) for k in ["postiz", "publish", "schedule post", "cross-post", "upload post", "tiktok", "instagram"]) and (
        "post" in low or "publish" in low or "postiz" in low or "schedule" in low
    ):
        approval_reasons.append("Publishing or scheduling content externally via Postiz requires explicit operator approval.")
    if any(_has_word(low, k) for k in ["delete", "remove all", "purge", "overwrite", "clear cache"]):
        approval_reasons.append("Destructive workspace mutation requires explicit approval.")
    if any(_has_word(low, k) for k in ["elevenlabs", "openai tts", "cartesia", "paid api", "cloud api"]):
        approval_reasons.append("Paid cloud API usage requires explicit user spend authorization.")

    steps: list[dict[str, Any]] = []
    prev_step: str | None = None
    for idx, sid in enumerate(active_skills[:8], start=1):
        step_id = f"step_{idx}_{sid.replace('-', '_')}"
        step_params: dict[str, Any] = {
            "prompt": text,
            "project_id": project_id or "",
            "preset": str(in_map.get("preset") or (proj_meta or {}).get("preset") or "auto"),
            "aspect": str(in_map.get("aspect") or (proj_meta or {}).get("aspect") or "16:9"),
        }
        if provided_url:
            step_params["url"] = provided_url
        if in_map.get("input_path"):
            step_params["input_path"] = in_map["input_path"]
        elif proj_assets:
            step_params["input_path"] = proj_assets[0]["path"]
        if sid == "postiz":
            step_params["action"] = "status"
        steps.append({
            "id": step_id,
            "skill_id": sid,
            "params": step_params,
            "depends_on": [prev_step] if prev_step else [],
            "continue_on_error": True,
        })
        prev_step = step_id

    est_duration = float(in_map.get("duration_sec") or 60.0)
    budget = estimate_render_budget(est_duration, str(in_map.get("resolution") or "1080p"), hw)

    return {
        "instruction": text,
        "project_id": project_id,
        "selected_skills": active_skills,
        "skipped_disabled_skills": skipped_disabled,
        "needs_clarification": len(clarifications) > 0,
        "questions": clarifications,
        "requires_approval": len(approval_reasons) > 0,
        "approval_reasons": approval_reasons,
        "hardware_budget": budget,
        "workflow_plan": {
            "workflow_id": "orchestrator_plan",
            "name": f"AI Plan: {text[:48]}",
            "mode": "dag",
            "steps": steps,
        },
    }


def run_orchestration(
    instruction: str,
    *,
    project_id: str | None = None,
    inputs: dict[str, Any] | None = None,
    approval_id: str | None = None,
    execute: bool = True,
) -> dict[str, Any]:
    """Plan and optionally execute an AI-orchestrated multi-skill workflow."""
    t0 = time.perf_counter()
    corr = f"orch_{uuid.uuid4().hex[:8]}"
    analysis = analyze_instruction(instruction, project_id=project_id, inputs=inputs)

    if analysis["needs_clarification"]:
        return {
            "status": "needs_clarification",
            "questions": analysis["questions"],
            "analysis": analysis,
        }

    if analysis["requires_approval"]:
        approved = False
        if approval_id:
            rec = get_approval(approval_id)
            if rec and rec.get("status") == "approved":
                approved = True
        if not approved:
            pending = create_approval(
                action="ai_orchestration_sensitive",
                description="; ".join(analysis["approval_reasons"]),
                risk_level="high",
                payload={"instruction": instruction, "project_id": project_id, "skills": analysis["selected_skills"]},
            )
            return {
                "status": "awaiting_approval",
                "approval_id": pending["approval_id"],
                "approval_reasons": analysis["approval_reasons"],
                "analysis": analysis,
            }

    if not execute:
        return {"status": "planned", "analysis": analysis}

    wf_result = execute_workflow(
        analysis["workflow_plan"],
        inputs=inputs,
        project_id=project_id,
    )
    dur_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    log_execution(
        corr,
        "orchestrator",
        project_id or "workspace",
        "run",
        wf_result.get("status", "completed"),
        duration_ms=dur_ms,
        input_summary={"instruction": text[:160] if (text := instruction) else ""},
        output_summary={"skills": analysis["selected_skills"], "order": wf_result.get("order", [])},
    )
    return {
        "status": wf_result.get("status", "completed"),
        "analysis": analysis,
        "execution": wf_result,
        "duration_ms": dur_ms,
    }
