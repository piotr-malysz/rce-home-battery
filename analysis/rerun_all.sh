#!/usr/bin/env bash
# Rerun every result after the corrections of 2026-12-11 and 2026-12-12 (PLAN.md, "Corrections after the review,
# design" and "Second corrections, design").
# Run from the repo root: bash analysis/rerun_all.sh [first step] 2>&1 | tee -a results/review/rerun_log.txt
# Steps: backtest backtest2 c3b h3 spread tariffs cost_rerun costs c1d operators residual c4 c5 settlement. The sweeps
# resume from their caches, so an interrupted run can restart at its step. Started from the first step, it moves
# every sweep cache aside first (second review, point 4); the sweeps also refuse caches written by other code.
set -euo pipefail
export PYTHONPATH=.
Z="--htw-zip data/htw/csv_1min.zip"
FROM=${1:-backtest}
started=0
if [ "$FROM" = backtest ] && ls -d data/cache_* >/dev/null 2>&1; then
  old=data/_before_round2/$(date '+%Y%m%d_%H%M%S'); mkdir -p "$old"; mv data/cache_* "$old"/
  echo "=== caches moved to $old"
fi
step() {
  local name=$1; shift
  [ "$name" = "$FROM" ] && started=1
  [ $started = 1 ] || { echo "=== skip $name"; return 0; }
  echo "=== $(date '+%Y-%m-%d %H:%M:%S') start: $name"; "$@"; echo "=== $(date '+%Y-%m-%d %H:%M:%S') done: $name"
}
[ -f data/dev_inputs.pkl ] || python3 -m rcebattery dev-inputs $Z
step backtest python3 -m rcebattery backtest $Z
step backtest2 python3 -m rcebattery backtest2 $Z
step c3b python3 -m rcebattery c3b $Z --options '{"export_floor": "import"}'
step h3 python3 -m rcebattery h3 $Z
step spread python3 -m rcebattery spread $Z
step tariffs python3 -m rcebattery tariffs $Z
step cost_rerun python3 analysis/cost_rerun.py 2
step costs python3 -m rcebattery costs
step c1d python3 -m rcebattery c1d $Z
step operators python3 -m rcebattery operators $Z
step residual python3 -m rcebattery residual
step c4 python3 -m rcebattery c4 $Z --options '{"export_floor": "import", "pv_quantile": 0.25, "load_quantile": 0.75}'
step c5 python3 -m rcebattery c5 $Z --options '{"calendar_scale": 1.0}'
step settlement python3 analysis/settlement_effect.py 2
echo "=== $(date '+%Y-%m-%d %H:%M:%S') all done"
