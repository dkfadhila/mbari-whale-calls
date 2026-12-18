"""Shared settings. All heavy data lives on the GPU VM / cloud, never on the laptop."""
import os

REGION = "us-west-2"
B2K = "pacific-sound-2khz"      # decimated 2 kHz daily WAV (24-bit mono)
B16K = "pacific-sound-16khz"    # decimated 16 kHz daily WAV (24-bit mono)

# MARS cabled observatory, Monterey Bay (approximate; used for the SST lookup)
LAT, LON = 36.713, -122.186

# Working dirs. On the VM point WORK_DIR at a local NVMe/disk, e.g. /mnt/work
WORK_DIR = os.environ.get("WORK_DIR", "/mnt/work")
TMP_DIR = os.path.join(WORK_DIR, "tmp")
OUT_DIR = os.path.join(WORK_DIR, "results")

# Call bands (Hz). Edit if the MBARI notebooks recommend other bands.
# Index = (90th - 50th percentile) of frame-wise band-vs-flank SNR in dB, per hour.
CALL_BANDS = {
    "fin20": (15.0, 25.0),    # fin whale 20 Hz pulses
    "blueB": (38.0, 48.0),    # blue whale B-call tone (VERIFY against MBARI BlueB notebook)
}
NOISE_BAND = (100.0, 300.0)   # ship-noise proxy (relative dB, uncalibrated)

AUTHOR = "Decka Fadhila Tirta"
AFFILIATION = "Independent researcher"
