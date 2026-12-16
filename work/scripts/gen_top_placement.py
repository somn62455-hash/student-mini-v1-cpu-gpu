from pathlib import Path
top_dir = Path('/home/nay/cpup3/work_phys/top')
top_dir.mkdir(parents=True, exist_ok=True)
srams = [
 'VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.storage',
 'VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage.storage',
 'VexRiscv.RegFilePlugin_regFile.0.0.storage.storage',
 'VexRiscv.RegFilePlugin_regFile.1.0.storage.storage',
 'VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.storage',
 'VexRiscv.dataCache_1.ways_0_tags.0.0.storage.storage',
 'data_mem_quad0.0.0.storage.storage',
 'data_mem_quad1.0.0.storage.storage',
 'data_mem_quad2.0.0.storage.storage',
 'data_mem_quad3.0.0.storage.storage',
 'sram.0.0.storage.storage',
 'sram.0.1.storage.storage',
 'tag_mem.0.0.storage.storage',
]
places = []
xs = [100.0, 1330.0, 2560.0, 3790.0, 5020.0]
ys = [80.0, 830.0, 1580.0]
for i, name in enumerate(srams):
    if i < 5:
        x, y = xs[i], ys[0]
    elif i < 10:
        x, y = xs[i-5], ys[1]
    else:
        x, y = xs[i-10], ys[2]
    places.append((name, x, y, 'R0'))
for b in range(25):
    row, col = divmod(b, 5)
    places.append((f'mini_rom_bank_{b:02d}', 400.0 + col*360.0, 2550.0 + row*360.0, 'R0'))
lines = [
 '# Auto-generated macro placement for reconstructed CPU top',
 'set expected {}', 'set found {}',
 'foreach inst [[ord::get_db_block] getInsts] {',
 '  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }',
 '}',
]
for name, *_ in places:
    lines.append(f'lappend expected {{{name}}}')
lines.append('if {[lsort $found] ne [lsort $expected]} { error "macro set differs: $found" }')
for name, x, y, orient in places:
    lines.append(f'place_macro -macro_name {{{name}}} -location [list {x:.2f} {y:.2f}] -orientation {orient}')
(top_dir/'macro-placement.tcl').write_text('\n'.join(lines)+'\n')
print('wrote', top_dir/'macro-placement.tcl', 'macros', len(places))
