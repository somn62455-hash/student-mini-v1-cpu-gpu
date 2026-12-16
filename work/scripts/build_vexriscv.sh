#!/usr/bin/env bash
set -e
cd /home/nay/cpup3/vexriscv-gen
export HOME=/home/nay
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
export PATH=$JAVA_HOME/bin:/home/nay/cpup3/tools/sbt/bin:$PATH
export SBT_OPTS="-Xmx4G -Dsbt.supershell=false"
java -version 2>&1 | head -1
sbt -batch "runMain vexriscv.GenCoreDefault --iCacheSize=4096 --dCacheSize=4096 --outputFile=VexRiscv_Full_4k" 2>&1 | tee /home/nay/cpup3/vexriscv-gen/build2.log | tail -25
ls -l VexRiscv_Full_4k.v 2>/dev/null || true
sha256sum VexRiscv_Full_4k.v 2>/dev/null || true
