import json, math, re, sys, os
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
sys.path.insert(0,D('scripts'))
from PIL import Image, ImageDraw, ImageFont
import emision as EM
E=EM.cargar(); RS=EM.resumen(E)
CROP=(-63.3,-55.5,-23.8,-30.2)
ITEMS=[(i['z'],i['a'],i['b'],i['l']) for i in E['_items'] if i['b']>E['_ref'] and E['zones'].get(i['z'],{}).get('nea',True)]  # el flyer muestra solo el NEA
S=2; W,H=1080*S,1920*S
WHITE=(255,255,255); INK=(30,30,30); MUT=(95,95,95); GREEN=(0,137,58); GREY=(230,230,230); DGREY=(67,64,65)
AM=(255,208,52); NA=(255,161,48); RO=(230,60,45); VE=(0,137,58)
NIV=RS['niv']  # nivel máximo del SMN para Resistencia en esta emisión (0 sin alerta)
NIVN={0:'Sin alerta',1:'Amarillo',2:'Naranja',3:'Rojo'}
HEAD={0:VE,1:AM,2:NA,3:RO}[NIV]
HINK=WHITE if NIV in (0,3) else INK
LV={1:AM,2:NA,3:RO}
def F(w,s): return ImageFont.truetype(D('assets','fonts',f'Nunito-{w}.ttf'),int(s*S))
img=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(img)
P=60
def T(x,y,t,f,c=INK,anchor='la'): d.text((x*S,y*S),t,font=f,fill=c,anchor=anchor)
def tw(t,f): return d.textlength(t,font=f)/S
def RR(b,r,**k): d.rounded_rectangle(tuple(v*S for v in b),radius=r*S,**k)
def tri(cx,cy,s,fill=AM,out=INK,ow=4):
    pts=[(cx,cy-s*0.55),(cx+s*0.6,cy+s*0.45),(cx-s*0.6,cy+s*0.45)]
    d.polygon([(x*S,y*S) for x,y in pts],fill=fill)
    d.line([(x*S,y*S) for x,y in pts+[pts[0]]],fill=out,width=int(ow*S),joint='curve')
    d.rounded_rectangle(((cx-3)*S,(cy-s*0.22)*S,(cx+3)*S,(cy+s*0.15)*S),radius=3*S,fill=out)
    d.ellipse(((cx-4)*S,(cy+s*0.23)*S,(cx+4)*S,(cy+s*0.31)*S),fill=out)
# ---------- encabezado ----------
HH=372
d.rectangle((0,0,W,HH*S),fill=HEAD)
# esquina inferior izquierda redondeada (como la placa oficial)
R=150
d.rectangle((0,(HH-R)*S,R*S,HH*S),fill=WHITE)
d.pieslice((0,(HH-2*R)*S,2*R*S,HH*S),90,180,fill=HEAD)
if NIV:
    # píldora Atención
    f=F(900,46); t='Atención'; w=tw(t,f)
    RR((P,48,P+w+150,48+82),41,fill=WHITE)
    tri(P+40,48+41,46); T(P+75,48+41,t,f,INK,'lm'); tri(P+75+w+38,48+41,46)
    # ícono de tormenta
    cx,cy=905,105
    for (x,y,r) in [(-55,10,42),(0,-18,52),(55,8,40),(10,25,40),(-20,22,38)]:
        d.ellipse(((cx+x-r)*S,(cy+y-r)*S,(cx+x+r)*S,(cy+y+r)*S),fill=(120,120,125),outline=INK,width=int(4*S))
    for (x,y,r) in [(-55,10,38),(0,-18,48),(55,8,36),(10,25,36),(-20,22,34)]:
        d.ellipse(((cx+x-r)*S,(cy+y-r)*S,(cx+x+r)*S,(cy+y+r)*S),fill=(130,130,136))
    bolt=[(cx-10,cy+40),(cx-34,cy+92),(cx-12,cy+92),(cx-26,cy+135),(cx+22,cy+74),(cx+0,cy+74),(cx+14,cy+40)]
    d.polygon([(x*S,y*S) for x,y in bolt],fill=(255,214,0),outline=INK,width=int(4*S))
    for dx in (40,62,-60):
        d.line(((cx+dx)*S,(cy+60)*S,(cx+dx-12)*S,(cy+92)*S),fill=INK,width=int(5*S))
else:
    f=F(900,46); t='Información'; w=tw(t,f)
    RR((P,48,P+w+60,48+82),41,fill=WHITE); T(P+30,48+41,t,f,GREEN,'lm')
    cx,cy,r=905,140,95
    d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=WHITE)
    d.line([((cx-48)*S,(cy+2)*S),((cx-12)*S,(cy+40)*S),((cx+52)*S,(cy-38)*S)],fill=GREEN,width=int(22*S),joint='curve')
if NIV:
    # si la alerta todavía no empezó, no dice "Estamos con" sino para cuándo está prevista
    if RS['desde'] and RS['desde']>RS['ref']:
        _dd=(EM.art(RS['desde']).date()-EM.art(RS['ref']).date()).days
        top='Prevista para hoy' if _dd==0 else 'Prevista para mañana' if _dd==1 else f"Prevista para el {EM.dia(RS['desde'])} {EM.art(RS['desde']).day}"
    else: top='Estamos con'
    T(P,164,top,F(600,46),HINK)
    T(P,214,'ALERTA '+NIVN[NIV].upper(),F(900,80),HINK)
    f1=F(600,34); f2=F(900,34)
    T(P,312,'Emitida por el ',f1,HINK); T(P+tw('Emitida por el ',f1),312,'Servicio Meteorológico Nacional',f2,HINK)
else:
    T(P,164,'Resistencia está',F(600,46),HINK)
    T(P,214,'SIN ALERTA',F(900,80),HINK)
    f1=F(600,34); f2=F(900,34)
    T(P,312,'Según el ',f1,HINK); T(P+tw('Según el ',f1),312,'Servicio Meteorológico Nacional',f2,HINK)
# ---------- vigencia ----------
vy=398
if NIV:
    T(P,vy,EM.cuando(RS['desde'],RS['ref'],'Desde'),F(900,44),INK)
    T(P,vy+54,EM.cuando(RS['hasta'],RS['ref'],'hasta'),F(900,44),INK)
else:
    T(P,vy,'No hay alertas vigentes',F(900,44),INK)
    T(P,vy+54,EM.pie_txt(E),F(900,44),INK)
T(P,vy+114,'Resistencia, Barranqueras, Fontana y Puerto Vilelas',F(700,31),GREEN)
# ---------- mapa ----------
k=1304.78
def m(p): return math.log(math.tan(math.pi/4+math.radians(p)/2))
def pj(lat,lon): return (273.1+k*math.radians(lon+73.577), k*(m(-21.781)-m(lat)))
LON0,LON1,LAT0,LAT1=CROP
X0,Y0=pj(LAT0,LON0); X1,Y1=pj(LAT1,LON1)
mx,my,mw,mh=P,576,1080-2*P,430
sc=mw/(pj(-27,-55.6)[0]-pj(-27,-63.2)[0])
cxm,cym=pj(-27.32,-59.3)
ox=mx+mw/2-(cxm-X0)*sc; oy=my+mh/2-(cym-Y0)*sc
def tp(x,y): return ((ox+(x-X0)*sc)*S,(oy+(y-Y0)*sc)*S)
g=json.load(open(D('datos','geo_provincias_departamentos.json')))
def rings(dd):
    out=[];cur=[]
    for c,a,b in re.findall(r'([MLZ])\s*(-?[\d.]+)?[ ,]*(-?[\d.]+)?',dd):
        if c=='M':
            if cur: out.append(cur)
            cur=[(float(a),float(b))]
        elif c=='L': cur.append((float(a),float(b)))
        else:
            if cur: out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
lay=Image.new('RGB',(W,H),(214,228,240)); ld=ImageDraw.Draw(lay)
for p in g['prov']:
    for r in rings(p['d']): ld.polygon([tp(*q) for q in r],fill=(244,244,240))
zones={kk:[pj(la,lo) for la,lo in z['poly']] for kk,z in E['zones'].items()}
mxl={}
for z,a,b,l in ITEMS: mxl[z]=max(mxl.get(z,0),l)
for lvl in (1,2,3):
    for z,l in mxl.items():
        if l==lvl: ld.polygon([tp(*q) for q in zones[z]],fill=LV[l])
for key in ('chaco','ctes'):
    for p in g[key]:
        for r in rings(p['d']): ld.line([tp(*q) for q in r+[r[0]]],fill=(150,140,100),width=int(0.8*S))
for p in g['prov']:
    for r in rings(p['d']): ld.line([tp(*q) for q in r+[r[0]]],fill=DGREY,width=int(2.4*S))
# Departamento San Fernando (Resistencia, Barranqueras, Fontana, Puerto Vilelas) remarcado
SF=[p for p in g['chaco'] if p['n']=='San Fernando']
for p in SF:
    for r in rings(p['d']):
        q=[tp(*v) for v in r+[r[0]]]
        ld.line(q,fill=WHITE,width=int(15*S),joint='curve')
        ld.line(q,fill=GREEN,width=int(9*S),joint='curve')
def lab(t,lat,lon,f,c=(110,100,60)):
    x,y=tp(*pj(lat,lon)); ld.text((x,y),t,font=f,fill=c,anchor='mm')
fl=F(800,24)
for t,la,lo in [('CHACO',-26.75,-61.05),('FORMOSA',-26.05,-59.0),('CORRIENTES',-28.35,-57.55),('PARAGUAY',-25.75,-57.0),('MISIONES',-27.95,-56.2)]:
    lab(t,la,lo,fl,(110,120,140) if t=='PARAGUAY' else (90,75,20))
def pt(t,lat,lon,big=False,dx=14,anchor='lm'):
    x,y=tp(*pj(lat,lon)); r=(11 if big else 7)*S
    ld.ellipse((x-r,y-r,x+r,y+r),fill=WHITE,outline=INK,width=int(3*S))
    ld.text((x+dx*S,y),t,font=F(900,34 if big else 25),fill=INK,anchor=anchor,stroke_width=int(5*S),stroke_fill=WHITE)
pt('Corrientes',-27.4692,-58.8306)
pt('Resistencia',-27.4514,-58.9867,True,dx=-18,anchor='rm')
pt('Formosa',-26.1849,-58.1731)
if SF:
    sx,sy=tp(595.6,152.0)
    ld.text((sx-14*S,sy),'Dpto. San Fernando',font=F(900,23),fill=GREEN,anchor='rm',stroke_width=int(6*S),stroke_fill=WHITE)
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).rounded_rectangle((mx*S,my*S,(mx+mw)*S,(my+mh)*S),radius=28*S,fill=255)
img.paste(lay,(0,0),mask); d=ImageDraw.Draw(img)
RR((mx,my,mx+mw,my+mh),28,outline=(200,200,200),width=int(2*S))
# chips
f=F(800,23); cy=my+14
ACTUAL=RS['ref']-RS['sent']>EM.timedelta(minutes=30)  # flyer armado bastante después de la emisión
if ITEMS:
    t=f"Alertas vigentes a las {EM.hora(RS['ref'])}" if ACTUAL else 'Nivel máximo de esta emisión'
else: t='Sin zonas con alerta en el NEA'
RR((mx+14,cy,mx+14+tw(t,f)+28,cy+38),12,fill=WHITE); T(mx+28,cy+19,t,f,INK,'lm')
def periodo(l):
    its=[i for i in ITEMS if i[3]==l]
    sp=set((i[1],i[2]) for i in its)
    if len(sp)!=1: return ''
    a,b=sp.pop(); b=b-EM.timedelta(seconds=1)
    if EM.art(a).date()==EM.art(b).date():
        return f': {EM.dia(a)} de {EM.hora(a)[:-2]} a {EM.hora(b+EM.timedelta(seconds=1))}'
    return f': {EM.dia(a)} {EM.hora(a)} a {EM.dia(b)} {EM.hora(b+EM.timedelta(seconds=1))}'
chips=[]
for l in (1,2,3):
    if any(i[3]==l for i in ITEMS): chips.append([NIVN[l],periodo(l) if l>1 else '',LV[l],1])
if SF: chips.append(['Dpto. San Fernando','',GREEN,0])
tot=lambda: sum(tw(a+b,f)+70 for a,b,_,_ in chips)
for ch in chips:
    if tot()>mw-28: ch[1]=''
lx=mx+14; ly=my+mh-52
for name,per,c,box in chips:
    name=name+per
    w=tw(name,f)+62
    RR((lx,ly,lx+w,ly+38),12,fill=WHITE)
    if box: RR((lx+12,ly+9,lx+32,ly+29),5,fill=c)
    else: RR((lx+12,ly+9,lx+32,ly+29),5,outline=c,width=int(4*S))
    T(lx+42,ly+19,name,f,INK,'lm'); lx+=w+8
# ---------- franjas: grilla con un día por columna y una franja de 6 h por fila ----------
fy=1020
T(P,fy,'Franjas horarias en Resistencia',F(900,38),INK)
days=[(EM.dia(d0).capitalize()+' '+str(EM.art(d0).day),cl) for d0,cl in RS['dias']]
FRAN=[('Madrugada','0 a 6 h'),('Mañana','6 a 12 h'),('Tarde','12 a 18 h'),('Noche','18 a 24 h')]
ND=len(days); LW=150; GAP=8; RH=35; RG=5
cw=(1080-2*P-LW-(ND-1)*GAP)/ND
hy=fy+46; gy=fy+82
COLS={'p':(232,232,232),'n':(232,232,232),1:AM,2:NA,3:RO,0:VE}
TXT={'p':'pasó','n':'sin emisión',1:'amarillo',2:'naranja',3:'rojo',0:'sin alerta'}
for i,(dn,cells) in enumerate(days):
    x=P+LW+i*(cw+GAP)
    T(x+cw/2,hy+16,dn,F(800,26),INK,'mm')
    for j,c in enumerate(cells):
        y=gy+j*(RH+RG)
        RR((x,y,x+cw,y+RH),10,fill=COLS[c])
        tc=WHITE if c in (0,3) else (120,120,120) if c in ('p','n') else INK
        T(x+cw/2,y+RH/2+1,TXT[c],F(800,18),tc,'mm')
for j,(fn,fh) in enumerate(FRAN):
    y=gy+j*(RH+RG)
    T(P,y+11,fn,F(800,19),INK,"lm"); T(P,y+27,fh,F(600,15),MUT,"lm")
# líneas finas de la grilla
d.line(((P*S,(gy-5)*S),((1080-P)*S,(gy-5)*S)),fill=(205,205,205),width=int(1.5*S))
for i in range(ND):
    lx=P+LW+i*(cw+GAP)-GAP/2
    d.line(((lx*S,hy*S),(lx*S,(gy+4*RH+3*RG)*S)),fill=(205,205,205),width=int(1.5*S))
# ---------- qué se espera (texto oficial del SMN) ----------
import re as _re
def wrap(t,f,mw):
    out=[];cur=''
    for wd in t.split():
        if cur and tw(cur+' '+wd,f)>mw: out.append(cur); cur=wd
        else: cur=(cur+' '+wd).strip()
    if cur: out.append(cur)
    return out
desc=EM.desc_vigente(E,RS).strip()
if NIV and desc:
    sen=_re.split(r'(?<=\.)\s+',desc,maxsplit=1)
    tit=_re.sub(r'^(El|La|Las|Los) (área|zona|zonas|áreas) (será|serán|estará|estarán|continuará|continuarán)( siendo)? afectad[ao]s? por ','Se esperan ',sen[0])
    tit=tit[0].upper()+tit[1:]
    body=sen[1] if len(sen)>1 else ''
    body=_re.sub(r'^(Estas?|Las mismas|Los mismos) (podrían|podría)\b','Podrían',body)
elif NIV:
    tit='Seguí las indicaciones oficiales.'; body='El SMN no publicó un texto descriptivo para esta zona.'
else:
    tit='No hay alertas para Resistencia en esta emisión.'
    body='Igual conviene mantenerse informado: el SMN actualiza sus alertas alrededor de las 6:30 y las 18:30 h, y emite avisos a corto plazo cuando hace falta.'
ey=1272; bottom=1488
# recuadro de color con la descripción del alerta (estilo placa del SMN): franja con el nivel y texto abajo
BAND=50; PAD=16; IW=1080-2*P-2*PAD
col=LV.get(NIV,VE)
tint=tuple(int(c+(255-c)*0.78) for c in col)
htxt='ALERTA '+NIVN[NIV].upper() if NIV else 'SIN ALERTA PARA RESISTENCIA'
hink=WHITE if NIV in (0,3) else INK
# si el texto del SMN es muy largo, se achica la letra y, como último recurso, se dejan
# afuera las últimas oraciones del cuerpo (el texto completo sigue en la página)
_bs=_re.split(r'(?<=\.)\s+',body) if body else ['']
_fit=False
for _n in range(len(_bs),0,-1):
  body=' '.join(_bs[:_n])
  for ft,lt,fb,lb in ((30,36,22,28),(29,34,21,27),(28,33,20,25),(26,31,19,24),(24,29,18,22),(22,27,16.5,20),(21,25,15.5,19)):
    tl=wrap(tit,F(900,ft),IW); bl=wrap(body,F(600,fb),IW)
    if len(tl)==2:  # repartir el título en dos líneas parejas
        ws=tit.split(); best=None
        for k in range(1,len(ws)):
            a_,b_=' '.join(ws[:k]),' '.join(ws[k:])
            wa,wb=tw(a_,F(900,ft)),tw(b_,F(900,ft))
            if max(wa,wb)<=IW and (best is None or max(wa,wb)<best[0]): best=(max(wa,wb),[a_,b_])
        if best: tl=best[1]
    hh=len(tl)*lt+6+len(bl)*lb
    if BAND+2*PAD+hh<=bottom-ey: _fit=True; break
  if _fit: break
bh=BAND+2*PAD+hh
RR((P,ey,1080-P,ey+bh),22,fill=tint)
RR((P,ey,1080-P,ey+BAND+22),22,fill=col)
d.rectangle((P*S,(ey+BAND)*S,(1080-P)*S,(ey+BAND+22)*S),fill=tint)
T(540,ey+BAND/2+1,htxt,F(900,30),hink,'mm')
ty=ey+BAND+PAD-4
for i,l in enumerate(tl): T(P+PAD,ty+i*lt,l,F(900,ft),INK)
for i,l in enumerate(bl): T(P+PAD,ty+len(tl)*lt+6+i*lb,l,F(600,fb),INK)
# ---------- teléfonos ----------
cy=1500
d.rounded_rectangle(((P-8)*S,cy*S,(1080-P+8)*S,(1920+40)*S),radius=36*S,outline=GREEN,width=int(3*S))
t='Ante cualquier emergencia, contactate a los teléfonos:'; f=F(900,29)
T(540,cy+32,t,f,INK,'mm'); w=tw(t,f); d.line(((540-w/2)*S,(cy+51)*S,(540+w/2)*S,(cy+51)*S),fill=INK,width=int(2*S))
def paste(name,x,y,h):
    c=Image.open(D('assets',name)).convert('RGB'); c=c.resize((int(c.width*h/c.height*S),int(h*S)),Image.LANCZOS); img.paste(c,(int(x*S),int(y*S)))
paste('resibot.png',P+6,cy+66,112)              # ResiBot
paste('telefono.png',P+116,cy+78,36)              # teléfono
T(P+158,cy+96,'3624 858825',F(900,42),GREEN,'lm')
T(P+120,cy+136,'Centro de Atención Digital',F(800,22),GREEN,'lm')
# Defensa Civil
bx=556
dx0,dy0=bx+8,cy+62
tr=[(dx0+32,dy0),(dx0+64,dy0+58),(dx0,dy0+58)]
d.polygon([(x*S,y*S) for x,y in tr],fill=(41,171,226))
d.ellipse(((dx0+15)*S,(dy0+24)*S,(dx0+49)*S,(dy0+55)*S),fill=WHITE)
T(dx0+32,dy0+40,'DC',F(900,16),(225,35,40),'mm')
T(bx+84,cy+74,'DIRECCIÓN GENERAL DE',F(700,18),DGREY,'lm')
T(bx+84,cy+100,'DEFENSA CIVIL',F(900,28),DGREY,'lm')
paste('whatsapp.png',bx+12,cy+134,54)            # WhatsApp
T(bx+82,cy+146,'362 516 2913',F(900,32),GREEN,'lm')
T(bx+82,cy+180,'362 529 9957',F(900,32),GREEN,'lm')

# ---------- pie gris con logo ----------
import pie_muni
pie_muni.dibujar(img,d,S,EM.pie_txt(E),fuente_smn=True)
out=img.resize((1080,1920),Image.LANCZOS); out.save(sys.argv[1] if len(sys.argv)>1 else D('flyer','flyer.png'),optimize=True)
print('ok')
