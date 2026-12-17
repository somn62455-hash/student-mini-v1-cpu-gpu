import json
W='/home/soclab/open-soc-ai-labs/build/student-mini/gpu-platform-rtl/24005ec19679bbc1990c855c85e19e40101d521bcc5bc1cacb8d4c23a67ca8e0'
for c in (0,4,7):
    r=json.load(open(f'{W}/runs/0660-c{c}/record.json'))
    print('ours class',c,{k:r.get(k) for k in ('cycles','instructions','dcache_requests','memory','seconds')})
    if c==7:
        lines=open(f'{W}/runs/0660-c7/transcript.log',errors='replace').read().splitlines()
        print('\n'.join(l for l in lines if l.startswith('PERF') or l.startswith('STUDENT_GPU_DEVICE')))
base='/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/data/records/gpu.jsonl'
b=[json.loads(l) for l in open(base)][660]['observation']
print('baseline', {k:b.get(k) for k in ('cycles','instructions','dcache_requests','memory_requests','memory_reads','memory_writes','cache_bytes','dma_bytes')})
