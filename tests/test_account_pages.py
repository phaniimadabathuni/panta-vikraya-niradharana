"""End-to-end page tests for optional accounts, run through the real Streamlit entry point.

Development mode is used (no SMS; the code is read from the app's own state, exactly what the red DEVELOPMENT
banner shows). This checks the screens, flows, messages and per-user data, not real SMS delivery."""
import sqlite3
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

DASH = Path(__file__).resolve().parents[1] / "dashboard"
sys.path.insert(0, str(DASH))
import i18n  # noqa: E402

PHONE = "98765 43210"


def tx(key, lang="te", **kw):
    return i18n.text(key, lang, **kw)


@pytest.fixture
def dev_env(tmp_path, monkeypatch):
    for name in ("SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_PUBLISHABLE_KEY", "PVN_PUBLIC_DEPLOYMENT"):
        monkeypatch.delenv(name, raising=False)
    db = tmp_path / "accounts.sqlite"
    monkeypatch.setenv("PVN_AUTH_MODE", "dev")
    monkeypatch.setenv("PVN_DEV_DB_PATH", str(db))
    monkeypatch.setenv("PVN_OTP_RESEND_SECONDS", "0")
    return db


@pytest.fixture
def guest_env(monkeypatch):
    for name in ("PVN_AUTH_MODE", "SUPABASE_URL", "SUPABASE_ANON_KEY", "SUPABASE_PUBLISHABLE_KEY"):
        monkeypatch.delenv(name, raising=False)


def new_app(page=None, lang=None):
    app = AppTest.from_file(str(DASH / "app.py"), default_timeout=120)
    if lang:
        app.session_state["lang"] = lang
    app.run()
    if page:
        app.switch_page(page).run()
    assert not app.exception, [e.value for e in app.exception]
    return app


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception, [e.value for e in app.exception]


def texts(app, kind):
    return [e.value for e in getattr(app, kind)]


def request_code(app, mode, phone=PHONE, lang="te"):
    app.radio(key="acc_mode").set_value(mode)
    app.text_input(key="acc_phone").set_value(phone)
    click(app, tx("btn_send_otp", lang))


def enter_code(app, code, lang="te"):
    app.text_input(key="acc_otp").set_value(code)
    click(app, tx("btn_verify", lang))


def register(app, name="Ravi Kumar", user_type="farmer", lang_choice="te", lang="te"):
    request_code(app, "register", lang=lang)
    assert app.session_state["acc_flow"]["step"] == "code"
    enter_code(app, app.session_state["acc_flow"]["dev_code"], lang)
    assert app.session_state["acc_flow"]["step"] == "profile"
    app.text_input(key="reg_name").set_value(name)
    app.radio(key="reg_type").set_value(user_type)
    app.selectbox(key="reg_district").set_value("Guntur")
    app.radio(key="reg_lang").set_value(lang_choice)
    app.text_input(key="reg_village").set_value("Tenali")
    app.checkbox(key="reg_consent").check()
    click(app, tx("btn_register", lang))


def login(app, lang="te"):
    request_code(app, "login", lang=lang)
    enter_code(app, app.session_state["acc_flow"]["dev_code"], lang)


# ---------------------------------------------------------------- guests
@pytest.mark.parametrize("page", ["views/home.py", "views/farmer.py", "views/trader.py", "views/market_prices.py",
                                  "views/about.py"])
def test_guest_can_use_every_main_page_without_login(guest_env, page):
    app = new_app(page)
    if page == "views/farmer.py":
        click(app, tx("btn_calc"))
        assert app.metric                                   # results are shown to guests
    assert "pvn_session" not in app.session_state


def test_guest_without_accounts_configured_sees_a_calm_message(guest_env):
    app = new_app("views/account.py")
    assert tx("acc_disabled") in texts(app, "warning")
    app = new_app("views/farmer.py")
    click(app, tx("btn_calc"))
    assert tx("save_unavailable") in texts(app, "caption")


def test_guest_is_asked_to_log_in_only_when_saving(dev_env):
    app = new_app("views/farmer.py")
    assert tx("save_login_needed") not in texts(app, "caption")      # nothing asked before a result exists
    click(app, tx("btn_calc"))
    assert tx("save_login_needed") in texts(app, "caption")


# ---------------------------------------------------------------- registration and login
def test_new_registration_in_telugu(dev_env):
    app = new_app("views/account.py")
    assert any(tx("dev_banner") == e for e in texts(app, "error"))   # development mode is impossible to miss
    register(app)
    profile = app.session_state["pvn_profile"]
    assert profile["full_name"] == "Ravi Kumar" and profile["district"] == "Guntur" and profile["privacy_consent_at"]
    assert app.session_state["lang"] == "te"
    assert tx("registered_flash") in texts(app, "success")
    assert app.title[0].value.endswith(tx("db_title"))                # now shows "My account"


def test_registration_needs_name_and_consent(dev_env):
    app = new_app("views/account.py", "en")
    request_code(app, "register", lang="en")
    enter_code(app, app.session_state["acc_flow"]["dev_code"], "en")
    app.text_input(key="reg_name").set_value("  ")
    click(app, tx("btn_register", "en"))
    assert tx("err_name_required", "en") in texts(app, "error")
    app.text_input(key="reg_name").set_value("Lakshmi")
    click(app, tx("btn_register", "en"))
    assert tx("err_consent_required", "en") in texts(app, "error")
    assert app.session_state.get("pvn_profile") is None


def test_invalid_phone_and_invalid_code_messages_in_both_languages(dev_env):
    for lang in ("te", "en"):
        app = new_app("views/account.py", lang)
        request_code(app, "register", phone="12345", lang=lang)
        assert tx("err_invalid_phone", lang) in texts(app, "error")
        request_code(app, "register", phone="9000000011" if lang == "te" else "9000000012", lang=lang)
        enter_code(app, "12", lang)
        assert tx("err_otp_format", lang) in texts(app, "error")
        enter_code(app, "000000" if app.session_state["acc_flow"]["dev_code"] != "000000" else "111111", lang)
        assert tx("err_invalid_otp", lang) in texts(app, "error")
        assert "pvn_session" not in app.session_state


def test_expired_code_is_refused(dev_env):
    app = new_app("views/account.py")
    request_code(app, "register")
    with sqlite3.connect(dev_env) as db:                               # move the expiry time into the past
        db.execute("update dev_otps set expires_at = 0")
    enter_code(app, app.session_state["acc_flow"]["dev_code"])
    assert tx("err_expired_otp") in texts(app, "error")
    assert "pvn_session" not in app.session_state


def test_unregistered_number_cannot_log_in(dev_env):
    app = new_app("views/account.py")
    request_code(app, "login", phone="9111111111")
    assert tx("err_not_registered") in texts(app, "error")


def test_returning_user_login_restores_their_language(dev_env):
    register(new_app("views/account.py"), lang_choice="en")
    app = new_app("views/account.py")                                  # a fresh browser session, Telugu by default
    assert app.session_state["lang"] == "te"
    login(app)
    assert app.session_state["pvn_profile"]["full_name"] == "Ravi Kumar"
    assert app.session_state["lang"] == "en"                           # their saved preference
    assert tx("logged_in_flash", "en") in texts(app, "success")


# ---------------------------------------------------------------- signed-in features
def signed_in_app(dev_env, user_type="farmer"):
    app = new_app("views/account.py")
    register(app, user_type=user_type)
    return app


def test_save_farmer_calculation_and_see_it_in_my_account(dev_env):
    app = signed_in_app(dev_env)
    app.switch_page("views/farmer.py").run()
    click(app, tx("btn_calc"))
    app.text_input(key="save_title_farmer").set_value("Tenali paddy")
    click(app, tx("btn_save"))
    assert tx("saved_ok") in texts(app, "success")
    app.switch_page("views/account.py").run()
    assert any("Tenali paddy" in e.label for e in app.expander)


def test_save_trader_comparison(dev_env):
    app = signed_in_app(dev_env, "trader")
    app.switch_page("views/trader.py").run()
    app.text_input(key="save_title_trader").set_value("Buy here sell there")
    click(app, tx("btn_save"))
    assert tx("saved_ok") in texts(app, "success")
    with sqlite3.connect(dev_env) as db:
        kind, inputs = db.execute("select kind, inputs from saved_calculations").fetchone()
    assert kind == "trader" and '"buy_market"' in inputs and '"same_market"' in inputs


def test_profile_update_and_logout(dev_env):
    app = signed_in_app(dev_env)
    form_name = next(w for w in app.text_input if w.label == tx("lbl_full_name"))
    form_name.set_value("Ravi K")
    click(app, tx("btn_update_profile"))
    assert app.session_state["pvn_profile"]["full_name"] == "Ravi K"
    assert tx("profile_saved") in texts(app, "success")
    click(app, tx("btn_logout"))
    assert "pvn_session" not in app.session_state and "pvn_profile" not in app.session_state
    app.switch_page("views/account.py").run()
    assert app.title[0].value.endswith(tx("acc_title"))               # back to the login screen


def test_preferred_market_is_used_by_the_calculator(dev_env):
    app = signed_in_app(dev_env)
    app.selectbox(key="mk_district").set_value("Guntur")
    markets = app.selectbox(key="mk_market").options
    app.selectbox(key="mk_market").set_value(markets[-1])
    click(app, tx("btn_add"))
    assert tx("mk_added") in texts(app, "success")
    app.switch_page("views/farmer.py").run()
    assert app.selectbox(key="farmer_district").value == "Guntur"
    assert app.selectbox(key="farmer_market").value == markets[-1]


def test_account_deletion_needs_last_four_digits(dev_env):
    app = signed_in_app(dev_env)
    app.text_input(key="del_digits").set_value("0000")
    click(app, tx("btn_delete_account"))
    assert tx("err_confirm_digits") in texts(app, "error")
    app.text_input(key="del_digits").set_value("3210")
    click(app, tx("btn_delete_account"))
    assert "pvn_session" not in app.session_state
    with sqlite3.connect(dev_env) as db:
        assert db.execute("select count(*) from profiles").fetchone()[0] == 0


# ---------------------------------------------------------------- trader same-market warning
@pytest.mark.parametrize("lang", ["te", "en"])
def test_same_market_warning(guest_env, lang):
    app = new_app("views/trader.py", lang)
    assert app.selectbox(key="t_buy_market").value == app.selectbox(key="t_sell_market").value
    assert tx("t_same_market", lang) in texts(app, "warning")
    other = [m for m in app.selectbox(key="t_sell_market").options if m != app.selectbox(key="t_buy_market").value]
    if not other:
        app.selectbox(key="t_sell_district").set_value(app.selectbox(key="t_sell_district").options[1]).run()
    else:
        app.selectbox(key="t_sell_market").set_value(other[0]).run()
    assert tx("t_same_market", lang) not in texts(app, "warning")


def test_branding_on_home_about_account_and_footer(guest_env):
    for page in ("views/home.py", "views/about.py", "views/account.py"):
        app = new_app(page)
        caption = " ".join(texts(app, "caption"))
        assert "Satyam Computers" in caption                           # footer on every page
    assert i18n.TEXT["app_name"]["te"] == "పంట విక్రయ నిర్ధారణ"
    assert i18n.TEXT["app_name"]["en"] == "Panta Vikraya Niradharana"
