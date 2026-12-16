foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_dont_use $env(STUDENT_MINI_DONT_USE)
set_propagated_clock [all_clocks]
set_routing_layers -signal met1-met5 -clock met3-met5
set block [ord::get_db_block]
global_route -allow_congestion
estimate_parasitics -global_routing
puts "GRTEST_BEFORE wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
set pinned {}
foreach i [$block getInsts] {
  if {![[$i getMaster] isBlock]} { continue }
  foreach it [$i getITerms] {
    set net [$it getNet]
    if {$net eq "NULL" || [$net isSpecial]} { continue }
    set_dont_touch [get_nets -quiet [$net getName]]
    foreach other [$net getITerms] {
      set j [$other getInst]
      if {[[$j getMaster] isBlock] || [$j getPlacementStatus] ne "PLACED"} { continue }
      $j setDoNotTouch 1
      $j setPlacementStatus FIRM
      lappend pinned $j
    }
  }
}
global_route -start_incremental -allow_congestion
set m [expr {[info exists env(ECO_MARGIN)] ? $env(ECO_MARGIN) : 0.2}]
if {[catch {repair_timing -setup -setup_margin $m -sequence buffer -repair_tns 100} err]} {
  puts "GRTEST_BUFFER_ERR $err"
} else {
  puts "GRTEST_AFTER_BUFFER wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max]"
}
if {[catch {repair_timing -setup -setup_margin $m -sequence sizeup,swap,buffer -repair_tns 100} err2]} {
  puts "GRTEST_ALL_ERR $err2"
} else {
  puts "GRTEST_AFTER_ALL wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max]"
}
report_checks -path_delay max -group_path_count 20 -format end -digits 3
exit
