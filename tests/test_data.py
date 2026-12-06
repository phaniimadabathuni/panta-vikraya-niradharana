import numpy as np
import pandas as pd
import pytest
from src import data_collection as dc, data_validation as dv, preprocessing as pp, seasonal_analysis as sa
from tests.synthetic import raw_history


def row(**kw):
    base = dict(Date=pd.Timestamp("2026-10-01"), State="Andhra Pradesh", District="Guntur", Market="X APMC",
                Commodity="Paddy(Common)", Variety="BPT", Grade="FAQ", Min_Price=2300, Max_Price=2500,
                Modal_Price=2400, Arrivals=np.nan, Source="s", Source_Priority=1)
    return {**base, **kw}


def test_loads_bundled_raw_files():
    raw = dc.load_raw()
    assert len(raw) > 5000 and list(raw.columns) == dc.SCHEMA and raw.Date.notna().all()


def test_date_formats_are_not_swapped(tmp_path):
    for name, value in [("a.csv", "2026-08-05"), ("b.csv", "05/08/2026")]:
        raw_history().head(1).assign(Arrival_Date=value).to_csv(tmp_path / name, index=False)
    got = dc.load_raw(tmp_path)
    got = got[got.Source.isin(["a.csv", "b.csv"])].Date
    assert (got == pd.Timestamp("2026-08-05")).all()


def test_filtering_duplicates_and_flags():
    raw = pd.DataFrame([row(), row(Source_Priority=2), row(Source_Priority=3, Modal_Price=2450),
                        row(State="Punjab"), row(Commodity="Rice"), row(District="Warangal"),
                        row(Market="Y APMC", Modal_Price=1), row(Market="Z APMC", Min_Price=2600)])
    df, audit = pp.clean(raw)
    assert audit["non_ap_rows_removed"] == 1 and audit["non_paddy_rows_removed"] == 1
    assert audit["telangana_district_rows_removed"] == 1 and audit["duplicate_rows_same_prices"] == 1
    assert audit["keys_with_conflicting_modal_price"] == 1
    kept = df[df.Market == "X APMC"]
    assert len(kept) == 1 and kept.Modal_Price.iloc[0] == 2400 and kept.Flag_Source_Conflict.iloc[0]
    assert df[df.Market == "Y APMC"].Flag_Invalid_Price.all() and len(pp.usable(df)) == len(df) - 1
    assert df[df.Market == "Z APMC"].Flag_MinMax_Inconsistent.all()
    assert df.Arrivals.isna().all()                      # never invented
    assert df.Date.is_monotonic_increasing


def test_variety_names_not_over_merged():
    assert pp.standard_variety(" B P T ") == "BPT"
    assert pp.standard_variety("I.R.-64") == pp.standard_variety("I.R. 64")
    assert pp.standard_variety("1001") != pp.standard_variety("MTU-1001")
    assert pp.standard_variety("BPT") != pp.standard_variety("BPT 5204")


def test_msp_by_marketing_year_and_unverified_years_blank():
    df, _ = pp.clean(pd.DataFrame([row(Date=pd.Timestamp(d)) for d in ["2026-09-30", "2026-10-01", "2018-11-01"]]))
    msp = df.set_index("Date").MSP
    assert msp["2026-09-30"] == 2369 and msp["2026-10-01"] == 2441 and np.isnan(msp["2018-11-01"])


def test_single_day_data():
    df, _ = pp.clean(pd.DataFrame([row()]))
    assert dv.coverage(df)["calendar_days"] == 1
    assert not sa.seasonality_status(df)["sufficient"]
    assert sa.matched_market_change(df, "BPT").empty
    assert sa.decompose(sa.daily_median(df)) is None


def test_multi_year_path_on_synthetic_data(tmp_path):
    raw_history().to_parquet(tmp_path / "synthetic.parquet")
    raw = dc.load_raw(tmp_path)
    df, _ = pp.clean(raw[raw.Source == "synthetic.parquet"])
    assert sa.seasonality_status(df)["sufficient"]
    assert sa.decompose(sa.daily_median(df, "TEST-V1")) is not None
    real = sa.real_prices(df)
    assert real.Real_Modal_Price.notna().all()
    from src import greedy_analysis as ga
    res = ga.analyse_all(df, ga.Costs())
    assert res[res.Period_Type == "Year"].Complete_Year.all()
    months = ga.recurring_months(res)
    assert not months.empty


def test_cpi_base_and_missing_year():
    idx = sa.cpi_index()
    assert idx[2025] == pytest.approx(1) and idx[2024] < 1
    out = sa.real_prices(pd.DataFrame({"Date": [pd.Timestamp("2026-01-01")], "Modal_Price": [1]}))
    assert out.Real_Modal_Price.isna().all()


def test_downloader_filter():
    import importlib.util
    from src import config
    spec = importlib.util.spec_from_file_location("dl", config.ROOT / "scripts" / "download_history.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    d = raw_history().head(3)
    d.loc[0, "State"] = "Punjab"; d.loc[1, "Commodity"] = "Rice"
    assert len(mod.filter_frame(d)) == 1


def test_matched_change_skips_gaps():
    rows = [row(Date=pd.Timestamp(d)) for d in ["2026-01-05", "2026-02-05", "2026-07-05"]]
    df, _ = pp.clean(pd.DataFrame(rows))
    assert sa.matched_market_change(df, "BPT")["to"].tolist() == ["2026-02"]
