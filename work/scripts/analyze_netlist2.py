from pathlib import Path
import re
p = Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v')
lines = p.read_text().splitlines()
print('--- sram module def ---')
for l in lines[11040:11115]:
    print(l[:220])
# find where output dfi_p0_wrdata is assigned
print('--- dfi_p0_wrdata drivers ---')
for i,l in enumerate(lines,1):
    if 'dfi_p0_wrdata' in l and ('assign' in l or 'output' in l or '.dout' in l):
        print(i, l[:200])
# find all assigns to dfi_p0_wrdata bits maybe via vector
for i,l in enumerate(lines,1):
    if 'wrdata' in l and 'assign' in l:
        print('assign', i, l[:200])
# Look at module vortex instantiation count
for i,l in enumerate(lines,1):
    if 'vortex_sp_32x1024_w4' in l:
        print('vortex', i, l[:160])
# Find where dfi_p0_wrdata appears late in module
occ = [i for i,l in enumerate(lines,1) if 'dfi_p0_wrdata' in l]
print('occ count', len(occ), occ[:10], occ[-10:])
for i in occ[1:10]:
    print(i, lines[i-1][:220])
