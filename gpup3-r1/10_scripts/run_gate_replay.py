#!/usr/bin/env python3
"""Replay recorded GPU RTL port traces on the compiled routed-netlist gatesim program."""
import argparse, json, subprocess, sys, time, hashlib
from pathlib import Path
ROOT = Path('/home/soclab/open-soc-ai-labs')
sys.path.insert(0, str(ROOT))
from scripts.student_mini_gate_power import reset_release_cycle, trace_layout, write_qualifiers, gpu_rule

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--engine', type=Path, required=True)
    ap.add_argument('--program', type=Path, required=True)
    ap.add_argument('--activity', type=Path, required=True)
    ap.add_argument('--rtl-work', type=Path, required=True)
    ap.add_argument('--ordinals', type=int, nargs='+', required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--label', required=True)
    ap.add_argument('--timeout', type=int, default=7200)
    ap.add_argument('--discard-saif', action='store_true',
                    help='delete window.saif after reading gatesim.json (coverage-only records; keeps only gatesim evidence)')
    args=ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows=[]
    for o in args.ordinals:
        trace=args.activity/'runs'/f'{o:04d}-c0'/'port-trace.txt'
        if not trace.exists():
            raise SystemExit(f'missing trace {trace}')
        begin=reset_release_cycle(trace,'rst_ni')
        out=args.out/f'{o:04d}-c0'; out.mkdir(parents=True, exist_ok=True)
        qualify=out/'qualify.txt'
        write_qualifiers(qualify, trace_layout(trace), gpu_rule)
        t0=time.monotonic()
        cmd=[str(args.engine), str(args.program/'program.txt'), str(args.program/'saifmap.txt'), str(trace), str(out),
             '--begin', str(begin), '--qualify', str(qualify), '--check-from', str(begin), '--mismatch-log', '100']
        with (out/'gatesim.log').open('w') as log:
            try:
                code=subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
            except subprocess.TimeoutExpired:
                code='timeout'
        secs=time.monotonic()-t0
        gj=out/'gatesim.json'
        val=json.loads(gj.read_text()) if gj.exists() else {}
        if args.discard_saif:
            saif=out/'window.saif'
            if saif.exists():
                saif.unlink()
        rt=json.loads((args.rtl_work/'runs'/f'{o:04d}-c0'/'record.json').read_text())
        row=dict(label=args.label, ordinal=o, begin_cycle=begin, exit_code=code, seconds=secs,
                 checked_cycles=val.get('checked_cycles'), mismatched_cycles=val.get('mismatched_cycles'),
                 races=val.get('races'), macro_read_write_conflicts=val.get('macro_read_write_conflicts'),
                 rtl_cycles=rt.get('cycles'), rtl_instructions=rt.get('instructions'),
                 trace_sha256=sha(trace), status='PASS' if code==0 and val.get('mismatched_cycles')==0 and val.get('checked_cycles',0)>0 else 'FAIL')
        rows.append(row)
        print(json.dumps({k:row[k] for k in ('ordinal','status','checked_cycles','mismatched_cycles','seconds','rtl_cycles')}), flush=True)
    (args.out/'summary.jsonl').write_text('\n'.join(json.dumps(r) for r in rows)+'\n')
    print(json.dumps(dict(label=args.label, replayed=len(rows), passed=sum(r['status']=='PASS' for r in rows),
                          fail=[r['ordinal'] for r in rows if r['status']!='PASS'])))

if __name__=='__main__':
    main()
