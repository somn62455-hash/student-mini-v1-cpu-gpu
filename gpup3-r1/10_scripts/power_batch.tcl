foreach lib $::env(PWR_LIBS) { read_liberty $lib }
foreach f $::env(PWR_BLOCK_NETS) { read_verilog $f }
read_verilog $::env(PWR_TOP_NET)
link_design vortex_physical_top
read_sdc $::env(PWR_SDC)
set_propagated_clock [all_clocks]
read_spef $::env(PWR_TOP_SPEF)
foreach {inst spef} $::env(PWR_BLOCK_SPEFS) { read_spef -path $inst $spef }
foreach {label saif out} $::env(PWR_ITEMS) {
  file mkdir $out
  read_saif -scope $::env(PWR_SAIF_SCOPE) $saif
  report_activity_annotation > $out/annotation.rpt
  report_power -format json -digits 15 > $out/power.json
  report_power > $out/power.rpt
  puts "PWR_DONE $label"
  flush stdout
}
