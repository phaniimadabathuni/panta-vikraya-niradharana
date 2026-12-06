"""Seasonality, trend, volatility and inflation adjustment, with coverage gates."""
import pandas as pd
from . import config


def daily_median(df, variety=None) -> pd.Series:
    """Daily median of market modal prices. NOTE: the set of reporting markets changes by day."""
    d = df if variety is None else df[df.Variety == variety]
    return d.groupby("Date").Modal_Price.median().sort_index()


def monthly_table(df, by=("Variety",)) -> pd.DataFrame:
    d = df.assign(Year=df.Date.dt.year, Month=df.Date.dt.month)
    return d.groupby(list(by) + ["Year", "Month"]).Modal_Price.agg(
        mean="mean", median="median", std="std", records="size").reset_index().round(2)


def matched_market_change(df, variety) -> pd.DataFrame:
    """Month-on-month change using only series seen in BOTH months (removes composition effects)."""
    d = df[df.Variety == variety].assign(M=lambda x: x.Date.dt.to_period("M"))
    wide = d.groupby(config.SERIES + ["M"]).Modal_Price.median().unstack("M")
    rows = []
    months = sorted(wide.columns)
    for a, b in zip(months, months[1:]):
        if b != a + 1:          # never compare across a gap in the data
            continue
        pair = wide[[a, b]].dropna()
        if len(pair):
            rows.append({"variety": variety, "from": str(a), "to": str(b), "matched_series": len(pair),
                         "median_change_pct": round(((pair[b] / pair[a] - 1) * 100).median(), 2)})
    return pd.DataFrame(rows)


def seasonality_status(df) -> dict:
    """Can a recurring seasonal pattern be claimed? Requires each calendar month in N years."""
    need = config.SETTINGS["seasonality_min_years"]
    years_per_month = df.groupby(df.Date.dt.month).Date.apply(lambda s: s.dt.year.nunique())
    years_per_month = years_per_month.reindex(range(1, 13), fill_value=0)
    ok = bool((years_per_month >= need).all())
    return {"sufficient": ok, "min_years_required": need,
            "years_per_month": {int(k): int(v) for k, v in years_per_month.items()},
            "message": "Coverage is enough to examine recurring seasonality." if ok else
            f"INSUFFICIENT DATA: every calendar month needs at least {need} years of observations. "
            "No recurring seasonal pattern can be claimed from the loaded data."}


def decompose(series: pd.Series):
    """STL on monthly medians. Needs 36 consecutive months with at most small gaps."""
    monthly = series.resample("MS").median()
    if len(monthly) < 36 or monthly.isna().mean() > 0.1:
        return None
    from statsmodels.tsa.seasonal import STL
    return STL(monthly.interpolate(limit=2).dropna(), period=12, robust=True).fit()


def cpi_index() -> pd.Series:
    """Annual CPI index chained from World Bank annual inflation rates; base year = last year."""
    c = pd.read_csv(config.EXTERNAL / "cpi_inflation_india.csv").set_index("year").inflation_pct
    index = (1 + c / 100).cumprod()
    return index / index.iloc[-1]


def real_prices(df) -> pd.DataFrame:
    """Add Real_Modal_Price in base-year rupees. Years without CPI stay missing (not guessed)."""
    idx = cpi_index()
    out = df.copy()
    out["Real_Modal_Price"] = out.Modal_Price / out.Date.dt.year.map(idx)
    return out


def rolling_stats(series: pd.Series, window=14) -> pd.DataFrame:
    daily = series.asfreq("D")
    change = series.pct_change() * 100
    return pd.DataFrame({"price": daily,
                         "moving_average": daily.rolling(window, min_periods=window // 2).mean(),
                         "volatility_pct": change.rolling(window, min_periods=window // 2).std().reindex(daily.index)})


def arrivals_relationship(df):
    """Correlation only (not causation). Returns None when arrivals are absent."""
    d = df.dropna(subset=["Arrivals", "Modal_Price"])
    if len(d) < 30:
        return None
    return float(d[["Arrivals", "Modal_Price"]].corr("spearman").iloc[0, 1])
