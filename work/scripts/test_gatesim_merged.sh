#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/merged_gatesim
rm -rf "$w"; mkdir -p "$w/program" "$w/out"; cd "$w"
python3 /home/nay/cpup3/opt/sources/scripts/student_mini_gatesim.py compile \
  --liberty /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib \
  --netlist /home/nay/cpup3/work_phys/merge/merged.v \
  --top cpu_student_mini_physical_top_asic \
  --macro-model /home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.v \
  --out "$w/program" > "$w/compile.log" 2>&1
python3 - <<'PY'
import json
s=json.load(open('/home/nay/cpup3/work_gate/merged_gatesim/program/summary.json'))
print({k:s[k] for k in ('nets','elements','flops','macros','instances_simulated','undriven_nets')})
PY
/home/nay/cpup3/work_gate/gatesim "$w/program/program.txt" "$w/program/saifmap.txt" /home/nay/cpup3/work_gate/short-trace.txt "$w/out" --begin 0 --check-from 1 --mismatch-log 5 > "$w/gatesim.log" 2>&1 || true
cat "$w/gatesim.log"
head -c 400 "$w/out/gatesim.json" 2>/dev/null; echo
