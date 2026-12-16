#!/usr/bin/env python3
"""Run antenna repair rounds (antenna_round.tcl) on a routed variant, accepting only zero-DRC results.
Same acceptance policy as run_student_mini_platform_physical.py, adapted for our hierflat_dfi2 variant.
"""
import argparse, json, os, re, shutil, subprocess, time
from pathlib import Path

FLOW = Path('/home/nay/cpup3/tools/orfs/flow')
ROOT = Path('/home/nay/cpup3/opt/sources')
OR = Path('/home/soclab/.local/bin/openroad')
JEM = Path('/usr/lib/x86_64-linux-gnu/libjemalloc.so.2')
SCRIPT = ROOT / 'integration/student-mini/antenna_round.tcl'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='hierflat_dfi2')
    ap.add_argument('--design', default='cpu_student_mini_physical_top_asic')
    ap.add_argument('--start-round', type=int, default=1)
    ap.add_argument('--max-rounds', type=int, default=10)
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--logdir', type=Path, default=Path('/home/nay/cpup3/work_phys/antenna_dfi2'))
    ap.add_argument('--summary', type=Path, default=Path('/home/nay/cpup3/work_phys/antenna_dfi2/summary.json'))
    ap.add_argument('--modes', default=',jumper,diode,upsize,split')
    ap.add_argument('--only-mode', default=None)
    args = ap.parse_args()
    res = FLOW / 'results/sky130hd' / args.design / args.variant
    rep = FLOW / 'reports/sky130hd' / args.design / args.variant
    route_odb = res / '5_2_route.odb'
    rep.mkdir(parents=True, exist_ok=True)
    args.logdir.mkdir(parents=True, exist_ok=True)
    modes = [m for m in args.modes.split(',')] if args.only_mode is None else [args.only_mode]
    summary = dict(variant=args.variant, rounds=[])
    if args.summary.exists():
        try:
            old = json.loads(args.summary.read_text())
            summary['rounds'] = old.get('rounds', [])
        except Exception:
            pass
    for index in range(args.start_round, args.start_round + args.max_rounds):
        accepted = None
        skipped = False
        round_entries = []
        for mode in modes:
            suffix = f'-{mode}' if mode else ''
            out = res / f'5_2_route.antenna{index}{suffix}.odb'
            drc_rpt = rep / f'5_route_drc.antenna{index}{suffix}.rpt'
            ant_rpt = rep / f'drt_antennas.antenna{index}{suffix}.log'
            logf = args.logdir / f'antenna{index}{suffix}.log'
            env = dict(os.environ, PATH='/usr/bin:/bin', LD_PRELOAD=str(JEM),
                       STUDENT_MINI_ODB=str(route_odb), STUDENT_MINI_OUT=str(out),
                       STUDENT_MINI_DRC=str(drc_rpt), STUDENT_MINI_ANT=str(ant_rpt),
                       STUDENT_MINI_MAX_LAYER='met5', STUDENT_MINI_ANTENNA_MODE=mode)
            cmd = ['/usr/bin/time', '-v', str(OR), '-exit', '-no_splash', '-threads', str(args.threads), str(SCRIPT)]
            t0 = time.time()
            print(f'[{time.strftime("%H:%M:%S")}] round {index} mode={mode or "default"} start', flush=True)
            with logf.open('w') as lf:
                proc = subprocess.Popen(cmd, cwd=str(args.logdir), env=env, stdout=lf, stderr=subprocess.STDOUT,
                                        start_new_session=True)
                rc = proc.wait()
            dt = time.time() - t0
            text = logf.read_text(errors='replace')
            before = re.findall(r'^STUDENT_MINI_ANTENNA_BEFORE (\d+)', text, re.M)
            after = re.findall(r'^STUDENT_MINI_ANTENNA_AFTER (\d+)', text, re.M)
            viol = re.findall(r'Number of violations = (\d+)', text)
            diodes = re.findall(r'Inserted (\d+) diodes', text)
            peak = re.findall(r'Maximum resident set size \(kbytes\): (\d+)', text)
            entry = dict(round=index, mode=mode or 'default', rc=rc, seconds=round(dt, 1), log=str(logf),
                         drc_report=str(drc_rpt), antenna_report=str(ant_rpt),
                         antenna_before=int(before[0]) if before else None,
                         antenna_after=int(after[-1]) if after else None,
                         drc_after=int(viol[-1]) if viol else None,
                         diodes_inserted=int(diodes[-1]) if diodes else 0,
                         peak_rss_bytes=int(peak[-1]) * 1024 if peak else None,
                         skipped='STUDENT_MINI_ANTENNA_ROUND_SKIPPED' in text,
                         complete='STUDENT_MINI_ANTENNA_ROUND_COMPLETE' in text)
            print(f'[{time.strftime("%H:%M:%S")}] round {index} mode={mode or "default"} rc={rc} sec={dt:.1f} '
                  f'before={entry["antenna_before"]} after={entry["antenna_after"]} drc={entry["drc_after"]} '
                  f'diodes={entry["diodes_inserted"]}', flush=True)
            round_entries.append(entry)
            summary['rounds'] = [r for r in summary['rounds'] if r.get('round') != index] + round_entries
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            if rc != 0 or not before:
                raise RuntimeError(f'antenna round {index} mode {mode} failed rc={rc}; see {logf}')
            if entry['skipped']:
                skipped = True
                break
            if entry['drc_after'] == 0 and entry['antenna_after'] is not None:
                if accepted is None or entry['antenna_after'] < accepted[0]['antenna_after']:
                    accepted = (entry, out)
                if entry['antenna_after'] < entry['antenna_before']:
                    break
        if skipped:
            print('antenna already clean, stop', flush=True)
            break
        if accepted is None:
            print('no zero-DRC mode in round', index, flush=True)
            summary['status'] = f'FAILED_NO_ZERO_DRC round {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            raise SystemExit(2)
        entry, out = accepted
        for e in round_entries:
            e['accepted'] = (e is entry)
        summary['rounds'] = [r for r in summary['rounds'] if r.get('round') != index] + round_entries
        # keep accepted DRC/antenna reports as the canonical ones
        shutil.copyfile(rep / f'5_route_drc.antenna{index}{"-"+entry["mode"] if entry["mode"]!="default" else ""}.rpt',
                        rep / '5_route_drc.rpt')
        shutil.copyfile(rep / f'drt_antennas.antenna{index}{"-"+entry["mode"] if entry["mode"]!="default" else ""}.log',
                        rep / 'drt_antennas.log')
        shutil.move(str(route_odb), str(res / f'5_2_route.before-antenna{index}.odb'))
        shutil.move(str(out), str(route_odb))
        summary['accepted_round'] = index
        summary['route_drc_errors'] = 0
        summary['antenna_nets_after'] = entry['antenna_after']
        args.summary.write_text(json.dumps(summary, indent=2) + '\n')
        if entry['antenna_after'] == 0:
            summary['status'] = 'ANTENNA_ZERO'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            print('antenna zero reached after round', index, flush=True)
            break
        if entry['antenna_after'] >= entry['antenna_before']:
            summary['status'] = f'STALLED round {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            print('antenna progress stalled', flush=True)
            break
    else:
        summary['status'] = 'MAX_ROUNDS'
        args.summary.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'rounds'}, indent=2))


if __name__ == '__main__':
    main()
