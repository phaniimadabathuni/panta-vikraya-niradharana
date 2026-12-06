# Install, run and deploy

## 1. Run on your computer
Needs Python 3.11 or newer (tested on 3.13).

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run dashboard/app.py       # opens http://localhost:8501 in Telugu; add ?lang=en for English
```

- Guest-only by default (no settings needed).
- Try login without SMS: `PVN_AUTH_MODE=dev streamlit run dashboard/app.py` (Windows PowerShell:
  `$env:PVN_AUTH_MODE="dev"; streamlit run dashboard/app.py`). Testing only.
- Real login: see `docs/SETUP_ACCOUNTS.md`, then put the values in `.streamlit/secrets.toml`.

Run the tests:
```bash
python -m pytest -q
```
`tests/test_supabase_rls.py` runs only where PostgreSQL server binaries are installed (Linux: `apt install postgresql`);
`tests/test_navigation_browser.py` runs only where Playwright and Chromium are installed
(`pip install playwright && playwright install chromium`). Both skip themselves otherwise.

## 2. Put the code on GitHub
1. Check that no secret file will be uploaded:
   ```bash
   git status --ignored | grep -E "secrets.toml|\.env|sqlite"     # these must be listed as ignored, not staged
   git grep -n -E "sb_secret_|service_role|eyJhbGci" -- ':!tests' ':!docs' ':!src/accounts/settings.py'   # must print nothing
   ```
2. Create an empty repository on GitHub (private is fine for Streamlit Community Cloud).
3. Push:
   ```bash
   git add -A
   git commit -m "Panta Vikraya Niradharana: Telugu-first app with optional OTP login"
   git branch -M main
   git remote add origin https://github.com/<your-account>/<repo>.git
   git push -u origin main
   ```
The processed price data (`data/processed/`) is small enough for GitHub and is needed by the app. Raw history
(`data/raw/history/`) and trained models are git-ignored, as before.

If a secret is ever pushed by mistake: rotate it immediately in Supabase / your SMS provider, then remove it from history.

## 3. Deploy on Streamlit Community Cloud
1. Sign in at <https://share.streamlit.io> with GitHub → **Create app** → **Deploy a public app from GitHub**.
2. Repository: your repo, branch `main`, **Main file path: `dashboard/app.py`**.
3. **Advanced settings**: Python version 3.12 or 3.13. Paste into **Secrets** (TOML):
   ```toml
   SUPABASE_URL = "https://YOUR-PROJECT-REF.supabase.co"
   SUPABASE_ANON_KEY = "YOUR-ANON-OR-PUBLISHABLE-KEY"
   PVN_PUBLIC_DEPLOYMENT = "true"
   ```
   Leave Secrets empty to publish as a guest-only app.
4. **Deploy**. `.streamlit/config.toml` in the repo is used automatically (theme, Telugu font serving, toolbar hidden).
5. Optional: Settings → **Custom subdomain** (for example `panta-vikraya`).

Notes
- Development mode is refused automatically on Community Cloud, so codes can never be shown on screen there.
- Community Cloud apps sleep after a period without visitors; the first visit after that takes about a minute.
- Each visitor's login lives in their server session; a redeploy or reboot signs everyone out.
- To update: push to `main`; the app redeploys by itself.
- The browser tab title is "<page> | పంట విక్రయ నిర్ధారణ" (or the English name).
