read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.tfix4.odb
set block [ord::get_db_block]
set inst [$block findInst _26794_]
puts "INST [[$inst getMaster] getName] loc=[$inst getLocation]"
foreach it [$inst getITerms] {
  set net [$it getNet]
  set nn ""
  if {$net ne "NULL"} { set nn [$net getName] }
  puts "IT [[$it getMTerm] getName] dir=[$it isOutputSignal] net=$nn"
}
exit
