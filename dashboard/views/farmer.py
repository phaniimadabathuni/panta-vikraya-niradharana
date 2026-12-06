"""Farmer assistant: sell today or wait? All money figures come from src/farmer_module.py."""
import streamlit as st
import ui
import account_ui
from ui import money, signed, t
from i18n import qty as fmt_qty
from src import farmer_module as fm

st.title("👨‍🌾 " + t("f_title"))
st.write(t("f_intro"))
ui.data_range_note()
df = ui.data()
ill = ui.config.SETTINGS["illustrative_costs"]

# Step 1 sits outside the form so the market list follows the chosen district straight away.
ui.step(t("f_step1"))
choice, series = ui.choose_series(df, "farmer")
if series.empty:
    st.error(t("err_no_data"))
    ui.stop()
last = series.iloc[-1]
st.info(t("last_record", price=money(last.Modal_Price), date=ui.day(last.Date)), icon="🏷️")
ui.series_warnings(choice, series, df)
choice_key = "|".join(map(str, choice.values()))

with st.form("farmer_form", border=False):
    ui.step(t("f_step2"))
    quantity = st.number_input(t("lbl_qty"), min_value=0.0, value=50.0, step=1.0, help=t("help_qty"), key="f_qty")

    ui.step(t("f_step3"))
    price_today = st.number_input(t("lbl_price_today"), min_value=0.0, value=float(last.Modal_Price), step=10.0,
                                  help=t("help_price_today"), key=f"f_price_{choice_key}")

    ui.step(t("f_step4"))
    st.caption(t("examples_note"))
    c = st.columns(2)
    storage = c[0].number_input(t("lbl_storage"), min_value=0.0, value=float(ill["storage_per_qtl_month"]), key="f_storage")
    transport = c[1].number_input(t("lbl_transport"), min_value=0.0, value=float(ill["transport_per_qtl"]), key="f_transport")
    c = st.columns(2)
    handling = c[0].number_input(t("lbl_handling"), min_value=0.0, value=float(ill["handling_per_qtl"]), key="f_handling")
    other = c[1].number_input(t("lbl_other_wait"), min_value=0.0, value=0.0, step=100.0, help=t("help_other_wait"), key="f_other")
    st.caption(t("same_trip_note"))
    with st.expander(t("more_costs")):
        c = st.columns(3)
        loss = c[0].number_input(t("lbl_loss"), 0.0, 20.0, float(ill["weight_loss_pct_month"]), key="f_loss")
        interest = c[1].number_input(t("lbl_interest"), 0.0, 60.0, float(ill["interest_pct_year"]),
                                     help=t("help_interest"), key="f_interest")
        quality = c[2].number_input(t("lbl_quality"), 0.0, 50.0, 0.0, key="f_quality")

    ui.step(t("f_step5"))
    days = st.number_input(t("lbl_days"), min_value=0, max_value=365, value=30, step=5, key="f_days")
    expected = st.number_input(t("lbl_expected"), min_value=0.0, value=None, step=10.0, help=t("help_expected"),
                               key=f"f_expected_{choice_key}")

    ui.step(t("f_step6"))
    has_storage = st.radio(t("q_storage"), [True, False], format_func=ui.yes_no_format(),
                           horizontal=True, key="f_has_storage")
    needs_cash = st.radio(t("q_cash"), [False, True], format_func=ui.yes_no_format(),
                          horizontal=True, key="f_needs_cash")
    if st.form_submit_button(t("btn_calc"), type="primary", width="stretch"):
        st.session_state["farmer_done"] = True

if not st.session_state.get("farmer_done"):
    ui.disclaimer()
    ui.stop()

# ---------------- checks ----------------
errors = []
if not quantity or quantity <= 0:
    errors.append(t("err_qty"))
if not price_today or price_today <= 0:
    errors.append(t("err_price_today"))
if expected is not None and expected <= 0:
    errors.append(t("err_expected"))
if errors:
    for e in errors:
        st.error(e)
    st.caption(t("err_fix_first"))
    ui.stop()

# ---------------- calculation (unchanged formulas in src/farmer_module.py) ----------------
x = fm.FarmerInputs(quantity, price_today, int(days), storage_per_qtl_month=storage,
                    transport_now_per_qtl=transport, transport_later_per_qtl=transport,
                    handling_now_per_qtl=handling, handling_later_per_qtl=handling,
                    weight_loss_pct_month=loss, quality_discount_pct=quality, interest_pct_year=interest,
                    other_later_total=other)
now = fm.immediate(x)
same = fm.delayed(x, price_today)              # waiting while the price stays at today's offer
break_even = fm.break_even_price(x)
wait_cost = fm.waiting_cost(x)
later = fm.delayed(x, expected) if expected else same
code = fm.situation(x, expected, has_storage, needs_cash)

ui.step(t("result_title"))
# Headline: follows only from the farmer's own situation and numbers; never a price prediction.
VERDICT = {"no_storage": ("v_sell_now", "good"), "needs_cash": ("v_sell_now", "good"), "no_wait": ("v_sell_now", "good"),
           "below_break_even": ("v_sell_now", "good"), "above_break_even": ("v_consider_wait", "warn"),
           "no_price_view": ("v_need_price", "neutral")}
headline_key, tone = VERDICT[code]
st.html(f'<div class="pm-verdict {tone}" data-verdict="{code}"><small>{t("verdict_title")}</small>'
        f'<b>{t(headline_key, be=money(break_even))}</b></div>')
messages = {
    "no_storage": (st.warning, t("sit_no_storage")),
    "needs_cash": (st.warning, t("sit_needs_cash")),
    "no_wait": (st.info, t("sit_no_wait")),
    "no_price_view": (st.info, t("sit_no_price_view", be=money(break_even))),
    "below_break_even": (st.warning, t("sit_below", exp=money(expected or 0), be=money(break_even),
                                       amount=money(abs(later["difference_vs_sell_now"])))),
    "above_break_even": (st.info, t("sit_above", exp=money(expected or 0),
                                    amount=money(abs(later["difference_vs_sell_now"])))),
}
show, message = messages[code]
show(message)

c = st.columns(2)
c[0].metric(t("m_now"), money(now["net_revenue"]), border=True)
later_label = t("m_later_exp" if expected else "m_later_same", days=int(days))
c[1].metric(later_label, money(later["net_revenue"]), border=True)
c = st.columns(3)
c[0].metric(t("m_be"), money(break_even), border=True)
c[1].metric(t("m_wait_cost"), money(wait_cost), border=True)
c[2].metric(t("m_diff"), signed(later["difference_vs_sell_now"]), border=True)

with st.container(border=True):
    st.markdown(f"**{t('how_calc')}**")
    explain = [t("f_exp_now", qty=fmt_qty(quantity), price=money(price_today), gross=money(now["gross_revenue"]),
                 costs=money(now["costs"]), net=money(now["net_revenue"]))]
    if days > 0:
        explain.append(t("f_exp_wait", days=int(days), storage=money(same["storage"]), interest=money(same["interest"]),
                         other=money(same.get("other", 0)), loss=money(same["quality_and_weight_loss"]), total=money(wait_cost)))
        explain.append(t("f_exp_be", days=int(days), be=money(break_even), up=money(break_even - price_today)))
        if expected:
            explain.append(t("f_exp_later", exp=money(expected), sellable=fmt_qty(later["sellable_quantity"]),
                             net=money(later["net_revenue"])))
    ui.lines(explain)

with st.container(border=True):
    st.markdown(f"**{t('risks_title')}**")
    risks = [t("f_risk_1"), t("f_risk_2"), t("f_risk_3"), t("f_risk_4")]
    msp = ui.latest_msp()
    if msp is not None:
        source = t("msp_src_pib") if "pib.gov.in" in str(msp.source_url) else t("msp_src_news")
        risks.append(t("f_risk_msp", season=msp.marketing_year, common=money(msp.msp_common),
                       grade_a=money(msp.msp_grade_a), source=source))
    ui.lines(risks)

account_ui.save_box(
    "farmer", f"{choice['Market']} · {choice['Variety']} · {fmt_qty(quantity)} qtl",
    inputs={"district": choice["District"], "market": choice["Market"], "variety": choice["Variety"], "grade": choice["Grade"],
            "quantity": quantity, "price_today": price_today, "storage": storage, "transport": transport,
            "handling": handling, "other": other, "loss_pct": loss, "interest_pct": interest, "quality_pct": quality,
            "days": int(days), "expected_price": expected, "has_storage": bool(has_storage), "needs_cash": bool(needs_cash)},
    results={"net_today": round(now["net_revenue"], 2), "net_later": round(later["net_revenue"], 2),
             "break_even": round(break_even, 2), "waiting_cost": round(wait_cost, 2),
             "difference": round(later["difference_vs_sell_now"], 2), "situation": code})
ui.disclaimer()
