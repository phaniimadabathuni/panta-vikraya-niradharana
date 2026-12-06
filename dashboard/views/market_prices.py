"""Market prices: real recorded prices for one district / market / variety, plus a like-for-like market comparison."""
import pandas as pd
import streamlit as st
import ui
from ui import money, t
from src import trader_module as tm

st.title("📊 " + t("mp_title"))
st.write(t("mp_intro"))
ui.data_range_note()
df = ui.data()

with st.container(border=True):
    choice, series = ui.choose_series(df, "prices")
if series.empty:
    st.error(t("err_no_data"))
    ui.stop()
st.success(t("mp_selection_range", start=ui.day(series.Date.min()), end=ui.day(series.Date.max()), n=len(series)), icon="📅")
ui.series_warnings(choice, series, df)

last = series.iloc[-1]
st.subheader(t("mp_latest", date=ui.day(last.Date)))
c = st.columns(3)
c[0].metric(t("m_min"), money(last.Min_Price), border=True)
c[1].metric(t("m_modal"), money(last.Modal_Price), border=True, help=t("help_modal"))
c[2].metric(t("m_max"), money(last.Max_Price), border=True)

st.subheader(t("mp_period"))
c = st.columns(3)
c[0].metric(t("m_lowest"), money(series.Min_Price.min()), border=True)
c[1].metric(t("m_avg_modal"), money(series.Modal_Price.mean()), border=True)
c[2].metric(t("m_highest"), money(series.Max_Price.max()), border=True)

names = {"Min_Price": t("col_min"), "Modal_Price": t("col_modal"), "Max_Price": t("col_max")}
st.markdown(f"**{t('mp_chart')}**")
chart = series.set_index("Date")[list(names)].rename(columns=names)
st.line_chart(chart, color=["#b7791f", "#2f6b3f", "#6b4f2f"], height=280)

with st.expander(t("mp_recent")):
    recent = series.tail(15).iloc[::-1]
    table = pd.DataFrame({t("col_date"): recent.Date.map(ui.day)}).assign(
        **{names[k]: recent[k].map(money).values for k in names})
    st.dataframe(table, hide_index=True, width="stretch")

st.subheader(t("mp_compare"))
st.caption(t("mp_compare_note"))
others = tm.latest_by_market(df, choice["Variety"], choice["Grade"])
if others.empty:
    st.info(t("mp_compare_none"))
else:
    mine = (others.District == choice["District"]) & (others.Market == choice["Market"])
    table = pd.DataFrame({
        t("lbl_district"): others.District.map(ui.district_name),
        t("lbl_market"): others.Market + mine.map({True: f"  ★ {t('mp_your_market')}", False: ""}),
        t("col_modal"): others.Modal_Price.map(money),
        t("col_date"): others.Date.map(ui.day),
        t("col_age"): others.Age_Days.astype(int),
    })
    st.dataframe(table, hide_index=True, width="stretch")
ui.disclaimer()
