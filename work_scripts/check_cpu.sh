#!/usr/bin/env bash
read_cpu() { awk '{print $14+$15}' /proc/23649/stat; }
t0=$(read_cpu); sleep 5; t1=$(read_cpu); echo "cpu_ticks_5s=$((t1-t0))"
for t in /proc/23649/task/*; do
  tid=$(basename "$t")
  st=$(awk '{print $14+$15}' "$t/stat" 2>/dev/null)
  echo "$tid $st $(cat "$t/wchan" 2>/dev/null) $(cat "$t/comm" 2>/dev/null)"
done
sleep 5
for t in /proc/23649/task/*; do
  tid=$(basename "$t")
  st=$(awk '{print $14+$15}' "$t/stat" 2>/dev/null)
  echo "later $tid $st $(cat "$t/wchan" 2>/dev/null)"
done
ps -o pid,stat,pcpu,etime,time,args -p 23649 | cut -c1-200
ls -l --full-time /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi1/5_2_route.tmp.log
