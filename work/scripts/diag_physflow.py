from pathlib import Path
import re
root = Path('/home/nay/cpup3/opt/sources/scripts')
for fn in ['prepare_student_mini_cpu_rom_banks.py','prepare_student_mini_cpu_top_physical.py','run_student_mini_platform_physical.py','assemble_student_mini_physical.py','run_student_mini_rom_bank_physical.py','route_student_mini_platform.py']:
    p = root/fn
    if not p.exists(): continue
    s = p.read_text()
    print('====', fn, len(s.splitlines()), 'lines')
    for i,l in enumerate(s.splitlines(),1):
        if re.search(r'bank|ROM|rom|512|25|combined|nano|Nano|words|gate|6_final|replay|power', l, re.I) and i < 220:
            print(f'{i}: {l[:200]}')
