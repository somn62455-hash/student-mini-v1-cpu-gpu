import json, math, re
from pathlib import Path
from collections import defaultdict
recs=[json.loads(l) for l in Path('/home/soclab/gpup3/03_rtl/candidate_full/records.jsonl').read_text().splitlines()]
def num(case): return int(re.search(r'MINI-(\d+)',case).group(1))
def cat(case):
    n=num(case)
    if n<=12: return 'basic'
    if n<=24: return 'numeric_boundary'
    if n<=30: return 'layout_illegal'
    return 'protocol_recovery'
def gm(xs): return math.exp(sum(math.log(x) for x in xs)/len(xs)) if xs else None
out=dict(categories={}, by_operator={}, all={})
for c in ('basic','numeric_boundary','layout_illegal','protocol_recovery'):
    rr=[r for r in recs if cat(r['case'])==c]
    sp=[r['speedup'] for r in rr]
    out['categories'][c]=dict(records=len(rr), passed=sum(r['status']=='PASS' for r in rr),
                              geomean_speedup=gm(sp), min_speedup=min(sp), max_speedup=max(sp),
                              by_operator={op: dict(records=len(x), passed=sum(r['status']=='PASS' for r in x),
                                                    geomean_speedup=gm([r['speedup'] for r in x]))
                                           for op in ('p1','p2','p3') for x in [[r for r in rr if r['operator']==op]] if x})
p3=[r for r in recs if r['operator']=='p3']
sp=[r['speedup'] for r in p3]
out['p3_detail']=dict(records=len(p3), passed=sum(r['status']=='PASS' for r in p3),
                      geomean_speedup=gm(sp), min_speedup=min(sp), max_speedup=max(sp),
                      total_cycles_baseline=sum(r['baseline_cycles'] for r in p3),
                      total_cycles_candidate=sum(r['cycles'] for r in p3),
                      total_instructions_baseline=sum(r['baseline_instructions'] for r in p3),
                      total_instructions_candidate=sum(r['instructions'] for r in p3),
                      slowest=max(p3, key=lambda r:r['speedup']),
                      fastest=max(p3, key=lambda r:r['speedup']),
                      regress_over_5pct=[r['ordinal'] for r in p3 if r['speedup']<1/1.05])
# detailed P3 examples
out['p3_examples']={}
for cid in ('P3-MINI-01','P3-MINI-02','P3-MINI-11','P3-MINI-25'):
    rr=[r for r in p3 if r['case']==cid]
    r=rr[0]
    out['p3_examples'][cid]=dict(seed=1, baseline_cycles=r['baseline_cycles'], candidate_cycles=r['cycles'], speedup=r['speedup'],
                                  baseline_instructions=r['baseline_instructions'], candidate_instructions=r['instructions'],
                                  geomean_speedup=gm([x['speedup'] for x in rr]))
Path('/home/soclab/gpup3/03_rtl/candidate_full/analysis.json').write_text(json.dumps(out, indent=2, ensure_ascii=False)+'\n')
print(json.dumps(out, indent=2, ensure_ascii=False))
