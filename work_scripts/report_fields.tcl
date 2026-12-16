foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
puts "READ_SPEF wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
foreach pin $env(TIMING_PINS) {
  puts "=== PATH TO $pin"
  set p [get_pins -quiet $pin]
  puts "PIN_OBJ $p"
  if {$p ne ""} {
    report_checks -path_delay max -to $p -format full -fields {slew cap fanout} -digits 3
  }
}
puts "=== TOP30 FIELDS"
report_checks -path_delay max -group_path_count 30 -format end -fields {slew cap fanout} -digits 3
exit
