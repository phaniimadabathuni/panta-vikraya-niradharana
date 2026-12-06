"""Historical buy-then-sell ("oracle") analysis.

These results use hindsight. They show what WAS the largest spread, never what a trader could
have known on the buying date.

Transaction policy
  * One buy and one later sell of one quintal, inside ONE series (district, market, variety, grade).
  * Sell date strictly after buy date. No short selling. No trade is a valid answer.
  * Prices are daily modal prices, which are not guaranteed executable quotes.
"""
from collections import deque
from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from . import config


@dataclass
class Trade:
    buy_date: pd.Timestamp
    sell_date: pd.Timestamp
    buy_price: float
    sell_price: float
    gross_spread: float
    net_profit: float
    return_pct: float          # net profit / buy price
    holding_days: int


@dataclass(frozen=True)
class Costs:
    storage_per_qtl_month: float = 0.0
    transport_per_qtl: float = 0.0
    handling_per_qtl: float = 0.0
    weight_loss_pct_month: float = 0.0
    interest_pct_year: float = 0.0

    def net(self, buy, sell, days):
        """Net profit per quintal bought (works on numbers or NumPy arrays)."""
        kept = (1 - self.weight_loss_pct_month / 100) ** (days / 30)
        return (sell * kept - buy - self.storage_per_qtl_month * days / 30
                - self.transport_per_qtl - self.handling_per_qtl
                - buy * self.interest_pct_year / 100 * days / 365)


def _series(dates, prices):
    s = pd.DataFrame({"d": pd.to_datetime(list(dates)), "p": pd.to_numeric(list(prices), errors="coerce")})
    s = s.dropna().sort_values("d", kind="stable")
    if s.d.duplicated().any():
        raise ValueError("Several prices on one date: filter to a single market/variety/grade first.")
    return list(s.d), s.p.to_numpy(float)


def _trade(d, p, i, j, net):
    days = (d[j] - d[i]).days
    return Trade(d[i], d[j], float(p[i]), float(p[j]), float(p[j] - p[i]), float(net),
                 float(100 * net / p[i]), days)


def best_trade(dates, prices, max_holding_days=None):
    """Greedy O(n) maximum gross spread. With a holding limit, a deque keeps the window minimum.
    Returns None if no later price is higher than an earlier one."""
    d, p = _series(dates, prices)
    window, best = deque(), None
    for j in range(len(p)):
        # sell at j using only strictly earlier buys
        if max_holding_days is not None:
            while window and (d[j] - d[window[0]]).days > max_holding_days:
                window.popleft()
        if window:
            i = window[0]
            gain = p[j] - p[i]
            if gain > 0 and (best is None or gain > best[0]):
                best = (gain, i, j)
        while window and p[window[-1]] > p[j]:     # keep earliest of equal minima
            window.pop()
        window.append(j)
    return None if best is None else _trade(d, p, best[1], best[2], best[0])


def best_net_trade(dates, prices, costs: Costs, max_holding_days=None):
    """Best trade after costs. Interest and loss depend on both price and time, so the simple
    greedy minimum is no longer sufficient: every valid pair is checked (O(n^2))."""
    d, p = _series(dates, prices)
    if len(p) < 2:
        return None
    day = np.array([(x - d[0]).days for x in d])
    best = None
    for i in range(len(p) - 1):
        hold = day[i + 1:] - day[i]
        net = costs.net(p[i], p[i + 1:], hold)
        if max_holding_days is not None:
            net = np.where(hold <= max_holding_days, net, -np.inf)
        k = int(np.argmax(net))
        if net[k] > 0 and (best is None or net[k] > best[0]):
            best = (net[k], i, i + 1 + k)
    return None if best is None else _trade(d, p, best[1], best[2], best[0])


def season_label(date) -> str:
    """Marketing windows (an analytical convention): Kharif Oct-Mar, Rabi Apr-Sep."""
    if date.month >= 10:
        return f"Kharif window {date.year}-{str(date.year + 1)[-2:]}"
    if date.month <= 3:
        return f"Kharif window {date.year - 1}-{str(date.year)[-2:]}"
    return f"Rabi window {date.year}"


def analyse_all(df, costs: Costs, max_holding_days=None, min_obs=None) -> pd.DataFrame:
    """Best trade per series, per calendar year and per season window."""
    min_obs = min_obs or config.SETTINGS["min_obs_per_series"]
    d = df.assign(Year=df.Date.dt.year.astype(str), Season=df.Date.map(season_label))
    rows = []
    for period_type in ["Year", "Season"]:
        for key, g in d.groupby(config.SERIES + [period_type]):
            if len(g) < min_obs:
                continue
            months = g.Date.dt.month.nunique()
            complete = (period_type == "Year" and months >= config.SETTINGS["complete_year_min_months"]
                        and len(g) >= config.SETTINGS["complete_year_min_obs"])
            base = dict(zip(config.SERIES + ["Period"], key), Period_Type=period_type, Observations=len(g),
                        Months_Observed=months, Complete_Year=complete,
                        Window_Start=g.Date.min().date(), Window_End=g.Date.max().date())
            for label, trade in [("gross", best_trade(g.Date, g.Modal_Price, max_holding_days)),
                                 ("net_of_costs", best_net_trade(g.Date, g.Modal_Price, costs, max_holding_days))]:
                row = dict(base, Policy=label, Trade_Found=trade is not None)
                if trade:
                    row.update(asdict(trade))
                    pair = g[g.Date.isin([trade.buy_date, trade.sell_date])]
                    row["Uses_Flagged_Price"] = bool(pair[["Flag_Outlier", "Flag_Source_Conflict"]].any().any())
                rows.append(row)
    return pd.DataFrame(rows)


def summarise_best(results: pd.DataFrame, by) -> pd.DataFrame:
    """Largest trade for each group (e.g. by=['Variety'])."""
    found = results[results.Trade_Found]
    if found.empty:
        return found
    idx = found.groupby(by + ["Policy"]).net_profit.idxmax()
    return found.loc[idx].sort_values("net_profit", ascending=False)


def recurring_months(results: pd.DataFrame) -> pd.DataFrame:
    """Months in which best buys/sells fell, using COMPLETE years only."""
    r = results[(results.Period_Type == "Year") & results.Complete_Year & results.Trade_Found]
    if r.Period.nunique() < config.SETTINGS["seasonality_min_years"]:
        return pd.DataFrame()
    return pd.DataFrame({"buy": r.buy_date.dt.month.value_counts(),
                         "sell": r.sell_date.dt.month.value_counts()}).fillna(0).astype(int).sort_index()
