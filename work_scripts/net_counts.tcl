read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.eco1.odb
set block [ord::get_db_block]
foreach nn {_16445_ net29316 net29314 builder_grant net41374 net41373 net39881 net39878 net39877 net39832 net39831 net39830} {
  set net [$block findNet $nn]
  if {$net eq "NULL"} { puts "NET $nn MISSING"; continue }
  set n 0; set drv 0; set loads {}
  foreach it [$net getITerms] {
    incr n
    if {[$it isOutputSignal]} { incr drv } else { lappend loads [format "%s/%s @%s" [[$it getInst] getName] [[$it getMTerm] getName] [[$it getInst] getLocation]] }
  }
  puts "NET $nn iterms=$n drv=$drv loads=[llength $loads] first=[lrange $loads 0 3]"
}
exit
