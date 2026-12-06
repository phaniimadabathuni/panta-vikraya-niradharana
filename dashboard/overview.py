"""Page 1: Project overview.   Shown by dashboard/app.py"""
import streamlit as st
from common import config, setup, summary

setup("Andhra Pradesh Paddy Price Intelligence")
st.markdown("Explore paddy market prices and work out whether **selling now or later**, or **buying and reselling**, "
            "covers your costs. Choose a page from the left menu.")
s = summary()
for col, (label, key) in zip(st.columns(5), [("Records", "records"), ("Districts", "districts"), ("Markets", "markets"),
                                           ("Variety labels", "varieties"), ("Trading dates", "trading_dates")]):
    col.metric(label, f"{s[key]:,}")
if s["years"] < config.SETTINGS["seasonality_min_years"]:
    st.warning("**Limited history.** The goal was 2006-2025, but only the dates shown above are loaded. "
               "The app cannot tell you which month is usually best to sell. See the README to add long history.")
st.subheader("Key findings")
path = config.REPORTS / "key_findings.md"
st.markdown(path.read_text().replace("# Key findings", "") if path.exists() else "Run the pipeline first.")
st.subheader("Download reports")
for report in sorted(config.REPORTS.glob("*.md")):
    st.download_button(report.stem.replace("_", " ").title(), report.read_bytes(), report.name, key=report.name)
