read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set changed_insts {}
set changed_nets {}
# 1. swap clock delay cell s25 -> s15 and hold-path mux2_8 -> mux2_4
set swaps {
  {tfix4_clk_buf sky130_fd_sc_hd__clkdlybuf4s15_1}
  {_34684_ sky130_fd_sc_hd__mux2_4}
}
foreach pair $swaps {
  lassign $pair iname mname
  set inst [$block findInst $iname]
  if {$inst eq "NULL"} { error "missing inst $iname" }
  set master [$db findMaster $mname]
  if {$master eq "NULL"} { error "missing master $mname" }
  puts "TFIX5_SWAP $iname [[$inst getMaster] getName] -> $mname loc=[$inst getLocation]"
  $inst swapMaster $master
  lappend changed_insts $inst
  foreach it [$inst getITerms] {
    set net [$it getNet]
    if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
  }
}
# 2. replace _26794_ nor4_4 with two nor2_4 + and2_4
set old [$block findInst _26794_]
if {$old eq "NULL"} { error "missing _26794_" }
lassign [$old getLocation] ox oy
set nor2m [$db findMaster sky130_fd_sc_hd__nor2_4]
set and2m [$db findMaster sky130_fd_sc_hd__and2_4]
if {$nor2m eq "NULL" || $and2m eq "NULL"} { error "missing composite masters" }
set n1 [odb::dbNet_create $block tfix5_n1]
set n2 [odb::dbNet_create $block tfix5_n2]
$n1 setSigType SIGNAL
$n2 setSigType SIGNAL
set u1 [odb::dbInst_create $block $nor2m tfix5_nor1]
set u2 [odb::dbInst_create $block $nor2m tfix5_nor2]
set u3 [odb::dbInst_create $block $and2m tfix5_and]
$u1 setLocation $ox $oy
$u2 setLocation [expr {$ox + 4600}] $oy
$u3 setLocation [expr {$ox + 9200}] $oy
$u1 setPlacementStatus PLACED
$u2 setPlacementStatus PLACED
$u3 setPlacementStatus PLACED
# disconnect and destroy old nor4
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
[$u1 findITerm A] connect [$block findNet net37091]
[$u1 findITerm B] connect [$block findNet _06171_]
[$u1 findITerm Y] connect $n1
[$u2 findITerm A] connect [$block findNet _06158_]
[$u2 findITerm B] connect [$block findNet _06145_]
[$u2 findITerm Y] connect $n2
[$u3 findITerm A] connect $n1
[$u3 findITerm B] connect $n2
[$u3 findITerm X] connect [$block findNet _06172_]
lappend changed_nets net37091 _06171_ _06158_ _06145_ _06172_ tfix5_n1 tfix5_n2
puts "TFIX5_COMPOSITE oldloc=$ox,$oy"
# legalize only changed/new cells
set change_names {}
foreach i $changed_insts { lappend change_names [$i getName] }
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[lsearch -exact $change_names [$i getName]] >= 0} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
foreach i $changed_insts { puts "TFIX5_PRE [$i getName] status=[$i getPlacementStatus] loc=[$i getLocation]" }
if {[catch {detailed_placement} err]} {
  puts "TFIX5_DPL_FAIL $err"
  catch {check_placement -verbose -report_file_name /home/nay/cpup3/work_phys/tfix5_chk.rpt}
  if {[file exists /home/nay/cpup3/work_phys/tfix5_chk.rpt]} { puts [exec cat /home/nay/cpup3/work_phys/tfix5_chk.rpt] }
  exit
}
if {[catch {check_placement -verbose -report_file_name /home/nay/cpup3/work_phys/tfix5_chk.rpt} err2]} {
  puts "TFIX5_CHK_FAIL $err2"
  if {[file exists /home/nay/cpup3/work_phys/tfix5_chk.rpt]} { puts [exec cat /home/nay/cpup3/work_phys/tfix5_chk.rpt] }
  exit
}
foreach i $fixed { $i setPlacementStatus PLACED }
foreach i $changed_insts {
  puts "TFIX5_PLACED [$i getName] [[$i getMaster] getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
foreach nn [lsort -unique $changed_nets] {
  set net [$block findNet $nn]
  if {$net eq "NULL" || [$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "TFIX5_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX5_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX5_COMPLETE"
exit
