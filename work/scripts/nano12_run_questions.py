#!/usr/bin/env python3
"""Run all 12 frozen NanoChat CPU questions plus open questions on the custom
Nano-only VexRiscv RTL build with 16-token prompt capacity.

Creates per-question run directories with freshly generated SDRAM bank init files
(exact replica of LiteDRAM ROW_BANK_COL init split) and launches Vsim from each.
"""
import argparse, concurrent.futures, hashlib, json, os, re, shutil, signal, struct, subprocess, sys, time
from pathlib import Path

ROOT = Path('/home/nay/cpup3/opt/sources')
WORK = Path('/home/nay/cpup3/work_nano12')
GATE = WORK / 'soc' / 'gateware'
VSIM = GATE / 'obj_dir' / 'Vsim'
ORIG_IMG_DIR = Path('/home/nay/cpup3/local-image-ed5a')
SESSIONS = Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/nano/sessions.json')
OPEN_QUESTIONS = ['根号2等于几？', '今天北京天气怎么样？', '你好吗？']

def load_image_info():
    img = (ORIG_IMG_DIR / 'image.bin').read_bytes()
    man = json.loads((ORIG_IMG_DIR / 'manifest.json').read_text(encoding='utf-8'))
    seg = man['segments']
    offs = struct.unpack('<257I', img[seg['tokenizer.offsets.u32']['offset']:
                                     seg['tokenizer.offsets.u32']['offset'] + seg['tokenizer.offsets.u32']['size']])
    b0 = seg['tokenizer.bytes']['offset']; bsz = seg['tokenizer.bytes']['size']
    blob = img[b0:b0 + bsz]
    chars = {}
    for tid in range(256):
        raw = blob[offs[tid]:offs[tid + 1]]
        if raw:
            chars[tid] = raw.decode('utf-8')
    rev = {c: tid for tid, c in chars.items()}
    return img, man, chars, rev

def make_image(img, man, rev, question):
    b = bytearray(img)
    prompt = [1, 2] + [rev.get(ch, 5) for ch in question] + [3]
    assert len(prompt) <= 16, (question, len(prompt))
    poff = man['segments']['prompt.tokens.u32']['offset']
    words = prompt + [0] * (16 - len(prompt))
    b[poff:poff + 64] = struct.pack('<16I', *words)
    return bytes(b), prompt

def bank_init_files(loader: bytes):
    """Replicate LiteDRAM SDRAMPHYModel.__prepare_bank_init_data ROW_BANK_COL."""
    init = list(struct.unpack('<%dI' % (len(loader) // 4), loader))
    if len(init) % 16:
        init.extend([0] * (16 - len(init) % 16))
    new = []
    for i in range(0, len(init), 4):
        ints = init[i:i + 4]
        new.append(int(''.join('{:08x}'.format(x) for x in reversed(ints)), 16))
    bank_init = [[] for _ in range(4)]
    model_column_size = 512
    nrows = 8192
    L = len(new)
    for row in range(nrows):
        for bank in range(4):
            start = row * 4 * model_column_size + bank * model_column_size
            end = min(start + model_column_size, L)
            if start > L:
                break
            bank_init[bank].extend(new[start:end])
    files = [''.join(f'{x:032x}\n' for x in bank_init[i]) for i in range(4)]
    return files

def decode_tokens(chars, tokens):
    out = []
    for t in tokens:
        if t == 4:
            break
        out.append(chars.get(t, '[UNK]'))
    return ''.join(out)

def run_one(item, img, man, chars, rev, timeout_s=1800):
    idx = item['index']; q = item['question']; slug = item['slug']
    run_dir = WORK / 'runs' / f'q{idx:02d}_{slug}'
    run_dir.mkdir(parents=True, exist_ok=True)
    qimg, prompt = make_image(img, man, rev, q)
    (run_dir / 'image.bin').write_bytes(qimg)
    loader = qimg + bytes((-len(qimg)) % 1936)
    (run_dir / 'loader.bin').write_bytes(loader)
    files = bank_init_files(loader)
    for i, content in enumerate(files, 1):
        (run_dir / f'sim_mem_{i}.init').write_text(content)
    # Link immutable gateware runtime files into run dir.
    for name in ('modules', 'shared'):
        src = GATE / name; dst = run_dir / name
        if not dst.exists() and not dst.is_symlink():
            os.symlink(src, dst)
    for name in ('sim_rom.init', 'sim_sram.init', 'sim_mem.init', 'sim_config.js'):
        src = GATE / name; dst = run_dir / name
        if not dst.exists() and not dst.is_symlink():
            os.symlink(src, dst)
    log_path = run_dir / 'console.log'
    started = time.time()
    with log_path.open('x', errors='replace') as log:
        env = dict(os.environ, PYTHONUNBUFFERED='1', CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='')
        child = subprocess.Popen([str(VSIM)], cwd=run_dir, env=env, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, errors='replace', bufsize=1,
                                 start_new_session=True)
        complete = False
        try:
            while True:
                line = child.stdout.readline()
                if line == '':
                    break
                log.write(line)
                if line.startswith('STUDENT_NATIVE_CPU_COMPLETE '):
                    complete = True
                    break
                if time.time() - started > timeout_s:
                    break
        finally:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.wait(timeout=5)
    text = log_path.read_text(errors='replace')
    tokens = [int(m.group(1)) for m in re.finditer(r'^STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)', text, re.M)]
    cycles = None
    m = re.search(r'STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+):(\d+)', text)
    status = None; count = None
    if m:
        status = int(m.group(1)); count = int(m.group(2)); cycles = (int(m.group(3)) << 32) | int(m.group(4))
    op_cycles = {}
    for m in re.finditer(r'^STUDENT_NATIVE_OPERATOR op=(\d+) cycles=(\d+):(\d+)', text, re.M):
        op_cycles[int(m.group(1))] = (int(m.group(2)) << 32) | int(m.group(3))
    expected = item.get('expected_tokens')
    token_match = (tokens == expected) if expected is not None else None
    out = dict(index=idx, slug=slug, domain=item.get('domain'), question=q, prompt_tokens=prompt,
               status=status, count=count, cycles=cycles, tokens=tokens, decoded_text=decode_tokens(chars, tokens),
               expected_tokens=expected, token_match=token_match, op_cycles=op_cycles,
               complete=complete, elapsed_s=round(time.time() - started, 1),
               run_dir=str(run_dir), console_sha256=hashlib.sha256(text.encode(errors='replace')).hexdigest())
    (run_dir / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--indices', default='all')
    args = ap.parse_args()
    img, man, chars, rev = load_image_info()
    sess = json.loads(SESSIONS.read_text(encoding='utf-8'))
    items = []
    for row in sess['cpu']['sessions']:
        items.append(dict(index=row['index'], slug=f"frozen{row['index']:02d}", domain=row['domain'],
                          question=row['question'], expected_tokens=row['expected_tokens']))
    for j, q in enumerate(OPEN_QUESTIONS):
        items.append(dict(index=12 + j, slug=f'open{j + 1}', domain='open', question=q, expected_tokens=None))
    if args.indices != 'all':
        wanted = set(int(x) for x in args.indices.split(','))
        items = [it for it in items if it['index'] in wanted]
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        futs = {ex.submit(run_one, it, img, man, chars, rev): it for it in items}
        for fut in concurrent.futures.as_completed(futs):
            it = futs[fut]
            try:
                res = fut.result()
                results.append(res)
                print(json.dumps(dict(index=res['index'], q=res['question'], tokens=res['tokens'],
                                      expected=res['expected_tokens'], match=res['token_match'],
                                      status=res['status'], cycles=res['cycles'], elapsed=res['elapsed_s']),
                                 ensure_ascii=False), flush=True)
            except Exception as e:
                print(json.dumps(dict(index=it['index'], error=str(e)), ensure_ascii=False), flush=True)
    results.sort(key=lambda r: r['index'])
    (WORK / 'results_partial.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Merge into existing results if partial rerun
    outpath = WORK / 'results.json'
    existing = {}
    if outpath.exists():
        try:
            for r in json.loads(outpath.read_text(encoding='utf-8')):
                existing[r['index']] = r
        except Exception:
            pass
    for r in results:
        existing[r['index']] = r
    merged = [existing[k] for k in sorted(existing)]
    outpath.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
