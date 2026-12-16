from pathlib import Path
import re
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()
for cell in ['clkdlybuf4s15_1', 'clkdlybuf4s18_1', 'clkdlybuf4s25_1', 'clkdlybuf4s50_1', 'clkbuf_1', 'clkbuf_2', 'clkbuf_4', 'clkbuf_8', 'clkbuf_16', 'buf_2', 'buf_4']:
    needle = 'cell ("sky130_fd_sc_hd__' + cell + '")'
    i = t.find(needle)
    if i < 0:
        print(cell, 'missing'); continue
    j = t.find('\n    cell (', i + 10)
    blk = t[i:j]
    # find first cell_rise block values
    m = re.search(r'cell_rise \("([^"]+)"\) \{(.*?)\}', blk, re.S)
    if not m:
        print(cell, 'no cell_rise'); continue
    vals = re.search(r'values\((.*?)\);', m.group(2), re.S)
    idx1 = re.search(r'index_1\("([^"]+)"\)', m.group(2))
    idx2 = re.search(r'index_2\("([^"]+)"\)', m.group(2))
    print('====', cell, m.group(1))
    if idx1: print(' idx1', idx1.group(1)[:80])
    if idx2: print(' idx2', idx2.group(1)[:100])
    if vals: print(' vals', re.sub(r'\s+', ' ', vals.group(1))[:300])
