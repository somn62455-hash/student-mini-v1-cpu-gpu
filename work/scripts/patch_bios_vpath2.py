import sys
from pathlib import Path
for root in sys.argv[1:]:
    p = Path(root) / 'integration/litex/bios/Makefile'
    s = p.read_text()
    old = 'VPATH = $(BIOS_DIRECTORY):$(COURSE_ROOT)/software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)'
    new = 'VPATH = $(COURSE_ROOT)/integration/litex/bios:$(COURSE_ROOT)/software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)'
    if old in s:
        p.write_text(s.replace(old, new)); print('patched', p)
    elif new in s: print('already', p)
    else: raise SystemExit('missing in '+str(p))
