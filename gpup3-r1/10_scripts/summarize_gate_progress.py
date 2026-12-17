"""Snapshot summary of all completed routed-netlist gate replay records."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

G = Path('/home/soclab/gpup3/04_gate')
AB = Path('/home/soclab/open-soc-ai-labs/build/student-mini/gpu-activity-rtl/8fa7be411b37ab37de4a2cb2696652d666d6b29a47fb7146f574c53412177442')
AC = Path('/home/soclab/open-soc-ai-labs-cand/build/student-mini/gpu-activity-rtl/87b2840004dee950a238d9e0785ef2c1c66b803b44d9e84fd84472f71228c12d')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def op_of(o):
    if 0 <= o <= 329:
        return 'p1'
    if 330 <= o <= 659 or 990 <= o <= 999:
        return 'p2'
    if 660 <= o <= 989:
        return 'p3'
    return 'unknown'

out = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(),
           scope='GPU routed hierarchical netlist per-cycle gate replay; P3 ordinals 660..989 are the current batch target (330 cases x seeds 1-10, baseline+candidate=660 records). Full GPU four-cell A2 still requires P1/P2 670 cases x 10 seeds x 2 variants = 1340 more records.',
           ordinals={})
for lab in ('baseline', 'candidate'):
    root = G / f'replay_{lab}'
    if not root.is_dir():
        continue
    for d in sorted(root.iterdir()):
        if not d.is_dir() or not d.name.endswith('-c0') or not d.name[:4].isdigit():
            continue
        p = d / 'gatesim.json'
        if not p.is_file():
            continue
        try:
            j = json.loads(p.read_text())
        except (json.JSONDecodeError, OSError):
            # gatesim writes gatesim.json at the end of a run; skip a record
            # that is mid-write during this snapshot scan.
            continue
        o = int(d.name[:4])
        row = out['ordinals'].setdefault(str(o), {'ordinal': o, 'operator': op_of(o)})
        w = j['windows'][0] if j.get('windows') else {}
        row[lab] = dict(checked_cycles=j.get('checked_cycles'), mismatched_cycles=j.get('mismatched_cycles'),
                        races=j.get('races'), window_cycles=w.get('checked_cycles'),
                        duration_ps=w.get('duration_ps'), gatesim_json_sha256=sha(p),
                        pass_zero_mismatch=(j.get('checked_cycles', 0) > 0 and j.get('mismatched_cycles') == 0 and j.get('races') == 0))
for lab in ('baseline', 'candidate'):
    rows = [r[lab] for r in out['ordinals'].values() if lab in r]
    out[lab] = dict(records=len(rows), total_checked_cycles=sum(r['checked_cycles'] for r in rows),
                    total_mismatched_cycles=sum(r['mismatched_cycles'] for r in rows),
                    max_races=max((r['races'] for r in rows), default=0),
                    all_pass=all(r['pass_zero_mismatch'] for r in rows) if rows else None)
pairs = [r for r in out['ordinals'].values() if 'baseline' in r and 'candidate' in r]
out['matched_pairs'] = dict(count=len(pairs),
    baseline_checked_cycles=sum(r['baseline']['checked_cycles'] for r in pairs),
    candidate_checked_cycles=sum(r['candidate']['checked_cycles'] for r in pairs),
    baseline_mismatched_cycles=sum(r['baseline']['mismatched_cycles'] for r in pairs),
    candidate_mismatched_cycles=sum(r['candidate']['mismatched_cycles'] for r in pairs),
    max_races=max([r['baseline']['races'] for r in pairs] + [r['candidate']['races'] for r in pairs] or [0]),
    ratio_candidate_over_baseline=(sum(r['candidate']['checked_cycles'] for r in pairs) /
                                   sum(r['baseline']['checked_cycles'] for r in pairs)) if pairs else None,
    all_pass=all(r['baseline']['pass_zero_mismatch'] and r['candidate']['pass_zero_mismatch'] for r in pairs) if pairs else None)
byop = {}
for op, target in (('p1', 330), ('p2', 340), ('p3', 330)):
    rows = [r for r in out['ordinals'].values() if r['operator'] == op]
    byop[op] = dict(baseline_records=sum('baseline' in r for r in rows),
                    candidate_records=sum('candidate' in r for r in rows),
                    matched_pairs=sum('baseline' in r and 'candidate' in r for r in rows),
                    target_questions=target, target_records_each=target,
                    target_records_total=2 * target)
out['by_operator'] = byop
out['p3_progress_records'] = dict(out_of=660, completed=out['baseline']['records'] + out['candidate']['records'])
out['traces_ready'] = dict(
    baseline_total=len(list(AB.glob('runs/*/port-trace.txt'))),
    candidate_total=len(list(AC.glob('runs/*/port-trace.txt'))),
    baseline_0_659=sum(1 for p in AB.glob('runs/*/port-trace.txt') if p.parent.name[:4].isdigit() and int(p.parent.name[:4]) < 660),
    candidate_0_659=sum(1 for p in AC.glob('runs/*/port-trace.txt') if p.parent.name[:4].isdigit() and int(p.parent.name[:4]) < 660),
    baseline_990_999=sum(1 for p in AB.glob('runs/099*-c0/port-trace.txt')),
    candidate_990_999=sum(1 for p in AC.glob('runs/099*-c0/port-trace.txt')),
    target_per_variant=1000)
(G / 'gate_progress.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({k: v for k, v in out.items() if k != 'ordinals'}, ensure_ascii=False, indent=1))
