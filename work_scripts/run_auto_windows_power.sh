#!/usr/bin/env bash
set -u
ST=/home/nay/cpup3/work_gate/states_dfi
echo "AUTO_WAIT_START $(date)"
while true; do
  n=$(ls "$ST"/win_*.state 2>/dev/null | wc -l)
  ok=1
  if [ "$n" -ge 30 ]; then
    for f in "$ST"/win_*.state; do
      s=$(stat -c %s "$f")
      if [ "$s" -lt 1000 ]; then ok=0; fi
    done
    if [ "$ok" = 1 ]; then
      sleep 3
      break
    fi
  fi
  sleep 20
done
echo "AUTO_STATES_READY $(date) n=$(ls "$ST"/win_*.state | wc -l)"
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/run_gate_windows.py \
  --program-dir /home/nay/cpup3/work_gate/final_gatesim/program \
  --selected-windows /home/nay/cpup3/work_gate/selected_windows_dfi.json \
  --traces-dir /home/nay/cpup3/work_gate/dfi_windows \
  --states-dir /home/nay/cpup3/work_gate/states_dfi \
  --out-dir /home/nay/cpup3/work_gate/dfi_gate_out \
  --jobs 4 > /home/nay/cpup3/work_gate/run_gate_windows.log 2>&1
echo "AUTO_WINDOWS_RC=$? $(date)"
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/run_gate_power_flat.py \
  --result-dir /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2 \
  --gatesim-dir /home/nay/cpup3/work_gate/dfi_gate_out \
  --selected-windows /home/nay/cpup3/work_gate/selected_windows_dfi.json \
  --out-dir /home/nay/cpup3/work_phys/power_dfi2 > /home/nay/cpup3/work_phys/run_gate_power.log 2>&1
echo "AUTO_POWER_RC=$? $(date)"
tail -60 /home/nay/cpup3/work_phys/run_gate_power.log
