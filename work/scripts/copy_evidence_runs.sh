#!/usr/bin/env bash
set -e
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
raw=$ev/raw
# ablation logs and completion
for name in t1 t2; do
  mkdir -p "$raw/abl_$name"
  if [ "$name" = t1 ]; then dir=/home/nay/cpup3/abl/sources/build/student-mini/cpu/87c2206d6ad1c9ce6490340dc569d80ba4ef4f9053fd517efa1138a720a16fd3; else dir=/home/nay/cpup3/abl/sources/build/student-mini/cpu/39310ac574a5f814b6f294caa0e37232c3a8194194286f43c68c365e2393c3f6; fi
  for f in console.log completion.json inputs.json soc/software/bios/bios.bin soc/software/bios/bios.elf soc/gateware/sim_rom.init; do
    [ -f "$dir/$f" ] && cp "$dir/$f" "$raw/abl_$name/$(basename "$f")"
  done
done
cp /home/nay/cpup3/abl_t1_1000.json /home/nay/cpup3/abl_t2_1000.json /home/nay/cpup3/abl_t1.log /home/nay/cpup3/abl_t2.log "$ev/"
# combined baseline/opt
mkdir -p "$raw/base_combined" "$raw/opt_combined"
bc=/home/nay/cpup3/parent/sources/build/student-mini/combined-cpu-v2/a499d6baba410bb49423d09472340686ec8a61f71ddc7da3467f04290824b078
oc=/home/nay/cpup3/opt/sources/build/student-mini/combined-cpu-v2/d0430a039f50c200c76e8866706b3802bd6f96c03677dbd4d7a0fda331dd92de
for f in console.log completion.json inputs.json build.log; do
  [ -f "$bc/$f" ] && cp "$bc/$f" "$raw/base_combined/$(basename "$f")"
  [ -f "$oc/$f" ] && cp "$oc/$f" "$raw/opt_combined/$(basename "$f")"
done
cp /home/nay/cpup3/base_nano.json /home/nay/cpup3/opt_nano.json /home/nay/cpup3/base_combined_v2.log /home/nay/cpup3/opt_combined_v2.log "$ev/"
ls -lh "$raw/abl_t1" "$raw/abl_t2" "$raw/base_combined" "$raw/opt_combined" | head -40
