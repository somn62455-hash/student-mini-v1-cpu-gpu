read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set dmaster [$db findMaster sky130_fd_sc_hd__diode_2]
if {$dmaster eq "NULL"} { error "missing diode_2" }
set net [$block findNet antfix5_net_3]
if {$net eq "NULL"} { error "missing antfix5_net_3" }
set anchor [$block findInst place28639]
if {$anchor eq "NULL"} { error "missing place28639" }
lassign [$anchor getLocation] lx ly
set dio [odb::dbInst_create $block $dmaster antfix6_diode]
set cx [expr {$lx + 2760}]
set row [expr {int(round(($ly - 21760) / 2720.0))}]
set cy [expr {21760 + $row * 2720}]
set cx [expr {20240 + int(round(($cx - 20240) / 460.0)) * 460}]
$dio setLocation $cx $cy
$dio setPlacementStatus PLACED
[$dio findITerm DIODE] connect $net
foreach p {VPWR VPB} { set t [$dio findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
foreach p {VGND VNB} { set t [$dio findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
puts "ANTFIX6 diode loc=$cx,$cy net=[$net getName]"
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[$i getName] eq "antfix6_diode"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
puts "ANTFIX6_PLACED antfix6_diode loc=[$dio getLocation] status=[$dio getPlacementStatus]"
set w [$net getWire]
if {$w ne "NULL"} { odb::dbWire_destroy $w }
global_route -end_incremental -allow_congestion
puts "ANTFIX6_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX6_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX6_COMPLETE"
exit
