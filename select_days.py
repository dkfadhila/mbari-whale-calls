"""Step 1: build the list of daily files to process (lists keys only, downloads nothing).

Key layout (from MBARI docs): YYYY/MM/MARS-YYYYMMDDT000000Z-2kHz.wav, one file per UTC day.
"""
import argparse
import csv
import os
from config import B2K, OUT_DIR
import s3util


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start-year", type=int, default=2016)
    ap.add_argument("--end-year", type=int, default=2025)
    ap.add_argument("--every", type=int, default=7, help="take every Nth available day")
    ap.add_argument("--bucket", default=B2K)
    a = ap.parse_args()

    keys = []
    for y in range(a.start_year, a.end_year + 1):
        for m in range(1, 13):
            keys += [k for k in s3util.list_keys(a.bucket, f"{y}/{m:02d}/") if k.endswith(".wav")]
    keys.sort()
    picked = keys[:: a.every]

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "days.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "key"])
        for k in picked:
            d = os.path.basename(k).split("-")[1][:8]  # YYYYMMDD
            w.writerow([f"{d[:4]}-{d[4:6]}-{d[6:]}", k])
    print(f"available={len(keys)} picked={len(picked)} -> {path}")


if __name__ == "__main__":
    main()
