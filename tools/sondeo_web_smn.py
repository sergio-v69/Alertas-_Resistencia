import re, urllib.request, sys, json
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
def get(u, h=None):
    r=urllib.request.Request(u, headers={**UA, **(h or {})})
    with urllib.request.urlopen(r, timeout=40) as f: return f.read().decode('utf-8','replace')
for page in ['https://www.smn.gob.ar/alertas','https://www.smn.gob.ar/']:
    t=get(page); print('==',page,len(t))
    for m in re.finditer(r'.{0,80}(token|ws1\.smn|localStorage|JWT).{0,120}', t, re.I): print('  ', m.group(0)[:220].replace('\n',' '))
    js=set(re.findall(r'src="([^"]+\.js[^"]*)"', t)); print('  js:', list(js)[:40])
    for s in js:
        u = s if s.startswith('http') else 'https://www.smn.gob.ar'+(s if s.startswith('/') else '/'+s)
        if 'smn.gob.ar' not in u: continue
        try: c=get(u)
        except Exception as e: print('  err',u,e); continue
        hits=set(re.findall(r'ws1\.smn\.gob\.ar[^"\'\s)]*', c)) | set(re.findall(r'["\'](/?v1/[a-z_/]+)', c))
        if hits: print('  JS',u, sorted(hits)[:60])
        for m in re.finditer(r'.{0,100}(warning|alert)[^ ]{0,10}\/.{0,100}', c): print('    ', m.group(0)[:220])
