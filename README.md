# Do sea-surface temperature and vessel noise track great-whale calls in Monterey Bay?

Open pipeline and results: hourly fin whale (20 Hz) and blue whale (B-call band) call indices and a
vessel-noise proxy computed from MBARI's open 2 kHz hydrophone archive (AWS Open Data, CC BY 4.0),
compared with NOAA OISST sea-surface temperature, 2016-2025.

**Author:** Decka Fadhila Tirta

## Headline result (honest summary)

- 538 sampled days (every 6th day of the archive, 2016-2025) were analysed; 13 near-silent (faulty) days were excluded.
- Call activity has a very strong **seasonal cycle** (autumn-winter peaks every year). The raw correlation with SST
  (Spearman rho about 0.38 for fin, 0.49 for blue B) is that shared annual cycle.
- **After removing the seasonal cycle, neither SST nor the vessel-noise proxy was significantly associated with call
  activity** (all p >= 0.05). This is a null result under coarse proxies, not proof of no effect.
- An earlier run that kept faulty near-silent recordings showed a spuriously significant noise effect; it vanished
  after exclusion. See the paper's Limitations section.

Everything is correlational. The call indices are energy-based proxies, not validated call counts.

## Contents

| Path | What |
| --- | --- |
| `select_days.py`, `features2k.py`, `sst.py`, `analyze.py`, `make_paper.py` | pipeline, run in this order |
| `launch.sh`, `run_all.sh` | helper scripts used on the GPU VM |
| `results/` | feature CSVs, merged daily table, `results.json`, figures |
| `paper/paper.pdf`, `paper/paper.docx` | the manuscript (English, A4, 10 pages). Written from `results/results.json`; `make_paper.py` only builds a short auto-generated draft |

`humpback16k.py` (Google/NOAA humpback model) was written but **not run** in this release.

## Reproduce

Run on a cloud GPU VM, not a laptop (2 kHz daily WAV files are about 0.5 GB each, downloaded one at a time and deleted):

```bash
pip install -r requirements.txt   # tensorflow/tensorflow_hub only needed for humpback16k.py
export WORK_DIR=/mnt/work
python select_days.py --every 6
python sst.py
python features2k.py
python analyze.py
python make_paper.py
```

The run behind these results used one NVIDIA H100 80GB and took about 75 minutes for 556 days (about 8 s per day).

## Data and licenses

- Audio: MBARI Pacific Ocean Sound Recordings, https://registry.opendata.aws/pacific-sound (CC BY 4.0). Ryan, J. et al. (2016), doi:10.1109/OCEANS.2016.7761363.
- SST: NOAA OISST v2.1 via NOAA CoastWatch ERDDAP (`ncdcOisst21Agg_LonPM180`).
- Code: MIT. Results and paper: CC BY 4.0.

## Known limitations

Band edges for the blue B call were not tuned on labelled data; noise is uncalibrated relative dB; a calibration change
in June 2017 is documented by MBARI for the fin band; days were sampled every 6th day; there is a data gap in
2024-2025; daily autocorrelation makes p-values optimistic.
