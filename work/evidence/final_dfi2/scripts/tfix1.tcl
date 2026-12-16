read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_16]
if {$bufmaster eq "NULL"} { error "missing buf_16 master" }
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set k 0
set changed {}
proc add_buf {prevnet} {
  global block bufmaster k dx dy lx ly frac
  incr k
  set bname "tfix_buf_$k"
  set nname "tfix_net_$k"
  set buf [odb::dbInst_create $block $bufmaster $bname]
  set nn [odb::dbNet_create $block $nname]
  $nn setSigType SIGNAL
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
  puts "TFIX buf=$bname frac=$frac loc=$fx,$fy"
  return $nn
}
proc split_p2p {netname nbuf} {
  global block changed dx dy lx ly frac
  set net [$block findNet $netname]
  if {$net eq "NULL"} { error "missing net $netname" }
  set drv ""
  set load ""
  set nit 0
  foreach it [$net getITerms] {
    incr nit
    if {[$it isOutputSignal]} { set drv $it } else { set load $it }
  }
  if {$nit != 2 || $drv eq "" || $load eq ""} { error "net $netname not point-to-point nit=$nit" }
  set dinst [$drv getInst]
  set linst [$load getInst]
  lassign [$dinst getLocation] dx dy
  lassign [$linst getLocation] lx ly
  $load disconnect
  set prevnet $net
  for {set j 1} {$j <= $nbuf} {incr j} {
    set frac [expr {$j / double($nbuf + 1)}]
    set prevnet [add_buf $prevnet]
  }
  $load connect $prevnet
  lappend changed $netname
  puts "TFIX_SPLIT_P2P $netname nbuf=$nbuf"
}
proc split_multi {netname nbuf} {
  global block changed dx dy lx ly frac
  set net [$block findNet $netname]
  if {$net eq "NULL"} { error "missing net $netname" }
  set drv ""
  set loads {}
  foreach it [$net getITerms] {
    if {[$it isOutputSignal]} { set drv $it } else { lappend loads $it }
  }
  if {$drv eq "" || [llength $loads] == 0} { error "net $netname bad multi" }
  set dinst [$drv getInst]
  lassign [$dinst getLocation] dx dy
  set sx 0; set sy 0
  foreach it $loads {
    lassign [[$it getInst] getLocation] x y
    set sx [expr {$sx + $x}]; set sy [expr {$sy + $y}]
  }
  set lx [expr {$sx / [llength $loads]}]
  set ly [expr {$sy / [llength $loads]}]
  foreach it $loads { $it disconnect }
  set prevnet $net
  for {set j 1} {$j <= $nbuf} {incr j} {
    set frac [expr {$j / double($nbuf + 1)}]
    set prevnet [add_buf $prevnet]
  }
  foreach it $loads { $it connect $prevnet }
  lappend changed $netname
  puts "TFIX_SPLIT_MULTI $netname loads=[llength $loads] nbuf=$nbuf"
}
split_p2p {_16445_} 2
split_p2p {net29316} 2
split_multi {builder_grant} 1
set fixed {}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[string match tfix_buf_* [$i getName]]} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach i [$block getInsts] {
  if {![string match tfix_buf_* [$i getName]]} { continue }
  puts "TFIX_PLACED [$i getName] loc=[$i getLocation] status=[$i getPlacementStatus]"
}
foreach nn $changed {
  set net [$block findNet $nn]
  set w [$net getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
for {set j 1} {$j <= $k} {incr j} {
  set net [$block findNet "tfix_net_$j"]
  if {$net ne "NULL"} {
    set w [$net getWire]
    if {$w ne "NULL"} { odb::dbWire_destroy $w }
  }
}
global_route -end_incremental -allow_congestion
puts "TFIX_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "TFIX_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "TFIX_COMPLETE"
exit
