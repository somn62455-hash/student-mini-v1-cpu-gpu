import json, re, sys
from pathlib import Path
W = Path('/home/nay/cpup3/work_phys')
F = W / 'final_dfi2'
met = (W/'final_metrics.log').read_text(errors='replace')
out = {}
m = re.search(r'FINAL_METRICS wns=(\S+) tns=(\S+) hold=(\S+)', met)
if m:
    out['timing'] = dict(setup_wns_ns=float(m.group(1)), setup_tns_ns=float(m.group(2)), hold_wns_ns=float(m.group(3)))
m = re.search(r'Design area (\S+) um\^2\s+(\S+)% utilization', met)
if m:
    out['design_area_um2'] = float(m.group(1)); out['utilization_pct'] = float(m.group(2))
# cell type report
cell = {}
for line in met.splitlines():
    mm = re.match(r'\s{2}(.+?)\s{2,}(\d+)\s+([\d.]+)\s*$', line)
    if mm:
        cell[mm.group(1).strip()] = dict(count=int(mm.group(2)), area_um2=float(mm.group(3)))
out['cell_usage'] = cell
# power vectorless
lvl = {}
for line in met.splitlines():
    mm = re.match(r'(Sequential|Combinational|Clock|Macro|Pad|Total)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)', line)
    if mm:
        lvl[mm.group(1)] = dict(internal_w=float(mm.group(2)), switching_w=float(mm.group(3)), leakage_w=float(mm.group(4)), total_w=float(mm.group(5)))
out['vectorless_power'] = lvl
# audit
aud = (F/'audit_route.log').read_text(errors='replace')
for key, pat in [('macros', r'PLATFORM_AUDIT_MACROS .*'), ('pdn', r'PLATFORM_AUDIT_PDN .*'), ('antenna', r'PLATFORM_AUDIT_ANTENNA .*')]:
    out[key] = re.findall(pat, aud)
# reports bytes
R = Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2')
P = Path('/home/nay/cpup3/tools/orfs/flow/reports/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2')
out['route_drc_report_bytes'] = (P/'5_route_drc.rpt').stat().st_size
out['route_antenna_report_bytes'] = (P/'drt_antennas.log').stat().st_size
# wirelength antfix6
af = (W/'antfix6.log').read_text(errors='replace')
mw = re.findall(r'Total wire length = (\d+) um\.', af)
if mw: out['wirelength_um'] = int(mw[-1])
mw = re.findall(r'Total wire length on LAYER (met\d) = (\d+) um\.', af)
if mw: out['wirelength_by_layer_um'] = {k:int(v) for k,v in mw[-5:]}
mw = re.findall(r'Total number of vias = (\d+)\.', af)
if mw: out['vias'] = int(mw[-1])
# files sizes
for ext in ('v','sdc','def','odb','spef'):
    p = R/f'6_final.{ext}'
    out[f'6_final_{ext}_bytes'] = p.stat().st_size if p.exists() else None
print(json.dumps(out, indent=2))
Path(F/'final_metrics.json').write_text(json.dumps(out, indent=2)+'\n')
