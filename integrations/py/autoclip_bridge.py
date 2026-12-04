"""AutoClip bridge (zhouxiaoka/autoclip MIT): zero-key local AI clipping, templates, covers & publish kits."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

AUTOCLIP_REPO = ROOT_DIR / "integrations" / "repos" / "autoclip"
AUTOCLIP_SKILL_DIR = ROOT_DIR / ".agents" / "skills" / "autoclip"
AUTOCLIP_WORKSPACE_DIR = ROOT_DIR / "outputs" / "autoclip"


def ensure_autoclip_env() -> Path:
    """Configure workspace-isolated AutoClip paths and DB BEFORE importing AutoClip modules."""
    AUTOCLIP_WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    (AUTOCLIP_WORKSPACE_DIR / "logs").mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("AUTOCLIP_DATA_DIR", str(AUTOCLIP_WORKSPACE_DIR))
    os.environ.setdefault("AUTOCLIP_APP_DIR", str(AUTOCLIP_WORKSPACE_DIR))
    os.environ.setdefault("DATABASE_URL", f"sqlite:///{AUTOCLIP_WORKSPACE_DIR / 'autoclip.db'}")
    repo_str = str(AUTOCLIP_REPO)
    if AUTOCLIP_REPO.is_dir() and repo_str not in sys.path:
        sys.path.insert(0, repo_str)
    return AUTOCLIP_WORKSPACE_DIR


def probe_autoclip() -> dict[str, Any]:
    """Return live availability telemetry, templates, and platform strategies from zhouxiaoka/autoclip."""
    repo_cloned = (AUTOCLIP_REPO / "LICENSE").exists() and (AUTOCLIP_REPO / "backend" / "services" / "zero_key_pipeline.py").is_file()
    version: str | None = None
    templates: list[str] = []
    platforms: list[str] = []
    if repo_cloned:
        try:
            ensure_autoclip_env()
            import backend
            from backend.services.platform_strategy import list_platform_strategies
            from backend.services.studio.templates.spec import BUILTIN_TEMPLATE_IDS

            version = str(getattr(backend, "__version__", ""))
            templates = sorted(str(t) for t in BUILTIN_TEMPLATE_IDS)
            platforms = [str(s["id"] if isinstance(s, dict) else s.id) for s in list_platform_strategies()]
        except Exception:
            pass

    return {
        "repo_cloned": repo_cloned,
        "repo_path": str(AUTOCLIP_REPO),
        "skill_installed": (AUTOCLIP_SKILL_DIR / "SKILL.md").exists(),
        "version": version,
        "data_dir": str(AUTOCLIP_WORKSPACE_DIR),
        "mcp_entrypoint": str(AUTOCLIP_REPO / "backend" / "mcp_server.py") if repo_cloned else None,
        "cli_entrypoint": "backend.cli",
        "templates": templates,
        "platforms": platforms,
        "license": "MIT",
    }


def list_autoclip_catalog() -> dict[str, Any]:
    """Return full AutoClip template definitions and supported publishing platform strategies."""
    ensure_autoclip_env()
    from backend.services.platform_strategy import list_platform_strategies
    from backend.services.studio.templates import registry as template_registry

    loaded = template_registry.list_templates() if hasattr(template_registry, "list_templates") else []
    tpl_items: list[dict[str, Any]] = []
    if loaded:
        for item in loaded:
            spec = getattr(item, "spec", item)
            tpl_items.append(
                {
                    "id": getattr(spec, "id", str(item)),
                    "name": getattr(spec, "name", getattr(spec, "id", "")),
                    "description": getattr(spec, "description", ""),
                    "source": getattr(item, "source", "builtin"),
                }
            )
    else:
        from backend.services.studio.templates.spec import BUILTIN_TEMPLATE_IDS

        tpl_items = [{"id": tid, "name": tid.title(), "description": "Built-in AutoClip HTML template", "source": "builtin"} for tid in sorted(BUILTIN_TEMPLATE_IDS)]

    platform_items = [s if isinstance(s, dict) else s.public_summary() for s in list_platform_strategies()]
    return {"templates": tpl_items, "platforms": platform_items}


def prepare_autoclip_media(
    source: str | Path,
    *,
    name: str | None = None,
    srt_path: str | Path | None = None,
    browser: str | None = None,
    transcribe: bool = False,
    extract_keyframes: bool = False,
) -> dict[str, Any]:
    """Run AutoClip zero-LLM Step 1 (`prepare_media`) on a local file or YouTube/Bilibili HTTPS URL."""
    ensure_autoclip_env()
    from backend.services import zero_key_pipeline

    return zero_key_pipeline.prepare_media(
        str(source),
        name=name,
        srt_path=str(srt_path) if srt_path else None,
        browser=browser,
        transcribe=transcribe,
        extract_keyframes=extract_keyframes,
    )


def render_autoclip_plan(
    project_id: str,
    clips: list[dict[str, Any]],
    *,
    platforms: list[str] | None = None,
    template: str | None = None,
    subtitles: bool = True,
    brand_outro: bool = False,
    export_kits: bool = True,
) -> dict[str, Any]:
    """Run AutoClip zero-LLM Step 2 (`render_from_plan`) for multi-platform clips, covers & publish kits."""
    ensure_autoclip_env()
    from backend.services import zero_key_pipeline

    plan = {
        "clips": clips,
        "platforms": platforms or ["shorts"],
        "template": template,
        "subtitles": subtitles,
        "brand_outro": brand_outro,
    }
    return zero_key_pipeline.render_from_plan(project_id, plan, export_kits=export_kits)


def auto_highlight_windows(
    cues: list[dict[str, Any]],
    duration_sec: float,
    *,
    count: int = 2,
    clip_sec: float = 20.0,
) -> list[dict[str, Any]]:
    """Derive clean non-overlapping clip plans locally from SRT cues or video duration (0 LLM calls)."""
    dur = max(1.0, float(duration_sec))
    n = max(1, min(int(count), 6))
    win = min(max(2.0, float(clip_sec)), dur)

    if cues and len(cues) >= 2:
        chunk_sz = max(1, len(cues) // n)
        plans: list[dict[str, Any]] = []
        for idx in range(n):
            slice_cues = cues[idx * chunk_sz : (idx + 1) * chunk_sz] if idx < n - 1 else cues[idx * chunk_sz :]
            if not slice_cues:
                continue
            start = max(0.0, float(slice_cues[0]["start"]))
            end = min(dur, max(start + 1.5, float(slice_cues[-1]["end"])))
            headline = str(slice_cues[0].get("text") or f"Highlight {idx + 1}").strip()[:80]
            plans.append(
                {
                    "id": f"clip_{idx + 1}",
                    "title": headline or f"Highlight {idx + 1}",
                    "start": round(start, 3),
                    "end": round(end, 3),
                    "hook": headline[:60],
                    "caption": " ".join(str(c.get("text") or "") for c in slice_cues[:4])[:400],
                    "tags": ["shorts", "autoclip", "versapyx"],
                }
            )
        if plans:
            return plans

    step = dur / n
    plans = []
    for idx in range(n):
        start = round(min(dur - min(1.0, dur), idx * step), 3)
        end = round(min(dur, start + min(win, max(1.0, step - 0.1 if n > 1 else win))), 3)
        if end - start < 0.8:
            start = 0.0
            end = round(min(dur, win), 3)
        plans.append(
            {
                "id": f"clip_{idx + 1}",
                "title": f"AutoClip Highlight {idx + 1}",
                "start": start,
                "end": end,
                "hook": f"Key Moment #{idx + 1}",
                "caption": f"Clip {idx + 1} extracted locally with AutoClip + VersaPyx Studio",
                "tags": ["shorts", "autoclip", "versapyx"],
            }
        )
    return plans


def autoclip_local_produce(
    source: str | Path,
    *,
    platforms: list[str] | None = None,
    template: str | None = None,
    srt_path: str | Path | None = None,
    clips: list[dict[str, Any]] | None = None,
    clip_count: int = 2,
    subtitles: bool = True,
    brand_outro: bool = False,
    export_kits: bool = True,
    name: str | None = None,
    transcribe: bool = False,
) -> dict[str, Any]:
    """One-step zero-LLM AutoClip ingest + local clip, cover, and publish-kit rendering."""
    prep = prepare_autoclip_media(
        source,
        name=name,
        srt_path=srt_path,
        transcribe=transcribe,
        extract_keyframes=False,
    )
    selected_clips = clips or auto_highlight_windows(
        prep.get("transcript_preview") or [],
        float(prep.get("duration_sec") or 0.0),
        count=clip_count,
    )
    rendered = render_autoclip_plan(
        prep["project_id"],
        selected_clips,
        platforms=platforms or ["shorts"],
        template=template,
        subtitles=subtitles,
        brand_outro=brand_outro,
        export_kits=export_kits,
    )
    return {
        "ok": True,
        "project_id": prep["project_id"],
        "prepare": prep,
        **rendered,
    }
