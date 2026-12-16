import json, struct, hashlib
from pathlib import Path

img_dir = Path('/home/nay/cpup3/local-image-ed5a')
img = (img_dir / 'image.bin').read_bytes()
man = json.loads((img_dir / 'manifest.json').read_text(encoding='utf-8'))
seg = man['segments']
# parse tokenizer
off_start = seg['tokenizer.offsets.u32']['offset']
off_size = seg['tokenizer.offsets.u32']['size']
offsets = struct.unpack('<257I', img[off_start:off_start+off_size])
bstart = seg['tokenizer.bytes']['offset']
bsize = seg['tokenizer.bytes']['size']
blob = img[bstart:bstart+bsize]
chars = {}
for tid in range(256):
    s = blob[offsets[tid]:offsets[tid+1]]
    if s:
        chars[tid] = s.decode('utf-8')
rev = {c: tid for tid, c in chars.items()}
special = man['tokenizer_special_tokens']
print('special', special, 'num chars', len(chars))
# check tokens 23,52,37 are 你 好 呀
for tid in (23,52,37,67,73,58,30,68,8,92,16,15):
    print('tok', tid, repr(chars.get(tid)))

def tokenize(q):
    prompt = [1, 2] + [rev.get(ch, 5) for ch in q] + [3]
    return prompt, [rev.get(ch, None) for ch in q]

sessions = json.loads(Path('/home/nay/mini-v1-nano-sessions.json').read_text(encoding='utf-8')) if False else None
# read frozen sessions from D via mounted path? use package under /mnt/d
sess = json.loads(Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/nano/sessions.json').read_text(encoding='utf-8'))
rows = sess['cpu']['sessions']
print('frozen count', len(rows))
for r in rows:
    q = r['question']
    p, ids = tokenize(q)
    print(r['index'], repr(q), 'prompt', p, 'len', len(p), 'expected', r['expected_tokens'], 'ids_ok', all(x is not None for x in ids))
assert tokenize(rows[0]['question'])[0] == man['prompt_tokens'], (tokenize(rows[0]['question'])[0], man['prompt_tokens'])
for q in ('根号2等于几？','今天北京天气怎么样？','1加1等于几？'):
    p, ids = tokenize(q)
    print('open', repr(q), 'prompt', p, 'len', len(p), 'ids', ids)
