#!/usr/bin/env bash
set -euo pipefail
EV=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
PH=/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2
OUT=$EV/final_dfi2
mkdir -p "$OUT/logs" "$OUT/reports"
cp -f "$PH/final_metrics.log" "$OUT/final_metrics.log"
cp -f /home/nay/cpup3/work_phys/final_dfi2/final_metrics.json "$OUT/final_metrics.json"
cp -f "$PH/final_selected_paths.log" "$OUT/final_selected_paths.log"
cp -f "$PH/audit_route.log" "$OUT/audit_route.log"
cp -f "$PH/test_pdn_clean.log" "$OUT/test_pdn_clean.log"
cp -f "$PH/finish.log" "$OUT/finish.log"
cp -f "$PH/antenna_rounds_1_6_summary.json" "$OUT/antenna_rounds_1_6_summary.json"
cp -f "$PH/antenna_rounds_7_9_summary.json" "$OUT/antenna_rounds_7_9_summary.json"
cp -f "$PH/eco_summary.json" "$OUT/eco_summary.json"
cp -f "$PH/reports/5_route_drc.rpt" "$OUT/reports/5_route_drc.rpt"
cp -f "$PH/reports/drt_antennas.log" "$OUT/reports/drt_antennas.log"
cp -f "$PH/logs/6_report.json" "$OUT/logs/6_report.json"
cp -f "$PH/logs/6_report.log" "$OUT/logs/6_report.log"
cp -f "$PH/timing_route_detail.log" "$OUT/timing_route_detail.log" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_pre_report.json "$OUT/verilator_pre_report.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final_short.json "$OUT/verilator_final_short.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/final_gatesim/program/summary.json "$OUT/final_gatesim_program_summary.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final_report.json "$OUT/verilator_final_report.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_phys/power_dfi2/power_summary.json "$OUT/power_summary.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/dfi_gate_out/gatesim_windows.json "$OUT/gatesim_windows.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final.time "$OUT/verilator_final.time" 2>/dev/null || true
ls -lh "$OUT"
