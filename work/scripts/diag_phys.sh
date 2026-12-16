#!/usr/bin/env bash
p=/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8
echo "=== LIB clk/clocked ==="
grep -nE 'clocked_on|pin \(clk|clk1|clk0' "$p/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib" | head -30
echo "=== VERILOG ==="
cat "$p/sky130_sram_1rw1r_128x256_8.v"
echo "=== CONGESTION COUNTS ==="
for v in topflat4 topflat6 topflat7 topflat8; do
  f=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/$v/congestion.rpt
  if [ -f "$f" ]; then
    echo "== $v: $(grep -c 'violation type' "$f") violations"
    grep 'comment:' "$f" | sort | uniq -c | sort -rn | head -8
    grep 'bbox' "$f" | head -30
  fi
done
echo "=== GPL topflat8 ==="
grep -nE 'GPL-0036|GPL-0037|GPL-0006|GPL-0018|GPL-0020|GPL-0027|Total routing overflow|overflowed tiles|Iter: [0-9]+, overflow' /home/nay/cpup3/top_flat8_phys.log | head -20
echo "=== LEF files ==="
ls -lh /home/nay/cpup3/work_phys/rtl/
echo "=== topflat8 macro placement ==="
grep -n 'MPL-0035' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/2_2_floorplan_macro.log
echo "=== topflat8 GRT log tail / errors ==="
grep -nE 'GRT-|Final congestion|Total wirelength|overflow' /home/nay/cpup3/top_flat8_phys.log | tail -20
