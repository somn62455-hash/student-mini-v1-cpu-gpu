import gzip, re, os
base = '/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/physical/gpu'
for f in ['top/6_final.v.gz', 'vortex_physical_top_q0/6_final.v.gz']:
    s = gzip.open(os.path.join(base, f), 'rt', errors='replace').read()
    mods = re.findall(r'^module\s+(\S+)', s, re.M)
    macros = sorted(set(re.findall(r'^\s*(vortex_\w+)\s+\S+\s*\(', s, re.M)))
    print(f, len(s), mods[:5], macros)
