#!/usr/bin/env python3
"""Generate traced Nano RTL sessions with the reconstructed final 57-cycle cut boundary."""
import concurrent.futures, hashlib, json, os, re, shutil, subprocess, sys, time, argparse
from pathlib import Path

OUT = Path('/home/soclab/gpup3/07_nano/gate_sessions_matched')
WORKROOT = Path('/home/soclab/gpup3/07_nano/gate_work_matched')
BASE_IMAGE_ROOT = Path('/home/soclab/open-soc-ai-labs/build/student-mini/selected-native-image')
OPEN_IMAGE = Path('/home/soclab/gpup3/07_nano/open_image_sqrt5')
PREP = Path('/mnt/d/gpup3/scripts/prepare_nano_rtl.py')
TOOLS = Path('/mnt/d/open-soc-ai-labs-vortex-tools')

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def build_env():
    env = os.environ.copy()
    env.update(CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='', CHIP_BE='opencl',
               HIP_CLANG_PATH=str(TOOLS / 'llvm-vortex/bin'), MAKEFLAGS='-j2', THREADS='2')
    env['PATH'] = str(TOOLS / 'verilator/bin') + ':' + env.get('PATH', '')
    return env

def questions():
    tok_path = Path('/home/soclab/open-soc-ai-labs/build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/inputs.json')
    tokenizer = json.loads(tok_path.read_text())['tokenizer']
    reverse = {v: k for k, v in tokenizer['characters'].items()}
    qs = []
    for d in sorted(BASE_IMAGE_ROOT.iterdir()):
        mp = d / 'manifest.json'
        if not mp.is_file(): continue
        m = json.loads(mp.read_text()); g = json.loads((d / 'host-golden.json').read_text())
        qs.append(dict(qid=hashlib.sha256(m['question'].encode()).hexdigest()[:10], question=m['question'],
                       image_dir=d, golden=g, reverse=reverse, frozen=True))
    if OPEN_IMAGE.is_dir():
        m = json.loads((OPEN_IMAGE / 'manifest.json').read_text()); g = json.loads((OPEN_IMAGE / 'host-golden.json').read_text())
        qs.append(dict(qid='open_sqrt5', question=m['question'], image_dir=OPEN_IMAGE, golden=g, reverse=reverse, frozen=False))
    return qs

def parse_tokens(text):
    status = re.findall(r'^STUDENT_NATIVE_GPU status=(\d+) count=(\d+)$', text, re.M)
    complete = re.findall(r'^STUDENT_NATIVE_GPU_COMPLETE count=(\d+) p1=(\d+) p2=(\d+) p3=(\d+)$', text, re.M)
    toks = []
    for line in text.splitlines():
        m = re.match(r'^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) hidden=([0-9a-f,]+) logits=([0-9a-f,]+)$', line)
        if m: toks.append(int(m.group(2)))
    perf = re.findall(r'^PERF: instrs=(\d+), cycles=(\d+), IPC=([\d.]+)$', text, re.M)
    faults = re.findall(r'^STUDENT_GPU_DEVICE_STATUS fault=([01]) busy=([01])$', text, re.M)
    return status, complete, toks, perf, faults

def run_one(q, repo, ac, env, force=False):
    outdir = OUT / q['qid']; res_path = outdir / 'result.json'
    if res_path.is_file() and not force:
        try:
            r = json.loads(res_path.read_text())
            if r.get('complete'): return r
        except Exception: pass
    if outdir.exists(): shutil.rmtree(outdir)
    outdir.mkdir(parents=True)
    work = WORKROOT / q['qid']
    if work.exists(): shutil.rmtree(work)
    prep = subprocess.run([sys.executable, str(PREP), '--repo', str(repo), '--activity-work', str(ac),
                           '--image-dir', str(q['image_dir']), '--out', str(work)], capture_output=True, text=True)
    if prep.returncode: raise RuntimeError('prepare failed: ' + prep.stderr[-800:])
    t0 = time.monotonic()
    with (work / 'build.log').open('w') as log:
        rc = subprocess.run(['make', '-j2', '-C', str(work), 'all', 'PERF=1', 'THREADS=2'], cwd=work, env=env,
                            stdout=log, stderr=subprocess.STDOUT).returncode
    if rc: raise RuntimeError('build failed for ' + q['qid'])
    image = q['image_dir'] / 'image.bin'
    cmd = (ac / 'run-command.sh').read_text().strip().replace('./student_mini', f'{work}/native_nano').replace('@OPTS@', str(image))
    (work / 'run-command.sh').write_text(cmd + '\n')
    rundir = work / 'run1'; rundir.mkdir()
    run_env = env.copy(); run_env.update(VORTEX_PROFILING='0', VORTEX_CP_POLL_TIMEOUT_S='600')
    try:
        with (rundir / 'transcript.log').open('w') as log:
            proc = subprocess.run(['bash', str(work / 'run-command.sh')], cwd=rundir, env=run_env, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=3600)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        exit_code = 'timeout'
    tr = rundir / 'transcript.log'; text = tr.read_text(errors='replace')
    trace = rundir / 'port-trace.txt'
    status, complete, toks, perf, faults = parse_tokens(text)
    token_match = toks == q['golden']['tokens']
    if trace.is_file():
        last = trace.read_bytes()[-80:].decode(errors='replace').strip().splitlines()[-1]
        trace_ok = last.startswith('E ')
    else:
        last = ''; trace_ok = False
    ok = (exit_code == 0 and status and status[0][0] == '0' and complete and token_match and trace_ok)
    if trace.is_file(): shutil.copyfile(trace, outdir / 'port-trace.txt')
    shutil.copyfile(tr, outdir / 'transcript.log')
    res = dict(complete=bool(ok), qid=q['qid'], question=q['question'], frozen=q['frozen'],
               image_dir=str(q['image_dir']), image_sha256=sha(image),
               tokens=toks, token_match_golden=token_match, expected_tokens=q['golden']['tokens'],
               text=''.join(q['reverse'].get(t, '[UNK]') for t in toks if t != 4),
               exit_code=exit_code, status=status, complete_line=complete, perf=perf, faults=faults,
               trace_last_line=last, trace_bytes=trace.stat().st_size if trace.is_file() else 0,
               transcript_sha256=sha(outdir / 'transcript.log'),
               port_trace_sha256=sha(outdir / 'port-trace.txt') if (outdir / 'port-trace.txt').is_file() else None,
               repo=str(repo), platform_full_sha256=sha(repo / 'integration/vortex/platform_full.cu'),
               activity_work=str(ac), activity_build_sha256=sha(ac / 'build.json'),
               rtl_library_sha256=sha(ac / 'vortex-build/sw/runtime/libvortex-rtlsim.so'),
               work_seconds=time.monotonic() - t0)
    res_path.write_text(json.dumps(res, ensure_ascii=False, indent=2) + '\n')
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps({k: res[k] for k in ('complete', 'qid', 'question', 'tokens', 'perf', 'trace_bytes', 'work_seconds', 'trace_last_line')}, ensure_ascii=False), flush=True)
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--activity-work', type=Path, required=True)
    ap.add_argument('--repo', type=Path, default=Path('/home/soclab/open-soc-ai-labs-cand'))
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--qid', default=None)
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    WORKROOT.mkdir(parents=True, exist_ok=True)
    env = build_env()
    qs = questions()
    if args.qid:
        qs = [q for q in qs if q['qid'] == args.qid or q['question'] == args.qid]
        if not qs: raise SystemExit('question not found')
    if args.workers <= 1:
        for q in qs: run_one(q, args.repo.resolve(), args.activity_work.resolve(), env, args.force)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(run_one, q, args.repo.resolve(), args.activity_work.resolve(), env, args.force) for q in qs]
            for f in concurrent.futures.as_completed(futs): f.result()
    print('NANO_TRACE_NEW_DONE', flush=True)

if __name__ == '__main__':
    main()
