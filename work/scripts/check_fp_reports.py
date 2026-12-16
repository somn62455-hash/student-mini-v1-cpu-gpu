from pathlib import Path
import re
base=Path('/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic')
for v in ['hierflat1','hierflat_dfi1','hierflat_dfi_d30','hierflat_dfi_d20']:
    f=base/v/'2_floorplan_final.rpt'
    print('===',v, f.exists())
    if not f.exists(): continue
    t=f.read_text(errors='ignore')
    for key in ['wns max','tns max','worst slack max']:
        m=re.search(re.escape(key)+r'[^\n]*',t); print(' ',m.group(0).strip() if m else None)
    for m in list(re.finditer(r'Startpoint: ([^\n]+)\n(?:[^\n]*\n){0,5}?Endpoint: ([^\n]+)',t))[:6]:
        print('  ',m.group(1).strip(),'->',m.group(2).strip())
    # resizer
    r=base/v/'3_resizer.rpt'
    if r.exists():
        rt=r.read_text(errors='ignore')
        for m in list(re.finditer(r'Startpoint: ([^\n]+)\n(?:[^\n]*\n){0,5}?Endpoint: ([^\n]+)',rt))[:6]:
            print('   R',m.group(1).strip(),'->',m.group(2).strip())
