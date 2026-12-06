import pandas as pd
import streamlit as st
from common import config, data, download, freshness, generic_label_warning, line, setup
from src import trader_module as tm

setup("Trader: Buy, Move and Resell")
st.caption("A price gap between two markets may reflect quality or moisture differences. Inspect lots and get quotes first.")
df = data()
c = st.columns(2)
variety = c[0].selectbox("Paddy variety label", df.Variety.value_counts().index)
grade = c[1].selectbox("Grade", df[df.Variety == variety].Grade.value_counts().index)
d = df[(df.Variety == variety) & (df.Grade == grade)].copy()
generic_label_warning(variety)
d["Place"] = d.Market + " (" + d.District + ")"
places = d.Place.value_counts().index.tolist()
c = st.columns(2)
buy = c[0].selectbox("Buying market", places)
sell = c[1].selectbox("Selling market", places, index=min(1, len(places) - 1))
series = {}
for col, label, place in zip(st.columns(2), ["Buying", "Selling"], [buy, sell]):
    with col:
        st.markdown(f"**{label} market**")
        series[label] = d[d.Place == place].sort_values("Date")
        series[label + "_price"] = freshness(series[label], df)
ill = config.SETTINGS["illustrative_costs"]
st.subheader("Deal and costs")
st.caption("Example cost values are pre-filled. Enter real quotes.")
c = st.columns(4)
qty = c[0].number_input("Quantity (quintals)", 1.0, value=200.0)
pp = c[1].number_input("Purchase price (₹/qtl)", 100.0, value=series["Buying_price"], key=f"pp{buy}{variety}{grade}")
sp = c[2].number_input("Expected selling price (₹/qtl)", 100.0, value=series["Selling_price"], key=f"sp{sell}{variety}{grade}")
days = c[3].number_input("Storage days", 0, 365, 7)
c = st.columns(4)
storage = c[0].number_input("Storage ₹/qtl/month", 0.0, value=float(ill["storage_per_qtl_month"]))
transport = c[1].number_input("Transport ₹/qtl", 0.0, value=float(ill["transport_per_qtl"]))
handling = c[2].number_input("Handling ₹/qtl", 0.0, value=float(ill["handling_per_qtl"]))
other = c[3].number_input("Other costs (total ₹)", 0.0, value=0.0)
c = st.columns(3)
fee = c[0].number_input("Market fee/commission % of purchase", 0.0, 20.0, 0.0)
loss = c[1].number_input("Weight loss % per month", 0.0, 20.0, float(ill["weight_loss_pct_month"]))
interest = c[2].number_input("Interest % per year", 0.0, 60.0, float(ill["interest_pct_year"]))
x = tm.TraderInputs(qty, pp, sp, int(days), storage, transport, handling, other, fee, loss, interest)
r = tm.evaluate(x)
st.subheader("Estimated result")
m = st.columns(5)
m[0].metric("Price spread", f"₹{r['gross_price_spread_total']:,.0f}")
m[1].metric("Total expenses", f"₹{r['total_expenses']:,.0f}")
m[2].metric("Net profit estimate", f"₹{r['net_profit']:,.0f}")
m[3].metric("Net %", f"{r['net_profit_pct']:.2f}%")
m[4].metric("Break-even sell price", f"₹{r['break_even_sell_price']:,.0f}/qtl")
st.caption("Net profit also deducts weight loss. " + tm.DISCLAIMER)
if r["net_profit"] <= 0:
    st.error("At these prices and costs the deal loses money or only breaks even.")
else:
    st.warning("Positive only if you can really sell at your expected price. This is not a recommendation to trade.")
risk = tm.price_risk(series["Selling"].set_index("Date").Modal_Price, int(days), series["Selling_price"], r["break_even_sell_price"])
st.subheader("Price risk at the selling market")
if risk["sufficient"]:
    m = st.columns(3)
    for col, (label, k) in zip(m, [("Weak case (10th pct)", "price_p10"), ("Middle", "price_median"), ("Strong case (90th pct)", "price_p90")]):
        col.metric(label, f"₹{risk[k]:,.0f}")
    st.write(f"{risk['share_below_break_even_pct']:.0f}% of {risk['samples']} past movements would end below break-even; "
             f"the price fell in {risk['share_price_fell_pct']:.0f}%. {risk['note']}")
else:
    st.warning(risk["note"])
both = pd.concat([series["Buying"], series["Selling"]])
line(both, "Date", "Modal_Price", "Price history: buying and selling markets", color="Place")
st.subheader("Compare selling markets")
st.caption("Uses each market's latest price (not older than 7 days) and the SAME transport cost for all. "
           "Real distances differ: edit the transport column and the net figures update.")
table = tm.latest_by_market(df, variety, grade)
if table.empty:
    st.info("No market has a recent price for this variety and grade.")
else:
    table["Transport_per_qtl"] = transport
    edited = st.data_editor(table, hide_index=True, disabled=[c for c in table if c != "Transport_per_qtl"], width="stretch", key=f"ed{variety}{grade}")
    def net(row):
        return tm.evaluate(tm.TraderInputs(qty, pp, row.Modal_Price, int(days), storage, row.Transport_per_qtl,
                                           handling, other, fee, loss, interest))["net_profit"]
    result = edited.assign(Estimated_Net_Profit=edited.apply(net, axis=1).round(0)).sort_values("Estimated_Net_Profit", ascending=False)
    st.dataframe(result, hide_index=True, width="stretch")
    download(result, "market_comparison.csv")
    st.caption("The lowest latest quotes (possible places to source) are at the top of the first table. A low quote may mean lower quality.")
