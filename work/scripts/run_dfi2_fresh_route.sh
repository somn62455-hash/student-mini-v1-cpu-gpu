#!/usr/bin/env bash
set -u
FLOW=/home/nay/cpup3/tools/orfs/flow
V=hierflat_dfi2
D=cpu_student_mini_physical_top_asic
RES=$FLOW/results/sky130hd/$D/$V
REP=$FLOW/reports/sky130hd/$D/$V
LOG=$FLOW/logs/sky130hd/$D/$V
mkdir -p "$REP" "$LOG"
cd /home/nay/cpup3/work_phys
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2
export STUDENT_MINI_ODB=$RES/5_1_grt.odb
export STUDENT_MINI_OUT=$RES/5_2_route.odb
export STUDENT_MINI_DRC=$REP/5_route_drc.rpt
export STUDENT_MINI_MAZE=$RES/maze.log
export STUDENT_MINI_MAX_LAYER=met5
export STUDENT_MINI_ANT=$REP/drt_antennas.log
/usr/bin/time -v /home/soclab/.local/bin/openroad -exit -no_splash -threads 4 \
  /home/nay/cpup3/opt/sources/integration/student-mini/detail_route_fresh.tcl \
  > /home/nay/cpup3/hierflat_dfi2_fresh_route.log 2>&1
echo rc=$?
tail -5 /home/nay/cpup3/hierflat_dfi2_fresh_route.log
ls -lh "$RES/5_2_route.odb" "$REP/5_route_drc.rpt" "$REP/drt_antennas.log" 2>/dev/null
