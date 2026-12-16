foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
define_process_corner -ext_model_index 0 X
set_extraction_rules_file $env(STUDENT_MINI_PLATFORM_DIR)/rcx_patterns.rules
extract_parasitics
if {![file exists $env(STUDENT_MINI_SPEF)]} {
  write_spef $env(STUDENT_MINI_SPEF)
}
read_spef $env(STUDENT_MINI_SPEF)
puts "DETAIL_TIMING wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
puts "=== WORST FULL PATH 1"
report_checks -path_delay max -group_path_count 1 -format full -digits 4
puts "=== WORST FULL PATH 2"
report_checks -path_delay max -group_path_count 1 -endpoint_path_count 2 -format full -digits 4
puts "=== TOP ENDPOINTS"
report_checks -path_delay max -group_path_count 40 -format end -digits 4
exit
