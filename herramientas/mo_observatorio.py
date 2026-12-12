# -*- coding: utf-8 -*-
"""Inversión y Megaobras › el Observatorio (Ronda 83, 11-12-2026).

La portada de la herramienta (herramienta-megaobras.html) deja de ser la
lista de «las 5 aplicaciones» y pasa a ser una estación en cuatro pestañas:
el pulso, los sexenios, el simulador y la huella ambiental. **No trae cifras
propias ni copia ninguna cuenta**: cada pestaña se arma con los mismos
bloques que ya escriben mo_tabla, mo_pulso, mo_investiga y am_basura (las
mismas funciones de sus aplicaciones, que siguen vivas), recortados por sus
marcas. Si una marca deja de existir, la generación se detiene.

Una sola raíz (#mtRaiz, con la clase mi) envuelve las cuatro pestañas: así
el contador de mo-tabla.js y las respuestas de mo-investiga.js funcionan
igual que en su página. Las pestañas las mueve mo-observatorio.js; el guion
del <head> (temprano()) deja elegida la de la dirección antes de pintar, y
sin JavaScript se ven las cuatro, una tras otra.
"""
import html
import json
import os
import re
import unicodedata
from urllib.parse import quote

import am_basura
import auditor_bento
import mo_base
import mo_investiga
import mo_pulso
import mo_tabla
from presupuesto_modulos import chip

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ARCHIVO = 'herramienta-megaobras.html'
TITULO = 'Observatorio de Megaobras y Rescates'
ESTILOS = ['mo-tabla.css', 'mo-sexenios.css', 'mo-investiga.css', 'mo-pulso.css', 'mo-observatorio.css']
SCRIPTS = ['mo-tabla.js', 'mo-sexenios.js', 'mo-investiga.js', 'mo-pulso.js', 'mo-observatorio.js', 'filtros3.js']

# (ancla, nombre, trazo de auditor_bento.TRAZOS, frase)
PESTANAS = [
    ('pulso', 'Pulso y reloj en vivo', 'barra', 'El contador, las cifras de referencia, los rescates y el ritmo'),
    ('sexenios', 'Sexenios y obras', 'edificio', 'La tabla general, obra por obra, con filtros'),
    ('simulador', 'Investiga tú', 'lupa', 'Elige un presidente y una pregunta'),
    ('ambiental', 'Huella ambiental y mapa', 'mapa', 'El permiso ambiental de cada obra y su lugar en el mapa'),
]

# Las preguntas de los dos botones al Auditor: deben estar en el banco (preguntas_auditor.json).
PREGUNTA_INSPECTOR = '¿Cuánto han costado las megaobras?'
PREGUNTA_AMBIENTAL = 'Mapa ambiental de megaobras por estado'

AMBIENTE = 'datos-ambiente-megaobras.html'
PL_INVERSION = 'planisferio.html?d=inversion'
PL_AMBIENTAL = 'planisferio.html?d=ambiental&amp;l=obr'
PL_DEUDA = 'planisferio.html?d=deuda'

# Ronda 84: el corte de la vista lista «Sobrecosto mayor a N %». Es un corte nuestro para explorar, no una cifra de la
# base: el sobrecosto de cada obra sí sale de ella, y una obra con esa cifra pendiente queda fuera.
UMBRAL_SOBRE = 100


def esc(t):
    return html.escape(str(t), quote=True)


def ico(nombre, tam=18):
    return auditor_bento.ico(nombre, tam, 'mob-i')


def _corte(patron, texto, que):
    m = re.search(patron, texto, re.S)
    if not m:
        raise SystemExit('mo_observatorio.py: no encontré %s (cambió el bloque de origen)' % que)
    return m.group(0)


def _aqui(h):
    """Las ligas a lo que ya vive en esta página se quedan en ella (abren su pestaña)."""
    h = re.sub(r'href="herramienta-megaobras-tabla\.html#(mt[A-Za-z0-9-]*|mx[A-Za-z0-9-]*)"', r'href="#\1"', h)
    h = h.replace('href="herramienta-megaobras-tabla.html"', 'href="#sexenios"')
    h = h.replace('href="herramienta-megaobras-cero.html#mpCifras"', 'href="#mpCifras"')
    return h.replace('href="herramienta-megaobras-pulso-cuenta.html#mpRitmo"', 'href="#mpRitmo"')


def _clave_pl(edo):
    """La página del portal de una entidad: planisferio-<clave>.html, clave sin acentos."""
    c = ''.join(x for x in unicodedata.normalize('NFD', edo) if unicodedata.category(x) != 'Mn').lower()
    f = 'planisferio-%s.html' % c
    if not os.path.exists(os.path.join(RAIZ, f)):
        raise SystemExit('mo_observatorio.py: la entidad %s no tiene portal en el Planisferio (%s)' % (edo, f))
    return f


def _fondo(ligas):
    """«A fondo»: las aplicaciones y páginas donde se investiga lo de la pestaña. (href, nombre, frase)."""
    return ('<nav class="mob-fondo" aria-label="A fondo"><p class="mob-fondo-tit">A fondo</p><ul>%s</ul></nav>'
            % ''.join('<li><a href="%s"><b>%s</b><span>%s</span>%s</a></li>' % (h, esc(n), esc(f), ico('flecha', 16)) for h, n, f in ligas))


def filtro3(zona, que, vistas, grupos, busca, nota='', art='los'):
    """El filtro en 3 vías (Ronda 84; assets/auditor/js/filtros3.js): vistas listas a un toque, selección múltiple que
    se combina y búsqueda libre. vistas: [(clave, rótulo)]; grupos: [(clave del atributo, rótulo, [(valor, texto)])].
    El conteo lo cuenta el navegador de los renglones que quedan a la vista (nunca se escribe). Sin JavaScript no se ve."""
    v = ''.join('<button type="button" class="f3-b f3-pre" data-f3-pre="%s" aria-pressed="%s">%s</button>'
                % (esc(k), 'true' if not k else 'false', esc(t)) for k, t in [('', 'Todos')] + list(vistas))
    g = ''.join('<div class="f3-via"><p class="f3-et">Combina · %s</p><div class="f3-bs" role="group" aria-label="%s">%s</div></div>'
                % (esc(et), esc(et), ''.join('<button type="button" class="f3-b" data-f3-k="%s" data-f3-v="%s" aria-pressed="false">%s</button>'
                                               % (esc(k), esc(val), esc(t)) for val, t in ops)) for k, et, ops in grupos)
    return ('<div class="f3" data-f3="%s" data-f3-que="%s" data-f3-art="%s" hidden>'
            '<div class="f3-via"><p class="f3-et">Vistas listas</p><div class="f3-bs" role="group" aria-label="Vistas listas">%s</div></div>%s'
            '<div class="f3-via"><label class="f3-et" for="%s-q">Otro · %s</label>'
            '<input type="search" class="f3-q" id="%s-q" data-f3-q autocomplete="off" placeholder="Escribe aquí"></div>'
            '<p class="f3-pie"><span data-f3-cuenta aria-live="polite"></span> '
            '<button type="button" class="f3-limpiar" data-f3-limpiar hidden>Limpiar filtros</button></p>%s</div>'
            % (zona, esc(que), art, v, g, zona, esc(busca), zona, ('<p class="f3-nota">%s</p>' % nota) if nota else ''))


def _marca_obras(obras, sm, res, grupos):
    """Pone en cada renglón de la tabla lo que lee el filtro: su sexenio y las vistas listas que cumple."""
    mapa = {x['id'] for x in am_basura.OBRAS_MAPA}
    sx = {o['id']: g['clave'] for g in grupos for o in g['obras']}
    for o in sm['obras']:
        p = []
        resc = o.get('tipo') == 'rescate'
        est = (o.get('estado_campos') or {}).get('sobrecosto_pct') or 'pendiente'
        if not resc and est != 'pendiente' and o.get('sobrecosto_pct') is not None and o['sobrecosto_pct'] > UMBRAL_SOBRE:
            p.append('sobre')
        if resc:
            p.append('rescate')
        r = res[o['id']]
        if r['tipo'] == 'dato' and r['v'] < 0:
            p.append('pierde')
        if o['id'] in am_basura.OBRAS_FISICAS and o['id'] in mapa:
            p.append('amb')
        a = ' id="mt-%s" ' % o['id']
        if obras.count(a) != 1:
            raise SystemExit('mo_observatorio.py: no encontré el renglón de %s en la tabla' % o['id'])
        obras = obras.replace(a, '%sdata-f3-item data-sx="%s" data-p="%s" ' % (a, sx.get(o['id'], ''), ' '.join(p)))
    return obras.replace('<section class="mt-sx" ', '<section class="mt-sx" data-f3-grupo ')


def _filtros(sm, sectores, grupos):
    usados = [s for s in sm['sectores'] if any(o['sector_id'] == s['id'] for o in sm['obras'])]
    return filtro3(
        'sexenios', 'obras y rescates',
        [('sobre', 'Sobrecosto mayor a %d %%' % UMBRAL_SOBRE), ('rescate', 'Solo rescates'), ('pierde', 'Publican pérdida'),
         ('amb', 'Con alerta ambiental')],
        [('sx', 'Sexenio', [(g['clave'], g['corto']) for g in grupos if g['obras']]),
         ('sector', 'Sector', [(s['id'], s['nombre']) for s in usados])],
        'busca una obra, un presidente o un sector',
        '«Sobrecosto mayor a %d %%» es un corte nuestro para explorar: usa el sobrecosto de cada obra tal como está en la base, sin los '
        'rescates. «Con alerta ambiental» son las obras de la pestaña de la huella ambiental.' % UMBRAL_SOBRE, 'las')


def relacionadas(ids, titulo, texto):
    """Ronda 84: la banda de Auditorías en imágenes relacionadas. Todo sale del catálogo único (auditorias.vinculo()):
    el título, la página, su expediente y su miniatura ligera (miniaturas.py); «Guardar en mi portafolio» es el mismo
    botón de cada investigación (auditorias.guarda()). Ni un título, cifra o ruta escritos aquí."""
    import auditorias
    hay = {a[0] for a in auditorias.AUDITORIAS}
    tarjetas = []
    for i in ids:
        if i not in hay:
            raise SystemExit('mo_observatorio.py: la investigación %s no está en el catálogo de Auditorías en imágenes' % i)
        mini = 'assets/auditor/img/mini/%s.webp' % i
        if not os.path.exists(os.path.join(RAIZ, mini)):
            raise SystemExit('mo_observatorio.py: falta la miniatura de %s (corre herramientas/miniaturas.py)' % i)
        v = auditorias.vinculo(i)
        tarjetas.append(
            '<li class="mob-rel"><a class="mob-rel-img" href="%s" tabindex="-1" aria-hidden="true"><img src="%s" alt="" loading="lazy" width="320" height="180"></a>'
            '<div class="mob-rel-tx"><h3><a href="%s">%s</a></h3>'
            '<p><a href="%s">Su expediente</a></p>%s</div></li>'
            % (v['au'], mini, v['au'], esc(v['tit']), v['ex'], auditorias.guarda(i, v['tit'], 'mob-guarda')))
    return ('<section class="mob-rels" aria-labelledby="mobRelTit"><h2 class="mob-rels-tit" id="mobRelTit">%s</h2>'
            '<p class="mob-lead">%s</p><ul class="mob-rel-lista">%s</ul>'
            '<p class="mob-rels-pie"><a href="%s">Todas las investigaciones, en el Centro de Investigaciones</a></p></section>'
            % (esc(titulo), texto, ''.join(tarjetas), auditorias.CENTRO))


def amb_ficha(x, nombre, extra=''):
    """La ficha ambiental de un proyecto, tal como está en el mapa ambiental (am_basura.OBRAS_MAPA)."""
    edos = ''.join('<a class="mob-edo" href="%s">%s</a>' % (_clave_pl(e), esc(e)) for e in x['edos'])
    return ('<li class="mob-amb"%s><h3 class="mob-amb-tit">%s</h3>'
            '<dl class="mob-amb-dl">'
            '<div><dt>Ecosistema</dt><dd>%s</dd></div>'
            '<div><dt>Alerta ambiental</dt><dd>%s</dd></div>'
            '<div><dt>Permiso ambiental</dt><dd>%s %s</dd></div>'
            '<div><dt>Quién paga</dt><dd>%s</dd></div>'
            '<div><dt>Dónde está</dt><dd>%s <span class="mob-amb-edos">%s</span></dd></div>'
            '</dl>'
            '<p class="mob-amb-pie"><a href="%s">Su ficha</a> · <a href="%s?e=%s#abMapaObras">Verla en el mapa ambiental</a></p></li>'
            % (extra, esc(nombre), esc(x['ecosistema']), esc(x['alerta']), esc(x['miaTxt']),
               chip(x['miaEst'], x.get('miaPend')), esc(x['pagaTxt']), esc(x['sede']), edos,
               esc(x['ficha']), AMBIENTE, quote(x['edos'][0])))


def _ambiental(sm, sectores):
    """La pestaña ambiental: las obras de construcción (am_basura.OBRAS_FISICAS) tal como están en el mapa ambiental
    (am_basura.OBRAS_MAPA): su ecosistema, su alerta, el estado de su permiso y sus entidades. Sin cifras propias."""
    ids = [o['id'] for o in sm['obras']]
    mapa = {x['id']: x for x in am_basura.OBRAS_MAPA}
    fis = [mapa[i] for i in ids if i in am_basura.OBRAS_FISICAS and i in mapa]
    if not fis:
        raise SystemExit('mo_observatorio.py: ninguna megaobra está en el mapa ambiental')
    nom = {o['id']: o['nombre'] for o in sm['obras']}
    filas = [amb_ficha(x, nom[x['id']]) for x in fis]
    resto = len(ids) - len(fis)
    return (
        '<p class="mob-lead">Estas son las %d megaobras que son obra de construcción. Cada una necesitaba una Manifestación de Impacto '
        'Ambiental aprobada por la SEMARNAT antes de empezar (Ley General del Equilibrio Ecológico y la Protección al Ambiente, '
        'artículo 28). Aquí va lo que la base ya dice de su ecosistema, su alerta y el estado de su permiso; lo que falta se queda '
        'como pendiente, con quien debe publicarlo. Las otras %d (rescates, compras de empresas y programas) no piden permiso ambiental.</p>'
        '<div class="mob-mapas">'
        '<a class="mob-mapa" href="%s">%s<b>Mapa ambiental del Planisferio</b><span>Las obras con alerta ambiental, entidad por entidad</span></a>'
        '<a class="mob-mapa" href="%s">%s<b>Mapa de la inversión del Planisferio</b><span>La inversión pública de cada entidad y de sus municipios</span></a>'
        '</div>'
        '<ol class="mob-ambs">%s</ol>'
        '<p class="mob-nota">Una alerta ambiental es una señal para revisar, no una sanción: la sanción la decide la autoridad ambiental. '
        'Toca una entidad para abrir su portal del Planisferio, con sus municipios.</p>'
        % (len(fis), resto, PL_AMBIENTAL, ico('mapa', 22), PL_INVERSION, ico('mapa', 22), ''.join(filas)))


def puente(botones):
    """Los botones al Auditor (la pregunta queda escrita y sin enviar: &listo=1). botones: [(modo, nombre, pregunta,
    frase, trazo)]; el primero es el principal."""
    bs = ''.join('<a class="mob-puente-b%s" href="herramienta-inspector-pregunta.html?modo=%s&amp;q=%s&amp;listo=1" data-modo="%s">%s'
                 '<span><b>Pregúntale al Auditor · Modo %s</b><small>%s</small></span></a>'
                 % (' mob-puente-1' if k == 0 else '', modo, quote(q), modo, ico(trazo, 22), nombre, esc(frase))
                 for k, (modo, nombre, q, frase, trazo) in enumerate(botones))
    return ('<aside class="mob-puente" aria-label="Sigue con el Auditor">'
            '<p class="mob-puente-tit">Sigue con el Auditor</p><div class="mob-puente-bs">%s</div>'
            '<p class="mob-puente-nota">La pregunta queda escrita y no se envía hasta que la confirmas.</p></aside>' % bs)


def tabs(pestanas):
    return ''.join(
        '<a class="mob-tab" role="tab" id="mobTab-%s" href="#%s" aria-controls="%s" aria-selected="%s">%s<span><b>%s</b><small>%s</small></span></a>'
        % (pid, pid, pid, 'true' if j == 0 else 'false', ico(tr, 20), esc(n), esc(f)) for j, (pid, n, tr, f) in enumerate(pestanas))


def panel(pestanas, pid, cuerpo):
    n = next(p[1] for p in pestanas if p[0] == pid)
    return ('<section class="mob-panel" id="%s" role="tabpanel" data-mob-panel tabindex="-1" aria-labelledby="mobTab-%s">'
            '<h2 class="mob-panel-tit">%s</h2>\n%s\n</section>' % (pid, pid, esc(n), cuerpo))


def temprano_de(pestanas, prefijos):
    """El guion del <head>: deja elegida la pestaña de la dirección (o la primera) antes de pintar. prefijos: las anclas
    que arma una aplicación de adentro ({prefijo: pestaña}); lo demás lo resuelve mo-observatorio.js."""
    return ('<script>(function () { var p = %s, x = %s, h = location.hash.slice(1), e = p.indexOf(h) >= 0 ? h : \'\'; '
            'for (var k in x) if (!e && h.indexOf(k) === 0) e = x[k]; '
            'document.documentElement.setAttribute(\'data-mob\', e || p[0]); })();</script>') % (
        json.dumps([p[0] for p in pestanas]), json.dumps(prefijos, sort_keys=True))


def temprano():
    return temprano_de(PESTANAS, {'inv-': 'simulador'})


def auditorias_obras(sm):
    """Las Auditorías en imágenes de las obras y los rescates del Observatorio, más el panorama: por el id de cada obra,
    con la misma regla de la tabla (mo_tabla: el AIFA se llama «aifa»)."""
    import auditorias
    hay = {a[0] for a in auditorias.AUDITORIAS}
    ids = ['inversion-megaobras'] + ['aifa' if o['id'] == 'aifa-texcoco' else o['id'] for o in sm['obras']]
    return [i for i in ids if i in hay]


def construir(base, ref):
    sm, sectores, res, grupos, todos = mo_tabla._datos(base)
    c = mo_pulso._contexto(base, ref)
    tabla = mo_tabla.construir(base, ref)
    inv = mo_investiga.construir(base, ref)

    cajon = tabla[:tabla.index('<div class="mt" id="mtRaiz">')]
    arranque = _corte(r'<section class="mt-arranque" aria-labelledby="mtArrTit">.*?</section>', tabla, 'el arranque de la tabla')
    arranque = re.sub(r'\s*<p class="mt-kicker">.*?</p>', '', arranque, count=1, flags=re.S)
    arranque = re.sub(r'\s*<ol class="mx-indice".*?</ol>', '', arranque, count=1, flags=re.S)
    arranque = re.sub(r'(<h2 class="mt-grande" id="mtArrTit">).*?(</h2>)', r'\1El pulso de las megaobras, en vivo\2', arranque, count=1, flags=re.S)
    arranque = re.sub(r'<p class="mt-lead">.*?</p>',
                      '<p class="mt-lead">El contador corre con el resultado del año que publica cada obra: en verde lo que ganan y en rojo '
                      'lo que pierden. No es dinero que se mueva en este instante: reparte el resultado de un año sobre el tiempo que llevas mirando.</p>',
                      arranque, count=1, flags=re.S)
    resumen = _corte(r'<section class="mt-sec" aria-labelledby="mtResTit">.*?</section>', tabla, 'la tabla general')
    obras = _corte(r'<section class="mt-sec" aria-labelledby="mtObTit">.*?(?=\n\s*<aside class="mt-nota">)', tabla, 'las obras de cada sexenio')
    nota = _corte(r'<aside class="mt-nota">.*?</aside>', tabla, 'la nota de la tabla')
    sexenios = mo_tabla._sexenios(base, ref)

    pasos = _corte(r'<section class="mi-pasos" aria-labelledby="miPasosTit">.*?\n  </section>', inv, 'los pasos de la investigación')
    nota_inv = _corte(r'<aside class="mt-nota">.*?</aside>', inv, 'la nota de la investigación')

    pulso = mo_pulso.bloque(base, ref, ['cifras', 'ritmo'], c)

    obras = _marca_obras(obras, sm, res, grupos)

    p1 = (cajon + arranque + '\n' + pulso +
          '<p class="mob-nota">Los dos rescates son deuda que el Estado asumió, no obras. La deuda pública de la Federación, de cada estado y de sus '
          'municipios se lee en <a href="%s">la dimensión de la deuda del Planisferio</a>.</p>' % PL_DEUDA +
          _fondo([('herramienta-megaobras-cero.html', 'Las cuatro cifras, desde cero', 'Las tres mesas de cálculo que llegan a esas cifras'),
                  ('herramienta-megaobras-pulso-cuenta.html', 'La cuenta de cada obra', 'Ingresos, gasto, intereses y resultado, renglón por renglón')]))
    p2 = (resumen + '\n' + _filtros(sm, sectores, grupos) + '\n' + obras + '\n' + nota + '\n' + sexenios +
          _fondo([('herramienta-megaobras-sector.html', 'Obra por obra, por industria', 'La comparativa por sector y la ficha viva de cada obra'),
                  ('herramienta-megaobras-pulso-cuenta.html', 'La cuenta de cada obra', 'El estado de resultados de cada una'),
                  ('herramienta-megaobras-tabla.html', 'La tabla general, en su página', 'Con la línea del tiempo y dos sexenios frente a frente')]))
    p3 = (pasos + '\n' + nota_inv +
          _fondo([('herramienta-megaobras-cero.html#mcRaiz', 'De cero al resultado', 'Las tres mesas de cálculo, paso a paso'),
                  ('herramienta-megaobras-investiga.html', 'Haz tu propia investigación, en su página', 'Las mismas respuestas, con su enlace para compartir')]))
    p4 = (_ambiental(sm, sectores) +
          _fondo([(AMBIENTE, 'La huella de las megaobras', 'El mapa ambiental, proyecto por proyecto, y quién lo paga'),
                  ('herramienta-ambiente.html', 'Costo Ambiental', 'Lo que el daño ambiental le cuesta al país')]))

    P = PESTANAS
    cuerpo = ('<div class="mt mi mob" id="mtRaiz">\n'
              '<div class="mob-tabs" id="mobTabs" role="tablist" aria-label="Las cuatro vistas del Observatorio">%s</div>\n'
              '%s\n%s\n%s\n%s\n%s\n%s\n</div>'
              % (tabs(P), panel(P, 'pulso', p1), panel(P, 'sexenios', p2), panel(P, 'simulador', p3), panel(P, 'ambiental', p4),
                 relacionadas(auditorias_obras(sm), 'Auditorías en imágenes relacionadas',
                              'Cada obra y cada rescate tiene su investigación paso a paso, con su expediente. Guárdala en tu portafolio para seguirla.'),
                 puente([('inspector', 'Inspector', PREGUNTA_INSPECTOR, 'Costos, sobrecostos y rescates, con sus documentos', 'lupa'),
                         ('ambientalista', 'Ambientalista', PREGUNTA_AMBIENTAL, 'La huella ambiental de las megaobras, por estado', 'hoja')])))
    return _aqui(cuerpo)
