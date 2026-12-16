read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.odb
set block [ord::get_db_block]
set tech [ord::get_db_tech]
set n 0
foreach o [$block getObstructions] {
  odb::dbObstruction_destroy $o
  incr n
}
puts "PDNFIX deleted_obstructions $n"
set net [$block findNet VSS]
puts "PDNFIX net=$net swires_before=[llength [$net getSWires]]"
set layer [$tech findLayer met4]
puts "PDNFIX layer=$layer"
set swire [odb::dbSWire_create $net "ROUTED"]
puts "PDNFIX swire=$swire"
set sbox [odb::dbSBox_create $swire $layer 4807580 1677000 4809180 1687000 "STRIPE"]
puts "PDNFIX sbox=$sbox"
puts "PDNFIX swires_after=[llength [$net getSWires]]"
if {[catch {check_power_grid -net VDD} e1]} { puts "PDNFIX VDD_FAIL [string range $e1 0 200]" } else { puts "PDNFIX VDD_PASS" }
if {[catch {check_power_grid -net VSS} e2]} { puts "PDNFIX VSS_FAIL [string range $e2 0 200]" } else { puts "PDNFIX VSS_PASS" }
puts "PDNFIX BRIDGE x1=4807580 y1=1677000 x2=4809180 y2=1687000"
puts "PDNFIX DONE"
exit
