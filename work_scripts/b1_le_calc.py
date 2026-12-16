import re
from pathlib import Path
# liberty pin caps cache
libtxt = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()
def pin_cap(master, pin):
    cell = master.replace('sky130_fd_sc_hd__','')
    i = libtxt.find('cell ("sky130_fd_sc_hd__' + cell + '")')
    if i < 0: return None
    j = libtxt.find('\n    cell (', i + 10)
    blk = libtxt[i:j]
    m = re.search(r'pin \("' + re.escape(pin) + r'"\) \{(.{0,800})', blk, re.S)
    if not m: return None
    c = re.search(r'capacitance\s*:\s*([\d.eE+-]+)', m.group(1))
    return float(c.group(1)) if c else None
# parse path stages
log = Path('/home/nay/cpup3/work_phys/final_selected_paths.log').read_text().splitlines()
out_re = re.compile(r'^\s*(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+[v^]\s+(\S+)\s+\(([^)]+)\)')
in_re = re.compile(r'^\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+[v^]\s+(\S+)\s+\(([^)]+)\)')
stages=[]; last_in=None
for ln in log:
    mo=out_re.match(ln)
    if mo:
        fan,cap,slew,delay,time,pin,master=mo.groups()
        stages.append(dict(pin=pin, master=master, cap=float(cap), delay=float(delay), inpin=last_in[0] if last_in else None, inmaster=last_in[1] if last_in else None, inslew=last_in[2] if last_in else None, iwire=last_in[3] if last_in else None))
        last_in=None; continue
    mi=in_re.match(ln)
    if mi:
        last_in=(mi.group(4),mi.group(5),float(mi.group(1)),float(mi.group(2)))
# logical effort parameters approximate
def gp(master):
    m=master.replace('sky130_fd_sc_hd__','')
    if m.startswith('buf_') or m.startswith('clkbuf_') or m.startswith('clkdlybuf'): return (1.0, 2.0)
    if m.startswith('inv') or m.startswith('clkinv'): return (1.0, 1.0)
    if m.startswith('nand2'): return (4/3, 2.0)
    if m.startswith('nand4'): return (2.0, 4.0)
    if m.startswith('nor2'): return (5/3, 2.0)
    if m.startswith('nor4'): return (9/3, 4.0)
    if m.startswith('o21ai'): return (2.0, 2.5)
    if m.startswith('a21oi'): return (2.0, 2.5)
    if m.startswith('o211ai'): return (2.5, 3.0)
    if m.startswith('a211o') or m.startswith('a211oi'): return (2.5, 3.0)
    if m.startswith('mux2i') or m.startswith('mux2'): return (2.0, 2.0)
    return (2.0, 2.0)
tau=0.020
print('idx master inpin cin cap h sta_cell_delay est_delay iwire slew')
sum_sta=0; sum_est=0; sum_wire=0
for idx in range(11,23):
    s=stages[idx]
    m=s['master']; p=s['inpin']
    pin=p.split('/')[-1]
    cin=pin_cap(m,pin)
    if cin is None: print('MISSING',idx,m,p); continue
    h=s['cap']/cin
    g,par=gp(m)
    est=tau*(g*h+par)
    print(idx, m.replace('sky130_fd_sc_hd__',''), pin, round(cin,6), round(s['cap'],4), round(h,2), round(s['delay'],3), round(est,3), s['iwire'], s['inslew'])
    sum_sta+=s['delay']; sum_est+=est; sum_wire+=s['iwire']
print('SUM stages 11-22 sta_cell',round(sum_sta,3),'est',round(sum_est,3),'wire',round(sum_wire,3),'sta_total',round(sum_sta+sum_wire,3))
