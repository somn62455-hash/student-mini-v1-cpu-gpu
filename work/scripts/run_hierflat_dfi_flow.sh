#!/usr/bin/env bash
set -e
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk FLOW_VARIANT=hierflat_dfi1 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 finish > /home/nay/cpup3/hierflat_dfi1_phys.log 2>&1
rc=$?
echo rc=$rc
tail -20 /home/nay/cpup3/hierflat_dfi1_phys.log
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1/6_final.* 2>/dev/null
