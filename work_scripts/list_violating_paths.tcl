foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
puts "LIST_TIMING wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
set paths [find_timing_paths -path_delay max -group_path_count 300 -endpoint_path_count 1 -slack_max 0.02]
set n 0
foreach p $paths {
  set sp [get_full_name [get_property $p startpoint]]
  set ep [get_full_name [get_property $p endpoint]]
  set sl [get_property $p slack]
  puts [format "PATH %3d slack=%8.4f sp=%s ep=%s" $n $sl $sp $ep]
  incr n
}
puts "PATH_COUNT $n"
if {[info exists env(DETAIL_EP)] && $env(DETAIL_EP) ne ""} {
  foreach p $paths {
    set epf [get_full_name [get_property $p endpoint]]
    if {[string match $env(DETAIL_EP) $epf]} {
      set ep [get_property $p endpoint]
      puts "=== DETAIL $epf"
      report_checks -path_delay max -to $ep -format full -fields {slew cap fanout} -digits 3
      break
    }
  }
}
exit
