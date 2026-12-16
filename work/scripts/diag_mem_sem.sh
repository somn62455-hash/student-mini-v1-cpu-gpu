#!/usr/bin/env bash
src=/home/nay/cpup3/opt/sources
echo "=== test_student_mini_cpu_memory_enable.py ==="
sed -n '1,240p' "$src/tests/test_student_mini_cpu_memory_enable.py"
echo "=== student_mini_enabled_memory.sv ==="
cat "$src/tests/rtl/student_mini_enabled_memory.sv"
echo "=== sim.v init/memory ==="
grep -nE 'sim_mem|sim_rom|readmem|data_mem_quad|reg \[.*\] .* \[0:' /home/nay/cpup3/opt/sources/build/student-mini/cpu/273ac3a74cb6b95b08da21bfcacd5de5dd3fe178789ca10265e9525d9b75b25e/soc/gateware/sim.v | head -60
