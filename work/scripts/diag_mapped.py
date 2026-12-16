import json, sys
from pathlib import Path
sys.path.insert(0, '/home/nay/cpup3/opt/sources')
p = Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped.json')
print('exists', p.exists(), p.stat().st_size if p.exists() else None)
d = json.loads(p.read_text())
print('top keys', list(d.keys()))
mods = d.get('modules', {})
print('modules', list(mods.keys())[:10], 'count', len(mods))
TOP = 'cpu_student_mini_physical_top_asic'
if TOP in mods:
    ports = mods[TOP]['ports']
    print('top ports count', len(ports))
    for k, v in ports.items():
        print(' ', k, v['direction'], len(v['bits']))
else:
    print('TOP missing; names with top:', [k for k in mods if 'top' in k.lower()])
