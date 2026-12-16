#!/usr/bin/env bash
set -e
mkdir -p /mnt/d/cpup3/home
mv /home/nay/cpup3/vexriscv-gen /mnt/d/cpup3/vexriscv-gen
ln -s /mnt/d/cpup3/vexriscv-gen /home/nay/cpup3/vexriscv-gen
for c in .ivy2 .sbt; do
  if [ -d "/home/nay/$c" ] && [ ! -L "/home/nay/$c" ]; then
    mv "/home/nay/$c" "/mnt/d/cpup3/home/$c"
    ln -s "/mnt/d/cpup3/home/$c" "/home/nay/$c"
  fi
done
ls -ld /home/nay/cpup3/vexriscv-gen /home/nay/.ivy2 /home/nay/.sbt
du -sh /mnt/d/cpup3
