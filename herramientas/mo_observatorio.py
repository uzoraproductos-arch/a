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
SCRIPTS = ['mo-tabla.js', 'mo-sexenios.js', 'mo-investiga.js', 'mo-pulso.js', 'mo-observatorio.js']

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

RESULTADO = [('gana', 'Gana'), ('pierde', 'Pierde'), ('pendiente', 'Sin resultado publicado'), ('no_aplica', 'No opera')]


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


def _filtros(sm, sectores, grupos):
    """Los tres filtros de la tabla: presidente, sector y resultado. Sus opciones salen de la base; el conteo lo
    cuenta mo-observatorio.js de los renglones que quedan a la vista (nunca se escribe)."""
    usados = [s for s in sm['sectores'] if any(o['sector_id'] == s['id'] for o in sm['obras'])]

    def sel(id_, et, ops):
        return ('<label class="mob-f"><span>%s</span><select id="%s"><option value="">Todos</option>%s</select></label>'
                % (et, id_, ''.join('<option value="%s">%s</option>' % (esc(v), esc(t)) for v, t in ops)))
    return ('<div class="mob-filtros" id="mobFiltros" hidden>%s%s%s'
            '<button type="button" class="mob-quitar" id="mobQuitar">Quitar filtros</button>'
            '<p class="mob-cuenta" id="mobCuenta" aria-live="polite"></p></div>'
            % (sel('mobFSx', 'Presidente', [(g['clave'], g['corto']) for g in grupos]),
               sel('mobFSec', 'Sector', [(s['id'], s['nombre']) for s in usados]),
               sel('mobFRes', 'Operación y resultado', RESULTADO)))


def _ambiental(sm, sectores):
    """La pestaña ambiental: las obras de construcción (am_basura.OBRAS_FISICAS) tal como están en el mapa ambiental
    (am_basura.OBRAS_MAPA): su ecosistema, su alerta, el estado de su permiso y sus entidades. Sin cifras propias."""
    ids = [o['id'] for o in sm['obras']]
    mapa = {x['id']: x for x in am_basura.OBRAS_MAPA}
    fis = [mapa[i] for i in ids if i in am_basura.OBRAS_FISICAS and i in mapa]
    if not fis:
        raise SystemExit('mo_observatorio.py: ninguna megaobra está en el mapa ambiental')
    nom = {o['id']: o['nombre'] for o in sm['obras']}
    filas = []
    for x in fis:
        edos = ''.join('<a class="mob-edo" href="%s">%s</a>' % (_clave_pl(e), esc(e)) for e in x['edos'])
        filas.append(
            '<li class="mob-amb"><h3 class="mob-amb-tit">%s</h3>'
            '<dl class="mob-amb-dl">'
            '<div><dt>Ecosistema</dt><dd>%s</dd></div>'
            '<div><dt>Alerta ambiental</dt><dd>%s</dd></div>'
            '<div><dt>Permiso ambiental</dt><dd>%s %s</dd></div>'
            '<div><dt>Quién paga</dt><dd>%s</dd></div>'
            '<div><dt>Dónde está</dt><dd>%s <span class="mob-amb-edos">%s</span></dd></div>'
            '</dl>'
            '<p class="mob-amb-pie"><a href="%s">Su ficha</a> · <a href="%s?e=%s#abMapaObras">Verla en el mapa ambiental</a></p></li>'
            % (esc(nom[x['id']]), esc(x['ecosistema']), esc(x['alerta']), esc(x['miaTxt']),
               chip(x['miaEst'], x.get('miaPend')), esc(x['pagaTxt']), esc(x['sede']), edos,
               esc(x['ficha']), AMBIENTE, quote(x['edos'][0])))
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


def _puente():
    """Los dos botones al Auditor (la pregunta queda escrita y sin enviar: &listo=1) y el camino al Planisferio."""
    def boton(modo, nombre, q, frase, trazo):
        return ('<a class="mob-puente-b" href="herramienta-inspector-pregunta.html?modo=%s&amp;q=%s&amp;listo=1" data-modo="%s">%s'
                '<span><b>Pregúntale al Auditor · Modo %s</b><small>%s</small></span></a>' % (modo, quote(q), modo, ico(trazo, 22), nombre, esc(frase)))
    return ('<aside class="mob-puente" aria-label="Sigue con el Auditor">'
            '<p class="mob-puente-tit">Sigue con el Auditor</p><div class="mob-puente-bs">%s%s</div>'
            '<p class="mob-puente-nota">La pregunta queda escrita y no se envía hasta que la confirmas.</p></aside>'
            % (boton('inspector', 'Inspector', PREGUNTA_INSPECTOR, 'Costos, sobrecostos y rescates, con sus documentos', 'lupa'),
               boton('ambientalista', 'Ambientalista', PREGUNTA_AMBIENTAL, 'La huella ambiental de las megaobras, por estado', 'hoja')))


def temprano():
    """El guion del <head>: deja elegida la pestaña de la dirección (o la primera) antes de pintar. Las respuestas del
    simulador (#inv-…) abren su pestaña; lo demás lo resuelve mo-observatorio.js buscando dónde vive el ancla."""
    ids = [p[0] for p in PESTANAS]
    return ('<script>(function () { var p = %s, h = location.hash.slice(1), e = p.indexOf(h) >= 0 ? h : (h.indexOf(\'inv-\') === 0 ? \'simulador\' : p[0]); '
            'document.documentElement.setAttribute(\'data-mob\', e); })();</script>') % json.dumps(ids)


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

    tabs = ''.join(
        '<a class="mob-tab" role="tab" id="mobTab-%s" href="#%s" aria-controls="%s" aria-selected="%s">%s<span><b>%s</b><small>%s</small></span></a>'
        % (pid, pid, pid, 'true' if j == 0 else 'false', ico(tr, 20), esc(n), esc(f)) for j, (pid, n, tr, f) in enumerate(PESTANAS))

    def panel(pid, cuerpo):
        n = next(p[1] for p in PESTANAS if p[0] == pid)
        return ('<section class="mob-panel" id="%s" role="tabpanel" data-mob-panel tabindex="-1" aria-labelledby="mobTab-%s">'
                '<h2 class="mob-panel-tit">%s</h2>\n%s\n</section>' % (pid, pid, esc(n), cuerpo))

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

    cuerpo = ('<div class="mt mi mob" id="mtRaiz">\n'
              '<div class="mob-tabs" id="mobTabs" role="tablist" aria-label="Las cuatro vistas del Observatorio">%s</div>\n'
              '%s\n%s\n%s\n%s\n%s\n</div>'
              % (tabs, panel('pulso', p1), panel('sexenios', p2), panel('simulador', p3), panel('ambiental', p4), _puente()))
    return _aqui(cuerpo)
