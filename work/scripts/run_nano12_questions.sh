#!/usr/bin/env bash
set -euo pipefail
cd /home/nay/cpup3/work_nano12
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/nano12_run_questions.py --jobs 2 "$@" > /home/nay/cpup3/work_nano12/run_questions.log 2>&1
rc=$?
echo "NANO12_RUN_RC=$rc" >> /home/nay/cpup3/work_nano12/run_questions.log
exit $rc
