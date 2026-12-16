#!/usr/bin/env bash
set -e
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/physical_rebuild
mkdir -p "$ev/logs" "$ev/completions" "$ev/rtl" "$ev/top"
cp /home/nay/cpup3/boundary_export3.log /home/nay/cpup3/reset_boundary.log /home/nay/cpup3/storage.log /home/nay/cpup3/map_storage.log /home/nay/cpup3/top_synth5.log /home/nay/cpup3/top_flat8_phys.log /home/nay/cpup3/topflat8_grt_cugr.log /home/nay/cpup3/openroad_clean_config.log /home/nay/cpup3/openroad_clean_build.log "$ev/logs/"
for p in \
  /home/nay/cpup3/opt/sources/build/student-mini/cpu-boundary/3ad541a60b3a2e2ad966697eaf76da3cb655f318e2a86e945a3256a1c8d838a4/completion.json \
  /home/nay/cpup3/opt/sources/build/student-mini/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/completion.json \
  /home/nay/cpup3/opt/sources/build/student-mini/cpu-storage/b22c7bd3d75991fcd3af794982b41b2fd3317b7fece37ab65569427ad34a9aab/completion.json \
  /home/nay/cpup3/opt/sources/build/student-mini/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc/completion.json; do
  cp "$p" "$ev/completions/$(basename "$(dirname "$p")")_completion.json"
done
cp /home/nay/cpup3/work_phys/rtl/sram_adapter.v /home/nay/cpup3/work_phys/rtl/sram_macro_bb.v /home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_clean.lef "$ev/rtl/"
cp /home/nay/cpup3/work_phys/top/config_flat_final.mk /home/nay/cpup3/work_phys/top/pdn.tcl /home/nay/cpup3/work_phys/top/macro-placement-flat.tcl /home/nay/cpup3/work_phys/top/constraint.sdc "$ev/top/"
cp /home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v /home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/rom_words.json "$ev/top/"
cp /home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat5/synth_stat.txt "$ev/logs/topflat5_synth_stat.txt" 2>/dev/null || true
cp /home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat8/3_resizer.rpt "$ev/logs/topflat8_3_resizer.rpt" 2>/dev/null || true
cp /home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat8/4_cts_final.rpt "$ev/logs/topflat8_4_cts_final.rpt" 2>/dev/null || true
cp /home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat8/congestion.rpt "$ev/logs/topflat8_congestion.rpt" 2>/dev/null || true
du -sh "$ev"; find "$ev" -type f | wc -l
