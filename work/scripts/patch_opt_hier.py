from pathlib import Path
p = Path('/home/nay/cpup3/opt/sources/scripts/export_student_mini_cpu_boundary.py')
s = p.read_text()
old = "'opt', 'opt_hier', 'opt_clean -purge',"
new = "'opt', 'opt_clean -purge',"
if old in s:
    p.write_text(s.replace(old, new))
    print('patched opt_hier')
elif new in s:
    print('already patched')
else:
    raise SystemExit('pattern missing')
