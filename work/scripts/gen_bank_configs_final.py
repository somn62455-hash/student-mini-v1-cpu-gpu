from pathlib import Path
base = Path('/home/nay/cpup3/work_phys/banks')
rtl = Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/03-bank-rtl')
sdc = base/'constraint.sdc'
sdc.write_text('''set clk_period 10.000
create_clock -name core_clock -period $clk_period [get_ports sys_clk]
set data_inputs [get_ports -filter "direction == input && name != sys_clk" *]
set_input_delay 3.0 -clock core_clock $data_inputs
set_output_delay 5.0 -clock core_clock [all_outputs]
''')
for i in range(25):
    name = f'student_mini_cpu_rom_bank_{i:02d}'
    (base/f'config_{i:02d}.mk').write_text(f'''export DESIGN_NAME = {name}
export PLATFORM = sky130hd
export VERILOG_FILES = {rtl}/{name}.v
export SDC_FILE = {sdc}
export DIE_AREA = 0 0 300 300
export CORE_AREA = 10 10 290 290
export PLACE_DENSITY = 0.40
export TNS_END_PERCENT = 100
export SYNTH_MEMORY_MAX_BITS = 16384
export NUM_CORES = 4
''')
print('wrote final bank configs')
