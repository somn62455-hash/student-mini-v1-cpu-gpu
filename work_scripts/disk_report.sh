#!/usr/bin/env bash
echo "==== WSL df"
df -h / | tail -1
echo "==== /home/nay/cpup3 top dirs"
du -sh /home/nay/cpup3/* 2>/dev/null | sort -h | tail -15
echo "==== tools subdirs"
du -sh /home/nay/cpup3/tools/* 2>/dev/null | sort -h
echo "==== ORFS flow subdirs"
du -sh /home/nay/cpup3/tools/orfs/flow/* 2>/dev/null | sort -h | tail -15
echo "==== results variants"
du -sh /home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/* 2>/dev/null | sort -h | tail -25
echo "==== big files >300MB under /home/nay/cpup3"
find /home/nay/cpup3 -xdev -type f -size +300M -printf '%s %p\n' 2>/dev/null | sort -nr | head -40 | while read sz p; do printf '%6.0f MB %s\n' "$(echo "$sz/1048576" | bc -l)" "$p"; done
echo "==== /home/nay other top"
du -sh /home/nay/* 2>/dev/null | sort -h | tail -10
