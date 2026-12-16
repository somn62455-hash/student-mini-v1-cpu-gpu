import re, json, sys
from pathlib import Path
from collections import Counter
trace=Path(sys.argv[1]); cons_path=Path(sys.argv[2]); out_path=Path(sys.argv[3])
cons=cons_path.read_text(errors='ignore')
recs={}
for m in re.finditer(r'STUDENT_CPU ordinal=(\d+) .*?cycles=0:(\d+)', cons):
    recs[int(m.group(1))]=int(m.group(2))
pairs=[]; cur=None; last_cycle=0; nb=ne=0
with trace.open(errors='ignore') as f:
    for line in f:
        if line.startswith('W '):
            p=line.split(); cyc=int(p[1]); what=p[2]
            if what=='B': nb+=1; cur=cyc
            elif what=='E' and cur is not None:
                ne+=1; pairs.append((cur,cyc,cyc-cur)); cur=None
        elif line.startswith(('I ','O ')):
            try: last_cycle=max(last_cycle,int(line.split()[1]))
            except: pass
print('records',len(recs),'B',nb,'E',ne,'pairs',len(pairs),'last_cycle',last_cycle)
offs=[]
for i in range(min(len(pairs)-1,len(recs))):
    offs.append(pairs[i+1][2]-recs[i])
print('offsets min/max',min(offs),max(offs),'common',Counter(offs).most_common(8))
# selected windows 1..10,331..340,661..670
sel=[]
for op,ords in [('p1',range(0,10)),('p2',range(330,340)),('p3',range(660,670))]:
    for ordinal in ords:
        win=ordinal+1
        if win < len(pairs):
            sel.append(dict(operator=op,ordinal=ordinal,window=win,begin=pairs[win][0],end=pairs[win][1],duration=pairs[win][2],
                            offset=pairs[win][2]-recs.get(ordinal,0)))
print('selected',len(sel),'offsets',[s['offset'] for s in sel])
out=dict(records=recs,record_count=len(recs),pair_count=len(pairs),last_cycle=last_cycle,
         offset_min=min(offs),offset_max=max(offs),offset_common=Counter(offs).most_common(5),
         selected=sel)
out_path.write_text(json.dumps(out,indent=2)+'\n')
print('wrote',out_path)
