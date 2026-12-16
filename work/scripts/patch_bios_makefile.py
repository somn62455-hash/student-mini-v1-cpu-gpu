import re, sys
from pathlib import Path
for root in sys.argv[1:]:
    p = Path(root) / 'integration/litex/bios/Makefile'
    s = p.read_text()
    if 'nano_control_smoke.o' not in s:
        print('already patched or no match', p); continue
    s = s.replace(' nano_control_smoke.o nano_session.o', '').replace('\n\tcpu_operator_b0.o operator_scalar.o', '\n\toperator_scalar.o')
    if 'nano_control_smoke.o' in s or 'cpu_operator_b0.o' in s:
        raise SystemExit('still present in ' + str(p))
    p.write_text(s)
    print('patched', p)
