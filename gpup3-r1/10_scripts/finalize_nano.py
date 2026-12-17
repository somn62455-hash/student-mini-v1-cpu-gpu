"""Copy completed Nano RTL transcripts into the curated 07_nano evidence tree."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/home/soclab/gpup3/07_nano')
TR = ROOT / 'transcripts'
TR.mkdir(exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

updated = 0
missing = []
for p in sorted((ROOT / 'results').glob('*.json')):
    d = json.loads(p.read_text())
    if not d.get('complete'):
        missing.append(p.name)
        continue
    src = Path(d['transcript_path'])
    if not src.is_file():
        # already finalized?
        rel = d.get('transcript_copy_path')
        if rel and (ROOT.parent / rel).is_file():
            continue
        missing.append(p.name + ' (no transcript)')
        continue
    digest = sha(src)
    if digest != d['transcript_sha256']:
        raise ValueError('transcript sha mismatch ' + str(p))
    dst = TR / f"{d['variant']}_{d['mode']}_{d['qid']}.log"
    dst.write_bytes(src.read_bytes())
    if sha(dst) != digest:
        raise ValueError('copied transcript sha mismatch ' + str(dst))
    d['transcript_original_work_path'] = str(src)
    d['transcript_copy_path'] = f'07_nano/transcripts/{dst.name}'
    d['transcript_copy_sha256'] = digest
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    updated += 1
print(json.dumps(dict(updated=updated, transcripts=len(list(TR.glob('*.log'))), incomplete=missing)))
