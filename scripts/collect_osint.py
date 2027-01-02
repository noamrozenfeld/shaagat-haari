#!/usr/bin/env python3
"""
collect_osint.py — מנוע OSINT חינמי לחלוטין ($0, ללא Anthropic / ללא API בתשלום)
אוסף מידע בזמן אמת מ-4 שכבות:
  1. תקשורת ישראלית (ynet, מעריב, וואלה, JPost, הארץ, Google News עברית)
  2. תקשורת בינלאומית ואזורית (BBC, Al Jazeera, The National UAE, Iran Intl, Google News EN/Gulf/AR/FA)
  3. רשתות חברתיות פתוחות (ערוצי Telegram ציבוריים + Bluesky RSS) + פריטי הזנה מהירה (Instagram/Facebook/X)
  4. חיישנים פתוחים (USGS Seismic API)

כל פריט נבדק בשער ולידציה קשיח ("אין מידע בלי קישור מקור תקין"), מאוחד למניעת כפילויות,
מועלה ל-Supabase (אם מוגדרים SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY), ונשמר גם כ-JSON סטטי ב-data/dashboard_data.json.
"""

import hashlib
import html
import json
import math
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gazetteer import geocode_text, infer_origin  # noqa: E402

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
SEED_FILE = DATA_DIR / "curated_seed.json"
MANUAL_SOCIAL_FILE = DATA_DIR / "manual_social.json"
SNAPSHOT_FILE = DATA_DIR / "dashboard_data.json"
LEGACY_EVENTS_FILE = DATA_DIR / "events.json"

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
SSL_CTX = ssl.create_default_context()

# ─── מקורות RSS רב-לשוניים (מאומתים 200 OK, $0) ─────────────────────────────
RSS_SOURCES = [
    {"name": "ynet",                "url": "https://www.ynet.co.il/Integration/StoryRss2.xml",                                                                                 "platform": "news_il",       "lang": "he", "trust": "news"},
    {"name": "מעריב",               "url": "https://www.maariv.co.il/Rss/RssFeedsMivzakiChadashot",                                                                            "platform": "news_il",       "lang": "he", "trust": "news"},
    {"name": "וואלה חדשות",          "url": "https://rss.walla.co.il/feed/22",                                                                                                  "platform": "news_il",       "lang": "he", "trust": "news"},
    {"name": "Jerusalem Post",      "url": "https://www.jpost.com/rss/rssfeedsfrontpage.aspx",                                                                                 "platform": "news_il",       "lang": "en", "trust": "news"},
    {"name": "Haaretz EN",          "url": "https://www.haaretz.com/srv/haaretz-latest-headlines",                                                                             "platform": "news_il",       "lang": "en", "trust": "news"},
    {"name": "Google News (עברית)",  "url": "https://news.google.com/rss/search?q=%D7%90%D7%99%D7%A8%D7%90%D7%9F+%D7%98%D7%99%D7%9C%D7%99%D7%9D+%D7%90%D7%95+%D7%91%D7%A8%D7%99%D7%AA+%D7%90%D7%9E%D7%AA&hl=he&gl=IL&ceid=IL:he", "platform": "news_il", "lang": "he", "trust": "news"},
    {"name": "BBC Middle East",     "url": "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml",                                                                          "platform": "news_intl",     "lang": "en", "trust": "news"},
    {"name": "Al Jazeera",          "url": "https://www.aljazeera.com/xml/rss/all.xml",                                                                                        "platform": "news_intl",     "lang": "en", "trust": "news"},
    {"name": "The National (UAE)",  "url": "https://www.thenationalnews.com/arc/outboundfeeds/rss/category/mena/?outputType=xml",                                              "platform": "news_regional", "lang": "en", "trust": "news"},
    {"name": "Iran International",  "url": "https://www.iranintl.com/en/feed",                                                                                                 "platform": "news_regional", "lang": "en", "trust": "news"},
    {"name": "Google News (EN)",    "url": "https://news.google.com/rss/search?q=Iran+missile+Israel+OR+CENTCOM+OR+%22True+Alliance%22&hl=en-US&gl=US&ceid=US:en",             "platform": "news_intl",     "lang": "en", "trust": "news"},
    {"name": "Google News (Gulf)",  "url": "https://news.google.com/rss/search?q=(UAE+OR+Kuwait+OR+Bahrain+OR+Qatar+OR+Jordan)+Iran+missile&hl=en-US&gl=US&ceid=US:en",        "platform": "news_regional", "lang": "en", "trust": "news"},
    {"name": "Google News (AR)",    "url": "https://news.google.com/rss/search?q=%D8%A5%D9%8A%D8%B1%D8%A7%D9%86+%D8%B5%D9%88%D8%A7%D8%B1%D9%8A%D8%AE&hl=ar&gl=AE&ceid=AE:ar",  "platform": "news_regional", "lang": "ar", "trust": "news"},
    {"name": "Google News (FA)",    "url": "https://news.google.com/rss/search?q=%D8%A7%DB%8C%D8%B1%D8%A7%D9%86+%D8%AD%D9%85%D9%84%D9%87+%D9%85%D9%88%D8%B4%DA%A9&hl=fa&gl=IR&ceid=IR:fa", "platform": "news_regional", "lang": "fa", "trust": "news"},
    {"name": "GeoConfirmed (Bluesky)", "url": "https://bsky.app/profile/geoconfirmed.org/rss",                                                                                 "platform": "bluesky",       "lang": "en", "trust": "osint"},
]

# ─── ערוצי טלגרם ציבוריים (t.me/s/<channel>, 100% חינמי ללא התחברות) ─────────
TELEGRAM_CHANNELS = [
    {"name": "פיקוד העורף (התרעות חיות)", "handle": "PikudHaOref_all",       "platform": "sensor",    "lang": "he", "trust": "official"},
    {"name": "דובר צה\"ל (טלגרם)",        "handle": "idfofficial",           "platform": "official",  "lang": "he", "trust": "official"},
    {"name": "חדשות 12 (מבזקים)",         "handle": "N12LIVE",               "platform": "telegram",  "lang": "he", "trust": "news"},
    {"name": "ידיעות אחרונות (מבזקים)",    "handle": "yediotnews25",          "platform": "telegram",  "lang": "he", "trust": "news"},
    {"name": "אבו עלי אקספרס",            "handle": "abualiexpress",         "platform": "telegram",  "lang": "he", "trust": "osint"},
    {"name": "Mannie Fabian (ToI)",       "handle": "manniefabian",          "platform": "telegram",  "lang": "en", "trust": "news"},
    {"name": "כאן חדשות (טלגרם)",         "handle": "kann_news",             "platform": "telegram",  "lang": "he", "trust": "news"},
    {"name": "עמית סגל",                  "handle": "amitsegal",             "platform": "telegram",  "lang": "he", "trust": "news"},
    {"name": "דורון קדוש",                "handle": "doronkadosh",           "platform": "telegram",  "lang": "he", "trust": "news"},
    {"name": "Aurora Intel",              "handle": "auroraintel",           "platform": "telegram",  "lang": "en", "trust": "osint"},
    {"name": "Clash Report",              "handle": "clashreport",           "platform": "telegram",  "lang": "en", "trust": "osint"},
    {"name": "OSINTdefender",             "handle": "OSINTdefender",         "platform": "telegram",  "lang": "en", "trust": "osint"},
    {"name": "Iran International TG",     "handle": "IranintlTV",            "platform": "telegram",  "lang": "en", "trust": "news"},
    {"name": "Middle East Spectator",     "handle": "Middle_East_Spectator", "platform": "telegram",  "lang": "en", "trust": "social_unverified"},
]

# ─── מסנן רלוונטיות ממוקד למערכה מול איראן (מונע רעש/פשיעה/ג'נין) ──────────
ANCHOR_TERMS = [
    "איראן", "איראני", "טהראן", "טהרן", "משהד", "פורדו", "נתנז", "אספהאן", "כרמאנשאה",
    "משמרות המהפכה", "ברית אמת", "שאגת הארי", "הורמוז", "ח'אמנאי", "חמינאי", "ג'לילי",
    "שיגור מאיראן", "שיגורים מאיראן", "טילים מאיראן", "חץ 3", "קלע דוד",
    "iran", "iranian", "tehran", "mashhad", "fordow", "natanz", "isfahan", "kermanshah",
    "irgc", "khamenei", "jalili", "true alliance", "covenant of truth", "roaring lion",
    "epic fury", "hormuz", "centcom", "true promise",
    "إيران", "طهران", "صواريخ إيرانية", "الحرس الثوري", "هرمز",
    "ایران", "تهران", "موشک", "حمله", "سپاه", "مشهد",
]

ACTION_TERMS = [
    "טיל", "טילים", "שיגור", "נפילה", "פגיעה", "יירוט", "יורט", "כטב", "רקט", "אזעק",
    "תקיפ", "פיצוץ", "פיצוצים", "חיסול", "חוסל", "הרוג", "פצוע", "נפגע", "מצרר", "שבר", "רסיס",
    "missile", "rocket", "drone", "uav", "strike", "struck", "intercept", "barrage", "launch",
    "explosion", "killed", "injured", "wounded", "siren", "alert", "bomb", "moab", "nuclear",
    "صاروخ", "صواريخ", "مسيرة", "ضربة", "اعتراض", "انفجار", "مقتل", "إصابة",
    "موشک", "پهپاد", "حمله", "انفجار", "کشته", "زخمی",
]

EXCLUDE_TERMS = [
    "ספורט", "כדורגל", "כדורסל", "מתכון", "נדל\"ן", "בורסה", "סדרה", "הסדרות שאסור",
    "רצח פלילי", "סכסוך עבריינים", "ג'נין", "טול כרם", "שכם", "soccer", "football", "tennis",
]


def http_get(url: str, timeout: int = 10) -> bytes | None:
    try:
        req = Request_with_headers(url)
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
            return r.read()
    except Exception:
        return None


def Request_with_headers(url: str):
    return urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "he-IL,he;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    )


def strip_html(raw: str) -> str:
    txt = re.sub(r"<br\s*/?>", " ", raw or "", flags=re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def parse_dt(raw: str) -> str:
    if not raw:
        return datetime.now(timezone.utc).isoformat()
    raw = raw.strip()
    try:
        if re.match(r"^\d{4}-\d{2}-\d{2}T", raw):
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat()
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


def is_valid_url(url: str) -> bool:
    return bool(url and re.match(r"^https?://[^\s]+$", url.strip()))


def is_campaign_relevant(text: str) -> bool:
    t = text.lower()
    if any(ex in t for ex in EXCLUDE_TERMS):
        return False
    has_anchor = any(a in t for a in ANCHOR_TERMS)
    has_action = any(k in t for k in ACTION_TERMS)
    return has_anchor and has_action


def detect_campaign(iso_ts: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
        if dt >= datetime(2026, 12, 31, tzinfo=timezone.utc):
            return "true_alliance_2027"
        return "roaring_lion_2026"
    except Exception:
        return "true_alliance_2027"


def classify_event_type(text: str, theater: str) -> str:
    t = text.lower()
    if any(k in t for k in ["🚨", "ירי רקטות וטילים", "חדירת כלי טיס", "התקרבו למרחב מוגן"]):
        return "alert"
    if any(k in t for k in ["חוסל", "חיסול", "assassinated", "assassination", "killed senior", "supreme leader"]):
        return "assassination"
    if any(k in t for k in ["פגיעה ישירה", "נפילה", "זירת נפילה", "נפצע", "נהרג", "direct hit", "impact", "struck building", "casualties"]):
        if theater == "iran":
            return "strike_iran"
        return "hit"
    if any(k in t for k in ["רסיס", "שבר", "שברים", "debris", "shrapnel", "fragment"]):
        return "frag"
    if any(k in t for k in ["יורט", "יירוט", "יירט", "intercept", "shot down", "downed"]):
        return "intercept"
    if theater == "iran" and any(k in t for k in ["תקיפ", "הופצץ", "פיצוץ", "strike", "struck", "bombed", "explosion", "moab", "fordow", "targeted", "انفجار", "حمله", "آتش"]):
        return "strike_iran"
    if theater == "hormuz" or any(k in t for k in ["אונייה", "מכלית", "מצור ימי", "vessel", "tanker", "maritime", "ukmto"]):
        return "maritime"
    if any(k in t for k in ["אזעק", "התרע", "צבע אדום", "siren", "alert", "warning"]):
        return "alert"
    if any(k in t for k in ["שיגור", "שוגרו", "מטח", "launch", "fired", "barrage", "salvo"]):
        return "launch"
    if theater in ("iraq", "lebanon", "yemen"):
        return "strike_regional"
    return "launch"


def classify_weapon(text: str) -> str:
    t = text.lower()
    if "moab" in t or "gbu-43" in t:
        return "moab"
    if any(k in t for k in ["מצרר", "מתפצל", "cluster"]):
        return "cluster"
    if any(k in t for k in ["בליסטי", "ballistic", "שיהאב", "עימאד", "חייבר", "فتاح", "موشک بالستیک"]):
        return "ballistic"
    if any(k in t for k in ["כטב", "רחפן", "שהד", "drone", "uav", "shahed", "مسيرة", "پهپاد"]):
        return "uav"
    if any(k in t for k in ["שיוט", "cruise"]):
        return "cruise"
    if any(k in t for k in ["רקט", "rocket", "נ\"ט"]):
        return "rocket"
    if any(k in t for k in ["מטוסי", "חיל האוויר", "אווירית", "airstrike", "fighter jet", "bombed"]):
        return "airstrike"
    return "unknown"


def initial_verification(trust: str, text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["טוענת", "טענו", "claimed", "claims", "unconfirmed", "ללא אישור", "irgc claims"]):
        return "unverified"
    if trust == "official":
        return "confirmed"
    if trust == "social_unverified":
        return "unverified"
    return "single_source"


def haversine_km(lat1, lng1, lat2, lng2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# ─── אספן 1: RSS & Bluesky ───────────────────────────────────────────────────
def collect_rss(src: dict) -> tuple[list, dict]:
    raw = http_get(src["url"], timeout=10)
    if not raw:
        return [], {"name": src["name"], "platform": src["platform"], "status": "error", "count": 0}
    items = []
    try:
        root = ET.fromstring(raw)
        entries = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        for el in entries[:25]:
            title = strip_html(el.findtext("title") or el.findtext("{http://www.w3.org/2005/Atom}title") or "")
            desc = strip_html(
                el.findtext("description")
                or el.findtext("{http://www.w3.org/2005/Atom}summary")
                or ""
            )
            link = (el.findtext("link") or "").strip()
            if not link:
                link_el = el.find("{http://www.w3.org/2005/Atom}link")
                if link_el is not None:
                    link = (link_el.attrib.get("href") or "").strip()
            pub = (
                el.findtext("pubDate")
                or el.findtext("{http://www.w3.org/2005/Atom}updated")
                or el.findtext("{http://www.w3.org/2005/Atom}published")
                or ""
            )
            if not is_valid_url(link):
                continue
            combined = f"{title} {desc}".strip()
            if not is_campaign_relevant(combined):
                continue
            items.append({
                "source_name": src["name"],
                "source_handle": None,
                "platform": src["platform"],
                "lang": src["lang"],
                "trust": src["trust"],
                "title": title[:220] or desc[:160],
                "excerpt": desc[:320],
                "url": link,
                "published_at": parse_dt(pub),
            })
        return items, {"name": src["name"], "platform": src["platform"], "status": "ok", "count": len(items)}
    except Exception as e:
        return [], {"name": src["name"], "platform": src["platform"], "status": f"parse_err:{type(e).__name__}", "count": 0}


# ─── אספן 2: ערוצי טלגרם ציבוריים (t.me/s/<handle>) ──────────────────────────
TG_POST_RE = re.compile(
    r'data-post="([^"]+)"(.*?)<time[^>]+datetime="([^"]+)"',
    re.S | re.I,
)
TG_TEXT_RE = re.compile(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', re.S | re.I)


def collect_telegram(ch: dict) -> tuple[list, dict]:
    url = f"https://t.me/s/{ch['handle']}"
    raw = http_get(url, timeout=10)
    if not raw:
        return [], {"name": ch["name"], "platform": ch["platform"], "status": "error", "count": 0}
    page = raw.decode("utf-8", errors="ignore")
    items = []
    # Split by message wrap to reliably pair post id, text and datetime
    blocks = page.split('class="tgme_widget_message_wrap')
    for blk in blocks[-25:]:
        post_m = re.search(r'data-post="([^"]+)"', blk)
        time_m = re.search(r'<time[^>]+datetime="([^"]+)"', blk)
        text_m = TG_TEXT_RE.search(blk)
        if not (post_m and time_m and text_m):
            continue
        post_ref = post_m.group(1)  # e.g. idfofficial/12345
        post_url = f"https://t.me/{post_ref}"
        if not is_valid_url(post_url):
            continue
        txt = strip_html(text_m.group(1))
        if len(txt) < 18:
            continue
        pub_iso = parse_dt(time_m.group(1))
        # Reject ancient archived posts from before the 2026 campaign
        if pub_iso < "2026-02-01":
            continue
        # For PikudHaOref_all: keep live rocket/missile/UAV siren alerts (skip all-clear / drill noise)
        if ch["handle"] == "PikudHaOref_all":
            if "האירוע הסתיים" in txt or "תרגיל" in txt:
                continue
            if not any(k in txt for k in ["ירי רקטות וטילים", "חדירת כלי טיס", "התקרבו למרחב מוגן", "🚨"]):
                continue
        elif ch["handle"] in ("N12LIVE", "yediotnews25"):
            # Allow breaking Israeli siren/missile flashes even if the single-line flash omits the word "איראן"
            is_siren_flash = any(k in txt for k in ["אזעקות", "אזעקה", "שיגור", "שיגורים", "יירוט", "נפילה", "רסיסים", "טילים", "כטב\"מ"])
            if not (is_campaign_relevant(txt) or is_siren_flash):
                continue
        elif not is_campaign_relevant(txt):
            continue
        items.append({
            "source_name": ch["name"],
            "source_handle": f"@{ch['handle']}",
            "platform": ch["platform"],
            "lang": ch["lang"],
            "trust": ch["trust"],
            "title": txt[:180],
            "excerpt": txt[:340],
            "url": post_url,
            "published_at": pub_iso,
        })
    return items, {"name": ch["name"], "platform": ch["platform"], "status": "ok", "count": len(items)}


def count_idf_barrages_true_alliance(prev_ids: set, prev_last: str = "") -> tuple[set, str]:
    """סופר אוטומטית את כל הודעות דובר צה\"ל על שיגורי טילים מאיראן לישראל במבצע ברית אמת."""
    found_ids = set(prev_ids or set())
    latest_ts = prev_last or ""
    url = "https://t.me/s/idfofficial"
    for _ in range(10):
        raw = http_get(url, timeout=8)
        if not raw:
            break
        page = raw.decode("utf-8", errors="ignore")
        page_min_id = None
        page_min_ts = None
        for blk in page.split('class="tgme_widget_message_wrap')[1:]:
            post_m = re.search(r'data-post="idfofficial/(\d+)"', blk, re.I)
            time_m = re.search(r'<time[^>]+datetime="([^"]+)"', blk)
            text_m = TG_TEXT_RE.search(blk)
            if not (post_m and time_m and text_m):
                continue
            pid_str = post_m.group(1)
            pid_int = int(pid_str)
            ts = parse_dt(time_m.group(1))
            if page_min_id is None or pid_int < page_min_id:
                page_min_id = pid_int
                page_min_ts = ts
            if ts < "2027-01-01T22:00:00":
                continue
            txt = strip_html(text_m.group(1))
            if (
                "identified missiles launched from Iran" in txt
                or "זיהה כי שוגרו טילים מאיראן" in txt
                or "זוהו שיגורים מאיראן" in txt
            ):
                found_ids.add(pid_str)
                if ts > latest_ts:
                    latest_ts = ts
        if page_min_id is None or (page_min_ts and page_min_ts < "2027-01-01T22:00:00"):
            break
        url = f"https://t.me/s/idfofficial?before={page_min_id}"
    return found_ids, latest_ts


# ─── אספן 3: חיישן USGS Seismic API (רעידות/פיצוצים עזים במזה"ת) ─────────────
def collect_usgs() -> tuple[list, dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%S")
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson"
        f"&starttime={since}&minlatitude=24&maxlatitude=40&minlongitude=33&maxlongitude=63&minmagnitude=3.8&limit=10"
    )
    raw = http_get(url, timeout=10)
    if not raw:
        return [], {"name": "USGS Seismic", "platform": "sensor", "status": "error", "count": 0}
    try:
        data = json.loads(raw.decode("utf-8"))
        items = []
        for feat in data.get("features", []):
            props = feat.get("properties", {})
            geom = feat.get("geometry", {})
            coords = geom.get("coordinates") or []
            ev_url = props.get("url") or ""
            if not is_valid_url(ev_url) or len(coords) < 2:
                continue
            ts_ms = props.get("time") or 0
            iso = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).isoformat()
            mag = props.get("mag")
            place = props.get("place") or "Middle East"
            items.append({
                "source_name": "USGS Seismic",
                "source_handle": "USGS",
                "platform": "sensor",
                "lang": "en",
                "trust": "official",
                "title": f"חיישן סיסמי M{mag}: {place}",
                "excerpt": f"אירוע סיסמי בעוצמה {mag} בעומק {coords[2] if len(coords) > 2 else '?'} ק\"מ — לניטור פיצוצים/רעידות חריגות.",
                "url": ev_url,
                "published_at": iso,
                "_coords": (coords[1], coords[0]),
            })
        return items, {"name": "USGS Seismic", "platform": "sensor", "status": "ok", "count": len(items)}
    except Exception:
        return [], {"name": "USGS Seismic", "platform": "sensor", "status": "parse_err", "count": 0}


# ─── אספן 4: פוסטים ידניים מ-Instagram / Facebook / X / TikTok ──────────────
def load_manual_social() -> list:
    if not MANUAL_SOCIAL_FILE.exists():
        return []
    try:
        data = json.loads(MANUAL_SOCIAL_FILE.read_text(encoding="utf-8"))
        return [x for x in data if is_valid_url(x.get("url", ""))]
    except Exception:
        return []


# ─── איחוד ודה-דופליקציה של אירועים (Event Clustering) ───────────────────────
def cluster_and_merge(curated_events: list, raw_items: list) -> list:
    events = [json.loads(json.dumps(e)) for e in curated_events]

    for item in raw_items:
        if not is_valid_url(item.get("url", "")):
            continue
        # Skip raw seismic sensor from auto-creating missile events (keep in osint_feed)
        if item.get("platform") == "sensor" and item.get("source_name") == "USGS Seismic":
            continue

        text = f"{item.get('title', '')} {item.get('excerpt', '')}"
        geo = geocode_text(text)
        if not geo:
            continue

        # Reject older retrospective mentions from creating brand-new 2027 map pins
        campaign_id = detect_campaign(item["published_at"])
        ev_type = classify_event_type(text, geo["theater"])
        weapon = classify_weapon(text)
        ver = initial_verification(item.get("trust", "news"), text)
        origin = infer_origin(text, geo["theater"], ev_type)

        item_dt = datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
        src_obj = {
            "source_name": item["source_name"],
            "source_url": item["url"],
            "platform": item["platform"],
            "lang": item.get("lang", "he"),
            "headline": item["title"][:200],
            "published_at": item["published_at"],
        }

        # Tight 10-minute window for live alerts, 25-minute for missile barrages, 4-hour for strikes
        max_window_sec = 10 * 60 if ev_type == "alert" else (25 * 60 if ev_type == "launch" else 4 * 3600)
        matched = None
        for ev in events:
            if ev["campaign_id"] != campaign_id:
                continue
            if ev.get("impact_lat") is None or ev.get("impact_lng") is None:
                continue
            if ev_type == "alert" and ev.get("event_type") != "alert":
                continue
            if ev_type == "launch" and ev.get("event_type") not in ("alert", "launch"):
                continue
            try:
                ev_dt = datetime.fromisoformat(ev["occurred_at"].replace("Z", "+00:00"))
            except Exception:
                continue
            if abs((item_dt - ev_dt).total_seconds()) > max_window_sec:
                continue
            dist = haversine_km(ev["impact_lat"], ev["impact_lng"], geo["lat"], geo["lng"])
            if dist <= 35.0 and (ev["theater"] == geo["theater"]):
                matched = ev
                break

        if matched is not None:
            existing_urls = {s["source_url"] for s in matched["sources"]}
            if src_obj["source_url"] not in existing_urls:
                matched["sources"].append(src_obj)
                if item["published_at"] > matched["occurred_at"] and not str(matched["id"]).startswith(("ta27-", "rl26-")):
                    matched["occurred_at"] = item["published_at"]
                # Upgrade verification if corroborated by 2+ independent sources
                unique_names = {s["source_name"] for s in matched["sources"]}
                if matched["verification_tier"] == "single_source" and len(unique_names) >= 2:
                    matched["verification_tier"] = "corroborated"
                if ver == "confirmed":
                    matched["verification_tier"] = "confirmed"
        else:
            time_bucket = item["published_at"][:15] if ev_type in ("alert", "launch") else item["published_at"][:13]
            ev_id = "auto-" + hashlib.md5(f"{campaign_id}|{geo['location_name']}|{ev_type}|{time_bucket}".encode()).hexdigest()[:12]
            events.append({
                "id": ev_id,
                "campaign_id": campaign_id,
                "occurred_at": item["published_at"],
                "title_he": item["title"][:180],
                "summary_he": (item.get("excerpt") or item["title"])[:320],
                "event_type": ev_type,
                "weapon_type": weapon,
                "theater": geo["theater"],
                "location_name": geo["location_name"],
                "impact_lat": geo["lat"],
                "impact_lng": geo["lng"],
                "geo_precision": geo["geo_precision"],
                "origin_name": origin["name"] if origin else None,
                "origin_lat": origin["lat"] if origin else None,
                "origin_lng": origin["lng"] if origin else None,
                "verification_tier": ver,
                "killed": 0,
                "wounded": 0,
                "casualty_nationalities": [],
                "is_featured": False,
                "sources": [src_obj],
            })

    # Schema Gate: strictly guarantee EVERY event has >=1 valid URL
    valid_events = []
    for e in events:
        srcs = [s for s in e.get("sources", []) if is_valid_url(s.get("source_url", ""))]
        if not srcs:
            continue
        e["sources"] = srcs[:10]
        valid_events.append(e)

    valid_events.sort(key=lambda x: x["occurred_at"], reverse=True)
    return valid_events


# ─── סנכרון ל-Supabase REST API (ללא תלות חיצונית — urllib בלבד!) ──────────────
def supabase_upsert(base_url: str, service_key: str, table: str, rows: list, on_conflict: str = "id") -> bool:
    if not rows:
        return True
    endpoint = f"{base_url.rstrip('/')}/rest/v1/{table}?on_conflict={urllib.parse.quote(on_conflict)}"
    payload = json.dumps(rows, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as r:
            return r.status in (200, 201, 204)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")[:300]
        print(f"  ⚠ Supabase upsert {table} failed ({e.code}): {err_body}")
        return False
    except Exception as e:
        print(f"  ⚠ Supabase upsert {table} error: {e}")
        return False


def sync_to_supabase(campaigns, events, casualties, feed_items, run_meta):
    sb_url = os.environ.get("SUPABASE_URL", "").strip()
    sb_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not (sb_url and sb_key):
        print("ℹ SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY לא מוגדרים — שומר snapshot לוקאלי בלבד.")
        return False

    print("🗄 מסנכרן נתונים ל-Supabase...")
    ok1 = supabase_upsert(sb_url, sb_key, "campaigns", campaigns)

    ev_rows = []
    src_rows = []
    for e in events:
        ev_copy = {k: v for k, v in e.items() if k != "sources"}
        ev_rows.append(ev_copy)
        for s in e.get("sources", []):
            sid = hashlib.md5(f"{e['id']}|{s['source_url']}".encode()).hexdigest()[:14]
            src_rows.append({
                "id": sid,
                "event_id": e["id"],
                "source_name": s["source_name"],
                "source_url": s["source_url"],
                "platform": s["platform"],
                "lang": s.get("lang", "he"),
                "headline": s.get("headline"),
                "published_at": s.get("published_at"),
            })

    ok2 = supabase_upsert(sb_url, sb_key, "events", ev_rows)
    ok3 = supabase_upsert(sb_url, sb_key, "event_sources", src_rows, on_conflict="event_id,source_url")
    ok4 = supabase_upsert(sb_url, sb_key, "casualties", casualties)
    ok5 = supabase_upsert(sb_url, sb_key, "osint_feed", feed_items[:200], on_conflict="url")
    ok6 = supabase_upsert(sb_url, sb_key, "pipeline_runs", [run_meta], on_conflict="id") if False else True
    # Insert pipeline_runs row (no conflict needed for identity pk)
    try:
        endpoint = f"{sb_url.rstrip('/')}/rest/v1/pipeline_runs"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(run_meta, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "apikey": sb_key,
                "Authorization": f"Bearer {sb_key}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal",
            },
        )
        with urllib.request.urlopen(req, timeout=15, context=SSL_CTX):
            ok6 = True
    except Exception as e:
        print(f"  ⚠ pipeline_runs log error: {e}")
        ok6 = False

    print(f"  → Supabase sync: campaigns={ok1}, events={ok2}, sources={ok3}, casualties={ok4}, feed={ok5}, run_log={ok6}")
    return ok1 and ok2


def main():
    print("🦁 מתחיל סריקת OSINT רב-מקורית ($0 — ללא API בתשלום)...")
    if not SEED_FILE.exists():
        import seed_data
        seed_data.generate_seed_sql()

    seed = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    campaigns = seed["campaigns"]
    curated_events = seed["events"]
    casualties = seed["casualties"]

    raw_items = []
    source_health = []

    for src in RSS_SOURCES:
        items, health = collect_rss(src)
        raw_items.extend(items)
        source_health.append(health)
        print(f"  [{'OK' if health['status']=='ok' else 'ERR':3s}] RSS  {src['name']:24s} → {health['count']} רלוונטיים")

    for ch in TELEGRAM_CHANNELS:
        items, health = collect_telegram(ch)
        raw_items.extend(items)
        source_health.append(health)
        print(f"  [{'OK' if health['status']=='ok' else 'ERR':3s}] TG   {ch['name']:24s} → {health['count']} רלוונטיים")

    usgs_items, usgs_health = collect_usgs()
    raw_items.extend(usgs_items)
    source_health.append(usgs_health)
    print(f"  [{'OK' if usgs_health['status']=='ok' else 'ERR':3s}] SENS {'USGS Seismic':24s} → {usgs_health['count']} אירועים")

    manual_items = load_manual_social()
    if manual_items:
        raw_items.extend(manual_items)
        source_health.append({"name": "הזנה ידנית (IG/FB/X)", "platform": "x", "status": "ok", "count": len(manual_items)})

    # Build deduplicated OSINT Feed (every item backed by valid URL)
    seen_urls = set()
    feed_items = []
    for item in sorted(raw_items, key=lambda x: x.get("published_at", ""), reverse=True):
        url = item.get("url", "").strip()
        if not is_valid_url(url) or url in seen_urls:
            continue
        seen_urls.add(url)
        text = f"{item.get('title', '')} {item.get('excerpt', '')}"
        geo = geocode_text(text)
        feed_items.append({
            "id": "feed-" + hashlib.md5(url.encode()).hexdigest()[:12],
            "campaign_id": detect_campaign(item["published_at"]),
            "platform": item["platform"],
            "source_name": item["source_name"],
            "source_handle": item.get("source_handle"),
            "title": item["title"][:220],
            "excerpt": item.get("excerpt", "")[:320],
            "url": url,
            "lang": item.get("lang", "he"),
            "theater": geo["theater"] if geo else "regional",
            "verification_tier": initial_verification(item.get("trust", "news"), text),
            "published_at": item["published_at"],
        })

    # Cluster & merge into unified geo-located events
    events = cluster_and_merge(curated_events, raw_items)

    now_iso = datetime.now(timezone.utc).isoformat()
    ok_sources = sum(1 for h in source_health if h["status"] == "ok")
    run_meta = {
        "ran_at": now_iso,
        "sources_checked": len(source_health),
        "sources_ok": ok_sources,
        "items_ingested": len(feed_items),
        "events_upserted": len(events),
        "source_health": source_health,
        "notes": "Zero-cost multi-source OSINT collection (RSS + Telegram + Bluesky + USGS + Manual Social)",
    }

    # Detect brand-new events compared to previous snapshot (for Push / Email alerts)
    prev_ids = set()
    prev_barrage_ids = set()
    prev_last_barrage = ""
    if SNAPSHOT_FILE.exists():
        try:
            prev_snap = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
            prev_ids = {e.get("id") for e in prev_snap.get("events", []) if e.get("id")}
            for c in prev_snap.get("campaigns", []):
                if c.get("id") == "true_alliance_2027":
                    st = c.get("stats") or {}
                    prev_barrage_ids = {str(x) for x in st.get("idf_barrage_ids") or []}
                    prev_last_barrage = st.get("idf_last_barrage_at") or ""
        except Exception:
            pass

    # Live automatic count of official IDF-identified missile barrages from Iran (@idfofficial)
    barrage_ids, last_barrage_iso = count_idf_barrages_true_alliance(prev_barrage_ids, prev_last_barrage)
    if barrage_ids:
        for c in campaigns:
            if c.get("id") == "true_alliance_2027":
                st = c.setdefault("stats", {})
                count = len(barrage_ids)
                st["idf_barrage_count"] = count
                st["idf_barrage_ids"] = sorted(barrage_ids, key=lambda x: int(x) if x.isdigit() else 0)
                st["idf_last_barrage_at"] = last_barrage_iso
                st["missile_waves_il"] = f"{count} מטחים · עשרות טילים"
                last_ist_lbl = ""
                if last_barrage_iso:
                    try:
                        dt_ist = datetime.fromisoformat(last_barrage_iso.replace("Z", "+00:00")) + timedelta(hours=2)
                        last_ist_lbl = f" · מטח אחרון {dt_ist.strftime('%H:%M')}"
                    except Exception:
                        pass
                st["missile_waves_sub"] = f"ספירה אוטומטית מהודעות דובר צה\"ל (מ-01:20{last_ist_lbl})"
                print(f"  🚀 ספירת מטחים רשמית (@idfofficial): {count} מטחים מאיראן לישראל (אחרון: {last_barrage_iso})")

    brand_new = [
        e for e in events
        if e["id"] not in prev_ids and e["campaign_id"] == "true_alliance_2027"
    ]
    run_meta["new_events_this_run"] = len(brand_new)

    # Keep top 250 items while guaranteeing social/sensor items aren't crowded out by news bursts
    top_feed = feed_items[:250]
    top_urls = {x["url"] for x in top_feed}
    extra_social = [
        x for x in feed_items[250:]
        if x["platform"] in ("bluesky", "x", "instagram", "facebook", "reddit", "youtube", "sensor")
        and x["url"] not in top_urls
    ]
    final_feed = top_feed + extra_social[:30]

    sync_to_supabase(campaigns, events, casualties, final_feed, run_meta)

    # Save unified snapshot for instant GitHub Pages / Cloudflare D1 loading
    snapshot = {
        "updated_at": now_iso,
        "pipeline": run_meta,
        "campaigns": campaigns,
        "events": events,
        "casualties": casualties,
        "osint_feed": final_feed,
    }
    SNAPSHOT_FILE.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")

    # Send Push / Email alerts ONLY when brand-new events are detected (zero spam)
    if brand_new:
        send_push_and_email_alerts(brand_new)

    print(f"\n✅ נשמר {SNAPSHOT_FILE}")
    print(f"   מקורות פעילים: {ok_sources}/{len(source_health)} | אירועים מאומתים: {len(events)} ({len(brand_new)} חדשים) | פיד OSINT: {len(feed_items)}")


def send_push_and_email_alerts(new_events: list):
    """שולח התראת Push חינמית לנייד (ntfy.sh) ואופציונלית למייל כשנכנס אירוע חדש."""
    high_signal = [
        e for e in new_events
        if e.get("verification_tier") in ("confirmed", "corroborated")
        or e.get("event_type") in ("hit", "frag", "assassination", "strike_iran", "intercept")
    ] or new_events

    # 1. ntfy.sh free iOS/Android Push
    ntfy_topic = os.environ.get("NTFY_TOPIC", "").strip()
    if ntfy_topic:
        for ev in high_signal[:3]:
            try:
                title = f"Iran Radar | {ev.get('location_name', 'עדכון')}"
                src_url = (ev.get("sources") or [{}])[0].get("source_url", "https://iran-radar.pages.dev/")
                body = f"{ev.get('title_he', '')}\n\nמקור: {src_url}\nדשבורד: https://iran-radar.pages.dev/"
                req = urllib.request.Request(
                    f"https://ntfy.sh/{urllib.parse.quote(ntfy_topic)}",
                    data=body.encode("utf-8"),
                    method="POST",
                    headers={
                        "Title": title.encode("ascii", "ignore").decode() or "Iran Radar OSINT Alert",
                        "Priority": "high" if ev.get("event_type") in ("hit", "assassination") else "default",
                        "Tags": "rotating_light,radar",
                        "Click": "https://iran-radar.pages.dev/",
                    },
                )
                with urllib.request.urlopen(req, timeout=8, context=SSL_CTX):
                    pass
                print(f"  🔔 נשלחה התראת Push (ntfy): {ev.get('location_name')}")
            except Exception as e:
                print(f"  ⚠ ntfy alert error: {e}")

    # 2. Optional Gmail Alert (only if explicitly enabled via ALERT_EMAIL_ENABLED=true)
    if os.environ.get("ALERT_EMAIL_ENABLED", "").lower() == "true":
        g_user = os.environ.get("GMAIL_USER", "").strip()
        g_pass = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
        if g_user and g_pass:
            try:
                import smtplib
                from email.mime.text import MIMEText
                lines = [
                    f"<h3>🔔 {len(high_signal)} עדכוני OSINT חדשים — Iran Radar</h3><ul>"
                ]
                for ev in high_signal[:6]:
                    s_url = (ev.get("sources") or [{}])[0].get("source_url", "https://iran-radar.pages.dev/")
                    lines.append(
                        f"<li><b>{ev.get('location_name')}</b>: {ev.get('title_he')} — "
                        f"<a href='{s_url}'>מקור</a></li>"
                    )
                lines.append("</ul><p><a href='https://iran-radar.pages.dev/'>פתח את Iran Radar</a></p>")
                msg = MIMEText("".join(lines), "html", "utf-8")
                msg["Subject"] = f"🔔 Iran Radar: {len(high_signal)} עדכונים חדשים ({high_signal[0].get('location_name', '')})"
                msg["From"] = g_user
                msg["To"] = g_user
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=SSL_CTX) as srv:
                    srv.login(g_user, g_pass)
                    srv.sendmail(g_user, g_user, msg.as_string())
                print(f"  📧 נשלחה התראת מייל אל {g_user}")
            except Exception as e:
                print(f"  ⚠ Email alert error: {e}")


if __name__ == "__main__":
    main()
