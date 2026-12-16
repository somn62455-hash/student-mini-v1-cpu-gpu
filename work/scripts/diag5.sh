#!/usr/bin/env bash
base=/home/nay/cpup3/tools/orfs/flow
echo "=== PDN topflat4 warnings ==="
grep -nE 'PDN-|WARNING|ERROR' "$base/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat4/2_4_floorplan_pdn.log" | head -40
echo "=== PDN topflat8 warnings ==="
grep -nE 'PDN-|WARNING|ERROR' "$base/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat8/2_4_floorplan_pdn.log" | head -20
echo "=== MACRO_PLACE_HALO usage ==="
grep -Rn 'MACRO_PLACE_HALO\|set_macro_base_halo\|halo_width' "$base/scripts" "$base/Makefile" | head -20
echo "=== floorplan script macro halo ==="
grep -n 'halo\|MACRO_PLACEMENT' "$base/scripts/floorplan.tcl" "$base/scripts/macro_placement.tcl" 2>/dev/null | head -30
echo "=== io placement ==="
grep -nE 'place_pins|io_placement|IO' "$base/scripts/io_placement.tcl" | head -20
