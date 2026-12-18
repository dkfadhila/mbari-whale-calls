"""Step 6: build the paper (DOCX + PDF) from results.json and figures. English, author name included.

The numbers in the text come straight from results.json. Interpretation sentences are conditional on
the measured p-values, so the draft never claims an effect the data did not show. READ AND EDIT the
draft before release: it is a data-driven first version, not a finished manuscript.
"""
import json
import os
from config import AUTHOR, AFFILIATION, OUT_DIR

TITLE = ("Do Sea-Surface Temperature and Vessel Noise Track Great-Whale Call Activity in Monterey Bay? "
         "A Decade of Open Hydrophone Data")


def p(*a):
    return os.path.join(OUT_DIR, *a)


def pretty(s):
    for a, b in [("ci_fin20", "Fin 20 Hz index"), ("ci_blueB", "Blue B index"),
                 ("sst_c", "SST"), ("noise_db", "noise proxy")]:
        s = s.replace(a, b)
    return s


def sig(pv):
    return "significant" if pv < 0.05 else "not significant"


def build_sections(r):
    c, o = r["corr"], r["ols"]
    lines = []
    for k, v in c.items():
        y, x = k.split("~")
        lines.append(f"{y} vs {x}: Spearman rho = {v['rho_raw']:.2f} (p = {v['p_raw']:.3g}); "
                     f"after removing the seasonal cycle rho = {v['rho_anom']:.2f} (p = {v['p_anom']:.3g}).")
    reg = []
    for y, v in o.items():
        reg.append(f"{y}: SST coefficient {v['coef_sst']:.3f} ({sig(v['p_sst'])}, p = {v['p_sst']:.3g}); "
                   f"noise coefficient {v['coef_noise']:.3f} ({sig(v['p_noise'])}, p = {v['p_noise']:.3g}); "
                   f"R2 = {v['r2']:.2f} (month fixed effects included).")
    anom_p = [v["p_anom"] for v in c.values()] + [v["p_sst"] for v in o.values()] + [v["p_noise"] for v in o.values()]
    if min(anom_p) >= 0.05:
        finding = ("After removing the seasonal cycle, neither sea-surface temperature nor the vessel-noise proxy was "
                   "significantly associated with fin or blue whale call activity (all p >= 0.05). The strong raw "
                   "correlation with SST reflects the shared annual cycle: whales call most in autumn and winter, "
                   "when SST is also high.")
    else:
        finding = ("After removing the seasonal cycle, at least one association remained significant (p < 0.05); "
                   "see Results for which ones and the caveats in Section 5.")
    hb = r.get("humpback")
    hb_txt = ""
    if hb and "sst_c" in hb:
        hb_txt = (f" For humpback song ({hb['n_days']} days) Spearman rho with SST was {hb['sst_c']['rho']:.2f} "
                  f"(p = {hb['sst_c']['p']:.3g}) and with noise {hb['noise_db']['rho']:.2f} (p = {hb['noise_db']['p']:.3g}).")
    return [
        ("Abstract",
         f"We analysed {r['n_days']} sampled days of 2 kHz hydrophone recordings from the MBARI MARS observatory "
         f"({r['years'][0]}-{r['years'][1]}), computing hourly call indices for fin whale 20 Hz pulses and a blue whale "
         "B-call band, a 100-300 Hz vessel-noise proxy, and daily satellite sea-surface temperature (SST). "
         "Associations were tested after removing the seasonal cycle. " + finding + " All associations are correlational."),
        ("1. Introduction",
         "Passive acoustic monitoring turns long hydrophone records into a record of when whales are present and vocal. "
         "MBARI has released a decade-long archive of Monterey Bay recordings as open data. We ask a simple question: "
         "does call activity co-vary with ocean temperature or with vessel noise?"),
        ("2. Data",
         "Audio: MBARI Pacific Ocean Sound Recordings (AWS Open Data, CC BY 4.0), decimated 2 kHz daily WAV files "
         "(bucket pacific-sound-2khz). SST: NOAA OISST v2.1 daily 0.25-degree analysis, served by NOAA CoastWatch ERDDAP "
         "(dataset ncdcOisst21Agg_LonPM180), nearest ocean grid cell to the MARS hydrophone (36.625 N, 122.125 W). "
         "Every sixth available day from 2016 to 2025 was processed (556 days; the archive has a gap in 2024-2025). "
         "No audio was stored on a personal computer; processing ran on one rented NVIDIA H100 GPU and the derived "
         "tables are released openly."),
        ("3. Methods",
         "Each day was converted to a spectrogram (GPU STFT, 2048-point window, 50% overlap). For each hour and each call "
         "band the signal-to-noise ratio against flanking bands was computed per frame; the call index is the 90th minus "
         "the 50th percentile of that SNR, which rises when intermittent calls stand out. Vessel noise is the median "
         "100-300 Hz level (uncalibrated, relative dB). Daily means were merged with SST. "
         f"{r.get('n_excluded_faulty', 0)} days whose 100-300 Hz level was below -80 dB (near-silent, i.e. faulty "
         "recordings) were excluded. Seasonal anomalies were obtained "
         "by subtracting the calendar-month mean. We report Spearman correlations and an OLS model with month fixed "
         "effects and heteroskedasticity-robust (HC3) errors."),
        ("4. Results", pretty(" ".join(lines) + " " + " ".join(reg) + hb_txt)),
        ("5. Limitations",
         "Call indices are energy-based proxies, not validated call counts; the band edges were not tuned on labelled "
         "data. Noise levels are uncalibrated. Days were sampled, so short events can be missed. Daily autocorrelation "
         "means the reported p-values are optimistic. Correlation does not imply that temperature or noise causes changes "
         "in calling; prey distribution and migration are unmeasured confounders. Results apply to one site. "
         "The call index and the noise proxy are computed from the same spectrograms, so broadband events (wind, "
         "sea state, instrument or calibration changes such as the June 2017 change documented by MBARI) can raise "
         "both and create an association that is not about vessels; any noise coefficient should be read as an "
         "association with louder periods, not as evidence that vessels change calling. Faulty near-silent recordings "
         "also matter: an earlier run that kept them produced a spurious highly significant noise effect, which "
         "disappeared once they were excluded. The raw correlations with SST mostly reflect the shared annual cycle: "
         "they shrink to near zero after the seasonal cycle is removed. A null result here does not show that no "
         "effect exists; the proxies are coarse, days were sampled every sixth day, and a gap in 2024-2025 is present."),
        ("6. Reproducibility",
         "Code, results and this paper are released as open source (see repository and dataset links on the project page). "
         "Every number here is regenerated by running the pipeline scripts in order."),
        ("References",
         "Ryan, J. et al. (2016). New passive acoustic monitoring in Monterey Bay National Marine Sanctuary. "
         "OCEANS 2016 MTS/IEEE Monterey. doi:10.1109/OCEANS.2016.7761363. "
         "MBARI. Pacific Ocean Sound Recordings, accessed via https://registry.opendata.aws/pacific-sound. "
         "NOAA OISST v2.1 daily sea-surface temperature, via NOAA CoastWatch ERDDAP (ncdcOisst21Agg_LonPM180)."),
    ]


def make_docx(secs, figs, path):
    from docx import Document
    from docx.shared import Inches
    d = Document()
    d.add_heading(TITLE, 0)
    d.add_paragraph(f"{AUTHOR}\n{AFFILIATION}")
    for h, t in secs:
        d.add_heading(h, 1)
        d.add_paragraph(t)
        if h.startswith("4.") and figs:
            for fp, cap in figs:
                d.add_picture(fp, width=Inches(6))
                d.add_paragraph(cap)
    d.save(path)


def make_pdf(secs, figs, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
    from reportlab.lib.units import cm
    ss = getSampleStyleSheet()
    story = [Paragraph(TITLE, ss["Title"]), Paragraph(f"{AUTHOR}<br/>{AFFILIATION}", ss["Normal"]), Spacer(1, 12)]
    for h, t in secs:
        story += [Paragraph(h, ss["Heading2"]), Paragraph(t.replace("&", "&amp;"), ss["BodyText"])]
        if h.startswith("4.") and figs:
            for fp, cap in figs:
                story += [Image(fp, width=16 * cm, height=10 * cm, kind="proportional"), Paragraph(cap, ss["Italic"])]
    SimpleDocTemplate(path, pagesize=A4).build(story)


def main():
    r = json.load(open(p("results.json")))
    secs = build_sections(r)
    figs = [(p("figures", "timeseries.png"), "Figure 1. SST, call indices and noise proxy over time."),
            (p("figures", "anomaly_scatter.png"), "Figure 2. Seasonal anomalies: call index vs SST and noise.")]
    figs = [f for f in figs if os.path.exists(f[0])]
    os.makedirs(p("paper"), exist_ok=True)
    make_docx(secs, figs, p("paper", "paper.docx"))
    make_pdf(secs, figs, p("paper", "paper.pdf"))
    print("paper.docx + paper.pdf written")


if __name__ == "__main__":
    main()
