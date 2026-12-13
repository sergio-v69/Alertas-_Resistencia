import json, math, re, sys, os
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
sys.path.insert(0,D('datos'))
from PIL import Image, ImageDraw, ImageFont
import importlib.util as _u
_s=_u.spec_from_file_location('em',D('datos','emision_2026-12-12_1825.py')); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); ITEMS,CROP=_m.ITEMS,_m.CROP
S=2; W,H=1080*S,1920*S
WHITE=(255,255,255); INK=(30,30,30); MUT=(95,95,95); GREEN=(0,137,58); GREY=(230,230,230); DGREY=(67,64,65)
AM=(255,208,52); NA=(255,161,48); RO=(230,60,45); VE=(0,137,58)
NIV=1  # nivel vigente del SMN para Resistencia (1 amarillo, 2 naranja, 3 rojo)
NIVN={1:'Amarillo',2:'Naranja',3:'Rojo'}
HEAD={1:AM,2:NA,3:RO}[NIV]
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
T(P,164,'Estamos con',F(600,46),INK)
T(P,214,'ALERTA '+NIVN[NIV].upper(),F(900,80),INK)
f1=F(600,34); f2=F(900,34)
T(P,312,'Emitida por el ',f1,INK); T(P+tw('Emitida por el ',f1),312,'Servicio Meteorológico Nacional',f2,INK)
# ---------- vigencia ----------
vy=398
T(P,vy,'Desde hoy sábado 12 a las 18:25 h',F(900,40),INK)
T(P,vy+50,'hasta el lunes 14 a las 18 h',F(900,40),INK)
T(P,vy+104,'Resistencia, Barranqueras, Fontana y Puerto Vilelas',F(700,29),GREEN)
# ---------- mapa ----------
k=1304.78
def m(p): return math.log(math.tan(math.pi/4+math.radians(p)/2))
def pj(lat,lon): return (273.1+k*math.radians(lon+73.577), k*(m(-21.781)-m(lat)))
LON0,LON1,LAT0,LAT1=CROP
X0,Y0=pj(LAT0,LON0); X1,Y1=pj(LAT1,LON1)
mx,my,mw,mh=P,556,1080-2*P,400
sc=mw/(pj(-27,-55.2)[0]-pj(-27,-63.6)[0])
cxm,cym=pj(-27.1,-59.4)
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
zones={}
for line in open(D('datos','poligonos_zonas_smn.txt')):
    kk,pts=line.strip().split('|'); zones[kk]=[pj(*map(float,q.split(','))) for q in pts.split()]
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
ze=[tp(*q) for q in zones['ZE']]
ld.line(ze+[ze[0]],fill=GREEN,width=int(5*S),joint='curve')
def lab(t,lat,lon,f,c=(110,100,60)):
    x,y=tp(*pj(lat,lon)); ld.text((x,y),t,font=f,fill=c,anchor='mm')
fl=F(800,21)
for t,la,lo in [('CHACO',-26.75,-61.05),('FORMOSA',-26.05,-59.0),('CORRIENTES',-27.85,-57.0),('PARAGUAY',-25.75,-57.0),('MISIONES',-27.62,-55.95)]:
    lab(t,la,lo,fl,(110,120,140) if t=='PARAGUAY' else (90,75,20))
def pt(t,lat,lon,big=False,dx=14,anchor='lm'):
    x,y=tp(*pj(lat,lon)); r=(11 if big else 7)*S
    ld.ellipse((x-r,y-r,x+r,y+r),fill=WHITE,outline=INK,width=int(3*S))
    ld.text((x+dx*S,y),t,font=F(900,30 if big else 22),fill=INK,anchor=anchor,stroke_width=int(5*S),stroke_fill=WHITE)
pt('Corrientes',-27.4692,-58.8306)
pt('Resistencia',-27.4514,-58.9867,True,dx=-18,anchor='rm')
pt('Formosa',-26.1849,-58.1731)
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).rounded_rectangle((mx*S,my*S,(mx+mw)*S,(my+mh)*S),radius=28*S,fill=255)
img.paste(lay,(0,0),mask); d=ImageDraw.Draw(img)
RR((mx,my,mx+mw,my+mh),28,outline=(200,200,200),width=int(2*S))
# chips
f=F(800,21); cy=my+14
t='Nivel máximo hasta el lunes'; RR((mx+14,cy,mx+14+tw(t,f)+28,cy+38),12,fill=WHITE); T(mx+28,cy+19,t,f,INK,'lm')
lx=mx+14; ly=my+mh-52
for name,c,box in (('Amarillo',AM,1),('Naranja: domingo de 6 a 12 h',NA,1),('Zona de Resistencia',GREEN,0)):
    w=tw(name,f)+62
    RR((lx,ly,lx+w,ly+38),12,fill=WHITE)
    if box: RR((lx+12,ly+9,lx+32,ly+29),5,fill=c)
    else: RR((lx+12,ly+9,lx+32,ly+29),5,outline=c,width=int(4*S))
    T(lx+42,ly+19,name,f,INK,'lm'); lx+=w+8
# ---------- franjas ----------
fy=980
T(P,fy,'Franjas horarias en Resistencia',F(900,34),INK)
days=[('Sábado 12',['p','p','p',1]),('Domingo 13',[1,1,1,1]),('Lunes 14',[1,1,1,0])]
names=['Mad.','Mañ.','Tarde','Noche']
gw=(1080-2*P-2*18)/3; cw=(gw-3*6)/4
for i,(dn,cells) in enumerate(days):
    x=P+i*(gw+18)
    T(x,fy+48,dn,F(800,27),INK)
    for j,c in enumerate(cells):
        cx0=x+j*(cw+6); y=fy+86
        col={'p':(225,225,225),1:AM,2:NA,0:VE}[c]
        RR((cx0,y,cx0+cw,y+78),12,fill=col)
        tc=WHITE if c==0 else (120,120,120) if c=='p' else INK
        T(cx0+cw/2,y+25,names[j],F(800,20),tc,'mm')
        T(cx0+cw/2,y+54,{'p':'pasó',1:'amarillo',2:'naranja',3:'rojo',0:'sin alerta'}[c],F(700,16),tc,'mm')
for i in (1,2):
    lx=P+i*(gw+18)-9
    d.line(((lx*S,(fy+44)*S),(lx*S,(fy+164)*S)),fill=(150,150,150),width=int(2*S))
T(P,fy+174,'Madrugada 0 a 6 h · Mañana 6 a 12 h · Tarde 12 a 18 h · Noche 18 a 24 h',F(600,20),MUT)
# ---------- qué se espera ----------
ey=1190
T(P,ey,'Se esperan tormentas de variada',F(900,34),INK)
T(P,ey+40,'intensidad, algunas fuertes.',F(900,34),INK)
body=['Podrían estar acompañadas por abundantes lluvias en cortos','períodos (de 30 a 70 mm, puntualmente más), granizo, ráfagas','que pueden superar los 70 km/h y actividad eléctrica frecuente.']
for i,l in enumerate(body): T(P,ey+86+i*31,l,F(600,24),INK)
# ---------- recomendaciones ----------
ry=1390
tri(P+28,ry+26,52,fill=WHITE,out=GREEN,ow=5)
f=F(900,30); t='RECOMENDACIONES:'
RR((P+62,ry+4,P+62+tw(t,f)+44,ry+50),23,outline=GREEN,width=int(3*S))
T(P+80,ry+27,t,f,INK,'lm')
recs=[('No sacar la basura',' y mantener limpios desagües y zanjas.'),
      ('Desconectar los aparatos eléctricos',' y bajar los interruptores.'),
      ('Asegurar techos, chapas y objetos',' que puedan volarse.'),
      ('Permanecer en un lugar seguro,',' lejos de árboles y postes.'),
      ('Evitar circular',' por calles inundadas.')]
d.line(((P+10)*S,(ry+68)*S,(P+10)*S,(ry+62+5*31)*S),fill=GREEN,width=int(3*S))
fb=F(900,24); fn=F(600,24)
for i,(b,n) in enumerate(recs):
    y=ry+62+i*31
    d.ellipse(((P+26)*S,(y+12)*S,(P+33)*S,(y+19)*S),fill=GREEN)
    T(P+44,y,b,fb,INK); T(P+44+tw(b,fb),y,n,fn,INK)
# ---------- teléfonos ----------
cy=1612
d.rounded_rectangle(((P-8)*S,cy*S,(1080-P+8)*S,(1920+40)*S),radius=36*S,outline=GREEN,width=int(3*S))
t='Ante cualquier emergencia, contactate a los teléfonos:'; f=F(900,27)
T(540,cy+30,t,f,INK,'mm'); w=tw(t,f); d.line(((540-w/2)*S,(cy+48)*S,(540+w/2)*S,(cy+48)*S),fill=INK,width=int(2*S))
def paste(name,x,y,h):
    c=Image.open(D('assets',name)).convert('RGB'); c=c.resize((int(c.width*h/c.height*S),int(h*S)),Image.LANCZOS); img.paste(c,(int(x*S),int(y*S)))
paste('resibot.png',P+6,cy+60,104)              # ResiBot
paste('telefono.png',P+110,cy+70,34)              # teléfono
T(P+150,cy+87,'3624 858825',F(900,38),GREEN,'lm')
T(P+112,cy+124,'Centro de Atención Digital',F(800,20),GREEN,'lm')
# Defensa Civil
bx=556
dx0,dy0=bx+8,cy+54
tr=[(dx0+32,dy0),(dx0+64,dy0+58),(dx0,dy0+58)]
d.polygon([(x*S,y*S) for x,y in tr],fill=(41,171,226))
d.ellipse(((dx0+15)*S,(dy0+24)*S,(dx0+49)*S,(dy0+55)*S),fill=WHITE)
T(dx0+32,dy0+40,'DC',F(900,16),(225,35,40),'mm')
T(bx+84,cy+66,'DIRECCIÓN GENERAL DE',F(700,17),DGREY,'lm')
T(bx+84,cy+90,'DEFENSA CIVIL',F(900,26),DGREY,'lm')
paste('whatsapp.png',bx+12,cy+122,52)            # WhatsApp
T(bx+80,cy+134,'362 516 2913',F(900,30),GREEN,'lm')
T(bx+80,cy+166,'362 529 9957',F(900,30),GREEN,'lm')

# ---------- pie gris con logo ----------
fy2=1800
d.rounded_rectangle((0,fy2*S,W,(1920+60)*S),radius=60*S,fill=GREY)
lg=Image.open(D('assets','logo_municipalidad.png')).convert('RGBA')
lh=110; lw=lg.width*lh/lg.height
lg=lg.resize((int(lw*S),int(lh*S)),Image.LANCZOS)
img.paste(lg,(int(P*S),int((fy2+6)*S)),lg)
lx2=P+lw+20
d.line((lx2*S,(fy2+30)*S,lx2*S,(fy2+90)*S),fill=(160,160,160),width=int(2*S))
T(lx2+18,fy2+38,'Subsecretaría de',F(700,22),DGREY)
T(lx2+18,fy2+62,'Asuntos Hídricos',F(900,24),GREEN)
T(1080-P,fy2+46,'Fuente: Servicio Meteorológico Nacional',F(800,21),DGREY,'ra')
T(1080-P,fy2+74,'Emisión del sábado 12/12 a las 18:25 h',F(600,21),DGREY,'ra')
out=img.resize((1080,1920),Image.LANCZOS); out.save(sys.argv[1] if len(sys.argv)>1 else D('flyer','flyer.png'),optimize=True)
print('ok')
