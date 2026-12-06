import numpy as np
import pandas as pd
import pytest
from src import data_collection as dc, evaluation, forecasting as fc, preprocessing as pp
from tests.synthetic import raw_history


@pytest.fixture(scope="module")
def synthetic(tmp_path_factory):
    folder = tmp_path_factory.mktemp("syn")
    raw_history("2019-01-01", "2020-12-31").to_parquet(folder / "s.parquet")
    raw = dc.load_raw(folder)
    return pp.clean(raw[raw.Source == "s.parquet"])[0]


def test_no_future_leakage_in_features(synthetic):
    cut = pd.Timestamp("2020-06-01")
    changed = synthetic.copy()
    changed.loc[changed.Date > cut, "Modal_Price"] *= 3
    a, b = fc.build_features(synthetic), fc.build_features(changed)
    cols = fc.NUMERIC + ["ma7"]
    pd.testing.assert_frame_equal(a[a.Date <= cut][cols].reset_index(drop=True), b[b.Date <= cut][cols].reset_index(drop=True))


def test_target_alignment(synthetic):
    t = fc.add_target(fc.build_features(synthetic), 7).dropna(subset=["actual"])
    gap = (t.target_date - t.Date).dt.days
    assert gap.between(7, 9).all()


def test_split_is_chronological(synthetic):
    frame = fc.add_target(fc.build_features(synthetic), 15)
    train, val, train_val, test, (c1, c2) = fc.split(frame, synthetic.Date.max())
    assert train.target_date.max() <= c1 < val.Date.min()
    assert val.target_date.max() <= c2 < test.Date.min()
    assert train_val.target_date.max() <= c2


def test_baselines_use_only_past(synthetic):
    f = fc.build_features(synthetic)
    rows = fc.add_target(f, 7).dropna(subset=["actual"]).tail(20)
    changed = f.copy(); changed.loc[changed.Date > rows.Date.max(), "price"] *= 5
    pd.testing.assert_frame_equal(fc.baseline_predictions(rows, f), fc.baseline_predictions(rows, changed))
    assert fc.baseline_predictions(rows, f)["Seasonal average (prior years)"].notna().all()


def test_short_history_blocks_long_horizons():
    df = pd.DataFrame({"Date": pd.date_range("2026-07-23", "2026-11-29")})
    e = fc.eligibility(df).set_index("horizon_days").eligible
    assert e[7] and e[15] and not e[30] and not e[60]
    assert not fc.eligibility(df.head(20)).eligible.any()


def test_metrics():
    m = evaluation.metrics([100, 200, 0], [110, 180, 5])
    assert m["MAE"] == pytest.approx(35 / 3) and m["MAPE_pct"] == pytest.approx(10)
    assert evaluation.metrics([np.nan], [1])["n"] == 0


def test_long_history_unlocks_long_horizons():
    """Regression: a fixed 28-day window once made 30/60-day horizons impossible forever."""
    df = pd.DataFrame({"Date": pd.date_range("2019-01-01", "2026-11-29")})
    assert fc.window_days(129) == 28 and fc.window_days(3000) == 365
    assert fc.eligibility(df).eligible.all()


def test_models_run_end_to_end_on_synthetic_long_horizons(synthetic, tmp_path, monkeypatch):
    from src import config
    monkeypatch.setattr(config, "MODELS", tmp_path)
    r = fc.run(synthetic, with_statistical=False)
    assert set(r["selected"].horizon) == {7, 15, 30, 60}
    assert (r["forecasts"].lower_80 <= r["forecasts"].upper_80).all()


def test_safety_gate_withholds_bad_forecasts():
    assert fc.passes_safety_check(40, 40, 0.83)
    assert not fc.passes_safety_check(63, 32, 0.83)   # worse than assuming no change
    assert not fc.passes_safety_check(40, 40, 0.18)   # range misses too often
