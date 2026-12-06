"""Panta Vikraya Niradharana home page: two big choices (Farmer, Trader) and two smaller ones."""
import streamlit as st
import ui
from ui import t

import account_ui
ui.brand_header(compact=False)
account_ui.flash()
st.write(t("home_intro"))

st.subheader(t("home_choose"))
left, right = st.columns(2)
for col, path, icon, name, desc in [(left, "views/farmer.py", "👨‍🌾", "nav_farmer", "home_farmer_desc"),
                                    (right, "views/trader.py", "🚚", "nav_trader", "home_trader_desc")]:
    with col.container(border=True):
        st.html(f'<p class="pm-big">{icon} {t(name)}</p><p class="pm-sub">{t(desc)}</p>')
        st.page_link(path, label=t("home_start"), width="stretch")

st.subheader(t("home_more"))
left, right = st.columns(2)
for col, path, icon, name, desc in [(left, "views/market_prices.py", "📊", "nav_prices", "home_prices_desc"),
                                    (right, "views/about.py", "ℹ️", "nav_about", "home_about_desc")]:
    with col.container(border=True):
        st.page_link(path, label=t(name), icon=icon, width="stretch")
        st.caption(t(desc))

ui.data_range_note()
ui.disclaimer()
