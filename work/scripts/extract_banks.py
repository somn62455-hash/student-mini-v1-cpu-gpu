import json, sys
from pathlib import Path
root = Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0, str(root))
from scripts.prepare_student_mini_cpu_rom_banks import bank_module
rom = json.loads((root/'build/student-mini/local-flow/02-rom-banks/rom_words.json').read_text())
words = rom['words'] + [0]*(25*512-rom['depth'])
out = root/'build/student-mini/local-flow/03-bank-rtl'
out.mkdir(parents=True, exist_ok=True)
for i in range(25):
    (out/f'student_mini_cpu_rom_bank_{i:02d}.v').write_text(bank_module(i, words[i*512:(i+1)*512]))
print('wrote 25 bank files to', out)
