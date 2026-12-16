from pathlib import Path
import re
t = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef').read_text()
for name in ['clkdlybuf4s15_1', 'clkdlybuf4s18_1', 'clkdlybuf4s25_1', 'clkdlybuf4s50_1', 'clkbuf_1', 'clkbuf_2', 'clkbuf_4']:
    m = re.search(r'MACRO sky130_fd_sc_hd__' + name + r'\b(.*?)END sky130_fd_sc_hd__' + name + r'\b', t, re.S)
    if not m:
        print(name, 'missing'); continue
    b = m.group(1)
    sz = re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)', b).groups()
    pins = {}
    for pm in re.finditer(r'PIN (A|X)\b(.*?)(?=\n    PIN |\Z)', b, re.S):
        rects = re.findall(r'RECT\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+([\d.-]+)', pm.group(2))
        pins[pm.group(1)] = rects[:2]
    print(name, 'size', sz, 'pins', pins)
