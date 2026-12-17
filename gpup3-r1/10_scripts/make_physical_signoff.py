import json, hashlib
from pathlib import Path
PKG=Path('/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu')
OUT=Path('/home/soclab/gpup3/05_physical_signoff'); OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
full=json.loads((PKG/'physical/gpu/fullchip-sta/completion.json').read_text())
parts={}
for name in ['top','vortex_physical_top_q0','vortex_physical_top_q1','vortex_physical_top_q2','vortex_physical_top_q3']:
    d=json.loads((PKG/'physical/gpu'/name/'completion.json').read_text())
    rm=d.get('report_metrics',{})
    parts[name]=dict(status=d.get('status'), variant=d.get('variant'), route_metrics=d.get('route_metrics'),
                     route_drc_errors=d.get('route_drc_errors'), antenna_rounds_count=len(d.get('antenna_rounds',[])),
                     macro_audit=d.get('macro_audit'),
                     die_area_um2=rm.get('finish__design__die__area'), instance_area_um2=rm.get('finish__design__instance__area'),
                     stdcell_count=rm.get('finish__design__instance__count__stdcell'), macro_count=rm.get('finish__design__instance__count__macros'),
                     detailed_route=d.get('detailed_route'), completion_sha256=sha(PKG/'physical/gpu'/name/'completion.json'))
block_area=sum(parts[n]['instance_area_um2'] for n in parts if n!='top')
sign=dict(
  schema='gpup3-r1-physical-signoff-reuse-v1',
  hardware_changed=False,
  basis='Hardware unchanged: candidate differs from baseline only in integration/vortex/platform_full.cu (software numeric helpers compiled into the GPU kernel). The mapped RTL boundary, routed netlists, DEF, SPEF, SDC and partition are the frozen baseline package files; physical sign-off is reused and revalidated.',
  baseline_package=str(PKG),
  fullchip_sta=dict(status=full.get('status'), reason=full.get('reason'), clock_period_ns=full.get('clock_period_ns'),
                    setup_wns_ns=full.get('setup_wns_ns'), setup_tns_ns=full.get('setup_tns_ns'),
                    hold_wns_ns=full.get('hold_wns_ns'), hold_tns_ns=full.get('hold_tns_ns'),
                    elapsed_seconds=full.get('elapsed_seconds'), peak_rss_bytes=full.get('peak_rss_bytes'),
                    completion_sha256=sha(PKG/'physical/gpu/fullchip-sta/completion.json')),
  parts=parts,
  summary=dict(all_parts_pass=all(p['status']=='PLATFORM_PHYSICAL_ROUTE_STAGE_PASS' for p in parts.values()),
               drc_total=sum(p['route_metrics']['drc'] for p in parts.values()),
               antenna_nets_total=sum(p['route_metrics']['antenna_nets'] for p in parts.values()),
               antenna_pins_total=sum(p['route_metrics']['antenna_pins'] for p in parts.values()),
               block_instance_area_um2=block_area, block_instance_area_mm2=block_area/1e6,
               top_die_area_um2=parts['top']['die_area_um2'], setup_wns_ns=full.get('setup_wns_ns'), hold_wns_ns=full.get('hold_wns_ns'),
               fullchip_signoff_pass=full.get('status')=='GPU_FULLCHIP_SIGNOFF_PASS'),
  hardware_identity={},
)
# boundary identity
bdir=Path('/home/soclab/gpup3/01_design/boundary_icache3')
sign['hardware_identity']=dict(
  boundary_dir=str(bdir),
  project_banked_sha256=sha(bdir/'project-banked.v'),
  macros_blackboxes_sha256=sha(bdir/'macros-blackboxes.v'),
  top_netlist_sha256=sha(PKG/'physical/gpu/top/6_final.v.gz'),
  q0_netlist_sha256=sha(PKG/'physical/gpu/vortex_physical_top_q0/6_final.v.gz'),
  q1_netlist_sha256=sha(PKG/'physical/gpu/vortex_physical_top_q1/6_final.v.gz'),
  q2_netlist_sha256=sha(PKG/'physical/gpu/vortex_physical_top_q2/6_final.v.gz'),
  q3_netlist_sha256=sha(PKG/'physical/gpu/vortex_physical_top_q3/6_final.v.gz'),
  source_tree_diff=(Path('/home/soclab/gpup3/05_physical_signoff/source_tree_diff.txt').read_text().strip().splitlines()),
)
# gate replay evidence
g={}
for label in ('baseline','candidate'):
    p=Path(f'/home/soclab/gpup3/04_gate/replay_{label}/0660-c0/gatesim.json')
    if p.exists():
        d=json.loads(p.read_text()); g[label]=dict(ordinal=660, checked_cycles=d['checked_cycles'], mismatched_cycles=d['mismatched_cycles'],
                                                 races=d['races'], macro_read_write_conflicts=d['macro_read_write_conflicts'],
                                                 gatesim_json_sha256=sha(p))
sign['gate_evidence_seed1']=g
(OUT/'physical_signoff.json').write_text(json.dumps(sign,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(sign['summary'],indent=1)); print(json.dumps(sign['hardware_identity'],indent=1)); print(json.dumps(g,indent=1))
