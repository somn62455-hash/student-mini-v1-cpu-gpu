from pathlib import Path
import re
p = Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v')
s = p.read_text()
print('size', len(s))
# module headers
for m in re.finditer(r'^module\s+(\S+)\s*\(', s, re.M):
    print('module', m.group(1), 'at', s[:m.start()].count('\n')+1)
# port list of top
lines = s.splitlines()
# find lines mentioning data_mem_quad0 and dfi_p0_wrdata
for i,l in enumerate(lines,1):
    if 'data_mem_quad0' in l:
        print('data_mem_quad0 line', i, l[:200])
for i,l in enumerate(lines,1):
    if 'build_soc_coursesimsoc_dfi_p0_wrdata' in l:
        print('dfi_wrdata line', i, l[:200])
        if i>10: break
# show inside module top near port declarations
top_start = next(i for i,l in enumerate(lines) if l.startswith('module cpu_student_mini_physical_top_asic'))
print('top start line', top_start+1)
for l in lines[top_start:top_start+40]:
    print(l[:200])
# around data_mem_quad0 instantiation
idx = next(i for i,l in enumerate(lines) if 'data_mem_quad0.0.0' in l)
for l in lines[idx-5:idx+35]:
    print(l[:220])
