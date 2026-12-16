"""Interactive NLE Timeline State, Post-Generation Editing, History & Direct Re-Render Engine."""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from agents.caption_engine import export_subtitles
from agents.color_grading import COLOR_PRESET_SPECS, build_clip_color_filter, generate_cube_lut
from agents.rendering_engine import render_project
from agents.sound_designer import mix_master_audio
from engine.hardware import ROOT_DIR, detect_hardware
from engine.memory import record_project_outcome
from engine.models import AudioBeatMap, CaptionSegment, TimelineClip, TimelineSpec
from engine.quality.review import run_six_pass_review
from integrations.py.fcproj_bridge import export_fcproj_via_cli
from integrations.py.ffmpeg_engine import aspect_resolution, generate_proxy, probe_media

PROJECTS_DIR = ROOT_DIR / "projects"
ACTIVE_POINTER_PATH = PROJECTS_DIR / "_active_project.json"
MAX_HISTORY = 40


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


def _project_dir(project_id: str) -> Path:
    d = PROJECTS_DIR / project_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_active_project_id() -> str | None:
    if ACTIVE_POINTER_PATH.exists():
        try:
            pid = json.loads(ACTIVE_POINTER_PATH.read_text(encoding="utf-8")).get("project_id")
            if pid and (PROJECTS_DIR / pid / "timeline.json").exists():
                return str(pid)
        except Exception:
            pass
    if PROJECTS_DIR.exists():
        for pf in sorted(PROJECTS_DIR.glob("*/timeline.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            return pf.parent.name
    return None


def set_active_project_id(project_id: str) -> None:
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    ACTIVE_POINTER_PATH.write_text(
        json.dumps({"project_id": project_id, "updated_at": datetime.now(timezone.utc).isoformat()}, indent=2),
        encoding="utf-8",
    )


def _history_path(project_id: str) -> Path:
    return _project_dir(project_id) / "history.json"


def _load_history(project_id: str) -> dict[str, list[dict[str, Any]]]:
    hp = _history_path(project_id)
    if hp.exists():
        try:
            data = json.loads(hp.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {"undo": list(data.get("undo", [])), "redo": list(data.get("redo", []))}
        except Exception:
            pass
    return {"undo": [], "redo": []}


def _save_history(project_id: str, hist: dict[str, list[dict[str, Any]]]) -> None:
    _history_path(project_id).write_text(
        json.dumps({"undo": hist["undo"][-MAX_HISTORY:], "redo": hist["redo"][-MAX_HISTORY:]}),
        encoding="utf-8",
    )


def load_timeline_raw(project_id: str) -> dict[str, Any]:
    tl_path = _project_dir(project_id) / "timeline.json"
    if not tl_path.exists():
        raise FileNotFoundError(f"Timeline not found for project '{project_id}'")
    return json.loads(tl_path.read_text(encoding="utf-8"))


def save_timeline_raw(project_id: str, data: dict[str, Any], push_undo: bool = True, action_label: str = "edit") -> dict[str, Any]:
    tl_path = _project_dir(project_id) / "timeline.json"
    if push_undo and tl_path.exists():
        hist = _load_history(project_id)
        try:
            prev = json.loads(tl_path.read_text(encoding="utf-8"))
            hist["undo"].append(prev)
            hist["redo"] = []
            _save_history(project_id, hist)
        except Exception:
            pass

    # Recompute normalized duration from clips
    clips = list(data.get("clips") or [])
    max_end = max((float(c.get("start_sec", 0.0)) + float(c.get("duration_sec", 0.0)) for c in clips), default=15.0)
    data["duration_sec"] = round(max(1.0, max_end), 3)
    data.setdefault("audio_mix", {})
    data["audio_mix"]["last_action"] = action_label
    tl_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    set_active_project_id(project_id)
    try:
        from engine.db import upsert_project, set_active_project_db
        upsert_project(
            project_id,
            name=str(data.get("brand_name") or project_id),
            preset=str(data.get("preset_id") or "custom-nle-edit"),
            aspect=str(data.get("aspect_ratio") or "16:9"),
            fps=int(data.get("fps") or 30),
            duration_sec=float(data.get("duration_sec") or 0.0),
            timeline_path=str(tl_path),
            meta={"last_action": action_label},
        )
        set_active_project_db(project_id)
    except Exception:
        pass
    return data


def _recompute_clip_grade(clip: dict[str, Any], global_color_preset: str) -> None:
    cg = dict(clip.get("color_grade") or {})
    preset_id = str(cg.get("preset") or global_color_preset or "clean-commercial")
    spec = COLOR_PRESET_SPECS.get(preset_id, COLOR_PRESET_SPECS["clean-commercial"])
    lut_path = str(generate_cube_lut(preset_id))

    exposure = float(cg.get("exposure", 0.0))
    contrast = float(cg.get("contrast", spec.get("contrast", 1.06)))
    saturation = float(cg.get("saturation", spec.get("saturation", 1.0)))
    highlights = float(cg.get("highlights", 0.0))
    shadows = float(cg.get("shadows", 0.0))
    temp = float(cg.get("temperature", 0.0))  # -1 cool .. +1 warm
    tint = float(cg.get("tint", 0.0))  # -1 green .. +1 magenta
    fade = float(cg.get("fade", 0.0))  # 0 .. 1

    gamma = float(spec.get("gamma", 1.0)) - highlights * 0.12 + shadows * 0.14
    gamma = max(0.6, min(1.5, gamma))
    brightness = max(-0.4, min(0.4, exposure * 0.16 + fade * 0.04))

    parts = [f"eq=brightness={brightness:.3f}:contrast={max(0.5, min(1.8, contrast)):.3f}:saturation={max(0.0, min(2.2, saturation)):.3f}:gamma={gamma:.3f}"]
    if abs(temp) > 0.02 or abs(tint) > 0.02:
        rs = max(-0.35, min(0.35, temp * 0.18 + tint * 0.06))
        gs = max(-0.35, min(0.35, -tint * 0.14))
        bs = max(-0.35, min(0.35, -temp * 0.18 + tint * 0.06))
        parts.append(f"colorbalance=rm={rs:.3f}:gm={gs:.3f}:bm={bs:.3f}")
    if fade > 0.02:
        lvl = min(0.18, fade * 0.15)
        parts.append(f"colorlevels=rimin={lvl:.3f}:gimin={lvl:.3f}:bimin={lvl:.3f}")

    cg["preset"] = preset_id
    cg["lutPath"] = lut_path
    cg["ffmpegFilter"] = ",".join(parts)
    clip["color_grade"] = cg


def _detect_video_cuts(video_path: Path, min_scene_len_sec: float = 1.6, max_cuts: int = 24) -> list[float]:
    try:
        from scenedetect import ContentDetector, detect

        scenes = detect(str(video_path), ContentDetector(threshold=28.0, min_scene_len=int(round(min_scene_len_sec * 30))))
        cuts = []
        for s_start, _ in scenes:
            t = float(s_start.get_seconds())
            if t > 0.4:
                cuts.append(round(t, 3))
        if cuts:
            return cuts[:max_cuts]
    except Exception:
        pass
    return []


def import_video_to_timeline(
    video_path: str | Path,
    project_id: str | None = None,
    auto_split_scenes: bool = True,
    preset_id: str = "clean-commercial",
) -> dict[str, Any]:
    """Load any existing full video (AI generated, YouTube clip, or raw capture) into an editable NLE timeline."""
    src = Path(video_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Video not found: {src}")

    meta = probe_media(src)
    vs = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in meta.get("streams", []))
    dur = float(meta.get("format", {}).get("duration") or vs.get("duration") or 10.0)
    w = int(vs.get("width") or 1920)
    h = int(vs.get("height") or 1080)
    fps = 30
    try:
        num, den = (vs.get("r_frame_rate") or "30/1").split("/")
        fps_calc = round(float(num) / max(1.0, float(den)))
        if fps_calc in {24, 25, 30, 50, 60}:
            fps = 60 if fps_calc >= 50 else (24 if fps_calc <= 25 else 30)
    except Exception:
        pass

    aspect = "9:16" if h > w else ("1:1" if abs(w - h) <= 40 else "16:9")
    pid = project_id or f"edit_{src.stem[:18]}_{uuid.uuid4().hex[:5]}"
    pdir = _project_dir(pid)

    cuts = _detect_video_cuts(src) if (auto_split_scenes and dur >= 4.0) else []
    boundaries = [0.0, *[c for c in cuts if 0.5 < c < dur - 0.5], round(dur, 3)]

    clips: list[dict[str, Any]] = []
    lut_path = str(generate_cube_lut(preset_id))
    vf, _ = build_clip_color_filter(preset_id, None)
    for i in range(len(boundaries) - 1):
        st = boundaries[i]
        ed = boundaries[i + 1]
        d = round(ed - st, 3)
        if d < 0.25:
            continue
        clips.append(
            TimelineClip(
                clip_id=f"clip_{i + 1:02d}",
                scene_id=f"scene_{i + 1:02d}",
                track="V1",
                asset_path=str(src),
                asset_kind="video",
                start_sec=st,
                duration_sec=d,
                source_in_sec=st,
                source_out_sec=ed,
                speed=1.0,
                camera_motion="static",
                transition_in="cross-dissolve" if i > 0 else "fade-in",
                transition_frames=6,
                color_grade={
                    "preset": preset_id,
                    "lutPath": lut_path,
                    "ffmpegFilter": vf,
                    "exposure": 0.0,
                    "contrast": 1.0,
                    "saturation": 1.0,
                    "temperature": 0.0,
                    "tint": 0.0,
                    "highlights": 0.0,
                    "shadows": 0.0,
                    "fade": 0.0,
                    "vignette": 0.15,
                },
                motion_overlay={"scale": 1.0, "rotation": 0.0, "opacity": 1.0, "positionX": 0.0, "positionY": 0.0},
                vfx={"bloom": 0.18, "grain": 0.03, "chromatic": 0.0, "volume": 1.0, "muted": False, "hasAudio": has_audio},
                sfx_cue="none",
            ).model_dump()
        )

    tl = TimelineSpec(
        project_id=pid,
        width=w,
        height=h,
        fps=fps,
        duration_sec=round(dur, 3),
        aspect_ratio=aspect,
        preset_id="custom-nle-edit",
        color_preset=preset_id,
        palette={"primary": "#8b5cf6", "secondary": "#38bdf8", "accent": "#fbbf24", "background": "#07080d", "textPrimary": "#f8fafc"},
        typography={"headingFont": "Inter, system-ui, sans-serif", "bodyFont": "Inter, system-ui, sans-serif", "headingWeight": 800, "safeMarginPct": 8 if aspect == "9:16" else 6},
        brand_name="VersaPyx Studio",
        beat_map=AudioBeatMap(),
        clips=clips,  # type: ignore[arg-type]
        captions=[],
        vfx_global={"particles": "embers", "bloom": 0.15, "grain": 0.03, "vignette": 0.15, "markers": []},
        audio_mix={"voGain": 1.0, "musicGain": 0.55, "sfxGain": 0.4, "targetLufs": -14.0, "duckingDb": -12.0, "includeSourceAudio": has_audio},
    ).model_dump()

    try:
        generate_proxy(src, ROOT_DIR / "previews" / "proxies" / f"{src.stem}_proxy.mp4")
    except Exception:
        pass

    save_timeline_raw(pid, tl, push_undo=False, action_label="import_video")
    proj_meta = {
        "project_id": pid,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "prompt": f"NLE Edit: {src.name}",
        "preset_id": "custom-nle-edit",
        "aspect_ratio": aspect,
        "resolution": "1080p" if min(w, h) >= 1000 else "720p",
        "fps": fps,
        "duration_sec": tl["duration_sec"],
        "output_path": str(src),
        "project_dir": str(pdir),
    }
    (pdir / "project.json").write_text(json.dumps(proj_meta, indent=2), encoding="utf-8")
    return tl


def split_clip(project_id: str, clip_id: str, at_sec: float) -> dict[str, Any]:
    """Razor-split a timeline clip at global timeline timestamp `at_sec`."""
    tl = load_timeline_raw(project_id)
    clips = list(tl.get("clips") or [])
    idx = next((i for i, c in enumerate(clips) if c.get("clip_id") == clip_id), None)
    if idx is None:
        raise ValueError(f"Clip '{clip_id}' not found")

    target = clips[idx]
    st = float(target["start_sec"])
    dur = float(target["duration_sec"])
    if at_sec <= st + 0.15 or at_sec >= st + dur - 0.15:
        raise ValueError(f"Split point {at_sec:.2f}s must sit cleanly inside clip [{st:.2f}s .. {st + dur:.2f}s]")

    left_dur = round(at_sec - st, 3)
    right_dur = round(dur - left_dur, 3)
    speed = max(0.1, float(target.get("speed", 1.0)))
    src_in = float(target.get("source_in_sec", 0.0))

    left = copy.deepcopy(target)
    left["duration_sec"] = left_dur
    left["source_out_sec"] = round(src_in + left_dur * speed, 3)

    right = copy.deepcopy(target)
    right["clip_id"] = f"{clip_id}_b_{uuid.uuid4().hex[:4]}"
    right["start_sec"] = round(at_sec, 3)
    right["duration_sec"] = right_dur
    right["source_in_sec"] = round(src_in + left_dur * speed, 3)
    right["source_out_sec"] = round(right["source_in_sec"] + right_dur * speed, 3)

    clips[idx : idx + 1] = [left, right]
    tl["clips"] = clips
    return save_timeline_raw(project_id, tl, push_undo=True, action_label=f"split:{clip_id}@{at_sec:.2f}s")


def trim_clip(
    project_id: str,
    clip_id: str,
    start_sec: float | None = None,
    duration_sec: float | None = None,
    source_in_sec: float | None = None,
    speed: float | None = None,
    track: str | None = None,
) -> dict[str, Any]:
    tl = load_timeline_raw(project_id)
    for c in tl.get("clips") or []:
        if c.get("clip_id") == clip_id:
            if start_sec is not None:
                c["start_sec"] = round(max(0.0, float(start_sec)), 3)
            if duration_sec is not None:
                c["duration_sec"] = round(max(0.25, float(duration_sec)), 3)
            if source_in_sec is not None:
                c["source_in_sec"] = round(max(0.0, float(source_in_sec)), 3)
            if speed is not None:
                c["speed"] = round(max(0.25, min(4.0, float(speed))), 2)
            if track is not None:
                c["track"] = str(track)
            c["source_out_sec"] = round(float(c.get("source_in_sec", 0.0)) + float(c["duration_sec"]) * float(c.get("speed", 1.0)), 3)
            return save_timeline_raw(project_id, tl, push_undo=True, action_label=f"trim:{clip_id}")
    raise ValueError(f"Clip '{clip_id}' not found")


def update_clip(project_id: str, clip_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    tl = load_timeline_raw(project_id)
    for c in tl.get("clips") or []:
        if c.get("clip_id") == clip_id:
            for k in ("camera_motion", "transition_in", "transition_frames", "speed", "stabilize", "sfx_cue", "track"):
                if k in patch:
                    c[k] = patch[k]
            if isinstance(patch.get("motion_overlay"), dict):
                c["motion_overlay"] = {**c.get("motion_overlay", {}), **patch["motion_overlay"]}
            if isinstance(patch.get("vfx"), dict):
                c["vfx"] = {**c.get("vfx", {}), **patch["vfx"]}
            if isinstance(patch.get("color_grade"), dict):
                c["color_grade"] = {**c.get("color_grade", {}), **patch["color_grade"]}
                _recompute_clip_grade(c, str(tl.get("color_preset", "clean-commercial")))
            return save_timeline_raw(project_id, tl, push_undo=True, action_label=f"update:{clip_id}")
    raise ValueError(f"Clip '{clip_id}' not found")


def add_clip(
    project_id: str,
    asset_path: str | None = None,
    track: str = "V1",
    start_sec: float | None = None,
    duration_sec: float = 4.0,
    asset_kind: str = "image",
    overlay: dict[str, Any] | None = None,
) -> dict[str, Any]:
    tl = load_timeline_raw(project_id)
    clips = list(tl.get("clips") or [])
    if start_sec is None:
        track_clips = [c for c in clips if c.get("track", "V1") == track]
        start_sec = max((float(c["start_sec"]) + float(c["duration_sec"]) for c in track_clips), default=0.0)
    cid = f"clip_{len(clips) + 1:02d}_{uuid.uuid4().hex[:4]}"
    preset_id = str(tl.get("color_preset") or "clean-commercial")
    lut_path = str(generate_cube_lut(preset_id))
    vf, _ = build_clip_color_filter(preset_id, None)
    new_clip = {
        "clip_id": cid,
        "scene_id": f"scene_{cid}",
        "track": track,
        "asset_path": asset_path,
        "asset_kind": asset_kind,
        "start_sec": round(max(0.0, float(start_sec)), 3),
        "duration_sec": round(max(0.4, float(duration_sec)), 3),
        "source_in_sec": 0.0,
        "source_out_sec": round(max(0.4, float(duration_sec)), 3),
        "speed": 1.0,
        "stabilize": False,
        "reframe_center": [0.5, 0.5],
        "camera_motion": "ken-burns-in" if asset_kind == "image" else "static",
        "transition_in": "cross-dissolve",
        "transition_frames": 8,
        "j_cut_sec": 0.0,
        "l_cut_sec": 0.0,
        "color_grade": {"preset": preset_id, "lutPath": lut_path, "ffmpegFilter": vf},
        "motion_overlay": overlay or {"scale": 1.0, "rotation": 0.0, "opacity": 1.0, "positionX": 0.0, "positionY": 0.0},
        "vfx": {"bloom": 0.2, "grain": 0.04, "volume": 1.0, "muted": False},
        "sfx_cue": "whoosh",
    }
    clips.append(new_clip)
    tl["clips"] = sorted(clips, key=lambda x: (x.get("track", "V1"), float(x.get("start_sec", 0.0))))
    return save_timeline_raw(project_id, tl, push_undo=True, action_label=f"add_clip:{cid}")


def delete_clip(project_id: str, clip_id: str, ripple: bool = False) -> dict[str, Any]:
    tl = load_timeline_raw(project_id)
    clips = list(tl.get("clips") or [])
    victim = next((c for c in clips if c.get("clip_id") == clip_id), None)
    if victim is None:
        raise ValueError(f"Clip '{clip_id}' not found")
    v_start = float(victim["start_sec"])
    v_dur = float(victim["duration_sec"])
    v_track = victim.get("track", "V1")
    remaining = [c for c in clips if c.get("clip_id") != clip_id]
    if ripple:
        for c in remaining:
            if c.get("track", "V1") == v_track and float(c["start_sec"]) > v_start:
                c["start_sec"] = round(max(0.0, float(c["start_sec"]) - v_dur), 3)
    tl["clips"] = remaining
    return save_timeline_raw(project_id, tl, push_undo=True, action_label=f"delete:{clip_id}")


def update_timeline_global(project_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    tl = load_timeline_raw(project_id)
    for k in ("brand_name", "music_path", "voiceover_path", "captions", "markers", "visual_adjustments"):
        if k in patch:
            tl[k] = patch[k]
    if "color_preset" in patch:
        tl["color_preset"] = patch["color_preset"]
        for c in tl.get("clips") or []:
            c.setdefault("color_grade", {})["preset"] = patch["color_preset"]
            _recompute_clip_grade(c, str(patch["color_preset"]))
    if "aspect_ratio" in patch:
        tl["aspect_ratio"] = patch["aspect_ratio"]
        res_tier = "1080p" if min(int(tl.get("width", 1920)), int(tl.get("height", 1080))) >= 1000 else "720p"
        w, h = aspect_resolution(patch["aspect_ratio"], res_tier)
        tl["width"], tl["height"] = w, h
    if isinstance(patch.get("vfx_global"), dict):
        tl["vfx_global"] = {**tl.get("vfx_global", {}), **patch["vfx_global"]}
    if isinstance(patch.get("audio_mix"), dict):
        tl["audio_mix"] = {**tl.get("audio_mix", {}), **patch["audio_mix"]}
    return save_timeline_raw(project_id, tl, push_undo=True, action_label="update_global")


def undo(project_id: str) -> dict[str, Any]:
    hist = _load_history(project_id)
    if not hist["undo"]:
        return load_timeline_raw(project_id)
    curr = load_timeline_raw(project_id)
    prev = hist["undo"].pop()
    hist["redo"].append(curr)
    _save_history(project_id, hist)
    return save_timeline_raw(project_id, prev, push_undo=False, action_label="undo")


def redo(project_id: str) -> dict[str, Any]:
    hist = _load_history(project_id)
    if not hist["redo"]:
        return load_timeline_raw(project_id)
    curr = load_timeline_raw(project_id)
    nxt = hist["redo"].pop()
    hist["undo"].append(curr)
    _save_history(project_id, hist)
    return save_timeline_raw(project_id, nxt, push_undo=False, action_label="redo")


def apply_natural_edit_command(project_id: str, instruction: str, playhead_sec: float = 0.0, selected_clip_id: str | None = None) -> dict[str, Any]:
    """Execute natural-language Antigravity / AI Copilot edit commands directly on the open timeline."""
    low = instruction.strip().lower()
    tl = load_timeline_raw(project_id)
    clips = tl.get("clips") or []
    target_clip = next((c for c in clips if c.get("clip_id") == selected_clip_id), None)
    if target_clip is None and clips:
        target_clip = next((c for c in clips if float(c["start_sec"]) <= playhead_sec <= float(c["start_sec"]) + float(c["duration_sec"])), clips[0])

    # Match color look changes
    for pid in COLOR_PRESET_SPECS:
        if pid.replace("-", " ") in low or pid in low or ("teal" in low and "orange" in pid) or ("vintage" in low and "vintage" in pid) or ("luxury" in low and "luxury" in pid) or ("warm" in low and "warm" in pid):
            tl = update_timeline_global(project_id, {"color_preset": pid})
            return {"action": "color_preset", "preset": pid, "timeline": tl, "summary": f"Applied {COLOR_PRESET_SPECS[pid]['name']} LUT across sequence."}

    if "undo" in low:
        return {"action": "undo", "timeline": undo(project_id), "summary": "Undid last timeline edit."}
    if "redo" in low:
        return {"action": "redo", "timeline": redo(project_id), "summary": "Redid timeline edit."}

    # Match split at timestamp or playhead
    m_split = re.search(r"split(?:\s+clip)?(?:\s+at)?\s+(\d+(?:\.\d+)?)\s*s?", low)
    if "split" in low or "razor" in low or "cut at" in low:
        at_s = float(m_split.group(1)) if m_split else playhead_sec
        c_at = next((c for c in clips if float(c["start_sec"]) + 0.2 <= at_s <= float(c["start_sec"]) + float(c["duration_sec"]) - 0.2), None)
        if c_at:
            tl = split_clip(project_id, c_at["clip_id"], at_s)
            return {"action": "split", "at_sec": at_s, "timeline": tl, "summary": f"Split {c_at['clip_id']} at {at_s:.2f}s."}

    # Speed ramp / speed multiplier
    m_spd = re.search(r"(?:speed|rate)\s*(?:to)?\s*(\d+(?:\.\d+)?)\s*x?", low)
    if m_spd and target_clip:
        spd = max(0.25, min(4.0, float(m_spd.group(1))))
        tl = trim_clip(project_id, target_clip["clip_id"], speed=spd)
        return {"action": "speed", "speed": spd, "timeline": tl, "summary": f"Set {target_clip['clip_id']} playback speed to {spd}x."}

    # Vertical / 9:16 reframe
    if "9:16" in low or "vertical" in low or "reels" in low or "shorts" in low:
        tl = update_timeline_global(project_id, {"aspect_ratio": "9:16"})
        return {"action": "aspect_ratio", "aspect_ratio": "9:16", "timeline": tl, "summary": "Converted active timeline canvas to 9:16 vertical Shorts/Reels."}
    if "16:9" in low or "landscape" in low:
        tl = update_timeline_global(project_id, {"aspect_ratio": "16:9"})
        return {"action": "aspect_ratio", "aspect_ratio": "16:9", "timeline": tl, "summary": "Converted active timeline canvas to 16:9 widescreen."}

    # Add new title card or update lower third / title
    m_title = re.search(
        r"(?:title|lower\s*third|text)\s*[:=]?\s*[\"']([^\"']+)[\"']|(?:title|lower\s*third|text)\s*[:=]\s*([^\n]+)",
        instruction,
        re.I,
    )
    if m_title:
        txt = (m_title.group(1) or m_title.group(2) or "").strip()
        if "add title" in low and txt:
            tl = add_clip(
                project_id,
                asset_path=None,
                track="V2",
                start_sec=playhead_sec,
                duration_sec=3.5,
                asset_kind="synthetic",
                overlay={"title": txt, "subtitle": "VERSAPYX STUDIO", "opacity": 1.0, "scale": 1.0},
            )
            return {"action": "add_title", "text": txt, "timeline": tl, "summary": f"Added title overlay '{txt}' at {playhead_sec:.2f}s."}
        if target_clip:
            key = "lowerThirdTitle" if "lower" in low else "title"
            tl = update_clip(project_id, target_clip["clip_id"], {"motion_overlay": {key: txt}})
            return {"action": "overlay", "text": txt, "timeline": tl, "summary": f"Updated {target_clip['clip_id']} {key} to '{txt}'."}

    # Transition changes
    for t_kw, t_val in (
        ("whip", "whip-pan"),
        ("zoom punch", "zoom-punch"),
        ("slide", "slide-wipe"),
        ("fade", "fade-in"),
        ("dissolve", "cross-dissolve"),
        ("hard cut", "hard-cut"),
    ):
        if t_kw in low and target_clip:
            tl = update_clip(project_id, target_clip["clip_id"], {"transition_in": t_val})
            return {"action": "transition", "transition": t_val, "timeline": tl, "summary": f"Applied '{t_val}' transition to {target_clip['clip_id']}."}

    # Audio controls (mute / unmute / volume)
    if "unmute" in low and target_clip:
        tl = update_clip(project_id, target_clip["clip_id"], {"vfx": {"muted": False}})
        return {"action": "unmute", "timeline": tl, "summary": f"Unmuted {target_clip['clip_id']} audio."}
    if "mute" in low and target_clip:
        tl = update_clip(project_id, target_clip["clip_id"], {"vfx": {"muted": True}})
        return {"action": "mute", "timeline": tl, "summary": f"Muted {target_clip['clip_id']} audio."}
    m_vol = re.search(r"volume\s*(?:to)?\s*(\d+(?:\.\d+)?)\s*(%)?", low)
    if m_vol and target_clip:
        val = float(m_vol.group(1))
        vol = round(max(0.0, min(2.0, val / 100.0 if m_vol.group(2) or val > 2.0 else val)), 2)
        tl = update_clip(project_id, target_clip["clip_id"], {"vfx": {"volume": vol}})
        return {"action": "volume", "volume": vol, "timeline": tl, "summary": f"Set {target_clip['clip_id']} volume to {int(vol * 100)}%."}

    # Quick exposure / contrast / saturation tweaks
    if ("bright" in low or "darker" in low or "saturation" in low) and target_clip:
        cg = dict(target_clip.get("color_grade") or {})
        if "bright" in low:
            cg["exposure"] = round(min(1.0, float(cg.get("exposure", 0.0)) + 0.18), 2)
        elif "darker" in low:
            cg["exposure"] = round(max(-1.0, float(cg.get("exposure", 0.0)) - 0.18), 2)
        if "saturation" in low:
            cg["saturation"] = round(min(2.0, float(cg.get("saturation", 1.0)) + 0.18), 2)
        tl = update_clip(project_id, target_clip["clip_id"], {"color_grade": cg})
        return {"action": "color_adjust", "timeline": tl, "summary": f"Adjusted lighting/saturation on {target_clip['clip_id']}."}

    if ("delete" in low or "remove" in low) and target_clip:
        tl = delete_clip(project_id, target_clip["clip_id"], ripple=("ripple" in low))
        return {"action": "delete", "clip_id": target_clip["clip_id"], "timeline": tl, "summary": f"Removed {target_clip['clip_id']} from timeline."}

    if "ken burns" in low or "zoom" in low:
        if target_clip:
            tl = update_clip(project_id, target_clip["clip_id"], {"camera_motion": "ken-burns-in"})
            return {"action": "camera_motion", "timeline": tl, "summary": f"Applied Ken Burns zoom motion to {target_clip['clip_id']}."}

    return {
        "action": "advisory",
        "timeline": tl,
        "summary": "Timeline ready. Try commands like 'split at 4.5s', 'teal and orange look', 'speed 1.5x', 'switch to 9:16', 'lower third: \"Live Demo\"', or connect Antigravity via MCP for deep multi-step agent edits.",
    }


def render_edited_timeline(
    project_id: str,
    export_format: str = "mp4-h264",
    resolution: str | None = None,
    fps: int | None = None,
    use_remotion: bool = True,
    generate_fcproj: bool = True,
    progress_cb: Callable[[int, str], None] | None = None,
) -> dict[str, Any]:
    """Re-render a user/Antigravity-edited timeline without losing manual edits."""
    def emit(pct: int, msg: str) -> None:
        if progress_cb:
            progress_cb(pct, msg)

    pdir = _project_dir(project_id)
    raw_tl = load_timeline_raw(project_id)
    hw = detect_hardware()

    if resolution:
        w, h = aspect_resolution(raw_tl.get("aspect_ratio", "16:9"), resolution)
        raw_tl["width"], raw_tl["height"] = w, h
    if fps:
        raw_tl["fps"] = int(fps)

    # Ensure every clip has current filter string
    for c in raw_tl.get("clips") or []:
        _recompute_clip_grade(c, str(raw_tl.get("color_preset", "clean-commercial")))

    tl = TimelineSpec(**raw_tl)
    emit(15, f"Preparing {len(tl.clips)} edited clips & audio stems")

    # If editing an imported full video with its own embedded audio and no separate VO/music, extract audio stem seamlessly
    if (tl.audio_mix or {}).get("includeSourceAudio") and not tl.voiceover_path:
        src_aud_clips = [c for c in tl.clips if c.asset_path and c.asset_kind == "video" and not (c.vfx or {}).get("muted", False)]
        if src_aud_clips:
            vo_concat = pdir / "edited_source_audio.wav"
            parts_wav: list[Path] = []
            ff = _ffmpeg()
            for idx, c in enumerate(src_aud_clips):
                pw = pdir / f"_src_a_{idx}.wav"
                vol = float((c.vfx or {}).get("volume", 1.0)) * float((tl.audio_mix or {}).get("voGain", 1.0))
                spd = max(0.5, min(2.0, float(c.speed or 1.0)))
                af = f"atempo={spd:.3f},volume={vol:.3f},aresample=48000"
                r = subprocess.run(
                    [ff, "-y", "-ss", f"{c.source_in_sec:.3f}", "-t", f"{c.duration_sec * c.speed:.3f}", "-i", str(c.asset_path), "-vn", "-af", af, str(pw)],
                    capture_output=True,
                )
                if r.returncode == 0 and pw.exists() and pw.stat().st_size > 128:
                    parts_wav.append(pw)
            if parts_wav:
                lst = pdir / "_a_concat.txt"
                lst.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts_wav) + "\n", encoding="utf-8")
                subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vo_concat)], capture_output=True)
                if vo_concat.exists():
                    tl.voiceover_path = str(vo_concat)

    master_wav = pdir / "master_audio_edited.wav"
    mix_master_audio(tl, master_wav, pdir)

    ext_map = {"mp4-h264": ".mp4", "mp4-h265": ".mp4", "webm": ".webm", "gif": ".gif", "png-sequence": "_frames"}
    ext = ext_map.get(export_format.lower(), ".mp4")
    stamp = datetime.now(timezone.utc).strftime("%H%M%S")
    out_file = ROOT_DIR / "outputs" / f"{project_id}_edit_{stamp}_{tl.aspect_ratio.replace(':', 'x')}{ext}"

    render_info = render_project(
        timeline=tl,
        audio_path=master_wav,
        hw=hw,
        work_dir=pdir,
        out_path=out_file,
        export_format=export_format,
        use_remotion=use_remotion,
        progress_cb=emit,
    )

    sub_files = export_subtitles(tl.captions, pdir, stem="captions_edited") if tl.captions else {}
    review_dict: dict[str, Any] = {}
    if export_format.lower() in {"png", "png-sequence"}:
        qa_dict = {"passed": True, "output_path": render_info["output_path"], "warnings": []}
    else:
        emit(94, "Running 6-pass QA on edited export")
        review_dict = run_six_pass_review(
            video_path=render_info["output_path"],
            timeline=tl,
            qa_dir=pdir / "qa_frames_edited",
            captions=tl.captions,
            audio_license=tl.beat_map.model_dump() if tl.beat_map else None,
            auto_repair=True,
        )
        qa_dict = review_dict["qa_report"]

    fcproj_info: dict[str, Any] = {"created": False}
    if generate_fcproj:
        try:
            fcproj_info = export_fcproj_via_cli(tl.model_dump(), pdir / f"{project_id}.fcproj")
        except Exception as exc:
            fcproj_info = {"created": False, "error": str(exc)}

    result = {
        "project_id": project_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "prompt": f"Edited Export ({len(tl.clips)} clips)",
        "preset_id": tl.preset_id,
        "aspect_ratio": tl.aspect_ratio,
        "resolution": resolution or ("1080p" if min(tl.width, tl.height) >= 1000 else "720p"),
        "fps": tl.fps,
        "duration_sec": tl.duration_sec,
        "output_path": render_info["output_path"],
        "renderer_used": render_info["renderer_used"],
        "encoder": render_info["encoder"],
        "subtitles": sub_files,
        "fcproj": fcproj_info,
        "qa": qa_dict,
        "six_pass_review": review_dict,
        "project_dir": str(pdir),
        "hardware": hw.to_dict(),
    }
    (pdir / "project.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    save_timeline_raw(project_id, tl.model_dump(), push_undo=False, action_label="export_edited")
    record_project_outcome(
        project_id=project_id,
        preset_id=tl.preset_id,
        duration_sec=tl.duration_sec,
        brand_colors=tl.palette,
        qa_passed=bool(qa_dict.get("passed", True)),
        warnings=qa_dict.get("warnings", []),
    )
    emit(100, "Edited master export & QA complete")
    return result
