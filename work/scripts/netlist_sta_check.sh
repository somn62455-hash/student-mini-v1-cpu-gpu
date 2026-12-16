#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/sta_check
rm -rf "$w"; mkdir -p "$w"
cat > "$w/sta.tcl" <<'EOF'
read_lef /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lef/sky130_fd_sc_hd.tlef
read_lef /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef
read_lef /home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster_pdn.lef
read_liberty /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty /home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib
read_verilog $::env(NET)
link_design cpu_student_mini_physical_top_asic
read_sdc /home/nay/cpup3/work_phys/top/constraint.sdc
report_checks -path_delay max -digits 3 -fields {slew cap input_pins nets} > $::env(RPT)
EOF
for v in hierflat1_d15 hierflat_dfi1; do
  if [ "$v" = hierflat1_d15 ]; then net=/home/nay/cpup3/work_phys/merge/merged.v; else net=/home/nay/cpup3/work_phys/merge_dfi/merged.v; fi
  NET="$net" RPT="$w/$v.rpt" /home/soclab/.local/bin/openroad -exit -no_splash -threads 1 "$w/sta.tcl" > "$w/$v.log" 2>&1 || true
  echo "== $v"; grep -E 'Startpoint|Endpoint|slack \(' "$w/$v.rpt" | head -6; tail -3 "$w/$v.log"
done
