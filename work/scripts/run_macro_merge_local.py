import sys, json, hashlib
from pathlib import Path
root = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(root))
from scripts.prepare_student_mini_cpu_macro_merge import transform
mapping = root/'build/student-mini/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc'
work = root/'build/student-mini/local-flow/01-macro-pack'
work.mkdir(parents=True, exist_ok=True)
text, macros = transform((mapping/'mapped.v').read_text())
(work/'mapped.v').write_text(text)
(work/'macros.json').write_text(json.dumps(macros, indent=2)+'\n')
print('macros', len(macros), macros)
