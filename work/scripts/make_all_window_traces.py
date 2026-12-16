import json, sys
from pathlib import Path
full=Path('/home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt')
sw=json.loads(Path('/home/nay/cpup3/work_gate/selected_windows.json').read_text())
outdir=Path('/home/nay/cpup3/work_gate/windows'); outdir.mkdir(parents=True, exist_ok=True)
# read trace events once
header=[]; events=[]
with full.open(errors='ignore') as f:
    for line in f:
        if line.startswith('L '): header.append(line); continue
        if not line or line[0]=='E': continue
        parts=line.split()
        if len(parts)<2: continue
        tag=parts[0]
        if tag=='W': continue
        cyc=int(parts[1])
        events.append((tag,cyc,parts[2] if len(parts)>2 else ''))
print('header',len(header),'events',len(events))
# sort selected windows by begin; they are disjoint and ascending
sel=sorted(sw['selected'], key=lambda x:x['begin'])
# For each window compute state before/at begin by scanning events; use pointer cumulative
lastI=None; lastO=None; idx=0
for w in sel:
    b=w['begin']; e=w['end']; dur=e-b
    while idx < len(events) and events[idx][1] <= b:
        tag,cyc,val=events[idx]
        if tag=='I': lastI=val
        elif tag=='O': lastO=val
        idx+=1
    start_idx=idx
    # find events with b < cyc < e (already passed cyc<=b); but need not consume past e permanently? windows ascending, next window later; we can advance main idx only up to <=b for next windows; for current events iterate forward without changing idx? Need next window's lastI/O includes events up to its begin; so we can consume current events later. Simpler: copy events slice using search from start_idx while cyc<e.
    j=start_idx
    with (outdir/f"win_{w['window']}.trace").open('w') as g:
        g.writelines(header)
        if lastI is not None: g.write(f'I 0 {lastI}\n')
        if lastO is not None: g.write(f'O 0 {lastO}\n')
        g.write('W 0 B\n')
        while j < len(events) and events[j][1] < e:
            tag,cyc,val=events[j]
            if cyc > b:
                if tag=='I': g.write(f'I {cyc-b} {val}\n')
                elif tag=='O': g.write(f'O {cyc-b} {val}\n')
            j+=1
        g.write(f'W {dur} E\nE {dur}\n')
    print('window',w['window'],w['operator'],w['ordinal'],'begin',b,'end',e,'events',j-start_idx,'size',(outdir/f"win_{w['window']}.trace").stat().st_size)
