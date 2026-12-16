#!/usr/bin/env bash
set -e
cd /home/nay/cpup3
if [ ! -d venv ]; then python3 -m venv venv; fi
source venv/bin/activate
export PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install -q --upgrade pip wheel setuptools
python -m pip index versions pythondata-cpu-vexriscv 2>&1 | head -3
python -m pip index versions litex 2>&1 | head -3
python -m pip index versions migen 2>&1 | head -3
python -m pip install -q litex litedram liteeth pythondata-cpu-vexriscv pythondata-software-picolibc pythondata-software-compiler-rt pythondata-misc-tapcfg
python -m pip list | grep -iE 'litex|migen|pythondata|litedram|liteeth'
