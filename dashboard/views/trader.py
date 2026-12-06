"""Trader assistant: buy in one market, sell in another. All money figures come from src/trader_module.py."""
import streamlit as st
import account_ui
import ui
from ui import money, signed, t
from i18n import qty as fmt_qty
from src import trader_module as tm

st.title("🚚 " + t("t_title"))
st.write(t("t_intro"))
ui.data_range_note()
df = ui.data()
ill = ui.config.SETTINGS["illustrative_costs"]


def pick_market(key, role):
    ui.apply_preferred_market(key, (role, "any"))      # signed-in traders: their saved buying / selling market
    c = st.columns(2)
    district = c[0].selectbox(t("lbl_district"), sorted(df.District.unique()), key=f"{key}_district",
                              format_func=ui.district_format())
    market = c[1].selectbox(t("lbl_market"), sorted(df[df.District == district].Market.unique()), key=f"{key}_market")
    return district, market


def recorded_price(market, variety):
    rows = df[(df.Market == market) & (df.Variety == variety)].sort_values("Date")
    if rows.empty:
        st.caption(t("t_no_record", market=market, variety=variety))
        return None
    last = rows.iloc[-1]
    st.caption(t("t_recorded", market=market, variety=variety, price=money(last.Modal_Price), date=ui.day(last.Date)))
    st.caption(t("tag_recorded", date=ui.day(last.Date)))
    return float(last.Modal_Price)


ui.step(t("t_step1"))
buy_district, buy_market = pick_market("t_buy", "buy")
ui.step(t("t_step2"))
sell_district, sell_market = pick_market("t_sell", "sell")
same_market = (buy_district, buy_market) == (sell_district, sell_market)
if same_market:
    st.warning(t("t_same_market"), icon="⚠️")

ui.step(t("t_step3"))
local = df[df.Market.isin([buy_market, sell_market])]
varieties = (local if len(local) else df).Variety.value_counts().index.tolist()
c = st.columns(2)
variety = c[0].selectbox(t("lbl_variety"), varieties, key="t_variety")
quantity = c[1].number_input(t("lbl_t_qty"), min_value=0.0, value=100.0, step=10.0, help=t("help_qty"), key="t_qty")
if variety in ui.GENERIC_VARIETIES:
    st.warning(t("generic_variety", variety=variety))

ui.step(t("t_step4"))
buy_default = recorded_price(buy_market, variety)
purchase = st.number_input(t("lbl_purchase"), min_value=0.0, value=buy_default, step=10.0,
                           key=f"t_purchase_{buy_market}_{variety}")
st.caption(t("tag_estimate"))
ui.step(t("t_step5"))
sell_default = recorded_price(sell_market, variety)
selling = st.number_input(t("lbl_sell"), min_value=0.0, value=sell_default, step=10.0,
                          key=f"t_sell_{sell_market}_{variety}")
st.caption(t("tag_estimate"))

ui.step(t("t_step6"))
st.caption(t("examples_note"))
c = st.columns(2)
transport = c[0].number_input(t("lbl_t_transport"), min_value=0.0, value=float(ill["transport_per_qtl"]), key="t_transport")
loading = c[1].number_input(t("lbl_t_loading"), min_value=0.0, value=float(ill["handling_per_qtl"]), key="t_loading")
c = st.columns(2)
storage = c[0].number_input(t("lbl_t_storage"), min_value=0.0, value=float(ill["storage_per_qtl_month"]), key="t_storage")
days = c[1].number_input(t("lbl_t_days"), min_value=0, max_value=365, value=7, key="t_days")
other = st.number_input(t("lbl_t_other"), min_value=0.0, value=0.0, step=100.0, help=t("help_t_other"), key="t_other")
with st.expander(t("more_costs")):
    c = st.columns(3)
    fee = c[0].number_input(t("lbl_fee"), 0.0, 20.0, 0.0, key="t_fee")
    loss = c[1].number_input(t("lbl_loss"), 0.0, 20.0, float(ill["weight_loss_pct_month"]), key="t_loss")
    interest = c[2].number_input(t("lbl_interest"), 0.0, 60.0, float(ill["interest_pct_year"]),
                                 help=t("help_interest"), key="t_interest")
confirmed = st.checkbox(t("lbl_confirm"), key="t_confirm")

# ---------------- checks ----------------
errors = []
if not quantity or quantity <= 0:
    errors.append(t("err_qty"))
if not purchase or purchase <= 0:
    errors.append(t("err_purchase"))
if not selling or selling <= 0:
    errors.append(t("err_sell"))
if errors:
    for e in errors:
        st.error(e)
    st.caption(t("err_fix_first"))
    ui.stop()

# ---------------- calculation (unchanged formulas in src/trader_module.py) ----------------
x = tm.TraderInputs(quantity, purchase, selling, int(days), storage_per_qtl_month=storage, transport_per_qtl=transport,
                    handling_per_qtl=loading, other_costs_total=other, market_fee_pct=fee,
                    weight_loss_pct_month=loss, interest_pct_year=interest)
r = tm.evaluate(x)
profit, per_qtl = r["net_profit"], r["net_profit"] / quantity
sellable = r["sales_revenue"] / selling

ui.step(t("result_title"))
if profit <= 0:
    headline, tone = t("t_headline_loss", amount=money(abs(profit))), "bad"
elif confirmed:
    headline, tone = t("t_headline_profit", amount=money(profit)), "good"
else:
    headline, tone = t("t_headline_unconfirmed", amount=signed(profit)), "warn"
st.html(f'<div class="pm-verdict {tone}" data-verdict="{tone}"><small>{t("verdict_title")}</small><b>{headline}</b>'
        f'<small>{t("t_headline_per_qtl", amount=signed(per_qtl))}</small></div>')
if same_market:
    st.caption("⚠️ " + t("t_same_market"))
c = st.columns(3)
c[0].metric(t("m_purchase"), money(r["purchase_value"]), border=True)
c[1].metric(t("m_expenses"), money(r["total_expenses"]), border=True)
c[2].metric(t("m_revenue"), money(r["sales_revenue"]), border=True)
if profit <= 0:
    result_label = t("m_loss")
elif confirmed:
    result_label = t("m_profit")
else:
    result_label = t("m_unconfirmed")   # never called "profit" until the trader confirms all costs are in
c = st.columns(3)
c[0].metric(t("m_t_be"), money(r["break_even_sell_price"]), border=True)
c[1].metric(result_label, signed(profit), border=True)
c[2].metric(t("m_per_qtl"), signed(per_qtl), border=True)

if profit <= 0:
    st.error(t("t_msg_loss"))
elif confirmed:
    st.success(t("t_msg_profit"))
else:
    st.warning(t("t_msg_unconfirmed"))

with st.container(border=True):
    st.markdown(f"**{t('how_calc')}**")
    ui.lines([
        t("t_exp_purchase", qty=fmt_qty(quantity), pp=money(purchase), purchase=money(r["purchase_value"])),
        t("t_exp_costs", transport=money(r["transport"]), handling=money(r["handling"]), storage=money(r["storage"]),
          fee=money(r["market_fee"]), interest=money(r["interest"]), other=money(r["other"]), total=money(r["total_expenses"])),
        t("t_exp_sale", sellable=fmt_qty(sellable), sp=money(selling), revenue=money(r["sales_revenue"])),
        t("t_exp_profit", revenue=money(r["sales_revenue"]), purchase=money(r["purchase_value"]),
          total=money(r["total_expenses"]), profit=signed(profit)),
        t("t_exp_be", be=money(r["break_even_sell_price"])),
    ])

with st.container(border=True):
    st.markdown(f"**{t('risks_title')}**")
    ui.lines([t("t_risk_1"), t("t_risk_2"), t("t_risk_3")])
ui.disclaimer()

account_ui.save_box(
    "trader", f"{buy_market} → {sell_market} · {variety} · {fmt_qty(quantity)} qtl",
    inputs={"buy_district": buy_district, "buy_market": buy_market, "sell_district": sell_district,
            "sell_market": sell_market, "variety": variety, "quantity": quantity, "purchase_price": purchase,
            "selling_price": selling, "transport": transport, "handling": loading, "storage": storage, "days": int(days),
            "other": other, "fee_pct": fee, "loss_pct": loss, "interest_pct": interest, "costs_confirmed": bool(confirmed),
            "same_market": same_market},
    results={"purchase_cost": round(r["purchase_value"], 2), "expenses": round(r["total_expenses"], 2),
             "revenue": round(r["sales_revenue"], 2), "break_even": round(r["break_even_sell_price"], 2),
             "profit": round(profit, 2), "profit_per_qtl": round(per_qtl, 2)})
