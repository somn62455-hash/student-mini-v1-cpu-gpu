import argparse, hashlib, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(ROOT))
from scripts.collect_openroad_activity_power import parse_activity_annotation, parse_power_json

OPENROAD = Path('/home/soclab/.local/bin/openroad')
STD_LIB = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib')
MACRO_LIB = Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib')
TOP = 'cpu_student_mini_physical_top_asic'
SCOPE = f'TOP/{TOP}'
POWER_TCL = '''foreach lib $::env(GATE_POWER_LIBS) { read_liberty $lib }
read_db $::env(GATE_POWER_ODB)
read_sdc $::env(GATE_POWER_SDC)
read_spef $::env(GATE_POWER_SPEF)
foreach {saif out} $::env(GATE_POWER_ITEMS) {
  read_saif -scope $::env(GATE_POWER_SCOPE) $saif
  report_activity_annotation -report_unannotated > $out/annotation.rpt
  report_power -format json -digits 15 > $out/power.json
  report_power > $out/power.rpt
}
'''

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def strip_internal_power(text):
    out=[]; i=0; n=len(text); removed=0
    while True:
        j=text.find('internal_power', i)
        if j<0:
            out.append(text[i:]); break
        out.append(text[i:j])
        # find first { after internal_power and match braces
        k=text.find('{', j)
        if k<0: raise ValueError('bad internal_power')
        depth=0; m=k
        while m<n:
            c=text[m]
            if c=='{': depth+=1
            elif c=='}':
                depth-=1
                if depth==0:
                    m+=1; break
            m+=1
        if depth!=0: raise ValueError('unbalanced internal_power')
        removed+=1
        i=m
    return ''.join(out), removed

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--result-dir', type=Path, required=True)
    ap.add_argument('--gatesim-dir', type=Path, required=True)
    ap.add_argument('--selected-windows', type=Path, required=True)
    ap.add_argument('--out-dir', type=Path, required=True)
    args=ap.parse_args()
    res=args.result_dir.resolve(); gs=args.gatesim_dir.resolve(); out=args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sw=json.loads(args.selected_windows.read_text())
    if (gs/'gatesim_windows.json').exists():
        gj=json.loads((gs/'gatesim_windows.json').read_text())
        windows={int(k):v for k,v in gj['windows_by_index'].items()}
    else:
        gj=json.loads((gs/'gatesim.json').read_text())
        windows={w['index']:w for w in gj['windows']}
    files={k:res/f'6_final.{k}' for k in ('v','odb','sdc','spef')}
    for p in files.values():
        if not p.exists(): raise SystemExit('missing '+str(p))
    # sanitize macro lib internal power
    plib=out/'power-libs'; plib.mkdir(exist_ok=True)
    mac_text=MACRO_LIB.read_text()
    clean, removed=strip_internal_power(mac_text)
    macro_clean=plib/(MACRO_LIB.stem+'_nopower.lib')
    macro_clean.write_text(clean)
    tcl=out/'power.tcl'; tcl.write_text(POWER_TCL)
    items=[]; records=[]
    for sel in sw['selected']:
        win=sel['window']; wid=windows[win]
        saif=gs/f'window-{win}.saif'
        if not saif.exists(): raise SystemExit('missing '+str(saif))
        rec_dir=out/f"{sel['operator']}-seed{sel['ordinal']-({'p1':0,'p2':330,'p3':660}[sel['operator']])+1:02d}"
        rec_dir.mkdir(exist_ok=True)
        items.append((saif,rec_dir))
        records.append((sel,wid,saif,rec_dir))
    # run one OpenROAD session for all items
    log=out/'openroad-power.log'
    env=dict(os.environ, GATE_POWER_LIBS=' '.join(map(str,[STD_LIB,macro_clean])),
             GATE_POWER_ODB=str(files['odb']), GATE_POWER_SDC=str(files['sdc']),
             GATE_POWER_SPEF=str(files['spef']), GATE_POWER_SCOPE=SCOPE,
             GATE_POWER_ITEMS=' '.join(f'{s} {d}' for s,d in items))
    with log.open('w') as stream:
        code=subprocess.call([str(OPENROAD),'-exit','-no_splash','-threads','2',str(tcl)], env=env, stdout=stream, stderr=subprocess.STDOUT)
    if code: raise RuntimeError(f'OpenROAD power exited {code}; see {log}')
    results=[]
    for (sel,wid,saif,rec_dir) in records:
        ann=(rec_dir/'annotation.rpt').read_text()
        annotated,total,coverage=parse_activity_annotation(ann,'SAIF')
        dynamic_mw,leakage_mw,total_mw=parse_power_json(rec_dir/'power.json')
        unannotated=[line.strip() for line in ann.split('Unannotated pins:',1)[-1].splitlines() if line.strip()]
        seconds=wid['duration_ps']*1e-12
        rec=dict(operator=sel['operator'], ordinal=sel['ordinal'], window=wid['index'],
                 begin_cycle=wid['begin_cycle'], end_cycle=wid['end_cycle'], duration_ps=wid['duration_ps'],
                 begin_ns=wid['begin_cycle']*10, end_ns=wid['end_cycle']*10, window_seconds=seconds,
                 total_mw=total_mw, dynamic_mw=dynamic_mw, leakage_mw=leakage_mw,
                 energy_j=total_mw/1000.0*seconds, annotated_pins=annotated, total_pins=total,
                 annotation_percent=coverage, unannotated_pins=total-annotated,
                 unannotated_examples=unannotated[:20],
                 saif_sha256=sha(saif), window_toggles=wid['total_toggles'],
                 window_macro_reads=wid['macro_reads'], window_macro_writes=wid['macro_writes'])
        results.append(rec)
    summary={}
    for op in ('p1','p2','p3'):
        rows=[r for r in results if r['operator']==op]
        summary[op]=dict(seeds=len(rows), mean_total_mw=sum(r['total_mw'] for r in rows)/len(rows),
                         mean_dynamic_mw=sum(r['dynamic_mw'] for r in rows)/len(rows),
                         mean_leakage_mw=sum(r['leakage_mw'] for r in rows)/len(rows),
                         mean_energy_j=sum(r['energy_j'] for r in rows)/len(rows),
                         min_annotation_percent=min(r['annotation_percent'] for r in rows))
    outj=dict(result_directory=str(res), gatesim_directory=str(gs), scope=SCOPE,
              netlist_sha256=sha(files['v']), spef_sha256=sha(files['spef']),
              odb_sha256=sha(files['odb']), sdc_sha256=sha(files['sdc']),
              macro_power_note=f'OpenRAM macro internal_power groups removed: {removed}; macro leakage and pin capacitance remain',
              records=results, summary=summary)
    (out/'power_summary.json').write_text(json.dumps(outj,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    print('wrote', out/'power_summary.json')

if __name__=='__main__':
    main()
