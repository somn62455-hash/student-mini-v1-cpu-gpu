#!/usr/bin/env bash
set -e
# kill current hierflat_dfi1 flow pids
for pid in $(ps -eo pid,args | grep -E 'hierflat_dfi1' | grep -v grep | awk '{print $1}'); do kill $pid 2>/dev/null || true; done
sleep 2
base=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic
srcdir=$base/hierflat_dfi1
cfgdir=/home/nay/cpup3/work_phys/top
# config d30
sed -e 's/^export PLACE_DENSITY = 0.15/export PLACE_DENSITY = 0.30/' /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/config_hierflat_dfi.mk > "$cfgdir/config_dfi_d30.mk"
# config d20 with seed
sed -e 's/^export PLACE_DENSITY = 0.15/export PLACE_DENSITY = 0.20/' /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/config_hierflat_dfi.mk > "$cfgdir/config_dfi_d20.mk"
echo 'export GPL_RANDOM_SEED = 7' >> "$cfgdir/config_dfi_d20.mk"
cp "$cfgdir/config_dfi_d30.mk" "$cfgdir/config_dfi_d20.mk" /mnt/d/student-mini-v1-cpu-gpu/work_phys/top/
for v in hierflat_dfi_d30 hierflat_dfi_d20; do
  mkdir -p "$base/$v"
  for f in 1_synth.odb 1_synth.sdc 1_2_yosys.v 1_2_yosys.sdc 1_1_yosys_canonicalize.rtlil clock_period.txt mem.json; do
    cp -p "$srcdir/$f" "$base/$v/$f"
  done
done
echo setup_done
