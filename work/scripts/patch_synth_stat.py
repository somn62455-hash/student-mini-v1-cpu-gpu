from pathlib import Path
p = Path('/home/nay/cpup3/tools/orfs/flow/scripts/synth.tcl')
s = p.read_text()
old = 'tee -o $::env(REPORTS_DIR)/synth_stat.txt stat -hierarchy {*}$lib_args'
new = 'tee -o $::env(REPORTS_DIR)/synth_stat.txt stat -hierarchy'
if old in s:
    p.write_text(s.replace(old, new)); print('patched synth stat')
else:
    print('pattern not found or already patched')
