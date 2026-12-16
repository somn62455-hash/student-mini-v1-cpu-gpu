#!/usr/bin/env bash
base=/home/nay/cpup3/opt/sources/build/student-mini
echo "=== dirs ==="
ls -la "$base/cpu-boundary" "$base/cpu-reset-boundary" "$base/cpu-storage" "$base/cpu-macro-mapping" | head -50
echo "=== find completion.json ==="
find "$base/cpu-boundary" "$base/cpu-reset-boundary" "$base/cpu-storage" "$base/cpu-macro-mapping" -maxdepth 2 -name completion.json
echo "=== rom_words format ==="
head -c 400 "$base/local-flow/02-rom-banks/rom_words.json"; echo
python3 - <<'PY'
import json,hashlib,re
from pathlib import Path
rw=json.loads(Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/rom_words.json').read_text())
print(type(rw), list(rw.keys())[:5] if isinstance(rw,dict) else len(rw))
if isinstance(rw,dict):
    for k,v in list(rw.items())[:3]:
        print(k, type(v), (len(v), v[:3]) if hasattr(v,'__len__') else v)
for name,p in [('combined','/home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2/d0430a039f50c200c76e8866706b3802bd6f96c03677dbd4d7a0fda331dd92de/soc/gateware/sim_rom.init'),
               ('opt1000','/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/sim_rom.init')]:
    s=Path(p).read_text()
    words=[int(x.strip(),16) for x in s.split() if x.strip()]
    print(name,'words',len(words),'sha',hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16], 'first3', [hex(w) for w in words[:3]])
# extract rom words list from rw
if isinstance(rw,dict):
    ws = None
    for k in ('words','rom','data'):
        if k in rw: ws=rw[k]; break
    if ws is None:
        # maybe list per bank
        print('keys sample values types', {k:type(v).__name__ for k,v in list(rw.items())[:5]})
PY
echo "=== stage completion info ==="
for f in $(find "$base/cpu-boundary" "$base/cpu-reset-boundary" "$base/cpu-storage" "$base/cpu-macro-mapping" -maxdepth 2 -name completion.json); do
  echo "-- $f"
  python3 - "$f" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]))
print({k:c.get(k) for k in ('status','cpu_run','parent_cpu','macro_count','input_sha')})
b=c.get('bindings',{})
for k,v in b.items():
    if 'sim.v' in k or 'bios.bin' in k or 'inputs.bin' in k or 'cpu-run' in k or 'combined-cpu' in k or 'soc/gateware' in k:
        print(' bind', k, v[:16])
PY
done
