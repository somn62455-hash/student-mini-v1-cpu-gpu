"""Full GPU P3 routed-netlist gate replay summary (330 questions x baseline/candidate = 660 records)."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

G = Path('/home/soclab/gpup3/04_gate')
R = Path('/home/soclab/gpup3/03_rtl/candidate_full/records.jsonl')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

rtl = {r['ordinal']: r for r in (json.loads(l) for l in R.read_text().splitlines() if l.strip())}
out = dict(workload='GPU P3 all 330 questions (P3-MINI-01..33) x seeds 1-10, baseline+candidate routed-netlist per-cycle gate replay',
           generated_at_utc=datetime.now(timezone.utc).isoformat(),
           source_note='P3-MINI-01 seeds 1-10 (ordinal 660-669) records were generated with original gatesim; all other P3 records with gatesim_fast after byte-identical equivalence checks (gate_engine_equivalence.json).',
           records=[], summary={})
for lab in ('baseline', 'candidate'):
    rows = []
    for o in range(660, 990):
        p = G / f'replay_{lab}' / f'{o:04d}-c0' / 'gatesim.json'
        if not p.is_file():
            raise SystemExit(f'missing P3 gate record {lab} {o}')
        d = json.loads(p.read_text())
        w = d['windows'][0] if d.get('windows') else {}
        rows.append(dict(label=lab, ordinal=o, case=rtl[o]['case'], seed=rtl[o]['seed'],
                         checked_cycles=d['checked_cycles'], mismatched_cycles=d['mismatched_cycles'],
                         races=d['races'], macro_read_write_conflicts=d['macro_read_write_conflicts'],
                         window_cycles=w.get('checked_cycles'), duration_ps=w.get('duration_ps'),
                         total_toggles=w.get('total_toggles'),
                         gatesim_json_sha256=sha(p)))
    out['records'] += rows
    out['summary'][lab] = dict(records=len(rows),
                               total_checked_cycles=sum(r['checked_cycles'] for r in rows),
                               total_mismatched_cycles=sum(r['mismatched_cycles'] for r in rows),
                               max_races=max(r['races'] for r in rows),
                               mean_checked_cycles=sum(r['checked_cycles'] for r in rows) / len(rows),
                               all_pass=all(r['checked_cycles'] > 0 and r['mismatched_cycles'] == 0 and r['races'] == 0 for r in rows))
b = out['summary']['baseline']; c = out['summary']['candidate']
out['summary']['matched_pairs'] = dict(count=330,
    baseline_checked_cycles=b['total_checked_cycles'], candidate_checked_cycles=c['total_checked_cycles'],
    cycle_ratio_candidate_over_baseline=c['total_checked_cycles'] / b['total_checked_cycles'],
    all_pass=b['all_pass'] and c['all_pass'])
out['scope_note'] = 'GPU P3 baseline+candidate gate replay is complete (660 records). GPU P1/P2 gate replay (1340 records) and GPU Nano gate-level token replay remain incomplete; full GPU four-cell A2 coefficient still HOLD.'
(G / 'p3_gate_full_summary.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
print(json.dumps(out['summary'], indent=1))
