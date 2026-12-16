read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set changed_insts {}
set changed_nets {}
set swaps {
  {place38481 sky130_fd_sc_hd__buf_16}
  {place38480 sky130_fd_sc_hd__buf_16}
  {rebuffer45676 sky130_fd_sc_hd__buf_16}
  {place28738 sky130_fd_sc_hd__buf_16}
  {_26874_ sky130_fd_sc_hd__nand2_8}
}
foreach pair $swaps {
  lassign $pair iname mname
  set inst [$block findInst $iname]
  if {$inst eq "NULL"} { error "missing inst $iname" }
  set master [$db findMaster $mname]
  if {$master eq "NULL"} { error "missing master $mname" }
  puts "TFIX4_SWAP $iname [[$inst getMaster] getName] -> $mname loc=[$inst getLocation]"
  $inst swapMaster $master
  lappend changed_insts $inst
  foreach it [$inst getITerms] {
    set net [$it getNet]
    if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
  }
}
# insert clock delay cell clkdlybuf4s25_1 on data_mem_quad0 clk0 only
set leaf [$block findNet clknet_leaf_6_sys_clk]
if {$leaf eq "NULL"} { error "missing clknet_leaf_6_sys_clk" }
set mac [$block findInst {data_mem_quad0.0.0.storage.storage}]
if {$mac eq "NULL"} { error "missing data_mem_quad0 macro" }
set clkit [$mac findITerm clk0]
if {$clkit eq "NULL"} { error "missing macro clk0" }
set clkmaster [$db findMaster sky130_fd_sc_hd__clkdlybuf4s25_1]
if {$clkmaster eq "NULL"} { error "missing clkdlybuf4s25_1" }
set cbuf [odb::dbInst_create $block $clkmaster tfix4_clk_buf]
set cnet [odb::dbNet_create $block tfix4_clk_net]
$cnet setSigType CLOCK
$cnet setDoNotTouch 0
$clkit disconnect
$clkit connect $cnet
[$cbuf findITerm A] connect $leaf
[$cbuf findITerm X] connect $cnet
foreach p {VPWR VPB} { set t [$cbuf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
foreach p {VGND VNB} { set t [$cbuf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
lassign [$mac getLocation] mx my
set cx [expr {$mx + 200000}]
set cy 1607520
set row [expr {int(round(($cy - 21760) / 2720.0))}]
set cy [expr {21760 + $row * 2720}]
$cbuf setLocation $cx $cy
$cbuf setPlacementStatus PLACED
puts "TFIX4_CLKBUF loc=$cx,$cy macloc=$mx,$my"
lappend changed_insts $cbuf
lappend changed_nets clknet_leaf_6_sys_clk
lappend changed_nets tfix4_clk_net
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
  puts "TFIX4_PLACED [$i getName] [[$i getMaster] getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
foreach nn [lsort -unique $changed_nets] {
  set net [$block findNet $nn]
  if {$net eq "NULL" || [$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "TFIX4_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX4_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX4_COMPLETE"
exit
