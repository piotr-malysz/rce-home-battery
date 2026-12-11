#!/usr/bin/env bash
# Rerun every result after the corrections of 2026-12-11 (PLAN.md, "Corrections after the review, design").
# Run from the repo root: bash analysis/rerun_all.sh 2>&1 | tee results/review/rerun_log.txt
set -euo pipefail
export PYTHONPATH=.
Z="--htw-zip data/htw/csv_1min.zip"
step() { echo "=== $(date '+%Y-%m-%d %H:%M:%S') start: $*"; "$@"; echo "=== $(date '+%Y-%m-%d %H:%M:%S') done: $1 $2"; }
[ -f data/dev_inputs.pkl ] || step python3 -m rcebattery dev-inputs $Z
step python3 -m rcebattery backtest $Z
step python3 -m rcebattery backtest2 $Z
step python3 -m rcebattery c3b $Z --options '{"export_floor": "import"}'
step python3 -m rcebattery h3 $Z
step python3 -m rcebattery spread $Z
step python3 -m rcebattery tariffs $Z
step python3 analysis/cost_rerun.py 2
step python3 -m rcebattery costs
step python3 -m rcebattery c1d $Z
step python3 -m rcebattery operators $Z
step python3 -m rcebattery residual
step python3 -m rcebattery c4 $Z --options '{"export_floor": "import", "pv_quantile": 0.25, "load_quantile": 0.75}'
step python3 -m rcebattery c5 $Z --options '{"calendar_scale": 1.0}'
echo "=== $(date '+%Y-%m-%d %H:%M:%S') all done"
