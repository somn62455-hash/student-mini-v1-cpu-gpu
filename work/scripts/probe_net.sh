#!/usr/bin/env bash
for m in https://mirrors.tuna.tsinghua.edu.cn/ubuntu https://mirrors.aliyun.com/ubuntu https://mirrors.ustc.edu.cn/ubuntu http://archive.ubuntu.com/ubuntu; do
  code=$(curl -L -r 0-3000000 -o /dev/null -s -w "%{http_code} %{speed_download}" -m 20 "$m/dists/resolute/main/binary-amd64/Packages.xz" || true)
  echo "$m $code"
done
