import plotly.express as px
import streamlit as st
from common import data, download, output, setup

setup("Model Performance")
st.markdown("**MAE**: average size of the error in rupees. **RMSE**: like MAE but punishes big misses. "
            "**MAPE**: average error as a percentage. Lower is better. A method is useful only if it beats "
            "**Last value** (assume no change).")
metrics = output("forecast_metrics.csv")
if metrics.empty:
    st.error("No horizon was evaluable.")
    st.stop()
st.subheader("Selection (made on validation data; test shown afterwards)")
st.dataframe(output("forecast_selected.csv"), hide_index=True, width="stretch")
h = st.radio("Days ahead", sorted(metrics.horizon.unique()), horizontal=True)
split = st.radio("Period", ["validation", "test"], index=1, horizontal=True)
t = metrics[(metrics.horizon == h) & (metrics.split == split)]
st.dataframe(t.round(3), hide_index=True, width="stretch")
for name in ["MAE", "RMSE", "MAPE_pct"]:
    st.plotly_chart(px.bar(t.dropna(subset=[name]).sort_values(name), x=name, y="model", orientation="h", title=name), width="stretch")
download(metrics, "model_metrics.csv")
sub = output("forecast_stat_subset.csv")
if len(sub):
    st.subheader("Including ARIMA, SARIMA and exponential smoothing (same smaller set of series)")
    st.dataframe(sub[(sub.horizon == h) & (sub.split == split)].round(3), hide_index=True, width="stretch")
pred = output("forecast_predictions.csv", ["Date", "target_date"])
p = pred[(pred.horizon == h) & (pred.split == split)]
model = st.selectbox("Actual vs predicted for", [m for m in t.dropna(subset=["MAE"]).model])
fig = px.scatter(p, x="actual", y=model, opacity=0.4, title="Actual vs predicted (perfect predictions lie on the line)",
                 hover_data=["Market", "Variety", "target_date"])
low, high = p.actual.min(), p.actual.max()
fig.add_shape(type="line", x0=low, y0=low, x1=high, y1=high, line=dict(dash="dash"))
st.plotly_chart(fig, width="stretch")
groups = output("forecast_by_group.csv")
if len(groups):
    st.subheader("Test error by variety and market")
    st.dataframe(groups[groups.horizon == h].round(2), hide_index=True, width="stretch")
