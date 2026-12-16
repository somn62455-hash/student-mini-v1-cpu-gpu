#!/usr/bin/env bash
set -e
cd /home/nay/cpup3/tools/orfs
export HOME=/home/nay
export CMAKE_PREFIX_PATH="/home/nay/cpup3/tools/ortools:/usr/lib/x86_64-linux-gnu/cmake/lemon"
./build_openroad.sh --local --threads 4 --openroad-args " -D CUDD_DIR=/home/nay/cpup3/tools/cudd -D ENABLE_TESTS=OFF -D BUILD_TESTS=OFF" > /home/nay/cpup3/openroad_build10.log 2>&1
echo DONE
tail -20 /home/nay/cpup3/openroad_build10.log
