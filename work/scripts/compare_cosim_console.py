import re, json, hashlib
from pathlib import Path
cosim=Path('/home/nay/cpup3/work_gate/opt1000_cosim/console.log').read_text(errors='ignore')
ref=Path('/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/console.log').read_text(errors='ignore')
def lines(t, prefix):
    return [l for l in t.splitlines() if l.startswith(prefix)]
for pref in ('STUDENT_CPU ordinal=','STUDENT_CPU_COMPLETE'):
    a=lines(cosim,pref); b=lines(ref,pref)
    print(pref, len(a), len(b), 'equal', a==b)
    if a!=b:
        for i,(x,y) in enumerate(zip(a,b)):
            if x!=y:
                print(' first diff',i); print(' cosim',x[:200]); print(' ref  ',y[:200]); break
print('cosim complete marker', 'CPU_BOUNDARY_REPLAY_COMPLETE' in cosim, [l for l in cosim.splitlines() if 'CPU_BOUNDARY_REPLAY_COMPLETE' in l])
# save concise summary
recs=re.findall(r'STUDENT_CPU ordinal=(\d+) status=(\S+) cycles=0:(\d+)', cosim)
out=dict(records=len(recs), complete='STUDENT_CPU_COMPLETE count=1000' in cosim,
         records_equal_to_opt1000=lines(cosim,'STUDENT_CPU ordinal=')==lines(ref,'STUDENT_CPU ordinal='),
         cosim_console_sha256=hashlib.sha256(cosim.encode()).hexdigest(),
         trace_sha256=hashlib.sha256(Path('/home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt').read_bytes()).hexdigest(),
         trace_bytes=Path('/home/nay/cpup3/work_gate/opt1000_cosim/port-trace.txt').stat().st_size,
         replay_cycles=[int(x) for x in re.findall(r'CPU_BOUNDARY_REPLAY_COMPLETE cycles=(\d+)', cosim)])
print(json.dumps(out,indent=2))
Path('/home/nay/cpup3/work_gate/opt1000_cosim/summary.json').write_text(json.dumps(out,indent=2)+'\n')
