import pandas as pd
import streamlit as st
from common import config, data, download, freshness, generic_label_warning, line, output, pick_series, range_warning, setup
from src import farmer_module as fm, trader_module as tm

setup("Farmer: Sell Now or Later?")
df = data()
choice, s = pick_series(df, "farm")
latest = freshness(s, df)
generic_label_warning(choice["Variety"])
line(s, "Date", "Modal_Price", "Price history at your market")
ill = config.SETTINGS["illustrative_costs"]
key = "|".join(choice.values())
st.subheader("1. Your harvest")
c = st.columns(3)
qty = c[0].number_input("Quantity (quintals)", 1.0, value=50.0)
price = c[1].number_input("Price offered to you today (₹/quintal)", 100.0, value=latest, key=f"price{key}")
days = c[2].number_input("Days you plan to store", 0, 365, 15)
st.subheader("2. Your costs (₹ per quintal)")
st.caption("The filled-in numbers are only examples. Replace them with your own.")
c = st.columns(4)
storage = c[0].number_input("Storage per month", 0.0, value=float(ill["storage_per_qtl_month"]))
t_now = c[1].number_input("Transport if sold now", 0.0, value=float(ill["transport_per_qtl"]))
t_later = c[2].number_input("Transport if sold later", 0.0, value=float(ill["transport_per_qtl"]))
h_now = c[3].number_input("Handling if sold now", 0.0, value=float(ill["handling_per_qtl"]))
c = st.columns(4)
h_later = c[0].number_input("Handling if sold later", 0.0, value=float(ill["handling_per_qtl"]))
loss = c[1].number_input("Weight/moisture loss % per month", 0.0, 20.0, float(ill["weight_loss_pct_month"]))
quality = c[2].number_input("Price cut for lower quality later (%)", 0.0, 50.0, 0.0)
interest = c[3].number_input("Loan interest % per year", 0.0, 60.0, float(ill["interest_pct_year"]))
feasible = st.checkbox("I have safe, dry storage", True)
cash = st.checkbox("I need the money now")
x = fm.FarmerInputs(qty, price, int(days), storage, t_now, t_later, h_now, h_later, loss, quality, interest)

st.subheader("3. What might the price be later?")
forecasts = output("forecast_forecasts.csv")
if len(forecasts):
    forecasts = forecasts[forecasts.passed_safety_check]   # never advise from a failed forecast
match = forecasts[(forecasts[config.SERIES] == pd.Series(choice)).all(axis=1) & (forecasts.horizon == days)] if len(forecasts) else forecasts
options = ["I have no price view", "My own guess"] + (["Tested forecast"] if len(match) else [])
source = st.radio("Price view", options, index=len(options) - 1 if len(match) else 0, horizontal=True)
if not len(match):
    st.caption("A tested forecast exists only for 7 or 15 days, and only for series with enough recent records.")
scenarios = None
if source == "My own guess":
    c = st.columns(3)
    scenarios = dict(low=c[0].number_input("Low guess", 100.0, value=price * 0.95),
                     mid=c[1].number_input("Middle guess", 100.0, value=price),
                     high=c[2].number_input("High guess", 100.0, value=price * 1.05))
    if not scenarios["low"] <= scenarios["mid"] <= scenarios["high"]:
        st.error("Low must not exceed middle, and middle must not exceed high.")
        st.stop()
elif source == "Tested forecast":
    row = match.iloc[0]
    ratio = price / row.origin_price   # apply forecast changes to the price offered today
    scenarios = dict(low=row.lower_80 * ratio, mid=row.forecast * ratio, high=row.upper_80 * ratio)
    st.caption(f"Based on data up to {pd.Timestamp(row.origin_date):%d %b %Y}, for about {pd.Timestamp(row.target_date):%d %b %Y}. "
               "The range is where about 80% of past forecast errors fell. It is not a guarantee.")
    range_warning(row)
    if row.model == "Last value":
        st.info("The best tested method simply assumes **the price stays the same**. "
                "It gives no evidence that the price will rise.")

st.subheader("4. Result")
now = fm.immediate(x)
break_even = fm.break_even_price(x)
m = st.columns(3)
m[0].metric("Money if sold now (after costs)", f"₹{now['net_revenue']:,.0f}")
m[1].metric("Break-even later price", f"₹{break_even:,.0f}/qtl", f"{break_even - price:+,.0f} ₹ vs today", delta_color="off", delta_arrow="off")
if scenarios:
    later = fm.delayed(x, scenarios["mid"])
    m[2].metric(f"Money if sold after {days} days", f"₹{later['net_revenue']:,.0f}", f"{later['difference_vs_sell_now']:+,.0f} ₹ vs selling now")
verdict, why = fm.recommend(x, scenarios, feasible, cash)
(st.warning if verdict.startswith(("UNCERTAIN", "NO PRICE")) else st.success)(f"**{verdict}.** {why}")
st.caption(fm.DISCLAIMER)
if scenarios:
    rows = []
    for name, p in scenarios.items():
        r = fm.delayed(x, p)
        rows.append({"scenario": name, "price": round(p), "expected gross revenue": round(r["gross_revenue_before_losses"]),
                     "quality/weight loss": round(r["quality_and_weight_loss"]), "storage": round(r["storage"]),
                     "transport": round(r["transport"]), "handling": round(r["handling"]), "interest": round(r["interest"]),
                     "net revenue": round(r["net_revenue"]), "difference vs now": round(r["difference_vs_sell_now"])})
    table = pd.DataFrame(rows)
    st.dataframe(table, hide_index=True, width="stretch")
    download(table, "farmer_scenarios.csv", "Download this comparison")

st.subheader("Different selling dates")
st.caption("Break-even price needed for each waiting period. Money columns assume the price stays at today's offer.")
dates = pd.DataFrame(fm.compare_dates(x, {d: price for d in sorted({0, 7, 15, 30, 60, int(days)})}))
st.dataframe(dates, hide_index=True)
download(dates, "farmer_dates.csv", "Download dates table")
risk = tm.price_risk(s.set_index("Date").Modal_Price, int(days), price, break_even)
st.subheader("Risk from past movements at this market")
if risk["sufficient"]:
    st.write(f"In {risk['samples']} past periods of about {days} days, the later price would have been below your "
             f"break-even **{risk['share_below_break_even_pct']:.0f}%** of the time. {risk['note']}")
else:
    st.warning(risk["note"])

st.subheader("Government procurement (MSP) alternative")
st.write("Procurement is not automatic. Eligibility, quality and moisture norms, registration and local centre operation "
         "must be confirmed with your Rythu Seva Kendra or civil supplies office. This app cannot verify them.")
st.caption("Announcement for Kharif 2026-27: target of 37 lakh tonnes, procurement from 1 November (Deccan Chronicle, 26 Sep 2026): "
           "https://www.deccanchronicle.com/southern-states/andhra-pradesh/ap-targets-37-lakh-tonnes-of-paddy-procurement-in-kharif-1990648")
if st.checkbox("I have confirmed that my lot qualifies and a centre will buy it"):
    msp_table = pd.read_csv(config.EXTERNAL / "msp_paddy.csv")
    c = st.columns(4)
    year = c[0].selectbox("Marketing season", msp_table.marketing_year[::-1])
    grade = c[1].selectbox("MSP category", ["Common", "Grade A"])
    cost = c[2].number_input("Your transport + handling to centre (₹/qtl)", 0.0, value=t_now + h_now)
    wait = c[3].number_input("Expected payment delay (days)", 0, 180, 2)
    row = msp_table[msp_table.marketing_year == year].iloc[0]
    msp = row.msp_common if grade == "Common" else row.msp_grade_a
    value = fm.msp_alternative(qty, msp, cost, 0, wait, interest)
    st.metric(f"MSP route at ₹{msp:,}/qtl", f"₹{value:,.0f}", f"{value - now['net_revenue']:+,.0f} ₹ vs selling privately now")
    st.caption(f"MSP source: {row.source_url}. Quality deductions are not included.")
