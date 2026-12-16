"""Thread-safe SQLite WAL persistence layer for projects, assets, skills, workflows, jobs, logs & settings."""
from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR
from engine.security import mask_secret, protect_secret, unprotect_secret

DB_PATH = ROOT_DIR / "data" / "versapyx.db"
_DB_LOCK = threading.RLock()
_INITIALIZED = False


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_conn(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    preset_id TEXT DEFAULT 'auto',
    status TEXT DEFAULT 'ready',
    aspect_ratio TEXT DEFAULT '16:9',
    resolution TEXT DEFAULT '1080p',
    fps INTEGER DEFAULT 30,
    duration_sec REAL DEFAULT 30.0,
    color_preset TEXT DEFAULT 'clean-commercial',
    timeline_json TEXT,
    six_pass_review_json TEXT,
    is_active INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY,
    path TEXT UNIQUE NOT NULL,
    filename TEXT NOT NULL,
    kind TEXT NOT NULL,
    orientation TEXT DEFAULT 'unknown',
    width INTEGER DEFAULT 0,
    height INTEGER DEFAULT 0,
    duration_sec REAL DEFAULT 0.0,
    fps REAL DEFAULT 30.0,
    codec TEXT DEFAULT '',
    quality_score REAL DEFAULT 0.5,
    device TEXT DEFAULT 'unknown',
    metadata_json TEXT,
    cache_mtime_ns INTEGER DEFAULT 0,
    cache_size INTEGER DEFAULT 0,
    indexed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS skills (
    skill_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    category TEXT NOT NULL,
    version TEXT DEFAULT '2.0.0',
    origin TEXT DEFAULT 'filmcraft-2.0',
    enabled INTEGER DEFAULT 1,
    input_schema_json TEXT,
    output_schema_json TEXT,
    dependencies_json TEXT,
    execution_method TEXT DEFAULT 'python',
    config_options_json TEXT,
    required_permissions_json TEXT,
    resource_requirements_json TEXT,
    safety_status TEXT DEFAULT 'verified',
    status TEXT DEFAULT 'functional',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workflows (
    workflow_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    steps_json TEXT NOT NULL,
    is_template INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    project_id TEXT,
    job_type TEXT DEFAULT 'render',
    status TEXT NOT NULL,
    progress INTEGER DEFAULT 0,
    message TEXT DEFAULT '',
    cancelled INTEGER DEFAULT 0,
    priority INTEGER DEFAULT 5,
    payload_json TEXT,
    result_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS execution_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    correlation_id TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    status TEXT NOT NULL,
    duration_ms REAL DEFAULT 0.0,
    input_summary_json TEXT,
    output_summary_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS preferences (
    key TEXT PRIMARY KEY,
    value_json TEXT NOT NULL,
    is_secret INTEGER DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS outputs (
    output_id TEXT PRIMARY KEY,
    project_id TEXT,
    job_id TEXT,
    format TEXT NOT NULL,
    file_path TEXT NOT NULL,
    size_bytes INTEGER DEFAULT 0,
    duration_sec REAL DEFAULT 0.0,
    resolution TEXT DEFAULT '1080p',
    qa_passed INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approvals (
    approval_id TEXT PRIMARY KEY,
    action TEXT NOT NULL,
    description TEXT NOT NULL,
    risk_level TEXT DEFAULT 'medium',
    payload_json TEXT,
    status TEXT DEFAULT 'pending',
    created_at TEXT NOT NULL,
    resolved_at TEXT
);

CREATE TABLE IF NOT EXISTS cache_entries (
    cache_key TEXT PRIMARY KEY,
    namespace TEXT NOT NULL,
    value_json TEXT NOT NULL,
    mtime_ns INTEGER DEFAULT 0,
    size_bytes INTEGER DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_logs_entity ON execution_logs(entity_type, entity_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_outputs_project ON outputs(project_id, created_at DESC);
"""


def init_db(*, migrate: bool = True) -> None:
    """Create SQLite schema and optionally import legacy JSON projects, workflows, and skill metadata."""
    global _INITIALIZED
    with _DB_LOCK:
        with get_conn() as conn:
            conn.executescript(_SCHEMA_SQL)
            conn.commit()
        if migrate and not _INITIALIZED:
            _INITIALIZED = True
            migrate_legacy_state()


def _ensure_init() -> None:
    if not _INITIALIZED:
        init_db(migrate=True)


def _seed_default_workflows(conn: sqlite3.Connection) -> None:
    now = _now()
    builtin_workflows = [
        {
            "workflow_id": "wf_saas_unslop_promo",
            "name": "UI Polish + SaaS Promo Pipeline",
            "description": "Audit HTML quality via Unslop, compute resource budget, and verify hardware profile.",
            "steps": [
                {"id": "step_hw", "skill_id": "filmcraft-resource-budgeting", "mode": "sequential", "params": {"duration_sec": 30, "resolution": "1080p"}},
                {"id": "step_unslop", "skill_id": "unslop", "mode": "sequential", "depends_on": ["step_hw"], "params": {"action": "audit", "html": "<main><h1>Launch Demo</h1></main>"}},
            ],
            "is_template": 1,
        },
        {
            "workflow_id": "wf_shorts_acquisition_pipeline",
            "name": "Livestream Acquisition & Highlight Readiness",
            "description": "Probe yt-dlp and AutoClip readiness + evaluate media analysis capacity in parallel.",
            "steps": [
                {"id": "step_yt", "skill_id": "yt-dlp", "mode": "parallel", "params": {"action": "probe"}},
                {"id": "step_ac", "skill_id": "autoclip", "mode": "parallel", "params": {"action": "catalog"}},
            ],
            "is_template": 1,
        },
        {
            "workflow_id": "wf_multilingual_voice_check",
            "name": "Multilingual Voice & Caption Toolchain Check",
            "description": "Verify ZONOS3-Mini Rust normalizer, Framecap studio sync, and pronunciation controls.",
            "steps": [
                {"id": "step_fc", "skill_id": "framecap", "mode": "parallel", "params": {"action": "status"}},
                {"id": "step_zn", "skill_id": "zonos3-mini", "mode": "parallel", "params": {"action": "probe"}},
            ],
            "is_template": 1,
        },
    ]
    for wf in builtin_workflows:
        conn.execute(
            """
            INSERT OR IGNORE INTO workflows (workflow_id, name, description, steps_json, is_template, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (wf["workflow_id"], wf["name"], wf["description"], json.dumps(wf["steps"]), wf["is_template"], now, now),
        )


def migrate_legacy_state() -> None:
    """Safely backfill SQLite from existing JSON files without mutating original media."""
    projects_dir = ROOT_DIR / "projects"
    active_file = projects_dir / "_active_project.json"
    active_pid: str | None = None
    if active_file.is_file():
        try:
            active_pid = json.loads(active_file.read_text(encoding="utf-8")).get("project_id")
        except Exception:
            active_pid = None

    with _DB_LOCK, get_conn() as conn:
        if projects_dir.is_dir():
            for pdir in projects_dir.iterdir():
                if not pdir.is_dir() or pdir.name.startswith(("_", ".")):
                    continue
                tl_path = pdir / "timeline.json"
                pr_path = pdir / "project.json"
                rev_path = pdir / "six_pass_review.json"
                if not tl_path.is_file() and not pr_path.is_file():
                    continue
                try:
                    tl = json.loads(tl_path.read_text(encoding="utf-8")) if tl_path.is_file() else {}
                    pr = json.loads(pr_path.read_text(encoding="utf-8")) if pr_path.is_file() else {}
                    rev = json.loads(rev_path.read_text(encoding="utf-8")) if rev_path.is_file() else None
                    pid = pdir.name
                    now = _now()
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO projects (
                            id, name, preset_id, status, aspect_ratio, resolution, fps, duration_sec,
                            color_preset, timeline_json, six_pass_review_json, is_active, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            pid,
                            str(pr.get("prompt") or tl.get("project_id") or pid)[:120],
                            str(pr.get("preset_id") or tl.get("preset_id") or "auto"),
                            "completed" if pr.get("output_path") else "draft",
                            str(tl.get("aspect_ratio") or pr.get("aspect_ratio") or "16:9"),
                            str(pr.get("resolution") or "1080p"),
                            int(tl.get("fps") or pr.get("fps") or 30),
                            float(tl.get("duration_sec") or pr.get("duration_sec") or 30.0),
                            str(tl.get("color_preset") or "clean-commercial"),
                            json.dumps(tl) if tl else None,
                            json.dumps(rev) if rev else None,
                            1 if pid == active_pid else 0,
                            str(pr.get("created_at") or now),
                            now,
                        ),
                    )
                    out_path = pr.get("output_path")
                    if out_path:
                        op = Path(str(out_path))
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO outputs (
                                output_id, project_id, job_id, format, file_path, size_bytes, duration_sec, resolution, qa_passed, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                f"out_{pid}",
                                pid,
                                None,
                                op.suffix.lstrip(".") or "mp4",
                                str(op),
                                int(op.stat().st_size) if op.is_file() else 0,
                                float(pr.get("duration_sec") or tl.get("duration_sec") or 0.0),
                                str(pr.get("resolution") or "1080p"),
                                1 if (pr.get("qa") or {}).get("passed", True) else 0,
                                str(pr.get("created_at") or now),
                            ),
                        )
                except Exception:
                    continue

        reg_path = ROOT_DIR / "SKILL_REGISTRY.json"
        if reg_path.is_file():
            try:
                reg = json.loads(reg_path.read_text(encoding="utf-8"))
                sync_skills_to_db(reg.get("skills", []), _conn=conn)
            except Exception:
                pass

        _seed_default_workflows(conn)
        conn.commit()


# ── Projects ──────────────────────────────────────────────────────────────────

def upsert_project(
    project_id: str,
    *,
    name: str | None = None,
    preset_id: str = "auto",
    status: str = "ready",
    aspect_ratio: str = "16:9",
    resolution: str = "1080p",
    fps: int = 30,
    duration_sec: float = 30.0,
    color_preset: str = "clean-commercial",
    timeline: dict[str, Any] | None = None,
    six_pass_review: dict[str, Any] | None = None,
    is_active: bool | None = None,
) -> None:
    _ensure_init()
    now = _now()
    with _DB_LOCK, get_conn() as conn:
        existing = conn.execute("SELECT id, created_at, is_active FROM projects WHERE id = ?", (project_id,)).fetchone()
        created = str(existing["created_at"]) if existing else now
        active_val = (1 if is_active else 0) if is_active is not None else (int(existing["is_active"]) if existing else 0)
        if is_active:
            conn.execute("UPDATE projects SET is_active = 0")
        conn.execute(
            """
            INSERT INTO projects (
                id, name, preset_id, status, aspect_ratio, resolution, fps, duration_sec,
                color_preset, timeline_json, six_pass_review_json, is_active, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=COALESCE(excluded.name, projects.name),
                preset_id=excluded.preset_id,
                status=excluded.status,
                aspect_ratio=excluded.aspect_ratio,
                resolution=excluded.resolution,
                fps=excluded.fps,
                duration_sec=excluded.duration_sec,
                color_preset=excluded.color_preset,
                timeline_json=COALESCE(excluded.timeline_json, projects.timeline_json),
                six_pass_review_json=COALESCE(excluded.six_pass_review_json, projects.six_pass_review_json),
                is_active=excluded.is_active,
                updated_at=excluded.updated_at
            """,
            (
                project_id,
                (name or project_id)[:140],
                preset_id,
                status,
                aspect_ratio,
                resolution,
                int(fps),
                float(duration_sec),
                color_preset,
                json.dumps(timeline) if timeline is not None else None,
                json.dumps(six_pass_review) if six_pass_review is not None else None,
                active_val,
                created,
                now,
            ),
        )
        conn.commit()


def set_active_project_db(project_id: str) -> None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        conn.execute("UPDATE projects SET is_active = 0")
        conn.execute("UPDATE projects SET is_active = 1, updated_at = ? WHERE id = ?", (_now(), project_id))
        conn.commit()


def get_active_project_db() -> str | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        row = conn.execute("SELECT id FROM projects WHERE is_active = 1 ORDER BY updated_at DESC LIMIT 1").fetchone()
        return str(row["id"]) if row else None


def get_project(project_id: str) -> dict[str, Any] | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["timeline"] = json.loads(d.pop("timeline_json") or "null")
        d["six_pass_review"] = json.loads(d.pop("six_pass_review_json") or "null")
        return d


def list_projects_db(limit: int = 50) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, preset_id, status, aspect_ratio, resolution, fps, duration_sec, color_preset, is_active, created_at, updated_at FROM projects ORDER BY updated_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


# ── Skills ────────────────────────────────────────────────────────────────────

def sync_skills_to_db(skills: list[dict[str, Any]], *, _conn: sqlite3.Connection | None = None) -> None:
    now = _now()

    def _run(conn: sqlite3.Connection) -> None:
        for s in skills:
            sid = str(s.get("id") or s.get("skill_id") or "").strip()
            if not sid:
                continue
            conn.execute(
                """
                INSERT INTO skills (
                    skill_id, name, description, category, version, origin, enabled,
                    input_schema_json, output_schema_json, dependencies_json, execution_method,
                    config_options_json, required_permissions_json, resource_requirements_json,
                    safety_status, status, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(skill_id) DO UPDATE SET
                    name=excluded.name,
                    description=excluded.description,
                    category=excluded.category,
                    version=excluded.version,
                    origin=excluded.origin,
                    input_schema_json=excluded.input_schema_json,
                    output_schema_json=excluded.output_schema_json,
                    dependencies_json=excluded.dependencies_json,
                    execution_method=excluded.execution_method,
                    config_options_json=excluded.config_options_json,
                    required_permissions_json=excluded.required_permissions_json,
                    resource_requirements_json=excluded.resource_requirements_json,
                    safety_status=excluded.safety_status,
                    status=excluded.status,
                    updated_at=excluded.updated_at
                """,
                (
                    sid,
                    str(s.get("name") or sid),
                    str(s.get("description") or ""),
                    str(s.get("category") or "CORE"),
                    str(s.get("version") or "2.0.0"),
                    str(s.get("origin") or "filmcraft-2.0"),
                    json.dumps(s.get("input_schema") or {}),
                    json.dumps(s.get("output_schema") or {}),
                    json.dumps(s.get("dependencies") or []),
                    str(s.get("execution_method") or "python"),
                    json.dumps(s.get("config_options") or {}),
                    json.dumps(s.get("required_permissions") or []),
                    json.dumps(s.get("resource_requirements") or {}),
                    str(s.get("safety_status") or "verified"),
                    str(s.get("status") or "functional"),
                    now,
                ),
            )

    if _conn is not None:
        _run(_conn)
        return

    with _DB_LOCK, get_conn() as conn:
        _run(conn)
        conn.commit()


def _row_to_skill(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    return {
        "id": d["skill_id"],
        "skill_id": d["skill_id"],
        "name": d["name"],
        "description": d["description"],
        "category": d["category"],
        "version": d["version"],
        "origin": d["origin"],
        "enabled": bool(d["enabled"]),
        "input_schema": json.loads(d["input_schema_json"] or "{}"),
        "output_schema": json.loads(d["output_schema_json"] or "{}"),
        "dependencies": json.loads(d["dependencies_json"] or "[]"),
        "execution_method": d["execution_method"],
        "config_options": json.loads(d["config_options_json"] or "{}"),
        "required_permissions": json.loads(d["required_permissions_json"] or "[]"),
        "resource_requirements": json.loads(d["resource_requirements_json"] or "{}"),
        "safety_status": d["safety_status"],
        "status": d["status"],
        "updated_at": d["updated_at"],
    }


def list_skills_db() -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute("SELECT * FROM skills ORDER BY category, skill_id").fetchall()
        return [_row_to_skill(r) for r in rows]


def get_skill_db(skill_id: str) -> dict[str, Any] | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        row = conn.execute("SELECT * FROM skills WHERE skill_id = ?", (skill_id,)).fetchone()
        return _row_to_skill(row) if row else None


def set_skill_enabled(skill_id: str, enabled: bool) -> dict[str, Any]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        cur = conn.execute("UPDATE skills SET enabled = ?, updated_at = ? WHERE skill_id = ?", (1 if enabled else 0, _now(), skill_id))
        if cur.rowcount == 0:
            raise FileNotFoundError(f"Unknown skill_id: {skill_id}")
        conn.commit()
    return get_skill_db(skill_id) or {"skill_id": skill_id, "enabled": enabled}


def is_skill_enabled(skill_id: str) -> bool:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        row = conn.execute("SELECT enabled FROM skills WHERE skill_id = ?", (skill_id,)).fetchone()
        return True if row is None else bool(row["enabled"])


# ── Workflows ─────────────────────────────────────────────────────────────────

def upsert_workflow(
    workflow_id: str | None,
    name: str,
    steps: list[dict[str, Any]],
    *,
    description: str = "",
    is_template: bool = False,
) -> dict[str, Any]:
    _ensure_init()
    wid = workflow_id or f"wf_{uuid.uuid4().hex[:8]}"
    now = _now()
    with _DB_LOCK, get_conn() as conn:
        existing = conn.execute("SELECT created_at FROM workflows WHERE workflow_id = ?", (wid,)).fetchone()
        created = str(existing["created_at"]) if existing else now
        conn.execute(
            """
            INSERT INTO workflows (workflow_id, name, description, steps_json, is_template, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(workflow_id) DO UPDATE SET
                name=excluded.name,
                description=excluded.description,
                steps_json=excluded.steps_json,
                is_template=excluded.is_template,
                updated_at=excluded.updated_at
            """,
            (wid, name, description, json.dumps(steps), 1 if is_template else 0, created, now),
        )
        conn.commit()
    return get_workflow(wid) or {"workflow_id": wid, "name": name, "steps": steps}


def list_workflows() -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute("SELECT * FROM workflows ORDER BY is_template DESC, updated_at DESC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["steps"] = json.loads(d.pop("steps_json") or "[]")
            d["is_template"] = bool(d["is_template"])
            out.append(d)
        return out


def get_workflow(workflow_id: str) -> dict[str, Any] | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT * FROM workflows WHERE workflow_id = ?", (workflow_id,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["steps"] = json.loads(d.pop("steps_json") or "[]")
        d["is_template"] = bool(d["is_template"])
        return d


def delete_workflow(workflow_id: str) -> bool:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        cur = conn.execute("DELETE FROM workflows WHERE workflow_id = ?", (workflow_id,))
        conn.commit()
        return cur.rowcount > 0


# ── Jobs ──────────────────────────────────────────────────────────────────────

def upsert_job(job: dict[str, Any]) -> None:
    _ensure_init()
    jid = str(job["job_id"])
    now = _now()
    with _DB_LOCK, get_conn() as conn:
        existing = conn.execute("SELECT created_at FROM jobs WHERE job_id = ?", (jid,)).fetchone()
        created = str(existing["created_at"]) if existing else now
        conn.execute(
            """
            INSERT INTO jobs (
                job_id, project_id, job_type, status, progress, message, cancelled,
                priority, payload_json, result_json, error, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(job_id) DO UPDATE SET
                project_id=COALESCE(excluded.project_id, jobs.project_id),
                job_type=excluded.job_type,
                status=excluded.status,
                progress=excluded.progress,
                message=excluded.message,
                cancelled=MAX(jobs.cancelled, excluded.cancelled),
                priority=excluded.priority,
                payload_json=COALESCE(excluded.payload_json, jobs.payload_json),
                result_json=COALESCE(excluded.result_json, jobs.result_json),
                error=excluded.error,
                updated_at=excluded.updated_at
            """,
            (
                jid,
                job.get("project_id"),
                str(job.get("job_type") or "render"),
                str(job.get("status") or "queued"),
                int(job.get("progress") or 0),
                str(job.get("message") or ""),
                1 if job.get("cancelled") else 0,
                int(job.get("priority") or 5),
                json.dumps(job.get("payload")) if job.get("payload") is not None else None,
                json.dumps(job.get("result")) if job.get("result") is not None else None,
                job.get("error"),
                created,
                now,
            ),
        )
        conn.commit()


def _row_to_job(r: sqlite3.Row) -> dict[str, Any]:
    d = dict(r)
    d["cancelled"] = bool(d["cancelled"])
    d["payload"] = json.loads(d.pop("payload_json") or "null")
    d["result"] = json.loads(d.pop("result_json") or "null")
    return d


def get_job(job_id: str) -> dict[str, Any] | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        return _row_to_job(r) if r else None


def list_jobs(limit: int = 50) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY updated_at DESC LIMIT ?", (limit,)).fetchall()
        return [_row_to_job(r) for r in rows]


def mark_job_cancelled(job_id: str) -> None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            "UPDATE jobs SET cancelled = 1, status = 'cancelled', message = 'Cancelled by user', updated_at = ? WHERE job_id = ?",
            (_now(), job_id),
        )
        conn.commit()


def is_job_cancelled(job_id: str) -> bool:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT cancelled FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        return bool(r and r["cancelled"])


# ── Execution Logs ────────────────────────────────────────────────────────────

def log_execution(
    correlation_id: str,
    entity_type: str,
    entity_id: str,
    action: str,
    status: str,
    *,
    duration_ms: float = 0.0,
    input_summary: Any = None,
    output_summary: Any = None,
    error: str | None = None,
) -> None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO execution_logs (
                correlation_id, entity_type, entity_id, action, status, duration_ms,
                input_summary_json, output_summary_json, error, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                correlation_id,
                entity_type,
                entity_id,
                action,
                status,
                float(duration_ms),
                json.dumps(input_summary, default=str)[:4000] if input_summary is not None else None,
                json.dumps(output_summary, default=str)[:4000] if output_summary is not None else None,
                error[:1000] if error else None,
                _now(),
            ),
        )
        conn.commit()


def list_execution_logs(limit: int = 100, entity_type: str | None = None) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        if entity_type:
            rows = conn.execute(
                "SELECT * FROM execution_logs WHERE entity_type = ? ORDER BY id DESC LIMIT ?",
                (entity_type, limit),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM execution_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["input_summary"] = json.loads(d.pop("input_summary_json") or "null")
            d["output_summary"] = json.loads(d.pop("output_summary_json") or "null")
            out.append(d)
        return out


# ── Preferences & Secrets ─────────────────────────────────────────────────────

def set_preference(key: str, value: Any, *, is_secret: bool = False) -> None:
    _ensure_init()
    stored = json.dumps(protect_secret(str(value))) if is_secret else json.dumps(value)
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO preferences (key, value_json, is_secret, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value_json=excluded.value_json, is_secret=excluded.is_secret, updated_at=excluded.updated_at
            """,
            (key, stored, 1 if is_secret else 0, _now()),
        )
        conn.commit()


def get_preference(key: str, default: Any = None) -> Any:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT value_json, is_secret FROM preferences WHERE key = ?", (key,)).fetchone()
        if not r:
            return default
        raw = json.loads(r["value_json"])
        return unprotect_secret(str(raw)) if r["is_secret"] else raw


def list_preferences(*, include_secrets: bool = False) -> dict[str, Any]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute("SELECT key, value_json, is_secret FROM preferences ORDER BY key").fetchall()
        out: dict[str, Any] = {}
        for r in rows:
            val = json.loads(r["value_json"])
            if r["is_secret"]:
                plain = unprotect_secret(str(val))
                out[r["key"]] = plain if include_secrets else mask_secret(plain)
            else:
                out[r["key"]] = val
        return out


# ── Outputs, Approvals, Assets & Caches ───────────────────────────────────────

def record_output(
    project_id: str | None,
    job_id: str | None,
    fmt: str,
    file_path: str | Path,
    *,
    duration_sec: float = 0.0,
    resolution: str = "1080p",
    qa_passed: bool = True,
) -> str:
    _ensure_init()
    oid = f"out_{uuid.uuid4().hex[:8]}"
    fp = Path(file_path)
    sz = int(fp.stat().st_size) if fp.is_file() else 0
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO outputs (output_id, project_id, job_id, format, file_path, size_bytes, duration_sec, resolution, qa_passed, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (oid, project_id, job_id, fmt, str(fp), sz, float(duration_sec), resolution, 1 if qa_passed else 0, _now()),
        )
        conn.commit()
    return oid


def list_outputs(project_id: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        if project_id:
            rows = conn.execute("SELECT * FROM outputs WHERE project_id = ? ORDER BY created_at DESC LIMIT ?", (project_id, limit)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM outputs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


def create_approval(action: str, description: str, *, risk_level: str = "medium", payload: dict[str, Any] | None = None) -> dict[str, Any]:
    _ensure_init()
    aid = f"apr_{uuid.uuid4().hex[:8]}"
    now = _now()
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO approvals (approval_id, action, description, risk_level, payload_json, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, )
            """.replace(", )", ")"),
            (aid, action, description, risk_level, json.dumps(payload or {}), now),
        )
        conn.commit()
    return get_approval(aid) or {"approval_id": aid, "status": "pending"}


def resolve_approval(approval_id: str, approved: bool) -> dict[str, Any]:
    _ensure_init()
    status = "approved" if approved else "rejected"
    with _DB_LOCK, get_conn() as conn:
        cur = conn.execute(
            "UPDATE approvals SET status = ?, resolved_at = ? WHERE approval_id = ?",
            (status, _now(), approval_id),
        )
        if cur.rowcount == 0:
            raise FileNotFoundError(f"Approval not found: {approval_id}")
        conn.commit()
    return get_approval(approval_id) or {"approval_id": approval_id, "status": status}


def get_approval(approval_id: str) -> dict[str, Any] | None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["payload"] = json.loads(d.pop("payload_json") or "{}")
        return d


def list_approvals(status: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        if status:
            rows = conn.execute("SELECT * FROM approvals WHERE status = ? ORDER BY created_at DESC LIMIT ?", (status, limit)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM approvals ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["payload"] = json.loads(d.pop("payload_json") or "{}")
            out.append(d)
        return out


def upsert_asset_db(report: dict[str, Any], mtime_ns: int = 0, size_bytes: int = 0, device: str = "unknown") -> None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO assets (
                asset_id, path, filename, kind, orientation, width, height, duration_sec,
                fps, codec, quality_score, device, metadata_json, cache_mtime_ns, cache_size, indexed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(path) DO UPDATE SET
                asset_id=excluded.asset_id,
                quality_score=excluded.quality_score,
                device=excluded.device,
                metadata_json=excluded.metadata_json,
                cache_mtime_ns=excluded.cache_mtime_ns,
                cache_size=excluded.cache_size,
                indexed_at=excluded.indexed_at
            """,
            (
                str(report.get("asset_id") or uuid.uuid4().hex[:12]),
                str(report["path"]),
                str(report.get("filename") or Path(report["path"]).name),
                str(report.get("kind") or "unknown"),
                str(report.get("orientation") or "unknown"),
                int(report.get("width") or 0),
                int(report.get("height") or 0),
                float(report.get("duration_sec") or 0.0),
                float(report.get("fps") or 30.0),
                str(report.get("codec") or ""),
                float(report.get("quality_score") or 0.5),
                device,
                json.dumps(report),
                int(mtime_ns),
                int(size_bytes),
                _now(),
            ),
        )
        conn.commit()


def list_assets_db(limit: int = 200) -> list[dict[str, Any]]:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        rows = conn.execute("SELECT * FROM assets ORDER BY quality_score DESC, indexed_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


def cache_get(cache_key: str, *, expected_mtime_ns: int | None = None, expected_size: int | None = None) -> Any:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        r = conn.execute("SELECT value_json, mtime_ns, size_bytes FROM cache_entries WHERE cache_key = ?", (cache_key,)).fetchone()
        if not r:
            return None
        if expected_mtime_ns is not None and int(r["mtime_ns"]) != expected_mtime_ns:
            return None
        if expected_size is not None and int(r["size_bytes"]) != expected_size:
            return None
        return json.loads(r["value_json"])


def cache_set(cache_key: str, namespace: str, value: Any, *, mtime_ns: int = 0, size_bytes: int = 0) -> None:
    _ensure_init()
    with _DB_LOCK, get_conn() as conn:
        conn.execute(
            """
            INSERT INTO cache_entries (cache_key, namespace, value_json, mtime_ns, size_bytes, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(cache_key) DO UPDATE SET
                namespace=excluded.namespace, value_json=excluded.value_json,
                mtime_ns=excluded.mtime_ns, size_bytes=excluded.size_bytes, updated_at=excluded.updated_at
            """,
            (cache_key, namespace, json.dumps(value), int(mtime_ns), int(size_bytes), _now()),
        )
        conn.commit()
