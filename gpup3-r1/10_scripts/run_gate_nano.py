#!/usr/bin/env python3
"""Replay one Nano RTL port trace on the frozen routed netlist with the macro-semantics-corrected engine."""
import argparse, hashlib, json, shutil, subprocess, sys, time
from pathlib import Path

REBUILD = Path('/home/soclab/gpup3_rebuild')
sys.path.insert(0, str(REBUILD))
from scripts.student_mini_gate_power import reset_release_cycle, trace_layout, write_qualifiers, gpu_rule

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--trace', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--engine', type=Path, default=Path('/home/soclab/gpup3/04_gate/engine/gatesim_fast_macrofix'))
    ap.add_argument('--program', type=Path, default=Path('/home/soclab/gpup3/04_gate/model/program'))
    ap.add_argument('--timeout', type=int, default=14400)
    ap.add_argument('--keep-saif', action='store_true')
    args = ap.parse_args()
    if args.out.exists(): shutil.rmtree(args.out)
    args.out.mkdir(parents=True)
    begin = reset_release_cycle(args.trace, 'rst_ni')
    qualify = args.out / 'qualify.txt'
    nq = write_qualifiers(qualify, trace_layout(args.trace), gpu_rule)
    t0 = time.monotonic()
    cmd = [str(args.engine), str(args.program/'program.txt'), str(args.program/'saifmap.txt'), str(args.trace), str(args.out),
           '--begin', str(begin), '--qualify', str(qualify), '--check-from', str(begin), '--mismatch-log', '100']
    with (args.out/'gatesim.log').open('w') as log:
        try:
            code = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            code = 'timeout'
    secs = time.monotonic() - t0
    gj = args.out / 'gatesim.json'
    val = json.loads(gj.read_text()) if gj.is_file() else {}
    saif = args.out / 'window.saif'
    saif_size = saif.stat().st_size if saif.is_file() else 0
    if saif.is_file() and not args.keep_saif:
        saif.unlink()
    ok = (code == 0 and val.get('checked_cycles', 0) > 0 and val.get('mismatched_cycles') == 0 and val.get('races') == 0)
    rec = dict(status='PASS' if ok else 'FAIL', engine=str(args.engine), engine_sha256=sha(args.engine),
               program=str(args.program), trace=str(args.trace), trace_sha256=sha(args.trace),
               begin_cycle=begin, qualify_entries=nq, exit_code=code, seconds=secs,
               checked_cycles=val.get('checked_cycles'), mismatched_cycles=val.get('mismatched_cycles'),
               first_mismatch_cycle=val.get('first_mismatch_cycle'), first_mismatch_bits=val.get('first_mismatch_bits'),
               races=val.get('races'), macro_read_write_conflicts=val.get('macro_read_write_conflicts'),
               gatesim_json_sha256=sha(gj) if gj.is_file() else None,
               gatesim_log_sha256=sha(args.out/'gatesim.log'),
               mismatch_log_sha256=sha(args.out/'mismatch.log') if (args.out/'mismatch.log').is_file() else None,
               saif_bytes_discarded=saif_size if not args.keep_saif else 0)
    if (args.out/'mismatch.log').is_file() and ok:
        (args.out/'mismatch.log').unlink()
        rec['mismatch_log_sha256'] = None
    (args.out/'gate_replay.json').write_text(json.dumps(rec, indent=2) + '\n')
    print(json.dumps(rec), flush=True)
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
