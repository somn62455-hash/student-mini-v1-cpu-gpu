foreach lib $::env(PWR_LIBS) { read_liberty $lib }
foreach f $::env(PWR_BLOCK_NETS) { read_verilog $f }
read_verilog $::env(PWR_TOP_NET)
link_design vortex_physical_top
read_sdc $::env(PWR_SDC)
set_propagated_clock [all_clocks]
read_spef $::env(PWR_TOP_SPEF)
foreach {inst spef} $::env(PWR_BLOCK_SPEFS) { read_spef -path $inst $spef }
read_saif -scope $::env(PWR_SAIF_SCOPE) $::env(PWR_SAIF)
report_activity_annotation > $::env(PWR_OUT)/annotation.rpt
report_power -format json -digits 15 > $::env(PWR_OUT)/power.json
report_power > $::env(PWR_OUT)/power.rpt
puts "PWR_DONE"
