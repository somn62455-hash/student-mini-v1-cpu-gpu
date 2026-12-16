import json, shutil, sys
from pathlib import Path
root = Path(sys.argv[1])
src = Path(sys.argv[2])
dst = Path(sys.argv[3])
dst.mkdir(parents=True, exist_ok=True)
m = json.loads((src/'manifest.json').read_text())
missing = [k for k in m.get('bindings', {}) if not (root/k).is_file()]
m['bindings'] = {k:v for k,v in m.get('bindings', {}).items() if (root/k).is_file()}
m['local_manifest_note'] = 'Bindings filtered to files present in reconstructed workspace; image.bin unchanged; missing=' + ','.join(missing)
(dst/'manifest.json').write_text(json.dumps(m, indent=2)+'\n')
shutil.copy2(src/'image.bin', dst/'image.bin')
print(json.dumps({'dst':str(dst),'missing_bindings':missing,'bindings_kept':len(m['bindings'])}))
