/**
 * Iran Radar — Cloudflare Pages Worker
 * Endpoints:
 *   GET/HEAD /api/data    — Live OSINT snapshot from Cloudflare D1 (auto-synced with GitHub)
 *   POST     /api/refresh — Real-time on-demand edge scan across 14 live Telegram & RSS sources (~2-4s)
 *   POST     /api/ask     — Grounded Hebrew OSINT AI Q&A via Cloudflare Workers AI ($0)
 *   GET      /*           — Static dashboard proxy from GitHub Pages (professional domain, no username)
 */

const GITHUB_PAGES_ORIGIN = "https://noamrozenfeld.github.io/shaagat-haari";
const GITHUB_RAW_DATA = "https://raw.githubusercontent.com/noamrozenfeld/shaagat-haari/main/data/dashboard_data.json";
const UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, HEAD, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

// ─── 14 Fast Breaking Sources for On-Demand Edge Scan (~2-4s parallel) ──────
const EDGE_TG_CHANNELS = [
  { name: "פיקוד העורף (התרעות חיות)", handle: "PikudHaOref_all", platform: "sensor", lang: "he", trust: "official" },
  { name: 'דובר צה"ל (טלגרם)', handle: "idfofficial", platform: "official", lang: "he", trust: "official" },
  { name: "חדשות 12 (מבזקים)", handle: "N12LIVE", platform: "telegram", lang: "he", trust: "news" },
  { name: "ידיעות אחרונות (מבזקים)", handle: "yediotnews25", platform: "telegram", lang: "he", trust: "news" },
  { name: "אבו עלי אקספרס", handle: "abualiexpress", platform: "telegram", lang: "he", trust: "osint" },
  { name: "Clash Report", handle: "clashreport", platform: "telegram", lang: "en", trust: "osint" },
  { name: "OSINTdefender", handle: "OSINTdefender", platform: "telegram", lang: "en", trust: "osint" },
  { name: "Iran International TG", handle: "IranintlTV", platform: "telegram", lang: "en", trust: "news" },
];

const EDGE_RSS_SOURCES = [
  { name: "ynet", url: "https://www.ynet.co.il/Integration/StoryRss2.xml", platform: "news_il", lang: "he", trust: "news" },
  { name: "מעריב", url: "https://www.maariv.co.il/Rss/RssFeedsMivzakiChadashot", platform: "news_il", lang: "he", trust: "news" },
  { name: "וואלה חדשות", url: "https://rss.walla.co.il/feed/22", platform: "news_il", lang: "he", trust: "news" },
  { name: "Jerusalem Post", url: "https://www.jpost.com/rss/rssfeedsfrontpage.aspx", platform: "news_il", lang: "en", trust: "news" },
  { name: "BBC Middle East", url: "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml", platform: "news_intl", lang: "en", trust: "news" },
  { name: "Iran International", url: "https://www.iranintl.com/en/feed", platform: "news_regional", lang: "en", trust: "news" },
];

const ANCHOR_TERMS = [
  "איראן", "איראני", "טהראן", "טהרן", "משהד", "פורדו", "נתנז", "אספהאן", "איספהאן",
  "כרמאנשאה", "בושהר", "אראכ", "אראק", "אבאדאן", "משמרות המהפכה", "ברית אמת", "שאגת הארי",
  "הורמוז", "ח'אמנאי", "חמינאי", "ג'לילי", "שיגור מאיראן", "שיגורים מאיראן", "טילים מאיראן",
  "iran", "iranian", "tehran", "mashhad", "fordow", "natanz", "isfahan", "kermanshah", "bushehr",
  "irgc", "khamenei", "jalili", "true alliance", "roaring lion", "epic fury", "hormuz", "centcom",
  "إيران", "طهران", "صواريخ إيرانية", "الحرس الثوري", "ایران", "تهران", "موشک", "سپاه",
];

const ACTION_TERMS = [
  "טיל", "טילים", "שיגור", "נפילה", "פגיעה", "יירוט", "יורט", "כטב", "רקט", "אזעק", "התרע",
  "תקיפ", "פיצוץ", "פיצוצים", "חיסול", "חוסל", "הרוג", "פצוע", "נפגע", "מצרר", "שבר", "רסיס",
  "missile", "rocket", "drone", "uav", "strike", "struck", "intercept", "barrage", "launch",
  "explosion", "killed", "injured", "wounded", "siren", "alert", "bomb", "moab", "nuclear",
  "صاروخ", "صواريخ", "ضربة", "اعتراض", "موشک", "پهپاد", "حمله", "انفجار",
];

const EXCLUDE_TERMS = [
  "ספורט", "כדורגל", "כדורסל", "מתכון", 'נדל"ן', "בורסה", "סדרה", "רצח פלילי",
  "סכסוך עבריינים", "ג'נין", "טול כרם", "שכם", "soccer", "football", "tennis",
];

// Compact gazetteer matching scripts/gazetteer.py
const LOCATIONS = [
  ["תל אביב", 32.0853, 34.7818, "israel", "city", ["תל אביב", "תל-אביב", 'ת"א', "tel aviv", "גוש דן", "אזור דן"]],
  ["ירושלים", 31.7683, 35.2137, "israel", "city", ["ירושלים", "מזרח ירושלים", "אזור ירושלים", "jerusalem"]],
  ["חיפה", 32.794, 34.9896, "israel", "city", ["חיפה", "haifa", "מפרץ חיפה"]],
  ["באר שבע", 31.253, 34.7915, "israel", "city", ["באר שבע", "beersheba", "be'er sheva"]],
  ["רמת גן", 32.068, 34.8248, "israel", "city", ["רמת גן", "ramat gan"]],
  ["בני ברק", 32.0833, 34.8333, "israel", "city", ["בני ברק", "bnei brak"]],
  ["פתח תקווה", 32.084, 34.8878, "israel", "city", ["פתח תקווה", 'פ"ת', "petah tikva"]],
  ["ראשון לציון", 31.973, 34.7925, "israel", "city", ["ראשון לציון", 'ראשל"צ', "rishon lezion"]],
  ["אשדוד", 31.8044, 34.6553, "israel", "city", ["אשדוד", "ashdod"]],
  ["אשקלון", 31.6688, 34.5743, "israel", "city", ["אשקלון", "ashkelon", "אזור לכיש", "מערב לכיש"]],
  ["נתניה", 32.3215, 34.8532, "israel", "city", ["נתניה", "netanya", "אזור שרון", "השרון"]],
  ["הרצליה", 32.1624, 34.8447, "israel", "city", ["הרצליה", "herzliya"]],
  ["רחובות", 31.8928, 34.8113, "israel", "city", ["רחובות", "rehovot", "אזור השפלה", "השפלה"]],
  ["מודיעין", 31.8903, 35.0104, "israel", "city", ["מודיעין", "modiin", "modi'in"]],
  ["שומרון", 32.17, 35.22, "israel", "region", ["אזור שומרון", "השומרון", "אריאל", "samaria"]],
  ["בית שמש", 31.747, 34.9881, "israel", "city", ["בית שמש", "beit shemesh"]],
  ["לוד", 31.9514, 34.8881, "israel", "city", ["לוד", "lod"]],
  ["אילת", 29.5577, 34.9519, "israel", "city", ["אילת", "eilat"]],
  ["נהריה", 33.0085, 35.0981, "israel", "city", ["נהריה", "nahariya"]],
  ["קריית שמונה", 33.2073, 35.5721, "israel", "city", ["קריית שמונה", "קרית שמונה", "kiryat shmona"]],
  ["צפת", 32.9646, 35.496, "israel", "city", ["צפת", "tzfat", "safed"]],
  ["טבריה", 32.7922, 35.5312, "israel", "city", ["טבריה", "tiberias"]],
  ["רמת הגולן", 33.0, 35.75, "israel", "region", ["רמת הגולן", "הגולן", "golan"]],
  ["גליל עליון", 33.08, 35.48, "israel", "region", ["גליל עליון", "הגליל", "galilee"]],
  ["מרכז ישראל", 32.05, 34.85, "israel", "region", ["מרכז ישראל", "אזור המרכז", "central israel"]],
  ["צפון ישראל", 32.9, 35.3, "israel", "region", ["צפון ישראל", "צפון הארץ", "northern israel"]],
  ["דרום ישראל", 31.15, 34.85, "israel", "region", ["דרום ישראל", "הנגב", "negev", "southern israel"]],
  ["טהראן", 35.6892, 51.389, "iran", "city", ["טהראן", "טהרן", "tehran", "تهران", "طهران"]],
  ["משהד", 36.2605, 59.6168, "iran", "city", ["משהד", "mashhad", "مشهد"]],
  ["פורדו", 34.8845, 50.9981, "iran", "exact", ["פורדו", "fordow", "fordo", "فردو"]],
  ["נתנז", 33.7244, 51.7272, "iran", "exact", ["נתנז", "natanz", "نطنز"]],
  ["אספהאן", 32.6546, 51.668, "iran", "city", ["אספהאן", "איספהאן", "isfahan", "اصفهان"]],
  ["קום", 34.6416, 50.8746, "iran", "city", ["קום", "qom", "قم"]],
  ["כרמאנשאה", 34.3142, 47.065, "iran", "city", ["כרמאנשאה", "kermanshah", "کرمانشاه"]],
  ["תבריז", 38.0962, 46.2738, "iran", "city", ["תבריז", "tabriz", "تبریز"]],
  ["שיראז", 29.5918, 52.5837, "iran", "city", ["שיראז", "shiraz", "شیراز"]],
  ["בנדר עבאס", 27.1832, 56.2666, "iran", "city", ["בנדר עבאס", "bandar abbas", "بندرعباس"]],
  ["אראכ", 34.0954, 49.7013, "iran", "city", ["אראכ", "אראק", "arak", "اراک"]],
  ["בושהר", 28.9234, 50.8203, "iran", "city", ["בושהר", "bushehr", "بوشهر"]],
  ["אבאדאן", 30.3392, 48.3043, "iran", "city", ["אבאדאן", "abadan", "آبادان"]],
  ["מערב איראן", 34.2, 47.5, "iran", "region", ["מערב איראן", "western iran"]],
  ["איראן", 32.8, 53.0, "iran", "region", ["איראן", "iran", "ایران"]],
  ["ריאד / ערב הסעודית", 24.7136, 46.6753, "gulf", "city", ["ריאד", "riyadh", "سعودية", "סעודיה", "saudi"]],
  ["דובאי (אמירויות)", 25.2048, 55.2708, "gulf", "city", ["דובאי", "dubai", "دبي"]],
  ["אבו דאבי (אמירויות)", 24.4539, 54.3773, "gulf", "city", ["אבו דאבי", "abu dhabi", "uae", "האמירויות"]],
  ["דוחה / אל-עודייד (קטאר)", 25.2854, 51.531, "gulf", "city", ["דוחה", "doha", "קטאר", "qatar", "قطر"]],
  ["בחריין / מנאמה", 26.2285, 50.586, "gulf", "city", ["בחריין", "bahrain", "manama"]],
  ["כווית סיטי", 29.3759, 47.9774, "gulf", "city", ["כווית", "kuwait", "الكويت"]],
  ["עמאן / ירדן", 31.9454, 35.9284, "jordan", "city", ["ירדן", "jordan", "amman", "עמאן"]],
  ["בגדד / עיראק", 33.3152, 44.3661, "iraq", "city", ["בגדד", "baghdad", "עיראק", "iraq", "erbil"]],
  ["ביירות / לבנון", 33.8938, 35.5018, "lebanon", "city", ["ביירות", "beirut", "לבנון", "lebanon"]],
  ["מצר הורמוז", 26.5667, 56.25, "hormuz", "region", ["הורמוז", "hormuz"]],
  ["ישראל", 31.9, 34.9, "israel", "region", ["ישראל", "israel"]],
];

function jsonResponse(obj, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...CORS_HEADERS,
      ...extraHeaders,
    },
  });
}

function stripHtml(raw) {
  return String(raw || "")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/<br\s*\/?>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(parseInt(d, 10)))
    .replace(/\s+/g, " ")
    .trim();
}

function parseIso(raw) {
  if (!raw) return new Date().toISOString();
  const d = new Date(raw.trim());
  return isNaN(d.getTime()) ? new Date().toISOString() : d.toISOString();
}

function isValidUrl(u) {
  return typeof u === "string" && /^https?:\/\/\S+$/i.test(u.trim());
}

function isCampaignRelevant(text) {
  const t = text.toLowerCase();
  if (EXCLUDE_TERMS.some((ex) => t.includes(ex))) return false;
  return ANCHOR_TERMS.some((a) => t.includes(a)) && ACTION_TERMS.some((k) => t.includes(k));
}

function geocodeText(text) {
  const t = text.toLowerCase();
  for (const [name, lat, lng, theater, precision, aliases] of LOCATIONS) {
    if (aliases.some((a) => t.includes(a.toLowerCase()))) {
      return { location_name: name, lat, lng, theater, geo_precision: precision };
    }
  }
  return null;
}

function classifyEventType(text, theater) {
  const t = text.toLowerCase();
  if (["🚨", "ירי רקטות וטילים", "חדירת כלי טיס", "התקרבו למרחב מוגן"].some((k) => t.includes(k))) return "alert";
  if (["חוסל", "חיסול", "assassinated", "assassination"].some((k) => t.includes(k))) return "assassination";
  if (["פגיעה ישירה", "נפילה", "זירת נפילה", "נפצע", "נהרג", "direct hit", "impact", "casualties"].some((k) => t.includes(k))) {
    return theater === "iran" ? "strike_iran" : "hit";
  }
  if (["רסיס", "שבר", "שברים", "debris", "shrapnel"].some((k) => t.includes(k))) return "frag";
  if (["יורט", "יירוט", "יירט", "intercept", "shot down"].some((k) => t.includes(k))) return "intercept";
  if (theater === "iran" && ["תקיפ", "הופצץ", "פיצוץ", "strike", "struck", "bombed", "explosion", "moab", "حمله"].some((k) => t.includes(k))) {
    return "strike_iran";
  }
  if (theater === "hormuz" || ["אונייה", "מכלית", "tanker", "maritime"].some((k) => t.includes(k))) return "maritime";
  if (["אזעק", "התרע", "צבע אדום", "siren", "alert"].some((k) => t.includes(k))) return "alert";
  if (["שיגור", "שוגרו", "מטח", "launch", "fired", "barrage"].some((k) => t.includes(k))) return "launch";
  return theater === "iran" ? "strike_iran" : "launch";
}

function classifyWeapon(text) {
  const t = text.toLowerCase();
  if (t.includes("moab") || t.includes("gbu-43")) return "moab";
  if (t.includes("מצרר") || t.includes("cluster")) return "cluster";
  if (t.includes("בליסטי") || t.includes("ballistic")) return "ballistic";
  if (t.includes("כטב") || t.includes("drone") || t.includes("uav") || t.includes("پهپاد")) return "uav";
  if (t.includes("שיוט") || t.includes("cruise")) return "cruise";
  if (t.includes("רקט") || t.includes("rocket")) return "rocket";
  if (t.includes("חיל האוויר") || t.includes("airstrike")) return "airstrike";
  return "unknown";
}

function inferOrigin(theater, evType) {
  if (theater === "iran" && (evType === "strike_iran" || evType === "assassination")) {
    return { name: 'קואליציית ארה"ב–ישראל', lat: 31.8, lng: 34.8 };
  }
  if (["israel", "gulf", "jordan", "iraq", "hormuz"].includes(theater) && ["alert", "launch", "hit", "frag", "intercept"].includes(evType)) {
    return { name: "מערב איראן (משגרי IRGC)", lat: 34.31, lng: 47.06 };
  }
  return null;
}

function haversineKm(lat1, lng1, lat2, lng2) {
  const R = 6371;
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function shortHash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(16).padStart(8, "0");
}

async function fetchWithTimeout(url, ms = 4800) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), ms);
  try {
    const res = await fetch(url, {
      signal: ctrl.signal,
      headers: {
        "User-Agent": UA,
        Accept: "text/html,application/xml,application/rss+xml,application/json,*/*;q=0.8",
        "Accept-Language": "he-IL,he;q=0.9,en-US;q=0.8,en;q=0.7",
      },
    });
    if (!res.ok) return null;
    return await res.text();
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

async function scanTelegramChannel(ch) {
  const html = await fetchWithTimeout(`https://t.me/s/${ch.handle}`, 4800);
  if (!html) return { ok: false, name: ch.name, platform: ch.platform, items: [] };

  const items = [];
  const blocks = html.split('class="tgme_widget_message_wrap').slice(-20);
  for (const blk of blocks) {
    const postM = blk.match(/data-post="([^"]+)"/);
    const timeM = blk.match(/<time[^>]+datetime="([^"]+)"/);
    const textM = blk.match(/class="tgme_widget_message_text[^"]*"[^>]*>([\s\S]*?)<\/div>/i);
    if (!postM || !timeM || !textM) continue;
    const url = `https://t.me/${postM[1]}`;
    if (!isValidUrl(url)) continue;
    const txt = stripHtml(textM[1]);
    if (txt.length < 18) continue;
    const pubIso = parseIso(timeM[1]);
    if (pubIso < "2026-02-01") continue;

    if (ch.handle === "PikudHaOref_all") {
      if (txt.includes("האירוע הסתיים") || txt.includes("תרגיל")) continue;
      if (!["ירי רקטות וטילים", "חדירת כלי טיס", "התקרבו למרחב מוגן", "🚨"].some((k) => txt.includes(k))) continue;
    } else if (ch.handle === "N12LIVE" || ch.handle === "yediotnews25") {
      const sirenFlash = ["אזעקות", "אזעקה", "שיגור", "שיגורים", "יירוט", "נפילה", "רסיסים", "טילים", 'כטב"מ'].some((k) =>
        txt.includes(k)
      );
      if (!isCampaignRelevant(txt) && !sirenFlash) continue;
    } else if (!isCampaignRelevant(txt)) {
      continue;
    }

    items.push({
      id: "edge-tg-" + shortHash(url),
      source_name: ch.name,
      source_handle: `@${ch.handle}`,
      platform: ch.platform,
      lang: ch.lang,
      trust: ch.trust,
      title: txt.slice(0, 180),
      excerpt: txt.slice(0, 320),
      url,
      published_at: pubIso,
    });
  }
  return { ok: true, name: ch.name, platform: ch.platform, items };
}

async function scanRssSource(src) {
  const xml = await fetchWithTimeout(src.url, 4800);
  if (!xml) return { ok: false, name: src.name, platform: src.platform, items: [] };

  const items = [];
  const entries = xml.match(/<(item|entry)\b[\s\S]*?<\/\1>/gi) || [];
  for (const raw of entries.slice(0, 22)) {
    const titleM = raw.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
    const descM = raw.match(/<(description|summary)[^>]*>([\s\S]*?)<\/\1>/i);
    let link = "";
    const linkTag = raw.match(/<link[^>]*>([\s\S]*?)<\/link>/i);
    if (linkTag && linkTag[1].trim()) {
      link = stripHtml(linkTag[1]);
    } else {
      const hrefM = raw.match(/<link[^>]+href="([^"]+)"/i);
      if (hrefM) link = hrefM[1].trim();
    }
    const pubM = raw.match(/<(pubDate|updated|published)[^>]*>([\s\S]*?)<\/\1>/i);
    if (!isValidUrl(link)) continue;
    const title = stripHtml(titleM ? titleM[1] : "");
    const desc = stripHtml(descM ? descM[2] : "");
    const combined = `${title} ${desc}`.trim();
    if (combined.length < 16 || !isCampaignRelevant(combined)) continue;
    const pubIso = parseIso(pubM ? pubM[2] : "");
    if (pubIso < "2026-02-01") continue;

    items.push({
      id: "edge-rss-" + shortHash(link),
      source_name: src.name,
      source_handle: null,
      platform: src.platform,
      lang: src.lang,
      trust: src.trust,
      title: (title || desc).slice(0, 200),
      excerpt: desc.slice(0, 320),
      url: link,
      published_at: pubIso,
    });
  }
  return { ok: true, name: src.name, platform: src.platform, items };
}

function mergeEdgeItemsIntoSnapshot(base, rawItems, healthList, nowIso) {
  const events = Array.isArray(base.events) ? base.events.map((e) => ({ ...e, sources: [...(e.sources || [])] })) : [];
  const feed = Array.isArray(base.osint_feed) ? [...base.osint_feed] : [];
  const existingFeedUrls = new Set(feed.map((f) => f.url));

  let newEventsCount = 0;
  let newFeedCount = 0;
  let newestAddedEvent = null;

  for (const item of rawItems) {
    if (!isValidUrl(item.url)) continue;

    // 1. Add to OSINT feed if unseen
    if (!existingFeedUrls.has(item.url)) {
      existingFeedUrls.add(item.url);
      feed.push({
        id: item.id,
        source_name: item.source_name,
        source_handle: item.source_handle,
        platform: item.platform,
        lang: item.lang,
        title: item.title,
        excerpt: item.excerpt,
        url: item.url,
        published_at: item.published_at,
        verification_tier: item.trust === "official" ? "confirmed" : "single_source",
      });
      newFeedCount++;
    }

    // 2. Geocode & cluster into events
    const fullText = `${item.title} ${item.excerpt}`;
    const geo = geocodeText(fullText);
    if (!geo) continue;

    const campaignId = item.published_at >= "2026-12-31" ? "true_alliance_2027" : "roaring_lion_2026";
    const evType = classifyEventType(fullText, geo.theater);
    const weapon = classifyWeapon(fullText);
    const ver = item.trust === "official" ? "confirmed" : item.trust === "social_unverified" ? "unverified" : "single_source";
    const origin = inferOrigin(geo.theater, evType);
    const itemMs = new Date(item.published_at).getTime();

    const srcObj = {
      source_name: item.source_name,
      source_url: item.url,
      platform: item.platform,
      lang: item.lang || "he",
      headline: item.title.slice(0, 200),
      published_at: item.published_at,
    };

    // Tight 10-min dedup for live alerts, 25-min for launches, 4h for strikes
    const maxWindowMs = (evType === "alert" ? 10 * 60 : evType === "launch" ? 25 * 60 : 4 * 3600) * 1000;
    let matched = null;
    for (const ev of events) {
      if (ev.campaign_id !== campaignId) continue;
      if (ev.impact_lat == null || ev.impact_lng == null) continue;
      if (evType === "alert" && ev.event_type !== "alert") continue;
      if (evType === "launch" && ev.event_type !== "alert" && ev.event_type !== "launch") continue;
      const evMs = new Date(ev.occurred_at).getTime();
      if (isNaN(evMs) || Math.abs(itemMs - evMs) > maxWindowMs) continue;
      if (ev.theater === geo.theater && haversineKm(ev.impact_lat, ev.impact_lng, geo.lat, geo.lng) <= 35) {
        matched = ev;
        break;
      }
    }

    if (matched) {
      if (!matched.sources.some((s) => s.source_url === srcObj.source_url)) {
        matched.sources.push(srcObj);
        if (item.published_at > matched.occurred_at && !String(matched.id).startsWith("ta27-") && !String(matched.id).startsWith("rl26-")) {
          matched.occurred_at = item.published_at;
        }
        const uniqueNames = new Set(matched.sources.map((s) => s.source_name));
        if (matched.verification_tier === "single_source" && uniqueNames.size >= 2) {
          matched.verification_tier = "corroborated";
        }
        if (ver === "confirmed") matched.verification_tier = "confirmed";
      }
    } else {
      const bucket = evType === "alert" || evType === "launch" ? item.published_at.slice(0, 15) : item.published_at.slice(0, 13);
      const evId = "live-" + shortHash(`${campaignId}|${geo.location_name}|${evType}|${bucket}`);
      const newEv = {
        id: evId,
        campaign_id: campaignId,
        occurred_at: item.published_at,
        title_he: item.title.slice(0, 180),
        summary_he: (item.excerpt || item.title).slice(0, 320),
        event_type: evType,
        weapon_type: weapon,
        theater: geo.theater,
        location_name: geo.location_name,
        impact_lat: geo.lat,
        impact_lng: geo.lng,
        geo_precision: geo.geo_precision,
        origin_name: origin ? origin.name : null,
        origin_lat: origin ? origin.lat : null,
        origin_lng: origin ? origin.lng : null,
        verification_tier: ver,
        killed: 0,
        wounded: 0,
        casualty_nationalities: [],
        is_featured: false,
        sources: [srcObj],
      };
      events.push(newEv);
      newEventsCount++;
      if (!newestAddedEvent || newEv.occurred_at > newestAddedEvent.occurred_at) {
        newestAddedEvent = newEv;
      }
    }
  }

  // Filter out any stale pre-2026 auto junk, sort descending
  const cleanEvents = events
    .filter((e) => (e.sources || []).length > 0 && (String(e.id).startsWith("rl26-") || String(e.id).startsWith("ta27-") || (e.occurred_at || "") >= "2026-02-01"))
    .sort((a, b) => (b.occurred_at || "").localeCompare(a.occurred_at || ""))
    .slice(0, 260);

  const cleanFeed = feed
    .filter((f) => isValidUrl(f.url) && (f.published_at || "") >= "2026-02-01")
    .sort((a, b) => (b.published_at || "").localeCompare(a.published_at || ""))
    .slice(0, 300);

  // Merge source health statuses
  const existingHealth = new Map(((base.pipeline && base.pipeline.source_health) || []).map((h) => [h.name, h]));
  for (const h of healthList) {
    existingHealth.set(h.name, {
      name: h.name,
      platform: h.platform,
      status: h.ok ? "ok" : "error",
      count: h.items.length,
    });
  }
  const mergedHealth = Array.from(existingHealth.values());
  const totalOk = mergedHealth.filter((h) => h.status === "ok").length;

  // Live auto-increment official IDF missile barrages from freshly scanned @idfofficial posts
  const campaigns = Array.isArray(base.campaigns)
    ? base.campaigns.map((c) => ({ ...c, stats: { ...(c.stats || {}) } }))
    : [];
  const ta27 = campaigns.find((c) => c.id === "true_alliance_2027");
  if (ta27) {
    const idSet = new Set((ta27.stats.idf_barrage_ids || []).map((x) => String(x)));
    let latestBarrageIso = ta27.stats.idf_last_barrage_at || "";
    for (const item of rawItems) {
      if (item.source_handle !== "@idfofficial") continue;
      if ((item.published_at || "") < "2027-01-01T22:00:00") continue;
      const txt = `${item.title || ""} ${item.excerpt || ""}`;
      if (
        txt.includes("identified missiles launched from Iran") ||
        txt.includes("זיהה כי שוגרו טילים מאיראן") ||
        txt.includes("זוהו שיגורים מאיראן")
      ) {
        const m = String(item.url || "").match(/\/idfofficial\/(\d+)/i);
        if (m) {
          idSet.add(m[1]);
          if ((item.published_at || "") > latestBarrageIso) latestBarrageIso = item.published_at;
        }
      }
    }
    if (idSet.size > 0) {
      const sortedIds = Array.from(idSet).sort((a, b) => Number(a) - Number(b));
      const count = Math.max(sortedIds.length, Number(ta27.stats.idf_barrage_count || 0));
      ta27.stats.idf_barrage_ids = sortedIds;
      ta27.stats.idf_barrage_count = count;
      ta27.stats.idf_last_barrage_at = latestBarrageIso;
      ta27.stats.missile_waves_il = `${count} מטחים · עשרות טילים`;
      let lastIst = "";
      if (latestBarrageIso) {
        const d = new Date(latestBarrageIso);
        if (!isNaN(d.getTime())) {
          const ist = new Date(d.getTime() + 2 * 3600 * 1000);
          lastIst = ` · מטח אחרון ${String(ist.getUTCHours()).padStart(2, "0")}:${String(ist.getUTCMinutes()).padStart(2, "0")}`;
        }
      }
      ta27.stats.missile_waves_sub = `ספירה אוטומטית מהודעות דובר צה"ל (מ-01:20${lastIst})`;
    }
  }

  const updatedSnapshot = {
    ...base,
    generated_at: nowIso,
    campaigns,
    events: cleanEvents,
    osint_feed: cleanFeed,
    pipeline: {
      ...(base.pipeline || {}),
      ran_at: nowIso,
      manual_scan_at: nowIso,
      last_scan_type: "manual_edge",
      sources_checked: mergedHealth.length,
      sources_ok: totalOk,
      items_ingested: cleanFeed.length,
      events_upserted: cleanEvents.length,
      source_health: mergedHealth,
    },
  };

  return { updatedSnapshot, newEventsCount, newFeedCount, newestAddedEvent };
}

async function readD1Snapshot(env) {
  if (!env.DB) return null;
  try {
    const row = await env.DB.prepare("SELECT updated_at, payload FROM snapshots WHERE id = 'latest' LIMIT 1").first()
      || await env.DB.prepare("SELECT updated_at, payload FROM snapshots ORDER BY updated_at DESC LIMIT 1").first();
    if (row && row.payload) {
      return JSON.parse(row.payload);
    }
  } catch (e) {
    console.error("D1 read error:", e);
  }
  return null;
}

async function saveD1Snapshot(env, snapshot) {
  if (!env.DB) return;
  try {
    const updatedAt = (snapshot.pipeline && snapshot.pipeline.ran_at) || new Date().toISOString();
    await env.DB.prepare("INSERT OR REPLACE INTO snapshots (id, updated_at, payload) VALUES ('latest', ?, ?)")
      .bind(updatedAt, JSON.stringify(snapshot))
      .run();
  } catch (e) {
    console.error("D1 write error:", e);
  }
}

async function fetchUpstreamSnapshot() {
  for (const url of [`${GITHUB_RAW_DATA}?nocache=${Date.now()}`, `${GITHUB_PAGES_ORIGIN}/data/dashboard_data.json?nocache=${Date.now()}`]) {
    try {
      const res = await fetch(url, {
        headers: { "User-Agent": UA, "Cache-Control": "no-cache" },
        cf: { cacheTtl: 0, cacheEverything: false },
      });
      if (res.ok) {
        const j = await res.json();
        if (j && Array.isArray(j.events)) return j;
      }
    } catch {}
  }
  return null;
}

function mergeCampaignStats(baseSnap, upSnap) {
  if (!baseSnap || !upSnap) return baseSnap || upSnap;
  const upCamps = Array.isArray(upSnap.campaigns) ? upSnap.campaigns : [];
  const baseCamps = Array.isArray(baseSnap.campaigns) ? baseSnap.campaigns : [];
  const byId = new Map(baseCamps.map((c) => [c.id, { ...c, stats: { ...(c.stats || {}) } }]));
  for (const uc of upCamps) {
    const existing = byId.get(uc.id);
    if (!existing) {
      byId.set(uc.id, uc);
      continue;
    }
    const mergedIds = Array.from(
      new Set([...(existing.stats.idf_barrage_ids || []).map(String), ...((uc.stats && uc.stats.idf_barrage_ids) || []).map(String)])
    ).sort((a, b) => Number(a) - Number(b));
    const latestBarrage =
      (existing.stats.idf_last_barrage_at || "") >= ((uc.stats && uc.stats.idf_last_barrage_at) || "")
        ? existing.stats.idf_last_barrage_at || ""
        : (uc.stats && uc.stats.idf_last_barrage_at) || "";
    const count = Math.max(
      mergedIds.length,
      Number((uc.stats && uc.stats.idf_barrage_count) || 0),
      Number(existing.stats.idf_barrage_count || 0)
    );
    const mergedStats = {
      ...(uc.stats || {}),
      idf_barrage_ids: mergedIds,
      idf_barrage_count: count,
      idf_last_barrage_at: latestBarrage,
    };
    if (uc.id === "true_alliance_2027" && count > 0) {
      mergedStats.missile_waves_il = `${count} מטחים · עשרות טילים`;
      let lastIst = "";
      if (latestBarrage) {
        const d = new Date(latestBarrage);
        if (!isNaN(d.getTime())) {
          const ist = new Date(d.getTime() + 2 * 3600 * 1000);
          lastIst = ` · מטח אחרון ${String(ist.getUTCHours()).padStart(2, "0")}:${String(ist.getUTCMinutes()).padStart(2, "0")}`;
        }
      }
      mergedStats.missile_waves_sub = `ספירה אוטומטית מהודעות דובר צה"ל (מ-01:20${lastIst})`;
    }
    byId.set(uc.id, { ...uc, stats: mergedStats });
  }
  return { ...baseSnap, campaigns: Array.from(byId.values()) };
}

async function getBestSnapshot(env) {
  const [d1Snap, upSnap] = await Promise.all([readD1Snapshot(env), fetchUpstreamSnapshot()]);
  const d1Ts = (d1Snap && d1Snap.pipeline && d1Snap.pipeline.ran_at) || "";
  const upTs = (upSnap && upSnap.pipeline && upSnap.pipeline.ran_at) || "";

  if (d1Snap && (!upSnap || d1Ts >= upTs)) {
    return { snap: upSnap ? mergeCampaignStats(d1Snap, upSnap) : d1Snap, store: "d1-live" };
  }
  if (upSnap) {
    const merged = d1Snap ? mergeCampaignStats(upSnap, d1Snap) : upSnap;
    await saveD1Snapshot(env, merged);
    return { snap: merged, store: "d1-synced" };
  }
  return { snap: null, store: "unavailable" };
}

async function handleRefresh(env) {
  const started = Date.now();
  const d1Snap = await readD1Snapshot(env);

  // 15-second cooldown to prevent accidental spam
  const lastManual = d1Snap && d1Snap.pipeline && d1Snap.pipeline.manual_scan_at;
  if (lastManual) {
    const elapsedSec = (Date.now() - new Date(lastManual).getTime()) / 1000;
    if (elapsedSec >= 0 && elapsedSec < 15) {
      return jsonResponse({
        ok: true,
        cached: true,
        cooldown_remaining_s: Math.ceil(15 - elapsedSec),
        duration_ms: Date.now() - started,
        sources_ok: (d1Snap.pipeline && d1Snap.pipeline.sources_ok) || 14,
        sources_total: EDGE_TG_CHANNELS.length + EDGE_RSS_SOURCES.length,
        new_events: 0,
        new_feed_items: 0,
        ran_at: d1Snap.pipeline.ran_at,
        data: d1Snap,
      });
    }
  }

  // Parallel: fetch latest GitHub snapshot + 14 live edge sources
  const [upSnap, ...scanResults] = await Promise.all([
    fetchUpstreamSnapshot(),
    ...EDGE_TG_CHANNELS.map((ch) => scanTelegramChannel(ch)),
    ...EDGE_RSS_SOURCES.map((src) => scanRssSource(src)),
  ]);

  const d1Ts = (d1Snap && d1Snap.pipeline && d1Snap.pipeline.ran_at) || "";
  const upTs = (upSnap && upSnap.pipeline && upSnap.pipeline.ran_at) || "";
  const chosenBase = d1Snap && (!upSnap || d1Ts >= upTs) ? d1Snap : upSnap || d1Snap;
  const baseSnap = chosenBase && upSnap ? mergeCampaignStats(chosenBase, upSnap) : chosenBase;

  if (!baseSnap) {
    return jsonResponse({ ok: false, error: "לא ניתן לטעון את מאגר הבסיס כרגע" }, 502);
  }

  const allItems = [];
  let okCount = 0;
  for (const r of scanResults) {
    if (r.ok) okCount++;
    if (r.items && r.items.length) allItems.push(...r.items);
  }

  const nowIso = new Date().toISOString();
  const { updatedSnapshot, newEventsCount, newFeedCount, newestAddedEvent } = mergeEdgeItemsIntoSnapshot(
    baseSnap,
    allItems,
    scanResults,
    nowIso
  );

  await saveD1Snapshot(env, updatedSnapshot);

  return jsonResponse({
    ok: true,
    cached: false,
    duration_ms: Date.now() - started,
    sources_ok: okCount,
    sources_total: scanResults.length,
    new_events: newEventsCount,
    new_feed_items: newFeedCount,
    latest_event: newestAddedEvent
      ? {
          location_name: newestAddedEvent.location_name,
          title_he: newestAddedEvent.title_he,
          occurred_at: newestAddedEvent.occurred_at,
          event_type: newestAddedEvent.event_type,
        }
      : null,
    ran_at: nowIso,
    data: updatedSnapshot,
  });
}

async function handleAsk(request, env) {
  if (!env.AI) {
    return jsonResponse({ error: "Workers AI binding is not configured" }, 500);
  }
  let body;
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ error: "בקשה לא תקינה" }, 400);
  }

  const question = String(body.question || "").trim().slice(0, 600);
  if (!question) return jsonResponse({ error: "נא להזין שאלה" }, 400);
  const campaign = String(body.campaign || "true_alliance_2027");
  const history = Array.isArray(body.history) ? body.history.slice(-4) : [];

  const { snap } = await getBestSnapshot(env);
  if (!snap) return jsonResponse({ error: "מאגר ה-OSINT אינו זמין כרגע" }, 503);

  const filteredEvents = (snap.events || []).filter((e) => campaign === "all" || e.campaign_id === campaign);
  const topEvents = filteredEvents.slice(0, 32);
  const casualties = (snap.casualties || []).filter((c) => campaign === "all" || c.campaign_id === campaign);
  const feed = (snap.osint_feed || []).slice(0, 20);

  // Build grounded RAG context + guaranteed clickable source registry
  const sourcePool = [];
  const seenUrls = new Set();
  const addSrc = (name, url) => {
    if (!isValidUrl(url) || seenUrls.has(url)) return;
    seenUrls.add(url);
    sourcePool.push({ name: name || "מקור", url });
  };

  const eventLines = topEvents.map((e) => {
    const firstSrc = (e.sources && e.sources[0]) || null;
    if (firstSrc) addSrc(firstSrc.source_name, firstSrc.source_url);
    const srcTag = firstSrc ? `[${firstSrc.source_name}](${firstSrc.source_url})` : "";
    return `- [${e.occurred_at}] (${e.event_type}/${e.verification_tier}) ${e.location_name}: ${e.title_he} ${srcTag}`;
  });

  const casLines = casualties.slice(0, 24).map((c) => {
    if (c.source_url) addSrc(c.source_name || c.country_he, c.source_url);
    return `- ${c.country_he} (${c.category}): הרוגים ${c.killed_display || c.killed}, פצועים ${c.wounded_display || c.wounded} — ${c.notes_he || ""} (${c.source_url || ""})`;
  });

  const feedLines = feed.slice(0, 12).map((f) => {
    addSrc(f.source_name, f.url);
    return `- [${f.published_at}] ${f.source_name}: ${f.title} (${f.url})`;
  });

  const campSummary = (snap.campaigns || [])
    .map((c) => `${c.id} (${c.name_he}): ${c.status}, ${c.started_at || ""} - ${c.ended_at || "פעיל"}, מטחים: ${c.stats?.missile_waves_il || ""} (${c.stats?.missile_waves_sub || ""})`)
    .join("\n");

  const systemPrompt = `אתה סוכן מודיעין גלוי (OSINT) של מערכת Iran Radar.
ענה תמיד בעברית תמציתית, מקצועית ומדויקת, אך ורק על בסיס הנתונים הבאים (עודכן: ${snap.pipeline?.ran_at || ""}).
כללים מחייבים:
1. כלול בתשובה קישורי Markdown למקורות בפורמט [שם מקור](URL) מתוך הנתונים בלבד. לעולם אל תמציא קישורים או מספרים.
2. הבדל בבירור בין דיווח מאומת רשמית לבין דיווח שטרם אומת (unverified).
3. אם המידע לא מופיע בנתונים — אמור זאת בשקיפות.

=== מערכות ===
${campSummary}

=== אירועים והתרעות אחרונות ===
${eventLines.join("\n")}

=== נפגעים לפי מדינה ולאום ===
${casLines.join("\n")}

=== פיד מבזקים אחרון ===
${feedLines.join("\n")}`;

  const messages = [
    { role: "system", content: systemPrompt },
    ...history
      .filter((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string")
      .map((m) => ({ role: m.role, content: m.content.slice(0, 800) })),
    { role: "user", content: question },
  ];

  const models = ["@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/google/gemma-4-26b-a4b-it"];
  let answer = "";
  let usedModel = "";
  for (const model of models) {
    try {
      const resp = await env.AI.run(model, { messages, max_tokens: 750, temperature: 0.2 });
      const text = (resp && (resp.response || (resp.choices && resp.choices[0]?.message?.content))) || "";
      if (text.trim()) {
        answer = text.trim();
        usedModel = model;
        break;
      }
    } catch (e) {
      console.error(`AI model ${model} error:`, e);
    }
  }

  if (!answer) {
    return jsonResponse({ error: "מנוע ה-AI עמוס כרגע, נסה שוב בעוד כמה שניות" }, 503);
  }

  return jsonResponse({
    answer,
    sources: sourcePool.slice(0, 6),
    model: usedModel,
    updated_at: snap.pipeline?.ran_at || new Date().toISOString(),
    events_count: filteredEvents.length,
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const { pathname } = url;

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    if (pathname === "/api/data" && (request.method === "GET" || request.method === "HEAD")) {
      const { snap, store } = await getBestSnapshot(env);
      if (!snap) return jsonResponse({ error: "No OSINT data available" }, 502);
      if (request.method === "HEAD") {
        return new Response(null, { status: 200, headers: { ...CORS_HEADERS, "X-Data-Store": store } });
      }
      return jsonResponse(snap, 200, { "X-Data-Store": store });
    }

    if (pathname === "/api/refresh" && request.method === "POST") {
      return handleRefresh(env);
    }

    if (pathname === "/api/ask" && request.method === "POST") {
      return handleAsk(request, env);
    }

    // Proxy static assets from GitHub Pages cleanly under iran-radar.pages.dev
    const targetPath = pathname === "/" ? "/index.html" : pathname;
    const upstreamUrl = `${GITHUB_PAGES_ORIGIN}${targetPath}${url.search}`;
    const upRes = await fetch(upstreamUrl, {
      headers: { "User-Agent": UA },
      cf: { cacheTtl: targetPath.endsWith(".json") ? 30 : 60 },
    });

    const headers = new Headers(upRes.headers);
    headers.set("Referrer-Policy", "no-referrer-when-downgrade");
    headers.set("X-Frame-Options", "SAMEORIGIN");
    headers.delete("content-security-policy");

    return new Response(upRes.body, {
      status: upRes.status,
      statusText: upRes.statusText,
      headers,
    });
  },
};
