import pandas as pd
import pytest
from src import farmer_module as fm, trader_module as tm


def farmer(**kw):
    base = dict(quantity_qtl=100, current_price=2000, storage_days=60, storage_per_qtl_month=10, transport_now_per_qtl=30,
                transport_later_per_qtl=40, handling_now_per_qtl=10, handling_later_per_qtl=10,
                weight_loss_pct_month=1, quality_discount_pct=2, interest_pct_year=12)
    return fm.FarmerInputs(**{**base, **kw})


def test_farmer_hand_calculation():
    x = farmer()
    assert fm.immediate(x)["net_revenue"] == 196000
    r = fm.delayed(x, 2200)
    sellable, interest = 100 * 0.99 ** 2, 196000 * .12 * 60 / 365
    expected = sellable * 2200 * .98 - (2000 + 4000 + 1000 + interest)
    assert r["storage"] == 2000 and r["net_revenue"] == pytest.approx(expected)
    parts = r["gross_revenue_before_losses"] - sum(r[k] for k in ["quality_and_weight_loss", "storage", "transport", "handling", "interest"])
    assert parts == pytest.approx(r["net_revenue"])


def test_break_even_equalises():
    x = farmer()
    assert fm.delayed(x, fm.break_even_price(x))["difference_vs_sell_now"] == pytest.approx(0, abs=1e-6)


def test_recommendation_rules():
    x = farmer()
    be = fm.break_even_price(x)
    assert fm.recommend(x, None)[0] == "NO PRICE VIEW"
    assert fm.recommend(x, dict(low=be - 50, mid=be - 1))[0] == "SELL NOW"
    assert fm.recommend(x, dict(low=be - 1, mid=be + 50))[0].startswith("UNCERTAIN")
    assert fm.recommend(x, dict(low=be + 1, mid=be + 50))[0].startswith("WAITING MAY PAY")
    high = dict(low=9000, mid=9500)
    assert fm.recommend(x, high, storage_feasible=False)[0] == "SELL NOW"
    assert fm.recommend(x, high, needs_cash_now=True)[0] == "SELL NOW"


def test_no_text_promises_profit():
    x = farmer()
    for s in [None, dict(low=9000, mid=9500)]:
        text = " ".join(fm.recommend(x, s)).lower()
        assert "guaranteed" not in text and "will profit" not in text
    assert "not guaranteed" in tm.DISCLAIMER.lower() or "no profit is guaranteed" in tm.DISCLAIMER
    assert "no return is guaranteed" in fm.DISCLAIMER


def test_invalid_inputs():
    with pytest.raises(ValueError):
        farmer(quantity_qtl=0)
    with pytest.raises(ValueError):
        farmer(storage_per_qtl_month=-1)


def test_compare_dates_and_msp():
    rows = fm.compare_dates(farmer(), {0: 2000, 30: 2000})
    assert rows[0]["estimated_net_revenue"] == 196000 > rows[1]["estimated_net_revenue"]
    assert fm.msp_alternative(100, 2441, 40) == 240100


def test_trader_hand_calculation_and_break_even():
    kw = dict(quantity_qtl=100, purchase_price=2000, storage_days=30, storage_per_qtl_month=10, transport_per_qtl=40,
              handling_per_qtl=20, other_costs_total=500, market_fee_pct=1, weight_loss_pct_month=1, interest_pct_year=12)
    r = tm.evaluate(tm.TraderInputs(expected_sell_price=2300, **kw))
    expenses = 1000 + 4000 + 2000 + 500 + 2000 + 202000 * .12 * 30 / 365
    assert r["total_expenses"] == pytest.approx(expenses)
    assert r["net_profit"] == pytest.approx(99 * 2300 - 200000 - expenses)
    assert r["gross_price_spread_total"] == 30000
    again = tm.evaluate(tm.TraderInputs(expected_sell_price=r["break_even_sell_price"], **kw))
    assert again["net_profit"] == pytest.approx(0, abs=1e-6)


def test_risk_requires_data():
    s = pd.Series(range(100, 110), index=pd.date_range("2020-01-01", periods=10))
    assert not tm.price_risk(s, 7, 100, 105)["sufficient"]
    assert not tm.price_risk(s, 0, 100, 105)["sufficient"]
    long = pd.Series(100.0, index=pd.date_range("2020-01-01", periods=60))
    r = tm.price_risk(long, 7, 100, 101)
    assert r["share_below_break_even_pct"] == 100 and r["share_price_fell_pct"] == 0
