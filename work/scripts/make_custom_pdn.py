from pathlib import Path
base = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/pdn.tcl').read_text()
extra_conn = '''add_global_connection -net {VDD} -inst_pattern {.*} -pin_pattern {^vdd$} -power
add_global_connection -net {VSS} -inst_pattern {.*} -pin_pattern {^gnd$} -ground
'''
s = base.replace('global_connect\n####################################\n# voltage domains', 'global_connect\n' + extra_conn + '####################################\n# voltage domains')
s = s.replace('add_pdn_stripe -grid {grid} -layer {met4} -width {1.600} -pitch {27.140} -offset {13.570}', 'add_pdn_stripe -grid {grid} -layer {met4} -width {1.600} -pitch {100.0} -offset {50.0}')
s = s.replace('add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {27.200} -offset {13.600}', 'add_pdn_stripe -grid {grid} -layer {met5} -width {1.600} -pitch {100.0} -offset {50.0}')
s = s.replace('add_pdn_connect -grid {CORE_macro_grid_1} -layers {met4 met5}', 'add_pdn_connect -grid {CORE_macro_grid_1} -layers {met3 met4}\nadd_pdn_connect -grid {CORE_macro_grid_1} -layers {met4 met5}')
s = s.replace('add_pdn_connect -grid {CORE_macro_grid_2} -layers {met4 met5}', 'add_pdn_connect -grid {CORE_macro_grid_2} -layers {met3 met4}\nadd_pdn_connect -grid {CORE_macro_grid_2} -layers {met4 met5}')
out = Path('/home/nay/cpup3/work_phys/top/pdn.tcl')
out.write_text(s)
print('wrote sparse pdn', out)
