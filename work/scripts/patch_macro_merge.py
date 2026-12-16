from pathlib import Path
p = Path('/home/nay/cpup3/opt/sources/scripts/prepare_student_mini_cpu_macro_merge.py')
s = p.read_text()
s = s.replace("if len(found) != 29:\n        raise ValueError(f'expected 29 mapped macros, found {len(found)}')",
              "if len(found) != 30:\n        raise ValueError(f'expected 30 mapped macros, found {len(found)}')")
s = s.replace("if len(macros) != 12 or len(re.findall(r'^  ' + CELL + r' \\\\', result, re.M)) != 12:\n        raise ValueError('expected exactly 12 macro instances after packing')",
              "if len(macros) != 13 or len(re.findall(r'^  ' + CELL + r' \\\\', result, re.M)) != 13:\n        raise ValueError('expected exactly 13 macro instances after packing')")
p.write_text(s)
print('patched macro merge counts', '30' in s, '13' in s)
