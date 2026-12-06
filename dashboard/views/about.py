"""About and data sources: what the app does, where the numbers come from, and why it does not forecast."""
import pandas as pd
import streamlit as st
import ui
from ui import money, t

ui.brand_header()
st.title("ℹ️ " + t("ab_title"))
st.write(t("ab_what"))
s = ui.summary()

st.subheader(t("ab_data_h"))
ui.lines([t("ab_data_1"), t("ab_data_2"),
          t("ab_data_3", records=f"{s['records']:,}", districts=s["districts"], markets=s["markets"],
            start=ui.day(s["first_date"]), end=ui.day(s["last_date"])),
          t("ab_data_4"), t("ab_data_5")])

st.subheader(t("ab_fc_h"))
facts = [t("ab_fc_1")]
selected_path = ui.config.PREDICTIONS / "forecast_selected.csv"
if selected_path.exists():
    sel = pd.read_csv(selected_path).set_index("horizon")
    if {7, 15} <= set(sel.index):
        facts.append(t("ab_fc_2", mae7=money(sel.test_MAE_last_value[7]), mae15=money(sel.test_MAE_last_value[15])))
facts.append(t("ab_fc_3"))
ui.lines(facts)

st.subheader(t("ab_msp_h"))
st.caption(t("ab_msp_note"))
msp_path = ui.config.EXTERNAL / "msp_paddy.csv"
if msp_path.exists():
    msp = pd.read_csv(msp_path).iloc[::-1]
    st.dataframe(pd.DataFrame({t("col_season"): msp.marketing_year, t("col_common"): msp.msp_common.map(money),
                               t("col_grade_a"): msp.msp_grade_a.map(money), t("col_source"): msp.source_url}),
                 hide_index=True, width="stretch", column_config={t("col_source"): st.column_config.LinkColumn()})

st.subheader(t("ab_links_h"))
ui.lines(["[AGMARKNET](https://agmarknet.gov.in/)",
          "[data.gov.in](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi)",
          "[herrrickshaw/agri-commodity-tracker](https://github.com/herrrickshaw/agri-commodity-tracker)",
          "[yadulsthiray99/aajkamandi](https://github.com/yadulsthiray99/aajkamandi)",
          "[vivekg7/mandi](https://github.com/vivekg7/mandi)"])

st.subheader(t("ab_privacy_h"))
ui.lines([t("ab_accounts"), t("privacy_1"), t("privacy_2"), t("privacy_3"), t("privacy_4")])

st.subheader(t("ab_dev_h"))
st.write(t("ab_developed"))

st.subheader(t("ab_lang_h"))
st.write(t("ab_lang"))
ui.disclaimer()
