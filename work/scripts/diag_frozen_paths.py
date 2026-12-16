import gzip,re
from pathlib import Path
root=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
t=gzip.open(root/'physical/cpu/top/logs/6_finish.rpt.gz','rt',errors='ignore').read()
lines=t.splitlines()
for i,l in enumerate(lines):
    if l.startswith('Startpoint:'):
        st=l[len('Startpoint:'):].strip()
        # find next endpoint
        ep=''
        for j in range(i+1,min(i+8,len(lines))):
            if lines[j].startswith('Endpoint:'): ep=lines[j][len('Endpoint:'):].strip(); break
        print(i, st, '->', ep)
print('--- wrdata lines')
for i,l in enumerate(lines):
    if 'wrdata' in l and ('Endpoint' in l or 'Startpoint' in l):
        print(i,l)
print('--- vortex lib refs')
ev=(root/'evidence-index.json').read_text()
refs=sorted(set(re.findall(r'[^" ]*vortex[^" ]*', ev)))
for r in refs:
    if 'lib' in r or 'lef' in r or 'gds' in r: print(r[:200])
