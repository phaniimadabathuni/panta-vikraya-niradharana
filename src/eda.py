"""Exploratory tables and the static charts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from . import config, seasonal_analysis as sa

GREEN, GOLD, BROWN = "#2f6b3f", "#b7791f", "#6b4f2f"


def top_varieties(df, n=4):
    return df.Variety.value_counts().head(n).index.tolist()


def year_table(df):
    t = df.groupby(["Variety", df.Date.dt.year.rename("Year")]).Modal_Price.agg(
        average="mean", minimum="min", maximum="max", std="std", records="size").reset_index()
    t["price_range"] = t.maximum - t.minimum
    prev = t.groupby("Variety")
    consecutive = prev.Year.diff() == 1
    t["yoy_growth_pct"] = (prev.average.pct_change() * 100).where(consecutive)
    return t.round(2)


def quarter_table(df):
    return df.groupby(["Variety", df.Date.dt.to_period("Q").astype(str).rename("Quarter")]).Modal_Price.agg(
        average="mean", median="median", records="size").reset_index().round(2)


def group_table(df, by):
    t = df.groupby(by + ["Variety"]).Modal_Price.agg(median="median", mean="mean", std="std",
                                                     records="size").reset_index()
    t["cv_pct"] = 100 * t["std"] / t["mean"]
    return t[t.records >= config.SETTINGS["min_obs_per_series"]].round(2).sort_values(
        ["Variety", "median"], ascending=[True, False])


def _save(fig, name):
    span = fig._span
    fig.text(0.01, 0.005, f"{config.SOURCE_NOTE}. Data: {span}.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(config.CHARTS / name, dpi=140)
    plt.close(fig)


def _figure(span, **kw):
    fig, ax = plt.subplots(figsize=kw.pop("figsize", (11, 5.5)), **kw)
    fig._span = span
    return fig, ax


def make_charts(df, greedy: pd.DataFrame):
    span = f"{df.Date.min():%d %b %Y} to {df.Date.max():%d %b %Y}"
    vs = top_varieties(df)
    ylabel = "Modal price (Rs per quintal)"

    fig, ax = _figure(span)
    for v in vs:
        ax.plot(sa.daily_median(df, v).asfreq("D"), label=v, marker=".", ms=3)
    ax.set(title="1. Daily median modal price by variety label", xlabel="Date", ylabel=ylabel); ax.legend()
    _save(fig, "01_daily_trend.png")

    m = df.assign(Month=df.Date.dt.to_period("M").astype(str))
    fig, ax = _figure(span)
    m[m.Variety.isin(vs)].pivot_table(index="Month", columns="Variety", values="Modal_Price", aggfunc="mean").plot(ax=ax, marker="o")
    ax.set(title="2. Monthly average modal price (first and last months may be partial)", ylabel=ylabel)
    _save(fig, "02_monthly_trend.png")

    fig, ax = _figure(span)
    yt = year_table(df); yt = yt[yt.Variety.isin(vs)]
    yt.pivot(index="Variety", columns="Year", values="average").plot.bar(ax=ax, color=None, rot=0)
    ax.set(title="3. Year-wise average (partial years are not comparable)", ylabel=ylabel)
    _save(fig, "03_year_comparison.png")

    heat = df[df.Variety == vs[0]].pivot_table(index=df.Date.dt.year, columns=df.Date.dt.month,
                                               values="Modal_Price", aggfunc="median").reindex(columns=range(1, 13))
    fig, ax = _figure(span, figsize=(11, max(3.5, 0.4 * len(heat) + 2)))
    sns.heatmap(heat, annot=True, fmt=".0f", cmap="YlGn", ax=ax, cbar_kws={"label": "Rs per quintal"})
    ax.set(title=f"4. Year x month median, variety '{vs[0]}' (blank = no data)", xlabel="Month", ylabel="Year")
    _save(fig, "04_seasonal_heatmap.png")

    d = df[df.Variety == vs[0]]
    for num, col, count, name in [(5, "District", 15, "05_district_comparison.png"), (6, "Market", 20, "06_market_comparison.png")]:
        sizes = d.groupby(col).size(); keep = sizes[sizes >= 15].nlargest(count).index
        order = d[d[col].isin(keep)].groupby(col).Modal_Price.median().sort_values(ascending=False).index
        fig, ax = _figure(span, figsize=(11, 7))
        sns.boxplot(data=d[d[col].isin(keep)], y=col, x="Modal_Price", order=order, color="#a8c69f", ax=ax)
        ax.set(title=f"{num}. {col} comparison for variety '{vs[0]}' (at least 15 records)", xlabel=ylabel, ylabel=col)
        _save(fig, name)

    fig, ax = _figure(span)
    top = top_varieties(df, 12)
    sns.boxplot(data=df[df.Variety.isin(top)], y="Variety", x="Modal_Price", order=top, color="#e0c285", ax=ax)
    ax.set(title="7. Variety-label comparison (market mix differs between labels)", xlabel=ylabel, ylabel="Variety label")
    _save(fig, "07_variety_comparison.png")

    g = d.groupby("Date")[["Min_Price", "Modal_Price", "Max_Price"]].median().asfreq("D")
    fig, ax = _figure(span)
    for col, colour in zip(g.columns, [GOLD, GREEN, BROWN]):
        ax.plot(g[col], label=col.replace("_", " "), color=colour)
    ax.set(title=f"8. Median of market minimum, modal and maximum prices, '{vs[0]}'", xlabel="Date", ylabel="Rs per quintal"); ax.legend()
    _save(fig, "08_min_max_modal.png")

    fig, ax = _figure(span)
    for v in vs:
        ax.plot(sa.rolling_stats(sa.daily_median(df, v)).volatility_pct, label=v)
    ax.set(title="9. Rolling volatility: std of observation-to-observation % change (14-day window)\nincludes changes in which markets reported",
           xlabel="Date", ylabel="Volatility (%)"); ax.legend()
    _save(fig, "09_volatility.png")

    found = greedy[(greedy.Policy == "gross") & greedy.Trade_Found & (greedy.Period_Type == "Year")]
    found = found[~found.Uses_Flagged_Price.astype(bool)]
    if len(found):
        best = found.sort_values("gross_spread", ascending=False).iloc[0]
        s = df[(df[config.SERIES] == best[config.SERIES]).all(axis=1) & (df.Date.dt.year == int(best.Period))].set_index("Date").Modal_Price
        fig, ax = _figure(span)
        ax.plot(s, color=BROWN, marker=".")
        ax.scatter([best.buy_date], [best.buy_price], color=GREEN, s=110, label="lowest earlier price (buy)", zorder=3)
        ax.scatter([best.sell_date], [best.sell_price], color="#b23b2e", s=110, label="later high (sell)", zorder=3)
        ax.set(title="10. Largest unflagged HINDSIGHT spread (not a forecastable strategy)\n" + " | ".join(best[config.SERIES].astype(str)),
               xlabel="Date", ylabel=ylabel); ax.legend()
        _save(fig, "10_buy_sell_opportunity.png")
