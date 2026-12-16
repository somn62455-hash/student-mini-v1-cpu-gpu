#!/usr/bin/env bash
grep -v '^#' /etc/apt/sources.list.d/ubuntu.sources | sed '/^$/d'
