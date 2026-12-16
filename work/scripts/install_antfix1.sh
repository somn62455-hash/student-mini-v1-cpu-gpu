#!/usr/bin/env bash
set -euo pipefail
R=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
P=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
ls -l "$P/5_route_drc.antfix1.rpt" "$P/drt_antennas.antfix1.log"
cat "$P/drt_antennas.antfix1.log"
cp -f "$R/5_2_route.odb" "$R/5_2_route.before-antfix1.odb"
mv -f "$R/5_2_route.antfix1.odb" "$R/5_2_route.odb"
cp -f "$P/5_route_drc.antfix1.rpt" "$P/5_route_drc.rpt"
cp -f "$P/drt_antennas.antfix1.log" "$P/drt_antennas.log"
ls -lh "$R/5_2_route.odb" "$P/5_route_drc.rpt" "$P/drt_antennas.log"
date
