#!/usr/bin/env bash
echo <REDACTED> | sudo -S timeout 25 gdb -q /home/nay/cpup3/tools/orfs/tools/OpenROAD/build_clean/bin/openroad -p 23649 -batch -x /mnt/d/student-mini-v1-cpu-gpu/work_scripts/set_env3.gdb > /tmp/gdbout3.txt 2>&1
grep -E 'ip=|r=|v=|0x[0-9a-f]+:' /tmp/gdbout3.txt | tail -10
grep -iE 'cannot|error|could not|unable' /tmp/gdbout3.txt | tail -10
