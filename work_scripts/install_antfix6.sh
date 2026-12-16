#!/usr/bin/env bash
set -euo pipefail
R=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
P=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
ls -l "$P/5_route_drc.antfix6.rpt" "$P/drt_antennas.antfix6.log"
cp -f "$R/5_2_route.odb" "$R/5_2_route.before-antfix6.odb"
cp -f "$R/5_2_route.antfix6.odb" "$R/5_2_route.odb"
cp -f "$P/5_route_drc.antfix6.rpt" "$P/5_route_drc.rpt"
cp -f "$P/drt_antennas.antfix6.log" "$P/drt_antennas.log"
ls -lh "$R/5_2_route.odb" "$P/5_route_drc.rpt" "$P/drt_antennas.log"
date
