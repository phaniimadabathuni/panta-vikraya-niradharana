"""Optional accounts for Panta Vikraya Niradharana: mobile OTP login, profiles, saved calculations, alert preferences.

Modes (see settings.py):
  supabase  - real OTP SMS through Supabase Auth and the configured SMS provider; data in Supabase Postgres with RLS.
  dev       - DEVELOPMENT ONLY: no SMS is sent, the code is shown on screen, data goes to a local SQLite file.
  disabled  - no credentials: the app works for guests; login and saving are switched off.
The calculators and market prices never require an account.
"""
from .errors import AuthError, StoreError  # noqa: F401
from .models import Session  # noqa: F401
