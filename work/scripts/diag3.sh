#!/usr/bin/env bash
v=topflat8
base=/home/nay/cpup3/tools/orfs/flow
logs=$base/logs/sky130hd/cpu_student_mini_physical_top_asic/$v
reps=$base/reports/sky130hd/cpu_student_mini_physical_top_asic/$v
echo "=== logs files ==="
ls "$logs"
echo "=== reports ==="
ls "$reps"
echo "=== CTS delaybuf mentions ==="
grep -nE 'delaybuf|hold|skew|insertion|Clock tree|clock_tree|sinks|buffers|Clock' "$logs/4_1_cts.log" | head -60
echo "=== CTS log tail ==="
tail -80 "$logs/4_1_cts.log"
echo "=== 5_1 grt log before global_route ==="
grep -nE 'GRT|global_route|Took|pin_access|check_pin|buffer|ndr' "$logs/5_1_grt.log" | head -80
echo "=== netlist data_mem_quad0 / dfi wrdata refs ==="
grep -n 'build_soc_coursesimsoc_dfi_p0_wrdata\[23\]' /home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v | head
grep -n 'data_mem_quad0' /home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v | head
