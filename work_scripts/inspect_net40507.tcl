read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.antfix4.odb
set block [ord::get_db_block]
foreach net [$block getNets] {
  set nm [$net getName]
  if {[string first "data_port_dat_w" $nm] >= 0 && [string first "25" $nm] >= 0} {
    puts "NET $nm iterms=[llength [$net getITerms]] bterms=[llength [$net getBTerms]]"
    foreach it [$net getITerms] {
      set inst [$it getInst]
      set m [[$inst getMaster] getName]
      set p [[$it getMTerm] getName]
      puts "  IT inst=[$inst getName] master=$m pin=$p out=[$it isOutputSignal] loc=[$inst getLocation]"
    }
  }
}
exit
