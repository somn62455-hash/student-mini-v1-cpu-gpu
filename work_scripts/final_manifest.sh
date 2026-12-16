#!/usr/bin/env bash
set -euo pipefail
PH=/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2
cp -f /home/nay/cpup3/work_phys/final_dfi2/final_metrics.json "$PH/final_metrics.json"
cp -f /home/nay/cpup3/work_phys/final_hold_path.log "$PH/final_hold_path.log" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final_report.json "$PH/verilator_final_report.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final.time "$PH/verilator_final.time" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/verilator_final.log "$PH/verilator_final.log" 2>/dev/null || true
cp -f /home/nay/cpup3/work_gate/dfi_gate_out/gatesim_windows.json "$PH/gatesim_windows.json" 2>/dev/null || true
cp -f /home/nay/cpup3/work_phys/power_dfi2/power_summary.json "$PH/power_summary.json" 2>/dev/null || true
cd "$PH"
sha256sum 6_final.v 6_final.sdc 6_final.spef 6_final.def 6_final.odb final_metrics.json final_metrics.log final_selected_paths.log final_hold_path.log audit_route.log test_pdn_clean.log finish.log verilator_final_report.json verilator_final.time verilator_final.log gatesim_windows.json power_summary.json > SHA256SUMS.final
cat SHA256SUMS.final
