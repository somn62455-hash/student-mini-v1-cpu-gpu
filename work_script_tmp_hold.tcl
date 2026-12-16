foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
puts "MACRO_HOLD start"
set cell [get_cells {data_mem_quad0.0.0.storage.storage}]
puts "CELL $cell"
set pins [get_pins -of_objects $cell]
puts "NPINS [llength $pins]"
report_checks -path_delay min -to $pins -group_path_count 15 -format end -digits 3
exit
