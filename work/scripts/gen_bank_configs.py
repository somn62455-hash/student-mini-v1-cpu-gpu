from pathlib import Path
base = Path('/home/nay/cpup3/work_phys/banks')
base.mkdir(parents=True, exist_ok=True)
rtl = Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/03-bank-rtl')
sdc = base/'constraint.sdc'
sdc.write_text('create_clock -name sys_clk -period 10.0 [get_ports sys_clk]\nset_input_delay 3.0 -clock sys_clk [remove_from_collection [all_inputs] [get_ports sys_clk]]\nset_output_delay 5.0 -clock sys_clk [all_outputs]\n')
for i in range(25):
    name = f'student_mini_cpu_rom_bank_{i:02d}'
    (base/f'config_{i:02d}.mk').write_text(f'''export DESIGN_NAME = {name}
export PLATFORM = sky130hd
export VERILOG_FILES = {rtl}/{name}.v
export SDC_FILE = {sdc}
export CORE_UTILIZATION = 30
export PLACE_DENSITY = 0.30
export TNS_END_PERCENT = 100
export SYNTH_MEMORY_MAX_BITS = 16384
''')
print('wrote', base)
