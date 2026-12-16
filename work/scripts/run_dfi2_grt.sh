#!/usr/bin/env bash
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk FLOW_VARIANT=hierflat_dfi2 \
  OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 \
  results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_1_grt.odb \
  > /home/nay/cpup3/hierflat_dfi2_grt.log 2>&1
echo rc=$?
tail -5 /home/nay/cpup3/hierflat_dfi2_grt.log
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_1_grt.odb 2>/dev/null
