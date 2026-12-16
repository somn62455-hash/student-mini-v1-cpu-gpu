import re, json, hashlib
from pathlib import Path
orig=Path('/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/opt_rtl1000/console.log').read_text(errors='ignore')
dfi_path=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/console.log')
dfi=dfi_path.read_text(errors='ignore')
pat=re.compile(r'STUDENT_CPU ordinal=(\d+) status=(\S+) cycles=0:(\d+) instructions=0:(\d+) ibus_bytes=0:(\d+) dbus_bytes=0:(\d+) dma_bytes=0:(\d+) primitive=(\S+) bits=(\S+) selected=(\S*)')
def parse(t):
    out={}
    for m in pat.finditer(t):
        out[int(m.group(1))]=dict(status=m.group(2),cycles=int(m.group(3)),instr=int(m.group(4)),ibus=int(m.group(5)),dbus=int(m.group(6)),dma=int(m.group(7)),primitive=m.group(8),bits=m.group(9),selected=m.group(10))
    return out
a=parse(orig); b=parse(dfi)
print('records orig',len(a),'dfi',len(b))
missing=sorted(set(a)-set(b)); print('missing',missing[:10])
payload_fields=('status','primitive','bits','selected')
diffs=0; cyc_delta=[]
for i in sorted(set(a)&set(b)):
    if any(a[i][k]!=b[i][k] for k in payload_fields):
        diffs+=1
        if diffs<=3: print('payload diff',i,a[i],b[i])
    cyc_delta.append(b[i]['cycles']-a[i]['cycles'])
print('payload diffs',diffs,'records compared',len(cyc_delta))
print('cycle delta min/max/avg',min(cyc_delta),max(cyc_delta),sum(cyc_delta)/len(cyc_delta))
complete='STUDENT_CPU_COMPLETE count=1000' in dfi
replay=[int(x) for x in re.findall(r'CPU_BOUNDARY_REPLAY_COMPLETE cycles=(\d+)',dfi)]
out=dict(records_orig=len(a),records_dfi=len(b),payload_diffs=diffs,
         payload_fields=list(payload_fields),payload_match=(diffs==0 and len(a)==1000 and len(b)==1000),
         complete=complete,replay_cycles=replay,
         cycle_delta=dict(min=min(cyc_delta),max=max(cyc_delta),mean=sum(cyc_delta)/len(cyc_delta)),
         dfi_console_sha256=hashlib.sha256(dfi.encode()).hexdigest(),
         orig_console_sha256=hashlib.sha256(orig.encode()).hexdigest())
# trace summary if exists
tp=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt')
if tp.exists():
    out['trace_bytes']=tp.stat().st_size; out['trace_sha256']=hashlib.sha256(tp.read_bytes()).hexdigest()
print(json.dumps(out,indent=2))
Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/summary.json').write_text(json.dumps(out,indent=2)+'\n')
