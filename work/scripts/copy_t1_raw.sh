#!/usr/bin/env bash
set -e
dst=/mnt/d/student-mini-v1-cpu-gpu/work/evidence/raw/abl_t1
mkdir -p "$dst"
d=/home/nay/cpup3/abl/sources/build/student-mini/cpu/87c2206d6ad1c9ce6490340dc569d80ba4ef4f9053fd517efa1138a720a16fd3
for f in console.log completion.json inputs.json soc/software/bios/bios.bin soc/software/bios/bios.elf soc/gateware/sim_rom.init; do
  [ -f "$d/$f" ] && cp "$d/$f" "$dst/$(basename "$f")"
done
cp /home/nay/cpup3/abl_t1_1000.json /home/nay/cpup3/abl_t1_rerun.log /mnt/d/student-mini-v1-cpu-gpu/work/evidence/
ls -lh "$dst"
