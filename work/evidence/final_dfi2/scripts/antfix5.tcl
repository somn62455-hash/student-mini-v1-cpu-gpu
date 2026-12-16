read_db $env(STUDENT_MINI_ODB)
set block [ord::get_db_block]
set db [ord::get_db]
set max_layer $env(STUDENT_MINI_MAX_LAYER)
set_routing_layers -signal met1-$max_layer -clock met3-$max_layer
global_route -start_incremental -allow_congestion
set bufmaster [$db findMaster sky130_fd_sc_hd__buf_16]
if {$bufmaster eq "NULL"} { error "missing buf_16" }
set dinst [$block findInst _46606_]
if {$dinst eq "NULL"} { error "missing _46606_" }
set dit [$dinst findITerm Y]
if {$dit eq "NULL"} { error "missing Y" }
set net [$dit getNet]
if {$net eq "NULL"} { error "missing net" }
puts "ANTFIX5 net=[$net getName] iterms=[llength [$net getITerms]]"
set drv ""
set loads {}
foreach it [$net getITerms] {
  if {[$it isOutputSignal]} { set drv $it } else { lappend loads $it }
}
if {$drv eq "" || [llength $loads] == 0} { error "bad net" }
lassign [$dinst getLocation] dx dy
set sx 0; set sy 0
foreach it $loads {
  lassign [[$it getInst] getLocation] x y
  set sx [expr {$sx + $x}]; set sy [expr {$sy + $y}]
}
set lx [expr {$sx / [llength $loads]}]
set ly [expr {$sy / [llength $loads]}]
puts "ANTFIX5 drv=$dx,$dy loadcentroid=$lx,$ly loads=[llength $loads]"
foreach it $loads { $it disconnect }
set prevnet $net
set newnets {}
for {set j 1} {$j <= 3} {incr j} {
  set bname "antfix5_buf_$j"
  set nname "antfix5_net_$j"
  set buf [odb::dbInst_create $block $bufmaster $bname]
  set nn [odb::dbNet_create $block $nname]
  $nn setSigType SIGNAL
  set frac [expr {$j / 4.0}]
  set fx [expr {int(round($dx + ($lx - $dx) * $frac))}]
  set fy [expr {int(round($dy + ($ly - $dy) * $frac))}]
  set row [expr {int(round(($fy - 21760) / 2720.0))}]
  set fy [expr {21760 + $row * 2720}]
  set fx [expr {20240 + int(round(($fx - 20240) / 460.0)) * 460}]
  $buf setLocation $fx $fy
  $buf setPlacementStatus PLACED
  [$buf findITerm A] connect $prevnet
  [$buf findITerm X] connect $nn
  foreach p {VPWR VPB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VDD] } }
  foreach p {VGND VNB} { set t [$buf findITerm $p]; if {$t ne "NULL"} { $t connect [$block findNet VSS] } }
  puts "ANTFIX5_BUF $bname frac=$frac loc=$fx,$fy"
  lappend newnets $nname
  set prevnet $nn
}
foreach it $loads { $it connect $prevnet }
set fixed {}
set bnames {antfix5_buf_1 antfix5_buf_2 antfix5_buf_3}
foreach i [$block getInsts] {
  if {[$i getPlacementStatus] ne "PLACED"} { continue }
  if {[lsearch -exact $bnames [$i getName]] >= 0} { continue }
  $i setPlacementStatus FIRM
  lappend fixed $i
}
detailed_placement
check_placement
foreach i $fixed { $i setPlacementStatus PLACED }
foreach bn $bnames {
  set bi [$block findInst $bn]
  puts "ANTFIX5_PLACED $bn loc=[$bi getLocation] status=[$bi getPlacementStatus]"
}
set allnets [concat [list [$net getName]] $newnets]
foreach nn $allnets {
  set n2 [$block findNet $nn]
  if {$n2 eq "NULL" || [$n2 isSpecial]} { continue }
  set w [$n2 getWire]
  if {$w ne "NULL"} { odb::dbWire_destroy $w }
}
global_route -end_incremental -allow_congestion
puts "ANTFIX5_GRT_DONE"
detailed_route -output_drc $env(STUDENT_MINI_DRC) -output_maze $env(STUDENT_MINI_MAZE) -droute_end_iter 64 -verbose 1
set ant [check_antennas -report_file $env(STUDENT_MINI_ANT)]
puts "ANTFIX5_ANTENNA_NETS $ant"
write_db $env(STUDENT_MINI_OUT)
puts "ANTFIX5_COMPLETE"
exit
