import re
from pathlib import Path
src = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8.lef')
text = src.read_text(errors='ignore')
idx = re.search(r'^\s*OBS\s*$', text, re.M).start()
macro_pos = text.index('MACRO sky130_sram_1rw1r_128x256_8')
prefix = text[:idx]
out = prefix + '''   OBS
      LAYER met1 ;
         RECT 0.000 0.000 1141.720 632.475 ;
      LAYER met2 ;
         RECT 0.000 0.000 1141.720 632.475 ;
      LAYER met3 ;
         RECT 0.000 0.000 1141.720 632.475 ;
   END
END sky130_sram_1rw1r_128x256_8
END LIBRARY
'''
dst = Path('/home/nay/cpup3/work_phys/rtl/sky130_sram_1rw1r_128x256_8_abstract.lef')
dst.write_text(out)
print('wrote', dst, len(out), 'bytes, rects', out.count('RECT'))
