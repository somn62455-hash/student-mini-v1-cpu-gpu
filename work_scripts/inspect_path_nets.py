from pathlib import Path
import re, sys
spef = Path(sys.argv[1])
want = sys.argv[2:]
p = spef
names = {}
with p.open(errors='replace') as f:
    for line in f:
        if line.startswith('*D_NET'):
            break
        m = re.match(r'^\*(\d+)\s+(\S+)', line)
        if m:
            names[m.group(2)] = m.group(1)
ids = {names[w]: w for w in want if w in names}
print('missing names', [w for w in want if w not in names])
# stream through D_NET blocks
cur = None; buf = []
def flush(cur, buf):
    if cur is None: return
    text = ''.join(buf)
    m = re.match(r'^\*D_NET \*\d+ (\S+)', text)
    cap = m.group(1) if m else '?'
    rs = []
    if '*RES' in text:
        for line in text.split('*RES', 1)[1].splitlines():
            if line.startswith('*'): continue
            parts = line.split()
            if len(parts) >= 4:
                try: rs.append(float(parts[3]))
                except: pass
    print(f'{cur}: cap_pF={cap} sumR={sum(rs):.1f} nres={len(rs)}')
with p.open(errors='replace') as f:
    for line in f:
        if line.startswith('*D_NET'):
            flush(cur, buf)
            m = re.match(r'^\*D_NET \*(\d+) ', line)
            nid = m.group(1) if m else None
            if nid in ids:
                cur = ids[nid]; buf = [line]
            else:
                cur = None; buf = []
        elif cur is not None:
            buf.append(line)
            if line.startswith('*END'):
                flush(cur, buf); cur = None; buf = []
