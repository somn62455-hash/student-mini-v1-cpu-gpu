#!/usr/bin/env bash
set -euo pipefail
EV=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/final_dfi2_pdnfix
PH=/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2_pdnfix
WF=/home/nay/cpup3/work_phys/final_dfi2_pdnfix_work
RES=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
LOG=/home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
REP=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
S=/mnt/d/student-mini-v1-cpu-gpu/work/scripts
mkdir -p "$EV/logs" "$EV/reports" "$EV/scripts" "$PH/logs" "$PH/reports" "$PH/power"
cp -f "$RES/6_final.v" "$PH/6_final.v"
cp -f "$RES/6_final.sdc" "$PH/6_final.sdc"
cp -f "$RES/6_final.def" "$PH/6_final.def"
cp -f "$RES/6_final.odb" "$PH/6_final.odb"
cp -f "$RES/6_final.spef" "$PH/6_final.spef"
cp -f "$LOG/6_report.json" "$EV/logs/6_report.json"
cp -f "$LOG/6_report.json" "$PH/logs/6_report.json"
cp -f "$LOG/6_report.log" "$EV/logs/6_report.log"
cp -f "$LOG/6_report.log" "$PH/logs/6_report.log"
cp -f "$REP/5_route_drc.rpt" "$EV/reports/5_route_drc.rpt"
cp -f "$REP/5_route_drc.rpt" "$PH/reports/5_route_drc.rpt"
cp -f "$REP/drt_antennas.log" "$EV/reports/drt_antennas.log"
cp -f "$REP/drt_antennas.log" "$PH/reports/drt_antennas.log"
for f in audit_route.log final_metrics.log final_hold_path.log; do
  cp -f "$WF/$f" "$EV/$f"
  cp -f "$WF/$f" "$PH/$f"
done
cp -f /home/nay/cpup3/work_phys/pdnfix_test.log "$EV/pdnfix_test.log"
cp -f /home/nay/cpup3/work_phys/pdnfix_test.log "$PH/pdnfix_test.log"
cp -f /home/nay/cpup3/pdnfix_6report.log "$EV/pdnfix_6report.log"
cp -f /home/nay/cpup3/pdnfix_6report.log "$PH/pdnfix_6report.log"
cp -f /home/nay/cpup3/work_phys/run_gate_power_pdnfix.log "$EV/run_gate_power_pdnfix.log"
cp -f /home/nay/cpup3/work_phys/run_gate_power_pdnfix.log "$PH/run_gate_power_pdnfix.log"
for f in pdnfix_final.tcl run_pdnfix_6report.sh run_pdnfix_validate.sh run_power_pdnfix.sh pdnfix_test.tcl check_bridge_region.py; do
  if [ -f "$S/$f" ]; then cp -f "$S/$f" "$EV/scripts/$f"; fi
done
cp -f /mnt/d/student-mini-v1-cpu-gpu/work_scripts/pdnfix_test.tcl "$EV/scripts/pdnfix_test.tcl"
cp -f /mnt/d/student-mini-v1-cpu-gpu/work_scripts/check_bridge_region.py "$EV/scripts/check_bridge_region.py"
cp -f /mnt/d/student-mini-v1-cpu-gpu/work_scripts/final_metrics.tcl "$EV/scripts/final_metrics.tcl"
cp -f /mnt/d/student-mini-v1-cpu-gpu/work_scripts/final_hold_path.tcl "$EV/scripts/final_hold_path.tcl"
cp -f /mnt/d/student-mini-v1-cpu-gpu/work_scripts/collect_final_metrics.py "$EV/scripts/collect_final_metrics.py"
if [ -f /home/nay/cpup3/work_phys/power_dfi2_pdnfix/power_summary.json ]; then
  cp -f /home/nay/cpup3/work_phys/power_dfi2_pdnfix/power_summary.json "$EV/power_summary.json"
  cp -f /home/nay/cpup3/work_phys/power_dfi2_pdnfix/power_summary.json "$PH/power_summary.json"
  cp -f /home/nay/cpup3/work_phys/power_dfi2_pdnfix/p3-seed01/power.rpt "$EV/power_p3-seed01.rpt"
  cp -f /home/nay/cpup3/work_phys/power_dfi2_pdnfix/p1-seed01/power.rpt "$EV/power_p1-seed01.rpt"
fi
cd "$PH"
sha256sum 6_final.v 6_final.sdc 6_final.spef 6_final.def 6_final.odb logs/6_report.json logs/6_report.log reports/5_route_drc.rpt reports/drt_antennas.log audit_route.log final_metrics.log final_hold_path.log pdnfix_6report.log > SHA256SUMS.final
echo COPY_PDN_FIX_DONE
ls -lh "$EV" | tail -15
