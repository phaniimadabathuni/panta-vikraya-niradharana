# Price alerts: prepared, not yet sent

**Current state:** users can save alert choices and give consent in **My account → Alerts**. Nothing is sent yet.
Every saved alert is stored with `active = false`, and the database stops users from switching it on. The app
says this plainly next to the alert form.

## Planned alert types
| Type (`alert_type`) | Trigger | Data needed (verified sources only) |
|---|---|---|
| `price_threshold` | modal price at a chosen market/variety goes above or below the user's number | new official AGMARKNET / data.gov.in records |
| `price_change` | modal price moves by at least X % between two recorded days | same |
| `msp_announcement` | Government announces a new paddy MSP | PIB / Ministry of Agriculture release (not news reports) |
| `procurement_update` | AP procurement opens, dates or rules change | AP Civil Supplies Corporation / official notices |

Rules: only send what can be traced to an official record, include the record date in every message, never send a
forecast or a buy/sell instruction, and stop when the user withdraws consent.

## What already exists
- Tables `price_alerts` and `notification_consents` (see `supabase/migrations/20261205000000_accounts.sql`) with RLS.
- Consent is recorded per channel (`in_app`, `sms`, `whatsapp`, `email`) with a consent text version
  (`CONSENT_VERSION` in `src/accounts/models.py`). The log is append-only; the latest row per channel is the user's choice.
- `last_sent_at` column, written only by a future server-side sender.

## What is still needed to send alerts
1. **Fresh verified data.** The app's data stops on 29 Nov 2026. A scheduled job must fetch new official records
   daily (e.g. extend `src/data_collection.py`) before any price alert can be correct.
2. **A server-side sender**, outside Streamlit (Streamlit apps sleep and have no scheduler), for example a
   Supabase Edge Function on a `pg_cron` schedule, or a GitHub Actions cron job. It uses the **service role** key,
   which must live only in that job's secret store, never in the Streamlit app. Steps per run: load new records →
   match active alerts → check the latest consent for the channel → send → write `last_sent_at` and a delivery log.
3. **An admin step to activate alerts** after the sender is tested (set `active = true` with the service role).
4. **Unsubscribe**: every SMS / WhatsApp / email needs a simple way to stop (e.g. reply STOP, or a link to My account).
5. **Delivery log table** (e.g. `alert_deliveries`) for auditing, and a daily cap per user.

## Channel options and indicative costs (checked December 2026; confirm with the provider before deciding)
| Channel | Requirements in India | Indicative cost |
|---|---|---|
| **SMS** (Indian providers such as MSG91, Gupshup, Kaleyra) | TRAI DLT registration of the business, sender id (header) and each message template; alerts are "transactional/service" templates | about ₹0.15-0.25 per SMS at small volume (≈₹0.10 at high volume) [1] |
| **SMS** via Twilio | same DLT rules | US$0.0832 per SMS segment to India (≈₹7) [2] |
| **WhatsApp Business Platform** (Meta, via a provider such as Gupshup, Interakt, AiSensy) | verified business, approved message templates; user opt-in | utility template ≈₹0.115 per message, marketing ≈₹0.86 (India, 2026) [3][4]; provider platform fee extra |
| **Email** (e.g. Resend) | verified sending domain | free up to 3,000 emails/month (100/day); paid from US$20/month for 50,000 [5] |
| **In-app** (shown inside the app) | none | free; users only see it when they open the app |

Recommendation for a first version: **in-app** plus **SMS** for price thresholds (farmers rely on SMS and most
already receive mandi SMS), with WhatsApp later if users ask for it. Email is the cheapest but least used by farmers.

Sources
1. productgrowth.in, "What does an SMS OTP cost in India?" <https://productgrowth.in/numbers/sms-otp-cost-india/>
2. Twilio SMS pricing, India <https://www.twilio.com/en-us/sms/pricing/in>
3. Meta, Pricing on the WhatsApp Business Platform <https://developers.facebook.com/docs/whatsapp/pricing>
4. MyOperator, WhatsApp Business API pricing in India 2026 <https://myoperator.com/blog/whatsapp-business-api-pricing-india-2026>
5. Resend pricing <https://resend.com/pricing>
