#!/usr/bin/env bash
root=/home/nay/cpup3/opt/sources/scripts
echo "=== scripts referencing gatesim / 6_final / gatesim.py ==="
grep -lE 'student_mini_gatesim|6_final\.v|gatesim' "$root"/*.py | xargs -n1 basename
echo "=== references in cpu replay scripts ==="
grep -nE 'gatesim|6_final|gate|port.trace|port_trace|ports' "$root/run_student_mini_cpu_rom_replay.py" "$root/run_student_mini_cpu_rombanks_replay.py" "$root/run_student_mini_cpu_dfi_replay.py" "$root/run_student_mini_cpu_boundary_replay.py" "$root/run_student_mini_cpu_activity_trace.py" 2>/dev/null | head -80
echo "=== list tests/rtl ==="
ls /home/nay/cpup3/opt/sources/tests/rtl | head -40
echo "=== cpu test mains ==="
grep -nE 'run|port|trace|SRAM|sram|macro|STUDENT_CPU' /home/nay/cpup3/opt/sources/tests/rtl/student_mini_cpu_failfast_main.cpp 2>/dev/null | head -30
echo "=== gatesim main/compile args ==="
sed -n '599,720p' /home/nay/cpup3/opt/sources/scripts/student_mini_gatesim.py
