#!/usr/bin/env bash
base=/home/nay/cpup3/opt/sources/build/student-mini
echo "=== stage files ==="
for d in "$base/cpu-boundary/3ad541a60b3a2e2ad966697eaf76da3cb655f318e2a86e945a3256a1c8d838a4" "$base/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a" "$base/cpu-storage/b22c7bd3d75991fcd3af794982b41b2fd3317b7fece37ab65569427ad34a9aab" "$base/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc" "$base/local-flow/01-macro-pack" "$base/local-flow/02-rom-banks"; do
  echo "== $d"; ls -lh "$d" | head -20
done
echo "=== search module vortex ==="
grep -Rln 'module vortex_sp_32x1024_w4' "$base" /home/nay/cpup3/opt/sources/integration /home/nay/cpup3/opt/sources/shared 2>/dev/null | head
find /home/nay/cpup3 -name '*vortex_sp_32x1024_w4*' 2>/dev/null | head
echo "=== mapped files compare ==="
for f in "$base/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/boundary.v" "$base/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/mapped.v" "$base/cpu-storage/b22c7bd3d75991fcd3af794982b41b2fd3317b7fece37ab65569427ad34a9aab/mapped.v" "$base/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc/mapped.v" "$base/local-flow/01-macro-pack/mapped.v"; do
  [ -f "$f" ] && echo "$f $(wc -c < "$f") $(grep -c 'vortex_sp_32x1024_w4' "$f")"
done
echo "=== local merge scripts ==="
grep -n 'vortex\|sram_adapter\|module student_mini_cpu_sram_32x1024\|macro_dout\|read_live\|held_data' /home/nay/cpup3/opt/sources/build/student-mini/local-flow/01-macro-pack/mapped.v | head -40
echo "=== sram module in 01-macro-pack ==="
grep -n -A45 '^module student_mini_cpu_sram_32x1024' /home/nay/cpup3/opt/sources/build/student-mini/local-flow/01-macro-pack/mapped.v | head -70
