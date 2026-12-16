#!/usr/bin/env bash
set -uo pipefail
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/run_gate_power_flat.py \
  --result-dir /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2 \
  --gatesim-dir /home/nay/cpup3/work_gate/dfi_gate_out \
  --selected-windows /home/nay/cpup3/work_gate/selected_windows_dfi.json \
  --out-dir /home/nay/cpup3/work_phys/power_dfi2_pdnfix \
  > /home/nay/cpup3/work_phys/run_gate_power_pdnfix.log 2>&1
rc=$?
echo "PDNFIX_POWER_RC=$rc" >> /home/nay/cpup3/work_phys/run_gate_power_pdnfix.log
exit $rc
