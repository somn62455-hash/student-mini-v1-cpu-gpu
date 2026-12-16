import json, urllib.request
for page in (1,2):
    url=f'https://api.github.com/repos/google/or-tools/releases?per_page=30&page={page}'
    req=urllib.request.Request(url,headers={'User-Agent':'curl'})
    d=json.load(urllib.request.urlopen(req,timeout=30))
    for r in d:
        if r['tag_name'].startswith('v9'):
            for a in r['assets']:
                n=a['name']
                if 'cpp' in n and ('ubuntu' in n or 'debian' in n):
                    print(r['tag_name'], n, a['size'], a['browser_download_url'])
