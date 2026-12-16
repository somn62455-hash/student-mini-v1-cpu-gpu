#!/usr/bin/env bash
cd /home/nay/cpup3/tools/orfs/flow
make DESIGN_CONFIG=/home/nay/cpup3/work_phys/top/config_dfi_d30.mk FLOW_VARIANT=hierflat_dfi_d30 OPENROAD_EXE=/home/soclab/.local/bin/openroad YOSYS_EXE=/usr/bin/yosys NUM_CORES=4 finish > /home/nay/cpup3/dfi_d30.log 2>&1
echo d30_rc=$?
tail -5 /home/nay/cpup3/dfi_d30.log
