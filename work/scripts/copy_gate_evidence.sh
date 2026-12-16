#!/usr/bin/env bash
set -e
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw
mkdir -p "$ev/opt1000_cosim" "$ev/opt1000_dfi_cosim"
cp /home/nay/cpup3/work_gate/opt1000_cosim/console.log /home/nay/cpup3/work_gate/opt1000_cosim/summary.json "$ev/opt1000_cosim/"
cp /home/nay/cpup3/work_gate/opt1000_dfi_cosim/console.log /home/nay/cpup3/work_gate/opt1000_dfi_cosim/summary.json "$ev/opt1000_dfi_cosim/"
cp /home/nay/cpup3/work_gate/selected_windows_dfi.json "$ev/opt1000_dfi_cosim/"
gzip -c /home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt > "$ev/opt1000_cosim/port-trace.txt.gz"
gzip -c /home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt > "$ev/opt1000_dfi_cosim/port-trace.txt.gz"
ls -lh "$ev/opt1000_cosim" "$ev/opt1000_dfi_cosim"
