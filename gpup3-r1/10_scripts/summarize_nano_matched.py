"""Summarize mapped-RTL native Nano batch results (tokens, TTFT, TPOT, E2E)."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path('/home/soclab/gpup3/07_nano_matched_bench')
RES = ROOT / 'results'
TPOT_NOTE = ('Prefill-only variant stops after the first generated token; TTFT = its PERF total cycles '
             '(includes the same kernel launch overhead as the full-session PERF). '
             'TPOT = (full_session_cycles - prefill_cycles) / (token_count - 1), i.e. average decode cycles per token.')

def state_sha(rtl):
    h = hashlib.sha256()
    for s in rtl['hidden']:
        h.update(s.encode()); h.update(b'|')
    h.update(b'L')
    for s in rtl['logits']:
        h.update(s.encode()); h.update(b'|')
    return h.hexdigest()

def load(variant, mode, qid):
    p = RES / f'{variant}_{mode}_{qid}.json'
    return json.loads(p.read_text()) if p.is_file() else None

results = {}
for p in RES.glob('*.json'):
    d = json.loads(p.read_text())
    results[(d['variant'], d['mode'], d['qid'])] = d

qids = sorted({k[2] for k in results if k[0] == 'candidate' and k[1] == 'plain' and k[2] != 'open_sqrt5'})
if not qids:
    # fall back to prefill qids if plain missing
    qids = sorted({k[2] for k in results if k[2] != 'open_sqrt5'})

records = []
for qid in qids:
    bplain = load('baseline', 'plain', qid)
    cplain = load('candidate', 'plain', qid)
    bpre = load('baseline', 'prefill', qid)
    cpre = load('candidate', 'prefill', qid)
    if not (bplain and cplain):
        records.append(dict(qid=qid, complete=False))
        continue
    question = cplain['question']
    tokens = cplain['rtl']['tokens']
    count = len(tokens)
    brtl = bplain['rtl']; crtl = cplain['rtl']
    state_match = state_sha(brtl) == state_sha(crtl)
    rec = dict(qid=qid, question=question, complete=True,
               expected_tokens=bplain['host_golden']['tokens'], expected_text=bplain['host_golden']['text'],
               baseline_tokens=brtl['tokens'], candidate_tokens=crtl['tokens'],
               candidate_text=cplain.get('rtl_text'),
               token_count=count,
               baseline_token_match=bplain['token_match'], candidate_token_match=cplain['token_match'],
               baseline_vs_candidate_states_equal=state_match,
               baseline_hidden_logits_sha256=state_sha(brtl),
               candidate_hidden_logits_sha256=state_sha(crtl),
               baseline_instrs=brtl['instrs'], candidate_instrs=crtl['instrs'],
               baseline_p1=brtl['p1'], baseline_p2=brtl['p2'], baseline_p3=brtl['p3'],
               candidate_p1=crtl['p1'], candidate_p2=crtl['p2'], candidate_p3=crtl['p3'],
               baseline_e2e_cycles=brtl['cycles'], candidate_e2e_cycles=crtl['cycles'],
               e2e_speedup=brtl['cycles'] / crtl['cycles'],
               e2e_change_percent=(brtl['cycles'] / crtl['cycles'] - 1) * 100,
               baseline_plain_transcript_sha256=bplain['transcript_sha256'],
               candidate_plain_transcript_sha256=cplain['transcript_sha256'])
    if bpre and cpre:
        bp = bpre['rtl']; cp = cpre['rtl']
        rec.update(baseline_prefill_cycles=bp['cycles'], candidate_prefill_cycles=cp['cycles'],
                   baseline_ttft_cycles=bp['cycles'], candidate_ttft_cycles=cp['cycles'],
                   baseline_tpot_cycles=(brtl['cycles'] - bp['cycles']) / (count - 1) if count > 1 else None,
                   candidate_tpot_cycles=(crtl['cycles'] - cp['cycles']) / (count - 1) if count > 1 else None,
                   ttft_change_percent=(bp['cycles'] / cp['cycles'] - 1) * 100,
                   baseline_prefill_first_token_match=bpre.get('prefix_match', False),
                   candidate_prefill_first_token_match=cpre.get('prefix_match', False),
                   baseline_prefill_prefix_state_match=(bp['hidden'] == brtl['hidden'][:len(bp['hidden'])] and bp['logits'] == brtl['logits'][:len(bp['logits'])]),
                   candidate_prefill_prefix_state_match=(cp['hidden'] == crtl['hidden'][:len(cp['hidden'])] and cp['logits'] == crtl['logits'][:len(cp['logits'])]),
                   baseline_prefill_transcript_sha256=bpre['transcript_sha256'],
                   candidate_prefill_transcript_sha256=cpre['transcript_sha256'])
        if count > 1:
            rec['tpot_speedup'] = rec['baseline_tpot_cycles'] / rec['candidate_tpot_cycles']
            rec['tpot_change_percent'] = (rec['tpot_speedup'] - 1) * 100
    records.append(rec)

complete = [r for r in records if r.get('complete')]
def gm(xs):
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None

summary = dict(workload='Native NanoChat GPU sessions on matched 57-cycle cut mapped Vortex RTL (mapped physical-core boundary 01_design/boundary_final_cut + OpenRAM behavioural models, mapped clock period 10 ns)',
               source_sha256=dict(
                   baseline_platform_full_cu=(complete[0].get('baseline_plain_transcript_sha256') if False else None)),
               measurement_boundary='Hardware cycles from Vortex MPM PERF line (PERF: instrs=..., cycles=...) on mapped 10 ns GPU RTL; wall-clock seconds are not used as performance evidence.',
               tpot_measurement_note=TPOT_NOTE,
               frozen_questions_total=12, frozen_questions_completed=len(complete),
               records=records)
if complete:
    def tok_all(rs, key):
        return all(r.get(key) for r in rs)
    summary.update(
        all_12_token_exact_baseline=all(r['baseline_token_match'] for r in complete) if len(complete) == 12 else False,
        all_12_token_exact_candidate=all(r['candidate_token_match'] for r in complete) if len(complete) == 12 else False,
        all_12_baseline_vs_candidate_states_equal=all(r['baseline_vs_candidate_states_equal'] for r in complete),
        baseline_total_tokens=sum(r['token_count'] for r in complete),
        candidate_total_tokens=sum(r['token_count'] for r in complete),
        baseline_total_e2e_cycles=sum(r['baseline_e2e_cycles'] for r in complete),
        candidate_total_e2e_cycles=sum(r['candidate_e2e_cycles'] for r in complete),
        e2e_total_ratio=sum(r['baseline_e2e_cycles'] for r in complete) / sum(r['candidate_e2e_cycles'] for r in complete),
        e2e_total_change_percent=(sum(r['baseline_e2e_cycles'] for r in complete) / sum(r['candidate_e2e_cycles'] for r in complete) - 1) * 100,
        e2e_geomean_speedup=gm([r['e2e_speedup'] for r in complete]),
        e2e_min_speedup=min(r['e2e_speedup'] for r in complete),
        e2e_max_speedup=max(r['e2e_speedup'] for r in complete),
        slower_questions=[dict(question=r['question'], change_percent=r['e2e_change_percent']) for r in complete if r['e2e_speedup'] < 1],
        max_slowdown_percent=max([-r['e2e_change_percent'] for r in complete if r['e2e_change_percent'] < 0], default=0.0),
        baseline_mean_e2e_cycles=sum(r['baseline_e2e_cycles'] for r in complete) / len(complete),
        candidate_mean_e2e_cycles=sum(r['candidate_e2e_cycles'] for r in complete) / len(complete),
    )
    pre = [r for r in complete if 'baseline_ttft_cycles' in r]
    if pre:
        summary.update(
            prefill_questions_completed=len(pre),
            baseline_total_ttft_cycles=sum(r['baseline_ttft_cycles'] for r in pre),
            candidate_total_ttft_cycles=sum(r['candidate_ttft_cycles'] for r in pre),
            ttft_total_ratio=sum(r['baseline_ttft_cycles'] for r in pre) / sum(r['candidate_ttft_cycles'] for r in pre),
            ttft_geomean_speedup=gm([r['baseline_ttft_cycles'] / r['candidate_ttft_cycles'] for r in pre]),
            baseline_mean_ttft_cycles=sum(r['baseline_ttft_cycles'] for r in pre) / len(pre),
            candidate_mean_ttft_cycles=sum(r['candidate_ttft_cycles'] for r in pre) / len(pre),
            baseline_total_tpot_cycles=sum(r['baseline_tpot_cycles'] for r in pre),
            candidate_total_tpot_cycles=sum(r['candidate_tpot_cycles'] for r in pre),
            tpot_total_ratio=sum(r['baseline_tpot_cycles'] for r in pre) / sum(r['candidate_tpot_cycles'] for r in pre),
            tpot_geomean_speedup=gm([r['tpot_speedup'] for r in pre]),
            baseline_mean_tpot_cycles=sum(r['baseline_tpot_cycles'] for r in pre) / len(pre),
            candidate_mean_tpot_cycles=sum(r['candidate_tpot_cycles'] for r in pre) / len(pre),
            prefill_token_matches=all(r['baseline_prefill_first_token_match'] and r['candidate_prefill_first_token_match'] for r in pre),
            prefill_prefix_states_match=all(r['baseline_prefill_prefix_state_match'] and r['candidate_prefill_prefix_state_match'] for r in pre),
        )
# open question
op = load('candidate', 'plain', 'open_sqrt5')
if op:
    summary['open_question'] = dict(question=op['question'], platform='candidate GPU RTL',
        tokens=op['rtl']['tokens'], text=op.get('rtl_text'), token_match_host_golden=op['token_match'],
        host_golden_tokens=op['host_golden']['tokens'], host_golden_text=op['host_golden']['text'],
        cycles=op['rtl']['cycles'], instrs=op['rtl']['instrs'],
        transcript_sha256=op['transcript_sha256'],
        note='The frozen tiny model answers the unseen math question with its weather-unknown sentence; it does not fabricate a numeric fact, but it is not a math answer.')
opp = load('candidate', 'prefill', 'open_sqrt5')
if opp and op:
    summary['open_question'].update(prefill_cycles=opp['rtl']['cycles'], prefill_first_token_match=opp.get('prefix_match'))
# source bindings from a result
for (v, m, q), d in results.items():
    if v == 'baseline':
        summary['source_sha256']['baseline_platform_full_cu'] = d['platform_full_sha256']
        summary['baseline_image_example_sha256'] = d['image_sha256']
    if v == 'candidate':
        summary['source_sha256']['candidate_platform_full_cu'] = d['platform_full_sha256']
        summary['candidate_image_example_sha256'] = d['image_sha256']
_bound = json.loads(Path('/home/soclab/gpup3/01_design/boundary_final_cut/completion.json').read_text())
summary['mapped_boundary'] = dict(path='01_design/boundary_final_cut',
    project_banked_sha256=_bound['artifacts']['project-banked.v'],
    completion_sha256=hashlib.sha256(Path('/home/soclab/gpup3/01_design/boundary_final_cut/completion.json').read_bytes()).hexdigest(),
    source_project_sha256=_bound.get('source_project_sha256'), repairs=_bound.get('repairs'))
summary['boundary_note'] = 'Final matched timing-cut boundary (57-cycle sign-cut FDIV/FSQRT + 3-cycle signed33 multiplier + hold-idle RAM wrapper + 3-stage icache). Supersedes the earlier 17-cycle boundary_icache3 Nano timing run; GPU P3/P1/P2 kernels do not exercise FDIV/FSQRT and the old boundary_icache3 GPU records remain valid (see 04_gate/matched_boundary_control.json).'
(ROOT / 'nano_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in summary.items() if k != 'records'}, ensure_ascii=False, indent=1))
for r in records:
    if r.get('complete'):
        print(r['question'], r['token_count'], 'base', r['baseline_e2e_cycles'], 'cand', r['candidate_e2e_cycles'],
              'speedup', round(r['e2e_speedup'], 5), 'tok', r['candidate_token_match'])
    else:
        print(r['qid'], 'INCOMPLETE')
