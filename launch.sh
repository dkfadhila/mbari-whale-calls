#!/usr/bin/env bash
export WORK_DIR=/home/ubuntu/work
cd /home/ubuntu/whale
rm -f $WORK_DIR/results/features_2k.csv
/home/ubuntu/venv/bin/python select_days.py --start-year 2016 --end-year 2025 --every 6
/home/ubuntu/venv/bin/python features2k.py
echo FEATURES_DONE