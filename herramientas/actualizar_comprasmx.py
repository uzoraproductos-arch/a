#!/usr/bin/env python3
"""Regenera los catalogos de contratos publicos (assets/auditor/data/comprasmx/).

Pedido del autor (26-10-2026): integrar los contratos de ComprasMX para que el
Auditor pueda «resolver el seguimiento del dinero»: a quien le paga el
gobierno, cuanto, por que procedimiento y donde esta cada contrato.
Ronda 47 (28-11-2026): la serie completa desde 2018, con el historico de
CompraNet, y el desglose por año y por nivel de gobierno.

Uso:
    python3 herramientas/actualizar_comprasmx.py Contratos2018.csv ... Contratos_ComprasMX_2026.csv
    python3 herramientas/actualizar_comprasmx.py 2023=Contratos_CompraNet5.csv ...   (si el nombre no dice el año)
    python3 herramientas/actualizar_comprasmx.py --prueba     (casos sinteticos; corre en revision.py)

Los archivos se descargan, con su boton, de la seccion Datos Abiertos de
ComprasMX: https://comprasmx.buengobierno.gob.mx/datos-abiertos
Van en Latin-1, un renglon por contrato, y el año del archivo es el del
expediente, no el del pago. Hay dos formatos, y el programa los reconoce por
su encabezado (si no es ninguno de los dos, se detiene: no adivina columnas):
  - «pic» (73 columnas): «Contratos de la Plataforma Integral Compras MX» y
    «... CompraNet» (2020 en adelante). Diccionario: DD_PIC_CONTRATOS.
  - «cnet5» (45 columnas): carpeta «Contratos de Compranet 5» (2018 a 2023, el
    sistema anterior). Diccionario: CompraNet-Contratos-diccionario.

Lo que se escribe (todo se carga en el navegador solo cuando se pregunta):
  indice.js     solo la ficha tecnica (meta): archivos con su huella, años,
                totales por año y por nivel de gobierno, y como esta partido
                el indice.
  i-X.js        el indice de nombres (nombre y RFC de cada persona moral),
                partido por la inicial de cada palabra del nombre: para buscar
                «aceros carrizal» basta bajar la letra C.
  p-XX.js       la ficha de cada proveedor, repartida por las dos primeras
                letras de su RFC: contratos, importe, procedimientos, por año
                (a, ma), por nivel de gobierno (g), a que instituciones les
                vende, sus 5 contratos mayores con su liga, y su situacion en
                la lista 69-B del SAT si aparece.
  inst.js       por institucion: nivel, contratos, importe, por año,
                adjudicaciones directas y sus 10 proveedores mayores.
  cruce69b.js   todos los contratos de las personas morales que estan en la
                lista 69-B, con su fecha de firma (lo lee cruce_contratos.py).

Reglas de la plataforma (AGENTS.md, §2):
  - El importe de cada contrato es «oficial»: es el que reporto la institucion,
    antes de impuestos. Las sumas y porcentajes son «derivado» y lo dicen. No
    se convierten monedas: lo que no es en pesos se suma aparte, por moneda.
  - En un contrato abierto el importe reportado suele ser el maximo, no lo
    pagado: ninguno de los dos sistemas publica pagos.
  - Las personas fisicas (RFC de 13 caracteres) no se publican con nombre ni
    RFC. Los archivos de CompraNet 5 traen ademas renglones SIN RFC (personas
    fisicas y empresas a las que no se les capturo): tampoco se publican, y
    solo cuentan en los totales de su institucion, como «sin RFC». Un nombre
    nunca se usa para adivinar un RFC.
  - El nivel de gobierno es el que rotula el archivo: APF (federal), GE
    (estatal) y GM (municipal); lo demas (EPP, CI, GF) va como «OT», sin
    interpretarlo. En el formato «pic» el orden «GEM» se separa con su columna
    «Tipo de Institucion».
  - La institucion de un renglon «cnet5» (que no trae clave de institucion) es
    la de los seis primeros caracteres de su unidad compradora, que es como se
    arma esa clave; si esos seis caracteres corresponden a una sola clave del
    formato «pic», se usa esa. Es lectura nuestra y se dice (meta.nota_inst).

Tras regenerar, sube el sello: python3 herramientas/sello.py --siguiente
"""
import collections
import csv
import datetime
import hashlib
import heapq
import io
import json
import os
import re
import sys
import tempfile
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'assets', 'auditor', 'data', 'comprasmx')
SAT = os.path.join(RAIZ, 'assets', 'auditor', 'data', 'sat-69b.js')
PAGINA = 'https://comprasmx.buengobierno.gob.mx/datos-abiertos'
DETALLE = 'https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/%s/procedimiento'
DETALLE_H = 'https://historico-compranet.buengobierno.gob.mx/#/detalle/%s'
MAX_CONTRATOS = 5
MAX_INST = 5
MAX_PROV_INST = 10
NIVELES = ['APF', 'GE', 'GM', 'OT']
COMUN = 0.02   # una palabra que esta en mas del 2 % de los nombres no reparte el indice

# Formato «pic»: columnas del diccionario DD_PIC_CONTRATOS (73).
C = {'orden': 0, 'ramo': 2, 'tipo_inst': 3, 'clave_inst': 4, 'siglas': 5, 'inst': 6, 'uc': 7, 'tipo_proc': 14, 'codigo': 35,
     'titulo': 37, 'pub': 32, 'inicio': 41, 'firma': 43, 'importe': 44, 'moneda': 45, 'firma2': 49, 'rfc': 64, 'prov': 65,
     'estrato': 70, 'url': 72}
PIC_CAB = {0: 'Orden de gobierno', 3: 'Tipo de Instituci', 4: 'Clave Instituci', 7: 'Clave de la UC', 14: 'Tipo Procedimiento',
           35: 'Código del contrato', 44: 'Importe', 45: 'Moneda', 64: 'rfc', 65: 'Proveedor', 72: 'Dirección del anuncio'}
# Formato «cnet5»: columnas del diccionario CompraNet-Contratos (45).
H = {'orden': 0, 'siglas': 1, 'inst': 2, 'uc': 3, 'pub': 14, 'tipo_proc': 18, 'codigo': 20, 'titulo': 22, 'inicio': 24,
     'importe': 26, 'moneda': 27, 'firma': 31, 'rfc': 37, 'prov': 38, 'estrato': 39, 'url': 44}
H_CAB = {0: 'Orden de gobierno', 1: 'Siglas de la Instituci', 3: 'Clave de la UC', 18: 'Tipo de procedimiento',
         20: 'Código del contrato', 26: 'Importe del contrato', 27: 'Moneda del contrato', 31: 'Fecha de firma del contrato',
         37: 'RFC', 38: 'Proveedor o contratista', 44: 'Dirección del anuncio'}


def sin_acentos(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn')


def norm(t):
    """Gemela de norm() de contratos.js y de satNorm() de asistente.js."""
    return ' '.join(re.sub(r'[^A-Z0-9& ]', ' ', sin_acentos(t or '').upper()).split())


def tipo(t):
    t = sin_acentos(t or '').strip().upper()
    if t.startswith('LICITACI'):
        return 'LP'
    if t.startswith('INVITACI'):
        return 'I3'
    if t.startswith('ADJUDICACI'):
        return 'AD'
    return 'OT'


def num(s):
    try:
        return float((s or '0').replace(',', '').strip() or 0)
    except ValueError:
        return 0.0


def fecha(s):
    """AAAA-MM-DD de una fecha del archivo (ISO o dd/mm/aaaa); '' si no se entiende."""
    s = (s or '').strip()[:10]
    for f in ('%Y-%m-%d', '%d/%m/%Y'):
        try:
            return datetime.datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    return ''


def url_id(u, fmt):
    if fmt == 'pic':
        m = re.search(r'/detalle/([0-9a-f]{20,})/', u or '')
        return m.group(1) if m else ''
    m = re.search(r'historico-compranet\.buengobierno\.gob\.mx/#/detalle/(\d+)$', (u or '').strip())
    return 'h' + m.group(1) if m else ''


def liga(uid):
    """La liga oficial de un contrato desde su identificador guardado (gemela de ligaCmx() del navegador)."""
    if not uid:
        return ''
    return DETALLE_H % uid[1:] if re.match(r'^h\d+$', uid) else DETALLE % uid


def nivel(orden, tipo_inst=''):
    o = (orden or '').strip().upper()
    if o == 'GEM':
        o = (tipo_inst or '').strip().upper()
    return o if o in ('APF', 'GE', 'GM') else 'OT'


def formato(cab, ruta):
    def cuadra(esp):
        return all(i < len(cab) and cab[i].strip().startswith(t) for i, t in esp.items())
    if len(cab) == 73 and cuadra(PIC_CAB):
        return 'pic'
    if len(cab) == 45 and cuadra(H_CAB):
        return 'cnet5'
    raise SystemExit('%s: no es ninguno de los dos formatos de contratos (73 columnas de la Plataforma Integral, o 45 de '
                     'CompraNet 5). Encabezados: %s' % (ruta, '; '.join(cab[:12])))


def sat69b():
    s = open(SAT, encoding='utf-8').read()
    filas = json.loads(s[s.index('"r": [') + 5:].rstrip().rstrip(';').rstrip('}').rstrip())
    return {r[0]: [r[2], r[3], r[4]] for r in filas}


def js(var, clave, datos):
    cuerpo = json.dumps(datos, ensure_ascii=False, separators=(',', ':'))
    if clave is None:
        return '/* Generado por herramientas/actualizar_comprasmx.py. No editar a mano. */\nwindow.%s = %s;\n' % (var, cuerpo)
    return ('/* Generado por herramientas/actualizar_comprasmx.py. No editar a mano. */\n'
            'window.%s = window.%s || {};\nwindow.%s[%s] = %s;\n' % (var, var, var, json.dumps(clave), cuerpo))


def abre(arg):
    """(ruta, año, formato, bytes) de un argumento «ruta» o «AAAA=ruta»."""
    m = re.match(r'^(\d{4})=(.+)$', arg)
    ruta = m.group(2) if m else arg
    if m:
        anio = m.group(1)
    else:
        a = re.search(r'(20\d\d)', os.path.basename(ruta))
        if not a:
            raise SystemExit('%s: el nombre no dice el año; pásalo como AAAA=%s' % (ruta, ruta))
        anio = a.group(1)
    raw = open(ruta, 'rb').read()
    cab = next(csv.reader(io.StringIO(raw[:20000].decode('latin-1'), newline='')))
    return ruta, anio, formato(cab, ruta), raw


def letra(p):
    return p[0] if 'A' <= p[0] <= 'Z' else '0'


def palabras_indice(nombre, comunes):
    """Las palabras por las que un nombre entra al indice partido (gemela de la del navegador: meta.idx)."""
    ws = norm(nombre).split()
    utiles = [w for w in ws if len(w) >= 3 and w not in comunes]
    return utiles or ws


def construir(args, sat, hoy=None):
    """Lee los archivos y devuelve {nombre de archivo: contenido} con todo el catalogo."""
    csv.field_size_limit(10 ** 9)
    entradas = sorted((abre(a) for a in args), key=lambda e: (e[2] != 'pic', e[1], e[0]))   # «pic» primero: da las claves
    prov, inst, archivos, vistos = {}, {}, [], set()
    uc_clave = collections.defaultdict(set)
    por_anio = collections.defaultdict(lambda: {n: [0, 0.0] for n in NIVELES})
    cruce = collections.defaultdict(list)
    sin_rfc = collections.Counter()

    def una_inst(ci, x, cols, niv, ramo):
        i = inst.get(ci)
        if i is None:
            nom = x[cols['inst']].strip().lstrip('_').strip()
            # En CompraNet 5 las «siglas» de un gobierno estatal o municipal son las del estado (PUE, TAB): no son de la institucion.
            sig = '' if (cols is H and niv in ('GE', 'GM')) else x[cols['siglas']].strip()
            i = inst[ci] = {'s': sig, 'n': nom, 'niv': collections.Counter(), 'r': ramo, 'c': 0, 'm': 0.0,
                            'ad': 0, 'mad': 0.0, 'otras': collections.Counter(), 'pf': 0, 'mpf': 0.0, 'sr': 0, 'msr': 0.0,
                            'a': collections.defaultdict(lambda: [0, 0.0]), 'pv': collections.defaultdict(lambda: [0, 0.0, ''])}
        i['niv'][niv] += 1
        return i

    for ruta, anio, fmt, raw in entradas:
        cols = C if fmt == 'pic' else H
        filas = csv.reader(io.StringIO(raw.decode('latin-1'), newline=''))
        ancho = len(next(filas))
        n = 0
        for x in filas:
            if len(x) != ancho:
                continue
            n += 1
            rfc = x[cols['rfc']].strip().upper()
            cod = x[cols['codigo']].strip()
            llave = (fmt, cod, rfc or x[cols['prov']].strip())
            if llave in vistos:   # el mismo contrato repetido
                continue
            vistos.add(llave)
            imp, mon, tp = num(x[cols['importe']]), (x[cols['moneda']] or 'MXN').strip().upper(), tipo(x[cols['tipo_proc']])
            uc6 = x[cols['uc']].strip()[:6]
            if fmt == 'pic':
                ci = x[C['clave_inst']].strip()
                niv = nivel(x[C['orden']], x[C['tipo_inst']])
                uc_clave[uc6].add(ci)
                ramo = x[C['ramo']].strip()
            else:
                niv = nivel(x[H['orden']])
                cl = uc_clave.get(uc6, ())
                ci = uc6 if uc6 in inst else (next(iter(cl)) if len(cl) == 1 else uc6)
                ramo = ''
            i = una_inst(ci, x, cols, niv, ramo)
            pesos = imp if mon == 'MXN' else 0.0
            i['c'] += 1
            i['m'] += pesos
            i['a'][anio][0] += 1
            i['a'][anio][1] += pesos
            if mon != 'MXN':
                i['otras'][mon] += imp
            if tp == 'AD':
                i['ad'] += 1
                i['mad'] += pesos
            t = por_anio[anio][niv]
            t[0] += 1
            t[1] += pesos
            if len(rfc) == 13:   # persona fisica: solo cuenta en los totales
                i['pf'] += 1
                i['mpf'] += pesos
                continue
            if len(rfc) != 12:   # sin RFC, o un RFC generico de extranjero: tampoco se publica
                i['sr'] += 1
                i['msr'] += pesos
                sin_rfc[anio] += 1
                continue
            nombre = x[cols['prov']].strip()
            pv = i['pv'][rfc]
            pv[0] += 1
            pv[1] += pesos
            pv[2] = pv[2] or nombre
            p = prov.get(rfc)
            if p is None:
                p = prov[rfc] = {'n': nombre, 'c': 0, 'm': 0.0, 'otras': collections.Counter(), 'tp': collections.Counter(),
                                 'mtp': collections.Counter(), 'a': collections.Counter(), 'ma': collections.Counter(),
                                 'g': {}, 'inst': collections.defaultdict(lambda: [0, 0.0]), 'k': [],
                                 'e': x[cols['estrato']].strip().upper()}
            p['c'] += 1
            p['m'] += pesos
            p['a'][anio] += 1
            p['ma'][anio] += pesos
            p['tp'][tp] += 1
            if mon == 'MXN':
                p['mtp'][tp] += imp
            else:
                p['otras'][mon] += imp
            g = p['g'].setdefault(niv, [0, 0.0])
            g[0] += 1
            g[1] += pesos
            p['inst'][ci][0] += 1
            p['inst'][ci][1] += pesos
            pub = fecha(x[cols['pub']])
            firma = fecha(x[cols['firma']]) or (fecha(x[C['firma2']]) if fmt == 'pic' else '')
            uid = url_id(x[cols['url']], fmt)
            k = (pesos, cod, ci, x[cols['titulo']].strip()[:90], round(imp, 2), mon, tp, pub or firma or fecha(x[cols['inicio']]), uid)
            if len(p['k']) < MAX_CONTRATOS:
                heapq.heappush(p['k'], k)
            else:
                heapq.heappushpop(p['k'], k)
            if rfc in sat:
                cruce[rfc].append([cod, ci, round(imp, 2), mon, tp, firma, pub, uid, anio])
        archivos.append({'archivo': os.path.basename(ruta), 'anio': anio, 'formato': fmt, 'contratos': n,
                         'sha256': hashlib.sha256(raw).hexdigest()})

    archivos.sort(key=lambda a: (a['anio'], a['formato'], a['archivo']))
    anios = sorted(por_anio)
    nombres = sorted(prov.items(), key=lambda t: (t[1]['n'], t[0]))
    cuenta = collections.Counter(w for _, p in nombres for w in set(norm(p['n']).split()) if len(w) >= 3)
    comunes = sorted(w for w, c in cuenta.items() if c > max(COMUN * len(prov), 50))
    partes = collections.defaultdict(list)
    for rfc, p in nombres:
        for l in sorted({letra(w) for w in palabras_indice(p['n'], set(comunes))}):
            partes[l].append([rfc, p['n']])

    niv_tot = {n: [sum(por_anio[a][n][0] for a in anios), round(sum(por_anio[a][n][1] for a in anios), 2)] for n in NIVELES}
    meta = {'fuente': 'ComprasMX y CompraNet, Datos Abiertos: datos relevantes de los contratos (Secretaría Anticorrupción y Buen Gobierno)',
            'url': PAGINA, 'detalle': DETALLE, 'detalleH': DETALLE_H, 'archivos': archivos, 'descarga': hoy or datetime.date.today().isoformat(),
            'anios': anios, 'contratos': sum(niv_tot[n][0] for n in NIVELES),
            'proveedores': len(prov), 'instituciones': len(inst),
            'porAnio': {a: {n: [por_anio[a][n][0], round(por_anio[a][n][1], 2)] for n in NIVELES} for a in anios},
            'niveles': niv_tot, 'sinRfc': {a: sin_rfc[a] for a in anios if sin_rfc[a]},
            'idx': {'letras': sorted(partes), 'comunes': comunes},
            'nota': ('Importe antes de impuestos tal como lo reportó cada institución. En contratos abiertos suele ser el máximo; '
                     'ni ComprasMX ni CompraNet publican pagos.'),
            'nota_nivel': ('El nivel de gobierno es el que rotula el archivo: APF (federal), GE (estatal) y GM (municipal); OT reúne '
                           'los demás rótulos (EPP, CI, GF). Los contratos estatales y municipales son los que esos gobiernos '
                           'reportaron en CompraNet o ComprasMX, que la ley pide cuando la compra lleva recursos federales.'),
            'nota_inst': ('Los archivos de CompraNet 5 (2018 a 2023) no traen clave de institución: se usa la de los seis primeros '
                          'caracteres de su unidad compradora.')}

    out = {'indice.js': js('CMX_IDX', None, {'meta': meta})}
    for l, filas in partes.items():
        out['i-%s.js' % l] = js('CMX_I', l, filas)

    lotes = collections.defaultdict(dict)
    lista = []
    for rfc, p in prov.items():
        k = sorted(p['k'], key=lambda t: (-t[0], t[1]))
        ins = sorted(p['inst'].items(), key=lambda t: (-t[1][1], -t[1][0], t[0]))[:MAX_INST]
        d = {'n': p['n'], 'c': p['c'], 'm': round(p['m'], 2), 'e': p['e'],
             'tp': dict(p['tp']), 'mtp': {a: round(b, 2) for a, b in p['mtp'].items()},
             'a': {a: p['a'][a] for a in sorted(p['a'])}, 'ma': {a: round(p['ma'][a], 2) for a in sorted(p['a'])},
             'g': {n: [p['g'][n][0], round(p['g'][n][1], 2)] for n in NIVELES if n in p['g']}, 'ni': len(p['inst']),
             'i': [[ci, inst[ci]['s'], inst[ci]['n'], v[0], round(v[1], 2)] for ci, v in ins],
             'k': [list(t[1:]) for t in k]}
        if p['otras']:
            d['o'] = {a: round(b, 2) for a, b in sorted(p['otras'].items())}
        if rfc in sat:
            d['sat'] = sat[rfc]
            lista.append([rfc, p['n'], sat[rfc][0], p['c'], round(p['m'], 2)])
        lotes[rfc[:2]][rfc] = d
    for pre, datos in lotes.items():
        out['p-%s.js' % re.sub(r'[^A-Z0-9]', '_', pre)] = js('CMX_P', pre, datos)

    ins = {}
    for ci, i in inst.items():
        top = sorted(i['pv'].items(), key=lambda t: (-t[1][1], -t[1][0], t[0]))[:MAX_PROV_INST]
        d = {'s': i['s'], 'n': i['n'], 'o': sorted(i['niv'].items(), key=lambda t: (-t[1], t[0]))[0][0], 'r': i['r'],
             'c': i['c'], 'm': round(i['m'], 2), 'ad': i['ad'], 'mad': round(i['mad'], 2), 'pf': i['pf'], 'mpf': round(i['mpf'], 2),
             'a': {a: [i['a'][a][0], round(i['a'][a][1], 2)] for a in sorted(i['a'])},
             'np': len(i['pv']), 'p': [[rfc, v[2], v[0], round(v[1], 2)] for rfc, v in top]}
        if i['sr']:
            d['sr'], d['msr'] = i['sr'], round(i['msr'], 2)
        if i['otras']:
            d['ot'] = {a: round(b, 2) for a, b in sorted(i['otras'].items())}
        ins[ci] = d
    lista.sort(key=lambda r: (-r[4], r[0]))
    out['inst.js'] = js('CMX_INST', None, {'meta': meta, 'i': ins, 'sat': lista})
    out['cruce69b.js'] = js('CMX_69B', None, {'meta': {'descarga': meta['descarga'], 'anios': anios},
                                              'r': {rfc: sorted(ks, key=lambda k: (k[5] or k[6], k[0])) for rfc, ks in sorted(cruce.items())}})
    return out, meta, len(lista)


def main(args):
    if not args:
        raise SystemExit(__doc__)
    out, meta, n69 = construir(args, sat69b())
    os.makedirs(SALIDA, exist_ok=True)
    for f in os.listdir(SALIDA):
        if f.endswith('.js'):
            os.remove(os.path.join(SALIDA, f))
    for nombre, cuerpo in out.items():
        open(os.path.join(SALIDA, nombre), 'w', encoding='utf-8').write(cuerpo)
    tam = sum(len(c.encode('utf-8')) for c in out.values())
    print('contratos %s a %s: %d contratos, %d personas morales, %d instituciones, %d archivos (%.1f MB; el mayor del indice, %.2f MB), '
          '%d proveedores en la lista 69-B' % (meta['anios'][0], meta['anios'][-1], meta['contratos'], meta['proveedores'],
                                               meta['instituciones'], len(out), tam / 1e6,
                                               max(len(c.encode('utf-8')) for n, c in out.items() if n.startswith('i-')) / 1e6, n69))
    for a in meta['anios']:
        print('  %s  %s' % (a, '  '.join('%s %7d' % (n, meta['porAnio'][a][n][0]) for n in NIVELES)))


# ---------- La prueba: dos archivos sinteticos, uno de cada formato ----------

def _fila(ancho, cols, **v):
    x = [''] * ancho
    for k, val in v.items():
        x[cols[k]] = val
    return x


def _csv(cab, filas):
    b = io.StringIO()
    w = csv.writer(b, lineterminator='\r\n')
    w.writerow(cab)
    w.writerows(filas)
    return b.getvalue().encode('latin-1')


def prueba():
    cab_p = ['c%d' % i for i in range(73)]
    for i, t in PIC_CAB.items():
        cab_p[i] = t
    cab_h = ['c%d' % i for i in range(45)]
    for i, t in H_CAB.items():
        cab_h[i] = t
    U = 'https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/%s/procedimiento' % ('ab12' * 8)
    # RFC genericos de prueba del SAT y nombres ficticios: nunca un RFC real.
    pic = [
        _fila(73, C, orden='APF', tipo_inst='APF', clave_inst='006A00', siglas='UNO', inst='INSTITUCION UNO', uc='006A00997',
              tipo_proc='ADJUDICACIÓN DIRECTA', codigo='C-2025-1', titulo='Uno', pub='2025-03-01 10:00:00', firma='02/03/2025',
              importe='1000.50', moneda='MXN', rfc='EKU9003173C9', prov='ESCUELA KEMPER URGATE SA DE CV', estrato='MICRO', url=U),
        _fila(73, C, orden='GEM', tipo_inst='GM', clave_inst='077016', siglas='', inst='TEPIC', uc='818017996',
              tipo_proc='LICITACIÓN PÚBLICA', codigo='C-2025-2', titulo='Dos', pub='2025-04-01 10:00:00', importe='500',
              moneda='USD', rfc='EKU9003173C9', prov='ESCUELA KEMPER URGATE SA DE CV', url=U),
        _fila(73, C, orden='GEM', tipo_inst='EPP', clave_inst='075907', siglas='AGUA', inst='ORGANISMO DE AGUA', uc='816001999',
              tipo_proc='INVITACIÓN A CUANDO MENOS TRES', codigo='C-2025-3', importe='300', moneda='MXN', rfc='XAXX010101000',
              prov='PERSONA FISICA DE PRUEBA'),
        _fila(73, C, orden='APF', tipo_inst='APF', clave_inst='006A00', siglas='UNO', inst='INSTITUCION UNO', uc='006A00997',
              tipo_proc='ADJUDICACIÓN DIRECTA', codigo='C-2025-1', importe='1000.50', moneda='MXN', rfc='EKU9003173C9',
              prov='ESCUELA KEMPER URGATE SA DE CV'),   # repetido: no cuenta
    ]
    h = [
        _fila(45, H, orden='APF', siglas='VIEJA', inst='Institución Uno, antes', uc='006A00123', pub='2018-08-23 17:18',
              tipo_proc='Adjudicación Directa Federal', codigo='1907789', titulo='Histórico', inicio='2018-07-31',
              importe='2,000', moneda='MXN', firma='2018-07-31 00:00:00 GMT', rfc='EKU9003173C9', prov='Escuela Kemper Urgate S.A. de C.V.',
              estrato='Micro', url='https://historico-compranet.buengobierno.gob.mx/#/detalle/1781609'),
        _fila(45, H, orden='GE', siglas='HGO', inst='_Gobierno del Estado de Hidalgo', uc='913005999', pub='2018-01-02 10:00',
              tipo_proc='Licitación Pública', codigo='1907790', titulo='Estatal', importe='700', moneda='MXN', rfc='',
              prov='NOMBRE QUE NO SE PUBLICA'),
        _fila(45, H, orden='GM', siglas='NAY', inst='NAY-Presidencia Municipal de Tepic', uc='818017001', pub='2018-01-03 10:00',
              tipo_proc='Otro', codigo='1907791', titulo='Municipal', importe='40', moneda='MXN', rfc='EKU9003173C9',
              prov='Escuela Kemper Urgate S.A. de C.V.'),
    ]
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'CONTRATOS_COMPRASMX_2025.CSV'), os.path.join(d, 'viejo.csv')
        open(a, 'wb').write(_csv(cab_p, pic))
        open(b, 'wb').write(_csv(cab_h, h))
        mal = os.path.join(d, 'Otro2020.csv')
        open(mal, 'wb').write(_csv(['a', 'b'], [['1', '2']]))
        try:
            abre(mal)
            raise AssertionError('un archivo de otro formato debe detener el programa')
        except SystemExit:
            pass
        try:
            abre(b)
            raise AssertionError('un archivo sin año en el nombre debe detener el programa')
        except SystemExit:
            pass
        args = [a, '2018=' + b]
        out, meta, n69 = construir(args, {'EKU9003173C9': ['P', 'oficio', '01/01/2020']}, hoy='2026-01-01')
        out2, _, _ = construir(list(reversed(args)), {'EKU9003173C9': ['P', 'oficio', '01/01/2020']}, hoy='2026-01-01')
    assert out == out2, 'el catálogo debe salir igual sin importar el orden de los archivos'

    def dato(nombre, var):
        s = out[nombre]
        return json.loads(s[s.index('{', s.index('= ') if '] = ' not in s else s.index('] = ')):s.rindex('}') + 1])
    M = meta
    assert M['anios'] == ['2018', '2025'] and M['contratos'] == 6, M
    assert M['porAnio']['2025'] == {'APF': [1, 1000.5], 'GE': [0, 0.0], 'GM': [1, 0.0], 'OT': [1, 300.0]}, M['porAnio']
    assert M['porAnio']['2018'] == {'APF': [1, 2000.0], 'GE': [1, 700.0], 'GM': [1, 40.0], 'OT': [0, 0.0]}, M['porAnio']
    assert M['sinRfc'] == {'2018': 1} and M['proveedores'] == 1 and n69 == 1
    assert [x['formato'] for x in M['archivos']] == ['cnet5', 'pic'] and all(len(x['sha256']) == 64 for x in M['archivos'])
    I = dato('inst.js', 'CMX_INST')['i']
    # La institucion «cnet5» se une a la «pic» por los seis caracteres de su unidad compradora (directo, o por su unica clave).
    assert set(I) == {'006A00', '077016', '075907', '913005'}, sorted(I)
    assert I['006A00']['c'] == 2 and I['006A00']['a'] == {'2018': [1, 2000.0], '2025': [1, 1000.5]} and I['006A00']['n'] == 'INSTITUCION UNO'
    assert I['077016']['o'] == 'GM' and I['077016']['c'] == 2 and I['075907']['o'] == 'OT' and I['075907']['pf'] == 1
    assert I['913005']['s'] == '' and I['006A00']['s'] == 'UNO' and I['913005']['o'] == 'GE' and I['913005']['sr'] == 1 and I['913005']['np'] == 0 and I['913005']['n'] == 'Gobierno del Estado de Hidalgo'
    P = dato('p-EK.js', 'CMX_P')['EKU9003173C9']
    assert P['c'] == 4 and P['m'] == 3040.5 and P['a'] == {'2018': 2, '2025': 2} and P['ma'] == {'2018': 2040.0, '2025': 1000.5}, P
    assert P['g'] == {'APF': [2, 3000.5], 'GM': [2, 40.0]} and P['o'] == {'USD': 500.0} and P['tp'] == {'AD': 2, 'LP': 1, 'OT': 1}, P
    assert P['k'][0][0] == '1907789' and P['k'][0][7] == 'h1781609' and P['k'][0][6] == '2018-08-23' and P['sat'][0] == 'P', P['k']
    assert liga(P['k'][0][7]) == DETALLE_H % '1781609' and liga('ab12' * 8) == U and liga('') == ''
    todo = ''.join(out.values())
    assert 'XAXX010101000' not in todo and 'PERSONA FISICA' not in todo and 'NO SE PUBLICA' not in todo, 'se publicó a quien no debe'
    X = dato('cruce69b.js', 'CMX_69B')['r']['EKU9003173C9']
    assert len(X) == 4 and X[0][5] == '' and X[1][5] == '2018-07-31' and X[-1][5] == '' and X[2][5] == '2025-03-02', X
    assert M['idx']['letras'] == ['E', 'K', 'U'] and all('i-%s.js' % l in out for l in 'EKU') and 'CMX_I["K"]' in out['i-K.js']
    assert palabras_indice('GRUPO DE PRUEBA SA DE CV', {'GRUPO'}) == ['PRUEBA'] and palabras_indice('SA DE CV', set()) == ['SA', 'DE', 'CV']
    assert nivel('gem', 'ge') == 'GE' and nivel('GF') == 'OT' and fecha('13/09/2022') == '2022-09-13' and num('2,166,794') == 2166794.0
    print('actualizar_comprasmx: la prueba pasa (dos formatos, niveles, años, sin RFC, índice partido y cruce 69-B)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--prueba']:
        prueba()
    else:
        main(sys.argv[1:])
