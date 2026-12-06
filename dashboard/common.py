"""Shared helpers for all dashboard pages."""
import json
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config, preprocessing  # noqa: E402

COLOURS = ["#2f6b3f", "#b7791f", "#6b4f2f", "#3b6ea5", "#a23e48", "#6d597a", "#4d908e", "#bc6c25"]
px.defaults.color_discrete_sequence = COLOURS
YLABEL = "Rs per quintal"


def setup(title):
    st.set_page_config(page_title=f"{title} | Panta Vikraya Niradharana", page_icon="🌾", layout="wide")
    st.title(title)
    s = summary()
    st.caption(f"Data loaded: {s['first_date']} to {s['last_date']} ({s['records']:,} records). "
               "Prices are daily modal prices in Rs per quintal (100 kg). Source: AGMARKNET via data.gov.in, public mirrors. "
               "This is not live data.")


@st.cache_data
def _read(path, mtime):
    path = Path(path)
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    if path.suffix == ".json":
        return json.loads(path.read_text())
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def read(path):
    if not path.exists():
        st.error(f"Missing {path.name}. Run `python run_pipeline.py` first.")
        st.stop()
    return _read(str(path), path.stat().st_mtime)


def summary():
    return read(config.PROCESSED / "summary.json")


def data():
    return preprocessing.usable(read(config.PROCESSED / "paddy_clean.parquet"))


def output(name, dates=()):
    t = read(config.PREDICTIONS / name).copy()
    for c in dates:
        if c in t:
            t[c] = pd.to_datetime(t[c])
    return t


def download(frame, name, label="Download CSV"):
    st.download_button(label, frame.to_csv(index=False).encode(), name, "text/csv", key=name)


def pick_series(df, key, container=st):
    """District -> market -> variety -> grade, offering only combinations that exist."""
    cols = container.columns(4)
    choice, d = {}, df
    for col, name in zip(cols, config.SERIES):
        options = d[name].value_counts().index.tolist()
        choice[name] = col.selectbox(name, options, key=f"{key}_{name}")
        d = d[d[name] == choice[name]]
    return choice, d.sort_values("Date")


def line(frame, x, y, title, **kw):
    fig = px.line(frame, x=x, y=y, title=title, markers=True, **kw)
    fig.update_layout(yaxis_title=YLABEL, legend_title_text="")
    st.plotly_chart(fig, width="stretch")


def generic_label_warning(variety):
    if variety in {"Paddy", "Common", "Other", "Unspecified"}:
        st.warning(f"'{variety}' is a general label that can mix different kinds and qualities of paddy. "
                   "A large price gap between markets may not be a real opportunity.")


def range_warning(row):
    """Say plainly how the forecast range performed for this variety."""
    if pd.isna(row.variety_test_coverage_pct):
        st.warning("Too few past tests for this variety to say how reliable the range is. Prices CAN fall below it.")
    else:
        st.warning(f"For this variety (all markets), the range held the actual price in {row.variety_test_coverage_pct:.0f}% of "
                   f"{row.variety_test_rows:.0f} past tests, and the price fell in {row.variety_price_fell_pct:.0f}%. "
                   "A lower limit equal to today's price does NOT mean the price cannot fall.")


def freshness(series_frame, df):
    age = (df.Date.max() - series_frame.Date.max()).days
    last = series_frame.iloc[-1]
    msg = f"Latest record for this choice: Rs {last.Modal_Price:,.0f} on {last.Date:%d %b %Y}."
    if age > 7:
        st.warning(msg + f" It is {age} days older than the newest data. Check today's price.")
    else:
        st.info(msg + " Check today's price at your market before deciding.")
    if len(series_frame) < config.SETTINGS["min_obs_per_series"]:
        st.warning(f"Only {len(series_frame)} records for this choice. Treat any pattern with great caution.")
    return float(last.Modal_Price)
