#!/usr/bin/env bash
cd /home/nay/cpup3/opt/sources/scripts
for f in export_student_mini_cpu_boundary.py prepare_student_mini_cpu_storage.py map_student_mini_cpu_storage.py prepare_student_mini_cpu_tag_registers.py prepare_student_mini_cpu_tag_banks.py prepare_student_mini_cpu_rom_block.py prepare_student_mini_cpu_rom_banks.py prepare_student_mini_cpu_macro_merge.py prepare_student_mini_cpu_rom_cut.py prepare_student_mini_cpu_rom_request_boundary.py prepare_student_mini_cpu_rom_v2_boundary.py run_student_mini_cpu_synthesis.py; do
  echo "### $f"
  sed -n '1,14p' "$f"
done
