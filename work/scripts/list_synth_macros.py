import re
from pathlib import Path
f = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/top-synth5/1_2_yosys.v').read_text()
# Yosys cell instantiation lines e.g. sky130_sram_1rw1r_128x256_8 name ( .clk0(...)...
srams = re.findall(r'^\s*sky130_sram_1rw1r_128x256_8\s+(\S+)\s*\(', f, re.M)
banks = re.findall(r'^\s*(student_mini_cpu_rom_bank_\d+)\s+(\S+)\s*\(', f, re.M)
print('SRAM count', len(srams)); print('\n'.join(srams[:20]))
print('BANK count', len(banks)); print(banks[:5])
Path('/home/nay/cpup3/work_phys/top/instance_names.txt').write_text('SRAM:\n'+'\n'.join(srams)+'\nBANKS:\n'+'\n'.join(f'{a} {b}' for a,b in banks)+'\n')
