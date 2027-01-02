#!/usr/bin/env python3
"""
gazetteer.py — מילון גיאוגרפי רב-לאומי (עברית / אנגלית / ערבית / פרסית)
מונע נפילה לנקודת ברירת מחדל מטעה ומסווג אוטומטית זירה ורמת דיוק (exact / city / region).
"""

# Format: (canonical_he, lat, lng, theater, precision, aliases_list)
LOCATIONS = [
    # ─── ישראל (ערים, יישובים ואתרים) ─────────────────────────────────────
    ("תל אביב", 32.0853, 34.7818, "israel", "city", ["תל אביב", "תל-אביב", "ת\"א", "tel aviv", "tel-aviv", "גוש דן", "אזור דן", "gush dan"]),
    ("ירושלים", 31.7683, 35.2137, "israel", "city", ["ירושלים", "מזרח ירושלים", "אזור ירושלים", "jerusalem", "east jerusalem", "גזרת ירושלים"]),
    ("חיפה", 32.7940, 34.9896, "israel", "city", ["חיפה", "haifa", "מפרץ חיפה", "בז\"ן חיפה", "בזן"]),
    ("באר שבע", 31.2530, 34.7915, "israel", "city", ["באר שבע", "beersheba", "be'er sheva"]),
    ("רמת גן", 32.0680, 34.8248, "israel", "city", ["רמת גן", "ramat gan"]),
    ("בני ברק", 32.0833, 34.8333, "israel", "city", ["בני ברק", "bnei brak"]),
    ("פתח תקווה", 32.0840, 34.8878, "israel", "city", ["פתח תקווה", "פ\"ת", "petah tikva"]),
    ("ראשון לציון", 31.9730, 34.7925, "israel", "city", ["ראשון לציון", "ראשל\"צ", "rishon lezion", "rishon le-zion"]),
    ("בית שמש", 31.7470, 34.9881, "israel", "city", ["בית שמש", "beit shemesh"]),
    ("יהוד", 32.0332, 34.8909, "israel", "city", ["יהוד-מונוסון", "יהוד מונוסון", "ביהוד", "yehud"]),
    ("לוד", 31.9514, 34.8881, "israel", "city", ["לוד", "lod"]),
    ("רמלה", 31.9292, 34.8656, "israel", "city", ["רמלה", "ramla"]),
    ("אשדוד", 31.8044, 34.6553, "israel", "city", ["אשדוד", "ashdod"]),
    ("אשקלון", 31.6688, 34.5743, "israel", "city", ["אשקלון", "ashkelon", "אזור לכיש", "מערב לכיש"]),
    ("נתניה", 32.3215, 34.8532, "israel", "city", ["נתניה", "netanya", "אזור שרון", "השרון"]),
    ("הרצליה", 32.1624, 34.8447, "israel", "city", ["הרצליה", "herzliya"]),
    ("רחובות", 31.8928, 34.8113, "israel", "city", ["רחובות", "rehovot", "אזור השפלה", "השפלה"]),
    ("מודיעין", 31.8903, 35.0104, "israel", "city", ["מודיעין", "modi'in", "modiin"]),
    ("שומרון", 32.1700, 35.2200, "israel", "region", ["אזור שומרון", "השומרון", "אריאל", "samaria"]),
    ("אשתאול", 31.7810, 35.0106, "israel", "city", ["אשתאול", "eshtaol"]),
    ("נאות חובב", 31.1328, 34.7876, "israel", "exact", ["נאות חובב", "neot hovav", "ramat hovav"]),
    ("ערד", 31.2588, 35.2128, "israel", "city", ["ערד", "arad"]),
    ("דימונה", 31.0695, 35.0332, "israel", "city", ["דימונה", "dimona"]),
    ("אילת", 29.5577, 34.9519, "israel", "city", ["אילת", "eilat"]),
    ("נהריה", 33.0085, 35.0981, "israel", "city", ["נהריה", "nahariya"]),
    ("עכו", 32.9278, 35.0818, "israel", "city", ["עכו", "acre", "akko"]),
    ("קריית שמונה", 33.2073, 35.5721, "israel", "city", ["קריית שמונה", "קרית שמונה", "kiryat shmona"]),
    ("קריית אתא", 32.8115, 35.1132, "israel", "city", ["קריית אתא", "קרית אתא", "kiryat ata"]),
    ("צפת", 32.9646, 35.4960, "israel", "city", ["צפת", "safed", "tzfat"]),
    ("טבריה", 32.7922, 35.5312, "israel", "city", ["טבריה", "tiberias"]),
    ("כרמיאל", 32.9199, 35.2901, "israel", "city", ["כרמיאל", "karmiel"]),
    ("זרזיר", 32.7289, 35.2116, "israel", "city", ["זרזיר", "zarzir"]),
    ("משגב עם", 33.2496, 35.5453, "israel", "city", ["משגב עם", "misgav am"]),
    ("צומת מחניים", 32.9875, 35.5681, "israel", "exact", ["מחניים", "צומת מחניים", "mahanaim"]),
    ("ראש העין", 32.0958, 34.9566, "israel", "city", ["ראש העין", "rosh haayin"]),
    ("גבעתיים", 32.0717, 34.8100, "israel", "city", ["גבעתיים", "givatayim"]),
    ("פלמחים", 31.9306, 34.7003, "israel", "exact", ["פלמחים", "palmachim"]),
    ("רמת דוד", 32.6651, 35.1794, "israel", "exact", ["רמת דוד", "ramat david"]),
    ("נבטים", 31.2083, 35.0123, "israel", "exact", ["נבטים", "nevatim"]),
    ("עמק האלה", 31.6908, 34.9522, "israel", "exact", ["עמק האלה", "elah valley"]),
    ("רמת הגולן", 33.0000, 35.7500, "israel", "region", ["רמת הגולן", "הגולן", "golan heights", "golan"]),
    ("גליל עליון", 33.0800, 35.4800, "israel", "region", ["גליל עליון", "upper galilee", "הגליל"]),
    ("מרכז ישראל", 32.0500, 34.8500, "israel", "region", ["מרכז ישראל", "אזור המרכז", "central israel"]),
    ("צפון ישראל", 32.9000, 35.3000, "israel", "region", ["צפון ישראל", "northern israel", "צפון הארץ"]),
    ("דרום ישראל", 31.1500, 34.8500, "israel", "region", ["דרום ישראל", "southern israel", "הנגב", "negev"]),

    # ─── איראן (ערים, מתקני גרעין ובסיסים) ────────────────────────────────
    ("טהראן", 35.6892, 51.3890, "iran", "city", ["טהראן", "טהרן", "תהרן", "tehran", "تهران", "طهران"]),
    ("משהד", 36.2605, 59.6168, "iran", "city", ["משהד", "mashhad", "مشهد"]),
    ("פורדו", 34.8845, 50.9981, "iran", "exact", ["פורדו", "fordow", "fordo", "فردو"]),
    ("נתנז", 33.7244, 51.7272, "iran", "exact", ["נתנז", "natanz", "نطنز"]),
    ("אספהאן", 32.6546, 51.6680, "iran", "city", ["אספהאן", "איספהאן", "isfahan", "esfahan", "اصفهان"]),
    ("קום", 34.6416, 50.8746, "iran", "city", ["קום", "qom", "قم"]),
    ("כרג'", 35.8400, 50.9391, "iran", "city", ["כרג'", "כרג׳", "karaj", "کرج"]),
    ("כרמאנשאה", 34.3142, 47.0650, "iran", "city", ["כרמאנשאה", "קרמנשאה", "kermanshah", "کرمانشاه"]),
    ("תבריז", 38.0962, 46.2738, "iran", "city", ["תבריז", "tabriz", "تبریز"]),
    ("שיראז", 29.5918, 52.5837, "iran", "city", ["שיראז", "shiraz", "شیراز"]),
    ("בנדר עבאס", 27.1832, 56.2666, "iran", "city", ["בנדר עבאס", "bandar abbas", "بندرعباس"]),
    ("אראכ", 34.0954, 49.7013, "iran", "city", ["אראכ", "אראק", "arak", "اراک"]),
    ("בושהר", 28.9234, 50.8203, "iran", "city", ["בושהר", "bushehr", "بوشهر"]),
    ("אחוואז", 31.3183, 48.6706, "iran", "city", ["אחוואז", "אהוואז", "ahvaz", "اهواز"]),
    ("יזד", 31.8974, 54.3569, "iran", "city", ["יזד", "yazd", "یزد"]),
    ("מינאב", 27.1467, 57.0801, "iran", "city", ["מינאב", "minab", "میناب"]),
    ("למרד", 27.3339, 53.1789, "iran", "city", ["למרד", "lamerd", "لامرد"]),
    ("האי קשם / אי משמרות המהפכה", 26.9581, 56.2719, "iran", "region", ["qeshm", "iranian island", "אי איראני", "kharg", "חארג"]),
    ("מערב איראן", 34.2000, 47.6000, "iran", "region", ["מערב איראן", "western iran"]),
    ("מרכז איראן", 33.8000, 51.4000, "iran", "region", ["מרכז איראן", "central iran"]),
    ("איראן", 33.5000, 52.0000, "iran", "region", ["איראן", "iran", "إيران", "ایران"]),

    # ─── המפרץ הפרסי, הורמוז וירדן ────────────────────────────────────────
    ("דובאי (אמירויות)", 25.2048, 55.2708, "gulf", "city", ["דובאי", "dubai", "دبي"]),
    ("אבו דאבי (אמירויות)", 24.4539, 54.3773, "gulf", "city", ["אבו דאבי", "אבודאבי", "abu dhabi", "أبوظبي", "איחוד האמירויות", "uae"]),
    ("מנאמה (בחריין)", 26.2285, 50.5860, "gulf", "city", ["בחריין", "מנאמה", "bahrain", "manama", "البحرين"]),
    ("דוחה / אל-עודייד (קטאר)", 25.2854, 51.5310, "gulf", "city", ["קטאר", "קטר", "דוחה", "אל-עודייד", "qatar", "doha", "al udeid", "قطر"]),
    ("כווית סיטי", 29.3759, 47.9774, "gulf", "city", ["כווית", "kuwait", "الكويت"]),
    ("ריאד / ערב הסעודית", 24.7136, 46.6753, "gulf", "region", ["סעודיה", "ערב הסעודית", "ריאד", "saudi arabia", "riyadh", "السعودية"]),
    ("מצר הורמוז", 26.5667, 56.2500, "hormuz", "region", ["הורמוז", "מצר הורמוז", "strait of hormuz", "hormuz", "هرمز"]),
    ("עומאן / מפרץ עומאן", 23.6100, 58.5400, "hormuz", "region", ["עומאן", "oman", "عمان"]),
    ("עמאן / ירדן", 31.9539, 35.9106, "jordan", "region", ["ירדן", "עמאן", "עקבה", "jordan", "amman", "aqaba", "الأردن"]),
    ("קפריסין (בסיס אקרוטירי)", 34.5904, 32.9879, "regional", "exact", ["קפריסין", "אקרוטירי", "cyprus", "akrotiri"]),
    ("חמאדן", 34.7989, 48.5150, "iran", "city", ["חמאדן", "המדאן", "hamadan", "hamedan", "همدان"]),
    ("זנג׳אן", 36.6736, 48.4787, "iran", "city", ["זנג'אן", "זנג׳אן", "zanjan", "زنجان"]),
    ("חורמאבאד", 33.4878, 48.3558, "iran", "city", ["חורמאבאד", "khorramabad", "خرم‌آباد"]),

    # ─── לבנון, עיראק ותימן (ציר השלוחים) ──────────────────────────────────
    ("ביירות / הדאחייה", 33.8938, 35.5018, "lebanon", "city", ["ביירות", "דאחייה", "beirut", "dahieh", "بيروت"]),
    ("דרום לבנון", 33.2721, 35.3800, "lebanon", "region", ["דרום לבנון", "לבנון", "southern lebanon", "lebanon", "لبنان"]),
    ("בגדאד / עיראק", 33.3152, 44.3661, "iraq", "region", ["עיראק", "בגדאד", "ארביל", "iraq", "baghdad", "erbil", "العراق"]),
    ("צנעא / תימן", 15.3694, 44.1910, "yemen", "region", ["תימן", "צנעא", "חודיידה", "yemen", "sanaa", "hodeidah", "اليمن", "ים סוף", "red sea"]),
]

# אתרי שיגור ידועים לפי זירה/תוקף (לשרטוט מסלול שיגור→נפילה מבוסס מידע תקשורתי)
LAUNCH_ORIGINS = {
    "iran_west":   {"name": "מערב איראן (כרמאנשאה / חמאדן)", "lat": 34.3142, "lng": 47.0650},
    "iran_center": {"name": "מרכז איראן (קום / אספהאן)",     "lat": 34.6416, "lng": 50.8746},
    "iran_south":  {"name": "דרום איראן (שיראז / בנדר עבאס)", "lat": 28.9234, "lng": 52.5837},
    "lebanon":     {"name": "דרום לבנון (חיזבאללה)",          "lat": 33.2700, "lng": 35.4200},
    "iraq":        {"name": "מערב עיראק (מיליציות שיעיות)",   "lat": 33.4000, "lng": 43.3000},
    "yemen":       {"name": "תימן (החות'ים)",                 "lat": 15.3700, "lng": 44.1900},
    "coalition_il":{"name": "חיל האוויר הישראלי (ממערב)",     "lat": 31.8500, "lng": 34.8000},
    "coalition_us":{"name": "כוחות ארה\"ב (ים ערבי / המפרץ)", "lat": 24.5000, "lng": 60.0000},
}


def geocode_text(text: str):
    """
    מאתר את המיקום המדויק ביותר בטקסט.
    מעדיף exact > city > region כדי לא להחזיר 'איראן' אם מוזכרת 'משהד'.
    """
    t = text.lower()
    precision_rank = {"exact": 0, "city": 1, "region": 2}
    matches = []
    for name_he, lat, lng, theater, precision, aliases in LOCATIONS:
        for alias in aliases:
            a = alias.lower()
            if a in t:
                matches.append((precision_rank[precision], -len(a), name_he, lat, lng, theater, precision))
                break
    if not matches:
        return None
    matches.sort()
    _, _, name_he, lat, lng, theater, precision = matches[0]
    return {
        "location_name": name_he,
        "lat": lat,
        "lng": lng,
        "theater": theater,
        "geo_precision": precision,
    }


def infer_origin(text: str, theater: str, event_type: str):
    """מחזיר מקור שיגור משוער רק כשיש בסיס ברור בטקסט."""
    t = text.lower()
    if event_type in ("strike_iran", "assassination") or theater == "iran":
        if any(k in t for k in ["u.s.", "us ", "american", "centcom", "moab", "אמריקא", "ארה\"ב", "טראמפ"]):
            return LAUNCH_ORIGINS["coalition_us"]
        return LAUNCH_ORIGINS["coalition_il"]

    if any(k in t for k in ["חיזבאללה", "hezbollah", "מלבנון", "from lebanon", "רקטות לצפון"]):
        return LAUNCH_ORIGINS["lebanon"]
    if any(k in t for k in ["חות'ים", "חות׳ים", "houthi", "מתימן", "from yemen"]):
        return LAUNCH_ORIGINS["yemen"]
    if any(k in t for k in ["מיליציות בעיראק", "iraqi militia", "מעיראק", "from iraq"]):
        return LAUNCH_ORIGINS["iraq"]
    if any(k in t for k in ["מאיראן", "איראני", "from iran", "iranian missile", "iran launches", "iran fires", "irgc", "בליסטי"]):
        if theater in ("gulf", "hormuz"):
            return LAUNCH_ORIGINS["iran_south"]
        return LAUNCH_ORIGINS["iran_west"]
    return None
