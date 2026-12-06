"""Optional accounts: phone numbers, settings, OTP limits, the development backend (OTP flows, sessions, per-user
data access) and the Supabase backend (with a recorded fake HTTP layer; no network, no real SMS).

These tests prove the app logic. They do NOT prove real SMS delivery, which needs a configured provider."""
import pytest

from src.accounts import settings as account_settings
from src.accounts.dev_backend import DevBackend
from src.accounts.errors import AuthError, StoreError
from src.accounts.models import Session, clean_alert, clean_profile
from src.accounts.phone import mask, normalize_indian_mobile
from src.accounts.ratelimit import OtpLimiter
from src.accounts.supabase_backend import SupabaseBackend

PROFILE = {"full_name": "Ravi Kumar", "user_type": "farmer", "district": "Guntur", "preferred_language": "te",
           "village": "Tenali"}


class Clock:
    def __init__(self, now=1_000_000.0):
        self.now = now

    def __call__(self):
        return self.now


# ---------------------------------------------------------------- phone numbers (+91)
@pytest.mark.parametrize("raw", ["9876543210", "98765 43210", "+91 98765-43210", "09876543210", "919876543210"])
def test_valid_indian_mobiles(raw):
    assert normalize_indian_mobile(raw) == "+919876543210"


@pytest.mark.parametrize("raw", ["", None, "12345", "5876543210", "+1 2025550123", "98765432101", "abcdefghij"])
def test_invalid_mobiles(raw):
    assert normalize_indian_mobile(raw) is None


def test_mask_hides_most_digits():
    assert mask("+919876543210") == "+91 ******3210"


# ---------------------------------------------------------------- settings / secrets
def _env(monkeypatch, **values):
    for name in ("PVN_AUTH_MODE", "SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_PUBLISHABLE_KEY", "PVN_PUBLIC_DEPLOYMENT"):
        monkeypatch.delenv(name, raising=False)
    for name, value in values.items():
        monkeypatch.setenv(name, value)


def test_no_credentials_means_guest_only(monkeypatch):
    _env(monkeypatch)
    cfg = account_settings.load()
    assert cfg.mode == "disabled" and not cfg.enabled and cfg.problem == "missing_credentials"


def test_supabase_mode_with_public_key(monkeypatch):
    _env(monkeypatch, SUPABASE_URL="https://abc.supabase.co", SUPABASE_ANON_KEY="sb_publishable_xyz")
    assert account_settings.load().mode == "supabase"


@pytest.mark.parametrize("key", ["sb_secret_abc123",
                                 # header.{"role":"service_role"}.signature (a made-up token, not a real key)
                                 "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIn0.c2ln"])
def test_service_role_key_is_refused(monkeypatch, key):
    _env(monkeypatch, SUPABASE_URL="https://abc.supabase.co", SUPABASE_ANON_KEY=key)
    cfg = account_settings.load()
    assert cfg.mode == "disabled" and cfg.problem == "privileged_key"
    assert key not in repr(cfg.problem)


def test_plain_http_url_is_refused(monkeypatch):
    _env(monkeypatch, SUPABASE_URL="http://abc.supabase.co", SUPABASE_ANON_KEY="sb_publishable_xyz")
    assert account_settings.load().problem == "bad_url"


def test_dev_mode_is_refused_on_a_public_server(monkeypatch):
    _env(monkeypatch, PVN_AUTH_MODE="dev")
    assert account_settings.load().mode == "dev"
    _env(monkeypatch, PVN_AUTH_MODE="dev", PVN_PUBLIC_DEPLOYMENT="true")
    assert account_settings.load().problem == "dev_mode_on_public_server"
    _env(monkeypatch, PVN_AUTH_MODE="dev")
    monkeypatch.setattr(account_settings, "ROOT", account_settings.Path("/mount/src/repo"))   # Streamlit Cloud layout
    assert account_settings.load().mode == "disabled"


# ---------------------------------------------------------------- app-side OTP limits
def test_resend_cooldown_and_hourly_limit():
    clock = Clock()
    lim = OtpLimiter(resend_seconds=60, max_sends_per_hour=3, clock=clock)
    phone = "+919876543210"
    lim.check_send(phone)
    lim.record_send(phone)
    with pytest.raises(AuthError) as e:
        lim.check_send(phone)
    assert e.value.code == "cooldown" and 0 < e.value.wait_seconds <= 61
    for _ in range(2):
        clock.now += 61
        lim.check_send(phone)
        lim.record_send(phone)
    clock.now += 61
    with pytest.raises(AuthError) as e:
        lim.check_send(phone)
    assert e.value.code == "hourly_limit"
    clock.now += 3600
    lim.check_send(phone)                              # the hour has passed
    lim.check_send("+919000000000")                    # limits are per number


def test_verify_attempt_limit():
    lim = OtpLimiter(max_verify_attempts=2)
    for _ in range(2):
        lim.check_verify("p")
        lim.record_failed_verify("p")
    with pytest.raises(AuthError) as e:
        lim.check_verify("p")
    assert e.value.code == "too_many_attempts"
    lim.reset("p")
    lim.check_verify("p")


# ---------------------------------------------------------------- development backend: OTP flows
@pytest.fixture
def dev(tmp_path):
    clock = Clock()
    return DevBackend(tmp_path / "accounts.sqlite", otp_ttl_seconds=300, max_attempts=3, clock=clock), clock


def register(backend, phone="+919876543210", profile=PROFILE):
    code = backend.send_otp(phone, create_user=True)
    session = backend.verify_otp(phone, code)
    backend.save_profile(session, profile, consent=True)
    return session


def test_new_registration(dev):
    backend, _ = dev
    session = register(backend)
    me = backend.get_profile(session)
    assert me["full_name"] == "Ravi Kumar" and me["user_type"] == "farmer" and me["village"] == "Tenali"
    assert me["privacy_consent_at"] and me["privacy_consent_version"]


def test_otp_is_never_stored_in_plain_text(dev):
    backend, _ = dev
    code = backend.send_otp("+919876543210", create_user=True)
    row = backend._q("select * from dev_otps", one=True)
    assert code not in str(row) and len(row["otp_hash"]) == 64


def test_registration_requires_consent(dev):
    backend, _ = dev
    session = backend.verify_otp("+919876543210", backend.send_otp("+919876543210", True))
    with pytest.raises(StoreError):
        backend.save_profile(session, PROFILE, consent=False)


def test_wrong_code_then_lockout(dev):
    backend, _ = dev
    backend.send_otp("+919876543210", create_user=True)
    for _ in range(3):
        with pytest.raises(AuthError) as e:
            backend.verify_otp("+919876543210", "000000x")
        assert e.value.code == "invalid_otp"
    with pytest.raises(AuthError) as e:
        backend.verify_otp("+919876543210", "123456")
    assert e.value.code == "too_many_attempts"


def test_expired_code(dev):
    backend, clock = dev
    code = backend.send_otp("+919876543210", create_user=True)
    clock.now += 301
    with pytest.raises(AuthError) as e:
        backend.verify_otp("+919876543210", code)
    assert e.value.code == "expired_otp"


def test_code_works_only_once(dev):
    backend, _ = dev
    code = backend.send_otp("+919876543210", create_user=True)
    backend.verify_otp("+919876543210", code)
    with pytest.raises(AuthError) as e:
        backend.verify_otp("+919876543210", code)
    assert e.value.code == "no_code_sent"


def test_returning_user_login_and_unknown_number(dev):
    backend, _ = dev
    first = register(backend)
    second = backend.verify_otp("+919876543210", backend.send_otp("+919876543210", create_user=False))
    assert second.user_id == first.user_id and second.access_token != first.access_token
    with pytest.raises(AuthError) as e:
        backend.send_otp("+919111111111", create_user=False)
    assert e.value.code == "not_registered"


def test_logout_ends_the_session(dev):
    backend, _ = dev
    session = register(backend)
    backend.sign_out(session)
    with pytest.raises(StoreError) as e:
        backend.get_profile(session)
    assert e.value.code == "session_expired"


def test_session_expiry_and_refresh(dev):
    backend, clock = dev
    session = register(backend)
    clock.now += 12 * 3600 + 1
    with pytest.raises(StoreError):
        backend.get_profile(session)
    fresh = backend.refresh(session)
    assert backend.get_profile(fresh)["full_name"] == "Ravi Kumar"


# ---------------------------------------------------------------- profile, saved data, access restrictions
def test_profile_update(dev):
    backend, _ = dev
    session = register(backend)
    backend.save_profile(session, PROFILE | {"full_name": "Ravi K", "preferred_language": "en", "village": ""})
    me = backend.get_profile(session)
    assert me["full_name"] == "Ravi K" and me["preferred_language"] == "en" and me["village"] is None
    assert me["privacy_consent_at"]                       # consent kept from registration


def test_profile_asks_only_for_needed_fields():
    cleaned = clean_profile(PROFILE | {"aadhaar": "1234 5678 9012", "pan": "ABCDE1234F"})
    assert set(cleaned) == {"full_name", "user_type", "district", "preferred_language", "village"}
    with pytest.raises(StoreError):
        clean_profile(PROFILE | {"user_type": "admin"})


def test_saved_calculations_round_trip(dev):
    backend, _ = dev
    session = register(backend)
    backend.save_calculation(session, "farmer", "Tenali · 50 qtl", {"quantity": 50}, {"net_today": 117000.0}, "2026-11-29")
    backend.save_calculation(session, "trader", "A → B", {"quantity": 100}, {"profit": -7183.0})
    rows = backend.list_calculations(session)
    assert [r["kind"] for r in rows] == ["trader", "farmer"]
    assert rows[1]["results"]["net_today"] == 117000.0 and rows[1]["data_as_of"] == "2026-11-29"
    assert len(backend.list_calculations(session, kind="farmer")) == 1
    backend.delete_calculation(session, rows[0]["id"])
    assert len(backend.list_calculations(session)) == 1


def test_users_cannot_see_or_delete_each_others_data(dev):
    backend, _ = dev
    ravi = register(backend)
    lakshmi = register(backend, "+919000000002", PROFILE | {"full_name": "Lakshmi", "user_type": "trader"})
    backend.save_calculation(ravi, "farmer", "Ravi's", {}, {})
    backend.add_market(ravi, "any", "Guntur", "Tenali APMC")
    calc_id = backend.list_calculations(ravi)[0]["id"]
    assert backend.list_calculations(lakshmi) == [] and backend.list_markets(lakshmi) == []
    backend.delete_calculation(lakshmi, calc_id)                       # silently matches nothing
    assert len(backend.list_calculations(ravi)) == 1
    # a forged session that claims Ravi's id but carries Lakshmi's token still acts as Lakshmi
    forged = Session(ravi.user_id, ravi.phone, lakshmi.access_token)
    assert backend.get_profile(forged)["full_name"] == "Lakshmi"
    with pytest.raises(StoreError):
        backend.get_profile(Session(ravi.user_id, ravi.phone, "made-up-token"))


def test_preferred_markets_and_limits(dev):
    backend, _ = dev
    session = register(backend)
    backend.add_market(session, "buy", "Guntur", "Tenali APMC")
    backend.add_market(session, "buy", "Guntur", "Tenali APMC")       # duplicate ignored
    assert len(backend.list_markets(session)) == 1
    for i in range(19):
        backend.add_market(session, "sell", "D", f"M{i}")
    with pytest.raises(StoreError) as e:
        backend.add_market(session, "sell", "D", "one too many")
    assert e.value.code == "limit_reached"


def test_alerts_are_stored_inactive_with_consent_log(dev):
    backend, _ = dev
    session = register(backend)
    backend.record_consent(session, "sms", True, "2026-12-05")
    backend.save_alert(session, {"alert_type": "price_threshold", "market": "Tenali APMC", "direction": "above",
                                 "threshold": 2500, "channel": "sms", "active": True})
    alert = backend.list_alerts(session)[0]
    assert alert["active"] == 0 and alert["threshold"] == 2500
    assert backend.list_consents(session)[0]["consented"] == 1
    with pytest.raises(StoreError):
        clean_alert({"alert_type": "price_threshold", "market": "X", "direction": "sideways", "threshold": 1})


def test_account_deletion_removes_everything(dev):
    backend, _ = dev
    session = register(backend)
    other = register(backend, "+919000000002")
    backend.save_calculation(session, "farmer", "x", {}, {})
    backend.add_market(session, "any", "Guntur", "Tenali APMC")
    backend.delete_account(session)
    for table in ("profiles", "saved_calculations", "preferred_markets", "dev_users"):
        col = "id" if table in ("profiles", "dev_users") else "user_id"
        assert backend._q(f"select count(*) n from {table} where {col} = ?", (session.user_id,), one=True)["n"] == 0
    assert backend.get_profile(other) is not None
    with pytest.raises(AuthError):                     # the number is no longer registered
        backend.send_otp("+919876543210", create_user=False)


# ---------------------------------------------------------------- Supabase backend (fake HTTP, no network)
class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code, self._body = status, body
        self.content = b"" if body is None else b"x"

    def json(self):
        return self._body


class FakeHttp:
    def __init__(self, *responses):
        self.responses, self.calls = list(responses), []

    def post(self, url, json=None, headers=None, timeout=None):
        self.calls.append(("POST", url, json, headers))
        return self.responses.pop(0)

    def request(self, method, url, params=None, json=None, headers=None, timeout=None):
        self.calls.append((method, url, json, headers, params))
        return self.responses.pop(0)


def supa(*responses):
    http = FakeHttp(*responses)
    return SupabaseBackend("https://abc.supabase.co", "sb_publishable_xyz", http=http), http


def test_supabase_send_otp_asks_supabase_and_returns_no_code():
    backend, http = supa(FakeResponse(200, {}))
    assert backend.send_otp("+919876543210", create_user=False) is None
    method, url, body, headers = http.calls[0]
    assert url == "https://abc.supabase.co/auth/v1/otp"
    assert body == {"phone": "+919876543210", "create_user": False, "channel": "sms"}
    assert headers["apikey"] == "sb_publishable_xyz"


def test_supabase_verify_and_user_token_on_data_calls():
    token_body = {"access_token": "user-jwt", "refresh_token": "r", "expires_in": 3600, "user": {"id": "u-1"}}
    backend, http = supa(FakeResponse(200, token_body), FakeResponse(200, [{"id": "u-1", "full_name": "Ravi"}]))
    session = backend.verify_otp("+919876543210", "123456")
    assert session.user_id == "u-1" and http.calls[0][2] == {"type": "sms", "phone": "+919876543210", "token": "123456"}
    assert backend.get_profile(session)["full_name"] == "Ravi"
    method, url, _, headers, params = http.calls[1]
    assert url.endswith("/rest/v1/profiles") and headers["Authorization"] == "Bearer user-jwt"   # RLS runs as the user
    assert params["id"] == "eq.u-1"


@pytest.mark.parametrize("status,body,code", [
    (403, {"error_code": "otp_expired", "msg": "Token has expired or is invalid"}, "invalid_or_expired_otp"),
    (429, {"error_code": "over_sms_send_rate_limit"}, "rate_limited"),
])
def test_supabase_verify_errors(status, body, code):
    backend, _ = supa(FakeResponse(status, body))
    with pytest.raises(AuthError) as e:
        backend.verify_otp("+919876543210", "000000")
    assert e.value.code == code


@pytest.mark.parametrize("body,code", [
    ({"error_code": "otp_disabled", "msg": "Signups not allowed for otp"}, "not_registered"),
    ({"error_code": "sms_send_failed", "msg": "Error sending sms"}, "not_configured"),
    ({"error_code": "over_sms_send_rate_limit"}, "rate_limited"),
])
def test_supabase_send_errors(body, code):
    backend, _ = supa(FakeResponse(400 if code != "rate_limited" else 429, body))
    with pytest.raises(AuthError) as e:
        backend.send_otp("+919876543210", create_user=False)
    assert e.value.code == code


def test_supabase_expired_session_and_network_errors():
    import requests

    class Broken(FakeHttp):
        def post(self, *a, **k):
            raise requests.ConnectionError("down")

    backend = SupabaseBackend("https://abc.supabase.co", "sb_publishable_xyz", http=Broken())
    with pytest.raises(AuthError) as e:
        backend.send_otp("+919876543210", True)
    assert e.value.code == "network"
    backend, _ = supa(FakeResponse(401, {"code": "PGRST301", "message": "JWT expired"}))
    with pytest.raises(StoreError) as e:
        backend.list_calculations(Session("u", "p", "old"))
    assert e.value.code == "session_expired"


def test_supabase_account_deletion_uses_the_users_own_rpc():
    backend, http = supa(FakeResponse(204, None))
    backend.delete_account(Session("u-1", "p", "user-jwt"))
    method, url, _, headers, _ = http.calls[0]
    assert method == "POST" and url.endswith("/rest/v1/rpc/delete_my_account")
    assert headers["Authorization"] == "Bearer user-jwt"
