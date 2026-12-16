read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_16]
if {$bufmaster eq "NULL"} { error "missing buf_16" }
set loadinst [$block findInst _37783_]
if {$loadinst eq "NULL"} { error "missing _37783_" }
set load [$loadinst findITerm A2]
if {$load eq "NULL"} { error "missing _37783_/A2" }
set net [$load getNet]
if {$net eq "NULL"} { error "no net on _37783_/A2" }
puts "ANTFIX3 net=[$net getName] loadloc=[$loadinst getLocation]"
set buf [odb::dbInst_create $block $bufmaster antfix3_buf]
set nn [odb::dbNet_create $block antfix3_net]
$nn setSigType SIGNAL
lassign [$loadinst getLocation] lx ly
set cx [expr {$lx + 9200}]
set row [expr {int(round(($ly - 21760) / 2720.0))}]
set cy [expr {21760 + $row * 2720}]
set cx [expr {20240 + int(round(($cx - 20240) / 460.0)) * 460}]
$buf setLocation $cx $cy
$buf setPlacementStatus PLACED
$load disconnect
$load connect $nn
[$buf findITerm A] connect $net
[$buf findITerm X] connect $nn
foreach p {VPWR VPB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
foreach p {VGND VNB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[$i getName] eq "antfix3_buf"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
puts "ANTFIX3_PLACED antfix3_buf loc=[$buf getLocation] status=[$buf getPlacementStatus]"
foreach nnx [list [$net getName] antfix3_net] {
  set n2 [$block findNet $nnx]
  if {$n2 eq "NULL" || [$n2 isSpecial]} { continue }
  set w [$n2 getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "ANTFIX3_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX3_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX3_COMPLETE"
exit
