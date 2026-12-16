#!/usr/bin/env bash
set -e
cd /home/nay/cpup3/tools/orfs/flow
for i in $(seq -w 0 24); do
  v="bank${i}"
  target="results/sky130hd/student_mini_cpu_rom_bank_${i}/${v}/1_2_yosys.v"
  if [ -f "$target" ]; then
    echo "bank $i already synthesized"
    continue
  fi
  echo "=== synthesizing bank $i ==="
  make DESIGN_CONFIG=/home/nay/cpup3/work_phys/banks/config_${i}.mk FLOW_VARIANT="$v" OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 "$target" > "/home/nay/cpup3/bank${i}_synth.log" 2>&1
  echo "bank $i rc=$? size=$(stat -c %s "$target" 2>/dev/null || echo missing)"
done
echo ALL_BANKS_SYNTH_DONE
