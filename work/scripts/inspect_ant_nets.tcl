read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.odb
set block [ord::get_db_block]
foreach nn {net27721 net42080} {
  set net [$block findNet $nn]
  puts "==== NET $nn"
  if {$net eq "NULL"} { puts "MISSING"; continue }
  puts "sigtype=[$net getSigType] special=[$net isSpecial] iterms=[llength [$net getITerms]] bterms=[llength [$net getBTerms]]"
  set diodes {}
  set others 0
  foreach it [$net getITerms] {
    set inst [$it getInst]
    set instname [$inst getName]
    set m [[$inst getMaster] getName]
    set p [[$it getMTerm] getName]
    lassign [$inst getLocation] x y
    if {[string match *diode* $m]} {
      lappend diodes "$instname@$x,$y"
    } else {
      incr others
      if {[string match *dfxtp* $m] && $p eq "D"} {
        puts "  DFF_D $instname $m $x $y"
      }
      if {[$it isOutputSignal]} {
        puts "  OUT $instname $p $m $x $y"
      }
    }
  }
  puts "diodes=[llength $diodes] others=$others"
  puts "  first diodes: [lrange $diodes 0 5]"
  puts "  last diodes: [lrange $diodes end-2 end]"
}
exit
