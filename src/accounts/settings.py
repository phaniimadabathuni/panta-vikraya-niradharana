"""Account settings from environment variables or Streamlit secrets. Never put real values in the repository.

  PVN_AUTH_MODE          supabase | dev | disabled   (default: supabase if both values below exist, else disabled)
  SUPABASE_URL           https://<project-ref>.supabase.co
  SUPABASE_ANON_KEY      the public anon / publishable key (RLS protects the data). SUPABASE_PUBLISHABLE_KEY also works.
  PVN_DEV_DB_PATH        SQLite file for dev mode (default data/dev_accounts.sqlite, git-ignored)
  PVN_OTP_RESEND_SECONDS, PVN_OTP_MAX_SENDS_PER_HOUR, PVN_OTP_MAX_VERIFY_ATTEMPTS   app-side limits

The Supabase *service_role* / secret key must never be given to this app. If it is, accounts are disabled.
"""
import base64
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _secret(name):
    value = os.environ.get(name)
    if value not in (None, ""):
        return value
    try:
        import streamlit as st
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:   # no secrets.toml, or not running under Streamlit
        pass
    return None


def is_privileged_key(key: str) -> bool:
    """True for Supabase service_role (legacy JWT) or sb_secret_ keys, which bypass RLS."""
    if not key:
        return False
    if key.startswith("sb_secret_"):
        return True
    parts = key.split(".")
    if len(parts) == 3 and key.startswith("eyJ"):
        try:
            payload = json.loads(base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4)))
            return payload.get("role") == "service_role"
        except Exception:
            return False
    return False


@dataclass
class AccountSettings:
    mode: str = "disabled"
    supabase_url: str = ""
    supabase_key: str = ""
    dev_db_path: Path = field(default_factory=lambda: ROOT / "data" / "dev_accounts.sqlite")
    resend_seconds: int = 60
    max_sends_per_hour: int = 5
    max_verify_attempts: int = 5
    problem: str = ""        # why accounts are disabled, for the About/Login page (never contains secrets)

    @property
    def enabled(self):
        return self.mode in ("supabase", "dev")


def load() -> AccountSettings:
    s = AccountSettings()
    s.supabase_url = (_secret("SUPABASE_URL") or "").rstrip("/")
    s.supabase_key = _secret("SUPABASE_ANON_KEY") or _secret("SUPABASE_PUBLISHABLE_KEY") or ""
    if _secret("PVN_DEV_DB_PATH"):
        s.dev_db_path = Path(_secret("PVN_DEV_DB_PATH"))
    for attr, name in [("resend_seconds", "PVN_OTP_RESEND_SECONDS"), ("max_sends_per_hour", "PVN_OTP_MAX_SENDS_PER_HOUR"),
                       ("max_verify_attempts", "PVN_OTP_MAX_VERIFY_ATTEMPTS")]:
        if _secret(name):
            setattr(s, attr, int(_secret(name)))
    requested = (_secret("PVN_AUTH_MODE") or "").strip().lower()
    if requested == "dev":
        # Development mode shows OTP codes on screen. Refuse it on Streamlit Community Cloud (apps run from
        # /mount/src/...) so a public deployment can never be left in it by mistake.
        if str(ROOT).replace("\\", "/").startswith("/mount/src") or (_secret("PVN_PUBLIC_DEPLOYMENT") or "").lower() in ("1", "true", "yes"):
            s.mode, s.problem = "disabled", "dev_mode_on_public_server"
        else:
            s.mode = "dev"
    elif requested in ("", "supabase"):
        if s.supabase_url and s.supabase_key:
            s.mode = "supabase"
        else:
            s.mode, s.problem = "disabled", "missing_credentials"
    else:
        s.mode = "disabled"
    if s.mode == "supabase" and is_privileged_key(s.supabase_key):
        s.mode, s.problem = "disabled", "privileged_key"
    if s.mode == "supabase" and not s.supabase_url.startswith("https://"):
        s.mode, s.problem = "disabled", "bad_url"
    return s
