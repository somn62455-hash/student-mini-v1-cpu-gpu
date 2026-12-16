#!/usr/bin/env bash
set -e
NET=$1
WORK=$2
TRACE=/home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt
mkdir -p "$WORK"
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gen_gate_verilator.py "$NET" "$TRACE" "$WORK"
cat > /home/nay/cpup3/work_gate/state_access.h <<'EOF'
#pragma once
#include "Vgate_tb.h"
static inline void write_state(Vgate_tb*, const char*) {}
EOF
rm -rf "$WORK/obj"
/usr/bin/verilator --cc --exe --build --top-module gate_tb -Wno-fatal -O3 -j 2 --Mdir "$WORK/obj" \
  -CFLAGS "-O3 -march=native" \
  "$NET" "$WORK/cells.v" "$WORK/macro_gate.v" "$WORK/gate_tb.sv" \
  /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gate_driver.cpp > "$WORK/compile1.log" 2>&1
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gen_state_access.py "$NET" "$WORK/obj/Vgate_tb___024root.h" /home/nay/cpup3/work_gate/state_access.h
rm -f "$WORK/obj/gate_driver.o"
make -C "$WORK/obj" -f Vgate_tb.mk -j2 > "$WORK/compile2.log" 2>&1
ls -lh "$WORK/obj/Vgate_tb"
