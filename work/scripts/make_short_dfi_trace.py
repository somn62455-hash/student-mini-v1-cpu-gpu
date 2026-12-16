from pathlib import Path
src=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim/port-trace.txt'); out=Path('/home/nay/cpup3/work_gate/short_dfi_trace.txt')
with src.open(errors='ignore') as f, out.open('w') as g:
    for line in f:
        if line.startswith(('L ',)):
            g.write(line); continue
        parts=line.split()
        if len(parts)>=2 and parts[0] in ('I','O','W'):
            try: cyc=int(parts[1])
            except: continue
            if cyc>30000: break
            g.write(line)
        elif line.startswith('E'): break
    g.write('E 30000\n')
print(out, out.stat().st_size)
