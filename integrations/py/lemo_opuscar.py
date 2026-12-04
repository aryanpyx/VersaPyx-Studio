"""Lemo-Opuscar 99-style procedural film library bridge and headless renderer wrapper."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR

LEMO_REPO = ROOT_DIR / "integrations" / "repos" / "lemo-opuscar"


def find_playwright_chrome() -> str | None:
    """Resolve explicit PLAYWRIGHT_CHROME or installed Chromium headless shell on Windows/POSIX."""
    env_exe = os.environ.get("PLAYWRIGHT_CHROME", "").strip()
    if env_exe and Path(env_exe).exists():
        return env_exe

    ms_pw = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" if os.name == "nt" else Path.home() / ".cache" / "ms-playwright"
    if ms_pw.exists():
        for pattern in ("chrome-headless-shell.exe", "chrome-headless-shell", "chrome.exe"):
            hits = sorted(ms_pw.rglob(pattern), reverse=True)
            if hits:
                return str(hits[0])
    return None


def find_lemo_python() -> Path | None:
    """Return Lemo-Opuscar isolated `.venv` Python interpreter when installed."""
    for rel in (Path(".venv/Scripts/python.exe"), Path(".venv/bin/python")):
        cand = LEMO_REPO / rel
        if cand.exists():
            return cand
    return None


def list_styles() -> list[dict[str, Any]]:
    """Load metadata for all Lemo-Opuscar film styles from `styles/*/style.json`."""
    styles_dir = LEMO_REPO / "styles"
    if not styles_dir.exists():
        return []
    out: list[dict[str, Any]] = []
    for sjson in sorted(styles_dir.glob("*/style.json")):
        try:
            data = json.loads(sjson.read_text(encoding="utf-8"))
        except Exception:
            continue
        data.setdefault("slug", sjson.parent.name)
        data["style_md"] = str((sjson.parent / "STYLE.md").relative_to(ROOT_DIR)).replace("\\", "/")
        out.append(data)
    return sorted(out, key=lambda x: int(x.get("num", 999)) if str(x.get("num", "")).isdigit() else 999)


def search_styles(query: str, limit: int = 8) -> list[dict[str, Any]]:
    """Search Lemo-Opuscar styles by slug, English/Chinese title, category, or use case."""
    q = query.strip().lower()
    styles = list_styles()
    if not q:
        return styles[:limit]
    scored: list[tuple[int, dict[str, Any]]] = []
    for st in styles:
        slug = str(st.get("slug", "")).lower()
        en = str(st.get("en", "")).lower()
        cn = str(st.get("cn", "")).lower()
        cat = str(st.get("category_en", "")).lower()
        uses = " ".join(str(u).lower() for u in st.get("uses", []))
        if slug == q or en == q:
            score = 100
        elif q in slug or q in en:
            score = 60
        elif q in cat or q in uses or q in cn:
            score = 30
        else:
            score = sum(10 for tok in q.split() if tok in slug or tok in en or tok in cat or tok in uses)
        if score > 0:
            scored.append((score, st))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [pair[1] for pair in scored[:limit]]


def probe_lemo_opuscar() -> dict[str, Any]:
    """Inspect Lemo-Opuscar installation, core tools, dependencies, and Chromium readiness."""
    styles = list_styles()
    chrome = find_playwright_chrome()
    py_exe = find_lemo_python()
    core_scripts = [
        "core/render/still.mjs",
        "core/render/video.mjs",
        "core/render/events.mjs",
        "core/render/readcheck.mjs",
    ]
    return {
        "repo_cloned": (LEMO_REPO / "AGENTS.md").exists(),
        "repo_path": str(LEMO_REPO),
        "style_count": len(styles),
        "node_modules_installed": (LEMO_REPO / "node_modules" / "playwright-core").exists() and (LEMO_REPO / "node_modules" / "three").exists(),
        "venv_python": str(py_exe) if py_exe else None,
        "playwright_chrome": chrome,
        "core_scripts_present": all((LEMO_REPO / rel).exists() for rel in core_scripts),
        "license_summary": {
            "code": "MIT",
            "docs_and_prompts": "CC-BY-NC-4.0 + additional royalty-free commercial/client film permission",
            "demos": "CC-BY-4.0",
        },
    }


def _run_core_node_tool(script_rel: str, demo_dir: str | Path, extra_args: list[str] | None = None, timeout: float = 300.0) -> str:
    """Execute a `core/render/*.mjs` script from LEMO_REPO with Windows Playwright resolution."""
    demo_path = Path(demo_dir).resolve()
    if not (demo_path / "index.html").exists():
        raise FileNotFoundError(f"Lemo-Opuscar project folder missing index.html: {demo_path}")

    env = {**os.environ, "LEMO_OPUSCAR_HOME": str(LEMO_REPO)}
    chrome = find_playwright_chrome()
    if chrome and not env.get("PLAYWRIGHT_CHROME"):
        env["PLAYWRIGHT_CHROME"] = chrome

    rel_demo = os.path.relpath(demo_path, LEMO_REPO)
    cmd = ["node", script_rel, rel_demo, *(extra_args or [])]
    res = subprocess.run(
        cmd,
        cwd=str(LEMO_REPO),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"lemo-opuscar {script_rel} failed (rc={res.returncode}): {res.stderr.strip() or res.stdout.strip()}")
    return res.stdout.strip()


def render_stills(
    demo_dir: str | Path,
    times: list[float] | None = None,
    out_dir: str | Path | None = None,
    size: str = "1920x1080",
    timeout: float = 120.0,
) -> dict[str, Any]:
    """Render deterministic JPEG review stills from a Lemo-Opuscar HTML film folder."""
    pts = [str(t) for t in (times or [0.5])]
    args = [*pts, "--size", size]
    target_out = Path(out_dir).resolve() if out_dir else (Path(demo_dir).resolve() / "stills")
    args.extend(["--out", str(target_out)])
    stdout = _run_core_node_tool("core/render/still.mjs", demo_dir, args, timeout=timeout)
    return {
        "demo_dir": str(Path(demo_dir).resolve()),
        "out_dir": str(target_out),
        "stills": [str(p) for p in sorted(target_out.glob("*.jpg"))],
        "log": stdout,
    }


def render_video(
    demo_dir: str | Path,
    out_mp4: str | Path | None = None,
    fps: int = 24,
    workers: int = 2,
    size: str = "1920x1080",
    timeout: float = 900.0,
) -> dict[str, Any]:
    """Render a deterministic Lemo-Opuscar HTML timeline (`window.render(t)`) to MP4."""
    target_mp4 = Path(out_mp4).resolve() if out_mp4 else (Path(demo_dir).resolve() / "out" / "video.mp4")
    args = ["--fps", str(fps), "--workers", str(workers), "--size", size, "--out", str(target_mp4)]
    stdout = _run_core_node_tool("core/render/video.mjs", demo_dir, args, timeout=timeout)
    return {
        "demo_dir": str(Path(demo_dir).resolve()),
        "output_mp4": str(target_mp4),
        "log": stdout,
    }
