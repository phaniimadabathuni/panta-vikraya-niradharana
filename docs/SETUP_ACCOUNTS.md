# Optional accounts: Supabase and SMS OTP setup

Panta Vikraya Niradharana works fully **without** accounts. Guests can use Market Prices and the Farmer and Trader
calculators. Accounts add saving: profile, preferred markets, saved calculations and (future) alert choices.

The app has three account modes, chosen automatically from the settings you provide:

| Mode | When | What happens |
|---|---|---|
| `disabled` | no Supabase settings (default) | Guest-only. Login page says login is not set up. Nothing is stored. |
| `supabase` | `SUPABASE_URL` + `SUPABASE_ANON_KEY` set | Real mobile OTP via Supabase Auth and your SMS provider. Data in Supabase Postgres with Row Level Security. |
| `dev` | `PVN_AUTH_MODE=dev` | **Local testing only.** No SMS is sent; the code is shown on screen under a red banner; data goes to a local SQLite file. Refused on Streamlit Community Cloud or when `PVN_PUBLIC_DEPLOYMENT=true`. |

> **Status:** the Supabase integration is written and tested against Supabase's API with recorded responses, and the
> database rules are tested on a real local PostgreSQL. It has **not** been tested with a live Supabase project or
> a real SMS provider, because no credentials were available. Run the checklist at the end before real users sign up.

---

## 1. Create the Supabase project
1. Sign in at <https://supabase.com> → **New project**. Pick the **Mumbai (ap-south-1)** region (closest to Andhra Pradesh users).
2. Save the database password somewhere safe (a password manager). The app never needs it.
3. Open **Project Settings → API** (or **API Keys**) and note:
   - **Project URL** → `SUPABASE_URL`
   - **anon / publishable key** → `SUPABASE_ANON_KEY`
   - Do **not** copy the `service_role` / `sb_secret_...` key anywhere near this app. If it is given by mistake, the
     app refuses it and switches login off.

## 2. Create the tables and security rules
1. Open **SQL Editor → New query**.
2. Paste the whole of `supabase/migrations/20261205000000_accounts.sql` and press **Run**. It is safe to run again.
   (With the Supabase CLI: `supabase link --project-ref <ref>` then `supabase db push`.)
3. Check **Table Editor**: five tables, each marked **RLS enabled**.

### What the script creates

| Table | Purpose | Key columns |
|---|---|---|
| `profiles` | one row per user (id = `auth.users.id`) | full_name, user_type (farmer/trader), district, preferred_language (te/en), village (optional), privacy_consent_at, privacy_consent_version |
| `preferred_markets` | markets a user wants pre-selected | role (any/buy/sell), district, market, variety; max 20 per user |
| `saved_calculations` | saved farmer / trader results | kind, title, inputs (json), results (json), data_as_of; max 200 per user |
| `price_alerts` | future alert choices (**not sent yet**) | alert_type, channel, market, direction, threshold, change_pct, `active` (always false for users) |
| `notification_consents` | append-only consent log | channel, consented, consent_version, created_at |

The mobile number lives only in Supabase's own `auth.users` table (verified by OTP). No Aadhaar, PAN or documents are collected.

**Security rules in the script**
- Row Level Security on every table: a user can read and change only rows where the owner is `auth.uid()`.
- The owner id is always taken from the verified login token by a trigger; a forged `user_id` in a request is overwritten.
- Anonymous visitors have no access to any table. `TRUNCATE` (which skips RLS) is revoked.
- Users cannot switch alerts on (`active` is forced to false) and cannot edit or delete the consent log.
- `delete_my_account()` lets a signed-in user delete their own login and, by cascade, every row they own.
- These rules are tested in `tests/test_supabase_rls.py` on a real PostgreSQL (runs when PostgreSQL is installed).

## 3. Turn on phone login and connect an SMS provider
1. **Authentication → Sign In / Providers → Phone** → enable.
2. Choose an SMS provider. Supabase supports **Twilio**, **MessageBird**, **Vonage** and **Textlocal** (community-supported)
   out of the box. Enter that provider's account id, token / key and sender id there (they stay in Supabase, not in this app).
3. To use an Indian provider that is not on the list (for example MSG91, Gupshup or Kaleyra), use Supabase's
   **Send SMS Hook** (Authentication → Hooks). Supabase still creates and checks the code; the hook only delivers it.
   See <https://supabase.com/docs/guides/auth/auth-hooks/send-sms-hook>.
4. **India (TRAI DLT) rule:** every business sending SMS to Indian numbers, OTPs included, must register on an operator
   DLT portal first: the business entity, a sender id (header) and the exact OTP message template. Unregistered
   messages are blocked by operators. Your SMS provider will guide you; allow time for approval.
   Example template: `{#var#} is your Panta Vikraya Niradharana login code. It expires in 5 minutes. Do not share it.`
   Put the same wording in Supabase's **SMS message** template (Supabase uses `{{ .Code }}` for the code).
5. **Code lifetime:** Supabase's default OTP lifetime is long (1 hour). In the Phone provider settings set the
   **SMS OTP expiry** to about 300 seconds (5 minutes) and the **OTP length** to 6, if your dashboard shows these fields.

## 4. Rate limits (protects your SMS bill)
- Supabase allows one new code per number every 60 seconds. In **Authentication → Rate Limits** set the SMS sending limit
  for the whole project to what you can afford (for example 30-100 while testing).
- The app adds its own limits per number (defaults below). They stop accidental repeat taps, but only Supabase's
  limits protect against someone calling the API directly, so set both.
- Consider enabling **CAPTCHA protection** (Authentication → Bot and Abuse Protection) before a public launch.
  The current app does not show a CAPTCHA, so enabling it requires a small code change first.

## 5. Give the app its settings
Never commit real values. `.gitignore` already excludes `.env` and `.streamlit/secrets.toml`.

| Name | Required | Meaning |
|---|---|---|
| `SUPABASE_URL` | for real login | `https://<project-ref>.supabase.co` (must be https) |
| `SUPABASE_ANON_KEY` | for real login | public anon / publishable key (`SUPABASE_PUBLISHABLE_KEY` also accepted) |
| `PVN_AUTH_MODE` | no | `supabase` (default when the two values above exist), `dev`, or `disabled` |
| `PVN_OTP_RESEND_SECONDS` | no | wait before "Send code again" (default 60) |
| `PVN_OTP_MAX_SENDS_PER_HOUR` | no | codes per number per hour (default 5) |
| `PVN_OTP_MAX_VERIFY_ATTEMPTS` | no | wrong codes allowed before asking for a new code (default 5) |
| `PVN_PUBLIC_DEPLOYMENT` | no | `true` on any public server: refuses dev mode |
| `PVN_DEV_DB_PATH` | no | SQLite file for dev mode (default `data/dev_accounts.sqlite`) |

Locally: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (or `.env.example` to `.env` and export
it), fill in the two Supabase values, and run `streamlit run dashboard/app.py`.

## 6. Try it without SMS cost first
- **Supabase test numbers:** Phone provider settings → *Test phone numbers and OTPs* lets you add a number with a fixed
  code (for example `919000000001=123456`). No SMS is sent for those numbers.
- **Local dev mode:** `PVN_AUTH_MODE=dev streamlit run dashboard/app.py` (no Supabase needed). The code appears on
  screen. Never use dev mode with real people.

## 7. Go-live checklist (do these with your real project)
1. Register a new number → SMS arrives within a minute → enter it → registration form → My account opens.
2. Wrong code shows "wrong code"; waiting past the expiry shows "code wrong or expired".
3. "Send code again" is disabled for 60 seconds; the 6th request in an hour is refused.
4. Log out, log in again with the same number → no registration form, saved items still there.
5. Log in with an unregistered number on the *Login* tab → "number not registered".
6. Save a farmer and a trader calculation, add a preferred market, add an alert → all appear in My account.
7. In the Supabase SQL editor, `select count(*) from saved_calculations;` as a second test user (via the app) shows only their own rows.
8. Delete the account (type last 4 digits) → the user disappears from **Authentication → Users** and all tables.
9. Supabase **Logs → Auth** shows no errors; your SMS provider dashboard shows delivered messages.

## Session behaviour
The login is kept in the server-side Streamlit session (not in browser storage). Reloading the page or closing the
tab signs the user out; they log in again with a new code. Tokens refresh automatically while the tab stays open.
