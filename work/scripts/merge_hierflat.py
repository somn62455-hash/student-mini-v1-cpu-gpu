import re, subprocess, hashlib, shutil
from pathlib import Path
base=Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd')
work=Path('/home/nay/cpup3/work_phys/merge')
work.mkdir(parents=True, exist_ok=True)
raw=base/'cpu_student_mini_physical_top_asic/hierflat1/1_2_yosys.v'
text=raw.read_text()
# strip module definitions of bank blackboxes if present
pattern=re.compile(r'\nmodule\s+student_mini_cpu_rom_bank_\d\d\b.*?\nendmodule', re.S)
text2, n = pattern.subn('', text)
print('stripped bank module stubs', n)
# also dump bank definitions? Check module declarations left
left=re.findall(r'^module\s+([^\s(]+)', text2, re.M)
print('modules left in stripped top:', left)
# write stripped top netlist to work
stripped=work/'top_raw_stripped.v'
stripped.write_text(text2)
# build yosys merge script
lib='/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
bank_files=[]
for i in range(25):
    p=base/f'student_mini_cpu_rom_bank_{i:02d}/bank{i:02d}/1_2_yosys.v'
    if not p.exists():
        raise SystemExit('missing bank netlist '+str(p))
    bank_files.append(p)
ys=[]
ys.append(f'read_liberty -lib {lib}')
ys.append('read_verilog -lib /home/nay/cpup3/work_phys/rtl/sram_macro_bb.v')
ys.append(f'read_verilog {stripped}')
for p in bank_files:
    ys.append(f'read_verilog {p}')
ys.append('hierarchy -check -top cpu_student_mini_physical_top_asic')
ys.append('flatten')
ys.append('opt_clean')
ys.append(f'write_verilog -noattr {work}/merged.v')
ys.append('stat')
(work/'merge.ys').write_text('\n'.join(ys)+'\n')
print('running yosys merge...')
with (work/'merge.log').open('w') as log:
    code=subprocess.call(['/usr/bin/yosys','-Q','-T','-s',str(work/'merge.ys')], stdout=log, stderr=subprocess.STDOUT)
print('yosys rc', code)
logtxt=(work/'merge.log').read_text(errors='ignore')
print(logtxt[-2500:])
if code==0:
    merged=work/'merged.v'
    print('merged bytes', merged.stat().st_size, 'sha', hashlib.sha256(merged.read_bytes()).hexdigest()[:16])
    t=merged.read_text()
    print('modules in merged', re.findall(r'^module\s+(\S+)', t, re.M))
    print('cells', len(re.findall(r'^\s+sky130_fd_sc_hd__', t, re.M)))
    print('macros', len(re.findall(r'sky130_sram_1rw1r_128x256_8', t)))
