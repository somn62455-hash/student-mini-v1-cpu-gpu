#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/vsim
net=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat8/1_2_yosys.v
cd "$w"
rm -rf obj
/usr/bin/verilator --cc --exe --build --top-module gate_tb -Wno-fatal -O3 -j 2 --Mdir "$w/obj" \
  -CFLAGS "-O3 -march=native" \
  "$net" "$w/cells.v" "$w/macro_gate.v" "$w/gate_tb.sv" \
  /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gate_driver.cpp > "$w/compile.log" 2>&1
ls -lh "$w/obj/Vgate_tb"
