#!/usr/bin/env python3
import sys, json, math, statistics
sys.path.insert(0, '/mnt/d/student-mini-v1-cpu-gpu/work/tools')
from parse_cpu_log import parse
from pathlib import Path
base_log, opt_log, vec_path = sys.argv[1], sys.argv[2], sys.argv[3]
vec=[json.loads(l) for l in open(vec_path,encoding='utf-8') if l.strip()]
b=parse(Path(base_log).read_text(errors='replace'), len(vec))
o=parse(Path(opt_log).read_text(errors='replace'), len(vec))
ops=[g['case']['operator'] for g in vec]
ids=[g['case']['id'] for g in vec]
seeds=[g['seed'] for g in vec]
def gm(xs): return math.exp(sum(math.log(x) for x in xs)/len(xs))
ratios=[b[i]['cycles']/o[i]['cycles'] for i in range(len(vec))]
out={'records':len(vec),'geomean_all':gm(ratios),'by_op':{}}
for op in ('p1','p2','p3'):
 r=[ratios[i] for i in range(len(vec)) if ops[i]==op]
 out['by_op'][op]={'records':len(r),'geomean':gm(r),'min':min(r),'max':max(r),'mean_base_cycles':statistics.fmean(b[i]['cycles'] for i in range(len(vec)) if ops[i]==op),'mean_opt_cycles':statistics.fmean(o[i]['cycles'] for i in range(len(vec)) if ops[i]==op),'mean_base_inst':statistics.fmean(b[i]['instructions'] for i in range(len(vec)) if ops[i]==op),'mean_opt_inst':statistics.fmean(o[i]['instructions'] for i in range(len(vec)) if ops[i]==op)}
# P3 per-case speedups
cases={}
for i in range(len(vec)):
 if ops[i]=='p3': cases.setdefault(ids[i],[]).append((b[i]['cycles'],o[i]['cycles']))
out['p3_case_speedup']={c:{'base_mean':statistics.fmean(x[0] for x in v),'opt_mean':statistics.fmean(x[1] for x in v),'speedup':statistics.fmean(x[0] for x in v)/statistics.fmean(x[1] for x in v)} for c,v in cases.items()}
slower=[(ids[i],seeds[i],ratios[i]) for i in range(len(vec)) if ratios[i]<0.95]
out['tasks_slower_than_5pct']=len(slower); out['worst_ratio']=min(ratios); out['slowest_examples']=sorted(slower,key=lambda x:x[2])[:10]
# frozen baseline comparison
frozen=[json.loads(l) for l in open(sys.argv[4],encoding='utf-8') if l.strip()] if len(sys.argv)>4 else None
if frozen:
 froz_ratios=[frozen[i]['observation']['cycles']/o[i]['cycles'] for i in range(len(vec))]
 out['vs_frozen_package']={'geomean_all':gm(froz_ratios),'by_op':{op:gm([froz_ratios[i] for i in range(len(vec)) if ops[i]==op]) for op in ('p1','p2','p3')},'mean_frozen_p3_cycles':statistics.fmean(frozen[i]['observation']['cycles'] for i in range(len(vec)) if ops[i]=='p3'),'mean_opt_p3_cycles':out['by_op']['p3']['mean_opt_cycles']}
json.dump(out,open(sys.argv[5] if len(sys.argv)>5 else '/tmp/cmp.json','w'),indent=2)
print(json.dumps({k:v for k,v in out.items() if k not in ('p3_case_speedup',)},indent=1))
