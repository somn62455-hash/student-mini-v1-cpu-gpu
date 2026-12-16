import sys
from pathlib import Path
for root in sys.argv[1:]:
    p = Path(root) / 'integration/litex/bios/Makefile'
    s = p.read_text()
    old = 'VPATH = $(BIOS_DIRECTORY):$(BIOS_DIRECTORY)/../../../software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)'
    new = 'VPATH = $(BIOS_DIRECTORY):$(COURSE_ROOT)/software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)'
    if old in s:
        s = s.replace(old, new); p.write_text(s); print('vpath patched', p)
    elif new in s: print('already', p)
    else: raise SystemExit('vpath line not found in ' + str(p))
