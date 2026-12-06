"""Run by views/account.py (not a page of its own). 'My account' for signed-in farmers and traders: profile, preferred markets, saved calculations, alert choices,
logout and account deletion. Guests are sent to the login page."""
import pandas as pd
import streamlit as st

import account_ui as acc
import ui
from ui import money, signed, t
from src.accounts.models import CONSENT_VERSION
from src.accounts.phone import mask

st.title("👤 " + t("db_title"))
acc.flash()
cfg, backend, _ = acc.services()
session = acc.current_session()
me = acc.profile() if session else None
if backend is None or session is None or me is None:
    st.info(t("db_need_login"))
    st.page_link("views/account.py", label=t("go_login"))
    ui.stop()

is_trader = me["user_type"] == "trader"
st.subheader(t("db_hello", name=me["full_name"]))
st.caption(f"{t('type_trader' if is_trader else 'type_farmer')} · {ui.district_name(me['district'])} · {mask(session.phone)}")
if cfg.mode == "dev":
    st.error(t("dev_banner"), icon="🧪")
df = ui.data()
tabs = st.tabs([t("tab_saved"), t("tab_markets"), t("tab_alerts"), t("tab_profile"), t("tab_account")])

# ------------------------------------------------------------------ saved calculations
FARMER_RESULTS = [("net_today", "m_now", money), ("net_later", "sv_net_later", money), ("break_even", "m_be", money),
                  ("waiting_cost", "m_wait_cost", money), ("difference", "m_diff", signed)]
TRADER_RESULTS = [("purchase_cost", "m_purchase", money), ("expenses", "m_expenses", money), ("revenue", "m_revenue", money),
                  ("break_even", "m_t_be", money), ("profit", "sv_profit", signed), ("profit_per_qtl", "m_per_qtl", signed)]
INPUT_LABELS = {"district": "lbl_district", "market": "lbl_market", "buy_market": "t_step1", "sell_market": "t_step2",
                "variety": "lbl_variety", "grade": "lbl_grade", "quantity": "lbl_qty", "price_today": "lbl_price_today",
                "purchase_price": "lbl_purchase", "selling_price": "lbl_sell", "storage": "lbl_storage",
                "transport": "lbl_transport", "handling": "lbl_handling", "other": "lbl_other_wait", "days": "lbl_days",
                "expected_price": "lbl_expected", "loss_pct": "lbl_loss", "interest_pct": "lbl_interest",
                "quality_pct": "lbl_quality", "fee_pct": "lbl_fee", "has_storage": "q_storage", "needs_cash": "q_cash"}

with tabs[0]:
    rows = acc.call(backend.list_calculations, session)
    rows = rows if isinstance(rows, list) else []
    if not rows:
        st.info(t("sv_none"))
    else:
        st.caption(t("sv_note"))
    for row in rows:
        kind_label = t("type_farmer" if row["kind"] == "farmer" else "type_trader")
        with st.expander(f"{'👨‍🌾' if row['kind'] == 'farmer' else '🚚'} {row['title']} · {kind_label}"):
            st.caption(t("sv_meta", date=acc.fmt_saved_date(row["created_at"]),
                         asof=ui.day(row["data_as_of"]) if row.get("data_as_of") else "–"))
            spec = FARMER_RESULTS if row["kind"] == "farmer" else TRADER_RESULTS
            results = row["results"]
            cols = st.columns(3)
            for i, (key, label, fmt) in enumerate(k for k in spec if k[0] in results):
                cols[i % 3].metric(t(label), fmt(results[key]) if results[key] is not None else "–",
                                   border=True)
            st.markdown(f"**{t('sv_inputs')}**")
            inputs = row["inputs"]
            lines = []
            for key, value in inputs.items():
                if key not in INPUT_LABELS or value is None:
                    continue
                if isinstance(value, bool):
                    value = t("yes" if value else "no")
                elif key == "district":
                    value = ui.district_name(value)
                elif isinstance(value, (int, float)) and key in ("price_today", "purchase_price", "selling_price", "expected_price"):
                    value = money(value)
                lines.append(f"{t(INPUT_LABELS[key]).lstrip('0123456789. ')}: {value}")
            ui.lines(lines)
            if st.button(t("btn_delete"), key=f"del_calc_{row['id']}"):
                acc.call(backend.delete_calculation, session, row["id"])
                st.rerun()

# ------------------------------------------------------------------ preferred markets
with tabs[1]:
    st.caption(t("mk_intro_trader" if is_trader else "mk_intro_farmer"))
    markets = acc.call(backend.list_markets, session)
    markets = markets if isinstance(markets, list) else []
    roles = ["buy", "sell"] if is_trader else ["any"]
    role_text = {"any": t("role_any"), "buy": t("role_buy"), "sell": t("role_sell")}
    if not markets:
        st.info(t("mk_none"))
    for m in markets:
        c = st.columns([5, 2])
        extra = f" · {role_text.get(m['role'], m['role'])}" if is_trader else ""
        c[0].markdown(f"📍 **{m['market']}** · {ui.district_name(m['district'])}{extra}"
                      + (f" · {m['variety']}" if m.get("variety") else ""))
        if c[1].button(t("btn_delete"), key=f"del_mk_{m['id']}"):
            acc.call(backend.delete_market, session, m["id"])
            st.session_state.pop("pvn_markets", None)
            st.rerun()
    with st.container(border=True):
        role = st.radio(t("lbl_role"), roles, horizontal=True, key="mk_role", format_func=role_text.get) if is_trader else "any"
        district = st.selectbox(t("lbl_district"), sorted(df.District.unique()), key="mk_district",
                                format_func=ui.district_format(),
                                index=sorted(df.District.unique()).index(me["district"]) if me["district"] in set(df.District) else 0)
        market = st.selectbox(t("lbl_market"), sorted(df[df.District == district].Market.unique()), key="mk_market")
        varieties = [None] + df[df.Market == market].Variety.value_counts().index.tolist()
        variety = st.selectbox(t("lbl_variety"), varieties, key="mk_variety",
                               format_func=lambda v, any_text=t("lbl_any_variety"): any_text if v is None else v)
        if st.button(t("btn_add"), key="mk_add", type="primary"):
            if acc.call(backend.add_market, session, role, district, market, variety) is not None:
                st.session_state.pop("pvn_markets", None)
                st.session_state["pvn_flash"] = ("success", "mk_added")
                st.rerun()

# ------------------------------------------------------------------ alerts (saved only)
with tabs[2]:
    st.warning(t("al_notice"), icon="🔔")
    types = ["price_threshold", "price_change", "msp_announcement", "procurement_update"]
    channels = ["in_app", "sms", "whatsapp", "email"]
    with st.container(border=True):
        alert_type = st.selectbox(t("lbl_alert_type"), types, key="al_type", format_func=lambda v: t(f"at_{v}"))
        alert = {"alert_type": alert_type}
        if alert_type in ("price_threshold", "price_change"):
            district = st.selectbox(t("lbl_district"), sorted(df.District.unique()), key="al_district",
                                    format_func=ui.district_format())
            market = st.selectbox(t("lbl_market"), sorted(df[df.District == district].Market.unique()), key="al_market")
            varieties = [None] + df[df.Market == market].Variety.value_counts().index.tolist()
            variety = st.selectbox(t("lbl_variety"), varieties, key="al_variety",
                                   format_func=lambda v, any_text=t("lbl_any_variety"): any_text if v is None else v)
            alert |= {"district": district, "market": market, "variety": variety}
            if alert_type == "price_threshold":
                c = st.columns(2)
                alert["direction"] = c[0].radio(t("lbl_direction"), ["above", "below"], key="al_dir",
                                                format_func=lambda v: t(f"dir_{v}"))
                alert["threshold"] = c[1].number_input(t("lbl_threshold"), min_value=1.0, value=2500.0, step=10.0, key="al_thr")
            else:
                alert["change_pct"] = st.number_input(t("lbl_change_pct"), min_value=1.0, max_value=100.0, value=5.0, key="al_pct")
        alert["channel"] = st.radio(t("lbl_channel"), channels, horizontal=True, key="al_channel",
                                    format_func=lambda v: t(f"ch_{v}"))
        consent = st.checkbox(t("lbl_alert_consent"), key="al_consent")
        if st.button(t("btn_save_alert"), key="al_save", type="primary"):
            if not consent:
                st.error(t("err_alert_consent"))
            elif acc.call(backend.record_consent, session, alert["channel"], True, CONSENT_VERSION) is not None:
                if acc.call(backend.save_alert, session, alert) is not None:
                    st.success(t("al_saved"))
    alerts = acc.call(backend.list_alerts, session)
    alerts = alerts if isinstance(alerts, list) else []
    if not alerts:
        st.caption(t("al_none"))
    for a in alerts:
        c = st.columns([5, 2])
        detail = t(f"at_{a['alert_type']}")
        if a.get("market"):
            detail += f" · {a['market']}" + (f" · {a['variety']}" if a.get("variety") else "")
        if a.get("threshold"):
            detail += f" · {t('dir_' + a['direction'])} {money(a['threshold'])}"
        if a.get("change_pct"):
            detail += f" · {float(a['change_pct']):g}%"
        c[0].markdown(f"🔔 {detail} · {t('ch_' + a['channel'])}  \n<small>{t('al_status')}</small>", unsafe_allow_html=True)
        if c[1].button(t("btn_delete"), key=f"del_al_{a['id']}"):
            acc.call(backend.delete_alert, session, a["id"])
            st.rerun()

# ------------------------------------------------------------------ profile
with tabs[3]:
    districts = sorted(df.District.unique())
    with st.form("profile_form"):
        st.text_input(t("lbl_phone_verified"), value=mask(session.phone), disabled=True)
        name = st.text_input(t("lbl_full_name"), value=me["full_name"], max_chars=100)
        user_type = st.radio(t("lbl_user_type"), ["farmer", "trader"], horizontal=True, index=1 if is_trader else 0,
                             format_func=lambda v, a=t("type_farmer"), b=t("type_trader"): a if v == "farmer" else b)
        district = st.selectbox(t("lbl_district"), districts, format_func=ui.district_format(),
                                index=districts.index(me["district"]) if me["district"] in districts else 0)
        language = st.radio(t("lbl_pref_lang"), ["te", "en"], horizontal=True, index=0 if me["preferred_language"] == "te" else 1,
                            format_func=lambda v: {"te": "తెలుగు", "en": "English"}[v])
        village = st.text_input(t("lbl_village"), value=me.get("village") or "", max_chars=100)
        save = st.form_submit_button(t("btn_update_profile"), type="primary")
    if save:
        if not name.strip():
            st.error(t("err_name_required"))
        else:
            updated = acc.call(backend.save_profile, session, {"full_name": name, "user_type": user_type, "district": district,
                                                               "preferred_language": language, "village": village})
            if updated is not None:
                st.session_state[acc.PROFILE_KEY] = updated
                ui.set_language(language)
                st.session_state["pvn_flash"] = ("success", "profile_saved")
                st.rerun()

# ------------------------------------------------------------------ logout and delete
with tabs[4]:
    if st.button(t("btn_logout"), key="logout", width="stretch"):
        acc.logout()
        st.session_state["pvn_flash"] = ("info", "logged_out")
        st.switch_page("views/home.py")
    with st.container(border=True):
        st.markdown(f"**{t('del_title')}**")
        st.warning(t("del_warn"))
        digits = st.text_input(t("del_confirm_label"), max_chars=4, key="del_digits")
        if st.button(t("btn_delete_account"), key="delete_account", type="primary"):
            if digits.strip() != session.phone[-4:]:
                st.error(t("err_confirm_digits"))
            elif acc.call(backend.delete_account, session) is not None:
                acc.drop_session()
                st.session_state["pvn_flash"] = ("success", "account_deleted")
                st.switch_page("views/home.py")
