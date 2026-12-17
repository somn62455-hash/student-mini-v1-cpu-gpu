import json, hashlib, statistics
from pathlib import Path
OUT=Path('/home/soclab/gpup3/06_power'); G=Path('/home/soclab/gpup3/04_gate')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
res={'seeds':list(range(660,670)),'workload':'P3-MINI-01 seeds 1-10','records':[]}
for lab in ('baseline','candidate'):
    vals=[]
    for o in range(660,670):
        pd=json.loads((OUT/f'out_{lab}_{o}'/'power.json').read_text()); t=pd['Total']
        gd=json.loads((G/f'replay_{lab}'/f'{o:04d}-c0'/'gatesim.json').read_text()); w=gd['windows'][0]
        sec=w['duration_ps']*1e-12
        vals.append(dict(label=lab, ordinal=o, seed=o-659, checked_cycles=w['checked_cycles'], mismatched_cycles=gd['mismatched_cycles'],
                         races=gd['races'], seconds=sec, total_mw=t['total']*1000, dynamic_mw=(t['internal']+t['switching'])*1000,
                         leakage_mw=t['leakage']*1000, energy_j=t['total']*sec,
                         saif_sha256=sha(G/f'replay_{lab}'/f'{o:04d}-c0'/'window.saif'),
                         power_json_sha256=sha(OUT/f'out_{lab}_{o}'/'power.json'),
                         gatesim_json_sha256=sha(G/f'replay_{lab}'/f'{o:04d}-c0'/'gatesim.json')))
    res[lab]=dict(records=vals, mean_total_mw=statistics.mean(v['total_mw'] for v in vals),
                  mean_energy_j=statistics.mean(v['energy_j'] for v in vals),
                  min_total_mw=min(v['total_mw'] for v in vals), max_total_mw=max(v['total_mw'] for v in vals),
                  max_mismatched_cycles=max(v['mismatched_cycles'] for v in vals),
                  total_checked_cycles=sum(v['checked_cycles'] for v in vals))
res['comparison']=dict(power_ratio=res['candidate']['mean_total_mw']/res['baseline']['mean_total_mw'],
                       power_percent=(res['candidate']['mean_total_mw']/res['baseline']['mean_total_mw']-1)*100,
                       energy_ratio=res['candidate']['mean_energy_j']/res['baseline']['mean_energy_j'],
                       energy_percent=(res['candidate']['mean_energy_j']/res['baseline']['mean_energy_j']-1)*100,
                       package_baseline_p3_10seed_mean_mw=1263.9101042337886,
                       baseline_vs_package_mean_percent=(res['baseline']['mean_total_mw']/1263.9101042337886-1)*100)
res['records']=res['baseline']['records']+res['candidate']['records']
(OUT/'power_summary_10seed.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in res.items() if k!='records'},indent=2,ensure_ascii=False))
for v in res['records']: print(v['label'],v['seed'],round(v['total_mw'],3),round(v['energy_j']*1e3,4),'mJ','checked',v['checked_cycles'],'mis',v['mismatched_cycles'])
