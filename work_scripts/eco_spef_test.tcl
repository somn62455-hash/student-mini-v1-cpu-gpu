foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_dont_use $env(STUDENT_MINI_DONT_USE)
set_propagated_clock [all_clocks]
set_routing_layers -signal met1-met5 -clock met3-met5
global_route -allow_congestion
read_spef $env(STUDENT_MINI_SPEF)
puts "TEST_BEFORE wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
set margin [expr {[info exists env(ECO_MARGIN)] ? $env(ECO_MARGIN) : 0.1}]
repair_timing -setup -setup_margin $margin -sequence sizeup,swap,buffer -repair_tns 100
puts "TEST_AFTER wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
report_checks -path_delay max -group_path_count 15 -format end -digits 3
exit
