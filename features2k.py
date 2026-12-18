"""Step 2 (GPU): per-hour whale call indices and ship-noise proxy from the 2 kHz daily files.

Downloads ONE day at a time to WORK_DIR/tmp on the VM, computes features with a GPU STFT,
appends rows to features_2k.csv and deletes the WAV. Resumable.
"""
import argparse
import csv
import os
import time
import numpy as np
import pandas as pd
import soundfile as sf
import torch
from config import B2K, CALL_BANDS, NOISE_BAND, OUT_DIR, TMP_DIR
import s3util

NFFT, HOP = 2048, 1024


def idx(freqs, lo, hi):
    return np.where((freqs >= lo) & (freqs <= hi))[0]


def hourly(x, fs, dev):
    win = torch.hann_window(NFFT, device=dev)
    freqs = np.fft.rfftfreq(NFFT, 1.0 / fs)
    rows = []
    n = len(x) // (fs * 3600)
    for h in range(n):
        seg = torch.from_numpy(x[h * fs * 3600:(h + 1) * fs * 3600].astype(np.float32)).to(dev)
        S = torch.stft(seg, NFFT, HOP, window=win, return_complex=True).abs().pow(2) + 1e-20
        row = {"hour": h}
        for name, (lo, hi) in CALL_BANDS.items():
            b = idx(freqs, lo, hi)
            ref = np.concatenate([idx(freqs, lo - 8, lo - 2), idx(freqs, hi + 2, hi + 8)])
            sig = 10 * torch.log10(S[b].mean(0))
            rf = 10 * torch.log10(S[ref].mean(0))
            snr = sig - rf
            row[f"ci_{name}"] = float(torch.quantile(snr, 0.9) - torch.quantile(snr, 0.5))
        nb = idx(freqs, *NOISE_BAND)
        row["noise_db"] = float(10 * torch.log10(S[nb].mean(0).median()))
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="process only first N days (cost test)")
    a = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    days = pd.read_csv(os.path.join(OUT_DIR, "days.csv"))
    out = os.path.join(OUT_DIR, "features_2k.csv")
    done = set(pd.read_csv(out)["date"]) if os.path.exists(out) else set()
    todo = [r for r in days.itertuples() if r.date not in done]
    if a.limit:
        todo = todo[: a.limit]
    print(f"device={dev} todo={len(todo)}")

    new = not os.path.exists(out)
    for r in todo:
        t0 = time.time()
        try:
            wav = s3util.fetch(B2K, r.key, TMP_DIR)
            x, fs = sf.read(wav, dtype="float32")
            rows = hourly(x, fs, dev)
        except Exception as e:  # keep going; log the failure
            print(f"FAIL {r.date}: {e}")
            continue
        finally:
            if "wav" in locals() and os.path.exists(wav):
                os.remove(wav)
        with open(out, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date"] + list(rows[0].keys()))
            if new:
                w.writeheader()
                new = False
            for row in rows:
                w.writerow({"date": r.date, **row})
        print(f"{r.date} ok {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
