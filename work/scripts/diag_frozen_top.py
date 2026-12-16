import gzip, json
from pathlib import Path
root=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/physical/cpu/top')
print('=== config.mk ===')
print((root/'config/config.mk').read_text()[:6000])
print('=== macro-placement.tcl ===')
print((root/'config/macro-placement.tcl').read_text()[:3000])
print('=== 6_report.json ===')
print((root/'logs/6_report.json').read_text()[:4000])
print('=== 5_2_route.json ===')
print((root/'logs/5_2_route.json').read_text()[:3000])
print('=== 6_finish.rpt ===')
t=gzip.open(root/'logs/6_finish.rpt.gz','rt',errors='ignore').read()
print(t[:5000])
print('=== completion summary ===')
c=json.loads((root/'completion.json').read_text())
for k,v in c.items():
    if k not in ('artifacts','bindings'): print(k, str(v)[:500])
