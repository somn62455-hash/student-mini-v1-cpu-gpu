from pathlib import Path
p = Path('/home/nay/cpup3/tools/orfs/flow/scripts/synth_preamble.tcl')
s = p.read_text()
old = '''set lib_args ""
foreach lib $::env(LIB_FILES) {
  append lib_args "-liberty $lib "
}'''
new = '''set lib_args ""
foreach lib $::env(LIB_FILES) {
  if {[string match "*sky130_sram_*" $lib]} {
    puts "Skipping SRAM macro liberty for ABC: $lib"
    continue
  }
  append lib_args "-liberty $lib "
}'''
if old in s:
    p.write_text(s.replace(old, new)); print('patched skip sram lib')
elif new in s: print('already patched')
else: raise SystemExit('pattern not found')
