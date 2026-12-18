"""Step 3 (GPU, optional): humpback song score from the 16 kHz files with Google's TF Hub model.

Model facts from MBARI docs: https://tfhub.dev/google/humpback_whale/1, input 10 kHz,
context width 39124 samples. The call signature below follows the public model card and has
NOT been run yet: if it errors on the VM, fix here first (small test: --limit 1).
"""
import argparse
import csv
import os
import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import resample_poly
from config import B16K, OUT_DIR, TMP_DIR
import s3util

CONTEXT_STEP = 10000  # 1 s step at 10 kHz
THRESH = 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--every-nth-sampled-day", type=int, default=13, help="thin days.csv further (16 kHz days are ~4 GB)")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    import tensorflow as tf
    import tensorflow_hub as hub
    score_fn = hub.load("https://tfhub.dev/google/humpback_whale/1").signatures["score"]

    days = pd.read_csv(os.path.join(OUT_DIR, "days.csv"))
    days = days.iloc[:: a.every_nth_sampled_day]
    if a.limit:
        days = days.iloc[: a.limit]
    out = os.path.join(OUT_DIR, "humpback_16k.csv")
    done = set(pd.read_csv(out)["date"]) if os.path.exists(out) else set()
    new = not os.path.exists(out)

    for r in days.itertuples():
        if r.date in done:
            continue
        key16 = r.key.replace("2kHz", "16kHz")
        try:
            wav = s3util.fetch(B16K, key16, TMP_DIR)
            x, fs = sf.read(wav, dtype="float32")
            rows = []
            for h in range(len(x) // (fs * 3600)):
                seg = x[h * fs * 3600:(h + 1) * fs * 3600]
                seg = resample_poly(seg, 5, 8)  # 16 kHz -> 10 kHz
                scores = score_fn(waveform=tf.constant(seg[:, None]), context_step_samples=CONTEXT_STEP)
                s = list(scores.values())[0].numpy().ravel()
                rows.append({"hour": h, "hb_frac": float((s > THRESH).mean()), "hb_mean": float(s.mean())})
        except Exception as e:
            print(f"FAIL {r.date}: {e}")
            continue
        finally:
            if "wav" in locals() and os.path.exists(wav):
                os.remove(wav)
        with open(out, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date", "hour", "hb_frac", "hb_mean"])
            if new:
                w.writeheader()
                new = False
            for row in rows:
                w.writerow({"date": r.date, **row})
        print(f"{r.date} ok")


if __name__ == "__main__":
    main()
