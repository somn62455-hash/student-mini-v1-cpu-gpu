#!/usr/bin/env bash
d=/home/nay/cpup3/venv/lib/python3.14/site-packages/pythondata_cpu_vexriscv/verilog
cat "$d/build.sbt"
grep -n 'object GenCoreDefault\|iCacheSize\|dCacheSize\|def main' "$d/src/main/scala/vexriscv/GenCoreDefault.scala" | head -30
