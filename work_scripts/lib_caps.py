import re
from pathlib import Path
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()
for cell in ['buf_1', 'buf_2', 'buf_4', 'buf_6', 'buf_8', 'buf_12', 'buf_16', 'clkbuf_16', 'nor2b_4', 'dfxtp_1', 'dfxtp_2', 'dfxtp_4']:
    needle = 'cell ("sky130_fd_sc_hd__' + cell + '")'
    i = t.find(needle)
    if i < 0:
        print(cell, 'missing'); continue
    j = t.find('\n    cell (', i + 10)
    blk = t[i:j]
    out = {}
    for pn in ['A', 'D', 'CLK', 'DIODE']:
        m = re.search(r'pin \("' + pn + r'"\) \{(.{0,600})', blk, re.S)
        if m:
            c = re.search(r'capacitance\s*:\s*([\d.eE+-]+)', m.group(1))
            out[pn] = c.group(1) if c else None
    print(cell, out)
