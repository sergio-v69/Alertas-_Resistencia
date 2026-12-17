import json, re, math
import os, sys, hashlib, html as H
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__))))
import emision as EM
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
W=os.path.join(B,'datos')+os.sep
g=json.load(open(W+'geo_provincias_departamentos.json'))
k=1304.78
def m(p): return math.log(math.tan(math.pi/4+math.radians(p)/2))
def proj(lat,lon): return (273.1+k*math.radians(lon+73.577), k*(m(-21.781)-m(lat)))
LON0,LON1,LAT0,LAT1=-64.9,-53.4,-22.6,-31.0
x0,y0=proj(LAT0,LON0); x1,y1=proj(LAT1,LON1)
def rings(d):
    out=[];cur=[]
    for c,a,b in re.findall(r'([MLZ])\s*(-?[\d.]+)?[ ,]*(-?[\d.]+)?',d):
        if c=='M':
            if cur: out.append(cur)
            cur=[(float(a),float(b))]
        elif c=='L': cur.append((float(a),float(b)))
        else:
            if cur: out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
def rdp(p,t):
    if len(p)<3: return p
    a,b=p[0],p[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1e-9
    i,mx=0,0
    for j in range(1,len(p)-1):
        dd=abs(dy*(p[j][0]-a[0])-dx*(p[j][1]-a[1]))/L if L>1e-9 else math.hypot(p[j][0]-a[0],p[j][1]-a[1])
        if dd>mx: i,mx=j,dd
    if mx>t: return rdp(p[:i+1],t)[:-1]+rdp(p[i:],t)
    return [a,b]
def inter(r):
    xs=[q[0] for q in r]; ys=[q[1] for q in r]
    return max(xs)>x0 and min(xs)<x1 and max(ys)>y0 and min(ys)<y1
def path(rs,t=0.12):
    s=''
    for r in rs:
        if not inter(r): continue
        r=rdp(r,t)
        if len(r)<3: continue
        s+='M'+'L'.join(f'{(a-x0):.1f} {(b-y0):.1f}' for a,b in r)+'Z'
    return s
def pip(pt,r):
    x,y=pt;c=False;n=len(r)
    for i in range(n):
        a,b=r[i],r[i-1]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
    return c
def cen(rs):
    r=max(rs,key=len); A=cx=cy=0
    for i in range(len(r)):
        (a,b),(c,d)=r[i-1],r[i]; f=a*d-c*b; A+=f; cx+=(a+c)*f; cy+=(b+d)*f
    return (cx/(3*A),cy/(3*A)) if A else r[0]
prov=[];provR={}
for p in g['prov']:
    rs=rings(p['d']); provR[p['n']]=rs
    s=path(rs)
    if s: prov.append({'n':p['n'],'d':s})
deps={}
for key,lst in (('chaco',g['chaco']),('ctes',g['ctes'])):
    out=[]
    for p in lst:
        rs=rings(p['d']); deps[(key,p['n'])]=rs
        out.append({'n':p['n'],'d':path(rs,0.08)})
    deps[key]=out
E=EM.cargar()
zones={}
for key,zz in E['zones'].items():
    ll=[tuple(q) for q in zz['poly']]
    P=[proj(a,b) for a,b in ll]
    inc=[]
    for kk,nm in [(('chaco',x['n']),'Chaco') for x in g['chaco']]+[(('ctes',x['n']),'Corrientes') for x in g['ctes']]:
        c=cen(deps[kk])
        if pip(c,P): inc.append(f'{kk[1]} ({nm})')
    # provinces overlap by sampling
    xs=[q[0] for q in P]; ys=[q[1] for q in P]; cnt={};tot=0
    for i in range(30):
        for j in range(30):
            pt=(min(xs)+(max(xs)-min(xs))*(i+.5)/30, min(ys)+(max(ys)-min(ys))*(j+.5)/30)
            if not pip(pt,P): continue
            tot+=1
            for n,rs in provR.items():
                if any(pip(pt,r) for r in rs): cnt[n]=cnt.get(n,0)+1; break
    pv=[n for n,v in sorted(cnt.items(),key=lambda z:-z[1]) if v/tot>0.08]
    zones[key]={'d':'M'+'L'.join(f'{(a-x0):.1f} {(b-y0):.1f}' for a,b in P)+'Z','prov':pv,'deps':inc}
    if not zz.get('nea',True): zones[key]['fuera']=1
pts={n:[round(v-o,1) for v,o in zip(proj(a,b),(x0,y0))] for n,(a,b) in {
 'Resistencia':(-27.4514,-58.9867),'Barranqueras':(-27.4847,-58.9392),'Fontana':(-27.418,-59.028),'Puerto Vilelas':(-27.513,-58.938),
 'Corrientes':(-27.4692,-58.8306),'Formosa':(-26.1849,-58.1731),'Pcia. R. Sáenz Peña':(-26.785,-60.439),'Reconquista':(-29.15,-59.65),'Goya':(-29.14,-59.26)}.items()}
labs={n:[round(v-o,1) for v,o in zip(proj(a,b),(x0,y0))] for n,(a,b) in {
 'CHACO':(-25.9,-61.2),'FORMOSA':(-24.6,-60.2),'CORRIENTES':(-28.9,-57.6),'SANTA FE':(-30.3,-61.0),'SGO. DEL ESTERO':(-27.4,-63.7),'MISIONES':(-26.9,-54.6),'PARAGUAY':(-24.9,-57.2),'BRASIL':(-29.6,-55.3),'SALTA':(-23.3,-63.9)}.items()}
ARG=json.load(open(W+'argentina.json'))['rings'] if os.path.exists(W+'argentina.json') else []
G={'vb':[round(x1-x0,1),round(y1-y0,1)],'prov':prov,'chaco':deps['chaco'],'ctes':deps['ctes'],'zones':zones,'pts':pts,'labs':labs,'x0':round(x0,2),'y0':round(y0,2),'arg':ARG}
json.dump(G,open(W+'geomin.json','w'),ensure_ascii=False,separators=(',',':'))
# ---------- nombres de zonas y textos de la emisión ----------
def y_(l): return l[0] if len(l)==1 else ', '.join(l[:-1])+' y '+l[-1]
def nombre(k):
    z=zones[k]
    if k in E['res']: return (' y '.join(z['prov']) or 'Chaco')+': zona de Resistencia y Gran Resistencia'
    grp={}
    for d in z['deps']:
        n,pv=d.rsplit(' (',1); grp.setdefault(pv.rstrip(')'),[]).append(n)
    if grp:
        return ' · '.join(f"{pv}: {y_(ds) if len(ds)<=3 else ', '.join(ds[:3])+' y otros'}" for pv,ds in grp.items())
    return ' y '.join(z['prov']) or 'Zona del SMN'
def tagzona():
    if not E['res']: return 'zona de Resistencia'
    deps=[d.rsplit(' (',1)[0] for d in zones[E['res'][0]]['deps']]
    return 'zona que incluye '+y_(deps) if deps else 'zona de Resistencia'
R=EM.resumen(E); NIVN=EM.NIVN; niv=R['niv']
evs=EM.eventos_txt(R['events']) if niv else ''
EMO={'tormenta':'⛈️','lluvia':'🌧️','viento':'💨','calor':'🌡️','frío':'🥶','nieve':'❄️','niebla':'🌫️','zonda':'💨'}
emo=next((v for k,v in EMO.items() if k in evs),'⚠️')
LOC='Resistencia, Barranqueras, Fontana y Puerto Vilelas'
FIRMA='🏛️ *Subsecretaría de Asuntos Hídricos - Municipalidad de Resistencia*'
if niv:
    desde=EM.cuando(R['desde'],R['ref'],'Desde').replace('Desde hoy ','Desde el ').replace('Desde mañana ','Desde el ')
    hasta=EM.cuando(R['hasta'],R['ref'],'hasta').replace('hasta hoy ','hasta el ').replace('hasta mañana ','hasta el ')
    share=(f'⚠️ *ALERTA {NIVN[niv].upper()}* por {evs} {emo}\n📍 {LOC}\n🕕 {desde} {hasta}\n'
           f'📡 Fuente: Servicio Meteorológico Nacional · smn.gob.ar/alertas\n\n{FIRMA}')
    alt=f'Placa de la Municipalidad de Resistencia: Alerta {NIVN[niv]} por {evs} para {LOC}, {desde.lower()} {hasta}'
    fly_title=f'Alerta {NIVN[niv]} por {evs} · Gran Resistencia'
    cvar={1:'am',2:'na',3:'ro'}[niv]
    res_ev=sorted(R['events'])
    tag=(f'<span class="tag" style="background:var(--{cvar})">{NIVN[niv]}</span> <b>{H.escape(R["events"][0])}</b> · '
         +H.escape(tagzona()))
    desc=H.escape(EM.desc_vigente(E,R) or 'El SMN no publicó un texto descriptivo para esta zona.')
else:
    share=(f'✅ *Sin alerta* del SMN para Resistencia\n📍 {LOC}\n🕕 {EM.pie_txt(E)}\n'
           f'📡 Fuente: Servicio Meteorológico Nacional · smn.gob.ar/alertas\n\n{FIRMA}')
    alt=f'Placa de la Municipalidad de Resistencia: sin alerta del SMN para {LOC}, {EM.pie_txt(E).lower()}'
    fly_title='Sin alerta del SMN · Gran Resistencia'
    tag='<span class="tag" style="background:var(--ve);color:#fff">Sin alerta</span> La emisión vigente del SMN no tiene alertas para la zona de Resistencia.'
    desc='Sin texto de alerta para la zona de Resistencia en esta emisión.'
a0=EM.art(E['_sent'])
avisos=[]
for v in E.get('avisos',[]):
    P_=[proj(la,lo) for la,lo in v['poly']]
    avisos.append({'t':v['t'],'area':v['area'],'a':v['a'],'b':v['b'],'l':v['l'],'res':v['res'],
                   'd':'M'+'L'.join(f'{(a-x0):.1f} {(b-y0):.1f}' for a,b in P_)+'Z'})
def huella(n): return hashlib.md5(open(os.path.join(B,'app',n),'rb').read()).hexdigest()[:6]
RVER=huella('recomendaciones.png')
JS={'id':E['id'],'sent':E['sent'],'read':E['read'],'res':E['res'],'items':E['items'],
    'names':{k:nombre(k) for k in zones},'nea':[k for k in zones if not zones[k].get('fuera')],'avisos':avisos,'share':share,'ver':E['id'][-14:]+'-'+huella('placa.png'),
    'fly':f'alerta-smn-resistencia-{a0:%d-%m-%H%M}.png','fly_title':fly_title}
tpl=open(os.path.join(B,'scripts','tpl.html'),encoding='utf-8').read()
J=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
out=(tpl.replace('__GEO__',J(G)).replace('__EMISION__',J(JS)).replace('__TAGLINE__',tag).replace('__DESC__',desc)
     .replace('__EMI_TXT__',H.escape(EM.emision_txt(E))).replace('__VER__',JS['ver']).replace('__RVER__',RVER).replace('__PLACA_ALT__',H.escape(alt,quote=True)))
assert '__' not in re.sub(r'__proto__','',out.split('<script>')[0]) and '__EMISION__' not in out
open(os.path.join(B,'app','index.html'),'w',encoding='utf-8').write(out)
pass
print(len(json.dumps(G)),G['vb'],'emisión',E['id'],'nivel',niv)

# --- versión instalable para GitHub Pages (carpeta docs/) ---
import shutil
html=open(os.path.join(B,'app','index.html'),encoding='utf-8').read()
HEAD=('<link rel="manifest" href="manifest.webmanifest">'
 '<meta name="theme-color" content="#00893a">'
 '<link rel="icon" type="image/png" href="icons/favicon-48.png">'
 '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
 '<meta name="mobile-web-app-capable" content="yes">'
 '<meta name="apple-mobile-web-app-capable" content="yes">'
 '<meta name="apple-mobile-web-app-status-bar-style" content="default">'
 '<meta name="apple-mobile-web-app-title" content="Alertas SMN">')
SW=('<script>if("serviceWorker" in navigator){addEventListener("load",function(){'
 'navigator.serviceWorker.register("sw.js").catch(function(){});});}</script>')
assert '</head>' in html and '</body>' in html
docs=html.replace('</head>',HEAD+'</head>',1).replace('</body>',SW+'</body>',1)
# la carga manual de emisiones queda solo en la copia de administración (app/), no en el sitio público
import re as _re
docs=_re.sub(r'<!--ADMIN-->.*?<!--/ADMIN-->','',docs,flags=_re.S)
assert 'Cargar una emisión nueva' not in docs
D=os.path.join(B,'docs'); os.makedirs(D,exist_ok=True)
open(os.path.join(D,'index.html'),'w',encoding='utf-8').write(docs)
shutil.copy(os.path.join(B,'app','placa.png'),os.path.join(D,'placa.png'))
shutil.copy(os.path.join(B,'app','recomendaciones.png'),os.path.join(D,'recomendaciones.png'))
emi={k:E[k] for k in ('id','sent','read')}
json.dump(emi,open(os.path.join(D,'emision.json'),'w'),ensure_ascii=False)
print('docs/index.html', len(docs))
