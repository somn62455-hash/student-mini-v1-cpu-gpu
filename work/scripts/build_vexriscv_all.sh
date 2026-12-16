#!/usr/bin/env bash
set -e
rm -rf /home/nay/.ivy2/cache/org.scalactic/scalactic_2.11
cd /home/nay/cpup3/vexriscv-gen
export HOME=/home/nay
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
export PATH="$JAVA_HOME/bin:/home/nay/cpup3/tools/sbt/bin:$PATH"
export SBT_OPTS="-Xmx4G -Dsbt.supershell=false"
java -version 2>&1 | head -1
sbt -batch "runMain vexriscv.GenCoreDefault --iCacheSize=4096 --dCacheSize=4096 --csrPluginConfig=all --outputFile=VexRiscv_Full_4k_all" 2>&1 | tee /home/nay/cpup3/vexriscv-gen/build3.log | tail -20
ls -l VexRiscv_Full_4k_all.v
grep -c 'CsrPlugin_mcycle' VexRiscv_Full_4k_all.v
sha256sum VexRiscv_Full_4k_all.v
