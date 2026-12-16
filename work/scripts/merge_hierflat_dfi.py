import re, subprocess, hashlib
from pathlib import Path
base=Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd')
work=Path('/home/nay/cpup3/work_phys/merge_dfi')
work.mkdir(parents=True, exist_ok=True)
raw=base/'cpu_student_mini_physical_top_asic/hierflat_dfi1/1_2_yosys.v'
text=raw.read_text()
pattern=re.compile(r'\nmodule\s+student_mini_cpu_rom_bank_\d\d\b.*?\nendmodule', re.S)
text2, n = pattern.subn('', text)
print('stripped bank module stubs', n, 'modules left', re.findall(r'^module\s+([^\s(]+)', text2, re.M)[:5])
stripped=work/'top_raw_stripped.v'; stripped.write_text(text2)
lib='/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
bs=[]
for i in range(25):
    p=base/f'student_mini_cpu_rom_bank_{i:02d}/bank{i:02d}/1_2_yosys.v'
    if not p.exists(): raise SystemExit('missing '+str(p))
    bs.append(p)
ys=[f'read_liberty -lib {lib}', 'read_verilog -lib /home/nay/cpup3/work_phys/rtl/sram_macro_bb.v', f'read_verilog {stripped}']
ys += [f'read_verilog {p}' for p in bs]
ys += ['hierarchy -check -top cpu_student_mini_physical_top_asic', 'flatten', 'opt_clean', f'write_verilog -noattr {work}/merged.v', 'stat']
(work/'merge.ys').write_text('\n'.join(ys)+'\n')
with (work/'merge.log').open('w') as log:
    code=subprocess.call(['/usr/bin/yosys','-Q','-T','-s',str(work/'merge.ys')], stdout=log, stderr=subprocess.STDOUT)
print('yosys rc',code)
if code:
    print((work/'merge.log').read_text()[-2000:]); raise SystemExit(1)
merged=work/'merged.v'
t=merged.read_text()
print('merged bytes',merged.stat().st_size,'cells',len(re.findall(r'^\s+sky130_fd_sc_hd__',t,re.M)),'macros',len(re.findall(r'sky130_sram_1rw1r_128x256_8',t)))
