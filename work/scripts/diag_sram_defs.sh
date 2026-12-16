#!/usr/bin/env bash
cd /home/nay/cpup3/opt/sources/integration/student-mini
for f in cpu_sram_library.txt cpu_sram_map.sv cpu_sram_32x1024.sv; do
  echo "==== $f"
  cat "$f"
done
echo "==== mapped.v wrapper"
sed -n '22036,22075p' /home/nay/cpup3/opt/sources/build/student-mini/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc/mapped.v
echo "==== cpu-asic memory refs"
grep -nE 'data_mem_quad0|student_mini_cpu_sram|read_live|held_data|vortex' /home/nay/cpup3/opt/sources/build/student-mini/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/cpu-asic.v | head -30
echo "==== cpu-asic module headers"
grep -n '^module ' /home/nay/cpup3/opt/sources/build/student-mini/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/cpu-asic.v | tail -20
