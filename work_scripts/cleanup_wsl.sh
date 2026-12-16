#!/usr/bin/env bash
du -sh /home/nay/cpup3/tools/orfs/* 2>/dev/null | sort -h | tail -10
echo "===="
base=/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic
for v in topflat topflat1 topflat2 topflat3 topflat4 topflat5 topflat6 topflat7 topflat8 compact1 hierflat1 hierflat_dfi1 hierflat_dfi_d20 hierflat_dfi_d30 top-synth top-synth2 top-synth3 top-synth4 top-synth5; do
  rm -rf "$base/$v"
done
sync
echo cleaned
df -h / | tail -1
du -sh /home/nay/cpup3 /home/nay/cpup3/tools/orfs/flow/results 2>/dev/null
