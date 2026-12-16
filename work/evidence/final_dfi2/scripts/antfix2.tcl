read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set inst [$block findInst tfix4_clk_buf]
if {$inst eq "NULL"} { error "missing tfix4_clk_buf" }
set master [$db findMaster sky130_fd_sc_hd__buf_16]
if {$master eq "NULL"} { error "missing buf_16" }
puts "ANTFIX2_SWAP tfix4_clk_buf [[$inst getMaster] getName] -> buf_16 loc=[$inst getLocation]"
set changed {}
foreach it [$inst getITerms] {
  set net [$it getNet]
  if {$net ne "NULL" && ![$net isSpecial]} { lappend changed [$net getName] }
}
$inst swapMaster $master
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[$i getName] eq "tfix4_clk_buf"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
puts "ANTFIX2_PLACED tfix4_clk_buf loc=[$inst getLocation] status=[$inst getPlacementStatus]"
foreach nn [lsort -unique $changed] {
  set net [$block findNet $nn]
  if {$net eq "NULL" || [$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "ANTFIX2_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX2_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX2_COMPLETE"
exit
