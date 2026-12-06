"""Trader margin and risk calculations. All results are estimates, never guaranteed profit."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from . import config

DISCLAIMER = "Estimate only. Resale prices are uncertain and no profit is guaranteed."


@dataclass(frozen=True)
class TraderInputs:
    quantity_qtl: float
    purchase_price: float
    expected_sell_price: float
    storage_days: int = 0
    storage_per_qtl_month: float = 0.0
    transport_per_qtl: float = 0.0
    handling_per_qtl: float = 0.0
    other_costs_total: float = 0.0
    market_fee_pct: float = 0.0            # charged on purchase value
    weight_loss_pct_month: float = 0.0
    interest_pct_year: float = 0.0

    def __post_init__(self):
        if self.quantity_qtl <= 0 or self.purchase_price <= 0 or self.expected_sell_price <= 0:
            raise ValueError("Quantity and prices must be positive.")
        if any(v < 0 for v in vars(self).values()) or self.weight_loss_pct_month >= 100:
            raise ValueError("Costs cannot be negative and loss must be below 100%.")


def _parts(x):
    q, purchase = x.quantity_qtl, x.quantity_qtl * x.purchase_price
    parts = {"storage": q * x.storage_per_qtl_month * x.storage_days / 30,
             "transport": q * x.transport_per_qtl, "handling": q * x.handling_per_qtl,
             "market_fee": purchase * x.market_fee_pct / 100, "other": x.other_costs_total}
    capital = purchase + parts["market_fee"]
    parts["interest"] = capital * x.interest_pct_year / 100 * x.storage_days / 365
    sellable = q * (1 - x.weight_loss_pct_month / 100) ** (x.storage_days / 30)
    return purchase, parts, sellable


def evaluate(x: TraderInputs) -> dict:
    purchase, parts, sellable = _parts(x)
    revenue = sellable * x.expected_sell_price
    invested = purchase + sum(parts.values())
    return {"gross_price_spread_total": x.quantity_qtl * (x.expected_sell_price - x.purchase_price),
            "purchase_value": purchase, **parts,
            "weight_loss_value": (x.quantity_qtl - sellable) * x.expected_sell_price,
            "total_expenses": sum(parts.values()), "sales_revenue": revenue,
            "net_profit": revenue - invested, "net_profit_pct": 100 * (revenue - invested) / invested,
            "break_even_sell_price": invested / sellable}


def historical_changes(series: pd.Series, days: int, tolerance=2) -> np.ndarray:
    """Observed fractional price changes about `days` ahead in one series (overlapping windows)."""
    s = series.dropna().sort_index()
    out = []
    for date, price in s.items():
        window = s[date + pd.Timedelta(days=days): date + pd.Timedelta(days=days + tolerance)]
        if len(window):
            out.append(window.iloc[0] / price - 1)
    return np.array(out)


def price_risk(series, days, current_price, break_even, min_samples=None) -> dict:
    """Share of past changes that would have left the sale below break-even."""
    min_samples = min_samples or config.SETTINGS["min_obs_per_series"]
    if days <= 0:
        return {"sufficient": False, "samples": 0, "note": "Risk needs a holding period of 1 day or more."}
    changes = historical_changes(series, days)
    if len(changes) < min_samples:
        return {"sufficient": False, "samples": len(changes),
                "note": f"Only {len(changes)} past {days}-day changes (need {min_samples}). Risk is unknown, not zero."}
    q10, q50, q90 = np.quantile(changes, [0.1, 0.5, 0.9])
    return {"sufficient": True, "samples": len(changes),
            "price_p10": current_price * (1 + q10), "price_median": current_price * (1 + q50),
            "price_p90": current_price * (1 + q90),
            "share_below_break_even_pct": 100 * float(np.mean(current_price * (1 + changes) < break_even)),
            "share_price_fell_pct": 100 * float(np.mean(changes < 0)),
            "note": "Overlapping windows from a limited period; not independent trials or a probability forecast."}


def latest_by_market(df, variety, grade=None, max_age_days=7) -> pd.DataFrame:
    """Latest recent modal price per series for a like-for-like market comparison."""
    d = df[df.Variety == variety]
    if grade:
        d = d[d.Grade == grade]
    last = d.sort_values("Date").groupby(config.SERIES, as_index=False).tail(1)
    age = (df.Date.max() - last.Date).dt.days
    return last.assign(Age_Days=age)[age <= max_age_days][config.SERIES + ["Date", "Modal_Price", "Age_Days"]].sort_values("Modal_Price")
