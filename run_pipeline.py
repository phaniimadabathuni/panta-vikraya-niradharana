#!/usr/bin/env python3
"""Rebuild everything from data/raw/.   Usage: python run_pipeline.py [--skip-statistical]"""
import argparse
import json
import time
import pandas as pd
from src import config, data_collection, preprocessing, data_validation, eda, seasonal_analysis as sa
from src import greedy_analysis as ga, forecasting
from src.reporting import write_reports


def main(with_statistical=True):
    start = time.time()
    for folder in [config.PROCESSED, config.CHARTS, config.REPORTS, config.PREDICTIONS, config.MODELS]:
        folder.mkdir(parents=True, exist_ok=True)
    for old in list(config.CHARTS.glob("*.png")) + list(config.MODELS.glob("*.joblib")) + list(config.PREDICTIONS.glob("*.csv")):
        old.unlink()
    print("1/6 loading and cleaning")
    raw = data_collection.load_raw()
    df, audit = preprocessing.clean(raw)
    df.to_parquet(config.PROCESSED / "paddy_clean.parquet", index=False)
    df.to_csv(config.PROCESSED / "paddy_clean.csv", index=False)
    data = preprocessing.usable(df)
    print("2/6 data-quality report")
    (config.REPORTS / "data_quality_report.md").write_text(data_validation.quality_report(raw, df, audit))
    print("3/6 buy/sell analysis")
    c = config.SETTINGS["illustrative_costs"]
    costs = ga.Costs(c["storage_per_qtl_month"], c["transport_per_qtl"], c["handling_per_qtl"],
                     c["weight_loss_pct_month"], c["interest_pct_year"])
    greedy = ga.analyse_all(data, costs)
    greedy.to_csv(config.PREDICTIONS / "buy_sell_all.csv", index=False)
    fixed = ga.analyse_all(data, costs, max_holding_days=30)
    fixed.to_csv(config.PREDICTIONS / "buy_sell_max30days.csv", index=False)
    print("4/6 analysis tables and charts")
    tables = {"yearly": eda.year_table(data), "quarterly": eda.quarter_table(data),
              "monthly": sa.monthly_table(data), "district": eda.group_table(data, ["District"]),
              "market": eda.group_table(data, ["District", "Market"]),
              "matched_change": pd.concat([sa.matched_market_change(data, v) for v in eda.top_varieties(data, 6)], ignore_index=True),
              "real_prices": sa.real_prices(data).groupby(["Variety", data.Date.dt.year.rename("Year")]).Real_Modal_Price.mean().reset_index()}
    for name, t in tables.items():
        t.to_csv(config.PREDICTIONS / f"table_{name}.csv", index=False)
    eda.make_charts(data, greedy)
    print("5/6 forecasting (a few minutes)")
    results = forecasting.run(data, with_statistical=with_statistical)
    for name, t in results.items():
        t.to_csv(config.PREDICTIONS / f"forecast_{name}.csv", index=False)
    summary = {**data_validation.coverage(data), "seasonality": sa.seasonality_status(data),
               "stl_available": sa.decompose(sa.daily_median(data)) is not None,
               "cpi_deflated_rows": int(sa.real_prices(data).Real_Modal_Price.notna().sum()),
               "arrival_rows": int(data.Arrivals.notna().sum()),
               "complete_series_years": int(greedy[(greedy.Policy == "gross") & greedy.Complete_Year].shape[0])}
    (config.PROCESSED / "summary.json").write_text(json.dumps(summary, indent=2))
    print("6/6 reports")
    write_reports(data, audit, summary, tables, greedy, fixed, results, costs)
    print(f"Done in {time.time() - start:.0f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-statistical", action="store_true")
    main(not parser.parse_args().skip_statistical)
