"""Shared helpers for the Panta Vikraya Niradharana pages (Home, Farmer, Trader, Market Prices, About).

The analysis pages in dashboard/pages/ keep using common.py unchanged.
"""
import pandas as pd
import streamlit as st

import i18n
from common import config, data, summary  # noqa: F401  (re-exported for the views)

# Varieties that are general labels rather than a specific kind of paddy.
GENERIC_VARIETIES = {"Paddy", "Common", "Other", "Unspecified"}

CSS = """
<style>
@font-face {font-family: 'PaddyTelugu'; font-weight: 400; font-display: swap;
  src: url('app/static/fonts/noto-sans-telugu-telugu-400-normal.woff2') format('woff2'); unicode-range: U+0C00-0C7F, U+200C-200D, U+25CC;}
@font-face {font-family: 'PaddyTelugu'; font-weight: 700; font-display: swap;
  src: url('app/static/fonts/noto-sans-telugu-telugu-700-normal.woff2') format('woff2'); unicode-range: U+0C00-0C7F, U+200C-200D, U+25CC;}
:root {--pm-green: #2f6b3f; --pm-soil: #6b4f2f; --pm-paper: #fbf8ef;}
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp button, .stApp input,
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"], .stApp [data-testid="stCaptionContainer"],
.stApp [data-baseweb="select"], .stApp [data-testid="stPageLink"] a span, .stApp table {
  font-family: 'PaddyTelugu', 'Noto Sans Telugu', 'Source Sans Pro', 'Source Sans 3', sans-serif;}
.stApp p, .stApp li, .stApp label p {font-size: 1.08rem; line-height: 1.65;}
.stApp h1 {font-size: 2.1rem; color: var(--pm-green); line-height: 1.35;}
.stApp h3 {font-size: 1.3rem; color: var(--pm-soil); line-height: 1.5; margin-top: .6rem;}
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] * {font-size: 1.8rem !important; font-weight: 700; color: #222;}
.stApp [data-testid="stMetricLabel"] p {font-size: 1rem; white-space: normal;}
.stApp [data-testid="stMetric"] {background: var(--pm-paper);}
.stApp [data-testid="stPageLink"] a {padding: .55rem .4rem;}
.stApp [data-testid="stPageLink"] a span {font-size: 1.15rem; font-weight: 600;}
.stApp input, .stApp [data-baseweb="select"] > div {font-size: 1.1rem !important; min-height: 2.8rem;}
.stApp [data-testid="stFormSubmitButton"] button {min-height: 3.2rem;}
.stApp [data-testid="stFormSubmitButton"] button p {font-size: 1.25rem; font-weight: 700;}
.pm-hero {background: linear-gradient(135deg, #2f6b3f 0%, #4f8a3c 60%, #b7951f 140%); color: #fff;
  border-radius: 14px; padding: 1.3rem 1.4rem 1.1rem; margin-bottom: .8rem;}
.pm-hero h1 {color: #fff !important; margin: 0; padding: 0; font-size: 2.4rem;}
.pm-hero p {color: #f3f1e7 !important; margin: .2rem 0 0; font-size: 1.15rem;}
.pm-hero .pm-dev {font-size: .95rem; opacity: .9; margin-top: .5rem;}
.pm-brand {border-left: 4px solid var(--pm-green); padding: .35rem .8rem; margin-bottom: .6rem; color: #444; font-size: .98rem;}
.pm-brand span {font-size: .9rem; color: #666;}
.pm-verdict {border-radius: 14px; padding: 1rem 1.2rem; margin: .4rem 0 .8rem; border: 2px solid;}
.pm-verdict small {display: block; font-size: .95rem; opacity: .85;}
.pm-verdict b {display: block; font-size: 1.6rem; line-height: 1.4;}
.pm-verdict.good {background: #eef6ee; border-color: #2f6b3f; color: #1f4a2b;}
.pm-verdict.warn {background: #fff6e5; border-color: #b7791f; color: #6b4a12;}
.pm-verdict.bad {background: #fdecec; border-color: #b42318; color: #7a1a12;}
.pm-verdict.neutral {background: #eef2f8; border-color: #3b5b8c; color: #23395d;}
.pm-big {font-size: 1.55rem; font-weight: 700; color: var(--pm-green); margin: 0;}
.pm-sub {color: #555; margin: 0 0 .3rem;}
@media (max-width: 640px) {.pm-hero h1 {font-size: 2rem;} .stApp h1 {font-size: 1.7rem;}}
</style>
"""


def lang() -> str:
    """Current language. Telugu unless the user picked English in this session (or ?lang=en in the link)."""
    if "lang" not in st.session_state:
        requested = st.query_params.get("lang", i18n.DEFAULT_LANG)
        st.session_state["lang"] = requested if requested in i18n.LANGS else i18n.DEFAULT_LANG
    value = st.session_state["lang"]
    return value if value in i18n.LANGS else i18n.DEFAULT_LANG


def t(key: str, **values) -> str:
    return i18n.text(key, lang(), **values)


def style():
    st.html(CSS)


class PageStop(Exception):
    """Raised by stop(): ends a main page early but, unlike st.stop(), lets app.py still draw the footer."""


def stop():
    raise PageStop()


def set_language(value):
    """Change language from inside a page (e.g. after login). Streamlit forbids changing a widget's key once the
    widget is drawn, so the change is queued and applied by language_switch() at the start of the next run."""
    if value in i18n.LANGS:
        st.session_state["lang_pending"] = value


def language_switch():
    """'తెలుగు | English' switch. The value lives in st.session_state['lang'], which survives page changes."""
    pending = st.session_state.pop("lang_pending", None)
    if pending in i18n.LANGS:
        st.session_state["lang"] = pending
    lang()  # make sure the state exists before the widget reads it
    _, right = st.columns([3, 2])
    right.radio(i18n.text("lang_label", lang()), i18n.LANGS, key="lang", horizontal=True,
                format_func=i18n.LANG_NAMES.get, label_visibility="collapsed")
    st.query_params["lang"] = st.session_state["lang"]   # keeps the choice on reload and in shared links


def money(amount):
    return i18n.inr(amount)


def signed(amount):
    return i18n.signed_inr(amount)


def day(value):
    return i18n.date_label(value, lang())


def district_name(name):
    return i18n.district_label(name, lang())


def district_format():
    """format_func with the language fixed now (Streamlit may call it later, outside this script run)."""
    current = lang()
    return lambda name: i18n.district_label(name, current)


def yes_no_format():
    yes, no = t("yes"), t("no")
    return lambda value: yes if value else no


def data_range_note():
    s = summary()
    st.info(t("data_range", start=day(s["first_date"]), end=day(s["last_date"])), icon="📅")


def disclaimer():
    st.caption("⚠️ " + t("disclaimer"))


def step(title):
    st.subheader(title, divider="green")


def choose_series(df, key, container=st):
    """District -> market -> variety (-> grade only when there is a real choice). Data values are never translated."""
    apply_preferred_market(key, ("any", "sell", "buy"))
    d = df
    district = container.selectbox(t("lbl_district"), sorted(d.District.unique()), key=f"{key}_district",
                                   format_func=district_format())
    d = d[d.District == district]
    market = container.selectbox(t("lbl_market"), sorted(d.Market.unique()), key=f"{key}_market")
    d = d[d.Market == market]
    variety = container.selectbox(t("lbl_variety"), d.Variety.value_counts().index.tolist(), key=f"{key}_variety")
    d = d[d.Variety == variety]
    grades = d.Grade.value_counts().index.tolist()
    grade = container.selectbox(t("lbl_grade"), grades, key=f"{key}_grade") if len(grades) > 1 else grades[0]
    d = d[d.Grade == grade]
    return {"District": district, "Market": market, "Variety": variety, "Grade": grade}, d.sort_values("Date")


def series_warnings(choice, series, df):
    if choice["Variety"] in GENERIC_VARIETIES:
        st.warning(t("generic_variety", variety=choice["Variety"]))
    if len(series) < config.SETTINGS["min_obs_per_series"]:
        st.caption(t("few_records", n=len(series)))
    age = (df.Date.max() - series.Date.max()).days
    if age > 7:
        st.warning(t("stale_record", days=age))


def latest_msp():
    """Latest MSP row from data/external/msp_paddy.csv (values seen in official releases or, for 2026-27, a news report)."""
    path = config.EXTERNAL / "msp_paddy.csv"
    if not path.exists():
        return None
    table = pd.read_csv(path)
    return table.iloc[-1] if len(table) else None


def brand_header(compact=True):
    """App name in both scripts' brand form, tagline and 'Developed by Satyam Computers'."""
    if compact:
        st.html(f'<div class="pm-brand"><b>🌾 {t("app_name")}</b> · {t("app_subtitle")}<br>'
                f'<span>{t("developed_by")}</span></div>')
    else:
        st.html(f'<div class="pm-hero"><h1>🌾 {t("app_name")}</h1><p>{t("app_subtitle")}</p>'
                f'<p class="pm-dev">{t("developed_by")}</p></div>')


def apply_preferred_market(key, roles):
    """Signed-in users: pre-select their saved market the first time a page's selectors appear."""
    if f"{key}_district" in st.session_state:
        return
    import account_ui          # local import: account_ui imports this module
    pref = account_ui.preferred_market(roles)
    if not pref:
        return
    df = data()
    district, market = pref
    if ((df.District == district) & (df.Market == market)).any():
        st.session_state[f"{key}_district"] = district
        st.session_state[f"{key}_market"] = market


def lines(items):
    st.markdown("\n".join(f"- {item}" for item in items))
