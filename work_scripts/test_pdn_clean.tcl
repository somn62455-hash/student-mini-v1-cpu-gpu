read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.odb
set db [ord::get_db]
set block [ord::get_db_block]
set obs [$block getObstructions]
foreach o $obs { odb::dbObstruction_destroy $o }
puts "PDNTEST deleted_obstructions [llength $obs]"
set n 0
foreach i [$block getInsts] {
  set m [[$i getMaster] getName]
  if {[string match sky130_fd_sc_hd__fill_* $m]} {
    odb::dbInst_destroy $i
    incr n
  }
}
puts "PDNTEST deleted_fillers $n"
if {[catch {check_power_grid -net VDD} e1]} { puts "PDNTEST VDD_FAIL [string range $e1 0 160]" } else { puts "PDNTEST VDD_PASS" }
if {[catch {check_power_grid -net VSS} e2]} { puts "PDNTEST VSS_FAIL [string range $e2 0 160]" } else { puts "PDNTEST VSS_PASS" }
exit
