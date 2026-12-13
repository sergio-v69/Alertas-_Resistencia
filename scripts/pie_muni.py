# Pie gris de los flyers: logo de la Municipalidad y Subsecretaría de Asuntos Hídricos, en grande,
# y una línea de texto chica abajo (fuente, emisión o dónde seguir las alertas).
import os
from PIL import Image, ImageFont
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
GREY=(230,230,230); DGREY=(67,64,65); GREEN=(0,137,58)
TOP=1710   # el pie va de acá hasta el borde inferior (1920)
def F(w,s,S): return ImageFont.truetype(D('assets','fonts',f'Nunito-{w}.ttf'),int(s*S))
def dibujar(img,d,S,linea):
    W=img.width
    d.rounded_rectangle((0,TOP*S,W,(1920+60)*S),radius=60*S,fill=GREY)
    lg=Image.open(D('assets','logo_municipalidad.png')).convert('RGBA')
    lh=150; lw=lg.width*lh/lg.height
    f1,f2=F(700,32,S),F(900,38,S)
    tw=max(d.textlength('Subsecretaría de',font=f1),d.textlength('Asuntos Hídricos',font=f2))/S
    gap=26
    x0=(1080-(lw+2*gap+tw))/2
    lg=lg.resize((int(lw*S),int(lh*S)),Image.LANCZOS)
    y0=TOP+14
    img.paste(lg,(int(x0*S),int(y0*S)),lg)
    lx=x0+lw+gap; cy=y0+lh/2
    d.line((lx*S,(cy-46)*S,lx*S,(cy+46)*S),fill=(160,160,160),width=int(3*S))
    d.text(((lx+gap)*S,(cy-6)*S),'Subsecretaría de',font=f1,fill=DGREY,anchor='ls')
    d.text(((lx+gap)*S,(cy+38)*S),'Asuntos Hídricos',font=f2,fill=GREEN,anchor='ls')
    d.text((540*S,1892*S),linea,font=F(700,22,S),fill=DGREY,anchor='mm')
