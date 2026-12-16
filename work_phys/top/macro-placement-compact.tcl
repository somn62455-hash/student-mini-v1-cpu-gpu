# Compact 3-row SRAM macro placement: 5+5+3, 20um x-gap, 120um y-gap
set expected {}
set found {}
foreach inst [[ord::get_db_block] getInsts] {
  if {[[$inst getMaster] getType] eq "BLOCK"} { lappend found [$inst getName] }
}
lappend expected {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.storage}
lappend expected {VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage.storage}
lappend expected {VexRiscv.RegFilePlugin_regFile.0.0.storage.storage}
lappend expected {VexRiscv.RegFilePlugin_regFile.1.0.storage.storage}
lappend expected {VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.storage}
lappend expected {VexRiscv.dataCache_1.ways_0_tags.0.0.storage.storage}
lappend expected {data_mem_quad0.0.0.storage.storage}
lappend expected {data_mem_quad1.0.0.storage.storage}
lappend expected {data_mem_quad2.0.0.storage.storage}
lappend expected {data_mem_quad3.0.0.storage.storage}
lappend expected {sram.0.0.storage.storage}
lappend expected {sram.0.1.storage.storage}
lappend expected {tag_mem.0.0.storage.storage}
if {[lsort $found] ne [lsort $expected]} { error "macro set differs: $found" }
place_macro -macro_name {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.storage} -location [list 100.000 2264.950] -orientation R0
place_macro -macro_name {VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage.storage} -location [list 1261.720 2264.950] -orientation R0
place_macro -macro_name {VexRiscv.RegFilePlugin_regFile.0.0.storage.storage} -location [list 2423.440 2264.950] -orientation R0
place_macro -macro_name {VexRiscv.RegFilePlugin_regFile.1.0.storage.storage} -location [list 3585.160 2264.950] -orientation R0
place_macro -macro_name {VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.storage} -location [list 4746.880 2264.950] -orientation R0
place_macro -macro_name {VexRiscv.dataCache_1.ways_0_tags.0.0.storage.storage} -location [list 100.000 1512.475] -orientation R0
place_macro -macro_name {data_mem_quad0.0.0.storage.storage} -location [list 1261.720 1512.475] -orientation R0
place_macro -macro_name {data_mem_quad1.0.0.storage.storage} -location [list 2423.440 1512.475] -orientation R0
place_macro -macro_name {data_mem_quad2.0.0.storage.storage} -location [list 3585.160 1512.475] -orientation R0
place_macro -macro_name {data_mem_quad3.0.0.storage.storage} -location [list 4746.880 1512.475] -orientation R0
place_macro -macro_name {sram.0.0.storage.storage} -location [list 1261.720 760.000] -orientation R0
place_macro -macro_name {sram.0.1.storage.storage} -location [list 2423.440 760.000] -orientation R0
place_macro -macro_name {tag_mem.0.0.storage.storage} -location [list 3585.160 760.000] -orientation R0
