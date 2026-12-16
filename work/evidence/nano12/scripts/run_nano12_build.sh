#!/usr/bin/env bash
set -euo pipefail
cd /home/nay/cpup3/opt/sources
export PATH=/home/nay/cpup3/venv/bin:$PATH
export VIRTUAL_ENV=/home/nay/cpup3/venv
export PYTHON=/home/nay/cpup3/venv/bin/python
export COURSE_ROOT=/home/nay/cpup3/opt/sources
export COURSE_NATIVE_IMAGE_DIR=/home/nay/cpup3/work_nano12/image
export COURSE_VERILATOR_BIN=/home/soclab/tools/verilator-5.040/bin/verilator
export MAKEFLAGS=-j4
mkdir -p /home/nay/cpup3/work_nano12
/home/nay/cpup3/venv/bin/python /mnt/d/student-mini-v1-cpu-gpu/work/scripts/nano12_build_v2.py 你好呀 > /home/nay/cpup3/work_nano12/build_driver.log 2>&1
rc=$?
echo "NANO12_BUILD_RC=$rc" >> /home/nay/cpup3/work_nano12/build_driver.log
exit $rc
