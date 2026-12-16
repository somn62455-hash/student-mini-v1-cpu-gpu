read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.tfix3.odb
set block [ord::get_db_block]
proc show_clk {instname pinname} {
  global block
  set inst [$block findInst $instname]
  if {$inst eq "NULL"} { puts "CLK inst $instname missing"; return }
  set it [$inst findITerm $pinname]
  if {$it eq "NULL"} { puts "CLK pin $pinname missing"; return }
  set net [$it getNet]
  puts "CLK $instname/$pinname net=[$net getName] iterms=[llength [$net getITerms]] special=[$net isSpecial]"
  foreach o [$net getITerms] {
    set oi [$o getInst]
    puts "   SINK [$oi getName]/[[$o getMTerm] getName] master=[[$oi getMaster] getName] loc=[$oi getLocation]"
  }
}
show_clk {data_mem_quad0.0.0.storage.storage} clk0
show_clk {data_mem_quad0.0.0.storage.storage} clk1
show_clk {tag_mem.0.0.storage.storage} clk1
show_clk {tag_mem.0.0.storage.storage} clk0
exit
