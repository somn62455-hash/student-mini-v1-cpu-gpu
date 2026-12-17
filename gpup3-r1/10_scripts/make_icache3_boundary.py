import sys, json, hashlib, shutil
from pathlib import Path
ROOT = Path('/home/soclab/open-soc-ai-labs')
sys.path.insert(0, str(ROOT))
from scripts.student_mini_gpu_icache_pipeline import pipeline_icache
src = Path('/home/soclab/gpup3/01_design/boundary')
dst = Path('/home/soclab/gpup3/01_design/boundary_icache3')
dst.mkdir(parents=True, exist_ok=True)
for name in ('project-banked.v', 'macros-blackboxes.v', 'bindings.sv', 'logical-plan.json'):
    if name == 'project-banked.v':
        text = (src / name).read_text()
        out = pipeline_icache(text)
        (dst / name).write_text(out)
        print('pipeline_icache applied; len', len(text), '->', len(out))
    else:
        shutil.copyfile(src / name, dst / name)
comp = json.loads((src / 'completion.json').read_text())
comp['status'] = 'GPU_BOUNDARY_ICACHE3_RECONSTRUCTED'
comp['artifacts'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in dst.iterdir() if p.is_file()}
(dst / 'completion.json').write_text(json.dumps(comp, indent=2) + '\n')
print(comp['artifacts'])
