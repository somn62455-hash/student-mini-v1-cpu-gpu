#!/usr/bin/env bash
base=/home/nay/cpup3/tools/orfs/flow/scripts
echo "=== load.tcl ==="; sed -n '1,140p' "$base/load.tcl"
echo "=== synth_odb.tcl head ==="; sed -n '1,80p' "$base/synth_odb.tcl"
echo "=== 1_synth dependencies in Makefile ==="
grep -n '1_synth.odb\|SYNTH_ODB\|add_lefs\|read_lef' /home/nay/cpup3/tools/orfs/flow/Makefile | head -30
