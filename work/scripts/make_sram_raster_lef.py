import re, numpy as np
from pathlib import Path
full = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.lef').read_text(errors='ignore')
abs_lef = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_abstract.lef').read_text()
start = re.search(r'^\s*OBS\s*$', full, re.M).start()
endm = re.search(r'^\s*END\s+sky130_sram_1rw1r_128x256_8\s*$', full[start:], re.M)
obs = full[start:start+endm.start()]
layers = {}
cur = None
for line in obs.splitlines():
    m = re.match(r'\s*LAYER\s+(\S+)', line)
    if m: cur = m.group(1); layers.setdefault(cur, []); continue
    m = re.match(r'\s*RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', line)
    if m and cur:
        a,b,c,d = map(float, m.groups()); layers[cur].append((min(a,c),min(b,d),max(a,c),max(b,d)))
# pin blocks from abstract
pins = re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', abs_lef, re.S | re.M)
W,H = 1141.72, 632.475
res = 1.0
nx, ny = int(np.ceil(W/res)), int(np.ceil(H/res))
out_obs = []
for layer in ('met1','met2','met3'):
    g = np.zeros((ny,nx), dtype=bool)
    arr = np.array(layers.get(layer, []), dtype=float)
    if len(arr):
        x1 = np.clip((arr[:,0]/res).astype(int),0,nx); x2 = np.clip(np.ceil(arr[:,2]/res).astype(int),0,nx)
        y1 = np.clip((arr[:,1]/res).astype(int),0,ny); y2 = np.clip(np.ceil(arr[:,3]/res).astype(int),0,ny)
        for a,b,c,d in zip(y1,y2,x1,x2):
            if b>a and d>c: g[a:b,c:d] = True
    # clear pin access windows on this layer
    halo = 0.5
    for name, blk in pins:
        blklayers = set(re.findall(r'LAYER\s+(\S+)', blk))
        if layer not in blklayers: continue
        for m in re.finditer(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', blk):
            a,b,c,d = map(float, m.groups())
            xa = max(0, int(np.floor((min(a,c)-halo)/res))); xb = min(nx, int(np.ceil((max(a,c)+halo)/res)))
            ya = max(0, int(np.floor((min(b,d)-halo)/res))); yb = min(ny, int(np.ceil((max(b,d)+halo)/res)))
            g[ya:yb, xa:xb] = False
    # merge into horizontal runs and then vertical merge equal runs
    runs_count = 0
    # simple output each row runs; merge vertically with dict of (x1,x2)->(ystart,yend)
    active = {}
    rects = []
    for y in range(ny+1):
        row = g[y] if y < ny else np.zeros(nx, dtype=bool)
        edges = np.flatnonzero(row[1:] != row[:-1]) + 1
        starts = np.r_[0, edges]; ends = np.r_[edges, nx]
        cur_runs = {(int(s),int(e)) for s,e in zip(starts,ends) if row[s]}
        # close runs not continuing
        for run in list(active):
            if run not in cur_runs:
                y0 = active.pop(run)
                rects.append((run[0]*res, y0*res, run[1]*res, y*res))
        for run in cur_runs:
            if run not in active: active[run] = y
    out_obs.append((layer, rects))
    print(layer, 'rects', len(rects))
# build LEF
prefix = abs_lef[:re.search(r'^\s*OBS\s*$', abs_lef, re.M).start()]
lines = [prefix.rstrip('\n'), '   OBS']
for layer, rects in out_obs:
    lines.append(f'      LAYER {layer} ;')
    for x1,y1,x2,y2 in rects:
        lines.append(f'         RECT {x1:.3f} {y1:.3f} {x2:.3f} {y2:.3f} ;')
lines += ['   END', 'END sky130_sram_1rw1r_128x256_8', 'END LIBRARY', '']
out = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster.lef')
out.write_text('\n'.join(lines))
print('wrote', out, out.stat().st_size)
