# מדריך חיבור Supabase והפעלה חינמית לחלוטין ($0)

## שלב 1 — עצירת עלויות Anthropic (חשוב!)
1. היכנס ב-GitHub ל-`noamrozenfeld/shaagat-haari` ← **Settings → Secrets and variables → Actions**.
2. מחק את ה-Secret `ANTHROPIC_API_KEY` (המערכת החדשה חינמית לחלוטין ואינה משתמשת בו).
3. מומלץ להיכנס ל-`console.anthropic.com` ולבדוק את היסטוריית החיוב/תקרת הוצאה.

## שלב 2 — הקמת בסיס הנתונים ב-Supabase (חינם)
1. פתח פרויקט ב-Supabase (Free Tier — `$0/חודש`, 500MB Postgres, Realtime).
2. היכנס ל-**SQL Editor** והרץ את תוכן הקובץ [`supabase/schema.sql`](./supabase/schema.sql).
3. לאחר מכן הרץ את תוכן הקובץ [`supabase/seed.sql`](./supabase/seed.sql) — פעולה זו תזין את כל האירועים המאומתים והנפגעים הרב-לאומיים של **מבצע ברית אמת (ינואר 2027)** ושל **מבצע שאגת הארי (2026)**.

## שלב 3 — חיבור הדשבורד וה-GitHub Actions ל-Supabase
1. ב-Supabase עבור אל **Project Settings → API** והעתק:
   - **Project URL** (`https://xxxx.supabase.co`)
   - **`anon` / `public` key** (לקריאה בלבד מהדפדפן — מאובטח ע"י RLS)
   - **`service_role` key** (לכתיבה מה-GitHub Actions בלבד — לעולם לא לחשוף ב-`config.js`!)
2. עדכן את [`config.js`](./config.js):
   ```js
   window.OSINT_CONFIG = {
     SUPABASE_URL: "https://xxxx.supabase.co",
     SUPABASE_ANON_KEY: "eyJ...",
     DEFAULT_CAMPAIGN: "true_alliance_2027",
     FALLBACK_JSON: "./data/dashboard_data.json"
   };
   ```
3. ב-GitHub Repository ← **Settings → Secrets and variables → Actions**, הוסף שני Secrets:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`

> **הערה:** מאחר שה-GitHub Action רץ כל 20 דקות ומסנכרן ל-Supabase, הפרויקט לעולם לא "יירדם" (Pause) ב-Free Tier של Supabase.

## הזנה מהירה של פוסטים מ-Instagram / Facebook / X
היכנס ל-**Actions → Quick-Ingest Social Post (IG / FB / X) → Run workflow**, הדבק את הקישור לפוסט, כתוב תיאור ומיקום — והפוסט יאונדקס מיידית ל-Supabase ולדשבורד עם קישור ישיר ותגית אימות.
