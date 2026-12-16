import re
from pathlib import Path
src_p = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster.lef')
dst_p = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_raster_pdn.lef')
s = src_p.read_text()
m = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', s)
W, H = float(m.group(1)), float(m.group(2))
def strip_block(name, text):
    pat = re.compile(r'(\n\s*PIN ' + name + r'\n)(.*?)(\n\s*END ' + name + r'\b)', re.S)
    mm = pat.search(text)
    if not mm: raise SystemExit('missing '+name)
    return pat, mm
new_vdd = f'''      DIRECTION INOUT ;
      USE POWER ;
      SHAPE ABUTMENT ;
      PORT
         LAYER met3 ;
         RECT 0.000 0.500 {W:.3f} 2.000 ;
      END
'''
new_gnd = f'''      DIRECTION INOUT ;
      USE GROUND ;
      SHAPE ABUTMENT ;
      PORT
         LAYER met3 ;
         RECT 0.000 {H-2.0:.3f} {W:.3f} {H-0.5:.3f} ;
      END
'''
for name, new_body in [('vdd', new_vdd), ('gnd', new_gnd)]:
    pat = re.compile(r'(\n\s*PIN ' + name + r'\n)(.*?)(\n\s*END ' + name + r'\b)', re.S)
    mm = pat.search(s)
    if not mm: raise SystemExit('missing '+name)
    s = s[:mm.start()] + mm.group(1) + new_body + mm.group(3) + s[mm.end():]
dst_p.write_text(s)
print('wrote', dst_p, dst_p.stat().st_size)
