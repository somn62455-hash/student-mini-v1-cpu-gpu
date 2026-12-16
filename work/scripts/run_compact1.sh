#!/usr/bin/env bash
set -e
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/make_sram_raster_pdn_lef.py
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/gen_top_placement_compact.py
cp /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/config_compact.mk /home/nay/cpup3/work_phys/top/config_compact.mk
cp /home/nay/cpup3/work_phys/top/macro-placement-compact.tcl /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/
cp /home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster_pdn.lef /mnt/d/student-mini-v1-cpu-gpu/work_phys/rtl/
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_compact.mk FLOW_VARIANT=compact1 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 finish > /home/nay/cpup3/compact1_phys.log 2>&1
rc=$?
echo rc=$rc
tail -20 /home/nay/cpup3/compact1_phys.log
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/compact1/6_final.* 2>/dev/null
