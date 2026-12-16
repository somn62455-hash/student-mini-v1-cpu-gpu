#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/vsim_dfi_pre
cd "$w"
rm -rf obj_mt
/usr/bin/verilator --cc --exe --build --top-module gate_tb -Wno-fatal -O3 --threads 4 -j 2 --Mdir "$w/obj_mt" \
  -CFLAGS "-O3 -march=native" \
  /home/nay/cpup3/work_phys/merge_dfi/merged.v "$w/cells.v" "$w/macro_gate.v" "$w/gate_tb.sv" \
  /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gate_driver.cpp > "$w/compile_mt.log" 2>&1
ls -lh "$w/obj_mt/Vgate_tb"
cd "$w" && /usr/bin/time -f '%e sec' ./obj_mt/Vgate_tb /home/nay/cpup3/work_gate/short_dfi_trace.txt short_report_mt.json 2>&1 | tail -3
cat short_report_mt.json
