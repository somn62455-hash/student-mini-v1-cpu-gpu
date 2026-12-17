#!/bin/bash
# Resumable N-worker GPU P1/P2 gate-replay batch: ordinals 0..659 and 990..999.
set -u
WORKERS=${1:-4}
AB=/home/soclab/open-soc-ai-labs/build/student-mini/gpu-activity-rtl/8fa7be411b37ab37de4a2cb2696652d666d6b29a47fb7146f574c53412177442
AC=/home/soclab/open-soc-ai-labs-cand/build/student-mini/gpu-activity-rtl/87b2840004dee950a238d9e0785ef2c1c66b803b44d9e84fd84472f71228c12d
ENG=/home/soclab/gpup3/04_gate/engine/gatesim_fast
PROG=/home/soclab/gpup3/04_gate/model/program
OUT=/home/soclab/gpup3/04_gate
LOG=$OUT/logs
REPLAY=/mnt/d/gpup3/scripts/run_gate_replay.py
mkdir -p "$LOG" "$OUT/replay_baseline" "$OUT/replay_candidate"
ORDERS="$(seq 0 659) $(seq 990 999)"

run_one() {
  local o=$1 label=$2 act=$3
  local dir="$OUT/replay_${label}/$(printf '%04d' "$o")-c0"
  if [ -f "$dir/gatesim.json" ]; then return 0; fi
  if [ -d "$dir" ]; then rm -rf "$dir"; fi
  while [ ! -f "$act/runs/$(printf '%04d' "$o")-c0/port-trace.txt" ]; do sleep 10; done
  python3 "$REPLAY" --engine "$ENG" --program "$PROG" --activity "$act" --rtl-work "$act" --ordinals "$o" \
    --out "$OUT/replay_${label}" --label "$label" --discard-saif >> "$LOG/batch4_${label}_$(printf '%04d' "$o").log" 2>&1
}

worker() {
  local idx=$1
  local i=0
  for o in $ORDERS; do
    if [ $((i % WORKERS)) -eq "$idx" ]; then
      run_one "$o" baseline "$AB"
      run_one "$o" candidate "$AC"
    fi
    i=$((i + 1))
  done
}

for k in $(seq 0 $((WORKERS - 1))); do worker "$k" & done
wait
echo P12_GATE_BATCH_DONE
