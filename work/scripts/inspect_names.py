import re,sys
from pathlib import Path
sys.path.insert(0,'/home/nay/cpup3/opt/sources')
from scripts.student_mini_gatesim import parse_netlist, liberty_cells
net=Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat8/1_2_yosys.v')
top='cpu_student_mini_physical_top_asic'
libc=liberty_cells(Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib'))
nl=parse_netlist(net,top)
flops=[(cell,name) for cell,name,pins in nl.instances if cell in libc and libc[cell]['ff']]
macros=[(cell,name) for cell,name,pins in nl.instances if cell=='sky130_sram_1rw1r_128x256_8']
print('instances',len(nl.instances),'flops',len(flops),'macros',len(macros))
chars=set()
for _,n in flops+macros:
    for ch in n:
        if not (ch.isalnum() or ch=='_'): chars.add(ch)
print('special chars',sorted(chars), [ord(c) for c in sorted(chars)])
hdr=Path('/home/nay/cpup3/work_gate/vsim/obj/Vgate_tb___024root.h').read_text()
def mangle(s):
    out=[]
    for ch in s:
        if ch.isalnum() or ch=='_': out.append(ch)
        else: out.append('__0%02x'%ord(ch))
    return ''.join(out)
prefix='gate_tb__DOT__dut__DOT__'
missing=[]
for cell,n in flops:
    f=prefix+mangle(n)+'__DOT__IQ'
    if f not in hdr: missing.append(('flop',n,f))
for cell,n in macros[:2]:
    m=mangle(n)
    checks=[prefix+m+'__DOT__'+k for k in ('csb0_r','web0_r','addr0_r','csb1_r','addr1_r','wmask0_r','din0_r','mem')]
    checks.append(prefix+'__Vcellout__'+m+'__dout1')
    for f in checks:
        if f not in hdr: missing.append(('macro',n,f))
print('missing',len(missing), missing[:10])
# check macro field lines
for cell,n in macros[:1]:
    m=mangle(n)
    for key in ('csb0_r','web0_r','addr0_r','csb1_r','addr1_r','wmask0_r','din0_r','mem','__Vcellout__'+m+'__dout1'):
        for line in hdr.splitlines():
            if key.replace('__Vcellout__'+m,'__Vcellout__') in line or (key.startswith('__Vcellout__') and '__Vcellout__' in line and '__dout1' in line and m in line):
                print(line.strip()[:200]); break
