#!/usr/bin/env bash
base=/home/nay/cpup3/tools/orfs/flow/results/sky130hd
echo "=== bank result dirs ==="
ls -d "$base"/student_mini_cpu_rom_bank_*/* 2>/dev/null | head -40
echo "=== bank 1_2_yosys.v ==="
for b in 00 14 18 24; do
  f=$(ls "$base"/student_mini_cpu_rom_bank_$b/*/1_2_yosys.v 2>/dev/null | head -1)
  echo "$b -> $f $(wc -c < "$f" 2>/dev/null) bytes, cells=$(grep -cE '^  sky130_fd_sc_hd__' "$f" 2>/dev/null)"
  grep -m2 -E '^module |^  wire|^  input|^  output' "$f" 2>/dev/null | head -5
done
echo "=== bank18 reports ==="
ls "$base"/student_mini_cpu_rom_bank_18/*/reports 2>/dev/null | head
find /home/nay/cpup3/tools/orfs/flow/reports/sky130hd -maxdepth 3 -path '*rom_bank_18*' -type f | head -20
echo "=== topflat8 1_2_yosys modules ==="
grep -n '^module ' "$base/cpu_student_mini_physical_top_asic/topflat8/1_2_yosys.v" | head
grep -c 'sky130_sram_1rw1r_128x256_8' "$base/cpu_student_mini_physical_top_asic/topflat8/1_2_yosys.v"
echo "=== running processes ==="
ps -eo pid,pcpu,etime,args | grep -E 'openroad|compact1|run_compact1' | grep -v grep | head
