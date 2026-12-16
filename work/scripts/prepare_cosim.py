import json, sys, shutil, re
from pathlib import Path
ROOT = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(ROOT))
from scripts.student_mini_cpu_replay_sources import wrapper
from scripts.student_mini_cpu_port_trace import traced

work = Path('/home/nay/cpup3/work_gate/opt1000_cosim')
work.mkdir(parents=True, exist_ok=True)
TOP = 'cpu_student_mini_physical_top_asic'
mapping = Path('/home/nay/cpup3/opt/sources/build/student-mini/cpu-macro-mapping/85c295380a18f0e0de8b3abb3b015e17555b08d9d16ba7d2582b639542e0dccc')
# Use mapped.json from local-flow/02-rom-banks if it contains the top (it does)
d = json.loads(Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped.json').read_text())
ports = d['modules'][TOP]['ports']
bridge = traced(wrapper(ports), ports)
(work/'bridge.sv').write_text(bridge)
print('bridge bytes', len(bridge))

cpu = Path('/home/nay/cpup3/opt/sources/build/student-mini/cpu/273ac3a74cb6b95b08da21bfcacd5de5dd3fe178789ca10265e9525d9b75b25e')
gw = cpu/'soc/gateware'
src = (gw/'sim.v').read_text()
ref, count = re.subn(r'(?m)^module sim \(', 'module cpu_reference_sim (', src)
assert count == 1, count
(work/'reference.v').write_text(ref)
for f in gw.glob('*.init'):
    shutil.copyfile(f, work/f.name)
    print('init', f.name, f.stat().st_size)
shutil.copyfile('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped_25bank.v', work/'mapped_25bank.v')
shutil.copyfile('/home/nay/cpup3/work_phys/rtl/sram_adapter.v', work/'sram_adapter.v')

macro = r'''// Simulation model for sky130_sram_1rw1r_128x256_8 (zero-initialised).
module sky130_sram_1rw1r_128x256_8(
    clk0,csb0,web0,wmask0,addr0,din0,dout0,
    clk1,csb1,addr1,dout1
  );
  parameter NUM_WMASKS = 16 ;
  parameter DATA_WIDTH = 128 ;
  parameter ADDR_WIDTH = 8 ;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  parameter DELAY = 3 ;
  input  clk0;
  input   csb0;
  input   web0;
  input [NUM_WMASKS-1:0]   wmask0;
  input [ADDR_WIDTH-1:0]  addr0;
  input [DATA_WIDTH-1:0]  din0;
  output [DATA_WIDTH-1:0] dout0;
  input  clk1;
  input   csb1;
  input [ADDR_WIDTH-1:0]  addr1;
  output [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] dout0;
  reg [DATA_WIDTH-1:0] dout1;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  integer i;
  initial begin
    dout0 = 0; dout1 = 0;
    for (i = 0; i < RAM_DEPTH; i = i + 1) mem[i] = 0;
  end
  always @(posedge clk0) begin : MEM_WRITE0
    integer k;
    if (!csb0 && !web0) begin
      for (k = 0; k < 16; k = k + 1)
        if (wmask0[k]) mem[addr0][k*8 +: 8] = din0[k*8 +: 8];
    end
  end
  always @(posedge clk1) begin : MEM_READ1
    if (!csb1) dout1 <= mem[addr1];
  end
endmodule
'''
(work/'sram_model_sim.v').write_text(macro)

main = r'''#include "Vcpu_boundary_replay.h"
#include "verilated.h"
#include <cstdint>
#include <iostream>
#include <memory>
#include <string>
int main(int argc, char **argv) {
  auto context = std::make_unique<VerilatedContext>();
  context->commandArgs(argc, argv);
  auto device = std::make_unique<Vcpu_boundary_replay>(context.get());
  device->sys_clk = 0; device->eval();
  bool baseline = false;
  std::string line;
  auto advance = [&](uint64_t when) {
    while (device->eventsPending() && device->nextTimeSlot() < when) {
      context->time(device->nextTimeSlot()); device->eval();
    }
    context->time(when); device->eval();
  };
  for (uint64_t cycle = 0; cycle < 1000000000ULL; ++cycle) {
    advance(cycle * 10000 + 5000);
    bool valid = device->uart_valid;
    char value = static_cast<char>(device->uart_data);
    device->sys_clk = 1; device->eval();
    if (valid) {
      if (value == '\n') {
        std::cout << line << '\n' << std::flush;
        if (line == "STUDENT_CPU_COMPLETE count=1000") baseline = true;
        line.clear();
      } else if (value != '\r') line += value;
    }
    advance(cycle * 10000 + 10000);
    device->sys_clk = 0; device->eval();
    if (context->gotFinish()) return 2;
    if (baseline) {
      std::cout << "CPU_BOUNDARY_REPLAY_COMPLETE cycles=" << cycle + 1 << '\n';
      device->final(); return 0;
    }
  }
  std::cerr << "CPU_BOUNDARY_REPLAY_TIMEOUT\n"; return 3;
}
'''
(work/'main_1000.cpp').write_text(main)
print('prepared', work)
