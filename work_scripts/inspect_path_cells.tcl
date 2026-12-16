read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.odb
set block [ord::get_db_block]
foreach name {tag_mem.0.0.storage.storage wire43423 _26801_ _26803_ _26804_ _26815_ place37091 _26868_ place31975 rebuffer44724 _39941_ _39942_ _39943_ place29317 place29315 place29312 place29313 _39953_ _47085_ _39947_ _39948_ place28692 place28691} {
  set inst [$block findInst $name]
  if {$inst eq "NULL"} { puts "CELL $name MISSING"; continue }
  puts "CELL $name [[$inst getMaster] getName] loc=[$inst getLocation] bbox=[$inst getBBox]"
}
# print nets connected to the output pins of main cells
foreach name {_39943_ place29317 place29315 place29312 place29313 _39953_ _47085_ _39947_ _39948} {
  set inst [$block findInst $name]
  if {$inst eq "NULL"} { continue }
  foreach it [$inst getITerms] {
    if {![$it isOutputSignal]} { continue }
    set net [$it getNet]
    puts "OUTNET $name/[[$it getMTerm] getName] -> [$net getName] iterms=[llength [$net getITerms]] special=[$net isSpecial]"
    set k 0
    foreach o [$net getITerms] {
      if {$k < 12} { puts "   load [format %s [lindex [list [$o getInst] ] 0]]" }
      incr k
    }
  }
}
exit
