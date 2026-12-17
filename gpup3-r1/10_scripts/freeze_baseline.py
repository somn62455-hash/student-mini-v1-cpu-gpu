import json, hashlib, os, shutil, subprocess, sys, time
from pathlib import Path
BASE = Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
OUT = Path('/home/soclab/gpup3/00_baseline_freeze')
OUT.mkdir(parents=True, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

facts = {
    'frozen_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
    'baseline_package': str(BASE),
    'baseline_manifest_sha256': sha(BASE / 'MANIFEST.sha256'),
    'baseline_release_sha256': sha(BASE / 'release.json'),
    'baseline_spec_sha256': sha(BASE / 'SPEC.json'),
    'baseline_report_sha256': sha(BASE / 'report.html'),
    'golden_vectors_sha256': sha(BASE / 'data/golden/vectors.jsonl'),
    'baseline_verify_release_output': json.loads(Path('/home/soclab/gpup3/00_baseline_freeze/verify_release_baseline.json').read_text())
        if Path('/home/soclab/gpup3/00_baseline_freeze/verify_release_baseline.json').exists() else None,
}
rel = json.loads((BASE / 'release.json').read_text())
facts['release_status'] = rel['status']
facts['release_gates'] = rel['gates']
facts['baselines'] = rel['baselines']
# GPU P3 baseline records summary
recs = [json.loads(l) for l in (BASE / 'data/records/gpu.jsonl').read_text().splitlines()]
p3 = [r for r in recs if r['case']['operator'] == 'p3']
facts['gpu_p3'] = {
    'records': len(p3),
    'all_pass': all(r['status'] == 'PASS' for r in p3),
    'total_cycles': sum(r['observation']['cycles'] for r in p3),
    'mean_cycles': sum(r['observation']['cycles'] for r in p3) / len(p3),
    'by_case_mean_cycles': {},
}
from collections import defaultdict
g = defaultdict(list)
for r in p3:
    g[r['case']['id']].append(r['observation']['cycles'])
facts['gpu_p3']['by_case_mean_cycles'] = {k: sum(v) / len(v) for k, v in sorted(g.items())}
facts['gpu_physical'] = {
    'fullchip': {k: json.loads((BASE / 'physical/gpu/fullchip-sta/completion.json').read_text()).get(k)
                 for k in ('status', 'clock_period_ns', 'setup_wns_ns', 'setup_tns_ns', 'hold_wns_ns', 'hold_tns_ns', 'elapsed_seconds')},
    'parts': {},
}
for name in ['top', 'vortex_physical_top_q0', 'vortex_physical_top_q1', 'vortex_physical_top_q2', 'vortex_physical_top_q3']:
    d = json.loads((BASE / 'physical/gpu' / name / 'completion.json').read_text())
    facts['gpu_physical']['parts'][name] = {k: d.get(k) for k in ('status', 'variant', 'route_drc_errors', 'antenna_rounds', 'macro_audit', 'detailed_route')}
# power baseline summary P3
powp = BASE / 'power/gpu/completion.json'
if powp.exists():
    pd = json.loads(powp.read_text())
    facts['gpu_power_completion_keys'] = list(pd.keys())[:20]
(OUT / 'baseline_facts.json').write_text(json.dumps(facts, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: facts[k] for k in ('baseline_manifest_sha256', 'release_status', 'release_gates')}, ensure_ascii=False, indent=1))
print('gpu_p3', {k: facts['gpu_p3'][k] for k in ('records', 'all_pass', 'total_cycles', 'mean_cycles')})
