import plotly.express as px
import streamlit as st
from common import YLABEL, data, download, line, setup, summary
from src import seasonal_analysis as sa

setup("Seasonal Analysis")
status = summary()["seasonality"]
(st.success if status["sufficient"] else st.error)(status["message"])
df = data()
variety = st.selectbox("Variety label", df.Variety.value_counts().index)
districts = st.selectbox("District", ["All"] + sorted(df[df.Variety == variety].District.unique()))
d = df[df.Variety == variety]
if districts != "All":
    d = d[d.District == districts]
grid = d.pivot_table(index=d.Date.dt.year, columns=d.Date.dt.month, values="Modal_Price", aggfunc="median").reindex(columns=range(1, 13))
fig = px.imshow(grid, text_auto=".0f", color_continuous_scale="YlGn", aspect="auto",
                labels=dict(x="Month", y="Year", color=YLABEL), title="Median modal price (blank = no data)")
fig.update_yaxes(type="category")
st.plotly_chart(fig, width="stretch")
monthly = sa.monthly_table(d)
monthly["Year"] = monthly.Year.astype(str)
line(monthly, "Month", "median", "Year-wise comparison of monthly medians", color="Year")
st.dataframe(monthly, hide_index=True, width="stretch")
download(monthly, "monthly_table.csv")
roll = sa.rolling_stats(sa.daily_median(d)).rename_axis("Date").reset_index()
line(roll, "Date", ["price", "moving_average"], "Daily median and 14-day moving average")
st.subheader("Same-market change between months")
st.write("This compares each market only with itself, so it is not distorted by which markets reported.")
st.dataframe(sa.matched_market_change(df, variety), hide_index=True)
if sa.decompose(sa.daily_median(d)) is None:
    st.info("Seasonal decomposition needs 36 months of data.")
else:
    parts = sa.decompose(sa.daily_median(d))
    st.line_chart({"trend": parts.trend, "seasonal": parts.seasonal})
real = sa.real_prices(d)
if real.Real_Modal_Price.notna().any():
    r = real.groupby(real.Date.dt.year).Real_Modal_Price.mean()
    st.subheader("Inflation-adjusted yearly average (latest CPI year rupees)")
    st.line_chart(r)
else:
    st.info("Inflation-adjusted prices are not shown: the annual CPI file ends in 2025 and no loaded record is that old.")
