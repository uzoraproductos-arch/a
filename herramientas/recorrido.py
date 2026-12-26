#!/usr/bin/env python3
"""«Recorrer Auditavisión»: la plataforma entera, en una sola ventana (Ronda 104D, 25-12-2026).

Encargo del autor (programado por Antigravity): que un visitante nuevo vea en un minuto qué hay en la
plataforma y a dónde ir. `recorre-auditavision.html` cuelga del Auditor (como el índice general) y trae
tres bloques:

1. **El recorrido en seis pasos** (`PASOS`): Auditor, Planisferio, simuladores, Noticiero y Auditorías en
   imágenes, Biblioteca y Servicios. En escritorio, la lista a la izquierda y el marco del paso a la derecha;
   en celular, seis segmentos que avanzan solos y se detienen al tocarlos (`recorrido.js`).
2. **«Prueba una entidad»** (`ENTIDADES` y `VISTAS`): seis entidades y cuatro vistas, con cifras que el
   Planisferio ya publica.
3. **«Cómo trabaja Auditavisión»**: las fuentes con huella, los tres estados de un dato y la neutralidad.

**Ninguna cifra, conteo, nombre ni liga de datos se escribe aquí.** Los conteos se cuentan de los mismos
catálogos que ya usa la plataforma (los modos de `asistente.MODOS`, las dimensiones de `planisferio.DIMENSIONES`,
los simuladores de `servicios_planes.PORTAL`, las investigaciones de `auditorias.AUDITORIAS`, los documentos de
`capa1`, los servicios de `SERVICIOS` y `monetizacion.contadores()`), y las cifras de cada entidad se leen de
`assets/auditor/data/planisferio-datos.json`, el archivo que `planisferio.py` acaba de escribir para su mapa:
cada una con su lente, su chip de estado, su corte y la explicación de la propia lente («Cómo leer estas cifras»).
Aquí solo viven los id de las entidades y de las lentes: **una lente o una entidad que deje de existir detiene
la generación**, y `--prueba` (corre en `revision.py`) revisa en la página generada que cada cifra sea la del archivo.

La página no guarda nada en el navegador, no carga librerías y va sin emojis (trazos de `auditor_bento`).

    python3 herramientas/recorrido.py --prueba
"""
import html
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = 'recorre-auditavision.html'
TITULO = 'Recorrer Auditavisión'
ROTULO = 'Recorrer la plataforma'
DATOS = os.path.join(RAIZ, 'assets', 'auditor', 'data', 'planisferio-datos.json')
# Los segundos que dura cada paso cuando el recorrido avanza solo (en celular). Lo lee recorrido.css por --rec-seg.
SEGUNDOS = 7

# Las seis entidades del explorador (su clave en la base) y sus cuatro vistas: (id, nombre, tema del portal, lentes).
# Solo los id: el nombre, la cifra, el estado, el corte y la explicación de cada lente salen del archivo del Planisferio.
ENTIDADES = ('CDMX', 'JAL', 'NL', 'OAX', 'CHIS', 'QRO')
VISTAS = (
    ('ambiental', 'Ambiental', 'ambiental', ('acuP', 'sfT', 'incH', 'obr')),
    ('finanzas', 'Finanzas y deuda', 'deuda', ('fed', 'deuda', 'dpc', 'ild')),
    ('laboral', 'Laboral', 'laboral', ('labInf', 'labTc', 'labDes', 'labOcu')),
    ('economia', 'Economía', 'economia', ('ecoAn', 'ecoTr', 'ecoCt', 'ecoTer')),
)

_e = lambda s: html.escape(str(s), quote=True)


def _num(v, d):
    return format(v, ',.%df' % d)


def fmt(v, f):
    """La cifra con el formato de su lente: gemela de fmt() de planisferio.js."""
    if v is None:
        return '—'
    pos = {'pct': (1, '%s%%'), 'pct2': (2, '%s%%'), 'pesos': (0, '$%s'), 'n': (0, '%s'), 'mbd': (0, '%s mil b/d'), 'mbd1': (1, '%s mil b/d'),
           'ha': (0, '%s ha'), 'hm3': (1, '%s hm³'), 't': (0, '%s t'), 'dec2': (2, '%s'), 'dec3': (3, '%s'), 'dec1': (1, '%s'), 'mdp': (1, '$%s mdp')}
    if f not in pos:
        raise SystemExit('recorrido: no sé escribir el formato «%s» de una lente del Planisferio' % f)
    d, molde = pos[f]
    return molde % _num(v, d)


def corte(anio):
    """El corte de una lente, como lo dice la base (un año o su propia frase)."""
    a = str(anio).strip()
    if re.match(r'^\d{4}', a):
        return 'Corte ' + a
    a = re.sub(r'^corte\s+', '', a)
    return 'Corte: ' + a


def chip(est, pend=None):
    return '<span class="est-chip est-%s"%s>%s</span>' % (est, ' data-pend="%s"' % _e(pend) if pend else '', 'auditada' if est == 'derivado' else est)


def _planisferio():
    """El archivo que planisferio.py escribió para su mapa: las lentes y las 32 entidades."""
    if not os.path.exists(DATOS):
        raise SystemExit('recorrido: falta %s (lo escribe planisferio.py)' % DATOS)
    d = json.load(open(DATOS, encoding='utf-8'))
    lentes = {l['id']: l for l in d['lentes']}
    ents = {e['a']: e for e in d['e']}
    for a in ENTIDADES:
        if a not in ents:
            raise SystemExit('recorrido: la entidad %s ya no está en el Planisferio' % a)
    for v in VISTAS:
        for l in v[3]:
            if l not in lentes:
                raise SystemExit('recorrido: la lente «%s» ya no existe en el Planisferio' % l)
    return lentes, ents, d['dims']


def _nombre(l):
    """El nombre de una lente, sin su número de piso («1 · Lo que baja…»)."""
    return re.sub(r'^\d+\s*·\s*', '', l['nom'])


def cifra(e, l):
    """(texto, estado, pendiente) de una lente en una entidad; si la base no la trae, lo que la propia base dice."""
    v = e.get(l['id'])
    falta = l.get('falta') or {}
    if v is None:
        if e['a'] in (falta.get('a') or []):
            return falta.get('gris') or 'sin cifra', 'pendiente' if falta.get('pend') else '', falta.get('pend')
        return 'sin cifra', '', None
    return fmt(v, l['fmt']), l['est'], None


def explorador():
    import planisferio as pl
    lentes, ents, dims = _planisferio()
    temas = set(t[0] for t in pl.TEMAS)
    pils = ''.join('<button type="button" class="rec-pil" data-rec-e="%s" aria-pressed="%s">%s</button>' % (
        _e(a), 'true' if i == 0 else 'false', _e(ents[a]['n'])) for i, a in enumerate(ENTIDADES))
    tabs = ''.join('<button type="button" class="rec-tab" data-rec-v="%s" aria-pressed="%s">%s</button>' % (
        v[0], 'true' if i == 0 else 'false', _e(v[1])) for i, v in enumerate(VISTAS))
    fichas = []
    for i, a in enumerate(ENTIDADES):
        e = ents[a]
        for j, (vid, vnom, tema, ls) in enumerate(VISTAS):
            if tema not in temas:
                raise SystemExit('recorrido: el portal de cada entidad ya no tiene el tema «%s»' % tema)
            sub = pl.subpagina(a, tema)
            for p in (e['p'], sub):
                if not os.path.exists(os.path.join(RAIZ, p)) and p not in _POR_ESCRIBIR:
                    raise SystemExit('recorrido: %s no existe' % p)
            filas = []
            for lid in ls:
                l = lentes[lid]
                tx, est, pend = cifra(e, l)
                filas.append('<div class="rec-dato"><dt>%s</dt><dd><b class="num-tabular">%s</b> %s <span class="rec-corte">%s</span></dd></div>' % (
                    _e(_nombre(l)), _e(tx), chip(est, pend) if est else '', _e(corte(l['anio']))))
            fichas.append(
                '<article class="rec-ficha" data-rec-e="%s" data-rec-v="%s"%s>\n'
                '            <h3 class="rec-ficha-t">%s <span>· %s</span></h3>\n'
                '            <dl class="rec-datos">%s</dl>\n'
                '            <p class="rec-ficha-l"><a href="%s">%s de %s %s</a><a href="%s">El portal completo de %s %s</a></p>\n'
                '          </article>' % (_e(a), vid, '' if (i == 0 and j == 0) else ' data-rec-otra',
                                          _e(e['n']), _e(vnom), ''.join(filas),
                                          _e(sub), _e(vnom), _e(e['n']), _FLECHA, _e(e['p']), _e(e['n']), _FLECHA))
    # «Cómo leer estas cifras»: la explicación y la fuente de cada lente, tal como las publica el Planisferio.
    leer = []
    for j, (vid, vnom, tema, ls) in enumerate(VISTAS):
        leer.append('<details class="rec-leer" data-rec-v="%s"%s><summary>Cómo leer estas cifras · %s</summary><dl>%s</dl></details>' % (
            vid, '' if j == 0 else ' data-rec-otra', _e(vnom),
            ''.join('<dt>%s %s</dt><dd>%s <span class="rec-fuente">Fuente: %s</span></dd>' % (
                _e(_nombre(lentes[l])), chip(lentes[l]['est']), lentes[l]['que'], lentes[l]['fuente']) for l in ls)))
    return '''<section class="rec-sec rec-prueba" id="entidad" aria-labelledby="recEntT">
        <p class="rec-ceja">Explorador rápido</p>
        <h2 id="recEntT">Prueba una entidad en cinco segundos</h2>
        <p class="rec-bajada">Elige una entidad y una vista. Son cifras que el Planisferio ya publica, cada una con su estado y su corte; el portal completo trae las %d entidades, sus municipios y todas las dimensiones.</p>
        <div class="rec-pils" role="group" aria-label="Entidad">%s</div>
        <div class="rec-tabs" role="group" aria-label="Vista">%s</div>
        <div class="rec-fichas" id="recFichas" aria-live="polite">
          %s
        </div>
        %s
        <p class="rec-nota">Ninguna de estas cifras califica a un gobierno ni es una recomendación de inversión: cada una dice solo lo que mide su documento.</p>
      </section>''' % (len(ents), pils, tabs, '\n          '.join(fichas), '\n        '.join(leer))


_POR_ESCRIBIR = set()
_FLECHA = '<span aria-hidden="true">→</span>'


def _marco(n, total, icono, nombre, cifras, lista, liga, rotulo, nota=''):
    """El marco de un paso: una ventana limpia con sus conteos, su lista y su liga."""
    import auditor_bento as ab
    cs = ''.join('<li><b class="num-tabular">%s</b><span>%s</span></li>' % (_e(v), _e(t)) for v, t in cifras)
    return ('<article class="rec-marco" id="rec-paso-%d" data-rec-paso="%d"%s aria-labelledby="recMarcoT%d">\n'
            '            <header class="rec-marco-cab"><span class="rec-marco-pts" aria-hidden="true"><i></i><i></i><i></i></span>'
            '<span class="rec-marco-n">Paso %d de %d</span></header>\n'
            '            <div class="rec-marco-cuerpo">\n'
            '              <h3 id="recMarcoT%d">%s %s</h3>\n'
            '              %s<ul class="rec-cifras">%s</ul>\n'
            '              %s\n'
            '              <p class="rec-marco-l"><a class="rec-btn" href="%s">%s %s</a></p>\n'
            '            </div>\n'
            '          </article>' % (n, n, '' if n == 1 else ' data-rec-otra', n, n, total, n, ab.ico(icono, 22), _e(nombre),
                                      '<p class="rec-marco-d">%s</p>' % nota if nota else '', cs, lista, _e(liga), _e(rotulo), _FLECHA))


def _ligas(xs, clase='rec-lista'):
    return '<ul class="%s">%s</ul>' % (clase, ''.join(
        '<li><a href="%s">%s</a>%s</li>' % (_e(u), _e(t), '<small>%s</small>' % _e(d) if d else '') for u, t, d in xs))


def pasos(ctx):
    """Los seis pasos: (título, texto corto, marco). Todo conteo se cuenta de su catálogo."""
    import asistente
    import auditorias
    import capa1
    import monetizacion
    import planisferio as pl
    con = {c[0]: c for c in monetizacion.contadores()}

    def cuenta(k):
        if k not in con:
            raise SystemExit('recorrido: monetizacion.contadores() ya no trae «%s»' % k)
        return _num(con[k][1], 0), con[k][2]

    aud = ctx['auditor']
    modos = {m[0]: m for m in asistente.MODOS}
    orden = [modos[i] for i in asistente.ORDEN_AUDITOR]
    dims = sorted(pl.DIMENSIONES, key=lambda d: d[0] != pl.EJE)
    _, ents, _ = _planisferio()
    sims = ctx['sims']
    inv = [auditorias.vinculo(a[0]) for a in auditorias.AUDITORIAS]
    leyes = capa1.base()
    serv, lineas = ctx['servicios'], ctx['lineas']
    total = 6
    P = []
    P.append(('Auditor virtual', 'Le preguntas en tus palabras y contesta con la cifra, su documento y su estado, en %d modos.' % len(orden),
              _marco(1, total, 'lupa', 'Auditor virtual',
                     [(len(orden), 'modos de respuesta'), cuenta('contratos'), cuenta('boveda')],
                     _ligas([('%s?modo=%s' % (aud, m[0]), 'Modo %s' % m[2], m[3]) for m in orden]),
                     aud, 'Abrir el Auditor')))
    P.append(('Planisferio', 'El mapa de México por dimensiones, con la ambiental como eje rector, y el portal de cada entidad.',
              _marco(2, total, 'mapa', 'Planisferio',
                     [(len(dims), 'dimensiones'), (len(ents), 'entidades con su portal'), cuenta('municipios')],
                     '<ul class="rec-chips">%s</ul>' % ''.join('<li><a href="planisferio.html?d=%s">%s%s</a></li>' % (
                         d[0], _e(d[2]), ' <em>Eje rector</em>' if d[0] == pl.EJE else '') for d in dims),
                     'planisferio.html', 'Abrir el Planisferio')))
    P.append(('Simuladores Cero Contraseña', 'Hacen la cuenta en tu navegador, con la ley a la vista: nunca piden la Contraseña del SAT ni suben un archivo.',
              _marco(3, total, 'matraz', 'Simuladores Cero Contraseña',
                     [(len(sims), 'simuladores'), cuenta('predial')],
                     '<ul class="rec-chips">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (_e(u), _e(t)) for u, t in sims),
                     ctx['herramientas'], 'Ver todas las herramientas',
                     'Leer la página de cada simulador es libre; el Modo Inspector dice lo que gasta antes de empezar.')))
    P.append(('Noticiero y Auditorías en imágenes', 'Lo que circula, cotejado contra el documento, y las investigaciones con su expediente.',
              _marco(4, total, 'periodico', 'Noticiero y Auditorías en imágenes',
                     [(len(inv), 'Auditorías en imágenes'), (sum(1 for v in inv if v.get('ex')), 'expedientes con su sello')],
                     _ligas([(v['au'], v['tit'], v['exn']) for v in inv[-4:][::-1]]),
                     'noticias-relevantes.html', 'Abrir el Noticiero')))
    P.append(('Biblioteca del Erario', 'El Diccionario, las leyes federales cotejadas con su cita y la base de datos, contada.',
              _marco(5, total, 'libro', 'Biblioteca del Erario',
                     [(ctx['glosario'], 'términos del Diccionario'), (len(leyes['fuentes']), 'leyes y reglamentos federales cotejados'),
                      (len(leyes['datos']), 'artículos con su cita textual')],
                     _ligas([(u, t, d) for u, t, d in ctx['biblioteca']]),
                     'diccionario.html', 'Abrir la Biblioteca')))
    P.append(('De la consulta al encargo', 'Cuando quieres revisar tu propio caso: los servicios, los estados de cuenta y el dictamen con folio y huella SHA-256.',
              _marco(6, total, 'maletin', 'De la consulta al encargo',
                     [(len(serv), 'servicios'), (len(lineas), 'familias de servicios'), cuenta('69b')],
                     _ligas([('servicios.html#necesitas', l[2], '') for l in lineas]),
                     'servicios.html', 'Ver Servicios y Planes',
                     'El dictamen no es un documento oficial: es el respaldo de una respuesta, con su folio y su huella.')))
    if len(P) != total:
        raise SystemExit('recorrido: los pasos no son %d' % total)
    return P


def pilares():
    import auditor_bento as ab
    import monetizacion
    con = {c[0]: c for c in monetizacion.contadores()}
    estados = ''.join('<li>%s <span>%s</span></li>' % (chip(c), _e(x)) for c, _n, x in ab.LEYENDA)
    return '''<section class="rec-sec rec-como" id="como" aria-labelledby="recComoT">
        <p class="rec-ceja">Método</p>
        <h2 id="recComoT">Cómo trabaja Auditavisión</h2>
        <div class="rec-pilares">
          <article class="rec-pilar">
            <h3>%s Fuentes primarias, con huella</h3>
            <p>Cada cifra sale de un documento oficial que se guarda con su huella SHA-256: si el archivo cambia, se nota. Hoy son <b class="num-tabular">%s</b> %s.</p>
            <p><a href="pilares.html#base">Cómo se construye la base %s</a></p>
          </article>
          <article class="rec-pilar">
            <h3>%s El estado de cada dato, a la vista</h3>
            <ul class="rec-estados">%s</ul>
            <p><a href="pendientes.html">El Registro de pendientes %s</a></p>
          </article>
          <article class="rec-pilar">
            <h3>%s Neutralidad</h3>
            <p>Las mismas reglas para todos los gobiernos. Auditavisión documenta, calcula y enlaza el documento original; la conclusión es tuya.</p>
            <p><a href="pilares.html">Los pilares de la plataforma %s</a></p>
          </article>
        </div>
      </section>''' % (ab.ico('documento', 20), _num(con['boveda'][1], 0), _e(con['boveda'][2]), _FLECHA,
                       ab.ico('check', 20), estados, _FLECHA, ab.ico('escudo', 20), _FLECHA)


def cuerpo(ctx):
    P = pasos(ctx)
    nav = ''.join(
        '<li class="rec-paso"><button type="button" class="rec-paso-b" data-rec-ir="%d" aria-controls="rec-paso-%d" aria-expanded="%s">'
        '<span class="rec-paso-seg" aria-hidden="true"><i></i></span><span class="rec-paso-n" aria-hidden="true">%d</span>'
        '<span class="rec-paso-tx"><b>%s</b><small>%s</small></span></button></li>' % (
            i + 1, i + 1, 'true' if i == 0 else 'false', i + 1, _e(t), _e(d)) for i, (t, d, _m) in enumerate(P))
    return '''<div class="rec" id="rec" style="--rec-seg: %ds">
      <section class="rec-sec rec-tour" id="recorrido" aria-labelledby="recTourT">
        <p class="rec-ceja">Recorrido en %d pasos</p>
        <h2 id="recTourT">Toda la plataforma, en una sola ventana</h2>
        <div class="rec-tour-g">
          <ol class="rec-pasos" id="recPasos" aria-label="Los pasos del recorrido">%s</ol>
          <p class="rec-ahora" id="recAhora" aria-live="polite" hidden></p>
          <div class="rec-marcos" id="recMarcos">
          %s
          </div>
        </div>
        <p class="rec-ctl" id="recCtl" hidden><button type="button" class="rec-pausa" id="recPausa" aria-pressed="false">Pausar el recorrido</button></p>
      </section>
      %s
      %s
      <p class="rec-cierre"><a class="rec-btn rec-btn-f" href="%s">Pregúntale al Auditor %s</a><a class="rec-btn-o" href="indice.html">Ver el índice general %s</a></p>
    </div>''' % (SEGUNDOS, len(P), nav, '\n          '.join(m for _t, _d, m in P), explorador(), pilares(), _e(ctx['auditor']), _FLECHA, _FLECHA)


def pagina(ctx):
    """La página. `ctx` trae lo que es de apartados.py: el Auditor, los simuladores con su nombre, los servicios,
    sus familias, las puertas de la Biblioteca, el conteo del glosario y la página de las herramientas."""
    return {
        'archivo': ARCHIVO, 'menu': TITULO, 'menu_archivo': ARCHIVO, 'padre': (ctx['auditor'], 'Auditor'),
        'icono': '🧭', 'titulo': TITULO, 'lema': 'La plataforma, en un minuto',
        'entrada': 'Qué hay en la plataforma y a dónde ir, en un minuto: seis pasos, una entidad de prueba y el método.',
        'descripcion': ('Recorre Auditavisión en un minuto: el Auditor y sus modos, el Planisferio por dimensiones, los simuladores, '
                        'el Noticiero con sus Auditorías en imágenes, la Biblioteca y los Servicios.'),
        'body_clase': 'rec-pag',
        'estilos': ['recorrido.css'], 'scripts': ['recorrido.js'],
        'secciones': [{'id': 'recorre', 'titulo': TITULO, 'sin_cab': True, 'texto': '', 'tarjetas': [], 'bloque': cuerpo(ctx)}],
    }


def liga_lado():
    """El renglón discreto de la barra lateral (auditor_bento.lado())."""
    import auditor_bento as ab
    return '<a class="avb-tour-btn avb-recorre-liga" href="%s">%s %s</a>' % (ARCHIVO, ab.ico('mapa'), ROTULO)


def prueba():
    """Revisa en la página generada que cada cifra del explorador sea la del archivo del Planisferio, que los seis
    pasos estén, que no haya emojis y que ninguna liga interna esté rota."""
    ruta = os.path.join(RAIZ, ARCHIVO)
    if not os.path.exists(ruta):
        print('recorrido: falta %s' % ARCHIVO)
        return 1
    t = open(ruta, encoding='utf-8').read()
    m = re.search(r'<div class="rec" id="rec".*?<p class="rec-cierre">.*?</p>', t, re.S)
    if not m:
        print('recorrido: no encuentro el bloque del recorrido')
        return 1
    b = m.group(0)
    malas = []
    lentes, ents, _ = _planisferio()
    n = 0
    for a in ENTIDADES:
        for vid, _vn, _tema, ls in VISTAS:
            f = re.search(r'<article class="rec-ficha" data-rec-e="%s" data-rec-v="%s".*?</article>' % (re.escape(a), vid), b, re.S)
            if not f:
                malas.append('falta la ficha %s · %s' % (a, vid))
                continue
            for lid in ls:
                tx, est, _p = cifra(ents[a], lentes[lid])
                esperado = '<dt>%s</dt><dd><b class="num-tabular">%s</b> %s' % (_e(_nombre(lentes[lid])), _e(tx), chip(est, _p) if est else '')
                n += 1
                if esperado not in f.group(0):
                    malas.append('%s · %s: la cifra de «%s» no es la del Planisferio' % (a, vid, lid))
    if len(re.findall(r'data-rec-paso="\d"', b)) != 6 or len(re.findall(r'data-rec-ir="\d"', b)) != 6:
        malas.append('los pasos del recorrido no son seis')
    if re.search('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]', b):
        malas.append('hay un emoji en el recorrido')
    # Lo que la página dice por su cuenta (sin las explicaciones de las lentes, que son texto de la base).
    propio = re.sub(r'<details class="rec-leer".*?</details>', ' ', b, flags=re.S)
    if re.search(r'\b(comprar|pagar|compra ya|paga)\b', re.sub('<[^>]+>', ' ', propio), re.I):
        malas.append('el recorrido habla de comprar o pagar')
    for u in set(re.findall(r'href="([^"#?:]+\.html)', b)):
        if not os.path.exists(os.path.join(RAIZ, u)):
            malas.append('liga rota: %s' % u)
    js = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'recorrido.js'), encoding='utf-8').read()
    if 'localStorage' in js or 'sessionStorage' in js or 'fetch(' in js:
        malas.append('recorrido.js no debe guardar nada ni pedir nada a la red')
    if 'prefers-reduced-motion' not in js:
        malas.append('recorrido.js debe respetar prefers-reduced-motion')
    for x in malas:
        print('recorrido: ' + x)
    if not malas:
        print('recorrido: %d cifras del explorador iguales a las del Planisferio, seis pasos, sin emojis y sin ligas rotas' % n)
    return 1 if malas else 0


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
