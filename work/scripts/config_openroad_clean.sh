#!/usr/bin/env bash
set -e
rm -rf /home/nay/cpup3/tools/orfs/tools/OpenROAD/build_clean
cd /home/nay/cpup3/tools/orfs/tools/OpenROAD
export HOME=/home/nay
export CMAKE_PREFIX_PATH="/home/nay/cpup3/tools/localdeps:/usr/lib/x86_64-linux-gnu/cmake/lemon:/usr:/home/nay/cpup3/tools/ortools/lib/cmake"
cmake -S . -B build_clean -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$CMAKE_PREFIX_PATH" \
  -Dortools_DIR=/home/nay/cpup3/tools/ortools/lib/cmake/ortools -DProtobuf_DIR=/home/nay/cpup3/tools/ortools/lib/cmake/protobuf -Dutf8_range_DIR=/home/nay/cpup3/tools/ortools/lib/cmake/utf8_range \
  -DCUDD_DIR=/home/nay/cpup3/tools/cudd -DENABLE_TESTS=OFF -DBUILD_TESTS=OFF -DBUILD_PYTHON=OFF -DLINK_TIME_OPTIMIZATION=OFF \
  > /home/nay/cpup3/openroad_clean_config.log 2>&1 || { tail -35 /home/nay/cpup3/openroad_clean_config.log; exit 1; }
grep -aE 'fmt|spdlog|absl:|OR-Tools|Python Bindings|Tests Enabled|LEMON|CUDD' /home/nay/cpup3/openroad_clean_config.log | head -25
