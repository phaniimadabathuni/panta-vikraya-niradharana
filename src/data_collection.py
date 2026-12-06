"""Load raw files (never modified) and map them to one schema.

Adapters:
  * three GitHub mirrors bundled in data/raw/
  * any extra file placed in data/raw/history/ (.parquet or .csv) that uses the AGMARKNET
    column names, e.g. the output of scripts/download_history.py
"""
import pandas as pd
from . import config

SCHEMA = ["Date", "State", "District", "Market", "Commodity", "Variety", "Grade",
          "Min_Price", "Max_Price", "Modal_Price", "Arrivals", "Source", "Source_Priority"]


def _standard(df, source, priority, date_format=None):
    df = df.copy()
    lookup = {c.lower(): c for c in df.columns}
    out = pd.DataFrame(index=df.index)
    for col in SCHEMA[1:-2]:
        out[col] = df[lookup[col.lower()]] if col.lower() in lookup else pd.NA
    date_col = next((lookup[k] for k in ("arrival_date", "date", "file_date", "price_date") if k in lookup), None)
    if date_col is None:
        raise ValueError(f"No date column found in {source}")
    raw = df[date_col]
    if date_format:
        out["Date"] = pd.to_datetime(raw, format=date_format, errors="coerce")
    elif pd.api.types.is_datetime64_any_dtype(raw):
        out["Date"] = raw
    else:  # ISO first, then Indian day-first dates
        text = raw.astype(str)
        iso = text.str.match(r"^\d{4}-\d{2}-\d{2}")
        out["Date"] = pd.to_datetime(text.where(iso), format="mixed", errors="coerce")
        out.loc[~iso, "Date"] = pd.to_datetime(text[~iso], format="mixed", dayfirst=True, errors="coerce")
    out["Source"] = source
    out["Source_Priority"] = priority
    return out[SCHEMA]


def load_raw(history_dir=None) -> pd.DataFrame:
    frames = []
    mirrors = [("mirror_a_herrrickshaw.csv.gz", 1, "%d/%m/%Y"),
               ("mirror_b_aajkamandi.csv.gz", 2, "%Y-%m-%d"),
               ("mirror_c_vivekg7.csv.gz", 3, "%Y-%m-%d")]
    for name, priority, fmt in mirrors:
        path = config.RAW / name
        if path.exists():
            df = pd.read_csv(path)
            if name.startswith("mirror_b"):
                df["arrival_date"] = df["file_date"]
            frames.append(_standard(df, name.split(".")[0], priority, fmt))
    history_dir = history_dir or config.RAW / "history"
    for path in sorted(history_dir.glob("*")):
        if path.suffix == ".parquet":
            frames.append(_standard(pd.read_parquet(path), path.name, 4))
        elif path.name.endswith((".csv", ".csv.gz")):
            frames.append(_standard(pd.read_csv(path), path.name, 4))
    if not frames:
        raise FileNotFoundError("No raw data found in data/raw/")
    return pd.concat(frames, ignore_index=True)
