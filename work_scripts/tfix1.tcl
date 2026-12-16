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
proc split_net {netname nbuf} {
  global block bufmaster k changed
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
    incr k
    set bname "tfix_buf_$k"
    set nname "tfix_net_$k"
    set buf [odb::dbInst_create $block $bufmaster $bname]
    set nn [odb::dbNet_create $block $nname]
    $nn setSigType SIGNAL
    set fx [expr {int(round($dx + ($lx - $dx) * $j / double($nbuf + 1)))}]
    set fy [expr {int(round($dy + ($ly - $dy) * $j / double($nbuf + 1)))}]
    set row [expr {int(round(($fy - 21760) / 2720.0))}]
    set fy [expr {21760 + $row * 2720}]
    $buf setLocation $fx $fy
    $buf setPlacementStatus PLACED
    [$buf findITerm A] connect $prevnet
    [$buf findITerm X] connect $nn
    foreach p {VPWR VPB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
    foreach p {VGND VNB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
    puts "TFIX $netname buf=$bname frac=$j/[expr {$nbuf+1}] loc=$fx,$fy"
    set prevnet $nn
  }
  $load connect $prevnet
  lappend changed $netname
}
split_net {_16445_} 2
split_net {net29316} 2
split_net {builder_grant} 1
split_net {net41374} 2
split_net {net41373} 2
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
# destroy old detailed wires of all changed (original and new) nets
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
