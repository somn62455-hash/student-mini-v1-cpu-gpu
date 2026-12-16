#!/usr/bin/env bash
set -e
cd /home/nay/cpup3
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
mkdir -p "$ev/source"
cp opt/sources/software/student_mini_scalar.c opt/sources/software/operator_scalar.c opt/sources/software/student_mini_native_nano.c "$ev/source/"
: > "$ev/opt_software.patch"
for f in student_mini_scalar.c operator_scalar.c student_mini_native_nano.c; do
  diff -u "parent/sources/software/$f" "opt/sources/software/$f" >> "$ev/opt_software.patch" || true
done
: > "$ev/reconstruction.patch"
diff -u parent/sources/integration/litex/bios/Makefile opt/sources/integration/litex/bios/Makefile >> "$ev/reconstruction.patch" || true
diff -u parent/sources/scripts/run_student_mini_cpu.py opt/sources/scripts/run_student_mini_cpu.py >> "$ev/reconstruction.patch" || true
wc -l "$ev/opt_software.patch" "$ev/reconstruction.patch"
