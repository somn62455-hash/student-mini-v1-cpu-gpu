import sys
from pathlib import Path
sys.path.insert(0,'/home/nay/cpup3/opt/sources')
from scripts.student_mini_cpu_dfi_cut import project
from scripts.student_mini_cpu_dfi_read_alignment import project as align_project
src=Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/01-macro-pack/mapped.v')
mod=Path('/home/nay/cpup3/opt/sources/integration/student-mini/cpu_dfi_output_cut.sv').read_text()
text=src.read_text()
print('top present', 'module cpu_student_mini_physical_top_asic(' in text)
try:
    out=project(text, mod)
    print('dfi cut ok, len',len(out))
except Exception as e:
    print('dfi cut FAIL',type(e).__name__,e)
    raise
try:
    out2=align_project(out)
    print('read alignment ok, len',len(out2))
except Exception as e:
    print('read alignment FAIL',type(e).__name__,e)
    # print relevant patterns
    import re
    for term in (3,8,13):
        name='builder_litedramcore_new_master_rdata_valid'+str(term)
        for l in out.splitlines():
            if name in l: print(l[:200])
    raise
Path('/home/nay/cpup3/work_phys/top/mapped_dfi_top.v').write_text(out2)
print('wrote')
