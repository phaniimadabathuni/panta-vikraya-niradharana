import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from common import config, data, download, output, pick_series, range_warning, setup

setup("Price Forecast")
st.warning("Forecasts are estimates, not guaranteed prices.")
elig = output("forecast_eligibility.csv")
fc = output("forecast_forecasts.csv", ["origin_date", "target_date"])
for r in elig[~elig.eligible].itertuples():
    st.caption(f"{r.horizon_days}-day forecast withheld: {r.reason}.")
if fc.empty:
    st.error("No horizon can be evaluated reliably with the loaded data.")
    st.stop()
df = data()
available = df.merge(fc[config.SERIES].drop_duplicates(), on=config.SERIES)
choice, s = pick_series(available, "fc")
rows = fc[(fc[config.SERIES] == pd.Series(choice)).all(axis=1)].sort_values("horizon")
pred = output("forecast_predictions.csv", ["Date", "target_date"])
selected = output("forecast_selected.csv").set_index("horizon")
horizon = st.radio("Days ahead", rows.horizon.tolist(), horizontal=True)
row = rows[rows.horizon == horizon].iloc[0]
m = st.columns(3)
m[0].metric(f"Last price ({row.origin_date:%d %b})", f"₹{row.origin_price:,.0f}")
m[1].metric(f"Estimate for about {row.target_date:%d %b}", f"₹{row.forecast:,.0f}")
m[2].metric("Approximate 80% range", f"₹{row.lower_80:,.0f} – ₹{row.upper_80:,.0f}")
if row.model == "Last value":
    st.info("Method used: **last observed price**. No more complex method was clearly better in testing, "
            "so the app does not claim to know whether the price will rise or fall.")
if not row.passed_safety_check:
    st.error("**Do not rely on this forecast.** On unseen test data it did worse than assuming no change, "
             "or its range missed too often. It is shown only for transparency.")
range_warning(row)
st.caption(f"Reliability: {selected.reliability[horizon]}. In testing, the range contained the actual price "
           f"{selected.test_interval_coverage_pct[horizon]}% of the time across all series (not for this market alone).")
hist = pred[(pred[config.SERIES] == pd.Series(choice)).all(axis=1) & (pred.horizon == horizon) & (pred.split == "test")]
fig = go.Figure()
fig.add_scatter(x=s.Date, y=s.Modal_Price, name="Actual price", mode="lines+markers", line_color="#2f6b3f")
if len(hist):
    fig.add_scatter(x=hist.target_date, y=hist[row.model], name="Past test predictions", mode="markers", marker=dict(color="#b7791f", symbol="x", size=8))
fig.add_scatter(x=[row.target_date], y=[row.forecast], name="Forecast", mode="markers", marker=dict(color="#a23e48", size=11),
                error_y=dict(type="data", symmetric=False, array=[max(row.upper_80 - row.forecast, 0)], arrayminus=[max(row.forecast - row.lower_80, 0)]))
fig.update_layout(title="Actual, past test predictions and forecast", yaxis_title="Rs per quintal")
st.plotly_chart(fig, width="stretch")
download(fc, "forecasts.csv", "Download all forecasts")
