import pandas as pd
import streamlit as st
from common import data, download, line, setup

setup("Historical Price Explorer")
df = data()
c = st.columns(4)
dates = c[0].date_input("Date range", (df.Date.min().date(), df.Date.max().date()), df.Date.min().date(), df.Date.max().date())
variety = c[1].selectbox("Variety label", df.Variety.value_counts().index)
d = df[df.Variety == variety]
districts = c[2].multiselect("Districts (empty = all)", sorted(d.District.unique()))
if districts:
    d = d[d.District.isin(districts)]
markets = c[3].multiselect("Markets (empty = all)", sorted(d.Market.unique()))
if markets:
    d = d[d.Market.isin(markets)]
if len(dates) == 2:
    d = d[d.Date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if d.empty:
    st.warning("No records match these filters.")
    st.stop()
daily = d.groupby("Date")[["Min_Price", "Modal_Price", "Max_Price"]].median().reset_index()
line(daily, "Date", ["Min_Price", "Modal_Price", "Max_Price"], "Daily: median across selected markets")
st.caption("When different markets report on different days, this line can move even if no market changed its price.")
monthly = d.groupby(d.Date.dt.strftime("%Y-%m").rename("Month")).Modal_Price.agg(["mean", "median", "min", "max", "count"]).round(0).reset_index()
line(monthly, "Month", ["mean", "median"], "Monthly average and median (first/last months may be partial)")
st.dataframe(monthly, hide_index=True, width="stretch")
st.subheader("Markets in this selection")
table = d.groupby(["District", "Market", "Grade"]).Modal_Price.agg(["median", "min", "max", "std", "count"]).round(1).reset_index().sort_values("count", ascending=False)
st.dataframe(table, hide_index=True, width="stretch")
download(d, "filtered_prices.csv", "Download filtered records")
