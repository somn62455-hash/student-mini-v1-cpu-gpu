#!/usr/bin/env bash
ls -lh /home/nay/cpup3/work_gate/partial-trace.txt
python3 - <<'PY'
from pathlib import Path
src=Path('/home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt')
out=Path('/home/nay/cpup3/work_gate/short-trace.txt')
with src.open() as f, out.open('w') as g:
    for line in f:
        if line.startswith(('L ','I ','O ')):
            parts=line.split()
            if parts[0] != 'L' and int(parts[1]) > 30000:
                break
            g.write(line)
        elif line.startswith(('W ','E ')):
            parts=line.split()
            if int(parts[1]) > 30000:
                break
            g.write(line)
    g.write('E 30000\n')
print('short bytes', out.stat().st_size)
PY
w=/home/nay/cpup3/work_gate/test_speed
rm -rf "$w"; mkdir -p "$w"
/usr/bin/time -v /home/nay/cpup3/work_gate/gatesim \
  /home/nay/cpup3/work_gate/test_gatecompile/program/program.txt \
  /home/nay/cpup3/work_gate/test_gatecompile/program/saifmap.txt \
  /home/nay/cpup3/work_gate/short-trace.txt "$w" --begin 0 --check-from 1 --mismatch-log 5 > "$w/gatesim.log" 2> "$w/time.log" || true
cat "$w/gatesim.log"
grep -E 'Elapsed|User time|Maximum resident' "$w/time.log"
head -c 600 "$w/gatesim.json" 2>/dev/null; echo
