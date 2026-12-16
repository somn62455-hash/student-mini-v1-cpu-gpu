from pathlib import Path
import re
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()
cells = set(re.findall(r'cell \("([^"]+)"\)', t))
for prefix in ['a211o_', 'o211ai_', 'mux2i_', 'a2111oi_', 'o2111a_', 'a21oi_', 'o21ai_', 'nor2b_', 'nand2_', 'nor4_', 'nand4_', 'buf_']:
    have = sorted(c.replace('sky130_fd_sc_hd__', '') for c in cells if c.startswith('sky130_fd_sc_hd__' + prefix))
    print(prefix, have)
