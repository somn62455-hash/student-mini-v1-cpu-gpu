import hashlib
from pathlib import Path
ROOT=Path('/home/soclab/gpup3')
out=[]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or p.name=='MANIFEST.sha256': continue
    rel=p.relative_to(ROOT).as_posix()
    # active/incomplete work products are excluded until their batch completes
    if rel.startswith('04_gate/logs/'): continue
    if rel.startswith('07_nano/work/'): continue
    if rel.startswith('04_gate/replay_') and rel.endswith('/summary.jsonl'): continue
    parts=rel.split('/')
    if len(parts)>=3 and parts[0]=='04_gate' and parts[1].startswith('replay_') and parts[2].endswith('-c0'):
        if not (p.parent/'gatesim.json').exists(): continue
        # Stable evidence manifest freezes the 10-seed P3-MINI-01 gate records;
        # P3 full summary tracks the 660 completed records; active P1/P2 batch
        # records are tracked by gate_progress.json until that batch completes.
        if not (660 <= int(parts[2][:4]) <= 669): continue
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    out.append(f'{h.hexdigest()}  ./{rel}')
(ROOT/'MANIFEST.sha256').write_text('\n'.join(out)+'\n')
print('manifest entries',len(out))
