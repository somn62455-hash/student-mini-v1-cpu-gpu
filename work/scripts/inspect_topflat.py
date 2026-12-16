import re
from pathlib import Path
p = Path('/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/topflat1/synth_stat.txt')
if p.exists(): print('\n'.join(p.read_text().splitlines()[:22]))
f = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat1/1_2_yosys.v').read_text()
print('sky130_sram instances:', len(re.findall(r'^\s*sky130_sram_1rw1r_128x256_8\s+', f, re.M)))
print('stdcell module definitions:', re.findall(r'^module (\S+)', f, re.M)[:10])
print('stdcell inst lines:', len(re.findall(r'^\s*sky130_fd_sc_hd__', f, re.M)))
print('bank module inst lines:', len(re.findall(r'student_mini_cpu_rom_bank_\d+', f)))
