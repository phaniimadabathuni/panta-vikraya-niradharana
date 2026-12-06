"""Streamlit glue for optional accounts: session handling, error text, the 'save this calculation' box, footer.

Guests never need any of this. Everything here degrades to a short message when accounts are not configured."""
import datetime as dt

import streamlit as st

import i18n
import ui
from ui import t
from src.accounts import settings as account_settings
from src.accounts.errors import AuthError, StoreError
from src.accounts.phone import mask
from src.accounts.ratelimit import OtpLimiter

SESSION_KEY, PROFILE_KEY = "pvn_session", "pvn_profile"


@st.cache_resource(show_spinner=False)
def _build(mode, url, key, dev_db, resend, max_sends, max_attempts):
    if mode == "supabase":
        from src.accounts.supabase_backend import SupabaseBackend
        backend = SupabaseBackend(url, key)
    elif mode == "dev":
        from src.accounts.dev_backend import DevBackend
        backend = DevBackend(dev_db, max_attempts=max_attempts)
    else:
        backend = None
    return backend, OtpLimiter(resend, max_sends, max_attempts)


def services():
    """(settings, backend or None, limiter). Settings are re-read each run; backends are cached per configuration."""
    cfg = account_settings.load()
    backend, limiter = _build(cfg.mode, cfg.supabase_url, cfg.supabase_key, str(cfg.dev_db_path),
                              cfg.resend_seconds, cfg.max_sends_per_hour, cfg.max_verify_attempts)
    return cfg, backend, limiter


def error_text(exc) -> str:
    code = getattr(exc, "code", "provider_error")
    if code in ("forbidden", "not_found"):
        code = "provider_error"
    key = f"err_{code}"
    if key not in i18n.TEXT:
        key = "err_provider_error"
    wait = int(getattr(exc, "wait_seconds", 0) or 0)
    return t(key, **({"seconds": wait} if code == "cooldown" else {"minutes": max(1, (wait + 59) // 60)}
                    if code == "hourly_limit" else {}))


# ------------------------------------------------------------------ session
def current_session():
    """The signed-in session, refreshed when close to expiry; None for guests or when it can no longer be refreshed."""
    session = st.session_state.get(SESSION_KEY)
    if session is None:
        return None
    _, backend, _ = services()
    if backend is None:
        return None
    if session.needs_refresh():
        try:
            session = backend.refresh(session)
            st.session_state[SESSION_KEY] = session
        except AuthError:
            drop_session()
            st.session_state["pvn_flash"] = ("warning", "err_session_expired")
            return None
    return session


def is_logged_in():
    return current_session() is not None


def start_session(session):
    st.session_state[SESSION_KEY] = session
    st.session_state.pop(PROFILE_KEY, None)


def drop_session():
    for key in (SESSION_KEY, PROFILE_KEY, "acc_flow"):
        st.session_state.pop(key, None)


def call(fn, *args, **kwargs):
    """Run a backend call. Returns its result (True if it returns nothing) or None after showing a translated error."""
    try:
        result = fn(*args, **kwargs)
        return True if result is None else result
    except (AuthError, StoreError) as exc:
        if exc.code == "session_expired":
            drop_session()
        st.error(error_text(exc))
        return None


def profile(force=False):
    session = current_session()
    if session is None:
        return None
    if force or PROFILE_KEY not in st.session_state:
        _, backend, _ = services()
        found = call(backend.get_profile, session)
        st.session_state[PROFILE_KEY] = found if isinstance(found, dict) else None
    return st.session_state.get(PROFILE_KEY)


def logout():
    session = st.session_state.get(SESSION_KEY)
    _, backend, _ = services()
    if session is not None and backend is not None:
        backend.sign_out(session)
    drop_session()


def preferred_markets():
    session = current_session()
    if session is None or profile() is None:
        return []
    cached = st.session_state.get("pvn_markets")
    if cached is None:
        _, backend, _ = services()
        cached = call(backend.list_markets, session)
        cached = cached if isinstance(cached, list) else []
        st.session_state["pvn_markets"] = cached
    return cached


def preferred_market(roles=("any", "sell")):
    """First saved market whose role is in `roles`, as (district, market), or None."""
    for m in preferred_markets():
        if m.get("role") in roles:
            return m["district"], m["market"]
    return None


# ------------------------------------------------------------------ save box on Farmer / Trader pages
def save_box(kind, default_title, inputs, results):
    cfg, backend, _ = services()
    with st.container(border=True):
        st.markdown(f"**💾 {t('save_title')}**")
        if backend is None:
            st.caption(t("save_unavailable"))
            return
        session = current_session()
        if session is None or profile() is None:
            st.caption(t("save_login_needed"))
            st.page_link("views/account.py", label=t("go_login"))
            return
        title = st.text_input(t("lbl_save_name"), value=default_title[:120], max_chars=120, key=f"save_title_{kind}")
        if st.button(t("btn_save"), key=f"save_btn_{kind}"):
            as_of = ui.summary()["last_date"]
            if call(backend.save_calculation, session, kind, title, inputs, results, as_of) is not None:
                st.success(t("saved_ok"))


# ------------------------------------------------------------------ footer and flash messages
def footer():
    st.divider()
    st.caption(f"🌾 **{t('app_name')}** · {t('app_subtitle')} · {t('developed_by')}")


def flash():
    message = st.session_state.pop("pvn_flash", None)
    if message:
        kind, key = message
        getattr(st, kind)(t(key))


def masked_phone(session):
    return mask(session.phone) if session else ""


def fmt_saved_date(value):
    try:
        if isinstance(value, (int, float)):
            return ui.day(dt.datetime.fromtimestamp(value))
        return ui.day(str(value)[:10])
    except Exception:
        return str(value)
