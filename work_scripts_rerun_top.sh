#!/usr/bin/env bash
set -e
base=/home/nay/cpup3/tools/orfs/flow
v=topflat6
for d in results objects logs reports; do
  dir="$base/$d/sky130hd/cpu_student_mini_physical_top_asic/$v"
  if [ -d "$dir" ]; then
    find "$dir" -maxdepth 1 -type f \( -name '3_*' -o -name '4_*' -o -name '5_*' -o -name '6_*' -o -name 'congestion*' \) -delete
  fi
done
# Remove lower-stage result aliases that depend on stage 2/3
rm -f "$base/results/sky130hd/cpu_student_mini_physical_top_asic/$v/3_place.odb" "$base/results/sky130hd/cpu_student_mini_physical_top_asic/$v/4_cts.odb" "$base/results/sky130hd/cpu_student_mini_physical_top_asic/$v/5_route.odb" 2>/dev/null || true
echo cleaned
