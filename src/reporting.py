"""Markdown reports. Every number is computed from the current run."""
import pandas as pd
from . import config, greedy_analysis as ga, eda
from .data_validation import md_table


def msp_position(df) -> pd.DataFrame:
    """Where modal prices sat relative to common-paddy MSP (rows with a verified MSP only)."""
    d = df.dropna(subset=["MSP"]).assign(r=lambda x: x.Modal_Price / x.MSP - 1)
    rows = []
    for v in ["ALL"] + eda.top_varieties(d, 6):
        g = d if v == "ALL" else d[d.Variety == v]
        rows.append({"variety_label": v, "records": len(g),
                     "more_than_2pct_below_msp": round(100 * (g.r < -0.02).mean(), 1),
                     "within_2pct": round(100 * (g.r.abs() <= 0.02).mean(), 1),
                     "more_than_2pct_above": round(100 * (g.r > 0.02).mean(), 1)})
    return pd.DataFrame(rows)


def _r(t, n=2):
    return t.round(n) if len(t) else t


def write_reports(df, audit, summary, tables, greedy, fixed, results, costs):
    R = config.REPORTS
    period = f"{summary['first_date']} to {summary['last_date']}"

    yearly = ("# Year-wise analysis\n\n" f"Loaded data: {period}. A year is *complete* only with "
              f">= {config.SETTINGS['complete_year_min_months']} months and >= {config.SETTINGS['complete_year_min_obs']} observations per series. "
              f"Complete series-years found: **{summary['complete_series_years']}**.\n\n"
              + md_table(tables["yearly"][tables["yearly"].records >= 30])
              + "\n## Quarterly (labels with >= 30 records; quarters may be partial)\n\n"
              + md_table(tables["quarterly"][tables["quarterly"].records >= 30]))
    (R / "yearwise_report.md").write_text(yearly)

    m = tables["monthly"]
    m = m[m.Variety.isin(eda.top_varieties(df, 6))]
    seasonal = ("# Seasonal analysis\n\n" f"**{summary['seasonality']['message']}**\n\n"
                f"STL decomposition available: {summary['stl_available']} (needs 36 months). "
                f"Rows deflated to real prices: {summary['cpi_deflated_rows']} (CPI file ends 2025). "
                f"Rows with arrivals: {summary['arrival_rows']}, so arrival effects cannot be examined.\n\n"
                "## Monthly values observed (descriptive only)\n\n" + md_table(m)
                + "\n## Matched-series month-on-month change\n"
                "Only series seen in both months. Compare with the simple averages above: differences there can come "
                "from a change in which markets reported.\n\n" + md_table(tables["matched_change"])
                + "\n## Position relative to MSP (% of records)\n"
                "This is descriptive. A price below MSP may reflect quality or moisture; the data cannot say why.\n\n"
                + md_table(msp_position(df)))
    (R / "seasonal_report.md").write_text(seasonal)

    cols = ["District", "Market", "Variety", "Grade", "Period", "Policy", "buy_date", "buy_price", "sell_date",
            "sell_price", "gross_spread", "net_profit", "return_pct", "holding_days", "Uses_Flagged_Price"]
    def top(res, by, n=10):
        t = ga.summarise_best(res[res.Period_Type == "Year"] if by != ["Season"] else res[res.Period_Type == "Season"].rename(columns={"Period": "Season", "Period_Type": "x"}), by)
        if by == ["Season"]:
            t = t.rename(columns={"Season": "Period"})
        t = t[[c for c in cols if c in t]].head(n).copy()
        for c in ["buy_date", "sell_date"]:
            if c in t:
                t[c] = pd.to_datetime(t[c]).dt.date
        return _r(t)
    stats = []
    for label, res in [("no holding limit", greedy), ("hold <= 30 days", fixed)]:
        y = res[res.Period_Type == "Year"]
        for policy, g in y.groupby("Policy"):
            f = g[g.Trade_Found]
            stats.append({"holding": label, "policy": policy, "series": len(g), "series_with_positive_trade": len(f),
                          "median_net_per_qtl": round(f.net_profit.median(), 1), "median_holding_days": f.holding_days.median(),
                          "pct_using_flagged_price": round(100 * f.Uses_Flagged_Price.astype(bool).mean(), 1)})
    bs = ("# Historical buy/sell analysis (HINDSIGHT ORACLE)\n\n"
          "> These trades assume the future was known. They are an upper benchmark on past spreads, **not** a strategy "
          "and not achievable income. Modal prices are not guaranteed quotes.\n\n"
          f"Window: {period} (partial year). Illustrative cost assumptions, not measured: `{costs}`.\n\n"
          "Medians below cover only series where a positive trade existed.\n\n## Summary\n\n" + md_table(pd.DataFrame(stats))
          + "\n## Largest per variety label\n\n" + md_table(top(greedy, ["Variety"], 16))
          + "\n## Largest per variety label, excluding trades that touch a flagged price\n"
            "Many of the largest spreads above depend on outlier or conflicting records. This table is the more cautious view "
            "(unflagged does not mean verified).\n\n"
          + md_table(top(greedy[greedy.Uses_Flagged_Price.eq(False)], ["Variety"], 16))
          + "\n## Largest per market (top 10)\n\n" + md_table(top(greedy, ["District", "Market"], 10))
          + "\n## Largest per season window\n\n" + md_table(top(greedy, ["Season"], 6))
          + "\n## Largest with a 30-day holding limit\n\n" + md_table(top(fixed, ["Variety"], 8))
          + "\n## Recurring buy/sell months\n\n"
          + (md_table(ga.recurring_months(greedy).reset_index()) if len(ga.recurring_months(greedy)) else
             f"Not reported: needs complete series-years from at least {config.SETTINGS['seasonality_min_years']} different years.\n")
          + "\nAll per-series results: `outputs/predictions/buy_sell_all.csv`.\n")
    (R / "buy_sell_report.md").write_text(bs)

    parts = ["# Model comparison\n\n## Horizon eligibility\n\n", md_table(results["eligibility"]),
             "\n## Chronological splits\n\n", md_table(results["splits"]),
             "\n## Selection (made on validation only; test reported afterwards)\n\n", md_table(results["selected"]),
             "\n## All baselines and ML models, full panel\n\nR2_level is inflated by price differences between series; R2_change measures skill at predicting movement. "
             "The seasonal-average baseline has n=0 when there is no prior year.\n\n",
             md_table(_r(results["metrics"], 3))]
    if len(results.get("stat_subset", [])):
        parts += ["\n## Statistical models: common subset of well-observed series (same rows for every model)\n\n", md_table(_r(results["stat_subset"], 3))]
    if len(results.get("by_group", [])):
        g = results["by_group"].sort_values(["horizon", "group_type", "n"], ascending=[True, True, False])
        parts += ["\n## Test error by variety and market (groups with >= 20 test rows)\n\n", md_table(_r(g))]
    parts.append("\n## LSTM\n\nNot run. About four months of irregular series is too little to train or fairly evaluate a recurrent network.\n")
    (R / "model_comparison.md").write_text("".join(parts))

    findings = key_findings(df, summary, tables, results) + msp_step_finding(df, greedy)
    (R / "key_findings.md").write_text("# Key findings\n\n" + "".join(f"- {x}\n" for x in findings))
    template = (config.ROOT / "docs" / "final_report_template.md")
    if template.exists():
        text = template.read_text()
        values = {"PERIOD": period, "FINDINGS": "".join(f"- {x}\n" for x in findings),
                  "COVERAGE": md_table(pd.DataFrame([(k, v) for k, v in summary.items() if k != "seasonality"], columns=["measure", "value"])),
                  "AUDIT": md_table(pd.DataFrame(audit.items(), columns=["step", "rows"])),
                  "SEASONAL": summary["seasonality"]["message"], "BUYSELL": md_table(pd.DataFrame(stats)),
                  "ELIGIBILITY": md_table(results["eligibility"]), "SELECTED": md_table(results["selected"]),
                  "MSPTABLE": md_table(msp_position(df))}
        for k, v in values.items():
            text = text.replace("{{" + k + "}}", v)
        (R / "final_report.md").write_text(text)


def key_findings(df, summary, tables, results) -> list:
    out = [f"{summary['records']:,} usable records, {summary['first_date']} to {summary['last_date']}: "
           f"{summary['districts']} districts, {summary['markets']} markets, {summary['varieties']} variety labels. "
           "The 2006-2025 target is covered only for years present in this range."]
    if not summary["seasonality"]["sufficient"]:
        out.append("No recurring seasonal buy or sell month can be established from the loaded data.")
    mp = msp_position(df)
    if len(mp):
        a = mp.iloc[0]
        out.append(f"Against common-paddy MSP, {a.within_2pct}% of records were within 2%, "
                   f"{a.more_than_2pct_below_msp}% more than 2% below and {a.more_than_2pct_above}% more than 2% above (cause not identified).")
    mc = tables["matched_change"]
    if len(mc):
        out.append(f"In {int((mc.median_change_pct.abs() < 0.5).sum())} of {len(mc)} matched month-to-month comparisons (top variety labels), "
                   "the median same-series change was under 0.5%.")
    for r in results["selected"].itertuples():
        verdict = ("no tested model beat 'last observed price' by the required margin on validation"
                   if r.selected_model == "Last value" else f"{r.selected_model} was selected")
        out.append(f"{r.horizon}-day forecast: {verdict}. Test MAE Rs {r.test_MAE}/qtl, MAPE {r.test_MAPE_pct}%; "
                   f"{'passed' if r.passed_safety_check else 'FAILED'} the test safety check; {r.test_share_price_unchanged_pct}% of test prices were unchanged; the nominal 80% interval covered {r.test_interval_coverage_pct}%. Reliability: {r.reliability}.")
    return out


def msp_step_finding(df, greedy) -> list:
    """How many hindsight gains are exactly the change from one season's MSP to the next."""
    msp = pd.read_csv(config.EXTERNAL / "msp_paddy.csv").set_index("marketing_year").msp_common
    from .preprocessing import marketing_year
    f = greedy[(greedy.Policy == "gross") & (greedy.Period_Type == "Year") & greedy.Trade_Found]
    if f.empty:
        return []
    buy = pd.to_datetime(f.buy_date).map(marketing_year).map(msp)
    sell = pd.to_datetime(f.sell_date).map(marketing_year).map(msp)
    n = int(((f.buy_price == buy) & (f.sell_price == sell) & (sell > buy)).sum())
    if not n:
        return []
    return [f"{n} of {len(f)} profitable hindsight trades (before costs) bought at exactly the old season's MSP and sold at "
            "exactly the new one. These gains coincide with the 1 October change of marketing season and should not be read as "
            "an ordinary seasonal price rise; the data cannot establish the cause."]
