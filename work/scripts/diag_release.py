import json, re
from pathlib import Path
root=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
ev=json.loads((root/'evidence-index.json').read_text())
print(type(ev), list(ev.keys())[:10] if isinstance(ev,dict) else len(ev))
def walk(obj, path='', out=None, depth=0):
    if depth>6: return
    if isinstance(obj,dict):
        for k,v in obj.items():
            walk(v, path+'/'+str(k), out, depth+1)
    elif isinstance(obj,list):
        for i,v in enumerate(obj[:200]):
            walk(v, path+f'[{i}]', out, depth+1)
    elif isinstance(obj,str):
        if re.search(r'gate|gatesim|routed|post-route|6_final|physical', obj, re.I) or re.search(r'gate|gatesim|routed|post-route|6_final|physical', path, re.I):
            out.append((path, obj[:200]))
out=[]
walk(ev,'',out)
for p,s in out[:80]:
    print(p, '=>', s[:160])
print('--- release keys')
rel=json.loads((root/'release.json').read_text())
print(list(rel.keys())[:30])
for k,v in rel.items():
    if isinstance(v,(str,int,float)):
        print(k, str(v)[:200])
print('--- power/cpu files')
for p in sorted((root/'power/cpu').rglob('*')):
    if p.is_file(): print(p.relative_to(root), p.stat().st_size)
