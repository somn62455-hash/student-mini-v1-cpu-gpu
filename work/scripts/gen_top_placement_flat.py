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
places=[]
xs=[100.0,1441.72,2783.44,4125.16,5466.88]
ys=[80.0,892.5,1705.0]
for i,name in enumerate(srams):
    if i<5: x,y=xs[i],ys[0]
    elif i<10: x,y=xs[i-5],ys[1]
    else: x,y=xs[i-10],ys[2]
    places.append((name,x,y,'R0'))
lines=['# Flat top: 13 SRAM macro placement with 200 um channels','set expected {}','set found {}','foreach inst [[ord::get_db_block] getInsts] {','  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }','}']
for name,*_ in places: lines.append(f'lappend expected {{{name}}}')
lines.append('if {[lsort $found] ne [lsort $expected]} { error "macro set differs: $found" }')
for name,x,y,o in places: lines.append(f'place_macro -macro_name {{{name}}} -location [list {x:.2f} {y:.2f}] -orientation {o}')
(top_dir/'macro-placement-flat.tcl').write_text('\n'.join(lines)+'\n')
print('wrote', len(places))
