#!/usr/bin/env bash
python3 /mnt/d/student-mini-v1-cpu-gpu/work/scripts/analyze_sram_lef.py
echo "=== which LEF per variant ==="
for v in topflat3 topflat4 topflat6 topflat8; do
  echo "== $v"
  f=/home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/$v/1_synth.log
  grep -m6 'LEF file' "$f" | tail -3
done
echo "=== topflat4 3_1 gp key ==="
grep -nE 'global_placement|GPL-0019|GPL-0014|GPL-1011|GPL-1013|GPL-1014|GPL-1018|GPL-0106|GPL-1017|routability|overflowed' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat4/3_3_place_gp.log | tail -20
echo "=== topflat4 cts key ==="
grep -nE 'Created|Total number of|delay buffers|sinks|Minimum number|Maximum number' /home/nay/cpup3/tools/orfs/flow/logs/sky130hd/cpu_student_mini_physical_top_asic/topflat4/4_1_cts.log | head -30
echo "=== topflat4 congestion layers/x range ==="
python3 - <<'PYEOF'
import re, collections
for v in ['topflat4','topflat6','topflat8']:
    p=f'/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/{v}/congestion.rpt'
    try: t=open(p).read()
    except: continue
    bbs=re.findall(r'bbox = \(([\d.]+), ([\d.]+)\) - \(([\d.]+), ([\d.]+)\) on Layer (\S+)', t)
    lay=collections.Counter(b[4] for b in bbs)
    print(v, 'bboxes', len(bbs), 'layers', dict(lay))
    if bbs:
        xs=[float(b[0]) for b in bbs]; ys=[float(b[1]) for b in bbs]
        print('  x', round(min(xs)), round(max(xs)), 'y', round(min(ys)), round(max(ys)))
PYEOF
