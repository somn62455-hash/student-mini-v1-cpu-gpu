#!/usr/bin/env bash
set -euo pipefail
W=/home/nay/cpup3/work_nano12
EV=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/nano12
mkdir -p "$EV/logs" "$EV/scripts" "$EV/image" "$EV/bios"
cp -f "$W/results.json" "$EV/results.json"
cp -f "$W/build_driver.log" "$EV/build_driver.log"
cp -f "$W/run_questions_1_14.log" "$EV/run_questions_1_14.log"
cp -f "$W/test_q0.log" "$EV/test_q0.log"
for d in "$W"/runs/q*; do
  name=$(basename "$d")
  cp -f "$d/console.log" "$EV/logs/$name.console.log"
  cp -f "$d/result.json" "$EV/logs/$name.result.json"
done
cp -f "$W/image/student_mini_native_image.h" "$EV/image/student_mini_native_image.h"
cp -f "$W/image/manifest.json" "$EV/image/manifest.json"
cp -f "$W/bios/Makefile" "$EV/bios/Makefile"
cp -f "$W/bios/student_mini_native_session.c" "$EV/bios/student_mini_native_session.c"
S=/mnt/d/student-mini-v1-cpu-gpu/work/scripts
for f in nano12_prepare.py nano12_build_v2.py run_nano12_build.sh nano12_run_questions.py run_nano12_questions.sh copy_nano12_evidence.sh; do
  if [ -f "$S/$f" ]; then cp -f "$S/$f" "$EV/scripts/$f"; fi
done
cp -f /home/nay/cpup3/work_nano12/soc/software/bios/bios.bin "$EV/image/bios.bin"
cp -f /home/nay/cpup3/work_nano12/soc/gateware/sim.v "$EV/image/sim.v"
wc -l "$EV/results.json"
echo COPY_NANO12_DONE
