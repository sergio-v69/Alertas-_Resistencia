# Dibuja los íconos nuevos de recomendaciones como máscaras alfa (mismo formato que los otros).
import os, math
from PIL import Image, ImageDraw
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','iconos_recomendaciones')
N=512
def new(): m=Image.new('L',(N,N),0); return m,ImageDraw.Draw(m)
def save(m,n):
    img=Image.new('RGBA',(N,N),(0,0,0,0)); img.putalpha(m); img.save(os.path.join(B,n+'.png'))
# auto en calle anegada
m,d=new()
d.rounded_rectangle((70,190,442,330),40,fill=255)          # carrocería
d.polygon([(140,195),(190,110),(330,110),(385,195)],fill=255) # cabina
d.polygon([(178,185),(210,135),(250,135),(250,185)],fill=0)
d.polygon([(270,185),(270,135),(312,135),(345,185)],fill=0)
for cx in (150,362): d.ellipse((cx-48,290,cx+48,386),fill=0); d.ellipse((cx-34,304,cx+34,372),fill=255)
d.rectangle((0,340,N,N),fill=0)
for k,y in enumerate((352,420)):
    pts=[]
    for x in range(20,493,4): pts.append((x,y+14*math.sin((x+k*40)/34)))
    d.line(pts,fill=255,width=26,joint='curve')
save(m,'anegada')
# reloj con bolsa (horario de recolección)
m,d=new()
d.ellipse((50,50,370,370),fill=255); d.ellipse((84,84,336,336),fill=0)
d.line((210,210,210,122),fill=255,width=28); d.line((210,210,278,248),fill=255,width=28)
d.ellipse((193,193,227,227),fill=255)
d.ellipse((290,290,470,470),fill=0)
d.rounded_rectangle((322,340,448,456),22,fill=255)
d.polygon([(348,342),(385,298),(422,342)],fill=255)
d.ellipse((370,284,400,314),fill=255)
save(m,'horario')
# ramas y hojas (restos verdes)
m,d=new()
d.line((60,470,300,230),fill=255,width=34)
d.line((300,230,440,90),fill=255,width=26)
def hoja(cx,cy,ang,L=150,Wd=78):
    pts=[]
    for t in range(0,181,6):
        a=math.radians(t); x=L*(t/180); y=Wd/2*math.sin(a)
        pts.append((x,y))
    pts+= [(x,-y) for x,y in reversed(pts)]
    ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    d.polygon([(cx+x*ca-y*sa,cy+x*sa+y*ca) for x,y in pts],fill=255)
hoja(180,350,-155); hoja(180,350,-75); hoja(290,240,-160); hoja(290,240,-65)
hoja(380,150,-135,140); hoja(380,150,-10,140)
save(m,'ramas')
print('ok')
