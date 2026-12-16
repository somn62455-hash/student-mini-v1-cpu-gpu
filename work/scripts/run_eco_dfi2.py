#!/usr/bin/env python3
"""Post-route timing ECO passes for hierflat_dfi2 (adapted from run_student_mini_platform_physical.py).

Sequence per pass: post_route_eco.tcl (repair on calibrated global-route parasitics, own process) ->
detail_route_fresh.tcl (re-route changed nets, own process) -> post_route_timing.tcl (OpenRCX SPEF timing).
A pass is kept only with zero DRC and no new hold violation and improved worst setup slack.
"""
import argparse, json, math, os, re, shutil, subprocess, time
from pathlib import Path

FLOW = Path('/home/nay/cpup3/tools/orfs/flow')
ROOT = Path('/home/nay/cpup3/opt/sources')
OR = Path('/home/soclab/.local/bin/openroad')
JEM = Path('/usr/lib/x86_64-linux-gnu/libjemalloc.so.2')
PLATFORM = FLOW / 'platforms/sky130hd'
INTEG = ROOT / 'integration/student-mini'


def tool(script, logfile, env, threads=4):
    cmd = ['/usr/bin/time', '-v', str(OR), '-exit', '-no_splash', '-threads', str(threads), str(INTEG / script)]
    print(f'[{time.strftime("%H:%M:%S")}] run {script} -> {logfile.name}', flush=True)
    t0 = time.time()
    with logfile.open('w') as lf:
        p = subprocess.Popen(cmd, cwd=str(logfile.parent), env=env, stdout=lf, stderr=subprocess.STDOUT,
                             start_new_session=True)
        rc = p.wait()
    text = logfile.read_text(errors='replace')
    peak = re.findall(r'Maximum resident set size \(kbytes\): (\d+)', text)
    print(f'[{time.strftime("%H:%M:%S")}] done {script} rc={rc} sec={time.time()-t0:.1f}', flush=True)
    return rc, text, int(peak[-1]) * 1024 if peak else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='hierflat_dfi2')
    ap.add_argument('--design', default='cpu_student_mini_physical_top_asic')
    ap.add_argument('--passes', type=int, default=3)
    ap.add_argument('--start-pass', type=int, default=1)
    ap.add_argument('--logdir', type=Path, default=Path('/home/nay/cpup3/work_phys/eco_dfi2'))
    ap.add_argument('--summary', type=Path, default=Path('/home/nay/cpup3/work_phys/eco_dfi2/summary.json'))
    ap.add_argument('--threads', type=int, default=4)
    args = ap.parse_args()
    res = FLOW / 'results/sky130hd' / args.design / args.variant
    rep = FLOW / 'reports/sky130hd' / args.design / args.variant
    args.logdir.mkdir(parents=True, exist_ok=True)
    config_text = (FLOW / 'platforms/sky130hd/config.mk').read_text()
    m = re.search(r'export DONT_USE_CELLS \+= ((?:.*\\\n)*.*)', config_text)
    dont_use = ' '.join(m.group(1).replace('\\', ' ').split()) if m else ''
    orig_cfg = Path('/home/nay/cpup3/work_phys/top/config_hierflat_dfi.mk').read_text()
    extra = re.search(r'^export ADDITIONAL_LIBS = (.*)$', orig_cfg, re.M)
    libs = [str(PLATFORM / 'lib/sky130_fd_sc_hd__tt_025C_1v80.lib')] + (extra.group(1).split() if extra else [])
    env = dict(os.environ, PATH='/usr/bin:/bin', LD_PRELOAD=str(JEM), STUDENT_MINI_LIBS=' '.join(libs),
               STUDENT_MINI_SDC=str(res / '5_1_grt.sdc'), STUDENT_MINI_PLATFORM_DIR=str(PLATFORM),
               STUDENT_MINI_DONT_USE=dont_use, STUDENT_MINI_MAX_LAYER='met5',
               STUDENT_MINI_ECO_CHIP_IO='0')
    route_odb = res / '5_2_route.odb'

    def timing(odb, tag):
        spef = res / f'5_2_route.eco-timing-{tag}.spef'
        e = dict(env, STUDENT_MINI_ODB=str(odb), STUDENT_MINI_SPEF=str(spef))
        rc, text, peak = tool('post_route_timing.tcl', args.logdir / f'eco-timing-{tag}.log', e, args.threads)
        found = re.search(r'^STUDENT_MINI_RCX_TIMING wns=(\S+) tns=(\S+) hold=(\S+)$', text, re.M)
        r2r = re.search(r'^STUDENT_MINI_RCX_R2R wns=(\S+)$', text, re.M)
        if rc or not found or not r2r:
            raise RuntimeError(f'timing {tag} failed; see eco-timing-{tag}.log')
        spef.unlink(missing_ok=True)
        d = dict(wns_ns=float(found.group(1)), tns_ns=float(found.group(2)), hold_wns_ns=float(found.group(3)),
                 r2r_wns_ns=float(r2r.group(1)), log=f'eco-timing-{tag}.log', peak_rss_bytes=peak)
        print(f'[{time.strftime("%H:%M:%S")}] timing {tag}: {d}', flush=True)
        return d

    def better(now, best):
        r2r, wns = now['r2r_wns_ns'] - best['r2r_wns_ns'], now['wns_ns'] - best['wns_ns']
        return (r2r > 0.005 and wns >= -0.02) or (wns > 0.005 and r2r >= -0.02)

    summary = dict(variant=args.variant, passes=[])
    best = timing(route_odb, 'base')
    summary['passes'].append(dict(eco_pass=0, timing=best, accepted=True))
    args.summary.write_text(json.dumps(summary, indent=2) + '\n')
    if best['wns_ns'] >= 0 and best['hold_wns_ns'] >= 0:
        summary['status'] = 'ALREADY_MET'
        args.summary.write_text(json.dumps(summary, indent=2) + '\n')
        return
    for index in range(args.start_pass, args.start_pass + args.passes):
        if best['wns_ns'] >= 0 and best['hold_wns_ns'] >= 0:
            summary['status'] = 'MET'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
        repaired = res / f'5_2_route.eco{index}.repaired.odb'
        out = res / f'5_2_route.eco{index}.odb'
        entry = dict(eco_pass=index, accepted=False)
        summary['passes'].append(entry)
        rc = 1
        text = ''
        for attempt in ('', '-retry'):
            e = dict(env, STUDENT_MINI_ODB=str(route_odb), STUDENT_MINI_OUT=str(repaired))
            rc, text, peak = tool('post_route_eco.tcl', args.logdir / f'eco{index}-repair{attempt}.log', e, args.threads)
            if rc == 0 and 'STUDENT_MINI_ECO_COMPLETE' in text:
                break
        if rc != 0 or 'STUDENT_MINI_ECO_COMPLETE' not in text:
            entry['error'] = 'repair failed'
            summary['status'] = f'FAILED_REPAIR pass {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
        changes = re.search(r'^STUDENT_MINI_ECO_CHANGES insts=(\d+) dropped_routes=(\d+)$', text, re.M)
        entry.update(repair_log=f'eco{index}-repair.log', repair_peak_rss_bytes=peak,
                     changed_instances=int(changes.group(1)) if changes else None,
                     dropped_routes=int(changes.group(2)) if changes else None,
                     before=re.findall(r'^STUDENT_MINI_ECO_BEFORE .*$', text, re.M),
                     repaired=re.findall(r'^STUDENT_MINI_ECO_REPAIRED .*$', text, re.M),
                     dont_touch_nets=re.findall(r'^STUDENT_MINI_ECO_DONT_TOUCH_NET (\S+)$', text, re.M),
                     skewed_flops=int((re.findall(r'^STUDENT_MINI_ECO_SKEWED_FLOPS (\d+)$', text, re.M) or ['0'])[-1]))
        e = dict(env, STUDENT_MINI_ODB=str(repaired), STUDENT_MINI_OUT=str(out),
                 STUDENT_MINI_DRC=str(rep / f'5_route_drc.eco{index}.rpt'),
                 STUDENT_MINI_MAZE=str(res / f'maze.eco{index}.log'),
                 STUDENT_MINI_ANT=str(rep / f'drt_antennas.eco{index}.log'))
        rc, text, peak = tool('detail_route_fresh.tcl', args.logdir / f'eco{index}-drt.log', e, args.threads)
        viol = re.findall(r'Number of violations = (\d+)', text)
        if rc != 0 or 'STUDENT_MINI_DRT_COMPLETE' not in text or not viol:
            entry['error'] = 'drt failed'
            summary['status'] = f'FAILED_DRT pass {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
        entry.update(drt_log=f'eco{index}-drt.log', drt_peak_rss_bytes=peak, drc=int(viol[-1]))
        repaired.unlink(missing_ok=True)
        # cleanup reruns if residual markers (same as original runner)
        for cleanup in (1, 2):
            if not entry['drc']:
                break
            again = res / f'5_2_route.eco{index}.cleanup{cleanup}.odb'
            e = dict(env, STUDENT_MINI_ODB=str(out), STUDENT_MINI_OUT=str(again),
                     STUDENT_MINI_DRC=str(rep / f'5_route_drc.eco{index}.cleanup{cleanup}.rpt'),
                     STUDENT_MINI_MAZE=str(res / f'maze.eco{index}.cleanup{cleanup}.log'),
                     STUDENT_MINI_ANT=str(rep / f'drt_antennas.eco{index}.cleanup{cleanup}.log'))
            rc, text, peak = tool('detail_route_fresh.tcl', args.logdir / f'eco{index}-drt-cleanup{cleanup}.log', e, args.threads)
            viol = re.findall(r'Number of violations = (\d+)', text)
            if rc != 0 or 'STUDENT_MINI_DRT_COMPLETE' not in text or not viol:
                break
            shutil.move(str(again), str(out))
            entry.update(drt_log=f'eco{index}-drt-cleanup{cleanup}.log', drc=int(viol[-1]),
                         drt_cleanups=cleanup,
                         drt_peak_rss_bytes=max(entry.get('drt_peak_rss_bytes') or 0, peak or 0))
        if entry['drc']:
            summary['status'] = f'DRC_NOT_ZERO pass {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
        entry['timing'] = now = timing(out, str(index))
        if not better(now, best) or now['hold_wns_ns'] < min(best['hold_wns_ns'], 0.0):
            summary['status'] = f'PASS_REJECTED_NO_IMPROVEMENT pass {index}'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
        entry['accepted'] = True
        shutil.move(str(route_odb), str(res / f'5_2_route.before-eco{index}.odb'))
        shutil.move(str(out), str(route_odb))
        best = now
        summary['status'] = 'IMPROVED'
        args.summary.write_text(json.dumps(summary, indent=2) + '\n')
        if best['wns_ns'] >= 0 and best['hold_wns_ns'] >= 0:
            summary['status'] = 'MET'
            args.summary.write_text(json.dumps(summary, indent=2) + '\n')
            break
    args.summary.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
