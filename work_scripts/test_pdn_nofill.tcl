read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/6_final.odb
set block [ord::get_db_block]
puts "TEST_PDN start"
if {[catch {check_power_grid -net VSS} e1]} { puts "TEST_PDN VSS_ORIG_FAIL [string range $e1 0 100]" } else { puts "TEST_PDN VSS_ORIG_PASS" }
if {[catch {check_power_grid -net VDD} e2]} { puts "TEST_PDN VDD_ORIG_FAIL [string range $e2 0 100]" } else { puts "TEST_PDN VDD_ORIG_PASS" }
set n 0
foreach i [$block getInsts] {
  set m [[$i getMaster] getName]
  if {[string match sky130_fd_sc_hd__fill_* $m]} {
    odb::dbInst_destroy $i
    incr n
  }
}
puts "TEST_PDN deleted_fillers $n"
if {[catch {check_power_grid -net VSS} e3]} { puts "TEST_PDN VSS_NOFILL_FAIL [string range $e3 0 100]" } else { puts "TEST_PDN VSS_NOFILL_PASS" }
if {[catch {check_power_grid -net VDD} e4]} { puts "TEST_PDN VDD_NOFILL_FAIL [string range $e4 0 100]" } else { puts "TEST_PDN VDD_NOFILL_PASS" }
exit
