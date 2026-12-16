#!/usr/bin/env bash
set -e
w=/home/nay/cpup3/work_gate/power_test
rm -rf "$w"; mkdir -p "$w"
python3 - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0,'/mnt/d/student-mini-v1-cpu-gpu/work/scripts')
import importlib.util
spec=importlib.util.spec_from_file_location('gp','/mnt/d/student-mini-v1-cpu-gpu/work/scripts/run_gate_power_flat.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
mac=Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib')
clean,n=m.strip_internal_power(mac.read_text())
Path('/home/nay/cpup3/work_gate/power_test/macro_clean.lib').write_text(clean)
print('removed',n)
PY
cat > "$w/test.tcl" <<'EOF'
read_liberty /home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty /home/nay/cpup3/work_gate/power_test/macro_clean.lib
read_db /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat8/4_1_cts.odb
read_sdc /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat8/4_cts.sdc
read_saif -scope TOP/cpu_student_mini_physical_top_asic /home/nay/cpup3/work_gate/w1out/window-0.saif
report_activity_annotation -report_unannotated > /home/nay/cpup3/work_gate/power_test/annotation.rpt
report_power -format json -digits 15 > /home/nay/cpup3/work_gate/power_test/power.json
report_power > /home/nay/cpup3/work_gate/power_test/power.rpt
EOF
cd "$w"
/home/soclab/.local/bin/openroad -exit -no_splash -threads 2 test.tcl > openroad.log 2>&1 || true
tail -20 openroad.log
head -30 annotation.rpt 2>/dev/null
head -c 600 power.json 2>/dev/null; echo
