"""EffectCraft (storytold/effectcraft) portable binary bridge and VFX project generator."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


def find_effectcraft_binaries() -> dict[str, str | None]:
    ec_dir = ROOT_DIR / "tools" / "effectcraft"
    gui = next(ec_dir.rglob("effectcraft.exe"), None) if ec_dir.exists() else None
    cli = next(ec_dir.rglob("effectcraft-cli.exe"), None) if ec_dir.exists() else None
    return {
        "effectcraft_exe": str(gui) if gui else None,
        "effectcraft_cli": str(cli) if cli else None,
    }


def probe_effectcraft() -> dict[str, Any]:
    bins = find_effectcraft_binaries()
    version = None
    exe = bins["effectcraft_cli"] or bins["effectcraft_exe"]
    if exe:
        try:
            out = subprocess.check_output([exe, "--version"], text=True, timeout=8, stderr=subprocess.STDOUT).strip()
            version = out
        except Exception as exc:
            version = f"available ({exc})"
    return {**bins, "version": version, "installed": bool(exe)}


def build_effectcraft_manifest(timeline_spec: dict[str, Any], out_path: str | Path) -> Path:
    """Write an EffectCraft-compatible VFX layer sidecar specification for the timeline."""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    comp = {
        "format": "filmcraft.effectcraft.bridge",
        "version": "1.0",
        "project_id": timeline_spec.get("project_id"),
        "width": timeline_spec.get("width", 1920),
        "height": timeline_spec.get("height", 1080),
        "fps": timeline_spec.get("fps", 30),
        "duration_sec": timeline_spec.get("duration_sec", 15),
        "vfx_layers": [
            {
                "clip_id": c["clip_id"],
                "start_sec": c["start_sec"],
                "duration_sec": c["duration_sec"],
                "effects": [
                    {"name": "Glow", "intensity": c.get("vfx", {}).get("bloom", 0.35)},
                    {"name": "FilmGrain", "amount": c.get("vfx", {}).get("grain", 0.06)},
                    {"name": "ChromaticAberration", "amount": c.get("vfx", {}).get("chromatic", 0.0)},
                ],
            }
            for c in timeline_spec.get("clips", [])
        ],
    }
    p.write_text(json.dumps(comp, indent=2), encoding="utf-8")
    return p
