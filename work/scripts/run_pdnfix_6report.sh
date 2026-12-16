#!/usr/bin/env bash
set -uo pipefail
cd /home/nay/cpup3/tools/orfs/flow
export SKIP_ANTENNA_REPAIR_POST_DRT=1
export PRE_FINAL_REPORT_TCL=/mnt/d/student-mini-v1-cpu-gpu/work/scripts/pdnfix_final.tcl
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk \
  FLOW_VARIANT=hierflat_dfi2 \
  OPENROAD_EXE=/home/soclab/.local/bin/openroad \
  YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 GDS_FINAL_FILE= \
  do-6_report > /home/nay/cpup3/pdnfix_6report.log 2>&1
rc=$?
echo "PDNFIX_6REPORT_RC=$rc" >> /home/nay/cpup3/pdnfix_6report.log
exit $rc
