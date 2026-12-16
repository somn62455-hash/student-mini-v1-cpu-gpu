foreach lib $env(STUDENT_MINI_LIBS) { read_liberty $lib }
read_db $env(STUDENT_MINI_ODB)
read_sdc $env(STUDENT_MINI_SDC)
source $env(STUDENT_MINI_PLATFORM_DIR)/setRC.tcl
set_propagated_clock [all_clocks]
read_spef $env(STUDENT_MINI_SPEF)
puts "THREE_TIMING wns=[sta::worst_slack -max] tns=[sta::total_negative_slack -max] hold=[sta::worst_slack -min]"
set paths [find_timing_paths -path_delay max -group_path_count 200 -endpoint_path_count 1 -slack_max 0.0]
set wanted {data_mem_quad0.0.0.storage.storage/wmask0[12] VexRiscv.dBus_cmd_payload_address[22]$_DFFE_PP_/DE mini_rom_bank_01.data[7]$_DFF_P_/D mini_rom_bank_06.data[8]$_DFF_P_/D}
foreach p $paths {
  set epf [get_full_name [get_property $p endpoint]]
  if {[lsearch -exact $wanted $epf] >= 0} {
    set ep [get_property $p endpoint]
    puts "=== DETAIL $epf slack=[get_property $p slack]"
    report_checks -path_delay max -to $ep -format full -fields {input_pins slew cap fanout} -digits 3
  }
}
exit
