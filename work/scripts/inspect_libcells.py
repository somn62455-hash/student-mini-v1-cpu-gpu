import sys
sys.path.insert(0,'/home/nay/cpup3/opt/sources')
from pathlib import Path
from scripts.student_mini_gatesim import liberty_cells
lib=Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib')
cells=liberty_cells(lib)
print('cells',len(cells))
import re
net=Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat1/1_2_yosys.v')
# raw top uses bank cells; merged uses all. Inspect merged.v types:
t=Path('/home/nay/cpup3/work_phys/merge/merged.v').read_text()
used=sorted(set(re.findall(r'^\s+(sky130_fd_sc_hd__\w+)\s', t, re.M)))
print('used types',len(used))
missing=[u for u in used if u not in cells]
print('missing',missing)
for cell in ['sky130_fd_sc_hd__dfxtp_1','sky130_fd_sc_hd__edfxtp_1','sky130_fd_sc_hd__dfrtp_1','sky130_fd_sc_hd__dfstp_2','sky130_fd_sc_hd__conb_1','sky130_fd_sc_hd__dlclkp_1','sky130_fd_sc_hd__clkbuf_1','sky130_fd_sc_hd__mux2i_4','sky130_fd_sc_hd__a21oi_1']:
    if cell in cells:
        print(cell, cells[cell])
    else:
        print(cell,'not in lib')
# list used cell types with ff/latch/icg or tristate
f = [u for u in used if u in cells and (cells[u]['ff'] or cells[u]['latch'] or cells[u]['icg'] or cells[u]['tristate'])]
print('stateful used',len(f), f[:30])
print('inputs/outputs sample', cells['sky130_fd_sc_hd__dfxtp_1']['inputs'], cells['sky130_fd_sc_hd__dfxtp_1']['outputs'])
