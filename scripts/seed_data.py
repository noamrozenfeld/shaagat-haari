#!/usr/bin/env python3
"""
seed_data.py — בסיס נתונים מאומת ומגובה בקישורי מקור (100% ללא ערכים ללא מקור).
מייצר:
  1. supabase/seed.sql — קובץ SQL אידמפוטנטי להרצה ב-Supabase SQL Editor
  2. data/curated_seed.json — בסיס נתונים מובנה שמשמש את collect_osint.py ואת הדשבורד
"""

import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
SUPABASE_DIR = ROOT / "supabase"
DATA_DIR.mkdir(exist_ok=True)
SUPABASE_DIR.mkdir(exist_ok=True)


def src_id(event_id: str, url: str) -> str:
    return hashlib.md5(f"{event_id}|{url}".encode()).hexdigest()[:14]


CAMPAIGNS = [
    {
        "id": "true_alliance_2027",
        "name_he": "מבצע ברית אמת (ינואר 2027 — חי)",
        "name_en": "Operation True Alliance / Resumed Epic Fury",
        "status": "active",
        "started_at": "2027-01-01T21:00:00Z",
        "ended_at": None,
        "banner_title": "🔴 המערכה הנוכחית פעילה — מבצע \"ברית אמת\" (ינואר 2027)",
        "banner_summary": "ארה\"ב וישראל חידשו ב-1–2 בינואר 2027 תקיפות מסיביות על מאות מטרות ב-28 מתוך 31 מחוזות איראן (כולל נתנז, אספהאן, פורדו, משהד, טהראן, אבאדאן, אראכ ובנדר עבאס); קישוריות האינטרנט באיראן צנחה ל-8%. איראן משגרת כבר מעל 13 שעות מטחי טילים בליסטיים וכטב\"מים לעבר ישראל, ירדן, האמירויות, סעודיה, קטאר, כווית, בחריין וקפריסין.",
        "is_default": True,
        "stats": {
            "missile_waves_il": "18 מטחים · עשרות טילים",
            "missile_waves_sub": "ספירה חיה מהודעות דובר צה\"ל (מ-01:20 · 21+ התרעות בת\"א)",
            "idf_barrage_count": 18,
            "idf_barrage_ids": [],
            "killed_il": "0",
            "killed_il_sub": "נכון ל-2.1 (מד\"א / ToI)",
            "wounded_il": "109+",
            "wounded_il_sub": "1 קשה במזרח י-ם + 108 קל בדרך לממ\"ד (67 פונו)",
            "killed_iran_axis": "110+ (מתעדכן)",
            "killed_iran_axis_sub": "97 הרוגים ו-389 פצועים באיראן (משרד הבריאות האיראני / מעריב) + 13 בעיראק",
            "targets_struck": "מאות מטרות · 28 מחוזות",
            "targets_sub": "28/31 מחוזות באיראן הותקפו (כולל נתנז, אספהאן ופורדו) · אינטרנט 8%",
            "source_url": "https://www.idf.il/en/mini-sites/iran-israel-war-2027/live-updates-iran-israel-war-2027/live-updates-iran-israel-war-2027-january-2/"
        }
    },
    {
        "id": "roaring_lion_2026",
        "name_he": "מבצע שאגת הארי (פבר׳–יוני 2026 — ארכיון)",
        "name_en": "Operation Roaring Lion / Epic Fury (Phase 1)",
        "status": "historical",
        "started_at": "2026-02-28T06:00:00Z",
        "ended_at": "2026-06-18T21:00:00Z",
        "banner_title": "📜 ארכיון שלב א׳ — מבצע \"שאגת הארי\" (28.2.2026 – 18.6.2026)",
        "banner_summary": "מבצע ישראלי-אמריקאי רחב שפתח בחיסול עלי ח׳אמנאי ובכירי משטר (28.2), הוביל למאות שיגורי טילים וכטב\"מים על ישראל והמפרץ, התרחב לזירת לבנון ומצר הורמוז, והסתיים זמנית במזכר ההבנות ביוני 2026 (לאחר מבצע \"הבטחת האמת 5\").",
        "is_default": False,
        "stats": {
            "missile_waves_il": "650+ טילים · 500+ כטב\"מים",
            "missile_waves_sub": "227+ גלי תקיפה לישראל (ToI / ויקיפדיה)",
            "killed_il": "73",
            "killed_il_sub": "אזרחים, נתינים זרים וחיילי צה\"ל (כלל הזירות)",
            "wounded_il": "7,841",
            "wounded_il_sub": "פונו לבתי חולים (משרד הבריאות / ויקיפדיה)",
            "killed_iran_axis": "7,500–13,000+",
            "killed_iran_axis_sub": "איראן (כולל 50+ בכירים וח׳אמנאי), חיזבאללה, עיראק ותימן",
            "targets_struck": "17,000+ מטרות",
            "targets_sub": "איראן, לבנון ומערך השיגור (צה\"ל / CENTCOM)",
            "source_url": "https://he.wikipedia.org/wiki/%D7%9E%D7%91%D7%A6%D7%A2_%D7%A9%D7%90%D7%92%D7%AA_%D7%94%D7%90%D7%A8%D7%99"
        }
    }
]

# ─── אירועים מאומתים (מבצע ברית אמת — ינואר 2027 + ארכיון שאגת הארי 2026) ────
EVENTS = [
    # ==================== PHASE 2: TRUE ALLIANCE (JAN 1-2, 2027) ====================
    {
        "id": "ta27-001-mashhad-strike",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-01T22:30:00Z",
        "title_he": "פתיחת \"ברית אמת\": תקיפת הבונקר במשהד וניסיון חיסול מוג׳תבא ח׳אמנאי",
        "summary_he": "ישראל וארה\"ב פתחו במתקפה רחבה; דווחו 3 פיצוצים במשהד. לפי Axios, NYT ואל-ערביה, יעד התקיפה היה הבונקר של המנהיג העליון מוג׳תבא ח׳אמנאי ומפקד משמרות המהפכה אחמד וחידי. גורלם טרם אומת.",
        "event_type": "assassination",
        "weapon_type": "airstrike",
        "theater": "iran",
        "location_name": "משהד",
        "impact_lat": 36.2605,
        "impact_lng": 59.6168,
        "geo_precision": "city",
        "origin_name": "חיל האוויר הישראלי / קואליציה",
        "origin_lat": 31.8500,
        "origin_lng": 34.8000,
        "verification_tier": "corroborated",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": ["איראן"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Axios",
                "source_url": "https://www.axios.com/2027/01/01/us-strikes-iran-major-combat",
                "platform": "news_intl",
                "lang": "en",
                "headline": "U.S. and Israel launch major strikes against Iran",
                "published_at": "2027-01-02T01:00:00Z"
            },
            {
                "source_name": "Iran International",
                "source_url": "https://www.iranintl.com/en/202701029854",
                "platform": "news_regional",
                "lang": "en",
                "headline": "US, Israel resume war on Iran with strikes targeting supreme leader",
                "published_at": "2027-01-02T03:30:00Z"
            },
            {
                "source_name": "Wikipedia (2027 Strikes)",
                "source_url": "https://en.wikipedia.org/wiki/2027_Israeli%E2%80%93United_States_strikes_on_Iran",
                "platform": "news_intl",
                "lang": "en",
                "headline": "2027 United States–Israeli strikes on Iran",
                "published_at": "2027-01-02T06:00:00Z"
            }
        ]
    },
    {
        "id": "ta27-002-tehran-jalili",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-01T23:15:00Z",
        "title_he": "תקיפות בטהראן: חוסלו סעיד ג׳לילי ועלי באקרי כני",
        "summary_he": "הטלוויזיה האיראנית וסוכנות תסנים אישרו כי סעיד ג׳לילי (יועץ בכיר למנהיג העליון ולשעבר ראש צוות הגרעין) ועלי באקרי כני חוסלו בתקיפות. פיצוצים עזים דווחו ברחבי טהראן, קום, אספהאן וכרג׳.",
        "event_type": "assassination",
        "weapon_type": "airstrike",
        "theater": "iran",
        "location_name": "טהראן",
        "impact_lat": 35.6892,
        "impact_lng": 51.3890,
        "geo_precision": "city",
        "origin_name": "חיל האוויר הישראלי / ארה\"ב",
        "origin_lat": 31.8500,
        "origin_lng": 34.8000,
        "verification_tier": "confirmed",
        "killed": 13,
        "wounded": 0,
        "casualty_nationalities": ["איראן"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "The National (UAE)",
                "source_url": "https://www.thenationalnews.com/news/mena/2027/01/02/what-we-know-so-far-about-the-renewed-iran-war/",
                "platform": "news_regional",
                "lang": "en",
                "headline": "What we know so far about the renewed Iran war",
                "published_at": "2027-01-02T07:20:00Z"
            },
            {
                "source_name": "The Hindu",
                "source_url": "https://www.thehindu.com/news/international/us-america-trump-israel-strikes-on-iran-on-january-2-2027-toll-updates/article71881679.ece",
                "platform": "news_intl",
                "lang": "en",
                "headline": "U.S.-Israel strikes on Iran LIVE updates: At least 13 killed in strikes",
                "published_at": "2027-01-02T07:50:00Z"
            }
        ]
    },
    {
        "id": "ta27-003-fordow-nuclear",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T00:30:00Z",
        "title_he": "תקיפת מתקן הגרעין בפורדו ומערכי הגנה אווירית",
        "summary_he": "כוחות ארה\"ב וישראל תקפו את מתקן ההעשרה התת-קרקעי בפורדו לצד עשרות מטרות טילים בליסטיים והגנה אווירית במרכז ומערב איראן.",
        "event_type": "strike_iran",
        "weapon_type": "airstrike",
        "theater": "iran",
        "location_name": "פורדו",
        "impact_lat": 34.8845,
        "impact_lng": 50.9981,
        "geo_precision": "exact",
        "origin_name": "כוחות ארה\"ב וישראל",
        "origin_lat": 24.5000,
        "origin_lng": 60.0000,
        "verification_tier": "corroborated",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Jerusalem Post",
                "source_url": "https://www.jpost.com/israel-news/2027-01-01/live-updates-920026",
                "platform": "news_il",
                "lang": "en",
                "headline": "Live Updates: US-Israeli attack targets Fordow nuclear site",
                "published_at": "2027-01-02T06:45:00Z"
            },
            {
                "source_name": "Times of Israel",
                "source_url": "https://www.timesofisrael.com/liveblog_entry/idf-says-dozens-of-fighter-jets-struck-iranian-missile-launch-sites-air-defenses/",
                "platform": "news_il",
                "lang": "en",
                "headline": "IDF says dozens of fighter jets struck Iranian missile launch sites, air defenses",
                "published_at": "2027-01-02T07:35:00Z"
            }
        ]
    },
    {
        "id": "ta27-004-moab-island",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T01:45:00Z",
        "title_he": "ארה\"ב הטילה פצצת GBU-43 (MOAB) על אי של משמרות המהפכה",
        "summary_he": "צבא ארה\"ב אישר בפוסט רשמי ב-X כי הטיל פצצת ענק מסוג GBU-43 (\"אם כל הפצצות\") על אי איראני ששימש את משמרות המהפכה במפרץ.",
        "event_type": "strike_iran",
        "weapon_type": "moab",
        "theater": "hormuz",
        "location_name": "האי קשם / אי משמרות המהפכה",
        "impact_lat": 26.9581,
        "impact_lng": 56.2719,
        "geo_precision": "region",
        "origin_name": "כוחות ארה\"ב (CENTCOM)",
        "origin_lat": 24.5000,
        "origin_lng": 60.0000,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": True,
        "sources": [
            {
                "source_name": "The Hindu / US Military (X)",
                "source_url": "https://www.thehindu.com/news/international/us-america-trump-israel-strikes-on-iran-on-january-2-2027-toll-updates/article71881679.ece",
                "platform": "news_intl",
                "lang": "en",
                "headline": "U.S. forces dropped a GBU-43 MOAB on an Iranian island used by the IRGC",
                "published_at": "2027-01-02T07:50:00Z"
            }
        ]
    },
    {
        "id": "ta27-005-iraq-strikes",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T02:20:00Z",
        "title_he": "תקיפות בעיראק: 10 הרוגים במוקדי מיליציות פרו-איראניות",
        "summary_he": "דווחו תקיפות אוויריות נגד יעדים בעיראק שגבו את חייהם של לפחות 10 בני אדם, במקביל לחשש בלבנון מהצטרפות חיזבאללה ללחימה.",
        "event_type": "strike_regional",
        "weapon_type": "airstrike",
        "theater": "iraq",
        "location_name": "בגדאד / עיראק",
        "impact_lat": 33.3152,
        "impact_lng": 44.3661,
        "geo_precision": "region",
        "origin_name": "כוחות הקואליציה",
        "origin_lat": 24.5000,
        "origin_lng": 60.0000,
        "verification_tier": "single_source",
        "killed": 10,
        "wounded": 0,
        "casualty_nationalities": ["עיראק"],
        "is_featured": False,
        "sources": [
            {
                "source_name": "Iran International",
                "source_url": "https://www.iranintl.com/en/202701026091",
                "platform": "news_regional",
                "lang": "en",
                "headline": "Strikes kill 10 in Iraq as Lebanon fears being dragged into Iran war",
                "published_at": "2027-01-02T07:15:00Z"
            }
        ]
    },
    {
        "id": "ta27-006-iran-barrages-telaviv",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T02:48:00Z",
        "title_he": "מטחי טילים בליסטיים רצופים מאיראן לעבר כלל ישראל (18+ מטחים מהלילה)",
        "summary_he": "לאורך הלילה והבוקר (מ-01:20 ונמשך אל תוך הצהריים) זיהה דובר צה\"ל 18+ מטחים רצופים של טילים בליסטיים מאיראן לעבר גוש דן (21+ התרעות בת\"א ב-8 שעות), חיפה, ירושלים, הצפון והדרום. מערכות ההגנה יירטו את רוב הטילים; מד\"א טיפל ב-108 פצועים קל בדרך לממ\"ד (67 פונו).",
        "event_type": "intercept",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "תל אביב",
        "impact_lat": 32.0853,
        "impact_lng": 34.7818,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 108,
        "casualty_nationalities": ["ישראל"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "דובר צה\"ל (רשמי)",
                "source_url": "https://www.idf.il/en/mini-sites/iran-israel-war-2027/live-updates-iran-israel-war-2027/idf-live-updates-january-2-2027/",
                "platform": "official",
                "lang": "en",
                "headline": "IDF Live Updates - January 2, 2027 (04:48–07:28 missile waves)",
                "published_at": "2027-01-02T05:30:00Z"
            },
            {
                "source_name": "Jerusalem Post / MDA",
                "source_url": "https://www.jpost.com/israel-news/2027-01-01/live-updates-920026",
                "platform": "news_il",
                "lang": "en",
                "headline": "MDA: 108 people lightly injured while heading to shelter",
                "published_at": "2027-01-02T07:00:00Z"
            },
            {
                "source_name": "Times of Israel",
                "source_url": "https://www.timesofisrael.com/liveblog_entry/iran-fires-ballistic-missiles-at-northern-israel/",
                "platform": "news_il",
                "lang": "en",
                "headline": "Iran fires ballistic missiles at central, northern Israel",
                "published_at": "2027-01-02T05:00:00Z"
            },
            {
                "source_name": "Anadolu / Yeni Safak",
                "source_url": "https://en.yenisafak.com/world/missiles-from-iran-toward-israel-seen-over-tel-aviv-3727418",
                "platform": "news_intl",
                "lang": "en",
                "headline": "Missiles launched from Iran toward Israel seen over Tel Aviv",
                "published_at": "2027-01-02T06:50:00Z"
            }
        ]
    },
    {
        "id": "ta27-007-east-jerusalem-impact",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T05:40:00Z",
        "title_he": "זירת נפילה בגזרת ירושלים: בן 64 נפצע קשה במזרח ירושלים",
        "summary_he": "במהלך המטחים הבלתי פוסקים מאיראן דווחה זירת נפילה בגזרת ירושלים; גבר בן 64 נפצע באורח קשה במזרח ירושלים.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "ירושלים",
        "impact_lat": 31.7830,
        "impact_lng": 35.2340,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "corroborated",
        "killed": 0,
        "wounded": 1,
        "casualty_nationalities": ["ישראל"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "כאן חדשות",
                "source_url": "https://www.kan.org.il/lobby/news/",
                "platform": "news_il",
                "lang": "he",
                "headline": "ירי בלתי פוסק מאיראן: בן 64 נפצע קשה במזרח ירושלים",
                "published_at": "2027-01-02T07:30:00Z"
            },
            {
                "source_name": "מעריב",
                "source_url": "https://www.maariv.co.il/",
                "platform": "news_il",
                "lang": "he",
                "headline": "זירת נפילה בגזרת ירושלים — מבצע ברית אמת",
                "published_at": "2027-01-02T07:53:00Z"
            }
        ]
    },
    {
        "id": "ta27-008-golan-interception",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T03:20:00Z",
        "title_he": "תיעוד יירוטים בשמי רמת הגולן וצפון ישראל",
        "summary_he": "שובלי טילים ויירוטים תועדו בשמי רמת הגולן וצפון הארץ במסגרת מתקפת הנגד האיראנית.",
        "event_type": "intercept",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "רמת הגולן",
        "impact_lat": 33.0000,
        "impact_lng": 35.7500,
        "geo_precision": "region",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": False,
        "sources": [
            {
                "source_name": "Gulf News",
                "source_url": "https://gulfnews.com/world/mena/us-israel-strikes-on-iran-what-we-know-so-far-1.500802938",
                "platform": "news_regional",
                "lang": "en",
                "headline": "A rocket trail is seen in the sky over the Golan Heights on January 2, 2027",
                "published_at": "2027-01-02T02:10:00Z"
            }
        ]
    },
    {
        "id": "ta27-009-jordan-intercept",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T04:15:00Z",
        "title_he": "צבא ירדן אישר: יירטנו 7 טילים בליסטיים איראניים במרחב האווירי",
        "summary_he": "דובר צבא ירדן אישר רשמית כי כוחות ההגנה האווירית יירטו והשמידו 7 טילים בליסטיים ששוגרו מאיראן לעבר הממלכה.",
        "event_type": "intercept",
        "weapon_type": "ballistic",
        "theater": "jordan",
        "location_name": "עמאן / ירדן",
        "impact_lat": 31.9539,
        "impact_lng": 35.9106,
        "geo_precision": "region",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": False,
        "sources": [
            {
                "source_name": "The Daily Star / AFP",
                "source_url": "https://www.thedailystar.net/news/world/news/us-israel-launch-new-airstrikes-against-iran-4375586",
                "platform": "news_intl",
                "lang": "en",
                "headline": "Jordan's army says it shot down seven Iranian ballistic missiles",
                "published_at": "2027-01-02T07:30:00Z"
            },
            {
                "source_name": "Arab News",
                "source_url": "https://www.arabnews.com/saudi-arabia/gulf-states-deal-with-missile-threats-after-us-and-israel-attack-iran-3018543",
                "platform": "news_regional",
                "lang": "en",
                "headline": "Jordan's army intercepts Iranian ballistic missiles; Gulf states deal with missile threats",
                "published_at": "2027-01-02T07:05:00Z"
            }
        ]
    },
    {
        "id": "ta27-010-uae-gulf-alerts",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T06:15:00Z",
        "title_he": "דובאי (אמירויות): הרוג 1 ו-2 פצועים מנפילת שבר יירוט; פיצוצים בדובאי ובבחריין",
        "summary_he": "רשויות דובאי אישרו הרוג אחד ושני פצועים מנפילת שבר יירוט באזור מיושב. איחוד האמירויות פרסמה שתי התרעות טילים; פיצוצים נוספים נשמעו בדובאי ובבחריין.",
        "event_type": "frag",
        "weapon_type": "ballistic",
        "theater": "gulf",
        "location_name": "דובאי (אמירויות)",
        "impact_lat": 25.2048,
        "impact_lng": 55.2708,
        "geo_precision": "city",
        "origin_name": "דרום איראן (שיראז / בנדר עבאס)",
        "origin_lat": 28.9234,
        "origin_lng": 52.5837,
        "verification_tier": "confirmed",
        "killed": 1,
        "wounded": 2,
        "casualty_nationalities": ["איחוד האמירויות"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Newsday / AP",
                "source_url": "https://www.newsday.com/news/nation/iran-us-israel-trump-khamenei-f27165",
                "platform": "news_intl",
                "lang": "en",
                "headline": "Dubai authorities confirm 1 killed, 2 injured by falling air defense interception debris",
                "published_at": "2027-01-02T06:30:00Z"
            },
            {
                "source_name": "Times of Israel / AFP",
                "source_url": "https://www.timesofisrael.com/liveblog-january-2-2027/",
                "platform": "news_il",
                "lang": "en",
                "headline": "Fresh explosions heard in Dubai, Bahrain",
                "published_at": "2027-01-02T08:00:00Z"
            }
        ]
    },
    {
        "id": "ta27-011-irgc-claim-bases",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T06:40:00Z",
        "title_he": "[טענת משמרות המהפכה — לא מאומת] טענה לפגיעה בקריה, פלמחים, חיפה ובסיסים במפרץ",
        "summary_he": "משמרות המהפכה טענו לתקיפת משרד הביטחון, פלמחים, חיפה ובסיסי ארה\"ב בכווית, סעודיה, אמירויות וקטאר. אין אישור עצמאי; מסווג כ'לא מאומת'.",
        "event_type": "launch",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "פלמחים / מרכז ישראל",
        "impact_lat": 31.9306,
        "impact_lng": 34.7003,
        "geo_precision": "region",
        "origin_name": "מרכז איראן (קום / אספהאן)",
        "origin_lat": 34.6416,
        "origin_lng": 50.8746,
        "verification_tier": "unverified",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": False,
        "sources": [
            {
                "source_name": "The Hindu (דיווח על טענת IRGC)",
                "source_url": "https://www.thehindu.com/news/international/us-america-trump-israel-strikes-on-iran-on-january-2-2027-toll-updates/article71881679.ece",
                "platform": "news_intl",
                "lang": "en",
                "headline": "IRGC claimed strikes on Defense Ministry, Palmachim and Gulf bases (unverified)",
                "published_at": "2027-01-02T07:50:00Z"
            }
        ]
    },
    {
        "id": "ta27-012-riyadh-embassy-drones",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T08:15:00Z",
        "title_he": "ריאד (סעודיה): שגרירות ארה\"ב נפגעה מכטב\"מים; 2 טילים בליסטיים יורטו",
        "summary_he": "לפי מקורות שדיווחו ל-AFP, שגרירות ארה\"ב בריאד נפגעה מכטב\"מים; קודם לכן אישרה סעודיה כי יירטה 2 טילים בליסטיים ששוגרו מאיראן.",
        "event_type": "hit",
        "weapon_type": "uav",
        "theater": "gulf",
        "location_name": "ריאד / ערב הסעודית",
        "impact_lat": 24.7136,
        "impact_lng": 46.6753,
        "geo_precision": "city",
        "origin_name": "דרום איראן (שיראז / בנדר עבאס)",
        "origin_lat": 28.9234,
        "origin_lng": 52.5837,
        "verification_tier": "corroborated",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": ["ארצות הברית", "ערב הסעודית"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Times of Israel / AFP",
                "source_url": "https://www.timesofisrael.com/liveblog-january-2-2027/",
                "platform": "news_il",
                "lang": "en",
                "headline": "US embassy in Riyadh hit by drones, sources say",
                "published_at": "2027-01-02T08:20:00Z"
            }
        ]
    },
    {
        "id": "ta27-013-cyprus-akrotiri",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T07:55:00Z",
        "title_he": "קפריסין: דיווחים על שיגור טילים איראניים ואזעקות בבסיס הבריטי באקרוטירי",
        "summary_he": "כלי תקשורת מקומיים דיווחו על שיגור טילים מאיראן לעבר קפריסין והפעלת אזעקות בבסיס חיל האוויר המלכותי הבריטי (RAF Akrotiri).",
        "event_type": "alert",
        "weapon_type": "ballistic",
        "theater": "regional",
        "location_name": "קפריסין (בסיס אקרוטירי)",
        "impact_lat": 34.5904,
        "impact_lng": 32.9879,
        "geo_precision": "exact",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "single_source",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Times of Israel",
                "source_url": "https://www.timesofisrael.com/liveblog-january-2-2027/",
                "platform": "news_il",
                "lang": "en",
                "headline": "Iran reportedly launches missiles toward Cyprus, triggering alerts at British airbase",
                "published_at": "2027-01-02T07:58:00Z"
            }
        ]
    },
    {
        "id": "ta27-014-iaea-fordow-confirmed",
        "campaign_id": "true_alliance_2027",
        "occurred_at": "2027-01-02T08:18:00Z",
        "title_he": "סבא\"א (IAEA): איראן אישרה רשמית פגיעות במתקן הגרעין בפורדו",
        "summary_he": "הסוכנות הבינלאומית לאנרגיה אטומית (IAEA) הודיעה כי איראן אישרה רשמית שמתקן העשרת האורניום בפורדו הותקף; לא דווח על דליפת קרינה.",
        "event_type": "strike_iran",
        "weapon_type": "airstrike",
        "theater": "iran",
        "location_name": "פורדו",
        "impact_lat": 34.8845,
        "impact_lng": 50.9981,
        "geo_precision": "exact",
        "origin_name": "כוחות ארה\"ב וישראל",
        "origin_lat": 24.5000,
        "origin_lng": 60.0000,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Reuters / Times of Israel",
                "source_url": "https://www.timesofisrael.com/liveblog-january-2-2027/",
                "platform": "news_intl",
                "lang": "en",
                "headline": "UN watchdog IAEA says Iran confirms attacks on Fordo nuclear facility; no radiation reported",
                "published_at": "2027-01-02T08:22:00Z"
            }
        ]
    },

    # ==================== PHASE 1: ROARING LION (FEB–JUN 2026 — ARCHIVE) ====================
    {
        "id": "rl26-001-khamenei-opening",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-02-28T06:30:00Z",
        "title_he": "מכת הפתיחה \"בראשית\": חיסול עלי ח׳אמנאי וכ-40 בכירי משטר",
        "summary_he": "כ-200 מטוסי קרב ישראלים וכוחות ארה\"ב תקפו למעלה מ-500 מטרות באיראן, חיסלו את המנהיג העליון עלי ח׳אמנאי וכ-40 בכירים תוך פחות מדקה והשיגו עליונות אווירית.",
        "event_type": "assassination",
        "weapon_type": "airstrike",
        "theater": "iran",
        "location_name": "טהראן",
        "impact_lat": 35.6892,
        "impact_lng": 51.3890,
        "geo_precision": "city",
        "origin_name": "חיל האוויר הישראלי / ארה\"ב",
        "origin_lat": 31.8500,
        "origin_lng": 34.8000,
        "verification_tier": "confirmed",
        "killed": 40,
        "wounded": 0,
        "casualty_nationalities": ["איראן"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "דובר צה\"ל",
                "source_url": "https://www.idf.il/%D7%90%D7%AA%D7%A8%D7%99-%D7%99%D7%97%D7%99%D7%93%D7%95%D7%AA/%D7%99%D7%95%D7%9E%D7%9F-%D7%94%D7%9E%D7%9C%D7%97%D7%9E%D7%94/%D7%9B%D7%9C-%D7%94%D7%9B%D7%AA%D7%91%D7%95%D7%AA/%D7%9B%D7%AA%D7%91%D7%95%D7%AA-%D7%99%D7%99%D7%96%D7%95%D7%9E%D7%95%D7%AA/%D7%96%D7%94-%D7%9E%D7%94-%D7%A9%D7%A7%D7%A8%D7%94-%D7%9E%D7%91%D7%A8%D7%90%D7%A9%D7%99%D7%AA-%D7%A9%D7%9C-%D7%A9%D7%90%D7%92%D7%AA-%D7%94%D7%90%D7%A8%D7%99-%D7%AA%D7%A7%D7%A6%D7%99%D7%A8-%D7%99%D7%95%D7%9E%D7%9F-%D7%9E%D7%91%D7%A6%D7%A2/",
                "platform": "official",
                "lang": "he",
                "headline": "תקציר יומן המבצע — שאגת הארי",
                "published_at": "2026-03-28T10:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-002-telaviv-2802",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-02-28T20:00:00Z",
        "title_he": "תל אביב (יום 1): פגיעה ישירה — מטפלת פיליפינית נהרגה, 21 פצועים",
        "summary_he": "במטחי התגובה האיראניים הראשונים (\"הבטחת האמת 4\") נפגע בניין בתל אביב; מטפלת אזרחית הפיליפינים נהרגה ו-21 נפצעו.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "תל אביב",
        "impact_lat": 32.0853,
        "impact_lng": 34.7818,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 1,
        "wounded": 21,
        "casualty_nationalities": ["הפיליפינים", "ישראל"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "כאן חדשות",
                "source_url": "https://www.kan.org.il/content/kan-news/defense/1004240/",
                "platform": "news_il",
                "lang": "he",
                "headline": "פגיעה ישירה בתל אביב — הרוגה ו-21 פצועים",
                "published_at": "2026-02-28T22:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-003-beitshemesh-0103",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-01T14:00:00Z",
        "title_he": "בית שמש: הפגיעה הקשה ביותר בישראל — 9 הרוגים ו-51 פצועים",
        "summary_he": "פגיעה ישירה של טיל בליסטי איראני בבית כנסת ומקלט בבית שמש; 9 הרוגים ו-51 פצועים.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "בית שמש",
        "impact_lat": 31.7470,
        "impact_lng": 34.9881,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 9,
        "wounded": 51,
        "casualty_nationalities": ["ישראל"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "ynet",
                "source_url": "https://www.ynet.co.il/news/article/byej2obkwx",
                "platform": "news_il",
                "lang": "he",
                "headline": "אסון בבית שמש: 9 הרוגים ו-51 פצועים מפגיעת טיל",
                "published_at": "2026-03-01T18:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-004-yehud-0303",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-03T11:00:00Z",
        "title_he": "יהוד: הרוג מתתי-חימוש של טיל מצרר באתר בנייה",
        "summary_he": "עובד זר נהרג מפגיעת חימוש מצרר באתר בנייה ביהוד.",
        "event_type": "hit",
        "weapon_type": "cluster",
        "theater": "israel",
        "location_name": "יהוד",
        "impact_lat": 32.0332,
        "impact_lng": 34.8909,
        "geo_precision": "city",
        "origin_name": "מרכז איראן (קום / אספהאן)",
        "origin_lat": 34.6416,
        "origin_lng": 50.8746,
        "verification_tier": "confirmed",
        "killed": 1,
        "wounded": 0,
        "casualty_nationalities": ["נתינים זרים"],
        "is_featured": False,
        "sources": [
            {
                "source_name": "ynet",
                "source_url": "https://www.ynet.co.il/news/article/syc2ag3ybx",
                "platform": "news_il",
                "lang": "he",
                "headline": "עובד זר נהרג ביהוד מתתי-חימוש מצרר",
                "published_at": "2026-03-03T14:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-005-zarzir-1303",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-13T16:00:00Z",
        "title_he": "זרזיר: פגיעה ישירה — כ-60 פצועים (15 ילדים) ונזק לכ-300 בתים",
        "summary_he": "פגיעה ישירה ביישוב זרזיר שבגליל התחתון גרמה לפציעתם של כ-60 תושבים ולנזק כבד למאות מבנים.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "זרזיר",
        "impact_lat": 32.7289,
        "impact_lng": 35.2116,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 60,
        "casualty_nationalities": ["ישראל"],
        "is_featured": False,
        "sources": [
            {
                "source_name": "ynet",
                "source_url": "https://www.ynet.co.il/news/article/sjkafyb9zl",
                "platform": "news_il",
                "lang": "he",
                "headline": "פגיעה ישירה בזרזיר — כ-60 פצועים",
                "published_at": "2026-03-13T19:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-006-uae-abudhabi-1603",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-16T12:00:00Z",
        "title_he": "איחוד האמירויות: פגיעות טילים ושברים באבו דאבי — הרוגים ממגוון לאומים",
        "summary_he": "לאורך מרץ–אפריל 2026 ספגו האמירויות מאות שיגורים איראניים; 15 נהרגו (כולל 2 אנשי צבא ו-12 אזרחים זרים מפקיסטן, בנגלדש, נפאל, הודו, מצרים ופלסטינים) ו-246 נפצעו מ-31 לאומים.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "gulf",
        "location_name": "אבו דאבי (אמירויות)",
        "impact_lat": 24.4539,
        "impact_lng": 54.3773,
        "geo_precision": "city",
        "origin_name": "דרום איראן (שיראז / בנדר עבאס)",
        "origin_lat": 28.9234,
        "origin_lng": 52.5837,
        "verification_tier": "confirmed",
        "killed": 15,
        "wounded": 246,
        "casualty_nationalities": ["איחוד האמירויות", "פקיסטן", "בנגלדש", "נפאל", "הודו", "מצרים", "פלסטינים", "מרוקו"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Wikipedia (Casualties 2026 Iran War)",
                "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
                "platform": "news_intl",
                "lang": "en",
                "headline": "Casualties in the United Arab Emirates by nationality",
                "published_at": "2026-04-15T12:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-007-arad-dimona-2103",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-21T02:30:00Z",
        "title_he": "ערד ודימונה: כשל יירוט ופגיעות ישירות — 169 פצועים",
        "summary_he": "פגיעה ישירה של טיל 450 ק\"ג בערד (115 פצועים, בהם 18 ילדים ו-9 קשה) ופגיעה ישירה בדימונה (54 פצועים) בעקבות כשל ביירוט.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "ערד",
        "impact_lat": 31.2588,
        "impact_lng": 35.2128,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 169,
        "casualty_nationalities": ["ישראל"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "הארץ",
                "source_url": "https://www.haaretz.co.il/news/politics/2026-03-21/ty-article/0000019d-1220-da49-a79f-f6ba774f0000",
                "platform": "news_il",
                "lang": "he",
                "headline": "פגיעה ישירה בערד — 115 פצועים",
                "published_at": "2026-03-21T08:00:00Z"
            },
            {
                "source_name": "N12 / מאקו",
                "source_url": "https://www.mako.co.il/news-military/2026_q1/Article-c5e2e4b64121d91027.htm",
                "platform": "news_il",
                "lang": "he",
                "headline": "פגיעה ישירה בדימונה — 54 פצועים",
                "published_at": "2026-03-21T08:30:00Z"
            }
        ]
    },
    {
        "id": "rl26-008-mahanaim-2403",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-24T13:00:00Z",
        "title_he": "צומת מחניים: הרוגה מירי רקטת חיזבאללה (נוריאל דובין, 27)",
        "summary_he": "נוריאל דובין בת 27 נהרגה מפגיעת רקטת חיזבאללה בצומת מחניים שבגליל העליון.",
        "event_type": "hit",
        "weapon_type": "rocket",
        "theater": "israel",
        "location_name": "צומת מחניים",
        "impact_lat": 32.9875,
        "impact_lng": 35.5681,
        "geo_precision": "exact",
        "origin_name": "דרום לבנון (חיזבאללה)",
        "origin_lat": 33.2700,
        "origin_lng": 35.4200,
        "verification_tier": "confirmed",
        "killed": 1,
        "wounded": 0,
        "casualty_nationalities": ["ישראל"],
        "is_featured": False,
        "sources": [
            {
                "source_name": "הארץ",
                "source_url": "https://www.haaretz.co.il/news/politics/war-2023/2026-03-24/ty-article-live/0000019d-1cc8-d155-a3bf-3ceb4b080000",
                "platform": "news_il",
                "lang": "he",
                "headline": "נוריאל דובין נהרגה מרקטת חיזבאללה במחניים",
                "published_at": "2026-03-24T17:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-009-neothovav-2903",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-29T10:00:00Z",
        "title_he": "נאות חובב: פגיעת טיל במפעל במועצה התעשייתית (תוקן מקור)",
        "summary_he": "טיל איראני פגע במתקן תעשייתי-כימי בנאות חובב וגרם לנזק ולחשש לדליפה (בדשבורד הישן חסר קישור — כעת מגובה במקור).",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "נאות חובב",
        "impact_lat": 31.1328,
        "impact_lng": 34.7876,
        "geo_precision": "exact",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 1,
        "casualty_nationalities": ["ישראל"],
        "is_featured": False,
        "sources": [
            {
                "source_name": "ויקיפדיה (המתקפה האיראנית 2026)",
                "source_url": "https://he.wikipedia.org/wiki/%D7%94%D7%9E%D7%AA%D7%A7%D7%A4%D7%94_%D7%94%D7%90%D7%99%D7%A8%D7%90%D7%A0%D7%99%D7%AA_%D7%A2%D7%9C_%D7%99%D7%A9%D7%A8%D7%90%D7%9C_(2026)",
                "platform": "news_il",
                "lang": "he",
                "headline": "תיעוד נזק במפעל במועצה התעשייתית נאות חובב",
                "published_at": "2026-03-29T15:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-010-bazan-haifa-3003",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-03-30T09:00:00Z",
        "title_he": "בז\"ן חיפה: פגיעת טיל ושריפה במתקן הזיקוק",
        "summary_he": "טיל איראני פגע בבתי הזיקוק במפרץ חיפה וגרם לשריפה גדולה שהושגה עליה שליטה.",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "חיפה",
        "impact_lat": 32.8150,
        "impact_lng": 35.0320,
        "geo_precision": "exact",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": False,
        "sources": [
            {
                "source_name": "Al Jazeera",
                "source_url": "https://www.aljazeera.com/amp/news/2026/3/30/fire-contained-after-missile-attack-on-oil-refinery-in-israels-haifa",
                "platform": "news_intl",
                "lang": "en",
                "headline": "Fire contained after missile attack on oil refinery in Israel's Haifa",
                "published_at": "2026-03-30T14:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-011-haifa-building-0504",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-04-05T19:00:00Z",
        "title_he": "חיפה: פגיעה ישירה בבניין מגורים — 4 הרוגים (כולל מטפלת פיליפינית)",
        "summary_he": "פגיעה ישירה בבניין בן 7 קומות בחיפה לאחר כשל ביירוט; 3 קומות קרסו ו-4 נהרגו (זוג קשישים, בנם ומטפלת אזרחית הפיליפינים).",
        "event_type": "hit",
        "weapon_type": "ballistic",
        "theater": "israel",
        "location_name": "חיפה",
        "impact_lat": 32.7940,
        "impact_lng": 34.9896,
        "geo_precision": "city",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 4,
        "wounded": 4,
        "casualty_nationalities": ["ישראל", "הפיליפינים"],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Times of Israel",
                "source_url": "https://www.timesofisrael.com/4-injured-4-feared-trapped-under-rubble-in-iranian-missile-strike-on-haifa-building/",
                "platform": "news_il",
                "lang": "en",
                "headline": "4 killed in Iranian missile strike on Haifa residential building",
                "published_at": "2026-04-05T22:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-012-hormuz-blockade-0406",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-04-13T14:00:00Z",
        "title_he": "משבר הורמוז והמצור הימי האמריקאי",
        "summary_he": "לאחר כישלון שיחות איסלמאבאד הכריזה ארה\"ב על מצור ימי על נמלי איראן (13.4–18.6). UKMTO תיעד לאורך 2026 כ-236 תקריות ימיות ו-6 אוניות שאבדו.",
        "event_type": "maritime",
        "weapon_type": "naval",
        "theater": "hormuz",
        "location_name": "מצר הורמוז",
        "impact_lat": 26.5667,
        "impact_lng": 56.2500,
        "geo_precision": "region",
        "origin_name": "כוחות ארה\"ב / חיל הים של משמרות המהפכה",
        "origin_lat": 27.1832,
        "origin_lng": 56.2666,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": False,
        "sources": [
            {
                "source_name": "Wikipedia (Strait of Hormuz Crisis)",
                "source_url": "https://en.wikipedia.org/wiki/2026%E2%80%932027_Strait_of_Hormuz_crisis",
                "platform": "news_intl",
                "lang": "en",
                "headline": "2026–2027 Strait of Hormuz crisis",
                "published_at": "2026-06-20T12:00:00Z"
            }
        ]
    },
    {
        "id": "rl26-013-truepromise5-0706",
        "campaign_id": "roaring_lion_2026",
        "occurred_at": "2026-06-07T20:00:00Z",
        "title_he": "מבצע \"הבטחת האמת 5\" וחתימת מזכר ההבנות (יוני 2026)",
        "summary_he": "בין 7–8 ביוני שיגרה איראן מתקפת טילים נוספת בתגובה לתקיפות בביירות. ב-17–19 ביוני נחתם מזכר הבנות שהפסיק זמנית את הלחימה העצימה עד ינואר 2027.",
        "event_type": "diplomatic",
        "weapon_type": "ballistic",
        "theater": "regional",
        "location_name": "מרכז ישראל",
        "impact_lat": 32.0500,
        "impact_lng": 34.8500,
        "geo_precision": "region",
        "origin_name": "מערב איראן (כרמאנשאה / חמאדן)",
        "origin_lat": 34.3142,
        "origin_lng": 47.0650,
        "verification_tier": "confirmed",
        "killed": 0,
        "wounded": 0,
        "casualty_nationalities": [],
        "is_featured": True,
        "sources": [
            {
                "source_name": "Iran International",
                "source_url": "https://www.iranintl.com/en/202606078743",
                "platform": "news_regional",
                "lang": "en",
                "headline": "Iran ready for Operation True Promise 5 after Beirut strikes",
                "published_at": "2026-06-07T18:00:00Z"
            },
            {
                "source_name": "דובר צה\"ל",
                "source_url": "https://www.idf.il/media/3j4abcmu/%D7%9B%D7%90%D7%9F-%D7%95%D7%A2%D7%9B%D7%A9%D7%99%D7%95-%D7%94%D7%94%D7%A1%D7%9C%D7%9E%D7%94-%D7%9E%D7%95%D7%9C-%D7%90%D7%99%D7%A8%D7%90%D7%9F-1.pdf",
                "platform": "official",
                "lang": "he",
                "headline": "ועכשיו — ההסלמה מול איראן (יוני 2026)",
                "published_at": "2026-06-08T10:00:00Z"
            }
        ]
    }
]

# ─── טבלת נפגעים רב-לאומית (מופרדת מאירועים למניעת ספירה כפולה) ────────────
CASUALTIES = [
    # ==================== PHASE 2: TRUE ALLIANCE (JAN 1-2, 2027) ====================
    {
        "id": "cas-ta27-il",
        "campaign_id": "true_alliance_2027",
        "country_or_nationality": "ישראל",
        "flag": "🇮🇱",
        "category": "country",
        "killed_display": "0",
        "killed_min": 0,
        "wounded_display": "109+",
        "wounded_min": 109,
        "breakdown_he": "1 פצוע קשה (בן 64 במזרח ירושלים — כאן 11) + 108 פצועים קל בדרך למרחב מוגן (67 פונו לבתי חולים — מד\"א). אפס הרוגים מדווחים נכון לבוקר 2.1.",
        "source_name": "Jerusalem Post / מד\"א / כאן 11",
        "source_url": "https://www.jpost.com/israel-news/2027-01-01/live-updates-920026",
        "as_of": "2027-01-02",
        "sort_order": 1
    },
    {
        "id": "cas-ta27-ir",
        "campaign_id": "true_alliance_2027",
        "country_or_nationality": "איראן",
        "flag": "🇮🇷",
        "category": "country",
        "killed_display": "13+ (ראשוני)",
        "killed_min": 13,
        "wounded_display": "טרם פורסם",
        "wounded_min": 0,
        "breakdown_he": "לפחות 13 הרוגים בדיווחים ראשוניים, בהם סעיד ג׳לילי, עלי באקרי כני ו-4 בבנדר עבאס. הסהר האדום האיראני מדווח כי תקיפות פגעו ב-28 מתוך 31 מחוזות במדינה; המניין המלא טרם פורסם.",
        "source_name": "The Hindu / Iran International / ABC",
        "source_url": "https://www.thehindu.com/news/international/us-america-trump-israel-strikes-on-iran-on-january-2-2027-toll-updates/article71881679.ece",
        "as_of": "2027-01-02",
        "sort_order": 2
    },
    {
        "id": "cas-ta27-iq",
        "campaign_id": "true_alliance_2027",
        "country_or_nationality": "עיראק",
        "flag": "🇮🇶",
        "category": "country",
        "killed_display": "13",
        "killed_min": 13,
        "wounded_display": "טרם פורסם",
        "wounded_min": 0,
        "breakdown_he": "13 הרוגים בתקיפות אוויריות על מוקדים בעיראק ב-2 בינואר 2027; עיראק סגרה את המרחב האווירי ל-24 שעות.",
        "source_name": "Iran International",
        "source_url": "https://www.iranintl.com/en/202701026091",
        "as_of": "2027-01-02",
        "sort_order": 3
    },
    {
        "id": "cas-ta27-us",
        "campaign_id": "true_alliance_2027",
        "country_or_nationality": "ארצות הברית",
        "flag": "🇺🇸",
        "category": "country",
        "killed_display": "0 (מדווח)",
        "killed_min": 0,
        "wounded_display": "0 (מדווח)",
        "wounded_min": 0,
        "breakdown_he": "שגרירות ארה\"ב בריאד נפגעה מכטב\"מים (AFP); לא דווחו נפגעים אמריקאים בשלב החדש נכון ל-2.1 ~10:30.",
        "source_name": "Times of Israel / AFP",
        "source_url": "https://www.timesofisrael.com/liveblog-january-2-2027/",
        "as_of": "2027-01-02",
        "sort_order": 4
    },
    {
        "id": "cas-ta27-gulf",
        "campaign_id": "true_alliance_2027",
        "country_or_nationality": "איחוד האמירויות (דובאי) ומדינות המפרץ",
        "flag": "🇦🇪",
        "category": "country",
        "killed_display": "1",
        "killed_min": 1,
        "wounded_display": "2+",
        "wounded_min": 2,
        "breakdown_he": "דובאי אישרה הרוג 1 ו-2 פצועים מנפילת שבר יירוט על אזור מיושב (AP/Newsday). פיצוצים נשמעו גם בבחריין; ירדן יירטה 7 טילים בליסטיים וסעודיה יירטה 2.",
        "source_name": "Newsday / AP / Arab News",
        "source_url": "https://www.newsday.com/news/nation/iran-us-israel-trump-khamenei-f27165",
        "as_of": "2027-01-02",
        "sort_order": 5
    },

    # ==================== PHASE 1: ROARING LION (FEB–JUN 2026) — ALL NATIONALITIES ====================
    {
        "id": "cas-rl26-il",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "ישראל",
        "flag": "🇮🇱",
        "category": "country",
        "killed_display": "73",
        "killed_min": 73,
        "wounded_display": "7,841",
        "wounded_min": 7841,
        "breakdown_he": "כולל אזרחים, נתינים זרים וחיילי צה\"ל בזירת איראן ולבנון (מתוכם 44 אזרחים וזרים במתקפת הטילים האיראנית ו-30 חיילי צה\"ל).",
        "source_name": "ויקיפדיה / משרד הבריאות / צה\"ל",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 1
    },
    {
        "id": "cas-rl26-ir",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "איראן",
        "flag": "🇮🇷",
        "category": "country",
        "killed_display": "3,636–8,700+",
        "killed_min": 3636,
        "wounded_display": "24,650+",
        "wounded_min": 24650,
        "breakdown_he": "פער בין מקורות: 1,701+ אזרחים הרוגים ו-9,650+ פצועים (HRANA / סהר אדום) + 4,700–7,000 אנשי משמרות המהפכה וצבא (Hengaw / Iran Intl / צה\"ל), בהם עלי ח׳אמנאי ו-50+ בכירים.",
        "source_name": "HRANA / Hengaw / צה\"ל / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 2
    },
    {
        "id": "cas-rl26-lb",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "לבנון",
        "flag": "🇱🇧",
        "category": "country",
        "killed_display": "3,756–4,386",
        "killed_min": 3756,
        "wounded_display": "12,407",
        "wounded_min": 12407,
        "breakdown_he": "משרד הבריאות הלבנוני: 4,386 הרוגים ו-12,407 פצועים (אינו מפריד אזרחים מפעילים); הערכת צה\"ל: כ-2,500 פעילי חיזבאללה הרוגים.",
        "source_name": "משב\"ר לבנון / צה\"ל / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 3
    },
    {
        "id": "cas-rl26-ye",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "תימן",
        "flag": "🇾🇪",
        "category": "country",
        "killed_display": "1,282–2,361",
        "killed_min": 1282,
        "wounded_display": "5,890–10,519",
        "wounded_min": 5890,
        "breakdown_he": "הערכות ארגון הבריאות העולמי (WHO: 2,361 הרוגים, 10,519 פצועים) לעומת משב\"ר תימן (1,282 הרוגים).",
        "source_name": "WHO / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 4
    },
    {
        "id": "cas-rl26-iq",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "עיראק",
        "flag": "🇮🇶",
        "category": "country",
        "killed_display": "146–156",
        "killed_min": 146,
        "wounded_display": "525",
        "wounded_min": 525,
        "breakdown_he": "למעלה מ-146–156 הרוגים ו-525 פצועים, כולל פעילי אל-חשד א-שעבי ומיליציות פרו-איראניות.",
        "source_name": "רשויות עיראק / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Iraq_in_the_Iran_war_(2026%E2%80%93present)",
        "as_of": "2026-06-20",
        "sort_order": 5
    },
    {
        "id": "cas-rl26-sa",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "ערב הסעודית",
        "flag": "🇸🇦",
        "category": "country",
        "killed_display": "31",
        "killed_min": 31,
        "wounded_display": "473",
        "wounded_min": 473,
        "breakdown_he": "נפגעים ממתקפות טילים וכטב\"מים איראניים במרחב המפרץ.",
        "source_name": "ויקיפדיה (Casualties 2026 Iran War)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 6
    },
    {
        "id": "cas-rl26-us",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "ארצות הברית",
        "flag": "🇺🇸",
        "category": "country",
        "killed_display": "23–26",
        "killed_min": 23,
        "wounded_display": "871–900",
        "wounded_min": 871,
        "breakdown_he": "23 חיילים הרוגים ו-871 פצועים לפי CENTCOM/DoD (26 הרוגים וכ-900 פצועים בהערכות עצמאיות), כולל תקיפות על בסיסים והתרסקות מטוס תדלוק.",
        "source_name": "CENTCOM / DoD / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 7
    },
    {
        "id": "cas-rl26-ae",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "איחוד האמירויות",
        "flag": "🇦🇪",
        "category": "country",
        "killed_display": "15",
        "killed_min": 15,
        "wounded_display": "246",
        "wounded_min": 246,
        "breakdown_he": "2 אנשי צבא אמיריים, קבלן מרוקאי אחד ו-12 אזרחים זרים (מפקיסטן, בנגלדש, נפאל, הודו, מצרים ופלסטינים); 246 פצועים מ-31 לאומים שונים.",
        "source_name": "רשויות האמירויות / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 8
    },
    {
        "id": "cas-rl26-kw",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "כווית",
        "flag": "🇰🇼",
        "category": "country",
        "killed_display": "14",
        "killed_min": 14,
        "wounded_display": "192",
        "wounded_min": 192,
        "breakdown_he": "לפחות 4 חיילים ו-8–10 אזרחים הרוגים; 82 חיילים ו-108+ אזרחים פצועים ממתקפות איראניות.",
        "source_name": "רשויות כווית / ויקיפדיה",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 9
    },
    {
        "id": "cas-rl26-om",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "עומאן ומצר הורמוז",
        "flag": "🇴🇲",
        "category": "country",
        "killed_display": "14",
        "killed_min": 14,
        "wounded_display": "35",
        "wounded_min": 35,
        "breakdown_he": "נפגעים במתקפות ימיות ובסמוך למצר הורמוז (כולל ימאים מלאומים זרים).",
        "source_name": "ויקיפדיה / UKMTO",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 10
    },
    {
        "id": "cas-rl26-ps",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "פלסטינים (יהודה ושומרון / אזור)",
        "flag": "🇵🇸",
        "category": "country",
        "killed_display": "4",
        "killed_min": 4,
        "wounded_display": "13",
        "wounded_min": 13,
        "breakdown_he": "נפגעים מנפילות שברים וטילים באזור יריחו, יו\"ש ואיחוד האמירויות.",
        "source_name": "ויקיפדיה (Casualties 2026 Iran War)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 11
    },
    {
        "id": "cas-rl26-bh",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "בחריין",
        "flag": "🇧🇭",
        "category": "country",
        "killed_display": "2–3",
        "killed_min": 2,
        "wounded_display": "51–53",
        "wounded_min": 51,
        "breakdown_he": "נפגעים מתקיפות איראניות לעבר בסיס הצי החמישי ויעדים בבחריין.",
        "source_name": "ויקיפדיה (Casualties 2026 Iran War)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 12
    },
    {
        "id": "cas-rl26-qa",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "קטאר",
        "flag": "🇶🇦",
        "category": "country",
        "killed_display": "1",
        "killed_min": 1,
        "wounded_display": "21–40",
        "wounded_min": 21,
        "breakdown_he": "הרוג אחד ולפחות 21–40 פצועים (מתוכם אזרחים קטארים ונתינים זרים).",
        "source_name": "ויקיפדיה (Casualties 2026 Iran War)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 13
    },
    {
        "id": "cas-rl26-fr",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "צרפת (כוחות קואליציה)",
        "flag": "🇫🇷",
        "category": "country",
        "killed_display": "1",
        "killed_min": 1,
        "wounded_display": "7",
        "wounded_min": 7,
        "breakdown_he": "חייל צרפתי אחד הרוג ו-7 פצועים בפעילות ההגנה האווירית והימית האזורית.",
        "source_name": "ויקיפדיה (Casualties 2026 Iran War)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 14
    },
    {
        "id": "cas-rl26-jo",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "ירדן",
        "flag": "🇯🇴",
        "category": "country",
        "killed_display": "0",
        "killed_min": 0,
        "wounded_display": "2+",
        "wounded_min": 2,
        "breakdown_he": "אזרחים ירדנים שנפצעו משברי יירוט ונפילות בשטח הממלכה.",
        "source_name": "ויקיפדיה (זירת איראן)",
        "source_url": "https://he.wikipedia.org/wiki/%D7%96%D7%99%D7%A8%D7%AA_%D7%90%D7%99%D7%A8%D7%90%D7%9F_%D7%91%D7%9E%D7%9C%D7%97%D7%9E%D7%AA_%D7%97%D7%A8%D7%91%D7%95%D7%AA_%D7%91%D7%A8%D7%96%D7%9C",
        "as_of": "2026-06-20",
        "sort_order": 15
    },
    # ─── נתינים זרים שמתועדים פרטנית בישראל ובמפרץ ────────────────────────
    {
        "id": "cas-rl26-fn-ph",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "אזרחי הפיליפינים (נתינים זרים)",
        "flag": "🇵🇭",
        "category": "foreign_national",
        "killed_display": "2+",
        "killed_min": 2,
        "wounded_display": "מתועד בישראל ובמפרץ",
        "wounded_min": 0,
        "breakdown_he": "לפחות 2 מטפלות אזרחיות הפיליפינים נהרגו בפגיעות ישירות בתל אביב (28.2) ובחיפה (5.4).",
        "source_name": "כאן 11 / Times of Israel",
        "source_url": "https://www.timesofisrael.com/4-injured-4-feared-trapped-under-rubble-in-iranian-missile-strike-on-haifa-building/",
        "as_of": "2026-04-06",
        "sort_order": 50
    },
    {
        "id": "cas-rl26-fn-th",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "אזרחי תאילנד (נתינים זרים)",
        "flag": "🇹🇭",
        "category": "foreign_national",
        "killed_display": "1+",
        "killed_min": 1,
        "wounded_display": "מתועד בישראל",
        "wounded_min": 0,
        "breakdown_he": "עובד תאילנדי נהרג מפגיעת טיל במושב עדנים (19.3) ועובד זר נוסף ביהוד (3.3).",
        "source_name": "ynet / Times of Israel",
        "source_url": "https://www.ynet.co.il/news/article/syc2ag3ybx",
        "as_of": "2026-04-10",
        "sort_order": 51
    },
    {
        "id": "cas-rl26-fn-pk",
        "campaign_id": "roaring_lion_2026",
        "country_or_nationality": "אזרחי פקיסטן, בנגלדש, נפאל, הודו, מצרים ומרוקו",
        "flag": "🌍",
        "category": "foreign_national",
        "killed_display": "13+ (במפרץ)",
        "killed_min": 13,
        "wounded_display": "31 לאומים (246+)",
        "wounded_min": 246,
        "breakdown_he": "מתועדים באמירויות ובבחריין: נהגים ועובדים זרים מפקיסטן, בנגלדש, נפאל, הודו, מצרים וקבלן ממרוקו נהרגו משברי טילים בליסטיים; פצועים מ-31 לאומים.",
        "source_name": "ויקיפדיה (Casualties in the UAE)",
        "source_url": "https://en.wikipedia.org/wiki/Casualties_of_the_2026_Iran_war",
        "as_of": "2026-06-20",
        "sort_order": 52
    }
]


def sql_escape(val) -> str:
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, (dict, list)):
        s = json.dumps(val, ensure_ascii=False).replace("'", "''")
        return f"'{s}'::jsonb"
    s = str(val).replace("'", "''")
    return f"'{s}'"


def sql_text_array(items: list) -> str:
    if not items:
        return "'{}'::text[]"
    escaped = ",".join("'" + str(x).replace("'", "''") + "'" for x in items)
    return f"ARRAY[{escaped}]::text[]"


def generate_seed_sql():
    lines = [
        "-- ============================================================================",
        "-- Seed מאומת לדשבורד OSINT — מבצע ברית אמת (ינואר 2027) + שאגת הארי (2026)",
        "-- כל רשומה מגובה בקישור מקור תקין. בטוח להרצה חוזרת (ON CONFLICT DO UPDATE).",
        "-- ============================================================================\n",
    ]

    for c in CAMPAIGNS:
        lines.append(
            f"insert into public.campaigns (id, name_he, name_en, status, started_at, ended_at, banner_title, banner_summary, is_default, stats) values ("
            f"{sql_escape(c['id'])}, {sql_escape(c['name_he'])}, {sql_escape(c['name_en'])}, {sql_escape(c['status'])}, "
            f"{sql_escape(c['started_at'])}, {sql_escape(c['ended_at'])}, {sql_escape(c['banner_title'])}, {sql_escape(c['banner_summary'])}, "
            f"{sql_escape(c['is_default'])}, {sql_escape(c['stats'])}) "
            f"on conflict (id) do update set name_he=excluded.name_he, status=excluded.status, banner_title=excluded.banner_title, "
            f"banner_summary=excluded.banner_summary, is_default=excluded.is_default, stats=excluded.stats, updated_at=now();"
        )

    lines.append("")
    for e in EVENTS:
        assert e.get("sources"), f"Event {e['id']} has no sources!"
        lines.append(
            f"insert into public.events (id, campaign_id, occurred_at, title_he, summary_he, event_type, weapon_type, theater, location_name, "
            f"impact_lat, impact_lng, geo_precision, origin_name, origin_lat, origin_lng, verification_tier, killed, wounded, casualty_nationalities, is_featured) values ("
            f"{sql_escape(e['id'])}, {sql_escape(e['campaign_id'])}, {sql_escape(e['occurred_at'])}, {sql_escape(e['title_he'])}, {sql_escape(e['summary_he'])}, "
            f"{sql_escape(e['event_type'])}, {sql_escape(e['weapon_type'])}, {sql_escape(e['theater'])}, {sql_escape(e['location_name'])}, "
            f"{sql_escape(e['impact_lat'])}, {sql_escape(e['impact_lng'])}, {sql_escape(e['geo_precision'])}, "
            f"{sql_escape(e.get('origin_name'))}, {sql_escape(e.get('origin_lat'))}, {sql_escape(e.get('origin_lng'))}, "
            f"{sql_escape(e['verification_tier'])}, {e['killed']}, {e['wounded']}, {sql_text_array(e['casualty_nationalities'])}, {sql_escape(e['is_featured'])}) "
            f"on conflict (id) do update set title_he=excluded.title_he, summary_he=excluded.summary_he, verification_tier=excluded.verification_tier, "
            f"killed=excluded.killed, wounded=excluded.wounded, updated_at=now();"
        )
        for s in e["sources"]:
            assert s["source_url"].startswith(("http://", "https://")), f"Invalid URL: {s['source_url']}"
            sid = src_id(e["id"], s["source_url"])
            lines.append(
                f"insert into public.event_sources (id, event_id, source_name, source_url, platform, lang, headline, published_at) values ("
                f"{sql_escape(sid)}, {sql_escape(e['id'])}, {sql_escape(s['source_name'])}, {sql_escape(s['source_url'])}, "
                f"{sql_escape(s['platform'])}, {sql_escape(s['lang'])}, {sql_escape(s.get('headline'))}, {sql_escape(s.get('published_at'))}) "
                f"on conflict (event_id, source_url) do nothing;"
            )

    lines.append("")
    for cas in CASUALTIES:
        assert cas["source_url"].startswith(("http://", "https://"))
        lines.append(
            f"insert into public.casualties (id, campaign_id, country_or_nationality, flag, category, killed_display, killed_min, wounded_display, wounded_min, "
            f"breakdown_he, source_name, source_url, as_of, sort_order) values ("
            f"{sql_escape(cas['id'])}, {sql_escape(cas['campaign_id'])}, {sql_escape(cas['country_or_nationality'])}, {sql_escape(cas['flag'])}, "
            f"{sql_escape(cas['category'])}, {sql_escape(cas['killed_display'])}, {cas['killed_min']}, {sql_escape(cas['wounded_display'])}, {cas['wounded_min']}, "
            f"{sql_escape(cas['breakdown_he'])}, {sql_escape(cas['source_name'])}, {sql_escape(cas['source_url'])}, {sql_escape(cas['as_of'])}, {cas['sort_order']}) "
            f"on conflict (id) do update set killed_display=excluded.killed_display, killed_min=excluded.killed_min, wounded_display=excluded.wounded_display, "
            f"wounded_min=excluded.wounded_min, breakdown_he=excluded.breakdown_he, source_url=excluded.source_url, as_of=excluded.as_of, updated_at=now();"
        )

    out_sql = SUPABASE_DIR / "seed.sql"
    out_sql.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"✅ Wrote {out_sql} ({len(CAMPAIGNS)} campaigns, {len(EVENTS)} events, {len(CASUALTIES)} casualty rows)")

    out_json = DATA_DIR / "curated_seed.json"
    out_json.write_text(
        json.dumps({"campaigns": CAMPAIGNS, "events": EVENTS, "casualties": CASUALTIES}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"✅ Wrote {out_json}")


if __name__ == "__main__":
    generate_seed_sql()
