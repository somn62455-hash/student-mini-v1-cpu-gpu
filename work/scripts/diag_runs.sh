#!/usr/bin/env bash
base=/home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2
for d in "$base"/*/; do
  echo "== $d"
  python3 - "$d" <<'PY'
import json,sys,os
d=sys.argv[1]
c=json.load(open(os.path.join(d,'completion.json')))
print({k:c.get(k) for k in ('target_run_complete','elapsed_seconds','reason','baseline_count','same_rom_baseline_and_nano')})
print('bindings sample:', list(c.get('bindings',{}).items())[:3])
print('files:', [f for f in os.listdir(d)][:30])
PY
  ls -la "$d"soc/gateware/obj_dir/Vsim 2>/dev/null || true
  ls -lh "$d"console.log 2>/dev/null || true
done
echo "=== opt_rtl1000 completion ==="
cat /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/completion.json
echo "=== opt_rtl1000 console tail ==="
tail -30 /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/console.log
echo "=== opt_rtl1000 inputs.json head ==="
head -c 600 /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/inputs.json
