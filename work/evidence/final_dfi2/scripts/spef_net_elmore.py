from pathlib import Path
import re, sys
spef = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.spef')
netname = sys.argv[1] if len(sys.argv) > 1 else 'net28737'
# read name map until first D_NET
names = {}
with spef.open(errors='replace') as f:
    for line in f:
        if line.startswith('*D_NET'):
            break
        m = re.match(r'^\*(\d+)\s+(\S+)', line)
        if m:
            names[m.group(2)] = m.group(1)
# maybe names map is after D_NET? SPEF usually map before first D_NET. Check
print('name map entries', len(names), 'target?', names.get(netname))
nid = names.get(netname)
if nid is None:
    # try escaped variants
    for k in names:
        if netname in k or k in netname:
            print('cand', k, names[k])
    sys.exit(1)
txt = spef.read_text(errors='replace')
m = re.search(r'^\*D_NET \*' + nid + r' (\S+)\n(.*?)^\*END', txt, re.S | re.M)
if not m:
    print('D_NET not found'); sys.exit(1)
cap_total = float(m.group(1)); body = m.group(2)
print('NET', netname, 'D_NET id', nid, 'total_cap_pF', cap_total)
print('\n'.join(body.splitlines()[:50]))
# parse sections
sec = None; caps = {}; conns = []; res = []
for line in body.splitlines():
    if line.startswith('*CONN'): sec='CONN'; continue
    if line.startswith('*CAP'): sec='CAP'; continue
    if line.startswith('*RES'): sec='RES'; continue
    if line.startswith('*END'): break
    if sec=='CONN':
        conns.append(line)
    elif sec=='CAP':
        p = line.split()
        if len(p)>=4:
            caps[p[1]] = caps.get(p[1],0.0)+float(p[3])
    elif sec=='RES':
        p = line.split()
        if len(p)>=4:
            res.append((p[1],p[2],float(p[3])))
print('CAPS', caps)
print('RES', res[:10], 'nres', len(res))
