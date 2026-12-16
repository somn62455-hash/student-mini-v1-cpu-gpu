#!/usr/bin/env bash
set -u
FLOW=/home/nay/cpup3/tools/orfs/flow
V=hierflat_dfi2
D=cpu_student_mini_physical_top_asic
RES=$FLOW/results/sky130hd/$D/$V
REP=$FLOW/reports/sky130hd/$D/$V
LOG=$FLOW/logs/sky130hd/$D/$V
OUT=/home/nay/cpup3/work_phys/final_dfi2
mkdir -p "$OUT"
STUDENT_MINI_ROUTE_ODB=$RES/6_final.odb /home/soclab/.local/bin/openroad -exit -no_splash \
  /home/nay/cpup3/opt/sources/integration/student-mini/audit_platform_route.tcl > "$OUT/audit_route.log" 2>&1
echo audit_route_rc=$?
grep -E 'PLATFORM_AUDIT_' "$OUT/audit_route.log" | tail -12
python3 - "$RES" "$REP" "$LOG" "$OUT" > "$OUT/final_summary.json" <<'PY'
import json, re, sys
from pathlib import Path
res, rep, log, out = map(Path, sys.argv[1:5])
repj = json.loads((log/'6_report.json').read_text())
keys = ['finish__timing__setup__ws','finish__timing__hold__ws','finish__timing__setup__tns','finish__timing__hold__tns',
        'finish__design__instance__area','finish__design__instance__area__stdcell','finish__design__instance__area__macros',
        'finish__design__instance__count__stdcell','finish__design__instance__count__macros','finish__design__die__area',
        'finish__design__core__area','finish__power__total','finish__timing__fmax',
        'finish__design__instance__area__class:sequential_cell','finish__design__instance__area__class:antenna_cell',
        'finish__design__instance__area__class:fill_cell','finish__design__instance__area__class:tap_cell',
        'finish__design__instance__area__class:clock_buffer','finish__design__instance__area__class:timing_repair_buffer']
data = {k: repj.get(k) for k in keys if k in repj}
data['raw_keys_present'] = len(repj)
data['drc_report_bytes'] = (rep/'5_route_drc.rpt').stat().st_size if (rep/'5_route_drc.rpt').exists() else None
data['antenna_report_bytes'] = (rep/'drt_antennas.log').stat().st_size if (rep/'drt_antennas.log').exists() else None
for ext in ('v','sdc','def','odb','spef'):
    p = res/f'6_final.{ext}'
    data[f'6_final.{ext}_bytes'] = p.stat().st_size if p.exists() else None
print(json.dumps(data, indent=2))
PY
cat "$OUT/final_summary.json"
