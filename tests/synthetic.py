"""SYNTHETIC TEST DATA. Not market prices. Never used by the pipeline, reports or dashboard."""
import numpy as np
import pandas as pd


def raw_history(start="2015-01-01", end="2021-12-31", markets=("TestMarketA", "TestMarketB"),
                varieties=("TEST-V1", "TEST-V2"), seed=1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    dates = pd.date_range(start, end, freq="3D")
    for mi, market in enumerate(markets):
        for vi, variety in enumerate(varieties):
            price = 1500 + 100 * mi + 200 * vi + 150 * np.sin(2 * np.pi * (dates.dayofyear - 120) / 365) + rng.normal(0, 10, len(dates))
            for date, p in zip(dates, price):
                rows.append(("Andhra Pradesh", "TestDistrict", market, "Paddy(Common)", variety, "FAQ",
                             date.strftime("%Y-%m-%d"), p - 20, p + 20, p))
    return pd.DataFrame(rows, columns=["State", "District", "Market", "Commodity", "Variety", "Grade",
                                       "Arrival_Date", "Min_Price", "Max_Price", "Modal_Price"])
