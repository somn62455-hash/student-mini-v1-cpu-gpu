import sys
from pathlib import Path
full=Path(sys.argv[1]); begin=int(sys.argv[2]); end=int(sys.argv[3]); out=Path(sys.argv[4])
header=[]; lastI=None; lastO=None; events=[]
with full.open(errors='ignore') as f:
    for line in f:
        if line.startswith('L '):
            header.append(line)
            continue
        if not line or line[0]=='E': continue
        parts=line.split()
        if parts[0]=='W': continue
        cyc=int(parts[1])
        if cyc < begin:
            if parts[0]=='I': lastI=parts[2]
            elif parts[0]=='O': lastO=parts[2]
        elif cyc == begin:
            if parts[0]=='I': lastI=parts[2]
            elif parts[0]=='O': lastO=parts[2]
        elif cyc > begin and cyc < end:
            events.append((cyc-begin, line))
        elif cyc >= end:
            if parts[0]=='I': pass
            # we can keep scanning? events beyond end not needed, but need lastI/lastO at begin already known
            if cyc > end: break
# Note events at cycle==begin were folded into initial state; but input changes at cycle begin need to be applied at cycle 0.
# Emit initial I/O values at cycle 0, then W B, then events cycle>0.
with out.open('w') as g:
    g.writelines(header)
    if lastI is not None: g.write(f'I 0 {lastI}\n')
    if lastO is not None: g.write(f'O 0 {lastO}\n')
    g.write('W 0 B\n')
    for rel, line in events:
        parts=line.split()
        parts[1]=str(rel)
        g.write(' '.join(parts)+'\n')
    dur=end-begin
    g.write(f'W {dur} E\nE {dur}\n')
print('wrote',out,'header',len(header),'events',len(events),'dur',dur)
