"""Integration tests for HeyDamir Unslop UI audit, promo craft pipeline, Studio CSS, and scripts."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from agents.creative_director import create_creative_plan
from agents.media_intelligence import analyze_single_asset
from agents.motion_graphics import enrich_motion_graphics
from agents.video_editor import build_timeline
from engine.hardware import ROOT_DIR
from engine.models import AudioBeatMap
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.pipeline import run_autonomous_pipeline
from engine.server import api_unslop_audit
from integrations.py.ffmpeg_engine import probe_media
from integrations.py.unslop_bridge import (
    audit_promo_timeline,
    audit_ui_html,
    build_unslop_story_html,
    capture_site_snapshot,
    probe_unslop,
    render_unslop_story_video,
)


def _sample_product_png(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (1280, 720), (17, 20, 28))
    dr = ImageDraw.Draw(im)
    dr.rectangle([120, 90, 1160, 630], fill=(25, 25, 27), outline=(60, 64, 72), width=2)
    dr.rectangle([160, 140, 420, 180], fill=(56, 189, 248))
    dr.text((160, 220), "Acme Console Metrics", fill=(237, 237, 237))
    im.save(path)
    return path


def test_unslop_probe_and_registries() -> None:
    probe = probe_unslop()
    assert probe["repo_cloned"] is True
    assert probe["skill_installed"] is True
    assert probe["snapshot_script"] and Path(probe["snapshot_script"]).exists()
    assert probe["story_script"] and Path(probe["story_script"]).exists()
    assert probe["playwright_present"] is True
    assert probe["chrome_executable"] and Path(probe["chrome_executable"]).exists()
    assert probe["license"] == "CC-BY-4.0"

    sreg = load_skill_registry()
    ids = {s["id"] for s in sreg["skills"]}
    assert "unslop" in ids
    assert sreg["total_skills"] >= 208

    tools = json.loads((ROOT_DIR / "TOOL_REGISTRY.json").read_text(encoding="utf-8"))
    assert tools["tools"]["unslop"]["installed"] is True

    dep = json.loads((ROOT_DIR / "DEPENDENCY_MANIFEST.json").read_text(encoding="utf-8"))
    ext_names = {r["name"] for r in dep.get("extended_repositories", [])}
    assert "Unslop (HeyDamir)" in ext_names

    lic = json.loads((ROOT_DIR / "LICENSE_REPORT.json").read_text(encoding="utf-8"))
    assert any("Unslop" in item["name"] for item in lic.get("extended_repo_licenses", []))


def test_unslop_audit_ui_html_and_studio_css() -> None:
    slop_html = (
        '<div style="background: linear-gradient(135deg, #8b5cf6, #06b6d4); box-shadow: 0 0 24px rgba(139,92,246,0.5);">'
        '<h1 style="font-weight: 900; text-transform: uppercase;">✨ Supercharge SaaS!!</h1>'
        '<button class="mt-[13px] animate-pulse transition-all">Unlock magic</button>'
        "</div>"
    )
    bad = audit_ui_html(slop_html)
    assert bad["severity"] == "heavy"
    assert bad["sign_count"] >= 5

    clean_html = (
        '<main style="background: #141415; color: #ededed;">'
        '<h1 style="font-weight: 500; font-size: 48px;">Build promo cuts from real product UI</h1>'
        '<button style="padding: 12px 16px; border: 1px solid rgba(237,237,237,0.08);">Open timeline</button>'
        "</main>"
    )
    good = audit_ui_html(clean_html)
    assert good["severity"] == "none"
    assert good["sign_count"] == 0
    assert good["score_100"] == 100

    # Verify our unslopped Studio stylesheet itself passes Unslop static audit cleanly
    studio_css_audit = audit_ui_html(ROOT_DIR / "studio" / "src" / "styles.css")
    assert studio_css_audit["sign_count"] == 0, studio_css_audit


def test_unslop_live_snapshot_and_audit(tmp_path: Path) -> None:
    src_html = tmp_path / "landing.html"
    src_html.write_text(
        "<!doctype html><html><body style='background:#0b0d14;color:#eef0f5'>"
        "<div class='p-[13px]'><h1>🚀 Supercharge your site!!</h1></div></body></html>",
        encoding="utf-8",
    )
    out_snap = tmp_path / "captured" / "original.html"
    res = capture_site_snapshot(str(src_html), out_snap, dark=True, width=1280, height=720)
    assert Path(res["html_path"]).exists()
    assert res["live_png_path"] and Path(res["live_png_path"]).exists()
    assert res["audit"]["sign_count"] >= 2


def test_unslop_promo_plan_timeline_and_story_video(tmp_path: Path) -> None:
    img = _sample_product_png(tmp_path / "product_ui.png")
    rep = analyze_single_asset(img)
    prompt = "Create a 10-second SaaS product launch promo for Acme!! Supercharge workflow!!"
    plan = create_creative_plan(prompt=prompt, assets=[rep], preset_id="saas-product-demo", duration_sec=10.0)

    assert plan.visual_direction.startswith("Unslop UI Craft")
    assert plan.typography["headingWeight"] == 500
    assert plan.typography["textCase"] == "none"
    assert plan.palette.get("accent") not in {"#8b5cf6", "#7c3aed", "#6366f1"}
    for sc in plan.scenes:
        for val in (sc.title_text, sc.subtitle_text, sc.lower_third_title, sc.lower_third_subtitle):
            assert "!" not in val
            assert "supercharge" not in val.lower()

    tl = enrich_motion_graphics(build_timeline(plan, [rep], AudioBeatMap()), tmp_path / "mg", allow_manim=False)
    assert tl.clips and all(c.motion_overlay.get("uiCraft") is True for c in tl.clips)
    assert all(c.motion_overlay.get("easing") != "overshootPunch" for c in tl.clips)
    assert audit_promo_timeline(tl.model_dump())["passed"] is True

    story_html = build_unslop_story_html(
        brand_name="Acme",
        headline="Ship clear product promos faster",
        subhead="Record real interface states without template glare or filler copy.",
        out_story_html=tmp_path / "story" / "story.html",
    )
    assert story_html.exists()
    story_res = render_unslop_story_video(story_html, tmp_path / "story" / "unslop-story.mp4")
    mp4 = Path(story_res["output_mp4"])
    assert mp4.exists() and mp4.stat().st_size > 10_000
    meta = probe_media(mp4)
    assert any(s["codec_type"] == "video" for s in meta["streams"])


def test_unslop_pipeline_e2e_routing_and_api(tmp_path: Path) -> None:
    routed = select_skills_for_brief("Create a website promo video for my SaaS landing page")
    assert "unslop" in routed

    api_res = api_unslop_audit({"html": "<button class='animate-pulse'>Supercharge!!</button>"})
    assert api_res["sign_count"] >= 2

    img = _sample_product_png(tmp_path / "saas_screen.png")
    res = run_autonomous_pipeline(
        prompt="Create a 8-second website explainer promo video for MetricFlow landing page.",
        preset_id="website-explainer",
        duration_sec=8.0,
        resolution="720p",
        use_remotion=False,
        use_openverse=False,
        asset_paths=[str(img)],
        project_id="test_unslop_promo",
    )
    assert Path(res["output_path"]).exists()
    assert res["unslop_audit"] is not None and res["unslop_audit"]["passed"] is True
    assert (Path(res["project_dir"]) / "unslop_audit.json").exists()
    assert res["six_pass_review"]["unslop_audit"]["passed"] is True
