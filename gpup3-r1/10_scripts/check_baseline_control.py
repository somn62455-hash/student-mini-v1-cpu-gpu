import json
from pathlib import Path
WB=Path('/home/soclab/open-soc-ai-labs/build/student-mini/gpu-platform-rtl/46ebc63b9594d567a3fd5700643b10257a6b5352a7980242ea4f0aa9b9b37f36')
base=[json.loads(l) for l in open('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/records/gpu.jsonl')]
ok=bad=missing=0; diffs=[]
for o in range(1000):
    p=WB/'runs'/f'{o:04d}-c0'/'record.json'
    if not p.exists(): missing+=1; continue
    r=json.loads(p.read_text()); b=base[o]['observation']
    same=(r.get('complete') and r['cycles']==b['cycles'] and r['instructions']==b['instructions'] and
          r['output']['actual_status']==b['actual_status'] and r['output']['actual_bits']==b['actual_bits'] and
          r['output']['selected']==b.get('selected',[]))
    if same: ok+=1
    else:
        bad+=1; diffs.append((o, r.get('cycles'), b['cycles'], r.get('instructions'), b['instructions']))
print('baseline_control', dict(checked=ok, mismatched=bad, missing=missing, diffs=diffs[:10]))
