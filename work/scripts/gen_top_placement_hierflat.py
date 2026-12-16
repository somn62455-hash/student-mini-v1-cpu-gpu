from pathlib import Path
top_dir = Path('/home/nay/cpup3/work_phys/top')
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
# die 6100 x 3600, core 20..6080 x 20..3580; 5+5+3 rows, horizontal gap 30um, vertical gap 140um
pitch_x = 1141.72 + 30.0
x0 = (6100.0 - (5*1141.72 + 4*30.0))/2.0
xs5 = [round(x0 + i*pitch_x, 3) for i in range(5)]
y_bot, y_mid, y_top = 840.0, 1612.475, 2384.95
places = []
for i, name in enumerate(srams):
    if i < 5:
        x, y = xs5[i], y_top
    elif i < 10:
        x, y = xs5[i-5], y_mid
    else:
        x, y = xs5[i-10+1], y_bot
    places.append((name, x, y, 'R0'))
lines = ['# Compact 3-row SRAM macro placement for 6100x3600 die: 5+5+3, 30um x-gap, 140um y-gap',
         'set expected {}', 'set found {}',
         'foreach inst [[ord::get_db_block] getInsts] {',
         '  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }',
         '}']
for name, *_ in places:
    lines.append(f'lappend expected {{{name}}}')
lines.append('if {[lsort $found] ne [lsort $expected]} { error "macro set differs: $found" }')
for name, x, y, o in places:
    lines.append(f'place_macro -macro_name {{{name}}} -location [list {x:.3f} {y:.3f}] -orientation {o}')
(top_dir/'macro-placement-hierflat.tcl').write_text('\n'.join(lines)+'\n')
print('wrote', len(places), 'xs5', xs5)
