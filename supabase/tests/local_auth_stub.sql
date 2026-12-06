-- ONLY for testing the migration on a plain local Postgres (tests/test_supabase_rls.py).
-- Recreates the small part of Supabase that the migration relies on: roles, auth.users, auth.uid(),
-- and Supabase's default grants (which give anon/authenticated access unless RLS and revokes stop them).
create role anon nologin;
create role authenticated nologin;
create schema auth;
create table auth.users (id uuid primary key, phone text unique);
create function auth.uid() returns uuid language sql stable as
  $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema auth to anon, authenticated;
grant execute on function auth.uid() to anon, authenticated;
grant usage on schema public to anon, authenticated;
alter default privileges in schema public grant all on tables to anon, authenticated;
alter default privileges in schema public grant all on sequences to anon, authenticated;
alter default privileges in schema public grant execute on functions to anon, authenticated;
