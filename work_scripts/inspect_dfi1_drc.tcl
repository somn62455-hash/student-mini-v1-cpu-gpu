read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1/5_1_grt.odb
set block [ord::get_db_block]
set net [$block findNet {mini_rom_bank_01._1028_}]
if {$net eq "NULL"} {
  puts "NET MISSING"
} else {
  puts "NET FOUND"
  set n 0
  foreach it [$net getITerms] {
    set inst [$it getInst]
    set m [$it getMTerm]
    lassign [$inst getLocation] x y
    puts "ITERM inst=[$inst getName] master=[[$inst getMaster] getName] mterm=[$m getName] loc=$x,$y orient=[$inst getOrient] dir=[$it getIoType]"
    incr n
  }
  puts "ITERM_COUNT $n"
  puts "NET_BBOX [$net getBBox]"
}
foreach spec {{1867.0 1717.0 1868.5 1718.5} {1870.5 1717.0 1872.5 1718.5}} {
  lassign $spec x1 y1 x2 y2
  puts "AREA $x1 $y1 $x2 $y2"
  set cnt 0
  foreach inst [$block getInsts] {
    lassign [$inst getLocation] x y
    set m [$inst getMaster]
    set w [$m getWidth]; set h [$m getHeight]
    if {$x < $x2*1000 && ($x+$w) > $x1*1000 && $y < $y2*1000 && ($y+$h) > $y1*1000} {
      puts "  INST [$inst getName] [[$m getName]] at $x,$y size ${w}x${h}"
      incr cnt
      if {$cnt > 20} break
    }
  }
}
# macro location
set mm [$block findInst {data_mem_quad0.0.0.storage.storage}]
puts "MACRO loc=[$mm getLocation] box=[$mm getBBox] orient=[$mm getOrient]"
exit
