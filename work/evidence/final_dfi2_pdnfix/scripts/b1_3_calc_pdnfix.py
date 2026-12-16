import json, re
from pathlib import Path
ps = Path('/home/nay/cpup3/work_phys/power_dfi2_pdnfix/power_summary.json')
d = json.loads(ps.read_text())
recs = d['records']

def spef_cap(p):
    tot = 0.0; nn = 0
    with open(p, errors='replace') as f:
        for line in f:
            if line.startswith('*D_NET'):
                parts = line.split(); tot += float(parts[2]); nn += 1
    return nn, tot

new_spef = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.spef')
old_spef = Path('/mnt/d/student-mini-v1-cpu-gpu/work_phys/final_dfi2/6_final.spef')
nn, totcap = spef_cap(new_spef)
print('NEW_SPEF nets', nn, 'total_cap_pF', format(totcap, '.9f'))
if old_spef.exists():
    onn, otot = spef_cap(old_spef)
    print('OLD_SPEF nets', onn, 'total_cap_pF', format(otot, '.9f'), 'delta_pF', format(totcap-otot, '.9f'))
V = 1.8; fclk = 1e8
N_gatesim_nets = 108883
for op in ('p1', 'p2', 'p3'):
    rs = [r for r in recs if r['operator'] == op]
    r = rs[0]
    cycles = r['end_cycle'] - r['begin_cycle']
    toggles = r['window_toggles']
    tr = toggles / (N_gatesim_nets * cycles)
    alpha = tr / 2.0
    p_hand = alpha * (totcap * 1e-12) * V * V * fclk * 1000.0
    recdir = Path('/home/nay/cpup3/work_phys/power_dfi2_pdnfix') / f"{op}-seed01"
    rpt = (recdir / 'power.rpt').read_text(errors='replace')
    m = re.search(r'Total\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)', rpt)
    sw = float(m.group(2)) * 1000 if m else None
    internal = float(m.group(1)) * 1000 if m else None
    print(op, 'seed1 window', r['window'], 'cycles', cycles, 'toggles', toggles,
          'toggle/net/cyc', round(tr, 4), 'alpha', round(alpha, 4),
          'P_hand_sw_mW', round(p_hand, 1), 'reported_sw_mW', round(sw, 1) if sw else None,
          'reported_internal_mW', round(internal, 1) if internal else None,
          'reported_total_mW', round(r['total_mw'], 1), 'dynamic', round(r['dynamic_mw'], 1),
          'leakage', round(r['leakage_mw'], 3), 'energy_uJ', round(r['energy_j'] * 1e6, 3),
          'annot%', round(r['annotation_percent'], 2))
print('SUMMARY')
for op in ('p1', 'p2', 'p3'):
    print(op, json.dumps(d['summary'][op]))
