import re, collections
from pathlib import Path
base = Path('/home/nay/cpup3/work_phys/rtl')
for fn in ['sky130_sram_1rw1r_128x256_8_abstract.lef','sky130_sram_1rw1r_128x256_8_raster.lef']:
    txt = (base/fn).read_text(errors='ignore')
    print('=====', fn, len(txt))
    m = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', txt)
    W,H = float(m.group(1)), float(m.group(2))
    print('SIZE', W, H)
    pins = re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', txt, re.S|re.M)
    print('pins', len(pins))
    edges = collections.Counter(); layers = collections.Counter()
    per_group = collections.Counter()
    bbox = {}
    for name, blk in pins:
        if name in ('vdd','gnd'): continue
        lay = re.search(r'LAYER\s+(\S+)', blk).group(1)
        rects = re.findall(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', blk)
        x1=min(float(r[0]) for r in rects); y1=min(float(r[1]) for r in rects)
        x2=max(float(r[2]) for r in rects); y2=max(float(r[3]) for r in rects)
        cx=(x1+x2)/2; cy=(y1+y2)/2
        if cy < 20: edge='bottom'
        elif cy > H-20: edge='top'
        elif cx < 20: edge='left'
        elif cx > W-20: edge='right'
        else: edge='interior'
        pre = re.sub(r'\[\d+\]$','',name)
        edges[(pre,edge)] += 1
        layers[(pre,lay)] += 1
        per_group[pre]+=1
        if pre not in bbox: bbox[pre]=[x1,y1,x2,y2]
        else:
            b=bbox[pre]; b[0]=min(b[0],x1); b[1]=min(b[1],y1); b[2]=max(b[2],x2); b[3]=max(b[3],y2)
    print('groups', dict(per_group))
    print('edges:')
    for k,v in sorted(edges.items()): print(' ',k,v)
    print('layers:')
    for k,v in sorted(layers.items()): print(' ',k,v)
    for pre,b in bbox.items(): print(' bbox', pre, [round(x,1) for x in b])
    for pg in ('vdd','gnd'):
        mm = re.search(r'PIN '+pg+r'\n(.*?)^\s*END '+pg, txt, re.S|re.M)
        if mm:
            blk=mm.group(1)
            rects=re.findall(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', blk)
            lays=collections.Counter(re.findall(r'LAYER\s+(\S+)', blk))
            # bbox
            rs=[tuple(map(float,r)) for r in rects]
            bb=[min(r[0] for r in rs),min(r[1] for r in rs),max(r[2] for r in rs),max(r[3] for r in rs)]
            print(pg, 'rects', len(rects), 'layers', dict(lays), 'bbox', bb, 'first', rects[:2])
    obs = txt.split('OBS',1)[1]
    cur=None; obsrects=collections.defaultdict(list)
    for line in obs.splitlines():
        m2=re.search(r'LAYER\s+(\S+)', line)
        if m2: cur=m2.group(1)
        m3=re.search(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', line)
        if m3: obsrects[cur].append(tuple(map(float,m3.groups())))
    for lay,rs in obsrects.items():
        area=sum((r[2]-r[0])*(r[3]-r[1]) for r in rs)
        print('OBS', lay, 'n', len(rs), 'area_frac', round(area/(W*H),3), 'sample', rs[:2])
