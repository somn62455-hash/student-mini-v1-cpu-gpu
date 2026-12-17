#!/usr/bin/env python3
"""Independent verification of the GPU-P3-R1-pow2-fastpath evidence collected in this workspace."""
import argparse, hashlib, json, math
from pathlib import Path
from collections import defaultdict

PKG = Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--candidate-dir', type=Path, required=True, help='collected candidate records dir')
    ap.add_argument('--summary', type=Path, help='summary.json to cross-check')
    ap.add_argument('--candidate-build', type=Path, required=True)
    ap.add_argument('--baseline-build', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    vectors = [json.loads(l) for l in (PKG / 'data/golden/vectors.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    base = [json.loads(l) for l in (PKG / 'data/records/gpu.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    recs = [json.loads(l) for l in (args.candidate_dir / 'records.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    problems = []
    seen = {r['ordinal']: r for r in recs}
    if len(seen) != len(recs):
        problems.append('duplicate ordinals')
    for o, vec in enumerate(vectors):
        r = seen.get(o)
        if r is None:
            problems.append(f'missing ordinal {o}'); continue
        g = vec['golden']; gb = g.get('output_bits') or []
        if r['expected_status'] != g['expected_status']:
            problems.append(f'ordinal {o} expected status mismatch')
        if gb:
            if r['golden_bits'] != gb: problems.append(f'ordinal {o} golden bits not frozen golden')
            if r['actual_bits'] != gb: problems.append(f'ordinal {o} actual bits != golden')
            if r['actual_status'] != g['expected_status']: problems.append(f'ordinal {o} actual status mismatch')
            if 'primitive_witness_result' in g and r['primitive'] != g['primitive_witness_result']:
                problems.append(f'ordinal {o} primitive witness mismatch')
            if vec['case']['operator'] == 'p1':
                exp_sel = [t for ids in g.get('selected_token_ids', []) for t in ids]
                if r['selected'] != exp_sel: problems.append(f'ordinal {o} selection mismatch')
        else:
            if r['actual_bits']: problems.append(f'ordinal {o} error case has output bits')
            if r['actual_status'] != g['expected_status']: problems.append(f'ordinal {o} error status mismatch')
        if r['status'] != 'PASS': problems.append(f'ordinal {o} status is {r["status"]}')
        b = base[o]['observation']
        if r['baseline_cycles'] != b['cycles'] or r['baseline_instructions'] != b['instructions']:
            problems.append(f'ordinal {o} baseline reference mismatch')
    # speedups
    by_op = defaultdict(list)
    for r in recs:
        if r['baseline_cycles'] and r['cycles']:
            by_op[r['operator']].append(r['baseline_cycles'] / r['cycles'])
    overall = []
    for rr in by_op.values(): overall += rr
    def gm(xs): return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None
    computed = dict(records=len(recs), passed=sum(r['status'] == 'PASS' for r in recs),
                    geomean_all=gm(overall),
                    by_operator={op: dict(n=len(xs), geomean=gm(xs), min=min(xs), max=max(xs),
                                          below_1=sum(1 for x in xs if x < 1.0),
                                          regress_over_5pct=[dict(ordinal=r['ordinal'], case=r['case'], seed=r['seed'], speedup=r['baseline_cycles'] / r['cycles'])
                                                             for r in recs if r['operator'] == op and r['status'] == 'PASS' and r['baseline_cycles'] / r['cycles'] < 1 / 1.05])
                                          for op, xs in sorted(by_op.items())})
    # hardware boundary identity
    cb = json.loads((args.candidate_build / 'build.json').read_text())
    bb = json.loads((args.baseline_build / 'build.json').read_text())
    boundary_c = Path(cb['boundary']); boundary_b = Path(bb['boundary'])
    ident = dict(candidate_boundary=str(boundary_c), baseline_boundary=str(boundary_b),
                 project_banked_candidate_sha256=sha(boundary_c / 'project-banked.v'),
                 project_banked_baseline_sha256=sha(boundary_b / 'project-banked.v'),
                 hardware_identical=(sha(boundary_c / 'project-banked.v') == sha(boundary_b / 'project-banked.v')),
                 candidate_status=cb['status'], baseline_status=bb['status'])
    if not ident['hardware_identical']:
        problems.append('candidate/baseline mapped hardware differs')
    if cb['status'] != 'GPU_PLATFORM_RTL_BUILD_STAGE_PASS' or bb['status'] != 'GPU_PLATFORM_RTL_BUILD_STAGE_PASS':
        problems.append('build is not PASS')
    if len(recs) == 1000 and computed['geomean_all'] is not None:
        if computed['by_operator'].get('p3', {}).get('geomean', 0) < 1.05:
            problems.append('P3 geomean speedup below 5%')
    report = dict(status='PASS' if not problems else 'FAIL', problems=problems[:50], problem_count=len(problems),
                  computed=computed, identity=ident,
                  bindings=dict(candidate_records_sha256=sha(args.candidate_dir / 'records.jsonl'),
                                summary_sha256=sha(args.summary) if args.summary and args.summary.exists() else None,
                                golden_sha256=sha(PKG / 'data/golden/vectors.jsonl'),
                                baseline_records_sha256=sha(PKG / 'data/records/gpu.jsonl')))
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'problem_count', 'problems')}, ensure_ascii=False))
    print(json.dumps(report['computed'], ensure_ascii=False, indent=1))
    return 0 if not problems else 1

if __name__ == '__main__':
    raise SystemExit(main())
