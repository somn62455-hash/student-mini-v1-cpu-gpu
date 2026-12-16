import json
from pathlib import Path
E = Path('/mnt/d/student-mini-v1-cpu-gpu/work/evidence')
META = {
    'seeds': list(range(1, 11)),
    'records_per_case': 10,
    'cases': 100,
    'records': 1000,
    'input_sha256': 'baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6',
    'vectors_jsonl': 'data/golden/vectors.jsonl',
    'vectors_jsonl_sha256': 'b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974',
    'record_order': '100 cases x seeds 1..10, matching exported inputs.bin (1936 bytes/record)',
    'clock_period_ns': 10.0,
}
for name in ('base_1000.json', 'opt1_1000.json', 'abl_t1_1000.json', 'abl_t2_1000.json',
             'base_combined_cpu.json', 'opt_combined_cpu.json'):
    p = E / name
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding='utf-8'))
    d['seeds'] = META['seeds']
    d['input_sha256'] = META['input_sha256']
    d['metadata'] = dict(META)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('updated', name)
