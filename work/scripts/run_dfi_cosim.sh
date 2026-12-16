#!/usr/bin/env bash
set -e
cd /home/nay/cpup3/work_gate/opt1000_dfi_cosim
rm -f port-trace.txt console.log stderr.log
/usr/bin/time -v ./obj/Vcpu_boundary_replay > console.log 2> stderr.log
echo "rc=$?"
tail -5 console.log
tail -8 stderr.log
ls -lh port-trace.txt console.log
