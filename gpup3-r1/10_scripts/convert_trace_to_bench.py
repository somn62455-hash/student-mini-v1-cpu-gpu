#!/usr/bin/env python3
"""Populate candidate_plain bench results from matched-boundary traced Nano sessions."""
import json, shutil, sys
from pathlib import Path
sys.path.insert(0, '/home/soclab/gpup3_rebuild')
from run_nano_bench_new import parse_transcript, sha, BASE_REPO, CAND_REPO, OPEN_IMAGE

TRACE = Path('/home/soclab/gpup3/07_nano/gate_sessions_matched')
ROOT = Path('/home/soclab/gpup3/07_nano_matched_bench')
TOKENIZER_PATH = BASE_REPO / 'build/student-mini/native-nano/876398eac822028468e275044f350988a847429d5c3a2f3aed2be1e74ca47572/inputs.json'
ACT = Path('/home/soclab/gpup3_rebuild/build/student-mini/gpu-activity-rtl/7388daa4796694f98664ffdf11a53a4f8f2b3a6f45a0bdc4ff289564b7c1ecb0')

def main():
    tok = json.loads(TOKENIZER_PATH.read_text())['tokenizer']
    reverse = {v:k for k,v in tok['characters'].items()}
    (ROOT/'results').mkdir(parents=True, exist_ok=True)
    (ROOT/'transcripts').mkdir(parents=True, exist_ok=True)
    count = 0
    for d in sorted(TRACE.iterdir()):
        if not d.is_dir() or not (d/'result.json').is_file(): continue
        r = json.loads((d/'result.json').read_text())
        if not r.get('complete'): continue
        text = (d/'transcript.log').read_text(errors='replace')
        parsed = parse_transcript(text)
        if not parsed: raise ValueError('unparseable transcript ' + str(d))
        qid = r['qid']; frozen = r['frozen']
        question = r['question']
        image_dir = Path(r['image_dir'])
        golden = json.loads((image_dir/'host-golden.json').read_text())
        token_match = parsed['tokens'] == golden['tokens']
        text_out = ''.join(reverse.get(t,'[UNK]') for t in parsed['tokens'] if t != 4)
        copy = ROOT/'transcripts'/f'candidate_plain_{qid}.log'
        shutil.copyfile(d/'transcript.log', copy)
        out = dict(complete=True, variant='candidate', mode='plain', qid=qid, question=question, frozen=frozen,
                   image_dir=str(image_dir), image_sha256=r['image_sha256'], host_golden=golden, rtl=parsed, rtl_text=text_out,
                   token_match=token_match, prefix_match=token_match, exit_code=0,
                   transcript_sha256=sha(copy), transcript_path=str(copy),
                   platform_full_sha256=sha(CAND_REPO/'integration/vortex/platform_full.cu'),
                   activity_work=str(ACT), activity_build_sha256=sha(ACT/'build.json'),
                   rtl_library_sha256=sha(ACT/'vortex-build/sw/runtime/libvortex-rtlsim.so'),
                   port_trace_sha256=r.get('port_trace_sha256'), trace_work_seconds=r.get('work_seconds'),
                   source_trace_result=str(d/'result.json'), artifacts={})
        if parsed['tokens'] != golden['tokens'] and frozen:
            raise ValueError('token mismatch in trace ' + qid)
        if not frozen:
            # open host golden has tokens; trace batch checks equality; prefix_match means host golden match
            out['token_match'] = parsed['tokens'] == golden['tokens']
            out['prefix_match'] = out['token_match']
        (ROOT/'results'/f'candidate_plain_{qid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=2)+'\n')
        count += 1
        print(qid, question, parsed['tokens'], parsed['cycles'])
    print('converted', count)
if __name__ == '__main__': main()
