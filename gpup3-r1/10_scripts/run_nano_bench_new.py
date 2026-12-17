#!/usr/bin/env python3
"""Matched-boundary mapped-RTL native Nano batch (plain + prefill, baseline + candidate)."""
import argparse, concurrent.futures, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

BASE_REPO = Path('/home/soclab/open-soc-ai-labs')
CAND_REPO = Path('/home/soclab/open-soc-ai-labs-cand')
PREP = Path('/mnt/d/gpup3/scripts/prepare_nano_rtl.py')
OPEN_IMAGE = Path('/home/soclab/gpup3/07_nano/open_image_sqrt5')
TOOLS = Path('/mnt/d/open-soc-ai-labs-vortex-tools')

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def build_env():
    env = os.environ.copy()
    env.update(CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='', CHIP_BE='opencl',
               HIP_CLANG_PATH=str(TOOLS / 'llvm-vortex/bin'), MAKEFLAGS='-j2', THREADS='2')
    env['PATH'] = str(TOOLS / 'verilator/bin') + ':' + env.get('PATH', '')
    return env

def load_questions(include_open):
    tokenizer = json.loads((BASE_REPO / 'build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/inputs.json').read_text())['tokenizer']
    reverse = {v: k for k, v in tokenizer['characters'].items()}
    qs = []
    for d in sorted((BASE_REPO / 'build/student-mini/selected-native-image').iterdir()):
        mpath = d / 'manifest.json'
        if not mpath.is_file(): continue
        m = json.loads(mpath.read_text())
        g = json.loads((d / 'host-golden.json').read_text())
        qs.append(dict(qid=hashlib.sha256(m['question'].encode()).hexdigest()[:10], question=m['question'],
                       image_dir=d, manifest=m, golden=g, reverse=reverse, frozen=True))
    if include_open:
        d = OPEN_IMAGE
        m = json.loads((d / 'manifest.json').read_text())
        g = json.loads((d / 'host-golden.json').read_text())
        qs.append(dict(qid='open_sqrt5', question=m['question'], image_dir=d, manifest=m, golden=g,
                       reverse=reverse, frozen=False))
    return qs

def parse_transcript(text):
    status = re.findall(r'^STUDENT_NATIVE_GPU status=(\d+) count=(\d+)$', text, re.M)
    complete = re.findall(r'^STUDENT_NATIVE_GPU_COMPLETE count=(\d+) p1=(\d+) p2=(\d+) p3=(\d+)$', text, re.M)
    tok_lines = re.findall(r'^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) hidden=([0-9a-f,]+) logits=([0-9a-f,]+)$', text, re.M)
    perf = re.findall(r'^PERF: instrs=(\d+), cycles=(\d+), IPC=([\d.]+)$', text, re.M)
    faults = re.findall(r'^STUDENT_GPU_DEVICE_STATUS fault=([01]) busy=([01])$', text, re.M)
    if len(status) != 1 or len(complete) != 1 or len(perf) != 1: return None
    if len(tok_lines) != int(complete[0][0]) or len(tok_lines) != int(status[0][1]): return None
    toks=[]; hidden=[]; logits=[]
    for i,(step,token,h,l) in enumerate(tok_lines):
        if int(step) != i: return None
        toks.append(int(token)); hidden.append(h); logits.append(l)
    return dict(status=int(status[0][0]), count=int(complete[0][0]), p1=int(complete[0][1]), p2=int(complete[0][2]), p3=int(complete[0][3]),
                tokens=toks, hidden=hidden, logits=logits, instrs=int(perf[0][0]), cycles=int(perf[0][1]), ipc=float(perf[0][2]),
                device_fault=max(int(f) for f,_ in faults) if faults else 0)

def run_one(q, variant, mode, env, activity, root):
    repo = BASE_REPO if variant == 'baseline' else CAND_REPO
    wdir = root / 'work' / f'{variant}_{mode}_{q["qid"]}'
    result_path = root / 'results' / f'{variant}_{mode}_{q["qid"]}.json'
    if result_path.is_file():
        try:
            prior = json.loads(result_path.read_text())
            if prior.get('complete') is True and prior.get('activity_work') == str(activity):
                return prior
        except Exception: pass
    if wdir.exists(): shutil.rmtree(wdir)
    cmd = [sys.executable, str(PREP), '--repo', str(repo), '--activity-work', str(activity),
           '--image-dir', str(q['image_dir']), '--out', str(wdir)]
    if mode == 'prefill': cmd.append('--prefill-only')
    prep = subprocess.run(cmd, capture_output=True, text=True)
    if prep.returncode: raise RuntimeError(f'prepare failed {variant} {mode} {q["qid"]}: {prep.stderr}')
    t0 = time.monotonic()
    with (wdir / 'build.log').open('w') as log:
        rc = subprocess.run(['make','-j2','-C',str(wdir),'all','PERF=1','THREADS=2'], cwd=wdir, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    build_sec = time.monotonic() - t0
    if rc: raise RuntimeError(f'build failed {variant} {mode} {q["qid"]}')
    image = q['image_dir'] / 'image.bin'
    rc_text = (activity / 'run-command.sh').read_text().strip()
    rc_text = rc_text.replace('./student_mini', f'{wdir}/native_nano').replace('@OPTS@', str(image))
    (wdir / 'run-command.sh').write_text(rc_text + '\n')
    rundir = wdir / 'run1'; rundir.mkdir()
    run_env = env.copy(); run_env.update(VORTEX_PROFILING='0', VORTEX_CP_POLL_TIMEOUT_S='600')
    t1 = time.monotonic()
    try:
        with (rundir / 'transcript.log').open('w') as log:
            proc = subprocess.run(['bash', str(wdir / 'run-command.sh')], cwd=rundir, env=run_env, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        exit_code = 'timeout'
    run_sec = time.monotonic() - t1
    transcript = rundir / 'transcript.log'
    text = transcript.read_text(errors='replace')
    parsed = parse_transcript(text)
    plan = json.loads((wdir / 'plan.json').read_text())
    complete = False; token_match = False; prefix_match = False; text_out = None
    if parsed:
        if mode == 'plain':
            token_match = parsed['tokens'] == q['golden']['tokens']; prefix_match = token_match
            text_out = ''.join(q['reverse'].get(t,'[UNK]') for t in parsed['tokens'] if t != 4)
        else:
            prefix_match = parsed['tokens'] == q['golden']['tokens'][:len(parsed['tokens'])]; token_match = prefix_match
        complete = (exit_code == 0 and parsed['status'] == 0 and parsed['device_fault'] == 0 and prefix_match and (mode != 'plain' or token_match))
    trdir = root / 'transcripts'; trdir.mkdir(parents=True, exist_ok=True)
    copy = trdir / f'{variant}_{mode}_{q["qid"]}.log'
    copy.write_bytes(transcript.read_bytes())
    result = dict(complete=complete, variant=variant, mode=mode, qid=q['qid'], question=q['question'], frozen=q['frozen'],
                  image_dir=str(q['image_dir']), image_sha256=sha(image), host_golden=q['golden'], rtl=parsed, rtl_text=text_out,
                  token_match=token_match, prefix_match=prefix_match, exit_code=exit_code, build_seconds=build_sec, run_seconds=run_sec,
                  transcript_sha256=sha(copy), transcript_path=str(copy),
                  platform_full_sha256=sha(repo / 'integration/vortex/platform_full.cu'), plan=plan,
                  activity_work=str(activity), activity_build_sha256=sha(activity / 'build.json'),
                  rtl_library_sha256=sha(activity / 'vortex-build/sw/runtime/libvortex-rtlsim.so'),
                  artifacts={p.name: sha(p) for p in wdir.iterdir() if p.is_file()})
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(complete=complete, variant=variant, mode=mode, qid=q['qid'], question=q['question'],
                          tokens=parsed['tokens'] if parsed else None, cycles=parsed['cycles'] if parsed else None,
                          instrs=parsed['instrs'] if parsed else None, count=parsed['count'] if parsed else None,
                          run_seconds=round(run_sec,1))), flush=True)
    shutil.rmtree(wdir, ignore_errors=True)
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--activity-work', type=Path, required=True)
    ap.add_argument('--root', type=Path, default=Path('/home/soclab/gpup3/07_nano_matched_bench'))
    ap.add_argument('--variants', default='candidate,baseline')
    ap.add_argument('--modes', default='plain,prefill')
    ap.add_argument('--frozen-only', action='store_true')
    ap.add_argument('--open-only', action='store_true')
    ap.add_argument('--open-variant', default='candidate')
    ap.add_argument('--open-modes', default='plain,prefill')
    ap.add_argument('--workers', type=int, default=3)
    ap.add_argument('--qid', default=None)
    args = ap.parse_args()
    args.root.mkdir(parents=True, exist_ok=True)
    (args.root/'results').mkdir(exist_ok=True)
    (args.root/'work').mkdir(exist_ok=True)
    env = build_env()
    qs = load_questions(include_open=True)
    frozen = [q for q in qs if q['frozen']]; opened = [q for q in qs if not q['frozen']]
    if args.qid:
        frozen = [q for q in frozen if q['qid'] == args.qid or q['question'] == args.qid]
        opened = [q for q in opened if q['qid'] == args.qid or q['question'] == args.qid]
    tasks = []
    if not args.open_only:
        for mode in [m.strip() for m in args.modes.split(',') if m.strip()]:
            for variant in [v.strip() for v in args.variants.split(',') if v.strip()]:
                for q in frozen: tasks.append((q, variant, mode))
    if not args.frozen_only:
        for mode in [m.strip() for m in args.open_modes.split(',') if m.strip()]:
            for variant in [v.strip() for v in args.open_variant.split(',') if v.strip()]:
                for q in opened: tasks.append((q, variant, mode))
    if args.workers <= 1:
        for q, variant, mode in tasks: run_one(q, variant, mode, env, args.activity_work.resolve(), args.root.resolve())
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(run_one, q, variant, mode, env, args.activity_work.resolve(), args.root.resolve()) for q, variant, mode in tasks]
            for f in concurrent.futures.as_completed(futs): f.result()
    print('NANO_BENCH_NEW_DONE', flush=True)

if __name__ == '__main__':
    main()
