import json, re, gzip
from pathlib import Path
root=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
ev=json.loads((root/'evidence-index.json').read_text())
paths=[f['path'] for f in ev['files']]
# summarize top-level dirs under physical/cpu and power/cpu
import collections
dirs=collections.Counter()
for p in paths:
    parts=p.split('/')
    if parts[0] in ('physical','power') and len(parts)>=3:
        dirs['/'.join(parts[:3])]+=1
for k,v in sorted(dirs.items()): print(k,v)
print('--- physical/cpu/top or cpu files ---')
for p in paths:
    if p.startswith('physical/cpu/') and not p.startswith('physical/cpu/rom-bank') and not p.startswith('physical/cpu/gpu'):
        print(p)
print('--- power/cpu completion files ---')
for p in paths:
    if p.startswith('power/cpu/') and ('completion' in p or 'gatesim' in p or 'replay' in p):
        print(p)
# print power/cpu/completion summary keys from opt sources power/cpu/completion.json
c=json.loads(Path('/home/nay/cpup3/opt/sources/power/cpu/completion.json').read_text())
print('power completion keys', list(c.keys())[:30])
for k in ('status','reason','replay','elapsed_seconds','window_instrumentation_cycles','elapsed_seconds'):
    v=c.get(k)
    if isinstance(v,dict): print(k, {kk:vv for kk,vv in v.items() if kk not in ('windows',)})
    else: print(k, str(v)[:300])
if 'records' in c: print('records', len(c['records']), 'sample', {k:c['records'][0][k] for k in ('operator','seed','total_mw','input_sha256','activity_sha256','netlist_sha256','spef_sha256') if k in c['records'][0]})
print('summary', c.get('summary'))
