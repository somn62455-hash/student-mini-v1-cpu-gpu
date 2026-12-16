import re, collections
from pathlib import Path
s=Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster_pdn.lef').read_text()
pins=re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', s, re.S|re.M)
print('pins', len(pins))
lays=collections.Counter(); met3=[]
for name,blk in pins:
    for m in re.finditer(r'LAYER\s+(\S+)\s*;(.*?)(?=LAYER|END|\Z)', blk, re.S):
        lay=m.group(1); rects=re.findall(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', m.group(2))
        lays[lay]+=len(rects)
        if lay=='met3' and name not in ('vdd','gnd'):
            for r in rects: met3.append((name,)+tuple(map(float,r)))
print('rects per layer', lays)
print('met3 signal pin shapes', len(met3), met3[:10])
# print pins in area near (560,105)
for name,blk in pins:
    for m in re.finditer(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', blk):
        x1,y1,x2,y2=map(float,m.groups())
        if x1<700 and x2>450 and y1<130 and y2>80:
            print('pin near area', name, (x1,y1,x2,y2), re.findall(r'LAYER\s+(\S+)', blk))
