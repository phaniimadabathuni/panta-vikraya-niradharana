"""Cleaning. Suspicious values are FLAGGED, not silently deleted."""
import re
import numpy as np
import pandas as pd
from . import config

# Only spelling/punctuation variants of the SAME label are merged. Anything that might be a
# different variety (e.g. "1001" vs "MTU-1001", "BPT" vs "BPT 5204") is kept separate.
VARIETY_ALIASES = {"b p t": "BPT", "b.p.t": "BPT", "i.r. 64": "IR 64", "i.r.-64": "IR 64",
                   "ir-64": "IR 64", "mtu 1010": "MTU-1010", "mtu 1001": "MTU-1001", "b. t.": "BT"}

# Districts that became Telangana on 2 June 2014. Older "Andhra Pradesh" records include them.
TELANGANA = {"adilabad", "karimnagar", "khammam", "mahbubnagar", "mahabubnagar", "medak",
             "nalgonda", "nizamabad", "rangareddy", "ranga reddy", "warangal", "hyderabad"}


def clean_text(value):
    if pd.isna(value):
        return pd.NA
    return re.sub(r"\s+", " ", str(value)).strip()


def standard_variety(value):
    text = clean_text(value)
    return text if pd.isna(text) else VARIETY_ALIASES.get(text.lower(), text)


def standard_market(value):
    text = clean_text(value)
    if pd.isna(text):
        return text
    return re.sub(r"\s*\bapmc\b", " APMC", text, flags=re.I).strip()


def marketing_year(date: pd.Timestamp) -> str:
    """Kharif Marketing Season runs October to September."""
    start = date.year if date.month >= 10 else date.year - 1
    return f"{start}-{str(start + 1)[-2:]}"


def clean(raw: pd.DataFrame):
    """Return (clean_frame, audit_dictionary)."""
    df = raw.copy()
    audit = {"raw_rows": len(df)}
    for col in ["State", "District", "Commodity", "Grade"]:
        df[col] = df[col].map(clean_text)
    df["Variety_Raw"] = df["Variety"]
    df["Variety"] = df["Variety"].map(standard_variety).fillna("Unspecified")
    df["Grade"] = df["Grade"].fillna("Unspecified")
    df["Market"] = df["Market"].map(standard_market)
    for col in ["Min_Price", "Max_Price", "Modal_Price", "Arrivals"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    is_ap = df["State"].str.lower().eq("andhra pradesh").fillna(False)
    is_paddy = df["Commodity"].str.lower().str.contains("paddy", na=False)
    audit["non_ap_rows_removed"] = int((~is_ap).sum())
    audit["non_paddy_rows_removed"] = int((is_ap & ~is_paddy).sum())   # milled rice is not paddy
    df = df[is_ap & is_paddy].copy()
    df["Commodity"] = "Paddy"

    telangana = df["District"].str.lower().isin(TELANGANA)
    audit["telangana_district_rows_removed"] = int(telangana.sum())
    df = df[~telangana]

    missing = df[["Date", "District", "Market"]].isna().any(axis=1)
    audit["rows_missing_date_or_place_removed"] = int(missing.sum())
    df = df[~missing].sort_values(["Source_Priority"], kind="stable")

    key = ["Date"] + config.SERIES
    exact = df.duplicated(key + ["Min_Price", "Max_Price", "Modal_Price"])
    audit["duplicate_rows_same_prices"] = int(exact.sum())
    df = df[~exact].copy()
    # Same key, different price. Mirror C has modal only, so judge conflicts on the modal price.
    conflicts = df.groupby(key)["Modal_Price"].transform("nunique") > 1
    df["Flag_Source_Conflict"] = conflicts
    audit["keys_with_conflicting_modal_price"] = int(df[conflicts].drop_duplicates(key).shape[0])
    before = len(df)
    df = df.drop_duplicates(key, keep="first").copy()   # highest-priority source wins
    audit["further_same_key_rows_dropped"] = before - len(df)

    low, high = config.SETTINGS["plausible_price_range"]
    df["Flag_Invalid_Price"] = ~df["Modal_Price"].between(low, high)
    bad_order = ((df["Min_Price"] > df["Modal_Price"]) | (df["Modal_Price"] > df["Max_Price"])
                 | (df["Min_Price"] > df["Max_Price"]))
    df["Flag_MinMax_Inconsistent"] = bad_order.fillna(False).astype(bool)

    # Robust outlier flag inside each variety (median / MAD of log price).
    logp = np.log(df["Modal_Price"].where(~df["Flag_Invalid_Price"]))
    med = logp.groupby(df["Variety"]).transform("median")
    mad = (logp - med).abs().groupby(df["Variety"]).transform("median")
    z = 0.6745 * (logp - med) / mad.replace(0, np.nan)
    df["Flag_Outlier"] = (z.abs() > config.SETTINGS["outlier_robust_z"]).fillna(False)

    msp = pd.read_csv(config.EXTERNAL / "msp_paddy.csv").set_index("marketing_year")
    df["Marketing_Year"] = df["Date"].map(marketing_year)
    df["MSP"] = df["Marketing_Year"].map(msp["msp_common"])        # NaN when not verified
    df["MSP_Grade_A"] = df["Marketing_Year"].map(msp["msp_grade_a"])
    df = df.drop(columns="Source_Priority").sort_values(["Date"] + config.SERIES).reset_index(drop=True)
    audit["clean_rows"] = len(df)
    return df, audit


def usable(df: pd.DataFrame) -> pd.DataFrame:
    """Rows used in analysis: implausible prices excluded; statistical outliers retained."""
    return df[~df["Flag_Invalid_Price"]].copy()
