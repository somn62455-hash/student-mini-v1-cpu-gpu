#!/usr/bin/env bash
set -uo pipefail
FLOW=/home/nay/cpup3/tools/orfs/flow
V=hierflat_dfi2
D=cpu_student_mini_physical_top_asic
RES=$FLOW/results/sky130hd/$D/$V
OUT=/home/nay/cpup3/work_phys/final_dfi2_pdnfix_work
mkdir -p "$OUT"
STUDENT_MINI_ROUTE_ODB=$RES/6_final.odb /home/soclab/.local/bin/openroad -exit -no_splash \
  /home/nay/cpup3/opt/sources/integration/student-mini/audit_platform_route.tcl \
  > "$OUT/audit_route.log" 2>&1
echo "PDNFIX_AUDIT_RC=$?" >> "$OUT/audit_route.log"
/home/soclab/.local/bin/openroad -exit -no_splash -threads 2 \
  /mnt/d/student-mini-v1-cpu-gpu/work_scripts/final_metrics.tcl \
  > "$OUT/final_metrics.log" 2>&1
echo "PDNFIX_METRICS_RC=$?" >> "$OUT/final_metrics.log"
/home/soclab/.local/bin/openroad -exit -no_splash -threads 2 \
  /mnt/d/student-mini-v1-cpu-gpu/work_scripts/final_hold_path.tcl \
  > "$OUT/final_hold_path.log" 2>&1
echo "PDNFIX_HOLD_RC=$?" >> "$OUT/final_hold_path.log"
echo VALIDATE_DONE
