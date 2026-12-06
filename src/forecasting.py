"""Direct h-day-ahead forecasting with chronological train / validation / test splits.

Leakage rules
  * Features at origin date t use observations dated t or earlier only.
  * Training rows must have their TARGET date on or before the cutoff.
  * Validation/test origins are strictly after the cutoff used to fit the model.
  * Model choice uses validation only; test is reported once.
"""
import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from . import config, evaluation

MIN_WINDOW, MAX_WINDOW = 28, 365   # days in each of the validation and test windows


def window_days(span_days: int) -> int:
    """One sixth of the history, from 28 days up to a full year, so long horizons can be tested."""
    return int(min(MAX_WINDOW, max(MIN_WINDOW, span_days // 6)))
BASELINES = ["Last value", "Moving average (7 obs)", "Seasonal average (prior years)", "Linear trend (28 days)"]
ML = ["Linear regression", "Random forest", "Gradient boosting", "XGBoost"]
STATS = ["ARIMA(1,1,1)", "SARIMA(1,1,1)(1,0,0,7)", "Exponential smoothing (damped)"]
NUMERIC = ["price", "ret_lag1", "ret_lag2", "ret_lag3", "ret_lag7", "dev_ma7", "dev_ma14", "std7",
           "gap_prev", "dev_market_median", "price_to_msp", "month", "week", "dow", "year"]
CATEGORICAL = ["District", "Market", "Variety", "Grade"]


def eligibility(df, horizons=None) -> pd.DataFrame:
    """A horizon is allowed only if train and both evaluation windows are long enough."""
    horizons = horizons or config.SETTINGS["horizons_considered"]
    span = (df.Date.max() - df.Date.min()).days
    window = window_days(span)
    train_span = span - 2 * window
    rows = []
    for h in horizons:
        origins_window = window - h
        ok = origins_window >= 10 and train_span - h >= config.SETTINGS["min_training_span_days"] - h and train_span >= config.SETTINGS["min_training_span_days"]
        reason = "evaluable" if ok else (
            f"not evaluable: {window}-day windows leave {max(origins_window, 0)} origin days (need 10)"
            if origins_window < 10 else f"not evaluable: training span {train_span} days is too short")
        rows.append({"horizon_days": h, "eligible": ok, "reason": reason})
    return pd.DataFrame(rows)


def build_features(df) -> pd.DataFrame:
    """One row per (series, observation date)."""
    d = df.sort_values(config.SERIES + ["Date"]).copy()
    sizes = d.groupby(config.SERIES).Date.transform("size")
    # cross-market median of the same variety on the SAME day (known at the origin)
    market_median = d.groupby(["Variety", "Date"]).Modal_Price.transform("median")
    d["dev_market_median"] = d.Modal_Price / market_median - 1
    d = d[sizes >= config.SETTINGS["min_obs_per_series"]]
    parts = []
    for _, g in d.groupby(config.SERIES, sort=False):
        g = g.copy()
        p = g.Modal_Price
        for lag in (1, 2, 3, 7):                      # lags counted in observations
            g[f"ret_lag{lag}"] = p / p.shift(lag) - 1
        ma7 = p.rolling(7, min_periods=3).mean()
        g["ma7"] = ma7
        g["dev_ma7"] = p / ma7 - 1
        g["dev_ma14"] = p / p.rolling(14, min_periods=5).mean() - 1
        g["std7"] = p.pct_change().rolling(7, min_periods=3).std()
        g["gap_prev"] = g.Date.diff().dt.days
        parts.append(g)
    f = pd.concat(parts)
    f["price"] = f.Modal_Price
    f["price_to_msp"] = f.price / f.MSP
    f["month"], f["week"] = f.Date.dt.month, f.Date.dt.isocalendar().week.astype(int)
    f["dow"], f["year"] = f.Date.dt.dayofweek, f.Date.dt.year
    return f.reset_index(drop=True)


def add_target(features, h, tolerance=None) -> pd.DataFrame:
    """Target = first observation of the same series in [t+h, t+h+tolerance]. No filling."""
    tolerance = config.SETTINGS["target_tolerance_days"] if tolerance is None else tolerance
    left = features.assign(wanted=features.Date + pd.Timedelta(days=h)).sort_values("wanted")
    right = features[config.SERIES + ["Date", "price"]].rename(columns={"Date": "target_date", "price": "actual"}).sort_values("target_date")
    out = pd.merge_asof(left, right, left_on="wanted", right_on="target_date", by=config.SERIES,
                        direction="forward", tolerance=pd.Timedelta(days=tolerance))
    return out.sort_values(config.SERIES + ["Date"]).reset_index(drop=True)


def split(frame, end, window=None):
    window = window or window_days((end - frame.Date.min()).days)
    c2 = end - pd.Timedelta(days=window)
    c1 = c2 - pd.Timedelta(days=window)
    known = frame.dropna(subset=["actual"])
    return (known[known.target_date <= c1],
            known[(known.Date > c1) & (known.target_date <= c2)],
            known[known.target_date <= c2],
            known[known.Date > c2], (c1, c2))


def encode(frame, categories):
    x = frame[NUMERIC].astype(float).copy()
    for c in CATEGORICAL:
        x[c] = pd.Categorical(frame[c], categories=categories[c]).codes
    return x.replace([np.inf, -np.inf], np.nan).fillna(-999.0)


def make_models():
    from xgboost import XGBRegressor
    return {"Linear regression": LinearRegression(),
            "Random forest": RandomForestRegressor(n_estimators=150, min_samples_leaf=10, max_features=0.5, n_jobs=-1, random_state=42),
            "Gradient boosting": GradientBoostingRegressor(n_estimators=150, max_depth=3, learning_rate=0.03, loss="huber", random_state=42),
            "XGBoost": XGBRegressor(n_estimators=200, max_depth=3, learning_rate=0.03, subsample=0.8, colsample_bytree=0.8,
                                    objective="reg:pseudohubererror", random_state=42, n_jobs=4)}


def fit_predict(train, evaluate, categories):
    """ML models predict the relative change; Linear regression ignores arbitrary category codes."""
    y = (train.actual / train.price - 1).clip(-0.5, 0.5)
    xt, xe = encode(train, categories), encode(evaluate, categories)
    preds, fitted = {}, {}
    for name, model in make_models().items():
        cols = NUMERIC if name == "Linear regression" else list(xt.columns)
        model.fit(xt[cols], y)
        preds[name] = evaluate.price.to_numpy() * (1 + model.predict(xe[cols]))
        fitted[name] = (model, cols)
    return preds, fitted


def baseline_predictions(rows, history) -> pd.DataFrame:
    """history = all feature rows. Only rows dated <= each origin are used."""
    out = pd.DataFrame(index=rows.index)
    out["Last value"] = rows.price
    out["Moving average (7 obs)"] = rows.ma7.fillna(rows.price)
    groups = {k: g.set_index("Date").price for k, g in history.groupby(config.SERIES)}
    seasonal, trend = [], []
    for r in rows.itertuples():
        s = groups[(r.District, r.Market, r.Variety, r.Grade)][:r.Date]
        prior = s[(s.index.year < r.target_date.year) & (s.index.month == r.target_date.month)]
        seasonal.append(prior.mean() if len(prior) else np.nan)
        recent = s[r.Date - pd.Timedelta(days=28):]
        if len(recent) >= 5:
            x = (recent.index - r.Date).days.to_numpy(float)
            slope, intercept = np.polyfit(x, recent.to_numpy(), 1)
            trend.append(intercept + slope * (r.target_date - r.Date).days)
        else:
            trend.append(r.price)
    out["Seasonal average (prior years)"] = seasonal
    out["Linear trend (28 days)"] = trend
    return out


def statistical_predictions(rows, history, cutoff, min_obs=70) -> pd.DataFrame:
    """Per-series ARIMA/SARIMA (parameters fitted on data <= cutoff, then filtered forward to
    each origin) and damped exponential smoothing. Only well-observed series are modelled."""
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    out = pd.DataFrame(np.nan, index=rows.index, columns=STATS)
    groups = {k: g.set_index("Date").price for k, g in history.groupby(config.SERIES)}
    specs = {STATS[0]: dict(order=(1, 1, 1)), STATS[1]: dict(order=(1, 1, 1), seasonal_order=(1, 0, 0, 7))}
    for key, chunk in rows.groupby(config.SERIES):
        s = groups[key]
        if len(s) < min_obs:
            continue
        daily = s.asfreq("D")
        train = daily[:cutoff]
        if train.count() < 30:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fits = {}
            for name, spec in specs.items():
                try:
                    fits[name] = SARIMAX(train, enforce_stationarity=True, enforce_invertibility=True, **spec).fit(disp=False)
                except (ValueError, np.linalg.LinAlgError):
                    pass
            cache = {}
            for idx, r in chunk.iterrows():
                hist = daily[:r.Date]
                steps = (r.target_date - r.Date).days
                for name, res in fits.items():
                    if (name, r.Date) not in cache:
                        cache[name, r.Date] = res.apply(hist).forecast(10 + steps)
                    out.at[idx, name] = cache[name, r.Date].iloc[steps - 1]
                model = ExponentialSmoothing(hist.ffill().to_numpy(), trend="add", damped_trend=True, initialization_method="estimated").fit()
                out.at[idx, STATS[2]] = model.forecast(steps)[-1]
    return out


MIN_TEST_COVERAGE = 0.70     # a nominal 80% range that holds less than this is not trustworthy


def passes_safety_check(model_mae, last_value_mae, coverage) -> bool:
    """Deployment gate applied AFTER validation selection. It never switches to another model;
    it only withholds a forecast that failed on unseen data."""
    return bool(model_mae <= last_value_mae + 1e-9 and coverage >= MIN_TEST_COVERAGE)


def interval_quantiles(frame, model, level=0.8):
    rel = (frame.actual / frame[model] - 1).dropna()
    return float(rel.quantile((1 - level) / 2)), float(rel.quantile(1 - (1 - level) / 2))


def run(df, with_statistical=True):
    """Train, evaluate, select and forecast. Returns a dict of result tables."""
    elig = eligibility(df)
    features = build_features(df)
    categories = {c: sorted(features[c].unique()) for c in CATEGORICAL}
    end = df.Date.max()
    window = window_days((end - df.Date.min()).days)
    results = {"eligibility": elig}
    tables = {k: [] for k in ["metrics", "predictions", "selected", "forecasts", "by_group", "stat_subset", "splits"]}
    for h in elig[elig.eligible].horizon_days:
        h = int(h)
        frame = add_target(features, h)
        train, val, train_val, test, (c1, c2) = split(frame, end, window)
        if min(len(train), len(val), len(test)) < 50:
            elig.loc[elig.horizon_days == h, ["eligible", "reason"]] = [False, "not evaluable: fewer than 50 rows in a split"]
            continue
        tables["splits"].append({"horizon": h, "train_rows": len(train), "validation_rows": len(val), "test_rows": len(test),
                                 "train_target_end": c1.date(), "validation_target_end": c2.date(), "test_target_end": end.date()})
        evaluated = {}
        for name, fit_rows, eval_rows, cutoff in [("validation", train, val, c1), ("test", train_val, test, c2)]:
            preds, _ = fit_predict(fit_rows, eval_rows, categories)
            e = eval_rows[config.SERIES + ["Date", "target_date", "price", "actual"]].copy()
            e = e.join(baseline_predictions(eval_rows, features)).assign(**preds)
            if with_statistical:
                e = e.join(statistical_predictions(eval_rows, features, cutoff))
            evaluated[name] = e
            models = BASELINES + ML
            tables["metrics"].append(evaluation.table(e, models).assign(horizon=h, split=name))
            if with_statistical:
                sub = e.dropna(subset=STATS)
                if len(sub):
                    tables["stat_subset"].append(evaluation.table(sub, models + STATS).assign(horizon=h, split=name))
            tables["predictions"].append(e.assign(horizon=h, split=name))
        # selection on VALIDATION only
        v = evaluation.table(evaluated["validation"], BASELINES + ML).dropna(subset=["MAE"]).set_index("model")
        v = v[v.n == len(evaluated["validation"])]
        candidate = v.MAE.idxmin()
        gain = 1 - v.MAE[candidate] / v.MAE["Last value"]
        chosen = candidate if gain >= config.SETTINGS["model_min_improvement_over_naive"] else "Last value"
        low, high = interval_quantiles(evaluated["validation"], chosen)
        t = evaluated["test"]
        covered = ((t.actual >= t[chosen] * (1 + low) - 1e-9) & (t.actual <= t[chosen] * (1 + high) + 1e-9)).mean()
        test_tab = evaluation.table(t, [chosen, "Last value"])
        independent = window / h
        passed = passes_safety_check(test_tab.MAE.iloc[0], test_tab.MAE.iloc[1], covered)
        tables["selected"].append({"horizon": h, "selected_model": chosen, "best_validation_model": candidate,
            "validation_gain_vs_last_value_pct": round(100 * gain, 2), "test_MAE": round(test_tab.MAE.iloc[0], 2),
            "test_MAE_last_value": round(test_tab.MAE.iloc[1], 2), "test_MAPE_pct": round(test_tab.MAPE_pct.iloc[0], 2),
            "nominal_interval_pct": 80, "test_interval_coverage_pct": round(100 * covered, 1),
            "test_share_price_unchanged_pct": round(100 * np.isclose(t.actual, t.price).mean(), 1),
            "non_overlapping_test_windows": round(independent, 1),
            "test_window_days": window, "passed_safety_check": passed,
            "reliability": "weak" if independent < 3 else ("limited (test shorter than a year)" if window < 365 else "one year tested")})
        for col in ["Variety", "Market"]:
            for key, g in t.groupby(col):
                if len(g) >= 20:
                    m, n = evaluation.metrics(g.actual, g[chosen]), evaluation.metrics(g.actual, g["Last value"])
                    tables["by_group"].append({"horizon": h, "group_type": col, "group": key, "n": m["n"], "model": chosen,
                                               "MAE": m["MAE"], "MAPE_pct": m["MAPE_pct"], "MAE_last_value": n["MAE"]})
        # final forecasts: refit on every known target, forecast from each series' latest observation
        known = frame.dropna(subset=["actual"])
        latest = features.groupby(config.SERIES).tail(1)
        latest = latest[(end - latest.Date).dt.days <= 7].assign(target_date=lambda x: x.Date + pd.Timedelta(days=h))
        if chosen in ML:
            preds, fitted = fit_predict(known, latest, categories)
            point = preds[chosen]
            joblib.dump({"model": fitted[chosen][0], "columns": fitted[chosen][1], "categories": categories, "horizon": h},
                        config.MODELS / f"model_h{h}.joblib", compress=3)
        else:
            point = baseline_predictions(latest, features)[chosen].to_numpy()
            joblib.dump({"model": chosen, "horizon": h}, config.MODELS / f"model_h{h}.joblib")
        qlow, qhigh = interval_quantiles(pd.concat(evaluated.values()), chosen)   # all out-of-sample errors
        fc = latest[config.SERIES + ["Date", "target_date", "price"]].rename(columns={"Date": "origin_date", "price": "origin_price"})
        fc = fc.assign(passed_safety_check=passed, horizon=h, model=chosen, forecast=point, lower_80=point * (1 + qlow), upper_80=point * (1 + qhigh))
        # Pooled ranges can be too narrow for volatile labels: report each label's own record.
        t = t.assign(inside=(t.actual >= t[chosen] * (1 + low) - 1e-9) & (t.actual <= t[chosen] * (1 + high) + 1e-9),
                     fell=t.actual < t.price - 1e-9)
        record = t.groupby("Variety").agg(n=("inside", "size"), cover=("inside", "mean"), fell=("fell", "mean"))
        record = record[record.n >= 20]
        fc = fc.assign(variety_test_rows=fc.Variety.map(record.n),
                       variety_test_coverage_pct=(100 * fc.Variety.map(record.cover)).round(0),
                       variety_price_fell_pct=(100 * fc.Variety.map(record.fell)).round(0))
        tables["forecasts"].append(fc)
    for key, value in tables.items():
        if not value:
            results[key] = pd.DataFrame()
        elif isinstance(value[0], dict):
            results[key] = pd.DataFrame(value)
        else:
            results[key] = pd.concat(value, ignore_index=True)
    return results
