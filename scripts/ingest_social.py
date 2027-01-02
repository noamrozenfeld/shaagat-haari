#!/usr/bin/env python3
"""
ingest_social.py — הזנה מהירה של קישורים מרשתות חברתיות סגורות (Instagram / Facebook / X / TikTok)
מאפשר להוסיף כל פוסט מאומת ע"י URL בלבד (מ-GitHub Issue או workflow_dispatch) — $0, 100% חוקי וללא חסימות אנטי-בוט.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import collect_osint  # noqa: E402

DATA_DIR = Path(__file__).parent.parent / "data"
MANUAL_FILE = DATA_DIR / "manual_social.json"


def detect_platform(url: str) -> tuple[str, str]:
    u = url.lower()
    if "instagram.com" in u or "instagr.am" in u:
        return "instagram", "Instagram (הזנה מאומתת)"
    if "facebook.com" in u or "fb.watch" in u or "fb.com" in u:
        return "facebook", "Facebook (הזנה מאומתת)"
    if "x.com" in u or "twitter.com" in u:
        return "x", "X / Twitter (הזנה מאומתת)"
    if "t.me/" in u:
        return "telegram", "Telegram (הזנה מאומתת)"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube", "YouTube (הזנה מאומתת)"
    if "bsky.app" in u:
        return "bluesky", "Bluesky (הזנה מאומתת)"
    return "news_intl", "מקור חיצוני (הזנה מאומתת)"


def main():
    url = os.environ.get("SOCIAL_URL", "").strip()
    title = os.environ.get("SOCIAL_TITLE", "").strip()
    location = os.environ.get("SOCIAL_LOCATION", "").strip()
    verification = os.environ.get("SOCIAL_VERIFICATION", "unverified").strip()

    if not re.match(r"^https?://[^\s]+$", url):
        print(f"ERROR: URL לא תקין: {url!r}")
        sys.exit(1)

    platform, default_name = detect_platform(url)
    existing = []
    if MANUAL_FILE.exists():
        try:
            existing = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))
        except Exception:
            existing = []

    if any(x.get("url") == url for x in existing):
        print("ℹ הקישור כבר קיים במערכת.")
        return

    entry = {
        "source_name": default_name,
        "source_handle": None,
        "platform": platform,
        "lang": "he",
        "trust": "official" if verification == "confirmed" else ("news" if verification == "corroborated" else "social_unverified"),
        "title": title or f"דיווח מ-{default_name} ({location or 'אזור המערכה'})",
        "excerpt": f"{location}: {title}" if location else title,
        "url": url,
        "published_at": datetime.now(timezone.utc).isoformat(),
    }
    existing.insert(0, entry)
    MANUAL_FILE.write_text(json.dumps(existing[:300], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ נוסף פוסט {platform}: {url}")

    # Re-run full collector to merge into events + Supabase + snapshot
    collect_osint.main()


if __name__ == "__main__":
    main()
