import re, json, hashlib
from pathlib import Path
orig=Path('/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/console.log').read_text(errors='ignore')
dfi_path=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/console.log'); dfi=dfi_path.read_text(errors='ignore')
def kvparse(t):
    out={}
    for line in t.splitlines():
        if not line.startswith('STUDENT_CPU ordinal='): continue
        parts=line.split(); d={}
        for p in parts[1:]:
            if '=' in p:
                k,v=p.split('=',1); d[k]=v
        out[int(d['ordinal'])]=d
    return out
a=kvparse(orig); b=kvparse(dfi)
fields=['status','primitive','bits','selected']
diffs=[]
for i in range(1000):
    if i not in b or any(a[i].get(k)!=b[i].get(k) for k in fields): diffs.append(i)
def cyc(d): return int(d['cycles'].split(':')[1])
deltas=[cyc(b[i])-cyc(a[i]) for i in range(1000)]
tp=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt')
out=dict(status='DFI_BOUNDARY_RTL_PAYLOAD_MATCH' if not diffs else 'DIFF',
         records_orig=len(a),records_dfi=len(b),payload_diffs=len(diffs),payload_fields=fields,
         payload_match=(len(a)==1000 and len(b)==1000 and not diffs),
         complete=('STUDENT_CPU_COMPLETE count=1000' in dfi),
         replay_cycles=[int(x) for x in re.findall(r'CPU_BOUNDARY_REPLAY_COMPLETE cycles=(\d+)',dfi)],
         cycle_delta=dict(min=min(deltas),max=max(deltas),mean=sum(deltas)/len(deltas),total=sum(deltas)),
         dfi_console_sha256=hashlib.sha256(dfi.encode()).hexdigest(),
         orig_console_sha256=hashlib.sha256(orig.encode()).hexdigest(),
         trace_bytes=tp.stat().st_size,trace_sha256=hashlib.sha256(tp.read_bytes()).hexdigest(),
         trace_windows=json.loads(Path('/home/nay/cpup3/work_gate/selected_windows_dfi.json').read_text())['pair_count'])
print(json.dumps(out,indent=2))
Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/summary.json').write_text(json.dumps(out,indent=2)+'\n')
