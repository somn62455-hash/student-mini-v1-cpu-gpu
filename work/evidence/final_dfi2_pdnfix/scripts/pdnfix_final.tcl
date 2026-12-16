# Minimal post-route PDN repair applied as PRE_FINAL_REPORT_TCL after
# loading 6_1_fill.odb (before 6_final.odb is written).
#
# 1. Remove the 13 artificial met3 macro-hull routing obstructions that were
#    only needed during global/detail routing; they cause PSM-0043/PSM-0069
#    on VDD in the final ODB audit.
# 2. Bridge the isolated short VSS met4 stripe segment (x=4808.38um,
#    y=1686.16..1741.04um) to the adjacent lower VSS met4 segment
#    (y=1610.00..1681.20um) with a new VSS met4 rectangle spanning
#    x=4807.58..4809.18um, y=1677.0..1687.0um (overlaps both segments).
#    The lower segment is already tied to the main VSS grid via the met5
#    VSS stripe at y=1671.76um.  No signal routes or logic are changed.

set block [ord::get_db_block]
set tech [ord::get_db_tech]

set n 0
foreach o [$block getObstructions] {
  odb::dbObstruction_destroy $o
  incr n
}
puts "PDNFIX deleted_obstructions $n"

set net [$block findNet VSS]
if {$net eq "NULL"} {
  error "PDNFIX VSS net not found"
}
set layer [$tech findLayer met4]
if {$layer eq "NULL"} {
  error "PDNFIX met4 layer not found"
}
set swire [odb::dbSWire_create $net "ROUTED"]
set sbox [odb::dbSBox_create $swire $layer 4807580 1677000 4809180 1687000 "STRIPE"]
puts "PDNFIX added_vss_bridge swire=$swire sbox=$sbox"
if {$sbox eq "NULL"} {
  error "PDNFIX failed to create VSS met4 bridge"
}
puts "PDNFIX swires_after=[llength [$net getSWires]]"
