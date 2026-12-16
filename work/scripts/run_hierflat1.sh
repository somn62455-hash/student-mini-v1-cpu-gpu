#!/usr/bin/env bash
set -e
r=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1
cp "$r/1_2_yosys.v" "$r/1_2_yosys_raw_bb.v"
cp /home/nay/cpup3/work_phys/merge/merged.v "$r/1_2_yosys.v"
rm -f "$r"/1_synth.odb "$r"/1_synth.sdc
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat.mk FLOW_VARIANT=hierflat1 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 finish > /home/nay/cpup3/hierflat1_phys.log 2>&1
rc=$?
echo rc=$rc
tail -20 /home/nay/cpup3/hierflat1_phys.log
ls -lh "$r"/6_final.* 2>/dev/null
