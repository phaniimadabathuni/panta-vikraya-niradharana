# Panta Vikraya Niradharana (పంట విక్రయ నిర్ధారణ): Andhra Pradesh Paddy Price Assistant

**Developed by Satyam Computers.**

A simple, Telugu-first decision aid for **farmers** and **paddy traders** in Andhra Pradesh, built on the
*Andhra Pradesh Paddy Price Intelligence* project (data pipeline, calculators, analysis and tests, all kept).
Login is **optional**: everyone can use prices and calculators; a mobile-number (OTP) account only adds saving.

> **Read first:** the bundled **real** price data covers only **23 July to 29 November 2026** (AGMARKNET via public
> mirrors; see `docs/data_sources.md`). The 2006-2025 history is not loaded. Tested forecasting models did **not**
> beat the "last recorded price stays the same" baseline, so the Farmer and Trader pages use **no forecasts**.
> All results are estimates; no price or profit is guaranteed. This is not trading advice.

## Pages
| Page | For whom | What it shows |
|---|---|---|
| **Home** (హోమ్) | everyone | Name, tagline, "Developed by Satyam Computers", two big choices (Farmer, Trader), Market Prices and About. Opens in **Telugu**. |
| **Farmer** (రైతు) | farmers | Six short steps: district/market/variety, quantity, today's offered price, storage / transport / handling / other costs, days you can wait, safe storage, urgent need for money, optional expected price. Results: a headline ("Selling now looks better" / "You could consider waiting (no guarantee)" / "Waiting pays only if the price goes above ₹X"), net amount today, estimated net amount if you wait, break-even later price, extra cost of waiting, difference, plain-language explanation, risks and assumptions. |
| **Trader** (వ్యాపారి) | traders | Buying and selling district + market, variety, quantity, purchase price, expected selling price, transport, loading/unloading, storage, other costs. Results: a large profit / loss headline with the per-quintal figure, total purchase cost, total expenses, expected revenue, break-even selling price, line-by-line explanation. Recorded market prices are tagged 📗 (AGMARKNET, with date); typed prices are tagged ✏️ as the user's estimate. Same buying and selling market → warning that this is a resale, not a transport opportunity. A positive result is called "profit" only after the trader ticks that all costs are entered. |
| **Market Prices** (మార్కెట్ ధరలు) | everyone | Real records only: date range for the choice, latest min / modal / max, period summary, one chart, recent records, like-for-like market comparison. |
| **About & Data Sources** | everyone | Data source and licence, coverage, why there are no forecasts, MSP table, privacy notice, developer. |
| **Login / Register** → **My account** | optional | Mobile OTP (+91). My account: saved calculations, preferred markets (traders: buying and selling), alert choices (saved, not sent yet), profile, logout, delete account. |
| **Advanced analysis** (collapsed menu) | analysts | The original eight pages, unchanged and in English, each with a warning that forecasts are not reliable. |

On desktop the menu is a top bar with **Advanced analysis** as a closed drop-down. On phones it folds into the
side drawer (☰ / »), where Advanced analysis is its own section at the bottom that can be collapsed with one tap.

## Language (Telugu first)
- Every new session opens in Telugu. A **తెలుగు | English** switch sits at the top of every page; the choice is
  kept while moving between pages and in the link (`?lang=en`). After login, the user's preferred language is applied.
- All navigation, headings, labels, help, buttons, errors and results switch together. All text is in
  `dashboard/i18n.py`; tests fail if a string is missing in either language or an English page shows Telugu text.
- Numbers use one formatter for both languages (₹2,30,000), so values never change when switching.
- Market, variety and grade names are shown exactly as in the official data; districts keep their official spelling,
  with the Telugu name beside them in Telugu mode, e.g. `గుంటూరు (Guntur)`. "Satyam Computers" is never translated.
- The bundled **Noto Sans Telugu** font (`dashboard/static/fonts/`, SIL OFL) renders Telugu the same on every device.

## Accounts and data protection (optional)
- **Login:** mobile number (+91) → 6-digit SMS code → (first time) name, farmer/trader, district, language, village
  (optional) and a privacy consent. No Aadhaar, PAN, documents or passwords.
- **Provider:** Supabase Auth sends and checks the code; this app never stores OTPs. Data lives in Supabase Postgres
  with Row Level Security, so each user can only reach their own rows (`supabase/migrations/`).
- **Limits:** app-side resend wait (60 s), codes per hour (5) and wrong-code attempts (5), on top of Supabase's own limits.
- **Keys:** only the public anon / publishable key is used. A service-role key is detected and refused.
- **Modes:** guest-only (default, no settings), `supabase` (real OTP), `dev` (local testing; code shown on screen,
  refused on public servers). Setup: **`docs/SETUP_ACCOUNTS.md`**.
- **Alerts:** prepared but not sent; see **`docs/NOTIFICATIONS.md`** (plan, consent, provider requirements and costs).

## Run it
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py                     # guest-only, Telugu; add ?lang=en for English
PVN_AUTH_MODE=dev streamlit run dashboard/app.py   # try login locally WITHOUT SMS (testing only)
python -m pytest -q                                # 188 tests
```
Real login, GitHub and Streamlit Community Cloud: **`docs/SETUP_ACCOUNTS.md`** and **`docs/DEPLOYMENT.md`**.
Settings go in environment variables or `.streamlit/secrets.toml` (templates: `.env.example`,
`.streamlit/secrets.toml.example`); both real files are git-ignored.

## How the numbers are calculated
The Farmer and Trader pages call the existing, tested functions in `src/farmer_module.py` and `src/trader_module.py`
(unchanged formulas); the pages only collect inputs and display results.
- **Farmer, sell today:** quantity × today's price − (transport + handling) × quantity.
- **Farmer, sell later:** sellable quantity (after monthly weight loss) × expected price × (1 − quality cut) − transport − handling − storage − interest − other waiting costs.
- **Extra cost of waiting:** sell-today amount − sell-later amount *if the price does not change*.
- **Break-even later price:** the later price at which both choices give the same money.
- **Trader:** profit = sales revenue − purchase value − (transport + loading + storage + market fee + interest + other). Break-even selling price = (purchase + expenses) ÷ sellable quintals.
- Pre-filled cost numbers come from `config/settings.json` and are labelled on screen as **examples only**.
- **Farmer headline:** "Selling now looks better" when the farmer has no safe storage, needs money urgently, chose 0 days, or *their own* expected price is below break-even; "You could consider waiting (no guarantee)" only when *their own* expected price is above break-even; otherwise only the break-even price is shown. The app never predicts a price.

## Files added or changed in this upgrade
| File | Change |
|---|---|
| `dashboard/app.py` | Branding in title, top navigation with collapsed Advanced menu, account page, footer on every page |
| `dashboard/ui.py` | Brand header, result-card styles, preferred-market pre-selection, safe page stop, queued language change |
| `dashboard/i18n.py` | Branding, account, privacy, alert, trader and headline text in Telugu and English |
| `dashboard/views/home.py`, `about.py`, `farmer.py`, `trader.py`, `market_prices.py` | Branding; farmer headline; trader headline, same-market warning, 📗/✏️ price tags; save boxes |
| `dashboard/account_ui.py` | **New.** Session handling, translated errors, save box, footer |
| `dashboard/views/account.py`, `my_account.py` | **New.** Login / registration and My account |
| `src/accounts/` | **New.** Settings, phone validation, OTP limits, Supabase backend, development backend |
| `supabase/migrations/20261205000000_accounts.sql` | **New.** Tables, RLS policies, guards, account deletion |
| `supabase/tests/local_auth_stub.sql` | **New.** Minimal Supabase auth stand-in for local PostgreSQL tests |
| `tests/test_accounts.py`, `test_account_pages.py`, `test_supabase_rls.py`, `test_navigation_browser.py` | **New.** 79 tests |
| `docs/SETUP_ACCOUNTS.md`, `DEPLOYMENT.md`, `NOTIFICATIONS.md` | **New.** Setup, deployment, alert plan |
| `.streamlit/config.toml`, `.streamlit/secrets.toml.example`, `.env.example`, `.gitignore`, `requirements.txt` | Developer toolbar hidden; secret templates; secrets git-ignored; `requests` added |

## Known limitations
- **Real SMS OTP is untested**: no Supabase project or SMS provider credentials were available. The code is tested
  against recorded Supabase responses and the database rules on real PostgreSQL; run the go-live checklist in
  `docs/SETUP_ACCOUNTS.md` with your project. Indian SMS needs TRAI DLT registration first.
- Reloading the page signs the user out (login is kept in the server session, not the browser).
- Alerts are stored only; no SMS / WhatsApp / email is sent until a server-side sender and fresh data exist.
- Price data ends on 29 Nov 2026; the long history is not loaded.
- The Telugu wording has not been reviewed by a native-speaker farmer yet. The Advanced pages are English only.
- On phones, Advanced analysis starts open in the side drawer (one tap collapses it); Streamlit's own small
  labels (for example on the phone menu button) stay in English.

---

# Technical documentation (original project)

Paddy price analysis, a hindsight buy/sell benchmark, short-horizon forecasts, farmer and trader calculators and the analysis pages now under "Advanced analysis".

## Quick start
Python 3.11 or newer (built and tested on 3.13; other versions not tested).

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_pipeline.py               # about 1-2 minutes
streamlit run dashboard/app.py       # opens http://localhost:8501 (Panta Vikraya Niradharana, Telugu)
python -m pytest -q
```
Optional notebooks: `jupyter lab notebooks/` (needs `pip install jupyterlab`). C++ demo: `g++ -std=c++17 cpp/greedy.cpp -o greedy && echo "7 1 5 3 6 4" | ./greedy`

## Add the long history
On a computer that can reach Hugging Face (853 MB of source files):
```bash
python scripts/download_history.py --start 2006 --end 2026
python run_pipeline.py
```
**This downloader has not been run against the live dataset**; only its filter and the multi-year code paths are tested, on synthetic data. After the first run:
1. Read the printed rows per year and the data-quality report.
2. Check the dataset licence terms.
3. Compare a random sample of rows with AGMARKNET.
4. Check district names (pre-June-2014 "Andhra Pradesh" included Telangana; known Telangana district names are filtered, but spelling variants may slip through) and variety labels.
5. Add missing MSP years to `data/external/msp_paddy.csv` from official releases.
6. Expect the statistical-model step to take much longer; use `--skip-statistical` for a first pass. Performance on a large dataset is untested (`best_net_trade` and baseline loops may need optimising).
7. The validation and test windows are each one sixth of the history (28 to 365 days), ending at the newest date. With years of data, add rolling-origin evaluation across harvest seasons before trusting any model.

You can also drop any CSV/Parquet with AGMARKNET-style column names into `data/raw/history/`. Prices must be Rs per quintal.

## Architecture
![Architecture](docs/architecture.png)

## Layout
| Path | Contents |
|---|---|
| `data/raw/` | unchanged AP extracts and `manifest.json` |
| `data/processed/` | cleaned data (CSV, Parquet), `summary.json` |
| `data/external/` | verified MSP values, CPI inflation |
| `src/` | pipeline and calculation modules |
| `dashboard/` | Streamlit app: `views/` (Panta Vikraya Niradharana pages), `pages/` + `overview.py` (Advanced analysis), `i18n.py` (Telugu/English text) |
| `notebooks/` | nine executed notebooks |
| `outputs/charts`, `outputs/reports`, `outputs/predictions` | ten charts, reports, result tables |
| `models/saved_models/` | per-horizon model record (a note only when the baseline wins) |
| `tests/` | unit and dashboard tests (`tests/synthetic.py` is artificial data) |

## Reports
`outputs/reports/`: `final_report.md`, `key_findings.md`, `data_quality_report.md`, `yearwise_report.md`, `seasonal_report.md`, `buy_sell_report.md`, `model_comparison.md`, `test_results.txt`. Sources and licences: `docs/data_sources.md`.

## Key assumptions
- One comparable series = district, market, variety label, grade.
- When sources disagree on the same key, the first mirror in priority order wins and the row is flagged.
- Outliers are flagged and kept. Prices outside Rs 800-10,000 are excluded from analysis (configurable).
- MSP follows an October-September marketing year; the main `MSP` column is common paddy.
- Cost defaults are **illustrative placeholders**, not surveyed rates.
- Farmer interest is the opportunity cost on money you would have received today. Losses compound per 30 days.
- Season windows: Kharif October-March, Rabi April-September (an analytical convention).

See the Limitations and Future enhancements sections of `outputs/reports/final_report.md`.
