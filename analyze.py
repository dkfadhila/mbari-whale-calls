"""Step 5: statistics + figures from the cloud-side result CSVs. Writes results.json and PNG figures."""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
import statsmodels.formula.api as smf
from config import OUT_DIR

FIG = os.path.join(OUT_DIR, "figures")
os.makedirs(FIG, exist_ok=True)


def p(name):
    return os.path.join(OUT_DIR, name)


def main():
    f = pd.read_csv(p("features_2k.csv"))
    daily = f.groupby("date").agg(
        ci_fin20=("ci_fin20", "mean"), ci_blueB=("ci_blueB", "mean"), noise_db=("noise_db", "mean")
    ).reset_index()
    sst = pd.read_csv(p("sst.csv"))
    d = daily.merge(sst, on="date", how="inner").dropna()
    n_before = len(d)
    d = d[d["noise_db"] > -80].copy()  # near-silent days are recording faults (see timeseries figure)
    n_excluded = n_before - len(d)
    d["date"] = pd.to_datetime(d["date"])
    d["month"] = d["date"].dt.month
    d["year"] = d["date"].dt.year

    # seasonal anomalies: remove the mean annual cycle (by calendar month)
    for c in ["ci_fin20", "ci_blueB", "noise_db", "sst_c"]:
        d[c + "_anom"] = d[c] - d.groupby("month")[c].transform("mean")

    res = {"n_days": int(len(d)), "n_excluded_faulty": int(n_excluded),
           "years": [int(d.year.min()), int(d.year.max())], "corr": {}, "ols": {}}
    for y in ["ci_fin20", "ci_blueB"]:
        for x in ["sst_c", "noise_db"]:
            r_raw, p_raw = spearmanr(d[x], d[y])
            r_an, p_an = spearmanr(d[x + "_anom"], d[y + "_anom"])
            res["corr"][f"{y}~{x}"] = {"rho_raw": r_raw, "p_raw": p_raw, "rho_anom": r_an, "p_anom": p_an}
        m = smf.ols(f"{y} ~ sst_c + noise_db + C(month)", data=d).fit(cov_type="HC3")
        res["ols"][y] = {
            "coef_sst": m.params["sst_c"], "p_sst": m.pvalues["sst_c"],
            "coef_noise": m.params["noise_db"], "p_noise": m.pvalues["noise_db"], "r2": m.rsquared,
        }

    hb = p("humpback_16k.csv")
    if os.path.exists(hb):
        h = pd.read_csv(hb).groupby("date")["hb_frac"].mean().reset_index()
        hm = d.merge(h, on="date")
        res["humpback"] = {"n_days": int(len(hm))}
        if len(hm) > 5:
            for x in ["sst_c", "noise_db"]:
                r_, p_ = spearmanr(hm[x], hm["hb_frac"])
                res["humpback"][x] = {"rho": r_, "p": p_}

    # figures
    fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    ax[0].plot(d["date"], d["sst_c"], ".", ms=3); ax[0].set_ylabel("SST (°C)")
    ax[1].plot(d["date"], d["ci_fin20"], ".", ms=3, label="fin 20 Hz"); ax[1].plot(d["date"], d["ci_blueB"], ".", ms=3, label="blue B")
    ax[1].set_ylabel("call index (dB)"); ax[1].legend()
    ax[2].plot(d["date"], d["noise_db"], ".", ms=3, color="gray"); ax[2].set_ylabel("100–300 Hz level (rel. dB)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "timeseries.png"), dpi=160); plt.close(fig)

    fig, ax = plt.subplots(2, 2, figsize=(9, 7))
    for i, y in enumerate(["ci_fin20", "ci_blueB"]):
        for j, x in enumerate(["sst_c", "noise_db"]):
            ax[i][j].scatter(d[x + "_anom"], d[y + "_anom"], s=6, alpha=0.5)
            ax[i][j].set_xlabel(x + " anomaly"); ax[i][j].set_ylabel(y + " anomaly")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "anomaly_scatter.png"), dpi=160); plt.close(fig)

    with open(p("results.json"), "w") as fh:
        json.dump(res, fh, indent=2, default=float)
    d.to_csv(p("daily_merged.csv"), index=False)
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main()
