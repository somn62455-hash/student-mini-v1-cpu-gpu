import gzip, re, os, collections
base = '/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/physical/gpu'
for q in range(4):
    s = gzip.open(f'{base}/vortex_physical_top_q{q}/6_final.v.gz', 'rt', errors='replace').read()
    c = collections.Counter(re.findall(r'^\s*(vortex_\w+)\s+\S+\s*\(', s, re.M))
    print('q', q, dict(c))
s = gzip.open(f'{base}/top/6_final.v.gz', 'rt', errors='replace').read()
print('top', collections.Counter(re.findall(r'^\s*(vortex_\w+)\s+\S+\s*\(', s, re.M)))
