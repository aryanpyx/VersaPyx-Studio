"""Native FilmCraft desktop NLE (.fcproj & filmcraft-cli.exe) interoperability bridge."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from engine.hardware import ROOT_DIR, detect_hardware

TICKS_PER_SECOND = 254_016_000_000


def seconds_to_ticks(seconds: float) -> int:
    return int(round(seconds * TICKS_PER_SECOND))


def export_fcproj_via_cli(timeline_spec: dict[str, Any], fcproj_out: str | Path) -> dict[str, Any]:
    """Build a genuine native .fcproj file using filmcraft-cli.exe headless commands."""
    hw = detect_hardware()
    cli = hw.filmcraft_cli_path
    out_p = Path(fcproj_out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)

    if not cli or not Path(cli).exists():
        return {"created": False, "reason": "filmcraft-cli.exe not found", "fcproj_path": None}

    cmds: list[dict[str, Any]] = [
        {"id": "file.newProject", "params": {"name": timeline_spec.get("project_id", "FilmCraftAI")}},
        {
            "id": "file.newSequence",
            "params": {
                "name": "Master Edit",
                "width": int(timeline_spec.get("width", 1920)),
                "height": int(timeline_spec.get("height", 1080)),
                "fps": float(timeline_spec.get("fps", 30)),
                "sampleRate": 48000,
                "video": 3,
                "audio": 3,
            },
        },
    ]

    # Import unique media assets
    media_paths: list[str] = []
    for c in timeline_spec.get("clips", []):
        ap = c.get("asset_path")
        if ap and Path(ap).exists() and ap not in media_paths:
            media_paths.append(str(Path(ap).resolve()))
    if timeline_spec.get("music_path") and Path(timeline_spec["music_path"]).exists():
        mp = str(Path(timeline_spec["music_path"]).resolve())
        if mp not in media_paths:
            media_paths.append(mp)

    # Save initial project, import assets, and place them cleanly
    jsonl_path = out_p.with_suffix(".jsonl")
    cmds.append({"id": "file.saveAs", "params": {"path": str(out_p)}})
    jsonl_path.write_text("\n".join(json.dumps(c) for c in cmds) + "\n", encoding="utf-8")

    res = subprocess.run([cli, "run", str(jsonl_path)], capture_output=True, text=True, timeout=60)
    if res.returncode != 0:
        return {"created": False, "reason": res.stderr or res.stdout, "fcproj_path": None}

    if media_paths:
        subprocess.run(
            [cli, "--project", str(out_p), "--save", "import", *media_paths],
            capture_output=True,
            text=True,
            timeout=90,
        )

    # Inspect imported item IDs and place clips on timeline
    insp = subprocess.run(
        [cli, "--project", str(out_p), "inspect", "project"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    path_to_id: dict[str, int] = {}
    if insp.returncode == 0:
        try:
            proj_data = json.loads(insp.stdout)
            items = proj_data.get("items") or proj_data.get("project", {}).get("items") or {}
            if isinstance(items, dict):
                for item_id, item in items.items():
                    p = item.get("path") or item.get("media", {}).get("path")
                    if p:
                        path_to_id[str(Path(p).resolve()).lower()] = int(item_id)
            elif isinstance(items, list):
                for item in items:
                    p = item.get("path")
                    if p and "id" in item:
                        path_to_id[str(Path(p).resolve()).lower()] = int(item["id"])
        except Exception:
            pass

    place_cmds: list[dict[str, Any]] = []
    for c in timeline_spec.get("clips", []):
        ap = c.get("asset_path")
        if not ap:
            continue
        item_id = path_to_id.get(str(Path(ap).resolve()).lower())
        if item_id is not None:
            place_cmds.append(
                {
                    "id": "timeline.place",
                    "params": {
                        "item": item_id,
                        "track": "V1",
                        "seconds": float(c["start_sec"]),
                        "durationSeconds": float(c["duration_sec"]),
                    },
                }
            )
    if place_cmds:
        place_jsonl = out_p.with_name("place_clips.jsonl")
        place_jsonl.write_text("\n".join(json.dumps(x) for x in place_cmds) + "\n", encoding="utf-8")
        subprocess.run(
            [cli, "--project", str(out_p), "--save", "--keep-going", "run", str(place_jsonl)],
            capture_output=True,
            text=True,
            timeout=60,
        )

    return {
        "created": out_p.exists(),
        "fcproj_path": str(out_p) if out_p.exists() else None,
        "imported_items": len(path_to_id),
        "placed_clips": len(place_cmds),
    }


def launch_in_filmcraft_desktop(fcproj_path: str | Path) -> dict[str, Any]:
    """Open a .fcproj file in the existing native FilmCraft desktop application."""
    exe = ROOT_DIR / "filmcraft.exe"
    target = Path(fcproj_path).resolve()
    if not exe.exists():
        return {"launched": False, "error": "filmcraft.exe not found in workspace"}
    if not target.exists():
        return {"launched": False, "error": f"Project file not found: {target}"}
    subprocess.Popen([str(exe), str(target)], cwd=str(ROOT_DIR))
    return {"launched": True, "exe": str(exe), "project": str(target)}
