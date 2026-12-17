#!/bin/bash
# Resumable N-worker GPU P3 gate-replay batch for ordinals 670..989 (P3 cases 02..33, seeds 1..10).
# Existing complete gatesim.json files are skipped; incomplete output dirs are restarted.
set -u
WORKERS=${1:-4}
AB=/home/soclab/open-soc-ai-labs/build/student-mini/gpu-activity-rtl/8fa7be411b37ab37de4a2cb2696652d666d6b29a47fb7146f574c53412177442
AC=/home/soclab/open-soc-ai-labs-cand/build/student-mini/gpu-activity-rtl/87b2840004dee950a238d9e0785ef2c1c66b803b44d9e84fd84472f71228c12d
RB=/home/soclab/open-soc-ai-labs/build/student-mini/gpu-platform-rtl/46ebc63b9594d567a3fd5700643b10257a6b5352a7980242ea4f0aa9b9b37f36
RC=/home/soclab/open-soc-ai-labs-cand/build/student-mini/gpu-platform-rtl/69d14a9f4780d5a2364f7b3262cdfc8a3a870a0dfe878046b117e346b71ca84b
ENG=/home/soclab/gpup3/04_gate/engine/gatesim_fast
PROG=/home/soclab/gpup3/04_gate/model/program
OUT=/home/soclab/gpup3/04_gate
LOG=$OUT/logs
REPLAY=/mnt/d/gpup3/scripts/run_gate_replay.py
mkdir -p "$LOG" "$OUT/replay_baseline" "$OUT/replay_candidate"

run_one() {
  local o=$1 label=$2 act=$3 rtl=$4
  local dir="$OUT/replay_${label}/$(printf '%04d' "$o")-c0"
  if [ -f "$dir/gatesim.json" ]; then return 0; fi
  if [ -d "$dir" ]; then rm -rf "$dir"; fi
  while [ ! -f "$act/runs/$(printf '%04d' "$o")-c0/port-trace.txt" ]; do sleep 10; done
  python3 "$REPLAY" --engine "$ENG" --program "$PROG" --activity "$act" --rtl-work "$rtl" --ordinals "$o" \
    --out "$OUT/replay_${label}" --label "$label" >> "$LOG/batch4_${label}_$(printf '%04d' "$o").log" 2>&1
}

worker() {
  local idx=$1
  local i=0
  for o in $(seq 670 989); do
    if [ $((i % WORKERS)) -eq "$idx" ]; then
      run_one "$o" baseline "$AB" "$RB"
      run_one "$o" candidate "$AC" "$RC"
    fi
    i=$((i + 1))
  done
}

for k in $(seq 0 $((WORKERS - 1))); do worker "$k" & done
wait
echo P3_GATE_BATCH_DONE
