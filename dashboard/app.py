"""Panta Vikraya Niradharana (పంట విక్రయ నిర్ధారణ) entry point.   Run: streamlit run dashboard/app.py

Main pages (Telugu by default, English on request): Home, Farmer, Trader, Market Prices, About & Data Sources,
plus optional Login / My account. The original analysis pages are kept, unchanged, in a collapsed
"Advanced analysis" menu. Developed by Satyam Computers.
"""
import streamlit as st

st.set_page_config(page_title="పంట విక్రయ నిర్ధారణ | Panta Vikraya Niradharana", page_icon="🌾", layout="centered")

import ui  # noqa: E402  (after set_page_config)
import account_ui  # noqa: E402

ui.style()
ui.language_switch()

MAIN = [("views/home.py", "nav_home", "home", "🏠"), ("views/farmer.py", "nav_farmer", "farmer", "👨‍🌾"),
        ("views/trader.py", "nav_trader", "trader", "🚚"), ("views/market_prices.py", "nav_prices", "market-prices", "📊"),
        ("views/about.py", "nav_about", "about", "ℹ️")]
ADVANCED = [("overview.py", "adv_overview", "advanced-overview"), ("pages/2_Price_Explorer.py", "adv_explorer", "advanced-prices"),
            ("pages/3_Seasonal_Analysis.py", "adv_seasonal", "advanced-seasonal"),
            ("pages/4_Buy_Sell_History.py", "adv_buysell", "advanced-buy-sell"),
            ("pages/5_Farmer_Support.py", "adv_farmer", "advanced-farmer"), ("pages/6_Trader_Support.py", "adv_trader", "advanced-trader"),
            ("pages/7_Price_Forecast.py", "adv_forecast", "advanced-forecast"),
            ("pages/8_Model_Performance.py", "adv_models", "advanced-models")]

main = [st.Page(path, title=ui.t(key), url_path=url, icon=icon, default=url == "home") for path, key, url, icon in MAIN]
# One account page: "Login / Register" for guests, "My account" once signed in (views/account.py decides).
signed_in = account_ui.is_logged_in() and account_ui.profile() is not None
account_page = st.Page("views/account.py", title=ui.t("nav_dashboard" if signed_in else "nav_login"), url_path="account",
                       icon="👤" if signed_in else "🔐")
advanced = [st.Page(path, title=ui.t(key), url_path=url) for path, key, url in ADVANCED]

# Top menu: the five main pages and the account link are always visible; "Advanced analysis" is a collapsed
# drop-down. On narrow (phone) screens Streamlit folds the same menu into the side drawer.
page = st.navigation({"": main + [account_page], ui.t("nav_section_advanced"): advanced}, position="top")
st.set_page_config(page_title=f"{page.title} | {ui.t('app_name')}")
if page.url_path.startswith("advanced"):
    st.warning(ui.t("adv_notice"), icon="🔬")
try:
    page.run()
except ui.PageStop:          # a main page finished early (e.g. waiting for input); still draw the footer
    pass
account_ui.footer()
