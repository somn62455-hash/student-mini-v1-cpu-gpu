#!/usr/bin/env python3
"""Bind the generated Vortex ASIC source to the six banked SRAM macros.

This reconstructs the mapped-RTL boundary needed by the RTL simulation flow.
No physical implementation is claimed here: it only produces the Verilog that
instantiates the same logical SRAM wrappers and physical macro blackboxes.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path('/home/soclab/open-soc-ai-labs')
sys.path.insert(0, str(ROOT))
from scripts.enumerate_vortex_sram_variants import enumerate_rams
from scripts.generate_vortex_openram_bindings import generate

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


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', type=Path, required=True, help='generated mini_Vortex/project.v')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--yosys', type=Path, default=Path('/home/soclab/tools/yosys/bin/yosys'))
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / 'original.json'
    yscript = out / 'elaborate.ys'
    yscript.write_text(f'read_verilog -sv {args.project}\nhierarchy -check -top Vortex\nproc\nopt_clean\nwrite_json {json_path}\n')
    with (out / 'elaborate.log').open('w') as log:
        rc = subprocess.call([str(args.yosys), '-Q', '-T', '-s', str(yscript)], stdout=log, stderr=subprocess.STDOUT)
    if rc:
        raise SystemExit(f'yosys elaboration failed rc={rc}; see {out}/elaborate.log')
    payload = json.loads(json_path.read_text())
    rams = enumerate_rams(payload)
    print('logical RAM shapes:')
    for k, v in sorted(rams.items()):
        print(' ', k, v)

    variants = []
    seen = set()

    def add(module, macro_name, dw, depth, wren, physical, count):
        key = (module, macro_name, dw, depth, wren, physical)
        if key in seen:
            return
        seen.add(key)
        variants.append(dict(module=module, macro_name=macro_name, data_width=dw, depth=depth,
                             write_enable_width=wren, physical_macro=physical, instance_count=count,
                             port_topology='1r1w'))

    for (module, dw, depth, wren), count in sorted(rams.items()):
        kind = 'dp' if module == 'VX_dp_ram_asic' else 'sp'
        macro = f'vortex_{kind}_{dw}x{depth}_w{wren}'
        if macro in PHYSICAL_NAMES:
            add(module, macro, dw, depth, wren, True, count)
        elif macro in WIDE:
            add(module, macro, dw, depth, wren, False, count)
        else:
            raise SystemExit(f'unsupported logical RAM shape: {module} {dw}x{depth} w{wren} -> {macro}')
    plan = dict(schema_version=1, profile='gpu-mini-reconstructed', source_verilog=str(args.project.resolve()),
                source_verilog_sha256=sha(args.project), variant_count=len(variants),
                instance_count=sum(item['instance_count'] for item in variants), variants=variants)
    plan_path = out / 'logical-plan.json'
    plan_path.write_text(json.dumps(plan, indent=2, sort_keys=True) + '\n')
    transformed, blackboxes, bindings = generate(plan, args.project.read_text())
    (out / 'project-banked.v').write_text(transformed)
    (out / 'macros-blackboxes.v').write_text(blackboxes)
    (out / 'bindings.sv').write_text(bindings)
    artifacts = {name: sha(out / name) for name in ('project-banked.v', 'macros-blackboxes.v', 'bindings.sv', 'logical-plan.json')}
    completion = dict(status='GPU_BOUNDARY_RECONSTRUCTED', boundary_complete=True, parent=None,
                      source_project=str(args.project.resolve()), artifacts=artifacts,
                      logical_shapes=[dict(module=k[0], data_width=k[1], depth=k[2], write_enable_width=k[3], count=v)
                                      for k, v in sorted(rams.items())],
                      macro_counts={m: sum(1 for x in variants if x['macro_name'] == m and x['physical_macro']) for m in PHYSICAL_NAMES})
    (out / 'completion.json').write_text(json.dumps(completion, indent=2) + '\n')
    print(json.dumps(dict(out=str(out), artifacts=artifacts)))


if __name__ == '__main__':
    main()
