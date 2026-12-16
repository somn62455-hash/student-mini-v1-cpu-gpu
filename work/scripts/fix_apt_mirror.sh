#!/usr/bin/env bash
set -e
echo <REDACTED> | sudo -S -p '' pkill -f 'apt-get install' || true
sleep 2
echo <REDACTED> | sudo -S -p '' pkill -f '/usr/lib/apt/methods' || true
sleep 1
echo <REDACTED> | sudo -S -p '' sed -i 's#http://archive.ubuntu.com/ubuntu/#https://mirrors.ustc.edu.cn/ubuntu/#g; s#http://security.ubuntu.com/ubuntu/#https://mirrors.ustc.edu.cn/ubuntu/#g' /etc/apt/sources.list.d/ubuntu.sources
echo <REDACTED> | sudo -S -p '' apt-get update -qq
grep -v '^#' /etc/apt/sources.list.d/ubuntu.sources | sed '/^$/d'
