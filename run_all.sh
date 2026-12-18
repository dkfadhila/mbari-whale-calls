#!/usr/bin/env bash
# Run on the Nebius H100 VM (NOT the laptop). Data stays on the VM disk / cloud.
# Usage: bash run_all.sh [pilot|full]
set -euo pipefail
MODE="${1:-pilot}"
export WORK_DIR="${WORK_DIR:-/mnt/work}"
mkdir -p "$WORK_DIR/tmp" "$WORK_DIR/results"
cd "$(dirname "$0")"

pip install -q -r requirements.txt

if [ "$MODE" = "pilot" ]; then EVERY=60; LIM=3; else EVERY=7; LIM=0; fi

START=$(date +%s)
python select_days.py --every "$EVERY"
python sst.py
python features2k.py --limit "$LIM"
python humpback16k.py --limit 1 || echo "humpback step failed (optional), continuing"
python analyze.py
python make_paper.py
echo "elapsed_seconds=$(( $(date +%s) - START )) mode=$MODE" | tee "$WORK_DIR/results/run_log.txt"
echo "Cost check: elapsed hours x 2.10 USD (H100 spot) = approx. spend. STOP/DELETE the VM now."
