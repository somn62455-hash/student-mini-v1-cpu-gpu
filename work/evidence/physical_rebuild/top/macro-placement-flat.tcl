# Flat top: 13 SRAM macro placement with 200 um channels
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
place_macro -macro_name {VexRiscv.IBusCachedPlugin_cache.banks_0.0.0.storage.storage} -location [list 100.00 80.00] -orientation R0
place_macro -macro_name {VexRiscv.IBusCachedPlugin_cache.ways_0_tags.0.0.storage.storage} -location [list 1441.72 80.00] -orientation R0
place_macro -macro_name {VexRiscv.RegFilePlugin_regFile.0.0.storage.storage} -location [list 2783.44 80.00] -orientation R0
place_macro -macro_name {VexRiscv.RegFilePlugin_regFile.1.0.storage.storage} -location [list 4125.16 80.00] -orientation R0
place_macro -macro_name {VexRiscv.dataCache_1.ways_0_data_merged.0.0.storage.storage} -location [list 5466.88 80.00] -orientation R0
place_macro -macro_name {VexRiscv.dataCache_1.ways_0_tags.0.0.storage.storage} -location [list 100.00 892.50] -orientation R0
place_macro -macro_name {data_mem_quad0.0.0.storage.storage} -location [list 1441.72 892.50] -orientation R0
place_macro -macro_name {data_mem_quad1.0.0.storage.storage} -location [list 2783.44 892.50] -orientation R0
place_macro -macro_name {data_mem_quad2.0.0.storage.storage} -location [list 4125.16 892.50] -orientation R0
place_macro -macro_name {data_mem_quad3.0.0.storage.storage} -location [list 5466.88 892.50] -orientation R0
place_macro -macro_name {sram.0.0.storage.storage} -location [list 100.00 1705.00] -orientation R0
place_macro -macro_name {sram.0.1.storage.storage} -location [list 1441.72 1705.00] -orientation R0
place_macro -macro_name {tag_mem.0.0.storage.storage} -location [list 2783.44 1705.00] -orientation R0
