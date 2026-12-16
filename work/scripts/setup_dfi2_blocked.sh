#!/usr/bin/env bash
set -euo pipefail
FLOW=/home/nay/cpup3/tools/orfs/flow
D=cpu_student_mini_physical_top_asic
A=$FLOW/results/sky130hd/$D/hierflat_dfi1
B=$FLOW/results/sky130hd/$D/hierflat_dfi2
mkdir -p "$B"
cp -a "$A"/. "$B"/
rm -f "$B"/5_1_grt.* "$B"/5_2_route* "$B"/5_route* "$B"/route.guide "$B"/output_guide.mod "$B"/updated_clks.sdc "$B"/maze.log
mkdir -p "$FLOW/logs/sky130hd/$D/hierflat_dfi2" "$FLOW/reports/sky130hd/$D/hierflat_dfi2"
IN_ODB="$B/4_cts.odb" OUT_ODB="$B/4_cts_blocked.odb" \
  /home/soclab/.local/bin/openroad -exit -no_splash \
  /mnt/d/student-mini-v1-cpu-gpu/work/scripts/add_met3_macro_obstructions.tcl \
  > /home/nay/cpup3/add_dfi2_obstructions.log 2>&1
mv "$B/4_cts_blocked.odb" "$B/4_cts.odb"
touch "$B/4_cts.odb"
grep -E 'OBSTRUCTION|ADDED_OBSTRUCTIONS|Error|ERROR' /home/nay/cpup3/add_dfi2_obstructions.log | tail -20
ls -lh "$B/4_cts.odb"
