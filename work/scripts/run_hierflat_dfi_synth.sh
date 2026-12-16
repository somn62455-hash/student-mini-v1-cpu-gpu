#!/usr/bin/env bash
set -e
cp /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/config_hierflat_dfi.mk /home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk FLOW_VARIANT=hierflat_dfi1 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 \
  results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1/1_2_yosys.v \
  results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1/1_2_yosys.sdc \
  > /home/nay/cpup3/hierflat_dfi1_synth.log 2>&1
echo synth_rc=$?
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/merge_hierflat_dfi.py
r=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1
cp "$r/1_2_yosys.v" "$r/1_2_yosys_raw_bb.v"
cp /home/nay/cpup3/work_phys/merge_dfi/merged.v "$r/1_2_yosys.v"
rm -f "$r"/1_synth.odb "$r"/1_synth.sdc
ls -lh "$r/1_2_yosys.v"
