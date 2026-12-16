#!/usr/bin/env bash
set -e
base=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw
mkdir -p "$base/base_rtl1000" "$base/opt_rtl1000"
b=/home/nay/cpup3/parent/sources/build/student-mini/cpu/2c1fb664e3e69a7e245310f67d8092bdd688832901402b450b9305487d63a88b
o=/home/nay/cpup3/opt/sources/build/student-mini/cpu/273ac3a74cb6b95b08da21bfcacd5de5dd3fe178789ca10265e9525d9b75b25e
for f in console.log completion.json inputs.json inputs.bin soc/software/bios/bios.bin soc/software/bios/bios.elf soc/software/bios/bios.elf.map soc/gateware/sim.v soc/gateware/sim_rom.init soc/csr.csv; do
  c=$(basename "$f")
  [ -f "$b/$f" ] && cp "$b/$f" "$base/base_rtl1000/$c"
  [ -f "$o/$f" ] && cp "$o/$f" "$base/opt_rtl1000/$c"
done
cp /home/nay/cpup3/base_1000.json /home/nay/cpup3/opt1_1000.json /mnt/d/student-mini-v1-cpu-gpu/work/evidence/
cp /home/nay/cpup3/baseline_build661.log /home/nay/cpup3/base_build1000.log /home/nay/cpup3/opt_build1000.log /mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/
ls -lh "$base/base_rtl1000" "$base/opt_rtl1000"
