#!/usr/bin/env python3
"""Collect RTLSIM run records into a compact evidence JSONL + summary."""
import argparse, json, hashlib, math, statistics
from pathlib import Path
from collections import defaultdict

BASE = Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def load_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines() if l.strip()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, required=True)
    ap.add_argument('--label', required=True)
    ap.add_argument('--vectors', type=Path, default=BASE / 'data/golden/vectors.jsonl')
    ap.add_argument('--baseline-records', type=Path, default=BASE / 'data/records/gpu.jsonl')
    ap.add_argument('--ordinals', type=int, nargs='*')
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    vectors = load_jsonl(args.vectors)
    base_recs = load_jsonl(args.baseline_records)
    base_cycles = {r['ordinal']: r['observation']['cycles'] for r in base_recs}
    base_instr = {r['ordinal']: r['observation']['instructions'] for r in base_recs}
    ords = args.ordinals if args.ordinals is not None else list(range(len(vectors)))
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for o in ords:
        vec = vectors[o]
        recs = {}
        for cls in (0, 4, 7):
            p = args.work / 'runs' / f'{o:04d}-c{cls}' / 'record.json'
            if p.exists():
                recs[cls] = json.loads(p.read_text())
            elif cls == 0:
                raise SystemExit(f'missing {p}')
        if not all(r.get('complete') for r in recs.values()):
            raise SystemExit(f'incomplete ordinal {o}')
        outs = {json.dumps(r['output'], sort_keys=True) for r in recs.values()}
        if len(outs) != 1:
            raise SystemExit(f'output drift across counter classes at {o}')
        if len({(r['instructions'], r['cycles'], r['device_fault']) for r in recs.values()}) != 1:
            raise SystemExit(f'counter drift at {o}')
        out = recs[0]['output']
        g = vec['golden']
        expected_status = g['expected_status']
        if out['actual_status'] == 'UNSUPPORTED_BUS_INJECTION' and recs[0]['device_fault'] == 1:
            actual_status = 'BUS_ERROR'
        else:
            actual_status = out['actual_status']
        gbits = g.get('output_bits') or []
        abits = out.get('actual_bits') or []
        bits_match = (gbits == abits)
        if gbits:
            status_match = actual_status == expected_status
            primitive_match = ('primitive_witness_result' not in g) or (out.get('primitive') == g['primitive_witness_result'])
            selected_match = True
            if vec['case']['operator'] == 'p1':
                expected_selected = [t for ids in g.get('selected_token_ids', []) for t in ids]
                selected_match = out.get('selected', []) == expected_selected
            ok = status_match and bits_match and primitive_match and selected_match
        else:
            ok = actual_status == expected_status and not abits
            primitive_match = True
        mem = recs.get(7, {}).get('memory')
        dcache = recs.get(4, {}).get('dcache_requests')
        row = dict(ordinal=o, case=vec['case']['id'], operator=vec['case']['operator'], seed=vec['seed'],
                   shape=vec['case'].get('shape'), input_sha256=vec.get('input_sha256'),
                   status='PASS' if ok else 'FAIL', actual_status=actual_status,
                   expected_status=expected_status, status_match=(actual_status == expected_status),
                   bits_match=bits_match, primitive_match=primitive_match,
                   actual_bits=abits, golden_bits=gbits, actual=out.get('actual'),
                   golden=g.get('output_values') or [],
                   selected=out.get('selected'), primitive=out.get('primitive'),
                   instructions=recs[0]['instructions'], cycles=recs[0]['cycles'],
                   dcache_requests=dcache, memory_requests=mem[0] if mem else None,
                   memory_reads=mem[1] if mem else None, memory_writes=mem[2] if mem else None,
                   baseline_cycles=base_cycles.get(o), baseline_instructions=base_instr.get(o),
                   speedup=(base_cycles[o] / recs[0]['cycles']) if base_cycles.get(o) else None,
                   transcript_sha256={str(c): recs[c]['transcript_sha256'] for c in recs},
                   seconds={str(c): recs[c]['seconds'] for c in recs},
                   device_fault=recs[0]['device_fault'])
        rows.append(row)
    (args.out / 'records.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')
    by_op = defaultdict(list)
    for r in rows:
        by_op[r['operator']].append(r)
    summary = dict(label=args.label, work=str(args.work), ordinal_count=len(rows),
                   passed=sum(r['status'] == 'PASS' for r in rows),
                   failed=[r['ordinal'] for r in rows if r['status'] != 'PASS'],
                   by_operator={})
    for op, rr in sorted(by_op.items()):
        sp = [r['speedup'] for r in rr if r['speedup']]
        entry = dict(records=len(rr), passed=sum(r['status'] == 'PASS' for r in rr),
                     baseline_cycles=sum(r['baseline_cycles'] for r in rr),
                     candidate_cycles=sum(r['cycles'] for r in rr),
                     baseline_instructions=sum(r['baseline_instructions'] for r in rr),
                     candidate_instructions=sum(r['instructions'] for r in rr),
                     total_speedup=(sum(r['baseline_cycles'] for r in rr) / sum(r['cycles'] for r in rr)) if rr else None)
        if sp:
            entry.update(geomean_speedup=math.exp(sum(math.log(x) for x in sp) / len(sp)),
                         min_speedup=min(sp), max_speedup=max(sp),
                         geomean_gain=math.exp(sum(math.log(x) for x in sp) / len(sp)) - 1.0,
                         regressions_over_5pct=sum(1 for x in sp if x < 1 / 1.05),
                         regressions=[dict(ordinal=r['ordinal'], case=r['case'], seed=r['seed'], speedup=r['speedup'])
                                      for r in rr if r['speedup'] and r['speedup'] < 1 / 1.05][:50],
                         slow_any=[dict(ordinal=r['ordinal'], case=r['case'], seed=r['seed'], speedup=r['speedup'])
                                   for r in rr if r['speedup'] and r['speedup'] < 1.0][:50])
        summary['by_operator'][op] = entry
    sp = [r['speedup'] for r in rows if r['speedup']]
    if sp:
        summary['all'] = dict(records=len(rows), geomean_speedup=math.exp(sum(math.log(x) for x in sp) / len(sp)),
                              min_speedup=min(sp), max_speedup=max(sp),
                              total_speedup=sum(r['baseline_cycles'] for r in rows) / sum(r['cycles'] for r in rows),
                              regressions_over_5pct=sum(1 for x in sp if x < 1 / 1.05))
        summary['by_category'] = {}
        cats = {'basic': [0, 329], 'numeric_boundary': [330, 689], 'layout_illegal': [690, 989]}
        # categories based on case number ranges are computed elsewhere; keep per-operator for now
    (args.out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: summary[k] for k in ('label', 'ordinal_count', 'passed', 'failed', 'by_operator', 'all') if k in summary}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
