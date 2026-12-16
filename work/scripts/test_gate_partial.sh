#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/test_replay1
rm -rf "$w"; mkdir -p "$w"
cp /home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt /home/nay/cpup3/work_gate/partial-trace.txt
/home/nay/cpup3/work_gate/gatesim \
  /home/nay/cpup3/work_gate/test_gatecompile/program/program.txt \
  /home/nay/cpup3/work_gate/test_gatecompile/program/saifmap.txt \
  /home/nay/cpup3/work_gate/partial-trace.txt "$w" \
  --windows 1 --stop --check-from 1 --mismatch-log 20 > "$w/gatesim.log" 2>&1 || true
cat "$w/gatesim.log"
cat "$w/gatesim.json" 2>/dev/null | head -c 1200; echo
ls -lh "$w"
