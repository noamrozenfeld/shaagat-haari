/**
 * config.js — הגדרות חיבור ל-Supabase (אופציונלי — כשריק, הדשבורד נטען אוטומטית מ-data/dashboard_data.json)
 *
 * הוראות חיבור ב-2 דקות:
 * 1. הרץ את supabase/schema.sql ואז את supabase/seed.sql ב-Supabase SQL Editor.
 * 2. העתק את Project URL ו-anon public key (מ-Project Settings -> API) לכאן למטה.
 * 3. הוסף ב-GitHub Repo -> Settings -> Secrets את:
 *    - SUPABASE_URL
 *    - SUPABASE_SERVICE_ROLE_KEY
 *    (ומחק את ANTHROPIC_API_KEY כדי לעצור כל חיוב!)
 */
window.OSINT_CONFIG = {
  SUPABASE_URL: "",        // לדוגמה: "https://xxxxxxxxxxxx.supabase.co"
  SUPABASE_ANON_KEY: "",   // מפתח anon הציבורי בלבד (בטוח לחשיפה בדפדפן בזכות RLS)
  DEFAULT_CAMPAIGN: "true_alliance_2027",
  FALLBACK_JSON: "./data/dashboard_data.json"
};
