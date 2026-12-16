import re
from pathlib import Path
src = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_abstract.lef').read_text(errors='ignore')
W, H = 1141.72, 632.475
pins = re.findall(r'^\s*PIN (\S+)\n(.*?)^\s*END \1\s*$', src, re.S | re.M)
sig = []
for name, blk in pins:
    if name in ('vdd','gnd'): continue
    direction = re.search(r'DIRECTION\s+(\S+)', blk).group(1)
    sig.append((name, direction))
inputs = [n for n,d in sig if d == 'INPUT']
outputs = [n for n,d in sig if d != 'INPUT']
print('inputs', len(inputs), 'outputs', len(outputs))
lines = [f'''VERSION 5.4 ;
NAMESCASESENSITIVE ON ;
BUSBITCHARS "[]" ;
DIVIDERCHAR "/" ;
UNITS
  DATABASE MICRONS 1000 ;
END UNITS
MACRO sky130_sram_1rw1r_128x256_8
   CLASS BLOCK ;
   FOREIGN sky130_sram_1rw1r_128x256_8 0 0 ;
   ORIGIN 0 0 ;
   SIZE {W} BY {H} ;
   SYMMETRY X Y R90 ;
   SITE unithd ;
''']
def pin_block(name, direction, layer, rect):
    x1,y1,x2,y2 = rect
    return f'''   PIN {name}
      DIRECTION {direction} ;
      USE SIGNAL ;
      PORT
         LAYER {layer} ;
         RECT {x1:.3f} {y1:.3f} {x2:.3f} {y2:.3f} ;
      END
   END {name}
'''
for i, name in enumerate(inputs):
    y = 4.0 + i*1.8
    if y > H-4: raise SystemExit('too many inputs')
    lines.append(pin_block(name, 'INPUT', 'met2', (0.3, y, 1.5, y+0.6)))
for i, name in enumerate(outputs):
    y = 4.0 + i*1.8
    if y > H-4: raise SystemExit('too many outputs')
    lines.append(pin_block(name, 'OUTPUT', 'met2', (W-1.5, y, W-0.3, y+0.6)))
lines.append(f'''   PIN vdd
      DIRECTION INOUT ;
      USE POWER ;
      SHAPE ABUTMENT ;
      PORT
         LAYER met3 ;
         RECT 0.000 0.500 {W:.3f} 2.000 ;
      END
   END vdd
   PIN gnd
      DIRECTION INOUT ;
      USE GROUND ;
      SHAPE ABUTMENT ;
      PORT
         LAYER met3 ;
         RECT 0.000 {H-2.0:.3f} {W:.3f} {H-0.5:.3f} ;
      END
   END gnd
   OBS
      LAYER met1 ;
         RECT 8.000 4.000 {W-8.0:.3f} {H-4.0:.3f} ;
      LAYER met2 ;
         RECT 8.000 4.000 {W-8.0:.3f} {H-4.0:.3f} ;
      LAYER met3 ;
         RECT 8.000 4.000 {W-8.0:.3f} {H-4.0:.3f} ;
      LAYER met4 ;
         RECT 8.000 4.000 {W-8.0:.3f} {H-4.0:.3f} ;
      LAYER met5 ;
         RECT 8.000 4.000 {W-8.0:.3f} {H-4.0:.3f} ;
   END
END sky130_sram_1rw1r_128x256_8
END LIBRARY
''')
out = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_clean.lef')
out.write_text(''.join(lines))
print('wrote', out, out.stat().st_size)
