import re
from pathlib import Path
p = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.lef')
text = p.read_text(errors='ignore')
pins = re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', text, re.S | re.M)
print('pins', len(pins))
rc = sorted(((blk.count('RECT'), name) for name, blk in pins), reverse=True)
print('top pins by RECT:', rc[:8])
print('signal pins sample:', [(n, blk.count('RECT')) for n, blk in pins if n not in ('vdd','gnd')][:20])
print('signal pins count', sum(1 for n,_ in pins if n not in ('vdd','gnd')))
for n, blk in pins:
    if n in ('vdd','gnd'):
        print(n, 'rects', blk.count('RECT'), 'bytes', len(blk), 'layers', sorted(set(re.findall(r'LAYER (\S+)', blk))))
m = re.search(r'^\s*OBS\n(.*?)^\s*END\s*$', text, re.S | re.M)
print('OBS found', bool(m), 'rects', m.group(1).count('RECT') if m else None)
print('tail lines:', '\n'.join(text.splitlines()[-8:]))
