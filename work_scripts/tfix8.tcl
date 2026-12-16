read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set changed_insts {}
set changed_nets {}
set swaps {
  {place39837 sky130_fd_sc_hd__buf_16}
  {place39842 sky130_fd_sc_hd__buf_16}
  {place38466 sky130_fd_sc_hd__buf_16}
  {place29905 sky130_fd_sc_hd__buf_16}
  {place27940 sky130_fd_sc_hd__buf_16}
  {mini_rom_bank_01._3338_ sky130_fd_sc_hd__o2111a_4}
  {mini_rom_bank_01._3334_ sky130_fd_sc_hd__o21ai_4}
}
foreach pair $swaps {
  lassign $pair iname mname
  set inst [$block findInst $iname]
  if {$inst eq "NULL"} { error "missing inst $iname" }
  set master [$db findMaster $mname]
  if {$master eq "NULL"} { error "missing master $mname" }
  puts "TFIX8_SWAP $iname [[$inst getMaster] getName] -> $mname loc=[$inst getLocation]"
  $inst swapMaster $master
  lappend changed_insts $inst
  foreach it [$inst getITerms] {
    set net [$it getNet]
    if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
  }
}
set swap_names {}
foreach i $changed_insts { lappend swap_names [$i getName] }
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[lsearch -exact $swap_names [$i getName]] >= 0} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach i $changed_insts {
  puts "TFIX8_PLACED [$i getName] [[$i getMaster] getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
foreach nn [lsort -unique $changed_nets] {
  set net [$block findNet $nn]
  if {$net eq "NULL" || [$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "TFIX8_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX8_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX8_COMPLETE"
exit
