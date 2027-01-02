-- ============================================================================
-- דשבורד OSINT — המערכה מול איראן (ברית אמת 2027 + שאגת הארי 2026)
-- Supabase PostgreSQL Schema + Indexes + RLS + Realtime
-- להרצה פעם אחת ב-Supabase SQL Editor
-- ============================================================================

-- 1. שלבי המערכה (Campaigns / Phases)
create table if not exists public.campaigns (
  id text primary key,
  name_he text not null,
  name_en text not null,
  status text not null check (status in ('active', 'historical', 'cumulative')),
  started_at timestamptz not null,
  ended_at timestamptz,
  banner_title text not null,
  banner_summary text not null,
  is_default boolean not null default false,
  stats jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

-- 2. אירועים גיאו-מרחביים מאוחדים (שיגורים, נפילות, שברים, יירוטים, תקיפות)
create table if not exists public.events (
  id text primary key,
  campaign_id text not null references public.campaigns(id) on delete cascade,
  occurred_at timestamptz not null,
  title_he text not null,
  summary_he text not null,
  event_type text not null check (
    event_type in (
      'hit', 'frag', 'intercept', 'launch',
      'strike_iran', 'strike_regional', 'assassination',
      'maritime', 'diplomatic', 'alert'
    )
  ),
  weapon_type text not null default 'unknown' check (
    weapon_type in ('ballistic', 'cluster', 'uav', 'cruise', 'rocket', 'airstrike', 'moab', 'naval', 'unknown')
  ),
  theater text not null check (
    theater in ('israel', 'iran', 'gulf', 'lebanon', 'iraq', 'jordan', 'yemen', 'hormuz', 'regional')
  ),
  location_name text not null,
  impact_lat double precision,
  impact_lng double precision,
  geo_precision text not null default 'city' check (geo_precision in ('exact', 'city', 'region')),
  origin_name text,
  origin_lat double precision,
  origin_lng double precision,
  verification_tier text not null default 'single_source' check (
    verification_tier in ('confirmed', 'corroborated', 'single_source', 'unverified')
  ),
  killed integer not null default 0 check (killed >= 0),
  wounded integer not null default 0 check (wounded >= 0),
  casualty_nationalities text[] not null default '{}',
  is_featured boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists idx_events_campaign_time on public.events (campaign_id, occurred_at desc);
create index if not exists idx_events_theater on public.events (theater);
create index if not exists idx_events_type on public.events (event_type);
create index if not exists idx_events_verification on public.events (verification_tier);

-- 3. מקורות לכל אירוע — כלל ברזל: אין אירוע בלי קישור מקור תקין
create table if not exists public.event_sources (
  id text primary key,
  event_id text not null references public.events(id) on delete cascade,
  source_name text not null,
  source_url text not null check (source_url ~ '^https?://'),
  platform text not null check (
    platform in (
      'news_il', 'news_intl', 'news_regional', 'official',
      'telegram', 'x', 'instagram', 'facebook',
      'bluesky', 'reddit', 'youtube', 'sensor'
    )
  ),
  lang text not null default 'he',
  headline text,
  published_at timestamptz,
  created_at timestamptz not null default now(),
  unique (event_id, source_url)
);

create index if not exists idx_event_sources_event on public.event_sources (event_id);
create index if not exists idx_event_sources_platform on public.event_sources (platform);

-- 4. טבלת נפגעים רב-לאומית (מופרדת מאירועים למניעת ספירה כפולה)
create table if not exists public.casualties (
  id text primary key,
  campaign_id text not null references public.campaigns(id) on delete cascade,
  country_or_nationality text not null,
  flag text not null default '🌍',
  category text not null check (category in ('country', 'foreign_national')),
  killed_display text not null,
  killed_min integer not null default 0,
  wounded_display text not null,
  wounded_min integer not null default 0,
  breakdown_he text not null,
  source_name text not null,
  source_url text not null check (source_url ~ '^https?://'),
  as_of date not null,
  sort_order integer not null default 100,
  updated_at timestamptz not null default now()
);

create index if not exists idx_casualties_campaign on public.casualties (campaign_id, sort_order asc);

-- 5. זרם OSINT חי (טלגרם, X, Bluesky, Reddit, אינסטגרם/פייסבוק בהזנה מהירה, תקשורת וחיישנים)
create table if not exists public.osint_feed (
  id text primary key,
  campaign_id text not null references public.campaigns(id) on delete cascade,
  platform text not null check (
    platform in (
      'news_il', 'news_intl', 'news_regional', 'official',
      'telegram', 'x', 'instagram', 'facebook',
      'bluesky', 'reddit', 'youtube', 'sensor'
    )
  ),
  source_name text not null,
  source_handle text,
  title text not null,
  excerpt text,
  url text not null unique check (url ~ '^https?://'),
  lang text not null default 'he',
  theater text not null default 'regional',
  verification_tier text not null default 'single_source' check (
    verification_tier in ('confirmed', 'corroborated', 'single_source', 'unverified')
  ),
  published_at timestamptz not null,
  created_at timestamptz not null default now()
);

create index if not exists idx_osint_feed_campaign_time on public.osint_feed (campaign_id, published_at desc);
create index if not exists idx_osint_feed_platform on public.osint_feed (platform);

-- 6. מד בריאות וניטור ריצות האיסוף (100% שקיפות מקורות)
create table if not exists public.pipeline_runs (
  id bigint generated always as identity primary key,
  ran_at timestamptz not null default now(),
  sources_checked integer not null default 0,
  sources_ok integer not null default 0,
  items_ingested integer not null default 0,
  events_upserted integer not null default 0,
  source_health jsonb not null default '[]'::jsonb,
  notes text
);

-- ============================================================================
-- Row Level Security (RLS)
-- קריאה פתוחה לציבור (anon) לדשבורד; כתיבה מותרת רק ל-service_role (GitHub Actions)
-- ============================================================================
alter table public.campaigns enable row level security;
alter table public.events enable row level security;
alter table public.event_sources enable row level security;
alter table public.casualties enable row level security;
alter table public.osint_feed enable row level security;
alter table public.pipeline_runs enable row level security;

drop policy if exists "public_read_campaigns" on public.campaigns;
create policy "public_read_campaigns" on public.campaigns for select using (true);

drop policy if exists "public_read_events" on public.events;
create policy "public_read_events" on public.events for select using (true);

drop policy if exists "public_read_event_sources" on public.event_sources;
create policy "public_read_event_sources" on public.event_sources for select using (true);

drop policy if exists "public_read_casualties" on public.casualties;
create policy "public_read_casualties" on public.casualties for select using (true);

drop policy if exists "public_read_osint_feed" on public.osint_feed;
create policy "public_read_osint_feed" on public.osint_feed for select using (true);

drop policy if exists "public_read_pipeline_runs" on public.pipeline_runs;
create policy "public_read_pipeline_runs" on public.pipeline_runs for select using (true);

-- הפעלת Realtime על הטבלאות המרכזיות (לעדכונים חיים בדשבורד ללא רענון)
do $$
begin
  alter publication supabase_realtime add table public.events;
exception when duplicate_object then null;
end $$;

do $$
begin
  alter publication supabase_realtime add table public.osint_feed;
exception when duplicate_object then null;
end $$;

do $$
begin
  alter publication supabase_realtime add table public.casualties;
exception when duplicate_object then null;
end $$;

do $$
begin
  alter publication supabase_realtime add table public.campaigns;
exception when duplicate_object then null;
end $$;
