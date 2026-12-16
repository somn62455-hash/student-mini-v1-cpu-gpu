from pathlib import Path
import re
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef').read_text()
for name in ['nor2_4', 'and2_4', 'mux2_4', 'mux2_8']:
    m = re.search(r'MACRO sky130_fd_sc_hd__' + name + r'\b(.*?)END sky130_fd_sc_hd__' + name + r'\b', t, re.S)
    if not m:
        print(name, 'missing'); continue
    b = m.group(1)
    pins = re.findall(r'\n  PIN (\S+)', b)
    print(name, 'size', re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', b).groups(), 'pins', pins)
