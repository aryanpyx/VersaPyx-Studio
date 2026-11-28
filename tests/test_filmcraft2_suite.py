"""Part 15 & Phase 11: FilmCraft 2.0 Automated Validation & Progressive Stress Test Suite."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
from PIL import Image, ImageDraw

from agents.media_intelligence import analyze_single_asset
from engine.editorial.brain import AutonomousEditorialBrain
from engine.hardware import ROOT_DIR, detect_hardware
from engine.media_intel import SearchableMediaIndex, sync_multicam_by_audio
from engine.orchestration.modes import repurpose_video, restore_footage_conservative
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.pipeline import run_autonomous_pipeline
from engine.timeline.longform import build_longform_hierarchy, render_longform_chunked
from engine.voice.engine import VoiceEngine, synthesize_longform_narration
from integrations.py.ffmpeg_engine import probe_media

FIXTURE_DIR = ROOT_DIR / "tests" / "fixtures"
TEST_OUT_DIR = ROOT_DIR / "outputs" / "test_suite"


def _ffmpeg() -> str:
    return shutil.which(os.environ.get("FFMPEG_PATH", "ffmpeg")) or "ffmpeg"


@pytest.fixture(scope="session")
def test_media() -> dict[str, Path]:
    """Create non-destructive synthetic licensed test images, clips, logo, and dual-cam audio fixtures."""
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    TEST_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 3 distinct 1920x1080 images (venue, coding, winners)
    specs = [
        ("venue_stage.png", (18, 28, 52), "OSEN HACKATHON VENUE"),
        ("builders_coding.png", (28, 22, 46), "BUILDERS CODING LIVE"),
        ("winners_celebration.png", (44, 24, 18), "DEMO STAGE & WINNERS"),
    ]
    imgs: list[Path] = []
    for fname, bg, label in specs:
        p = FIXTURE_DIR / fname
        if not p.exists():
            im = Image.new("RGB", (1920, 1080), bg)
            dr = ImageDraw.Draw(im)
            for k in range(0, 1920, 120):
                dr.line([(k, 0), (k, 1080)], fill=(255, 255, 255), width=1)
            dr.rectangle([280, 260, 1640, 820], outline=(56, 189, 248), width=6)
            dr.ellipse([860, 420, 1060, 620], fill=(255, 94, 26))
            dr.text((680, 320), label, fill=(248, 250, 252))
            im.save(p)
        imgs.append(p)

    # Logo PNG
    logo = FIXTURE_DIR / "osen_logo.png"
    if not logo.exists():
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([32, 32, 480, 480], radius=96, fill=(255, 94, 26, 255), outline=(255, 214, 10, 255), width=12)
        dr.text((175, 235), "OSEN", fill=(255, 255, 255, 255))
        im.save(logo)

    # Sample 4s H.264 clip with audio
    clip1 = FIXTURE_DIR / "clip_stage.mp4"
    if not clip1.exists():
        subprocess.run(
            [
                _ffmpeg(), "-y",
                "-f", "lavfi", "-t", "4", "-i", "testsrc2=size=1280x720:rate=30",
                "-f", "lavfi", "-t", "4", "-i", "sine=frequency=440:sample_rate=48000,volume=0.2",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                str(clip1),
            ],
            check=True,
            capture_output=True,
        )

    # Dual-camera audio-offset sync fixtures (cam2 delayed by 1.5s)
    cam1 = FIXTURE_DIR / "cam1_sync.mp4"
    cam2 = FIXTURE_DIR / "cam2_sync.mp4"
    if not cam1.exists() or not cam2.exists():
        sr = 16000
        sig1 = np.zeros(sr * 5, dtype=np.float32)
        # Sharp clap/tone burst at t=1.0s
        burst_t = np.linspace(0, 0.25, int(sr * 0.25), endpoint=False)
        burst = (np.sin(2 * np.pi * 880 * burst_t) * np.hanning(len(burst_t))).astype(np.float32)
        sig1[sr * 1 : sr * 1 + len(burst)] = burst
        sig2 = np.zeros(sr * 5, dtype=np.float32)
        sig2[int(sr * 2.5) : int(sr * 2.5) + len(burst)] = burst
        w1 = FIXTURE_DIR / "cam1.wav"
        w2 = FIXTURE_DIR / "cam2.wav"
        sf.write(str(w1), sig1, sr)
        sf.write(str(w2), sig2, sr)
        subprocess.run([_ffmpeg(), "-y", "-f", "lavfi", "-t", "5", "-i", "color=c=navy:s=640x360:r=24", "-i", str(w1), "-c:v", "libx264", "-c:a", "aac", "-shortest", str(cam1)], check=True, capture_output=True)
        subprocess.run([_ffmpeg(), "-y", "-f", "lavfi", "-t", "5", "-i", "color=c=maroon:s=640x360:r=24", "-i", str(w2), "-c:v", "libx264", "-c:a", "aac", "-shortest", str(cam2)], check=True, capture_output=True)

    return {"imgs": imgs, "logo": logo, "clip1": clip1, "cam1": cam1, "cam2": cam2}


def test_skills_registry_and_router() -> None:
    reg = load_skill_registry()
    assert reg["specialized_2_0_count"] == 150
    assert reg["total_skills"] >= 164
    routed = select_skills_for_brief("Create a 60m Hindi documentary with 3D logo", duration_sec=3600, has_speech=True)
    assert "filmcraft-long-form-director" in routed
    assert "filmcraft-hindi-voice-generation" in routed
    res = execute_skill("filmcraft-resource-budgeting", {"duration_sec": 3600, "resolution": "1080p"})
    assert res["estimated_output_mb"] > 0


def test_01_and_15_short_15s_mixed_video_and_six_pass_qa(test_media: dict) -> None:
    """Test 1 & Phase 11 15s demo + Test 15 6-pass review (landscape 16:9)."""
    assets = [str(p) for p in test_media["imgs"]] + [str(test_media["clip1"]), str(test_media["logo"])]
    res = run_autonomous_pipeline(
        prompt="Create a 15-second hackathon aftermovie with energetic music, typography, captions, and finish with an animated OSEN logo.",
        preset_id="hackathon-aftermovie",
        aspect_ratio="16:9",
        resolution="720p",
        fps=30,
        duration_sec=15.0,
        script_text="Welcome to the OSEN Hackathon. Builders shipping live prototypes.",
        use_remotion=True,
        use_openverse=False,
        asset_paths=assets,
        project_id="test_15s_demo",
    )
    out = Path(res["output_path"])
    assert out.exists() and out.stat().st_size > 10_000
    meta = probe_media(out)
    v_stream = next(s for s in meta["streams"] if s["codec_type"] == "video")
    assert int(v_stream["width"]) == 1280 and int(v_stream["height"]) == 720
    assert res["qa"]["passed"] is True
    assert res["six_pass_review"]["overall_passed"] is True


def test_02_60s_cinematic_aftermovie(test_media: dict) -> None:
    """Test 2: 60-second cinematic event aftermovie at 1080p."""
    assets = [str(p) for p in test_media["imgs"]] + [str(test_media["clip1"])]
    res = run_autonomous_pipeline(
        prompt="Create a 60-second cinematic hackathon aftermovie in 1080p.",
        preset_id="hackathon-aftermovie",
        aspect_ratio="16:9",
        resolution="1080p",
        fps=30,
        duration_sec=60.0,
        use_remotion=False,  # fast FFmpeg path for 60s test while Remotion is verified in Test 1
        use_openverse=False,
        asset_paths=assets,
        project_id="test_60s_aftermovie",
    )
    out = Path(res["output_path"])
    assert out.exists()
    dur = float(probe_media(out)["format"]["duration"])
    assert 54.0 <= dur <= 66.0


def test_03_to_07_longform_hierarchy_and_120m_stress(test_media: dict) -> None:
    """Tests 3, 4, 5, 6, 7: 5m, 10m, 30m, 60m, and 120m hierarchical timeline & synthetic chunked render."""
    reports = [analyze_single_asset(test_media["clip1"])]
    for mins in (5, 10, 30, 60):
        proj = build_longform_hierarchy(f"test_{mins}m", f"Test {mins}m", reports, mins * 60.0, allow_synthetic_stress=True)
        assert abs(proj.actual_duration_sec - mins * 60.0) <= 5.0
        assert len(proj.chapters) >= 3

    # Full real 120-minute (7200s) synthetic chunked MP4 stress render + FFprobe check
    proj_120 = build_longform_hierarchy(
        "test_120m_stress",
        "120m Infrastructure Stress",
        [],
        7200.0,
        width=640,
        height=360,
        fps=24,
        chapter_len_sec=900.0,
        allow_synthetic_stress=True,
    )
    out_120 = TEST_OUT_DIR / "test_120m_stress.mp4"
    res_120 = render_longform_chunked(proj_120, out_120)
    assert Path(res_120["output_path"]).exists()
    dur = float(probe_media(out_120)["format"]["duration"])
    assert dur >= 7190.0


def test_08_multilingual_voice_en_hi_hinglish() -> None:
    """Test 8: English, Hindi, and Hinglish chunked local voice generation."""
    for lang, preset, text in [
        ("en", "documentary-narrator", "# Intro\nFilmCraft builds autonomous documentaries locally."),
        ("hi", "hindi-narrator", "# Parichay\nNamaste doston, aaj hum AI video editing dekhenge."),
        ("hinglish", "hinglish-narrator", "# Demo\nYeh FilmCraft engine real-time editing aur color grading karta hai."),
    ]:
        manifest = synthesize_longform_narration(text, TEST_OUT_DIR / f"voice_{lang}", preset=preset, language=lang)
        wav = Path(manifest["master_wav"])
        assert wav.exists() and wav.stat().st_size > 2000


def test_09_multicam_audio_sync(test_media: dict) -> None:
    """Test 9: Multi-camera audio cross-correlation sync."""
    res = sync_multicam_by_audio([test_media["cam1"], test_media["cam2"]])
    assert len(res) == 2
    assert abs(abs(res[1]["offset_sec"]) - 1.5) < 0.25


def test_10_interrupted_render_recovery() -> None:
    """Test 10: Interrupt at chapter 2 and resume cleanly from validated checkpoints."""
    proj = build_longform_hierarchy("test_resume_ckpt", "Resume Check", [], 24.0, width=640, height=360, fps=24, chapter_len_sec=6.0, allow_synthetic_stress=True)
    out_p = TEST_OUT_DIR / "test_resumed.mp4"
    ckpt_dir = ROOT_DIR / "checkpoints" / "test_resume_ckpt"
    if ckpt_dir.exists():
        shutil.rmtree(ckpt_dir)

    with pytest.raises(RuntimeError):
        render_longform_chunked(proj, out_p, simulate_interrupt_after_chapter=2)

    resumed = render_longform_chunked(proj, out_p)
    assert resumed["chapters_resumed_from_checkpoint"] == 2
    assert out_p.exists()


def test_11_and_12_cpu_and_gpu_compatibility(test_media: dict) -> None:
    """Tests 11 & 12: Verify CPU libx264 and NVIDIA NVENC compatibility."""
    hw = detect_hardware()
    # Test 11: CPU-only forced
    os.environ["FILMCRAFT_NVENC"] = "off"
    try:
        res_cpu = run_autonomous_pipeline(
            prompt="Quick 8s CPU compatibility check.",
            duration_sec=8.0,
            resolution="720p",
            use_remotion=False,
            use_openverse=False,
            asset_paths=[str(test_media["imgs"][0])],
            project_id="test_cpu_only",
        )
        assert res_cpu["encoder"] == "libx264"
        assert Path(res_cpu["output_path"]).exists()
    finally:
        os.environ["FILMCRAFT_NVENC"] = "auto"

    # Test 12: GPU NVENC if hardware present
    if not hw.nvenc_h264:
        pytest.skip("Hardware NVENC unavailable on this host")
    res_gpu = run_autonomous_pipeline(
        prompt="Quick 8s NVENC GPU compatibility check.",
        duration_sec=8.0,
        resolution="720p",
        use_remotion=False,
        use_openverse=False,
        asset_paths=[str(test_media["imgs"][0])],
        project_id="test_gpu_nvenc",
    )
    assert res_gpu["encoder"] == "h264_nvenc"
    assert Path(res_gpu["output_path"]).exists()


def test_13_1080p_and_4k_export(test_media: dict) -> None:
    """Test 13: Verify real 1080p and 4K (3840x2160) exports."""
    for res_tier, exp_w, exp_h in [("1080p", 1920, 1080), ("4k", 3840, 2160)]:
        r = run_autonomous_pipeline(
            prompt=f"Render {res_tier} clarity check.",
            duration_sec=6.0,
            resolution=res_tier,
            use_remotion=False,
            use_openverse=False,
            asset_paths=[str(test_media["imgs"][0])],
            project_id=f"test_res_{res_tier}",
        )
        meta = probe_media(r["output_path"])
        vs = next(s for s in meta["streams"] if s["codec_type"] == "video")
        assert int(vs["width"]) == exp_w and int(vs["height"]) == exp_h


def test_14_repurposing_and_multi_aspect(test_media: dict) -> None:
    """Test 14 & Phase 11: Repurpose 16:9 to 9:16 Reels and 1:1 Square + conservative restoration."""
    rep_reels = repurpose_video(test_media["clip1"], "reels", out_dir=TEST_OUT_DIR)
    rep_sq = repurpose_video(test_media["clip1"], "square", out_dir=TEST_OUT_DIR)
    assert rep_reels["width"] == 1080 and rep_reels["height"] == 1920
    assert rep_sq["width"] == 1080 and rep_sq["height"] == 1080

    rest = restore_footage_conservative(test_media["clip1"], out_path=TEST_OUT_DIR / "restored.mp4")
    assert Path(rest["output_path"]).exists()

    # Verify editorial brain & semantic media search
    reports = [analyze_single_asset(p) for p in test_media["imgs"]]
    idx = SearchableMediaIndex()
    idx.build_index(reports)
    hits = idx.search("coding builders")
    assert hits and "builders_coding" in hits[0]["filename"]
    ranked = AutonomousEditorialBrain().score_assets(reports, "hackathon builders coding")
    assert len(ranked) == len(reports)
