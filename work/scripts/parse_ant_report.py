import re, sys
from pathlib import Path
for fn in sys.argv[1:]:
    print('====', fn)
    txt = Path(fn).read_text(errors='replace')
    cur_net = None; cur_pin = None; violated_nets=[]; details=[]
    for line in txt.splitlines():
        m = re.match(r'Net: (\S+)', line)
        if m:
            cur_net = m.group(1); cur_pin = None; continue
        m = re.match(r'\s+Pin:\s+(\S+) \(([^)]+)\)', line)
        if m:
            cur_pin = (m.group(1), m.group(2)); continue
        if 'VIOLATED' in line:
            details.append((cur_net, cur_pin, line.strip()))
    print('violated lines:', len(details))
    seen = []
    for net, pin, line in details:
        key = (net, pin)
        if key not in [d[:2] for d in seen]:
            seen.append((net, pin, line))
    for s in seen[:40]:
        print(' ', s)
