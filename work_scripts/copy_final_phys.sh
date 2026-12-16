#!/usr/bin/env bash
set -euo pipefail
R=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
L=/home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
P=/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2
W=/home/nay/cpup3/work_phys
OUT=/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2
mkdir -p "$OUT/logs" "$OUT/reports" "$OUT/work"
cp -f "$R/6_final.v" "$OUT/6_final.v"
cp -f "$R/6_final.sdc" "$OUT/6_final.sdc"
cp -f "$R/6_final.spef" "$OUT/6_final.spef"
cp -f "$R/6_final.def" "$OUT/6_final.def"
cp -f "$R/6_final.odb" "$OUT/6_final.odb"
cp -f "$L/6_report.json" "$OUT/logs/6_report.json"
cp -f "$L/6_report.log" "$OUT/logs/6_report.log"
cp -f "$P/5_route_drc.rpt" "$OUT/reports/5_route_drc.rpt"
cp -f "$P/drt_antennas.log" "$OUT/reports/drt_antennas.log"
cp -f "$W/final_metrics.log" "$OUT/final_metrics.log"
cp -f "$W/final_selected_paths.log" "$OUT/final_selected_paths.log"
cp -f "$W/final_dfi2/audit_route.log" "$OUT/audit_route.log"
cp -f /home/nay/cpup3/hierflat_dfi2_finish.log "$OUT/finish.log"
cp -f "$W/timing_final_route_detail.log" "$OUT/timing_route_detail.log" 2>/dev/null || true
cp -f "$W/test_pdn_clean.log" "$OUT/test_pdn_clean.log" 2>/dev/null || true
cp -f "$W/antenna_dfi2/summary.json" "$OUT/antenna_rounds_1_6_summary.json" 2>/dev/null || true
cp -f "$W/antenna_dfi2_clean/summary.json" "$OUT/antenna_rounds_7_9_summary.json" 2>/dev/null || true
cp -f "$W/eco_dfi2/summary.json" "$OUT/eco_summary.json" 2>/dev/null || true
ls -lh "$OUT"
