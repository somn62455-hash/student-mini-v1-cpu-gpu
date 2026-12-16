#!/usr/bin/env python3
"""Build a Nano-only VexRiscv RTL test SoC with 16-token prompt capacity.

Model image weights, tokenizer and layout are byte-identical to the existing
input-only image except the prompt segment (offset 15424) reserves 64 bytes
(16 uint32 tokens) instead of 24 bytes; generated tokens still start at 15488.
The custom BIOS uses the runtime prompt-length scanner from combined_mini_bios_v2.
"""
import json, struct, shutil, sys, os, hashlib
from pathlib import Path

ROOT = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(ROOT))
WORK = Path('/home/nay/cpup3/work_nano12')
ORIG_IMG_DIR = Path('/home/nay/cpup3/local-image-ed5a')
IMG_DIR = WORK / 'image'
BIOS_DIR = WORK / 'bios'
SESSIONS = Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/nano/sessions.json')

def make_base_image(question):
    WORK.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    BIOS_DIR.mkdir(parents=True, exist_ok=True)
    img = bytearray((ORIG_IMG_DIR / 'image.bin').read_bytes())
    man = json.loads((ORIG_IMG_DIR / 'manifest.json').read_text(encoding='utf-8'))
    seg = man['segments']
    offs = struct.unpack('<257I', img[seg['tokenizer.offsets.u32']['offset']:
                                     seg['tokenizer.offsets.u32']['offset'] + seg['tokenizer.offsets.u32']['size']])
    b0 = seg['tokenizer.bytes']['offset']; bsz = seg['tokenizer.bytes']['size']
    blob = bytes(img[b0:b0 + bsz])
    chars = {}
    for tid in range(256):
        raw = blob[offs[tid]:offs[tid + 1]]
        if raw:
            chars[tid] = raw.decode('utf-8')
    rev = {c: tid for tid, c in chars.items()}
    prompt = [1, 2] + [rev.get(ch, 5) for ch in question] + [3]
    assert len(prompt) <= 16, (question, len(prompt))
    poff = seg['prompt.tokens.u32']['offset']
    assert poff == 15424 and seg['generated.tokens.u32']['offset'] == 15488
    words = prompt + [0] * (16 - len(prompt))
    img[poff:poff + 64] = struct.pack('<16I', *words)
    (IMG_DIR / 'image.bin').write_bytes(bytes(img))
    header = (ORIG_IMG_DIR / 'student_mini_native_image.h').read_text()
    old = '#define COURSE_NANO_SEGMENT_PROMPT_TOKENS_U32_SIZE 24u'
    new = '#define COURSE_NANO_SEGMENT_PROMPT_TOKENS_U32_SIZE 64u'
    assert header.count(old) == 1, 'header prompt size define not found exactly once'
    header = header.replace(old, new)
    (IMG_DIR / 'student_mini_native_image.h').write_text(header)
    man = dict(man)
    man['segments'] = dict(seg)
    man['segments']['prompt.tokens.u32'] = dict(offset=poff, size=64)
    man['prompt_tokens'] = prompt
    man['question'] = question
    man['image_sha256'] = hashlib.sha256(bytes(img)).hexdigest()
    man['contains_expected_tokens'] = False
    man['local_manifest_note'] = 'Nano-only test image with 64-byte prompt segment; weights/tokenizer untouched'
    (IMG_DIR / 'manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # loader.bin is image padded to 1936-byte loader blocks (same convention as existing run_student_mini_native_cpu.py)
    pad = (-len(img)) % 1936
    (WORK / 'loader.bin').write_bytes(bytes(img) + bytes(pad))
    return prompt

def make_bios():
    src_mk = (ROOT / 'integration/litex/native_nano_bios/Makefile').read_text()
    # Replace VPATH to put our custom BIOS directory first.
    lines = src_mk.splitlines()
    out = []
    replaced = False
    for line in lines:
        if line.startswith('VPATH = '):
            line = 'VPATH = /home/nay/cpup3/work_nano12/bios:$(COURSE_ROOT)/software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)'
            replaced = True
        out.append(line)
    assert replaced, 'VPATH line not found in native Makefile'
    (BIOS_DIR / 'Makefile').write_text('\n'.join(out) + '\n')
    shutil.copy2(ROOT / 'integration/litex/combined_mini_bios_v2/student_mini_native_session_v2.c',
                 BIOS_DIR / 'student_mini_native_session.c')

def build():
    os.cpu_count = lambda: min(4, len(os.sched_getaffinity(0)))
    os.environ.update(COURSE_ROOT=str(ROOT), COURSE_NATIVE_IMAGE_DIR=str(IMG_DIR),
                      COURSE_VERILATOR_BIN='/home/soclab/tools/verilator-5.040/bin/verilator',
                      MAKEFLAGS='-j4', PYTHONUNBUFFERED='1',
                      VIRTUAL_ENV='/home/nay/cpup3/venv',
                      PYTHON='/home/nay/cpup3/venv/bin/python',
                      PATH='/home/nay/cpup3/venv/bin:' + os.environ.get('PATH', ''))
    from litex.soc.integration.builder import Builder
    from integration.litex.soc import build_soc
    original = Builder.add_software_package
    def add_package(self, name, *args, **kwargs):
        if name == 'bios':
            return original(self, name, str(BIOS_DIR))
        return original(self, name, *args, **kwargs)
    Builder.add_software_package = add_package
    loader = WORK / 'loader.bin'
    assert loader.stat().st_size % 1936 == 0
    build_soc(output_dir=WORK / 'soc', run=False, cpu_b0=True, control_smoke=True,
              cpu_variant='full', student_mini_image=loader,
              student_mini_count=loader.stat().st_size // 1936)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        build()
    else:
        # Default: regenerate placeholder image question 0 and build
        q = sys.argv[1] if len(sys.argv) > 1 else '你好呀'
        prompt = make_base_image(q)
        make_bios()
        if '--no-build' not in sys.argv:
            build()
        print(json.dumps(dict(prompt=prompt, status='BUILD_DONE')))
