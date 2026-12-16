#!/usr/bin/env bash
base=/home/nay/cpup3/tools/orfs/flow/scripts
echo "=== macro_placement.tcl ==="; cat "$base/macro_placement.tcl" 2>/dev/null
echo "=== macro_place_util.tcl ==="; sed -n '1,120p' "$base/macro_place_util.tcl"
echo "=== floorplan.tcl ==="; sed -n '1,160p' "$base/floorplan.tcl"
echo "=== cts.tcl ==="; sed -n '1,160p' "$base/cts.tcl"
