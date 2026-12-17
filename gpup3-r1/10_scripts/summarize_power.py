import json, hashlib
from pathlib import Path
OUT=Path('/home/soclab/gpup3/06_power')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
res={}
for lab in ('baseline','candidate'):
    pd=json.loads((OUT/f'out_{lab}_660'/'power.json').read_text())
    gd=json.loads((Path('/home/soclab/gpup3/04_gate')/f'replay_{lab}'/'0660-c0'/'gatesim.json').read_text())
    w=gd['windows'][0]; dur=w['duration_ps']*1e-12
    t=pd['Total']
    res[lab]=dict(workload='P3-MINI-01 seed 1', ordinal=660,
                  checked_cycles=w['checked_cycles'], mismatched_cycles=gd['mismatched_cycles'],
                  seconds=dur, total_mw=t['total']*1000, dynamic_mw=(t['internal']+t['switching'])*1000,
                  leakage_mw=t['leakage']*1000, energy_j=t['total']*dur,
                  annotated_pins=1485139, unannotated_pins=0,
                  saif_sha256=sha(Path('/home/soclab/gpup3/04_gate')/f'replay_{lab}'/'0660-c0'/'window.saif'),
                  power_json_sha256=sha(OUT/f'out_{lab}_660'/'power.json'),
                  power_rpt_sha256=sha(OUT/f'out_{lab}_660'/'power.rpt'))
b,c=res['baseline'],res['candidate']
res['comparison']=dict(power_ratio=c['total_mw']/b['total_mw'], power_percent=(c['total_mw']/b['total_mw']-1)*100,
                       energy_ratio=c['energy_j']/b['energy_j'], energy_percent=(c['energy_j']/b['energy_j']-1)*100,
                       cycle_ratio=c['checked_cycles']/b['checked_cycles'],
                       package_baseline_p3_mean_mw=1263.9101042337886,
                       baseline_power_vs_package_p3_mean_percent=(b['total_mw']/1263.9101042337886-1)*100)
res['notes']=['OpenSTA 3.1.0 report_power on the packaged routed hierarchy (top + four routed block netlists, final SDC, top and per-block SPEF at instance paths), SAIF from zero-delay gatesim replay of the RTL port trace.',
              'OpenRAM macros are represented by reconstructed clean-room Liberty models with pin capacitance 0.002 pF and no internal_power; macro access energy is not modelled (same boundary as package). Annotation: 1,485,139 pins annotated, 0 unannotated.',
              'Baseline SAIF window checked cycles 215,091 = 2.15091 ms at 100 MHz; candidate 103,250 = 1.0325 ms.',
              'Only P3-MINI-01 seed 1 was measured here; 10-seed power and full baseline package power are not re-measured.']
(OUT/'power_summary.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(res,indent=2,ensure_ascii=False))
