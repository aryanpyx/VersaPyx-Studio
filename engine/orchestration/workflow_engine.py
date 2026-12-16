"""DAG & Pipeline Workflow Execution Engine for VersaPyx Studio."""
from __future__ import annotations

import re
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from engine.db import (
    get_skill_db,
    get_workflow,
    is_job_cancelled,
    is_skill_enabled,
    log_execution,
)
from engine.hardware import detect_hardware
from engine.orchestration.skill_exec import execute_skill
from engine.security import audit_skill_markdown


ROOT_DIR = Path(__file__).resolve().parents[2]
_VAR_RE = re.compile(r"\$\{([a-zA-Z0-9_.-]+)\}")


def _resolve_templates(value: Any, context: dict[str, Any]) -> Any:
    if isinstance(value, str):
        full_m = _VAR_RE.fullmatch(value)
        if full_m:
            path = full_m.group(1).split(".")
            cur: Any = context
            for part in path:
                if isinstance(cur, dict) and part in cur:
                    cur = cur[part]
                else:
                    return value
            return cur

        def _sub(match: re.Match[str]) -> str:
            path = match.group(1).split(".")
            cur: Any = context
            for part in path:
                if isinstance(cur, dict) and part in cur:
                    cur = cur[part]
                else:
                    return match.group(0)
            return str(cur)

        return _VAR_RE.sub(_sub, value)
    if isinstance(value, dict):
        return {k: _resolve_templates(v, context) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_templates(v, context) for v in value]
    return value


def run_skill_guarded(
    skill_id: str,
    params: dict[str, Any] | None = None,
    *,
    job_id: str | None = None,
    project_id: str | None = None,
    correlation_id: str | None = None,
) -> dict[str, Any]:
    """Execute a skill after verifying enablement & SKILL.md safety, logging to SQLite."""
    t0 = time.perf_counter()
    corr = correlation_id or job_id or f"sk_{uuid.uuid4().hex[:8]}"
    p = dict(params or {})

    if not is_skill_enabled(skill_id):
        dur = (time.perf_counter() - t0) * 1000.0
        err = f"Skill '{skill_id}' is disabled."
        log_execution(
            corr,
            "skill",
            skill_id,
            "execute",
            "disabled",
            duration_ms=dur,
            input_summary={"project_id": project_id, "keys": sorted(p.keys())},
            error=err,
        )
        return {"skill": skill_id, "status": "disabled", "ok": False, "error": err}

    meta = get_skill_db(skill_id)
    if meta and meta.get("skill_path"):
        md_path = ROOT_DIR / str(meta["skill_path"])
        if md_path.is_file():
            audit = audit_skill_markdown(md_path)
            if not audit.get("safe_doc", True):
                log_execution(
                    corr,
                    "skill",
                    skill_id,
                    "safety_audit",
                    "warning",
                    duration_ms=(time.perf_counter() - t0) * 1000.0,
                    output_summary={"safety_warnings": audit.get("warnings", [])},
                )

    try:
        res = execute_skill(skill_id, p)
        dur = (time.perf_counter() - t0) * 1000.0
        log_execution(
            corr,
            "skill",
            skill_id,
            "execute",
            "completed",
            duration_ms=dur,
            input_summary={"project_id": project_id, "keys": sorted(p.keys())},
            output_summary={"status": res.get("status", "ok")},
        )
        return res
    except Exception as exc:
        dur = (time.perf_counter() - t0) * 1000.0
        log_execution(
            corr,
            "skill",
            skill_id,
            "execute",
            "failed",
            duration_ms=dur,
            input_summary={"project_id": project_id, "keys": sorted(p.keys())},
            error=str(exc),
        )
        raise


def execute_workflow(
    workflow_spec_or_id: str | dict[str, Any],
    *,
    inputs: dict[str, Any] | None = None,
    job_id: str | None = None,
    project_id: str | None = None,
) -> dict[str, Any]:
    """Execute a sequential, parallel, or DAG workflow cleanly with dependency resolution."""
    t_start = time.perf_counter()
    corr = job_id or f"wf_{uuid.uuid4().hex[:8]}"
    if isinstance(workflow_spec_or_id, str):
        wf = get_workflow(workflow_spec_or_id)
        if not wf:
            raise ValueError(f"Workflow '{workflow_spec_or_id}' not found.")
        wf_id = str(wf.get("workflow_id") or workflow_spec_or_id)
        wf_name = str(wf.get("name") or wf_id)
        steps = list(wf.get("steps") or [])
        mode = str(wf.get("mode") or (steps[0].get("mode") if steps and isinstance(steps[0], dict) and steps[0].get("mode") else "sequential"))
    else:
        wf_id = str(workflow_spec_or_id.get("workflow_id") or workflow_spec_or_id.get("id") or "adhoc")
        wf_name = str(workflow_spec_or_id.get("name") or wf_id)
        steps = list(workflow_spec_or_id.get("steps") or [])
        mode = str(workflow_spec_or_id.get("mode") or "sequential")

    if not steps:
        return {"workflow_id": wf_id, "name": wf_name, "mode": mode, "status": "completed", "steps": {}, "order": [], "duration_ms": 0.0}

    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for idx, raw in enumerate(steps):
        sid = str(raw.get("id") or f"step_{idx+1}")
        if sid in seen_ids:
            raise ValueError(f"Duplicate workflow step id: {sid}")
        seen_ids.add(sid)
        deps = [str(d) for d in (raw.get("depends_on") or [])]
        normalized.append({
            "id": sid,
            "skill_id": str(raw["skill_id"]),
            "params": dict(raw.get("params") or {}),
            "depends_on": deps,
            "continue_on_error": bool(raw.get("continue_on_error", False)),
        })

    if mode == "sequential":
        for i in range(1, len(normalized)):
            if not normalized[i]["depends_on"]:
                normalized[i]["depends_on"] = [normalized[i - 1]["id"]]

    for step in normalized:
        for dep in step["depends_on"]:
            if dep not in seen_ids:
                raise ValueError(f"Step '{step['id']}' depends on unknown step '{dep}'.")

    hw = detect_hardware()
    max_workers = max(1, min(int(hw.recommended_concurrency), len(normalized)))

    context: dict[str, Any] = {"inputs": dict(inputs or {}), "project_id": project_id or ""}
    results: dict[str, Any] = {}
    execution_order: list[str] = []
    pending = {s["id"]: s for s in normalized}
    failed = False

    while pending:
        if job_id and is_job_cancelled(job_id):
            return {
                "workflow_id": wf_id,
                "name": wf_name,
                "mode": mode,
                "status": "cancelled",
                "steps": results,
                "order": execution_order,
                "duration_ms": round((time.perf_counter() - t_start) * 1000.0, 2),
            }

        ready = [s for s in pending.values() if all(d in results for d in s["depends_on"])]
        if not ready:
            raise ValueError(f"Cyclic or unsatisfiable dependencies in workflow '{wf_id}': {list(pending.keys())}")

        def _run_one(step_def: dict[str, Any]) -> tuple[str, dict[str, Any], str | None]:
            resolved_params = _resolve_templates(step_def["params"], context)
            if isinstance(resolved_params, dict) and project_id and "project_id" not in resolved_params:
                resolved_params["project_id"] = project_id
            try:
                out = run_skill_guarded(
                    step_def["skill_id"],
                    resolved_params,
                    job_id=job_id,
                    project_id=project_id,
                    correlation_id=corr,
                )
                return step_def["id"], out, None
            except Exception as exc:
                return step_def["id"], {"skill": step_def["skill_id"], "status": "failed", "error": str(exc)}, str(exc)

        batch_outputs: list[tuple[str, dict[str, Any], str | None]] = []
        if len(ready) == 1 or max_workers == 1:
            for item in ready:
                batch_outputs.append(_run_one(item))
        else:
            with ThreadPoolExecutor(max_workers=min(max_workers, len(ready))) as pool:
                batch_outputs = list(pool.map(_run_one, ready))

        for sid, out, err in batch_outputs:
            results[sid] = out
            context[sid] = out
            execution_order.append(sid)
            step_meta = pending.pop(sid)
            if (err is not None or out.get("status") == "disabled") and not step_meta["continue_on_error"]:
                failed = True

        if failed:
            break

    dur_ms = round((time.perf_counter() - t_start) * 1000.0, 2)
    final_status = "failed" if failed else "completed"
    log_execution(
        corr,
        "workflow",
        wf_id,
        "execute",
        final_status,
        duration_ms=dur_ms,
        input_summary={"mode": mode, "step_count": len(normalized)},
        output_summary={"steps_run": len(execution_order)},
    )
    return {
        "workflow_id": wf_id,
        "name": wf_name,
        "mode": mode,
        "status": final_status,
        "steps": results,
        "order": execution_order,
        "duration_ms": dur_ms,
    }
