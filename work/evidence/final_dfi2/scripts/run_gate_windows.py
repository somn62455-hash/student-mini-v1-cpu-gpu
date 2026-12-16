import argparse, concurrent.futures, json, shutil, subprocess, time
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--program-dir', type=Path, required=True)
    ap.add_argument('--selected-windows', type=Path, default=Path('/home/nay/cpup3/work_gate/selected_windows.json'))
    ap.add_argument('--traces-dir', type=Path, default=Path('/home/nay/cpup3/work_gate/windows'))
    ap.add_argument('--states-dir', type=Path, default=Path('/home/nay/cpup3/work_gate/states'))
    ap.add_argument('--out-dir', type=Path, required=True)
    ap.add_argument('--engine', type=Path, default=Path('/home/nay/cpup3/work_gate/gatesim_state'))
    ap.add_argument('--jobs', type=int, default=4)
    args=ap.parse_args()
    sw=json.loads(args.selected_windows.read_text())
    out=args.out_dir.resolve(); out.mkdir(parents=True, exist_ok=True)
    prog=args.program_dir.resolve()
    engine=args.engine
    records=[]
    def run_one(sel):
        win=sel['window']
        trace=args.traces_dir/f'win_{win}.trace'
        state=args.states_dir/f'win_{win}.state'
        wd=out/f'win_{win}'
        if wd.exists(): shutil.rmtree(wd)
        wd.mkdir(parents=True)
        cmd=[str(engine), str(prog/'program.txt'), str(prog/'saifmap.txt'), str(trace), str(wd),
             '--windows','0','--stop','--check-from','0','--mismatch-log','20','--init-state',str(state)]
        t0=time.time()
        with (wd/'gatesim.log').open('w') as log:
            rc=subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
        dt=time.time()-t0
        gj=json.loads((wd/'gatesim.json').read_text())
        saif=wd/'window-0.saif'
        if rc or gj.get('mismatched_cycles')!=0 or not saif.exists():
            raise RuntimeError(f'window {win} failed rc={rc} mis={gj.get("mismatched_cycles")} log={wd}/gatesim.log')
        shutil.copyfile(saif, out/f'window-{win}.saif')
        rec=dict(sel); rec['gatesim']=gj; rec['seconds']=dt; rec['saif']=str(out/f'window-{win}.saif')
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        fut={ex.submit(run_one, s): s['window'] for s in sw['selected']}
        for f in concurrent.futures.as_completed(fut):
            win=fut[f]
            r=f.result(); records.append(r)
            print('window',win,'cycles',r['gatesim']['cycles'],'checked',r['gatesim']['checked_cycles'],'sec',round(r['seconds'],1),flush=True)
    records.sort(key=lambda r:r['window'])
    # build combined gatesim-like json with windows mapping: each window record index = its original window index
    windows=[]
    for r in records:
        g=dict(r['gatesim']); 
        internal=g['windows'][0]
        internal['index']=r['window']; internal['begin_cycle']=r['begin']; internal['end_cycle']=r['end']
        windows.append(internal)
    # make index 0 unused/dummy? power script uses mapping by index; write dict keyed by window too
    combined=dict(windows_by_index={str(r['window']): next(w for w in windows if w['index']==r['window']) for r in records},
                  records=records)
    (out/'gatesim_windows.json').write_text(json.dumps(combined,indent=2)+'\n')
    print('done',len(records),'windows ->',out)

if __name__=='__main__':
    main()
