#!/usr/bin/env bash
p=/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8
echo "=== LIB ==="
nl -ba "$p/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib" | sed -n '90,140p;320,560p'
echo "=== SYNTH CELL TYPES ==="
f=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat8/synth_stat.txt
grep -E 'sky130_fd_sc_hd__(df|edf|sdf|clkbuf|dlygate|buf|mux|conb)' "$f" | sort -k2 -nr | head -40
echo "=== total ==="
tail -6 "$f"
echo "=== topflat8 floorplan/tapcell/PDN logs key ==="
grep -nE 'Core area|Core size|Die area|design area|inserted|Inserted|tap|Tap|endcap|PDN-0110|PDN-0500|Total' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/2_1_floorplan.log | head -30
grep -nE 'Inserted|inserted|tap|Tap|endcap|total' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/2_3_floorplan_tapcell.log | head -20
grep -n 'PDN-0110' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/2_4_floorplan_pdn.log | head -10
echo "=== topflat8 3_1 gp log head ==="
grep -nE 'GPL-|Density|density|Target|target|utilization|Utilization' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/3_1_place_gp_skip_io.log | head -30
echo "=== topflat8 3_3 gp log tail ==="
tail -60 /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/3_3_place_gp.log
