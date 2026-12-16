import json, sys
from pathlib import Path
full=Path(sys.argv[1]); sw_path=Path(sys.argv[2]); outdir=Path(sys.argv[3])
outdir.mkdir(parents=True,exist_ok=True)
sw=json.loads(sw_path.read_text())
header=[]; events=[]
with full.open(errors='ignore') as f:
    for line in f:
        if line.startswith('L '): header.append(line); continue
        if not line or line[0]=='E': continue
        parts=line.split()
        if len(parts)<2: continue
        tag=parts[0]
        if tag=='W': continue
        events.append((tag,int(parts[1]),parts[2] if len(parts)>2 else ''))
print('header',len(header),'events',len(events))
sel=sorted(sw['selected'], key=lambda x:x['begin'])
lastI=None; lastO=None; idx=0
for w in sel:
    b=w['begin']; e=w['end']; dur=e-b
    while idx < len(events) and events[idx][1] <= b:
        tag,cyc,val=events[idx]
        if tag=='I': lastI=val
        elif tag=='O': lastO=val
        idx+=1
    j=idx
    with (outdir/f"win_{w['window']}.trace").open('w') as g:
        g.writelines(header)
        if lastI is not None: g.write(f'I 0 {lastI}\n')
        if lastO is not None: g.write(f'O 0 {lastO}\n')
        g.write('W 0 B\n')
        while j < len(events) and events[j][1] < e:
            tag,cyc,val=events[j]
            if cyc > b:
                if tag in ('I','O'): g.write(f'{tag} {cyc-b} {val}\n')
            j+=1
        g.write(f'W {dur} E\nE {dur}\n')
    print('window',w['window'],w['operator'],'events',j-idx,'bytes',(outdir/f"win_{w['window']}.trace").stat().st_size)
