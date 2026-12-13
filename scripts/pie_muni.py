# Pie gris de los flyers: solo el logo de la Municipalidad de Resistencia, centrado y en grande,
# y una línea de texto chica abajo (fuente, emisión o dónde seguir las alertas).
import os
from PIL import Image, ImageFont
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=lambda *a: os.path.join(BASE,*a)
GREY=(230,230,230); DGREY=(67,64,65)
TOP=1710   # el pie va de acá hasta el borde inferior (1920)
def F(w,s,S): return ImageFont.truetype(D('assets','fonts',f'Nunito-{w}.ttf'),int(s*S))
def dibujar(img,d,S,linea):
    W=img.width
    d.rounded_rectangle((0,TOP*S,W,(1920+60)*S),radius=60*S,fill=GREY)
    lg=Image.open(D('assets','logo_municipalidad.png')).convert('RGBA')
    lh=150; lw=lg.width*lh/lg.height
    lg=lg.resize((int(lw*S),int(lh*S)),Image.LANCZOS)
    img.paste(lg,(int((540-lw/2)*S),int((TOP+14)*S)),lg)
    d.text((540*S,1892*S),linea,font=F(700,22,S),fill=DGREY,anchor='mm')
