import re, sys, time
import numpy as np
from pathlib import Path
text = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.lef').read_text(errors='ignore')
start = re.search(r'^\s*OBS\s*$', text, re.M).start()
endm = re.search(r'^\s*END\s+sky130_sram_1rw1r_128x256_8\s*$', text[start:], re.M)
obs = text[start:start+endm.start()]
# split per layer
layers = {}
cur = None
for line in obs.splitlines():
    m = re.match(r'\s*LAYER\s+(\S+)', line)
    if m: cur = m.group(1); layers.setdefault(cur, []); continue
    m = re.match(r'\s*RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', line)
    if m and cur:
        a,b,c,d = map(float, m.groups())
        layers[cur].append((min(a,c), min(b,d), max(a,c), max(b,d)))
print('layers rects', {k: len(v) for k, v in layers.items()})
W, H = 1141.72, 632.475
for res in (2.0, 1.0, 0.5):
    nx, ny = int(np.ceil(W/res)), int(np.ceil(H/res))
    print('=== res', res, 'grid', nx, ny)
    for layer, rects in layers.items():
        t0=time.time(); g = np.zeros((ny, nx), dtype=bool)
        r = np.array(rects, dtype=float)
        x1 = np.clip((r[:,0]/res).astype(int), 0, nx); x2 = np.clip(np.ceil(r[:,2]/res).astype(int), 0, nx)
        y1 = np.clip((r[:,1]/res).astype(int), 0, ny); y2 = np.clip(np.ceil(r[:,3]/res).astype(int), 0, ny)
        # mark per rect rows (vectorized-ish loop in chunks)
        for a,b,c,d in zip(y1,y2,x1,x2):
            if b>a and d>c: g[a:b, c:d] = True
        # horizontal runs
        runs = 0
        for row in g:
            runs += int(np.count_nonzero(row[1:] != row[:-1]) // 2 + (1 if row[0] else 0))
        print(layer, 'coverage', round(g.mean(),3), 'runs', runs, 'sec', round(time.time()-t0,1))
