import json, gzip
from pathlib import Path
root=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
ev=json.loads((root/'evidence-index.json').read_text())
print('--- physical/cpu/top files ---')
for f in ev['files']:
    if f['path'].startswith('physical/cpu/top'):
        print(f['path'], f.get('alias_of',''), f.get('source','')[:120])
print('--- power/cpu/replay ---')
for f in ev['files']:
    if f['path'].startswith('power/cpu/replay'):
        print(f)
c=json.loads((root/'power/cpu/completion.json').read_text())
print('keys', list(c.keys()))
for k in ('status','reason','replay','elapsed_seconds','window_instrumentation_cycles','summary'):
    v=c.get(k)
    print(k, str(v)[:1000])
# find physical top completion and report in package
for p in sorted((root/'physical/cpu/top').rglob('*')):
    if p.is_file(): print('FILE', p.relative_to(root), p.stat().st_size)
# print replay gatesim json if exists
for p in (root/'power/cpu/replay').rglob('*'):
    if p.is_file():
        print('REPLAY', p.relative_to(root), p.stat().st_size)
        if p.name.endswith('gatesim.json'):
            print(p.read_text()[:1500])
