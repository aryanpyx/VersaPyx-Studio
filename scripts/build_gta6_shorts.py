"""Build 5 vertical 9:16 GTA 6 YouTube Shorts / Instagram Reels clips via FilmCraft Clipper."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.clipper.youtube_clipper import (
    detect_corner_facecam_box,
    parse_youtube_vtt_words,
    prepare_split_vertical_sources,
)
from engine.models import CaptionSegment, CaptionWord

WORK_ROOT = ROOT / "projects" / "gta6_shorts_clipper" / "clips_work"
OUT_ROOT = ROOT / "outputs" / "gta6_shorts"
VTT_PATH = ROOT / "projects" / "gta6_shorts_clipper" / "source" / "169ZzvPxvvM_audio.hi-orig.vtt"

CLIP_SPECS = [
    {
        "id": "clip_01_police_taser",
        "index": 1,
        "raw_mp4": ROOT / "projects" / "gta6_shorts_clipper" / "clips_raw" / "clip_01_police_taser_raw.mp4",
        "trim_start_sec": 1.35,
        "trim_end_sec": 38.35,
        "stream_t0": 657.710,
        "hook_tag": "GTA 6 • POLICE CHASE",
        "hook_title": "Police Ne Taser Maar Di! ⚡😂",
        "social_title": "GTA 6 Mein Police Ne Taser Maar Di 😂 | Techno Gamerz #shorts #gta6",
        "hashtags": "#gta6 #technogamerz #gta6gameplay #gaming #shorts #reels #vicecity",
    },
    {
        "id": "clip_02_tiger_cage",
        "index": 2,
        "raw_mp4": ROOT / "projects" / "gta6_shorts_clipper" / "clips_raw" / "clip_02_tiger_cage_raw.mp4",
        "trim_start_sec": 1.65,
        "trim_end_sec": 37.20,
        "stream_t0": 1330.810,
        "hook_tag": "GTA 6 • JUNGLE STEALTH",
        "hook_title": "Mission Pe Real Tiger Mil Gaya! 🐯",
        "social_title": "GTA 6 Mein Real Tiger?! Stealth Fail Moment 🐯 | Techno Gamerz #shorts #gta6",
        "hashtags": "#gta6 #technogamerz #tiger #gamingreels #shorts #gta #vicecity",
    },
    {
        "id": "clip_03_plane_escape",
        "index": 3,
        "raw_mp4": ROOT / "projects" / "gta6_shorts_clipper" / "clips_raw" / "clip_03_plane_escape_raw.mp4",
        "trim_start_sec": 1.40,
        "trim_end_sec": 34.40,
        "stream_t0": 1518.460,
        "hook_tag": "GTA 6 • ESCAPE RUN",
        "hook_title": "Seaplane Pakad Ke Bhaago! ✈️🔥",
        "social_title": "Last Second Plane Escape in GTA 6! ✈️🔥 | Techno Gamerz #shorts #gta6",
        "hashtags": "#gta6 #technogamerz #escape #gta6clips #shorts #reels #gaming",
    },
    {
        "id": "clip_04_car_crash",
        "index": 4,
        "raw_mp4": ROOT / "projects" / "gta6_shorts_clipper" / "clips_raw" / "clip_04_car_crash_raw.mp4",
        "trim_start_sec": 1.95,
        "trim_end_sec": 33.70,
        "stream_t0": 2096.710,
        "hook_tag": "GTA 6 • CAR PHYSICS",
        "hook_title": "Nayi Car Damage Nahi Honi Chahiye... 💥",
        "social_title": "Bolte Hi Car Thok Di 😂 GTA 6 Car Physics! | Techno Gamerz #shorts #gta6",
        "hashtags": "#gta6 #technogamerz #carcrash #gtaphysics #shorts #reels #funny",
    },
    {
        "id": "clip_05_camera_donut",
        "index": 5,
        "raw_mp4": ROOT / "projects" / "gta6_shorts_clipper" / "clips_raw" / "clip_05_camera_donut_raw.mp4",
        "trim_start_sec": 2.75,
        "trim_end_sec": 29.80,
        "stream_t0": 6107.810,
        "hook_tag": "GTA 6 • NEXT-GEN GRAPHICS",
        "hook_title": "Real Camera Jaise Graphics + Donut Flex! 📸🔥",
        "social_title": "GTA 6 Graphics Look Too Real! + Donut Crash 😅 | Techno Gamerz #shorts",
        "hashtags": "#gta6 #gta6graphics #technogamerz #vicecity #shorts #reels #gaming",
    },
]

HINGLISH_GLOSSARY = [
    ("लूसिया", "Lucia"),
    ("लसिया", "Lucia"),
    ("लुसिया", "Lucia"),
    ("जेसन", "Jason"),
    ("जसन", "Jason"),
    ("जैसन", "Jason"),
    ("डोनी", "Donny"),
    ("डोने", "Donny"),
    ("पुलिस", "Police"),
    ("टाइगरर्स", "Tigers"),
    ("टाइगर्स", "Tigers"),
    ("टाइगर", "Tiger"),
    ("प्लेन", "Plane"),
    ("क्रेजी", "Crazy"),
    ("क्रेज़ी", "Crazy"),
    ("एस्केप", "Escape"),
    ("डैमेज", "Damage"),
    ("रियलिस्टिक", "Realistic"),
    ("फिजिक्स", "Physics"),
    ("डोनट", "Donut"),
    ("लेजर", "Taser"),
    ("सॉरी", "Sorry"),
    ("ऑफिसर", "Officer"),
    ("मैकेनिज्म", "Mechanism"),
    ("एक्चुअली", "Actually"),
    ("इमेज", "Image"),
    ("कैमरा", "Camera"),
    ("फ्लैक्स", "Flex"),
    ("फ्लेक्स", "Flex"),
    ("प्रजन", "Prison"),
    ("[हंसी]", "😂"),
    ("[चीखने की आवाज़]", "😱"),
]


def _normalize_hinglish_word(word: str) -> str:
    out = word
    for src_tok, rep in HINGLISH_GLOSSARY:
        out = out.replace(src_tok, rep)
    return out


def _group_vtt_words_to_captions(vtt_words: list[CaptionWord], duration_sec: float, max_words: int = 4) -> list[dict]:
    words: list[CaptionWord] = []
    for w in vtt_words:
        txt = _normalize_hinglish_word(w.word.strip())
        if not txt or w.start_sec >= duration_sec - 0.12:
            continue
        words.append(
            CaptionWord(
                word=txt,
                start_sec=round(w.start_sec, 3),
                end_sec=round(min(duration_sec, w.end_sec), 3),
                speaker=None,
                highlight=bool(len(txt.strip(".,?!।")) >= 5 or txt[0:1].isupper()),
            )
        )

    cleaned = []
    buf: list[CaptionWord] = []
    idx = 1
    for i, w in enumerate(words):
        buf.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt.start_sec - w.end_sec) if nxt else 1.0
        ends_sent = w.word.endswith((".", "!", "?", "।", ","))
        if len(buf) >= max_words or gap > 0.45 or ends_sent or nxt is None:
            cleaned.append(
                {
                    "index": idx,
                    "start_sec": buf[0].start_sec,
                    "end_sec": buf[-1].end_sec,
                    "text": " ".join(x.word for x in buf),
                    "speaker": None,
                    "words": [x.model_dump() for x in buf],
                }
            )
            idx += 1
            buf.clear()
    return cleaned


def main() -> None:
    prep_only = "--prep-only" in sys.argv[1:]
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    manifest = []
    for spec in CLIP_SPECS:
        cid = spec["id"]
        cdir = WORK_ROOT / cid
        raw_mp4 = spec["raw_mp4"]
        if not raw_mp4.exists():
            raise FileNotFoundError(f"Missing raw section video: {raw_mp4}")

        facecam_box = detect_corner_facecam_box(raw_mp4)
        prep = prepare_split_vertical_sources(
            raw_mp4=raw_mp4,
            work_dir=cdir,
            trim_start_sec=spec["trim_start_sec"],
            trim_end_sec=spec["trim_end_sec"],
            facecam_box=facecam_box,
        )
        vtt_words = parse_youtube_vtt_words(
            VTT_PATH,
            window_start=spec["stream_t0"],
            window_end=spec["stream_t0"] + prep["duration_sec"],
        )
        caps = _group_vtt_words_to_captions(vtt_words, prep["duration_sec"], max_words=4)
        (cdir / "captions.json").write_text(json.dumps(caps, indent=2, ensure_ascii=False), encoding="utf-8")

        props = {
            "clip_id": cid,
            "clip_index": spec["index"],
            "total_clips": len(CLIP_SPECS),
            "width": 1080,
            "height": 1920,
            "fps": 30,
            "duration_sec": prep["duration_sec"],
            "layout": prep["layout"],
            "hook_tag": spec["hook_tag"],
            "hook_title": spec["hook_title"],
            "facecamPath": prep["facecam_mp4"],
            "gameplayPath": prep["gameplay_mp4"],
            "audioPath": prep["audio_wav"],
            "captions": caps,
        }
        props_path = cdir / "props.json"
        props_path.write_text(json.dumps(props, indent=2, ensure_ascii=False), encoding="utf-8")
        out_mp4 = OUT_ROOT / f"{cid}_9x16.mp4"

        print(
            f"[PREP] {cid}: dur={prep['duration_sec']}s layout={prep['layout']} "
            f"facecam_box={prep['facecam_box']} caps={len(caps)}",
            flush=True,
        )

        if not prep_only:
            cmd = [
                "npx.cmd" if sys.platform == "win32" else "npx",
                "tsx",
                "scripts/render_remotion.ts",
                "--comp",
                "GamingShortVertical",
                "--props",
                str(props_path),
                "--out",
                str(out_mp4),
                "--concurrency",
                "2",
            ]
            subprocess.run(cmd, cwd=str(ROOT), check=True)

        manifest.append(
            {
                "clip_id": cid,
                "index": spec["index"],
                "duration_sec": prep["duration_sec"],
                "layout": prep["layout"],
                "facecam_box": prep["facecam_box"],
                "captions_count": len(caps),
                "hook_title": spec["hook_title"],
                "social_title": spec["social_title"],
                "hashtags": spec["hashtags"],
                "output_mp4": str(out_mp4.resolve()),
                "props_json": str(props_path.resolve()),
            }
        )

    (OUT_ROOT / "shorts_manifest.json").write_text(
        json.dumps({"source_url": "https://youtu.be/169ZzvPxvvM", "clips": manifest}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Completed {len(manifest)} GTA 6 9:16 Shorts in {OUT_ROOT}")


if __name__ == "__main__":
    main()
