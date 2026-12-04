"""Integration tests for Dare-Devil02/Framecap Caption Studio, SRT sync, API routes, and browser render."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from engine.hardware import ROOT_DIR
from engine.orchestration.skill_exec import execute_skill
from engine.orchestration.skill_router import load_skill_registry, select_skills_for_brief
from engine.server import app
from engine.timeline.editor import ACTIVE_POINTER_PATH, load_timeline_raw
from integrations.py.framecap_bridge import (
    FRAMECAP_HTML,
    captions_to_srt,
    export_project_srt_for_framecap,
    import_framecap_srt_to_project,
    parse_srt,
    probe_framecap,
)
from integrations.py.unslop_bridge import probe_unslop


def _snapshot_active_pointer() -> bytes | None:
    if ACTIVE_POINTER_PATH.exists():
        return ACTIVE_POINTER_PATH.read_bytes()
    return None


def _restore_active_pointer(snapshot: bytes | None) -> None:
    if snapshot is None:
        if ACTIVE_POINTER_PATH.exists():
            ACTIVE_POINTER_PATH.unlink()
    else:
        ACTIVE_POINTER_PATH.parent.mkdir(parents=True, exist_ok=True)
        ACTIVE_POINTER_PATH.write_bytes(snapshot)


def test_framecap_probe_and_registries() -> None:
    probe = probe_framecap()
    assert probe["repo_cloned"] is True
    assert probe["html_exists"] is True
    assert probe["skill_installed"] is True
    assert probe["html_path"] and Path(probe["html_path"]).exists()
    assert probe["html_size_bytes"] > 500_000
    assert probe["studio_route"] == "/framecap"
    assert probe["license"] == "MIT"

    sreg = load_skill_registry()
    ids = {s["id"] for s in sreg["skills"]}
    assert "framecap" in ids
    assert sreg["total_skills"] >= 209

    tools = json.loads((ROOT_DIR / "TOOL_REGISTRY.json").read_text(encoding="utf-8"))
    fc_tool = tools["tools"]["framecap"]
    assert fc_tool["installed"] is True
    assert fc_tool["studio_route"] == "/framecap"
    assert fc_tool["skill_installed"] is True

    dep = json.loads((ROOT_DIR / "DEPENDENCY_MANIFEST.json").read_text(encoding="utf-8"))
    ext_names = {r["name"] for r in dep.get("extended_repositories", [])}
    assert "Framecap (Caption Studio)" in ext_names

    lic = json.loads((ROOT_DIR / "LICENSE_REPORT.json").read_text(encoding="utf-8"))
    assert any(
        "Framecap" in item.get("name", "") and "MIT" in item.get("license", "")
        for item in lic.get("extended_repo_licenses", [])
    )


def test_framecap_srt_roundtrip_and_speaker_words() -> None:
    sample_srt = (
        "\ufeff1\r\n"
        "00:00:00,500 --> 00:00:02,250\r\n"
        "[Host] Welcome to Clone & Conquer\r\n\r\n"
        "2\r\n"
        "00:00:02,500 --> 00:00:05,000\r\n"
        "[Builder] Shipping autonomous timeline tools\r\n"
    )
    parsed = parse_srt(sample_srt)
    assert len(parsed) == 2
    assert parsed[0]["speaker"] == "Host"
    assert parsed[0]["text"] == "Welcome to Clone & Conquer"
    assert parsed[0]["start_sec"] == 0.5
    assert parsed[0]["end_sec"] == 2.25
    assert len(parsed[0]["words"]) == 5
    assert parsed[0]["words"][0]["word"] == "Welcome"
    assert parsed[0]["words"][0]["highlight"] is True

    rebuilt = captions_to_srt(parsed)
    assert "[Host] Welcome to Clone & Conquer" in rebuilt
    assert "00:00:02,500 --> 00:00:05,000" in rebuilt

    reparsed = parse_srt(rebuilt)
    assert len(reparsed) == 2
    assert reparsed[1]["speaker"] == "Builder"
    assert reparsed[1]["text"] == "Shipping autonomous timeline tools"
    assert reparsed[1]["start_sec"] == 2.5
    assert reparsed[1]["end_sec"] == 5.0


def test_framecap_project_sync_skill_and_api(tmp_path: Path) -> None:
    proj_id = "_test_framecap_sync"
    proj_dir = ROOT_DIR / "projects" / proj_id
    prev_pointer = _snapshot_active_pointer()
    try:
        proj_dir.mkdir(parents=True, exist_ok=True)
        (proj_dir / "timeline.json").write_text(
            json.dumps(
                {
                    "project_id": proj_id,
                    "title": "Framecap Sync Check",
                    "duration_sec": 6.0,
                    "clips": [
                        {
                            "clip_id": "c1",
                            "source_path": "dummy.mp4",
                            "start_sec": 0.0,
                            "duration_sec": 6.0,
                        }
                    ],
                    "captions": [
                        {
                            "index": 1,
                            "start_sec": 0.25,
                            "end_sec": 2.75,
                            "text": "Initial timeline subtitle",
                            "speaker": "Speaker 1",
                            "words": [],
                        }
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        # Skill routing and execution checks
        routed = select_skills_for_brief("Open Framecap caption studio to edit captions and export srt")
        assert "framecap" in routed

        assert execute_skill("framecap", {"action": "probe"})["probe"]["html_exists"] is True
        exp = execute_skill("framecap", {"action": "export_srt", "project_id": proj_id, "out_srt": str(tmp_path / "out.srt")})
        assert exp["caption_count"] == 1
        assert Path(exp["srt_path"]).exists()
        assert "[Speaker 1] Initial timeline subtitle" in Path(exp["srt_path"]).read_text(encoding="utf-8")

        edited_srt_file = tmp_path / "edited_from_framecap.srt"
        edited_srt_file.write_text(
            "1\n00:00:00,000 --> 00:00:02,000\n[Interviewer] What did you build today\n\n"
            "2\n00:00:02,200 --> 00:00:05,500\n[Founder] Local caption studio workflow\n",
            encoding="utf-8",
        )
        imp = execute_skill("framecap", {"action": "import_srt", "project_id": proj_id, "srt_path": str(edited_srt_file)})
        assert imp["caption_count"] == 2
        assert load_timeline_raw(proj_id)["captions"][1]["text"] == "Local caption studio workflow"

        # FastAPI routes
        client = TestClient(app)
        status_resp = client.get("/api/framecap/status")
        assert status_resp.status_code == 200
        assert status_resp.json()["html_exists"] is True

        html_resp = client.get("/framecap")
        assert html_resp.status_code == 200
        assert "text/html" in html_resp.headers.get("content-type", "")
        assert "Framecap" in html_resp.text

        dl_resp = client.get(f"/api/framecap/export-srt/{proj_id}")
        assert dl_resp.status_code == 200
        assert f"{proj_id}_captions.srt" in dl_resp.headers.get("content-disposition", "")
        assert "[Interviewer] What did you build today" in dl_resp.text

        bad_resp = client.post("/api/framecap/import-srt", json={"project_id": proj_id})
        assert bad_resp.status_code == 422

        up_resp = client.post(
            "/api/framecap/import-srt",
            json={
                "project_id": proj_id,
                "srt_text": "1\n00:00:00,200 --> 00:00:03,100\nUpdated via API route\n",
            },
        )
        assert up_resp.status_code == 200
        assert up_resp.json()["caption_count"] == 1
        assert load_timeline_raw(proj_id)["captions"][0]["text"] == "Updated via API route"
    finally:
        shutil.rmtree(proj_dir, ignore_errors=True)
        _restore_active_pointer(prev_pointer)


def test_framecap_html_renders_cleanly_in_playwright() -> None:
    chrome = probe_unslop().get("chrome_executable")
    uri = FRAMECAP_HTML.resolve().as_uri()
    js = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const opts = {{ headless: true }};
  const chromePath = {json.dumps(chrome)};
  if (chromePath) opts.executablePath = chromePath;
  const browser = await chromium.launch(opts);
  const page = await browser.newPage({{ viewport: {{ width: 1280, height: 800 }} }});
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  await page.goto({json.dumps(uri)}, {{ waitUntil: 'domcontentloaded' }});
  await page.waitForSelector('#root', {{ timeout: 10000 }});
  await page.waitForTimeout(600);
  const info = await page.evaluate(() => ({{
    title: document.title,
    rootChildren: document.querySelector('#root')?.children.length || 0,
    textLen: (document.body.innerText || '').trim().length,
    sample: (document.body.innerText || '').slice(0, 600),
  }}));
  await browser.close();
  console.log(JSON.stringify({{ errors, info }}));
}})().catch(err => {{ console.error(err); process.exit(1); }});
"""
    proc = subprocess.run(
        ["node", "-e", js],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        timeout=45,
        check=True,
    )
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    assert payload["errors"] == [], payload["errors"]
    assert payload["info"]["rootChildren"] >= 1
    assert payload["info"]["textLen"] > 50
    sample_low = payload["info"]["sample"].lower()
    assert any(k in sample_low for k in ("framecap", "upload", "caption", "srt", "export")), payload["info"]["sample"]
