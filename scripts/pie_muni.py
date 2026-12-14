# Pie gris de los flyers: solo el logo de la Municipalidad de Resistencia, centrado y en grande,
# y una línea de texto chica abajo (fuente, emisión o dónde seguir las alertas).
import os
from PIL import Image, ImageFont
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
GREY=(230,230,230); DGREY=(67,64,65)
TOP=1710   # el pie va de acá hasta el borde inferior (1920)
def F(w,s,S): return ImageFont.truetype(D('assets','fonts',f'Nunito-{w}.ttf'),int(s*S))
def logo(nombre,h,S):
    lg=Image.open(D('assets',nombre)).convert('RGBA'); w=lg.width*h/lg.height
    return lg.resize((int(w*S),int(h*S)),Image.LANCZOS),w
def dibujar(img,d,S,linea,fuente_smn=False):
    W=img.width
    d.rounded_rectangle((0,TOP*S,W,(1920+60)*S),radius=60*S,fill=GREY)
    lh=122 if fuente_smn else 150
    lg,lw=logo('logo_municipalidad.png',lh,S)
    img.paste(lg,(int((540-lw/2)*S),int((TOP+12)*S)),lg)
    f=F(700,22,S)
    if not fuente_smn:
        d.text((540*S,1892*S),linea,font=f,fill=DGREY,anchor='mm'); return
    # «Fuente: [logo del SMN]  ·  Emisión del …», centrado
    sm,sw=logo('logo_smn.png',68,S)
    a='Fuente:'; b='·  '+linea
    wa=d.textlength(a,font=f)/S; wb=d.textlength(b,font=f)/S; gap=12
    x=540-(wa+gap+sw+gap+wb)/2; y=1880
    d.text((x*S,y*S),a,font=f,fill=DGREY,anchor='lm'); x+=wa+gap
    img.paste(sm,(int(x*S),int((y-34)*S)),sm); x+=sw+gap
    d.text((x*S,y*S),b,font=f,fill=DGREY,anchor='lm')
