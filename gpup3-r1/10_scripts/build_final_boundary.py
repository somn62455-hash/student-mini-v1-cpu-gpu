#!/usr/bin/env python3
import hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path('/home/soclab/gpup3_rebuild')
sys.path.insert(0, str(ROOT))
from scripts.student_mini import sha
from scripts.student_mini_gpu_sign_cut import project as sign_project
from scripts.student_mini_gpu_multiplier_overlay import CONFIGS, create_overlay, checked_config
from scripts.student_mini_gpu_binding_cuts import hold_idle_read_output
from scripts.student_mini_gpu_icache_pipeline import pipeline_icache
from scripts.enumerate_vortex_sram_variants import enumerate_rams
from scripts.generate_vortex_openram_bindings import generate

VENDOR = Path('/mnt/d/open-soc-ai-labs-vortex')
TOOLS = Path('/mnt/d/open-soc-ai-labs-vortex-tools')
WORK = ROOT / 'out/final_rtl_boundary'

def run(cmd, log, cwd=None, env=None, timeout=1800):
    print('RUN', ' '.join(map(str, cmd)), flush=True)
    with open(log, 'w') as f:
        rc = subprocess.call(list(map(str, cmd)), cwd=str(cwd or ROOT), env=env, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
    if rc:
        raise SystemExit(f'command failed rc={rc}; log={log}')
    return rc

def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    work = WORK
    work.mkdir(parents=True)
    # 1. sign-cut 57 source
    original = (VENDOR / 'hw/rtl/fpu/VX_fdivsqrt_unit.sv').read_text()
    cut = sign_project(original)
    if cut.count('module VX_fdivsqrt_step_cut import') != 1:
        raise ValueError('sign cut module marker missing')
    (work / 'VX_fdivsqrt_step_cut.sv').write_text(cut)
    overlay = work / 'overlay'
    derived = create_overlay(VENDOR, overlay, cut)
    (work / 'source-derivation.json').write_text(json.dumps({'vendor': str(VENDOR), 'configs': CONFIGS, 'derived': derived}, indent=2) + '\n')
    env = dict(os.environ, CUDA_VISIBLE_DEVICES='', HIP_VISIBLE_DEVICES='', MAKEFLAGS='-j2', THREADS='2')
    env['PATH'] = str(TOOLS / 'verilator/bin') + ':' + env.get('PATH', '')
    build = work / 'vortex-build'
    build.mkdir()
    run([overlay / 'configure', '--xlen=32', '--tooldir=' + str(TOOLS), '--osversion=ubuntu/focal', '--prefix=' + str(work / 'install')], work / 'configure.log', cwd=build, env=env, timeout=300)
    if str(overlay) not in (build / 'config.mk').read_text():
        raise ValueError('private overlay source was not selected')
    resolved = {}
    for label, flags in [('sim', '-DSIMULATION -DSV_DPI'), ('asic', '-DSYNTHESIS -DASIC')]:
        text = subprocess.check_output([sys.executable, str(overlay / 'ci/gen_config.py'), '--config', str(overlay / 'VX_config.toml'),
            '--format', 'cpp', '--resolved', '--cflags=' + CONFIGS + ' -DVX_CFG_XLEN=32 ' + flags], text=True, timeout=60)
        (work / (label + '-resolved.h')).write_text(text)
        resolved[label] = checked_config(text)
    keys = [k for k in resolved['sim'] if k.startswith(('VX_CFG_F','VX_CFG_NUM_','VX_CFG_ICACHE_','VX_CFG_DCACHE_'))]
    if any(resolved['sim'][k] != resolved['asic'].get(k) for k in keys):
        raise ValueError('simulation/ASIC configuration disagrees')
    run(['make', '-j2', '-C', str(build / 'hw/syn/yosys'), 'gen-sources', 'PERF=1', 'CONFIGS=' + CONFIGS,
         'PREFIX=' + str(work / 'mini'), 'SV2V=' + str(TOOLS / 'sv2v/bin/sv2v'),
         'VERILATOR=' + str(TOOLS / 'verilator/bin/verilator')], work / 'generate.log', cwd=work, env=env, timeout=1200)
    project = work / 'mini_Vortex/project.v'
    if not project.is_file() or project.stat().st_size == 0:
        raise ValueError('generated project.v missing')
    print('project.v', project.stat().st_size, sha(project), flush=True)
    # 2. elaborate with yosys to map SRAM
    mapdir = work / 'mapped'
    mapdir.mkdir()
    yosys = Path('/home/soclab/tools/yosys/bin/yosys')
    mys = mapdir / 'elaborate.ys'
    mys.write_text(f'read_verilog -sv {project}\nhierarchy -check -top Vortex\nproc\nopt_clean\nwrite_json {mapdir}/original.json\n')
    run([yosys, '-Q', '-T', '-s', str(mys)], mapdir / 'elaborate.log', cwd=work, env=env, timeout=900)
    payload = json.loads((mapdir / 'original.json').read_text())
    rams = enumerate_rams(payload)
    print('logical RAM shapes:', sorted(rams.items()), flush=True)
    PHYSICAL = [
        ('VX_sp_ram_asic', 'vortex_sp_32x1024_w4', 32, 1024, 4),
        ('VX_sp_ram_asic', 'vortex_sp_32x256_w1', 32, 256, 1),
        ('VX_sp_ram_asic', 'vortex_sp_32x512_w4', 32, 512, 4),
        ('VX_dp_ram_asic', 'vortex_dp_80x64_w4', 80, 64, 4),
        ('VX_sp_ram_asic', 'vortex_sp_64x128_w8', 64, 128, 8),
        ('VX_sp_ram_asic', 'vortex_sp_128x128_w16', 128, 128, 16),
    ]
    PHYSICAL_NAMES = {m[1] for m in PHYSICAL}
    WIDE = {'vortex_dp_256x64_w32', 'vortex_sp_512x64_w64', 'vortex_sp_512x128_w64'}
    variants = []
    seen = set()
    def add(module, macro_name, dw, depth, wren, physical, count):
        key = (module, macro_name, dw, depth, wren, physical)
        if key in seen: return
        seen.add(key)
        variants.append(dict(module=module, macro_name=macro_name, data_width=dw, depth=depth, write_enable_width=wren,
                             physical_macro=physical, instance_count=count, port_topology='1r1w'))
    for (module, dw, depth, wren), count in sorted(rams.items()):
        kind = 'dp' if module == 'VX_dp_ram_asic' else 'sp'
        macro = f'vortex_{kind}_{dw}x{depth}_w{wren}'
        if macro in PHYSICAL_NAMES:
            add(module, macro, dw, depth, wren, True, count)
        elif macro in WIDE:
            add(module, macro, dw, depth, wren, False, count)
        else:
            raise SystemExit(f'unsupported logical RAM shape: {module} {dw}x{depth} w{wren} -> {macro}')
    plan = dict(schema_version=1, profile='gpu-mini-reconstructed-final-cut', source_verilog=str(project.resolve()),
                source_verilog_sha256=sha(project), variant_count=len(variants),
                instance_count=sum(item['instance_count'] for item in variants), variants=variants)
    (mapdir / 'logical-plan.json').write_text(json.dumps(plan, indent=2, sort_keys=True) + '\n')
    transformed, blackboxes, bindings = generate(plan, project.read_text())
    # 3. apply physical-chain repairs
    repaired = hold_idle_read_output(transformed)
    if 'read_live_q' not in repaired or 'held_data_q' not in repaired:
        raise ValueError('hold_idle repair missing')
    final_text = pipeline_icache(repaired)
    if 'localparam _param_' not in final_text:
        raise ValueError('icache pipeline unexpected text')
    out = work / 'final'
    out.mkdir()
    (out / 'project-banked.v').write_text(final_text)
    (out / 'macros-blackboxes.v').write_text(blackboxes)
    (out / 'bindings.sv').write_text(bindings)
    (out / 'logical-plan.json').write_text((mapdir / 'logical-plan.json').read_text())
    completion = dict(status='GPU_FINAL_CUT_BOUNDARY_RECONSTRUCTED', boundary_complete=True,
        source_project=str(project.resolve()), source_project_sha256=sha(project),
        artifacts={n: sha(out / n) for n in ('project-banked.v','macros-blackboxes.v','bindings.sv','logical-plan.json')},
        logical_shapes=[dict(module=k[0], data_width=k[1], depth=k[2], write_enable_width=k[3], count=v) for k,v in sorted(rams.items())],
        macro_counts={m: sum(1 for x in variants if x['macro_name'] == m and x['physical_macro']) for m in PHYSICAL_NAMES},
        source_sha256={'vx_fdivsqrt_unit': sha(VENDOR/'hw/rtl/fpu/VX_fdivsqrt_unit.sv'),
                       'vx_multiplier': sha(VENDOR/'hw/rtl/libs/VX_multiplier.sv'),
                       'gpu_signed33_mul3': sha(ROOT/'integration/student-mini/gpu_signed33_mul3.sv')},
        repairs=['sign_cut_57_cycle_fdivsqrt','multiplier_cut_signed33_mul3','hold_idle_read_output','icache_pipeline_3_stage'])
    (out / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
    print('FINAL', json.dumps(completion, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
