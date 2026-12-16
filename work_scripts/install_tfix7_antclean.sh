#!/usr/bin/env bash
set -euo pipefail
R=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
P=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
cp -f "$R/5_2_route.odb" "$R/5_2_route.before-tfix7.odb"
cp -f "$R/5_2_route.tfix7.odb" "$R/5_2_route.odb"
cp -f "$P/5_route_drc.tfix7.rpt" "$P/5_route_drc.rpt"
cp -f "$P/drt_antennas.tfix7.log" "$P/drt_antennas.log"
ls -lh "$R/5_2_route.odb" "$P/5_route_drc.rpt" "$P/drt_antennas.log"
mkdir -p /home/nay/cpup3/work_phys/antenna_dfi2_clean
date
