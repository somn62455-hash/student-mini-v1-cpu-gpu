read_db $env(IN_ODB)
set block [ord::get_db_block]
set n 0
foreach inst [$block getInsts] {
  if {[[$inst getMaster] getType] ne "BLOCK"} { continue }
  lassign [$inst getLocation] x y
  set x1 [ord::dbu_to_microns [expr {$x + 123000}]]
  set y1 [ord::dbu_to_microns [expr {$y + 1000}]]
  set x2 [ord::dbu_to_microns [expr {$x + 1020000}]]
  set y2 [ord::dbu_to_microns [expr {$y + 597000}]]
  create_obstruction -layer met3 -region [list $x1 $y1 $x2 $y2]
  puts "OBSTRUCTION [$inst getName] $x1 $y1 $x2 $y2"
  incr n
}
puts "ADDED_OBSTRUCTIONS $n"
write_db $env(OUT_ODB)
puts "OBSTRUCTION_COMPLETE"
exit
