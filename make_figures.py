"""Publication figures (300 dpi, sized for a 14 cm wide column) from results/daily_merged.csv and results/results.json."""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(RES, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
})

d = pd.read_csv(os.path.join(RES, "daily_merged.csv"), parse_dates=["date"])
r = json.load(open(os.path.join(RES, "results.json")))

# Figure 1: time series (14.0 x 11.2 cm)
fig, ax = plt.subplots(3, 1, figsize=(14.0 / 2.54, 11.2 / 2.54), sharex=True)
ax[0].plot(d["date"], d["sst_c"], ".", ms=2.2, color="#1f4e79")
ax[0].set_ylabel("SST (°C)")
ax[1].plot(d["date"], d["ci_fin20"], ".", ms=2.2, color="#1f4e79", label="Fin 20 Hz")
ax[1].plot(d["date"], d["ci_blueB"], ".", ms=2.2, color="#d9822b", label="Blue B")
ax[1].set_ylabel("Call index (dB)")
ax[1].legend(loc="upper right", frameon=False, markerscale=3, ncol=2)
ax[2].plot(d["date"], d["noise_db"], ".", ms=2.2, color="0.35")
ax[2].set_ylabel("100–300 Hz level\n(relative dB)")
ax[2].set_xlabel("Year")
for a, t in zip(ax, "abc"):
    a.grid(alpha=0.25, lw=0.4)
    a.text(0.008, 0.9, f"({t})", transform=a.transAxes, fontsize=8, fontweight="bold", va="top")
fig.tight_layout(pad=0.4, h_pad=0.5)
fig.savefig(os.path.join(FIG, "timeseries.png"), dpi=300)
plt.close(fig)

# Figure 2: seasonal anomalies (14.0 x 10.89 cm)
fig, ax = plt.subplots(2, 2, figsize=(14.0 / 2.54, 10.89 / 2.54))
rows = [("ci_fin20", "Fin 20 Hz index anomaly (dB)"), ("ci_blueB", "Blue B index anomaly (dB)")]
cols = [("sst_c", "SST anomaly (°C)"), ("noise_db", "Noise proxy anomaly (relative dB)")]
tag = iter("abcd")
for i, (y, yl) in enumerate(rows):
    for j, (x, xl) in enumerate(cols):
        a = ax[i][j]
        a.scatter(d[x + "_anom"], d[y + "_anom"], s=4, alpha=0.55, color="#1f4e79", linewidths=0)
        a.axhline(0, color="0.6", lw=0.5)
        a.axvline(0, color="0.6", lw=0.5)
        c = r["corr"][f"{y}~{x}"]
        a.text(0.97, 0.05, f"ρ = {c['rho_anom']:.2f}, p = {c['p_anom']:.2f}", transform=a.transAxes,
               ha="right", va="bottom", fontsize=7.5, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
        a.text(0.02, 0.96, f"({next(tag)})", transform=a.transAxes, fontsize=8, fontweight="bold", va="top")
        a.set_xlabel(xl)
        a.set_ylabel(yl)
        a.grid(alpha=0.25, lw=0.4)
fig.tight_layout(pad=0.4, w_pad=0.8, h_pad=0.8)
fig.savefig(os.path.join(FIG, "anomaly_scatter.png"), dpi=300)
plt.close(fig)
print("figures written")
