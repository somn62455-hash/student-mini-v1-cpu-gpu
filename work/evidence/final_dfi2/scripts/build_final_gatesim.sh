#!/usr/bin/env bash
set -e
NET=${1:-/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.v}
W=/home/nay/cpup3/work_gate/final_gatesim
rm -rf "$W"; mkdir -p "$W/program" "$W/out"
python3 /home/nay/cpup3/opt/sources/scripts/student_mini_gatesim.py compile \
  --liberty /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib \
  --netlist "$NET" \
  --top cpu_student_mini_physical_top_asic \
  --macro-model /home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.v \
  --out "$W/program" > "$W/compile.log" 2>&1
cat "$W/program/summary.json"
