import json
base='/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/'
for name in ['top','vortex_physical_top_q0','vortex_physical_top_q1','vortex_physical_top_q2','vortex_physical_top_q3']:
    d=json.load(open(base+'physical/gpu/'+name+'/completion.json'))
    rm=d.get('report_metrics',{})
    keys=[k for k in rm if any(x in k for x in ('wns','tns','drc','antenna','area','instance','power','slack'))]
    print('==',name,'status',d.get('status'))
    for k in sorted(keys): print(' ',k,rm[k])
    print(' route_metrics', {k:v for k,v in d.get('route_metrics',{}).items() if any(x in k for x in ('drc','antenna','slack','area'))})
