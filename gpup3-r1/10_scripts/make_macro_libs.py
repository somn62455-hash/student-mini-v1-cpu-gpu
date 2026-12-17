from pathlib import Path
OUT = Path('/home/soclab/gpup3/06_power/macro_libs'); OUT.mkdir(parents=True, exist_ok=True)
MACROS = [('vortex_sp_64x128_w8',64,7,8),('vortex_sp_32x256_w1',32,8,1),('vortex_dp_80x64_w4',80,6,4),('vortex_sp_32x1024_w4',32,10,4)]

def pin(name, direction, cap=0.002):
    return f'    pin ({name}) {{\n      direction : {direction};\n      capacitance : {cap};\n    }}\n'

def pinbus(name, w, direction):
    btype = f'bus{w}_{name}'
    return (f'    type ({btype}) {{\n      base_type : array;\n      data_type : bit;\n      bit_width : {w};\n'
            f'      bit_from : {w-1};\n      bit_to : 0;\n      downto : true;\n    }}\n'
            f'    bus ({name}) {{\n      bus_type : {btype};\n      direction : {direction};\n      capacitance : 0.002;\n    }}\n')

for name, dw, aw, nwm in MACROS:
    pins = [pin('clk0','input'), pin('csb0','input')]
    if nwm > 1: pins.append(pinbus('wmask0', nwm, 'input'))
    pins += [pinbus('addr0', aw, 'input'), pinbus('din0', dw, 'input'),
             pin('clk1','input'), pin('csb1','input'), pinbus('addr1', aw, 'input'),
             pinbus('dout1', dw, 'output')]
    text = f'''library ({name}_lib) {{
  delay_model : table_lookup;
  time_unit : "1ns";
  voltage_unit : "1V";
  current_unit : "1mA";
  pulling_resistance_unit : "1kohm";
  leakage_power_unit : "1nW";
  capacitive_load_unit (1, pf);
  nom_process : 1;
  nom_voltage : 1.8;
  nom_temperature : 25;
  cell ({name}) {{
    area : 10000;
    cell_leakage_power : 100;
{''.join(pins)}  }}
}}
'''
    p = OUT / f'{name}_TT_1p8V_25C.lib'
    p.write_text(text)
    print('wrote', p)
