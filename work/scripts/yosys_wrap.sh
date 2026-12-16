#!/usr/bin/env bash
args=()
while [ "$#" -gt 0 ]; do
  if [ "$1" = "-c" ]; then
    args+=("-s")
  else
    args+=("$1")
  fi
  shift
done
exec /home/nay/cpup3/venv/bin/yowasp-yosys "${args[@]}"
