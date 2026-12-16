read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_16]
if {$bufmaster eq "NULL"} { error "missing buf_16" }
set loadinst ""
foreach i [$block getInsts] {
  set nm [$i getName]
  if {[string first "_1864_" $nm] >= 0 && [string first "DFF" $nm] >= 0} {
    puts "ANTFIX4_CAND $nm master=[[$i getMaster] getName] loc=[$i getLocation]"
    if {$nm eq {_1864_\[1\]$_DFF_P_}} {
      set loadinst $i
    }
  }
}
if {$loadinst eq ""} { error "load _1864_[1] not found" }
set load [$loadinst findITerm D]
if {$load eq "NULL"} { error "missing load D pin" }
set net [$load getNet]
if {$net eq "NULL"} { error "no net on load D" }
puts "ANTFIX4 net=[$net getName] load=[$loadinst getName] loadloc=[$loadinst getLocation]"
set buf [odb::dbInst_create $block $bufmaster antfix4_buf]
set nn [odb::dbNet_create $block antfix4_net]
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
  if {[$i getName] eq "antfix4_buf"} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
puts "ANTFIX4_PLACED antfix4_buf loc=[$buf getLocation] status=[$buf getPlacementStatus]"
foreach nnx [list [$net getName] antfix4_net] {
  set n2 [$block findNet $nnx]
  if {$n2 eq "NULL" || [$n2 isSpecial]} { continue }
  set w [$n2 getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "ANTFIX4_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX4_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX4_COMPLETE"
exit
