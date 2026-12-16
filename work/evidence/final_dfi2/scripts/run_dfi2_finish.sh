#!/usr/bin/env bash
set -u
cd /home/nay/cpup3/tools/orfs/flow
export SKIP_ANTENNA_REPAIR_POST_DRT=1
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk FLOW_VARIANT=hierflat_dfi2 \
  OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 \
  GDS_FINAL_FILE= finish > /home/nay/cpup3/hierflat_dfi2_finish.log 2>&1
echo rc=$?
tail -8 /home/nay/cpup3/hierflat_dfi2_finish.log
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.* 2>/dev/null
