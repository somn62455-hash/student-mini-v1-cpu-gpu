import json
b='/mnt/d/student-mini-v1-cpu-gpu/student-mini-v1-cpu-gpu/'
d=json.load(open(b+'data/nano/sessions.json'))
print(type(d), list(d)[:15] if isinstance(d,dict) else len(d))
if isinstance(d,dict):
    for k,v in d.items():
        print(k, type(v).__name__, len(v) if hasattr(v,'__len__') else '')
    for k in ('sessions','results','records'):
        if k in d:
            print(k, json.dumps(d[k][:1],ensure_ascii=False)[:2500])
