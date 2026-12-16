#!/usr/bin/env bash
for u in https://repo1.maven.org/maven2/ https://maven.aliyun.com/repository/public/ https://mirrors.tuna.tsinghua.edu.cn/maven/ https://repo.maven.apache.org/maven2/; do
  echo -n "$u "
  curl -s -o /dev/null -m 10 -w "%{http_code} %{time_total}\n" "$u" || echo fail
done
