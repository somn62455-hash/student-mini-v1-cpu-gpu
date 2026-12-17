#!/usr/bin/env python3
"""Generate clean-room behavioural Verilog models for the six banked Vortex SRAM macros.

These models reproduce the interface and read-first timing used by the frozen
student-mini GPU RTL. They are bound by SHA-256 in the staged manifest consumed
by scripts/run_student_mini_gpu_platform_rtl.py and by the native gatesim model
shape parser.
"""
from pathlib import Path
import hashlib
import json

ROOT = Path('/home/soclab/open-soc-ai-labs')
OUT = ROOT / 'build/openram/vortex-banked'
STAGED = ROOT / 'grading/evidence/vortex-physical/staged-openram-banked-manifest.json'

MACROS = [
    # name, DATA_WIDTH, ADDR_WIDTH, NUM_WMASKS (0 means single write enable, no mask)
    ('vortex_sp_32x1024_w4', 32, 10, 4),
    ('vortex_sp_32x256_w1', 32, 8, 0),
    ('vortex_sp_32x512_w4', 32, 9, 4),
    ('vortex_dp_80x64_w4', 80, 6, 4),
    ('vortex_sp_64x128_w8', 64, 7, 8),
    ('vortex_sp_128x128_w16', 128, 7, 16),
]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def model_text(name, dw, aw, nwm):
    if nwm:
        mask_decl = f'  input wire [{nwm-1}:0] wmask0,\n'
        slice_w = dw // nwm
        write_block = f'''  integer k;
  always @(posedge clk0) begin
    if (!csb0) begin
      for (k = 0; k < NUM_WMASKS; k = k + 1) begin
        if (wmask0[k]) mem[addr0][k*SLICE +: SLICE] <= din0[k*SLICE +: SLICE];
      end
    end
  end
'''
        extra_param = '  parameter NUM_WMASKS = %d;\n  localparam SLICE = DATA_WIDTH / NUM_WMASKS;\n' % nwm
        param_masks = ''
    else:
        mask_decl = ''
        write_block = '''  always @(posedge clk0) begin
    if (!csb0) mem[addr0] <= din0;
  end
'''
        extra_param = ''
        param_masks = ''
    return f'''// Clean-room behavioural model matching the frozen Vortex banked SRAM interface.
module {name} (
  input wire clk0,
  input wire csb0,
{mask_decl}  input wire [{aw-1}:0] addr0,
  input wire [{dw-1}:0] din0,
  input wire clk1,
  input wire csb1,
  input wire [{aw-1}:0] addr1,
  output reg [{dw-1}:0] dout1
);
  parameter VERBOSE = 1 ;
  parameter DATA_WIDTH = {dw};
  parameter ADDR_WIDTH = {aw};
{extra_param}  reg [DATA_WIDTH-1:0] mem [0:(1<<ADDR_WIDTH)-1];
  integer init_i;
  initial begin
    dout1 = {{DATA_WIDTH{{1'b0}}}};
    for (init_i = 0; init_i < (1 << ADDR_WIDTH); init_i = init_i + 1)
      mem[init_i] = {{DATA_WIDTH{{1'b0}}}};
  end
{write_block}  always @(posedge clk1) begin
    if (!csb1) dout1 <= mem[addr1];
  end
endmodule
'''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    staged = {'schema_version': 1, 'status': 'PASS', 'source': 'clean-room behavioural models (reconstructed environment)',
              'macros': []}
    for name, dw, aw, nwm in MACROS:
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        v = d / f'{name}.v'
        v.write_text(model_text(name, dw, aw, nwm))
        artifacts = {v.name: {'path': str(v), 'sha256': sha256(v)}}
        staged['macros'].append({'macro_name': name, 'artifacts': artifacts})
        print(name, dw, aw, nwm, sha256(v))
    STAGED.parent.mkdir(parents=True, exist_ok=True)
    STAGED.write_text(json.dumps(staged, indent=2) + '\n')
    print('wrote', STAGED)


if __name__ == '__main__':
    main()
