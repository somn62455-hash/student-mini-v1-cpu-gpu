#!/usr/bin/env bash
set -e
OUT=/home/nay/cpup3/work_gate/verilator_pre_report.json
STATES=/home/nay/cpup3/work_gate/states_dfi_pre
mkdir -p "$STATES"
WORK=/home/nay/cpup3/work_gate/vsim_dfi_pre
python3 - "$WORK" "$STATES" "$OUT" > /home/nay/cpup3/work_gate/verilator_pre_cmd.sh <<'PY'
import json,sys,shlex
work=sys.argv[1]; states=sys.argv[2]; out=sys.argv[3]
sw=json.load(open('/home/nay/cpup3/work_gate/selected_windows_dfi.json'))
args=['/usr/bin/time','-v',f'{work}/obj/Vgate_tb','/home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt',out]
for sel in sw['selected']:
    args += ['--dump-state-at', f"{sel['begin']}:{states}/win_{sel['window']}.state"]
print(' '.join(shlex.quote(a) for a in args) + ' > /home/nay/cpup3/work_gate/verilator_pre.log 2> /home/nay/cpup3/work_gate/verilator_pre.time')
PY
bash /home/nay/cpup3/work_gate/verilator_pre_cmd.sh
cat "$OUT"
echo
grep -E 'Elapsed|User time|Maximum resident' /home/nay/cpup3/work_gate/verilator_pre.time
