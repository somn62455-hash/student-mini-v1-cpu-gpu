import re, sys, json
from pathlib import Path
root = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(root))
from scripts.prepare_student_mini_cpu_rom_banks import bank_module

src = root/'build/student-mini/local-flow/01-macro-pack/mapped.v'
outdir = root/'build/student-mini/local-flow/02-rom-banks'
outdir.mkdir(parents=True, exist_ok=True)
text = src.read_text()
m = re.search(r"  reg \[31:0\] rom \[(\d+):0\];\n  initial begin\n((?:    rom\[\d+\] = 32'd\d+;\n)+)  end\n", text)
if not m: raise SystemExit('ROM table not found')
depth = int(m.group(1)) + 1
words = [None]*depth
for idx, val in re.findall(r"    rom\[(\d+)\] = 32'd(\d+);\n", m.group(2)):
    words[int(idx)] = int(val)
if any(w is None for w in words): raise SystemExit('missing ROM words')
if depth > 25*512: raise SystemExit('ROM too large')
padded = words + [0]*(25*512-depth)
table_span = m.span()
text = text[:table_span[0]] + text[table_span[1]:]
# replace registered ROM read with 25 bank instances + registered selector + mux
pat = re.compile(r"  reg \[31:0\] _5578_;\n  always @\(posedge sys_clk\) begin\n    _5578_ <= rom\[(.+?)\];\n  end\n  assign build_soc_coursesimsoc_coursesimsoc_dat_r = _5578_;\n")
m2 = pat.search(text)
if not m2: raise SystemExit('ROM read block not found')
addr_expr = m2.group(1)
lines = ['  wire [31:0] mini_rom_bank_data [0:24];', '  reg [5:0] mini_rom_bank_q;']
for i in range(25):
    lines.append(f'  student_mini_cpu_rom_bank_{i:02d} mini_rom_bank_{i:02d} (.sys_clk(sys_clk), .address({addr_expr}[8:0]), .data(mini_rom_bank_data[{i}]));')
lines += [f'  always @(posedge sys_clk) mini_rom_bank_q <= {addr_expr}[14:9];',
          '  assign build_soc_coursesimsoc_coursesimsoc_dat_r = mini_rom_bank_data[mini_rom_bank_q];', '']
text = text[:m2.start()] + '\n'.join(lines) + text[m2.end():]
banks = []
for i in range(25):
    b = bank_module(i, padded[i*512:(i+1)*512])
    banks.append(b)
text += '\n' + '\n'.join(banks)
(outdir/'mapped_25bank.v').write_text(text)
(outdir/'rom_words.json').write_text(json.dumps({'depth': depth, 'words': words}))
print('wrote', outdir/'mapped_25bank.v', 'chars', len(text), 'rom_words', depth)
