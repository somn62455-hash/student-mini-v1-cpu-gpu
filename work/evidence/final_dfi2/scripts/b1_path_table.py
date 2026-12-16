import re, sys
from pathlib import Path
log = Path('/home/nay/cpup3/work_phys/final_selected_paths.log').read_text()
lines = log.splitlines()
out_re = re.compile(r'^\s*(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+[v^]\s+(\S+)\s+\(([^)]+)\)')
in_re = re.compile(r'^\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+[v^]\s+(\S+)\s+\(([^)]+)\)')
stages = []
pin_ctx = []
for ln in lines:
    mi = in_re.match(ln)
    if mi and not out_re.match(ln):
        pin_ctx.append((mi.group(4), mi.group(5), float(mi.group(1)), float(mi.group(2))))
        continue
    mo = out_re.match(ln)
    if mo:
        fan, cap, slew, delay, time, pin, master = mo.groups()
        # input pin is previous pin_ctx if it belongs to this cell
        cin = None
        if pin_ctx:
            ipin, imaster, islew, iwire = pin_ctx[-1]
            if imaster == master and ipin.split('/')[-1] in ('A','A1','A2','A3','A4','B','B1','B2','C','C1','D','S','0','1'):
                cin = ipin
        stages.append(dict(pin=pin, master=master, fan=int(fan), cap=float(cap), slew=float(slew), delay=float(delay), time=float(time), inpin=pin_ctx[-1][0] if pin_ctx else None, inmaster=pin_ctx[-1][1] if pin_ctx else None, inslew=pin_ctx[-1][2] if pin_ctx else None, iwire=pin_ctx[-1][3] if pin_ctx else None))
        pin_ctx = []
for i,s in enumerate(stages):
    print(i, s['pin'], s['master'].replace('sky130_fd_sc_hd__',''), 'in', s['inpin'], 'cap', s['cap'], 'slew', s['slew'], 'delay', s['delay'], 'iwire', s['iwire'])
