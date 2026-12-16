#!/usr/bin/env bash
set -e
orig=/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/sources
opt=/home/nay/cpup3/opt/sources
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
: > "$ev/reconstruction.patch"
diff -u "$orig/integration/litex/bios/Makefile" "$opt/integration/litex/bios/Makefile" >> "$ev/reconstruction.patch" || true
diff -u "$orig/scripts/run_student_mini_cpu.py" "$opt/scripts/run_student_mini_cpu.py" >> "$ev/reconstruction.patch" || true
wc -l "$ev/reconstruction.patch"
