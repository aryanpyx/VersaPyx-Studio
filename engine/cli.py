"""Part 11: FilmCraft 2.0 Production CLI supporting all autonomous editing, voice, long-form, review, resume, and repurpose commands."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from agents.media_intelligence import scan_workspace_media
from agents.sound_designer import select_or_prepare_music
from agents.video_editor import build_timeline
from agents.creative_director import create_creative_plan
from engine.hardware import ROOT_DIR, detect_hardware, estimate_render_budget
from engine.media_intel import SearchableMediaIndex, classify_raw_footage_groups
from engine.orchestration.modes import (
    analyze_reference_video,
    repurpose_video,
    restore_footage_conservative,
    run_longform_documentary_mode,
    run_voiceover_video_mode,
)
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.pipeline import run_autonomous_pipeline
from engine.quality.review import run_six_pass_review
from engine.timeline.longform import LongFormProject, build_longform_hierarchy, parse_duration_string, render_longform_chunked
from engine.voice.engine import VoiceEngine, synthesize_longform_narration
from integrations.py.ffmpeg_engine import aspect_resolution, transcode_output
from presets import list_preset_summaries


def _cb(pct: int, msg: str) -> None:
    print(f"[{pct:3d}%] {msg}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(prog="versapyx", description="VersaPyx Studio Autonomous AI Video Production CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Inspect hardware, encoders, CUDA, Python/Node, and tools")
    sub.add_parser("presets", help="List all 20 base presets and 30 style profiles")
    sub.add_parser("scan", help="Scan workspace raw media")
    sub.add_parser("skills", help="List registered FilmCraft skills")

    # Part 11: ingest
    p_ing = sub.add_parser("ingest", help="Ingest and group raw media from a folder")
    p_ing.add_argument("--input", default="./inputs", help="Input directory to scan")

    # Part 11: analyze
    p_ana = sub.add_parser("analyze", help="Analyze project media and build searchable index")
    p_ana.add_argument("--project", default="default-project")
    p_ana.add_argument("--input", default=None)

    # Part 11: search
    p_sea = sub.add_parser("search", help="Semantic search across indexed footage")
    p_sea.add_argument("query")
    p_sea.add_argument("--top", type=int, default=5)

    # Part 11: storyboard
    p_sb = sub.add_parser("storyboard", help="Generate storyboard for a project")
    p_sb.add_argument("--project", required=True)
    p_sb.add_argument("--prompt", default="Create a cinematic highlight edit")
    p_sb.add_argument("--preset", default="auto")
    p_sb.add_argument("--duration", default="30s")

    # Part 11: edit
    p_ed = sub.add_parser("edit", help="Generate non-destructive editing timeline")
    p_ed.add_argument("--project", required=True)
    p_ed.add_argument("--style", default="cinematic-documentary")
    p_ed.add_argument("--prompt", default="Create a balanced story edit")
    p_ed.add_argument("--duration", default="30s")

    # Part 11: voice
    p_vo = sub.add_parser("voice", help="Generate local AI narration (English/Hindi/Hinglish)")
    p_vo.add_argument("--script", required=True, help="Path to script .txt or raw text string")
    p_vo.add_argument("--language", default="en", choices=["en", "en-in", "hi", "hinglish"])
    p_vo.add_argument("--preset", default="documentary-narrator")
    p_vo.add_argument("--out", default="outputs/voice_narration")

    # Part 11: render
    p_ren = sub.add_parser("render", help="Render a project (short or 60-120m long-form)")
    p_ren.add_argument("--project", required=True)
    p_ren.add_argument("--duration", default="30s")
    p_ren.add_argument("--resolution", default="1080p", choices=["720p", "1080p", "1440p", "4k"])
    p_ren.add_argument("--fps", type=int, default=30, choices=[24, 30, 60])
    p_ren.add_argument("--synthetic", action="store_true", help="Allow synthetic frames for long-form stress benchmarks")

    # Part 11: review
    p_rev = sub.add_parser("review", help="Run 6-pass professional quality review on project output")
    p_rev.add_argument("--project", required=True)

    # Part 11: resume
    p_res = sub.add_parser("resume", help="Resume an interrupted long-form chunked render from checkpoint")
    p_res.add_argument("--project", required=True)

    # Part 11: export
    p_exp = sub.add_parser("export", help="Export project master to specific delivery format")
    p_exp.add_argument("--project", required=True)
    p_exp.add_argument("--format", default="mp4-h264")
    p_exp.add_argument("--out", default=None)

    # Part 11: repurpose
    p_rep = sub.add_parser("repurpose", help="Smart repurpose video to reels/shorts/square/teaser")
    p_rep.add_argument("--input", required=True)
    p_rep.add_argument("--format", default="reels", choices=["reels", "shorts", "square", "trailer", "teaser"])

    # Part 11: auto + run
    for name in ("auto", "run"):
        p_auto = sub.add_parser(name, help="End-to-end autonomous pipeline from inputs + prompt")
        p_auto.add_argument("--input", default=None)
        p_auto.add_argument("--prompt", required=True)
        p_auto.add_argument("--preset", default="auto")
        p_auto.add_argument("--aspect", default=None, choices=["16:9", "9:16", "1:1"])
        p_auto.add_argument("--resolution", default="1080p", choices=["720p", "1080p", "1440p", "4k"])
        p_auto.add_argument("--fps", type=int, default=None, choices=[24, 30, 60])
        p_auto.add_argument("--duration", default="30s")
        p_auto.add_argument("--language", default="en", choices=["en", "hi", "hinglish"])
        p_auto.add_argument("--color", default=None)
        p_auto.add_argument("--music", default=None)
        p_auto.add_argument("--voiceover", default=None)
        p_auto.add_argument("--script", default=None)
        p_auto.add_argument("--reference", default=None)
        p_auto.add_argument("--format", default="mp4-h264")
        p_auto.add_argument("--no-remotion", action="store_true")
        p_auto.add_argument("--no-openverse", action="store_true")
        p_auto.add_argument("--blender", action="store_true")
        p_auto.add_argument("--synthetic", action="store_true")

    # Skill direct invocation
    p_sk = sub.add_parser("skill", help="Execute a specific FilmCraft skill by ID")
    p_sk.add_argument("skill_id")
    p_sk.add_argument("--params", default="{}")

    # Launch Studio UI / API Server
    for srv_name in ("serve", "studio"):
        p_srv = sub.add_parser(srv_name, help="Launch VersaPyx Studio web UI & FastAPI server")
        p_srv.add_argument("--port", type=int, default=8420)
        p_srv.add_argument("--host", default="127.0.0.1")
        p_srv.add_argument("--window", action="store_true", help="Open native browser app window")

    args = parser.parse_args()

    if args.cmd == "doctor":
        print(json.dumps(detect_hardware(save_profile=True).to_dict(), indent=2))
    elif args.cmd == "presets":
        print(json.dumps(list_preset_summaries(), indent=2))
    elif args.cmd == "skills":
        reg = load_skill_registry()
        print(json.dumps({"total": reg.get("total_skills", 0), "sample": reg.get("skills", [])[:15]}, indent=2))
    elif args.cmd == "skill":
        print(json.dumps(execute_skill(args.skill_id, json.loads(args.params)), indent=2))
    elif args.cmd == "scan":
        print(json.dumps([r.model_dump() for r in scan_workspace_media()], indent=2))
    elif args.cmd == "ingest":
        in_dir = Path(args.input)
        reps = scan_workspace_media([in_dir] if in_dir.exists() else None)
        grouped = classify_raw_footage_groups(reps)
        idx = SearchableMediaIndex()
        idx_info = idx.build_index(reps)
        print(json.dumps({"grouped": grouped, "index": idx_info}, indent=2))
    elif args.cmd == "analyze":
        extra = [Path(args.input)] if args.input and Path(args.input).exists() else None
        reps = scan_workspace_media(extra)
        proj_dir = ROOT_DIR / "projects" / args.project
        proj_dir.mkdir(parents=True, exist_ok=True)
        (proj_dir / "media_report.json").write_text(json.dumps([r.model_dump() for r in reps], indent=2), encoding="utf-8")
        SearchableMediaIndex().build_index(reps)
        print(json.dumps({"project": args.project, "assets_analyzed": len(reps)}, indent=2))
    elif args.cmd == "search":
        idx = SearchableMediaIndex()
        if not (idx.index_dir / "media_index.json").exists():
            idx.build_index(scan_workspace_media())
        print(json.dumps(idx.search(args.query, top_k=args.top), indent=2))
    elif args.cmd == "storyboard":
        dur_s = parse_duration_string(args.duration)
        reps = scan_workspace_media()
        plan = create_creative_plan(args.prompt, reps, preset_id=args.preset, duration_sec=dur_s, project_id=args.project)
        proj_dir = ROOT_DIR / "projects" / args.project
        proj_dir.mkdir(parents=True, exist_ok=True)
        (proj_dir / "storyboard.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        print(plan.model_dump_json(indent=2))
    elif args.cmd == "edit":
        dur_s = parse_duration_string(args.duration)
        reps = scan_workspace_media()
        plan = create_creative_plan(args.prompt, reps, preset_id=args.style, duration_sec=dur_s, project_id=args.project)
        proj_dir = ROOT_DIR / "projects" / args.project
        proj_dir.mkdir(parents=True, exist_ok=True)
        bm = select_or_prepare_music(plan.preset_id, dur_s, proj_dir, prefer_openverse=False)
        tl = build_timeline(plan, reps, bm)
        (proj_dir / "timeline.json").write_text(tl.model_dump_json(indent=2), encoding="utf-8")
        print(json.dumps({"project": args.project, "clips": len(tl.clips), "duration_sec": tl.duration_sec}, indent=2))
    elif args.cmd == "voice":
        sp = Path(args.script)
        txt = sp.read_text(encoding="utf-8") if sp.exists() else args.script
        res = synthesize_longform_narration(txt, Path(args.out), preset=args.preset, language=args.language)
        print(json.dumps(res, indent=2))
    elif args.cmd == "render":
        dur_s = parse_duration_string(args.duration)
        if dur_s >= 300.0:
            res = run_longform_documentary_mode(args.project, args.project, dur_s, args.resolution, args.fps, allow_synthetic_stress=args.synthetic)
        else:
            res = run_autonomous_pipeline(f"Render {args.project}", duration_sec=dur_s, resolution=args.resolution, fps=args.fps, project_id=args.project, progress_cb=_cb)
        print(json.dumps(res, indent=2))
    elif args.cmd == "resume":
        ckpt = ROOT_DIR / "checkpoints" / args.project / "checkpoint_state.json"
        if not ckpt.exists():
            raise FileNotFoundError(f"No checkpoint found for project '{args.project}' at {ckpt}")
        saved = json.loads(ckpt.read_text(encoding="utf-8"))
        pdata = saved["project"]
        from engine.timeline.longform import LongFormChapter, LongFormShot

        chapters = [
            LongFormChapter(
                chapter_id=c["chapter_id"],
                act_index=c["act_index"],
                chapter_index=c["chapter_index"],
                title=c["title"],
                start_frame=c["start_frame"],
                duration_frames=c["duration_frames"],
                shots=[LongFormShot(**s) for s in c["shots"]],
                checkpoint_video=c.get("checkpoint_video"),
                verified=c.get("verified", False),
            )
            for c in pdata["chapters"]
        ]
        proj = LongFormProject(
            project_id=pdata["project_id"],
            title=pdata["title"],
            fps=pdata["fps"],
            width=pdata["width"],
            height=pdata["height"],
            target_duration_sec=pdata["target_duration_sec"],
            actual_duration_sec=pdata["actual_duration_sec"],
            acts_count=pdata["acts_count"],
            chapters=chapters,
        )
        out_mp4 = ROOT_DIR / "outputs" / f"{args.project}_resumed.mp4"
        print(json.dumps(render_longform_chunked(proj, out_mp4, progress_cb=_cb), indent=2))
    elif args.cmd == "review":
        proj_dir = ROOT_DIR / "projects" / args.project
        pjson = json.loads((proj_dir / "project.json").read_text(encoding="utf-8"))
        tl_data = json.loads((proj_dir / "timeline.json").read_text(encoding="utf-8"))
        from engine.models import TimelineSpec
        tl = TimelineSpec(**tl_data)
        rev = run_six_pass_review(pjson["output_path"], tl, proj_dir / "qa_frames", captions=tl.captions, audio_license=pjson.get("audio_license"))
        print(json.dumps(rev, indent=2))
    elif args.cmd == "export":
        proj_dir = ROOT_DIR / "projects" / args.project
        pjson = json.loads((proj_dir / "project.json").read_text(encoding="utf-8"))
        src = pjson["output_path"]
        out_target = Path(args.out) if args.out else (ROOT_DIR / "outputs" / f"{args.project}_export_{args.format}.mp4")
        hw = detect_hardware()
        exported = transcode_output(src, out_target, fmt=args.format, fps=int(pjson.get("fps", 30)), use_nvenc=(hw.preferred_video_encoder == "h264_nvenc"))
        print(json.dumps({"exported": str(exported)}, indent=2))
    elif args.cmd == "repurpose":
        print(json.dumps(repurpose_video(args.input, args.format), indent=2))
    elif args.cmd in {"auto", "run"}:
        dur_s = parse_duration_string(args.duration)
        if getattr(args, "reference", None):
            ref_info = analyze_reference_video(args.reference)
            if args.preset == "auto":
                args.preset = ref_info["recommended_preset"]
        if dur_s >= 300.0:
            res = run_longform_documentary_mode(
                project_id=f"doc_{int(dur_s)}s",
                title=args.prompt[:60],
                duration=dur_s,
                resolution=args.resolution,
                fps=args.fps or 24,
                allow_synthetic_stress=bool(getattr(args, "synthetic", False)),
            )
        else:
            extra_paths = None
            if getattr(args, "input", None) and Path(args.input).exists():
                extra_paths = [str(p) for p in Path(args.input).rglob("*") if p.is_file()]
            res = run_autonomous_pipeline(
                prompt=args.prompt,
                preset_id=args.preset,
                aspect_ratio=args.aspect,
                resolution=args.resolution,
                fps=args.fps,
                duration_sec=dur_s,
                language=args.language,
                color_preset=args.color,
                music_path=args.music,
                voiceover_path=args.voiceover,
                script_text=args.script,
                export_format=args.format,
                use_remotion=not args.no_remotion,
                use_openverse=not args.no_openverse,
                use_blender=args.blender,
                asset_paths=extra_paths,
                progress_cb=_cb,
            )
        print(json.dumps(res, indent=2))


    elif args.cmd in {"serve", "studio"}:
        if args.window:
            from engine.desktop_app import main as desktop_main

            desktop_main()
        else:
            import uvicorn

            uvicorn.run("engine.server:app", host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
