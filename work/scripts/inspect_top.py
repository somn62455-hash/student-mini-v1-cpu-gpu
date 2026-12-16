import re, json
from pathlib import Path
stats = Path('/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/top-synth5/synth_stat.txt').read_text()
print('\n'.join(stats.splitlines()[:35]))
f = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/top-synth5/1_2_yosys.v').read_text()
print('sky130_sram instances:', f.count('sky130_sram_1rw1r_128x256_8 '))
print('bank module instances:', len(re.findall(r'student_mini_cpu_rom_bank_\d+ ', f)))
print('modules:', re.findall(r'^module (\S+)', f, re.M)[:20])
# count stdcells roughly by cell type prefixes
print('cell-like lines count:', len(re.findall(r'^\s+sky130_fd_sc_hd__', f, re.M)))
