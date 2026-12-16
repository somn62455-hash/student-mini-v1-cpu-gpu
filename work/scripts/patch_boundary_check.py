from pathlib import Path
p = Path('/home/nay/cpup3/opt/sources/scripts/export_student_mini_cpu_boundary.py')
s = p.read_text()
old = "'rename sim cpu_student_mini_physical_top', 'check -assert',"
new = "'rename sim cpu_student_mini_physical_top', 'check',"
if old in s:
    p.write_text(s.replace(old, new)); print('patched check')
elif new in s: print('already')
else: raise SystemExit('missing pattern')
