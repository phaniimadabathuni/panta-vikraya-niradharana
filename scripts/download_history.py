#!/usr/bin/env python3
"""Download the long history and keep only Andhra Pradesh paddy rows.

RUN THIS ON A COMPUTER THAT CAN REACH huggingface.co.
It could NOT be run against the real dataset in the build environment (host blocked), so treat
the first run as untested against the live files and read the printed summary carefully.

Dataset: DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026 (third-party compilation of
AGMARKNET data; its card lists licence "other" and cites GODL-India).

    pip install huggingface_hub pyarrow pandas
    python scripts/download_history.py --start 2006 --end 2026
    python run_pipeline.py
"""
import argparse, json, re, sys
from datetime import date
from pathlib import Path
import pandas as pd

REPO = "DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "history"


def filter_frame(df: pd.DataFrame) -> pd.DataFrame:
    mask = (df["State"].astype(str).str.strip().str.lower().eq("andhra pradesh")
            & df["Commodity"].astype(str).str.lower().str.contains("paddy"))
    return df[mask]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=2006)
    ap.add_argument("--end", type=int, default=2026)
    args = ap.parse_args()
    from huggingface_hub import HfApi, hf_hub_download
    info = HfApi().dataset_info(REPO)
    files = [s.rfilename for s in info.siblings if s.rfilename.endswith(".parquet")]
    print(f"Found {len(files)} parquet files, revision {info.sha}")
    frames, skipped = [], []
    for name in files:
        years = re.findall(r"(?<!\d)(20\d\d)(?!\d)", Path(name).name)
        if years and not args.start <= int(years[-1]) <= args.end:
            continue
        try:
            df = filter_frame(pd.read_parquet(hf_hub_download(REPO, name, repo_type="dataset", revision=info.sha)))
        except Exception as exc:  # report and continue
            skipped.append(f"{name}: {exc}")
            continue
        df = df[pd.to_datetime(df["Arrival_Date"]).dt.year.between(args.start, args.end)]
        print(f"{name}: {len(df):,} AP paddy rows")
        frames.append(df)
    if skipped:
        print("SKIPPED:", *skipped, sep="\n  ")
    if not frames or not sum(map(len, frames)):
        sys.exit("No Andhra Pradesh paddy rows found. Check the dataset schema.")
    out = pd.concat(frames, ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT / "hf_ap_paddy.parquet", index=False)
    years = pd.to_datetime(out["Arrival_Date"]).dt.year.value_counts().sort_index()
    (OUT / "hf_manifest.txt").write_text(json.dumps({"repo": REPO, "revision": info.sha,
        "retrieved": str(date.today()), "rows": len(out), "rows_by_year": {int(k): int(v) for k, v in years.items()},
        "skipped": skipped}, indent=2))
    print(years.to_string(), f"\nSaved {len(out):,} rows. Now run: python run_pipeline.py")


if __name__ == "__main__":
    main()
