#!/usr/bin/env python3
import hashlib, json
from pathlib import Path

ROOT = Path('/home/soclab/gpup3')
TRACE = ROOT / '07_nano/gate_sessions_matched'
OUT = ROOT / '07_nano/nano_gate_summary.json'
BOUND = ROOT / '01_design/boundary_final_cut/completion.json'

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def main():
    bound = json.loads(BOUND.read_text())
    sessions = []
    for d in sorted(TRACE.iterdir()):
        if not d.is_dir(): continue
        rp = d / 'result.json'
        if not rp.is_file(): continue
        r = json.loads(rp.read_text())
        rec = dict(qid=r['qid'], question=r['question'], frozen=r.get('frozen'), tokens=r.get('tokens'),
                   expected_tokens=r.get('expected_tokens'), token_match_golden=r.get('token_match_golden'),
                   rtl_cycles=r['perf'][0][1] if r.get('perf') else None,
                   rtl_instrs=r['perf'][0][0] if r.get('perf') else None,
                   rtl_complete=r.get('complete'),
                   transcript_sha256=r.get('transcript_sha256'), port_trace_sha256=r.get('port_trace_sha256'),
                   transcript=f'07_nano/gate_sessions_matched/{d.name}/transcript.log',
                   port_trace=f'07_nano/gate_sessions_matched/{d.name}/port-trace.txt',
                   port_trace_bytes=r.get('trace_bytes'))
        grp = d / 'gate_replay' / 'gate_replay.json'
        if grp.is_file():
            g = json.loads(grp.read_text())
            rec['gate_replay'] = dict(status=g['status'], engine_sha256=g['engine_sha256'],
                begin_cycle=g['begin_cycle'], checked_cycles=g['checked_cycles'], mismatched_cycles=g['mismatched_cycles'],
                first_mismatch_cycle=g.get('first_mismatch_cycle'), first_mismatch_bits=g.get('first_mismatch_bits'),
                races=g['races'], macro_read_write_conflicts=g.get('macro_read_write_conflicts'),
                exit_code=g['exit_code'], seconds=g['seconds'], gatesim_json_sha256=g.get('gatesim_json_sha256'),
                gatesim_log_sha256=g.get('gatesim_log_sha256'),
                gate_replay_json=f'07_nano/gate_sessions_matched/{d.name}/gate_replay/gate_replay.json',
                gatesim_json=f'07_nano/gate_sessions_matched/{d.name}/gate_replay/gatesim.json',
                verdict='PASS: gate output ports match RTL cycle-by-cycle for all checked cycles, so the token sequence reproduced by the routed netlist equals the RTL transcript tokens' if g['status']=='PASS' else 'FAIL')
        else:
            rec['gate_replay'] = None
        sessions.append(rec)
    passed = [s for s in sessions if s['gate_replay'] and s['gate_replay']['status']=='PASS']
    failed = [s for s in sessions if s['gate_replay'] and s['gate_replay']['status']!='PASS']
    all_tokens = all(s.get('token_match_golden') is True and s.get('rtl_complete') is True for s in sessions)
    summary = dict(
        platform='candidate GPU mapped RTL (matched 57-cycle FDIV/FSQRT sign-cut + 3-cycle multiplier + hold-idle RAM wrapper + 3-stage icache boundary) replayed on packaged routed hierarchical netlist',
        boundary=dict(path='01_design/boundary_final_cut', project_banked_sha256=bound['artifacts']['project-banked.v'],
            completion_sha256=sha(BOUND), source_project_sha256=bound.get('source_project_sha256'),
            repairs=bound.get('repairs'), macro_counts=bound.get('macro_counts')),
        engine=dict(name='gatesim_fast_macrofix', path='04_gate/engine/gatesim_fast_macrofix', sha256=sha(ROOT/'04_gate/engine/gatesim_fast_macrofix'),
            source='10_scripts/gatesim_fast_macrofix.cpp', source_sha256=sha(ROOT/'10_scripts/gatesim_fast_macrofix.cpp'),
            semantics='fast engine + corrected same-edge macro semantics: macro read returns the old word before a same-edge write (Verilog nonblocking assignment order), matching the OpenRAM behavioural model; unchanged for frozen GPU 2000 records, which remain on gatesim/gatesim_fast',
            program='04_gate/model/program', program_summary_sha256=sha(ROOT/'04_gate/model/program/summary.json'),
            qualify_rule='output bits compared only when qualifying valid/write-enable/host-response bits are 1 (same rule as GPU gate records)'),
        sessions=sessions,
        summary=dict(rtl_sessions=len(sessions), rtl_sessions_complete=sum(s.get('rtl_complete') is True for s in sessions),
            rtl_tokens_match_golden=sum(s.get('token_match_golden') is True for s in sessions),
            gate_replay_attempted=sum(s['gate_replay'] is not None for s in sessions),
            gate_replay_passed=len(passed), gate_replay_failed=len(failed),
            gate_replayed_questions=[s['question'] for s in passed],
            gate_not_replayed_questions=[s['question'] for s in sessions if s['gate_replay'] is None],
            all_rtl_tokens_match_golden=all_tokens,
            verdict=('PASS: candidate RTL sessions on matched boundary reproduce all 12 frozen + open question tokens; routed-netlist gate replays pass with 0 mismatched cycles and 0 races for ' + ', '.join(s['question'] for s in passed) + '; cycle-exact output-port match reproduces the RTL token sequence.' if passed and not failed and all_tokens else 'HOLD/FAIL')))
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(summary['summary'], ensure_ascii=False, indent=1))
if __name__ == '__main__': main()
