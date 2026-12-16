import re, json
from pathlib import Path
trace=Path('/home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt')
cons=Path('/home/nay/cpup3/work_gate/opt1000_cosim/console.log').read_text(errors='ignore')
recs={}
for m in re.finditer(r'STUDENT_CPU ordinal=(\d+) .*?cycles=0:(\d+)', cons):
    recs[int(m.group(1))]=int(m.group(2))
pairs=[]; cur=None; last_cycle=0; nb=0; ne=0; maxline=0
with trace.open(errors='ignore') as f:
    for line in f:
        if line.startswith('W '):
            p=line.split(); cyc=int(p[1]); what=p[2]
            if what=='B':
                nb+=1; cur=cyc
            elif what=='E' and cur is not None:
                ne+=1; pairs.append((cur,cyc,cyc-cur)); cur=None
        elif line.startswith(('I ','O ')):
            try: last_cycle=max(last_cycle,int(line.split()[1]))
            except: pass
print('records',len(recs),'B',nb,'E',ne,'pairs',len(pairs),'last_event_cycle',last_cycle)
print('first',pairs[:3],'last',pairs[-3:])
# check pair i+1 duration vs record i cycles for offsets
offs=[]
for i in range(min(len(pairs)-1,len(recs))):
    offs.append(pairs[i+1][2]-recs[i])
from collections import Counter
print('offset min/max',min(offs),max(offs),'common',Counter(offs).most_common(8))
print('first5 offsets', offs[:5], 'around 329..331', offs[328:331], 'around 659..661', offs[658:661])
# Save selected window cycle ranges for 30 MINI-01 records
sel=[]
for op,ords in [('p1',list(range(0,10))),('p2',list(range(330,340))),('p3',list(range(660,670)))]:
    for ordinal in ords:
        win=ordinal+1
        if win < len(pairs):
            sel.append(dict(operator=op,ordinal=ordinal,window=win,begin=pairs[win][0],end=pairs[win][1],duration=pairs[win][2]))
print('selected',len(sel), 'p3 last', sel[-1] if sel else None)
Path('/home/nay/cpup3/work_gate/selected_windows.json').write_text(json.dumps(dict(records=recs,pairs=len(pairs),selected=sel),indent=2))
