"""Lee el feed oficial CAP del SMN y guarda la emisión vigente en datos/emision.json.

Uso: python scripts/smn_feed.py [--force]

- Solo usa los feeds oficiales del SMN (ssl, www3 y www.smn.gob.ar). Nunca inventa datos.
- Si el feed no se puede leer o no parece el del SMN, sale con código 1 y no toca nada.
- Si la emisión es la misma que ya está guardada, no cambia el archivo (changed=false).
- Escribe changed=true/false en $GITHUB_OUTPUT cuando corre en GitHub Actions.
"""
import json, os, re, sys, html, hashlib, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emision as EM

FEED = 'https://ssl.smn.gob.ar/CAP/AR.php'
FEED_ACP = 'https://ssl.smn.gob.ar/feeds/CAP/avisocortoplazo/rss_acpCAP.xml'
HOST_OK = ('https://ssl.smn.gob.ar/', 'https://www3.smn.gob.ar/', 'https://www.smn.gob.ar/')
UA = {'User-Agent': 'alertas-smn-resistencia (GitHub Actions)'}
SEV = {'Moderate': 1, 'Severe': 2, 'Extreme': 3}
BOX = (-64.9, -53.4, -31.0, -22.6)  # lon0, lon1, lat0, lat1: zona del mapa (NEA)
UTC = timezone.utc
RES_PT = EM.AMGR

class Limitado(Exception):
    """El SMN contestó 429 o 503: pide que se le consulte menos. 'espera' es su Retry-After en segundos (0 si no lo dice)."""
    def __init__(self, url, code, espera):
        super().__init__(f'HTTP {code} del SMN en {url} (Retry-After: {espera or "sin dato"})')
        self.espera = espera

PAUSA = float(os.environ.get('SMN_PAUSA', '0.8'))  # segundos mínimos entre un pedido y el siguiente
_ultimo = [0.0]
_cache = {}  # los CAP no cambian de contenido: lo ya bajado no se vuelve a pedir en la misma corrida

def get(url, tries=3):
    """Baja una dirección del SMN de a un pedido por vez, con pausa entre pedidos.
    Ante un 429 o 503 no reintenta enseguida: avisa con Limitado para que main() espere."""
    if not url.startswith(HOST_OK):
        raise ValueError('URL fuera del SMN: ' + url)
    if url in _cache:
        return _cache[url]
    err = None
    for k in range(tries):
        falta = _ultimo[0] + PAUSA - time.monotonic()
        if falta > 0: time.sleep(falta)
        _ultimo[0] = time.monotonic()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                raw = r.read()
            if url != FEED and url != FEED_ACP: _cache[url] = raw
            return raw
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                ra = (e.headers.get('Retry-After') or '').strip()
                raise Limitado(url, e.code, int(ra) if ra.isdigit() else 0)
            err = e; time.sleep(5 * (k + 1))
        except Exception as e:
            err = e; time.sleep(5 * (k + 1))
    raise err

def txt(el, tag):
    x = el.find('{*}' + tag) if el is not None else None
    if x is None: x = el.find(tag) if el is not None else None
    return (x.text or '').strip() if x is not None else ''

def rss_items_texto(raw, err):
    """Respaldo si el RSS del SMN no es XML válido: saca los enlaces de los items con una expresión regular."""
    t = raw.decode('utf-8', 'replace')
    ls = t.splitlines()
    m = re.search(r'line (\d+)', str(err)); n = int(m.group(1)) if m else 0
    if n:
        print('RSS del SMN mal formado; líneas cercanas al error:', file=sys.stderr)
        for i in range(max(0, n - 3), min(len(ls), n + 1)):
            print(f'  {i + 1}: {ls[i][:240]!r}', file=sys.stderr)
    cab = t[:3000].lower()
    tt = re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I)
    titulo = (tt.group(1).strip() if tt else '')[:160]
    # Enlaces de los items en cualquiera de los servidores del SMN, más cualquier enlace a un archivo CAP
    # que aparezca en el texto (a veces el SMN sirve el RSS con otro formato o mezcla servidores).
    links = re.findall(r'<item\b.*?<link>\s*(https://(?:ssl|www3|www)\.smn\.gob\.ar/[^<\s]+?)\s*</link>', t, re.S)
    links += re.findall(r'(https://(?:ssl|www3|www)\.smn\.gob\.ar/[^\s"\'<>]*CAP_\d{14}[^\s"\'<>]*)', t)
    links = list(dict.fromkeys(html.unescape(u) for u in links))
    hosts = {}
    for u in links: h = u.split('/')[2]; hosts[h] = hosts.get(h, 0) + 1
    print('Servidores en el RSS:', hosts, file=sys.stderr)
    smn = 'smn' in (titulo + cab).lower() or 'meteorol' in (titulo + cab).lower()
    if not links or not smn:
        print('El SMN devolvió una página en lugar del RSS; título:', repr(titulo), file=sys.stderr)
        print('  comienzo:', repr(t[:400]), file=sys.stderr)
        raise ValueError('El RSS no parece del SMN')
    links = [html.unescape(u) for u in links]
    print(f'Uso {len(links)} enlaces sacados del texto del RSS.', file=sys.stderr)
    return links

def rss_items(raw):
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        return rss_items_texto(raw, e)
    ch = root.find('channel')
    if ch is None: return rss_items_texto(raw, 'sin <channel>')
    title = (txt(ch, 'title') + ' ' + txt(ch, 'description') + ' ' + txt(ch, 'copyright')).lower()
    if 'meteorol' not in title and 'smn' not in title:
        raise ValueError('El RSS no parece del SMN')
    return [txt(i, 'link') for i in ch.findall('item') if txt(i, 'link')]

def stamp(url):
    m = re.search(r'CAP_(\d{14})', url)
    return datetime.strptime(m.group(1), '%Y%m%d%H%M%S').replace(tzinfo=UTC) if m else None

def pip(lat, lon, poly):
    c = False; n = len(poly)
    for i in range(n):
        (a, b), (e, f) = poly[i], poly[i - 1]
        if (a > lat) != (e > lat) and lon < (f - b) * (lat - a) / (e - a) + b: c = not c
    return c

def in_box(poly):
    lats = [p[0] for p in poly]; lons = [p[1] for p in poly]
    return max(lons) > BOX[0] and min(lons) < BOX[1] and max(lats) > BOX[2] and min(lats) < BOX[3]

def parse_cap(raw):
    root = ET.fromstring(raw)
    out = {'sent': txt(root, 'sent'), 'msgType': txt(root, 'msgType'), 'infos': []}
    for info in root.findall('{*}info'):
        I = {k: txt(info, k) for k in ('event', 'severity', 'onset', 'effective', 'expires', 'headline', 'description')}
        I['areas'] = []
        for area in info.findall('{*}area'):
            for pg in area.findall('{*}polygon'):
                pts = []
                for q in (pg.text or '').split():
                    try:
                        la, lo = map(float, q.split(','))
                        pts.append((la, lo))
                    except ValueError:
                        pass
                if len(pts) >= 3: I['areas'].append((txt(area, 'areaDesc'), pts))
        out['infos'].append(I)
    return out

def make_clock(caps, now):
    """Decide cómo leer las horas del CAP.

    El SMN escribe '-03:00', pero hasta ahora su reloj es UTC: los cortes de las
    franjas caen a las 21, 03, 09 y 15 h del reloj, que son las 18, 0, 6 y 12 h de
    Argentina. Se mira dónde caen los cortes (onset/expires redondeados a la hora):
    si caen en horas 3, 9, 15 o 21, el reloj es UTC; si caen en 0, 6, 12 o 18, la
    marca -03:00 es correcta. Si no hay cortes que mirar, se asume UTC, que es lo
    observado.
    """
    utc = art = 0
    for c in caps:
        for I in c['infos']:
            for k in ('onset', 'expires'):
                v = I.get(k) or ''
                if len(v) < 19: continue
                t = datetime.fromisoformat(v[:19])
                if t.second == 59: t += timedelta(seconds=1)
                if t.minute or t.second: continue
                if t.hour % 6 == 3: utc += 1
                elif t.hour % 6 == 0: art += 1
    def with_off(s): return datetime.fromisoformat(s).astimezone(UTC)
    def as_utc(s): return datetime.fromisoformat(s[:19]).replace(tzinfo=UTC)
    if art > utc:
        return with_off, False
    return as_utc, True

def leido(fetch, url, parser, tries=3, wait=20):
    """Baja y lee un XML del SMN; si llega cortado (el SMN lo está escribiendo), espera y reintenta."""
    for k in range(tries):
        try:
            return parser(fetch(url))
        except ET.ParseError as e:
            _cache.pop(url, None)  # no guardar un archivo cortado
            print(f'XML incompleto o mal formado en {url}: {e} (intento {k + 1} de {tries})', file=sys.stderr)
            if k == tries - 1: raise ValueError(f'XML mal formado en {url}: {e}')
            time.sleep(wait * (k + 1))

def leer(now=None, fetch=get, publicada=None):
    """Lee la emisión vigente. Si 'publicada' es el id de la emisión ya guardada y el RSS
    sigue trayendo esa misma, devuelve {'mismo': id} sin bajar los CAP (un solo pedido al SMN)."""
    now = now or datetime.now(UTC)
    links = leido(fetch, FEED, rss_items)
    st = [(stamp(u), u) for u in links]
    st = [x for x in st if x[0]]
    if not st:
        return None  # feed válido pero sin alertas
    top = max(t for t, _ in st)
    if publicada and top.strftime('CAP_%Y%m%d%H%M%S') == publicada:
        return {'mismo': publicada}
    emi = [u for t, u in st if t >= top - timedelta(minutes=60)]
    print(f'Emisión nueva en el RSS: bajo {len(emi)} archivos CAP de a uno.', file=sys.stderr)
    caps = [leido(fetch, u, parse_cap) for u in emi]
    clock, utc_clock = make_clock(caps, now)
    sent = max(clock(c['sent']) for c in caps if c['sent'])
    zones = {}; zkey = {}; items = []; descs = {}
    for c in caps:
        if c['msgType'] == 'Cancel': continue
        for I in c['infos']:
            lv = SEV.get(I['severity'], 0)
            on = I['onset'] or I['effective']
            if not lv or not on or not I['expires']: continue
            a, b = clock(on), clock(I['expires'])
            if b <= sent: continue
            for desc, pts in I['areas']:
                # todo el país para el mapa; 'nea' marca las zonas que van a la tabla y al flyer
                h = hashlib.md5(' '.join(f'{la:.3f},{lo:.3f}' for la, lo in pts).encode()).hexdigest()
                if h not in zkey:
                    zkey[h] = None; zones[h] = {'poly': [[la, lo] for la, lo in pts], 'area': desc, 'nea': in_box(pts)}
                items.append([h, EM.Z(a), EM.Z(b - timedelta(seconds=1) if b.second == 0 else b), lv, I['event'] or 'Alerta'])
                if any(pip(la, lo, pts) for la, lo in RES_PT):
                    d = html.unescape(I['description'])
                    d = re.sub(r'<[^>]+>', ' ', d); d = re.sub(r'\s+', ' ', d).strip()
                    descs[(lv, I['event'])] = d
    items.sort(key=lambda r: (r[0], r[3], r[4], r[2], r[1]))
    dd = []
    for r in items:
        if dd and dd[-1][0] == r[0] and dd[-1][2:] == r[2:] and abs((EM.P(r[1]) - EM.P(dd[-1][1])).total_seconds()) < 300:
            continue
        dd.append(r)
    items = dd
    # claves legibles: la de Resistencia primero
    res = [h for h in zones if any(pip(la, lo, [tuple(p) for p in zones[h]['poly']]) for la, lo in RES_PT)]
    order = res + sorted(h for h in zones if h not in res)
    ren = {h: f'Z{i+1:02d}' for i, h in enumerate(order)}
    E = {'id': top.strftime('CAP_%Y%m%d%H%M%S'), 'sent': EM.Z(sent), 'read': EM.Z(now),
         'clock_utc': utc_clock,
         'zones': {ren[h]: zones[h] for h in order},
         'res': [ren[h] for h in res],
         'items': sorted(([ren[i[0]]] + i[1:] for i in items), key=lambda r: (r[0], r[1])),
         'desc': descs[max(descs)] if descs else '',
         'descs': {f'{l}|{ev}': d for (l, ev), d in sorted(descs.items())},
         'avisos': leer_avisos(fetch, clock, now)}
    return E

def leer_avisos(fetch, clock, now):
    try:
        links = rss_items(fetch(FEED_ACP))
    except Exception:
        return []
    out = []
    for u in links[:40]:
        try:
            c = parse_cap(fetch(u))
        except Limitado as e:
            print('Avisos a corto plazo: el SMN pidió bajar el ritmo; sigo con los que ya leí.', e, file=sys.stderr)
            break
        except Exception:
            continue
        for I in c['infos']:
            on = I['onset'] or I['effective']
            if not on or not I['expires']: continue
            a, b = clock(on), clock(I['expires'])
            if b <= now: continue
            for desc, pts in I['areas']:
                if not in_box(pts): continue
                out.append({'t': I['headline'] or I['event'] or 'Aviso a corto plazo', 'area': desc[:160],
                            'a': EM.Z(a), 'b': EM.Z(b), 'l': SEV.get(I['severity'], 1) or 1,
                            'res': any(pip(la, lo, pts) for la, lo in RES_PT),
                            'poly': [[la, lo] for la, lo in pts]})
    return out

def sin_alertas(now):
    return {'id': 'SIN_ALERTAS_' + now.strftime('%Y%m%d%H'), 'sent': EM.Z(now), 'read': EM.Z(now),
            'clock_utc': True, 'zones': {}, 'res': [], 'items': [], 'desc': '', 'avisos': [], 'sin_alertas': True}

def salida(k, v):
    p = os.environ.get('GITHUB_OUTPUT')
    if p:
        with open(p, 'a') as f: f.write(f'{k}={v}\n')
    print(f'{k}={v}')

def main():
    force = '--force' in sys.argv
    now = datetime.now(UTC)
    old = None
    if os.path.exists(EM.RUTA):
        old = json.load(open(EM.RUTA, encoding='utf-8'))
    publicada = None if force or not old or old.get('sin_alertas') else old.get('id')
    # El SMN a veces responde con una página de error en lugar del RSS, o con 429 (demasiados pedidos).
    # Ante un 429 se espera lo que pide (Retry-After) o cada vez más, sin repetir lo ya bajado.
    intentos = int(os.environ.get('SMN_INTENTOS', '6'))
    esperas_429 = [60, 120, 180, 240, 300]
    for k in range(intentos):
        try:
            E = leer(now, publicada=publicada); break
        except Exception as e:
            print(f'No se pudo leer el feed del SMN (intento {k + 1} de {intentos}):', repr(e), file=sys.stderr)
            if k == intentos - 1:
                salida('changed', 'false'); sys.exit(1)
            if isinstance(e, Limitado):
                w = max(e.espera, esperas_429[min(k, len(esperas_429) - 1)])
                w = min(w, 600)
                print(f'El SMN pidió consultar menos: espero {w} s antes de volver a probar.', file=sys.stderr)
            else:
                w = 45
            time.sleep(w)
    if E and E.get('mismo'):
        # Misma emisión que la publicada: no se bajó nada más. Solo se mira si por la hora cambió lo que rige.
        V = dict(old); V['armado'] = EM.Z(now); V['read'] = EM.Z(now)
        nueva = EM.clave_vigente(EM.preparar(dict(V)))
        if nueva == old.get('vigente'):
            print('Sin cambios: la emisión', old.get('id'), 'ya está publicada y lo que rige no cambió.')
            salida('changed', 'false'); return
        V['vigente'] = nueva
        json.dump(V, open(EM.RUTA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('Misma emisión', old.get('id'), '· se rehace el flyer con lo que rige a las', EM.hora(now), nueva)
        salida('changed', 'true'); return
    if E is None:
        E = sin_alertas(now)
    same = old and old.get('id') == E['id'] or (old and E.get('sin_alertas') and old.get('sin_alertas'))
    if same:
        # Misma emisión: igual se rehace el flyer si por la hora cambió lo que rige
        # (por ejemplo, terminó un tramo naranja y queda amarillo).
        V = dict(E); V['armado'] = EM.Z(now)  # datos recién leídos del feed, con la misma emisión
        nueva = EM.clave_vigente(EM.preparar(dict(V)))
        if nueva == old.get('vigente') and not force:
            print('Sin cambios: la emisión', old.get('id'), 'ya está publicada y lo que rige no cambió.')
            salida('changed', 'false'); return
        V['vigente'] = nueva
        json.dump(V, open(EM.RUTA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('Misma emisión', old.get('id'), '· se rehace el flyer con lo que rige a las', EM.hora(now), nueva)
        salida('changed', 'true'); return
    E['armado'] = EM.Z(now)
    E['vigente'] = EM.clave_vigente(EM.preparar(dict(E)))
    json.dump(E, open(EM.RUTA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('Nueva emisión', E['id'], 'enviada', E['sent'], '·', len(E['items']), 'tramos,', len(E['zones']), 'zonas, Resistencia:', E['res'])
    salida('changed', 'true')

if __name__ == '__main__':
    main()
