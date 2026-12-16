import re, sys
from pathlib import Path
for root in sys.argv[1:]:
    src = Path(root) / 'software/include/numeric_luts.h'
    text = src.read_text()
    def extract(name):
        m = re.search(r'static const [^{]+\b' + name + r'\[\d+\]\s*=\s*\{(.*?)\};', text, re.S)
        if not m: raise SystemExit('missing '+name)
        return [int(x.rstrip('uU'), 0) for x in re.findall(r'-?\d+[uU]?', m.group(1))]
    exp = extract('course_exp_q15_q6_lut')
    silu = extract('course_silu_q11_q6_lut')
    assert len(exp) == 1025 and len(silu) == 2049, (len(exp), len(silu))
    rtl = Path(root) / 'shared/rtl'
    # exp RTL addresses rom[1024-index]; file index order is reversed relative to C LUT
    (rtl / 'exp_q15_q6.mem').write_text('\n'.join(f'{v & 0xffff:04x}' for v in reversed(exp)) + '\n')
    (rtl / 'silu_q11_q6.mem').write_text('\n'.join(f'{v & 0xffff:04x}' for v in silu) + '\n')
    print('wrote mem files to', rtl)
