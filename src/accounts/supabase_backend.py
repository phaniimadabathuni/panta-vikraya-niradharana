"""Supabase Auth (phone OTP) and PostgREST access with the *user's own* token, so Row Level Security applies.

Only the public anon / publishable key is used. Verification of the code happens at Supabase; this app never
sees, stores or checks OTP values itself."""
import time

import requests

from .errors import AuthError, StoreError
from .models import CONSENT_VERSION, Session, clean_alert, clean_calculation, clean_market, clean_profile

TIMEOUT = 15


class SupabaseBackend:
    def __init__(self, url: str, key: str, http=None):
        self.url, self.key = url.rstrip("/"), key
        self.http = http or requests.Session()

    # ------------------------------------------------------------------ helpers
    def _headers(self, token=None):
        h = {"apikey": self.key, "Content-Type": "application/json"}
        if token:
            h["Authorization"] = f"Bearer {token}"
        elif self.key.startswith("eyJ"):            # legacy anon JWT key
            h["Authorization"] = f"Bearer {self.key}"
        return h

    @staticmethod
    def _error(resp):
        try:
            body = resp.json()
        except ValueError:
            body = {}
        code = str(body.get("error_code") or body.get("code") or body.get("error") or "")
        msg = str(body.get("msg") or body.get("message") or body.get("error_description") or "")
        return code, msg

    def _auth_post(self, path, payload, token=None):
        try:
            resp = self.http.post(f"{self.url}/auth/v1/{path}", json=payload, headers=self._headers(token), timeout=TIMEOUT)
        except requests.RequestException as exc:
            raise AuthError("network", type(exc).__name__) from None
        if resp.status_code >= 400:
            code, msg = self._error(resp)
            low = f"{code} {msg}".lower()
            if resp.status_code == 429 or "rate_limit" in low:
                raise AuthError("rate_limited", code)
            if path == "verify" and resp.status_code in (400, 401, 403, 422):
                raise AuthError("invalid_or_expired_otp", code)   # Supabase does not say which of the two
            if "signup" in low or "user_not_found" in low or "otp_disabled" in low:
                raise AuthError("not_registered", code)
            if "phone_provider_disabled" in low or "sms_send_failed" in low or "provider" in low:
                raise AuthError("not_configured", code)
            if "validation" in low or "phone" in low:
                raise AuthError("invalid_phone", code)
            raise AuthError("provider_error", f"{resp.status_code} {code}")
        return resp.json() if resp.content else {}

    @staticmethod
    def _session(body, phone) -> Session:
        user = body.get("user") or {}
        expires_at = body.get("expires_at") or (time.time() + float(body.get("expires_in", 3600)))
        return Session(user_id=user["id"], phone=phone, access_token=body["access_token"],
                       refresh_token=body.get("refresh_token", ""), expires_at=float(expires_at))

    # ------------------------------------------------------------------ auth
    def send_otp(self, phone: str, create_user: bool):
        """Supabase generates, sends (via the SMS provider set in the dashboard) and stores the code hashed."""
        self._auth_post("otp", {"phone": phone, "create_user": bool(create_user), "channel": "sms"})
        return None          # nothing to show on screen in production

    def verify_otp(self, phone: str, code: str) -> Session:
        body = self._auth_post("verify", {"type": "sms", "phone": phone, "token": str(code).strip()})
        if "access_token" not in body:
            raise AuthError("invalid_or_expired_otp")
        return self._session(body, phone)

    def refresh(self, session: Session) -> Session:
        try:
            body = self._auth_post("token?grant_type=refresh_token", {"refresh_token": session.refresh_token})
        except AuthError as exc:
            raise AuthError("session_expired", exc.code) from None
        return self._session(body, session.phone)

    def sign_out(self, session: Session):
        try:
            self._auth_post("logout?scope=local", {}, token=session.access_token)
        except AuthError:
            pass             # the local session is dropped anyway

    def delete_account(self, session: Session):
        """Runs public.delete_my_account() as the user; it deletes auth.users row id = auth.uid() (cascade)."""
        self._rest("POST", "rpc/delete_my_account", session, json={})

    # ------------------------------------------------------------------ data (PostgREST + RLS)
    def _rest(self, method, path, session, params=None, json=None, prefer=None):
        headers = self._headers(session.access_token)
        if prefer:
            headers["Prefer"] = prefer
        try:
            resp = self.http.request(method, f"{self.url}/rest/v1/{path}", params=params, json=json,
                                     headers=headers, timeout=TIMEOUT)
        except requests.RequestException as exc:
            raise StoreError("network", type(exc).__name__) from None
        if resp.status_code in (401, 403):
            code, msg = self._error(resp)
            raise StoreError("session_expired" if "jwt" in f"{code}{msg}".lower() else "forbidden", code)
        if resp.status_code >= 400:
            code, msg = self._error(resp)
            raise StoreError("limit_reached" if "limit" in msg.lower() else "provider_error", f"{resp.status_code} {code}")
        return resp.json() if resp.content else []

    def get_profile(self, s):
        rows = self._rest("GET", "profiles", s, params={"id": f"eq.{s.user_id}", "select": "*"})
        return rows[0] if rows else None

    def save_profile(self, s, data, consent=False):
        """First save (registration) must carry consent; later saves update only the profile fields."""
        row = clean_profile(data)
        if consent:
            row |= {"id": s.user_id, "privacy_consent_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "privacy_consent_version": CONSENT_VERSION}
            rows = self._rest("POST", "profiles", s, json=row, params={"on_conflict": "id"},
                              prefer="resolution=merge-duplicates,return=representation")
        else:
            rows = self._rest("PATCH", "profiles", s, json=row, params={"id": f"eq.{s.user_id}"}, prefer="return=representation")
            if not rows:
                raise StoreError("invalid_input", "privacy consent is required")
        return rows[0] if rows else row

    def list_markets(self, s):
        return self._rest("GET", "preferred_markets", s, params={"select": "*", "order": "created_at.asc"})

    def add_market(self, s, role, district, market, variety=None):
        rows = self._rest("POST", "preferred_markets", s, json=clean_market(role, district, market, variety),
                          prefer="return=representation")
        return rows[0] if rows else None

    def delete_market(self, s, market_id):
        self._rest("DELETE", "preferred_markets", s, params={"id": f"eq.{int(market_id)}"})

    def list_calculations(self, s, kind=None):
        params = {"select": "*", "order": "created_at.desc"}
        if kind:
            params["kind"] = f"eq.{kind}"
        return self._rest("GET", "saved_calculations", s, params=params)

    def save_calculation(self, s, kind, title, inputs, results, data_as_of=None):
        rows = self._rest("POST", "saved_calculations", s, json=clean_calculation(kind, title, inputs, results, data_as_of),
                          prefer="return=representation")
        return rows[0] if rows else None

    def delete_calculation(self, s, calc_id):
        self._rest("DELETE", "saved_calculations", s, params={"id": f"eq.{int(calc_id)}"})

    def list_alerts(self, s):
        return self._rest("GET", "price_alerts", s, params={"select": "*", "order": "created_at.desc"})

    def save_alert(self, s, alert):
        rows = self._rest("POST", "price_alerts", s, json=clean_alert(alert), prefer="return=representation")
        return rows[0] if rows else None

    def delete_alert(self, s, alert_id):
        self._rest("DELETE", "price_alerts", s, params={"id": f"eq.{int(alert_id)}"})

    def record_consent(self, s, channel, consented, version):
        self._rest("POST", "notification_consents", s,
                   json={"channel": channel, "consented": bool(consented), "consent_version": version})

    def list_consents(self, s):
        return self._rest("GET", "notification_consents", s, params={"select": "*", "order": "created_at.desc"})
