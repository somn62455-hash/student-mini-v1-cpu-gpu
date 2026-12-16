import re
from pathlib import Path
f = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat1/1_2_yosys.v').read_text()
srams = re.findall(r'^\s*sky130_sram_1rw1r_128x256_8\s+(\S+)\s*\(', f, re.M)
print(len(srams)); print('\n'.join(srams))
