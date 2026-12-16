#!/usr/bin/env bash
set -e
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gen_top_placement_hierflat.py
cp /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/config_hierflat.mk /home/nay/cpup3/work_phys/top/config_hierflat.mk
cp /home/nay/cpup3/work_phys/top/macro-placement-hierflat.tcl /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat.mk FLOW_VARIANT=hierflat1 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 \
  results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1/1_2_yosys.v \
  results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1/1_2_yosys.sdc \
  > /home/nay/cpup3/hierflat1_synth.log 2>&1
echo rc=$?
tail -20 /home/nay/cpup3/hierflat1_synth.log
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1/
