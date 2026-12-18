"""Step 4: daily sea-surface temperature near Monterey Bay.

Source: NOAA CoastWatch ERDDAP, NOAA OISST v2.1 (0.25 degree daily), dataset ncdcOisst21Agg_LonPM180.
Fetched year by year with short timeouts so one slow request cannot stall the pipeline.
"""
import argparse
import io
import os
import pandas as pd
import requests
from config import OUT_DIR

LAT, LON = 36.625, -122.125  # nearest 0.25-degree ocean cell to the MARS hydrophone
BASE = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/ncdcOisst21Agg_LonPM180.csv"


def one_year(y):
    q = (f"?sst[({y}-01-01T12:00:00Z):1:({y}-12-31T12:00:00Z)][(0.0):1:(0.0)]"
         f"[({LAT}):1:({LAT})][({LON}):1:({LON})]")
    for attempt in range(3):
        try:
            r = requests.get(BASE + q, timeout=90)
            r.raise_for_status()
            df = pd.read_csv(io.StringIO(r.text), skiprows=[1])
            df["date"] = pd.to_datetime(df["time"]).dt.strftime("%Y-%m-%d")
            return df.rename(columns={"sst": "sst_c"})[["date", "sst_c"]]
        except Exception as e:
            print(f"{y} attempt {attempt + 1} failed: {e}")
    return pd.DataFrame(columns=["date", "sst_c"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start-year", type=int, default=2016)
    ap.add_argument("--end-year", type=int, default=2025)
    a = ap.parse_args()
    parts = [one_year(y) for y in range(a.start_year, a.end_year + 1)]
    df = pd.concat(parts, ignore_index=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    df.to_csv(os.path.join(OUT_DIR, "sst.csv"), index=False)
    print(f"rows={len(df)}")


if __name__ == "__main__":
    main()
