import json
base='/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/records/gpu.jsonl'
recs=[json.loads(l) for l in open(base)]
for i in (0,330,660,760):
    r=recs[i]; o=r['observation']
    print(i,r['case']['id'],r['seed'],r['case']['operator'],'pkg cycles',o['cycles'],'instr',o['instructions'])
