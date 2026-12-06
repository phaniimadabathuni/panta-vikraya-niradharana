import itertools
import numpy as np
import pandas as pd
import pytest
from src import greedy_analysis as ga


def days(n):
    return pd.date_range("2020-01-01", periods=n)


def test_textbook_case():
    t = ga.best_trade(days(6), [7, 1, 5, 3, 6, 4])
    assert (t.buy_price, t.sell_price, t.gross_spread, t.holding_days) == (1, 6, 5, 3)


@pytest.mark.parametrize("prices", [[9, 8, 7, 6], [5, 5, 5], [100], []])
def test_no_trade(prices):
    assert ga.best_trade(days(len(prices)), prices) is None
    assert ga.best_net_trade(days(len(prices)), prices, ga.Costs()) is None


def test_increasing_and_duplicate_prices():
    assert ga.best_trade(days(4), [1, 2, 3, 4]).gross_spread == 3
    t = ga.best_trade(days(6), [2, 2, 9, 2, 9, 9])
    assert (t.buy_date, t.sell_date) == (days(6)[0], days(6)[2])   # earliest of ties


def test_unsorted_input_and_missing_values():
    d = days(4)
    t = ga.best_trade([d[3], d[0], d[2], d[1]], [10, 3, np.nan, 5])
    assert (t.buy_price, t.sell_price) == (3, 10) and t.buy_date < t.sell_date


def test_mixed_series_rejected():
    with pytest.raises(ValueError):
        ga.best_trade([days(1)[0]] * 2, [1, 2])


@pytest.mark.parametrize("limit", [None, 1, 5, 12])
@pytest.mark.parametrize("costs", [ga.Costs(), ga.Costs(15, 5, 2, 1.0, 14)])
def test_matches_brute_force(limit, costs):
    rng = np.random.default_rng(7)
    for _ in range(60):
        n = int(rng.integers(2, 25))
        d = pd.Timestamp("2021-01-01") + pd.to_timedelta(np.sort(rng.choice(60, n, replace=False)), unit="D")
        p = rng.integers(80, 130, n).astype(float)
        pairs = [(i, j) for i, j in itertools.combinations(range(n), 2) if limit is None or (d[j] - d[i]).days <= limit]
        gross = max([p[j] - p[i] for i, j in pairs] + [0])
        net = max([costs.net(p[i], p[j], (d[j] - d[i]).days) for i, j in pairs] + [0])
        a, b = ga.best_trade(d, p, limit), ga.best_net_trade(d, p, costs, limit)
        assert (a.gross_spread if a else 0) == pytest.approx(gross)
        assert (b.net_profit if b else 0) == pytest.approx(net)
        for t in (a, b):
            if t:
                assert t.buy_date < t.sell_date and (limit is None or t.holding_days <= limit)


def test_cost_arithmetic():
    c = ga.Costs(storage_per_qtl_month=10, transport_per_qtl=20, handling_per_qtl=5, weight_loss_pct_month=1, interest_pct_year=36.5)
    assert c.net(1000, 1200, 30) == pytest.approx(1200 * .99 - 1000 - 10 - 20 - 5 - 30)


def test_series_are_kept_separate():
    rows = []
    for market, variety, prices in [("A", "x", [10, 11]), ("B", "x", [100, 101]), ("A", "y", [50, 40])]:
        rows += [dict(District="d", Market=market, Variety=variety, Grade="g", Date=days(2)[k], Modal_Price=v,
                      Flag_Outlier=False, Flag_Source_Conflict=False) for k, v in enumerate(prices)]
    r = ga.analyse_all(pd.DataFrame(rows), ga.Costs(), min_obs=2)
    g = r[(r.Policy == "gross") & (r.Period_Type == "Year")].set_index(["Market", "Variety"])
    assert g.loc[("A", "x")].gross_spread == 1 and g.loc[("B", "x")].gross_spread == 1
    assert not g.loc[("A", "y")].Trade_Found
    assert not g.Complete_Year.any()


def test_season_labels():
    assert ga.season_label(pd.Timestamp("2020-11-01")) == ga.season_label(pd.Timestamp("2021-02-01"))
    assert ga.season_label(pd.Timestamp("2021-05-01")) == "Rabi window 2021"
