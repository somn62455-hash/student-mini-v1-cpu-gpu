"""Prepare a native Nano Vortex project for mapped-RTL replay on baseline or candidate source.

This mirrors scripts/prepare_student_mini_native_gpu.py without importing the
package's missing optional model modules, and reuses the already-built mapped
RTL Vortex runtime from the bound GPU activity work directory.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path


TENSORS = ['embedding', 'lm_head', 'final_norm', 'attention_norm', 'moe_norm',
           'attention_q_nope', 'attention_q_pe', 'attention_index_q', 'attention_ckv',
           'attention_kpe', 'attention_index_k', 'attention_out', 'router', 'gate', 'up',
           'down', 'shared_gate', 'shared_up', 'shared_down']


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('seam count != 1: ' + old[:80])
    return text.replace(old, new)


def project(header, body, instrument=False, prefill_only=False):
    header = re.sub(r'^int (mini_native_)', r'__device__ int \1', header, flags=re.M)
    body = re.sub(r'^#include .*\n', '', body, flags=re.M)
    body = re.sub(r'^static ', '__device__ static ', body, flags=re.M)
    body = re.sub(r'^int (mini_native_)', r'__device__ int \1', body, flags=re.M)
    body = replace_once(body, 'n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n', 'gpu_signed_magnitude_i64(n)')
    body = replace_once(body, 'memset(result,0,sizeof(*result));',
                        'for(unsigned i=0;i<sizeof(*result);++i)((uint8_t *)result)[i]=0;')
    body = replace_once(body, 'if(backend && (!backend->attention || !backend->expert)) return -1;',
                        'if(backend) return -1; // This device projection has static scalar dispatch only.')
    body = replace_once(body, 'mini_attention_fn attention=backend ? backend->attention : mini_native_scalar_attention;', '')
    body = replace_once(body, 'mini_expert_fn expert_fn=backend ? backend->expert : mini_native_scalar_expert;', '')
    body = replace_once(body, 'void *user=backend ? backend->user : 0;', 'void *user=0;')
    body = replace_once(body, 'if(attention(user,', 'if(mini_native_scalar_attention(user,')
    body = replace_once(body, 'if(expert_fn(user,expert,', 'if(mini_native_scalar_expert(user,expert,')
    body = replace_once(body, '|| expert_fn(user,2,', '|| mini_native_scalar_expert(user,2,')
    body = replace_once(body, 'if(backend && backend->step_complete) backend->step_complete(user,step,best);', '')
    if instrument:
        # Observation-only timestamps: read the hardware cycle CSR at loop start
        # and after each generated token, without changing any arithmetic.
        body = replace_once(body,
            '    unsigned length=0;\n    for(unsigned step=0;step<12;++step) {',
            '    uint64_t __t0 = NANO_OBS_CYCLES();\n    unsigned length=0;\n    for(unsigned step=0;step<12;++step) {')
        body = replace_once(body,
            '        result->tokens[result->count++]=best;\n',
            '        result->tokens[result->count++]=best;\n'
            '        result->token_cycles[step]=NANO_OBS_CYCLES()-__t0;\n')
    if prefill_only:
        # Observation-only split measurement: stop after the first generated token.
        body = replace_once(body,
            '    for(unsigned step=0;step<12;++step) {',
            '    for(unsigned step=0;step<1;++step) { // observation-only prefill timing variant')
    return header + '\n' + body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--activity-work', type=Path, required=True)
    ap.add_argument('--image-dir', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--instrument', action='store_true')
    ap.add_argument('--prefill-only', action='store_true')
    args = ap.parse_args()
    repo = args.repo.resolve()
    aw = args.activity_work.resolve()
    image_dir = args.image_dir.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((image_dir / 'manifest.json').read_text())
    if sha(image_dir / 'image.bin') != manifest['image_sha256']:
        raise ValueError('image sha mismatch')
    header_text = (repo / 'software/include/student_mini_native_nano.h').read_text()
    body_text = (repo / 'software/student_mini_native_nano.c').read_text()
    if args.instrument:
        # Add an observation-only timestamp array at the end of the result record.
        header_text = replace_once(header_text,
            '    mini_native_workspace workspace;\n} mini_native_result;',
            '    mini_native_workspace workspace;\n    uint64_t token_cycles[12];\n} mini_native_result;')
        header_text = replace_once(header_text,
            '#include <stdint.h>',
            '#include <stdint.h>\n'
            '#if defined(__riscv_xlen)\n'
            '#include "vx_intrinsics.h"\n'
            '#define NANO_OBS_CYCLES() vx_rdcycle_sync()\n'
            '#else\n'
            '#define NANO_OBS_CYCLES() 0ULL\n'
            '#endif')
        # The host include prints an extra observation-only line when instrumented.
        host = (repo / 'integration/vortex/student_mini_native_host.inc').read_text()
        host = replace_once(host,
            '    printf("STUDENT_NATIVE_GPU_COMPLETE count=%u p1=%u p2=%u p3=%u\\n",result->count,result->p1_calls,result->p2_calls,result->p3_calls);',
            '    printf("STUDENT_NATIVE_GPU_COMPLETE count=%u p1=%u p2=%u p3=%u\\n",result->count,result->p1_calls,result->p2_calls,result->p3_calls);\n'
            '    for(unsigned step=0;step<result->count;++step) printf("STUDENT_NATIVE_CYCLES step=%u cumulative_cycles=%llu\\n",step,(unsigned long long)result->token_cycles[step]);')
    else:
        host = (repo / 'integration/vortex/student_mini_native_host.inc').read_text()
    prefix = (repo / 'integration/vortex/platform_full.cu').read_text().split('#include "../../software/include/platform_case_runtime.h"')[0]
    prefix = prefix.replace('../../software/include/numeric_luts.h', str(repo / 'software/include/numeric_luts.h'))
    device = project(header_text, body_text, args.instrument, args.prefill_only)
    assigns = []
    for i, name in enumerate(TENSORS):
        assigns.append(f'model.weight[{i}]=(const int8_t *)(image+{manifest["segments"]["weight."+name]["offset"]}); model.scale[{i}]=scales[{manifest["scale_index"][name]}];')
    host = replace_once(host, '// __NATIVE_MODEL_BINDINGS__', '\n    '.join(assigns))
    image_header = (image_dir / 'student_mini_native_image.h').read_text()
    (out / 'native_nano.cu').write_text(prefix + '\n' + device + '\n' + image_header +
        f'\n#define COURSE_NATIVE_IMAGE_BYTES {manifest["size_bytes"]}\n' + host)
    (out / 'device_compat.cc').write_bytes((repo / 'integration/vortex/device_compat.cc').read_bytes())
    (out / 'common.h').write_text('// Input-only native model, no expected answer.\n')
    mk = (aw / 'Makefile').read_text()
    mk = re.sub(r'^VORTEX_BUILD := .*$', 'VORTEX_BUILD := ' + str(aw / 'vortex-build'), mk, flags=re.M)
    mk = replace_once(mk, 'PROJECT := student_mini', 'PROJECT := native_nano')
    mk = replace_once(mk, 'SRCS := $(CURDIR)/student_mini.cu', 'SRCS := $(CURDIR)/native_nano.cu')
    if args.instrument:
        mk = replace_once(mk, 'HIPCC_FLAGS += -O2',
            f'HIPCC_FLAGS += -I{aw}/source/sw/kernel/include -I{aw}/vortex-build/sw -O2')
    (out / 'Makefile').write_text(mk)
    plan = dict(repo=str(repo), activity_work=str(aw), image_dir=str(image_dir),
                instrument=args.instrument, prefill_only=args.prefill_only,
                bindings={str(p): sha(p) for p in (
                    repo / 'integration/vortex/platform_full.cu', repo / 'software/student_mini_native_nano.c',
                    repo / 'software/include/student_mini_native_nano.h', repo / 'integration/vortex/student_mini_native_host.inc',
                    image_dir / 'manifest.json', image_dir / 'image.bin',
                    aw / 'run-command.sh', aw / 'vortex-build/sw/runtime/libvortex-rtlsim.so')},
                artifacts={p.name: sha(p) for p in out.iterdir() if p.is_file()})
    (out / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    print(json.dumps(dict(out=str(out), instrument=args.instrument, artifacts=plan['artifacts'])))


if __name__ == '__main__':
    main()
