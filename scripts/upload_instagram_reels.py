#!/usr/bin/env python3
"""
Upload GTA 6 clips as Instagram Reels.

Uses instagrapi (unofficial Instagram API client) for direct upload.

⚠️ IMPORTANT SECURITY NOTE:
  - Uses your Instagram username/password directly
  - Instagram may flag automated logins — use at your own risk
  - Two-Factor Authentication must be handled manually on first login
  - Consider using a secondary/creator account

Setup:
  Set environment variables:
    INSTAGRAM_USERNAME=your_username
    INSTAGRAM_PASSWORD=your_password

Usage:
  python scripts/upload_instagram_reels.py                    # Upload all 5
  python scripts/upload_instagram_reels.py --clip 1           # Upload clip 1 only
  python scripts/upload_instagram_reels.py --schedule          # Show schedule only
  python scripts/upload_instagram_reels.py --dry-run           # Validate without uploading
"""

import json, os, sys, time, argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "outputs" / "gta6_shorts" / "shorts_manifest.json"
SESSION_PATH = ROOT / "scripts" / "instagram_session.json"

# ── Posting Schedule (IST, staggered from YouTube by 2 hours) ────────
SCHEDULE_TEMPLATE = [
    {"day_offset": 0, "time_ist": "20:30", "note": "Day 1 - Evening prime (8:30 PM IST)"},
    {"day_offset": 1, "time_ist": "14:00", "note": "Day 2 - Afternoon (2:00 PM IST)"},
    {"day_offset": 2, "time_ist": "21:00", "note": "Day 3 - Night prime (9:00 PM IST)"},
    {"day_offset": 3, "time_ist": "17:00", "note": "Day 4 - Evening (5:00 PM IST)"},
    {"day_offset": 4, "time_ist": "22:00", "note": "Day 5 - Late night (10:00 PM IST)"},
]


def load_manifest():
    with open(MANIFEST, "r", encoding="utf-8") as f:
        return json.load(f)


def build_schedule(start_date=None):
    if start_date is None:
        ist = timezone(timedelta(hours=5, minutes=30))
        start_date = (datetime.now(ist) + timedelta(days=1)).date()

    manifest = load_manifest()
    schedule = []
    for clip, slot in zip(manifest["clips"], SCHEDULE_TEMPLATE):
        h, m = map(int, slot["time_ist"].split(":"))
        ist = timezone(timedelta(hours=5, minutes=30))
        publish_dt = datetime.combine(
            start_date + timedelta(days=slot["day_offset"]),
            datetime.min.time().replace(hour=h, minute=m),
            tzinfo=ist,
        )
        # Instagram caption with hashtags
        caption = (
            f"🎮 {clip['hook_title']}\n\n"
            f"{clip['social_title']}\n\n"
            f"Watch the full stream: youtube.com/watch?v=169ZzvPxvvM\n\n"
            f"{clip['hashtags']} #gamingclips #gta6memes #gta6india "
            f"#technogamerzfan #gamingshorts #indiangaming #hindigaming"
        )
        schedule.append({
            "clip_id": clip["clip_id"],
            "index": clip["index"],
            "caption": caption,
            "output_mp4": clip["output_mp4"],
            "publish_at_ist": publish_dt.strftime("%Y-%m-%d %H:%M IST"),
            "note": slot["note"],
        })
    return schedule


def print_schedule(schedule):
    print("\n" + "=" * 72)
    print("  📸 Instagram Reels Posting Schedule")
    print("=" * 72)
    for s in schedule:
        print(f"\n  🎬 Clip {s['index']}: {s['clip_id']}")
        print(f"     Caption: {s['caption'][:80]}...")
        print(f"     Time:  {s['publish_at_ist']}")
        print(f"     File:  {Path(s['output_mp4']).name}")
    print("\n" + "=" * 72)


def login_instagram():
    """Login to Instagram using instagrapi."""
    from instagrapi import Client

    username = os.environ.get("INSTAGRAM_USERNAME", "")
    password = os.environ.get("INSTAGRAM_PASSWORD", "")

    if not username or not password:
        print("\n❌ Instagram credentials not set!")
        print("\nSet environment variables:")
        print("  $env:INSTAGRAM_USERNAME = 'your_username'")
        print("  $env:INSTAGRAM_PASSWORD = 'your_password'")
        print("\nThen run this script again.")
        sys.exit(1)

    cl = Client()

    # Load existing session if available
    if SESSION_PATH.exists():
        try:
            cl.load_settings(str(SESSION_PATH))
            cl.login(username, password)
            print("✅ Resumed Instagram session")
            return cl
        except Exception:
            pass

    # Fresh login
    print(f"🔐 Logging in as @{username}...")
    try:
        cl.login(username, password)
        cl.dump_settings(str(SESSION_PATH))
        print("✅ Instagram login successful!")
    except Exception as e:
        print(f"❌ Login failed: {e}")
        print("\nIf you have 2FA enabled, you may need to handle the challenge manually.")
        sys.exit(1)

    return cl


def upload_reel(cl, clip_info):
    """Upload a single Reel to Instagram."""
    mp4_path = clip_info["output_mp4"]
    if not Path(mp4_path).exists():
        print(f"  ❌ File not found: {mp4_path}")
        return None

    file_size_mb = Path(mp4_path).stat().st_size / (1024 * 1024)
    print(f"  📤 Uploading {Path(mp4_path).name} ({file_size_mb:.1f} MB) as Reel...")

    try:
        media = cl.clip_upload(
            path=mp4_path,
            caption=clip_info["caption"],
        )
        reel_url = f"https://www.instagram.com/reel/{media.pk}/"
        print(f"  ✅ Reel uploaded! → {reel_url}")
        return {"media_pk": str(media.pk), "url": reel_url, "caption": clip_info["caption"][:60]}
    except Exception as e:
        print(f"  ❌ Upload failed: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Upload GTA 6 clips as Instagram Reels")
    parser.add_argument("--clip", type=int, help="Upload specific clip number (1-5)")
    parser.add_argument("--schedule", action="store_true", help="Show posting schedule only")
    parser.add_argument("--dry-run", action="store_true", help="Validate files without uploading")
    args = parser.parse_args()

    schedule = build_schedule()

    if args.schedule:
        print_schedule(schedule)
        return

    # Validate files
    all_ok = True
    for s in schedule:
        p = Path(s["output_mp4"])
        if p.exists():
            sz = p.stat().st_size / (1024 * 1024)
            print(f"  ✅ {p.name} ({sz:.1f} MB)")
        else:
            print(f"  ❌ MISSING: {p}")
            all_ok = False

    if not all_ok:
        print("\n❌ Some files missing. Aborting.")
        sys.exit(1)

    if args.dry_run:
        print_schedule(schedule)
        print("\n✅ Dry run complete. All files verified.")
        return

    # Login and upload
    cl = login_instagram()
    results = []

    clips_to_upload = schedule
    if args.clip:
        clips_to_upload = [s for s in schedule if s["index"] == args.clip]

    for s in clips_to_upload:
        print(f"\n{'=' * 50}")
        print(f"🎬 Clip {s['index']}: {s['clip_id']}")
        print(f"📅 Schedule: {s['publish_at_ist']}")

        result = upload_reel(cl, s)
        if result:
            result["scheduled_ist"] = s["publish_at_ist"]
            results.append(result)

        # Rate limit — Instagram is strict about automated uploads
        if s != clips_to_upload[-1]:
            wait = 60  # 60 seconds between uploads
            print(f"  ⏳ Waiting {wait}s between uploads (Instagram rate limit)...")
            time.sleep(wait)

    # Save results
    if results:
        results_path = ROOT / "outputs" / "gta6_shorts" / "instagram_upload_results.json"
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n📄 Upload results saved: {results_path}")
        print(f"\n🎉 Successfully uploaded {len(results)}/{len(clips_to_upload)} Reels!")


if __name__ == "__main__":
    main()
