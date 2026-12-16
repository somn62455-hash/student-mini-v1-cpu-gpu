from pathlib import Path
import re
lines = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text().splitlines()
for cell in ['dfxtp_1', 'dfxtp_2', 'dfxtp_4', 'edfxtp_1']:
    needle = 'cell ("sky130_fd_sc_hd__' + cell + '")'
    start = next(k for k, l in enumerate(lines) if needle in l)
    end = start + 1
    while end < len(lines) and not (lines[end].strip().startswith('cell (') and lines[end].startswith('    cell')):
        end += 1
    print('====', cell, 'lines', start, end)
    cur_pin = None
    for k in range(start, end):
        l = lines[k]
        m = re.match(r'\s+pin \("([^"]+)"\)', l)
        if m:
            cur_pin = m.group(1)
            continue
        if cur_pin in ('D', 'CLK', 'DE'):
            if 'capacitance :' in l:
                print(' ', cur_pin, 'cap', l.strip())
            if 'timing_type : setup_rising' in l or 'timing_type : hold_rising' in l:
                print(' ', cur_pin, l.strip())
            if 'related_pin : "CLK"' in l:
                pass
            if 'values (' in l and 'setup' in ''.join(lines[max(start, k-15):k]):
                pass
    # simpler: extract setup tables: find pin D timing blocks with related_pin CLK and setup_rising
    blk = '\n'.join(lines[start:end])
    # locate timing blocks
    for m in re.finditer(r'timing \(\) \{(.*?)\n        \}', blk, re.S):
        tb = m.group(1)
        if 'setup_rising' in tb:
            idx = tb.find('setup_rising')
            print(' SETUP snippet:', tb[idx-200:idx+500].replace('\n', ' ')[:650])
            break
