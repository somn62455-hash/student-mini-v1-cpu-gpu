read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_16]
if {$bufmaster eq "NULL"} { error "missing buf_16 master" }
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set changed_insts {}
set changed_nets {}
set swaps {
  {_26803_ sky130_fd_sc_hd__o21ai_4}
  {_26804_ sky130_fd_sc_hd__xnor2_4}
  {wire43423 sky130_fd_sc_hd__buf_6}
  {mini_rom_bank_01._2958_ sky130_fd_sc_hd__nor2b_4}
}
foreach pair $swaps {
  lassign $pair iname mname
  set inst [$block findInst $iname]
  if {$inst eq "NULL"} { error "missing inst $iname" }
  set master [$db findMaster $mname]
  if {$master eq "NULL"} { error "missing master $mname" }
  puts "TFIX2_SWAP $iname [[$inst getMaster] getName] -> $mname loc=[$inst getLocation]"
  $inst swapMaster $master
  lappend changed_insts $inst
  foreach it [$inst getITerms] {
    set net [$it getNet]
    if {$net ne "NULL" && ![$net isSpecial]} { lappend changed_nets [$net getName] }
  }
}
# split net27877 (driver place27878/X -> mini_rom_bank_06.data[8] D) with 2 buf16
set net [$block findNet net27877]
if {$net eq "NULL"} { error "missing net27877" }
set drv ""
set loads {}
foreach it [$net getITerms] {
  if {[$it isOutputSignal]} { set drv $it } else { lappend loads $it }
}
if {$drv eq "" || [llength $loads] == 0} { error "net27877 bad" }
set dinst [$drv getInst]
lassign [$dinst getLocation] dx dy
set sx 0; set sy 0
foreach it $loads {
  lassign [[$it getInst] getLocation] x y
  set sx [expr {$sx + $x}]; set sy [expr {$sy + $y}]
}
set lx [expr {$sx / [llength $loads]}]
set ly [expr {$sy / [llength $loads]}]
puts "TFIX2_SPLIT net27877 loads=[llength $loads] drvloc=$dx,$dy loadcentroid=$lx,$ly"
foreach it $loads { $it disconnect }
set prevnet $net
for {set j 1} {$j <= 2} {incr j} {
  set bname "tfix2_buf_$j"
  set nname "tfix2_net_$j"
  set buf [odb::dbInst_create $block $bufmaster $bname]
  set nn [odb::dbNet_create $block $nname]
  $nn setSigType SIGNAL
  set frac [expr {$j / 3.0}]
  set fx [expr {int(round($dx + ($lx - $dx) * $frac))}]
  set fy [expr {int(round($dy + ($ly - $dy) * $frac))}]
  set row [expr {int(round(($fy - 21760) / 2720.0))}]
  set fy [expr {21760 + $row * 2720}]
  $buf setLocation $fx $fy
  $buf setPlacementStatus PLACED
  [$buf findITerm A] connect $prevnet
  [$buf findITerm X] connect $nn
  foreach p {VPWR VPB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
  foreach p {VGND VNB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
  puts "TFIX2_BUF $bname frac=$frac loc=$fx,$fy"
  lappend changed_insts $buf
  lappend changed_nets $nname
  set prevnet $nn
}
foreach it $loads { $it connect $prevnet }
lappend changed_nets net27877
# legalize only changed/new instances
set swap_names {}
foreach i $changed_insts {
  if {![string match tfix2_buf_* [$i getName]]} { lappend swap_names [$i getName] }
}
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  set nm [$i getName]
  if {[string match tfix2_buf_* $nm] || [lsearch -exact $swap_names $nm] >= 0} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach i $changed_insts {
  puts "TFIX2_PLACED [$i getName] [[$i getMaster] getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
set uniq [lsort -unique $changed_nets]
foreach nn $uniq {
  set net [$block findNet $nn]
  if {$net eq "NULL"} { continue }
  if {[$net isSpecial]} { continue }
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "TFIX2_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX2_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX2_COMPLETE"
exit
