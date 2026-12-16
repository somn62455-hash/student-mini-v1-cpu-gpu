from pathlib import Path
import re
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()

def cell_tables(cell):
    needle = 'cell ("sky130_fd_sc_hd__' + cell + '")'
    i = t.find(needle)
    if i < 0: return None
    j = t.find('\n    cell (', i + 10)
    blk = t[i:j]
    res = {}
    for kind in ('cell_rise', 'cell_fall'):
        m = re.search(kind + r' \("([^"]+)"\) \{(.*?)\n          \}', blk, re.S)
        if not m:
            # try generic non-greedy to values );
            m2 = re.search(kind + r' \("([^"]+)"\) \{(.*?)\}', blk, re.S)
            if not m2: continue
            body = m2.group(2)
        else:
            body = m.group(2)
        i1 = re.search(r'index_1\("([^"]+)"\)', body)
        i2 = re.search(r'index_2\("([^"]+)"\)', body)
        vals = re.search(r'values\((.*?)\);', body, re.S)
        if not (i1 and i2 and vals): continue
        xs = [float(v) for v in i1.group(1).split(',')]
        ys = [float(v) for v in i2.group(1).split(',')]
        rows = re.findall(r'"([^"]+)"', vals.group(1))
        if not rows:
            rows = [vals.group(1)]
        table = [[float(v) for v in r.split(',') if v.strip()] for r in rows]
        res[kind] = (xs, ys, table)
    return res

def interp(xs, ys, tab, x, y):
    def idx(arr, v):
        if v <= arr[0]: return 0, 0.0
        if v >= arr[-1]: return len(arr)-2, 1.0
        for k in range(len(arr)-1):
            if arr[k] <= v <= arr[k+1]:
                return k, (v-arr[k])/(arr[k+1]-arr[k])
        return len(arr)-2, 1.0
    i, tx = idx(xs, x)
    j, ty = idx(ys, y)
    a = tab[i][j]*(1-ty) + tab[i][j+1]*ty
    b = tab[i+1][j]*(1-ty) + tab[i+1][j+1]*ty
    return a*(1-tx) + b*tx

sts = [
    ('place31975', 0.110, 0.020, ['buf_4','buf_6','buf_8','buf_12','buf_16']),
    ('place30112', 0.201, 0.124, ['clkbuf_16','buf_8','buf_12','buf_16']),
    ('rebuffer44721', 0.253, 0.020, ['buf_4','buf_6','buf_8','buf_12','buf_16']),
    ('place28733', 0.042, 0.030, ['buf_4','buf_6','buf_8','buf_12']),
    ('rebuffer45676', 0.029, 0.058, ['buf_4','buf_6','buf_8','buf_12','buf_16']),
    ('place28738', 0.092, 0.164, ['buf_8','buf_12','buf_16']),
    ('place28736', 0.230, 0.246, ['buf_12','buf_16']),
    ('rebuffer45706', 0.272, 0.237, ['buf_12','buf_16']),
    ('rebuffer45711', 0.138, 0.201, ['buf_12','buf_16']),
]
for name, slew, load, cells in sts:
    print('==== stage', name, 'slew', slew, 'load', load)
    for c in cells:
        tabs = cell_tables(c)
        if not tabs:
            print(' ', c, 'no tables'); continue
        vals = []
        for k in ('cell_rise','cell_fall'):
            if k in tabs:
                xs, ys, tab = tabs[k]
                vals.append(interp(xs, ys, tab, slew, load))
        print(' ', c, 'rise/fall', [round(v,3) for v in vals], 'max', round(max(vals),3) if vals else None)
