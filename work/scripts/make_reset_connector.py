import json, hashlib
from pathlib import Path
root = Path('/home/nay/cpup3/opt/sources')
out = root/'build/student-mini/cpu-reset-boundary/d7876559efd0dc09e5dfe9ec5dba3da063eee5bf94e4b7d443b5275e39c21d6a/completion.json'
d = root/'build/student-mini/local-connectors/reset-continuation'
d.mkdir(parents=True, exist_ok=True)
out_sha = hashlib.sha256(out.read_bytes()).hexdigest()
c = {'status': 'RESET_STORAGE_PROJECTION_STAGE_PASS', 'output': str(out), 'output_sha256': out_sha,
     'bindings': {str(out): out_sha}, 'local_connector_note': 'Connector only; reset boundary result is produced by prepare_student_mini_cpu_reset_boundary.py'}
(d/'completion.json').write_text(json.dumps(c, indent=2)+'\n')
print(d)
