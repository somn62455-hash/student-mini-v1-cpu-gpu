import json, urllib.request
url='https://api.github.com/repos/Precision-Innovations/OpenROAD/releases?per_page=5'
req=urllib.request.Request(url,headers={'User-Agent':'curl'})
d=json.load(urllib.request.urlopen(req,timeout=30))
for r in d:
    print(r['tag_name'], r['published_at'])
    for a in r['assets']:
        print('  ', a['name'], a['size'], a['browser_download_url'])
