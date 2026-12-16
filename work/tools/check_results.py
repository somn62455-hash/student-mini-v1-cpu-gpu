#!/usr/bin/env python3
"""Compare host_eval output binary with frozen golden vectors."""
import argparse, json, struct
from pathlib import Path

REC = struct.Struct('<4I32H8B')  # 8+8+64+8 = 88 bytes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('vectors')
    ap.add_argument('results')
    ap.add_argument('--reps', type=int, default=1)
    ap.add_argument('--first', type=int, default=1000)
    ap.add_argument('--json')
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.vectors, encoding='utf-8') if l.strip()]
    data = Path(args.results).read_bytes()
    n = len(rows); stride = REC.size
    assert len(data) == n * stride * args.reps, (len(data), n, stride, args.reps)
    bad = []
    for r in range(args.reps):
        for i, row in enumerate(rows[:args.first]):
            hdr = REC.unpack_from(data, (r*n + i)*stride)
            status, count, sel_count, prim = hdr[:4]
            out = list(hdr[4:36]); sel = list(hdr[36:44])
            g = row['golden']
            exp_status = g['expected_status']
            exp_bits = g.get('output_bits') or []
            exp_sel = g.get('selected_token_ids')
            if exp_sel is not None and exp_sel and isinstance(exp_sel[0], list):
                exp_sel = exp_sel[0]
            exp_prim = g.get('primitive')
            errs = []
            status_names = {0: 'OK', 1: 'BAD_DESCRIPTOR', 2: 'BAD_LENGTH', 3: 'BAD_PAGE', 4: 'NUMERIC_ERROR', 5: 'BUS_ERROR', 6: 'BUS_ERROR'}
            actual_status = status_names.get(status, str(status))
            if actual_status != exp_status:
                errs.append(f'status {actual_status} != {exp_status}')
            if exp_status == 'OK' and exp_bits and out[:len(exp_bits)] != exp_bits:
                errs.append('output bits differ')
            if exp_status == 'OK' and row['case']['operator'] == 'p1' and exp_sel is not None and exp_sel:
                if sel[:len(exp_sel)] != exp_sel:
                    errs.append(f'selected {sel[:len(exp_sel)]} != {exp_sel}')
            if exp_prim is not None and prim != exp_prim:
                errs.append(f'primitive {prim} != {exp_prim}')
            if errs:
                bad.append((i, row['case']['id'], row['seed'], errs))
                if len(bad) <= 20:
                    print('MISMATCH', i, row['case']['id'], row['seed'], errs)
    by_op = {}
    for i, row in enumerate(rows[:args.first]):
        by_op.setdefault(row['case']['operator'], 0)
    for b in bad:
        by_op[rows[b[0]]['case']['operator']] += 1
    summary = {'records': args.first, 'reps': args.reps, 'mismatches': len(bad), 'by_op': by_op}
    print(json.dumps(summary))
    if args.json:
        Path(args.json).write_text(json.dumps(summary, indent=2) + '\n')
    raise SystemExit(1 if bad else 0)

if __name__ == '__main__':
    main()
