#!/usr/bin/env bash
set -euo pipefail
EV=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/final_dfi2
S=/mnt/d/student-mini-v1-cpu-gpu/work/scripts
S2=/mnt/d/student-mini-v1-cpu-gpu/work_scripts
mkdir -p "$EV/scripts"
for f in run_antenna_rounds.py run_eco_dfi2.py run_dfi2_fresh_route.sh run_dfi2_finish.sh run_dfi2_audit.sh build_final_gatesim.sh build_final_gate_verilator.sh run_final_verilator.sh run_pre_verilator.sh run_gate_windows.py run_gate_power_flat.py run_auto_windows_power.sh final_metrics.tcl report_selected_paths.tcl final_hold_path.tcl b1_path_table.py b1_le_calc.py b1_3_calc.py collect_final_metrics.py; do
  if [ -f "$S/$f" ]; then cp -f "$S/$f" "$EV/scripts/$f"; fi
  if [ -f "$S2/$f" ]; then cp -f "$S2/$f" "$EV/scripts/$f"; fi
done
for f in tfix1.tcl tfix2.tcl tfix3.tcl tfix4.tcl tfix5.tcl tfix6.tcl tfix7.tcl tfix8.tcl antfix1.tcl antfix2.tcl antfix3.tcl antfix4.tcl antfix5.tcl antfix6.tcl spef_net_elmore_calc.py spef_net_elmore.py; do
  if [ -f "$S2/$f" ]; then cp -f "$S2/$f" "$EV/scripts/$f"; fi
  if [ -f "$S/$f" ]; then cp -f "$S/$f" "$EV/scripts/$f"; fi
done
cp -f /home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk "$EV/scripts/config_hierflat_dfi.mk"
cp -f /home/nay/cpup3/work_phys/top/pdn.tcl "$EV/scripts/pdn.tcl"
cp -f /home/nay/cpup3/work_phys/top/macro-placement-hierflat.tcl "$EV/scripts/macro-placement-hierflat.tcl"
cp -f /home/nay/cpup3/work_phys/top/constraint.sdc "$EV/scripts/constraint.sdc"
ls -lh "$EV/scripts" | tail -10
