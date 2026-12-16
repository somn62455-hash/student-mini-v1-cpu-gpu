import re

p = '/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.def'
# Bridge bbox in DEF DBU (1000/um): x 4807580..4809180, y 1678000..1689000
BX1, BY1, BX2, BY2 = 4807580, 1678000, 4809180, 1689000
M = 2000  # 2 um margin around bridge
X1, Y1, X2, Y2 = BX1-M, BY1-M, BX2+M, BY2+M

tok_re = re.compile(r'\(|\)|[^\s()]+')
net_re = re.compile(r'^-\s+(\S+)')

net_count = 0
hits = []
examples = 0

def parse_route_tokens(tokens, layer, last, path_pts, route_items):
    # route_items collects (layer, kind, coords, via)
    i = 0
    while i < len(tokens):
        if tokens[i] == '(':
            # expect ( x y )
            if i + 3 < len(tokens) and tokens[i+3] == ')':
                xs, ys = tokens[i+1], tokens[i+2]
                x = last[0] if xs == '*' else int(xs)
                y = last[1] if ys == '*' else int(ys)
                last = (x, y)
                # optional via name immediately after ')'
                via = None
                if i + 4 < len(tokens) and tokens[i+4] not in ('(', ')'):
                    via = tokens[i+4]
                    i += 5
                else:
                    i += 4
                route_items.append((layer, x, y, via))
                continue
        i += 1

def check_net(name, lines):
    global net_count, examples
    net_count += 1
    in_route = False
    route_tokens_by_line = []
    for line in lines:
        s = line.strip()
        if not in_route:
            if s.startswith('+ ROUTED'):
                rest = s[len('+ ROUTED'):].strip()
                route_tokens_by_line.append(rest)
                in_route = True
            continue
        if s.startswith('NEW '):
            route_tokens_by_line.append(s[4:].strip())
        elif s.endswith(';'):
            route_tokens_by_line.append(s.rstrip(';').strip())
            break
        else:
            route_tokens_by_line.append(s)
    if not route_tokens_by_line:
        return
    last = (0, 0)
    local = []
    prev_point = None
    prev_layer = None
    for rt in route_tokens_by_line:
        if not rt:
            continue
        toks = tok_re.findall(rt)
        if not toks:
            continue
        # first token should be layer
        layer = toks[0]
        last = (0, 0)
        pts = []
        i = 1
        while i < len(toks):
            if toks[i] == '(' and i+3 < len(toks) and toks[i+3] == ')':
                xs, ys = toks[i+1], toks[i+2]
                x = last[0] if xs == '*' else int(xs)
                y = last[1] if ys == '*' else int(ys)
                last = (x, y)
                via = None
                if i+4 < len(toks) and toks[i+4] not in ('(', ')'):
                    via = toks[i+4]
                    i += 5
                else:
                    i += 4
                pts.append((x, y, via))
                continue
            i += 1
        # Check points and consecutive segments in this path
        for j, (x, y, via) in enumerate(pts):
            if X1 <= x <= X2 and Y1 <= y <= Y2:
                local.append(('pt', layer, x, y, via))
            if j > 0:
                px, py, pvia = pts[j-1]
                # Manhattan segment; check bbox overlap with expanded bridge box
                if not (max(px, x) < X1 or min(px, x) > X2 or max(py, y) < Y1 or min(py, y) > Y2):
                    local.append(('seg', layer, px, py, x, y))
    if local:
        hits.append((name, local))
        if examples < 8:
            print('EXAMPLE_NET', name)
            for x in lines[:15]:
                print('   ', x.rstrip()[:180])
            examples += 1

section = False
cur_net = None
cur_lines = []
with open(p, errors='replace') as f:
    for line in f:
        s = line.rstrip('\n')
        st = s.strip()
        if not section:
            if st.startswith('NETS '):
                section = True
            continue
        if st.startswith('END NETS'):
            if cur_net is not None:
                check_net(cur_net, cur_lines)
            break
        m = net_re.match(st)
        if m:
            if cur_net is not None:
                check_net(cur_net, cur_lines)
            cur_net = m.group(1)
            cur_lines = [s]
        else:
            if cur_net is not None:
                cur_lines.append(s)

print('NETS_SCANNED', net_count)
print('BRIDGE_HITS', len(hits))
for name, h in hits[:200]:
    relevant = []
    for item in h:
        # item: ('pt', layer, x, y, via) or ('seg', layer, x1, y1, x2, y2)
        if item[0] == 'pt':
            layer = item[1]; via = item[4]
            if layer == 'met4' or (via and 'M4' in via):
                relevant.append(item)
        else:
            layer = item[1]
            if layer == 'met4':
                relevant.append(item)
    if relevant:
        print('M4_HIT', name, relevant[:20])

