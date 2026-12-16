#!/usr/bin/env bash
set -e
mkdir -p /mnt/d/cpup3
if [ -d /home/nay/cpup3/tools ] && [ ! -L /home/nay/cpup3/tools ]; then
  mv /home/nay/cpup3/tools /mnt/d/cpup3/tools
  ln -s /mnt/d/cpup3/tools /home/nay/cpup3/tools
fi
ls -ld /home/nay/cpup3/tools
du -sh /mnt/d/cpup3/tools /mnt/d/cpup3
