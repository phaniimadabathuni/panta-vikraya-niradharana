#!/usr/bin/env python3
"""Create and EXECUTE the nine notebooks so their outputs are real."""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
SETUP = """import sys, pandas as pd
from pathlib import Path
from IPython.display import Image, display
ROOT = Path.cwd().parent
sys.path.insert(0, str(ROOT))
from src import *
from src import config, data_collection as dc, preprocessing as pp, data_validation as dv, eda, seasonal_analysis as sa, greedy_analysis as ga, forecasting as fc, evaluation
raw = dc.load_raw(); clean, audit = pp.clean(raw); df = pp.usable(clean)
def chart(name): display(Image(filename=str(config.CHARTS / name), width=900))
def result(name): return pd.read_csv(config.PREDICTIONS / name)"""
BOOKS = {
 "01_data_collection": ("Data collection. Sources and access results are in docs/data_sources.md.", ["print((config.RAW/'manifest.json').read_text())", "raw.groupby('Source').Date.agg(['min','max','size','nunique'])", "raw.Commodity.value_counts()"]),
 "02_data_quality": ("Data quality.", ["dv.coverage(df)", "(clean.isna().mean()*100).round(2)", "dv.cross_source_agreement(raw)", "clean.filter(like='Flag_').sum()"]),
 "03_data_cleaning": ("Cleaning decisions (see src/preprocessing.py).", ["pd.Series(audit)", "clean[clean.Variety_Raw.astype(str).str.strip()!=clean.Variety.astype(str)][['Variety_Raw','Variety']].drop_duplicates()", "clean.head()"]),
 "04_exploratory_analysis": ("Exploratory analysis. Run run_pipeline.py first.", [f"chart('{n}')" for n in ['01_daily_trend.png','02_monthly_trend.png','05_district_comparison.png','06_market_comparison.png','07_variety_comparison.png','08_min_max_modal.png','09_volatility.png']] + ["eda.group_table(df,['District']).head(30)"]),
 "05_yearwise_analysis": ("Year-wise analysis. Only a partial 2026 may be loaded.", ["eda.year_table(df).query('records >= 30')", "chart('03_year_comparison.png')"]),
 "06_seasonal_analysis": ("Seasonality, with the coverage gate.", ["sa.seasonality_status(df)", "chart('04_seasonal_heatmap.png')", "sa.matched_market_change(df,'BPT')", "print('STL possible:', sa.decompose(sa.daily_median(df)) is not None)", "print('Rows with CPI-adjusted price:', sa.real_prices(df).Real_Modal_Price.notna().sum())"]),
 "07_greedy_buy_sell_analysis": ("Hindsight oracle benchmark. NOT a tradable strategy.", ["ga.best_trade(pd.date_range('2020-01-01',periods=6),[7,1,5,3,6,4])  # illustrative example, not market data", "r = result('buy_sell_all.csv'); r.groupby(['Policy','Trade_Found']).size()", "ga.summarise_best(r[(r.Period_Type=='Year') & (r.Uses_Flagged_Price==False)], ['Variety'])", "chart('10_buy_sell_opportunity.png')"]),
 "08_machine_learning": ("Features, targets and chronological splits.", ["fc.eligibility(df)", "f = fc.build_features(df); f.shape", "frame = fc.add_target(f,7); tr,va,tv,te,cuts = fc.split(frame, df.Date.max()); print(len(tr),len(va),len(te),cuts)", "result('forecast_splits.csv')"]),
 "09_model_evaluation": ("Model evaluation.", ["result('forecast_selected.csv').T", "result('forecast_metrics.csv').round(2)", "result('forecast_stat_subset.csv').round(2)", "result('forecast_by_group.csv').round(2).head(30)"]),
}
for name, (intro, cells) in BOOKS.items():
    nb = nbf.v4.new_notebook(cells=[nbf.v4.new_markdown_cell(f"# {name}\n\n{intro}"), nbf.v4.new_code_cell(SETUP)] + [nbf.v4.new_code_cell(c) for c in cells])
    NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
    nbf.write(nb, ROOT / "notebooks" / f"{name}.ipynb")
    print("executed", name)
