import csv, statistics, json
rows=list(csv.DictReader(open('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/summary/power_per_seed.csv')))
p3=[r for r in rows if r['implementation']=='gpu' and r['operator']=='p3']
for k in ('total_mw','dynamic_mw','leakage_mw','energy_j','annotation_percent'):
    vals=[float(r[k]) for r in p3]
    print(k, 'mean', statistics.mean(vals), 'min', min(vals), 'max', max(vals))
print('rows', len(p3), [r['seed'] for r in p3])
