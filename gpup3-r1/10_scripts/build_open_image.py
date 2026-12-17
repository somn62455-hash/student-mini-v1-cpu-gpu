"""Build an input-only native Nano image for an additional question using the frozen checkpoint.

The frozen 12 question images already exist; this creates the same format for an
open question (e.g. '根号5等于几？') from the same PTQ checkpoint and tokenizer.
It first verifies that packing the frozen '你好呀' question reproduces the frozen
image byte-for-byte.
"""
import argparse
import hashlib
import json
import struct
import sys
import types
from pathlib import Path

# The trimmed working tree lacks soc_ai_labs/deepseek_v32.py and ml_dtypes;
# Status is unused, and BF16 conversion is replaced by an exact RNE NumPy function.
stub = types.ModuleType('soc_ai_labs.deepseek_v32')
class Status:  # noqa: D401
    pass
stub.Status = Status
sys.modules['soc_ai_labs.deepseek_v32'] = stub
import numpy as np
mld = types.ModuleType('ml_dtypes')
mld.bfloat16 = np.float32
sys.modules['ml_dtypes'] = mld

ROOT = Path('/home/soclab/open-soc-ai-labs')
sys.path[:0] = [str(ROOT), str(ROOT / 'shared/python')]
import soc_ai_labs.numeric as _numeric
def _as_bfloat16(value):
    x = np.asarray(value, dtype=np.float32)
    u = x.view(np.uint32)
    u2 = u + np.uint32(0x7fff) + ((u >> np.uint32(16)) & np.uint32(1))
    return (u2 & np.uint32(0xffff0000)).view(np.float32)
_numeric.as_bfloat16 = _as_bfloat16
NANO = ROOT / 'build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572'
FROZEN_IMAGE = ROOT / 'build/student-mini/selected-native-image/ed5a20f62d288936ec42a7877ffc5b246ec19a8cfd955627a4ffa40ed4fd2d1b'

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--question', required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    from scripts.export_student_mini_native_image import pack, header
    from soc_ai_labs.student_mini_nano_runtime import MiniNanoRuntime
    candidate_path = NANO / 'candidate.json'
    candidate = json.loads(candidate_path.read_text())
    checkpoint = NANO / 'ptq.npz'
    assert sha(checkpoint) == candidate['lineage']['fp32']['quantized_sha256']
    inputs_path = NANO / 'inputs.json'
    inputs = json.loads(inputs_path.read_text())
    runtime = MiniNanoRuntime.from_npz(checkpoint)
    tokenizer = inputs['tokenizer']
    # Cross-check our packing path against a frozen image first.
    frozen_manifest = json.loads((FROZEN_IMAGE / 'manifest.json').read_text())
    blob, manifest = pack(runtime, tokenizer, '你好呀')
    if blob != (FROZEN_IMAGE / 'image.bin').read_bytes():
        raise ValueError('packing path does not reproduce frozen image')
    blob, manifest = pack(runtime, tokenizer, args.question)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'image.bin').write_bytes(blob)
    (out / 'student_mini_native_image.h').write_text(header(manifest))
    tokens = runtime.generate(manifest['prompt_tokens'])
    reverse = {v: k for k, v in tokenizer['characters'].items()}
    golden = dict(kind='host-reference-only-never-target-input', tokens=tokens,
        text=''.join(reverse.get(t, '[UNK]') for t in tokens if t != 4),
        token_sha256=hashlib.sha256(struct.pack('<' + str(len(tokens)) + 'I', *tokens)).hexdigest(),
        image_sha256=hashlib.sha256(blob).hexdigest())
    manifest.update(status='DEVELOPMENT_ONLY', target_execution=False, formal_baseline=False,
        image_sha256=sha(out / 'image.bin'), size_bytes=len(blob),
        bindings={str(p): sha(p) for p in (candidate_path, inputs_path, checkpoint, Path(__file__))})
    # Match the selected-image manifest keys used by prepare_nano_rtl.
    (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    golden['manifest_sha256'] = sha(out / 'manifest.json')
    (out / 'host-golden.json').write_text(json.dumps(golden, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(out=str(out), question=args.question, tokens=tokens, text=golden['text'],
                          image_sha256=manifest['image_sha256'], prompt_tokens=manifest['prompt_tokens'])))

if __name__ == '__main__':
    main()
