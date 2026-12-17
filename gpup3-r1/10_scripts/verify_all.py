#!/usr/bin/env python3
"""Offline consistency verification of the gpup3-r1 evidence bundle (stdlib only)."""
import hashlib, json, math, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
problems = []
omitted_large = set()
if (ROOT / 'OMITTED_LARGE_FILES.json').exists():
    omitted_large = {row['path'] for row in json.loads((ROOT / 'OMITTED_LARGE_FILES.json').read_text(encoding='utf-8')).get('files', [])}

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def load(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))

def check(cond, msg):
    if not cond:
        problems.append(msg)

# 1. manifest
manifest = ROOT / 'MANIFEST.sha256'
if manifest.exists():
    listed = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        listed[name.strip()] = digest
    for name, digest in listed.items():
        p = ROOT / name
        if not p.exists():
            problems.append('manifest missing file: ' + name)
        elif sha(p) != digest:
            problems.append('manifest digest mismatch: ' + name)
else:
    problems.append('MANIFEST.sha256 missing')

# 2. RTL candidate records
recs = [json.loads(l) for l in (ROOT / '03_rtl/candidate_full/records.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
check(len(recs) == 1000, f'candidate records count {len(recs)} != 1000')
check(all(r['status'] == 'PASS' for r in recs), 'non-PASS candidate records present')
check(sum(r['status'] == 'PASS' for r in recs) == 1000, 'candidate PASS count != 1000')
by_op = defaultdict(list)
for r in recs:
    if r['baseline_cycles'] and r['cycles']:
        by_op[r['operator']].append(r['baseline_cycles'] / r['cycles'])
def gm(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs))
p3 = [r for r in recs if r['operator'] == 'p3']
check(len(p3) == 330, 'P3 records count != 330')
p3_gm = gm([r['baseline_cycles'] / r['cycles'] for r in p3])
all_gm = gm([r['baseline_cycles'] / r['cycles'] for r in recs])
summ = load('03_rtl/candidate_full/summary.json')
check(abs(summ['by_operator']['p3']['geomean_speedup'] - p3_gm) < 1e-12, 'P3 geomean differs from summary.json')
check(abs(summ['all']['geomean_speedup'] - all_gm) < 1e-12, 'all geomean differs from summary.json')
check(all(r['speedup'] > 1 / 1.05 for r in recs), 'a record regressed more than 5%')

# 3. gate replay summary
gs = load('04_gate/gate_replay_summary.json')
for r in gs['records']:
    p = ROOT / '04_gate' / f"replay_{r['label']}" / f"{r['ordinal']:04d}-c0" / 'gatesim.json'
    check(p.exists(), 'missing gatesim.json for ' + str(r))
    if p.exists():
        d = json.loads(p.read_text())
        check(d['mismatched_cycles'] == 0, f"gate mismatch {r['label']} {r['ordinal']}")
        check(d['races'] == 0, f"gate races {r['label']} {r['ordinal']}")
        check(d['checked_cycles'] == r['checked_cycles'], f"gate checked cycles mismatch {r['label']} {r['ordinal']}")
        check(sha(p) == r['gatesim_json_sha256'], f"gate sha mismatch {r['label']} {r['ordinal']}")

# 3b. full P3 gate summary (when present)
p3sum_path = ROOT / '04_gate/p3_gate_full_summary.json'
if p3sum_path.exists():
    p3s = load('04_gate/p3_gate_full_summary.json')
    check(len(p3s.get('records', [])) == 660, 'P3 gate records != 660')
    check(p3s['summary']['baseline']['all_pass'] is True, 'P3 baseline gate not pass')
    check(p3s['summary']['candidate']['all_pass'] is True, 'P3 candidate gate not pass')
    check(p3s['summary']['matched_pairs']['count'] == 330, 'P3 gate pairs != 330')
    check(p3s['summary']['matched_pairs']['all_pass'] is True, 'P3 matched gate pairs not pass')
    for r in p3s.get('records', []):
        p = ROOT / '04_gate' / f"replay_{r['label']}" / f"{r['ordinal']:04d}-c0" / 'gatesim.json'
        check(p.exists(), 'missing P3 full gatesim ' + str(r))
        if p.exists():
            d = json.loads(p.read_text())
            check(d['mismatched_cycles'] == 0 and d['races'] == 0, f"P3 gate mismatch/race {r['label']} {r['ordinal']}")
            check(d['checked_cycles'] == r['checked_cycles'], f"P3 gate cycles mismatch {r['label']} {r['ordinal']}")
            check(sha(p) == r['gatesim_json_sha256'], f"P3 gate sha mismatch {r['label']} {r['ordinal']}")

# 3c. full GPU gate summary (when present)
gpu_sum_path = ROOT / '04_gate/gpu_gate_full_summary.json'
gfull = None
if gpu_sum_path.exists():
    gfull = load('04_gate/gpu_gate_full_summary.json')
    check(len(gfull.get('records', [])) == 2000, 'GPU gate records != 2000')
    check(gfull['summary']['baseline']['records'] == 1000 and gfull['summary']['candidate']['records'] == 1000, 'GPU gate baseline/candidate records != 1000')
    check(gfull['summary']['baseline']['all_pass'] is True, 'GPU baseline gate not pass')
    check(gfull['summary']['candidate']['all_pass'] is True, 'GPU candidate gate not pass')
    check(gfull['summary']['matched_pairs']['count'] == 1000, 'GPU gate matched pairs != 1000')
    check(gfull['summary']['matched_pairs']['all_pass'] is True, 'GPU gate matched pairs not pass')
    for r in gfull.get('records', []):
        p = ROOT / '04_gate' / f"replay_{r['label']}" / f"{r['ordinal']:04d}-c0" / 'gatesim.json'
        check(p.exists(), 'missing GPU full gatesim ' + str(r))
        if p.exists():
            d = json.loads(p.read_text())
            check(d['mismatched_cycles'] == 0 and d['races'] == 0, f"GPU gate mismatch/race {r['label']} {r['ordinal']}")
            check(d['checked_cycles'] == r['checked_cycles'], f"GPU gate cycles mismatch {r['label']} {r['ordinal']}")
            check(sha(p) == r['gatesim_json_sha256'], f"GPU gate sha mismatch {r['label']} {r['ordinal']}")

# 4. power summary
ps5 = load('06_power/power_summary_5seed.json')
ps10 = load('06_power/power_summary_10seed.json') if (ROOT / '06_power/power_summary_10seed.json').exists() else None
for ps in [x for x in (ps5, ps10) if x]:
    for lab in ('baseline', 'candidate'):
        vals = [r['total_mw'] for r in ps['records'] if r['label'] == lab]
        mean = sum(vals) / len(vals)
        check(abs(mean - ps[lab]['mean_total_mw']) < 1e-9, f'power mean mismatch {lab}')
    en = ps['comparison']['energy_percent']
    check(en < -50, f'expected >50% energy reduction, got {en}')
    for r in ps['records']:
        p = ROOT / '06_power' / f"out_{r['label']}_{r['ordinal']}" / 'power.json'
        check(p.exists(), 'missing power.json ' + str(r['ordinal']))
        if p.exists():
            check(sha(p) == r['power_json_sha256'], f"power sha mismatch {r['label']} {r['ordinal']}")

# 5. ablation
abl = load('03_rtl/ablation_summary.json')
for key, folder in [('variant_A_inline_only', 'varA'), ('variant_B_fastpath_noinline', 'varB'), ('candidate_full_inline_plus_fastpath', 'candidate_full')]:
    s = load(f'03_rtl/{folder}/summary.json')
    check(abs(s['by_operator']['p3']['geomean_speedup'] - abl['variants'][key]['geomean_speedup']) < 1e-12, 'ablation geomean mismatch ' + key)

# 5b. mapped-RTL NanoChat sessions (when present)
nano_path = ROOT / '07_nano/nano_summary.json'
if nano_path.exists():
    ns = load('07_nano/nano_summary.json')
    check(ns.get('frozen_questions_completed') == 12, 'Nano frozen questions incomplete')
    check(ns.get('all_12_token_exact_baseline') is True, 'Nano baseline tokens not all exact')
    check(ns.get('all_12_token_exact_candidate') is True, 'Nano candidate tokens not all exact')
    check(ns.get('all_12_baseline_vs_candidate_states_equal') is True, 'Nano baseline/candidate states differ')
    check(ns.get('prefill_token_matches') is True, 'Nano prefill first-token mismatch')
    check(ns.get('prefill_prefix_states_match') is True, 'Nano prefill prefix states mismatch')
    oq = ns.get('open_question') or {}
    check(oq.get('token_match_host_golden') is True, 'Nano open question token mismatch')
    for r in ns.get('records', []):
        if not r.get('complete'):
            continue
        for key in ('baseline_plain_transcript_sha256', 'candidate_plain_transcript_sha256',
                    'baseline_prefill_transcript_sha256', 'candidate_prefill_transcript_sha256'):
            if key in r:
                mode = 'prefill' if 'prefill' in key else 'plain'
                variant = key.split('_')[0]
                tp = ROOT / '07_nano/transcripts' / f"{variant}_{mode}_{r['qid']}.log"
                check(tp.exists(), 'missing Nano transcript ' + tp.name)
                if tp.exists():
                    check(sha(tp) == r[key], 'Nano transcript sha mismatch ' + tp.name)

# 6. physical signoff and baseline verification
sign = load('05_physical_signoff/physical_signoff.json')
check(sign['fullchip_sta']['status'] == 'GPU_FULLCHIP_SIGNOFF_PASS', 'fullchip STA not PASS')
check(sign['fullchip_sta']['setup_wns_ns'] >= 0 and sign['fullchip_sta']['hold_wns_ns'] >= 0, 'negative slack')
check(sign['summary']['drc_total'] == 0 and sign['summary']['antenna_nets_total'] == 0, 'DRC/antenna not zero')
check(sign['summary']['fullchip_signoff_pass'] is True, 'physical summary not pass')
br = load('00_baseline_freeze/verify_release_baseline.json')
check(br.get('problem_count') == 0, 'baseline verify_release had problems')

# 7. matched final-cut boundary, GPU control, and Nano gate reproduction
bfin = load('01_design/boundary_final_cut/completion.json')
check(bfin.get('boundary_complete') is True, 'final cut boundary incomplete')
for name, digest in bfin.get('artifacts', {}).items():
    fp = ROOT / '01_design/boundary_final_cut' / name
    check(fp.exists(), 'final cut boundary artifact missing ' + name)
    if fp.exists():
        check(sha(fp) == digest, 'final cut boundary artifact mismatch ' + name)
ctrl = load('04_gate/matched_boundary_control.json')
for key in ('cycles_identical', 'instructions_identical', 'output_identical', 'port_trace_identical'):
    check(ctrl.get(key) is True, 'matched boundary control failed ' + key)
check(ctrl.get('matched_boundary_project_banked_sha256') == bfin['artifacts'].get('project-banked.v'),
      'matched boundary control sha mismatch')
ng = load('07_nano/nano_gate_summary.json')
check(ng['summary'].get('all_rtl_tokens_match_golden') is True, 'nano matched RTL tokens not all golden')
check(ng['summary'].get('rtl_sessions') == 13 and ng['summary'].get('rtl_sessions_complete') == 13,
      'nano matched RTL sessions incomplete')
check(ng['summary'].get('gate_replay_passed', 0) >= 1, 'nano gate replay not passed')
check(ng['summary'].get('gate_replay_failed') == 0, 'nano gate replay failed')
check(ng['boundary'].get('project_banked_sha256') == bfin['artifacts'].get('project-banked.v'),
      'nano gate boundary sha mismatch')
check(sha(ROOT / '04_gate/engine/gatesim_fast_macrofix') == ng['engine']['sha256'], 'macrofix engine sha mismatch')
check(sha(ROOT / '10_scripts/gatesim_fast_macrofix.cpp') == ng['engine']['source_sha256'], 'macrofix source sha mismatch')
for s in ng['sessions']:
    check(s.get('rtl_complete') is True and s.get('token_match_golden') is True,
          'nano session RTL token check failed ' + str(s.get('qid')))
    for relkey, shakey in (('transcript', 'transcript_sha256'), ('port_trace', 'port_trace_sha256')):
        rel = s.get(relkey)
        if rel:
            fp = ROOT / rel
            if not fp.exists() and rel in omitted_large:
                continue
            check(fp.exists(), 'nano matched file missing ' + rel)
            if fp.exists():
                check(sha(fp) == s.get(shakey), 'nano matched file sha mismatch ' + rel)
    gr = s.get('gate_replay')
    if gr:
        check(gr.get('status') == 'PASS', 'nano gate status not pass ' + str(s.get('qid')))
        check(gr.get('checked_cycles', 0) > 0 and gr.get('mismatched_cycles') == 0 and gr.get('races') == 0,
              'nano gate counters fail ' + str(s.get('qid')))
        gp = ROOT / gr['gatesim_json']
        check(gp.exists(), 'missing nano gatesim.json ' + str(s.get('qid')))
        if gp.exists():
            gd = json.loads(gp.read_text())
            check(gd.get('mismatched_cycles') == 0 and gd.get('races') == 0, 'nano gatesim counters fail ' + str(s.get('qid')))
            check(sha(gp) == gr.get('gatesim_json_sha256'), 'nano gatesim sha mismatch ' + str(s.get('qid')))
if nano_path.exists():
    ns2 = load('07_nano/nano_summary.json')
    check((ns2.get('mapped_boundary') or {}).get('project_banked_sha256') == bfin['artifacts'].get('project-banked.v'),
          'nano summary boundary sha mismatch')
check((ROOT / '07_nano/legacy_17cycle_boundary/nano_summary.json').exists(), 'legacy 17cycle nano summary missing')

print(json.dumps(dict(status='PASS' if not problems else 'FAIL', problem_count=len(problems), problems=problems[:30],
                      rtl_records=len(recs), p3_geomean=p3_gm, all_geomean=all_gm,
                      gate_records=len(gs['records']),
                      gpu_gate_records=(len(gfull['records']) if gfull else None),
                      gpu_gate_matched_pairs=(gfull['summary']['matched_pairs']['count'] if gfull else None),
                      ablation={k: abl['variants'][k]['geomean_speedup'] for k in abl['variants']}),
                 ensure_ascii=False, indent=1))
sys.exit(0 if not problems else 1)
