import re
from pathlib import Path
text = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_abstract.lef').read_text()
pins = re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', text, re.S | re.M)
for name, blk in pins:
    if name in ('vdd','gnd'): continue
    layer = re.search(r'LAYER (\S+)', blk).group(1)
    rects = [tuple(map(float, m)) for m in re.findall(r'RECT\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', blk)]
    xs = [r[0] for r in rects]+[r[2] for r in rects]; ys = [r[1] for r in rects]+[r[3] for r in rects]
    if name in ('din0[0]','dout0[0]','dout1[0]','clk0','clk1','wmask0[0]','wmask0[15]','addr0[0]','csb0','web0'):
        print(name, layer, len(rects), 'bbox', min(xs), min(ys), max(xs), max(ys))
# overall edge distances of signal pins
mind = [1e9]*4
layers=set()
for name, blk in pins:
    if name in ('vdd','gnd'): continue
    layers.update(re.findall(r'LAYER (\S+)', blk))
    for m in re.findall(r'RECT\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', blk):
        x1,y1,x2,y2 = map(float, m)
        mind[0]=min(mind[0], x1); mind[1]=min(mind[1], y1); mind[2]=min(mind[2], 1141.72-x2); mind[3]=min(mind[3], 632.475-y2)
print('min edge distances left,bottom,right,top', mind, 'layers', layers)
