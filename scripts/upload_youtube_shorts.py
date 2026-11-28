#!/usr/bin/env python3
"""
Upload GTA 6 Shorts to YouTube as YouTube Shorts.

Requires:
  1. A Google Cloud project with YouTube Data API v3 enabled
  2. OAuth 2.0 Client ID (Desktop app) → download as client_secret.json
  3. Place client_secret.json in this directory or set CLIENT_SECRET_PATH env var

First run will open a browser for OAuth consent. Token is cached as youtube_token.json.

Usage:
  python scripts/upload_youtube_shorts.py                    # Upload all 5
  python scripts/upload_youtube_shorts.py --clip 1           # Upload clip 1 only
  python scripts/upload_youtube_shorts.py --schedule          # Show schedule only
  python scripts/upload_youtube_shorts.py --dry-run           # Validate without uploading
"""

import json, os, sys, time, argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone

# ── Paths ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "outputs" / "gta6_shorts" / "shorts_manifest.json"
CLIENT_SECRET = Path(os.environ.get("CLIENT_SECRET_PATH", ROOT / "scripts" / "client_secret.json"))
TOKEN_PATH = ROOT / "scripts" / "youtube_token.json"

# ── Posting Schedule (IST, optimal for Indian gaming audience) ─────────
# Stagger: 1 Short per day at peak engagement hours
SCHEDULE_TEMPLATE = [
    {"day_offset": 0, "time_ist": "18:30", "note": "Day 1 - Evening prime (6:30 PM IST)"},
    {"day_offset": 1, "time_ist": "12:00", "note": "Day 2 - Lunch break (12:00 PM IST)"},
    {"day_offset": 2, "time_ist": "19:00", "note": "Day 3 - Evening prime (7:00 PM IST)"},
    {"day_offset": 3, "time_ist": "15:00", "note": "Day 4 - Afternoon (3:00 PM IST)"},
    {"day_offset": 4, "time_ist": "20:00", "note": "Day 5 - Night peak (8:00 PM IST)"},
]


def load_manifest():
    with open(MANIFEST, "r", encoding="utf-8") as f:
        return json.load(f)


def build_schedule(start_date=None):
    """Build posting schedule starting from tomorrow."""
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
        schedule.append({
            "clip_id": clip["clip_id"],
            "index": clip["index"],
            "social_title": clip["social_title"],
            "hashtags": clip["hashtags"],
            "output_mp4": clip["output_mp4"],
            "publish_at_ist": publish_dt.strftime("%Y-%m-%d %H:%M IST"),
            "publish_at_utc": publish_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.0Z"),
            "note": slot["note"],
        })
    return schedule


def print_schedule(schedule):
    print("\n" + "=" * 72)
    print("  📅 YouTube Shorts Posting Schedule")
    print("=" * 72)
    for s in schedule:
        print(f"\n  🎬 Clip {s['index']}: {s['clip_id']}")
        print(f"     Title: {s['social_title']}")
        print(f"     Tags:  {s['hashtags']}")
        print(f"     Time:  {s['publish_at_ist']}")
        print(f"     File:  {Path(s['output_mp4']).name}")
    print("\n" + "=" * 72)


def authenticate():
    """OAuth2 flow for YouTube Data API v3."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request

    SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
              "https://www.googleapis.com/auth/youtube"]

    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET.exists():
                print(f"\n❌ client_secret.json not found at: {CLIENT_SECRET}")
                print("\nTo set up YouTube uploads:")
                print("  1. Go to https://console.cloud.google.com/apis/credentials")
                print("  2. Create an OAuth 2.0 Client ID (Desktop application)")
                print("  3. Download it as client_secret.json")
                print(f"  4. Place it at: {CLIENT_SECRET}")
                print("  5. Enable 'YouTube Data API v3' in your project")
                sys.exit(1)

            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token:
            token.write(creds.to_json())
        print("✅ YouTube authentication successful!")

    return creds


def upload_short(creds, clip_info, publish_at_utc=None):
    """Upload a single Short to YouTube."""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    youtube = build("youtube", "v3", credentials=creds)

    description = (
        f"{clip_info['hashtags']}\n\n"
        f"🎮 Original Stream: https://youtu.be/169ZzvPxvvM\n"
        f"🎬 Edited with FilmCraft 2.0 — Autonomous AI Video Editor\n"
        f"#Shorts"
    )

    body = {
        "snippet": {
            "title": clip_info["social_title"],
            "description": description,
            "tags": [t.strip("#") for t in clip_info["hashtags"].split()],
            "categoryId": "20",  # Gaming
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": "private",  # Start private, change to public on schedule
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
        },
    }

    # Schedule publishing if time provided
    if publish_at_utc:
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = publish_at_utc

    mp4_path = clip_info["output_mp4"]
    if not Path(mp4_path).exists():
        print(f"  ❌ File not found: {mp4_path}")
        return None

    file_size_mb = Path(mp4_path).stat().st_size / (1024 * 1024)
    print(f"  📤 Uploading {Path(mp4_path).name} ({file_size_mb:.1f} MB)...")

    media = MediaFileUpload(mp4_path, mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            pct = int(status.progress() * 100)
            print(f"    ⬆ {pct}% uploaded...")

    video_id = response["id"]
    url = f"https://youtube.com/shorts/{video_id}"
    print(f"  ✅ Uploaded! → {url}")
    return {"video_id": video_id, "url": url, "title": clip_info["social_title"]}


def main():
    parser = argparse.ArgumentParser(description="Upload GTA 6 Shorts to YouTube")
    parser.add_argument("--clip", type=int, help="Upload specific clip number (1-5)")
    parser.add_argument("--schedule", action="store_true", help="Show posting schedule only")
    parser.add_argument("--dry-run", action="store_true", help="Validate files without uploading")
    parser.add_argument("--public", action="store_true", help="Upload as public (default: scheduled/private)")
    args = parser.parse_args()

    schedule = build_schedule()

    if args.schedule:
        print_schedule(schedule)
        return

    # Validate all files exist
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

    # Authenticate and upload
    creds = authenticate()
    results = []

    clips_to_upload = schedule
    if args.clip:
        clips_to_upload = [s for s in schedule if s["index"] == args.clip]
        if not clips_to_upload:
            print(f"❌ Clip {args.clip} not found (1-5)")
            sys.exit(1)

    for s in clips_to_upload:
        print(f"\n{'=' * 50}")
        print(f"🎬 Clip {s['index']}: {s['clip_id']}")
        print(f"📅 Scheduled: {s['publish_at_ist']}")

        publish_time = None if args.public else s["publish_at_utc"]
        result = upload_short(creds, s, publish_at_utc=publish_time)
        if result:
            result["scheduled_ist"] = s["publish_at_ist"]
            results.append(result)

        # Rate limit between uploads
        if s != clips_to_upload[-1]:
            print("  ⏳ Waiting 10s between uploads...")
            time.sleep(10)

    # Save upload results
    if results:
        results_path = ROOT / "outputs" / "gta6_shorts" / "youtube_upload_results.json"
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n📄 Upload results saved: {results_path}")
        print(f"\n🎉 Successfully uploaded {len(results)}/{len(clips_to_upload)} Shorts!")


if __name__ == "__main__":
    main()
