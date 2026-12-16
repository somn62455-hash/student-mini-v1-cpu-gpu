import json, re
from pathlib import Path
ps = Path('/home/nay/cpup3/work_phys/power_dfi2/power_summary.json')
d = json.loads(ps.read_text())
recs = d['records']
# SPEF total cap from earlier scan
spef = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.spef')
totcap = 0.0; nnets = 0
with spef.open(errors='replace') as f:
    for line in f:
        if line.startswith('*D_NET'):
            p = line.split(); totcap += float(p[2]); nnets += 1
print('SPEF nets', nnets, 'total cap pF', round(totcap, 2))
V = 1.8; fclk = 1e8
N_gatesim_nets = 108883
for op in ('p1', 'p2', 'p3'):
    rs = [r for r in recs if r['operator'] == op]
    for idx in (0,):
        r = rs[idx]
        cycles = r['end_cycle'] - r['begin_cycle']
        toggles = r['window_toggles']
        tr = toggles / (N_gatesim_nets * cycles)
        alpha = tr / 2.0
        p_hand = alpha * (totcap * 1e-12) * V * V * fclk * 1000.0
        # parse switching from power.rpt
        recdir = Path('/home/nay/cpup3/work_phys/power_dfi2') / f"{op}-seed{idx+1:02d}"
        rpt = (recdir/'power.rpt').read_text(errors='replace')
        m = re.search(r'Total\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)', rpt)
        sw = float(m.group(2))*1000 if m else None
        internal = float(m.group(1))*1000 if m else None
        print(op, 'seed1 window', r['window'], 'cycles', cycles, 'toggles', toggles,
              'toggle/net/cyc', round(tr,4), 'alpha', round(alpha,4),
              'P_hand_sw_mW', round(p_hand,1), 'reported_sw_mW', round(sw,1) if sw else None,
              'reported_internal_mW', round(internal,1) if internal else None,
              'reported_total_mW', round(r['total_mw'],1), 'dynamic', round(r['dynamic_mw'],1),
              'leakage', round(r['leakage_mw'],3), 'energy_uJ', round(r['energy_j']*1e6,3),
              'annot%', round(r['annotation_percent'],2))
print('SUMMARY')
for op in ('p1','p2','p3'):
    print(op, json.dumps(d['summary'][op]))
