#!/usr/bin/env bash
set -e
cd /home/nay/cpup3
for m in P3_ABLATE_T1 P3_ABLATE_T2; do
  gcc -O2 -std=c11 -D"$m" -I /mnt/d/student-mini-v1-cpu-gpu/work/src -I opt/sources/software -I opt/sources/software/include \
    /mnt/d/student-mini-v1-cpu-gpu/work/tools/host_eval.c \
    /mnt/d/student-mini-v1-cpu-gpu/work/src/student_mini_scalar.c \
    opt/sources/software/operator_scalar.c -o "/tmp/host_$m"
  "/tmp/host_$m" opt/sources/build/student-mini/input-images/32e74b59856919a902622148505d6a3ed35c675224b550139181b5824fb1b921/inputs.bin 1000 "/tmp/res_$m.bin"
  /usr/bin/python3 /mnt/d/student-mini-v1-cpu-gpu/work/tools/check_results.py opt/sources/data/golden/vectors.jsonl "/tmp/res_$m.bin"
done
