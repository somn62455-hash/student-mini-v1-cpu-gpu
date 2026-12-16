read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.odb
set block [ord::get_db_block]
set cnt 0
array set masters {}
foreach i [$block getInsts] {
  lassign [$i getLocation] x y
  if {$x >= 4790000 && $x <= 4830000 && $y >= 1680000 && $y <= 1750000} {
    set m [[$i getMaster] getName]
    if {![info exists masters($m)]} { set masters($m) 0 }
    incr masters($m)
    incr cnt
    if {$cnt <= 15} { puts "GAPINST [$i getName] $m $x $y" }
  }
}
puts "GAP_TOTAL $cnt"
foreach m [lsort [array names masters]] { puts "GAPMASTER $m $masters($m)" }
exit
