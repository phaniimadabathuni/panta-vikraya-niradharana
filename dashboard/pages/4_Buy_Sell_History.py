import streamlit as st
from common import config, data, download, line, output, pick_series, setup
from src import greedy_analysis as ga

setup("Best Past Buying and Selling Dates")
st.error("**Hindsight only.** These dates are found after seeing all prices. Nobody could have known them in advance. "
         "This is not a forecast, a recommendation or achievable income.")
df = data()
_, s = pick_series(df, "bs")
year = st.selectbox("Year", sorted(s.Date.dt.year.unique(), reverse=True))
s = s[s.Date.dt.year == year]
st.caption(f"{len(s)} records from {s.Date.min():%d %b} to {s.Date.max():%d %b %Y}.")
if len(s) < config.SETTINGS["min_obs_per_series"]:
    st.warning("Very few records: the result may rest on one unusual price.")
st.subheader("Your cost assumptions (per quintal)")
ill = config.SETTINGS["illustrative_costs"]
st.caption("Pre-filled numbers are examples, not market rates.")
c = st.columns(6)
costs = ga.Costs(c[0].number_input("Storage / month", 0.0, value=float(ill["storage_per_qtl_month"])),
                 c[1].number_input("Transport", 0.0, value=float(ill["transport_per_qtl"])),
                 c[2].number_input("Handling", 0.0, value=float(ill["handling_per_qtl"])),
                 c[3].number_input("Weight loss % / month", 0.0, 20.0, float(ill["weight_loss_pct_month"])),
                 c[4].number_input("Interest % / year", 0.0, 60.0, float(ill["interest_pct_year"])))
limit = c[5].number_input("Max holding days (0 = none)", 0, 730, 0) or None
gross = ga.best_trade(s.Date, s.Modal_Price, limit)
net = ga.best_net_trade(s.Date, s.Modal_Price, costs, limit)
for title, trade in [("Largest price difference (before costs)", gross), ("Best result after your costs", net)]:
    st.subheader(title)
    if trade is None:
        st.info("No buy-then-sell pair gave a gain. Not trading was best.")
        continue
    m = st.columns(5)
    m[0].metric(f"Buy {trade.buy_date:%d %b}", f"₹{trade.buy_price:,.0f}")
    m[1].metric(f"Sell {trade.sell_date:%d %b}", f"₹{trade.sell_price:,.0f}")
    m[2].metric("Price difference", f"₹{trade.gross_spread:,.0f}", f"{100 * trade.gross_spread / trade.buy_price:.1f}% rise")
    m[3].metric("Net per quintal", f"₹{trade.net_profit:,.0f}" if title.startswith("Best") else "—", help="Costs are not deducted in this section.")
    m[4].metric("Days held", trade.holding_days)
line(s, "Date", "Modal_Price", "Price history for this series")
results = output("buy_sell_all.csv")
st.subheader("All series (computed with the example costs)")
st.dataframe(results, hide_index=True, width="stretch")
download(results, "buy_sell_all.csv")
st.caption("Recurring best months are reported only after complete years from at least "
           f"{config.SETTINGS['seasonality_min_years']} different years are loaded.")
