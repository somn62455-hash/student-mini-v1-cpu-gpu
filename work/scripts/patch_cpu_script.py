import sys
from pathlib import Path
for root in sys.argv[1:]:
    p = Path(root) / 'scripts/run_student_mini_cpu.py'
    s = p.read_text()
    if "COURSE_ROOT=str(ROOT),COURSE_STUDENT_MINI='1'" not in s:
        s2 = s.replace("COURSE_STUDENT_MINI='1',COURSE_VERILATOR_BIN=tool", "COURSE_ROOT=str(ROOT),COURSE_STUDENT_MINI='1',COURSE_VERILATOR_BIN=tool")
        if s2 == s: raise SystemExit('pattern missing in '+str(p))
        p.write_text(s2); print('patched', p)
    else: print('already', p)
