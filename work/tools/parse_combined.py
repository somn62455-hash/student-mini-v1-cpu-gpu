#!/usr/bin/env python3
import sys, re, json
from pathlib import Path
text = Path(sys.argv[1]).read_text(errors='replace')
def parse64(s):
    a,b = s.split(':'); return (int(a)<<32)|int(b)
out = {}
m = re.search(r'^STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+:\d+) instructions=(\d+:\d+) ibus_bytes=(\d+:\d+) dbus_bytes=(\d+:\d+) dma_bytes=(\d+:\d+)', text, re.M)
if not m: raise SystemExit('native CPU line not found')
out['status']=int(m.group(1)); out['count']=int(m.group(2)); out['cycles']=parse64(m.group(3)); out['instructions']=parse64(m.group(4)); out['ibus_bytes']=parse64(m.group(5)); out['dbus_bytes']=parse64(m.group(6)); out['dma_bytes']=parse64(m.group(7))
out['tokens']=[]; out['elapsed_cycles']=[]
for tm in re.finditer(r'^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) elapsed_cycles=(\d+:\d+) hidden=([\da-f,]+) logits=([\da-f,]+)', text, re.M):
    out['tokens'].append(int(tm.group(2))); out['elapsed_cycles'].append(parse64(tm.group(3)))
for om in re.finditer(r'^STUDENT_NATIVE_OPERATOR op=(\d+) cycles=(\d+:\d+)', text, re.M):
    out[f'op{om.group(1)}_cycles']=parse64(om.group(2))
cm = re.search(r'^STUDENT_NATIVE_CPU_COMPLETE count=(\d+) p1=(\d+) p2=(\d+) p3=(\d+)', text, re.M)
if cm:
    out['complete_count']=int(cm.group(1)); out['p1_calls']=int(cm.group(2)); out['p2_calls']=int(cm.group(3)); out['p3_calls']=int(cm.group(4))
# first token is elapsed_cycles[0]; per-token deltas after first
if out['elapsed_cycles']:
    ec = out['elapsed_cycles']; out['first_token_cycles'] = ec[0]
    out['per_token_cycles_after_first'] = [ec[i]-ec[i-1] for i in range(1,len(ec))]
json.dump(out, open(sys.argv[2],'w'), indent=2)
print(json.dumps(out, indent=1))
