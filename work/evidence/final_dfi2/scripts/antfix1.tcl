read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_8]
if {$bufmaster eq "NULL"} { error "missing buf_8 master" }
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set fixnets {net27721 net42080}
set newnets {}
set k 0
foreach nn $fixnets {
  set net [$block findNet $nn]
  if {$net eq "NULL"} { error "missing net $nn" }
  set load ""
  set drv ""
  foreach it [$net getITerms] {
    set m [[[$it getInst] getMaster] getName]
    if {[string match *diode* $m]} { continue }
    if {[$it isOutputSignal]} { set drv $it } else { set load $it }
  }
  if {$load eq ""} { error "no load on $nn" }
  set loadinst [$load getInst]
  lassign [$loadinst getLocation] lx ly
  incr k
  set iname "antfix_buf_$k"
  set nname "antfix_net_$k"
  set buf [odb::dbInst_create $block $bufmaster $iname]
  set newnet [odb::dbNet_create $block $nname]
  $newnet setSigType SIGNAL
  $buf setLocation [expr {$lx + 9200}] $ly
  $buf setPlacementStatus PLACED
  $load disconnect
  $load connect $newnet
  [$buf findITerm A] connect $net
  [$buf findITerm X] connect $newnet
  foreach p {VPWR VPB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
  foreach p {VGND VNB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
  lappend newnets $nn $nname
  puts "ANTFIX net=$nn load=[$loadinst getName] newbuf=$iname newnet=$nname loc=[$buf getLocation]"
}
# legalize only the new buffers: keep every other placed instance fixed
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[string match antfix_buf_* [$i getName]]} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach nn $newnets {
  set net [$block findNet $nn]
  if {$net ne "NULL"} {
    set w [$net getWire]
    if {$w ne "NULL"} { odb::dbWire_destroy $w }
  }
}
global_route -end_incremental -allow_congestion
puts "ANTFIX_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX_COMPLETE"
exit
