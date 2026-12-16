read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set changed_insts {}
set changed_nets {}
# swap _26801_ mux2i_1 -> mux2i_4
set iname _26801_
set inst [$block findInst $iname]
if {$inst eq "NULL"} { error "missing inst $iname" }
set master [$db findMaster sky130_fd_sc_hd__mux2i_4]
if {$master eq "NULL"} { error "missing mux2i_4" }
puts "TFIX6_SWAP $iname [[$inst getMaster] getName] -> mux2i_4 loc=[$inst getLocation]"
$inst swapMaster $master
lappend changed_insts $inst
foreach it [$inst getITerms] {
  set net [$it getNet]
  if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
}
# replace _26815_ nor4_4 with two nor2_4 + and2_4
set old [$block findInst _26815_]
if {$old eq "NULL"} { error "missing _26815_" }
lassign [$old getLocation] ox oy
set nor2m [$db findMaster sky130_fd_sc_hd__nor2_4]
set and2m [$db findMaster sky130_fd_sc_hd__and2_4]
if {$nor2m eq "NULL" || $and2m eq "NULL"} { error "missing composite masters" }
set innets {}
foreach it [$old getITerms] {
  set st [[$it getMTerm] getSigType]
  if {$st eq "POWER" || $st eq "GROUND"} { continue }
  set net [$it getNet]
  if {[$it isOutputSignal]} {
    set outnet $net
  } else {
    lappend innets $net
  }
}
puts "TFIX6_OLD _26815_ loc=$ox,$oy inputs=[llength $innets] out=[$outnet getName]"
if {[llength $innets] != 4} { error "expected 4 inputs got [llength $innets]" }
set n1 [odb::dbNet_create $block tfix6_n1]
set n2 [odb::dbNet_create $block tfix6_n2]
$n1 setSigType SIGNAL
$n2 setSigType SIGNAL
set u1 [odb::dbInst_create $block $nor2m tfix6_nor1]
set u2 [odb::dbInst_create $block $nor2m tfix6_nor2]
set u3 [odb::dbInst_create $block $and2m tfix6_and]
$u1 setLocation $ox $oy
$u2 setLocation [expr {$ox + 4600}] $oy
$u3 setLocation [expr {$ox + 9200}] $oy
$u1 setPlacementStatus PLACED
$u2 setPlacementStatus PLACED
$u3 setPlacementStatus PLACED
foreach nn [list [$outnet getName]] {}
foreach it [$old getITerms] {
  set net [$it getNet]
  if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
  $it disconnect
}
odb::dbInst_destroy $old
foreach u [list $u1 $u2 $u3] {
  foreach p {VPWR VPB} { set t [$u findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
  foreach p {VGND VNB} { set t [$u findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
  lappend changed_insts $u
}
[$u1 findITerm A] connect [lindex $innets 0]
[$u1 findITerm B] connect [lindex $innets 1]
[$u1 findITerm Y] connect $n1
[$u2 findITerm A] connect [lindex $innets 2]
[$u2 findITerm B] connect [lindex $innets 3]
[$u2 findITerm Y] connect $n2
[$u3 findITerm A] connect $n1
[$u3 findITerm B] connect $n2
[$u3 findITerm X] connect $outnet
lappend changed_nets tfix6_n1 tfix6_n2
puts "TFIX6_COMPOSITE_DONE"
set change_names {}
foreach i $changed_insts { lappend change_names [$i getName] }
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[lsearch -exact $change_names [$i getName]] >= 0} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach i $changed_insts {
  puts "TFIX6_PLACED [$i getName] [[$i getMaster] getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
foreach nn [lsort -unique $changed_nets] {
  set net [$block findNet $nn]
  if {$net eq "NULL" || [$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "TFIX6_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX6_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX6_COMPLETE"
exit
