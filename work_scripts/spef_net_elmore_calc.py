from pathlib import Path
import re, sys, collections
spef = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.spef')
netname = sys.argv[1] if len(sys.argv) > 1 else 'net28737'
names = {}
with spef.open(errors='replace') as f:
    for line in f:
        if line.startswith('*D_NET'):
            break
        m = re.match(r'^\*(\d+)\s+(\S+)', line)
        if m:
            names[m.group(2)] = m.group(1)
nid = names[netname]
txt = spef.read_text(errors='replace')
m = re.search(r'^\*D_NET \*' + nid + r' (\S+)\n(.*?)^\*END', txt, re.S | re.M)
cap_total = float(m.group(1)); body = m.group(2)
sec = None; gnd = collections.defaultdict(float); cpl = collections.defaultdict(float); res = []; conns = []
for line in body.splitlines():
    if line.startswith('*CONN'): sec='CONN'; continue
    if line.startswith('*CAP'): sec='CAP'; continue
    if line.startswith('*RES'): sec='RES'; continue
    if line.startswith('*END'): break
    if sec=='CONN': conns.append(line)
    elif sec=='CAP':
        p=line.split()
        if len(p)==3: gnd[p[1]] += float(p[2])
        elif len(p)>=4:
            cpl[p[1]] += float(p[3])/2.0
            cpl[p[2]] += float(p[3])/2.0
    elif sec=='RES':
        p=line.split()
        if len(p)>=4: res.append((p[1],p[2],float(p[3])))
print('conns', conns)
root = None; loads = []
for c in conns:
    # *I *id:pin I *D master
    m2 = re.match(r'\*I (\S+) ([IO])', c)
    if m2:
        if m2.group(2)=='O': root = m2.group(1)
        else: loads.append(m2.group(1))
print('root', root, 'loads', loads)
adj = collections.defaultdict(list)
for a,b,r in res:
    adj[a].append((b,r)); adj[b].append((a,r))
# DFS rooted at root
parent = {root: None}; pedge = {}; order = [root]
stack = [root]
while stack:
    u = stack.pop()
    for v,r in adj[u]:
        if v == parent.get(u): continue
        if v in parent: continue
        parent[v] = u; pedge[v] = r; stack.append(v); order.append(v)
# subtree caps
def calc(include_cpl):
    caps = {}
    allnodes = set(gnd)|set(cpl)
    for n in allnodes:
        caps[n] = gnd.get(n,0.0) + (cpl.get(n,0.0) if include_cpl else 0.0)
    sub = collections.defaultdict(float)
    for u in reversed(order):
        sub[u] += caps.get(u,0.0)
        p = parent.get(u)
        if p is not None:
            sub[p] += sub[u]
    delays = {}
    for ld in loads:
        node = ld
        if node not in parent:
            # maybe load connected via node not reached? skip
            continue
        d = 0.0; cur = node
        while parent.get(cur) is not None:
            p = parent[cur]; r = pedge[cur]
            # downstream cap of edge p->cur is sub[cur]
            d += r * sub[cur]
            cur = p
        delays[ld] = d  # ohm * pF = ps? 1 ohm*1pF = 1e-12 s = 1 ps
    return caps, sub, delays, order
for inc in (False, True):
    caps, sub, delays, order = calc(inc)
    print('include_cpl', inc, 'total_gnd_cap_pF', round(sum(caps.values()),5), 'elmore_ps', {k: round(v,1) for k,v in delays.items()})
print('SPEF total_cap_pF', cap_total)
