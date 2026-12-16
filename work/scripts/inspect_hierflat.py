from pathlib import Path
import re, hashlib
f=Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1/1_2_yosys.v')
t=f.read_text()
mods=re.findall(r'^module\s+([^\s(]+)', t, re.M)
print('raw size',len(t),'modules',mods[:5], 'count',len(mods))
print('bank name occurrences',len(re.findall(r'student_mini_cpu_rom_bank_',t)))
for m in re.finditer(r'^module\s+([^\s(]+)', t, re.M):
    print(' mod',m.group(1),'line',t[:m.start()].count('\n')+1)
print('sky130 cells',len(re.findall(r'^\s+sky130_fd_sc_hd__',t,re.M)))
for b in ['00','18']:
    p=Path(f'/home/nay/cpup3/tools/orfs/flow/results/sky130hd/student_mini_cpu_rom_bank_{b}/bank{b}/1_2_yosys.v')
    print('bank',b,p.exists(),p.stat().st_size if p.exists() else None, re.findall(r'^module\s+(\S+)',p.read_text(),re.M) if p.exists() else None)
# print first 30 lines of bank00 netlist and around bank module stub if any
if mods and len(mods)>1:
    i=t.find('module '+mods[1]); print(t[i:i+500])
