# Flyer 9:16 de recomendaciones para los días de lluvia, estilo Municipalidad de Resistencia.
# Textos tomados de las placas oficiales de la Municipalidad (recomendaciones y alerta).
import sys, os
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=2; W,H=1080*S,1920*S
WHITE=(255,255,255); INK=(35,35,35); GREEN=(0,137,58); LGREEN=(228,243,233); GREY=(230,230,230); DGREY=(67,64,65)
def F(w,s): return ImageFont.truetype(D('assets','fonts',f'Nunito-{w}.ttf'),int(s*S))
img=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(img); P=60
def T(x,y,t,f,c=INK,anchor='la'): d.text((x*S,y*S),t,font=f,fill=c,anchor=anchor)
def tw(t,f): return d.textlength(t,font=f)/S
def RR(b,r,**k): d.rounded_rectangle(tuple(v*S for v in b),radius=r*S,**k)
# ---------- encabezado verde ----------
HH=330; R=140
d.rectangle((0,0,W,HH*S),fill=GREEN)
d.rectangle((0,(HH-R)*S,R*S,HH*S),fill=WHITE)
d.pieslice((0,(HH-2*R)*S,2*R*S,HH*S),90,180,fill=GREEN)
# paraguas
ux,uy,ur=895,150,110
d.pieslice(((ux-ur)*S,(uy-ur)*S,(ux+ur)*S,(uy+ur)*S),180,360,fill=(238,88,64))
for i in range(4):  # festón inferior
    cx=ux-ur+ur/4+i*ur/2; rr=ur/4
    d.pieslice(((cx-rr)*S,(uy-rr)*S,(cx+rr)*S,(uy+rr)*S),180,360,fill=GREEN)
for i in range(1,4):
    cx=ux-ur+i*ur/2
    d.line((ux*S,(uy-ur)*S,cx*S,uy*S),fill=(205,60,45),width=int(4*S))
d.rectangle(((ux-6)*S,(uy-ur-22)*S,(ux+6)*S,(uy-ur+4)*S),fill=(40,52,72))
d.line((ux*S,(uy-4)*S,ux*S,(uy+112)*S),fill=(40,52,72),width=int(14*S))
d.arc(((ux-50)*S,(uy+80)*S,(ux+7)*S,(uy+140)*S),0,180,fill=(40,52,72),width=int(14*S))
for (x,y,r) in [(-150,-40,15),(-120,-110,13),(150,-90,13),(130,30,11)]:
    cx,cy=ux+x,uy+y
    d.polygon([((cx)*S,(cy-r*1.8)*S),((cx-r*0.9)*S,(cy-r*0.2)*S),((cx+r*0.9)*S,(cy-r*0.2)*S)],fill=(150,215,245))
    d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=(150,215,245))
T(P,58,'RECOMENDACIONES',F(800,44),WHITE)
T(P,112,'PARA LOS DÍAS',F(900,74),WHITE)
T(P,194,'DE LLUVIA',F(900,74),WHITE)
# ---------- recomendaciones ----------
RECS=[('casa','Permanecé','en un lugar seguro.'),
      ('enchufe','Desconectá','los aparatos eléctricos y bajá los interruptores principales.'),
      ('desague','Mantené','limpios desagües y canaletas.'),
      ('macetas','Asegurá','objetos que puedan volarse.'),
      ('poste','No toques','postes, cajas de luz o cables.'),
      ('arbol','Alejate','de árboles y no los uses como resguardo.'),
      ('basura','No saques','la basura ni la dejes suelta en la calle.'),
      ('horario','Respetá','los horarios de recolección de residuos.'),
      ('ramas','No dejes','restos verdes sueltos en la vía pública.'),
      ('anegada','No circules','por calles anegadas.'),
      ('velocidad','Circulá','despacio y con las luces bajas encendidas.'),
      ('rueda','Tené en cuenta','la distancia de frenado.')]
fb=F(900,31); fn=F(600,31)
y0=352; rh=101; tx=P+118; maxw=1080-P-tx
def lines(b,n):
    words=n.split(); out=[]; cur=b+' '; first=True
    for wd in words:
        if tw(cur+wd,fn)>maxw: out.append(cur.rstrip()); cur=wd+' '
        else: cur+=wd+' '
    out.append(cur.rstrip()); return out
for i,(ic,b,n) in enumerate(RECS):
    y=y0+i*rh
    if i: d.line(((tx)*S,(y-1)*S,(1080-P)*S,(y-1)*S),fill=(225,225,225),width=int(2*S))
    RR((P,y+9,P+92,y+92),22,fill=LGREEN)
    m=Image.open(D('assets','iconos_recomendaciones',ic+'.png')).getchannel('A').resize((int(74*S),int(74*S)),Image.LANCZOS).filter(ImageFilter.MaxFilter(3))
    col=Image.new('RGB',m.size,GREEN); img.paste(col,(int((P+9)*S),int((y+18)*S)),m)
    ls=lines(b,n); lh=37; ty=y+52-lh*len(ls)/2
    for j,l in enumerate(ls):
        yy=ty+j*lh
        if j==0:
            T(tx,yy,b,fb,GREEN); T(tx+tw(b+' ',fb),yy,l[len(b)+1:],fn,INK)
        else: T(tx,yy,l,fn,INK)
# ---------- teléfonos ----------
cy=1572
d.rounded_rectangle(((P-8)*S,cy*S,(1080-P+8)*S,(1920+40)*S),radius=36*S,outline=GREEN,width=int(3*S))
t='Ante cualquier emergencia, contactate a los teléfonos:'; f=F(900,29)
T(540,cy+32,t,f,INK,'mm'); w=tw(t,f); d.line(((540-w/2)*S,(cy+51)*S,(540+w/2)*S,(cy+51)*S),fill=INK,width=int(2*S))
def paste(name,x,y,h):
    c=Image.open(D('assets',name)).convert('RGB'); c=c.resize((int(c.width*h/c.height*S),int(h*S)),Image.LANCZOS); img.paste(c,(int(x*S),int(y*S)))
paste('resibot.png',P+6,cy+70,112)
paste('telefono.png',P+116,cy+82,36)
T(P+158,cy+100,'3624 858825',F(900,42),GREEN,'lm')
T(P+120,cy+140,'Centro de Atención Digital',F(800,22),GREEN,'lm')
bx=556; dx0,dy0=bx+8,cy+66
tr=[(dx0+32,dy0),(dx0+64,dy0+58),(dx0,dy0+58)]
d.polygon([(x*S,y*S) for x,y in tr],fill=(41,171,226))
d.ellipse(((dx0+15)*S,(dy0+24)*S,(dx0+49)*S,(dy0+55)*S),fill=WHITE)
T(dx0+32,dy0+40,'DC',F(900,16),(225,35,40),'mm')
T(bx+84,cy+78,'DIRECCIÓN GENERAL DE',F(700,18),DGREY,'lm')
T(bx+84,cy+104,'DEFENSA CIVIL',F(900,28),DGREY,'lm')
paste('whatsapp.png',bx+12,cy+140,54)
T(bx+82,cy+152,'362 516 2913',F(900,32),GREEN,'lm')
T(bx+82,cy+186,'362 529 9957',F(900,32),GREEN,'lm')
# ---------- pie gris ----------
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
T(1080-P,fy2+46,'Seguí las alertas oficiales en',F(600,21),DGREY,'ra')
T(1080-P,fy2+74,'smn.gob.ar/alertas',F(800,22),DGREY,'ra')
out=img.resize((1080,1920),Image.LANCZOS); out.save(sys.argv[1] if len(sys.argv)>1 else D('flyer','recomendaciones.png'),optimize=True)
print('ok')
