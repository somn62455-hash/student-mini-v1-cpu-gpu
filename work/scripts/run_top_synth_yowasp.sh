#!/usr/bin/env bash
set -e
source /home/nay/cpup3/venv/bin/activate
export HOME=/home/nay
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config.mk FLOW_VARIANT=top-synth4 \
  OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/home/nay/cpup3/yosys_wrap.sh \
  NUM_CORES=4 results/sky130hd/cpu_student_mini_physical_top_asic/top-synth4/1_2_yosys.v \
  > /home/nay/cpup3/top_synth3.log 2>&1 || { tail -25 /home/nay/cpup3/top_synth3.log; exit 1; }
ls -lh results/sky130hd/cpu_student_mini_physical_top_asic/top-synth4/1_2_yosys.v
tail -5 /home/nay/cpup3/top_synth3.log
