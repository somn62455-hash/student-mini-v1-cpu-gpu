read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.eco1.odb
set block [ord::get_db_block]
foreach name {builder_grant$_SDFF_PP0_ place41375 place41374 _27492_ rebuffer44710 _27493_ place39882 place39879 place39878 rebuffer45712 place39833 place39832 place39831 place39834 mini_rom_bank_06._2693_ place34041 mini_rom_bank_06._3336_ mini_rom_bank_06._3337_ wire43074 mini_rom_bank_06._3338_ place29690 mini_rom_bank_06._3358_ place28303 mini_rom_bank_06._3373_ place27878 mini_rom_bank_06.data[8]$_DFF_P_ mini_rom_bank_01._2958_ mini_rom_bank_01._3333_ place31735 mini_rom_bank_01._3338_ mini_rom_bank_01._3343_ place29905 mini_rom_bank_01._3344_ place29230 place29229 mini_rom_bank_01._3345_ mini_rom_bank_01._3393_ place27940 mini_rom_bank_01.data[7]$_DFF_P_ _39943_ place29317 place29315 place29312 place29313 _39947_ place29314} {
  set inst [$block findInst $name]
  if {$inst eq "NULL"} { continue }
  set x [lindex [$inst getLocation] 0]
  set y [lindex [$inst getLocation] 1]
  set outs ""
  foreach it [$inst getITerms] {
    if {[$it isOutputSignal]} {
      set net [$it getNet]
      set nn ""
      if {$net ne "NULL"} { set nn [$net getName] }
      append outs "$nn "
    }
  }
  puts "CELL $name [[$inst getMaster] getName] loc=$x,$y outnets=$outs"
}
exit
