-- Panta Vikraya Niradharana: optional user accounts.
-- Run once in the Supabase SQL editor (or `supabase db push`). Safe to re-run.
-- Every table has Row Level Security: a signed-in user can read and change only their own rows.
-- Nothing here stores OTPs or passwords; Supabase Auth handles phone verification.

-- ---------------------------------------------------------------- profiles
create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  full_name text not null check (char_length(btrim(full_name)) between 1 and 100),
  user_type text not null check (user_type in ('farmer', 'trader')),
  district text not null check (char_length(district) between 1 and 80),
  preferred_language text not null default 'te' check (preferred_language in ('te', 'en')),
  village text check (village is null or char_length(village) <= 100),
  privacy_consent_at timestamptz not null,
  privacy_consent_version text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
comment on table public.profiles is 'One row per registered user. Phone number stays in auth.users (verified by OTP). No Aadhaar/PAN/documents.';

-- ---------------------------------------------------------------- preferred markets
create table if not exists public.preferred_markets (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  role text not null default 'any' check (role in ('any', 'buy', 'sell')),
  district text not null check (char_length(district) between 1 and 80),
  market text not null check (char_length(market) between 1 and 120),
  variety text check (variety is null or char_length(variety) <= 80),
  created_at timestamptz not null default now(),
  unique (user_id, role, district, market)
);

-- ---------------------------------------------------------------- saved calculations
create table if not exists public.saved_calculations (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  kind text not null check (kind in ('farmer', 'trader')),
  title text not null check (char_length(title) between 1 and 120),
  inputs jsonb not null,
  results jsonb not null,
  data_as_of date,                       -- last date of the price data when the calculation was made
  created_at timestamptz not null default now(),
  check (pg_column_size(inputs) + pg_column_size(results) < 20000)
);
create index if not exists saved_calculations_user_idx on public.saved_calculations (user_id, created_at desc);

-- ---------------------------------------------------------------- future alerts (stored, NOT sent yet)
create table if not exists public.price_alerts (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  alert_type text not null check (alert_type in ('price_threshold', 'price_change', 'msp_announcement', 'procurement_update')),
  channel text not null default 'in_app' check (channel in ('in_app', 'sms', 'whatsapp', 'email')),
  district text, market text, variety text,
  direction text check (direction is null or direction in ('above', 'below')),
  threshold numeric check (threshold is null or threshold > 0),
  change_pct numeric check (change_pct is null or (change_pct > 0 and change_pct <= 100)),
  active boolean not null default false,   -- users cannot switch this on; see trigger below
  last_sent_at timestamptz,                -- written only by a future server-side sender (service role)
  created_at timestamptz not null default now(),
  check (alert_type not in ('price_threshold', 'price_change') or market is not null),
  check (alert_type <> 'price_threshold' or (direction is not null and threshold is not null)),
  check (alert_type <> 'price_change' or change_pct is not null)
);

create table if not exists public.notification_consents (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  channel text not null check (channel in ('in_app', 'sms', 'whatsapp', 'email')),
  consented boolean not null,
  consent_version text not null,
  created_at timestamptz not null default now()
);
comment on table public.notification_consents is 'Append-only consent log. The latest row per channel is the current choice.';

-- ---------------------------------------------------------------- guards
create or replace function public.pvn_guard_rows() returns trigger language plpgsql set search_path = '' as $$
declare n integer; cap integer;
begin
  -- the owner always comes from the verified token, never from the request body
  if tg_table_name <> 'profiles' and current_user in ('authenticated', 'anon') then
    new.user_id := auth.uid();
  end if;
  cap := case tg_table_name when 'saved_calculations' then 200 when 'preferred_markets' then 20 when 'price_alerts' then 50 else null end;
  if cap is not null and tg_op = 'INSERT' then
    execute format('select count(*) from public.%I where user_id = $1', tg_table_name) into n using new.user_id;
    if n >= cap then raise exception 'limit reached: % rows', cap using errcode = 'P0001'; end if;
  end if;
  if tg_table_name = 'price_alerts' and current_user in ('authenticated', 'anon') then
    new.active := false;          -- only a verified server-side sender may activate alerts later
    new.last_sent_at := null;
  end if;
  if tg_table_name = 'profiles' then
    new.updated_at := now();
  end if;
  return new;
end $$;

drop trigger if exists pvn_guard on public.preferred_markets;
create trigger pvn_guard before insert or update on public.preferred_markets for each row execute function public.pvn_guard_rows();
drop trigger if exists pvn_guard on public.saved_calculations;
create trigger pvn_guard before insert or update on public.saved_calculations for each row execute function public.pvn_guard_rows();
drop trigger if exists pvn_guard on public.price_alerts;
create trigger pvn_guard before insert or update on public.price_alerts for each row execute function public.pvn_guard_rows();
drop trigger if exists pvn_guard on public.notification_consents;
create trigger pvn_guard before insert or update on public.notification_consents for each row execute function public.pvn_guard_rows();
drop trigger if exists pvn_guard on public.profiles;
create trigger pvn_guard before insert or update on public.profiles for each row execute function public.pvn_guard_rows();

-- ---------------------------------------------------------------- Row Level Security
alter table public.profiles enable row level security;
alter table public.preferred_markets enable row level security;
alter table public.saved_calculations enable row level security;
alter table public.price_alerts enable row level security;
alter table public.notification_consents enable row level security;

revoke all on public.profiles, public.preferred_markets, public.saved_calculations, public.price_alerts,
              public.notification_consents from anon;
-- Supabase's default privileges grant ALL (including TRUNCATE, which ignores RLS) to authenticated: take it back.
revoke all on public.profiles, public.preferred_markets, public.saved_calculations, public.price_alerts,
              public.notification_consents from authenticated;
grant select, insert, update, delete on public.profiles, public.preferred_markets, public.saved_calculations,
              public.price_alerts to authenticated;
grant select, insert on public.notification_consents to authenticated;    -- consent log is append-only for users

drop policy if exists "own profile" on public.profiles;
create policy "own profile" on public.profiles for all to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));

drop policy if exists "own markets" on public.preferred_markets;
create policy "own markets" on public.preferred_markets for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "own calculations" on public.saved_calculations;
create policy "own calculations" on public.saved_calculations for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "own alerts" on public.price_alerts;
create policy "own alerts" on public.price_alerts for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "own consents read" on public.notification_consents;
create policy "own consents read" on public.notification_consents for select to authenticated
  using (user_id = (select auth.uid()));
drop policy if exists "own consents add" on public.notification_consents;
create policy "own consents add" on public.notification_consents for insert to authenticated
  with check (user_id = (select auth.uid()));

-- ---------------------------------------------------------------- account deletion (by the user, no service key needed)
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then
    raise exception 'not signed in' using errcode = '42501';
  end if;
  delete from auth.users where id = auth.uid();     -- cascades to profiles and every table above
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
