import json, sys, shutil, re
from pathlib import Path
ROOT=Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0,str(ROOT))
from scripts.student_mini_cpu_independent_memory import memory_source
from scripts.student_mini_cpu_latency_replay import wrapper as latency_wrapper
from scripts.student_mini_cpu_port_trace import traced

work=Path('/home/nay/cpup3/work_gate/opt1000_dfi_cosim')
work.mkdir(parents=True,exist_ok=True)
TOP='cpu_student_mini_physical_top_asic'
d=json.loads(Path('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/02-rom-banks/mapped.json').read_text())
ports=d['modules'][TOP]['ports']
bridge=traced(latency_wrapper(ports), ports)
(work/'bridge.sv').write_text(bridge)
print('bridge bytes',len(bridge))
cpu=Path('/home/nay/cpup3/opt/sources/build/student-mini/cpu/273ac3a74cb6b95b08da21bfcacd5de5dd3fe178789ca10265e9525d9b75b25e')
gw=cpu/'soc/gateware'
env=memory_source((gw/'sim.v').read_text())
(work/'memory_env.v').write_text(env)
print('memory_env bytes',len(env))
for f in gw.glob('*.init'):
    shutil.copyfile(f, work/f.name)
    print('init',f.name,f.stat().st_size)
shutil.copyfile('/home/nay/cpup3/opt/sources/build/student-mini/local-flow/04-dfi-rom-banks/mapped_dfi_25bank.v', work/'mapped_dfi_25bank.v')
shutil.copyfile('/home/nay/cpup3/work_phys/rtl/sram_adapter.v', work/'sram_adapter.v')
shutil.copyfile('/home/nay/cpup3/work_gate/opt1000_cosim/sram_model_sim.v', work/'sram_model_sim.v')
shutil.copyfile('/home/nay/cpup3/work_gate/opt1000_cosim/main_1000.cpp', work/'main_1000.cpp')
print('prepared',work)
