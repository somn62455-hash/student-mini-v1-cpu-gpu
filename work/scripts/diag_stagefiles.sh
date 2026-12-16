#!/usr/bin/env bash
base=/home/nay/cpup3/opt/sources/build/student-mini
for d in cpu-boundary/* cpu-reset-boundary/* cpu-storage/* cpu-macro-mapping/*; do
  [ -d "$d" ] || continue
  echo "=== $d"
  ls -lh "$d" | head -20
  if [ -f "$d/completion.json" ]; then
    python3 - "$d/completion.json" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]))
print('status',c.get('status'),'keys',list(c.keys())[:20])
print('bindings', {k:v[:12] for k,v in list(c.get('bindings',{}).items())[:6]})
for k in ('parent_cpu','cpu_run','mapped','macro_count','top_memories'):
    if k in c: print(k, c[k] if not isinstance(c[k],list) else len(c[k]))
PY
  fi
done
echo "=== local-flow dirs ==="
find /home/nay/cpup3/opt/sources/build/student-mini/local-flow -maxdepth 2 -type f -printf '%p %s\n' | head -30
echo "=== boundary.v top/ports ==="
f=$(ls /home/nay/cpup3/opt/sources/build/student-mini/cpu-boundary/*/boundary.v | head -1)
grep -n '^module ' "$f" | head
echo "=== mapped_25bank module top ==="
grep -n '^module ' /home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v | head
echo "=== combined-cpu opt sim_rom files ==="
ls -lh /home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2/*/soc/gateware/*.init 2>/dev/null
sha256sum /home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2/*/soc/gateware/sim.v /home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2/*/soc/software/bios/bios.bin 2>/dev/null
sha256sum /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/bios.bin /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/sim.v 2>/dev/null
