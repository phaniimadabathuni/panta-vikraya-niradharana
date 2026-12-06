"""Panta Vikraya Niradharana redesign: Telugu-first text, language switching, and the farmer / trader / market-price pages.

Runs against the real processed data (no synthetic prices)."""
import re
import string
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

DASH = Path(__file__).resolve().parents[1] / "dashboard"
sys.path.insert(0, str(DASH))
import i18n  # noqa: E402
from src import farmer_module as fm, trader_module as tm  # noqa: E402

TELUGU = re.compile("[ఀ-౿]")
MAIN = ["views/home.py", "views/farmer.py", "views/trader.py", "views/market_prices.py", "views/about.py"]
ADVANCED = ["overview.py", "pages/2_Price_Explorer.py", "pages/3_Seasonal_Analysis.py", "pages/4_Buy_Sell_History.py",
            "pages/5_Farmer_Support.py", "pages/6_Trader_Support.py", "pages/7_Price_Forecast.py", "pages/8_Model_Performance.py"]


# ---------------------------------------------------------------- helpers
def open_page(page, lang=None, calculate=True):
    """Start the real entry point (as a user would), optionally pick a language, then open a page."""
    app = AppTest.from_file(str(DASH / "app.py"), default_timeout=120)
    if lang:
        app.session_state["lang"] = lang
    app.run()
    if page != "views/home.py":
        app.switch_page(page).run()
    if calculate and page == "views/farmer.py":
        press_calculate(app)
    assert not app.exception, [e.value for e in app.exception]
    return app


def press_calculate(app):
    next(b for b in app.button if b.label in (i18n.TEXT["btn_calc"]["te"], i18n.TEXT["btn_calc"]["en"])).click().run()


def visible_text(app):
    """Every piece of text a user reads, except the language switch itself (which must show both names)."""
    parts = []
    for kind in ("title", "header", "subheader", "markdown", "caption", "info", "warning", "error", "success", "text"):
        parts += [str(e.value) for e in getattr(app, kind)]
    parts += [m.label for m in app.metric]
    for kind in ("selectbox", "number_input", "checkbox", "button", "expander"):
        parts += [str(w.label) for w in getattr(app, kind)]
    for r in app.radio:
        if r.key != "lang":
            parts += [r.label] + [str(o) for o in r.options]
    for frame in app.dataframe:
        parts += [str(c) for c in frame.value.columns]
    return "\n".join(parts)


def metric_values(app):
    return [m.value for m in app.metric]


def number_input(app, text_key, lang):
    label = i18n.TEXT[text_key][lang]
    return next(w for w in app.number_input if w.label == label)


# ---------------------------------------------------------------- translation table
def test_every_string_exists_in_both_languages_with_same_placeholders():
    fields = lambda s: sorted(f for _, f, _, _ in string.Formatter().parse(s) if f)  # noqa: E731
    for key, entry in i18n.TEXT.items():
        assert set(entry) == set(i18n.LANGS), key
        assert entry["te"].strip() and entry["en"].strip(), key
        assert fields(entry["te"]) == fields(entry["en"]), key


def test_telugu_strings_are_telugu_and_english_strings_are_not():
    for key, entry in i18n.TEXT.items():
        assert TELUGU.search(entry["te"]), f"{key} has no Telugu text"
        assert not TELUGU.search(entry["en"]), f"{key} English text contains Telugu"


def test_indian_number_format_is_language_independent():
    assert i18n.inr(230000) == "₹2,30,000"
    assert i18n.inr(1234567.4) == "₹12,34,567"
    assert i18n.inr(999) == "₹999"
    assert i18n.inr(-2504.2) == "-₹2,504"
    assert i18n.signed_inr(1200) == "+₹1,200" and i18n.signed_inr(-50) == "-₹50"
    assert i18n.inr(float("nan")) == "–"
    assert i18n.qty(99.5) == "99.5" and i18n.qty(50.0) == "50"


def test_district_names_keep_their_official_spelling():
    df = pd.read_parquet(DASH.parent / "data" / "processed" / "paddy_clean.parquet")
    for d in df.District.unique():
        assert d in i18n.DISTRICT_TE, f"no Telugu name for {d}"
        assert i18n.district_label(d, "en") == d
        te = i18n.district_label(d, "te")
        assert te.endswith(f"({d})") and TELUGU.search(te)


def test_dates_in_both_languages():
    assert i18n.date_label("2026-07-23", "en") == "23 Jul 2026"
    assert i18n.date_label("2026-11-29", "te") == "29 నవంబర్ 2026"


# ---------------------------------------------------------------- calculation additions (src/farmer_module.py)
def test_other_waiting_costs_are_counted_and_old_results_unchanged():
    base = fm.FarmerInputs(50, 2400, 30, 15, 40, 40, 20, 20, 0.5, 0, 12)
    assert "other" not in fm.delayed(base, 2400)        # backward compatible output
    extra = fm.FarmerInputs(50, 2400, 30, 15, 40, 40, 20, 20, 0.5, 0, 12, other_later_total=1000)
    assert fm.delayed(extra, 2500)["net_revenue"] == pytest.approx(fm.delayed(base, 2500)["net_revenue"] - 1000)
    assert fm.break_even_price(extra) > fm.break_even_price(base)
    assert fm.delayed(extra, fm.break_even_price(extra))["difference_vs_sell_now"] == pytest.approx(0, abs=1e-6)


def test_waiting_cost_is_the_loss_when_price_stays_the_same():
    x = fm.FarmerInputs(50, 2400, 30, 15, 40, 40, 20, 20, 0.5, 0, 12)
    d = fm.delayed(x, 2400)
    assert fm.waiting_cost(x) == pytest.approx(d["storage"] + d["interest"] + d["quality_and_weight_loss"])
    assert fm.waiting_cost(fm.FarmerInputs(10, 2000, 0)) == 0


@pytest.mark.parametrize("kwargs,expected", [
    (dict(storage_feasible=False), "no_storage"),
    (dict(needs_cash_now=True), "needs_cash"),
    (dict(), "no_price_view"),
    (dict(expected_price=2000), "below_break_even"),
    (dict(expected_price=3000), "above_break_even"),
])
def test_situation_codes(kwargs, expected):
    x = fm.FarmerInputs(50, 2400, 30, 15)
    assert fm.situation(x, **kwargs) == expected
    assert fm.situation(fm.FarmerInputs(50, 2400, 0), 3000) == "no_wait"


# ---------------------------------------------------------------- language behaviour in the running app
def test_home_opens_in_telugu_by_default():
    app = open_page("views/home.py")
    assert app.session_state["lang"] == "te"
    assert app.radio(key="lang").value == "te"
    assert i18n.TEXT["home_intro"]["te"] in visible_text(app)


def test_switch_to_english_and_choice_survives_navigation():
    app = open_page("views/home.py")
    app.radio(key="lang").set_value("en").run()
    assert i18n.TEXT["home_intro"]["en"] in visible_text(app)
    for page in MAIN[1:]:
        app.switch_page(page).run()
        assert not app.exception
        assert app.session_state["lang"] == "en"
        assert not TELUGU.search(visible_text(app)), page
    app.radio(key="lang").set_value("te").run()
    assert TELUGU.search(app.title[0].value)


@pytest.mark.parametrize("page", MAIN)
def test_english_pages_contain_no_telugu(page):
    app = open_page(page, "en")
    text = visible_text(app)
    assert text.strip()
    assert not TELUGU.search(text), [line for line in text.splitlines() if TELUGU.search(line)][:3]


@pytest.mark.parametrize("page", MAIN)
def test_telugu_pages_use_telugu_headings_and_labels(page):
    app = open_page(page, "te")
    headings = [e.value for e in list(app.title) + list(app.subheader)]
    assert headings and all(TELUGU.search(h) for h in headings), headings
    labels = [w.label for w in list(app.selectbox) + list(app.number_input)] + [m.label for m in app.metric]
    assert all(TELUGU.search(label) for label in labels), [x for x in labels if not TELUGU.search(x)]


@pytest.mark.parametrize("page", ["views/farmer.py", "views/trader.py", "views/market_prices.py"])
def test_numbers_identical_in_both_languages(page):
    te, en = open_page(page, "te"), open_page(page, "en")
    assert metric_values(te) and metric_values(te) == metric_values(en)


def test_numbers_unchanged_when_switching_language_mid_calculation():
    app = open_page("views/farmer.py", "te")
    number_input(app, "lbl_qty", "te").set_value(80.0)    # form inputs are committed by the Calculate button
    press_calculate(app)
    before = metric_values(app)
    app.radio(key="lang").set_value("en").run()
    assert number_input(app, "lbl_qty", "en").value == 80.0
    assert metric_values(app) == before


@pytest.mark.parametrize("page", ADVANCED)
def test_advanced_pages_still_work_and_warn_in_telugu(page):
    app = open_page(page, "te")
    assert any(w.value == i18n.TEXT["adv_notice"]["te"] for w in app.warning)


# ---------------------------------------------------------------- farmer page results
def test_farmer_results_match_calculation_module():
    app = open_page("views/farmer.py", "en")
    price = next(w for w in app.number_input if w.label == i18n.TEXT["lbl_price_today"]["en"]).value
    x = fm.FarmerInputs(50.0, price, 30, 15, 40, 40, 20, 20, 0.5, 0, 12)
    values = metric_values(app)
    assert values[0] == i18n.inr(fm.immediate(x)["net_revenue"])
    assert values[1] == i18n.inr(fm.delayed(x, price)["net_revenue"])
    assert values[2] == i18n.inr(fm.break_even_price(x))
    assert values[3] == i18n.inr(fm.waiting_cost(x))
    assert values[4] == i18n.signed_inr(-fm.waiting_cost(x))
    assert any(i18n.TEXT["sit_no_price_view"]["en"].split("{")[0] in i.value for i in app.info)


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_farmer_situations_in_both_languages(lang):
    app = open_page("views/farmer.py", lang)
    app.radio(key="f_has_storage").set_value(False)
    press_calculate(app)
    assert any(w.value == i18n.TEXT["sit_no_storage"][lang] for w in app.warning)
    app.radio(key="f_has_storage").set_value(True)
    number_input(app, "lbl_expected", lang).set_value(9000.0)
    press_calculate(app)
    prefix = i18n.TEXT["sit_above"][lang].split("{")[0]
    assert any(i.value.startswith(prefix) for i in app.info)


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_farmer_error_messages_in_both_languages(lang):
    app = open_page("views/farmer.py", lang)
    number_input(app, "lbl_qty", lang).set_value(0.0)
    number_input(app, "lbl_price_today", lang).set_value(0.0)
    press_calculate(app)
    errors = [e.value for e in app.error]
    assert i18n.TEXT["err_qty"][lang] in errors and i18n.TEXT["err_price_today"][lang] in errors
    assert not app.metric                 # no result is shown from invalid input


# ---------------------------------------------------------------- trader page results
def test_trader_results_match_calculation_module():
    app = open_page("views/trader.py", "en")
    pp = number_input(app, "lbl_purchase", "en").value
    sp = number_input(app, "lbl_sell", "en").value
    x = tm.TraderInputs(100.0, pp, sp, 7, 15, 40, 20, 0, 0, 0.5, 12)
    r = tm.evaluate(x)
    values = metric_values(app)
    assert values[:4] == [i18n.inr(r["purchase_value"]), i18n.inr(r["total_expenses"]), i18n.inr(r["sales_revenue"]),
                          i18n.inr(r["break_even_sell_price"])]
    assert values[4] == i18n.signed_inr(r["net_profit"]) and values[5] == i18n.signed_inr(r["net_profit"] / 100)


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_trader_profit_is_only_called_profit_after_costs_confirmed(lang):
    app = open_page("views/trader.py", lang)
    pp = number_input(app, "lbl_purchase", lang).value
    number_input(app, "lbl_sell", lang).set_value(pp + 500).run()
    labels = [m.label for m in app.metric]
    assert i18n.TEXT["m_unconfirmed"][lang] in labels and i18n.TEXT["m_profit"][lang] not in labels
    assert any(w.value == i18n.TEXT["t_msg_unconfirmed"][lang] for w in app.warning)
    app.checkbox(key="t_confirm").check().run()
    assert i18n.TEXT["m_profit"][lang] in [m.label for m in app.metric]
    assert any(s.value == i18n.TEXT["t_msg_profit"][lang] for s in app.success)


@pytest.mark.parametrize("lang", i18n.LANGS)
def test_trader_loss_and_errors_in_both_languages(lang):
    app = open_page("views/trader.py", lang)
    number_input(app, "lbl_t_transport", lang).set_value(5000.0).run()
    assert any(e.value == i18n.TEXT["t_msg_loss"][lang] for e in app.error)
    assert i18n.TEXT["m_loss"][lang] in [m.label for m in app.metric]
    number_input(app, "lbl_purchase", lang).set_value(0.0).run()
    assert i18n.TEXT["err_purchase"][lang] in [e.value for e in app.error]
    assert not app.metric


# ---------------------------------------------------------------- market prices
@pytest.mark.parametrize("lang", i18n.LANGS)
def test_market_prices_show_real_data_and_date_range(lang):
    app = open_page("views/market_prices.py", lang)
    df = pd.read_parquet(DASH.parent / "data" / "processed" / "paddy_clean.parquet")
    district = app.selectbox(key="prices_district").value
    market = app.selectbox(key="prices_market").value
    variety = app.selectbox(key="prices_variety").value
    rows = df[(df.District == district) & (df.Market == market) & (df.Variety == variety)]
    assert i18n.inr(rows.Max_Price.max()) in metric_values(app) or len(rows.Grade.unique()) > 1
    banner = i18n.TEXT["data_range"][lang].format(start=i18n.date_label("2026-07-23", lang), end=i18n.date_label("2026-11-29", lang))
    assert banner in [i.value for i in app.info]
    assert len(app.dataframe) >= 1      # market comparison table (or recent records)
