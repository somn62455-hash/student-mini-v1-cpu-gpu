#!/usr/bin/env bash
set -euo pipefail
EV=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
PH=/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2
W=/home/nay/cpup3/work_phys
G=/home/nay/cpup3/work_gate
OUT=$EV/final_dfi2
mkdir -p "$OUT/logs" "$OUT/reports" "$PH"
cp -f "$W/power_dfi2/power_summary.json" "$OUT/power_summary.json"
cp -f "$W/power_dfi2/power_summary.json" "$PH/power_summary.json"
cp -f "$W/b1_3_calc.log" "$OUT/b1_3_calc.log"
cp -f "$W/run_gate_power.log" "$OUT/run_gate_power.log"
cp -f "$G/run_gate_windows.log" "$OUT/run_gate_windows.log"
cp -f "$G/dfi_gate_out/gatesim_windows.json" "$OUT/gatesim_windows.json" 2>/dev/null || true
cp -f "$G/verilator_final_report.json" "$OUT/verilator_final_report.json" 2>/dev/null || true
cp -f "$G/verilator_final_report.json" "$PH/verilator_final_report.json" 2>/dev/null || true
cp -f "$G/verilator_final_short.json" "$OUT/verilator_final_short.json" 2>/dev/null || true
cp -f "$G/verilator_final.time" "$OUT/verilator_final.time" 2>/dev/null || true
cp -f "$G/verilator_final.log" "$OUT/verilator_final.log" 2>/dev/null || true
# keep selected windows manifest and per-window power detail summary in evidence (small)
cp -f "$W/power_dfi2/p3-seed01/power.rpt" "$OUT/power_p3-seed01.rpt" 2>/dev/null || true
cp -f "$W/power_dfi2/p1-seed01/power.rpt" "$OUT/power_p1-seed01.rpt" 2>/dev/null || true
ls -lh "$OUT" | tail -20
