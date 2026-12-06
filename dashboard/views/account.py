"""Account page. Guests: optional login / registration with a mobile OTP (+91), steps number -> code -> (new users)
details + consent. Signed-in users with a profile: 'My account' (views/my_account.py)."""
import re
import runpy
from pathlib import Path

import streamlit as st

import account_ui as acc
import ui
from ui import t
from src.accounts.errors import AuthError
from src.accounts.phone import mask, normalize_indian_mobile

cfg, backend, limiter = acc.services()
flow = st.session_state.setdefault("acc_flow", {"step": "phone"})
session = acc.current_session()

# Signed in with a complete profile: show "My account" instead of the login steps.
if session is not None and flow.get("step") != "profile":
    if acc.profile() is not None:
        runpy.run_path(str(Path(__file__).with_name("my_account.py")))
        ui.stop()
    flow["step"] = "profile"

ui.brand_header()
st.title("🔐 " + t("acc_title"))
st.info(t("acc_optional"), icon="ℹ️")
acc.flash()
if backend is None:
    st.warning(t("acc_disabled"))
    if cfg.problem and cfg.problem != "missing_credentials":
        st.caption(t("acc_admin_problem", problem=cfg.problem))     # a setting is wrong; never shows secret values
    ui.stop()
if cfg.mode == "dev":
    st.error(t("dev_banner"), icon="🧪")


def privacy_notice():
    with st.container(border=True):
        st.markdown(f"**{t('privacy_title')}**")
        ui.lines([t("privacy_1"), t("privacy_2"), t("privacy_3"), t("privacy_4")])


def send_code(phone, create_user):
    try:
        limiter.check_send(phone)
        dev_code = backend.send_otp(phone, create_user)
        limiter.record_send(phone)
    except AuthError as exc:
        st.error(acc.error_text(exc))
        return False
    flow.update(step="code", phone=phone, create_user=create_user, dev_code=dev_code)
    return True


# ------------------------------------------------------------------ step 1: mobile number
if flow["step"] == "phone":
    mode = st.radio(t("mode_login"), ["login", "register"], horizontal=True, key="acc_mode", label_visibility="collapsed",
                    format_func=lambda m, a=t("mode_login"), b=t("mode_register"): a if m == "login" else b)
    with st.form("phone_form"):
        raw = st.text_input(t("lbl_phone"), placeholder="98765 43210", max_chars=16, help=t("help_phone"), key="acc_phone")
        st.caption(t("sms_notice"))
        submitted = st.form_submit_button(t("btn_send_otp"), type="primary", width="stretch")
    if submitted:
        phone = normalize_indian_mobile(raw)
        if phone is None:
            st.error(t("err_invalid_phone"))
        elif send_code(phone, create_user=(mode == "register")):
            st.rerun()
    if mode == "register":
        privacy_notice()

# ------------------------------------------------------------------ step 2: the code
elif flow["step"] == "code":
    phone = flow["phone"]
    st.success(t("otp_sent", phone=mask(phone)))
    if flow.get("dev_code"):
        st.warning(t("dev_code", code=flow["dev_code"]), icon="🧪")
    with st.form("otp_form"):
        code = st.text_input(t("lbl_otp"), max_chars=10, key="acc_otp", autocomplete="one-time-code")
        verify = st.form_submit_button(t("btn_verify"), type="primary", width="stretch")
    if verify:
        code = (code or "").strip()
        if not re.fullmatch(r"\d{6,10}", code):
            st.error(t("err_otp_format"))
        else:
            try:
                limiter.check_verify(phone)
                new_session = backend.verify_otp(phone, code)
            except AuthError as exc:
                if exc.code in ("invalid_otp", "invalid_or_expired_otp"):
                    limiter.record_failed_verify(phone)
                st.error(acc.error_text(exc))
            else:
                limiter.reset(phone)
                acc.start_session(new_session)
                existing = acc.profile(force=True)
                if existing is None:
                    flow["step"] = "profile"
                else:
                    ui.set_language(existing.get("preferred_language", ui.lang()))
                    st.session_state["pvn_flash"] = ("success", "already_registered" if flow.get("create_user") else "logged_in_flash")
                    flow.clear()
                    flow["step"] = "phone"
                st.rerun()
    c = st.columns(2)
    wait = limiter.seconds_until_resend(phone)
    if c[0].button(t("btn_resend"), disabled=wait > 0, width="stretch"):
        if send_code(phone, flow.get("create_user", False)):
            st.rerun()
    if c[1].button(t("btn_change_number"), width="stretch"):
        st.session_state["acc_flow"] = {"step": "phone"}
        st.rerun()
    if wait > 0:
        st.caption(t("resend_wait", seconds=wait))

# ------------------------------------------------------------------ step 3: registration details (first login only)
elif flow["step"] == "profile":
    if session is None:
        st.session_state["acc_flow"] = {"step": "phone"}
        st.rerun()
    st.subheader(t("reg_title"))
    st.caption(f"{t('lbl_phone_verified')}: {mask(session.phone)}")
    districts = sorted(ui.data().District.unique())
    with st.form("register_form"):
        name = st.text_input(t("lbl_full_name"), max_chars=100, key="reg_name")
        user_type = st.radio(t("lbl_user_type"), ["farmer", "trader"], horizontal=True, key="reg_type",
                             format_func=lambda v, a=t("type_farmer"), b=t("type_trader"): a if v == "farmer" else b)
        district = st.selectbox(t("lbl_district"), districts, key="reg_district", format_func=ui.district_format())
        language = st.radio(t("lbl_pref_lang"), ["te", "en"], horizontal=True, key="reg_lang",
                            index=0 if ui.lang() == "te" else 1, format_func=lambda v: {"te": "తెలుగు", "en": "English"}[v])
        village = st.text_input(t("lbl_village"), max_chars=100, key="reg_village")
        privacy_notice()
        consent = st.checkbox(t("lbl_consent"), key="reg_consent")
        done = st.form_submit_button(t("btn_register"), type="primary", width="stretch")
    if done:
        if not (name or "").strip():
            st.error(t("err_name_required"))
        elif not consent:
            st.error(t("err_consent_required"))
        else:
            saved = acc.call(backend.save_profile, session, {"full_name": name, "user_type": user_type, "district": district,
                                                             "preferred_language": language, "village": village}, consent=True)
            if saved is not None:
                st.session_state[acc.PROFILE_KEY] = saved
                ui.set_language(language)
                st.session_state["acc_flow"] = {"step": "phone"}
                st.session_state["pvn_flash"] = ("success", "registered_flash")
                st.rerun()
