foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
puts "HOLD_TIMING wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
set paths [find_timing_paths -path_delay min -group_path_count 80 -endpoint_path_count 1 -slack_max 0.35]
foreach p $paths {
  set sp [get_full_name [get_property $p startpoint]]
  set ep [get_full_name [get_property $p endpoint]]
  set sl [get_property $p slack]
  puts [format "MIN slack=%8.4f sp=%s ep=%s" $sl $sp $ep]
}
exit
