"""Validation tests for VersaPyx Studio NLE timeline editor, post-gen re-render, and Antigravity MCP server."""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
from pathlib import Path

from engine.hardware import ROOT_DIR
from engine.mcp_server import mcp, studio_status, timeline_inspect, timeline_natural_edit
from engine.timeline.editor import (
    add_clip,
    apply_natural_edit_command,
    delete_clip,
    import_video_to_timeline,
    redo,
    render_edited_timeline,
    split_clip,
    trim_clip,
    undo,
    update_clip,
)
from integrations.py.ffmpeg_engine import probe_media


def _make_sample_video(dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.stat().st_size > 10_000:
        return dst
    ff = shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"
    subprocess.run(
        [
            ff, "-y",
            "-f", "lavfi", "-t", "6", "-i", "testsrc2=size=1280x720:rate=30",
            "-f", "lavfi", "-t", "6", "-i", "sine=frequency=440:sample_rate=48000,volume=0.25",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            str(dst),
        ],
        check=True,
        capture_output=True,
    )
    return dst


def test_mcp_server_tools_and_status() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    for req_tool in {
        "studio_status",
        "generate_full_video",
        "clip_youtube_shorts",
        "import_video_to_nle",
        "timeline_split_clip",
        "timeline_trim_clip",
        "timeline_update_clip",
        "timeline_delete_clip",
        "timeline_undo_redo",
        "timeline_natural_edit",
        "render_edited_video",
    }:
        assert req_tool in names, f"Missing MCP tool: {req_tool}"

    status = studio_status()
    assert status["studio"].startswith("VersaPyx Studio")
    assert "hardware" in status


def test_import_split_trim_grade_undo_and_export() -> None:
    sample = _make_sample_video(ROOT_DIR / "tests" / "fixtures" / "nle_sample_6s.mp4")
    proj_id = "test_nle_roundtrip"
    proj_dir = ROOT_DIR / "projects" / proj_id
    active_ptr = ROOT_DIR / "projects" / "_active_project.json"
    prev_active = active_ptr.read_text(encoding="utf-8") if active_ptr.exists() else None
    if proj_dir.exists():
        shutil.rmtree(proj_dir)

    try:
        tl = import_video_to_timeline(sample, project_id=proj_id, auto_split_scenes=False)
        assert tl["project_id"] == proj_id
        assert len(tl["clips"]) == 1
        first_clip = tl["clips"][0]["clip_id"]

        # Razor split at 2.5s -> 2 clips
        tl = split_clip(proj_id, first_clip, at_sec=2.5)
        assert len(tl["clips"]) == 2
        second_clip = tl["clips"][1]["clip_id"]

        # Trim / speed on second clip + Color grading + Overlay
        tl = trim_clip(proj_id, second_clip, duration_sec=2.2, speed=1.25)
        assert abs(tl["clips"][1]["duration_sec"] - 2.2) < 0.05
        assert abs(tl["clips"][1]["speed"] - 1.25) < 0.05

        tl = update_clip(
            proj_id,
            second_clip,
            {
                "color_grade": {"exposure": 0.25, "contrast": 1.2, "temperature": 0.3, "preset": "cinematic-teal-and-orange"},
                "motion_overlay": {"title": "EDITED PART 2", "scale": 1.1, "opacity": 0.95},
            },
        )
        assert "colorbalance=" in tl["clips"][1]["color_grade"]["ffmpegFilter"]

        # Add title overlay clip on V2
        tl = add_clip(proj_id, track="V2", start_sec=0.5, duration_sec=1.5, asset_kind="synthetic", overlay={"title": "INTRO"})
        assert len(tl["clips"]) == 3

        # Test Undo & Redo
        tl_undo = undo(proj_id)
        assert len(tl_undo["clips"]) == 2
        tl_redo = redo(proj_id)
        assert len(tl_redo["clips"]) == 3

        # Natural language Copilot edit
        cop = apply_natural_edit_command(proj_id, "lower third: 'Host Cut'", playhead_sec=0.5, selected_clip_id=first_clip)
        assert cop["timeline"]["clips"][0]["motion_overlay"]["lowerThirdTitle"] == "Host Cut"

        # Also test MCP bridge helpers against the active project
        insp = timeline_inspect(proj_id)
        assert insp["project_id"] == proj_id
        mcp_res = timeline_natural_edit("apply vintage look", project_id=proj_id)
        assert mcp_res["action"] == "color_preset"

        # Delete V2 clip so render exercises trimmed + color-graded video timeline cleanly
        v2_id = next(c["clip_id"] for c in mcp_res["timeline"]["clips"] if c["track"] == "V2")
        delete_clip(proj_id, v2_id, ripple=False)

        # Render edited timeline cleanly (fast FFmpeg path for unit test)
        out = render_edited_timeline(proj_id, export_format="mp4-h264", resolution="720p", use_remotion=False, generate_fcproj=False)
        out_p = Path(out["output_path"])
        assert out_p.exists() and out_p.stat().st_size > 10_000
        meta = probe_media(out_p)
        vs = next(s for s in meta["streams"] if s["codec_type"] == "video")
        assert int(vs["width"]) == 1280 and int(vs["height"]) == 720
        assert out["qa"]["passed"] is True
    finally:
        if prev_active is not None:
            active_ptr.write_text(prev_active, encoding="utf-8")
        elif active_ptr.exists():
            active_ptr.unlink()
        if proj_dir.exists():
            shutil.rmtree(proj_dir, ignore_errors=True)
