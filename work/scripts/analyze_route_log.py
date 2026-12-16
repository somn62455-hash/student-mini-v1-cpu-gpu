import re, sys
from pathlib import Path
for fn in sys.argv[1:]:
    print('====', fn)
    txt = Path(fn).read_text(errors='replace')
    for i, line in enumerate(txt.splitlines(), 1):
        if re.search(r'Number of violations|Took .*detailed_route|Found \d+ antenna|Inserted \d+ diodes|STUDENT_MINI|ANT-000|ERROR|Error|DRT-0267', line):
            if 'DRT-0267' in line and 'Post' not in line and 'cpu time' in line:
                pass
            print(f'{i}: {line[:130]}')
