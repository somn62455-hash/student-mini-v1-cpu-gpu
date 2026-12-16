#!/usr/bin/env python3
"""Parse a STUDENT_CPU transcript, check bit-exactness, summarize cycles."""
import argparse, json, math, re, statistics
from pathlib import Path
PATTERN=re.compile(r'^STUDENT_CPU ordinal=(\d+) status=(\d+) cycles=(\d+):(\d+) instructions=(\d+):(\d+) ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+) dma_bytes=(\d+):(\d+) primitive=(-?\d+) bits=([\da-f,]*) selected=([\d,]*)$')
STATUS={0:'OK',1:'BAD_DESCRIPTOR',2:'BAD_LENGTH',3:'BAD_PAGE',4:'NUMERIC_ERROR',5:'BUS_ERROR',6:'UNSUPPORTED_BUS_INJECTION'}

def parse(text, count):
    rows={}
    for line in text.splitlines():
        line=line.strip()
        if not line.startswith('STUDENT_CPU '): continue
        m=PATTERN.fullmatch(line)
        if not m: raise ValueError('malformed: '+line[:100])
        g=m.groups(); o=int(g[0])
        row=dict(ordinal=o,status=STATUS[int(g[1])],cycles=(int(g[2])<<32)|int(g[3]),instructions=(int(g[4])<<32)|int(g[5]),
                 ibus_bytes=(int(g[6])<<32)|int(g[7]),dbus_bytes=(int(g[8])<<32)|int(g[9]),dma_bytes=(int(g[10])<<32)|int(g[11]),
                 primitive=int(g[12]),bits=[int(x,16) for x in g[13].split(',') if x],selected=[int(x) for x in g[14].split(',') if x])
        if o in rows: raise ValueError('duplicate ordinal')
        rows[o]=row
    if set(rows)!=set(range(count)): raise ValueError(f'incomplete transcript {len(rows)}/{count}')
    return [rows[i] for i in range(count)]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('console'); ap.add_argument('vectors'); ap.add_argument('--json', required=True); ap.add_argument('--count',type=int,default=1000)
    ap.add_argument('--baseline-json')
    a=ap.parse_args()
    vec=[json.loads(l) for l in open(a.vectors,encoding='utf-8') if l.strip()][:a.count]
    obs=parse(Path(a.console).read_text(errors='replace'),len(vec))
    bad=[]; status_bad=[]
    for i,(g,o) in enumerate(zip(vec,obs)):
        exp=g['golden']; op=g['case']['operator']
        if o['status']!=exp['expected_status'] and not (o['status']=='UNSUPPORTED_BUS_INJECTION' and exp['expected_status']=='BUS_ERROR'):
            status_bad.append((i,g['case']['id'],g['seed'],o['status'],exp['expected_status']))
        if exp['expected_status']=='OK':
            if o['bits'][:len(exp['output_bits'])]!=exp['output_bits']:
                bad.append((i,g['case']['id'],g['seed'],'bits'))
            if op=='p1':
                sel=[x for ids in exp['selected_token_ids'] for x in ids]
                if o['selected']!=sel: bad.append((i,g['case']['id'],g['seed'],'selected'))
            if 'primitive_witness_result' in exp and o['primitive']!=exp['primitive_witness_result']:
                bad.append((i,g['case']['id'],g['seed'],'primitive'))
    per_op={}
    for op in ('p1','p2','p3'):
        vals=[o for g,o in zip(vec,obs) if g['case']['operator']==op]
        per_op[op]=dict(records=len(vals),mean_cycles=statistics.fmean(x['cycles'] for x in vals),mean_instructions=statistics.fmean(x['instructions'] for x in vals),
                        min_cycles=min(x['cycles'] for x in vals),max_cycles=max(x['cycles'] for x in vals),
                        mean_ibus=statistics.fmean(x['ibus_bytes'] for x in vals),mean_dbus=statistics.fmean(x['dbus_bytes'] for x in vals),
                        mean_cache=statistics.fmean(x['ibus_bytes']+x['dbus_bytes'] for x in vals))
    cases={}
    for g,o in zip(vec,obs):
        cases.setdefault(g['case']['id'],[]).append(o)
    case_stats={cid:dict(records=len(v),mean_cycles=statistics.fmean(x['cycles'] for x in v),min_cycles=min(x['cycles'] for x in v),max_cycles=max(x['cycles'] for x in v)) for cid,v in cases.items()}
    summary=dict(records=len(vec),bit_mismatches=len(bad),status_mismatches=len(status_bad),per_op=per_op,cases=case_stats,first_mismatches=bad[:10],status_mismatches_detail=status_bad[:10])
    if a.baseline_json:
        base=json.load(open(a.baseline_json))
        base_cases=base['cases']
        ratios=[]
        for cid,v in case_stats.items():
            ratios.append(base_cases[cid]['mean_cycles']/v['mean_cycles'])
        summary['geomean_case_speedup']=math.exp(sum(math.log(r) for r in ratios)/len(ratios))
        summary['slower_cases']=[dict(case_id=cid,ratio=base_cases[cid]['mean_cycles']/v['mean_cycles'],base=base_cases[cid]['mean_cycles'],new=v['mean_cycles']) for cid,v in case_stats.items() if base_cases[cid]['mean_cycles']/v['mean_cycles']<0.95]
    Path(a.json).write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ('records','bit_mismatches','status_mismatches','per_op')},indent=1))
    if summary['bit_mismatches'] or summary['status_mismatches']:
        print('mismatch examples', summary['first_mismatches'][:3], summary['status_mismatches_detail'][:3])
    raise SystemExit(1 if (bad or status_bad) else 0)

if __name__=='__main__': main()
