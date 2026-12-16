#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/opt1000_dfi_cosim
src=/home/nay/cpup3/opt/sources
cd "$w"
rm -rf obj
/usr/bin/verilator --cc --exe --build --timing --timescale-override 1ns/1ps \
  --top-module cpu_boundary_replay -Wno-fatal -j 2 --Mdir "$w/obj" -CFLAGS -O2 \
  "$w/memory_env.v" \
  "$src/build/vexriscv-profiles/VexRiscv_Full_4k.v" \
  "$src/shared/rtl/course_csr.sv" \
  "$src/shared/rtl/litex_wishbone_csr_bridge.sv" \
  "$src/shared/rtl/litex_descriptor_engine.sv" \
  "$src/shared/rtl/litex_native_dma_bridge.sv" \
  "$src/exercises/05-integration/05.01-ibex-accelerator/solution/rtl/accelerator_shell.sv" \
  "$src/shared/rtl/student_mini_native_dma_bridge.sv" \
  "$w/mapped_dfi_25bank.v" "$w/sram_adapter.v" "$w/sram_model_sim.v" "$w/bridge.sv" \
  "$w/main_1000.cpp" > "$w/compile.log" 2>&1
ls -lh "$w/obj/Vcpu_boundary_replay"
