"""Forecast metrics."""
import numpy as np
import pandas as pd


def metrics(actual, predicted, origin_price=None) -> dict:
    a, p = np.asarray(actual, float), np.asarray(predicted, float)
    ok = ~(np.isnan(a) | np.isnan(p))
    a, p = a[ok], p[ok]
    if not len(a):
        return {"n": 0, "MAE": np.nan, "RMSE": np.nan, "MAPE_pct": np.nan, "R2_level": np.nan, "R2_change": np.nan}
    err = a - p
    nonzero = np.abs(a) > 1.0                       # guard against division by ~0
    def r2(y, yhat):
        denom = np.sum((y - y.mean()) ** 2)
        return np.nan if len(y) < 2 or denom == 0 else 1 - np.sum((y - yhat) ** 2) / denom
    out = {"n": int(len(a)), "MAE": np.abs(err).mean(), "RMSE": np.sqrt((err ** 2).mean()),
           "MAPE_pct": 100 * np.mean(np.abs(err[nonzero] / a[nonzero])) if nonzero.any() else np.nan,
           "R2_level": r2(a, p), "R2_change": np.nan}
    if origin_price is not None:
        o = np.asarray(origin_price, float)[ok]
        out["R2_change"] = r2(a - o, p - o)         # skill at predicting the CHANGE
    return out


def table(frame: pd.DataFrame, model_columns, reference="Last value") -> pd.DataFrame:
    rows = []
    for m in model_columns:
        r = metrics(frame.actual, frame[m], frame.price)
        both = frame[list(dict.fromkeys([m, reference, "actual"]))].dropna()
        if len(both):
            base = np.abs(both.actual - both[reference]).mean()
            r["skill_vs_last_value_pct"] = 100 * (1 - np.abs(both.actual - both[m]).mean() / base) if base else np.nan
        rows.append({"model": m, **r})
    return pd.DataFrame(rows)
