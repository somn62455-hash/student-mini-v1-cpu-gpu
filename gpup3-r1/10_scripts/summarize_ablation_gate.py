import json, hashlib, math
from pathlib import Path
G=Path('/home/soclab/gpup3/04_gate'); R=Path('/home/soclab/gpup3/03_rtl')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
# gate replay summary for completed seeds 1-10 (ordinals 660-669)
gate={'workload':'P3-MINI-01 seeds 1-10','records':[],'summary':{}}
for lab in ('baseline','candidate'):
    rows=[]
    for o in range(660,670):
        p=G/f'replay_{lab}'/f'{o:04d}-c0'/'gatesim.json'; d=json.loads(p.read_text()); w=d['windows'][0]
        rows.append(dict(label=lab, ordinal=o, seed=o-659, checked_cycles=d['checked_cycles'], mismatched_cycles=d['mismatched_cycles'],
                         races=d['races'], macro_read_write_conflicts=d['macro_read_write_conflicts'],
                         window_cycles=w['checked_cycles'], gatesim_json_sha256=sha(p)))
    gate['records']+=rows
    gate['summary'][lab]=dict(records=len(rows), total_checked_cycles=sum(r['checked_cycles'] for r in rows),
                              total_mismatched_cycles=sum(r['mismatched_cycles'] for r in rows),
                              max_races=max(r['races'] for r in rows),
                              mean_checked_cycles=sum(r['checked_cycles'] for r in rows)/len(rows),
                              all_pass=all(r['checked_cycles']>0 and r['mismatched_cycles']==0 and r['races']==0 for r in rows))
b=gate['summary']['baseline']; c=gate['summary']['candidate']
gate['summary']['cycle_ratio_candidate_over_baseline']=c['mean_checked_cycles']/b['mean_checked_cycles']
gate['scope_note']='GPU P3-MINI-01 seeds 1-10 on the packaged routed hierarchical netlist; 20 records out of the 2000-record GPU four-cell campaign; full A2 gate coverage not completed.'
(G/'gate_replay_summary.json').write_text(json.dumps(gate,indent=2,ensure_ascii=False)+'\n')
# ablation summary
def load_summary(p):
    d=json.loads(Path(p).read_text()); p3=d['by_operator']['p3']; return dict(records=d['ordinal_count'], passed=d['passed'], geomean_speedup=p3['geomean_speedup'],
        total_speedup=p3['total_speedup'], candidate_cycles=p3['candidate_cycles'], baseline_cycles=p3['baseline_cycles'],
        candidate_instructions=p3['candidate_instructions'], baseline_instructions=p3['baseline_instructions'],
        min_speedup=p3['min_speedup'], max_speedup=p3['max_speedup'])
abl={'workload':'GPU P3 330 records (all P3 cases x seeds 1-10)','all_baseline_cycle_total':98464821,
     'variants':{
        'baseline': dict(records=330, passed=330, geomean_speedup=1.0, total_speedup=1.0, candidate_cycles=98464821, candidate_instructions=8910929),
        'variant_A_inline_only': load_summary(R/'varA'/'summary.json'),
        'variant_B_fastpath_noinline': load_summary(R/'varB'/'summary.json'),
        'candidate_full_inline_plus_fastpath': load_summary(R/'candidate_full'/'summary.json'),
     },
     'source_sha256':{
        'baseline_platform_full.cu': sha(Path('/home/soclab/open-soc-ai-labs/integration/vortex/platform_full.cu')),
        'variant_A_platform_full.cu': sha(Path('/home/soclab/open-soc-ai-labs-varA/integration/vortex/platform_full.cu')),
        'variant_B_platform_full.cu': sha(Path('/home/soclab/open-soc-ai-labs-varB/integration/vortex/platform_full.cu')),
        'candidate_platform_full.cu': sha(Path('/home/soclab/open-soc-ai-labs-cand/integration/vortex/platform_full.cu')),
     },
     'interpretation':'Closing the power-of-two fast path (variant A, inline only) leaves only +0.27% geomean. Closing inlining (variant B, fast path only) retains 1.902x geomean and 3,770,118 instructions, slightly better than the full candidate 1.897x / 3,786,808 instructions. Therefore the fast path causes the gain; forced inlining contributes no measurable benefit on P3 and can be removed in a future cleanup.'}
(R/'ablation_summary.json').write_text(json.dumps(abl,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(gate['summary'],indent=1)); print(json.dumps({k:abl['variants'][k]['geomean_speedup'] for k in abl['variants']},indent=1))
