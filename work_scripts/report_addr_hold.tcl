foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
set p [get_pins -quiet {data_mem_quad0.0.0.storage.storage/addr0[2]}]
puts "PINOBJ $p"
report_checks -path_delay min -to $p -format full -fields {input_pins slew cap fanout} -digits 3
exit
