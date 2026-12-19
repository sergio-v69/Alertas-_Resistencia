"""Lectura de datos/emision.json y textos en castellano para la app y el flyer.

Horas: el feed CAP del SMN marca las horas con -03:00, pero el reloj que escribe es
UTC (por ejemplo, la emisión de las 18:25 h de Argentina figura como 21:25:25).
Por eso smn_feed.py guarda el reloj tal cual como UTC, y acá se resta 3 h para la
hora de Argentina.
"""
import json, os
from datetime import datetime, timedelta, timezone
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
RUTA=os.path.join(BASE,'datos','emision.json')
UTC=timezone.utc
DIAS=['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
NIVN={0:'Sin alerta',1:'Amarillo',2:'Naranja',3:'Rojo'}
AMGR=[(-27.4514,-58.9867),(-27.4847,-58.9392),(-27.418,-59.028),(-27.513,-58.938)]

def P(s): return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)
def Z(d): return d.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
def art(d): return (d-timedelta(hours=3)).replace(tzinfo=None)
def hora(d):
    a=art(d); return f'{a.hour}:{a.minute:02d} h' if a.minute else f'{a.hour} h'
def dia(d): a=art(d); return DIAS[a.weekday()]
def fecha(d): a=art(d); return f'{a.day}/{a.month}'

def preparar(E):
    """Agrega las fechas ya convertidas. '_ref' es el momento en que se arma el flyer:
    lo que ya terminó antes de ese momento no cuenta para el nivel ni para la vigencia."""
    E['_sent']=P(E['sent']); E['_read']=P(E['read'])
    E['_ref']=max(E['_sent'],P(E['armado'])) if E.get('armado') else E['_sent']
    E['_items']=[dict(z=r[0],a=P(r[1]),b=P(r[2])+timedelta(seconds=1),l=r[3],ev=r[4]) for r in E['items']]
    return E

def cargar(ruta=RUTA):
    return preparar(json.load(open(ruta,encoding='utf-8')))

def clave_vigente(E):
    """Lo que muestra el flyer: si cambia, hay que rehacerlo aunque el SMN no haya emitido de nuevo."""
    R=resumen(E)
    return [R['niv'],Z(R['desde']) if R['desde'] else '',Z(R['hasta']) if R['hasta'] else '',R['events']]

def res_items(E): return [i for i in E['_items'] if i['z'] in E['res']]
def nivel(E,a,b,its=None):
    its=res_items(E) if its is None else its
    return max([i['l'] for i in its if i['a']<b and i['b']>a] or [0])

def resumen(E):
    """Datos que usan el flyer y los textos de compartir, para lo que rige desde '_ref'."""
    s=E['_sent']; ref=E['_ref']; its=[i for i in res_items(E) if i['b']>ref]
    R={'sent':s,'ref':ref,'niv':0,'events':[],'desde':None,'hasta':None}
    if its:
        R['niv']=max(i['l'] for i in its)
        # el encabezado nombra el nivel más alto con su propio horario (pedido de Sergio, 19/12):
        # si el rojo empieza a las 18 h, dice 'desde las 18 h' aunque antes rija naranja;
        # lo que viene antes y después se ve en las franjas
        top=[i for i in its if i['l']==R['niv']]
        R['desde']=max(s,min(i['a'] for i in top)); R['hasta']=max(i['b'] for i in top)
        evs=[]
        for i in sorted(its,key=lambda i:(-i['l'],i['a'])):
            if i['ev'] not in evs: evs.append(i['ev'])
        R['events']=evs
    # cuatro días desde la fecha en que se arma el flyer, en franjas de 6 h;
    # el SMN emite para las 72 h siguientes, lo que queda más allá es 'n' (sin emisión)
    a0=art(ref); base=datetime(a0.year,a0.month,a0.day,3,tzinfo=UTC)  # 0 h de Argentina
    hor=s+timedelta(hours=72)
    R['dias']=[]
    for k in range(4):
        d0=base+timedelta(days=k); celdas=[]
        for j in range(4):
            a=d0+timedelta(hours=6*j); b=a+timedelta(hours=6)
            celdas.append('p' if b<=ref else 'n' if b>hor else nivel(E,a,b,its))
        R['dias'].append((d0,celdas))
    return R

def desc_vigente(E,R):
    """Texto del SMN del tramo más alto que todavía rige para Resistencia (si el feed lo trae)."""
    D=E.get('descs') or {}
    its=[i for i in res_items(E) if i['b']>E['_ref']]
    for i in sorted(its,key=lambda i:(-i['l'],i['a'])):
        t=D.get(f"{i['l']}|{i['ev']}")
        if t: return t
    return E.get('desc','')

def cuando(d,ref,prefijo):
    """'Desde hoy sábado 12 a las 18:25 h' / 'hasta el lunes 14 a las 18 h'."""
    dd=(art(d).date()-art(ref).date()).days
    if dd==0: q='hoy '
    elif dd==1: q='mañana '
    else: q='el '
    return f'{prefijo} {q}{dia(d)} {art(d).day} a las {hora(d)}'

def eventos_txt(evs):
    evs=[e.lower() for e in evs]
    return evs[0] if len(evs)==1 else ', '.join(evs[:-1])+' y '+evs[-1]

def emision_txt(E): s=E['_sent']; return f'{dia(s)} {fecha(s)} a las {hora(s)}'
def pie_txt(E): return ('Revisado el ' if E.get('sin_alertas') else 'Emisión del ')+emision_txt(E)
