read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/4_cts.odb
set block [ord::get_db_block]
set k 0
foreach inst [$block getInsts] {
  if {[[$inst getMaster] getType] ne "BLOCK"} { continue }
  puts "INST [$inst getName] loc=[$inst getLocation] bbox=[$inst getBBox] dbu=[$block getDbUnitsPerMicron]"
  incr k
  if {$k >= 3} break
}
exit
