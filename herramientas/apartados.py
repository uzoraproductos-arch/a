#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera las paginas de apartado del indice de Auditavision.

Desde el 08-10-2026, seis apartados del indice (Herramientas, Busca y
verifica, Sigue el dinero (hoy «Números»), Descarga los datos, Aprende y Participa) ya no se
desglosan en un menu: cada uno abre su propia pagina, con la informacion
ordenada por secciones. Desde el 09-10-2026 «Datos de referencia» (el radar
hacendario) tambien: se fusiono con Descarga los datos en una sola pagina.

Las tarjetas de cada pagina llevan al auditor con index.html?ir=destino
(&ancla=id). El motor (audit-engine.js, funcion irDesdeApartado) solo acepta
los destinos de su lista y limpia la direccion al llegar.

Uso:
    python3 herramientas/apartados.py      # regenera las seis paginas

Toma el sello de version de index.html, asi que hay que correrlo despues de
herramientas/sello.py (sello.py ya lo llama solo). Las paginas se escriben con
saltos de linea CRLF, la convencion del proyecto. Para cambiar su contenido,
edita este archivo y vuelve a correrlo: no edites a mano los .html generados.
"""
import json
import html
import os
import importlib
import re
import unicodedata
import sys

import mo_capitulos
import seguridad

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Ronda 26B (26-11-2026): el logo de la plataforma como favicon en todas las páginas (antes, un SVG en línea).
# Ronda 69 (07-12-2026): los íconos de la marca (la moneda sobre azul marino) salen de marca_google.py, que revisa
# que sigan siendo los del logo; FAVICON son los renglones completos del <head>.
import marca_google
marca_google.revisa()
FAVICON = marca_google.enlaces()




def ir(destino, ancla=None):
    """Direccion de una tarjeta: el auditor con su destino."""
    url = 'index.html?ir=' + destino
    if ancla:
        url += '&amp;ancla=' + ancla
    return url


# Cada tarjeta: (icono, nombre, descripcion, destino, nota de fuente o None,
# rubro de color o None). Un destino que empieza con http abre afuera.
# Las cifras son las mismas que tenia el menu, con la misma fuente.


def glosario_ancla(termino):
    """Ancla de glosario.html#...: sin acentos ni signos. Es la forma de
    ancla() en assets/auditor/js/glosario.js: si cambia una, cambia la otra."""
    t = unicodedata.normalize('NFD', termino.split(' (')[0])
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^A-Za-z0-9]+', '-', t).strip('-')


def libro_html(a):
    """Recuadro del libro como nota de referencia: el llamado [n] y la ficha
    llevan al compendio de fuentes; los conceptos, al glosario."""
    ref = a.get('libro_ref')
    if not ref:
        return ('<aside class="apartado-libro"><span class="apartado-libro-ico" aria-hidden="true">📘</span>'
                '<p>%s</p></aside>' % a['libro'])
    rid, num, cita = ref
    url = 'fuentes-oficiales.html#%s' % rid
    llamado = ('<sup class="apartado-libro-llamado"><a href="%s" title="Ver la ficha [%d] en el compendio de fuentes" '
               'aria-label="Nota de referencia %d">[%d]</a></sup>' % (url, num, num, num))
    texto = a['libro'].replace('sobre todo sus capítulos 5 y 7.', 'sobre todo sus capítulos 5 y 7.' + llamado, 1)
    glos = ' · '.join('<a href="glosario.html#%s">%s</a>' % (glosario_ancla(t), t.split(' (')[0])
                      for t in a.get('libro_glosario', []))
    return ('<aside class="apartado-libro apartado-libro-nota" aria-labelledby="notaLibroTit">'
            '<span class="apartado-libro-ico" aria-hidden="true">📘</span>'
            '<div class="apartado-libro-cuerpo">'
            '<p class="apartado-libro-tit" id="notaLibroTit">Nota de referencia</p>'
            '<p>%s</p>'
            '%s'
            '<p class="apartado-libro-ficha" id="nota-%d"><span class="apartado-libro-num">[%d]</span> %s '
            '<a class="apartado-libro-ir" href="%s">Ver la ficha en el compendio de fuentes ➔</a></p>'
            '</div></aside>' % (texto, ('<p class="apartado-libro-glos"><b>Sus conceptos, en el glosario:</b> %s</p>' % glos) if glos else '',
                                num, num, cita, url))

def libro_enlace(a):
    """Enlace «Nota de referencia» y, en una plantilla, lo que muestra la
    ventana lateral: el texto con su llamado, los conceptos del glosario y
    la ficha del compendio de fuentes."""
    rid, num, cita = a['libro_ref']
    url = 'fuentes-oficiales.html#%s' % rid
    llamado = ('<sup class="apartado-libro-llamado"><a href="%s" title="Ver la ficha [%d] en el compendio de fuentes">[%d]</a></sup>'
               % (url, num, num))
    texto = a['libro'].replace('sobre todo sus capítulos 5 y 7.', 'sobre todo sus capítulos 5 y 7.' + llamado, 1)
    glos = ''.join('<li><a href="glosario.html#%s">%s ➔</a></li>' % (glosario_ancla(t), t.split(' (')[0])
                   for t in a.get('libro_glosario', []))
    return ('<a class="apartado-nota" href="%s" data-libro="1">📘 Nota de referencia</a>'
            '<template id="tplNotaLibro">'
            '<header class="glos-drawer-cab"><span class="glos-drawer-marca"><span aria-hidden="true">📘</span> Nota de referencia</span>'
            '<button type="button" class="glos-drawer-x" aria-label="Cerrar la nota">✕</button></header>'
            '<div class="glos-drawer-cuerpo">'
            '<span class="glos-drawer-cat">Doctrina y bibliografía</span>'
            '<h3 id="notaLibroTit" class="glos-drawer-tit">El libro que ordena este apartado</h3>'
            '<section class="glos-drawer-sec"><h4>Por qué se cita</h4><p>%s</p></section>'
            '%s'
            '<section class="glos-drawer-sec"><h4>Referencia [%d]</h4><p class="glos-drawer-ley">%s</p></section>'
            '</div>'
            '<footer class="glos-drawer-pie">'
            '<a class="glos-drawer-todo" href="%s" style="text-align:center; text-decoration:none;">📚 Ver la ficha en el compendio de fuentes ➔</a>'
            '</footer></template>'
            % (url, texto,
               ('<section class="glos-drawer-sec"><h4>Sus conceptos, en el glosario</h4><ul class="rc-plazos">%s</ul></section>' % glos) if glos else '',
               num, cita, url))


def libro_pie(a):
    """Notas al pie de la pagina: la obra que ordena el apartado y sus
    conceptos en el glosario y el diccionario."""
    rid, num, cita = a['libro_ref']
    url = 'fuentes-oficiales.html#%s' % rid
    glos_ = ' · '.join('<a href="glosario.html#%s">%s</a>' % (glosario_ancla(t), t.split(' (')[0])
                       for t in a.get('libro_glosario', []))
    return ('<aside class="apartado-notas" aria-labelledby="notasTit">'
            '<h2 class="apartado-notas-tit" id="notasTit">Notas y referencias</h2>'
            '<ol class="apartado-notas-lista">'
            '<li id="nota-%d" value="%d"><span class="apartado-libro-num">[%d]</span> %s <a href="%s">Ficha en las Referencias ➔</a>'
            '<br><span class="apartado-notas-por">%s</span></li></ol>'
            '<p class="apartado-notas-glos"><b>Los conceptos de este apartado:</b> %s. '
            'Búscalos también en el <a href="glosario.html">Diccionario</a> de la Biblioteca del Erario Público.</p>'
            '</aside>' % (num, num, num, cita, url, a['libro'], glos_))


# Datos abiertos e Informes oficiales, en sus paginas (pedido del autor,
# 11-10-2026), como Comunidad y Garantias: cada pestana de Datos abre su
# portada y cada ficha, su pagina. El contenido lo sigue armando datos.js
# (FICHAS), que ahora llena el <div data-ficha-fija> de cada pagina. Las
# anclas viejas (descarga-los-datos.html#abiertos, #ficha-asf...) redirigen.
# (id, portada, icono, nombre, frase de la pestana, entrada,
#  [(ficha, archivo, icono, nombre, frase de la tarjeta, entrada)])
DATOS_PARTES = [
    ('abiertos', 'datos-abiertos.html', '💾', 'Datos abiertos', 'Bases en CSV para Excel',
     'Las bases de la plataforma, listas para que hagas tus propias cuentas. Cada una se descarga en CSV, abre directo en Excel '
     'y lleva su fuente oficial al final del archivo. Cada tarjeta abre su propia página.',
     [('descargas', 'datos-descargas.html', '📥', 'Descarga en CSV (abre en Excel)',
       'Siete bases con fuente oficial: municipios, sueldos netos, gasto de los Poderes, presupuesto ambiental, auditorías de la ASF por estado, lista 69-B y documentos.',
       'Siete bases con fuente oficial, cada una con su botón de descarga y su diccionario de columnas.'),
      ('municipios', 'datos-municipios.html', '🏘️', 'Base de Datos Municipal EFIPEM (INEGI)',
       'Los 2,479 municipios con sus ingresos, predial, participaciones y fondos del Ramo 33, en CSV.',
       'Los municipios del país con sus ingresos, predial, participaciones y aportaciones, según las Estadísticas de Finanzas '
       'Públicas Estatales y Municipales del INEGI. Descárgala completa o consulta un estado aquí mismo.')]),
    ('informes', 'informes-oficiales.html', '📑', 'Informes oficiales', 'Cuenta Pública, diccionario e informes de la ASF',
     'Lo que revisó la Auditoría Superior de la Federación en la Cuenta Pública, qué contiene cada archivo de datos de la '
     'plataforma, la guía de la ASF para que una irregularidad termine en sanción y su informe semestral de cómo van esas acciones. Cada tarjeta abre su propia página.',
     [('asf', 'informes-cuenta-publica.html', '🔎', 'Informes de la Cuenta Pública (ASF)',
       'Qué revisó la Auditoría Superior en 2024, cuánto quedó por aclarar en tu estado y cuándo sale la siguiente entrega.',
       'Qué revisó la Auditoría Superior de la Federación en la Cuenta Pública 2024, cuánto quedó por aclarar en tu estado '
       'y cuándo sale la siguiente entrega. Cada cifra, con su informe.'),
      ('diccionario', 'informes-diccionario.html', '📋', 'Diccionario de Datos',
       'Qué contiene cada archivo de datos de la plataforma, campo por campo.',
       'Qué contiene cada archivo de datos de la plataforma, columna por columna. Cada base se descarga con el botón de su renglón.'),
      # Informe especial de la ASF (pedido del autor, 27-10-2026): lo arma
      # informe_sancion.py, con el mismo texto con que contesta el bot.
      ('especial', 'informes-documentar-para-sancionar.html', '⚖️', 'Informe especial: Documentar para sancionar',
       'La guía de la ASF para que una irregularidad termine en sanción: la cadena, los cuatro elementos de la prueba y las 20 matrices.',
       None),
      # Informe semestral de la ASF (pedido del autor, 27-10-2026): lo arma
      # informe_semestral.py; el bot lo lee dentro de D.san.
      ('semestral', 'informes-semestral-asf.html', '📊', 'Informe semestral de la ASF',
       'Qué pasó con lo que observó la ASF: casos en el tribunal, denuncias penales y dinero recuperado, al 30 de septiembre de 2026.',
       None)]),
]
# Anclas viejas de descarga-los-datos.html: la pestana y cada #ficha-<id>.
DATOS_ANCLAS = dict([(d[0], d[1]) for d in DATOS_PARTES] +
                    [('ficha-' + f[0], f[1]) for d in DATOS_PARTES for f in d[6]])


def datos_paginas():
    """Portadas de Datos abiertos e Informes oficiales y una pagina por ficha."""
    paginas = []
    for id_, portada, ico, nombre, frase, entrada, fichas_ in DATOS_PARTES:
        partes = [(f[0], f[1], f[2], f[3]) for f in fichas_]
        paginas.append({
            'archivo': portada, 'menu': nombre, 'menu_archivo': 'descarga-los-datos.html',
            'padre': ('descarga-los-datos.html', 'Datos'),
            'icono': ico, 'titulo': nombre, 'lema': frase, 'entrada': entrada,
            'hash_a_pagina': dict((f[0], f[1]) for f in fichas_),
            'secciones': [{'id': 'partes', 'titulo': nombre, 'texto': '', 'sin_cab': True,
                           'tarjetas': [(f[2], f[3], f[4], f[1], None, None) for f in fichas_]}],
        })
        for fid, archivo, fico, fnombre, ffrase, fentrada in fichas_:
            if fid in ('especial', 'semestral'):
                import importlib
                isan = importlib.import_module('informe_sancion' if fid == 'especial' else 'informe_semestral')
                paginas.append({
                    'archivo': archivo, 'menu': fnombre, 'menu_archivo': 'descarga-los-datos.html',
                    'padre': ('descarga-los-datos.html', 'Datos'), 'padre2': (portada, nombre),
                    'icono': fico, 'titulo': fnombre, 'lema': nombre, 'entrada': isan.ENTRADA,
                    'estilos': ['asistente.css'],
                    'pie_extra': partes_nav(nombre, portada, ico, partes, archivo),
                    'secciones': isan.secciones(),
                })
                continue
            paginas.append({
                'archivo': archivo, 'menu': fnombre, 'menu_archivo': 'descarga-los-datos.html',
                'padre': ('descarga-los-datos.html', 'Datos'), 'padre2': (portada, nombre),
                'icono': fico, 'titulo': fnombre, 'lema': nombre, 'entrada': fentrada,
                'scripts': ['audit-database.js', 'municipios-efipem.js', 'datos.js'],
                'pie_extra': partes_nav(nombre, portada, ico, partes, archivo),
                'secciones': [{'id': fid, 'titulo': fnombre, 'texto': '', 'sin_cab': True, 'tarjetas': [],
                               'bloque': ('<div class="dt-cuerpo dt-fija" data-ficha-fija="%s">\n'
                                          '          <noscript><p>Esta página necesita JavaScript.</p></noscript>\n'
                                          '        </div>' % fid)}],
            })
    return paginas


def glos(termino, texto):
    return '<a class="glos-pagina" href="glosario.html#%s">%s</a>' % (glosario_ancla(termino), texto)


def nota_ref(ref, n, titulo):
    return '<sup class="apartado-libro-llamado"><a href="fuentes-oficiales.html#%s" title="%s">[%02d]</a></sup>' % (ref, titulo, n)


# El camino del dinero en cuatro pasos (10-10-2026): era la entrada del
# modulo «Circuito del Dinero», que se reparte en Numeros. Mismo texto y
# mismas fuentes; cada paso lleva a su capitulo.
CAMINO_NUMEROS = (
    '<section class="camino" aria-labelledby="caminoTit">\n'
    '        <h2 class="camino-tit" id="caminoTit">El camino del dinero, en cinco pasos</h2>\n'
    '        <p class="camino-txt">El dinero público recorre siempre el mismo camino. Antes de auditar una cifra hay que saber por dónde pasó.</p>\n'
    '        <ol class="camino-pasos">\n%s\n        </ol>\n      </section>') % '\n'.join(
    '          <li class="camino-paso"><span class="camino-num" aria-hidden="true">%d</span><span class="camino-ico" aria-hidden="true">%s</span>'
    '<b class="camino-que">%s</b><span class="camino-det">%s</span><a class="camino-ir" href="%s">%s ➔</a></li>' % x for x in [
        (1, '📜', 'Se autoriza cobrarlo',
         'El Congreso lo aprueba en la %s %s.' % (glos('LIF (Ley de Ingresos de la Federación)', 'Ley de Ingresos de la Federación'),
                                                 nota_ref('ref-lif2026', 10, 'Ley de Ingresos de la Federación 2026')),
         '#origen', 'Capítulo 1'),
        (2, '🏛️', 'Se decide en qué gastarlo',
         'La Cámara de Diputados aprueba el %s %s.' % (glos('PEF (Presupuesto de Egresos de la Federación)', 'Presupuesto de Egresos'),
                                                      nota_ref('ref-pef2026', 11, 'Presupuesto de Egresos de la Federación 2026')),
         '#decide', 'Capítulo 2'),
        (3, '🗺️', 'Se ejerce y se reparte',
         'El gobierno lo gasta y lo baja al territorio por dos ramos: el %s, de participaciones que los estados gastan con libertad, '
         'y el %s, de aportaciones etiquetadas para educación, salud, agua o seguridad %s.' % (
             glos('Ramo 28 (Participaciones Federales)', 'Ramo 28'), glos('Ramo 33 (Aportaciones Federales)', 'Ramo 33'),
             nota_ref('ref-lcf', 5, 'Ley de Coordinación Fiscal')),
         '#baja', 'Capítulo 4'),
        (4, '🔍', 'Se rinden cuentas',
         'Al año siguiente se entrega la %s, que revisa la %s.' % (
             glos('Cuenta Pública', 'Cuenta Pública'), glos('Auditoría Superior de la Federación (ASF)', 'Auditoría Superior de la Federación')),
         'herramienta-inspector-asf.html', 'Expedientes de casos de la ASF'),
        (5, '🧭', 'Se hace el balance',
         'El %s junta lo que entró, lo que se gastó, lo que se debe y lo que se perdió: 2024 frente a 2026 y 2027.' % (
             '<a href="estado-de-cuenta.html">Contexto dimensional</a>'),
         'estado-de-cuenta.html', 'Ver el contexto dimensional'),
    ])


# Biblioteca del Erario Publico (decision del autor, 11-10-2026). Antes
# «Diccionario del Erario Publico», en dos estantes (Biblioteca hacendaria y
# Fuentes del auditor) con sus paginas intermedias. Ahora es una sola pagina
# (diccionario.html, el archivo no cambia para no romper enlaces) con cuatro
# tarjetas y cada una abre su pagina:
#   Aprende › Biblioteca del Erario Publico › Apartado.
# Las paginas de los estantes redirigen aqui (REDIRECCIONES). Cada entrada:
# (archivo, icono, nombre, frase, descripcion).
BIB_NOMBRE = 'Biblioteca del Erario Público'
BIBLIOTECA = [
    ('glosario.html', '📖', 'Diccionario', 'Glosario de términos hacendarios',
     'Los términos del presupuesto, la deuda y la fiscalización, en lenguaje llano, con su fundamento y con buscador.'),
    ('fuentes-oficiales.html', '📑', 'Referencias', 'Compendio de fuentes oficiales',
     'El catálogo de referencias: las leyes, decretos, acuerdos, informes y bases de datos que sostienen las cifras de la plataforma, numerados y con su liga directa al DOF, Hacienda, la Auditoría Superior, el INE, Banxico, el INEGI y Transparencia Presupuestaria. Cada nota [n] de la plataforma lleva a su ficha.'),
    ('marco-legal.html', '⚖️', 'Marco Legal Hacendario', 'El texto vigente',
     'El ciclo del dinero público artículo por artículo: Constitución, Ley de Ingresos 2026, LFPRH, Coordinación Fiscal, Disciplina Financiera y Poder Judicial, con el texto vigente cotejado.'),
    ('preguntas-frecuentes.html', '💡', 'Preguntas Frecuentes', 'En casillas didácticas',
     'Cómo funciona el gasto público, la deuda, el dinero de estados y municipios, qué revisa la Auditoría Superior y cuánto cuesta el Poder Judicial. Cada respuesta con sus fuentes.'),
    # Quinta tarjeta (pedido del autor, 16-11-2026): las grandes investigaciones
    # con seguimiento. Las arma herramientas/expedientes_inv.py con la base.
    # Ronda 61 (03-12-2026): es el Centro de Investigaciones Unificado (Auditorías en imágenes, expedientes y portafolio).
    ('expedientes-investigacion.html', '🗂️', 'Centro de Investigaciones', 'Auditorías en imágenes y expedientes, con tu portafolio',
     'Cada auditoría en un solo lugar: su Auditoría en imágenes y su expediente de control interno, con su bitácora, lo que sigue y lo que falta. Los expedientes se arman solos con la base de datos, se ponen al día cada día y también se pueden pedir.'),
]
DIC_ENLACE = ('<p class="bib-sello">📚 Forma parte de la <a href="diccionario.html">%s</a>, '
              'la obra de consulta de la plataforma.</p>' % BIB_NOMBRE)


def tarjetas_biblioteca():
    return [(b[1], b[2], '<b>%s.</b> %s' % (b[3], b[4]), b[0], None, None) for b in BIBLIOTECA]


def bib_nav(actual):
    """Barra al pie de cada pagina de la Biblioteca, con sus cinco apartados."""
    return ('<nav class="bib-nav" aria-label="%s">\n'
            '        <a class="bib-nav-tit" href="diccionario.html">📚 %s</a>\n'
            '        <div class="bib-nav-fila">\n%s\n        </div>\n      </nav>' % (BIB_NOMBRE, BIB_NOMBRE, '\n'.join(
                '          <a class="bib-nav-a" href="%s"%s><span aria-hidden="true">%s</span><span>%s<small>%s</small></span></a>'
                % (b[0], ' aria-current="page"' if b[0] == actual else '', b[1], b[2], b[3]) for b in BIBLIOTECA))
            + '\n      <p class="sv-puente-bib"><span aria-hidden="true">🔎</span> ¿Lo necesitas aplicado a tu caso? '
              '<a href="biblioteca-encargo.html">Los servicios que se apoyan en esta Biblioteca</a>.</p>')


ENCICLOPEDIA = 'enciclopedia-auditavision.html'

# Las pestañas del menú (decisión del autor, 23-10-2026): eran cinco y
# quedaron tres; desde el 28-10-2026 son cuatro, con Noticias. Cada una: (archivo, nombre, páginas que la marcan como actual).
# La pestaña «Auditor Virtual» abre «Pregúntale al Auditor» (pedido del autor,
# 23-10-2026), que desde el 29-10-2026 trabaja en cuatro modos. Las páginas
# con menu_archivo 'herramientas.html' (el chat y el dictamen) marcan esta
# pestaña; herramientas.html ya solo redirige a la Enciclopedia.
AUDITOR_VIRTUAL = 'herramienta-inspector-pregunta.html'
# Las herramientas se mudaron a la Enciclopedia (decisión del autor,
# 29-10-2026): su índice es la tarjeta «Herramientas del Auditor» de Números,
# y el Auditor Virtual se volvió sus cuatro modos (asistente.MODOS).
NUMEROS_HERR = 'numeros-herramientas-del-auditor.html'
HERR_SITIO = {'menu_archivo': 'sigue-el-dinero.html', 'padre': ('sigue-el-dinero.html', 'Números'),
              'padre2': (NUMEROS_HERR, 'Herramientas del Auditor')}
# Las páginas de la Enciclopedia (Números, Datos y Aprende). Desde el
# 02-11-2026 la Enciclopedia es la cuarta tarjeta de Comunidad (pedido del
# autor), así que estas páginas marcan la pestaña Comunidad y sus migas
# empiezan «Comunidad › Enciclopedia».
ENCICLO_MARCAN = (ENCICLOPEDIA, 'sigue-el-dinero.html', 'descarga-los-datos.html', 'aprende.html')
# El menú desde el 02-11-2026 (pedido del autor): «Auditor» (antes «Auditor
# Virtual»), el Planisferio como segunda pestaña, Comunidad con la
# Enciclopedia dentro, «Noticiero» (antes «Noticias») y Servicios. Ningún
# archivo cambió de nombre.
PLANISFERIO = 'planisferio.html'
MENU = [
    # El índice general cuelga del Auditor (decisión del autor, 19-11-2026).
    # Con él, la página automatizada de tus respuestas (mis_respuestas.py, 19-11-2026).
    (AUDITOR_VIRTUAL, 'Auditor', ('herramientas.html', 'indice.html', 'mis-respuestas.html', 'mi-cuenta.html', 'recorre-auditavision.html')),
    # Servicios, segunda desde el 21-11-2026 (pedido del autor: «quedaría ya […] en
    # segunda posición después del auditor en el encabezado y planisferio»).
    ('servicios.html', 'Servicios', ('servicios.html',)),
    (PLANISFERIO, 'Planisferio', (PLANISFERIO,)),
    ('participa.html', 'Comunidad', ('participa.html',) + ENCICLO_MARCAN),
    # Pedido del autor, 28-10-2026: «darle más protagonismo a las noticias
    # relevantes… como una cuarta pestaña». Desde el 02-11-2026 se llama
    # «Noticiero»; su archivo no cambia de nombre.
    ('noticias-relevantes.html', 'Noticiero', ('noticias-relevantes.html',)),
]

# El índice de las cuatro herramientas. Desde el 29-10-2026 vive en
# Números (NUMEROS_HERR); herramientas.html redirige ahí.
HERR_INDICE = {
    'archivo': 'herramientas.html',
    # Desde el 23-10-2026 la pestaña se llama «Auditor Virtual» (decisión
    # del autor); el archivo conserva su nombre para no romper enlaces.
    'menu': 'Herramientas',
    'padre': (AUDITOR_VIRTUAL, 'Auditor'),
    'icono': '🧰',
    'titulo': 'Herramientas para seguir el dinero público',
    'lema': 'El gasto público, a la vista',
    'entrada': ('Dicho fácil: <b>de dónde sale el dinero de todos, en qué se gasta y quién revisa que se use bien.</b> '
                'Lo contamos con documentos oficiales, para que cualquier persona lo entienda y lo pueda revisar. '
                'Aquí están las cuatro herramientas del auditor: cada una abre su propia página.'),
    'nota': True,
    'guia': 'abajo',
    'secciones': [
        {
            'id': 'modulos',
            # Desde el 09-10-2026 los modulos son «herramientas» y la
            # seccion va sin titulo ni parrafo (decision del autor): las
            # tarjetas, mas grandes y con su imagen, son lo principal, y
            # cada una abre su propia pagina (HERRAMIENTAS, abajo).
            'titulo': '',
            'texto': '',
            'modulos': True,
            'tarjetas': [
                ('🏗️', 'Inversión y Megaobras', '', 'herramienta-megaobras.html', None, 'obras'),
                ('💳', 'Calculadora Cívica', '', 'herramienta-calculadora.html', None, 'calculadora'),
                ('🔍', 'Modo Inspector', '', 'herramienta-inspector.html', None, 'inspector'),
                ('🌎', 'Costo Ambiental', '', 'herramienta-ambiente.html', None, 'ambiente'),
            ],
        },
    ],
}

APARTADOS = [
    {
        # La Enciclopedia (decisión del autor, 23-10-2026): la segunda de las
        # tres pestañas junta Números, Datos y Aprende. No es la plataforma antigua
        # (enciclopedia.html, retirada el 24-10-2026): aquí solo hay tres tarjetas.
        'archivo': ENCICLOPEDIA,
        'menu': 'Enciclopedia',
        # Cuarta tarjeta de Comunidad desde el 02-11-2026 (pedido del autor).
        'menu_archivo': 'participa.html',
        'padre': ('participa.html', 'Comunidad'),
        'icono': '📚',
        'titulo': 'Enciclopedia',
        'lema': 'La obra de consulta del auditor',
        'entrada': ('Aquí está la parte de consulta de la plataforma: los números del dinero público, los datos para descargar '
                    'y lo que hace falta para leerlos. Cada tarjeta abre su propia página, y toda cifra lleva su fuente oficial.'),
        'pestanas': True,
        'pista': 'Cada tarjeta abre su propia página.',
        # Del dato al encargo (18-11-2026, pedido del autor: «todo deberá estar vinculado»).
        'pie_extra': ('<p class="sv-puente-bib"><span aria-hidden="true">🔎</span> ¿Necesitas que lo revisemos por ti? '
                      'Cada <a href="servicios-catalogo.html">servicio</a> dice en qué páginas de esta Enciclopedia y de la '
                      '<a href="biblioteca-encargo.html">Biblioteca del Erario</a> se apoya.</p>'),
        'secciones': [
            {'id': 'numeros', 'pagina': 'sigue-el-dinero.html',
             'pestana': ('💰', 'Números', 'El recorrido del dinero, del impuesto a la rendición de cuentas: abre su página')},
            {'id': 'datos', 'pagina': 'descarga-los-datos.html',
             'pestana': ('💾', 'Datos', 'El radar, las descargas, el ambiente y los Poderes: abre su página')},
            {'id': 'aprende', 'pagina': 'aprende.html',
             'pestana': ('📖', 'Aprende', 'La trivia, la Biblioteca del Erario Público y las noticias: abre su página')},
        ],
    },
    {
        'archivo': 'sigue-el-dinero.html',
        # Desde el 09-10-2026 el menu se llama «Números» (decision del autor);
        # el archivo conserva su nombre para no romper enlaces.
        # Reestructura del 10-10-2026 (pedido del autor): un solo recorrido
        # de seis pasos, que son a la vez el camino y las pestanas; arriba,
        # «El peso de 2026» (de donde viene y a donde va, numeros.js), y en
        # el paso 3 los tres presupuestos: del Estado, nacional y social.
        # La nota del libro ya no es un apartado: es una nota al pie.
        # Desde el 11-10-2026 (pedido del autor) la portada son siete
        # tarjetas, como el Radar hacendario, y cada una abre su pagina:
        # las arma numeros_preparar() con estas secciones (NUMEROS_PARTES).
        'menu': 'Números',
        'icono': '💰',
        'titulo': 'Números',
        'lema': 'Del impuesto a la rendición de cuentas',
        'entrada': ('El dinero público tiene un recorrido: se recauda, se aprueba, se gasta, baja a estados y municipios, '
                    'paga lo que se debe y, al final, alguien revisa que se haya usado bien. Empieza por el presupuesto '
                    'completo y después síguelo: cada tarjeta abre su propia página.'),
        'libro': ('Este apartado sigue el orden de <cite>Introducción al Derecho Económico</cite>, de Moisés Gómez Granillo y '
                  'Rosa María Gutiérrez Rosas (Editorial Esfinge, 1995), sobre todo sus capítulos 5 y 7. Cada paso trae una '
                  'franja <b>«Ayer y hoy»</b>: lo que explicaba el libro y cómo está hoy, con el documento oficial que lo sostiene. '
                  'Las cifras no se copian del libro: se toman de su fuente oficial vigente.'),
        # Nota de referencia (decision del autor, 09-10-2026): la obra es la
        # ficha ref-gomez-granillo-1995 del catalogo de fuentes y sus
        # conceptos llevan al glosario del auditor. Desde el 10-10-2026 va
        # al pie de la pagina (libro_pie), no como enlace bajo la entrada.
        'libro_ref': ('ref-gomez-granillo-1995', 119,
                      'Gómez Granillo, M., y Gutiérrez Rosas, R. M. (1995). <cite>Introducción al derecho económico</cite>. Editorial Esfinge.'),
        'libro_glosario': ['Rectoría Económica del Estado', 'Economía Mixta', 'Sistema Nacional de Planeación Democrática',
                           'Hacienda Pública', 'LIF (Ley de Ingresos de la Federación)', 'PEF (Presupuesto de Egresos de la Federación)',
                           'Gasto Programable vs No Programable', 'Gasto Federalizado', 'Deuda Pública y SHRFSP', 'Cuenta Pública'],
        # El bloque del paso 3 lo arma numeros_preparar() con window.AUDIT_DB
        # al generar, y tambien 'hash_a_pagina' y 'abrir_a_pagina'.
        'pestanas': True,
        'pista': 'Cada parte de Números abre su propia página. Van en el orden en que se mueve el dinero.',
        'secciones': [
            {
                'id': 'origen',
                'pestana': ('💵', '1 · Presupuesto', 'Cuánto es y de dónde sale'),
                'num': 1,
                'titulo': 'Presupuesto: cuánto dinero es y de dónde sale',
                'texto': ('Todo el dinero federal de 2026, en seis tarjetas: los tres presupuestos (del Estado, nacional y social); '
                          'cuánto es, de dónde viene y a dónde va; los 16 orígenes que autoriza la Ley de Ingresos; a qué equivale; '
                          'el camino que recorre, y lo que propone el Paquete Económico 2027. Cada tarjeta abre su propia página.'),
                # Sin franja «Ayer y hoy» ni nota del libro desde el
                # 11-10-2026 (pedido del autor): viven en el Diccionario,
                # en la pregunta frecuente de la accion financiera del
                # Estado y en la ficha [119] del compendio de fuentes.
                # Desde el 11-10-2026 (pedidos del autor) la pagina es solo
                # tarjetas, en mosaico, y cada una abre su pagina de modulo
                # (NUMEROS_MODULOS). «El peso de 2026» se fundio el mismo dia
                # en «Cuanto dinero es»: repetian el total y el reparto.
                # (icono, nombre, descripcion de la pagina, archivo, fuente,
                # rubro, descripcion breve de la tarjeta)
                'mosaico': 'np-mosaico',
                'bloque': '',
                # «Los tres presupuestos» paso de «Gasto publico» a ser la
                # primera de aqui (pedido del autor, 24-10-2026): seis tarjetas.
                'tarjetas': [
                    ('🧭', 'Los tres presupuestos', 'El gasto de 2026 leído en tres renglones, del Estado, nacional y social, más lo que ya está comprometido antes de empezar, con la operación a la vista.',
                     'numeros-gasto-tres-presupuestos.html', None, 'dinero',
                     'Del Estado, nacional y social: hacia dónde va'),
                    ('💰', 'Cuánto dinero es', 'Los $10.19 billones de 2026 de un vistazo: de dónde viene y a dónde va cada peso, en dos barras que se pueden tocar, y lo que baja al territorio.',
                     'numeros-cuanto-dinero-es.html', 'Ley de Ingresos y Presupuesto de Egresos de la Federación 2026', 'dinero',
                     'El total de 2026: de dónde viene y a dónde va'),
                    ('🧾', 'Los 16 orígenes del ingreso', 'Impuestos, cuotas, ventas de las empresas del Estado y deuda, tal como los enumera el artículo 1o. de la Ley de Ingresos 2026. Cada renglón abre su página.',
                     'numeros-los-16-origenes.html', 'Ley de Ingresos de la Federación 2026, art. 1o.', 'dinero',
                     'Renglón por renglón, cada uno con su página'),
                    ('📏', '¿A qué equivale?', 'Tres comparaciones para dimensionar las cifras, con la operación a la vista.', 'numeros-a-que-equivale.html', None, 'dinero',
                     'Tres comparaciones, con la operación a la vista'),
                    ('🏛️', 'El camino del dinero', 'Se recauda, se aprueba, se ejerce y se revisa: quién responde en cada etapa, en qué plazo y con qué ley.', 'numeros-camino-del-dinero.html', None, 'dinero',
                     'Cuatro etapas: quién responde y con qué ley'),
                    ('📈', 'Paquete Económico 2027', 'La proyección de ingresos y gasto para 2027, sus supuestos, un simulador con los coeficientes oficiales y sus puntos ciegos.', 'numeros-paquete-2027.html', None, 'dinero',
                     'Lo que viene, con su simulador y puntos ciegos'),
                ],
            },
            {
                # «Se aprueba» y «Se gasta: los tres presupuestos» se fundieron
                # en «Gasto público» (pedido del autor, 11-10-2026): primero
                # quien lo aprueba, luego en que se va.
                'id': 'gasta',
                'pestana': ('🏛️', '2 · Gasto público', 'Quién lo aprueba y en qué se va'),
                'num': 2,
                'titulo': 'Gasto público: quién lo aprueba y en qué se va',
                'texto': ('La Cámara de Diputados aprueba cada año el Presupuesto de Egresos y, con él, en qué se va cada peso. '
                          'Aquí está quién tiene la facultad de aprobarlo, parada por parada, y cómo se reparte el dinero que sostiene '
                          'al país: un simulador contable que lo parte del total a sus ocho renglones y, al final, cada desglose '
                          'en su propia página.'),
                # Su «Ayer y hoy» vive en las Preguntas frecuentes (12-10-2026).
                'bloque': '',
                # Las vistas del motor abren su pagina de modulo
                # (NUMEROS_MODULOS). Megaobras y costo ambiental se quitaron
                # (11-10-2026): son herramientas y ya viven en Herramientas;
                # el pie de la pagina (gasto_pie) lleva alla.
                'tarjetas': [
                    ('🎛️', 'Reparte tú el presupuesto', 'Ponte en el lugar de la Cámara: arranca en $0, reparte los $10.19 billones y compáralo con lo aprobado.', 'simulador-presupuesto.html', None, 'calculadora'),
                    ('⚖️', 'Lo que cuestan el Congreso y la Judicatura', 'Presupuesto 2026, gasto auditado 2024 y sueldos netos oficiales.', 'numeros-lo-que-cuestan-los-poderes.html', None, 'dinero'),
                    ('🏢', 'En qué se va: ramos y dependencias', 'Cuánto recibe cada Secretaría: de los ocho renglones del gasto a los 46 ramos y entidades del decreto, en pesos.', 'numeros-ramos-y-dependencias.html', None, 'dinero'),
                    ('🌡️', '¿Cuánto margen tiene el presupuesto?', 'Lo que ya está comprometido antes de empezar: deuda, participaciones y gastos obligatorios, en un termostato.', 'numeros-margen-del-presupuesto.html', None, 'dinero'),
                    ('🔦', 'Lo que la cifra grande no dice', 'Cinco lecturas que no aparecen en el anuncio presupuestal y que cambian el sentido del total.', 'numeros-lo-que-la-cifra-no-dice.html', None, 'inspector'),
                ],
            },
            {
                'id': 'baja',
                'pestana': ('📍', '3 · Baja al territorio', 'Estados y municipios'),
                'num': 3,
                'titulo': 'Baja al territorio: estados y municipios',
                'texto': ('El dinero federal llega a los 32 estados y a los 2,479 municipios, y ahí se suma a lo que cada uno '
                          'recauda. En tres tarjetas: el mapa de lo que recibe cada estado, el circuito de cada uno y el padrón '
                          'de sus municipios. Cada tarjeta abre su propia página.'),
                # Desde el 11-10-2026 (pedido del autor) la pagina es solo
                # tarjetas, como «Presupuesto», y cada una abre su pagina de
                # modulo (territorio_modulos.py): antes desplegaban el auditor
                # debajo. La franja «Ayer y hoy» y la nota del libro viven en
                # el Diccionario, en la pregunta frecuente del Ramo 28 y el
                # Ramo 33.
                'mosaico': 'np-mosaico',
                'bloque': '',
                'tarjetas': [
                    ('📍', 'El mapa del gasto federalizado', 'Las 32 entidades sobre el mapa, con cinco lentes: lo que reciben por los Ramos 28 y 33, por habitante, su dependencia federal, su deuda y lo que dejó por aclarar la ASF.',
                     'numeros-mapa-del-gasto-federalizado.html', 'Acuerdo de distribución de los Ramos 28 y 33 (DOF)', 'dinero',
                     'Cinco lentes y las 32, de mayor a menor'),
                    ('🗺️', 'Las 32 entidades: del peso federal al estatal', 'Los tres pisos de la hacienda, lo que baja y con qué libertad (Ramos 28, 33 y 25 y convenios) y el circuito de cada estado.',
                     'numeros-las-32-entidades.html', 'Presupuesto de Egresos 2026 e INEGI', 'dinero',
                     'Tres pisos, cuatro ramos y el circuito de cada estado'),
                    ('🏘️', 'Los 2,479 municipios: predial y transferencias', 'FORTAMUN y FISMDF, lo que la ley les garantiza sin cifra, lo que cobran por su cuenta, el punto ciego del artículo 115 y el padrón completo del INEGI, municipio por municipio.',
                     'numeros-los-municipios.html', 'INEGI, finanzas públicas municipales 2024', 'dinero',
                     'Sus fondos, su predial y el padrón completo'),
                ],
            },
            {
                # «Se paga lo que se debe» y «Se revisa» se fundieron en
                # «Cuentas claras» (pedido del autor, 11-10-2026): lo que se
                # debe, lo que se gasto de verdad y quien lo revisa.
                'id': 'cuentas',
                'pestana': ('⚖️', '4 · Cuentas claras', 'Lo que se debe y quién lo revisa'),
                'num': 4,
                'titulo': 'Cuentas claras: lo que se debe y quién lo revisa',
                'texto': ('El recorrido se cierra con dos cuentas. La primera, la deuda: lo que el país pidió prestado de 1994 a la '
                          'proyección de 2027, sexenio por sexenio; pulsa «Contabilizar» y mírala crecer. La segunda, la rendición: al '
                          'año siguiente el gobierno entrega la Cuenta Pública y la Auditoría Superior de la Federación la revisa. '
                          'Abajo, lo que se gastó de verdad, lo que quedó por aclarar y el balance de todo el recorrido.'),
                # Su «Ayer y hoy» lo cuentan sus paginas de la deuda (12-10-2026).
                'bloque': ('<div class="dt" id="deudaTiempo">\n'
                           '          <noscript><p>La línea de tiempo necesita JavaScript. La serie, con sus fuentes, está en el auditor.</p></noscript>\n'
                           '        </div>'),
                # La vista del motor abre su pagina de modulo; las que son
                # herramientas (el reloj, el inspector de la ASF) van a su
                # pagina en Herramientas, sin duplicarlas aqui.
                'tarjetas': [
                    ('📒', 'El estado de resultados del Gobierno', 'La Cuenta Pública 2024 leída como un negocio: actividades, flujos, situación financiera y gasto social.', 'numeros-estado-de-resultados.html', None, 'dinero'),
                    ('🧭', 'Contexto dimensional', 'El balance de todo el recorrido: lo que entró, lo que se gastó, lo que se debe y lo que se perdió, 2024 frente a 2026 y 2027.', 'estado-de-cuenta.html', None, 'dinero'),
                    ('🔍', 'Expedientes de casos de la ASF', 'Los casos que la Auditoría Superior dejó abiertos, lo que encontró en la Cuenta Pública 2024 sector por sector y quién más fiscaliza. Es una herramienta: abre en el Auditor Virtual.', 'herramienta-inspector-asf.html', None, 'inspector'),
                    ('⏱️', 'El reloj de la deuda', 'Lo que el país se endeuda, paga de intereses y pierde por segundo, con su contador en vivo. Es una herramienta: abre en el Auditor Virtual.', 'herramienta-calculadora-reloj.html', None, 'inspector'),
                ],
            },
        ],
    },
    {
        'archivo': 'descarga-los-datos.html',
        'menu': 'Datos',
        'icono': '💾',
        'titulo': 'Los datos: cifras de referencia y descargas',
        'lema': 'Datos abiertos con su fuente',
        'entrada': ('Todo lo que ves en el auditor sale de documentos oficiales. Aquí están las cifras de referencia '
                    'para poner el gasto en perspectiva, con su fuente, y los archivos que abren en Excel para que '
                    'hagas tus propias cuentas.'),
        # El radar y sus anclas viejas (#rc-*) llevan a su pagina.
        'hash_a_pagina': {'radar': 'radar-hacendario.html', 'rc-megaobras': 'numeros-cuanto-dinero-es.html',
                          'rc-deuda': 'numeros-cuanto-dinero-es.html', 'rc-asf': 'numeros-cuanto-dinero-es.html',
                          'rc-huachicol': 'numeros-cuanto-dinero-es.html',
                          'estado-de-cuenta': 'radar-estado-de-cuenta.html', 'ambiente': 'datos-medio-ambiente.html', **DATOS_ANCLAS},
        # Desde el 09-10-2026 las secciones son pestanas y cada ficha se
        # despliega aqui mismo, con su contenido (decision del autor):
        # datos.js las arma. Ya no abren la portada.
        'pestanas': True,
        'secciones': [
            {
                # Desde el 10-10-2026 es su propia pagina (radar()): el
                # tablero de cada administracion, con su reloj y su duelo.
                'id': 'radar',
                'pagina': 'radar-hacendario.html',
                'pestana': ('📡', 'Radar hacendario', 'Cada administración, con sus números: abre su página'),
            },
            {
                # Desde el 11-10-2026 (pedido del autor) Datos abiertos e
                # Informes oficiales abren su pagina (datos_paginas()).
                'id': 'abiertos',
                'pagina': 'datos-abiertos.html',
                'pestana': ('💾', 'Datos abiertos', 'Bases en CSV para Excel: abre su página'),
            },
            {
                'id': 'informes',
                'pagina': 'informes-oficiales.html',
                'pestana': ('📑', 'Informes oficiales', 'Cuenta Pública, diccionario e informes de la ASF: abre su página'),
            },
            {
                # Cuarta tarjeta de Datos desde el 22-10-2026 (pedido del
                # autor): la parte informativa de Costo Ambiental.
                'id': 'ambiente',
                'pagina': 'datos-medio-ambiente.html',
                'pestana': ('🌎', 'Medio ambiente', 'El daño, la basura, el dinero y las leyes: abre su página'),
            },
            {
                # Los Poderes Legislativo y Judicial (23-10-2026, pedido del
                # autor): poderes_paginas(), una pagina por grupo de temas.
                'id': 'legislativo',
                'pagina': 'datos-poder-legislativo.html',
                'pestana': ('🏛️', 'Poder Legislativo', 'Curules, sesiones, presupuesto y elecciones: abre su página'),
            },
            {
                'id': 'judicial',
                'pagina': 'datos-poder-judicial.html',
                'pestana': ('⚖️', 'Poder Judicial', 'La Corte, los circuitos, los sueldos y la elección: abre su página'),
            },
            {
                # Salud pública (27-10-2026): la auditoría de gestión del IMSS,
                # el ISSSTE y el IMSS-Bienestar (gestion_salud.py).
                'id': 'salud',
                'pagina': 'datos-salud-publica.html',
                'pestana': ('🏥', 'Salud pública', 'Lo que cuesta y lo que resuelve el IMSS, el ISSSTE y el IMSS-Bienestar: abre su página'),
            },
            {
                # Justicia ambiental (28-10-2026): la auditoría de gestión de
                # la PROFEPA (gestion_ambiental.py).
                'id': 'justicia-ambiental',
                'pagina': 'datos-justicia-ambiental.html',
                'pestana': ('🌳', 'Justicia ambiental', 'Lo que cuesta y lo que resuelve la PROFEPA: denuncias, rezago y multas: abre su página'),
            },
            {
                # Administración pública (03-11-2026, pedido del autor): los
                # tres niveles, sus funciones y sus auditorías
                # (administracion_publica.py).
                'id': 'administracion-publica',
                'pagina': 'datos-administracion-publica.html',
                'pestana': ('🏢', 'Administración pública', 'Federal, estatal y municipal: lo que hace, lo que cuesta y quién la audita: abre su página'),
            },
            {
                # El padrón del SAT (19-11-2026, pedido del autor): cuántos
                # contribuyentes, de qué tipo, en qué régimen, dónde, y las
                # donatarias y asociaciones religiosas (padron_sat.py).
                'id': 'padron-sat',
                'pagina': 'datos-padron-sat.html',
                'pestana': ('🧾', 'Padrón del SAT', 'Cuántos contribuyentes hay, en qué régimen, en qué estado, y las donatarias: abre su página'),
            },
            # El Estado de cuenta administrativo fue la cuarta tarjeta de Datos
            # del 12-10-2026 al 22-10-2026; desde entonces (pedido del autor)
            # es la quinta aplicacion de la Calculadora Civica. Su ancla vieja
            # lleva a su pagina, que no cambia de direccion.
        ],
    },
    {
        'archivo': 'aprende.html',
        'menu': 'Aprende',
        'icono': '📖',
        'titulo': 'Aprende',
        'lema': 'Biblioteca y fuentes del auditor ciudadano',
        # Las pestanas viejas de los estantes (10-10-2026) llevan a la Biblioteca.
        # Noticias relevantes es su propia pagina desde el 11-10-2026; los
        # enlaces a una columna (#col-<id>) llegan a ella con su ancla.
        'hash_a_pagina': {'biblioteca': 'diccionario.html', 'kit': 'diccionario.html',
                          'noticias': 'noticias-relevantes.html', 'col-*': 'noticias-auditavision.html',
                          'congreso': 'datos-poder-legislativo.html'},
        'entrada': ('Las palabras del presupuesto, las leyes que lo rigen y las fuentes donde se publica, '
                    'explicadas en lenguaje llano. Para leer una cifra oficial no hace falta ser especialista. '
                    'Para ponerte a prueba, una trivia con el estado de cuenta de cada presidente; y para leer con calma, columnas con datos curiosos de personajes y hechos.'),
        'scripts': ['trivia-presidentes.js'],
        # Desde el 09-10-2026 las secciones son pestanas (decision del autor):
        # su contenido solo se despliega al pulsar la pestana.
        'pestanas': True,
        'secciones': [
            {
                'id': 'trivia',
                'pestana': ('🎯', 'Trivia', 'El examen de los presidentes'),
                'titulo': '🎯 Trivia: el examen de los presidentes',
                'texto': ('Del siglo XIX, con Santa Anna, Juárez y Porfirio Díaz, al primer año de Claudia Sheinbaum: adivina, comprueba con la cifra oficial '
                          'en barras o en línea y, al final, mira el estado de cuenta de cada presidente y el reloj de su deuda. '
                          'Incluye los rubros de la gran balanza de la Enciclopedia (déficit, deuda, aduanas y rieles), verificados de nuevo contra el INEGI y Hacienda.'),
                'bloque': ('<div class="tp" id="triviaPres">\n'
                           '          <noscript><p>La trivia necesita JavaScript.</p></noscript>\n'
                           '        </div>'),
                'tarjetas': [],
            },
            {
                # Biblioteca del Erario Publico (decision del autor, 11-10-2026):
                # la pestana ya no despliega, abre la Biblioteca, con sus cuatro
                # apartados. El id sigue siendo 'diccionario' para no romper enlaces.
                'id': 'diccionario',
                'pagina': 'diccionario.html',
                'pestana': ('📚', BIB_NOMBRE, 'Diccionario, referencias, marco legal y preguntas: abre su página'),
            },
            {
                # Columnas editoriales (09-10-2026). Desde el 11-10-2026 (pedido
                # del autor) son su propia pagina: NOTICIAS.
                'id': 'noticias',
                'pagina': 'noticias-relevantes.html',
                'pestana': ('📰', 'Noticias relevantes', 'La Columna del Erario: abre su página'),
            },
            {
                # Pedido del autor, 28-10-2026: «adentrándonos a esta parte del
                # nepotismo». La pagina la escribe herramientas/nepotismo.py.
                'id': 'nepotismo',
                'pagina': 'herramienta-inspector-nepotismo.html',
                'pestana': ('👪', 'Nepotismo y cargos públicos', 'Qué parientes alcanza la ley y cómo se investiga un cargo'),
            },
            {
                # Pedido del autor, 02-11-2026: «integra nuestra base de datos
                # como metodología». La pagina la escribe metodologia_auditoria.py.
                'id': 'como-se-audita',
                'pagina': 'aprende-auditoria.html',
                'pestana': ('🧭', 'Cómo se audita', 'Control interno, riesgos, fraude, prueba y lavado, con su fuente oficial'),
            },
            {
                # Pedido del autor, 05-11-2026: «los números que hay de los
                # fraudes… sería auditor». La pagina la escribe fraude.py.
                'id': 'fraude-en-numeros',
                'pagina': 'aprende-fraude-en-numeros.html',
                'pestana': ('🚨', 'El fraude en números', 'El delito más frecuente, la cifra oculta y la lista 69-B, con su fuente oficial'),
            },
            {
                # Pedido del autor, 03-11-2026: el capítulo 6 de su libro
                # «Introducción al Derecho Económico» como metodología. La
                # pagina la escribe recursos_naturales.py.
                'id': 'recursos-naturales',
                'pagina': 'aprende-recursos-naturales.html',
                'pestana': ('🌎', 'Los recursos naturales', 'Renovables y no renovables, PEMEX y sus refinerías: qué se audita y con qué ley'),
            },
            # «El Congreso y las elecciones» fue la cuarta pestaña de Aprende la
            # mañana del 23-10-2026; esa tarde (pedido del autor) se mudó a
            # Datos, como «Poder Legislativo» (poderes_paginas()).
        ],
    },
    {
        'archivo': 'participa.html',
        # Desde el 23-10-2026 la pestaña se llama «Comunidad». Ronda 26D (26-11-2026, decisión del autor): Comunidad es
        # una red social cívica: el muro del Ágora al centro y las acciones cívicas a la derecha (agora_red()). Donaciones
        # y la Biblioteca dejaron de ser tarjetas: donaciones.html sigue viva para las ligas viejas y la Biblioteca es el
        # último destino de la barra lateral. Los archivos no cambian de nombre.
        'menu': 'Comunidad',
        'icono': '💬',
        'sin_icono_lema': True,
        'titulo': 'Ágora Cívica · Comunidad',
        'lema': 'Comunidad',
        'entrada': 'Debate lo que viste en los números, con su fuente oficial: sin correo obligatorio, sin teléfono y sin rastreo.',
        'hash_a_pagina': {'garantias': 'garantias.html', 'servicios': 'servicios.html',
                          'pase': 'donaciones.html', 'comunidad': 'comunidad.html', 'donaciones': 'donaciones.html',
                          'enciclopedia': 'planisferio.html', 'biblioteca': 'diccionario.html'},
        'secciones': [],
    },
]

# La trivia de los presidentes (Ronda 7, 22-11-2026): vivía dentro de Aprende, que quedó privada; se muda a su
# página en la dimensión financiera del Planisferio, con la misma sección y el mismo guion.
TRIVIA = {
    'archivo': 'numeros-trivia-presidentes.html', 'menu': 'El examen de los presidentes', 'icono': '🎯',
    'titulo': 'Trivia: el examen de los presidentes', 'lema': 'Juega con las cifras oficiales',
    'entrada': ('Del siglo XIX al primer año de Claudia Sheinbaum: adivina, comprueba con la cifra oficial y, al final, mira el estado '
                'de cuenta de cada presidente y el reloj de su deuda.'),
    'scripts': ['trivia-presidentes.js'], 'sin_saltos': True,
    'secciones': [dict([x for x in APARTADOS if x['archivo'] == 'aprende.html'][0]['secciones'][0], pestana=None)],
}

# Paginas de herramienta (decision del autor, 09-10-2026): cada tarjeta de
# Herramientas abre su propia pagina. El encabezado lleva la imagen y el
# proemio del modulo (PROEMIOS del motor: si cambia uno, cambia el otro) y
# cada tema es una pestana que despliega su bloque en el visor, sin salir.
# Las imagenes son ilustrativas, como en Auditoria en imagenes. La hoja
# apartados.css las pone por rubro (.herr-foto.rubro-*), porque un url()
# dentro de una variable se resolveria contra la carpeta de la hoja.
HERR_IMG = {
    # Ilustración propia desde el 27-10-2026 (antes, una foto de plataformas).
    'obras': 'assets/auditor/img/herr-megaobras-ilustracion.svg',
    # Las otras tres, también dibujos propios desde el 27-10-2026, con la
    # misma idea de la foto que sustituyen (monedas, cámaras con ojos y la
    # refinería sobre el humedal).
    'calculadora': 'assets/auditor/img/herr-calculadora-ilustracion.svg',
    # Imagen del Modo Inspector desde el 24-10-2026 (la eligió el autor); el
    # Auditor Virtual lleva su propia imagen (foto_clase 'foto-auditor').
    'inspector': 'assets/auditor/img/herr-inspector-ilustracion.svg',
    'ambiente': 'assets/auditor/img/herr-ambiente-ilustracion.svg',
}

# (archivo, rubro, icono, titulo, subtitulo, texto, modulo del motor, temas)
# Cada tema: (ancla sin «eb-», icono, nombre, frase de la pestana,
# descripcion). Un tema que es un .html es un enlace a esa pagina.
HERRAMIENTAS = [
    ('herramienta-megaobras.html', 'obras', '🏗️', 'Inversión y Megaobras',
     'Lo que se prometió, lo que se pagó y la diferencia',
     'Seguimiento a costos, sobrecostos y subsidios de las obras que definieron cada sexenio: Tren Maya, Dos Bocas, AIFA y los demás '
     'proyectos estratégicos de la nación, desde 1988 a la fecha. Cada cifra remite al documento que la sostiene.'
     ' Todo también lo preguntas en el chat del <a href="herramienta-inspector-pregunta.html">Auditor</a>: cada obra, cada presidente y las cinco aplicaciones.',
     'megaobras',
     # Desde el 21-10-2026 (pedido del autor) las cuatro aplicaciones son una
     # sola herramienta en capitulos y, el mismo dia, cuatro aplicaciones
     # nuevas: la lista vive en herramientas/mo_capitulos.py.
     mo_capitulos.temas()),
    ('herramienta-calculadora.html', 'calculadora', '💳', 'Calculadora Cívica',
     'Tu sueldo, tus impuestos y el rubro al que llegan',
     'Escribe tu sueldo y la calculadora reparte lo que pagas (ISR, IVA y predial) entre los rubros del presupuesto. Después compara tu '
     'estado y tu municipio con los 2,479 del padrón nacional.',
     'calculadora', [
         ('ccticket', '🧾', 'Tu estado de cuenta', 'Lo que pagas y a dónde va',
          'Cuatro cuentas, cada una en su página: tu ingreso, lo que te retienen, a dónde va cada peso de tu impuesto y tu estado de cuenta.'),
         ('cccompara', '⚡', 'Tú contra ellos', 'Cargo por cargo',
          'Tu ingreso neto frente al de quienes legislan, juzgan y gobiernan, y sus prestaciones de ley contra las tuyas, con el documento de cada cifra.'),
         ('ccreloj', '⏱️', 'El reloj de la deuda', 'Y de lo perdido',
          'Lo que el país se endeuda, paga de intereses y pierde por segundo, repartido entre habitantes o entre contribuyentes, con su contador en vivo.'),
         # Sexta desde el 19-11-2026 (pedido del autor: «simuladores de
         # impuestos por ganancias, adquisiciones, enajenaciones»): el ISR
         # de vender un inmueble, con la ley a la vista (cc_inmueble.py).
         ('ccinmueble', '🏠', 'Vendes una casa o un terreno', 'El ISR de la venta',
          'Cuánto ISR causa vender tu casa o un terreno: el pago provisional que calcula el notario, lo que le toca a tu estado y si tu casa habitación queda exenta, paso por paso y con su artículo.'),
         # Septima desde el mismo dia (los pendientes de esa entrega): el ISR
         # de vender acciones en bolsa y de cobrar dividendos (cc_bolsa.py).
         ('ccbolsa', '📈', 'Inviertes en la bolsa', 'El ISR de tus acciones y dividendos',
          'Cuánto ISR pagas por vender acciones en bolsa y cuánto te retienen de tus dividendos: el 10 % de cada uno, tus pérdidas de otros años y lo que llevas a tu declaración anual, paso por paso y con su artículo.'),
         # Octava desde el mismo dia (pedido del autor, con un mandamiento de
         # ejecucion de Zapopan): el predial con la Ley de Ingresos de cada
         # municipio (cc_predial.py).
         ('ccpredial', '🏡', 'Tu impuesto predial', 'Según tu municipio',
          'Cuánto predial pagas según la Ley de Ingresos de tu municipio, con sus descuentos y el pago anticipado, y cuánto costaría ponerte al corriente si debes bimestres: recargos, multa y gastos de cobranza, paso por paso y con su artículo.'),
         # Novena desde el 20-11-2026 (pedido del autor: «construye el simulador
         # laboral»): el finiquito y la liquidación con la LFT (cc_laboral.py).
         ('cclaboral', '💼', 'Tu finiquito o tu liquidación', 'Lo que te toca al salir',
          'Cuánto te toca al terminar tu trabajo: salario pendiente, vacaciones, prima vacacional y aguinaldo, y según la causa, la indemnización y la prima de antigüedad, con lo exento de ISR y la retención aproximada, renglón por renglón y con su artículo.'),
         # Décima desde el 19-12-2026 (Ronda 99L, pedido del autor, programada por Antigravity): lo que cuesta una plaza
         # formal, con las cuotas de la Ley del Seguro Social y las prestaciones de la LFT (cc_patronal.py).
         ('ccpatronal', '🏢', 'Lo que cuesta una plaza formal', 'El costo patronal real',
          'Cuánto desembolsa una empresa por una persona en nómina y cuánto recibe esa persona: cuotas al Seguro Social, INFONAVIT, aguinaldo, prima vacacional, ISR e impuesto sobre nóminas, en mes de 30 días, con sus escenarios oficiales de un clic.'),
         ('simulador-presupuesto.html', '🧮', 'Reparte el presupuesto', 'Desde cero',
          'Empieza en $0: agrega lo que entra, reparte a dónde va, carga el ejemplo oficial de 2026 o 2027, compara dos escenarios y descarga la cuenta. Tiene su propia página.'),
         # Quinta aplicacion desde el 22-10-2026 (pedido del autor): venia de
         # la pestana Datos. La direccion no cambia: va impresa en los sellos.
         ('radar-estado-de-cuenta.html', '🏛️', 'Estado de cuenta administrativo', 'Gobiernos, Congreso y Corte',
          'Elige de quién: una administración presidencial, la diputación federal, la senaduría, un congreso local o la Suprema Corte. Genera su estado de cuenta con su semáforo y descárgalo en PDF con folio y sello de verificación.'),
     ]),
    ('herramienta-inspector.html', 'inspector', '🔍', 'Modo Inspector',
     'Dónde quedó el dinero que nadie ha podido explicar',
     'Expedientes de la Auditoría Superior de la Federación (ASF), adjudicaciones directas, empresas que facturan operaciones simuladas '
     '(EFOS) y focos rojos de riesgo. Solo informes oficiales: pliegos de observaciones, montos por aclarar y contratos abiertos.'
     ' Y si un caso necesita ir más a fondo, en la aplicación de Servicios puedes pedir una investigación a la medida: cada cifra con su documento y bajo una política de independencia.'
     ' Todas también las usas desde el chat del <a href="herramienta-inspector-pregunta.html">Auditor</a>, sin salir de la plática.',

     'verificador', [
         # «Que encontro la ASF» y «Expedientes de casos» se fusionaron el
         # 21-10-2026 (pedido del autor) en una sola aplicacion, con todas las
         # autoridades que fiscalizan y su agente de busqueda (insp_asf.py).
         ('inspasf', '🏛️', 'Expedientes de casos de la ASF', 'Los expedientes oficiales',
          'Los casos por aclarar, lo que la Auditoría Superior encontró en el gasto de 2024 y 2025 y lo que publicará de 2026 y 2027, y todas las autoridades que fiscalizan, cada una con su expediente oficial.'),
         # El Radar por entidad (antes la aplicacion 2) se fusiono el
         # 21-10-2026 con la ficha estatal del Auditor de entes publicos.
         ('inspentes', '🏢', 'Auditor de entes públicos', 'Busca y verifica',
          'Elige una autoridad federal, estatal o municipal y ve su diagnóstico: si gastó lo que aprobó la Cámara, si rindió cuentas y qué quedó por aclarar. Cada estado trae su radar de la Auditoría Superior: su lugar entre los 32.'),
         ('inspnota', '📰', 'Contrasta una nota', 'Busca y verifica',
          'Pega la liga de una noticia, una revista o una publicación en redes: leemos sus cifras, las ponemos junto al documento oficial y te damos un veredicto, cifra por cifra.'),
         ('inspefos', '🧾', 'Lista negra del SAT', 'Busca y verifica',
          'Busca por RFC o por nombre en el listado del artículo 69-B del Código Fiscal: a quienes el SAT presume o declara emisores de facturas por operaciones inexistentes.'),
         # Undécima desde el 18-11-2026 (pedido del autor: «compliance de
         # prevención de lavado de dinero»): el padrón de contrapartes, una
         # ficha por RFC con todas las listas (herramientas/insp_padron.py).
         ('insppadron', '🛡️', 'Revisa a tu contraparte', 'Busca y verifica',
          'Escribe el RFC de tu cliente o tu proveedor y te decimos en una sola ficha si aparece en las listas del SAT (69, 69-B y 69-B Bis, sellos sin efectos), en el Directorio de Sancionados, en la OFAC o en la ONU, y si tiene contratos con el gobierno.'),
         # Octava desde el 05-11-2026 (encargo del autor): lee facturas CFDI
         # en el navegador y cruza al emisor con la lista 69-B
         # (herramientas/insp_factura.py).
         ('inspfactura', '📑', 'Lector de facturas CFDI', 'Busca y verifica',
          'Elige el XML de una o varias facturas: las leemos en tu navegador, sin subirlas, rehacemos su cuenta y cruzamos al emisor con la lista 69-B del SAT, separando lo que declaró la autoridad de las señales para revisar.'),
         # Novena desde el 05-11-2026 (pedido del autor): revisa un estado de
         # resultados en el navegador, en seis dimensiones (insp_resultados.py).
         ('inspresultados', '📊', 'Revisa tu estado de resultados', 'Busca y verifica',
          'Sube el estado de resultados de tu empresa: lo leemos en tu navegador, sin subirlo, y lo revisamos en seis dimensiones (cuadre, estructura, rentabilidad, tendencia a 3 y 5 años, impuestos y deuda), con señales para revisar.'),
         # Decima desde el 05-11-2026: el tablero que junta las demas, guardado
         # solo en el navegador del lector (insp_mia.py).
         ('inspmia', '📌', 'Mi Auditavisión', 'Tu tablero',
          'Tu lista de proveedores cruzada con la lista 69-B y los resúmenes que guardaste de tus facturas y tus estados de resultados, en una sola vista. Se guarda solo en tu navegador: no hay cuenta ni servidor.'),
         # Duodecima desde el 19-11-2026 (entrega 1 del servicio de gobernanza
         # documental): el calendario de conservacion (insp_conservacion.py).
         ('inspconservacion', '🗄️', '¿Hasta cuándo guardas tus papeles?', 'Gobernanza documental',
          'Facturas, contabilidad, nómina, contratos y expedientes de clientes: cuánto tiempo obliga la ley a guardar cada uno, desde cuándo se cuenta y la fecha mínima para tus papeles de un año, con su artículo.'),
         # Decimotercera desde el 19-11-2026 (entrega 2 del servicio de gobernanza
         # documental): el autodiagnostico de cumplimiento (insp_cumplimiento.py).
         ('inspcumplimiento', '✅', '¿Cumples con tus papeles?', 'Gobernanza documental',
          'Un autodiagnóstico de 25 preguntas, una por obligación de la ley (fiscal, mercantil, laboral, prevención de lavado, datos personales y archivos públicos): contesta sí, no o no sé y ve qué tienes al corriente y qué falta, con su artículo.'),
         # Decimocuarta desde el 19-11-2026 (entrega 3 del servicio de gobernanza
         # documental): la matriz de riesgos (insp_riesgos.py).
         ('inspriesgos', '📊', 'Tu matriz de riesgos documentales', 'Gobernanza documental',
          'Las 25 obligaciones del autodiagnóstico en una matriz de probabilidad por gravedad: tu respuesta dice qué tan probable es fallar, tú dices qué tan grave sería, y te queda por dónde empezar, con lo que prevé la ley.'),
         ('inspverifica', '🔏', 'Verifica un estado de cuenta', 'Busca y verifica',
          '¿Te compartieron un estado de cuenta de Auditavisión? Escribe su folio o su huella digital y comprueba, cifra por cifra, que no se alteró.'),
         # Septima desde el 28-10-2026 (pedido del autor): el nepotismo, con su
         # calculadora de parentesco (herramientas/nepotismo.py).
         ('inspnepotismo', '👪', 'Nepotismo y parentesco', 'Busca y verifica',
          'Elige un parentesco y ve qué grado es y qué ley lo alcanza: plaza, contrato o candidatura. Con el árbol de grados, cómo se investiga un cargo y por qué un apellido igual no prueba nada.'),
         # Ronda 103 (19-12-2026, encargo del autor): dos declaraciones patrimoniales públicas de un mismo cargo, comparadas
         # en el navegador, sin subir ni guardar nada (herramientas/evolucion_patrimonial.py).
         ('insppatrimonial', '📈', 'Analizador de evolución patrimonial', 'Rendición de cuentas',
          'Captura los rubros públicos de dos declaraciones patrimoniales de un mismo cargo y ve cuánto cambió el patrimonio declarado frente a los ingresos del periodo, la remuneración frente al tope del artículo 127 y dónde consultar la declaración oficial. Todo en tu navegador: nada se sube ni se guarda.'),
         # Desde el 04-11-2026 (pedido del autor; traída del PR #137 el 22-11-2026): contratos ×
         # lista 69-B × ASF, año por año (herramientas/cruce_contratos.py).
         ('inspcruce', '🔗', 'Contratos, lista 69-B y ASF', 'Año por año',
          'Cruzamos los contratos públicos con la lista negra del SAT y lo que fiscalizó la Auditoría Superior desde 2002. Separamos lo que ya declaró la autoridad de las señales que detectamos, como un contrato firmado después de que el DOF publicó a la empresa.'),
         # Ronda 56 (01-12-2026, decisión del autor): los dos simuladores pilares y el catálogo histórico de contratistas
         # son aplicaciones visibles del Modo Inspector. Cada una conserva su página y su pestaña (Planisferio y Comunidad).
         ('pld-simulador-antilavado.html', '🛡️', 'Simulador y Organigrama Antilavado (LFPIORPI)', 'Simula tu caso',
          'Los umbrales de tu actividad, el organigrama de cumplimiento de tu perfil, los escenarios con su rango de multa de ley y tu lista de blindaje con el calendario. Todo en tu navegador, sin Contraseña del SAT.'),
         ('fiscal-simulador-2027.html', '🧮', 'Simulador y Blindaje Fiscal 2027', 'Simula tu caso',
          'El decisor del RESICO, tu declaración anual con sueldo, el comparador de regímenes y tu lista de blindaje con el calendario, con las tasas y los topes de la base fiscal. Todo en tu navegador, sin Contraseña del SAT.'),
         ('contratos-publicos.html', '🏛️', 'Catálogo histórico de contratistas', 'Busca y verifica',
          'Los contratos de cada empresa con el gobierno, por año y por nivel, con su cruce con la lista 69-B, los grupos y sus filiales y las señales de fraccionamiento.'),
         # Venia de la pestana «Servicios» de Participa (pedido del autor, 11-10-2026).
         ('servicios.html', '🔎', 'Servicios de investigación', 'Investigación a la medida',
          'Cuando necesites ir más a fondo en un caso: revisión documental, expediente, seguimiento, capacitación o licencia, con la misma regla de la plataforma y su política de independencia. Tiene su propia página.'),
     ]),
    # Reestructurada el 22-10-2026 (pedido del autor): la herramienta se
    # queda con lo que el lector calcula y audita; la parte informativa
    # (la basura, el presupuesto, las leyes, la cascada del PIB...) vive en
    # Datos → Medio ambiente (herramientas/datos_ambiente.py).
    ('herramienta-ambiente.html', 'ambiente', '🌎', 'Costo Ambiental',
     'El gasto que no aparece en el recibo',
     'El deterioro del ambiente también es gasto: lo pagamos en agua, aire, suelo y basura. Aquí haces tus cuentas con cifras oficiales '
     '(INEGI, SEMARNAT, Hacienda y la Auditoría Superior): tu estado de cuenta ambiental, el reloj del daño, los simuladores del crecimiento real y de la '
     'inversión, el auditor del sector y las investigaciones de las crisis. Las cifras de referencia viven en '
     '<a href="datos-medio-ambiente.html">Datos → Medio ambiente</a>.',
     'ambiente', [
         ('amticket', '🧾', 'Tu estado de cuenta ambiental', 'Lo que ya te cargaron a tu nombre',
          'Escribe lo que ganas y ve lo que ya te cargaron a tu nombre: tu parte de la deuda, de sus intereses y del daño ambiental, con tu basura en kilos.'),
         ('amreloj', '⏱️', 'El reloj y el año', 'Un año en veinte segundos',
          'El daño ambiental que corre mientras lees y una simulación que acumula, día por día, cinco comparaciones de un año entero.'),
         ('ampib', '📈', '¿Cuánto del crecimiento es real?', 'El simulador del PIB verde',
          'Mueve el crecimiento, el costo ambiental y el desgaste de la maquinaria, y ve si la riqueza que de verdad queda crece o se encoge.'),
         ('aminversion', '🌱', 'Simulador de inversión ambiental', 'Si se invirtiera en el ambiente',
          'En cuántos años alcanzaría el gasto en proteger al costo del daño, y cuánto pesan los intereses de la deuda frente a cada órgano del sector.'),
         ('amauditor', '🔍', 'Auditor ambiental', 'Órgano por órgano',
          'Elige la SEMARNAT, la Conagua, la CONAFOR, la PROFEPA u otro órgano: lo aprobado, lo pagado, lo que se propone para 2027, lo que observó la Auditoría Superior y las preguntas que deja.'),
         # Sexta aplicacion (pedido del autor, 11-10-2026): la arma
         # herramientas/crisis_ambientales.py.
         ('herramienta-ambiente-crisis.html', '🌀', 'Crisis ambientales', 'Investigaciones',
          'Huracanes, inundaciones, crisis del agua y proyectos en litigio ambiental: cuánto cubre el fondo, cuánto se anunció, cuánto se comprobó y lo que cuesta esperar. Con Otis, Simón, el agua de Guadalajara y el gas de Guaymas.'),
     ]),
]

# Herramientas cuyos modulos son «aplicaciones» y llevan su icono grande en
# el encabezado, sobre el tono de su imagen (pedido del autor, 11-10-2026:
# Costo Ambiental, verde gris; el mismo dia, las otras tres: naranja para
# Megaobras, dorado para la Calculadora y gris para el Modo Inspector, y las
# tarjetas de la pestana Herramientas se quedan sin icono).
# (singular, plural, articulo del plural)
HERR_PALABRA = {'ambiente': ('aplicación', 'aplicaciones', 'Las'), 'inspector': ('aplicación', 'aplicaciones', 'Las'),
                'calculadora': ('aplicación', 'aplicaciones', 'Las'), 'obras': ('aplicación', 'aplicaciones', 'Las')}
# Herramientas que parten sus aplicaciones en divisiones (pedido del autor,
# 11-10-2026): el Modo Inspector tiene «Grandes investigaciones» (sus seis
# aplicaciones) y, aparte, el bot interno «Preguntale al Auditor»
# (herramientas/asistente.py).
# Desde el 24-10-2026 (decisión del autor) «Grandes investigaciones» ES el
# Modo Inspector: una sola página, herramienta-inspector.html, con las seis
# aplicaciones. La vieja página de las investigaciones redirige ahí.
HERR_DIVISION = {'inspector': ('Modo Inspector', 'Grandes investigaciones a través de ocho aplicaciones. Recórrelas en orden o entra directo a la que te interesa: cada una abre su propia página.')}
ASISTENTE = ('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor', 'Pregunta fácil, respuesta fácil',
             'El chat de Auditavisión. Pregúntale lo que quieras del dinero público, como lo dirías platicando: cuánto debe un estado, cuánto le llega a un municipio, cuánto gana un cargo o qué significa un término. Te contesta en corto y con datos oficiales, y si quieres el respaldo, te lleva a la página donde está la información y te arma el dictamen con su respaldo.')
LOGO_IMG = '<img src="assets/auditor/img/logo-auditavision.svg" alt="" width="62" height="48">'
# Desde el 11-10-2026 (pedido del autor) las dos divisiones del Modo Inspector
# son tarjetas autonomas: la pagina de la herramienta solo las presenta y cada
# una abre su propia pagina.
INVESTIGACIONES = 'herramienta-inspector-investigaciones.html'
FOTO_AUDITOR = 'assets/auditor/img/herr-auditor-foroptero.webp'
MODO_INSPECTOR = 'herramienta-inspector.html'
# El menú «Herramientas» del chat (pedido del autor, 23-10-2026), en el orden
# que pidió.
HERR_MENU = [(h[0], h[2], h[3], h[4], HERR_IMG[h[1]])
             for r in ('inspector', 'ambiente', 'calculadora', 'obras') for h in HERRAMIENTAS if h[1] == r]
HERR_ICONO_CAB = {'ambiente', 'obras', 'calculadora', 'inspector'}


def herr_palabra(rubro):
    return HERR_PALABRA.get(rubro, ('módulo', 'módulos', 'Los'))


# Modulos que no abren la portada en un marco: su pagina la arma otra funcion
# (la verificacion de estados de cuenta, en radar()).
MODULOS_PROPIOS = {'inspverifica'}
# Aplicaciones del Modo Inspector que ya no abren la portada en un marco
# (pedido del autor, 12-10-2026: «se traba y se pone a calcular»). Cada
# modulo de herramientas/ arma su pagina con construir(base, ref) y dice
# sus ESTILOS y SCRIPTS (assets/auditor/css y js).
INSP_NATIVAS = {'inspasf': 'insp_asf', 'inspentes': 'insp_entes',
                'inspnota': 'insp_nota', 'inspefos': 'insp_efos', 'insppadron': 'insp_padron', 'inspnepotismo': 'nepotismo', 'insppatrimonial': 'evolucion_patrimonial', 'inspfactura': 'insp_factura', 'inspresultados': 'insp_resultados', 'inspmia': 'insp_mia', 'inspconservacion': 'insp_conservacion', 'inspcumplimiento': 'insp_cumplimiento', 'inspriesgos': 'insp_riesgos', 'inspcruce': 'cruce_contratos',
                # Calculadora Civica (pedido del autor, 12-10-2026): sus tres
                # aplicaciones que abrian el motor en un marco.
                'ccticket': 'cc_ticket', 'cccompara': 'cc_compara', 'ccreloj': 'cc_reloj', 'ccinmueble': 'cc_inmueble', 'ccbolsa': 'cc_bolsa', 'ccpredial': 'cc_predial', 'cclaboral': 'cc_laboral', 'ccpatronal': 'cc_patronal',
                # Inversion y Megaobras (pedido del autor, 13-10-2026).
                'pulso': 'mo_pulso', 'sector': 'mo_sector', 'sexenios': 'mo_sexenios', 'cero': 'mo_cero',
                'tabla': 'mo_tabla', 'investiga': 'mo_investiga',
                # Costo Ambiental (pedido del autor, 16-10-2026).
                'amreloj': 'am_reloj', 'amticket': 'am_ticket', 'ampib': 'am_pib',
                # Las dos nuevas de la reestructura (22-10-2026); am_basura dejo
                # de ser aplicacion: sus bloques viven en Datos → Medio ambiente.
                'aminversion': 'am_inversion', 'amauditor': 'am_auditor'}


def insp_nativa(m, clave, base, ref):
    """Pone en la pagina m (de herramienta_modulo) el contenido propio de la
    aplicacion en lugar del marco con la portada."""
    nat = importlib.import_module(INSP_NATIVAS[clave])
    m['secciones'][0]['bloque'] = nat.construir(base, ref)
    m['estilos'] = list(getattr(nat, 'ESTILOS', []))
    m['scripts'] = list(getattr(nat, 'SCRIPTS', []))
    return m


def insp_subpaginas(m, clave, base, ref):
    """Paginas hijas de una aplicacion nativa (17-10-2026): si su modulo
    trae subpaginas(), cada parte sale en su propia pagina, debajo de la
    aplicacion en las migas. Hoy: las cuatro partes de El pulso del gasto y
    los nueve capitulos de Que encontro la ASF (21-10-2026; el catalogo de
    cifras oficiales es el octavo, con sus propios estilos y scripts). Si la
    subpagina trae cap_nav, su pie va de capitulo en capitulo."""
    nat = importlib.import_module(INSP_NATIVAS[clave])
    if not hasattr(nat, 'subpaginas'):
        return []
    out = []
    for k, sp in enumerate(nat.subpaginas(base, ref), 1):
        h = dict(m)
        h.update({'archivo': sp['archivo'], 'menu': sp['menu'], 'titulo': sp['titulo'], 'icono': sp['icono'],
                  'entrada': sp['entrada'], 'padre3': (m['archivo'], m['titulo']),
                  'lema': sp.get('lema') or '%s · parte %d' % (m['titulo'], k),
                  'icono_cab': sp['icono'] if m.get('icono_cab') else '',
                  'secciones': [dict(m['secciones'][0], bloque=sp['bloque'])]})
        if 'cap_nav' in sp:
            h['cap_nav'] = sp['cap_nav']
        for k2 in ('estilos', 'scripts'):
            if k2 in sp:
                h[k2] = list(sp[k2])
        out.append(h)
    return out
VERIFICA_PAGINA = 'herramienta-inspector-verifica.html'


def modulo_archivo(archivo, clave):
    """Pagina propia de un modulo: herramienta-megaobras.html + pulso ->
    herramienta-megaobras-pulso.html (sin el prefijo insp, cc o am)."""
    if clave.endswith('.html'):
        return clave
    return archivo[:-5] + '-' + re.sub(r'^(insp|cc|am)', '', clave) + '.html'


# Para buscadores y para compartir (propuesta de Astra, punto 8; entrega 5,
# 10-10-2026): cada pagina dice su direccion estable y su tarjeta social.
SITIO = 'https://auditavision.com.mx/'


def sociales(archivo, titulo, descripcion, imagen=None):
    d = esc_attr(re.sub('<[^>]+>', '', descripcion))
    filas = ['<link rel="canonical" href="%s">' % (SITIO + archivo),
             '<meta property="og:type" content="article">',
             '<meta property="og:site_name" content="Auditavisión">',
             '<meta property="og:locale" content="es_MX">',
             '<meta property="og:url" content="%s">' % (SITIO + archivo),
             '<meta property="og:title" content="%s">' % esc_attr(titulo),
             '<meta property="og:description" content="%s">' % d]
    if imagen:
        filas.append('<meta property="og:image" content="%s">' % (SITIO + imagen))
    elif archivo not in marca_google.SIN_TARJETA:
        # Ronda 69: la página sin imagen propia se comparte con la tarjeta de la marca.
        imagen = marca_google.OG
        filas += ['<meta property="og:image" content="%s">' % (SITIO + imagen),
                  '<meta property="og:image:width" content="%d">' % marca_google.OG_MEDIDA[0],
                  '<meta property="og:image:height" content="%d">' % marca_google.OG_MEDIDA[1],
                  '<meta property="og:image:alt" content="%s">' % esc_attr(marca_google.OG_ALT)]
    filas.append('<meta name="twitter:card" content="%s">' % ('summary_large_image' if imagen else 'summary'))
    return '\n'.join('  ' + f for f in filas)


def herr_otras(archivo):
    otras = '\n'.join(
        '          <a class="herr-otra herr-foto rubro-%s" href="%s">'
        '%s<span class="herr-otra-tx">%s</span></a>'
        % (o[1], o[0], '' if o[1] in HERR_ICONO_CAB else '<span class="herr-otra-ico" aria-hidden="true">%s</span>' % o[2], o[3])
        for o in HERRAMIENTAS if o[0] != archivo)
    return ('<nav class="herr-otras" aria-label="Las otras herramientas">\n'
            '        <span class="herr-otras-tit">Las otras herramientas</span>\n'
            '        <div class="herr-otras-fila">\n%s\n        </div>\n      </nav>' % otras)


def apps_rejilla(h, cifras=None):
    """Las aplicaciones de una herramienta, numeradas y en vertical, como el
    Modo Inspector (pedido del autor, 22-10-2026: «enumeradas de forma
    vertical como estaban antes»). cifras ya no se usa: se queda el
    parametro para no romper a quien lo llame."""
    archivo, rubro, icono, titulo, sub, texto, modulo, temas = h
    pasos = []
    for i, (clave, ico, nombre, frase, desc) in enumerate(temas, 1):
        pasos.append(
            '          <li><a class="herr-paso rubro-%s" href="%s">\n'
            '            <span class="herr-paso-num" aria-hidden="true">%d</span>\n'
            '            <span class="herr-paso-ico" aria-hidden="true">%s</span>\n'
            '            <span class="herr-paso-tx"><span class="herr-paso-frase">%s</span>'
            '<span class="herr-paso-nombre">%s</span><span class="herr-paso-desc">%s</span></span>\n'
            '            <span class="herr-paso-accion">Abrir ➔</span>\n'
            '          </a></li>' % (rubro, modulo_archivo(archivo, clave), i, ico, frase, nombre, desc))
    return '<ol class="herr-ruta">\n%s\n        </ol>' % '\n'.join(pasos)


def herramienta(h, n):
    """Pagina de una herramienta (10-10-2026): ya no despliega nada. Es la
    ruta de sus modulos, numerados, y cada uno abre su propia pagina
    (herramienta_modulo). Antes cada pestana abria la portada entera en un
    marco debajo de la tarjeta."""
    archivo, rubro, icono, titulo, sub, texto, modulo, temas = h
    pal = herr_palabra(rubro)
    ruta = apps_rejilla(h)
    division = HERR_DIVISION.get(rubro)
    if rubro == 'inspector':
        return herramienta_divisiones(h, n, ruta)
    return {
        'archivo': archivo,
        'menu': titulo,
        **HERR_SITIO,
        'icono': icono,
        'titulo': titulo,
        'lema': 'Herramienta %d de %d' % (n, len(HERRAMIENTAS)),
        'sin_icono_lema': rubro in HERR_ICONO_CAB,
        'icono_cab': icono if rubro in HERR_ICONO_CAB else '',
        'entrada': '<b>%s.</b> %s' % (sub, texto),
        'fondo': HERR_IMG[rubro],
        'rubro': rubro,
        # Las pestanas viejas (#pulso, #inspentes...) llevan a su pagina.
        'hash_a_pagina': dict((t[0][:-5] if t[0].endswith('.html') else t[0], modulo_archivo(archivo, t[0])) for t in temas),
        'secciones': [{
            'id': 'modulos', 'titulo': ('%s · %s %d %s' % (division[0], pal[2].lower(), len(temas), pal[1])) if division else
                                       '%s %d %s' % (pal[2], len(temas), pal[1]), 'sin_cab': False,
            'texto': division[1] if division else
                     ('Recórrelas en orden o entra directo a la que te interesa. Cada una abre su propia página.' if pal[2] == 'Las' else
                      'Recórrelos en orden o entra directo al que te interesa. Cada uno abre su propia página.'),
            'tarjetas': [], 'bloque': ruta,
        }],
        'pie_extra': herr_otras(archivo),
    }


def herramienta_divisiones(h, n, ruta):
    """Modo Inspector. Desde el 24-10-2026 (decisión del autor) es las Grandes
    investigaciones: su página muestra directo sus aplicaciones (siete desde el 28-10-2026). El chat
    ya no es su «otra división»: es la portada del Auditor Virtual."""
    archivo, rubro, icono, titulo, sub, texto, modulo, temas = h
    division = HERR_DIVISION[rubro]
    principal = {
        **HERR_SITIO,
        'fondo': HERR_IMG[rubro],
        'rubro': rubro,
        'sin_icono_lema': True,
        'archivo': archivo, 'menu': titulo, 'icono': icono, 'titulo': titulo,
        'lema': 'Grandes investigaciones · %d aplicaciones' % len(temas),
        'icono_cab': icono,
        'entrada': '<b>%s</b> %s' % (division[1].split('. ')[0] + '.', texto),
        # Las pestanas viejas (#pulso, #inspentes...) y las secciones que
        # vivian aqui (#pregunta...) llevan a su pagina.
        'hash_a_pagina': dict([(t[0][:-5] if t[0].endswith('.html') else t[0], modulo_archivo(archivo, t[0])) for t in temas] +
                              [('pregunta', ASISTENTE[0]),
                               ('inspradar', 'herramienta-inspector-entes.html?nivel=estatal&orden=radInt#ie-dir'),
                               ('expedientes', 'expedientes.html')]),
        'secciones': [{
            'id': 'apps', 'titulo': 'Las %d aplicaciones' % len(temas), 'sin_cab': False,
            'texto': 'Recórrelas en orden o entra directo a la que te interesa. Cada una abre su propia página.',
            'tarjetas': [], 'bloque': ruta,
        }],
        'pie_extra': herr_otras(archivo),
    }
    return principal


def herramienta_modulo(h, n, i, bloque=None):
    """Pagina propia de un modulo de herramienta (10-10-2026). Con bloque, la
    pagina trae su propio contenido en lugar del marco con la portada (la
    quinta aplicacion de Costo Ambiental, 11-10-2026)."""
    archivo, rubro, icono, titulo, sub, texto, modulo, temas = h
    clave, ico, nombre, frase, desc = temas[i]
    pal = herr_palabra(rubro)
    url = ir(modulo, 'eb-' + clave)
    hermanos = []
    for k, t in enumerate(temas):
        hermanos.append('          <a class="herr-mod-chip%s" href="%s"%s><span aria-hidden="true">%s</span> %d · %s</a>' % (
            ' actual' if k == i else '', modulo_archivo(archivo, t[0]), ' aria-current="page"' if k == i else '', t[1], k + 1, t[2]))
    ant = temas[i - 1] if i > 0 else None
    sig = temas[i + 1] if i + 1 < len(temas) else None
    def paso(t, k, rotulo, clase):
        if not t and rubro == 'inspector':
            return ('          <a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>'
                    % (clase, MODO_INSPECTOR, rotulo, icono, HERR_DIVISION[rubro][0]))
        if not t:
            return ('          <a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>'
                    % (clase, archivo, rotulo, icono, titulo))
        return ('          <a class="herr-mod-paso %s" href="%s"><small>%s · %s %d</small><b>%s %s</b></a>'
                % (clase, modulo_archivo(archivo, t[0]), rotulo, pal[0], k + 1, t[1], t[2]))
    navegacion = ('<nav class="herr-mod-nav" aria-label="%s %s de %s">\n'
                  '        <div class="herr-mod-pasos">\n%s\n%s\n        </div>\n'
                  '        <span class="herr-otras-tit">%s %s de %s</span>\n'
                  '        <div class="herr-mod-chips">\n%s\n        </div>\n      </nav>' % (
                      pal[2], pal[1], titulo,
                      paso(ant, i - 1, '← Anterior', 'ant') if ant else paso(None, 0, '← Volver al índice de', 'ant'),
                      paso(sig, i + 1, 'Siguiente →', 'sig') if sig else paso(None, 0, 'Terminaste · volver a', 'sig'),
                      'Todas las' if pal[2] == 'Las' else 'Todos los', pal[1], titulo, '\n'.join(hermanos)))
    carga = ('la ' if pal[2] == 'Las' else 'el ') + pal[0]
    marco = bloque or ('<div class="apartado-visor herr-modulo" style="--tarjeta: var(--rubro-%s)">\n'
             '          <div class="apartado-visor-cuerpo">\n'
             '            <p class="apartado-visor-carga" role="status">⏳ Cargando %s con sus cifras y fuentes…</p>\n'
             '            <iframe class="apartado-visor-marco" title="%s" data-modulo="%s&amp;visor=1"></iframe>\n'
             '            <noscript><p>%s necesita JavaScript. <a href="%s">Ábrelo en el auditor</a>.</p></noscript>\n'
             '          </div>\n'
             '          <div class="herr-modulo-pie"><a href="%s">⤢ Abrir en el auditor completo</a></div>\n'
             '        </div>' % (rubro, carga, esc_attr(nombre), url, 'Esta aplicación' if pal[2] == 'Las' else 'Este módulo', url, url))
    return {
        'archivo': modulo_archivo(archivo, clave),
        'menu': nombre,
        **HERR_SITIO,
        'padre3': (archivo, titulo),
        'icono': ico,
        'titulo': nombre,
        'lema': ('%s · %s %d de %d' % (titulo, pal[0], i + 1, len(temas)) if rubro in HERR_ICONO_CAB else
                 '%s %s · %s %d de %d' % (icono, titulo, pal[0], i + 1, len(temas))),
        'sin_icono_lema': True,
        'icono_cab': ico if rubro in HERR_ICONO_CAB else '',
        'entrada': '<b>%s.</b> %s' % (frase, desc),
        'fondo': HERR_IMG[rubro],
        'rubro': rubro,
        'secciones': [{
            'id': 'modulo', 'titulo': nombre, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': marco,
        }],
        'pie_extra': navegacion + '\n\n      ' + herr_otras(archivo),
    }


def inspector_portada(hp, h):
    """Ronda 87 (12-12-2026): la portada del Modo Inspector es una estación (herramientas/insp_estacion.py): sus
    herramientas por la familia de su servicio, con el filtro en 3 vías y, en cada una, su página, su portal en el
    Inspector de Servicios y la pregunta lista en el Auditor. Ya no es la lista numerada de «las N aplicaciones»."""
    import insp_estacion as ie
    import modos as _md
    hp['lema'] = 'Modo Inspector · estación de investigación'
    hp['entrada'] = '<b>%s.</b> %s' % (h[4], h[5])
    hp['secciones'][0].update({'id': 'apps', 'titulo': 'Las herramientas del Modo Inspector', 'texto': '', 'sin_cab': True,
                               'bloque': ie.construir(h, SERVICIOS, LINEAS, PERFILES, modulo_archivo,
                                                      lambda pag, nom: _md.PREGUNTA.get(pag, nom))})
    hp['estilos'] = list(ie.ESTILOS)
    hp['scripts'] = list(ie.SCRIPTS)
    return hp


def megaobras_portada(hp, base, ref):
    """Ronda 83 (11-12-2026): la portada de Inversión y Megaobras es el Observatorio, una estación en cuatro pestañas
    (herramientas/mo_observatorio.py) armada con los bloques de sus aplicaciones, que siguen vivas. Ya no es la lista
    numerada de «las 5 aplicaciones»: cada pestaña lleva a las suyas en «A fondo»."""
    import mo_observatorio as ob
    hp['titulo'] = ob.TITULO
    # Ronda 95: el encabezado es una sola frase (hasta 22 palabras) y sin pastilla de lema; la descripción larga queda para los buscadores,
    # y el botón al Auditor va en el único puente, al pie (auditor_bloque).
    hp['lema'] = ''
    hp['entrada'] = 'Lo prometido, lo pagado y la diferencia: megaobras y rescates de cada sexenio, con el documento de cada cifra.'
    hp['descripcion'] = re.sub('<[^>]+>', '', ('<b>Lo que se prometió, lo que se pagó y la diferencia.</b> Las megaobras de cada sexenio y los rescates que se volvieron '
                     'deuda, en cuatro vistas: el pulso en vivo, los sexenios, tu propia investigación y la huella ambiental. '
                     'Cada cifra remite al documento que la sostiene.'))
    hp['body_clase'] = 'est-pag'
    hp['auditor_bloque'] = True
    hp['secciones'][0].update({'id': 'observatorio', 'titulo': 'Las cuatro vistas', 'texto': '', 'sin_cab': True, 'bloque': ob.construir(base, ref)})
    hp['estilos'] = list(ob.ESTILOS)
    hp['scripts'] = list(ob.SCRIPTS)
    # Las anclas de las pestañas (#pulso, #sexenios, #simulador, #ambiental) son de esta página: no se mandan a otra.
    viejas = dict(hp.get('hash_a_pagina') or {})
    for pid, *_ in ob.PESTANAS:
        viejas.pop(pid, None)
    hp['hash_a_pagina'] = viejas
    hp['redirige'] = ob.temprano()
    return hp


def ambiente_portada(hp, base, ref):
    """Ronda 84 (12-12-2026): la portada de Costo Ambiental es el Observatorio Ambiental, una estación en cuatro pestañas
    (herramientas/am_observatorio.py) con el bloque entero de cada una de sus aplicaciones, que siguen vivas."""
    import am_observatorio as ao
    hp['titulo'] = ao.TITULO
    # Ronda 95: el encabezado es una sola frase (hasta 22 palabras) y sin pastilla de lema; la descripción larga queda para los buscadores,
    # y el botón al Auditor va en el único puente, al pie (auditor_bloque).
    hp['lema'] = ''
    hp['entrada'] = 'El daño ambiental también es gasto: míralo correr, calcula tu parte y revisa el presupuesto, las crisis y los proyectos con alerta.'
    hp['descripcion'] = re.sub('<[^>]+>', '', ('<b>El gasto que no aparece en el recibo.</b> El deterioro del ambiente también es gasto: lo pagamos en agua, aire, suelo y '
                     'basura. En cuatro vistas: el reloj del daño, tu factura ambiental, el presupuesto frente al crecimiento y las crisis, y el '
                     'auditor del sector con los proyectos en el mapa. Cada cifra remite al documento que la sostiene.'))
    hp['body_clase'] = 'est-pag'
    hp['auditor_bloque'] = True
    hp['secciones'][0].update({'id': 'observatorio', 'titulo': 'Las cuatro vistas', 'texto': '', 'sin_cab': True, 'bloque': ao.construir(base, ref)})
    hp['estilos'] = list(ao.ESTILOS)
    hp['scripts'] = list(ao.SCRIPTS)
    viejas = dict(hp.get('hash_a_pagina') or {})
    for pid, *_ in ao.PESTANAS:
        viejas.pop(pid, None)
    hp['hash_a_pagina'] = viejas
    hp['redirige'] = ao.temprano()
    return hp


def calculadora_portada(hp, base, ref):
    """Ronda 85 (12-12-2026): la portada de la Calculadora Cívica es la Estación Ciudadana y Patrimonial, una estación en
    cuatro pestañas (herramientas/cc_estacion.py) con el bloque entero de sus aplicaciones, que siguen vivas."""
    import cc_estacion as ce
    hp['titulo'] = ce.TITULO
    # Ronda 95: el encabezado es una sola frase (hasta 22 palabras) y sin pastilla de lema; la descripción larga queda para los buscadores,
    # y el botón al Auditor va en el único puente, al pie (auditor_bloque).
    hp['lema'] = ''
    hp['entrada'] = 'Calcula tus retenciones, tu predial y patrimonio; mira la deuda y el presupuesto, y lo que escribes no sale de tu navegador.'
    hp['descripcion'] = re.sub('<[^>]+>', '', ('<b>Tu dinero y el de todos, con la ley a la vista.</b> En cuatro vistas: lo que te retienen de tu sueldo y a dónde va, '
                     'tu predial y tu patrimonio, el reloj de la deuda pública y el presupuesto que repartes tú. Lo que escribes no sale de tu '
                     'navegador, y cada cifra remite al documento que la sostiene.'))
    hp['body_clase'] = 'est-pag'
    hp['auditor_bloque'] = True
    hp['secciones'][0].update({'id': 'estacion', 'titulo': 'Las cuatro vistas', 'texto': '', 'sin_cab': True,
                               'bloque': ce.construir(base, ref, simulador()['secciones'][0]['bloque'])})
    hp['estilos'] = list(ce.ESTILOS)
    hp['scripts'] = list(ce.SCRIPTS)
    viejas = dict(hp.get('hash_a_pagina') or {})
    for pid, *_ in ce.PESTANAS:
        viejas.pop(pid, None)
    hp['hash_a_pagina'] = viejas
    hp['redirige'] = ce.temprano()
    return hp


def megaobras_pulso(h, n, base, ref):
    """Las partes de «El pulso del gasto», que desde el 21-10-2026 son
    capitulos de Inversion y Megaobras: se generan con mo_pulso.subpaginas()
    sin la pagina del pulso (redirige a la portada, REDIRECCIONES), con el
    lema y el pie de capitulo."""
    tema = ('pulso', '📊', 'El pulso del gasto', 'Costo y sobrecosto', '')
    m = herramienta_modulo(h[:7] + ([tema],), n, 0)
    # Sus estilos y su codigo (mo-pulso.css y .js), como insp_nativa().
    nat = importlib.import_module(INSP_NATIVAS['pulso'])
    m['estilos'] = list(nat.ESTILOS)
    m['scripts'] = list(nat.SCRIPTS)
    out = []
    for sp in insp_subpaginas(m, 'pulso', base, ref):
        cap = mo_capitulos.CAPITULOS[mo_capitulos.numero(sp['archivo']) - 1]
        sp.update({'lema': mo_capitulos.kicker(sp['archivo']), 'padre3': None, 'titulo': cap[3], 'menu': cap[3],
                   'cap_nav': mo_capitulos.vecinos(sp['archivo'])})
        sp['secciones'] = [dict(sp['secciones'][0], titulo=cap[3])]
        out.append(sp)
    return out


def _sin_emoji(nombre):
    """El nombre de una aplicación sin el emoji con que empieza (Ronda 83)."""
    return re.sub(r'^[^\w¿¡«(]+', '', nombre)


def nav_compacta(h, i, padre=None):
    """Navegacion de una sola fila para el pie de una aplicacion (pedido del
    autor, 21-10-2026: la grande «absorbe mucha parte de la pagina»; el
    mismo dia, para todas las aplicaciones): anterior, todas las
    aplicaciones, siguiente e indice general, sin las tarjetas grandes ni
    las otras herramientas. En una subpagina (padre), el primer boton
    vuelve a su aplicacion y no hay anterior ni siguiente."""
    archivo, rubro, icono, titulo, sub, texto, modulo, temas = h
    pal = herr_palabra(rubro)
    todas = archivo
    ant = temas[i - 1] if i > 0 and not padre else None
    sig = temas[i + 1] if i + 1 < len(temas) and not padre else None
    # Los rotulos de Inversion y Megaobras (21-10-2026): «Aplicacion
    # anterior», «Las N aplicaciones», «Aplicacion siguiente».
    def boton(t, clase, rotulo):
        # Ronda 83: el nombre va sin su emoji (la navegación del pie, en tipografía limpia).
        return ('        <a class="herr-min %s" href="%s"><span>%s</span><small>%s</small></a>'
                % (clase, modulo_archivo(archivo, t[0]), rotulo, _sin_emoji(t[2])))
    filas = ['        <a class="herr-min ant" href="%s"><span>← Volver</span><small>%s</small></a>' % padre if padre else '',
             boton(ant, 'ant', '← %s anterior' % pal[0].capitalize()) if ant else '',
             '        <a class="herr-min" href="%s"><span>%s %d %s</span><small>%s</small></a>' % (
                 todas, pal[2], len(temas), pal[1],
                 HERR_DIVISION[rubro][0] if rubro == 'inspector' else titulo),
             boton(sig, 'sig', '%s siguiente →' % pal[0].capitalize()) if sig else '',
             '        <a class="herr-min" href="indice.html"><span>Índice</span><small>Todo Auditavisión</small></a>']
    return ('<nav class="herr-nav-min" aria-label="Moverte desde aquí">\n%s\n      </nav>'
            % '\n'.join(f for f in filas if f))


def nav_capitulos(padre, cap, palabra=('Capítulo', 'capítulos')):
    """Pie de un capitulo con pagina propia (pedido del autor, 21-10-2026):
    capitulo anterior, todos los capitulos (la portada de la aplicacion),
    capitulo siguiente e indice general. cap = (anterior, siguiente, total),
    cada vecino (archivo, nombre) o None."""
    ant, sig, total = cap[:3]
    if len(cap) > 3:
        palabra = cap[3]
    art = 'Las' if palabra[1].endswith(('ones', 'as')) else 'Los'
    filas = ['        <a class="herr-min ant" href="%s"><span>← %s anterior</span><small>%s</small></a>' % (ant[0], palabra[0], _sin_emoji(ant[1])) if ant else '',
             '        <a class="herr-min" href="%s"><span>%s %d %s</span><small>%s</small></a>' % (padre[0], art, total, palabra[1], padre[1]),
             '        <a class="herr-min sig" href="%s"><span>%s siguiente →</span><small>%s</small></a>' % (sig[0], palabra[0], _sin_emoji(sig[1])) if sig else '',
             '        <a class="herr-min" href="indice.html"><span>Índice</span><small>Todo Auditavisión</small></a>']
    return ('<nav class="herr-nav-min" aria-label="Moverte entre %s">\n%s\n      </nav>'
            % (palabra[1], '\n'.join(f for f in filas if f)))


# Ronda 56: las aplicaciones del Modo Inspector que viven en otra pestaña (su página no lleva «Aplicación anterior»).
INSP_AJENAS = ('pld-simulador-antilavado.html', 'fiscal-simulador-2027.html', 'contratos-publicos.html')


def nav_de_pagina(archivo, padre3=None, cap=None):
    """La fila compacta que le toca a una pagina, o None si no es una
    aplicacion de las cuatro herramientas (ni subpagina de una, ni el bot
    del Modo Inspector)."""
    if mo_capitulos.numero(archivo):
        return nav_capitulos((mo_capitulos.PORTAL, mo_capitulos.TITULO), mo_capitulos.vecinos(archivo), ('Aplicación', 'aplicaciones'))
    apps = {}
    for h in HERRAMIENTAS:
        for i, t in enumerate(h[7]):
            apps[modulo_archivo(h[0], t[0])] = (h, i)
    # Servicios es pestaña propia desde el 02-11-2026: su pie es el de sus
    # páginas, no «Aplicación anterior» del Modo Inspector (19-11-2026).
    if archivo == 'servicios.html' or archivo in INSP_AJENAS:
        return None
    if archivo in apps:
        return nav_compacta(*apps[archivo])
    if padre3 and cap:
        return nav_capitulos(padre3, cap)
    if padre3 and padre3[0] in apps:
        return nav_compacta(*apps[padre3[0]], padre=padre3)
    # El chat ya no lleva la barra «Moverte desde aquí» (Herramientas, Modo Inspector, Enciclopedia): la quitó el
    # autor en la Ronda 7 (22-11-2026). Las herramientas viven en el Planisferio y el Inspector, en Servicios.
    return None


def herramienta_asistente(bloque):
    """Pagina del bot interno del Modo Inspector (11-10-2026): no es una de
    sus aplicaciones, es la segunda division de la herramienta."""
    h = next(x for x in HERRAMIENTAS if x[1] == 'inspector')
    archivo, rubro, icono, titulo = h[:4]
    nav = ('<nav class="herr-mod-nav" aria-label="Más del Modo Inspector">\n'
           '        <div class="herr-mod-pasos">\n'
           '          <a class="herr-mod-paso ant" href="%s"><small>← Volver al índice de</small><b>%s %s</b></a>\n'
           '          <a class="herr-mod-paso sig" href="%s"><small>La otra división</small><b>%s %s</b></a>\n'
           '        </div>\n      </nav>' % (archivo, icono, titulo, MODO_INSPECTOR, icono, HERR_DIVISION[rubro][0]))
    return {
        # Es la portada de la pestaña Auditor Virtual (23-10-2026): sin padres.
        # Título «Auditor Virtual» (pedido del autor, 24-10-2026); el chat de
        # adentro conserva su nombre, «Pregúntale al Auditor».
        'archivo': ASISTENTE[0], 'menu': 'Auditor Virtual', 'menu_archivo': 'herramientas.html',
        'icono': '💬', 'titulo': 'Auditor Virtual',
        'lema': 'Pregúntale al Auditor · el chat de Auditavisión', 'sin_icono_lema': True, 'icono_cab': '💬',
        'entrada': '<b>%s.</b> %s' % (ASISTENTE[2], ASISTENTE[3]),
        'fondo': FOTO_AUDITOR, 'rubro': rubro, 'foto_clase': 'foto-auditor',
        # Ronda 21 (25-11-2026, diseño D + F del autor): barra lateral y lienzo modular (auditor_bento.py).
        'secciones': [{'id': 'chat', 'titulo': ASISTENTE[1], 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': __import__('auditor_bento').bloque(bloque, [s[0] for s in SERVICIOS], SERVICIOS, LINEAS, herr_titulos())}],
        'bento': True,
        # Ronda 26B (26-11-2026): la raíz del sitio abre aquí; el título y la descripción dicen qué es la plataforma hoy.
        'titulo_doc': 'Auditavisión · Auditor del gasto público con documentos oficiales',
        'descripcion': ('Pregúntale al Auditor del gasto público en México: revisa a tu proveedor contra la lista 69-B del SAT sin '
                        'Contraseña del SAT (Cero Contraseña), consulta el Semáforo Patrimonial Inmobiliario antes de comprar o rentar, '
                        'y genera un dictamen con sus documentos oficiales.'),
        'estilos': ['asistente.css', 'auditor-bento.css', 'fiscal-calculo.css'], 'scripts': ['auditor-bento.js', 'municipios-efipem.js', 'municipios-inversion.js', 'municipios-deuda.js', 'municipios-poblacion.js', 'municipios-fraude.js', 'asistente-base.js', 'verificador.js', 'fiscal-simulador.js', 'fiscal-calculo.js', 'asistente-charla.js', 'insp-visual.js', 'asistente.js'],
        # Ronda 23 (25-11-2026, decisión del autor): sin la franja «Volver al índice / La otra división» del Modo
        # Inspector; la barra lateral es la única navegación.
        'pie_extra': '',
    }


def herramienta_dictamen(bloque):
    """Pagina del dictamen de una respuesta del bot (pedido del autor,
    23-10-2026): la abre «Generar dictamen» con la pregunta en la direccion."""
    h = next(x for x in HERRAMIENTAS if x[1] == 'inspector')
    import asistente
    return {
        'archivo': asistente.DICTAMEN, 'menu': 'Dictamen cívico independiente', 'menu_archivo': 'herramientas.html',
        'padre': (AUDITOR_VIRTUAL, 'Auditor'),
        'icono': '🧾', 'titulo': 'Dictamen cívico independiente de Auditavisión',
        'lema': '%s · el respaldo de una respuesta' % ASISTENTE[1], 'sin_icono_lema': True, 'icono_cab': LOGO_IMG,
        'entrada': ('<b>El respaldo de una respuesta del Auditor.</b> Tu pregunta, lo que se contestó, cada cifra con su estado, '
                    'sus fuentes oficiales y el método, con folio, sello y huella digital. Se arma de nuevo con los datos de la plataforma cada vez que se abre el enlace.'),
        'fondo': FOTO_AUDITOR, 'rubro': h[1], 'foto_clase': 'foto-auditor',
        'secciones': [{'id': 'dictamen', 'titulo': 'Dictamen cívico independiente de Auditavisión', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
        'estilos': ['asistente.css'], 'scripts': ['municipios-efipem.js', 'municipios-inversion.js', 'municipios-deuda.js', 'municipios-poblacion.js', 'municipios-fraude.js', 'asistente-base.js', 'verificador.js', 'asistente-charla.js', 'insp-visual.js', 'asistente.js'],
    }


def servicios_chat(bloque, resp=False):
    """El Inspector de Servicios (21-11-2026, pedido del autor: «separar nuestro auditor y
    el chat del auditor… crear dos chats, uno reflejo del otro… aquí únicamente va a ser
    todo el modo Inspector con sus aplicaciones»). Mismo motor y misma base que el chat
    del Auditor; contesta en corto y la respuesta completa abre en su propia página."""
    import asistente
    # Ronda 25: con la población y el fraude, como el chat del Auditor y el dictamen, para que el panel diga lo mismo que el dictamen.
    # Ronda 41: el calculador fiscal del chat (FiscalSim y FiscalCalc), como en el Auditor; el dictamen no lo carga.
    scripts = ['municipios-efipem.js', 'municipios-inversion.js', 'municipios-deuda.js', 'municipios-poblacion.js', 'municipios-fraude.js', 'asistente-base.js', 'verificador.js', 'fiscal-simulador.js', 'fiscal-calculo.js', 'asistente-charla.js', 'asistente.js']
    if resp:
        # Ronda 9: el expediente visual (miniatura del mapa y gráficas en SVG) solo en la respuesta completa y el panel.
        scripts = scripts[:-1] + ['insp-visual.js', 'asistente.js']
        return {
            'archivo': asistente.SV_RESPUESTA, 'menu': 'La respuesta completa', 'menu_archivo': 'servicios.html',
            'padre': ('servicios.html', 'Servicios'), 'icono': '📄', 'titulo': 'La respuesta completa del Inspector',
            'lema': 'Servicios · el Inspector', 'sin_icono_lema': True,
            'entrada': ('<b>Todo lo que la plataforma sabe de tu pregunta, en una página.</b> La cifra y sus documentos, el expediente, los mapas y las demás '
                        'partes de la plataforma, el servicio que toca y, al final, tu dictamen. Se arma de nuevo con la base cada vez que abres el enlace.'),
            'secciones': [{'id': 'respuesta', 'titulo': 'La respuesta completa', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
            'estilos': ['asistente.css', 'servicios.css', 'fiscal-calculo.css'], 'scripts': scripts,
        }
    return {
        'archivo': asistente.SV_CHAT, 'menu': 'El Inspector', 'menu_archivo': 'servicios.html',
        'padre': ('servicios.html', 'Servicios'), 'icono': '🔍', 'titulo': 'El Inspector de Servicios',
        'lema': 'Servicios · el chat del modo Inspector', 'sin_icono_lema': True,
        'entrada': ('<b>Cuéntale tu caso.</b> Te contesta en corto, con la cifra y su documento; la respuesta completa abre en su propia página '
                    'y cierra con tu dictamen. Es el mismo Auditor, con la misma base, en su modo más completo.'),
        'secciones': [{'id': 'chat', 'titulo': 'El Inspector de Servicios', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
        'estilos': ['asistente.css', 'servicios.css', 'fiscal-calculo.css'], 'scripts': scripts,
    }


def poderes_paginas(base):
    """Los Poderes Legislativo y Judicial en la pestaña Datos (pedido del
    autor, 23-10-2026: «que esa pestaña este replicada en Datos, asi como la
    del Poder Legislativo, y que cada subpestaña se quede en su propia
    pagina»). Cada Poder tiene su portada con tarjetas y una pagina por grupo
    de temas: el mismo texto con que contesta el bot, sus tablas y sus
    fuentes. Todo sale de asistente_legislativo.py y asistente_judicial.py."""
    import asistente_legislativo as al
    import asistente_judicial as aj
    import gestion_salud as gs
    import gestion_ambiental as ga
    import administracion_publica as adm
    import padron_sat as pad
    paginas = []
    poderes = [
        (al, '🏛️', 'Curules, escaños, sesiones, el calendario del presupuesto y las elecciones de 2027',
         'Cuántas personas legisladoras hay, cómo se eligen, cuándo sesionan, qué se vota el 6 de junio de 2027 y qué cambió con las reformas recientes. '
         'Cotejado con la Constitución vigente, la LGIPE, los acuerdos del INE publicados en el Diario Oficial y el censo del INEGI. Cada tarjeta abre su propia página.',
         lambda temas: al.secciones(base['estados'], temas), 'leg-'),
        (aj, '⚖️', 'Quién juzga, cuánto cuesta, cuánto ganan, cómo decide y cuánto resuelve',
         'La estructura del Poder Judicial de la Federación tras la reforma de 2024, la Suprema Corte electa en 2025, el tabulador de sueldos, '
         'el presupuesto 2026, la elección judicial, cómo decide un juez y lo que resuelve con su dinero. Cotejado con la Constitución vigente, los acuerdos del INE, el Manual de '
         'remuneraciones y el Presupuesto de Egresos. Cada tarjeta abre su propia página.',
         lambda temas: aj.secciones(base, temas), 'jud-'),
        # Salud pública (27-10-2026, pedido del autor): la auditoría de gestión
        # del IMSS, el ISSSTE y el IMSS-Bienestar, con el mismo molde.
        (gs, '🏥', 'Lo que cuesta y lo que resuelve: consultas, cirugías, médicos y camas',
         'Cuánto gasta el sistema público de salud y lo que resuelve con ese dinero, con la Memoria Estadística del IMSS, la Cuenta Pública y la Ley General '
         'de Salud. Lo que anuncian las instituciones se coteja contra lo que registran, y lo que nadie ha publicado va con su ficha en el Registro de pendientes. '
         'Cada tarjeta abre su propia página.',
         lambda temas: gs.secciones(base, temas), gs.PRE),
        # Justicia ambiental (28-10-2026): la PROFEPA con el mismo molde.
        (ga, '🌳', 'Lo que cuesta y lo que resuelve la PROFEPA: denuncias, rezago, multas y la Fiscalía',
         'Cuánto dinero ejerce la Procuraduría Federal de Protección al Ambiente y lo que resuelve con él, con sus Informes de Actividades 2022 a 2024 y la LGEEPA. '
         'Lo que dice su informe se coteja contra sus propias tablas, y lo que no publica va con su ficha en el Registro de pendientes. '
         'Cada tarjeta abre su propia página.',
         lambda temas: ga.secciones(base, temas), ga.PRE),
        # Administración pública (03-11-2026): el Poder Ejecutivo de los tres
        # niveles, con los censos de gobierno del INEGI y la Matriz de la ASF.
        (adm, '🏢', 'Federal, estatal y municipal: lo que hace, cuánta gente, cuánto dinero, cómo contrata y quién la audita',
         'La parte del gobierno que ejecuta, en los tres niveles: cuántas instituciones y personas tiene, cuánto ejerció en 2024, qué funciones le da la ley, '
         'cuántos contratos dio sin concurso y qué le dejó por aclarar la Auditoría Superior de la Federación. Con los censos de gobierno del INEGI, la Constitución '
         'y la Matriz de Datos Básicos de la ASF. Cada tarjeta abre su propia página.',
         lambda temas: adm.secciones(base, temas), adm.PRE),
        # El padrón del SAT (19-11-2026): los datos abiertos del SAT y las donatarias.
        (pad, '🧾', 'Cuántos contribuyentes hay, de qué tipo, en qué régimen y dónde; y las donatarias autorizadas',
         'El padrón de contribuyentes del Servicio de Administración Tributaria, mes por mes desde 2010: activos, suspendidos y cancelados; '
         'personas físicas, morales y asalariados; los 26 regímenes fiscales; cada estado y cada sector. Y lo que no está en el padrón: '
         'las donatarias autorizadas, con las estadísticas del propio SAT, y las asociaciones religiosas, que registra Gobernación. Cada tarjeta abre su propia página.',
         lambda temas: pad.secciones(base, temas), pad.PRE),
    ]
    for mod, ico, lema, entrada, secc, pre in poderes:
        partes = [(x[0], x[0], x[1], x[2]) for x in mod.PAGINAS]
        paginas.append({
            'archivo': mod.PORTADA, 'menu': mod.PORTADA_TIT, 'menu_archivo': 'descarga-los-datos.html',
            'padre': ('descarga-los-datos.html', 'Datos'),
            'icono': ico, 'titulo': mod.PORTADA_TIT, 'lema': lema,
            'entrada': entrada + ' Es la misma información con que contesta <a href="%s">Pregúntale al Auditor</a>.' % ASISTENTE[0],
            # Las anclas de cada tema llevan a su pagina.
            'hash_a_pagina': {pre + k: p[0] + '#' + pre + k for p in mod.PAGINAS for k in p[5]},
            'secciones': [{'id': 'partes', 'titulo': mod.PORTADA_TIT, 'texto': '', 'sin_cab': True,
                           'tarjetas': [(x[1], x[2], x[3], x[0], None, None) for x in mod.PAGINAS]}],
        })
        for archivo, pico, titulo, frase, pentrada, temas in mod.PAGINAS:
            paginas.append({
                'archivo': archivo, 'menu': titulo, 'menu_archivo': 'descarga-los-datos.html',
                'padre': ('descarga-los-datos.html', 'Datos'), 'padre2': (mod.PORTADA, mod.PORTADA_TIT),
                'icono': pico, 'titulo': titulo, 'lema': frase, 'entrada': pentrada,
                'estilos': ['asistente.css'],
                'pie_extra': partes_nav(mod.PORTADA_TIT, mod.PORTADA, ico, partes, archivo),
                'secciones': secc(temas),
            })
    return paginas


# Diccionario del Gasto Publico (decision del autor, 09-10-2026; el 11-10-2026
# se llamo «Diccionario del Erario Publico» y despues «Biblioteca del Erario
# Publico», pedidos del autor): los
# enlaces que llevaban a la Enciclopedia (congelada) llegan aqui. Desde el
# 09-10-2026 (tarde) cada apartado tiene su pagina ligera; ya no abre la
# portada en un marco. Las anclas viejas (#glosario, #fuentes, #marco-legal,
# #preguntas) mandan a la pagina nueva (ver 'hash_a_pagina').
# Noticias relevantes (pedido del autor, 11-10-2026): la pestana de Aprende
# abre esta pagina. Columnas editoriales que reunen, verificado contra
# documentos oficiales, lo que fueron las secciones 5.2 y 5.3 de la
# Enciclopedia (personajes relevantes y datos curiosos), retiradas el
# 27-09-2026 por no citar fuentes. Las pinta assets/auditor/js/columnas.js,
# en formato de periodico: «La Columna del Erario».
# Noticias relevantes, cuarta pestaña del menú desde el 28-10-2026. El mismo
# dia, segundo pedido del autor: que todo lo de noticias viva junto y
# vinculado. Por eso la pagina es una funcion: trae dentro la aplicacion
# «Contrasta una nota» (insp_nota.construir(), la misma que sigue en
# Herramientas y en el chat, no una copia), la ruta para proponer una nota y
# el apartado de replicas y posturas (lo pinta columnas.js).
NOTICIAS_ARCHIVO = 'noticias-relevantes.html'


def noticias(base, ref):
    # Reestructurada como periodico el 28-10-2026 (pedido del autor): el
    # armazon, el metodo, la agenda y la mesa de redaccion viven en
    # herramientas/noticias.py; las notas y columnas, en columnas.js.
    # Desde el 29-10-2026 (pedido del autor: «quiero que aquí existan tres
    # tarjetas») la pestaña es un indice con tres tarjetas, cada una con su
    # pagina (nt.PARTES). Las anclas viejas (#col-<id>, #verifica, #seguir…)
    # se mandan a la pagina donde viven ahora (nt.ANCLAS).
    import insp_nota
    import noticias as nt
    indice = {
    'archivo': NOTICIAS_ARCHIVO,
    'menu': 'Noticiero',
    # Cuarta pestaña del menú desde el 28-10-2026 (pedido del autor): ya no
    # cuelga de Aprende, aunque Aprende conserva su tarjeta hacia aquí. Desde
    # el 02-11-2026 se llama «Noticiero» (pedido del autor).
    'icono': '📰',
    # Ronda 21 (Propuesta E): la cabeza es la de un diario, con doble filete.
    'titulo': 'Noticiero Auditavisión',
    'lema': 'Diario digital de investigación del dinero público',
    # Ronda 7 (22-11-2026): el portal arranca desde arriba, como periódico: cabeza corta, lo último
    # verificado y luego las tarjetas (con Garantías cívicas).
    'entrada': 'Que ninguna noticia sobre el dinero público se quede sin cotejar.',
    'cab_extra': 'nt-portal-cab',
    # Ronda 33 (27-11-2026): el cabezal del diario (línea de edición y barra de secciones), el papel en toda la página
    # (body_clase) y las tarjetas como «Secciones y archivo del diario» en cuatro columnas (en_pagina). Sin emojis: SIN_EMOJI.
    'sin_icono_lema': True, 'cab_bloque': nt.cabezal() + canal_whatsapp('av-wa-nt'), 'body_clase': 'nt-papel', 'en_pagina': nt.secciones_diario(),
    'antes': nt.portada(),
    # Tablero de tarjetas por grupo desde el 16-11-2026 (reestructura del autor):
    # cada sección tiene su tarjeta (nt.tablero()), y abajo van lo último, el
    # modo Periodista y los servicios para redacciones (nt.cierre_indice()).
    'pestanas': True,
    'pista': 'Cada tarjeta abre su sección.',
    'hash_a_pagina': nt.ANCLAS,
    'estilos': nt.ESTILOS,
    # Ronda 50: las notas publicadas desde la mesa de redacción se leen en vivo (noticiero-vivo.js).
    'scripts': ['noticiero-vivo.js', 'filtros3.js', 'alertas.js'],   # Ronda 72: el recuadro de las alertas por correo
    'secciones': [dict({'id': i, 'pagina': pag, 'pestana': pest}, **({'grupo': g} if g else {})) for g, i, pag, pest in nt.tablero()],
    'cierre': nt.cierre_indice(),
    }
    paginas = [indice]
    for arch, ico, nom, lema, entrada, _s in nt.PARTES:
        verifica = arch == nt.VERIFICA
        paginas.append({
            # Ronda 53: las páginas interiores del Noticiero van sobre el mismo papel y con el mismo cabezal de la portada.
            'body_clase': nt.PAPEL['body_clase'], 'cab_extra': nt.PAPEL['cab_extra'], 'sin_icono_lema': True, 'cab_bloque': nt.cabezal(arch),
            'archivo': arch, 'menu': nom, 'menu_archivo': NOTICIAS_ARCHIVO,
            'padre': (NOTICIAS_ARCHIVO, 'Noticiero'),
            'icono': ico, 'titulo': nom, 'lema': lema, 'entrada': entrada,
            'scripts': ['columnas.js'] + (list(insp_nota.SCRIPTS) if verifica else []) + nt.SCRIPTS,
            'estilos': ['columnas.css'] + (list(insp_nota.ESTILOS) if verifica else []) + nt.ESTILOS,
            'secciones': [{
                'id': 'diario', 'titulo': nom, 'texto': '', 'sin_cab': True, 'tarjetas': [],
                'bloque': nt.construir(base, ref, arch),
            }],
        })
    return paginas + nt.paginas_al_momento()



# Los pilares de la plataforma (decision del autor, 26-10-2026, a partir de
# un discurso en la tribuna del Congreso de Sonora: «que queden como soporte
# de nuestros pilares»). Son las reglas de AGENTS.md dichas al lector. La
# unica cifra legal (la Ley de proteccion de 2012) lleva su documento.
PILARES_LISTA = [
    ('🗞️', 'Somos el periodista virtual del gasto público',
     'El Auditor Virtual sigue el dinero público como lo haría una reportera de datos: busca en los documentos oficiales, '
     'coteja lo que circula en redes, explica en sencillo y te lleva al documento. Lo hace con una ventaja: no se le puede '
     'amenazar para que deje de buscar, y todo lo que encuentra queda a la vista de cualquiera.'),
    # Decisión del autor, 01-11-2026: «podríamos ser considerados competidores de todos estos medios informativos, pero
    # debemos ser los mejores».
    ('🏆', 'Competimos siendo el mejor auditor, no el más rápido',
     'Los medios dan la noticia; nosotros la cotejamos, la cruzamos con nuestra base y no la olvidamos. Nuestra ventaja es una base de '
     'datos que crece con cada nota, y lo «privilegiado» que encontramos es lo que ya es público pero está enterrado en documentos que '
     'casi nadie lee ni cruza: nunca una filtración ni un rumor. Por eso cada nota pasa por el '
     '<a href="noticias-seguimiento.html#puntos-ciegos">detector de puntos ciegos</a>, que busca lo que suele esconderse en las promesas, '
     'los porcentajes y los adjetivos, y cada cifra que anuncia un gobierno entra a la '
     '<a href="noticias-seguimiento.html#promesas">memoria de promesas</a>, que la sigue hasta el Presupuesto, la Cuenta Pública y la Auditoría.'),
    ('🔥', 'Que la verdad sea incómoda no la vuelve falsa',
     'Lo que tiene documento se publica, guste o no, sea del gobierno que sea. Y lo que no tiene documento no se publica como '
     'hecho, por más que convenga: se dice que no consta.'),
    ('📎', 'Evidencia con folio',
     'Cada cifra lleva su documento, su página o su folio y su enlace, para que cualquiera lo pueda obtener y comprobar. '
     'No es «porque un reportero dijo»: es porque ahí está el documento.'),
    ('⚖️', 'Contrapeso, no propaganda',
     'No protegemos a ningún gobierno ni a ningún partido. Lo que estuvo mal antes sigue estando mal ahora, con otro logo en la '
     'camiseta: las mismas reglas valen para todos los gobiernos, los de antes y los de ahora.'),
    ('📰', 'Reconocemos a quienes hacen periodismo',
     'Muchas veces nos enteramos de un caso porque una periodista o un periodista lo sacó a la luz, arriesgando su trabajo y, '
     'en México, a veces su vida. Su nota es el punto de partida: la citamos con su nombre y la cotejamos contra el documento '
     'oficial. Nunca es la fuente de una cifra, pero sin su trabajo muchas veces no sabríamos dónde buscar.'),
    ('⏳', 'Lo que falta, se señala con nombre',
     'Cuando un dato no está publicado, no lo inventamos ni lo estimamos a ojo: lo marcamos «pendiente», decimos por qué falta y '
     'quién debe publicarlo, y lo anotamos en el Registro de pendientes.'),
    # Decision del autor, 03-11-2026: «la construccion de nuestra base de datos debe convertirse en ese pilar de
    # transparencia», tras descartar la Plataforma Nacional de Transparencia como via («no podemos contar o confiar» en ella).
    ('🗃️', 'Nuestra base de datos es un pilar de transparencia',
     'No esperamos a que alguien conteste una solicitud. La respuesta a una solicitud solo la tiene quien la pidió, y desde 2025 ya no '
     'la revisa un órgano autónomo: el INAI se extinguió y su tarea pasó al propio Gobierno (<a href="%s" target="_blank" rel="noopener">'
     'Ley General de Transparencia, DOF 20-03-2025 ↗</a>). Nosotros armamos la transparencia con lo que se publica para todos: cada '
     'documento oficial que integramos guarda su huella digital (SHA-256), para comprobar que es el mismo archivo; sus totales se vuelven '
     'a sumar, y si no cuadran no se publica nada; cada cifra lleva su chip, su página y su enlace, y la base se '
     '<a href="datos-abiertos.html">descarga</a> completa. Lo que el Gobierno no publica no se consigue por debajo de la mesa: se queda en '
     'el <a href="pendientes.html">Registro de pendientes</a>, con el nombre de quien lo debe.' % 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LGTAIP.pdf'),
    ('🗺️', 'Que se entienda de un vistazo',
     'Mapas, contadores, simuladores y estados de cuenta para leer el dinero público de forma gráfica y sencilla, y siempre un '
     'camino a los canales oficiales y a descargar los datos.'),
    ('🌿', 'El ambiente también es gasto público',
     'Las grandes obras y las inversiones del gobierno federal se pagan con dinero público, y su costo ambiental también se '
     'cuenta: Costo Ambiental sigue las crisis ambientales y el presupuesto de quien las vigila.'),
    ('🔔', 'Seguimiento: el caso no se olvida',
     'Cada caso de Verificamos trae «Lo que sigue»: el voto, el informe, el contrato o la sentencia que falta. Puedes seguir un '
     'caso y la plataforma te avisa cuando lo actualizamos con un documento nuevo.'),    ('✉️', 'Quien es nombrado puede responder',
     'Nombramos a funcionarios y a empresas porque un documento oficial los nombra; a las personas privadas, no. Si te aludimos con un '
     'dato inexacto o falso, tu aclaración se publica gratis, íntegra y sin comentarios: es tu derecho de réplica, y si el error es nuestro, '
     'además lo corregimos en la fe de erratas.'),
]

LEY_PERIODISTAS = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LPPDDHP.pdf'

# Los pasos del duodecimo pilar (03-11-2026): como entra una cifra a la base. Dicen lo que ya hace el codigo
# (huellas de herramientas/*.py, cuadres que detienen la generacion, chips, pendientes.py); si eso cambia, cambia aqui.
BASE_PASOS = [
    ('📄', 'Solo lo que se publica para todos',
     'Una cifra entra solo si sale de un documento que cualquiera puede abrir: el DOF, la Cuenta Pública, la ASF, el INEGI, los informes '
     'y anuarios de cada dependencia. Una respuesta a una solicitud, una filtración o una nota de prensa no son la fuente.'),
    ('🔏', 'La huella del archivo',
     'Guardamos la huella digital (SHA-256) del archivo de donde salió la cifra. Si alguien cambia el documento, la huella deja de '
     'coincidir y se nota.'),
    ('🧮', 'Las cuentas se vuelven a hacer',
     'Copiamos las filas y volvemos a sumar: si las entidades no dan el total que publica la dependencia, la plataforma se detiene y '
     'no publica nada hasta aclararlo.'),
    ('🏷️', 'Cada cifra dice qué es',
     '«Oficial» si está tal cual en su documento; «derivado» si la calculamos, con la operación dicha; «pendiente» si no está publicado. Y '
     'siempre con su página y su enlace.'),
    ('⏳', 'Lo que falta, con nombre',
     'Si la dependencia no lo publica, no lo rellenamos: queda en el Registro de pendientes, con por qué falta, quién lo debe y dónde '
     'debería estar.'),
    ('🔄', 'Se alimenta con cada novedad',
     'Las dependencias no publican cada día, así que la base no se rehace a diario: cada fuente tiene su calendario. Las listas del SAT y '
     'las de sanciones se actualizan solas cada semana; lo demás lo detecta un vigía o se integra a mano en cuanto sale. Lo ves en '
     '<a href="base-al-dia.html">La base al día</a>.'),
    ('💾', 'Todo se descarga',
     'Las bases salen en CSV para que las revises en Excel, y el Auditor Virtual te lleva a la página y al documento de cada respuesta.'),
]

# Aviso de privacidad (paso 1.5 del plan v2, 26-10-2026). Cotejado contra la
# LFPDPPP vigente (nueva ley, DOF 20-03-2025; ultima reforma DOF 14-11-2025):
# art. 15 dice que debe contener, art. 16 como se pone a disposicion y art. 2
# fr. XV quien es la autoridad (ya no el INAI). Dice solo lo que hace hoy el
# codigo: nada sale del navegador (CANAL_COMUNIDAD vacio, sin analitica, sin
# llamadas a servidor). Cuando se conecte Supabase (docs/BASE-DE-DATOS.md),
# este aviso cambia ANTES de recabar el primer dato.
LFPDPPP = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf'
AVISO_FECHA = '19-11-2026'
# El responsable de los datos personales (LFPDPPP art. 15, fr. I) y de las
# réplicas (Ley de réplica, art. 7): lo designó el autor el 02-11-2026. Un solo
# renglón que leen las dos páginas; si cambia, cambia aquí.
RESPONSABLE = {
    'nombre': 'Inspector Meteoro',  # seudónimo que pidió el autor (02-11-2026)
    'domicilio': 'Avenida Santa Margarita 4950',
    'cp': '45136',
    'municipio': 'Zapopan',
    'entidad': 'Jalisco',
    'correo': 'uzora.productos@gmail.com',
    'telefono': '33 4048 5150',
}
def _responsable_html():
    r = RESPONSABLE
    return ('<ul class="av-responsable">\n<li><b>Nombre:</b> %s</li>\n<li><b>Domicilio:</b> %s, C.P. %s, %s, %s</li>\n'
            '<li><b>Correo:</b> <a href="mailto:%s">%s</a></li>\n<li><b>Teléfono:</b> <a href="tel:+52%s">%s</a></li>\n</ul>'
            % (r['nombre'], r['domicilio'], r['cp'], r['municipio'], r['entidad'], r['correo'], r['correo'],
               r['telefono'].replace(' ', ''), r['telefono']))
_AV_NAVEGADOR = [
    ('La plática con el Auditor', 'av-chat', 'Se guarda en la pestaña (sessionStorage) y se borra al cerrarla, o antes con «🗑️ Limpiar».'),
    ('«Lo que aún no sé»', 'auditavision.bot.sinRespuesta', 'Las preguntas que el Auditor no supo contestar, hasta 50. Solo las ves tú; si quieres, las copias y nos las mandas.'),
    ('Tu código de acceso', 'av-pase', 'Solo si canjeas un código de la versión de prueba: un número al azar que identifica a este navegador y hasta cuándo abre. En la base queda que ese número canjeó un código, cuándo, los días en que abrió la plataforma y lo que mide «Cómo medimos el uso» (abajo); nada que diga quién eres.'),
    ('La entrada de la administración', 'av-admin-hasta', 'Solo en el navegador de quien administra la plataforma, al entrar a su panel con sus dos factores: hasta cuándo (12 horas) se abren aquí las páginas sin pedir el código. Es una fecha y nada más; «Salir» la borra.'),
    ('Tu visita', 'av-sesion', 'Un número al azar que dura lo que la pestaña abierta, para contar visitas sin saber de quién son. Se borra al cerrarla.'),
    ('No medir este navegador', 'av-sin-medir', 'Solo si apagas la medición de uso (abajo): recuerda que no quieres que se mida.'),
    ('Tus respuestas', 'av-caso', 'Lo que le preguntaste al Auditor, hasta 60: la pregunta, la fecha, el modo, la respuesta en corto, su página y los servicios que vienen al caso, para armar «Tus respuestas» (mis-respuestas.html). Nunca sale del navegador; la borras ahí mismo, o una por una.'),
    ('Tus dictámenes de cada expediente', 'av-dics', 'La pregunta, el folio y el enlace de los dictámenes que generas y tocan una investigación, hasta 60, para listarlos en su expediente. Los borras ahí mismo.'),
    ('Tu billetera de tokens', 'av-tokens', 'Tu saldo de tokens (empieza con los gratis del mes y, si tienes menos, vuelve a esa cantidad cada mes), el mes de la última renovación, los últimos 30 movimientos (cuánto y por qué acción), las huellas de lo que ya pagaste (un número sacado de la pregunta o del enlace, para no cobrarte dos veces lo mismo: nunca la pregunta escrita), los números de los códigos de recarga que canjeaste y, si uno te dio tokens ilimitados, hasta cuándo. Es una medida de uso, no dinero; sin cuenta nunca sale del navegador y se borra con los datos del sitio (con ello vuelves a la bienvenida, y lo que ya canjeaste no se vuelve a sumar). Si inicias sesión con tu correo, el saldo que vale es el de tu cuenta y aquí solo queda su reflejo.'),
] + list(__import__('cuenta').NAVEGADOR) + [
    ('Tu portafolio de investigaciones', 'av-portafolio', 'Las revisiones que guardas en el Inspector de Servicios o bajo cada respuesta del Auditor, y las Auditorías en imágenes y los expedientes que guardas, hasta 60: el servicio, la pregunta, el modo del Auditor en que se hizo, la fecha, su título, el enlace de su dictamen y, de una investigación, su dirección, para reabrirlas desde el Auditor, Servicios o el Centro de Investigaciones. Nunca guarda la respuesta. Nunca sale del navegador; las borras ahí mismo, una por una o todas.'),
    ('«Volver al Auditor»', 'av-volver y av-volver-oculto', 'Viven en la pestaña (sessionStorage): si llegaste desde una respuesta del Auditor y si ocultaste su botón flotante. Son un «1» y se borran al cerrarla.'),
    ('La barra lateral, abierta o compacta', 'av-lado-abierto', 'Solo si usas el botón que contrae o expande la barra lateral en una computadora, fuera del Auditor (que abre siempre con la barra compacta): recuerda cómo la dejaste. Es un «1» (abierta) o un «0» (compacta) y nada más.'),
    ('El recorrido del Auditor', 'av-tour-visto', 'Solo si abres «Cómo funciona (3 pasos)» en el Auditor: recuerda que ya lo viste. Es un «1» y nada más.'),
    ('Mi Auditavisión', 'av-mia', 'Los RFC de tus proveedores, el resumen de las revisiones que guardas y, para el aviso del Vigía de proveedores, la situación en la lista 69-B que viste de cada uno y el corte del SAT de tu última visita. Nunca sale del navegador; lo borras con «🗑️ Borrar todo mi tablero».'),
    ('El seguimiento de tus hallazgos', 'av-hallazgos', 'Las señales que guardas desde el Lector de facturas o que anotas a mano en Mi Auditavisión, hasta 200: su título, su detalle, el RFC (tapado si es de una persona física), los folios fiscales, y el estado que tú le pones (por revisar, aclarado o descartado) con su fecha y tu nota. Nunca guarda el XML. Nunca sale del navegador; lo borras ahí mismo, uno por uno o todo.'),
    ('Las columnas que sigues', 'av-sigo', 'Cuáles casos de Verificamos sigues y qué versión viste, para avisarte cuando cambian.'),
    ('Ágora cívica', 'auditavision_agora_perfil, auditavision_agora_enviados y otras', 'El seudónimo, el lugar, la línea y el color que elijas (<code>auditavision_agora_perfil</code>); lo que enviaste a revisión, con su texto y en qué va, para «Mis publicaciones» (<code>auditavision_agora_enviados</code>, hasta 80); cuáles hilos respaldaste (<code>auditavision_agora_respaldos</code>); un identificador al azar para no contar dos veces tu respaldo o tu reporte (<code>auditavision_agora_sesion</code>); la última copia del muro, por si no hay conexión (<code>auditavision_agora_muro</code>), y los borradores de la versión de prueba, que nunca salieron de tu navegador (<code>auditavision_foro_debates</code>). Lo que envías a revisión sí llega a nuestra base: abajo, en «El Ágora».'),
    ('Preferencias de las herramientas', 'av-am-reloj, crReloj y otras', 'Cómo dejaste un reloj, una unidad o un filtro.'),
    ('Tu lista de blindaje antilavado', 'av-pld-blindaje', 'Cuáles puntos de la lista del Simulador y Proyector de Cumplimiento Antilavado marcaste como resueltos. Nunca guarda montos, tu perfil ni datos tuyos o de tus clientes: lo que escribes en el simulador se calcula en tu navegador y no se guarda. Se borra con el botón de esa lista.'),
    ('Tu lista de blindaje fiscal', 'av-fiscal-blindaje', 'Cuáles puntos de la lista del Simulador y Blindaje Fiscal 2027 marcaste como resueltos. Nunca guarda tus ingresos, tus gastos ni ningún monto: lo que escribes en el simulador no se guarda en ningún lado. La borras ahí mismo, con su botón.'),
]
AVISO = {
    'archivo': 'aviso-de-privacidad.html',
    'menu': 'Aviso de privacidad',
    'menu_archivo': AUDITOR_VIRTUAL,
    'padre': (AUDITOR_VIRTUAL, 'Auditor'),
    'icono': '🔒',
    'titulo': 'Aviso de privacidad',
    'lema': 'Qué sabemos de ti: hoy, nada',
    'entrada': ('Auditavisión no te pide cuenta, ni nombre, ni correo para usar la plataforma, y hoy ningún dato tuyo sale de tu navegador. '
                'Aquí te lo explicamos con el orden que pide la ley (<a href="%s" target="_blank" rel="noopener">Ley Federal de Protección '
                'de Datos Personales en Posesión de los Particulares, DOF 20-03-2025, art. 15 ↗</a>) %s. Vigente desde el %s.'
                % (LFPDPPP, '<span class="est-chip est-oficial">oficial</span>', AVISO_FECHA)),
    'secciones': [
        {'id': 'responsable', 'titulo': 'Quién es responsable', 'texto': 'Artículo 15, fracción I.', 'tarjetas': [],
         'bloque': ('<p>Auditavisión es un proyecto cívico independiente, publicado en GitHub Pages. La persona responsable de tus datos '
                    'personales, y a quien te diriges para cualquier asunto de este aviso, es:</p>\n' + _responsable_html())},
        {'id': 'datos', 'titulo': 'Qué datos tratamos', 'texto': 'Artículo 15, fracciones II y III.', 'tarjetas': [],
         'bloque': ('<p><b>Ninguno en un servidor nuestro.</b> No hay registro, ni cuentas, ni herramientas de analítica de terceros, ni cookies propias. '
                    'Los formularios (algo raro con el dinero público, un dato mal, un tema para investigar) arman el texto en tu pantalla '
                    'para que tú lo copies o lo descargues: no se envían solos.</p>\n'
                    '<p>Lo que sí se guarda <b>en tu propio navegador</b>, para que la plataforma recuerde lo que hiciste, es esto. '
                    'Salvo donde se dice, nunca nos llega, y lo borras al borrar los datos del sitio en tu navegador:</p>\n'
                    '<ul>\n%s\n</ul>') % '\n'.join('<li><b>%s</b> (<code>%s</code>): %s</li>' % x for x in _AV_NAVEGADOR)},
        {'id': 'codigos', 'titulo': 'Si pides o canjeas un código de acceso', 'texto': 'La plataforma abre sin código desde el 25-11-2026; el código sigue para ingresar y para pedir los Servicios.', 'tarjetas': [],
         'bloque': ('<p><b>Al canjear un código</b> no te pedimos nada tuyo: en la base de datos queda que un código se canjeó, cuándo, y un número '
                    'al azar que identifica a tu navegador (<code>av-pase</code>). Sirve para saber hasta cuándo tienes acceso. '
                    'También anotamos <b>la fecha de cada día en que abres la plataforma</b> (solo el día: ni la hora ni las páginas), para que la '
                    'administración sepa cuánto se usa cada código; esas fechas se borran solas a los 12 meses. Si tu código te llegó porque lo '
                    'pediste con tu correo, la administración ve ese uso junto a tu solicitud.</p>\n'
                    '<p><b>Al pedir un código</b> («¿No tienes código? Obtén uno») guardamos tu correo y, si los escribes, tu nombre y a qué te dedicas, '
                    'además de una huella cifrada de tu conexión (no tu dirección IP) para frenar el spam. <b>Para qué:</b> solo para mandarte tu código '
                    'y, si lo pides otra vez, saber que ya lo tenías. No lo usamos para publicidad ni lo compartimos. <b>Cuánto tiempo:</b> la solicitud '
                    'se borra sola 12 meses después de atendida. Para pedir que la borremos antes, responde al correo con el que te mandamos tu código.</p>')},
        {'id': 'ia', 'titulo': 'Si le pides algo a la inteligencia artificial', 'texto': 'La IA del Auditor, a pedido (02-11-2026; desde el 28-11-2026 busca ella misma en lo publicado; desde el 02-12-2026 lee también la base antilavado y sabe en qué modo del chat estás; desde el 13-12-2026 recomienda la página de la plataforma que te sirve).', 'tarjetas': [],
         'bloque': ('<p>El Auditor contesta con su base sin ninguna IA. Solo si pulsas <b>«Buscar y redactar con el Auditor IA»</b> '
                    '(antes, «Redáctalo con las fichas»), tu pregunta se manda a <b>Anthropic</b> (el modelo Claude, en Estados Unidos), que '
                    'busca en las fichas, en la base fiscal y en la base antilavado (la de la LFPIORPI) ya publicadas de la plataforma y redacta la respuesta solo con lo que encuentra. '
                    'Junto con tu pregunta va <b>el modo del chat en que estás</b> (Inspector, Ciudadano, Periodista o Ambientalista): es una sola palabra, no dice nada de ti, '
                    'y solo sirve para elegir el enfoque de la redacción (más técnico o más llano); no cambia los datos ni las reglas, y no lo guardamos. '
                    'Para cerrar, la IA puede <b>recomendar una página de la plataforma</b> (una Herramienta, un portal o una Auditoría en imágenes con su expediente): '
                    'la elige de un catálogo que arma la propia plataforma, la liga la pone nuestra base y no la IA, y para eso no viaja ni se guarda ningún dato tuyo de más. '
                    '<b>Antes de salir de tu navegador</b>, a tu pregunta se le quitan el RFC, la CURP, los correos y los teléfonos; y si pedía una '
                    'cuenta con tus montos, también los montos. Nuestra base lo vuelve a hacer antes de llamar a la IA. Las cifras de una pregunta '
                    'que no es una cuenta («¿es cierto que el tope es de…?») sí viajan, porque sin ellas no se entiende.</p>\n'
                    '<p>Guardamos en nuestra base la pregunta <b>ya sin esos datos y sin montos</b>, qué fichas y qué datos fiscales o antilavado leyó la IA, '
                    'qué herramientas de búsqueda usó (solo su nombre), lo que contestó y una huella cifrada de tu conexión (no tu dirección IP), '
                    'para auditar a la IA y frenar el abuso; <b>nada de tu nombre ni tu correo</b>. Se borra solo a los <b>12 meses</b>. '
                    'El anonimizador no reconoce nombres de personas ni domicilios: por eso, <b>no escribas datos personales en tu pregunta</b>.</p>\n'
                    '<p>Si pulsas <b>«Buscar ahora»</b> con el nombre de una persona de la vida pública, ese nombre se manda a Anthropic '
                    'para buscarlo en sitios oficiales y de prensa. Los enlaces que encuentre quedan públicos, con su fecha (así cualquiera '
                    'puede ver qué se encontró), y se reusan un día para no repetir la búsqueda. De quien busca no se guarda nada.</p>\n'
                    '<p>La <b>mesa de redacción del Noticiero</b> usa la misma IA sin ningún dato tuyo: le manda el titular, la fecha y un extracto corto '
                    'que un medio ya publicó en su feed RSS (o la afirmación que la administración quiere cotejar), para armar el borrador de una nota de '
                    'verificación con lo que hay en nuestra base. Ese borrador lo revisa una persona de la administración antes de publicarse.</p>')},
        {'id': 'buzon', 'titulo': 'Las cuentas del Auditor y el buzón de aprendizaje', 'texto': 'Tus montos se quedan en tu navegador; mandar una duda es voluntario (28-11-2026).', 'tarjetas': [],
         'bloque': ('<p><b>Las cuentas fiscales se hacen en tu navegador.</b> Cuando le escribes al Auditor una pregunta con montos («¿cuánto pago si cobro tanto al mes?»), '
                    'la cuenta se hace en tu propia pantalla: <b>tus ingresos, tus gastos y tus montos no se envían a ningún servidor</b>. Por eso esa respuesta no ofrece dictamen, '
                    'cuyo enlace llevaría tu pregunta en la dirección. Si esa pregunta se anota en «Lo que aún no sé» o la marcas con «No era lo que buscaba», sale ya sin montos ni datos personales. '
                    'La plática sí queda, como siempre, en tu navegador, hasta que cierras la pestaña o la limpias.</p>\n'
                    '<p><b>El buzón de aprendizaje es voluntario.</b> Bajo cada respuesta está el botón «¿No resolvió tu duda? Envíala para investigar». Nada sale si no lo pulsas y luego confirmas con «Enviar al buzón». '
                    'Antes de enviar, tu navegador cambia lo que parezca un RFC, una CURP, un correo o un teléfono por su marca, y cada monto por <code>[MONTO]</code>, y te enseña el texto exacto que saldría. '
                    '<b>Ese filtro es automático y no reconoce nombres de personas ni domicilios: revisa el texto y no los escribas.</b></p>\n'
                    '<p><b>Qué se guarda</b> en nuestra base (Supabase): la pregunta ya anonimizada, el modo del chat, si había quedado sin respuesta, cuántas veces ha llegado esa misma duda y la versión del sitio. '
                    '<b>No se guarda tu nombre, tu correo ni la huella de tu conexión junto a la pregunta</b>; una huella cifrada de la conexión (no tu dirección IP) se usa solo para limitar los envíos por hora. '
                    'La función vuelve a pasar el filtro y la base rechaza lo que todavía traiga un correo o un monto. <b>Para qué:</b> para saber qué le falta a la base y cotejarlo contra su documento oficial. '
                    '<b>Quién lo ve:</b> solo la administración, con sesión de dos factores. Como no sabemos quién la mandó, no se le contesta a nadie en lo individual. '
                    '<b>Cuánto tiempo:</b> mientras sirva para mejorar la base; lo que la administración descarta se borra solo a los 12 meses.</p>')},
        {'id': 'agora', 'titulo': 'El Ágora: qué se guarda y cómo pedir el retiro', 'texto': 'El muro es público y compartido; lo que envías se revisa antes de publicarse (04-12-2026).', 'tarjetas': [],
         'bloque': ('<p><b>El Ágora es un muro público.</b> Lo que envías desde <a href="agora.html">el Ágora</a> o desde Comunidad (un hilo o una réplica) llega a nuestra base (Supabase) y entra a una cola de <b>moderación previa</b>: '
                    'una persona de la administración, con sesión de dos factores, lo lee antes de que aparezca. Cuando se aprueba, <b>lo puede leer cualquiera</b>. Nada de un tercero aparece en el muro sin esa revisión.</p>\n'
                    '<p><b>Qué se guarda de una publicación:</b> el seudónimo con el que firmas y el color de tu avatar, su etiqueta, su tema, tu tesis, tu argumento, el enlace de tu fuente si pusiste uno, las fechas y su estado (en revisión, publicada, rechazada u oculta). '
                    '<b>No se guarda tu nombre, tu correo, tu teléfono ni la huella de tu conexión junto a lo que publicas</b>, y no hay cuenta: el lugar y la línea de tu perfil se quedan en tu navegador. '
                    'Un seudónimo no está reservado para nadie y no acredita quién eres.</p>\n'
                    '<p><b>Datos personales: tres filtros.</b> Antes de enviar, tu navegador te avisa si el texto parece traer un correo, un RFC, una CURP o un teléfono; nuestra base cambia lo que todavía lo parezca por su marca, y la tabla rechaza lo que quede. '
                    '<b>Esos filtros son automáticos y no reconocen nombres de personas ni domicilios</b>: por eso además hay una persona que revisa, y por eso te pedimos no escribir datos personales, tuyos ni de nadie.</p>\n'
                    '<p><b>Respaldos y reportes.</b> Al respaldar un hilo o reportar una publicación se guarda una huella cifrada (un resumen que mezcla tu conexión con un número al azar de tu navegador; <b>no es tu dirección IP ni se puede regresar a ella</b>), '
                    'solo para no contar dos veces el mismo respaldo o el mismo reporte. Del reporte se guarda su motivo y el detalle que escribas. Otra huella cifrada de la conexión limita cuántos envíos se aceptan por hora, como en el resto de la plataforma. '
                    '<b>Nadie de fuera lee los respaldos ni los reportes</b>: el público solo ve el contador de cada hilo.</p>\n'
                    '<p><b>Cómo pedir el retiro de una publicación.</b> Si es tuya, usa <b>«Pedir retiro»</b> en la propia publicación (es el botón «Reportar», con el motivo «Es mía y quiero que se retire»). '
                    'Si te alude o trae datos tuyos, usa «Reportar» con el motivo que corresponda, o escribe al responsable (abajo, en «Tus derechos»); si además quieres responder, está el <a href="derecho-de-replica.html">derecho de réplica</a>. '
                    'Como no hay cuentas, no podemos comprobar quién escribió algo: una persona de la administración revisa cada solicitud y, si procede, <b>oculta la publicación del muro</b>. '
                    'Un reporte no oculta nada por sí solo.</p>\n'
                    '<p><b>Quién lo ve y cuánto tiempo.</b> Lo publicado, cualquiera, mientras siga en el muro. Lo que está en revisión, lo rechazado, lo oculto y los reportes, solo la administración; cada decisión de moderación queda en su bitácora, sin el texto de la publicación. '
                    '<b>Lo rechazado y lo oculto se borra solo a los 6 meses</b>, igual que los reportes ya atendidos. '
                    'Tu navegador recuerda lo que enviaste para enseñarte en qué va; esa lista la borras ahí mismo.</p>')},
        __import__('alertas').privacidad(),
        # Ronda 86: la cuenta por correo, la billetera en la nube y los pagos (todavía cerrados).
        __import__('cuenta').privacidad(),
        {'id': 'uso', 'titulo': 'Cómo medimos el uso de la plataforma', 'texto': 'Para mejorarla, sin saber quién eres (18-11-2026).', 'tarjetas': [],
         'bloque': ('<p>Para saber qué temas interesan, qué páginas sirven y dónde falta información, la plataforma anota en nuestra base '
                    '(Supabase) <b>qué página abres, cuánto tiempo la tienes a la vista y qué liga o botón tocas</b> (la página a la que lleva o el '
                    'texto del botón), con la hora y el número al azar de tu pase (<code>av-pase</code>) o de tu visita (<code>av-sesion</code>). '
                    'Del Auditor solo se anota el modo y la página a la que te llevó la respuesta.</p>\n'
                    '<p><b>Lo que no se guarda:</b> tu dirección IP, tu navegador o dispositivo, lo que escribes en cualquier campo, tus preguntas '
                    'al chat (salvo las que no supo contestar, arriba), ni nada que diga quién eres. No usamos herramientas de analítica de terceros ni publicidad: solo la administración '
                    'de la plataforma ve estas cuentas, en conjunto, y no se venden ni se comparten. Si tu código te llegó porque lo pediste con tu '
                    'correo, la administración ve tus minutos de uso y tus páginas vistas junto a tu solicitud. <b>Cuánto tiempo:</b> se borra solo '
                    'a los 12 meses.</p>\n'
                    '<p><b>No se mide</b> si tu navegador pide «No rastrear» o tiene el control global de privacidad, ni si lo apagas aquí:</p>\n'
                    '<p class="av-medir" data-sin-medir><button class="sz-btn sz-btn-of" type="button" data-av-medir>No medir este navegador</button> '
                    '<span data-av-medir-estado role="status" aria-live="polite"></span></p>')},
        {'id': 'terceros', 'titulo': 'Servicios de terceros', 'texto': 'Lo que tu navegador pide a otros sitios al abrir una página.', 'tarjetas': [],
         'bloque': ('<p>Para mostrarte la página, tu navegador se conecta a GitHub Pages (donde vive el sitio), a Google Fonts (las letras) '
                    'y a cdnjs (la librería de los mapas). Si abres un formulario para enviarlo, también a Cloudflare Turnstile, '
                    'que comprueba que eres una persona y no un programa; y si usas la IA, a nuestra base, que llama a Anthropic (arriba). Si pides un código de acceso, nuestra base avisa a la administración por correo con el servicio <b>Resend</b> (en Estados Unidos), que recibe para ese aviso el nombre, el correo y el motivo que escribiste. Si te suscribes a las alertas, el correo para confirmar tu suscripción sale por ese mismo servicio, que recibe para eso tu dirección. Esos servicios reciben, como cualquier sitio, tu dirección IP y los datos técnicos '
                    'de tu navegador, y los tratan con sus propias políticas. Los enlaces a portales oficiales y a noticias te llevan a '
                    'sitios con sus propios avisos.</p>')},
        # Cómo se protege y qué se hace si algo falla (19-11-2026, pedido del autor: «la
        # forma de proteger la información»). Cotejado contra la LFPDPPP, arts. 18 a 20.
        # Dice solo lo que hace hoy el código: si una medida cambia, cambia aquí.
        {'id': 'seguridad', 'titulo': 'Cómo protegemos la información', 'texto': 'Artículos 18 y 20 de la ley.', 'tarjetas': [],
         'bloque': ('<p>La ley pide medidas de seguridad <b>administrativas, técnicas y físicas</b> «que permitan proteger los datos personales '
                    'contra daño, pérdida, alteración, destrucción o el uso, acceso o tratamiento no autorizado», según el riesgo y la '
                    'sensibilidad de los datos (art. 18). Estas son las nuestras, dichas tal como funcionan hoy:</p>\n'
                    '<ul>\n'
                    '<li><b>Lo tuyo no se sube.</b> Las facturas, los recibos de nómina, los estados de resultados, las listas de RFC y '
                    'Mi Auditavisión se leen y se guardan <b>en tu navegador</b>; el archivo nunca viaja a un servidor.</li>\n'
                    '<li><b>Una política de seguridad en cada página</b> (Content-Security-Policy): el navegador solo deja que la página hable '
                    'con nuestra base de datos y con los servicios que se nombran en este aviso. Si alguien lograra meter código en una página, '
                    'no podría mandar lo que abriste a otro sitio.</li>\n'
                    '<li><b>Conexión cifrada</b> (HTTPS) con el sitio y con la base de datos.</li>\n'
                    '<li><b>Cada quien ve solo lo suyo</b>: la base de datos revisa, renglón por renglón, quién puede leer o escribir cada '
                    'dato, y la llave maestra de la base no está en el sitio público.</li>\n'
                    '<li><b>La administración entra con dos pasos</b>: su correo (o su código maestro) y un código de seis números de una '
                    'aplicación de autenticación. Sin el segundo, la base no la reconoce.</li>\n'
                    '<li><b>Bitácora</b>: cada acción de la administración sobre los códigos queda anotada sola, con quién y cuándo.</li>\n'
                    '<li><b>Lo mínimo y por poco tiempo</b>: no guardamos tu dirección IP, solo una huella cifrada para frenar el abuso, y lo '
                    'que se guarda se borra solo a los 12 meses. Del RFC de una persona física solo se guarda su huella SHA-256.</li>\n'
                    '<li><b>Confidencialidad</b>: quien interviene en el tratamiento de tus datos guarda el secreto, «aun después de '
                    'finalizar sus relaciones» con la plataforma (art. 20).</li>\n'
                    '<li><b>Lo físico</b>: no tenemos servidores propios. El sitio vive en GitHub Pages y la base de datos en Supabase, '
                    'que cuidan sus centros de datos con sus propias medidas.</li>\n'
                    '</ul>\n'
                    '<p><b>Lo que todavía falta, dicho con su nombre:</b> la política de seguridad aún permite código escrito dentro de la '
                    'página (lo quitaremos al pasarlo a archivos), y lo que guarda tu navegador no va cifrado: si alguien usa tu equipo, '
                    'puede verlo. Bórralo al terminar si compartes la computadora.</p>')},
        {'id': 'vulneraciones', 'titulo': 'Si algo falla: qué hacemos', 'texto': 'Artículo 19 de la ley.', 'tarjetas': [],
         'bloque': ('<p>La ley manda que una vulneración de seguridad que afecte de forma significativa tus derechos patrimoniales o '
                    'morales «le serán informadas de forma inmediata» (art. 19), para que puedas defenderte. Este es nuestro procedimiento:</p>\n'
                    '<ol>\n'
                    '<li><b>Cerrar la puerta.</b> En cuanto sepamos de una falla, cerramos el acceso: cambiamos las llaves, cerramos las '
                    'sesiones y apagamos la función afectada.</li>\n'
                    '<li><b>Medir el daño.</b> Con la bitácora y los registros de la base, revisamos qué datos, de quién y desde cuándo.</li>\n'
                    '<li><b>Avisarte de inmediato.</b> Si te afecta, te escribimos al correo que nos diste, sin esperar a terminar la '
                    'revisión: qué pasó, qué datos tuyos se vieron, qué hicimos y qué te conviene hacer. Si no tenemos cómo escribirte, '
                    'el aviso va en esta página.</li>\n'
                    '<li><b>Corregir y contarlo.</b> Arreglamos la causa y publicamos una nota con la fecha, lo que falló y la medida '
                    'nueva, sin datos de nadie, y la fecha de este aviso cambia.</li>\n'
                    '</ol>\n'
                    '<p><b>¿Viste algo raro?</b> Si encuentras una falla de seguridad en la plataforma, escríbenos a '
                    '<a href="mailto:%s">%s</a> antes de publicarla, para cerrarla primero. Te respondemos y, si quieres, te damos crédito.</p>'
                    % (RESPONSABLE['correo'], RESPONSABLE['correo']))},
        {'id': 'derechos', 'titulo': 'Tus derechos y cómo limitar el uso', 'texto': 'Artículo 15, fracciones IV y V.', 'tarjetas': [],
         'bloque': ('<p>Tienes derecho a acceder a tus datos, rectificarlos, cancelarlos y oponerte a su uso (derechos ARCO, arts. 21 a 28 de '
                    'la ley). Lo que vive en tu navegador lo borras tú mismo: borra los datos del sitio, o usa «🗑️ Limpiar» en el '
                    'Auditor. Para lo que nos enviaste, escribe a <a href="mailto:%s">%s</a> con tu nombre, qué derecho ejerces y, de '
                    'preferencia, desde el mismo correo con el que nos escribiste; si no lo usaste, dinos la fecha y el folio del envío. '
                    'Te respondemos en ese mismo correo.</p>\n' % (RESPONSABLE['correo'], RESPONSABLE['correo']) +
                    '<p>La autoridad en materia de datos personales es ahora la Secretaría Anticorrupción y Buen Gobierno (art. 2, fr. XV), '
                    'que tomó el lugar del extinto INAI.</p>')},
        {'id': 'cambios', 'titulo': 'Si esto cambia', 'texto': 'Artículo 15, fracción VI.', 'tarjetas': [],
         'bloque': ('<p>La plataforma tiene lista una base de datos para recibir formularios y preguntas, que todavía no está conectada. '
                    '<b>Antes de que reciba el primer dato</b>, este aviso dirá qué se guarda, para qué, por cuánto tiempo y cómo pedir que se '
                    'borre, y la fecha de arriba cambiará. Ningún formulario guardará tu nombre si no hace falta.</p>')},
    ],
}

# Derecho de réplica y reglas con la prensa y las personas privadas (Bloque 4
# del plan v2, 27-10-2026). Cotejado contra la Ley Reglamentaria del artículo
# 6o., párrafo primero, de la Constitución, en materia del Derecho de Réplica
# (DOF 04-11-2015; última reforma DOF 14-11-2025; huella del PDF en la bóveda).
# La SCJN invalidó porciones de los arts. 3, 10 y 19 (DOF 24-04-2018): aquí solo
# se cita lo vigente. El responsable del art. 7 es RESPONSABLE (arriba), que
# designó el autor el 02-11-2026.
LEY_REPLICA = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LRArt6_MDR.pdf'
REPLICA_FECHA = '27-10-2026'
_RP_OF = '<span class="est-chip est-oficial">oficial</span>'
REPLICA = {
    'archivo': 'derecho-de-replica.html',
    'menu': 'Derecho de réplica',
    'menu_archivo': AUDITOR_VIRTUAL,
    'padre': (AUDITOR_VIRTUAL, 'Auditor'),
    'icono': '✉️',
    'titulo': 'Derecho de réplica',
    'lema': 'Si te aludimos con un dato inexacto, tu aclaración se publica',
    'entrada': ('Auditavisión nombra a funcionarios, a dependencias y a empresas que aparecen en documentos oficiales. Si una columna, una '
                'ficha o una respuesta del Auditor dice de ti algo inexacto o falso que te causa un agravio, tienes derecho a que tu '
                'aclaración se publique, gratis y sin comentarios. Así lo manda la <a href="%s" target="_blank" rel="noopener">Ley '
                'Reglamentaria del artículo 6o. constitucional en materia del Derecho de Réplica (DOF 04-11-2015, última reforma '
                'DOF 14-11-2025) ↗</a> %s. Vigente desde el %s.' % (LEY_REPLICA, _RP_OF, REPLICA_FECHA)),
    'secciones': [
        {'id': 'que', 'titulo': 'Qué es y por qué nos obliga', 'texto': 'Artículos 2, fracción II, y 4.', 'tarjetas': [],
         'bloque': ('<p>La ley lo define como «el derecho de toda persona a que sean publicadas o difundidas las aclaraciones que resulten '
                    'pertinentes, respecto de datos o informaciones transmitidas o publicadas por los sujetos obligados, relacionados con '
                    'hechos que le aludan, que sean inexactos o falsos, cuya divulgación le cause un agravio ya sea político, económico, en '
                    'su honor, vida privada y/o imagen» (art. 2, fr. II).</p>\n'
                    '<p>Obliga a los medios de comunicación, a las agencias de noticias, a los productores independientes «y cualquier otro '
                    'emisor de información responsable del contenido original» (art. 4). Auditavisión escribe sus propias columnas y '
                    'respuestas, así que asume esa obligación. La crítica también está sujeta a réplica cuando se apoya en información '
                    'falsa o inexacta (art. 5).</p>')},
        {'id': 'quien', 'titulo': 'Quién puede pedirla', 'texto': 'Artículo 3.', 'tarjetas': [],
         'bloque': ('<ul>\n<li><b>Toda persona</b> aludida por información inexacta o falsa que le cause un agravio.</li>\n'
                    '<li>Si la persona falleció o no puede hacerlo por sí misma: su cónyuge, concubina o concubino, conviviente, o sus '
                    'parientes en línea directa hasta el segundo grado. Si hay varios, la ejerce quien la pida primero.</li>\n'
                    '<li><b>Las empresas y organizaciones</b>, por medio de su representante legal.</li>\n'
                    '<li>Los partidos, precandidatos y candidatos registrados; en los periodos electorales, todos los días cuentan como hábiles.</li>\n</ul>')},
        {'id': 'como', 'titulo': 'Cómo pedirla', 'texto': 'Artículos 7, 9 y 10.', 'tarjetas': [],
         'bloque': ('<p>Tienes <b>15 días hábiles</b>, contados desde el día siguiente a la publicación, para presentar un escrito con '
                    '(art. 10):</p>\n<ol>\n<li>Tu nombre.</li>\n<li>Un domicilio para recibir notificaciones.</li>\n'
                    '<li>La página donde está la información: la dirección de la columna, la ficha o la pregunta que le hiciste al Auditor.</li>\n'
                    '<li>Los hechos que quieres aclarar.</li>\n<li>Tu firma, o la de tu representante legal.</li>\n'
                    '<li>El texto de tu aclaración.</li>\n</ol>\n'
                    '<p>Va con copia de tu identificación oficial y, si alguien la pide por ti, del documento que acredita la representación '
                    'o el parentesco.</p>\n'
                    '<p><b>A quién se dirige tu escrito</b> (art. 7). El responsable de recibir y resolver las réplicas es:</p>\n'
                    + _responsable_html() +
                    '\n<p>Mándalo al correo, con tu identificación y tu firma escaneadas, o entrégalo en el domicilio. Si solo encontraste '
                    'un dato mal, sin agravio, es más rápido <a href="comunidad-error.html">«Un dato mal»</a>.</p>')},
        {'id': 'plazos', 'titulo': 'Qué hacemos con ella y en cuánto tiempo', 'texto': 'Artículos 6, 11 a 14.', 'tarjetas': [],
         'bloque': ('<ul>\n<li><b>3 días hábiles</b> para decidir si procede (art. 11) y <b>3 más</b> para avisarte en el domicilio que diste (art. 12).</li>\n'
                    '<li>Si procede, se publica <b>en la siguiente actualización</b> de la página que te aludió (art. 14): en una columna de '
                    'Noticias relevantes, en su recuadro «✉️ Réplica», y cambiamos su fecha para que quien sigue el caso reciba el aviso.</li>\n'
                    '<li><b>Gratis, íntegra y sin comentarios</b>, apostillas ni imágenes que la desnaturalicen (art. 6).</li>\n'
                    '<li>Tu texto se limita a la información que la motiva: sin juicios de valor ni ataques a terceros, y no más largo que lo '
                    'que te aludió, salvo acuerdo o resolución judicial (art. 13).</li>\n'
                    '<li>Si tu aclaración trae un documento que muestra que nos equivocamos, además corregimos el dato y lo anotamos en la '
                    '<a href="comunidad-erratas.html">fe de erratas</a>. Un dato equivocado no se sostiene por terquedad.</li>\n</ul>')},
        {'id': 'negar', 'titulo': 'Cuándo se puede negar', 'texto': 'Artículo 19.', 'tarjetas': [],
         'bloque': ('<p>La ley permite negar la publicación solo en estos casos, y siempre <b>justificando la decisión</b> por escrito, con sus pruebas:</p>\n'
                    '<ul>\n<li>Si no se pidió en el plazo ni con los requisitos de la ley.</li>\n'
                    '<li>Si no se limita a aclarar los datos inexactos o falsos que aluden a la persona y le causan agravio.</li>\n'
                    '<li>Si la información ya se aclaró, con la misma relevancia que la que le dio origen.</li>\n'
                    '<li>Si la réplica es sobre información oficial que emitió un servidor público y que difundimos citándola.</li>\n</ul>\n'
                    '<p>Sobre ese último caso: casi todo lo que publica Auditavisión es información oficial, citada con su documento. Si el '
                    'error está en el documento, la aclaración le toca a la dependencia que lo emitió; aun así, publicamos que la pediste y '
                    'lo que dijo la dependencia, si responde.</p>\n'
                    '<p class="pa-chico">La Suprema Corte invalidó otras dos causas para negarla, «cuando sea ofensiva o contraria a las leyes» y '
                    '«cuando la persona no tenga interés jurídico» (acción de inconstitucionalidad publicada en el DOF el 24-04-2018).</p>')},
        {'id': 'juez', 'titulo': 'Si no estás de acuerdo', 'texto': 'Artículos 21, 23 y 24.', 'tarjetas': [],
         'bloque': ('<p>Puedes acudir al <b>Juez de Distrito</b> de tu domicilio (art. 21) dentro de los <b>5 días hábiles</b> siguientes a que '
                    'te avisemos de nuestra decisión, a que debimos avisarte sin hacerlo, o a que debimos publicar tu réplica sin hacerlo '
                    '(art. 24). Ese juicio no te quita el derecho de reclamar los daños por otra vía (art. 23).</p>')},
        {'id': 'reglas', 'titulo': 'Nuestras reglas con la prensa y con las personas privadas', 'texto': 'Para que la réplica casi nunca haga falta.', 'tarjetas': [],
         'bloque': ('<ul>\n'
                    '<li><b>La nota de prensa es punto de partida, no fuente.</b> Citamos a la periodista o al periodista y a su medio, con su '
                    'nombre y su enlace, y cotejamos cada afirmación contra el documento oficial. Lo que solo dice la prensa se marca «sin '
                    'documento oficial»: no se afirma ni se niega. No copiamos notas enteras: las resumimos y llevamos a la original.</li>\n'
                    '<li><b>A las personas privadas no se les nombra.</b> Familiares, apoderados, empleados de una empresa o testigos no aparecen '
                    'con su nombre, aunque una nota los mencione. Solo se nombra a servidores públicos, a quienes buscan un cargo, a personas '
                    'que una autoridad ya hizo públicas en un documento oficial (una sentencia, una lista del SAT, un comunicado de la UIF) y '
                    'a las empresas que un documento oficial nombra.</li>\n'
                    '<li><b>Las personas físicas que contratan con el gobierno no se publican</b>: su RFC es un dato personal. Tener contratos '
                    'públicos no es una irregularidad, y así lo decimos en cada respuesta.</li>\n'
                    '<li><b>Una acusación no es una condena.</b> Mientras no haya sentencia firme, toda persona se presume inocente '
                    '(Constitución, art. 20, apartado B, fr. I), y lo escribimos junto a cada acusación.</li>\n'
                    '<li><b>Las mismas reglas para todos los gobiernos y todos los partidos</b>, como dicen nuestros '
                    '<a href="pilares.html">pilares</a>.</li>\n</ul>')},
    ],
}

PILARES = {
    'archivo': 'pilares.html',
    'menu': 'Nuestros pilares',
    'menu_archivo': AUDITOR_VIRTUAL,
    'padre': (AUDITOR_VIRTUAL, 'Auditor'),
    'icono': '🏛️',
    'titulo': 'Nuestros pilares',
    'lema': 'El periodista virtual del gasto público',
    'estilos': ['pilares.css'],
    'entrada': ('Auditavisión existe para seguir el dinero público y contarlo con documentos. Estos son los doce pilares que sostienen '
                'cada página, cada respuesta del Auditor Virtual y cada dictamen. Ejercer el periodismo en México tiene riesgos que el '
                'propio Estado reconoce: por eso existe, desde 2012, una ley para proteger a periodistas y a personas defensoras de '
                'derechos humanos (<a href="%s" target="_blank" rel="noopener">Ley para la Protección de Personas Defensoras de Derechos '
                'Humanos y Periodistas, DOF 25-06-2012 ↗</a>) %s.' % (LEY_PERIODISTAS, '<span class="est-chip est-oficial">oficial</span>')),
    'secciones': [
        {'id': 'pilares', 'titulo': 'Los doce pilares', 'texto': 'Lo que hacemos, y lo que nunca hacemos, con el dinero público y con la verdad.',
         'tarjetas': [],
         'bloque': '<ol class="pil-lista">\n%s\n        </ol>' % '\n'.join(
             '          <li><span class="pil-ico" aria-hidden="true">%s</span><div><h3>%s</h3><p>%s</p></div></li>' % x for x in PILARES_LISTA)},
        {'id': 'base', 'titulo': 'Cómo se arma nuestra base de datos',
         'texto': 'El duodécimo pilar, paso por paso. Así entra una cifra a la plataforma, y así puedes comprobarla tú.',
         'tarjetas': [],
         'bloque': '<ol class="pil-lista">\n%s\n        </ol>' % '\n'.join(
             '          <li><span class="pil-ico" aria-hidden="true">%s</span><div><h3>%s</h3><p>%s</p></div></li>' % x for x in BASE_PASOS)},
        {'id': 'donde', 'titulo': 'Dónde se ven', 'texto': 'Cada pilar tiene su herramienta.',
         'tarjetas': [
             ('🤖', 'Pregúntale al Auditor', 'El periodista virtual: busca, coteja, explica y genera el dictamen.', AUDITOR_VIRTUAL, None, None),
             ('🔍', 'Verificamos', 'Lo que circula en redes, cotejado afirmación por afirmación, y los casos que puedes seguir.', 'noticias-seguimiento.html#seguimientos', None, None),
             ('🧾', 'Contratos públicos', 'Sigue el dinero: a quién le paga el gobierno, cuánto y por qué procedimiento (ComprasMX).', 'contratos-publicos.html', None, None),
             ('⏳', 'Registro de pendientes', 'Lo que falta publicar, por qué falta y a quién le toca.', 'pendientes.html', None, None),
             ('🔄', 'La base al día', 'Cada fuente de la base, quién la publica, cada cuándo y cómo se actualiza.', 'base-al-dia.html', None, None),
             ('🌿', 'Crisis ambientales', 'Las crisis y los proyectos con costo ambiental, ficha por ficha.', 'herramienta-ambiente-crisis.html', None, None),
             ('📥', 'Descarga los datos', 'Las cifras de la plataforma, para que las revises por tu cuenta.', 'descarga-los-datos.html', None, None),
             ('✉️', 'Derecho de réplica', 'Si te aludimos con un dato inexacto, cómo pedir que se publique tu aclaración.', 'derecho-de-replica.html', None, None),
         ]},
    ],
}



def _cmx_meta():
    """Lo que dice el catalogo de ComprasMX de si mismo (actualizar_comprasmx.py)."""
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'auditor', 'data', 'comprasmx', 'inst.js')
    t = open(ruta, encoding='utf-8').read()
    d = json.loads(t[t.index('{'):t.rindex('}') + 1])
    return d['meta'], len(d['sat'])


def _sanc_meta():
    """Resumen del Directorio de Proveedores y Contratistas Sancionados (anclar_sancionados.py)."""
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'auditor', 'data', 'sancionados.js')
    t = open(ruta, encoding='utf-8').read()
    d = json.loads(t[t.index('{'):t.rindex('}') + 1])
    r = d['resumen']
    return {
        'registros': r['expedientes'],
        'personas_morales': r['empresasUnicas'],
        'en_comprasmx': r['enComprasMx'],
        'en_sat69b': r['enSat69b'],
        'multas_mdp': r['multasMdp'],
        'corte': d['corte'],
        'url': d['url'],
        'sha256': d['sha256'],
    }


def contratos_publicos():
    """Contratos publicos de ComprasMX (pedido del autor, 26-10-2026: «integra
    los contratos de ComprasMX» para seguir el dinero). El buscador y el
    cruce los pinta contratos.js con los catalogos de actualizar_comprasmx.py.
    Las senales de fraccionamiento (03-11-2026) las escribe fraccionamiento.py."""
    import fraccionamiento
    m, cruce = _cmx_meta()
    sm = _sanc_meta()
    arch = ''.join('<li><b>%s</b> (%s, %s): %s renglones <small>(sha256 %s…)</small></li>' % (
        a['archivo'], a['anio'], 'Plataforma Integral' if a['formato'] == 'pic' else 'CompraNet 5', format(a['contratos'], ','), a['sha256'][:12])
                   for a in m['archivos'])
    # Ronda 47: la cobertura por año y por nivel de gobierno, contada del catálogo (ninguna cifra se escribe aquí).
    niv = [('APF', 'Federal · APF'), ('GE', 'Estatal · GE'), ('GM', 'Municipal · GM'), ('OT', 'Otros')]
    desde, hasta = m['anios'][0], m['anios'][-1]
    filas = ''.join('<tr><th scope="row">%s</th>%s<td>%s</td></tr>' % (
        a, ''.join('<td>%s</td>' % format(m['porAnio'][a][k][0], ',') for k, _ in niv), format(m['sinRfc'].get(a, 0), ','))
                    for a in m['anios'])
    pie_t = '<tr><th scope="row">Total</th>%s<td>%s</td></tr>' % (
        ''.join('<td>%s</td>' % format(m['niveles'][k][0], ',') for k, _ in niv), format(sum(m['sinRfc'].values()), ','))
    cubre = ('<div class="cmx-metodo cmx-cubre">\n'
             '          <div class="cmx-tabla" tabindex="0" role="region" aria-label="Contratos por año y nivel de gobierno"><table>'
             '<caption>Contratos por año del expediente y por nivel de gobierno <span class="est-chip est-derivado">auditada</span></caption>'
             '<thead><tr><th scope="col">Año</th>%s<th scope="col">Sin RFC en el archivo</th></tr></thead><tbody>%s</tbody><tfoot>%s</tfoot></table></div>\n'
             '          <ul>\n'
             '            <li><b>Federal (APF):</b> las dependencias y entidades de la Administración Pública Federal. Es casi todo el catálogo.</li>\n'
             '            <li><b>Estatal (GE) y municipal (GM):</b> solo los contratos que esos gobiernos reportaron en CompraNet o ComprasMX, que es donde la ley pide '
             'registrar las compras hechas, en todo o en parte, con recursos federales. <b>Lo que un estado o un municipio compra con recursos propios no está aquí</b> '
             '<span class="est-chip est-pendiente" data-pend="cmx-recursos-propios">pendiente</span>: vive en su portal y en la Plataforma Nacional de Transparencia. '
             'Que un gobierno local tenga pocos contratos en esta página no quiere decir que compre poco.</li>\n'
             '            <li><b>Otros:</b> los renglones que el archivo rotula de otro modo (EPP, CI, GF), que no interpretamos.</li>\n'
             '            <li><b>Sin RFC en el archivo:</b> en los archivos de CompraNet 5 muchos renglones no traen el RFC del proveedor (personas físicas y empresas a las que no se les capturó). '
             'Cuentan en los totales de su institución, pero no entran a la ficha de ninguna empresa: <b>la ficha de un proveedor puede quedarse corta en esos años</b>, y un nombre nunca se usa para adivinar un RFC.</li>\n'
             '            <li><b>Dos sistemas.</b> De %s a 2022, y una parte de 2023, los contratos vienen de CompraNet 5; desde 2023, de la Plataforma Integral (CompraNet y luego ComprasMX). '
             'Cada sistema numera sus contratos a su modo: si una institución registró el mismo contrato en los dos durante el cambio, aquí cuenta dos veces.</li>\n'
             '          </ul>\n        </div>') % (''.join('<th scope="col">%s</th>' % t for _, t in niv), filas, pie_t, desde)
    return {
        'archivo': 'contratos-publicos.html', 'menu': 'Contratos públicos', **HERR_SITIO,
        'padre3': ('herramienta-inspector.html', 'Modo Inspector'),
        'icono': '🧾', 'titulo': 'Contratos públicos', 'lema': 'Sigue el dinero: a quién le paga el gobierno',
        'entrada': ('Los contratos que el gobierno federal, y los estados y municipios que reportan ahí, registraron en CompraNet y ComprasMX de %s a %s: '
                    '%s contratos, %s empresas y %s instituciones, por año y por nivel de gobierno. Busca una empresa, su RFC o una institución, y ve cuántos contratos tiene, por cuánto, '
                    'por qué procedimiento y la liga de cada uno. También puedes preguntárselo al Auditor: «contratos de Laboratorios Pisa», '
                    '«¿a quién le compra el IMSS?». Revisa el cruce con la lista 69-B del SAT, el Directorio de Proveedores y Contratistas Sancionados (%s empresas sancionadas, %d con contratos en esos años), '
                    'las señales de contratos partidos para no pasar del tope de la adjudicación directa, y qué empresas están detrás de cada grupo.' % (
                        desde, hasta, format(m['contratos'], ','), format(m['proveedores'], ','), format(m['instituciones'], ','), format(sm['personas_morales'], ','), sm['en_comprasmx'])),
        'estilos': ['contratos.css'],
        'scripts': ['contratos.js'],
        'secciones': [
            {'id': 'buscar', 'titulo': 'Busca una empresa o una institución', 'texto': 'Nombre, RFC o siglas: «Pisa», «IMSS», «Tren Maya».', 'tarjetas': [],
             'bloque': ('<div class="cmx-app" id="cmxApp">\n'
                        '          <form class="cmx-forma" id="cmxForma" role="search"><label for="cmxQ">Empresa, RFC o institución</label>'
                        '<div class="cmx-fila"><input id="cmxQ" type="search" autocomplete="off" placeholder="Ej. Laboratorios Pisa, IMSS…">'
                        '<button type="submit">Buscar</button></div></form>\n'
                        # Ronda 70: los filtros rápidos (contratos.js). Sin JavaScript no se ven: el buscador tampoco corre.
                        '          <div class="cmx-rapidos" id="cmxRapidos" hidden>'
                        '<p class="cmx-filtro" role="group" aria-labelledby="cmxFN"><span id="cmxFN">Instituciones, por nivel de gobierno</span>'
                        '<button type="button" class="cmx-niv-b" data-niv="" aria-pressed="true">Todos</button>'
                        '<button type="button" class="cmx-niv-b" data-niv="APF" aria-pressed="false">Federal · APF</button>'
                        '<button type="button" class="cmx-niv-b" data-niv="GE" aria-pressed="false">Estatal · GE</button>'
                        '<button type="button" class="cmx-niv-b" data-niv="GM" aria-pressed="false">Municipal · GM</button></p>'
                        '<p class="cmx-filtro" role="group" aria-labelledby="cmxFE"><span id="cmxFE">Empresas</span>'
                        '<button type="button" class="cmx-niv-b cmx-sat-b" id="cmxFSat" aria-pressed="false">En la lista 69-B del SAT</button>'
                        '<button type="button" class="cmx-limpia" id="cmxLimpia" hidden>Limpiar filtros</button></p>'
                        '<p class="cmx-rap-nota">Estar en la lista 69-B o en el Directorio de Sancionados es una señal para revisar, nunca una acusación ni una condena.</p>'
                        '<p class="cmx-cuenta" id="cmxCuenta" role="status" aria-live="polite" hidden></p></div>\n'
                        '          <div class="cmx-sal" id="cmxSal" aria-live="polite"></div>\n'
                        '          <noscript><p>El buscador necesita JavaScript.</p></noscript>\n'
                        '        </div>')},
            {'id': 'cruce', 'titulo': 'Contratistas en la lista negra del SAT',
             'texto': ('Cruzamos, por RFC, a cada proveedor con contratos contra el listado del artículo 69-B del SAT (empresas que facturan '
                       'operaciones inexistentes). Al corte de esta versión aparecen %d. Aparecer no es una condena: cada uno lleva su situación.' % cruce),
             'tarjetas': [], 'bloque': '<div class="cmx-cruce" id="cmxCruce"><p>Cargando el cruce…</p></div>'},
            {'id': 'cubre', 'titulo': 'Qué cubre: %s a %s, en tres niveles de gobierno' % (desde, hasta), 'salto': 'Qué cubre',
             'texto': 'Cuántos contratos hay de cada año y de cada nivel, y lo que esta base no trae.', 'tarjetas': [], 'bloque': cubre},
            {'id': 'sancionados', 'titulo': 'Proveedores sancionados e inhabilitados (Buen Gobierno)',
             'texto': ('Cruzamos el Directorio de Proveedores y Contratistas Sancionados de la Secretaría Anticorrupción y Buen Gobierno '
                       '(%s registros vigentes de %s personas morales, con $%s mdp en multas al corte del %s) contra los proveedores de CompraNet y ComprasMX '
                       'y contra la lista 69-B del SAT: %d empresas sancionadas tienen contratos en los expedientes integrados, y %d aparecen también en la lista 69-B. '
                       'Una inhabilitación impide recibir contratos nuevos durante su plazo; un contrato firmado antes o durante una suspensión judicial puede ser legal.' % (
                           format(sm['registros'], ','), format(sm['personas_morales'], ','), format(sm['multas_mdp'], ',.1f'), sm['corte'], sm['en_comprasmx'], sm['en_sat69b'])),
             'tarjetas': [], 'bloque': '<div class="cmx-cruce" id="cmxSancionados"><p>Cargando el directorio de sancionados…</p></div>'},
            fraccionamiento.seccion(),
            __import__('empresas_grupos').seccion(),
            {'id': 'metodo', 'titulo': 'De dónde salen los datos', 'texto': 'Lo que dice el documento y lo que no.', 'tarjetas': [],
             'bloque': ('<div class="cmx-metodo">\n'
                        '          <p>Fuente: <a href="%s" target="_blank" rel="noopener">ComprasMX, Datos Abiertos ↗</a>, «Datos relevantes de los contratos ingresados a la plataforma» '
                        '(los archivos de la Plataforma Integral y la carpeta «Contratos de Compranet 5»), de la Secretaría Anticorrupción y Buen Gobierno. Descargados el %s, cada uno con su botón:</p>\n          <ul>%s<li><b>Directorio de Proveedores y Contratistas Sancionados</b> (<a href="%s" target="_blank" rel="noopener">Buen Gobierno ↗</a>, corte %s): %s registros (%s personas morales) <small>(sha256 %s…)</small></li></ul>\n'
                        '          <ul>\n'
                        '            <li><b>El importe de cada contrato es oficial</b> <span class="est-chip est-oficial">oficial</span>: el importe del contrato, antes de impuestos, tal como lo reportó la institución («Importe DRC» o «Importe del contrato», según el archivo). '
                        'Las sumas y los porcentajes son <span class="est-chip est-derivado">auditada</span>: se suman solo los contratos en pesos; los de otras monedas se muestran aparte, sin convertir.</li>\n'
                        '            <li><b>No es lo pagado.</b> En un contrato abierto el importe suele ser el máximo. Ni CompraNet ni ComprasMX publican pagos: lo pagado se rinde en la Cuenta Pública.</li>\n'
                        '            <li><b>El año es el del expediente</b>, no el del pago: el archivo de 2025 trae contratos firmados en 2026.</li>\n'
                        '            <li><b>Solo lo que se reportó ahí.</b> Las compras de estados y municipios con recursos propios no aparecen (ve <a href="#cubre">Qué cubre</a>), y los contratos anteriores a ' + desde + ' están publicados en la misma página, pero aún no los integramos <span class="est-chip est-pendiente" data-pend="cnet-historico">pendiente</span>.</li>\n'
                        '            <li><b>La institución de los archivos de CompraNet 5</b> se reconoce por los seis primeros caracteres de su unidad compradora, porque esos archivos no traen su clave: es lectura nuestra. Lleva el nombre más reciente que traen los archivos (la Secretaría de la Función Pública, por ejemplo, aparece con su nombre de hoy).</li>\n'
                        '            <li><b>Las personas físicas no se publican</b> con nombre ni RFC: su RFC es un dato personal. Solo cuentan en los totales de cada institución.</li>\n'
                        '            <li><b>Tener contratos no es una irregularidad.</b> La plataforma no califica a nadie: muestra lo reportado y la liga al documento.</li>\n'
                        '          </ul>\n'
                        '          <p>Para actualizarlo: <code>python3 herramientas/actualizar_comprasmx.py</code> y <code>python3 herramientas/anclar_sancionados.py</code> con los archivos descargados de las mismas páginas.</p>\n'
                        '        </div>') % (m['url'], m['descarga'], arch, sm['url'], sm['corte'], format(sm['registros'], ','), format(sm['personas_morales'], ','), sm['sha256'][:12])},
        ],
        'pie_extra': herr_otras('herramienta-inspector.html'),
    }


DICCIONARIO = {
    'archivo': 'diccionario.html',
    'menu': BIB_NOMBRE,
    'menu_archivo': 'aprende.html',
    'padre': ('aprende.html', 'Aprende'),
    'icono': '📚',
    # Ronda 26D (26-11-2026, decisión del autor): la Biblioteca va como centro de referencia editorial. El encabezado es
    # una tarjeta blanca (bib-cab) con la etiqueta dorada, el título en serif, el buscador y la barra A–Z (bib_buscador());
    # siguen las cuatro colecciones, las Preguntas Frecuentes y la rejilla de términos (biblioteca-portada.js, que los lee
    # de AUDIT_DB.glosario). El contenido y las ligas son los mismos; solo cambia cómo se ven. Sin emojis.
    # Ronda 99H (decisión del autor): en la portada la ilustración de la sala de lectura cubre toda la pantalla, del encabezado al pie
    # (body_clase 'bib-fondo', como el fondo del Auditor de la Ronda 92); el buscador y sus dos accesos van en el encabezado (cab_bloque).
    'sin_icono_lema': True, 'cab_extra': 'bib-cab', 'body_clase': 'bib-fondo',
    'titulo_doc': '%s · Auditavisión' % BIB_NOMBRE,
    'titulo': 'Diccionario, leyes, fuentes y expedientes',
    # Ronda 52 (decisión del autor): sin la pastilla del lema (su nombre ya va en las migas) y con la entrada en dos frases.
    'lema': '',
    'entrada': 'La obra de consulta de la plataforma, en cuatro puertas. Cada tarjeta abre su propia página.',
    'descripcion': ('La obra de consulta de Auditavisión: el Diccionario con los términos hacendarios, las Referencias oficiales, el Marco '
                    'Legal Hacendario, las Preguntas Frecuentes y los Expedientes de control interno.'),
    'estilos': ['biblioteca-portada.css'],
    'scripts': [],
    'hash_a_pagina': {'preguntas': 'preguntas-frecuentes.html', 'glosario': 'glosario.html',
                      'marco-legal': 'marco-legal.html', 'fuentes': 'fuentes-oficiales.html',
                      'referencias': 'fuentes-oficiales.html', 'pase': 'donaciones.html'},
    'secciones': [],
}

# Las cuatro colecciones de la Biblioteca (Ronda 26D): (archivo de BIBLIOTECA, nombre de la colección, ícono, color de acento).
# Las Preguntas Frecuentes van como acceso aparte, bajo la cuadrícula. Un apartado nuevo de BIBLIOTECA necesita aquí su renglón.
BIB_COLECCIONES = [
    ('glosario.html', 'Diccionario y Glosario', 'libro', '#1a56b8'),
    ('fuentes-oficiales.html', 'Fuentes Oficiales', 'documento', '#0f7b4f'),
    ('marco-legal.html', 'Marco Legal', 'escudo', '#9a7400'),
    ('expedientes-investigacion.html', 'Centro de Investigaciones', 'carpeta', '#0b2a63'),
]
BIB_FAQ = 'preguntas-frecuentes.html'
# Ronda 49 (28-11-2026, decisión del autor): la portada de la Biblioteca son cuatro tarjetas autónomas y cada una abre su
# propia página. (archivo, id de la sección que tuvo en la portada, nombre, ícono de trazo, color de acento, lema).
# La línea de cada tarjeta se arma en bib_paginas(), con lo que cada página trae: ninguna cantidad se escribe aquí.
BIB_TERMINOS = 'biblioteca-terminos.html'
BIB_PARTES = [
    ('biblioteca-colecciones.html', 'apartados', 'Las colecciones', 'libro', '#1a56b8', 'Diccionario, fuentes, leyes y expedientes'),
    ('biblioteca-base.html', 'base', 'La base en números', 'panel', '#9a7400', 'Lo que hoy puedes consultar'),
    (BIB_TERMINOS, 'terminos', 'Los términos del Diccionario', 'lupa', '#0f7b4f', 'De la A a la Z, con buscador'),
    ('biblioteca-encargo.html', 'servicios', 'De la consulta al encargo', 'maletin', '#0b2a63', 'Los servicios que se apoyan aquí'),
]
# La imagen del encabezado de la Biblioteca (decisión del autor, 28-11-2026): el foróptero de la auditoría, de fondo de su
# tarjeta bajo un velo azul marino (biblioteca-portada.css). Va con su huella: si el archivo cambia, la generación se detiene.
# Ronda 99F (16-12-2026, decisión del autor): la portada editorial 16:9 de la Biblioteca (la sala de lectura) sustituye al
# foróptero. BIB_FOTO es la copia ligera que carga la página; BIB_FOTO_ORIGEN, la ilustración original del autor, que no
# se toca: si cambia, se vuelve a sacar la copia y se cambian las dos huellas. El archivo del foróptero no se borra.
BIB_FOTO = ('biblioteca-erario.webp', '3016ed95a5d12aff6f2ced3d3cc31b28a22d793aa75ef0823c76a56466e1c4e3')
BIB_FOTO_ORIGEN = ('portada-biblioteca-erario.jpg', '6ed4b977e5aaae8de193f1c6e7264e3b32bf3d7f367f7285dc2b662576298652')
# Ronda 99F: «Historia del dinero público». Las piezas de la sección Historia que salieron del Noticiero tienen su casa en
# la Biblioteca. **Solo sus ids**: el título y la liga se leen de columnas.js (un id que no exista o que ya no sea de la
# sección Historia detiene la generación). Como viven en una página del Noticiero, su liga pasa sola por el Auditor.
BIB_HISTORIA = ['santa-anna-mesilla-y-perros', 'juarez-suspension-de-pagos-1861', 'limantour-superavit-y-peso-oro', 'banco-de-mexico-1925']
# La pregunta del banco del Auditor que abre el buscador de artículos desde la portada (con &listo=1: no gasta hasta confirmar).
BIB_ARTICULO = ('ciudadano', '¿Qué dice el artículo 69-B?')


def _bib_foto_ok():
    import hashlib
    for ruta, huella in ((os.path.join(RAIZ, 'assets', 'auditor', 'img', 'portada', BIB_FOTO[0]), BIB_FOTO[1]),
                         (os.path.join(RAIZ, 'assets', 'auditor', 'img', BIB_FOTO_ORIGEN[0]), BIB_FOTO_ORIGEN[1])):
        if not os.path.exists(ruta) or hashlib.sha256(open(ruta, 'rb').read()).hexdigest() != huella:
            raise SystemExit('apartados.py: la imagen de la Biblioteca no es la aprobada (%s): revisa su huella' % os.path.basename(ruta))


def bib_busca_portada():
    """Ronda 99F: el buscador rápido de la portada, arriba de las cuatro puertas. Es un formulario que lleva a la página de
    los términos del Diccionario con lo escrito (?q=, funciona sin JavaScript); al lado, las leyes cotejadas (el Marco
    Legal Hacendario) y el buscador de artículos del Auditor, con una pregunta de su banco."""
    _bib_foto_ok()
    import auditor_bento
    import mo_observatorio
    ico = auditor_bento.ico
    return ('<form class="bib-busca bib-busca-p" role="search" action="%s" method="get">'
            '<label class="bib-busca-caja">%s<span class="sr-only">Busca un término del Diccionario</span>'
            '<input type="search" name="q" placeholder="Busca un término: deuda, Ramo 28, FONE…" autocomplete="off"></label>'
            '<button type="submit" class="bib-busca-b">Buscar</button></form>\n'
            '        <p class="bib-busca-mas"><a href="marco-legal.html">%s Leyes: el Marco Legal Hacendario</a>'
            '<a href="%s">%s Artículos cotejados: pregúntale al Auditor</a></p>'
            % (BIB_TERMINOS, ico('lupa', 22), ico('escudo', 18), mo_observatorio.liga_auditor(*BIB_ARTICULO), ico('lupa', 18)))


def bib_historia():
    """Ronda 99F: el bloque discreto «Historia del dinero público», con los títulos tal como están en columnas.js."""
    import auditor_bento
    # columnas.js se lee aquí directo (asistente_personajes todavía no termina de cargarse cuando se arma la Biblioteca).
    js = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'columnas.js'), encoding='utf-8').read()
    xs = []
    for i in BIB_HISTORIA:
        m = re.search(r'"id":\s*%s,\s*"seccion":\s*("(?:[^"\\]|\\.)*"),\s*"icono":\s*"(?:[^"\\]|\\.)*",\s*"titulo":\s*("(?:[^"\\]|\\.)*")' % re.escape(json.dumps(i)), js)
        c = {'seccion': json.loads(m.group(1)), 'titulo': json.loads(m.group(2))} if m else None
        if not c or c.get('seccion') != 'Historia':
            raise SystemExit('apartados.py: la pieza histórica %s no está en la sección Historia de columnas.js (BIB_HISTORIA)' % i)
        xs.append('<li><a href="noticias-auditavision.html#col-%s"><b>%s</b></a></li>' % (i, html.escape(c['titulo'])))
    return ('\n        <section class="bib-hist" aria-labelledby="bibHistTit"><h3 id="bibHistTit">%s Historia del dinero público</h3>'
            '<p>Cuatro piezas de la historia del erario, cada una parada en sus documentos.</p><ul>%s</ul></section>'
            % (auditor_bento.ico('documento', 20), ''.join(xs)))


def bib_buscador():
    """El buscador y la barra A–Z del Diccionario: viven solo en el encabezado de la página de los términos (BIB_TERMINOS),
    donde los conecta biblioteca-portada.js y filtran ahí mismo. Ronda 68 (decisión del autor): la portada ya no los lleva,
    porque son del Diccionario y no de toda la Biblioteca."""
    _bib_foto_ok()
    import auditor_bento
    caja = ('<label class="bib-busca-caja">%s<span class="sr-only">Busca un término del Diccionario</span>'
            '<input type="search" id="bibBusca" name="q" placeholder="Busca un término: deuda, Ramo 28, FONE…" autocomplete="off"></label>'
            % auditor_bento.ico('lupa', 22))
    letras = ''.join('<button type="button" class="bib-letra" data-letra="%s" aria-pressed="false">%s</button>' % (l, l)
                     for l in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    return ('<form class="bib-busca" role="search" action="%s" onsubmit="return false">%s</form>'
            '<nav class="bib-az" id="bibAZ" aria-label="Términos por letra">'
            '<button type="button" class="bib-letra bib-letra-todas" data-letra="" aria-pressed="true">Todas</button>%s</nav>'
            % (BIB_TERMINOS, caja, letras))


def bib_cuerpo():
    """Las colecciones, las Preguntas Frecuentes y la rejilla de términos de la Biblioteca (Ronda 26D)."""
    import auditor_bento
    ico = auditor_bento.ico
    bib = {b[0]: b for b in BIBLIOTECA}
    faltan = [b[0] for b in BIBLIOTECA if b[0] not in [c[0] for c in BIB_COLECCIONES] + [BIB_FAQ]]
    if faltan:
        raise SystemExit('apartados.py: la Biblioteca no tiene colección para %s (BIB_COLECCIONES)' % ', '.join(faltan))
    tarjetas = '\n'.join(
        '          <a class="bib-col" href="%s" style="--acento:%s"><span class="bib-col-ico">%s</span>'
        '<span class="bib-col-nom">%s</span><span class="bib-col-lema">%s</span><span class="bib-col-desc">%s</span>'
        '<span class="bib-col-ir">Abrir %s</span></a>'
        % (c[0], c[3], ico(c[2], 26), c[1], bib[c[0]][3], bib[c[0]][4], ico('flecha', 16)) for c in BIB_COLECCIONES)
    faq = bib[BIB_FAQ]
    return ('<div class="bib-cols">\n%s\n        </div>\n'
            '        <a class="bib-faq" href="%s">%s<span><b>%s.</b> %s. %s</span><span class="bib-col-ir">Abrir %s</span></a>'
            % (tarjetas, BIB_FAQ, ico('ayuda', 24), faq[2], faq[3], faq[4], ico('flecha', 16)))


def bib_base():
    """«La base de datos, en números» (Ronda 35): los conteos de monetizacion.contadores(), los mismos del bloque «La base,
    contada» que tuvo Servicios. Ninguna cifra se escribe aquí: cada una se cuenta de su archivo al generar."""
    # La llamada va en <b> y dice «Abrir»: por_auditor_html() toma de ahí la pregunta y, como es genérica, usa el
    # título de la página destino; así ninguna liga al chat lleva una cifra como pregunta.
    import auditor_bento
    import monetizacion
    cont = monetizacion.contadores()
    if not cont:
        raise SystemExit('apartados.py: monetizacion.contadores() no trae conteos para la Biblioteca')
    fichas = '\n'.join(
        '          <a class="bib-base-n" href="%s">\n'
        '            <span class="bib-base-cifra">%s</span>\n'
        '            <span class="bib-base-et">%s</span>\n'
        '            <span class="bib-base-fu">%s. Fuente: %s</span>\n'
        '            <span class="bib-col-ir"><b>Abrir</b> %s</span>\n'
        '          </a>' % (liga, format(v, ','), html.escape(et[0].upper() + et[1:]), html.escape(op[0].upper() + op[1:]), html.escape(fu),
                           auditor_bento.ico('flecha', 16))
        for _, v, et, op, fu, _url, liga in cont)
    return ('<div class="bib-base">\n%s\n        </div>\n'
            '        <p class="bib-base-nota">Son conteos de los archivos de la plataforma al generar esta página (<span class="est-chip est-derivado">auditada</span>), '
            'salvo los derechohabientes del ISSSTE, que son la cifra de su Anuario (<span class="est-chip est-oficial">oficial</span>); '
            'cada uno dice de qué documento sale. <a href="base-al-dia.html">Cómo se alimenta la base</a></p>') % fichas







def simulador():
    """Reparte el presupuesto, desde cero (propuesta de Astra, punto 6;
    entrega 4, 10-10-2026). Lo pinta assets/auditor/js/simulador-cero.js; el
    ejemplo oficial sale de investigaciones/simulador/cgpe2027-cuadro-ii6.json,
    que escribe herramientas/extraer_simulador.py desde el PDF."""
    ej = json.load(open(os.path.join(RAIZ, 'investigaciones', 'simulador', 'cgpe2027-cuadro-ii6.json'), encoding='utf-8'))
    datos = json.dumps(ej, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return {
        'archivo': 'simulador-presupuesto.html', 'menu': 'Reparte el presupuesto', **HERR_SITIO,
        'padre3': ('herramienta-calculadora.html', 'Calculadora Cívica'),
        'icono': '🧮', 'titulo': 'Reparte el presupuesto, desde cero', 'lema': 'Tú pones las cifras; el ejemplo oficial, Hacienda',
        'entrada': ('Un simulador que empieza en $0. Agrega lo que entra y a dónde va, reparte, compara dos escenarios y descarga la cuenta. '
                    'Si quieres partir de cifras reales, carga el ejemplo oficial: el presupuesto aprobado de 2026 o el estimado de 2027, '
                    'renglón por renglón, del cuadro II.6 de los Criterios Generales de Política Económica 2027.'),
        'scripts': ['simulador-cero.js'],
        'secciones': [{
            'id': 'simulador', 'titulo': 'El simulador', 'texto': '', 'sin_cab': True, 'tarjetas': [],
            'bloque': ('<div class="sz" id="simCero">\n'
                       '          <noscript><p>El simulador necesita JavaScript.</p></noscript>\n'
                       '        </div>\n'
                       '        <script type="application/json" id="simEjemplo">%s</script>' % datos),
        }],
        'pie_extra': herr_otras('herramienta-calculadora.html'),
    }


# Servicios de investigacion (propuesta de Astra, puntos 9 a 11; entrega 6,
# 10-10-2026). Los Servicios son trabajo a la medida que se cotiza; el Pase
# del Auditor que convivia con ellos se retiro el 24-10-2026 (decision del
# autor). La pagina queda lista para el lanzamiento: el
# formulario arma la solicitud en el navegador (servicios.js) y no envia ni
# guarda nada mientras no haya canal. Para abrirlo, pon aqui la direccion
# (por ejemplo 'mailto:investigaciones@tu-dominio.mx') y corre sello.py.
CANAL_SOLICITUD = ''

# Quién puede pedir un servicio hoy (decisión del autor, 19-11-2026: «los
# servicios digamos que ya operan para aquellos usuarios que tienen código
# vigente y pueden usar la plataforma»). 'codigo': operan para quien tiene un
# código de acceso vigente (acceso.py); el formulario lo revisa en el
# navegador antes de enviar (servicios.js) y el chat lo dice
# (servicios_fichas.py y asistente_servicios.py). '' los deja «con el lanzamiento». Cambiarlo
# cambia todos los avisos de Servicios a la vez.
SERVICIOS_OPERAN = 'codigo'
CON_CODIGO = 'con un código de acceso vigente'

# Reestructura de la pestaña (pedido del autor, 07-11-2026: «reestructura la
# pestaña de servicios de forma profesional, fácil de consumir, para la
# atracción de nuestros clientes… tomando en cuenta también el modelo de
# negocios y los nueve bloques»). La página sigue el lienzo de
# docs/MODELO-DE-NEGOCIO.md: propuesta de valor (portada), segmentos
# (PERFILES, por carrera y especialidad), la oferta en tres líneas (LINEAS),
# relaciones (FORMAS), ingresos (GRATIS_PAGO y «Cuánto cuesta»), recursos y
# actividades (DIFERENCIA y PROCESO), y el lienzo completo a la vista (LIENZO).
# Ninguna cifra se escribe aquí: «Por qué revisar antes de pagar» las lee de
# fraude.cifras(), con su chip y su fuente. Los ids de SERVICIOS no cambian:
# otras páginas y el chat enlazan a #sv-<id> y ?servicio=<id>.
SERVICIOS = [
    # (id, ícono, nombre, qué es, entregable, para quién, línea)
    ('diligencia', '🏢', 'Revisión de un proveedor',
     'Lo que los documentos públicos dicen de una empresa: sus contratos con el gobierno, si está en la lista 69-B del SAT, en el directorio de sancionados o en un informe de la ASF.',
     'Ficha del proveedor con cada hallazgo, su documento y su etiqueta.', 'Empresas, despachos contables y áreas de cumplimiento.', 'prevencion'),
    # 18-11-2026, pedido del autor: «los servicios integrando todo lo nuevo que puede hacer la plataforma». El padrón de
    # contrapartes y su revisión por lote (insp_padron.py, insp-padron-lote.js), como encargo para carteras grandes.
    ('contrapartes', '🗂️', 'Revisión de tu cartera de contrapartes',
     'Tus clientes y proveedores, todos a la vez, contra las listas del SAT (arts. 69, 17-H Bis, 69-B y 69-B Bis), el Directorio de Sancionados, '
     'la OFAC y la ONU, con la cadena de terceros de tus facturas.',
     'Una matriz con una fila por RFC y una columna por lista, ordenada por la señal más seria, cada una con su fundamento. '
     'Hasta 2,000 RFC los revisas tú, en tu navegador y sin Contraseña del SAT.', 'Áreas de cumplimiento y de prevención de lavado (PLD), despachos y tesorerías.', 'prevencion'),
    ('seguimiento', '📡', 'Vigía y seguimiento periódico',
     'Tu cartera de proveedores revisada contra la lista 69-B cada semana, o un tema que cambia (contratos, presupuesto, auditorías) vigilado por ti.',
     'Aviso de cada cambio relevante, con el documento que lo respalda y, en la 69-B, el párrafo y el plazo que aplican.', 'Quien necesita enterarse a tiempo, no meses después.', 'prevencion'),
    ('facturas', '🧾', 'Revisión de facturas por lote',
     'Cientos de facturas (XML) revisadas de una vez: un resumen por proveedor, su cruce con la lista 69-B y las señales que conviene revisar.',
     'Resumen por proveedor con cada señal y su regla. Si prefieres no compartir tus archivos, el lector gratuito hace lo mismo en tu navegador.', 'Despachos contables y áreas de finanzas.', 'prevencion'),
    # 18-11-2026, pedido del autor tras ver una plataforma de nómina: «calcular la nómina… y tener las distinciones entre
    # trabajadores del gobierno, ISSSTE, y trabajadores para empresas, IMSS». Quien calcula la nómina no la audita: aquí se revisa.
    ('nomina', '💼', 'Revisión de nómina',
     'Una segunda mirada a la nómina que ya calculó tu sistema o tu maquilador: los recibos (XML) contra la tarifa del ISR, el subsidio y el salario base de cotización, '
     'las cuotas del IMSS o del ISSSTE contra su ley, quien maquila la nómina contra las listas del SAT, y en la nómina pública, el tope del artículo 127.',
     'Señales por recibo y por trabajador, sin nombres, cada una con su artículo. El lector gratuito revisa un recibo en tu navegador.',
     'Empresas, despachos contables, tesorerías y órganos internos de control.', 'prevencion'),
    # 19-11-2026, propuesta aceptada por el autor («sí, arranca»): gobernanza documental, empezando por el calendario de
    # conservación (insp_conservacion.py); entrega 2, el autodiagnóstico (insp_cumplimiento.py); entrega 3, la matriz de riesgos (insp_riesgos.py).
    ('gobernanza', '🗄️', 'Gobernanza documental y cumplimiento',
     'Qué papeles guarda tu empresa, hasta cuándo y con qué ley: tu calendario de conservación por tipo de documento (fiscal, mercantil, laboral, '
     'seguridad social, prevención de lavado y datos personales), con lo que ya toca destruir y cómo hacerlo sin incumplir.',
     'Calendario por tipo de documento, cada plazo con su artículo y la regla del plazo más largo, y el protocolo para bloquear y suprimir los datos '
     'personales al vencer. Tu primer calendario lo sacas tú, en tu navegador.',
     'Empresas, despachos contables, áreas de cumplimiento, de recursos humanos y de archivo.', 'prevencion'),
    ('radiografia', '🗳️', 'Radiografía de tu municipio o de tu estado',
     'Lo que los documentos públicos dicen de un gobierno, en un solo documento: lo que le entra y lo que gasta, su deuda, su inversión, lo que dejó por aclarar ante la ASF en su estado y lo que no cuadra entre un portal y otro.',
     'Documento estándar, sin opinión: cada cifra con su documento y su etiqueta, y lo que falta, con el nombre de quien lo debe. Es el mismo para quien lo pida.',
     'Candidaturas de cualquier partido, medios locales, cámaras empresariales y organizaciones.', 'electoral'),
    ('temporada', '📰', 'Licencia de temporada para redacciones',
     'El verificador de notas y la memoria de promesas para tu redacción durante la campaña: cada promesa de gasto, con su fecha, seguida hasta el Presupuesto, la Cuenta Pública y la ASF.',
     'Acceso de temporada, acompañamiento en noches de debate y el cotejo de cada cifra contra su documento.',
     'Medios locales y nacionales, y equipos de datos.', 'electoral'),
    ('entrega', '🤝', 'Lo que recibes: kit de entrega-recepción',
     'Para el gobierno que entra y para su cabildo: lo que los documentos públicos dicen de lo que recibe, antes de firmar la entrega-recepción.',
     'Radiografía del gobierno que recibes, la lista de lo que falta con quién lo debe, y un taller para leer el presupuesto.',
     'Presidencias municipales electas, regidurías, síndicos y equipos de transición.', 'electoral'),
    ('revision', '📄', 'Revisión documental puntual',
     'Una pregunta delimitada, revisada contra los documentos públicos que la responden.',
     'Hallazgos, fuentes y límites de la revisión.', 'Periodistas, organizaciones, despachos y empresas.', 'investigacion'),
    ('expediente', '🗂️', 'Expediente de investigación',
     'Un caso completo: quién, cuánto, cuándo y qué documento lo acredita.',
     'Cronología, documentos, relaciones verificadas y análisis de inconsistencias.', 'Medios, organizaciones, regidurías, congresos y equipos profesionales.', 'investigacion'),
    ('capacitacion', '🎓', 'Talleres y capacitación',
     'Talleres con casos mexicanos reales: «Documentar para sancionar» (las 20 matrices de la ASF), facturas y la lista 69-B, y cómo leer el presupuesto.',
     'Taller con su material, ejercicios con casos de la base y el uso del Modo Inspector.', 'Universidades, despachos, órganos de control, organizaciones y dependencias.', 'formacion'),
    ('licencia', '🔑', 'Licencia de las herramientas',
     'El uso de las herramientas y los datos de la plataforma dentro de tu institución.',
     'Licencia de uso, adaptación y acompañamiento.', 'Dependencias de gobierno, universidades, medios y organizaciones.', 'investigacion'),
    # 20-11-2026, pedido del autor: «integra nuestros simuladores como servicios también». Los simuladores de la
    # Calculadora Cívica, de Megaobras, de Costo Ambiental y de la Enciclopedia, como encargo: la cuenta la hace
    # el simulador, con su artículo; el encargo es correrla con tu caso y documentarla.
    # 20-11-2026, el autor: «en el simulador también me refería al estado de cuenta cívico, ambiental, nómina, predial, laboral».
    ('simulacion', '🧮', 'Simulación de tu caso',
     'Tu caso pasado por los simuladores de la plataforma, con tus números: tu estado de cuenta cívico y tu estado de cuenta ambiental, '
     'tu nómina completa (lo que te retienen, lo que pone el patrón al IMSS e INFONAVIT o al ISSSTE y FOVISSSTE, y el costo de la plaza), '
     'tu finiquito o tu liquidación, tu impuesto predial y el ISR al vender una casa o un terreno o al ganar en la bolsa, cada paso con su artículo.',
     'Memoria de cálculo por escenario: cada paso con su artículo y su etiqueta, lo que el simulador no calcula y los escenarios que comparaste, '
     'y tus estados de cuenta con folio y huella. Cada simulador lo usas tú, en tu navegador y sin Contraseña del SAT.',
     'Personas, despachos contables, áreas de recursos humanos y de nómina, inmobiliarias y notarías.', 'simuladores'),
    ('escenarios', '📈', 'Escenarios del presupuesto y de las obras',
     'Qué pasa si…: el presupuesto repartido de otra forma, una cifra de otro año traída a pesos de hoy, lo que cuestan las megaobras en el tiempo '
     'y en tu bolsillo, el reloj de la deuda y la inversión ambiental, con las cifras oficiales de la base.',
     'Un escenario documentado: los supuestos que tú eliges, separados de las cifras oficiales, la operación de cada resultado y lo que el '
     'escenario no dice. Es un ejercicio, no un pronóstico.',
     'Candidaturas, regidurías y congresos, medios, universidades y organizaciones.', 'simuladores'),
]

# Ronda 49 (28-11-2026, decisión del autor: «como se hizo en Servicios y Planes… esas cuatro quedaran como tarjetas autónomas
# independientes… ya en una nueva página dentro de la plataforma… vinculado al modo Ciudadano»). La portada de la Biblioteca
# (diccionario.html) enseña cuatro tarjetas (BIB_PARTES) y cada una abre su página: las colecciones, la base en números, los
# términos del Diccionario y «De la consulta al encargo» (18-11-2026: los servicios que se apoyan en la Biblioteca). El
# contenido de cada página es el mismo bloque que vivía en la portada (bib_cuerpo(), bib_base(), la rejilla de
# biblioteca-portada.js y las tarjetas de SERVICIOS): no se copia ni se escribe una cifra. Las anclas viejas de la portada
# (#apartados, #base, #terminos, #servicios) se mandan solas a su página (hash_a_pagina).
def bib_partes_nav(actual):
    """La barra al pie de cada página de la Biblioteca nacida de la portada: las cuatro tarjetas, sin emojis."""
    import auditor_bento
    return ('<nav class="bib-nav" aria-label="%s">\n'
            '        <a class="bib-nav-tit" href="diccionario.html">%s</a>\n'
            '        <div class="bib-nav-fila">\n%s\n        </div>\n      </nav>' % (BIB_NOMBRE, BIB_NOMBRE, '\n'.join(
                '          <a class="bib-nav-a" href="%s"%s>%s<span>%s<small>%s</small></span></a>'
                % (b[0], ' aria-current="page"' if b[0] == actual else '', auditor_bento.ico(b[3], 20), b[2], b[5]) for b in BIB_PARTES)))


def bib_paginas():
    """La portada de la Biblioteca en cuatro tarjetas y las cuatro páginas que abren (Ronda 49)."""
    import auditor_bento
    import monetizacion
    ico = auditor_bento.ico
    terminos = ('<p class="bib-cuenta" id="bibCuenta" role="status"></p>\n'
                '        <div class="bib-terminos" id="bibTerminos" aria-live="polite"></div>\n'
                '        <button type="button" class="bib-mas" id="bibMas" hidden>Ver más términos</button>\n'
                '        <noscript><p class="bib-vacio">El buscador necesita JavaScript. <a href="glosario.html">Abre el Diccionario completo</a>.</p></noscript>')
    # Lo que trae cada página: (línea de su tarjeta, título, entrada, la sección con su contenido, lo que suma a la página).
    partes = {
        'apartados': (
            'El Diccionario, las Referencias, el Marco Legal Hacendario, los Expedientes de control interno y las Preguntas Frecuentes: '
            'los %d apartados de consulta, cada uno con su página.' % len(BIBLIOTECA),
            'Las colecciones de la Biblioteca',
            'Los apartados de consulta de la Biblioteca: el <b>Diccionario</b>, las <b>Referencias</b>, el <b>Marco Legal Hacendario</b>, '
            'el <b>Centro de Investigaciones</b> (Auditorías en imágenes y Expedientes de control interno) y las <b>Preguntas Frecuentes</b>. Elige una: cada colección abre su propia página.',
            {'tarjetas': [], 'bloque': bib_cuerpo()}, {}),
        'base': (
            'Los %d conteos de la base de datos, cada uno con su operación, su fuente y la liga a donde se revisa.' % len(monetizacion.contadores()),
            'La base de datos, en números',
            'Lo que hoy puedes consultar en la plataforma, contado de sus propios archivos al generar esta página. '
            'Cada tarjeta dice de dónde sale su cifra y lleva a donde se revisa.',
            {'tarjetas': [], 'bloque': bib_base()}, {}),
        'terminos': (
            'Todos los términos hacendarios en fichas: busca una palabra o elige una letra, y cada ficha abre su término con su fundamento.',
            'Los términos del Diccionario',
            'Busca una palabra o elige una letra. Cada ficha abre su término en el Diccionario, con su fundamento.',
            {'tarjetas': [], 'bloque': terminos},
            {'cab_bloque': bib_buscador(), 'scripts': ['audit-database.js', 'biblioteca-portada.js']}),
        'servicios': (
            'Los %d servicios de Auditavisión que se apoyan en esta Biblioteca. La consulta sigue siendo gratis; el encargo es que lo hagamos por ti.' % len(SERVICIOS),
            'De la consulta al encargo',
            'Los servicios de Auditavisión se apoyan en esta Biblioteca: cada uno dice qué términos del Diccionario, qué Referencias y '
            'qué leyes lo sostienen. La consulta sigue siendo gratis; el encargo es que lo hagamos por ti.',
            {'tarjetas': [(x[1], x[2], x[3], 'servicio-%s.html' % x[0], None, None) for x in SERVICIOS]}, {}),
    }
    faltan = [b[1] for b in BIB_PARTES if b[1] not in partes]
    if faltan or len(partes) != len(BIB_PARTES):
        raise SystemExit('apartados.py: la Biblioteca no tiene página para %s (bib_paginas)' % ', '.join(faltan or sorted(partes)))
    tarjetas = '\n'.join(
        '          <a class="bib-col bib-parte" href="%s" style="--acento:%s"><span class="bib-col-ico">%s</span>'
        '<span class="bib-col-nom">%s</span><span class="bib-col-lema">%s</span>'
        '<span class="bib-col-ir">Abrir %s</span></a>'
        % (b[0], b[4], ico(b[3], 26), b[2], b[5], ico('flecha', 16)) for b in BIB_PARTES)
    # Ronda 99H (decisión del autor): la banda del Centro de Investigaciones ya no se repite en la portada: vive dentro de
    # «Las colecciones» y en la barra lateral. El buscador rápido y sus dos accesos suben al encabezado.
    DICCIONARIO['cab_bloque'] = bib_busca_portada()
    DICCIONARIO['secciones'] = [{
        'id': 'tarjetas', 'titulo': 'Las cuatro puertas de la Biblioteca', 'texto': '',
        'tarjetas': [], 'bloque': '<div class="bib-cols bib-partes">\n%s\n        </div>%s' % (tarjetas, bib_historia())}]
    DICCIONARIO['hash_a_pagina'] = dict(DICCIONARIO['hash_a_pagina'], **{b[1]: b[0] for b in BIB_PARTES})
    paginas = []
    for b in BIB_PARTES:
        # Ronda 68 (decisión del autor): la descripción que llevaba la tarjeta de la portada es la entrada de su página.
        entrada, titulo, _, seccion, mas = partes[b[1]]
        paginas.append(dict({
            'archivo': b[0], 'menu': b[2], 'menu_archivo': 'aprende.html', 'padre': ('aprende.html', 'Aprende'),
            'padre2': ('diccionario.html', BIB_NOMBRE), 'icono': '📚',
            'sin_icono_lema': True, 'cab_extra': 'bib-cab',
            'titulo_doc': '%s · %s · Auditavisión' % (b[2], BIB_NOMBRE),
            'titulo': titulo, 'lema': '', 'entrada': entrada,
            'descripcion': re.sub(r'<[^>]+>', '', entrada),
            'estilos': ['biblioteca-portada.css'], 'scripts': [],
            'pie_extra': bib_partes_nav(b[0]),
            'secciones': [dict({'id': b[1], 'titulo': titulo, 'texto': '', 'sin_cab': True}, **seccion)],
        }, **mas))
    return paginas


BIB_PAGINAS = bib_paginas()

# Cómo se cobra cada servicio (reestructura del 11-11-2026). Aquí va la forma
# de cobro, nunca un monto: las tarifas salen de los pilotos (monetizacion.py)
# y no se inventan (AGENTS §2). Cada servicio necesita su renglón.
COBRO = {
    'diligencia': 'Precio fijo por ficha',
    'contrapartes': 'Precio por cartera, según cuántos RFC',
    'seguimiento': 'Suscripción mensual, según cuántos RFC vigilas',
    'facturas': 'Precio por lote, según su tamaño',
    'nomina': 'Precio por periodo de nómina, según cuántos recibos',
    'gobernanza': 'Precio fijo por calendario, según cuántos tipos de documento',
    'radiografia': 'Precio fijo y público por documento: el mismo para todos',
    'temporada': 'Precio por temporada',
    'entrega': 'Precio fijo por gobierno',
    'revision': 'Cotización por escrito',
    'expediente': 'Cotización por escrito',
    'capacitacion': 'Precio por taller',
    'licencia': 'Convenio anual',
    'simulacion': 'Precio fijo por escenario, según cuántos simuladores',
    'escenarios': 'Precio fijo por escenario documentado',
}

# Cuatro familias (reestructura del 11-11-2026, pedido del autor: «haz la
# reestructura de la pestaña»). La segunda es nueva: lo que solo esta
# plataforma tiene junto (el territorio, la memoria de promesas y el
# verificador), ordenado alrededor del calendario electoral.
LINEAS = [
    ('prevencion', '🛡️', 'Prevención de fraude y de lavado de dinero', 'Antes de pagar, de firmar o de aceptar a un cliente: saber con quién tratas.'),
    ('electoral', '🗳️', 'Temporada electoral', 'Antes de votar, de prometer o de recibir un gobierno: sus números, con su documento. El mismo servicio y el mismo precio para todos.'),
    ('formacion', '🎓', 'Formación', 'Para que tu equipo, tus alumnos o tu dependencia lo hagan por su cuenta.'),
    ('investigacion', '🔎', 'Instituciones e investigación a la medida', 'Cuando una pregunta necesita documentos cruzados, o tu institución quiere las herramientas dentro.'),
    ('simuladores', '🧮', 'Simuladores a tu medida', 'Tu caso o tu pregunta pasados por los simuladores de la plataforma: cada paso con su artículo, y lo que no calcula, dicho.'),
]

# El calendario de la página: (cuándo, qué abre, texto). Las fechas salen de
# asistente_legislativo.py (LGIPE, art. 22) y asistente_judicial.py.
CALENDARIO = [
    ('Hoy', 'La consulta y las herramientas', 'Gratis: el Auditor, el Planisferio, el padrón de contrapartes con la revisión por lote, la lista 69-B, el lector de facturas y de nómina, el verificador de notas y los simuladores.'),
    ('Hoy, %s' % CON_CODIGO if SERVICIOS_OPERAN else 'Con el lanzamiento', 'Prevención, talleres y encargos', 'El Vigía con aviso, la ficha del proveedor, la revisión de tu cartera, los lotes de facturas y de nómina, los talleres, las simulaciones a tu medida y las cotizaciones.'),
    ('Antes del 6 de junio de 2027', 'Radiografías y licencia de temporada', 'Ese domingo se eligen la Cámara de Diputados, gubernaturas, congresos locales y ayuntamientos. '
     'Cada promesa de gasto de campaña entra a la memoria de promesas, con su fecha.'),
    ('Después de la elección', 'Lo que recibes', 'El kit de entrega-recepción y el taller para leer el presupuesto, para los gobiernos y cabildos que entran.'),
]

# A quién servimos, por carrera y especialidad (pedido del autor, 02-11-2026:
# «qué ofrecemos hacia esos sectores y en qué consisten»; 07-11-2026: «la de
# carreras y especialidades»). Cada perfil: quién es, su reto (con la ley que
# lo obliga cuando la hay), los servicios que lo atienden y las aplicaciones
# gratuitas con las que puede empezar hoy. Una liga gratuita que deje de
# existir detiene la generación (servicios()).
PERFILES = [
    ('🧮', 'Contaduría y despachos contables', 'Contadoras y contadores públicos, fiscalistas y despachos.',
     'Si un proveedor sale definitivo en la lista 69-B, sus facturas «no producen ni produjeron efecto fiscal alguno» (CFF, art. 69-B) y tu cliente tiene que acreditar la operación o corregir.',
     ['facturas', 'nomina', 'contrapartes', 'seguimiento', 'diligencia', 'gobernanza', 'simulacion'],
     [('herramienta-inspector-efos.html', 'Busca un RFC en la lista 69-B'), ('herramienta-inspector-factura.html', 'Lee una factura sin subirla'),
      ('herramienta-inspector-resultados.html', 'Revisa un estado de resultados')]),
    ('⚖️', 'Derecho y cumplimiento', 'Abogadas y abogados corporativos, oficiales de cumplimiento y prevención de lavado (PLD).',
     'Conocer a tu cliente y a tu proveedor en actividades vulnerables (LFPIORPI) y llegar a una negociación o a un litigio con los documentos públicos ya reunidos.',
     ['contrapartes', 'diligencia', 'expediente', 'seguimiento', 'gobernanza'],
     [('herramienta-inspector-padron.html', 'Revisa a tu contraparte'), ('contratos-publicos.html', 'Contratos públicos de una empresa')]),
    ('🔍', 'Auditoría, control interno y auditoría forense', 'Auditores externos e internos, órganos internos de control y despachos de auditoría.',
     'Formarse y practicar con casos mexicanos: cómo documenta la ASF una irregularidad para que se pueda sancionar, y dónde se repite cada año.',
     ['capacitacion', 'revision'],
     [('aprende-auditoria.html', 'Cómo se audita'), ('informes-documentar-para-sancionar.html', 'Las 20 matrices de la ASF'),
      ('herramienta-inspector-asf.html', 'Auditorías de la ASF')]),
    ('📰', 'Periodismo e investigación', 'Reporteras, reporteros, editores y equipos de datos.',
     'Cotejar rápido una cifra antes de publicarla y tener a la mano el documento que la sostiene, para no exponerse a una réplica.',
     ['temporada', 'revision', 'expediente', 'escenarios'],
     [('herramienta-inspector-nota.html', 'Contrasta una nota'), ('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor')]),
    ('🗳️', 'Candidaturas y equipos de campaña', 'De cualquier partido, coalición o candidatura independiente.',
     'Proponer con los números reales de tu municipio o de tu estado, y no con los que circulan. El mismo documento y el mismo precio para todas las candidaturas, con factura y sin cortesías.',
     ['radiografia', 'escenarios', 'capacitacion'],
     [('planisferio.html', 'El Planisferio'), ('noticias-seguimiento.html#promesas', 'La memoria de promesas')]),
    ('🏛️', 'Regidurías, congresos y su asesoría', 'Regidoras, regidores, diputaciones locales y su equipo técnico, de cualquier partido.',
     'Llegar a una sesión de cabildo o a la revisión de una cuenta pública con los documentos ya cruzados. El mismo servicio y la misma regla para todos los partidos.',
     ['entrega', 'expediente', 'seguimiento', 'escenarios'],
     [('herramienta-inspector-entes.html', 'El Auditor de entes'), ('planisferio.html', 'El Planisferio')]),
    ('🎓', 'Universidades y academia', 'Contaduría, Derecho, Economía, Administración y políticas públicas, Ciencia política y Periodismo.',
     'Enseñar a leer el presupuesto y a fiscalizar con datos reales y citables, en clase, en un servicio social o en una tesis.',
     ['capacitacion', 'licencia', 'escenarios', 'simulacion'],
     [('diccionario.html', 'La Biblioteca del Erario'), ('planisferio.html', 'El Planisferio')]),
    ('📋', 'Gobiernos y dependencias', 'Tesorerías, contralorías y áreas de transparencia.',
     'Capacitar a su personal con las observaciones que la ASF repite, y revisar su nómina contra la Ley del ISSSTE y el tope del artículo 127. '
     'Nunca a cambio de retirar, suavizar o retrasar lo que publicamos (política de independencia).',
     ['capacitacion', 'nomina', 'licencia'],
     [('herramienta-inspector-asf.html', 'Auditorías de la ASF'), ('aprende-auditoria.html', 'Cómo se audita')]),
    # Ronda 7 (22-11-2026, pedido del autor: «hacia qué entes o personas va dirigido… justificando la razón»).
    ('🏢', 'Empresas y áreas de compras', 'Compras, tesorería y dirección de empresas que le compran a otras o le venden al gobierno.',
     'Antes de pagar o de firmar: saber si tu proveedor está en la lista 69-B del SAT (CFF, art. 69-B) o en el Directorio de Proveedores '
     'Sancionados, y qué contratos públicos trae, con su documento.',
     ['contrapartes', 'facturas', 'diligencia', 'seguimiento'],
     [('herramienta-inspector-padron.html', 'Revisa a tu contraparte'), ('contratos-publicos.html', 'Contratos públicos de una empresa')]),
    ('🙋', 'Ciudadanía', 'Cualquier persona que paga impuestos, predial o renta y quiere saber qué se hace con su dinero.',
     'La consulta es libre y lo seguirá siendo: el chat, el Planisferio y los simuladores (tu predial con la ley de tu municipio, lo que te '
     'retienen) no se cobran. Por encargo, solo si quieres ir más a fondo.',
     ['simulacion', 'escenarios', 'expediente'],
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('herramienta-calculadora-predial.html', 'Tu impuesto predial')]),
]

# El nombre corto de cada perfil, para su pestaña (en el orden de PERFILES).
PERFILES_CORTO = ['Contaduría', 'Derecho y PLD', 'Auditoría', 'Periodismo', 'Candidaturas', 'Regidurías y congresos', 'Universidades', 'Gobiernos',
                  'Empresas', 'Ciudadanía']

# Por qué revisar antes de pagar: claves de fraude.cifras(). Se leen de ahí
# con su valor, su chip y su fuente; nunca se copian.
POR_QUE = ['oculta', 'empresas', 'definitivos', 'condusef_t1']

# Fraude y lavado de dinero, como discurso de venta (pedido del autor,
# 11-11-2026: «no vi la parte de fraudes, prevención de lavado de dinero»).
# Las cifras se leen de fraude.cifras(); la ley, de lo que ya cotejó
# metodologia_auditoria.py (LFPIORPI, arts. 17 y 18) y del CFF, art. 69-B.
# **Nunca se dice que la plataforma «evita el fraude» ni que cumple por el
# cliente**: da señales para revisar, con su documento.
RIESGO_CIFRAS = ['fraude_empresas', 'oculta_empresas', 'definitivos']
# (ícono, riesgo, lo que te pide la ley o lo que pasa, lo que hacemos, servicios, liga gratuita)
RIESGOS = [
    ('🧾', 'Facturas de empresas fantasma',
     'Si tu proveedor queda definitivo en la lista 69-B del SAT, sus facturas «no producen ni produjeron efecto fiscal alguno» (CFF, art. 69-B): '
     'te toca acreditar la operación o corregir.',
     'Buscamos cada RFC en la lista completa, leemos tus facturas por lote y el Vigía compara la lista cada semana.',
     ['facturas', 'seguimiento'], ('herramienta-inspector-efos.html', 'Busca un RFC, gratis')),
    ('🧺', 'Lavado de dinero: conoce a tu cliente y a tu proveedor',
     'Si haces una actividad vulnerable, la ley te obliga a identificar a tu cliente, a su beneficiario controlador si es una empresa, '
     'y a guardar los documentos (LFPIORPI, arts. 17 y 18).',
     'Revisamos tu cartera completa contra las listas del SAT, el directorio de sancionados, la OFAC y la ONU, y reunimos lo que los documentos públicos '
     'dicen de cada empresa: sus contratos con el gobierno y la ASF. '
     'Complementa tu expediente; no lo sustituye ni presenta tus avisos.',
     ['contrapartes', 'diligencia', 'expediente'], ('aprende-auditoria.html#met-lavado', 'Qué es una actividad vulnerable')),
    ('🕵️', 'Fraude: las señales, antes de pagar',
     'Casi ningún delito contra una empresa llega a una fiscalía. Lo que no revisas antes, rara vez se recupera después.',
     'Te damos señales con su regla: compras partidas, facturas que no cuadran con la ley y un estado de resultados que no cierra. '
     'Y un taller de control interno con casos mexicanos. En la nómina, una segunda mirada a lo que calculó tu sistema.',
     ['revision', 'nomina', 'capacitacion'], ('aprende-auditoria.html#met-fraude', 'El triángulo del fraude')),
]
RIESGO_LIMITE = ('No decimos que evitamos el fraude ni que cumplimos por ti. Te damos señales para revisar, cada una con su documento, '
                 'y te decimos lo que falta. Una señal no es una irregularidad, y una acusación no es una condena.')

# Relaciones con clientes (bloque 4 del lienzo).
FORMAS = [
    ('🙋', 'Por tu cuenta', 'Gratis, siempre',
     'La Enciclopedia, el Planisferio, el Noticiero, el Auditor y sus cuatro modos, los estados de cuenta, el dictamen, buscar un RFC en la 69-B y leer una factura.',
     'enciclopedia-auditavision.html', 'Empieza a consultar'),
    ('🤝', 'Por encargo', 'Se cotiza por escrito',
     'Una persona investiga por ti: revisión puntual, expediente, ficha de proveedor o revisión de facturas por lote.',
     '#solicitud', 'Pide una cotización'),
    ('🏢', 'Para tu institución', 'Talleres y licencias',
     'Acompañamiento dedicado: talleres con casos reales y licencia de las herramientas para tu equipo.',
     'servicios-cotiza.html?servicio=capacitacion#solicitud', 'Agenda un taller'),
]

# La línea que no se cruza (docs/PLAN-IMPLEMENTACION.md §2).
GRATIS_PAGO = [
    ('La información pública', 'Gratis, siempre', 'Nunca se cobra'),
    ('Buscar un RFC en la 69-B, leer una factura, el dictamen', 'Gratis, siempre', 'Nunca se cobra'),
    ('El trabajo: que una persona investigue, revise o enseñe por ti', 'Lo haces tú con las herramientas', 'Servicio cotizado'),
    ('La memoria: tu cartera de proveedores guardada', 'En tu navegador (Mi Auditavisión)', 'Con el Vigía' + (', %s' % CON_CODIGO if SERVICIOS_OPERAN else ', al abrir')),
    ('El aviso: enterarte cuando algo cambia', 'Lo revisas tú cuando quieras', 'Con el Vigía' + (', %s' % CON_CODIGO if SERVICIOS_OPERAN else ', al abrir')),
    ('El cómputo: lotes grandes de facturas', 'Hasta 500 facturas, en tu navegador', 'Servicio cotizado'),
    ('Tu cartera contra todas las listas', 'Hasta 2,000 RFC, en tu navegador', 'Servicio cotizado'),
]

DIFERENCIA = [
    ('🧾', 'Cada cifra con su documento', 'Y una de tres etiquetas: oficial, derivado o pendiente. Lo que no se puede sostener se dice, no se rellena.'),
    ('🌐', 'Miramos hacia afuera', 'A tu proveedor y al dinero público: la lista 69-B, los contratos de ComprasMX, la ASF y el DOF, cruzados en un solo lugar.'),
    ('🔒', 'Tus archivos no se suben', 'Las facturas y los estados de resultados se leen en tu navegador. No te pedimos tu contraseña del SAT.'),
    ('🆕', 'Una IA que no inventa', 'Redacta solo con las fichas de la base, y cada cifra de su respuesta se coteja: la que no aparece, se tira.'),
    ('⚖️', 'Las mismas reglas para todos', 'Para cada cliente, cada partido y cada gobierno. Quien encarga define la pregunta, no la respuesta.'),
    ('🗃️', 'Memoria que no se borra', 'Cada documento que respalda un dato queda con su huella digital (SHA-256), aunque después lo cambien o lo retiren.'),
]

# El lienzo de los nueve bloques (docs/MODELO-DE-NEGOCIO.md), dicho al
# cliente. El orden es el del lienzo; `area` es su lugar en la cuadrícula.
LIENZO = [
    ('socios', '8', 'Aliados', 'Buscamos universidades, organizaciones civiles, despachos y medios. Los proveedores de tecnología (hospedaje, base de datos, IA, antispam) no deciden qué se publica.'),
    ('actividades', '7', 'Lo que hacemos', 'Cotejar documentos, cruzarlos, vigilar lo que cambia y explicarlo en sencillo.'),
    ('recursos', '6', 'Con qué lo hacemos', 'La base cotejada con huella digital, el método de tres etiquetas y las herramientas del Modo Inspector.'),
    ('propuesta', '2', 'Lo que te ofrecemos', 'Revisar a tu proveedor y al dinero público con documentos oficiales, y decirte lo que encontramos, lo que falta y quién lo debe.'),
    ('relaciones', '4', 'Cómo te acompañamos', 'Por tu cuenta (gratis), por encargo (una persona investiga por ti) o para tu institución (talleres y licencias).'),
    ('canales', '3', 'Dónde nos encuentras', 'El sitio y el Auditor, el formulario de solicitud y los talleres. Todo funciona desde el celular.'),
    ('segmentos', '1', 'A quién servimos', 'A la ciudadanía, gratis; y a despachos, cumplimiento, auditoría, medios, regidurías, academia y gobiernos.'),
    ('costos', '9', 'Lo que cuesta sostenerlo', 'Las horas de investigación y de revisión, las fuentes, el cómputo de la IA y el hospedaje.'),
    ('ingresos', '5', 'Cómo nos sostenemos', 'Servicios cotizados, talleres, licencias y donaciones. Nunca la información pública ni la publicidad.'),
]

# Las preguntas de Servicios, depuradas (pedido del autor, 21-11-2026: «preguntas que se pueden
# integrar a la parte de abajo como preguntas frecuentes… unificando»): «¿Cobran por la
# información?» y «¿Cuánto tarda y cuánto cuesta?» van en una; «¿Es seguro?», que era su
# sección, va junto a «¿Mis facturas o mis datos se publican?». Nunca un monto.
PREGUNTAS = [
    ('¿Cuánto cuesta y cuánto tarda?', 'La consulta es gratis y lo seguirá siendo: lo que ves en el sitio no se cobra. Se cobra que lo hagamos por ti, '
     'que lo recordemos o que te avisemos: con tokens de pago único o con un plan mensual, a Precio Fundador, y los precios están publicados en '
     'Servicios (iguales para todos). Mientras se activan los pagos en línea, se opera con códigos piloto y promocionales. Un encargo a la medida '
     'se cotiza: antes de empezar recibes por escrito el costo y el plazo; si no te conviene, ahí termina y no pagas nada.'),
    ('¿El entregable es un dictamen o un peritaje?', 'No. Es investigación documental y análisis de indicios: señalamos lo que dicen los documentos públicos y las inconsistencias, sin acusar a nadie. Un encargo que requiera dictamen pericial se cotiza aparte, con su responsable profesional.'),
    ('¿Qué pasa si no encuentran lo que yo esperaba?', 'El entregable lo dice. Quien encarga define la pregunta, no la respuesta, y las conclusiones no se negocian.'),
    ('¿Es seguro? ¿Mis facturas o mis datos se publican?', 'No se publican: tu encargo es confidencial y no decimos quién encargó qué sin su permiso. '
     'Y puedes comprobarlo: tus facturas, nóminas y estados de resultados se leen en tu navegador, no se suben; nunca te pedimos la contraseña del SAT '
     'ni la de tu banco; cada cifra va con su documento y su etiqueta (oficial, auditada o pendiente), y ningún cliente ni donante compra lo que '
     'publicamos. <a href="servicios-por-que.html#diferencia">Más sobre cómo te protegemos ➔</a>'),
    # Ronda 73 (encargo del autor): las alertas por correo (Ronda 72, gratuitas y por tema) no son los avisos del Vigía.
    ('¿Las alertas por correo cuestan? ¿Son lo mismo que los avisos del Vigía?', 'No cuestan, y no son lo mismo. Las alertas por correo son una '
     'suscripción gratuita por tema: te apuntas con tu correo en el Noticiero o en el Centro de Investigaciones, la confirmas con la liga que te llega '
     'y te das de baja en un clic' + ('.' if __import__('alertas').ENVIOS else '; los envíos todavía no empiezan, y su recuadro lo dice.') +
     ' Los «Avisos del Vigía por correo» son otra cosa: la vigilancia de tus propios RFC contra la lista 69-B del SAT, que es parte de los planes '
     'de pago y sigue marcada «(próximamente)». Hoy el Vigía de tus proveedores funciona en tu navegador, en Mi Auditavisión.'),
    ('¿Atienden a gobiernos y a partidos?', 'Sí, con la misma regla para todos: el mismo servicio y el mismo precio, con factura y sin cortesías, y nunca a cambio de cambiar lo que publicamos. En campaña no investigamos por encargo a una candidatura rival. Si quien solicita es parte del caso, se dice en la cotización.'),
    ('¿Cuándo abren?', 'Ya operan para quien tiene un código de acceso vigente: arma tu solicitud y envíala. ¿No tienes código? Pídelo en «Canjea tu código».'
     if SERVICIOS_OPERAN else 'Con el lanzamiento de la plataforma. Ya puedes armar tu solicitud; el envío se activa entonces.'),
]

# Lo que se tomó de la página de WiseCricket (leída el 07-11-2026, pedido del
# autor; docs/FRAUDE-MERCADO-Y-HOSPEDAJE.md §3.1): enseñar el producto con un
# ejemplo, el «hoy contra con nosotros» y un cierre con varias puertas. El
# ejemplo (DEMO) es ficticio y lo dice en la tarjeta: no trae RFC, montos ni
# fechas, porque un dato inventado que parezca real desacredita (AGENTS §2).
# Cada hallazgo cita su artículo, como en la plataforma.
DEMO = {
    'empresa': 'Constructora Ejemplo, S.A. de C.V.',
    'hallazgos': [
        ('1 · Lista 69-B', 'Aparece como presunta. Si queda definitiva, sus facturas «no producen ni produjeron efecto fiscal alguno» '
         'y quien las usó tendría 30 días para acreditar la operación o corregir.', 'CFF, art. 69-B, párrafos quinto y octavo', 'alerta'),
        ('2 · Contratos públicos', 'Tiene contratos con dependencias federales registrados en ComprasMX. Tener contratos no es una irregularidad.',
         'ComprasMX, datos abiertos', 'info'),
        ('3 · Fraccionamiento', 'Señal para revisar: adjudicaciones directas de la misma unidad y partida que en 90 días rebasan el tope del Anexo 9 del PEF.',
         'LAASSP, art. 55; Reglamento, art. 111', 'alerta'),
        ('4 · Lo que esta revisión no dice', 'Si la operación existió ni si hubo un delito: eso lo acredita tu soporte y lo decide la autoridad.',
         'Constitución, art. 20, B, fr. I', 'limite'),
    ],
    'veredicto': 'Dos señales para revisar antes de pagar, cada una con su documento.',
}

ANTES_DESPUES = [
    ('Revisas el portal del SAT RFC por RFC, cuando te acuerdas.', 'Buscas cualquier RFC en la lista 69-B completa, gratis, y el Vigía compara la lista cada semana.'),
    ('Te enteras de que un proveedor quedó definitivo cuando ya llegó la revisión.', 'Con el Vigía de tu cartera (' + ('opera %s' % CON_CODIGO if SERVICIOS_OPERAN else 'abre con el lanzamiento') + '), el aviso llega con el párrafo del 69-B y el plazo que corre.'),
    ('Para saber si una empresa le vende al gobierno, buscas en varios portales.', 'Sus contratos de ComprasMX, sus señales de fraccionamiento y lo que dijo la ASF, en una sola ficha.'),
    ('Para saber si un cliente está en una lista, revisas el SAT, el directorio de sancionados, la OFAC y la ONU por separado.',
     'Una sola ficha por RFC con todas las listas, y tu cartera completa en una matriz que se descarga en CSV.'),
    ('Para revisar tus facturas tienes que entregarlas o dar tu contraseña del SAT.', 'Las lees en tu navegador, hasta 500 a la vez, sin subirlas.'),
    ('Una nota trae una cifra y no sabes si es cierta.', 'La contrastas contra el documento oficial, con su etiqueta: oficial, derivado o pendiente.'),
]

EMPIEZA = [
    ('🔓', 'Gratis', 'Revisa un proveedor', 'Busca su RFC en todas las listas, ahora mismo.', 'herramienta-inspector-padron.html', 'Empezar'),
    ('💬', 'Gratis', 'Pregúntale al Auditor', 'Escribe tu duda como se la dirías a alguien.', 'herramienta-inspector-pregunta.html?modo=inspector', 'Abrir el chat'),
    ('📝', 'Se cotiza', 'Pide una cotización', 'Cuéntanos el caso; recibes costo y plazo por escrito.', '#solicitud', 'Ir al formulario'),
    ('🎓', 'Se cotiza', 'Agenda un taller', 'Para tu despacho, tu órgano de control o tu salón.', 'servicios-cotiza.html?servicio=capacitacion#solicitud', 'Elegir taller'),
]

# La arquitectura de la página de WiseCricket (pedido del autor, 07-11-2026:
# «busco una arquitectura similar… manteniendo nuestros formatos»): portada,
# ejemplo, el revisor, lo que puedes hacer, cómo funciona en tres pasos, hoy y
# con nosotros, la evidencia, para quién, el encargo, la confianza, lo más
# nuevo y un cierre con dos botones. Cada liga se coteja al generar.
REVISOR = {
    'tit': 'Quien paga a proveedores no tiene que ser auditor.',
    'tx': 'Con Auditavisión, quien revisa facturas o da de alta proveedores tiene a la mano lo que un auditor miraría: '
          'la lista 69-B del SAT, los contratos públicos y la factura contra la ley. Tú decides qué hacer con lo que encuentras.',
    'puntos': [('🧾', 'Revisa cada factura contra la ley', 'Régimen, forma de pago, complemento de pago, retención de IVA y lista 69-B.'),
               ('⚖️', 'Explica con fundamento', 'Cada señal trae su artículo y el enlace al documento vigente.'),
               ('🧭', 'Te dice lo que falta', 'Y quién lo debe: lo que no se puede sostener se dice, no se rellena.')],
}

# Lo que puedes hacer: (etiqueta, ícono, título, texto, liga, acceso).
MODULOS = [
    ('Lista 69-B', '🧾', 'Busca cualquier RFC en la lista negra del SAT',
     'Presuntos, definitivos, desvirtuados y sentencias favorables, con el oficio y la fecha de cada publicación.', 'herramienta-inspector-efos.html', 'Gratis'),
    ('Nuevo · Contrapartes', '🪪', 'Revisa a tu contraparte en todas las listas',
     'Una sola ficha por RFC: las listas del SAT, el Directorio de Sancionados, la OFAC, la ONU y sus contratos públicos.',
     'herramienta-inspector-padron.html', 'Gratis'),
    ('Nuevo · Lote', '🗂️', 'Tu cartera completa, en una matriz',
     'Hasta 2,000 RFC, o los terceros de tus facturas XML, en una fila por RFC y una columna por lista. Se descarga en CSV.',
     'herramienta-inspector-padron.html#lote', 'Gratis'),
    ('Nuevo · Nómina', '💼', 'Revisa tu nómina, IMSS o ISSSTE',
     'Lo que te retienen y lo que pone el patrón, y el recibo XML contra la tarifa del ISR y el subsidio, sin subirlo.',
     'herramienta-calculadora-ticket-retienen.html', 'Gratis'),
    ('Nuevo · Deuda', '🏦', 'A quién le debe cada estado',
     'El Registro Público Único de Hacienda, crédito por crédito: el acreedor, la tasa, el destino y la fuente de pago.',
     'planisferio.html?d=deuda', 'Gratis'),
    ('Nuevo · Facturas', '📄', 'Revisa tus facturas contra la ley',
     'Régimen fiscal, método y forma de pago, retención de IVA y lista 69-B, cada señal con su artículo. Hasta 500 XML, sin subirlos.',
     'herramienta-inspector-factura.html', 'Gratis'),
    ('Nuevo · REP', '🔁', 'Empata tus complementos de pago',
     'Carga tus facturas PPD con sus complementos: ves cuáles ya tienen pago registrado, cuánto les queda y cuáles no tienen ninguno.',
     'herramienta-inspector-factura.html', 'Gratis'),
    ('Grupos', '🏢', 'Los grupos y sus filiales',
     'Con qué empresas aparece cada grupo en ComprasMX, por RFC. El vínculo que solo dice la prensa queda pendiente.', 'contratos-publicos.html#grupos', 'Gratis'),
    ('Expedientes', '🗂️', 'Los expedientes de control interno',
     'Cada gran investigación con su bitácora, lo que sigue y lo que falta, al día cada mañana, con folio y huella.', 'expedientes-investigacion.html', 'Gratis'),
    ('Proveedores', '📌', 'Tu cartera de proveedores',
     'Mi Auditavisión guarda tus proveedores y el resumen de tus revisiones en tu navegador, para volver a ellos.', 'herramienta-inspector-mia.html', 'Gratis'),
    ('Contratos', '🏛️', 'Qué le vende al gobierno',
     'Los contratos de ComprasMX de cada empresa, por institución, con su importe y su fecha.', 'contratos-publicos.html', 'Gratis'),
    ('Fraccionamiento', '✂️', 'Señales de compras partidas',
     'Adjudicaciones directas de la misma unidad, empresa y partida que en 90 días rebasan el tope del PEF. Señal para revisar, no irregularidad.',
     'contratos-publicos.html#fraccionamiento', 'Gratis'),
    ('Estados financieros', '📊', 'Revisa tu estado de resultados',
     'Cuadre, estructura, rentabilidad, tendencia, impuestos y deuda, desde un CSV o lo pegado de Excel, en tu navegador.',
     'herramienta-inspector-resultados.html', 'Gratis'),
    ('Vigía', '🔔', 'Vigila tu cartera',
     'Te avisamos cuando un proveedor cambia de situación en la lista 69-B, con el párrafo del artículo y el plazo que corre.', 'servicio-seguimiento.html', 'Con código vigente' if SERVICIOS_OPERAN else 'Con el lanzamiento'),
    ('Investigación', '🔎', 'Un expediente a la medida',
     'Una persona investiga tu pregunta con documentos públicos y te entrega fuentes, etiquetas y límites.', 'servicio-expediente.html', 'Por encargo'),
]

# Cómo funciona: (etapa, título, texto, lo que entra o con qué se cruza).
COMO = [
    ('Paso 1', 'Traes lo que tienes', 'Un RFC, tus facturas en XML, tu estado de resultados o tu pregunta. No te pedimos tu contraseña del SAT.',
     ['RFC', 'XML', 'CSV o Excel', 'Tu pregunta']),
    ('Paso 2', 'Lo cruzamos con documentos', 'Contra la lista 69-B, los contratos de ComprasMX, la ASF, el DOF y la ley vigente, cada uno con su documento.',
     ['Lista 69-B', 'ComprasMX', 'ASF', 'DOF', 'Leyes']),
    ('Paso 3', 'Actúas sobre lo importante', 'Ves primero lo que trae señales, con su artículo, lo que falta y quién lo debe. Si quieres ir más a fondo, lo hacemos por encargo.',
     []),
]

# Lo más nuevo: (fecha, etiqueta, título, texto, liga). Fechas de AGENTS.md.
SV_NOVEDADES = [
    ('18 nov 2026', 'Nuevo · Lote', 'Tu cartera contra todas las listas', 'Hasta 2,000 RFC o los terceros de tus facturas, en una matriz que se descarga en CSV.',
     'herramienta-inspector-padron.html#lote'),
    ('18 nov 2026', 'Contrapartes', 'Revisa a tu contraparte', 'Las listas del SAT, sancionados, la OFAC, la ONU y ComprasMX en una sola ficha por RFC.',
     'herramienta-inspector-padron.html'),
    ('18 nov 2026', 'Nómina', 'La nómina, IMSS o ISSSTE', 'Lo que pone el patrón y el costo de la plaza, y el recibo XML revisado contra la ley.',
     'herramienta-calculadora-ticket-retienen.html'),
    ('18 nov 2026', 'Base al día', 'La base se actualiza sola', 'La 69-B, las listas del padrón y los sancionados, cada semana, con su huella.', 'base-al-dia.html'),
    ('17 nov 2026', 'Deuda', 'A quién le debe cada estado', 'El Registro Público Único, crédito por crédito.', 'planisferio.html?d=deuda'),
    ('17 nov 2026', 'Expedientes', 'Los expedientes de control interno', 'Las grandes investigaciones, hechas de dictámenes, al día cada mañana.',
     'expedientes-investigacion.html'),
    ('17 nov 2026', 'Contratos', 'Los grupos y sus filiales', 'Con qué empresas contrata cada grupo, por RFC.', 'contratos-publicos.html#grupos'),
    ('7 nov 2026', 'Nuevo · Facturas', 'Revisión de facturas contra la ley',
     'Régimen y tipo de persona, método y forma de pago, complemento de pago y retención de IVA, con su artículo.', 'herramienta-inspector-factura.html'),
    ('5 nov 2026', 'Facturas', 'Lector de facturas CFDI', 'Hasta 500 XML en tu navegador, con el resumen por proveedor y el cruce con la lista 69-B.',
     'herramienta-inspector-factura.html'),
    ('5 nov 2026', 'Estados financieros', 'Revisa tu estado de resultados', 'Seis dimensiones de revisión, sin subir tu archivo.',
     'herramienta-inspector-resultados.html'),
    ('5 nov 2026', 'Proveedores', 'Mi Auditavisión', 'Tus proveedores y tus revisiones, guardados solo en tu navegador.', 'herramienta-inspector-mia.html'),
    ('4 nov 2026', 'Contratos', 'Señales de fraccionamiento', 'Compras directas partidas que rebasan el tope del Anexo 9 del PEF.',
     'contratos-publicos.html#fraccionamiento'),
]

CIERRE = {
    'tit': 'Ve hoy si tus proveedores están en la lista 69-B.',
    'tx': 'Elige tus facturas en XML: las leemos en tu navegador, las revisamos contra la ley y te mostramos primero lo que trae señales, '
          'con su artículo. Gratis y sin contraseña del SAT.',
    'botones': [('Revisar mis facturas', 'herramienta-inspector-factura.html', True), ('Prefiero que me contacten', '#solicitud', False)],
    'nota': 'O pide una cotización y una persona lo revisa por ti.',
}

PROCESO = [
    ('📝', 'Solicitud', 'Nos cuentas qué quieres saber con el formulario de abajo.'),
    ('🎯', 'Alcance', 'Acordamos la pregunta, el periodo, el territorio y lo que queda fuera.'),
    ('💬', 'Cotización', 'Recibes por escrito el costo y el plazo antes de empezar. Si no te conviene, ahí termina.'),
    ('🔍', 'Investigación', 'Revisamos documentos públicos con la misma regla de la plataforma.'),
    ('✅', 'Revisión', 'Una segunda persona coteja cada cifra contra su documento.'),
    ('📦', 'Entrega', 'Recibes el entregable con sus fuentes, sus etiquetas y sus límites.'),
    ('🔁', 'Seguimiento', 'Resolvemos dudas y, si lo pediste, seguimos el tema.'),
]

# Dónde encajamos (pedido del autor, 07-11-2026: «considera WiseCricket»).
# Sale de docs/FRAUDE-MERCADO-Y-HOSPEDAJE.md §3: las plataformas de
# inteligencia fiscal miran la información del propio cliente (sus CFDI con su
# CIEC, su ERP, sus bancos); Auditavisión mira hacia afuera. En la página no se
# nombra a ninguna empresa: se describe la categoría, sin calificarla, y se dice
# que se complementan.
ENCAJE = (
    ('🏠', 'Hacia dentro', 'Plataformas de inteligencia fiscal y tu sistema contable',
     ['Descargan y validan tus facturas con tu contraseña del SAT', 'Concilian tus bancos, pólizas y facturas',
      'Calculan IVA e ISR y vigilan tu buzón tributario', 'Arman el soporte de tus propias operaciones']),
    ('🌐', 'Hacia afuera', 'Auditavisión',
     ['Tu proveedor frente a la lista 69-B, cada semana', 'Sus contratos con el gobierno (ComprasMX) y lo que dijo la ASF',
      'Señales de fraccionamiento en las compras públicas', 'Sin pedirte tu contraseña del SAT: tus archivos se leen en tu navegador']),
    'La materialidad completa necesita las dos miradas: que la operación está bien soportada por dentro, y que tu proveedor existe, '
    'no está en la lista 69-B y no tiene un historial raro por fuera. Si ya usas una plataforma para tu contabilidad, no la sustituimos: '
    'revisamos lo que queda afuera.',
)

INDEPENDENCIA = [
    ('La consulta cívica es gratuita y lo seguirá siendo.',
     'Ningún dato publicado en la plataforma se esconde detrás de un pago. Los Servicios, las licencias y las donaciones sostienen el trabajo; no compran acceso a la información pública.'),
    ('Abierta a todos, con las mismas reglas para todos.',
     'Pueden usarla, contratar un servicio o licenciar sus herramientas la ciudadanía, organizaciones, medios, empresas, universidades públicas y privadas y también gobiernos y dependencias. Nadie queda excluido; nadie tiene trato especial.'),
    ('Lo que no está en venta: las conclusiones y lo que publicamos.',
     'Ningún cliente, donante, gobierno ni partido puede pedir que se retire, se suavice o se retrase una publicación, ni decidir qué se investiga en la plataforma pública.'),
    ('Quien encarga define la pregunta, no la respuesta.',
     'Si los documentos no sostienen lo que esperabas encontrar, el entregable lo dice. Las conclusiones no se negocian.'),
    ('Los conflictos de interés se dicen antes de empezar.',
     'Si quien solicita es parte del caso (proveedor, dependencia o persona servidora pública involucrada, o contraparte en un litigio), se señala en la cotización. Si compromete la independencia, el encargo se declina.'),
    ('Las donaciones no compran contenido.',
     'Se agradecen y se reciben de cualquiera que comparta el propósito, pero no dan derecho a decidir qué se investiga, qué se publica ni cómo se dice.'),
    ('La misma regla para todo.',
     'Cada cifra lleva su documento y una de tres etiquetas: oficial, derivado o pendiente. Lo que no se puede sostener se queda pendiente, también en un encargo.'),
    ('Es investigación documental y análisis de indicios, no un dictamen.',
     'Revisamos documentos públicos y señalamos inconsistencias. No es un peritaje, no es asesoría legal y no acusa a nadie de un delito: eso le corresponde a las autoridades. Un encargo que requiera dictamen pericial se cotiza aparte, con su alcance, su metodología y su responsable profesional.'),
    ('De qué respondemos y de qué no.',
     'Respondemos de que cada dato coincida con el documento oficial que citamos, y si nos equivocamos lo corregimos en público, diciendo qué cambió. No respondemos del contenido de los documentos oficiales, que es de la dependencia que los emite, ni de las decisiones que alguien tome con la información.'),
    ('Solo fuentes lícitas.',
     'Documentos que las autoridades publican para todos. Ninguna cifra se apoya en una solicitud de acceso, y no obtenemos datos personales ni información reservada por vías indebidas.'),
    ('Nuestro método y nuestras herramientas son nuestros.',
     'El entregable de un encargo es de quien lo encarga. Las herramientas, el método y la base de la plataforma son de Auditavisión: se pueden licenciar, pero una licencia no da control sobre lo que la plataforma publica.'),
    ('Tus datos y tu encargo son confidenciales.',
     'No publicamos quién encargó qué sin su permiso, y lo que la plataforma publique después sale solo de fuentes públicas.'),
    ('En campaña, el mismo documento y el mismo precio para todas las candidaturas.',
     'La Radiografía de un municipio o de un estado es un documento estándar, sin opinión, idéntico para quien lo pida. Se cobra a precio público, con factura, sin descuentos ni cortesías para nadie. En campaña no aceptamos encargos para investigar a una candidatura rival, y lo que la plataforma publica de cada gobierno no cambia por quién compró qué.'),
    ('Rendimos cuentas de cómo nos sostenemos.',
     'Cada año publicaremos cuántos encargos recibimos, por tipo de cliente (incluidos los gobiernos), y cuánto entró por cada vía: Servicios, licencias y donaciones. Si el gobierno falla en transparentar, nosotros ponemos el ejemplo.'),
]


SV_PORQUE = 'servicios-por-que.html'
# Las tarjetas de Servicios (pedido del autor, 11-11-2026: «cada una tenga su
# bloque tarjeta… nos remita la información dentro de una nueva página y se
# quiten los desgloses»). servicios.html queda como tablero y cada tarjeta es
# su página: (sección, archivo, ícono, nombre corto, título, frase).
SV_COTIZA = 'servicios-cotiza.html'
SV_CATALOGO = 'servicios-catalogo.html'
SV_PAGINAS = [
    ('riesgo', 'servicios-fraude-y-lavado.html', '🛡️', 'Fraude y lavado', 'Fraude y lavado de dinero: revísalo antes de pagar',
     'El fraude es frecuente y casi nunca se denuncia: los riesgos, sus cifras y lo que hacemos con cada uno.'),
    ('oferta', SV_CATALOGO, '🧰', 'Servicios', 'Elige lo que necesitas', 'Todos los servicios, en cuatro familias: qué es cada uno, qué recibes y cómo se cobra.'),
    ('sectores', 'servicios-tu-perfil.html', '👤', 'Tu perfil', '¿A qué te dedicas?',
     'Lo que te pide tu trabajo, el servicio que lo atiende y con qué empezar hoy, gratis.'),
    ('modulos', 'servicios-empieza-gratis.html', '🔓', 'Empieza gratis', 'Empieza gratis, hoy',
     'Las herramientas que ya puedes usar sin pagar y sin subir tus archivos.'),
    ('cobro', 'servicios-como-se-cobra.html', '💳', 'Cómo se cobra', 'Cómo se cobra cada servicio',
     'Sabes cómo se cobra antes de escribirnos, y dónde está la línea entre lo gratis y lo de pago.'),
    ('calendario', 'servicios-calendario.html', '📅', 'Calendario', 'Qué abre y cuándo', 'La prevención sirve todo el año; la temporada electoral tiene fecha.'),
    ('preguntas', 'servicios-preguntas.html', '❓', 'Preguntas', 'Preguntas frecuentes', 'Lo que casi todos preguntan antes de contratar.'),
    ('solicitud', SV_COTIZA, '📝', 'Cotiza', 'Solicita una cotización',
     'Cuéntanos qué quieres saber: ves tu solicitud antes de mandarla. Con cómo trabajamos y la política de independencia.'),
]
# Dónde vive cada ancla que antes estaba en servicios.html: las ligas viejas
# (servicios.html#solicitud, #sv-<id>, #fam-<id>…) se mandan solas a su página.
SV_ANCLAS = dict([(p[0], p[1]) for p in SV_PAGINAS] + [
    ('precio', 'servicios-como-se-cobra.html'), ('planes', 'servicios-como-se-cobra.html'), ('paquetes', 'servicios-como-se-cobra.html'),
    ('proceso', SV_COTIZA), ('independencia', SV_COTIZA), ('sv-*', SV_CATALOGO), ('fam-*', SV_CATALOGO)])


# La cotización con opciones a un toque (pedido del autor, 16-11-2026: «que el
# llenado sea ya con opciones predeterminadas… sencillas y fáciles de escoger,
# incluso como ejemplos y opciones libres»). Cada servicio trae ejemplos de
# tema y de pregunta que se tocan y se cambian al caso propio: (tema, pregunta).
# Son ejemplos de redacción, sin cifras ni nombres. **Un servicio nuevo necesita
# aquí sus ejemplos**, o la generación se detiene.
SV_EJEMPLOS = {
    'diligencia': [('Un proveedor nuevo antes de firmarle', '¿Está en la lista 69-B del SAT, tiene sanciones o contratos públicos, y qué documento lo dice?'),
                   ('Un cliente en una actividad vulnerable', '¿Qué dicen de esta empresa los documentos públicos antes de aceptarla como cliente?')],
    'contrapartes': [('Mi cartera de clientes en una actividad vulnerable', '¿Alguno de mis clientes aparece en las listas del SAT, de sancionados, de la OFAC o de la ONU, y con qué fundamento?'),
                     ('Los proveedores de mi empresa y los terceros de sus facturas', '¿Qué RFC de mi cartera traen alguna señal, ordenados por la más seria?')],
    'seguimiento': [('Mi cartera de proveedores contra la lista 69-B', '¿Me avisan cada semana si alguno de mis proveedores entra o cambia de situación en la lista?'),
                    ('Los contratos de una dependencia', '¿Me avisan cuando esta dependencia publique contratos nuevos de este tipo?')],
    'nomina': [('La nómina de una quincena de mi empresa', '¿El ISR, el subsidio y las cuotas de estos recibos cuadran con la ley, y quién nos maquila la nómina está en alguna lista del SAT?'),
               ('La nómina de una dependencia o un municipio', '¿Las cuotas al ISSSTE cuadran con su ley y alguna remuneración rebasa el tope del artículo 127?')],
    'gobernanza': [('El archivo de mi empresa', '¿Qué papeles de los últimos años ya podemos destruir y cuáles debemos seguir guardando, con qué ley?'),
                   ('Los expedientes de mis trabajadores y clientes', '¿Hasta cuándo guardamos sus datos personales y cómo los suprimimos al vencer el plazo?')],
    'facturas': [('Las facturas de un trimestre de mi empresa', '¿Qué proveedores de este lote están en la lista 69-B y qué facturas conviene revisar?'),
                 ('Las facturas de un cliente de mi despacho', '¿Qué señales trae este lote, por proveedor, y con qué regla se detectó cada una?')],
    'radiografia': [('Las finanzas de mi municipio', '¿Cuánto le entra, en qué lo gasta, cuánto debe y qué dejó por aclarar ante la ASF?'),
                    ('Las finanzas de mi estado', '¿Qué dicen los documentos públicos de su deuda, su inversión y lo que no cuadra entre portales?')],
    'temporada': [('El verificador para mi redacción en campaña', '¿Cómo cotejamos las cifras de los debates y seguimos cada promesa de gasto?'),
                  ('Las promesas de gasto de las candidaturas de mi estado', '¿Qué prometió cada candidatura y qué dice el presupuesto vigente?')],
    'entrega': [('El gobierno municipal que voy a recibir', '¿Qué dicen los documentos públicos de lo que recibo, y qué falta por publicar?'),
                ('La entrega-recepción de mi cabildo', '¿Qué deuda, qué obras y qué observaciones de auditoría quedan abiertas?')],
    'revision': [('Un contrato de obra pública', '¿A quién se le adjudicó, por cuánto, con qué procedimiento y qué documento lo acredita?'),
                 ('Una cifra antes de publicarla', '¿Esta cifra consta en un documento oficial, y cuál es?'),
                 ('La compra de medicamentos de un hospital', '¿A quién se le pagó y cuánto, según los contratos publicados?')],
    'expediente': [('Un programa o una obra con observaciones de la ASF', '¿Quién, cuánto, cuándo y qué documento lo acredita, en orden?'),
                   ('Los contratos de una empresa con el gobierno', '¿Qué contratos tiene, con qué dependencias, y qué inconsistencias hay entre los documentos?')],
    'capacitacion': [('Taller «Documentar para sancionar»', '¿Pueden darle a mi equipo el taller de las 20 matrices de la ASF?'),
                     ('Taller de facturas y la lista 69-B', '¿Pueden capacitar a mi despacho para revisar facturas y proveedores?'),
                     ('Taller para leer el presupuesto', '¿Pueden enseñar a mi grupo a leer el presupuesto de su municipio o de su estado?')],
    'licencia': [('Las herramientas dentro de mi institución', '¿Cómo podemos usar el verificador y los datos de la plataforma en nuestra organización?'),
                 ('La plataforma en mi universidad', '¿Cómo la usamos en clase, en servicio social o en tesis?')],
    'simulacion': [('Mi estado de cuenta cívico y ambiental', '¿Cuánto pago de impuestos al año, a dónde va cada peso y qué me cargan de deuda y de daño ambiental, con folio y huella?'),
                   ('Vendo la casa o el terreno que heredé', '¿Cuánto ISR pagaría al venderla, paso por paso y con qué artículo, y qué no calcula el simulador?'),
                   ('Lo que cuesta una plaza en mi empresa o en mi dependencia', '¿Cuánto le retienen a la persona y cuánto pone el patrón, con el IMSS o con el ISSSTE?'),
                   ('Mis ganancias en la bolsa y el predial de mi casa', '¿Cuánto pago de ISR por lo que gané y cuánto de predial con la ley de mi municipio?')],
    'escenarios': [('El presupuesto de mi estado repartido de otra forma', '¿Qué pasaría si se movieran recursos de un ramo a otro, con las cifras oficiales y la operación de cada resultado?'),
                   ('Lo que cuestan las megaobras en pesos de hoy', '¿Cuánto vale hoy lo que se gastó en esa obra y cuánto le toca a cada contribuyente?')],
    'no-se': [('Algo raro con el dinero público de mi municipio', '¿Por dónde conviene empezar a revisarlo, y con qué documentos?'),
              ('Una empresa con la que voy a tratar', '¿Qué puedo saber de ella con documentos públicos?')],
}
# Los paquetes piloto (Ronda 10, 23-11-2026, pedido del autor: «separar claramente lo público gratuito de lo
# cotizable en tres paquetes piloto claros y fáciles de entender»). Cada paquete junta servicios que ya existen
# (`serv`: el primero es el que se elige en la cotización) y dice qué incluye, qué entrega y por qué se cobra.
# **Nunca un monto**: los precios los fija el autor tras los pilotos (docs/PAQUETES-PILOTO.md, interno). Un
# paquete que nombre un servicio que no existe detiene la generación. La cotización lo monta a un toque y con
# ?paquete=<id> (servicios.js), sin campos nuevos: llena el servicio, el tema y la pregunta, que siguen libres.
PAQUETES = [
    {'id': 'pyme', 'ico': '🏢', 'nombre': 'Piloto PyME y contrapartes',
     'para': 'Empresas que pagan a proveedores o cobran a clientes y quieren saber con quién tratan antes de firmar o pagar.',
     'serv': ['contrapartes', 'seguimiento', 'diligencia'],
     'incluye': ['El Vigía de tus proveedores: la lista 69-B del SAT, el Directorio de sancionados y las listas de la OFAC y de la ONU, con aviso cuando alguno cambia',
                 'La revisión de tu cartera de RFC en una matriz: una fila por contraparte y una columna por lista',
                 'Dictámenes ejecutivos de las contrapartes con señal, con folio y huella SHA-256'],
     'entrega': 'La matriz de tu cartera, los avisos del Vigía y un dictamen por cada contraparte que lo amerite.',
     'tema': 'Paquete piloto PyME y contrapartes',
     'pregunta': '¿Alguno de mis proveedores o clientes aparece en la lista 69-B, en el Directorio de sancionados o en las listas de la OFAC y de la ONU, y me avisan si alguno cambia?'},
    {'id': 'despacho', 'ico': '📒', 'nombre': 'Piloto despacho contable y cumplimiento PLD',
     'para': 'Despachos contables y áreas de cumplimiento que revisan facturas, nómina y contrapartes de varios clientes.',
     'serv': ['facturas', 'nomina', 'seguimiento', 'diligencia'],
     'incluye': ['El Vigía ampliado: las carteras de tus clientes contra las mismas listas, con aviso semanal',
                 'La revisión de lotes de facturas CFDI (XML) por proveedor, con los terceros «a cuenta de» y la lista 69-B',
                 'La revisión de los recibos de nómina: ISR, subsidio y cuotas contra la ley',
                 'Dictámenes ejecutivos de debida diligencia, con folio y huella SHA-256'],
     'entrega': 'El resumen de cada lote por proveedor, las señales de la nómina y los dictámenes de debida diligencia de cada cliente.',
     'tema': 'Paquete piloto despacho contable y cumplimiento PLD',
     'pregunta': '¿Qué proveedores de los lotes de facturas de mis clientes traen alguna señal, cuadra su nómina con la ley y me avisan si una contraparte cambia de situación?'},
    {'id': 'territorial', 'ico': '🗺️', 'nombre': 'Piloto territorial e institucional',
     'para': 'Redacciones, organizaciones civiles, cabildos, órganos de control y universidades que siguen el dinero de un municipio o de un estado.',
     'serv': ['radiografia', 'temporada', 'entrega', 'capacitacion', 'licencia'],
     'incluye': ['La radiografía de tu municipio o de tu estado: lo que entra, lo que gasta, lo que debe y lo que dejó por aclarar ante la ASF',
                 'La licencia de temporada electoral para tu redacción o el kit de entrega-recepción del gobierno que recibes',
                 'Talleres con las matrices de la ASF («Documentar para sancionar») o la licencia de las herramientas para tu institución'],
     'entrega': 'El dictamen de la radiografía con su expediente visual, el kit o la licencia que elijas y el taller agendado.',
     'tema': 'Paquete piloto territorial e institucional',
     'pregunta': '¿Qué dicen los documentos públicos de las finanzas, la deuda y las observaciones de auditoría de mi municipio o de mi estado, y cómo lo seguimos en la temporada o en la entrega-recepción?'},
]
PAQUETES_PORQUE = ('El dato público es gratis y lo seguirá siendo: cualquiera lo consulta en el Auditor, el Planisferio y la Enciclopedia. '
                   'Lo que se cobra es el trabajo sobre tus datos: procesar tu cartera, tus facturas o tu nómina, vigilarlos cada semana, '
                   'firmar el dictamen con su huella y darle seguimiento al caso.')


SV_PERIODOS = ['2025', '2024', '2019 a 2024', 'De 2024 a hoy']
SV_PLAZOS = ['Sin prisa', 'En un mes', 'En dos semanas', 'Esta semana']
SV_DOCS = ['Todavía no tengo documentos', 'Tengo las ligas', 'Tengo números de contrato', 'Tengo el número de auditoría']
SV_ENTIDADES = ['Aguascalientes', 'Baja California', 'Baja California Sur', 'Campeche', 'Chiapas', 'Chihuahua', 'Ciudad de México', 'Coahuila',
                'Colima', 'Durango', 'Estado de México', 'Guanajuato', 'Guerrero', 'Hidalgo', 'Jalisco', 'Michoacán', 'Morelos', 'Nayarit',
                'Nuevo León', 'Oaxaca', 'Puebla', 'Querétaro', 'Quintana Roo', 'San Luis Potosí', 'Sinaloa', 'Sonora', 'Tabasco', 'Tamaulipas',
                'Tlaxcala', 'Veracruz', 'Yucatán', 'Zacatecas']


def sv_liga(html_, archivo):
    """Las ligas internas (#ancla) de un bloque de Servicios, a la página donde
    vive su ancla; las que viven en `archivo` se quedan como están."""
    def cambia(m):
        h = m.group(1)
        dest = SV_ANCLAS.get(h) or SV_ANCLAS.get(h.split('-')[0] + '-*') or 'servicios.html'
        return m.group(0) if dest == archivo else 'href="%s#%s"' % (dest, h)
    return re.sub(r'href="#([\w-]+)"', cambia, html_)


# Una sola tarjeta para toda la pestaña (pedido del autor, 19-11-2026:
# «homologando las tarjetas y que todo quede vinculado al chat y a la
# generación del dictamen»). La de un servicio lleva siempre las mismas cuatro
# puertas: su página, el Auditor, su dictamen y su cotización. El chat y el
# dictamen son de la pestaña Auditor: se ligan directo (§0 quinquies).
SV_TONO = {'prevencion': 'riesgo', 'electoral': 'sectores', 'formacion': 'modulos', 'investigacion': 'oferta', 'simuladores': 'simula'}
DICTAMEN = 'herramienta-inspector-dictamen.html'


def sv_card(tit, tx, ico='', chip='', liga='', acciones=(), tono='', id_='', attrs='', pie='', ir='Abrir', ligas=False):
    """La tarjeta homologada de Servicios. Sin `acciones`, toda la tarjeta es
    la liga; con ellas, el título lleva a `liga` y abajo van sus botones
    (texto, liga, principal). Con `ligas` (el pie trae sus propias ligas), el
    título lleva a `liga` y no hay botones."""
    cab = ('<span class="sv-card-cab">%s%s</span>' % (
        '<span class="sv-card-ico" aria-hidden="true">%s</span>' % ico if ico else '',
        '<span class="sv-card-chip">%s</span>' % chip if chip else '')) if (ico or chip) else ''
    cl = 'sv-card' + (' sv-hub-%s' % tono if tono else '')
    ida = (' id="%s"' % id_ if id_ else '') + attrs
    if not acciones and not ligas:
        return ('<a class="%s" href="%s"%s>%s<b class="sv-card-tit">%s</b><span class="sv-card-tx">%s</span>%s'
                '<span class="sv-card-ir">%s ➔</span></a>' % (cl, esc_attr(liga), ida, cab, tit, tx, pie, ir))
    botones = ('<span class="sv-card-acc">%s</span>' % ''.join(
        '<a class="sv-card-b%s" href="%s">%s</a>' % (' sv-card-b-of' if prim else '', esc_attr(lg), t)
        for t, lg, prim in acciones)) if acciones else ''
    return ('<article class="%s"%s>%s<b class="sv-card-tit">%s</b><span class="sv-card-tx">%s</span>%s%s</article>' % (
        cl + (' sv-card-ligas' if ligas else ''), ida, cab, '<a href="%s">%s</a>' % (esc_attr(liga), tit) if liga else tit,
        tx, pie, botones))


# Una novedad que comparte página con otra más vieja lleva aquí su fecha (AGENTS.md):
SV_NOVEDAD_FECHA = {'El recibo de nómina': '18 nov 2026'}


def sv_novedad_fecha(liga, tit=''):
    """La fecha de una novedad, si SV_NOVEDADES la trae para la misma liga."""
    if tit in SV_NOVEDAD_FECHA:
        return SV_NOVEDAD_FECHA[tit]
    for f, _e, _t, _x, lg in SV_NOVEDADES:
        if lg == liga:
            return f
    return ''


def sv_novedades_lista(sid, sf, resp=False):
    """Las novedades de un servicio, como lista con su fecha cuando consta. Con `resp`,
    cada una lleva a la respuesta completa del Inspector (21-11-2026), que abre su página."""
    return '<ul class="sv-nuevo-lista">%s</ul>' % ''.join(
        '<li><span aria-hidden="true">%s</span> <a href="%s"><b>%s</b></a>%s <span>%s</span></li>' % (
            i, esc_attr(sf.revisa_liga(sid, html.unescape(re.sub('<[^>]+>', '', t)), lg) if resp else lg), t, (' <small class="sv-nuevo-fecha">%s</small>' % sv_novedad_fecha(lg, t)) if sv_novedad_fecha(lg, t) else '', tx)
        for i, t, tx, lg, _k in sf.nuevos(sid))


def sv_para_quien(sf):
    """«¿Para quién es?» en la portada de Servicios (Ronda 7, 22-11-2026): cada perfil de PERFILES, en corto, con para qué
    le sirve (su fundamento), sus servicios (cada uno abre su Inspector) y lo que puede revisar gratis. No repite datos:
    sale de PERFILES, la misma lista de servicios-tu-perfil.html. Nunca dice que la plataforma cumple por nadie."""
    nom = {x[0]: (x[1], x[2]) for x in SERVICIOS}
    return ('<div class="sv-pq">\n%s\n        </div>\n'
            '        <p class="sv-nota">Revisar no te libra de nada ni cumple por ti ante una autoridad: te da las señales, con su documento, para '
            'que decidas. El detalle de cada perfil está en <a href="servicios-tu-perfil.html">Tu perfil</a>.</p>') % '\n'.join(
        '          <details class="sv-pq-p"><summary><span class="sv-card-ico" aria-hidden="true">%s</span><b>%s</b><small>%s</small></summary>\n'
        '            <p class="sv-pq-por"><b>Para qué te sirve:</b> %s</p>\n'
        '            <p class="sv-pq-sv">%s</p>\n'
        '            <p class="sv-pq-gratis"><span aria-hidden="true">🆓</span> Gratis: %s</p>\n'
        '          </details>' % (ico, html.escape(n), html.escape(quien), html.escape(por),
                                 ' '.join('<a href="%s">%s %s</a>' % (esc_attr(sf.revisa_liga(i)), nom[i][0], html.escape(nom[i][1])) for i in svs),
                                 ' · '.join('<a href="%s">%s</a>' % (l, html.escape(t)) for l, t in gratis))
        for ico, n, quien, por, svs, gratis in PERFILES)


def sv_vinculos(sid, sf):
    """Los vínculos de un servicio, a la vista en su tarjeta (decisión del autor, 22-11-2026: sin el rótulo «Nuevo»
    ni el desplegable «Lo nuevo»): una lista corta de ligas a la respuesta completa del Inspector; lo que hace
    cada una va en su `title`, sin repetir texto en la tarjeta."""
    nv = sf.nuevos(sid)
    if not nv:
        return ''
    return '<ul class="sv-vinculos">%s</ul>' % ''.join(
        '<li><a href="%s" title="%s"><span aria-hidden="true">%s</span> %s</a></li>' % (
            esc_attr(sf.revisa_liga(sid, html.unescape(re.sub('<[^>]+>', '', t)), lg)),
            esc_attr(html.unescape(re.sub('<[^>]+>', '', tx))), i, t)
        for i, t, tx, lg, _k in nv)


def sv_servicios_y_nuevo(sf, puertas):
    """«¿Qué necesitas?» y «Lo nuevo» en una sola sección (pedido del autor, 21-11-2026:
    «quiero que ambas partes se fusionen»): una pestaña por familia y, dentro, cada
    servicio con su forma de cobro y lo que le llegó de nuevo. Nunca un monto.
    Sin botones (pedido del autor, 21-11-2026: «muy reiterativo»): el nombre del servicio
    y cada novedad son ligas a la respuesta completa del Inspector (servicios-respuesta.html)."""
    corto = dict(zip([l[0] for l in LINEAS], ['Fraude y lavado', 'Temporada electoral', 'Formación', 'Instituciones e investigación', 'Simuladores']))
    paneles, barra = [], []
    for fid, frase in puertas:
        lid, ico, tit, tx = next(l for l in LINEAS if l[0] == fid)
        servs = [x for x in SERVICIOS if x[6] == lid]
        barra.append((lid, ico))
        tarjetas = []
        for x in servs:
            # Sin «Nuevo» ni desplegable (decisión del autor, 22-11-2026): los vínculos de cada servicio, a la vista.
            tarjetas.append('              ' + sv_card(
                x[2], COBRO[x[0]], x[1], '', sf.revisa_liga(x[0]), (),
                SV_TONO[lid], id_='sv-nuevo-%s' % x[0], attrs=' data-sv-srv="%s"' % x[0],
                pie=sv_vinculos(x[0], sf) + sv_most_boton(x[0]), ligas=True))
        paneles.append(
            '          <div class="sv-linea" id="nuevo-%s" data-sv-panel="%s">\n'
            '            <p class="sv-linea-tit"><span aria-hidden="true">%s</span> %s</p>\n'
            '            <p class="sv-fam-tx">%s</p>\n'
            '            <div class="sv-cards">\n%s\n            </div>\n'
            '          </div>' % (lid, lid, ico, frase, tx, '\n'.join(tarjetas)))
    return ('<div class="sv-tabs" data-sv-tabs>\n          <div class="sv-tabs-barra" role="group" aria-label="Servicios por familia">%s</div>\n'
            '          <div class="sv-lineas">\n%s\n          </div>\n        </div>') % (''.join(
                '<button type="button" class="sv-tab" data-sv-tab="%s" aria-pressed="%s"><span aria-hidden="true">%s</span> %s</button>' % (
                    k, 'true' if n == 0 else 'false', i, corto[k]) for n, (k, i) in enumerate(barra)), '\n'.join(paneles))


# El mostrador del Inspector (pedido del autor, 22-11-2026: «este chat lo vamos a
# integrar… a cada uno de nuestros servicios… al momento en que le dé clic se va a
# abrir… y ya la respuesta va a ser toda esta parte de nuestro dictamen»). Un solo
# recuadro para todos los servicios: se abre bajo la tarjeta tocada, con su servicio
# ya elegido, y contesta ahí mismo con la respuesta completa del Inspector en vista
# «De un vistazo» (servicios-respuesta.html?vista=1). **Un servicio nuevo necesita su
# renglón**, o la generación se detiene: (qué se escribe, ejemplo de la caja, qué acepta,
# ejemplos a un toque, texto del botón de su aplicación). Los ejemplos no nombran a
# personas físicas; los archivos se leen en la aplicación, en el navegador, sin subirse.
SV_ENTRADA = {
    'diligencia': ('rfc', 'RFC, nombre o empresa', 'Un RFC de persona moral o el nombre de la empresa: listas del SAT, sancionados, OFAC, ONU, sus contratos y su grupo.',
                   ['SEP111205K48', 'Grupo Prodi'], '🪪 Abre la ficha por RFC'),
    'contrapartes': ('archivo', 'Un RFC, o sube tu cartera', 'Escribe un RFC para probar, o sube tu cartera (CSV, TXT, lo pegado de Excel o tus facturas XML): se lee en tu navegador, sin subirse.',
                     ['SEP111205K48'], '📎 Sube tu cartera'),
    'seguimiento': ('rfc', 'RFC o empresa que quieres vigilar', 'Hoy ves su situación en las listas; el aviso cada semana es lo que se pide como servicio.',
                    ['SEP111205K48', 'Grupo Prodi'], '📡 Abre la 69-B semana a semana'),
    'facturas': ('archivo', 'Una pregunta sobre tus facturas', 'Sube tus facturas XML (hasta 500): se leen en tu navegador, sin subirse, contra la 69-B y por proveedor.',
                 ['¿Qué es la lista 69-B?'], '📎 Sube tus facturas XML'),
    'nomina': ('archivo', 'Tu sueldo o una pregunta de nómina', 'Sube tus recibos de nómina en XML al Lector de facturas, o escribe tu sueldo para ver lo que te retienen y lo que pone el patrón.',
               ['Gano 15 mil al mes, ¿cuánto me retienen?'], '📎 Sube tus recibos XML'),
    'gobernanza': ('pregunta', '¿Qué papel quieres revisar?', 'Pregunta por un papel o abre el calendario: cada plazo con su ley y su artículo.',
                   ['¿Cuánto tiempo guardo mis facturas?'], '🗄️ Abre el calendario de conservación'),
    'radiografia': ('lugar', 'Municipio o estado', 'Escribe un municipio o un estado: lo que le entra, lo que gasta, lo que debe y lo que dejó por aclarar.',
                    ['Zapopan', 'Nuevo León'], '🗺️ Ábrelo en el Planisferio'),
    'temporada': ('nota', 'La liga de una nota o la cifra que circula', 'Pega la liga de una nota o escribe la afirmación: se coteja contra el documento oficial.',
                  ['¿Es cierto que la deuda bajó?'], '📰 Abre Contrasta una nota'),
    'entrega': ('lugar', 'El municipio o el estado que recibes', 'Su deuda, sus obras y lo que la ASF dejó abierto, con su documento.',
                ['Zapopan', 'Deuda de Nuevo León'], '🏛️ Abre lo que debe'),
    'revision': ('pregunta', 'La cifra, el contrato o la obra', 'Escribe la cifra o el contrato: te decimos si consta en un documento oficial y en cuál.',
                 ['Tren Maya', 'Dos Bocas'], '🧾 Abre el dictamen cívico'),
    'expediente': ('pregunta', 'Una obra, un programa o una empresa', 'Lo que ya trae su expediente: la bitácora, lo que sigue y lo que falta.',
                   ['Expediente del Tren Maya', 'Segalmex'], '🗂️ Abre los expedientes'),
    'capacitacion': ('pregunta', '¿Qué quieres que aprenda tu equipo?', 'Pregunta por un tema: te contestamos con la base y el taller lo lleva a tu caso.',
                     ['¿Cómo se audita?', '¿Qué es el control interno?'], '🎓 Abre cómo se audita'),
    'licencia': ('pregunta', '¿Qué herramienta te interesa?', 'Prueba cualquiera aquí; la licencia es para usarlas en tu organización.',
                 ['Herramientas del Auditor'], '🛠️ Abre las herramientas'),
    'simulacion': ('pregunta', 'Tu sueldo, tu caso o la casa que vas a comprar', 'El simulador hace la cuenta con su artículo; no es asesoría ni declaración. '
                   'Si vas a comprar, elige el lugar abajo: el Semáforo Patrimonial junta su predial, el precio de la vivienda, el fraude y la deuda.',
                   ['Voy a comprar casa en Zapopan, ¿qué reviso?', 'Gano 15 mil al mes, ¿cuánto me retienen?', 'Me despidieron, ¿cuánto me toca?'], '🧮 Abre tu estado de cuenta cívico'),
    'escenarios': ('pregunta', 'El escenario que quieres ver', 'Reparte el presupuesto o mueve una obra: es un escenario, nunca un pronóstico.',
                   ['¿Cuánto cuesta el Tren Maya?'], '🧩 Abre el simulador del presupuesto'),
}


# Los servicios que reciben archivos (Ronda 8, pedido del autor, 22-11-2026: «zona directa para arrastrar/cargar
# archivos XML… sin subirlos»): el panel trae su zona y pasa los archivos a la aplicación del servicio, que los lee en
# el navegador. (aplicación, id de su campo de archivos, qué acepta, texto de la zona). **El campo debe existir en la
# página de la aplicación**, o la generación se detiene.
SV_SUELTA = {
    'facturas': ('herramienta-inspector-factura.html', 'cfArchivos', '.xml,text/xml,application/xml', 'Suelta aquí tus facturas XML (hasta 500), o tócalo para elegirlas'),
    'nomina': ('herramienta-inspector-factura.html', 'cfArchivos', '.xml,text/xml,application/xml', 'Suelta aquí tus recibos de nómina en XML, o tócalo para elegirlos'),
    'contrapartes': ('herramienta-inspector-padron.html#lote', 'pdArch', '.csv,.txt,.xml,text/csv,text/plain,text/xml,application/xml',
                     'Suelta aquí tu cartera (CSV, TXT o facturas XML), o tócalo para elegirla'),
}


def sv_most_boton(sid):
    """La puerta de cada tarjeta a la página del Inspector de su servicio (servicios-revisa.html)."""
    import servicios_fichas as sf
    return '<a class="sv-most-abre" href="%s"><span aria-hidden="true">🔍</span> Revísalo con el Inspector ➔</a>' % esc_attr(sf.revisa_liga(sid))


def herr_titulos():
    """{página: nombre} de cada aplicación de las cuatro herramientas (Ronda 56): el nombre de HERRAMIENTAS, nunca otro."""
    import mo_observatorio
    import penal_riesgo
    # Ronda 83: el Observatorio (la portada de Inversión y Megaobras) también es una herramienta del portal.
    return dict({modulo_archivo(h[0], t[0]): t[2] for h in HERRAMIENTAS for t in h[7]}, **{mo_observatorio.ARCHIVO: mo_observatorio.TITULO, 'herramienta-ambiente.html': 'Observatorio Ambiental',
                   'herramienta-calculadora.html': 'Estación Ciudadana y Patrimonial',
                   penal_riesgo.ARCHIVO: penal_riesgo.TITULO_PORTAL})


def recorrido_ctx(base):
    """Lo que «Recorrer Auditavisión» (recorrido.py, Ronda 104D) necesita de este módulo: nada se escribe allá."""
    import servicios_planes as sp
    tit = herr_titulos()
    return {'auditor': AUDITOR_VIRTUAL, 'herramientas': NUMEROS_HERR,
            'sims': [(p, tit[p]) for p, v in sp.PORTAL.items() if v[1] == 'sim'],
            'servicios': SERVICIOS, 'lineas': LINEAS, 'glosario': len(base['glosario']),
            'biblioteca': [(b[0], b[2], b[5]) for b in BIB_PARTES]}


def herr_servicio(archivo):
    """La etiqueta de servicio de una herramienta (Ronda 56), para su cabecera; '' si la página no es una herramienta."""
    import servicios_planes as sp
    import auditor_bento
    from urllib.parse import quote
    if archivo not in sp.PORTAL:
        return ''
    sid = sp.PORTAL[archivo][0]
    nom = next(x[2] for x in SERVICIOS if x[0] == sid)
    return ('<a class="apartado-servicio" href="herramienta-inspector-pregunta.html?modo=inspector&amp;q=%s&amp;listo=1" data-servicio="%s">'
            '%s<span>Servicio: <b>%s</b> · %s en el Modo Inspector</span></a>' % (
                quote(__import__('modos').PREGUNTA.get(archivo, herr_titulos()[archivo])), sid, auditor_bento.ico('lupa', 16), html.escape(nom), sp.etiqueta_de(sid)))


def sv_mostrador(sf):
    """El mostrador: un solo recuadro, el servicio elegido, la caja según el servicio,
    ejemplos a un toque y la respuesta en su marco. Sin JavaScript es un formulario
    que abre la respuesta completa en su página. Nunca un monto."""
    falta = sorted({x[0] for x in SERVICIOS} - set(SV_ENTRADA))
    if falta:
        raise SystemExit('Servicios: SV_ENTRADA no dice qué recibe %s' % ', '.join(falta))
    monta = sv_monta()
    datos = {}
    # Ronda 66: la barra «Explora este tema en la plataforma» (servicios_planes.EXPLORA), con sus ligas ya armadas.
    import planisferio as _plx, modos as _mdx
    _sp = __import__('servicios_planes')
    _dims = {d[0]: d[2] for d in _plx.DIMENSIONES}
    _sp.revisa_explora(SERVICIOS, _dims, _mdx.MODOS_NOMBRE)
    for x in SERVICIOS:
        k, ph, ay, ej, bt = SV_ENTRADA[x[0]]
        datos[x[0]] = {'n': x[2], 'k': k, 'ph': ph, 'ay': ay, 'ej': ej, 'q': sv_pregunta(x[0])[0],
                       'app': monta[x[0]][1], 'bt': bt, 'cobro': COBRO[x[0]]}
        datos[x[0]]['exp'] = _sp.explora(x[0], x[2], ej[0], _dims, _mdx.MODOS_NOMBRE, sf.por_auditor, sf.CHAT)
        # Ronda 27A: los servicios «Con tokens / Plan» del catálogo (servicios_planes.ACCESO) gastan lo de 'servicio' en
        # el panel (sv-mostrador.js con tokens.js); los «Gratis», nada. Así el panel, servicios.html y la Mesa dicen lo mismo.
        if __import__('servicios_planes').ACCESO[x[0]] == 'tokens':
            datos[x[0]]['pago'] = 1
        # Ronda 56: las herramientas de cada servicio (servicios_planes.PORTAL), para abrirlas en el mismo portal.
        hs = __import__('servicios_planes').herramientas_de(x[0], herr_titulos())
        if hs:
            datos[x[0]]['herr'] = [[pg, nm] for pg, nm in hs]
        if x[0] in SV_LUGAR:
            datos[x[0]]['lugar'] = 1
        if x[0] in SV_PATRI:
            datos[x[0]]['patri'] = 1
        if x[0] in SV_SUELTA:
            u, campo, acepta, tx = SV_SUELTA[x[0]]
            pag = os.path.join(RAIZ, u.split('#')[0])
            if not os.path.exists(pag) or ('id="%s"' % campo) not in open(pag, encoding='utf-8').read():
                raise SystemExit('Servicios: SV_SUELTA de %s apunta a un campo que no existe (%s en %s)' % (x[0], campo, u))
            datos[x[0]]['suelta'] = {'app': u, 'campo': campo, 'acepta': acepta, 'tx': tx}
    ents = sv_entidades()
    datos['_ents'] = [[a, c, nm] for a, c, nm in ents]
    lugar = ('            <fieldset class="sv-most-lugar" id="svMostLugar" hidden><legend>O elige el lugar</legend>'
             '<div><label for="svMostEnt">Entidad</label><select id="svMostEnt"><option value="">Elige una de las 32 entidades</option>%s</select></div>'
             '<div><label for="svMostMun">Municipio o alcaldía</label><select id="svMostMun" disabled><option value="">Toda la entidad</option></select></div>'
             '<p class="sv-most-lugar-est" id="svMostLugarEst" role="status" aria-live="polite" hidden></p>'
             '<div class="sv-most-rfc" id="svMostRfcCaja" hidden><label for="svMostRfc">RFC o razón social de la desarrolladora (opcional)</label>'
             '<input id="svMostRfc" type="text" maxlength="80" autocomplete="off" placeholder="Por ejemplo, el RFC de su factura" aria-describedby="svMostRfcAy">'
             '<small id="svMostRfcAy">Solo empresas: de una persona física no publicamos nada. Una coincidencia en una lista es una señal para revisar, nunca una acusación.</small></div>'
             '<small>Cada municipio va con su entidad y su clave del INEGI, para que no se confunda con otro del mismo nombre.</small></fieldset>\n') % ''.join(
        '<option value="%s">%s</option>' % (esc_attr(a), html.escape(nm)) for a, c, nm in ents)
    # Ronda 70 (09-12-2026): el selector va por familia con los dos pilares al frente (servicios_planes.familias()), y
    # arriba van los filtros rápidos por perfil (servicios_planes.rapidos()); el panel rehace el selector con estos datos.
    nom = {x[0]: x[2] for x in SERVICIOS}
    fams = _sp.familias(SERVICIOS, LINEAS)
    perf = _sp.rapidos(SERVICIOS, PERFILES)
    datos['_fam'] = [[tit, ids] for tit, ids in fams]
    datos['_perf'] = [[rid, rot, ids] for rid, rot, ids in perf]
    opciones = ''.join('<optgroup label="%s">%s</optgroup>' % (esc_attr(tit), ''.join(
        '<option value="%s">%s</option>' % (i, html.escape(nom[i])) for i in ids)) for tit, ids in fams)
    chips = ''.join('<button type="button" class="sv-most-pf" data-pf="%s" aria-pressed="%s">%s</button>' % (
        rid, 'false' if rid else 'true', html.escape(rot)) for rid, rot in [('', 'Todos')] + [(r[0], r[1]) for r in perf])
    return ('<div class="sv-most" id="mostrador">\n'
            '          <script type="application/json" id="svMostDatos">%s</script>\n'
            '          <form class="sv-most-caja" action="%s" method="get" role="search" aria-label="El Inspector de Servicios">\n'
            '            <div class="sv-most-perf" id="svMostPerf" role="group" aria-labelledby="svMostPerfT" hidden><span id="svMostPerfT">Soy</span>%s'
            '<small id="svMostPerfEst" role="status" aria-live="polite"></small></div>\n'
            '            <div class="sv-most-cab"><span class="sv-most-logo" aria-hidden="true">🔍</span><b>El Inspector</b>'
            '<label for="svMostSrv">Servicio</label><select id="svMostSrv">%s</select>'
            '</div>\n'
            '            <div class="sv-most-via sv-most-via-q" role="group" aria-labelledby="svMostViaQ">\n'
            '            <p class="sv-most-via-t" id="svMostViaQ"><b>Haz una consulta</b> <span>por texto o por lugar: la contesta el Inspector con la base.</span></p>\n'
            '            <div class="sv-most-fila"><input id="svMostQ" name="q" type="text" maxlength="300" autocomplete="off" aria-describedby="svMostAy">'
            '<input type="hidden" name="vista" value="1"><button type="submit" class="sz-btn sz-btn-of">Revisar</button></div>\n'
            '            <p class="sv-most-ay" id="svMostAy"></p>\n'
            '            <p class="sv-most-costo" id="svMostCosto" aria-live="polite"></p>\n'
            '            <p class="sv-most-ej"><span>Pruébalo:</span> <span id="svMostEj"></span></p>\n'
            '%s'
            '            </div>\n'
            '            <p class="sv-most-o" id="svMostO" aria-hidden="true" hidden><span>o</span></p>\n'
            '            <div class="sv-most-via sv-most-via-h" id="svMostViaH" role="group" aria-labelledby="svMostViaHT" hidden>\n'
            '            <p class="sv-most-via-t" id="svMostViaHT"><b>Abre una herramienta interactiva</b> <span>un simulador o una aplicación que llenas tú, sin escribir una pregunta.</span></p>\n'
            '            <div class="sv-most-herr" id="svMostHerr" hidden><p id="svMostHerrT">Cada una dice lo que gasta antes de abrirse</p><ul id="svMostHerrL"></ul></div>\n'
            '            <p class="sv-most-appf"><button type="button" class="sv-most-app" id="svMostApp" hidden></button></p>\n'
            '            <label class="sv-most-suelta" id="svMostSuelta" hidden><input type="file" id="svMostArch" multiple class="sr-only">'
            '<span aria-hidden="true">📥</span><span id="svMostSueltaTx"></span><small>Se leen en tu navegador: nada se sube.</small></label>\n'
            '            </div>\n'
            '            %s\n'
            '            <nav class="sv-most-exp" id="svMostExp" aria-labelledby="svMostExpT" hidden><b id="svMostExpT">Explora este tema en la plataforma</b>'
            '<ul id="svMostExpL"></ul></nav>\n'
            '          </form>\n'
            '          <div class="sv-most-res" id="svMostRes" hidden aria-live="polite">'
            '<p class="sv-most-carga" id="svMostCarga">Revisando la base…</p>'
            '<iframe name="av-en-chat" id="svMostMarco" title="La respuesta del Inspector"></iframe></div>\n'
            '          <p class="sv-most-doc" id="svMostDoc" hidden><span aria-hidden="true">🧾</span> Tu documento es el <b>dictamen</b>: tócalo en la revisión '
            '(«Generar dictamen») y se abre listo para imprimir o guardar en PDF, con su folio y su huella.'
            ' <button type="button" class="sv-most-guarda" id="svMostGuarda" hidden>💾 Guardar en mi portafolio de investigaciones</button></p>\n'
            '          <section class="sv-port" id="svPort" hidden aria-labelledby="svPortTit"><h3 id="svPortTit"><span aria-hidden="true">🗂️</span> Tu portafolio de investigaciones</h3>'
            '<p class="sv-port-ay">Lo que guardaste vive solo en este navegador: nadie más lo ve y no sale de aquí. Reábrelo, saca su dictamen o bórralo. '
            'También lo ves en <a href="%s#portafolio">los Expedientes de control interno</a>.</p><ol class="sv-port-lista" id="svPortLista"></ol>'
            '<button type="button" class="sv-port-borra" id="svPortBorra">🗑️ Borrar todo mi portafolio</button></section>\n'
            '          <p class="sv-most-pie">Los archivos se leen en tu navegador y no se suben. Cada cifra trae su documento; la revisión no es un documento oficial ni un peritaje, '
            'y una coincidencia en una lista es una señal para revisar, nunca una acusación. ¿Prefieres platicar? <a href="%s">Abre el Inspector completo ➔</a></p>\n'
            '        </div>') % (json.dumps(datos, ensure_ascii=False).replace('</', '<\\/'), sf.SV_RESP, chips, opciones, lugar,
                               __import__('insp_factura').cero_ciec('svMostCiec', oculto=True), 'expedientes-investigacion.html', sf.SV_CHAT)


# Ronda 9 (pedido del autor, 22-11-2026): los servicios del territorio traen el selector «Entidad + Municipio».
SV_LUGAR = ('radiografia', 'temporada', 'entrega', 'simulacion')
# Ronda 25 (Plan Maestro del autor, 25-11-2026): el Semáforo Patrimonial Inmobiliario. En estos servicios el lugar arma la
# pregunta «Semáforo patrimonial: …» y suma el campo opcional del RFC o la razón social de la desarrolladora; la respuesta la da
# patrimonial() de asistente-charla.js con lo que la base ya tiene. **Nunca un RFC de persona física en el ejemplo.**
SV_PATRI = ('simulacion',)


def sv_entidades():
    """Las 32 entidades con su clave del INEGI y su nombre, del padrón municipal (municipios-efipem.js) y de
    ENTIDADES de cc_predial.py. Si no son 32 o falta un nombre, la generación se detiene."""
    import cc_predial
    txt = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'municipios-efipem.js'), encoding='utf-8').read()
    par = re.findall(r'"([A-ZÉ]+)": \{ cve: "(\d\d)"', txt)
    if len(par) != 32 or any(a not in cc_predial.ENTIDADES for a, _ in par):
        raise SystemExit('Servicios: el padrón municipal no trae las 32 entidades con su clave y su nombre')
    return sorted(((a, c, cc_predial.ENTIDADES[a]) for a, c in par), key=lambda x: x[1])


def sv_pregunta(sid):
    """La pregunta con que el chat contesta un servicio (srv_<id>), y su modo.
    Se probó con los trece: «servicio de <nombre>» llega a su ficha, y con
    ella al dictamen (prueba_auditor.py la cuida)."""
    import servicios_fichas as sf
    nom = {x[0]: x[2] for x in SERVICIOS}[sid]
    return 'servicio de ' + nom[0].lower() + nom[1:], sf.FICHAS[sid]['auditor'][0][1]


def sv_dictamen(q, modo):
    from urllib.parse import quote
    return '%s?q=%s&amp;modo=inspector' % (DICTAMEN, quote(q))  # el dictamen del Inspector de Servicios (21-11-2026)


def sv_acciones(sid, ver=True):
    """Las cuatro puertas de un servicio, iguales en todas sus tarjetas."""
    import servicios_fichas as sf
    q, m = sv_pregunta(sid)
    return ([('Ver el servicio', 'servicio-%s.html' % sid, True)] if ver else []) + [
        ('🔍 Revísalo', sf.revisa_liga(sid), False),  # Ronda 1 (22-11-2026): el Inspector de su servicio
        ('🧾 Dictamen', sv_dictamen(q, m), False),
        ('📝 Cotiza', 'servicios-cotiza.html?servicio=%s#solicitud' % sid, False)]


def sv_apps(sid):
    """Con qué aplicaciones de la plataforma trabaja un servicio (su `hace`), en una línea."""
    import servicios_fichas as sf
    h = sf.FICHAS[sid]['hace']
    return '<span class="sv-card-apps"><span aria-hidden="true">🛠️</span> Funciona con %d aplicaciones: %s</span>' % (
        len(h), ', '.join(html.escape(x[1]) for x in h))


def sv_tarjeta_servicio(s, ver=True, id_=''):
    sid, ico, nom, que = s[0], s[1], s[2], s[3]
    return sv_card(nom, que, ico, COBRO[sid], 'servicio-%s.html' % sid, sv_acciones(sid, ver), SV_TONO.get(s[6], ''), id_, pie=sv_apps(sid))


def sv_monta():
    """Cómo se monta cada servicio en el chat (pedido del autor, 19-11-2026: «contratas
    un servicio, se lo montas al chat y el chat manda el dictamen, la respuesta técnica»):
    {id: [modo, aplicación principal, su nombre]}. La aplicación es la primera de su
    ficha que no es el chat mismo; el chat la abre en su marco (`abre=`) y el dictamen
    respalda su método y sus documentos. Lo lee servicios.js en la cotización."""
    import servicios_fichas as sf
    out = {}
    for s in SERVICIOS:
        f = sf.FICHAS[s[0]]
        app = next((x for x in f['hace'] if not x[3].startswith(sf.CHAT)), None)
        out[s[0]] = [f['auditor'][0][1], app[3] if app else '', app[1] if app else '']
    return out


# Lo que arriesgas si no revisas (pedido del autor, 21-11-2026: «poner estas
# consecuencias de los delitos… o de las sanciones que hay, o no cumplir o no
# verificar bien a tus proveedores o clientes»). Cada renglón cita el texto
# vigente de su ley (las huellas del CFF y la LFPIORPI son las de
# insp_conservacion.LEYES; la del Código Penal Federal, la de SV_CPF). **Nunca un
# monto de multa** (la ley lo fija en UMA y la autoridad lo individualiza) y
# nunca se dice que revisar te libra de nada: (ícono, situación, consecuencia,
# ley, artículo, cita textual, (qué revisa, su aplicación), servicio).
# La fecha es la del texto compilado cuya huella va abajo (LeyesBiblio, «Última reforma DOF
# 13-03-2026», cotejado el 22-11-2026). El decreto del DOF 13-11-2026 aún no está en ese texto y
# falta cotejar si toca el art. 400 Bis: hasta entonces no se cambia la fecha sin cambiar la huella.
SV_CPF = ('Código Penal Federal', 'CPF', 'DOF 13-03-2026', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf',
          'a2d80c4383c5fbc8453cf290c19b7853eb0a5a05d1e366572da384edfafda88c')
SV_CONSECUENCIAS = [
    ('🧾', 'Tu proveedor entra a la lista 69-B definitiva',
     'Sus facturas no producen ni produjeron efecto fiscal: tienes 30 días para probar que la operación existió o para corregir tu declaración.',
     'cff', 'art. 69-B, párrafos quinto y octavo',
     'Los efectos de la publicación de este listado serán considerar, con efectos generales, que las operaciones contenidas en los comprobantes '
     'fiscales expedidos por el contribuyente en cuestión no producen ni produjeron efecto fiscal alguno. […] contarán con treinta días siguientes '
     'al de la citada publicación para acreditar ante la propia autoridad, que efectivamente adquirieron los bienes o recibieron los servicios […], '
     'o bien procederán en el mismo plazo a corregir su situación fiscal',
     ('Revisa un RFC en la 69-B', 'herramienta-inspector-efos.html'), 'seguimiento'),
    ('💸', 'No pruebas la operación ni corriges a tiempo',
     'El SAT determina los créditos fiscales, y esas operaciones se tienen por actos simulados para los delitos del Código Fiscal.',
     'cff', 'art. 69-B, párrafo noveno',
     'determinará el o los créditos fiscales que correspondan. Asimismo, las operaciones amparadas en los comprobantes fiscales antes señalados '
     'se considerarán como actos o contratos simulados para efecto de los delitos previstos en este Código.',
     ('Lee tus facturas contra la 69-B', 'herramienta-inspector-factura.html'), 'facturas'),
    ('⛓️', 'Compras o usas facturas de operaciones que no existieron',
     'De dos a nueve años de prisión. Desde noviembre de 2025 se persigue aunque siga abierto el trámite ante el SAT.',
     'cff', 'art. 113 Bis',
     'Se impondrá sanción de dos a nueve años de prisión, al que por sí o por interpósita persona, expida, enajene, compre o adquiera comprobantes '
     'fiscales que amparen operaciones inexistentes, falsas o actos jurídicos simulados. […] Este delito se investigará y perseguirá '
     'independientemente del estado en que se encuentre el procedimiento administrativo que, en su caso, se haya iniciado.',
     ('Lee tus facturas contra la 69-B', 'herramienta-inspector-factura.html'), 'diligencia'),
    ('🪪', 'Tu actividad es vulnerable y no identificas a tu cliente',
     'Multa de Hacienda por no identificar al cliente ni a su beneficiario controlador. El monto lo fija la ley y lo individualiza la autoridad: no lo damos.',
     'lfpiorpi', 'arts. 18 y 53, fr. II',
     'Se aplicará la multa correspondiente a quienes: […] Incumplan con cualquiera de las obligaciones establecidas en el artículo 18 de esta Ley',
     ('Revisa a tu contraparte en todas las listas', 'herramienta-inspector-padron.html'), 'contrapartes'),
    ('📝', 'Datos falsos, alterados o ilegibles en los avisos',
     'De dos a ocho años de prisión. Desde julio de 2025 también por descuido, salvo que el error se corrija por iniciativa propia antes de que la autoridad lo sepa.',
     'lfpiorpi', 'art. 62',
     'Se sancionará con prisión de dos a ocho años […] a quien: I. Proporcione a quienes deban dar Avisos, información, documentación, datos o imágenes '
     'que sean falsos […]. Los delitos previstos en este artículo admitirán la comisión culposa. La comisión culposa de estos delitos, cuando medie un '
     'error de tipo vencible y éste sea corregido de manera espontánea antes de que la autoridad tome conocimiento del delito, no será sancionada.',
     ('Revisa tu cartera por lote', 'herramienta-inspector-padron.html#lote'), 'contrapartes'),
    ('🏦', 'Recibes o mueves dinero sabiendo que viene de un delito',
     'De cinco a quince años de prisión. El delito pide que lo sepas: revisar no te hace culpable ni inocente, pero deja constancia de qué consultaste y cuándo.',
     'cpf', 'art. 400 Bis',
     'Se impondrá de cinco a quince años de prisión […] al que, por sí o por interpósita persona […] Adquiera, enajene, administre, custodie, posea, '
     'cambie, convierta, deposite, retire, dé o reciba por cualquier motivo […] recursos, derechos o bienes de cualquier naturaleza, cuando tenga '
     'conocimiento de que proceden o representan el producto de una actividad ilícita',
     ('Revisa un nombre en la OFAC y la ONU', 'herramienta-inspector-padron.html'), 'diligencia'),
]
# Las fuentes que más usan los Servicios, con su corte (fuentes.FUENTES).
SV_FUENTES = ['sat-69b', 'listas-sat', 'ofac-onu', 'sancionados', 'comprasmx', 'rpu']


def servicios():
    """Las dos páginas: la de venta y «Por qué Auditavisión»."""
    import fraude
    nom = {x[0]: x[2] for x in SERVICIOS}
    ir = lambda i: '<a href="servicio-%s.html">%s</a>' % (i, nom[i])
    for p in PERFILES:
        for i in p[4]:
            if i not in nom:
                raise SystemExit('Servicios: el perfil «%s» pide el servicio «%s», que no existe' % (p[1], i))
        for liga, _ in p[5]:
            if not os.path.exists(os.path.join(RAIZ, liga.partition('#')[0])):
                raise SystemExit('Servicios: el perfil «%s» enlaza a %s, que no existe' % (p[1], liga))
    if len(PERFILES_CORTO) != len(PERFILES):
        raise SystemExit('Servicios: PERFILES_CORTO y PERFILES no traen los mismos perfiles')
    if set(COBRO) != set(nom):
        raise SystemExit('Servicios: COBRO y SERVICIOS no traen los mismos servicios')
    if {s[6] for s in SERVICIOS} != {l[0] for l in LINEAS}:
        raise SystemExit('Servicios: cada servicio necesita una línea de LINEAS, y cada línea, un servicio')
    for liga in [m[4] for m in MODULOS] + [n[4] for n in SV_NOVEDADES] + [b[1] for b in CIERRE['botones']]:
        arch, _, ancla = liga.partition('#')
        arch = arch.partition('?')[0]
        # Las páginas de cada servicio se escriben en esta misma generación.
        if re.match(r'servicio-([a-z]+)\.html$', arch) and arch[9:-5] in nom:
            continue
        if arch and not os.path.exists(os.path.join(RAIZ, arch)):
            raise SystemExit('Servicios: %s no existe' % liga)
        if not arch and ancla.startswith('sv-') and ancla[3:] not in nom:
            raise SystemExit('Servicios: %s no es un servicio' % liga)
        if arch and ancla and ('id="%s"' % ancla) not in open(os.path.join(RAIZ, arch), encoding='utf-8').read():
            raise SystemExit('Servicios: %s no tiene el ancla #%s' % (arch, ancla))

    # La portada: la propuesta de valor y un selector por necesidad, que lleva
    # a cada familia (11-11-2026).
    puertas = [('prevencion', 'Prevenir fraude y lavado'), ('electoral', 'Entender a mi municipio o a mi estado'),
               ('formacion', 'Capacitar a mi equipo'), ('investigacion', 'Una investigación o una licencia'),
               ('simuladores', 'Simular mi caso o un escenario')]
    import monetizacion
    monetizacion.revisar()
    # Diseño del 11-11-2026 (pedido del autor: «no es algo fácil para el
    # usuario su vista y consumo… nos podemos basar en getquin o WiseCricket»):
    # portada en dos columnas con el producto a la vista, la base contada en
    # una tira, y las familias y los perfiles por pestañas (servicios.js).
    tira = '\n'.join(
        '            <a class="sv-tira-n" href="%s"><span class="sv-tira-cifra">%s</span><span class="sv-tira-et">%s</span></a>'
        % (liga, format(v, ','), html.escape(et)) for _, v, et, _op, _fu, _url, liga in monetizacion.contadores())
    portada = '\n'.join([
        # La imagen del autor va de fondo de este recuadro (pedido del autor, 21-11-2026:
        # «como el fondo de esa sección»), en el lado donde estaba el ejemplo; el ejemplo
        # completo (DEMO) sigue en su página.
        '<div class="sv-hero sv-hero2 sv-hero-foto">',
        '          <div class="sv-hero-izq">',
        '            <p class="sv-hero-pre">Prevención de fraude y de lavado · temporada electoral · formación · investigación</p>',
        '            <p class="sv-hero-tit">Lo que dicen los documentos, antes de que decidas.</p>',
        '            <p class="sv-hero-tx">Antes de pagarle a un proveedor, de aceptar a un cliente, de votar o de recibir un gobierno: '
        'cruzamos la lista 69-B del SAT, los contratos públicos, la ASF y la ley. Te decimos lo que encontramos, lo que falta y quién lo debe.</p>',
        '            <div class="sv-hero-acc"><a class="sz-btn sz-btn-of" href="#necesitas">Elige tu servicio y revísalo</a>'
        '<a class="sz-btn" href="herramienta-inspector-padron.html">Revisa un RFC gratis</a></div>',
        '            <ul class="sv-hero-prom">',
        '              <li><span aria-hidden="true">🧾</span><b>Cada cifra con su documento</b></li>',
        '              <li><span aria-hidden="true">⚖️</span><b>Las mismas reglas</b> para todos</li>',
        '              <li><span aria-hidden="true">🔓</span><b>La consulta es gratis</b></li>',
        '            </ul>',
        '          </div>',
        '        </div>'])

    # La base, contada (idea de getquin, docs/FRAUDE-MERCADO-Y-HOSPEDAJE.md
    # §3.4): cada número se cuenta de su archivo al generar (monetizacion.py).
    base = ('<div class="sv-base">\n%s\n        </div>\n'
            '        <p class="sv-nota">Son conteos de los archivos de la plataforma al generar esta página (<span class="est-chip est-derivado">auditada</span>), '
            'salvo los derechohabientes del ISSSTE, que son la cifra de su Anuario (<span class="est-chip est-oficial">oficial</span>); '
            'cada uno dice de qué documento sale.</p>') % '\n'.join(
        '          <a class="sv-base-n" href="%s">\n'
        '            <span class="sv-base-cifra">%s</span>\n'
        '            <span class="sv-base-et">%s</span>\n'
        '            <span class="sv-base-fu">%s. Fuente: %s</span>\n'
        '          </a>' % (liga, format(v, ','), html.escape(et), html.escape(op[0].upper() + op[1:]), html.escape(fu))
        for _, v, et, op, fu, _url, liga in monetizacion.contadores())

    # ¿Cómo nos sostenemos? (monetizacion.py: SOSTEN, NUNCA, HOY).
    sosten = ('<div class="sv-sosten">\n%s\n        </div>\n'
              '        <div class="sv-nunca">\n          <p class="sv-nunca-tit">Lo que nunca cobramos ni vendemos</p>\n'
              '          <ul>%s</ul>\n        </div>\n'
              '        <p class="sv-nota">%s Lo que rige cada peso está en la <a href="#independencia">Política de independencia</a>.</p>') % (
        '\n'.join('          <a class="sv-sosten-via" href="%s"><span class="sv-ico" aria-hidden="true">%s</span><b>%s</b><span>%s</span></a>'
                  % (liga, ico, tit, tx) for ico, tit, tx, liga in monetizacion.SOSTEN),
        ''.join('<li>%s</li>' % x for x in monetizacion.NUNCA), monetizacion.HOY)

    # Los planes: solo con el interruptor encendido (y entonces con su precio).
    planes = ''
    if monetizacion.MONETIZACION:
        precio = lambda p: ('Gratis' if p['precio'] == 0 else 'Se cotiza' if p['precio'] is None
                            else '$%s MXN más IVA / %s' % (format(p['precio'], ',.0f'), p['periodo']))
        planes = '<div class="sv-planes">\n%s\n        </div>' % '\n'.join(
            '          <article class="sv-plan">\n            <h3 class="sv-tit">%s</h3>\n            <p class="sv-plan-precio">%s</p>\n'
            '            <p class="sv-quien">%s</p>\n            <ul class="sv-lista">%s</ul>\n'
            '            <a class="sz-btn%s" href="%s">%s</a>\n          </article>'
            % (p['nombre'], precio(p), p['para'], ''.join('<li>%s</li>' % x for x in p['agrega']),
               ' sz-btn-of' if p['id'] == 'profesional' else '',
               'enciclopedia-auditavision.html' if p['id'] == 'gratis' else 'servicios-cotiza.html?plan=%s#solicitud' % p['id'],
               'Empieza gratis' if p['id'] == 'gratis' else 'Lo quiero')
            for p in monetizacion.PLANES)

    # Por qué revisar antes de pagar: las cifras de «El fraude en números».
    cf = {c[0]: c for c in fraude.cifras()}
    falta = [k for k in POR_QUE if k not in cf]
    if falta:
        raise SystemExit('Servicios: fraude.cifras() ya no trae %s' % ', '.join(falta))
    porque = '\n'.join(
        '          <article class="sv-dato">\n'
        '            <p class="sv-dato-tit">%s</p>\n'
        '            <p class="sv-dato-cifra">%s %s</p>\n'
        '            <p class="sv-dato-tx">%s%s</p>\n'
        '            <p class="sv-dato-fu">Fuente: <a href="%s" target="_blank" rel="noopener">%s ↗</a></p>\n'
        '          </article>' % (html.escape(c[1]), html.escape(c[2]), '<span class="est-chip est-%s">%s</span>' % (c[4], 'auditada' if c[4] == 'derivado' else c[4]),
                                  html.escape(c[3]), (' <small>(%s)</small>' % html.escape(c[5])) if c[5] else '', esc_attr(c[7][1]), html.escape(c[7][0]))
        for c in (cf[k] for k in POR_QUE))

    perfiles = '\n'.join(
        '          <article class="sv-perfil" data-sv-panel="p%d">\n'
        '            <h3 class="sv-tit"><span class="sv-ico" aria-hidden="true">%s</span> %s</h3>\n'
        '            <p class="sv-quien">%s</p>\n'
        '            <p class="sv-que"><b>Tu reto:</b> %s</p>\n'
        '            <p class="sv-que"><b>Te sirve:</b> %s.</p>\n'
        '            <p class="sv-gratis"><b>Empieza gratis:</b> %s</p>\n'
        '            <a class="sz-btn sv-perfil-btn" href="servicios-cotiza.html?servicio=%s#solicitud">Cotiza para tu caso</a>\n'
        '          </article>' % (n, ico, sec, quien, reto, ', '.join(ir(i) for i in ids),
                                  ' · '.join('<a href="%s">%s</a>' % l for l in libres), ids[0])
        for n, (ico, sec, quien, reto, ids, libres) in enumerate(PERFILES))

    oferta = '\n'.join(
        '          <div class="sv-linea" id="fam-%s" data-sv-panel="%s">\n'
        '            <p class="sv-linea-tit"><span aria-hidden="true">%s</span> %s</p>\n'
        '            <p class="sv-linea-tx">%s</p>\n'
        '            <div class="sv-cards">\n%s\n            </div>\n'
        '          </div>' % (lid, lid, ico, tit, tx, '\n'.join(
            '              ' + sv_card(s[2], s[3], s[1], COBRO[s[0]], 'servicio-%s.html' % s[0], sv_acciones(s[0]), SV_TONO[lid], 'sv-' + s[0],
                                     pie='<dl class="sv-dl"><dt>Recibes</dt><dd>%s</dd><dt>Para quién</dt><dd>%s</dd></dl>' % (s[4], s[5]) + sv_apps(s[0]))
            for s in SERVICIOS if s[6] == lid))
        for lid, ico, tit, tx in LINEAS)
    pestanas = lambda nombre, pares: (
        '<div class="sv-tabs-barra" role="group" aria-label="%s">%s</div>' % (nombre, ''.join(
            '<button type="button" class="sv-tab" data-sv-tab="%s" aria-pressed="%s">%s</button>' % (k, 'true' if n == 0 else 'false', t)
            for n, (k, t) in enumerate(pares))))
    oferta = '<div class="sv-tabs" data-sv-tabs>\n          %s\n          <div class="sv-lineas">\n%s\n          </div>\n        </div>' % (
        pestanas('Familias de servicios', [(lid, '<span aria-hidden="true">%s</span> %s' % (ico, corto)) for (lid, ico, _t, _x), corto in
                                           zip(LINEAS, ['Fraude y lavado', 'Temporada electoral', 'Formación', 'Instituciones e investigación', 'Simuladores'])]), oferta)

    # Fraude y lavado de dinero: el argumento de venta, con sus cifras.
    falta = [k for k in RIESGO_CIFRAS if k not in {c[0] for c in fraude.cifras()}]
    if falta:
        raise SystemExit('Servicios: fraude.cifras() ya no trae %s' % ', '.join(falta))
    for r in RIESGOS:
        for i in r[4]:
            if i not in nom:
                raise SystemExit('Servicios: el riesgo «%s» pide el servicio «%s», que no existe' % (r[1], i))
        arch, _, ancla = r[5][0].partition('#')
        if not os.path.exists(os.path.join(RAIZ, arch)) or (ancla and ('id="%s"' % ancla) not in open(os.path.join(RAIZ, arch), encoding='utf-8').read()):
            raise SystemExit('Servicios: el riesgo «%s» enlaza a %s, que no existe' % (r[1], r[5][0]))
    rc = {c[0]: c for c in fraude.cifras()}
    riesgo = ('<div class="sv-datos sv-datos3">\n%s\n        </div>\n'
              '        <div class="sv-riesgos">\n%s\n        </div>\n'
              '        <p class="sv-limite"><span aria-hidden="true">⚖️</span> %s</p>\n'
              '        <p class="sv-nota">Todas las cifras, con su documento, están en <a href="aprende-fraude-en-numeros.html">El fraude en números</a>.</p>') % (
        '\n'.join(
            '          <article class="sv-dato">\n'
            '            <p class="sv-dato-tit">%s</p>\n'
            '            <p class="sv-dato-cifra">%s %s</p>\n'
            '            <p class="sv-dato-tx">%s%s</p>\n'
            '            <p class="sv-dato-fu">Fuente: <a href="%s" target="_blank" rel="noopener">%s ↗</a></p>\n'
            '          </article>' % (html.escape(c[1]), html.escape(c[2]), '<span class="est-chip est-%s">%s</span>' % (c[4], 'auditada' if c[4] == 'derivado' else c[4]),
                                      html.escape(c[3]), (' <small>(%s)</small>' % html.escape(c[5])) if c[5] else '', esc_attr(c[7][1]), html.escape(c[7][0]))
            for c in (rc[k] for k in RIESGO_CIFRAS)),
        '\n'.join(
            '          <article class="sv-riesgo">\n'
            '            <h3 class="sv-tit"><span class="sv-ico" aria-hidden="true">%s</span> %s</h3>\n'
            '            <p class="sv-riesgo-p"><b>El riesgo</b>%s</p>\n'
            '            <p class="sv-riesgo-p sv-riesgo-si"><b>Lo que hacemos</b>%s</p>\n'
            '            <p class="sv-riesgo-ir">%s · <a href="%s">%s</a></p>\n'
            '          </article>' % (ico, tit, pide, hace, ' · '.join(ir(i) for i in ids), liga[0], liga[1])
            for ico, tit, pide, hace, ids, liga in RIESGOS),
        RIESGO_LIMITE)

    formas = '\n'.join(
        '          <article class="sv-forma">\n'
        '            <span class="sv-ico" aria-hidden="true">%s</span>\n'
        '            <h3 class="sv-tit">%s</h3>\n'
        '            <p class="sv-forma-et">%s</p>\n'
        '            <p class="sv-que">%s</p>\n'
        '            <a class="sv-pide" href="%s">%s ➔</a>\n'
        '          </article>' % f for f in FORMAS)
    linea = ('<div class="sv-tabla-env"><table class="sv-tabla">\n'
             '            <thead><tr><th scope="col">Qué</th><th scope="col">Gratis</th><th scope="col">De pago</th></tr></thead>\n'
             '            <tbody>\n%s\n            </tbody>\n          </table></div>\n'
             '          <p class="sv-nota">La prueba de la línea: si alguien pregunta «¿cobran por la información?», la respuesta siempre es '
             '«no»: se cobra que lo hagamos por ti, que lo recordemos o que te avisemos. %s</p>'
             % ('El Vigía con aviso y memoria opera %s.' % CON_CODIGO if SERVICIOS_OPERAN else 'El Vigía con aviso y memoria se abre con el lanzamiento.',
                '\n'.join('              <tr><th scope="row">%s</th><td data-et="Gratis">%s</td><td data-et="De pago">%s</td></tr>' % g
                         for g in GRATIS_PAGO)))

    dentro, fuera, cierre = ENCAJE
    encaje = ('<div class="sv-encaje">\n%s\n        </div>\n'
              '        <p class="sv-encaje-cierre">%s</p>') % ('\n'.join(
        '          <article class="sv-encaje-lado sv-encaje-%s">\n'
        '            <p class="sv-encaje-tit"><span aria-hidden="true">%s</span> %s</p>\n'
        '            <p class="sv-encaje-quien">%s</p>\n'
        '            <ul>%s</ul>\n'
        '          </article>' % (cl, ico, tit, quien, ''.join('<li>%s</li>' % x for x in items))
        for cl, (ico, tit, quien, items) in (('dentro', dentro), ('fuera', fuera))), cierre)

    diferencia = '\n'.join(
        '          <li class="sv-dif"><span class="sv-ico" aria-hidden="true">%s</span><b>%s</b><span>%s</span></li>' % d
        for d in DIFERENCIA)
    pasos = '\n'.join(
        '          <li class="sv-paso"><span class="sv-paso-num" aria-hidden="true">%d</span>'
        '<span class="sv-paso-ico" aria-hidden="true">%s</span><b>%s</b><span>%s</span></li>' % ((n,) + p)
        for n, p in enumerate(PROCESO, 1))
    lienzo = ('<div class="sv-lienzo" role="list">\n%s\n        </div>\n'
              '        <p class="sv-nota">Es el lienzo de modelo de negocio de nueve bloques (Osterwalder y Pigneur, 2010). '
              'Lo publicamos porque rendimos cuentas de cómo nos sostenemos, igual que pedimos a los gobiernos.</p>') % '\n'.join(
        '          <div class="sv-bloque sv-b-%s" role="listitem"><span class="sv-bloque-num" aria-hidden="true">%s</span>'
        '<b>%s</b><span>%s</span></div>' % b for b in LIENZO)
    demo = ('<div class="sv-demo">\n'
            '          <div class="sv-demo-cab"><span class="sv-demo-et">Datos de ejemplo: la empresa y los hallazgos son ficticios</span>'
            '<p class="sv-demo-tit"><span aria-hidden="true">🏢</span> %s</p><p class="sv-demo-sub">Revisión de un proveedor · fuentes públicas</p></div>\n'
            '          <ol class="sv-demo-lista">\n%s\n          </ol>\n'
            '          <p class="sv-demo-ver"><b>Resultado:</b> %s</p>\n'
            '        </div>') % (DEMO['empresa'], '\n'.join(
        '            <li class="sv-h sv-h-%s"><b>%s</b><span>%s</span><small>%s</small></li>' % (cl, tit, tx, ley)
        for tit, tx, ley, cl in DEMO['hallazgos']), DEMO['veredicto'])
    revisor = ('<div class="sv-revisor">\n          <p class="sv-revisor-tx">%s</p>\n          <ul class="sv-revisor-pts">\n%s\n          </ul>\n        </div>') % (
        REVISOR['tx'], '\n'.join('            <li><span class="sv-ico" aria-hidden="true">%s</span><b>%s</b><span>%s</span></li>' % x for x in REVISOR['puntos']))
    acc_cl = {'Gratis': 'gratis', 'Por encargo': 'encargo'}
    modulos = '<div class="sv-modulos">\n%s\n        </div>' % '\n'.join(
        '          <a class="sv-modulo" href="%s"><span class="sv-mod-et">%s</span><span class="sv-ico" aria-hidden="true">%s</span>'
        '<b>%s</b><span class="sv-mod-tx">%s</span><span class="sv-acceso sv-acceso-%s">%s</span></a>'
        % (esc_attr(liga), et, ico, tit, tx, acc_cl.get(acc, 'pronto'), acc) for et, ico, tit, tx, liga, acc in MODULOS)
    como = '<ol class="sv-como">\n%s\n        </ol>' % '\n'.join(
        '          <li class="sv-como-paso"><span class="sv-como-et">%s</span><b>%s</b><span>%s</span>%s</li>' % (
            et, tit, tx, ('<span class="sv-como-fu">%s</span>' % ''.join('<span>%s</span>' % f for f in fu)) if fu else '')
        for et, tit, tx, fu in COMO)
    novedades = '<ul class="sv-novedades">\n%s\n        </ul>' % '\n'.join(
        '          <li><a class="sv-nov" href="%s"><span class="sv-mod-et">%s</span><b>%s</b><span>%s</span><small>%s</small></a></li>'
        % (esc_attr(liga), et, tit, tx, fecha) for fecha, et, tit, tx, liga in SV_NOVEDADES)
    cierre = ('<div class="sv-cierre">\n          <p class="sv-cierre-tit">%s</p>\n          <p>%s</p>\n          <div class="sv-hero-acc">%s</div>\n'
              '          <p class="sv-nota">%s</p>\n        </div>') % (CIERRE['tit'], CIERRE['tx'], ''.join(
        '<a class="sz-btn%s" href="%s">%s</a>' % (' sz-btn-of' if prim else '', esc_attr(liga), t) for t, liga, prim in CIERRE['botones']), CIERRE['nota'])
    antes = ('<div class="sv-tabla-env"><table class="sv-tabla sv-ad">\n'
             '            <thead><tr><th scope="col">Hoy</th><th scope="col">Con Auditavisión</th></tr></thead>\n'
             '            <tbody>\n%s\n            </tbody>\n          </table></div>') % '\n'.join(
        '              <tr><td data-et="Hoy">%s</td><td data-et="Con Auditavisión">%s</td></tr>' % x for x in ANTES_DESPUES)
    empieza = '<div class="sv-empieza">\n%s\n        </div>' % '\n'.join(
        '          <a class="sv-puerta" href="%s"><span class="sv-ico" aria-hidden="true">%s</span><span class="sv-forma-et">%s</span>'
        '<b>%s</b><span>%s</span><span class="sv-pide">%s ➔</span></a>' % (liga, ico, et, tit, tx, boton)
        for ico, et, tit, tx, liga, boton in EMPIEZA)
    preguntas = '\n'.join(
        '          <details class="sv-faq"><summary>%s</summary><p>%s</p></details>' % q for q in PREGUNTAS)
    politica = '\n'.join('            <li><b>%s</b> %s</li>' % p for p in INDEPENDENCIA)
    opciones = '\n'.join('                <option value="%s">%s</option>' % (s[0], s[2]) for s in SERVICIOS)
    ids_sv = {s[0] for s in SERVICIOS}
    for pq in PAQUETES:
        if not pq['serv'] or set(pq['serv']) - ids_sv:
            raise SystemExit('apartados.py: el paquete %s nombra servicios que no existen: %s' % (pq['id'], ', '.join(set(pq['serv']) - ids_sv)))
        if re.search(r'\$\s?\d', json.dumps(pq, ensure_ascii=False)):
            raise SystemExit('apartados.py: el paquete %s trae un monto; los precios no se publican hasta cerrar los pilotos' % pq['id'])
    nom_sv = {s[0]: s[2] for s in SERVICIOS}
    paq_ops = ('<div class="sv-ops sv-paq" id="svPaquetes" role="group" aria-label="Paquete piloto">%s</div>' % ''.join(
        '<button type="button" class="sv-op" data-paq="%s" aria-pressed="false"><span aria-hidden="true">%s</span> %s</button>' % (pq['id'], pq['ico'], pq['nombre'])
        for pq in PAQUETES))
    paq_datos = json.dumps({pq['id']: [pq['serv'][0], pq['tema'], pq['pregunta']] for pq in PAQUETES}, ensure_ascii=False).replace('</', '<\\/')
    paquetes = ('<p class="sv-nota">%s</p>\n        <div class="sv-paquetes">\n%s\n        </div>\n'
                '        <p class="sv-nota">El precio de cada paquete se fija con los primeros encargos piloto y se publicará aquí, igual para todos. '
                'Mientras tanto, cada cotización llega por escrito y nada se cobra antes de que la aceptes.</p>') % (html.escape(PAQUETES_PORQUE), '\n'.join(
        '          <article class="sv-paquete" id="paquete-%s">\n'
        '            <h3 class="sv-tit"><span class="sv-ico" aria-hidden="true">%s</span> %s</h3>\n'
        '            <p class="sv-quien">%s</p>\n'
        '            <p class="sv-paq-et">Incluye</p>\n            <ul class="sv-lista">%s</ul>\n'
        '            <p class="sv-que"><b>Recibes:</b> %s</p>\n'
        '            <p class="sv-que"><b>Servicios que junta:</b> %s.</p>\n'
        '            <p class="sv-paq-precio"><span class="sz-et">Precio piloto</span> Se cotiza; la tarifa sale de los pilotos.</p>\n'
        '            <a class="sz-btn sz-btn-of" href="servicios-cotiza.html?paquete=%s#solicitud">Cotiza este paquete</a>\n'
        '          </article>' % (pq['id'], pq['ico'], html.escape(pq['nombre']), html.escape(pq['para']),
                                  ''.join('<li>%s</li>' % html.escape(x) for x in pq['incluye']), html.escape(pq['entrega']),
                                  ', '.join('<a href="servicio-%s.html">%s</a>' % (i, html.escape(nom_sv[i])) for i in pq['serv']), pq['id'])
        for pq in PAQUETES))
    sin_ej = [s[0] for s in SERVICIOS if s[0] not in SV_EJEMPLOS]
    if sin_ej:
        raise SystemExit('apartados.py: faltan los ejemplos de cotización (SV_EJEMPLOS) de: %s' % ', '.join(sin_ej))
    campo = lambda i, et, ctl, ayuda='': (
        '            <div class="sv-campo"><label for="%s">%s</label>%s%s</div>'
        % (i, et, ctl, ('<small id="%s-ay">%s</small>' % (i, ayuda)) if ayuda else ''))
    # Las opciones a un toque: cada botón pone su valor en el campo `para`
    # (servicios.js). Con `elige`, el campo es una lista y los botones la
    # sustituyen a la vista; sin él, llenan un campo que sigue siendo libre.
    ops = lambda para, pares, nombre, elige=False: (
        '<div class="sv-ops" data-para="%s"%s role="group" aria-label="%s">%s</div>' % (
            para, ' data-elige' if elige else '', esc_attr(nombre), ''.join(
                '<button type="button" class="sv-op" data-valor="%s" aria-pressed="false">%s</button>' % (esc_attr(v), t) for v, t in pares)))
    mismas = lambda xs: [(x, x) for x in xs]
    serv_ops = ops('svServicio', [(s[0], '<span aria-hidden="true">%s</span> %s' % (s[1], s[2])) for s in SERVICIOS] +
                   [('no-se', '<span aria-hidden="true">🤔</span> No sé, ayúdenme a definirlo')], 'Servicio', True)
    usos = ['Periodismo', 'Organización civil', 'Empresa o despacho', 'Universidad o academia', 'Gobierno o dependencia', 'Uso personal', 'Otro']
    # Paso 0.2 de docs/PLAN-IMPLEMENTACION.md (05-11-2026): con FUNCIONES
    # lleno, «Enviar» manda la solicitud a recibir-formulario (tipo
    # «solicitud»), con el antispam, igual que los formularios de Comunidad
    # (_form_cm). Como lleva nombre y correo, solo se envía si el lector
    # acepta el aviso de privacidad.
    envio, privado, acepta = '', ('🔒 Esta página no guarda ni envía nada por su cuenta: tu solicitud se arma en tu '
                                  'navegador y tú decides cuándo mandarla.'), ''
    if FUNCIONES:
        envio = ' data-funcion="%s/recibir-formulario" data-tipo="solicitud"%s' % (
            esc_attr(FUNCIONES.rstrip('/')), (' data-turnstile="%s"' % esc_attr(TURNSTILE_SITIO)) if TURNSTILE_SITIO else '')
        privado = ('🔒 Primero ves tu solicitud tal como se mandaría; solo llega a Auditavisión si pulsas «Enviar» y aceptas el '
                   '<a href="aviso-de-privacidad.html">aviso de privacidad</a>, porque lleva tu nombre y tu correo para responderte.')
        acepta = ('          <label class="sv-check"><input type="checkbox" id="svAcepta" data-acepta> Acepto el '
                  '<a href="aviso-de-privacidad.html">aviso de privacidad</a> para que guarden mi solicitud y mi correo '
                  '(solo hace falta para enviarla).</label>')
    formulario = '\n'.join([
        '<form class="sv-form" id="svForm" data-canal="%s"%s%s novalidate>' % (esc_attr(CANAL_SOLICITUD), envio, ' data-con-codigo="1"' if SERVICIOS_OPERAN else ''),
        '          <p class="sv-privado">%s</p>' % privado,
        '          <fieldset class="sv-grupo"><legend>Qué quieres investigar</legend>',
        '            <div class="sv-campo"><span class="sv-et" id="svPaqEt">¿Te interesa un paquete piloto? <small>(opcional: llena el servicio, el tema y la pregunta, y los puedes cambiar)</small></span>%s'
        '<script type="application/json" id="svPaquetesDatos">%s</script> <a class="sv-paq-liga" href="servicios-como-se-cobra.html#paquetes">Qué incluye cada uno ➔</a></div>' % (paq_ops, paq_datos),
        campo('svServicio', '1. ¿Qué necesitas? Toca una opción', serv_ops + '<select id="svServicio" name="servicio">\n%s\n                <option value="no-se">No sé, ayúdenme a definirlo</option>\n              </select>' % opciones),
        '            <div class="sv-ejemplos" id="svEjemplos" hidden><span class="sv-et">💡 Ejemplos: toca uno y cámbialo a tu caso</span><div class="sv-ops" id="svEjemplosOps"></div></div>',
        '            <script type="application/json" id="svEjemplosDatos">%s</script>' % json.dumps(SV_EJEMPLOS, ensure_ascii=False).replace('</', '<\\/'),
        '            <script type="application/json" id="svMontaDatos">%s</script>' % json.dumps(sv_monta(), ensure_ascii=False).replace('</', '<\\/'),
        campo('svTema', '2. Tema <span class="sv-req">obligatorio</span>', '<input id="svTema" name="tema" type="text" maxlength="160" required aria-describedby="svTema-ay">',
              'Toca un ejemplo de arriba o escríbelo con tus palabras.'),
        campo('svPregunta', '3. Tu pregunta <span class="sv-req">obligatorio</span>', '<textarea id="svPregunta" name="pregunta" rows="4" maxlength="1500" required aria-describedby="svPregunta-ay"></textarea>',
              'Entre más concreta, mejor: «¿A quién se le pagó y cuánto?» rinde más que «investiguen todo».'),
        '            <div class="sv-dos">',
        campo('svAmbito', 'Ámbito', ops('svAmbito', mismas(['Federal', 'Estatal', 'Municipal', 'Varios']), 'Ámbito', True) +
              '<select id="svAmbito" name="ambito"><option>Federal</option><option>Estatal</option><option>Municipal</option><option>Varios</option></select>'),
        campo('svLugar', 'Entidad o municipio', '<input id="svLugar" name="lugar" type="text" maxlength="120" list="svLugares" placeholder="Elige un estado o escribe tu municipio" aria-describedby="svLugar-ay">'
              '<datalist id="svLugares">%s</datalist>' % ''.join('<option value="%s">' % e for e in SV_ENTIDADES), 'Es opcional.'),
        '            </div>',
        '            <div class="sv-dos">',
        campo('svPeriodo', 'Periodo', ops('svPeriodo', mismas(SV_PERIODOS), 'Periodo') + '<input id="svPeriodo" name="periodo" type="text" maxlength="60" placeholder="O escribe otro">'),
        campo('svPlazo', 'Para cuándo lo necesitas', ops('svPlazo', mismas(SV_PLAZOS), 'Para cuándo lo necesitas') + '<input id="svPlazo" name="plazo" type="text" maxlength="60" placeholder="O escribe una fecha">'),
        '            </div>',
        campo('svDocs', 'Documentos que ya tienes', ops('svDocs', mismas(SV_DOCS), 'Documentos que ya tienes') + '<textarea id="svDocs" name="documentos" rows="2" maxlength="800" placeholder="O pega aquí las ligas o los números"></textarea>',
              'Ligas, números de contrato o de auditoría. Es opcional.'),
        '          </fieldset>',
        '          <fieldset class="sv-grupo"><legend>Quién lo solicita</legend>',
        '            <div class="sv-dos">',
        campo('svNombre', 'Nombre u organización <span class="sv-req">obligatorio</span>', '<input id="svNombre" name="nombre" type="text" maxlength="120" required autocomplete="name">'),
        campo('svCorreo', 'Correo para responderte <span class="sv-req">obligatorio</span>', '<input id="svCorreo" name="correo" type="email" maxlength="160" required autocomplete="email">'),
        '            </div>',
        campo('svUso', 'Para qué lo usarás', ops('svUso', mismas(usos), 'Para qué lo usarás', True) + '<select id="svUso" name="uso">%s</select>' % ''.join('<option>%s</option>' % u for u in usos)),
        '            <div class="sv-campo" role="radiogroup" aria-labelledby="svParteEt"><span class="sv-et" id="svParteEt">¿Eres parte del caso? <span class="sv-req">obligatorio</span></span>',
        '              <label class="sv-radio"><input type="radio" name="parte" value="No"> No</label>',
        '              <label class="sv-radio"><input type="radio" name="parte" value="Sí"> Sí (proveedor, persona servidora pública involucrada o contraparte en un litigio)</label>',
        '            </div>',
        '          </fieldset>',
        '          <label class="sv-check"><input type="checkbox" id="svPolitica" required> Leí la <a href="#independencia">política de independencia</a>.</label>',
        '          <label class="sv-check"><input type="checkbox" id="svAlcance" required> Entiendo que es investigación documental y análisis de indicios, no un dictamen pericial ni asesoría legal.</label>',
        acepta,
        '          <div class="sv-acciones"><button type="submit" class="sz-btn sz-btn-of">Revisar mi solicitud</button>'
        '<button type="reset" class="sz-btn">Empezar de nuevo</button></div>',
        '          <p class="sv-error" id="svError" role="alert" hidden></p>',
        '        </form>',
        '        <div class="sv-resumen" id="svResumen" hidden></div>',
        '        <noscript><p>El formulario necesita JavaScript.</p></noscript>'])
    bloque_sec = lambda i, t, tx, b, **k: dict({'id': i, 'titulo': t, 'texto': tx, 'tarjetas': [], 'bloque': b}, **k)
    cobro = ('<div class="sv-tabla-env"><table class="sv-tabla">\n'
             '            <thead><tr><th scope="col">Servicio</th><th scope="col">Cómo se cobra</th><th scope="col">Para quién</th></tr></thead>\n'
             '            <tbody>\n%s\n            </tbody>\n          </table></div>\n'
             '          <div class="sv-precio" id="precio">\n'
             '          <p><b>Cuánto cuesta.</b> Todavía no hay tarifa publicada, y no vamos a inventarla: las primeras saldrán de encargos piloto. '
             'Cuando las haya, se publicarán aquí, iguales para todos. Lo que se cotiza lleva por escrito cuatro cosas:</p>\n'
             '          <ul class="sv-lista"><li>las horas de investigación y de revisión;</li>'
             '<li>el costo de las fuentes (copias certificadas, bases de datos o trámites);</li>'
             '<li>la forma de entrega;</li><li>un margen para sostener la plataforma.</li></ul>\n'
             '        </div>\n          <h3 class="sv-tit">La línea entre lo gratis y lo de pago</h3>\n          %s') % (
        '\n'.join('              <tr><th scope="row"><a href="servicio-%s.html">%s</a></th><td data-et="Cómo se cobra">%s</td><td data-et="Para quién">%s</td></tr>'
                  % (s[0], s[2], COBRO[s[0]], s[5]) for s in SERVICIOS), linea)
    calendario = ('<ol class="sv-como">\n%s\n        </ol>\n'
                  '        <p class="sv-nota">La jornada del 6 de junio de 2027 sale de la ley electoral (LGIPE, art. 22: el primer domingo de junio). '
                  'La elección judicial se movió a junio de 2028; lo explica el <a href="herramienta-inspector-pregunta.html">Auditor</a>.</p>') % '\n'.join(
        '          <li class="sv-como-paso"><span class="sv-como-et">%s</span><b>%s</b><span>%s</span></li>' % c for c in CALENDARIO)
    gratis = '<div class="sv-cards">\n%s\n        </div>' % '\n'.join(
        '          ' + sv_card(tit, tx, ico, et, liga, tono='modulos', pie='' if et == acc else '<span class="sv-acceso sv-acceso-gratis">%s</span>' % acc)
        for et, ico, tit, tx, liga, acc in MODULOS if acc == 'Gratis')
    mas = ('<p class="sv-nota">¿Quieres ver cómo funciona, por qué revisar antes de pagar, dónde encajamos y cómo nos sostenemos? '
           'Está en <a href="%s">Por qué Auditavisión</a>.</p>' % SV_PORQUE)
    # A las otras páginas van las ligas que aquí eran internas: cada ancla, a
    # la página donde vive (SV_ANCLAS).
    fuera = lambda h: sv_liga(h, SV_PORQUE)
    comun = {'menu': 'Servicios de investigación', 'menu_archivo': 'servicios.html', 'icono': '🔎', 'estilos': ['servicios.css']}
    aviso = ('      <p class="sv-aviso"><span class="sz-et">Ya operan</span> Los Servicios operan para quien tiene un código de acceso vigente: '
             'arma tu solicitud y envíala aquí; te respondemos por escrito. ¿No tienes código? <a href="canjea-tu-codigo.html">Canjéalo o pídelo ➔</a></p>'
             if SERVICIOS_OPERAN else
             '      <p class="sv-aviso"><span class="sz-et">Próximamente</span> Los Servicios se abren con el lanzamiento de la '
             'plataforma. Ya puedes armar tu solicitud y guardarla; el envío se activa entonces.</p>')
    numero = lambda n: ['Cero', 'Uno', 'Dos', 'Tres', 'Cuatro', 'Cinco', 'Seis', 'Siete', 'Ocho', 'Nueve', 'Diez', 'Once', 'Doce', 'Trece', 'Catorce', 'Quince', 'Dieciséis'][n]
    politica_html = ('<div class="sv-politica">\n          <ol class="sv-pol">\n%s\n          </ol>\n'
                     '          <p class="sv-version">Versión 4 · 11 de noviembre de 2026.</p>\n        </div>' % politica)
    # Lo que va en cada página: sus secciones (id, título, texto, bloque, pre).
    contenido = {
        'riesgo': [('riesgo', 'Fraude y lavado de dinero: revísalo antes de pagar',
                    'El fraude es frecuente y casi nunca se denuncia. Por eso la revisión va antes del pago, no después.', riesgo, 'Por qué revisar')],
        'oferta': [('oferta', 'Elige lo que necesitas', '%s servicios en cuatro familias. Toca una familia para ver los suyos.' % numero(len(SERVICIOS)),
                    oferta, 'Los servicios')],
        'sectores': [('sectores', '¿A qué te dedicas?',
                      'Elige tu perfil: lo que te pide tu trabajo, el servicio que lo atiende y con qué puedes empezar hoy, gratis.',
                      '<div class="sv-tabs" data-sv-tabs>\n          %s\n          <div class="sv-perfiles">\n%s\n          </div>\n        </div>' % (
                          pestanas('Perfiles', [('p%d' % n, '<span aria-hidden="true">%s</span> %s' % (p[0], c)) for n, (p, c) in enumerate(zip(PERFILES, PERFILES_CORTO))]),
                          perfiles), 'Tu perfil')],
        'modulos': [('modulos', 'Empieza gratis, hoy', 'Las herramientas que ya puedes usar sin pagar y sin subir tus archivos.', gratis + '\n        ' + mas,
                     'La plataforma')],
        'cobro': [('cobro', 'Cómo se cobra cada servicio', 'Sabes cómo se cobra antes de escribirnos. Solo la investigación a la medida se cotiza.',
                   cobro, 'Precios'),
                  ('paquetes', 'Tres paquetes piloto', 'Lo público es gratis. Lo que se cotiza es el trabajo sobre tus datos, en tres paquetes.',
                   paquetes, 'Paquetes')] + ([('planes', 'Elige tu plan', 'Lo público es gratis siempre. Pagas por el aviso, la memoria y el trabajo.', planes,
                                           'Planes')] if planes else []),
        'calendario': [('calendario', 'Qué abre y cuándo', 'La prevención sirve todo el año; la temporada electoral tiene fecha.', calendario, 'Calendario')],
        'preguntas': [('preguntas', 'Preguntas frecuentes', 'Lo que casi todos preguntan antes de contratar.',
                       '<div class="sv-faqs">\n%s\n        </div>' % preguntas, None)],
        'solicitud': [('solicitud', 'Solicita una cotización', 'Cuéntanos qué quieres saber. Te mostramos tu solicitud antes de mandarla.', formulario, None),
                      ('proceso', 'Cómo trabajamos por encargo', 'Siete pasos. Nada se cobra antes de que aceptes la cotización.',
                       '<ol class="sv-pasos">\n%s\n        </ol>' % pasos, 'El encargo'),
                      ('independencia', 'Política de independencia',
                       '%d compromisos que valen para cada cliente y cada donante, sin excepción.' % len(INDEPENDENCIA), politica_html, None)],
    }
    if set(contenido) != {p[0] for p in SV_PAGINAS}:
        raise SystemExit('Servicios: cada tarjeta de SV_PAGINAS necesita su contenido, y cada contenido, su tarjeta')
    partes = [(p[0], p[1], p[2], p[3]) for p in SV_PAGINAS]
    subpaginas = []
    for sid, archivo, ico, corto, tit, frase in SV_PAGINAS:
        secs = contenido[sid]
        subpaginas.append(dict(comun, **{
            'archivo': archivo, 'menu': corto if corto != 'Servicios' else 'Catálogo', 'titulo': tit, 'icono': ico,
            'padre': ('servicios.html', 'Servicios'),
            'lema': 'Servicios · ' + (corto if corto != 'Servicios' else 'catálogo'), 'entrada': frase,
            'scripts': ['servicios.js'],
            'antes': aviso if sid == 'solicitud' else '',
            'saltos': {s[0]: s[1] for s in secs} if len(secs) > 1 else None,
            'secciones': [bloque_sec(i, t, tx, sv_liga(b, archivo), sin_cab=(len(secs) == 1), **({'pre': pre} if pre else {}))
                          for i, t, tx, b, pre in secs],
            'pie_extra': partes_nav('Servicios', 'servicios.html', '🔎', partes, archivo),
        }))

    # Del chat al servicio: el Inspector (rediseño del 21-11-2026, abajo).
    import servicios_fichas as sf
    # Rediseño del 21-11-2026 (pedido del autor, con getfinos.com de referencia: «muy
    # esquematizado, muy concreto… está muy reiterativo, poco entendible»). Una idea por
    # sección y en este orden: cómo funciona (tres pasos, por el Inspector), qué
    # necesitas (cada familia con sus servicios en una línea: sustituye «de un vistazo»
    # y el tablero), lo que arriesgas si no revisas, la base al día, por qué es seguro,
    # cuánto cuesta y las preguntas. El catálogo completo sigue en su página.
    pasos3 = [
        ('🔍', 'Elige tu servicio y escribe tu caso', 'Toca un servicio aquí abajo: se abre su página del Inspector con ese servicio ya elegido (puedes cambiarlo). '
         'Escribe un RFC, una empresa o un lugar, o sube tus archivos; se leen en tu navegador.'),
        ('🧾', 'Ve la revisión y descarga tu dictamen', 'En esa página, de un vistazo, lo que encontró la base; abajo, la revisión completa con sus fuentes. '
         'Tu documento es el dictamen, con folio y huella: no es un documento oficial ni un peritaje.'),
        ('📝', 'Pide más solo si lo necesitas', 'Lo que la base no hace sola (el aviso cada semana, tu cartera completa, documentos no públicos) se pide con un toque, '
         'con la solicitud ya llena.'),
    ]
    como3 = '<ol class="sv-p3">%s</ol>' % ''.join(
        '<li><span class="sv-p3-n" aria-hidden="true">%d</span><span class="sv-p3-ico" aria-hidden="true">%s</span><b>%s</b><span>%s</span></li>'
        % (n, ico, t, tx) for n, (ico, t, tx) in enumerate(pasos3, 1))
    from insp_conservacion import LEYES as LEYES_CONS
    leyes_sv = dict(LEYES_CONS, cpf=SV_CPF)
    for c in SV_CONSECUENCIAS:
        if c[3] not in leyes_sv or c[7] not in nom:
            raise SystemExit('Servicios: la consecuencia «%s» cita una ley o un servicio que no existen' % c[1])
        if not os.path.exists(os.path.join(RAIZ, c[6][1].partition('#')[0])):
            raise SystemExit('Servicios: la consecuencia «%s» lleva a %s, que no existe' % (c[1], c[6][1]))
    import auditor_bento as _ab
    # Ronda 24: sin emojis en servicios.html; cada consecuencia con su ícono de trazo.
    SV_CON_ICO = {'🧾': 'factura', '💸': 'factura', '⛓️': 'liga', '🪪': 'usuario', '📝': 'pluma', '🏦': 'edificio'}
    arriesga = ('<div class="sv-cons">\n%s\n        </div>\n'
                '        <p class="sv-limite">' + _ab.ico('escudo', 16) + ' Citamos el artículo y su texto vigente, nunca un monto de multa: la ley la fija '
                'en UMA y la autoridad la individualiza. Una infracción no es una sanción, y que una lista te nombre no es una condena (Constitución, art. 20, B, fr. I). '
                'No es asesoría legal.</p>') % '\n'.join(
        '          <article class="sv-con">\n'
        '            <p class="sv-con-cab"><span class="sv-card-ico">%s</span><b>%s</b></p>\n'
        '            <p class="sv-con-pasa">%s</p>\n'
        '            <details class="sv-con-ley"><summary>%s, %s <span class="est-chip est-oficial">oficial</span></summary>'
        '<blockquote>«%s»</blockquote><small><a href="%s" target="_blank" rel="noopener">%s</a>, texto vigente (Cámara de Diputados, última reforma %s; huella SHA-256 <code>%s…</code>).</small></details>\n'
        '            <p class="sv-con-acc"><a href="%s">%s %s con el Inspector %s</a><span class="sv-con-srv">Servicio: %s</span></p>\n'
        '          </article>' % (_ab.ico(SV_CON_ICO.get(ico, 'escudo'), 20), tit, pasa, leyes_sv[ley][1], art, cita, esc_attr(leyes_sv[ley][3]), leyes_sv[ley][0], leyes_sv[ley][2], leyes_sv[ley][4][:12],
                                  esc_attr(sf.revisa_liga(sid)), _ab.ico('lupa', 16), rev[0], _ab.ico('flecha', 14), nom[sid])
        for ico, tit, pasa, ley, art, cita, rev, sid in SV_CONSECUENCIAS)
    import fuentes as fu
    fte = {f['id']: f for f in fu.FUENTES}
    falta = [k for k in SV_FUENTES if k not in fte]
    if falta:
        raise SystemExit('Servicios: SV_FUENTES pide fuentes que no están en fuentes.FUENTES: %s' % ', '.join(falta))
    modo_tx = {'sola': '🤖 Se pone al día sola cada semana', 'aviso': '🔔 Un vigía avisa y se coteja', 'mano': '✋ Se integra a mano'}
    aldia = '\n'.join([
        '<div class="sv-tira">', tira, '        </div>',
        '        <details class="sv-fuentes-mas"><summary><span aria-hidden="true">📚</span> Ver fuentes y cortes (%d)</summary>' % len(SV_FUENTES),
        '        <ul class="sv-fuentes">%s</ul>' % ''.join(
            '<li><b>%s</b><span>%s · %s</span><small>%s</small></li>' % (
                html.escape(fte[k]['que']), html.escape(fte[k]['quien']), html.escape(fu.corte(fte[k])), modo_tx[fte[k]['modo']])
            for k in SV_FUENTES),
        '        <p class="sv-nota">Los números son conteos de los archivos de la plataforma al generar esta página (<span class="est-chip est-derivado">auditada</span>), '
        'salvo los derechohabientes del ISSSTE, cifra de su Anuario (<span class="est-chip est-oficial">oficial</span>). '
        'Cada fuente, con quién la publica, cada cuándo y su próxima revisión, está en <a href="base-al-dia.html">La base al día</a>; '
        'de qué documento sale cada número, en <a href="%s#base">Por qué Auditavisión</a>.</p>' % SV_PORQUE, '        </details>'])
    faq = '<div class="sv-faqs">\n%s\n        </div>' % '\n'.join(
        '          <details class="sv-faq"><summary>%s</summary><p>%s</p></details>' % q for q in PREGUNTAS)
    # Lo nuevo de la plataforma (18-11-2026), integrado a cada servicio y por
    # familia (pedido del autor, 21-11-2026: «cada una de esas novedades… a los
    # servicios que ofrecemos… dividido en las secciones que correspondan»).
    import servicios_fichas as sf
    import servicios_planes as sp
    sp.revisa(SERVICIOS, PERFILES, LINEAS)
    sp.revisa_portal(SERVICIOS, HERRAMIENTAS, modulo_archivo, RAIZ)
    # Las ligas viejas a una sección que se mudó, y las que traen el tema o el
    # servicio (?tema=, ?servicio=, ?plan=), se mandan a su página.
    redir = ('<script>(function () { var m = %s, h = decodeURIComponent(location.hash.slice(1)), q = location.search, '
             'd = m[h] || (/^(sv|fam)-/.test(h) ? m[h.split(\'-\')[0] + \'-*\'] : \'\'); '
             'if (d) { location.replace(d + q + \'#\' + h); return; } '
             'if (/^revisa-[a-z]+$/.test(h)) { location.replace(%s + \'?s=\' + h.slice(7)); return; } '
             'if (/[?&](tema|servicio|plan)=/.test(q)) location.replace(m.solicitud + q + \'#solicitud\'); })();</script>' % (json.dumps(SV_ANCLAS), json.dumps(sf.SV_REVISA)))
    venta = dict(comun, **{
        # Quinta pestaña del menú desde el 02-11-2026 (pedido del autor); del
        # 11-10-2026 a esa fecha fue un módulo del Modo Inspector. Reestructurada
        # el 07-11-2026 sobre el lienzo de nueve bloques; el 11-11-2026, en
        # cuatro familias y, el mismo día, en tablero: cada sección es su página
        # (SV_PAGINAS) y lo demás vive en SV_PORQUE, sin borrar nada.
        'archivo': 'servicios.html', 'titulo': 'Servicios y Planes',
        # Ronda 30 (27-11-2026): un solo encabezado. La cabecera de la plantilla queda solo con las migas y el título
        # para lectores de pantalla (cab_extra 'svp-cab'); lo que se ve es el encabezado de sp.hero(), con la regla del cobro.
        # Ronda 43: la cabecera de la plantilla ya no repite el lema ni la entrada del encabezado (iban ocultos); quedan las migas y el <h1>.
        'lema': '', 'sin_icono_lema': True, 'entrada': '',
        'descripcion': 'Lo que dicen los documentos, antes de que decidas: qué es gratis, los planes con Precio Fundador y los servicios, cada uno con su Inspector.',
        'cab_extra': 'svp-cab',
        'sin_saltos': True, 'redirige': redir + '\n  ' + sp.temprano(),
        'scripts': ['servicios.js', 'sv-catalogo.js', 'sv-pestanas.js'],  # las pestañas por familia, el filtro del mostrador y las cuatro pestañas de la página
        'estilos': ['servicios.css', 'servicios-planes.css'],
        # Ronda 46 (28-11-2026, encargo del autor): un encabezado de dos renglones y cuatro pestañas autónomas (sp.PESTANAS):
        # Planes (abierta al entrar), Servicios, Lo que arriesgas y Preguntas. Cada sección conserva su id de siempre, que es
        # el ancla de su pestaña. Se quitaron el encabezado grande, la regla del cobro en tarjetas y «Cuatro revisiones para empezar».
        'secciones': [
            bloque_sec('propuesta', 'Servicios y Planes', '', sp.cabeza(), sin_cab=True),
            bloque_sec('precio-fundador', 'Qué es gratis y los planes',
                       'Consultar es gratis. Para ir más a fondo: tokens o un plan mensual.', sp.precios(), atr=sp.atr()),
            bloque_sec('necesitas', 'Los %d servicios' % len(SERVICIOS),
                       'Filtra por quién eres o qué buscas. Cada uno abre su Inspector.',
                       '<span id="nuevo"></span><span id="para-quien"></span>' + sp.catalogo(SERVICIOS, LINEAS, COBRO, PERFILES, sf, SERVICIOS_OPERAN, herr_titulos()) +
                       '\n        ' + sp.abierto(RAIZ) + '\n        ' + sp.tira(monetizacion.contadores()), atr=sp.atr()),
            bloque_sec('arriesgas', 'Lo que arriesgas si no revisas',
                       'Lo que dice la ley, con su artículo. Tócalo para leer su texto.', arriesga, atr=sp.atr()),
            bloque_sec('preguntas-f', 'Preguntas frecuentes', 'Lo que casi todos preguntan antes de contratar.', faq +
                       '\n        <p class="svp-nota">Los Servicios y las <a href="donaciones.html">donaciones</a> sostienen el trabajo; ninguno compra lo que publicamos.</p>',
                       atr=sp.atr()),
        ],
        # «Cómo operan» y «Compara los servicios» se quitaron el 22-11-2026 (pedido del autor: «ya quedó
        # superado»); sus páginas siguen vivas y el catálogo, en SV_CATALOGO.
    })
    # La página propia del Inspector de cada servicio (pedido del autor, 22-11-2026: «cada vínculo
    # nos va a dirigir… a una página autónoma independiente… donde va a estar nuestro inspector…
    # manteniendo ese filtrado del servicio que escojas»). ?s=<id> lo deja elegido; &q= ya revisa.
    revisa_pag = dict(comun, **{
        'archivo': sf.SV_REVISA, 'menu': 'El Inspector de tu servicio', 'titulo': 'El Inspector de tu servicio', 'icono': '🔍',
        'padre': ('servicios.html', 'Servicios'), 'lema': 'Servicios · revisa tu caso',
        'entrada': ('Elige tu servicio, escribe tu caso y ve aquí mismo lo que encontró la base, con sus fuentes. '
                    'Tu documento es el dictamen, con folio y huella. Revisar aquí o abrir una herramienta gasta tokens, y te lo decimos antes; el encargo a la medida se cotiza.'),
        'sin_saltos': True, 'scripts': ['sv-mostrador.js'],
        'secciones': [bloque_sec('inspector', 'El Inspector', '', sv_mostrador(sf) +
                                 '\n        <p class="sv-nota"><a href="servicios.html#necesitas">← Todos los servicios</a></p>', sin_cab=True)],
    })
    # «Por qué Auditavisión»: los argumentos y la rendición de cuentas que
    # antes alargaban la página de venta (11-11-2026). Nada se borró.
    porque_pag = dict(comun, **{
        'archivo': SV_PORQUE, 'titulo': 'Por qué Auditavisión',
        'lema': 'Cómo funciona, dónde encajamos y cómo nos sostenemos',
        'entrada': ('Lo que hay detrás de los <a href="servicios.html">Servicios</a>: la base contada, cómo funciona, la evidencia, '
                    'dónde encajamos y cómo nos sostenemos. Lo publicamos porque rendimos cuentas, igual que pedimos a los gobiernos.'),
        'saltos': {'base': 'La base', 'como': 'Cómo funciona', 'por-que': 'La evidencia', 'encaje': 'Dónde encajamos',
                   'sostenemos': 'Cómo nos sostenemos', 'modelo': 'Nuestro modelo'},
        'secciones': [
            bloque_sec('base', 'Nuestra base de datos, contada hoy', 'Lo que ya puedes revisar, gratis, con su documento.', base, pre='La base'),
            bloque_sec('revisor', REVISOR['tit'], '', revisor, pre='Tu revisor de proveedores'),
            bloque_sec('modulos', 'Qué puedes hacer con Auditavisión',
                       'Cada herramienta cruza documentos públicos distintos. Por eso encuentra lo que una revisión a mano no ve.', fuera(modulos), pre='La plataforma'),
            bloque_sec('como', 'Sin contraseñas y sin subir archivos', 'Tres pasos, desde tu navegador.', como, pre='Cómo funciona'),
            bloque_sec('hoy', 'De revisar a mano a revisar con documentos', 'Lo que hoy cuesta horas y lo que cambia con la plataforma.', antes,
                       pre='Hoy y con Auditavisión'),
            bloque_sec('por-que', 'Por qué revisar antes de pagar',
                       'Lo que no se denuncia no llega a ninguna estadística: la prevención vale más que la denuncia. Las cifras salen de '
                       '<a href="aprende-fraude-en-numeros.html">El fraude en números</a>, cada una con su documento.',
                       '<div class="sv-datos">\n%s\n        </div>' % porque, pre='La evidencia'),
            bloque_sec('formas', 'Tres formas de trabajar con nosotros', 'Gratis por tu cuenta, por encargo o para tu institución.',
                       '<div class="sv-formas">\n%s\n        </div>' % fuera(formas)),
            bloque_sec('diferencia', 'Tu información, protegida por diseño', 'Seis razones que puedes comprobar en la plataforma antes de contratar.',
                       '<ul class="sv-difs">\n%s\n        </ul>' % diferencia, pre='Confianza'),
            bloque_sec('encaje', 'Dónde encajamos',
                       'Las plataformas de inteligencia fiscal miran tu información por dentro; nosotros, a tu proveedor y al dinero público por fuera.',
                       encaje, pre='Nuestro lugar'),
            bloque_sec('novedades', 'Lo más nuevo de la plataforma', 'Cada semana sumamos algo. Esto es lo último, con su fecha.', novedades,
                       pre='Últimos lanzamientos'),
            bloque_sec('sostenemos', '¿Cómo nos sostenemos?',
                       'Tres vías, a la vista. Ninguna compra lo que publicamos.', fuera(sosten), pre='Cuentas claras'),
            bloque_sec('modelo', 'Nuestro modelo, a la vista', 'Los nueve bloques de cómo funciona y se sostiene Auditavisión.', lienzo),
            bloque_sec('cierre', CIERRE['tit'], '', fuera(cierre), sin_cab=True),
            bloque_sec('empieza', 'Empieza como prefieras', 'Por tu cuenta, gratis, o con una persona que investigue por ti.', fuera(empieza), pre='Contáctanos'),
            {'id': 'pase', 'titulo': 'Donaciones', 'texto': 'Si lo que quieres es sostener la consulta gratuita, puedes donar. Se abre con el lanzamiento.',
             'tarjetas': [('🐷', 'Donaciones', 'Ayuda a sostener la plataforma, a la vista de todos.', 'donaciones.html', None, None)]},
        ],
    })
    return [venta, revisa_pag] + subpaginas + [porque_pag] + servicio_paginas(comun)


def _ref_corta(cita):
    """El nombre corto de una ficha de Referencias: la ley hasta su sigla, o el
    título del documento que va después de su autor y su fecha."""
    m = re.match(r'[^(\[]{2,200}?\. \((?:s\. f\.|\d{4}[^)]*)\)\. (.+?)(?:\. |$)', cita)
    if m:
        return m.group(1)[:150]
    m = re.match(r'(.{8,160}?\])', cita)
    if m:
        return m.group(1)
    partes = cita.split('. ')
    return (partes[1] if len(partes) > 1 and len(partes[0]) < 50 else partes[0])[:140]


def servicio_paginas(comun):
    """Una página por servicio (pedido del autor, 18-11-2026): qué es, lo que la
    plataforma ya hace gratis (con lo nuevo), qué preguntarle al Auditor y su
    fundamento en la Enciclopedia y en la Biblioteca del Erario. Las fichas viven
    en servicios_fichas.py, que detiene la generación si falta algo."""
    import auditorias
    import servicios_fichas as sf
    base = auditorias.db()
    sf.revisar(SERVICIOS, base)
    refs = {r['id']: r for r in base['referencias_legales']}
    linea = {l[0]: l for l in LINEAS}
    partes = [(s[0], sf.PAGINA % s[0], s[1], s[2]) for s in SERVICIOS]
    modos = {'inspector': '🔍 Inspector', 'periodista': '📰 Periodista', 'ciudadano': '🙋 Ciudadano', 'ambientalista': '🌎 Ambientalista'}
    out = []
    for sid, ico, nom, que, recibe, quien, lid in SERVICIOS:
        f = sf.FICHAS[sid]
        archivo = sf.PAGINA % sid
        cotiza = 'servicios-cotiza.html?servicio=%s#solicitud' % sid
        l = linea[lid]
        cab = '\n'.join([
            '<div class="sv-fx">',
            '          <p class="sv-fx-fam"><a href="%s#fam-%s"><span aria-hidden="true">%s</span> %s</a></p>' % (SV_CATALOGO, lid, l[1], l[2]),
            '          <p class="sv-fx-que">%s</p>' % que,
            '          <dl class="sv-dl sv-fx-dl"><dt>Recibes</dt><dd>%s</dd><dt>Para quién</dt><dd>%s</dd>'
            '<dt>Cómo se cobra</dt><dd>%s. El costo y el plazo te llegan por escrito antes de empezar; si no te conviene, ahí termina.</dd></dl>' % (recibe, quien, COBRO[sid]),
            '          <div class="sv-fx-acc"><a class="sz-btn" href="%s">🔍 Revísalo con el Inspector</a>'
            '<a class="sz-btn" href="%s" target="_blank" rel="noopener">🧾 Genera su dictamen</a>'
            '<a class="sz-btn sz-btn-of" href="%s">📝 Pide una cotización</a></div>' % (
                sf.revisa_liga(sid), sv_dictamen(*sv_pregunta(sid)), cotiza),
            '          <p class="sv-nota">Todo empieza en el chat: te contesta en corto, te da el dictamen y te lleva a fondo. '
            'El dictamen de este servicio respalda qué es, con sus fuentes, su folio y su huella; no es un documento oficial ni un peritaje.</p>',
            '          <p class="sv-limite"><span aria-hidden="true">⚖️</span> %s</p>' % f['no'],
            '        </div>'])
        # Lo nuevo va en su propia sección (pedido del autor, 21-11-2026); lo demás, en «hace».
        tarjetas = lambda xs: '<div class="sv-cards">\n%s\n        </div>' % '\n'.join(
            '          ' + sv_card(t, tx, i, '' if et == 'Nuevo' else et, lg, tono=SV_TONO[lid], pie='' if et == 'Gratis' else '<span class="sv-acceso sv-acceso-gratis">Gratis</span>')
            for i, t, tx, lg, et in xs)
        nuevas = [x for x in f['hace'] if x[4] == 'Nuevo']
        hace_x = [x for x in f['hace'] if x[4] != 'Nuevo']
        hace = tarjetas(hace_x)
        from urllib.parse import quote
        ejemplos = '<ul class="sv-fx-ejs">\n%s\n        </ul>' % '\n'.join(
            '          <li><b>%s</b><span>%s</span><a href="servicios-cotiza.html?servicio=%s&amp;tema=%s&amp;pregunta=%s#solicitud">Úsalo en tu cotización ➔</a></li>'
            % (html.escape(t), html.escape(q), sid, quote(t), quote(q)) for t, q in SV_EJEMPLOS[sid])
        auditor = ('<ul class="sv-fx-chat">\n%s\n        </ul>\n'
                   '        <p class="sv-nota">El Inspector de Servicios contesta en corto con la misma base de la plataforma, y la respuesta completa abre en su página, '
                   'con cada cifra, su documento y tu dictamen.</p>') % '\n'.join(
            '          <li><a href="%s"><span class="sv-fx-modo">%s</span><b>%s</b></a></li>' % (sf.chat_liga(q, m), modos['inspector'], html.escape(q))
            for q, m in f['auditor'])
        biblio = '\n'.join([
            '<div class="sv-fx-bib">',
            '          <div class="sv-fx-col"><p class="sv-fx-col-tit"><span aria-hidden="true">📖</span> <a href="glosario.html">Diccionario</a></p><ul>%s</ul></div>' % ''.join(
                '<li><a href="glosario.html#%s">%s</a></li>' % (glosario_ancla(t), html.escape(t.split(' (')[0])) for t in f['glosario']),
            '          <div class="sv-fx-col"><p class="sv-fx-col-tit"><span aria-hidden="true">📑</span> <a href="fuentes-oficiales.html">Referencias</a></p><ul>%s</ul></div>' % ''.join(
                '<li><a href="fuentes-oficiales.html#%s">[%d] %s</a></li>' % (r, refs[r]['num'], html.escape(_ref_corta(refs[r]['cita_apa']))) for r in f['refs']),
            '          <div class="sv-fx-col"><p class="sv-fx-col-tit"><span aria-hidden="true">📚</span> <a href="enciclopedia-auditavision.html">En la Enciclopedia</a></p><ul>%s%s</ul></div>' % (
                ''.join('<li><a href="%s">%s</a></li>' % (esc_attr(lg), t) for lg, t in f['enciclopedia']),
                '<li><a href="marco-legal.html">Marco Legal Hacendario</a></li><li><a href="expedientes-investigacion.html">Expedientes de control interno</a></li>'),
            '        </div>',
            '        ' + DIC_ENLACE])
        # Ronda 87: las dimensiones del Planisferio que toca el servicio (servicios_planes.EXPLORA), las mismas de la barra
        # de servicios-revisa.html: cada una abre directo (decisión del autor: servicios_fichas.DIRECTAS), y la del Auditor queda lista, sin enviarse.
        import planisferio as _plx, modos as _mdx
        _spx = __import__('servicios_planes')
        _dims = {d[0]: d[2] for d in _plx.DIMENSIONES}
        _spx.revisa_explora(SERVICIOS, _dims, _mdx.MODOS_NOMBRE)
        explora = '<ul class="sv-fx-exp">%s</ul>' % ''.join(
            '<li><a%s href="%s">%s</a></li>' % (' data-directa="seo"' if lg.startswith('planisferio.html') else '', esc_attr(lg), html.escape(t))
            for t, lg in _spx.explora_dims(sid, _dims) +
            [_spx.explora_auditor(sid, SV_ENTRADA[sid][3][0], _mdx.MODOS_NOMBRE, sf.CHAT)])
        usa = [p for p in PERFILES if sid in p[4]]
        riesgos = [r for r in RIESGOS if sid in r[4]]
        quienes = ''
        if usa or riesgos:
            quienes = '<ul class="sv-lista">%s%s</ul>' % (
                ''.join('<li><span aria-hidden="true">%s</span> <a href="servicios-tu-perfil.html"><b>%s</b></a>: %s</li>' % (p[0], p[1], p[3]) for p in usa),
                ''.join('<li><span aria-hidden="true">%s</span> <a href="servicios-fraude-y-lavado.html"><b>%s</b></a>: %s</li>' % (r[0], r[1], r[2]) for r in riesgos))
        hermanos = [x for x in SERVICIOS if x[6] == lid and x[0] != sid]
        otros = '<div class="sv-cards">\n%s\n        </div>' % '\n'.join(
            '          ' + sv_tarjeta_servicio(x) for x in hermanos) if hermanos else ''
        secs = [{'id': 'servicio', 'titulo': nom, 'texto': '', 'tarjetas': [], 'bloque': cab, 'sin_cab': True},
{'id': 'ejemplos', 'titulo': 'Lo que puedes encargarnos', 'pre': 'Por encargo', 'tarjetas': [],
                 'texto': 'Ejemplos de redacción, sin cifras ni nombres. Toca uno y cámbialo a tu caso.', 'bloque': ejemplos},
                {'id': 'auditor', 'titulo': 'Pregúntale al Auditor', 'pre': 'En el chat', 'tarjetas': [],
                 'texto': 'Preguntas que el chat ya contesta sobre este tema. Cada una abre con su modo; si su respuesta cita datos, trae «Generar dictamen».', 'bloque': auditor},
                {'id': 'explora', 'titulo': 'Explora este tema en la plataforma', 'pre': 'En el Planisferio', 'tarjetas': [],
                 'texto': 'Las dimensiones del Planisferio que toca este servicio y su modo del Auditor. La pregunta queda escrita y no se envía hasta que la confirmas.',
                 'bloque': explora},
                {'id': 'fundamento', 'titulo': 'Su fundamento, en la Biblioteca del Erario', 'pre': 'La ley y los términos', 'tarjetas': [],
                 'texto': 'Los términos del Diccionario, las leyes y documentos de Referencias y las páginas de la Enciclopedia en que se apoya este servicio.',
                 'bloque': biblio}]
        if f.get('venta'):
            # La página de venta de un servicio (el Vigía, 22-11-2026): su módulo arma las secciones y las cifras.
            import importlib
            secs[1:1] = importlib.import_module(f['venta']).secciones()
        if hace_x:
            secs.insert(1, {'id': 'hace', 'titulo': 'Lo que la plataforma ya hace por ti, gratis', 'pre': 'Empieza hoy', 'tarjetas': [],
                 'texto': 'Las aplicaciones con que trabaja este servicio. Antes de pedirlo, úsalas tú: cada una se abre montada en el chat del Auditor, '
                          'con su respuesta y su dictamen.', 'bloque': hace})
        if nuevas:
            secs.insert(1, {'id': 'nuevo', 'titulo': 'Lo nuevo en este servicio', 'pre': 'Novedades', 'tarjetas': [],
                            'texto': 'Lo que llegó a la plataforma en noviembre de 2026 y aprovecha este servicio. Lo usas gratis hoy; '
                                     'por encargo lo llevamos más lejos.', 'bloque': tarjetas(nuevas)})
        if quienes:
            secs.append({'id': 'para-quien', 'titulo': 'A quién le sirve', 'pre': 'Perfiles y riesgos', 'tarjetas': [],
                         'texto': 'Los perfiles y los riesgos que atiende este servicio.', 'bloque': quienes})
        if otros:
            secs.append({'id': 'familia', 'titulo': 'De la misma familia', 'pre': '%s %s' % (l[1], l[2]), 'tarjetas': [],
                         'texto': l[3], 'bloque': otros})
        out.append(dict(comun, **{
            'archivo': archivo, 'titulo': nom, 'icono': ico, 'menu': nom,
            'padre': ('servicios.html', 'Servicios'), 'padre2': (SV_CATALOGO, 'Catálogo'),
            'lema': 'Servicios · %s' % l[2], 'entrada': que,
            'saltos': {x['id']: x.get('pre') or x['titulo'] for x in secs if x['id'] != 'servicio'},
            'secciones': secs,
            'pie_extra': partes_nav('Los servicios', SV_CATALOGO, '🧰', partes, archivo),
        }))
    return out


# Comunidad, primera version (propuesta de Astra, punto 11; entrega 7,
# 10-10-2026): proponer temas, senalar errores y compartir el estado de
# cuenta. Sin perfiles, comentarios ni cuentas: eso necesita servidor. Los
# formularios los arma assets/auditor/js/comunidad.js en el navegador y no
# envian nada mientras CANAL_COMUNIDAD este vacio (se abre con el dominio,
# igual que CANAL_SOLICITUD). Cada pagina lleva al pie «¿Viste un error?».
CANAL_COMUNIDAD = ''
# La base de datos (paso 2.7 del plan v2, 27-10-2026). Cuando el autor cree el
# proyecto de Supabase, FUNCIONES lleva la dirección de sus funciones
# (https://TU-PROYECTO.supabase.co/functions/v1) y TURNSTILE_SITIO la llave
# PÚBLICA del antispam de Cloudflare (la secreta va solo en Supabase). Vacías,
# nada se envía: el texto se arma en el navegador, como hasta hoy. Antes de
# llenarlas, AVISO_CONSERVACION debe decir cuánto tiempo se guardan los envíos:
# el aviso de privacidad cambia ANTES de recabar el primer dato, o la
# generación se detiene.
FUNCIONES = 'https://nuqiyzcilbrrlezmesnf.supabase.co/functions/v1'
TURNSTILE_SITIO = '0x4AAAAAAFvaChN1BsDAhY5L'  # pública (autor, 01-11-2026)
# Decisión del autor, 30-10-2026: 12 meses (la migración 20261030000005 lo cumple).
AVISO_CONSERVACION = ('Lo que envías se guarda <b>12 meses</b> desde que llega y luego se borra solo. Una fe de erratas que '
                      'publicamos se queda a la vista, pero sin tu correo. Para pedir que lo borremos antes, escríbenos '
                      'desde el mismo correo.')

if FUNCIONES:
    # Con el envío encendido, el aviso dice qué se guarda (tabla envios de la
    # migración 20261024000001) y por cuánto tiempo, o no se genera nada.
    if len(AVISO_CONSERVACION.strip()) < 10:
        raise SystemExit('apartados.py: FUNCIONES está lleno pero AVISO_CONSERVACION no: el aviso de privacidad '
                         'debe decir cuánto se guardan los envíos antes de recabar el primer dato')
    def _cambia(txt, viejo, nuevo):
        if viejo not in txt:  # si alguien reescribe el aviso, este parche no puede fallar en silencio
            raise SystemExit('apartados.py: el aviso de privacidad cambió; actualiza el texto del envío encendido')
        return txt.replace(viejo, nuevo)
    for _sec in AVISO['secciones']:
        if _sec['id'] == 'cambios':
            _sec['bloque'] = ('<p>El envío de formularios ya está conectado y este aviso lo describe arriba. Si algún día se guarda '
                              'algo más, este aviso lo dirá antes, y la fecha de arriba cambiará.</p>')
        if _sec['id'] == 'datos':
            _sec['bloque'] = _cambia(_sec['bloque'], '<b>Ninguno en un servidor nuestro.</b> ', '<b>Lo que tú envías</b> y, sin nada que diga quién eres, las preguntas que el Auditor no supo '
                                     'contestar y cómo se usa la plataforma (abajo). ')
            _sec['bloque'] = _cambia(_sec['bloque'], 'Solo las ves tú; si quieres, las copias y nos las mandas.',
                                     'Además, <b>cada una nos llega sola</b>, sin tu nombre ni tu correo: la pregunta, si no supo '
                                     'contestarla o la marcaste «No era lo que buscaba», la ficha que te dio, la versión de la página, el '
                                     'modo del chat y una huella cifrada de tu conexión (no tu dirección IP) para frenar el abuso. Para qué: '
                                     'saber qué fichas faltan primero. Se borra sola a los <b>12 meses</b>. Por eso, <b>no escribas datos '
                                     'personales en tus preguntas</b>.')
            _sec['bloque'] = _cambia(_sec['bloque'],
                'No hay registro, ni cuentas, ni herramientas de analítica de terceros, ni cookies propias. '
                'Los formularios (algo raro con el dinero público, un dato mal, un tema para investigar) arman el texto en tu pantalla '
                'para que tú lo copies o lo descargues: no se envían solos.',
                'No hay registro, ni cuentas, ni herramientas de analítica de terceros, ni cookies propias. Los formularios (algo raro con el dinero '
                'público, un dato mal, un tema para investigar) arman el texto en tu pantalla; <b>solo si pulsas «Enviar»</b> llega a '
                'nuestra base de datos (Supabase), con: el tipo de mensaje, el asunto, el texto que escribiste, la página desde donde lo '
                'mandaste, el enlace al documento que citaste, tu correo <b>solo si lo escribes y aceptas este aviso</b>, y una huella '
                'cifrada de tu conexión (no tu dirección IP) para frenar el spam. Para qué: atender tu reporte, corregir el dato o '
                'investigar el tema, y responderte. En la <b>solicitud de un servicio</b> (página Servicios), tu nombre u organización y tu '
                'correo van dentro del texto, porque sin ellos no podemos cotizarte: por eso solo se envía si aceptas este aviso. '
                + AVISO_CONSERVACION.strip())
    AVISO['entrada'] = _cambia(AVISO['entrada'], 'y hoy ningún dato tuyo sale de tu navegador',
                                                'y de tu navegador solo sale lo que tú decides enviar y, para mejorar la plataforma, '
                                                'qué páginas abres y qué tocas, sin nada que diga quién eres (<a href="#uso">cómo lo medimos y cómo apagarlo</a>)')
    AVISO['lema'] = 'Qué sabemos de ti: lo que nos mandas y cómo se usa la plataforma, nunca quién eres'

# Fe de erratas: correcciones reales, documentadas en CONTEXT.md. Politica
# de independencia, compromiso «De que respondemos»: se corrige en publico
# diciendo que cambio. (fecha, donde, que estaba mal, que se hizo, enlace)
ERRATAS = [
    ('18-11-2026', 'Noticiero, «Al momento»: la Ley de Ingresos 2027 en el Senado',
     'La nota decía que el IVA estimado para 2027 es de $1,768,717.3 millones, como se dijo en la tribuna del Senado.',
     'La Ley de Ingresos publicada en el DOF el 13 de noviembre de 2026 (art. 1o.) dice $1,768,017.3 millones. Se corrigió con la ley como fuente.',
     'noticias-al-momento-senado-ley-de-ingresos-2027.html'),
    ('24-10-2026', 'Referencias y Gasto público',
     'La ficha [11] del Presupuesto de Egresos 2026 y la página «¿Quién lo aprueba?» decían que se publicó en el DOF el 28 de noviembre de 2025.',
     'Se publicó el 21 de noviembre de 2025: así lo dice el propio documento de la Cámara de Diputados. Se corrigieron las dos.',
     'fuentes-oficiales.html#ref-pef2026'),
    ('10-10-2026', 'Calculadora Cívica',
     'El comparador «Tú contra ellos» usaba un ingreso de referencia de $15,000 que no salía de ningún documento.',
     'Se retiró. Ahora, si no escribes tu ingreso, usa el salario mínimo general mensual de 2026 ($9,451.20, CONASAMI), rotulado como ejemplo oficial.',
     'herramienta-calculadora.html'),
    ('10-10-2026', 'Tren Maya',
     'El recuadro del peritaje mostraba 515,487 mdp sin cotejo contra su documento.',
     'Se retiró la cifra; el dato quedó como retirado, con su motivo y el enlace al expediente de la Auditoría Superior.',
     'auditoria-tren-maya.html'),
    ('10-10-2026', 'Programas sociales',
     'La pensión (S176) mostraba 465,048 mdp como devengado, cuando es el aprobado; IMSS-Bienestar traía 128,900 mdp sin documento; las becas eran un solo renglón de 87,540 mdp sin documento.',
     'Se retiraron las tres. Las becas se separaron en S072 y S311 con aprobado y devengado de la Cuenta Pública 2024; la pensión e IMSS-Bienestar quedaron pendientes.',
     'pendientes.html'),
    ('09-10-2026', 'Marco legal hacendario',
     'Había dos «preceptos» de la Ley de Ingresos que no existen, y la extinción de los fideicomisos judiciales se atribuía al transitorio Cuarto, con «13 fideicomisos» y «$15,434 mdp» que el decreto no menciona.',
     'Se retiraron los dos preceptos, se corrigió el transitorio (es el Décimo) y se quitaron las cifras. Cada precepto se cotejó palabra por palabra con su texto vigente.',
     'marco-legal.html'),
    ('27-09-2026', 'Personajes relevantes',
     'Las fichas de personajes de la antigua Enciclopedia no citaban fuentes.',
     'Se retiraron. Lo que se rescató después se verificó afirmación por afirmación contra documentos oficiales.',
     None),
]


def _campo_cm(i, et, ctl, ayuda=''):
    return ('            <div class="sv-campo"><label for="%s">%s</label>%s%s</div>'
            % (i, et, ctl, ('<small>%s</small>' % ayuda) if ayuda else ''))


def _form_cm(id_, asunto, campos, boton, tipo=''):
    envio = ''
    if FUNCIONES and tipo:
        envio = ' data-funcion="%s/recibir-formulario" data-tipo="%s"%s' % (
            esc_attr(FUNCIONES.rstrip('/')), tipo, (' data-turnstile="%s"' % esc_attr(TURNSTILE_SITIO)) if TURNSTILE_SITIO else '')
    return '\n'.join([
        '<form class="sv-form cm-form" id="%s" data-canal="%s" data-asunto="%s"%s novalidate>' % (id_, esc_attr(CANAL_COMUNIDAD), esc_attr(asunto), envio),
        '\n'.join(campos),
        '          <div class="sv-acciones"><button type="submit" class="sz-btn sz-btn-of">%s</button>'
        '<button type="reset" class="sz-btn">Empezar de nuevo</button></div>' % boton,
        '          <p class="sv-error cm-error" role="alert" hidden></p>',
        '        </form>',
        '        <div class="sv-resumen cm-resumen" hidden></div>'])


def formas(pre):
    """Los tres formularios de «Cuéntanos lo que viste» (fusion del 10-10-2026:
    el cajon de la cabecera y la pagina comunidad.html usan los mismos). pre
    distingue los id: 'cm' en la pagina, 'pt' en el cajon de cada pagina."""
    ob = ' <span class="sv-req">obligatorio</span>'
    privado = ('          <p class="sv-privado">🔒 Nada se envía ni se guarda por su cuenta: el texto se arma en tu navegador. '
               'Puedes firmar con seudónimo; el correo es opcional y solo sirve para responderte.</p>')
    if FUNCIONES:
        privado = ('          <p class="sv-privado">🔒 Primero ves el texto tal como se mandaría; solo llega a Auditavisión si pulsas «Enviar». '
                   'Puedes firmar con seudónimo; el correo es opcional, solo sirve para responderte y se guarda únicamente si aceptas el '
                   '<a href="aviso-de-privacidad.html">aviso de privacidad</a>.</p>')

    def c(sufijo, et, ctl, ayuda=''):
        i = pre + sufijo
        return _campo_cm(i, et, ctl.replace('{id}', i), ayuda)

    def firma(p):
        campos = [c(p + 'Firma', 'Firma o seudónimo', '<input id="{id}" type="text" maxlength="80">'),
                  c(p + 'Correo', 'Correo (opcional)', '<input id="{id}" type="email" maxlength="160">')]
        if FUNCIONES:
            campos.append('            <label class="sv-check"><input type="checkbox" id="%sAcepta" data-acepta> Acepto el '
                          '<a href="aviso-de-privacidad.html">aviso de privacidad</a> para que guarden mi correo</label>' % (pre + p))
        return campos
    reporte = _form_cm(pre + 'Reporte', 'Reporte ciudadano', [privado,
        '          <p class="sv-privado pt-aviso">⚠️ No escribas datos bancarios, documentos de identidad ni información de terceros que pueda ponerlos en riesgo.</p>',
        c('RepQue', 'Qué fue' + ob, '<select id="{id}" required><option value="">Elige una opción</option>'
          '<option>Una obra que no cuadra</option><option>Un contrato o una compra sospechosa</option>'
          '<option>Uso electoral de un programa social</option><option>Un cobro o trámite indebido</option>'
          '<option>Una duda sobre gasto o presupuesto</option></select>'),
        c('RepDonde', 'Dónde' + ob, '<input id="{id}" type="text" maxlength="200" required>',
          'Entidad, municipio, colonia y una referencia física. Una dirección vale más que un adjetivo.'),
        c('RepCuando', 'Cuándo', '<input id="{id}" type="text" maxlength="80">',
          'La fecha o el periodo: los fondos se fiscalizan por ejercicio anual.'),
        c('RepVio', 'Qué viste' + ob, '<textarea id="{id}" rows="4" maxlength="1500" required></textarea>',
          'La obra, el contrato, el programa o el trámite, con su nombre tal como aparece en la placa o en el recibo.'),
        c('RepDinero', 'Con qué dinero', '<input id="{id}" type="text" maxlength="160">',
          'Si lo sabes: Ramo 33, FISMDF, FORTAMUN, recurso estatal o propio del municipio.'),
        c('RepPrueba', 'Con qué prueba', '<input id="{id}" type="text" maxlength="300">',
          'Una foto con fecha, un número de contrato, una factura, un acta de entrega.'),
        ] + firma('Rep'), 'Revisar mi reporte', 'reporte')
    tema = _form_cm(pre + 'Tema', 'Propuesta de tema', [privado,
        c('TemaQue', 'Tema' + ob, '<input id="{id}" type="text" maxlength="160" required>',
          'Por ejemplo: las compras de un hospital, una obra de tu municipio, un fideicomiso.'),
        c('TemaPor', 'Por qué importa' + ob, '<textarea id="{id}" rows="3" maxlength="1200" required></textarea>'),
        c('TemaDonde', 'Entidad o municipio', '<input id="{id}" type="text" maxlength="120">'),
        c('TemaDocs', 'Documentos oficiales que conozcas', '<textarea id="{id}" rows="2" maxlength="800"></textarea>',
          'Ligas a la Auditoría Superior, Compranet, el DOF o Transparencia. Si no tienes, no pasa nada.'),
        ] + firma('Tema'), 'Revisar mi propuesta', 'tema')
    error = _form_cm(pre + 'Error', 'Señalamiento de error', [privado,
        c('ErrPagina', 'Página' + ob, '<input id="{id}" class="cm-pagina" type="text" maxlength="200" required>',
          'Si abriste esto desde una página, ya está escrita.'),
        c('ErrDato', 'Qué dato está mal' + ob, '<textarea id="{id}" rows="2" maxlength="800" required></textarea>'),
        c('ErrDice', 'Qué dice el documento oficial' + ob, '<textarea id="{id}" rows="2" maxlength="800" required></textarea>'),
        c('ErrFuente', 'Enlace al documento' + ob, '<input id="{id}" type="url" maxlength="400" required placeholder="https://">',
          'Sin documento no podemos corregir: es la misma regla que seguimos nosotros.'),
        ] + firma('Err'), 'Revisar mi señalamiento', 'errata')
    return {'reporta': reporte, 'tema': tema, 'error': error}


def erratas_html():
    """La lista de la fe de erratas (comunidad-erratas.html y el cajon)."""
    lista = '\n'.join(
        '            <li class="cm-errata"><span class="cm-errata-fecha">%s</span><b>%s</b>'
        '<span><span class="cm-errata-et">Estaba mal:</span> %s</span><span><span class="cm-errata-et">Qué hicimos:</span> %s</span>%s</li>'
        % (e[0], e[1], e[2], e[3], (' <a href="%s">Ver la página ➔</a>' % e[4]) if e[4] else '') for e in ERRATAS)
    return '<ol class="cm-erratas">\n%s\n          </ol>' % lista


def compartir_html():
    """El bloque para compartir el Estado de Cuenta (pagina y cajon)."""
    return ('<div class="cm-compartir" data-url="%sestado-de-cuenta.html" '
            'data-texto="El contexto dimensional de las cuentas de México: de dónde sale el dinero público y en qué se gasta, con fuentes oficiales.">\n'
            '          <p>El <a href="estado-de-cuenta.html">Contexto dimensional</a> resume 2024, 2026 y 2027 en cuatro dimensiones, '
            'cada cifra con su fuente. Compártelo: entre más gente lo lea, más difícil es que el dinero público pase sin que nadie lo vea.</p>\n'
            '          <div class="sv-acciones cm-redes"></div>\n'
            '          <p class="cm-nota">Si sacaste tu cuenta personal en la <a href="herramienta-calculadora-ticket.html">Calculadora Cívica</a>, '
            'compartimos solo el enlace: tu ingreso nunca sale de tu navegador.</p>\n'
            '          <noscript><p>Para compartir, copia esta dirección: %sestado-de-cuenta.html</p></noscript>\n'
            '        </div>') % (SITIO, SITIO)


# Las cinco rutas de «Cuéntanos lo que viste» (id, icono, titulo, para que).
RUTAS = [
    ('reporta', '🏗️', 'Algo raro con el dinero público',
     'Una obra que no cuadra, un contrato o una compra sospechosa, un programa social usado en campaña, un cobro indebido.'),
    ('error', '✏️', 'Un dato mal en esta plataforma',
     'Una cifra que no coincide con su documento oficial. Si tienes razón, se corrige y entra a la fe de erratas.'),
    ('tema', '💡', 'Un tema que deberíamos investigar',
     'Lo que te gustaría que revisáramos, con los documentos que conozcas.'),
    # Compartir y la fe de erratas entraron al cajon el 24-10-2026 (pedido del
    # autor): las cinco partes de comunidad.html se abren desde la cabecera.
    ('compartir', '📣', 'Comparte el Estado de Cuenta',
     'Un enlace para que más gente vea de dónde sale el dinero público y en qué se gasta.'),
    ('erratas', '📋', 'Fe de erratas',
     'Cada corrección que hemos hecho: qué estaba mal y qué cambió.'),
]
DENUNCIA = ('Esto ordena tu reporte, pero <b>no es una denuncia</b>. La única vía con efecto jurídico es un canal oficial: '
            '<a href="garantias-brujula.html">la brújula de las seis puertas</a> te dice cuál toca, si admite anonimato '
            'y qué tener a la mano.')

RUTA_HTML = '''      <details class="pt-ruta" name="pt-ruta" data-ruta="{id}">
        <summary><span class="pt-ico" aria-hidden="true">{ico}</span><span class="pt-sum"><b>{tit}</b><span>{que}</span></span></summary>
        <div class="pt-ruta-cuerpo">
        {form}{extra}
        </div>
      </details>'''

PUERTA_HTML = '''  <div class="pt-velo" id="ptVelo" hidden></div>
  <aside class="pt-cajon" id="ptCajon" role="dialog" aria-modal="true" aria-labelledby="ptTit" hidden>
    <div class="pt-cab">
      <div>
        <span class="pt-kicker">📢 Cuéntanos lo que viste</span>
        <h2 class="pt-tit" id="ptTit">¿Qué viste?</h2>
        <p class="pt-sub">Elige una de las cinco rutas. Nada se envía ni se guarda por su cuenta: el texto se arma en tu navegador y tú decides si lo copias, lo descargas o nos lo mandas.</p>
      </div>
      <button type="button" class="pt-cerrar" data-pt-cerrar aria-label="Cerrar">✕</button>
    </div>
    <div class="pt-cuerpo">
{rutas}
      <p class="pt-pie">Todo esto vive también en su página: <a href="comunidad.html">Cuéntanos lo que viste</a> · <a href="garantias.html">Garantías cívicas: a qué puerta tocar</a></p>
    </div>
  </aside>'''


def puerta():
    """«Cuéntanos lo que viste»: la unica puerta para escribirnos (fusion del
    10-10-2026 con «¿Viste un error?», que estaba al pie). El boton de la
    cabecera abre este cajon en cada pagina; sin JavaScript lleva a
    comunidad.html. Lo abre y lo cierra comunidad.js. index.html recibe la
    misma copia entre marcas (poner_puerta)."""
    f = formas('pt')
    f['compartir'] = compartir_html()
    f['erratas'] = erratas_html()
    rutas = [RUTA_HTML.format(id=id_, ico=ico, tit=tit, que=que, form=f[id_],
                              extra=('\n          <p class="pt-nota">%s</p>' % DENUNCIA) if id_ == 'reporta' else '')
             for id_, ico, tit, que in RUTAS]
    return PUERTA_HTML.format(rutas='\n'.join(rutas))


# Ágora cívica en su propia pagina (decision del autor, 10-10-2026): antes
# era la primera pestana de Participa y se desplegaba ahi. Ahora es una red
# de replica y dialogo: perfil, muro, replicas, apoyos e insignias. Todo vive
# en el navegador del lector hasta que haya servidor, y la pagina lo dice.
# Lo pinta assets/auditor/js/agora.js; los hilos usan la misma llave que el
# foro anterior (auditavision_foro_debates), asi que no se pierde nada.
# Temas: (id, icono, nombre, pagina de la plataforma con sus datos).
AGORA_TEMAS = [
    ('presupuesto', '📊', 'Presupuesto', 'sigue-el-dinero.html'),
    ('megaobras', '🏗️', 'Megaobras', 'herramienta-megaobras.html'),
    ('deuda', '📈', 'Deuda', 'auditoria-deuda-soberana.html'),
    ('municipios', '📍', 'Estados y municipios', 'auditoria-ramo-33.html'),
    ('salud', '💊', 'Salud y medicinas', 'auditoria-megafarmacia.html'),
    ('ambiente', '🌳', 'Ambiente', 'herramienta-ambiente.html'),
    # Ronda 60: los tres pilares nuevos de la base, cada uno con su página.
    ('antilavado', '', 'Antilavado', 'pld-simulador-antilavado.html'),
    ('fiscal', '', 'Fiscal', 'fiscal-reforma-2027.html'),
    ('fraude', '', 'Fraude', 'aprende-fraude-en-numeros.html'),
    ('legislativo', '🏛️', 'Congreso', 'herramienta-inspector-entes.html'),
    ('judicial', '⚖️', 'Poder Judicial', 'herramienta-inspector-entes.html'),
    ('politicos', '👥', 'Personajes', 'diccionario.html'),
    ('general', '🌐', 'Debate general', 'indice.html'),
]
# Posturas: (id, icono, nombre).
AGORA_POSTURAS = [
    ('a_favor', '🟢', 'A favor'),
    ('en_contra', '🔴', 'En contra'),
    ('matiz', '🟡', 'Matiz'),
    ('aporte', '📄', 'Dato con documento'),
    ('pregunta', '❓', 'Pregunta'),
    ('replica', '', 'Réplica'),
    ('alerta', '', 'Alerta ciudadana'),
]
# Ronda 60: las cuatro etiquetas que ofrece el compositor. Las posturas de antes (a favor, en contra, matiz) siguen
# valiendo para los hilos ya guardados en el navegador. «Dato con documento» y no «verificado»: el Ágora no coteja lo
# que publica un lector; quien lo coteja es el Auditor, con el botón de cada publicación.
AGORA_COMPONE = ('aporte', 'pregunta', 'replica', 'alerta')
AGORA_FOTO = 'assets/auditor/img/agora-portada.webp'
# Preguntas de la plataforma para abrir conversacion (tema, pregunta,
# pagina donde estan los datos). Son preguntas, no cifras ni opiniones.
AGORA_PREGUNTAS = [
    ('megaobras', '¿Con qué indicador medirías si una megaobra valió lo que costó?', 'herramienta-megaobras.html'),
    ('presupuesto', 'Si repartieras el presupuesto desde cero, ¿qué subirías y qué bajarías?', 'simulador-presupuesto.html'),
    ('municipios', '¿Tu municipio publica en qué gastó su Ramo 33? ¿Lo encontraste?', 'auditoria-ramo-33.html'),
    ('deuda', '¿Qué debería explicar el gobierno antes de contratar más deuda?', 'auditoria-deuda-soberana.html'),
    ('salud', '¿Qué tendría que transparentar una compra consolidada de medicinas?', 'auditoria-megafarmacia.html'),
]
AGORA_REGLAS = [
    ('Argumentos, no personas.', 'Se discute lo que alguien dijo, nunca quién es.'),
    ('Cifra sin fuente es opinión.', 'Si das un número, enlaza el documento oficial de donde sale.'),
    ('Seudónimo sí, suplantación no.', 'Firma como quieras, pero no te hagas pasar por otra persona ni por una institución.'),
    ('Nada de datos de terceros.', 'Ni domicilios, ni teléfonos, ni documentos de nadie.'),
    ('Cero odio y cero amenazas.', 'Lo que ataque a un grupo o a una persona no tiene lugar aquí.'),
    ('El desacuerdo se replica.', 'Si no estás de acuerdo, responde con tu argumento y tu fuente.'),
]
# Ronda 63 (04-12-2026): el muro ya es compartido y vive en la base, con moderación previa. Lo que todavía no existe se
# dice como lo que sigue, nunca como si ya operara.
AGORA_SERVIDOR = [
    'Seguir temas y personas, y avisos cuando alguien te replique.',
    'Apelación de una decisión de moderación, por escrito.',
    'Verificación de fuentes entre pares: quien revisa un enlace lo marca.',
]
# Cómo viaja cada etiqueta del compositor a la base (agora_hilos.postura): «aporte» es «dato_doc». Los tipos de réplica
# y los motivos de un reporte son los de las tablas y los de supabase/functions/_comun/agora.ts:
# herramientas/prueba_agora.py revisa que los tres digan lo mismo.
AGORA_SERVIDOR_POSTURA = {'aporte': 'dato_doc'}
AGORA_TIPOS = [('contrapunto', 'Contrapunto'), ('coincidencia', 'Coincidencia'), ('dato', 'Dato adicional'), ('pregunta', 'Pregunta')]
AGORA_MOTIVOS = [
    ('datos_personales', 'Trae datos personales'),
    ('odio', 'Odio, amenazas o ataque a una persona'),
    ('suplantacion', 'Suplanta a una persona o institución'),
    ('spam', 'Publicidad o texto repetido'),
    ('retiro', 'Es mía y quiero que se retire'),
    ('otro', 'Otro motivo'),
]
# Lo que hace la moderación previa, dicho al lector (columna derecha del Ágora).
AGORA_MODERA = [
    ('Nada se publica solo.', 'Tu hilo o tu réplica llega a una cola; una persona de la administración lo lee antes de que aparezca en el muro.'),
    ('Se revisan las reglas, no las opiniones.', 'Se aprueba lo que cumple las seis reglas del Ágora, piense lo que piense quien lo escribió.'),
    ('La moderación no coteja cifras.', 'Aprobar una publicación no la vuelve un dato verificado: para eso está «Verificar en el Auditor».'),
    ('Puedes reportar y pedir el retiro.', 'Cada publicación del muro tiene «Reportar». Un reporte no oculta nada solo: lo decide una persona.'),
]
AGORA_COLORES = ['#1a56b8', '#0f7b4f', '#b45309', '#b3261e', '#6d28d9', '#be185d', '#0e7490', '#334155']


# Ronda 26D: páginas rediseñadas sin un solo emoji dentro de <main> (pagina() los limpia).
SIN_EMOJI = tuple(b[0] for b in BIB_PARTES) + ('participa.html', 'agora.html', 'diccionario.html', 'administracion-codigos.html', 'noticias-relevantes.html', 'fiscal-simulador-2027.html', 'penal-riesgo-economico.html', 'pld-simulador-antilavado.html',
             # Ronda 83: el Observatorio de Megaobras va sin emojis dentro de <main>.
             'herramienta-megaobras.html', 'herramienta-ambiente.html', 'herramienta-inspector-patrimonial.html',
             # Ronda 85: la Estación Ciudadana y Patrimonial, igual.
             'herramienta-calculadora.html',
             # Ronda 86: la página de la cuenta por correo.
             'mi-cuenta.html',
             # Ronda 104D: el recorrido de la plataforma.
             'recorre-auditavision.html',
             # Ronda 87: la estación del Modo Inspector y las puertas del Auditor.
             'herramienta-inspector.html', NUMEROS_HERR)
EMOJI_RE = '(?:[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF][\uFE0F\u200D]*)+'


def agora_red():
    """El Ágora como red social cívica (Ronda 26D, 26-11-2026, decisión del autor): el mismo bloque en Comunidad
    (participa.html) y en agora.html, para que las dos se sientan como una sola red. Al centro, el compositor y el muro
    real del Ágora (agora.js, solo en el navegador: ni usuarios ni hilos de ejemplo); a la derecha, las acciones cívicas:
    «Cuéntanos lo que viste» (el cajón de puerta()), el derecho de réplica y las reglas del debate. Sin emojis: íconos de
    trazo (auditor_bento.ico)."""
    import auditor_bento
    ico = auditor_bento.ico
    # Los íconos de los temas y las posturas no viajan al navegador: el muro los pinta con trazo y color (agora.js).
    temas_json = json.dumps({'temas': [(t[0], '', t[2], t[3]) for t in AGORA_TEMAS], 'posturas': [(x[0], '', x[2]) for x in AGORA_POSTURAS],
                             'colores': AGORA_COLORES, 'compone': list(AGORA_COMPONE), 'aBase': AGORA_SERVIDOR_POSTURA,
                             'tipos': AGORA_TIPOS, 'motivos': AGORA_MOTIVOS}, ensure_ascii=False)
    opciones = ''.join('<option value="%s">%s</option>' % (t[0], t[2]) for t in AGORA_TEMAS)
    posturas = ''.join(
        '<label class="ag-postura"><input type="radio" name="agPostura" value="%s"%s><span><i class="ag-dot ag-dot-%s" aria-hidden="true"></i>%s</span></label>'
        % (x[0], ' checked' if x[0] == 'pregunta' else '', x[0], x[2]) for x in AGORA_POSTURAS if x[0] in AGORA_COMPONE)
    colores = ''.join(
        '<label class="ag-color" style="--c:%s"><input type="radio" name="agColor" value="%s"%s><span class="sr-only">Color %d</span></label>'
        % (c, c, ' checked' if i == 0 else '', i + 1) for i, c in enumerate(AGORA_COLORES))
    temas = {t[0]: t for t in AGORA_TEMAS}
    preguntas = '\n'.join(
        '              <li><button type="button" class="ag-preg" data-tema="%s" data-texto="%s"><span class="ag-preg-tema">%s</span>%s</button>'
        '<a class="ag-preg-datos" href="%s">Ver los datos %s</a></li>'
        % (x[0], esc_attr(x[1]), temas[x[0]][2], x[1], x[2], ico('flecha', 14)) for x in AGORA_PREGUNTAS)
    reglas = '\n'.join('              <li><b>%s</b> %s</li>' % r for r in AGORA_REGLAS)
    servidor = '\n'.join('              <li>%s</li>' % x for x in AGORA_SERVIDOR)
    modera = '\n'.join('                <li><b>%s</b> %s</li>' % m for m in AGORA_MODERA)

    def tit(n, t, i):
        # Cuéntanos y Réplica van sin ancla: sus páginas propias (comunidad.html, derecho-de-replica.html) son las que
        # encuentra el chat, no esta tarjeta.
        return '<h2 class="ag-card-tit"%s>%s<span>%s</span></h2>' % (' id="%s"' % i if i else '', ico(n, 18, 'ag-tit-i'), t)

    return AGORA_MOLDE.format(
        datos=temas_json.replace('</', '<\\/'), colores=colores, reglas=reglas, posturas=posturas,
        opciones=opciones, preguntas=preguntas, servidor=servidor, modera=modera,
        i_lupa=ico('lupa', 18), i_auditor=ico('panel', 18), i_pluma=ico('pluma', 18), i_flecha=ico('flecha', 16),
        i_check=ico('check', 16), i_azar=ico('mas', 18), i_baja=ico('documento', 18),
        i_dona=ico('boleto', 18), i_bib=ico('libro', 18), i_mios=ico('usuario', 18), i_errata=ico('info', 18),
        t_ir=tit('marcador', 'También en Comunidad', 'agIrTit'), t_acc=tit('campana', 'Acciones cívicas', 'agAccTit'),
        t_reglas=tit('libro', 'Cómo se debate aquí', 'agReglasTit'),
        t_perfil=tit('usuario', 'Tu perfil cívico', 'agPerfilTit'),
        t_tend=tit('periodico', 'Temas en debate', 'agTendTit'),
        t_preg=tit('ayuda', 'Preguntas para empezar', 'agPregTit'))


AGORA_MOLDE = '''<script type="application/json" id="agDatos">{datos}</script>
        <div class="ag ag-red" id="agora">
          <aside class="ag-izq" aria-label="Tu perfil cívico">
            <section class="ag-card ag-perfil" aria-labelledby="agPerfilTit">
              {t_perfil}
              <div class="ag-perfil-cab"><span class="ag-avatar ag-avatar-xl" id="agAvatar" aria-hidden="true">?</span>
                <div class="ag-perfil-id"><b id="agPerfilNick">Sin seudónimo</b><span id="agPerfilLugar">Elige cómo firmar</span></div></div>
              <p class="ag-perfil-bio" id="agPerfilBio" hidden></p>
              <dl class="ag-stats" id="agStats"></dl>
              <div class="ag-insignias" id="agInsignias" aria-label="Medallas cívicas"></div>
              <details class="ag-editar" id="agEditar">
                <summary>{i_pluma}Editar perfil</summary>
                <form id="agPerfilForm" class="ag-form">
                  <div class="ag-campo"><label for="agNick">Seudónimo</label>
                    <div class="ag-fila"><input id="agNick" type="text" maxlength="30" placeholder="@CiudadanaDelSur" autocomplete="off">
                    <button type="button" class="ag-btn" id="agNickAzar" title="Sugerir un seudónimo" aria-label="Sugerir un seudónimo">{i_azar}</button></div></div>
                  <div class="ag-campo"><label for="agLugar">Desde dónde escribes (opcional)</label>
                    <input id="agLugar" type="text" maxlength="60" placeholder="Municipio o estado"></div>
                  <div class="ag-campo"><label for="agBio">Una línea sobre ti (opcional)</label>
                    <input id="agBio" type="text" maxlength="140" placeholder="Qué te interesa fiscalizar"></div>
                  <fieldset class="ag-colores"><legend>Color de tu avatar</legend>{colores}</fieldset>
                  <button type="submit" class="ag-btn ag-btn-of">Guardar perfil</button>
                </form>
              </details>
              <div class="ag-perfil-acc">
                <button type="button" class="ag-btn ag-orden-btn ag-mios" data-orden="mios" aria-pressed="false">{i_mios}Mis publicaciones</button>
                <button type="button" class="ag-btn" id="agDescargar">{i_baja}Descargar mis hilos</button>
              </div>
            </section>
            <nav class="ag-card ag-ir" aria-labelledby="agIrTit">
              {t_ir}
              <a class="ag-ir-liga" href="donaciones.html">{i_dona}<span><b>Donaciones</b><small>Sostén la auditoría independiente</small></span></a>
              <a class="ag-ir-liga" href="diccionario.html">{i_bib}<span><b>Biblioteca del Erario</b><small>Glosario, colecciones y la base en números</small></span></a>
            </nav>
          </aside>

          <div class="ag-centro">
            <form class="ag-card ag-composer" id="agComposer" novalidate>
              <div class="ag-comp-cab"><span class="ag-avatar" id="agAvatarMini" aria-hidden="true">?</span>
                <label class="sr-only" for="agTesis">Tu tesis</label>
                <input id="agTesis" type="text" maxlength="160" placeholder="¿Qué viste, qué dudas tienes o qué quieres debatir con documento?" autocomplete="off" required></div>
              <fieldset class="ag-posturas"><legend class="sr-only">Qué publicas</legend>{posturas}</fieldset>
              <div class="ag-comp-mas" id="agCompMas">
                <label class="sr-only" for="agTexto">Tu argumento</label>
                <textarea id="agTexto" rows="4" maxlength="1200" placeholder="Desarrolla tu argumento: qué afirmas, por qué y con qué datos." required></textarea>
                <div class="ag-comp-fila">
                  <div class="ag-campo"><label for="agTema">Tema</label><select id="agTema">{opciones}</select></div>
                  <div class="ag-campo ag-campo-ancho"><label for="agFuente">Fuente oficial (enlace)</label>
                    <input id="agFuente" type="url" maxlength="400" placeholder="https://… (ASF, DOF, Hacienda, INEGI)"></div>
                </div>
                <p class="ag-comp-nota">Una alerta ciudadana no es una denuncia: para eso están las <a href="garantias.html">Garantías cívicas</a>.</p>
                <p class="ag-comp-nota ag-comp-modera">Moderación previa: lo que envías pasa a revisión antes de publicarse en el muro. No escribas datos personales, tuyos ni de nadie.</p>
                <div class="ag-comp-pie"><span class="ag-cuenta" id="agCuenta">0 / 1200</span>
                  <button type="submit" class="ag-btn ag-btn-of">Enviar a revisión</button></div>
                <p class="ag-estado" id="agEstado" role="status" aria-live="polite"></p>
              </div>
            </form>

            <div class="ag-barra">
              <div class="ag-orden" role="group" aria-label="Ordenar el muro">
                <button type="button" class="ag-orden-btn" data-orden="recientes" aria-pressed="true">Recientes</button>
                <button type="button" class="ag-orden-btn" data-orden="debatidos" aria-pressed="false">Más debatidos</button>
                <button type="button" class="ag-orden-btn" data-orden="fuente" aria-pressed="false">Con documento</button>
              </div>
              <div class="ag-barra-der">
                <label class="ag-buscar-caja">{i_lupa}<span class="sr-only">Buscar en el muro</span>
                  <input id="agBuscar" class="ag-buscar" type="search" placeholder="Buscar en el muro" autocomplete="off"></label>
                <a class="ag-btn ag-auditor" id="agAuditor" href="herramienta-inspector-pregunta.html" title="Contrasta el tema con los documentos de la base">{i_auditor}Abrir en el Auditor</a>
              </div>
            </div>
            <div class="ag-chips" id="agTemas" role="group" aria-label="Filtrar por tema"></div>
            <p class="ag-conexion ag-conexion-cargando" id="agConexion" role="status" aria-live="polite">Leyendo el muro…</p>
            <div class="ag-feed" id="agFeed" aria-live="polite"></div>
          </div>

          <aside class="ag-der" aria-label="Temas y acciones cívicas">
            <section class="ag-card" aria-labelledby="agTendTit">
              {t_tend}
              <ol class="ag-tend" id="agTendencias"></ol>
            </section>
            <section class="ag-card ag-accion" aria-labelledby="agAccTit">
              {t_acc}
              <p class="ag-card-sub">Reporta una obra o algo raro con el dinero público, señala una errata o propón un tema.</p>
              <a class="ag-btn ag-btn-of ag-btn-bloque" href="comunidad.html" data-puerta>{i_pluma}Cuéntanos lo que viste</a>
              <a class="ag-btn ag-btn-bloque" href="derecho-de-replica.html" title="Si una publicación te alude, tu respuesta se publica íntegra y sin comentarios (Ley del Derecho de Réplica, art. 6)">Derecho de réplica {i_flecha}</a>
            </section>
            <section class="ag-card ag-guia" aria-labelledby="agReglasTit">
              {t_reglas}
              <ul class="ag-garantias">
                <li>{i_check}<span>Sin correo obligatorio: firmas con seudónimo.</span></li>
                <li>{i_check}<span>Moderación previa: nada aparece en el muro sin revisión.</span></li>
                <li>{i_check}<span>Cada cifra, con su fuente oficial.</span></li>
              </ul>
              <details class="ag-reglas-mas"><summary>Las seis reglas del Ágora</summary>
              <ol class="ag-reglas">
{reglas}
              </ol></details>
              <details class="ag-reglas-mas"><summary>Cómo se replica bien</summary>
              <ol class="ag-como">
                <li><b>Cita.</b> Di con qué parte del argumento no estás de acuerdo.</li>
                <li><b>Prueba.</b> Enlaza el documento oficial que sostiene tu dato.</li>
                <li><b>Propón.</b> Termina con lo que harías tú o con la pregunta que falta responder.</li>
              </ol></details>
              <details class="ag-reglas-mas"><summary>Cómo se modera</summary>
              <ul class="ag-modera">
{modera}
              </ul>
              <p class="ag-card-sub">Qué se guarda y cómo pedir el retiro: <a href="aviso-de-privacidad.html#agora">aviso de privacidad</a>.</p></details>
              <details class="ag-reglas-mas ag-pronto"><summary>Lo que sigue</summary>
              <ul>
{servidor}
              </ul></details>
            </section>
            <section class="ag-card" aria-labelledby="agPregTit">
              {t_preg}
              <details class="ag-reglas-mas"><summary>Elige una pregunta para iniciar un debate</summary>
              <ul class="ag-pregs">
{preguntas}
              </ul></details>
            </section>
          </aside>
        </div>
        <noscript><p class="sv-aviso">El Ágora necesita JavaScript para funcionar.</p></noscript>'''

# Ronda 63: el letrero «Versión de prueba · solo en tu navegador» se retiró; el muro es compartido y se modera antes.
AGORA_AVISO = ('      <p class="sv-aviso ag-aviso"><span class="sz-et">Moderación previa</span> El muro es compartido: lo que envías pasa a '
               '<b>revisión antes de publicarse</b> y lo lee cualquiera cuando se aprueba. Firmas con seudónimo y no escribas datos personales. '
               '<a href="aviso-de-privacidad.html#agora">Qué se guarda y cómo pedir el retiro</a>.</p>')


# Ronda 72 (09-12-2026): el Canal de WhatsApp de la plataforma. Una sola constante: con una liga
# https://whatsapp.com/channel/... el botón «Seguir Canal de WhatsApp» sale en el Noticiero, en Comunidad y al pie de
# las Auditorías en imágenes; vacía, no se pinta nada. Cualquier otra cosa detiene la generación.
CANAL_WHATSAPP = 'https://whatsapp.com/channel/0029Vb9b96u1NCrW7n9P632j'


def canal_whatsapp(clase=''):
    """El botón del Canal de WhatsApp (trazo SVG, sin emojis), o '' si todavía no hay canal."""
    if not CANAL_WHATSAPP:
        return ''
    if not re.match(r'^https://(www\.)?whatsapp\.com/channel/[0-9A-Za-z]{10,40}$', CANAL_WHATSAPP):
        raise SystemExit('CANAL_WHATSAPP debe ser una liga https://whatsapp.com/channel/... o quedar vacía')
    return ('<a class="av-wa%s" href="%s" target="_blank" rel="noopener noreferrer">'
            '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            '<path d="M3.5 20.5l1.3-4.6A8.5 8.5 0 1 1 8.2 19.3z"/><path d="M9 9.5c.4 2.7 2.8 5.1 5.5 5.5"/></svg>'
            '<span>Seguir Canal de WhatsApp</span></a>') % ((' ' + clase) if clase else '', esc_attr(CANAL_WHATSAPP))


def agora_banner():
    """Ronda 60 (03-12-2026, encargo del autor): el banner editorial de El Ágora, dentro del encabezado de Comunidad y
    de agora.html (cab_bloque). La ilustración es AGORA_FOTO: si el archivo existe, se pinta; si todavía no, queda el
    dibujo de trazo sobre mármol. Para ponerla basta guardar el .webp en esa ruta y regenerar (sello.py lo hace): no se
    toca el HTML ni el CSS. El texto va en su franja, nunca encima del centro de la ilustración. Sus dos contadores no
    se escriben a mano: uno sale de monetizacion.contadores() (los documentos de la bóveda) y el otro lo cuenta agora.js
    en el muro compartido (Ronda 63: las publicaciones aprobadas que devuelve la función «agora»)."""
    import monetizacion
    bov = [c for c in monetizacion.contadores() if c[0] == 'boveda']
    if not bov:
        raise SystemExit('agora_banner(): falta el conteo «boveda» en monetizacion.contadores()')
    if os.path.exists(os.path.join(RAIZ, AGORA_FOTO)):
        arte = '<img class="ag-banner-img" src="%s" alt="" width="1600" height="900" decoding="async">' % AGORA_FOTO
    else:
        # Ruta de la ilustración: assets/auditor/img/agora-portada.webp (16:9). Mientras no exista, este dibujo.
        arte = ('<svg class="ag-banner-svg" viewBox="0 0 320 180" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
                'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M70 62 160 22l90 40z"/><path d="M78 62h164M84 70h152"/>'
                '<path d="M96 70v62M128 70v62M160 70v62M192 70v62M224 70v62"/><path d="M80 132h160M70 142h180M58 152h204"/>'
                '<ellipse cx="160" cy="112" rx="34" ry="9"/><circle cx="160" cy="45" r="6"/></svg>')
    return ('<div class="ag-banner"><!-- ilustración: %s -->'
            '<div class="ag-banner-arte">%s</div>'
            '<div class="ag-banner-txt"><p class="ag-banner-sobre">Comunidad</p>'
            '<p class="ag-banner-tit" aria-hidden="true">El Ágora <span>· Comunidad Auditavisión</span></p>'
            '<p class="ag-banner-baja">Debate ciudadano con documento en mano: pregunta, aporta evidencia y contrasta.</p>'
            '<dl class="ag-banner-cifras">'
            '<div><dt>documentos oficiales con huella en la base</dt><dd>%s</dd></div>'
            '<div><dt>publicaciones aprobadas en el muro compartido</dt><dd id="agCuentaMuro">%s</dd></div></dl>%s</div></div>'
            % (AGORA_FOTO, arte, '{:,}'.format(bov[0][1]), '&ndash;', canal_whatsapp('av-wa-ag')))


AGORA_CAB = {'cab_extra': 'ag-cab', 'body_clase': 'ag-marmol'}


def agora():
    return {
        'archivo': 'agora.html', 'menu': 'Ágora cívica', 'menu_archivo': 'participa.html',
        'padre': ('participa.html', 'Comunidad'),
        'icono': '💬', 'sin_icono_lema': True, 'titulo': 'Ágora cívica', 'lema': 'La red de réplica y diálogo',
        'entrada': ('Pon a debate lo que viste en los números, sostenlo con su fuente y replica a quien piense distinto. '
                    'Firmas con seudónimo, sin correo y sin teléfono; lo que envías se revisa antes de publicarse en el muro.'),
        'estilos': ['servicios.css', 'agora.css'],
        'scripts': ['agora.js'],
        'antes': AGORA_AVISO, 'cab_bloque': agora_banner(), **AGORA_CAB,
        'secciones': [
            {'id': 'muro', 'titulo': 'El muro', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': agora_red()},
        ],
    }




def poner_puerta():
    """Copia el cajon de «Cuéntanos lo que viste» en index.html, entre
    <!-- puerta:inicio --> y <!-- puerta:fin -->. index.html se edita en
    binario para no tocar sus CRLF ni sus CR sueltos."""
    ruta = os.path.join(RAIZ, 'index.html')
    d = open(ruta, 'rb').read().decode('utf-8')
    m = re.search(r'(  <!-- puerta:inicio -->)(.*?)(  <!-- puerta:fin -->)', d, re.S)
    if not m:
        print('ERROR: index.html no tiene las marcas de la puerta')
        return 1
    bloque = puerta().replace('\r\n', '\n').replace('\n', '\r\n')
    d = d[:m.start()] + m.group(1) + '\r\n' + bloque + '\r\n' + m.group(3) + d[m.end():]
    open(ruta, 'wb').write(d.encode('utf-8'))
    return 0


# Comunidad, en cinco paginas (pedido del autor, 11-10-2026): comunidad.html
# queda como portada con cinco tarjetas y cada una abre la suya. Las anclas
# viejas (comunidad.html#reporta...) llevan a su pagina. Los formularios los
# sigue armando comunidad.js, que se carga en todas las paginas.
# (id, archivo, icono, titulo, frase de la tarjeta, texto de la pagina)
COMUNIDAD_PARTES = [
    ('reporta', 'comunidad-reporta.html', '🏗️', 'Algo raro con el dinero público',
     'Una obra que no cuadra, un contrato, un programa usado en campaña, un cobro indebido.',
     RUTAS[0][3] + ' Dinos qué, dónde y cuándo.'),
    ('error', 'comunidad-error.html', '✏️', 'Un dato mal en esta plataforma',
     'Un dato que no coincide con su documento oficial. Si tienes razón, se corrige en público.',
     'Si un dato no coincide con su documento oficial, dínoslo. Si tienes razón, se corrige y entra a la fe de erratas.'),
    ('tema', 'comunidad-tema.html', '💡', 'Un tema que deberíamos investigar',
     'Lo que te gustaría que investigáramos, con los documentos que conozcas.',
     'Lo que te gustaría que investigáramos. No compromete a nadie: lo revisamos y, si hay documentos, entra a la lista.'),
    ('compartir', 'comunidad-compartir.html', '📣', 'Comparte el Estado de Cuenta',
     'Un enlace para que más gente vea de dónde sale el dinero público y en qué se gasta.',
     'Un enlace basta.'),
    ('erratas', 'comunidad-erratas.html', '📋', 'Fe de erratas',
     'Cada corrección que hemos hecho: qué estaba mal y qué cambió.',
     'Las correcciones que hemos hecho, de la más reciente a la más antigua.'),
]
COMUNIDAD_ARCHIVO = dict((c[0], c[1]) for c in COMUNIDAD_PARTES)
AVISO_ENVIO = ('      <p class="sv-aviso"><span class="sz-et">Próximamente</span> El envío se activa '
               'con el lanzamiento. Ya puedes armar tu texto, copiarlo o descargarlo.</p>')


def partes_nav(nombre, portada, icono, partes, actual):
    """Barra al pie de una pagina partida: su portada y sus partes
    (cada parte es una tupla (id, archivo, icono, titulo, ...))."""
    return ('<nav class="bib-nav" aria-label="%s">\n'
            '        <a class="bib-nav-tit" href="%s">%s %s</a>\n'
            '        <div class="bib-nav-fila">\n%s\n        </div>\n      </nav>' % (nombre, portada, icono, nombre, '\n'.join(
                '          <a class="bib-nav-a" href="%s"%s><span aria-hidden="true">%s</span><span>%s</span></a>'
                % (c[1], ' aria-current="page"' if c[1] == actual else '', c[2], c[3]) for c in partes)))


def comunidad_nav(actual):
    """Barra al pie de cada pagina de Comunidad, con sus cinco partes."""
    return partes_nav('Cuéntanos lo que viste', 'comunidad.html', '📢', COMUNIDAD_PARTES, actual)


def comunidad():
    """La portada de Comunidad y sus cinco paginas: [portada, parte, ...]."""
    f = formas('cm')
    bloques = {
        'reporta': f['reporta'] + '\n        <p class="pt-nota">%s</p>' % DENUNCIA,
        'error': f['error'],
        'tema': f['tema'],
        'compartir': compartir_html(),
        'erratas': '<div class="sv-politica">\n          %s\n        </div>' % erratas_html(),
    }
    portada = {
        # Cuelga del boton de la cabecera, no de una pestana (24-10-2026).
        'archivo': 'comunidad.html', 'menu': 'Cuéntanos lo que viste', 'menu_archivo': 'comunidad.html',
        'icono': '📢', 'titulo': 'Cuéntanos lo que viste', 'lema': 'Participa: reporta, corrige y comparte',
        'entrada': 'Reporta algo raro con el dinero público, señala un dato mal (con su documento) o propón un tema. También puedes compartir y ver la fe de erratas.',
        'hash_a_pagina': COMUNIDAD_ARCHIVO,
        'secciones': [{'id': 'partes', 'titulo': 'Las cinco puertas para participar', 'texto': '', 'sin_cab': True,
                       'tarjetas': [(c[2], c[3], c[4], c[1], None, None) for c in COMUNIDAD_PARTES]}],
    }
    partes = []
    for id_, archivo, ico, tit, frase, texto in COMUNIDAD_PARTES:
        partes.append({
            'archivo': archivo, 'menu': tit, 'menu_archivo': 'comunidad.html',
            'padre': ('comunidad.html', 'Cuéntanos lo que viste'),
            'icono': ico, 'titulo': tit, 'lema': 'Cuéntanos lo que viste', 'entrada': texto,
            'estilos': ['servicios.css'],
            'antes': AVISO_ENVIO if id_ in ('reporta', 'error', 'tema') else '',
            'pie_extra': comunidad_nav(archivo),
            'secciones': [{'id': id_, 'titulo': tit, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloques[id_]}],
        })
    return [portada] + partes

# Donaciones (pedido del autor, 11-10-2026): una pagina para recibir
# donativos que sostengan la plataforma, con una alcancia que se llena a la
# vista de todos. Regla de la casa: la alcancia solo muestra dinero que de
# verdad entro. Mientras CANAL_DONACION este vacio no se recibe nada y la
# alcancia marca $0. Para anotar un movimiento real se agrega aqui y se
# regenera: la cifra sale de estas listas, nunca se teclea en la pagina.
CANAL_DONACION = ''      # direccion de la pasarela de pago, cuando exista
DONACIONES_CORTE = '11-10-2026'
# Meta: (monto en pesos, que cubre). None hasta que el autor publique
# cuanto cuesta sostener la plataforma; sin meta la alcancia no se inventa una.
DONACIONES_META = None
# Entradas recibidas: (fecha, monto en pesos, nota sin datos personales).
DONACIONES_ENTRADAS = []
# Salidas pagadas con donativos: (fecha, monto, concepto, enlace al comprobante).
DONACIONES_SALIDAS = []

DN_CERDITO = '''<svg class="dn-svg" viewBox="0 0 320 250" role="img" aria-labelledby="dnSvgTit">
              <title id="dnSvgTit">Alcancía en forma de cochinito. Su nivel muestra lo recaudado: {nivel}.</title>
              <defs>
                <clipPath id="dnCuerpo"><ellipse cx="160" cy="148" rx="112" ry="78"/></clipPath>
              </defs>
              <ellipse class="dn-sombra" cx="160" cy="236" rx="96" ry="9"/>
              <rect class="dn-pata" x="92" y="196" width="26" height="38" rx="9"/>
              <rect class="dn-pata" x="200" y="196" width="26" height="38" rx="9"/>
              <path class="dn-cola" d="M50 138 q-24 -4 -20 -22 q4 -14 16 -6"/>
              <ellipse class="dn-cuerpo" cx="160" cy="148" rx="112" ry="78"/>
              <g clip-path="url(#dnCuerpo)">
                <g class="dn-nivel" id="dnNivel" style="transform: translateY(160px)">
                  <path class="dn-ola" d="M-40 70 q20 -10 40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 t40 0 V260 H-40 Z"/>
                </g>
              </g>
              <ellipse class="dn-brillo" cx="118" cy="110" rx="34" ry="13"/>
              <path class="dn-oreja" d="M204 84 l22 -36 l16 40 z"/>
              <ellipse class="dn-hocico" cx="268" cy="152" rx="22" ry="27"/>
              <ellipse class="dn-nariz" cx="262" cy="148" rx="4" ry="6"/><ellipse class="dn-nariz" cx="275" cy="148" rx="4" ry="6"/>
              <circle class="dn-ojo" cx="232" cy="120" r="7"/>
              <g class="dn-monedas" aria-hidden="true">
                <g class="dn-moneda dn-m1"><circle cx="160" cy="-20" r="13"/><text x="160" y="-15">$</text></g>
                <g class="dn-moneda dn-m2"><circle cx="160" cy="-20" r="13"/><text x="160" y="-15">$</text></g>
                <g class="dn-moneda dn-m3"><circle cx="160" cy="-20" r="13"/><text x="160" y="-15">$</text></g>
              </g>
              <rect class="dn-ranura" x="136" y="66" width="48" height="9" rx="4.5"/>
            </svg>'''


def _pesos(n):
    t = format(n, ',.2f')
    return '$' + (t[:-3] if t.endswith('.00') else t)


def donaciones():
    recaudado = sum(e[1] for e in DONACIONES_ENTRADAS)
    gastado = sum(g[1] for g in DONACIONES_SALIDAS)
    meta = DONACIONES_META[0] if DONACIONES_META else None
    datos = json.dumps({'recaudado': recaudado, 'meta': meta, 'n': len(DONACIONES_ENTRADAS)})

    if DONACIONES_META:
        meta_txt = '<b>%s MXN</b><small>%s</small>' % (_pesos(meta), DONACIONES_META[1])
    else:
        meta_txt = ('<b>Por definir</b><small>La fijaremos cuando publiquemos cuánto cuesta sostener la plataforma, '
                    'para que sepas qué se paga con tu donativo.</small>')
    alcancia = '''<script type="application/json" id="dnDatos">{datos}</script>
        <div class="dn-alcancia">
          <div class="dn-figura">
            {cerdito}
            <button type="button" class="sz-btn dn-prueba" id="dnPrueba">🪙 Echa una moneda de prueba</button>
            <p class="dn-prueba-nota" id="dnPruebaNota" aria-live="polite">Es solo la animación: no es un donativo y no suma a la cuenta.</p>
          </div>
          <dl class="dn-cifras">
            <div class="dn-cifra dn-cifra-grande"><dt>Recaudado</dt><dd><b id="dnRecaudado">{rec} MXN</b><small>{n} · corte al {corte}</small></dd></div>
            <div class="dn-cifra"><dt>Meta</dt><dd>{meta}</dd></div>
            <div class="dn-cifra"><dt>Avance</dt><dd><b id="dnAvance">{avance}</b><small>{avance_nota}</small></dd></div>
          </dl>
        </div>'''.format(
        datos=datos, cerdito=DN_CERDITO.format(nivel=_pesos(recaudado) + ' MXN'), rec=_pesos(recaudado),
        corte=DONACIONES_CORTE, meta=meta_txt,
        n=('%d donativos' % len(DONACIONES_ENTRADAS)) if DONACIONES_ENTRADAS else 'Todavía ningún donativo: el canal aún no se abre',
        avance=('%.0f %%' % (recaudado * 100.0 / meta)) if meta else '—',
        avance_nota='Lo recaudado entre la meta, por cien.' if meta else 'Se calcula cuando haya meta.')

    def tabla(cab, filas, vacio):
        if filas:
            cuerpo = '\n'.join('              <tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in f) for f in filas)
        else:
            cuerpo = '              <tr><td colspan="%d" class="dn-vacio">%s</td></tr>' % (len(cab), vacio)
        return ('<div class="dn-tabla-caja"><table class="dn-tabla">\n            <thead><tr>%s</tr></thead>\n'
                '            <tbody>\n%s\n            </tbody>\n          </table></div>'
                % (''.join('<th scope="col">%s</th>' % c for c in cab), cuerpo))
    entradas = tabla(('Fecha', 'Monto', 'Nota'), [(e[0], _pesos(e[1]), e[2]) for e in DONACIONES_ENTRADAS],
                     'Aún no hay entradas: el canal de donativos todavía no se abre.')
    salidas = tabla(('Fecha', 'Monto', 'En qué se gastó', 'Comprobante'),
                    [(g[0], _pesos(g[1]), g[2],
                      '<a href="%s" target="_blank" rel="noopener noreferrer">Ver ↗</a>' % g[3] if g[3] else '—')
                     for g in DONACIONES_SALIDAS],
                    'Aún no hay salidas: no se ha gastado ningún donativo.')
    cuentas = '''<div class="dn-cuentas">
          <div class="dn-saldo"><span>Entró <b>{rec}</b></span><span>Salió <b>{gas}</b></span><span>Queda <b>{saldo}</b></span></div>
          <h3 class="dn-sub">⬇️ Lo que entró</h3>
          {entradas}
          <h3 class="dn-sub">⬆️ En qué se gastó</h3>
          {salidas}
          <p class="dn-nota">Nunca publicamos quién donó: solo la fecha y el monto. Cada gasto lleva su comprobante.</p>
        </div>'''.format(rec=_pesos(recaudado), gas=_pesos(gastado), saldo=_pesos(recaudado - gastado),
                         entradas=entradas, salidas=salidas)

    # Tres compromisos de la politica de independencia, citados de INDEPENDENCIA.
    pol = dict(INDEPENDENCIA)
    reglas_items = [
        ('🔓', 'La consulta cívica es gratuita y lo seguirá siendo.'),
        ('🚫', 'Las donaciones no compran contenido.'),
        ('🧾', 'Rendimos cuentas de cómo nos sostenemos.'),
    ]
    reglas = '''<ul class="dn-reglas">
{items}
          <li><span class="dn-regla-ico" aria-hidden="true">🏛️</span><div><b>Tu donativo no es deducible de impuestos.</b> Auditavisión no es
            donataria autorizada por el SAT, y la Ley del Impuesto sobre la Renta solo deja deducir los donativos hechos a donatarias
            autorizadas (<a href="https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf" target="_blank" rel="noopener noreferrer">artículo 151, fracción III ↗</a>).
            Donas como apoyo cívico, sin beneficio fiscal.</div></li>
        </ul>
        <p class="dn-nota">Estas reglas vienen de la <a href="servicios-cotiza.html#independencia">política de independencia</a> de la plataforma, que vale igual para cada donante.
          ¿Necesitas una investigación a la medida? Esa es la otra vía para sostener la plataforma: los <a href="servicios.html">Servicios de investigación</a>.</p>'''.format(
        items='\n'.join('          <li><span class="dn-regla-ico" aria-hidden="true">%s</span><div><b>%s</b> %s</div></li>' % (i, t, pol[t])
                        for i, t in reglas_items))

    if CANAL_DONACION:
        boton = '<a class="sz-btn sz-btn-of dn-donar" href="%s" target="_blank" rel="noopener noreferrer">🐷 Donar ahora ↗</a>' % CANAL_DONACION
        aviso = ''
    else:
        boton = '<button type="button" class="sz-btn sz-btn-of dn-donar" disabled>🐷 Donar · se abre con el lanzamiento</button>'
        aviso = ('      <p class="sv-aviso"><span class="sz-et">Próximamente</span> El canal para donar se abre con el lanzamiento '
                 'de la plataforma. Mientras tanto la alcancía está en $0: aquí solo se muestra dinero que de verdad entró.</p>')

    return {
        'archivo': 'donaciones.html', 'menu': 'Donaciones', 'menu_archivo': 'participa.html',
        'padre': ('participa.html', 'Comunidad'),
        'icono': '🐷', 'titulo': 'Donaciones', 'lema': 'Exigimos transparencia, y empezamos por casa',
        'entrada': ('Auditavisión no tiene publicidad y su consulta es gratuita. Si quieres ayudar a sostenerla, puedes donar lo que quieras. '
                    'Te ofrecemos lo mismo que le pedimos al gobierno: <b>cuentas claras</b>. Cada peso que entre se ve en la alcancía, '
                    'y cada peso que salga se anota con su comprobante.'),
        'estilos': ['servicios.css', 'donaciones.css'],
        'scripts': ['donaciones.js'],
        'antes': aviso,
        'secciones': [
            {'id': 'alcancia', 'titulo': '🐷 La alcancía de la transparencia',
             'texto': 'Se llena con cada donativo que llegue, a la vista de todos. Solo cuenta dinero que de verdad entró.',
             'tarjetas': [], 'bloque': alcancia + '\n        <p class="dn-accion">%s</p>' % boton},
            {'id': 'cuentas', 'titulo': '📒 Cuentas claras',
             'texto': 'Lo que entra y lo que sale, con fecha y monto. Si exigimos que el gobierno transparente su gasto, nosotros también.',
             'tarjetas': [], 'bloque': cuentas},
            {'id': 'reglas', 'titulo': '🤝 Las reglas de tu donativo',
             'texto': 'Lo que tu donativo sí hace y lo que no.',
             'tarjetas': [], 'bloque': reglas},
        ],
    }


# Garantias civicas en su propia pagina (decision del autor, 10-10-2026).
# La pestana de Participa juntaba cinco cosas: la orientacion de las tres
# funciones, una copia de «Cuentanos lo que viste», los seis canales y el
# decalogo. Lo repetido ya vive en Comunidad y en el Agora; aqui se queda lo
# que es de verdad una garantia: a que puerta oficial tocar, que te protege y
# que llevar. Todo sale de window.AUDIT_DB (comunidad.canales_denuncia_oficial
# y principios_contraloria_social): aqui no se teclea ningun texto legal.
#
# La brujula: (id, icono, lo que viste, canal). El texto resume el «paraQue»
# de cada canal en la base.
BRUJULA_QUE = [
    ('federal', '🏗️', 'Dinero federal mal usado', 'Una obra, un contrato, un subsidio o un fondo federal (Ramo 28 o 33) que no cuadra.', 'ch-asf'),
    ('servidor', '🧑‍💼', 'Un servidor público federal', 'Pidió dinero, desvió recursos, abusó de su cargo o acosó a alguien.', 'ch-sabg'),
    ('delito', '⚔️', 'Algo que parece delito', 'Enriquecimiento ilícito, peculado, cohecho, uso ilícito de atribuciones o tráfico de influencias.', 'ch-fgr'),
    ('factura', '📑', 'Facturas falsas', 'Una empresa que cobra servicios que nunca se prestaron: el truco para vaciar un contrato.', 'ch-sat'),
    ('local', '🏘️', 'Algo de tu municipio o tu estado', 'La obra de tu colonia, un cobro indebido en ventanilla, un trámite condicionado.', 'ch-oic'),
]

# ¿Mito o realidad? (afirmacion, es realidad, de donde sale la respuesta).
# La explicacion y el fundamento se leen de la base: ('dec', n) es el punto n
# del decalogo; ('canal', id) es el campo «anonimo» de ese canal.
GARANTIAS_RETO = [
    ('Para pedir un contrato público tienes que explicar para qué lo quieres.', False, ('dec', 3)),
    ('Puedes denunciar ante la Auditoría Superior de la Federación sin decir tu nombre.', True, ('canal', 'ch-asf')),
    ('Una denuncia penal ante la Fiscalía puede ser del todo anónima.', False, ('canal', 'ch-fgr')),
    ('Si un contrato público no está publicado, es información secreta.', False, ('dec', 2)),
    ('El FISMDF puede pagar cualquier obra del municipio, donde el ayuntamiento decida.', False, ('dec', 5)),
    ('Condicionar una despensa o un apoyo a cambio de tu voto es un delito electoral.', True, ('dec', 7)),
    ('Si la dependencia no responde tu solicitud de información, ya no hay nada que hacer.', False, ('dec', 10)),
]


# Garantias civicas, en cuatro paginas (pedido del autor, 11-10-2026), como
# Comunidad: garantias.html queda como portada con cuatro tarjetas y cada una
# abre la suya. Las anclas viejas (garantias.html#brujula...) llevan a su
# pagina. (id, archivo, icono, titulo, frase de la tarjeta, entrada)
GARANTIAS_PARTES = [
    ('brujula', 'garantias-brujula.html', '🧭', 'La brújula: ¿a qué puerta toco?',
     'Tres preguntas y te decimos qué canal oficial te toca, qué llevar y si puedes hacerlo sin dar tu nombre.',
     'Viste algo raro con el dinero público. Contesta tres preguntas (qué viste, si ya tienes con qué probarlo y si '
     'necesitas cuidar tu nombre) y la brújula te dice a cuál de las seis puertas oficiales tocar, qué llevar y qué pasa después.'),
    ('puertas', 'garantias-puertas.html', '🚪', 'Las seis puertas oficiales',
     'Quién investiga qué, si admite anonimato, qué llevar y qué produce tu denuncia.',
     'Cada puerta investiga cosas distintas. Una no es para denunciar sino para conseguir la prueba: la Plataforma '
     'Nacional de Transparencia. Abre «Qué llevar y qué pasa después» en cada una para ver el detalle y su fundamento legal.'),
    ('derechos', 'garantias-derechos.html', '🛡️', 'Tus diez garantías',
     'Lo que la ley te asegura cuando vigilas el dinero público, cada una con su norma.',
     'Lo que la ley te asegura cuando vigilas el dinero público. Toca cada carta para ver la explicación y la norma que la sostiene.'),
    ('reto', 'garantias-reto.html', '🎯', '¿Mito o realidad?',
     'Afirmaciones que se oyen seguido. Adivina y comprueba con la ley.',
     'Afirmaciones que se oyen seguido sobre denunciar y pedir información. Adivina si son mito o realidad y comprueba '
     'la respuesta con la ley que la sostiene.'),
]
GARANTIAS_ARCHIVO = dict((g[0], g[1]) for g in GARANTIAS_PARTES)
AVISO_GARANTIAS = ('      <p class="sv-aviso gr-aviso"><span class="sz-et">Importante</span> Auditavisión <b>no recibe denuncias</b>. '
                   '«📢 Cuéntanos lo que viste» te ayuda a redactar tu reporte y el <a href="agora.html">Ágora</a> es para debatir; '
                   'la denuncia con efecto jurídico (folio, plazos y obligación de responder) solo la abre una de las puertas oficiales.</p>')


def _anonimo_corto(t):
    """«Sí, y con protección...» -> «Sí»; «No del todo. La...» -> «No del todo»."""
    return re.split(r'[.,;:]', t, 1)[0].strip()


def garantias():
    """La portada de Garantias civicas y sus cuatro paginas: [portada, parte, ...]."""
    import auditorias
    base = auditorias.db()
    com = base['comunidad']
    canales = com['canales_denuncia_oficial']
    decalogo = com['principios_contraloria_social']
    refs = {r['id']: r for r in base.get('referencias_legales', [])}
    por_id = {c['id']: c for c in canales}

    def fuente(c):
        r = refs.get(c.get('refId'))
        return ('<a class="gr-fuente" href="%s" target="_blank" rel="noopener noreferrer">📜 Fundamento: %s</a>'
                % (r['url'], esc_attr(r['cita_apa'].split('.')[0]))) if r and r.get('url') else ''

    def acceso(c):
        if c.get('url'):
            return '<a class="sz-btn sz-btn-of" href="%s" target="_blank" rel="noopener noreferrer">Abrir el canal oficial ↗</a>' % c['url']
        return '<span class="gr-sin-url">%s</span>' % c.get('notaSinUrl', '')

    puertas = '\n'.join('''          <article class="gr-puerta" id="puerta-{id}" data-tono="{tono}">
            <div class="gr-puerta-cab"><span class="gr-puerta-ico" aria-hidden="true">{icono}</span>
              <div><span class="gr-puerta-num">Puerta {n} de {total}</span><h3>{organismo} <span class="gr-siglas">{siglas}</span></h3>
              <span class="gr-herr">{herramienta}</span></div></div>
            <p class="gr-paraque">{paraQue}</p>
            <p class="gr-anon"><span class="gr-anon-et">¿Sin dar tu nombre?</span> <b>{anon}</b></p>
            <details class="gr-mas"><summary>Qué llevar y qué pasa después</summary>
              <dl class="gr-datos">
                <div><dt>Anonimato</dt><dd>{anonimo}</dd></div>
                <div><dt>Qué llevar</dt><dd>{queNecesitas}</dd></div>
                <div><dt>Qué produce</dt><dd>{efecto}</dd></div>
              </dl>
              {fuente}
            </details>
            <div class="gr-puerta-pie">{acceso}</div>
          </article>'''.format(n=i + 1, total=len(canales), anon=_anonimo_corto(c['anonimo']), fuente=fuente(c), acceso=acceso(c),
                               **{k: c.get(k, '') for k in ('id', 'tono', 'icono', 'organismo', 'siglas', 'herramienta',
                                                            'paraQue', 'anonimo', 'queNecesitas', 'efecto')})
                        for i, c in enumerate(canales))

    cartas = '\n'.join('''          <li><button type="button" class="gr-carta" aria-pressed="false">
            <span class="gr-carta-cara gr-carta-frente"><span class="gr-carta-n">{n}</span><b>{titulo}</b><small>Toca para ver por qué</small></span>
            <span class="gr-carta-cara gr-carta-dorso"><span>{texto}</span><small>📜 {fundamento}</small></span>
          </button></li>'''.format(**d) for d in decalogo)

    reto = []
    for afirma, real, (tipo, clave) in GARANTIAS_RETO:
        if tipo == 'dec':
            d = [x for x in decalogo if x['n'] == clave][0]
            reto.append({'a': afirma, 'r': real, 'x': d['texto'], 'f': d['fundamento'], 'de': 'Garantía %d: %s' % (d['n'], d['titulo'])})
        else:
            c = por_id[clave]
            r = refs.get(c.get('refId'), {})
            reto.append({'a': afirma, 'r': real, 'x': c['anonimo'], 'f': c['herramienta'] + ' (' + c['siglas'] + ')',
                         'de': 'Puerta: ' + c['organismo'], 'u': r.get('url', '')})
    datos = json.dumps({
        'canales': {c['id']: {k: c.get(k) for k in ('organismo', 'siglas', 'icono', 'herramienta', 'anonimo', 'queNecesitas', 'efecto', 'url', 'notaSinUrl')}
                    for c in canales},
        'que': [{'id': q[0], 'canal': q[4]} for q in BRUJULA_QUE],
        'reto': reto,
    }, ensure_ascii=False).replace('</', '<\\/')

    opciones = '\n'.join(
        '              <button type="button" class="gr-op" data-que="%s"><span class="gr-op-ico" aria-hidden="true">%s</span>'
        '<b>%s</b><small>%s</small></button>' % (q[0], q[1], q[2], q[3]) for q in BRUJULA_QUE)

    brujula = '''<script type="application/json" id="grDatos">{datos}</script>
        <div class="gr-brujula" id="grBrujula">
          <ol class="gr-pasos" aria-label="Avance">
            <li class="gr-paso-on"><span>1</span> Qué viste</li><li><span>2</span> Tu prueba</li><li><span>3</span> Tu nombre</li><li><span>✓</span> Tu puerta</li>
          </ol>
          <div class="gr-etapa" data-etapa="1">
            <h3 class="gr-preg">¿Qué viste?</h3>
            <div class="gr-ops">
{opciones}
            </div>
          </div>
          <div class="gr-etapa" data-etapa="2" hidden>
            <h3 class="gr-preg">¿Ya tienes con qué probarlo?</h3>
            <p class="gr-ayuda">Un número de contrato, una factura, una foto con fecha, un acta de entrega.</p>
            <div class="gr-ops gr-ops-2">
              <button type="button" class="gr-op" data-prueba="si"><span class="gr-op-ico" aria-hidden="true">📎</span><b>Sí, tengo documentos</b><small>O al menos el nombre, el lugar y la fecha.</small></button>
              <button type="button" class="gr-op" data-prueba="no"><span class="gr-op-ico" aria-hidden="true">🔎</span><b>Todavía no</b><small>Lo vi, pero no tengo papeles.</small></button>
            </div>
            <button type="button" class="gr-atras" data-atras="1">← Cambiar lo que viste</button>
          </div>
          <div class="gr-etapa" data-etapa="3" hidden>
            <h3 class="gr-preg">¿Necesitas que no se sepa tu nombre?</h3>
            <div class="gr-ops gr-ops-2">
              <button type="button" class="gr-op" data-nombre="oculto"><span class="gr-op-ico" aria-hidden="true">🎭</span><b>Sí, prefiero no darlo</b><small>Temo represalias o no quiero exponerme.</small></button>
              <button type="button" class="gr-op" data-nombre="da"><span class="gr-op-ico" aria-hidden="true">🙋</span><b>Puedo dar mi nombre</b><small>No me preocupa que se sepa.</small></button>
            </div>
            <button type="button" class="gr-atras" data-atras="2">← Cambiar tu respuesta</button>
          </div>
          <div class="gr-etapa gr-resultado" data-etapa="4" hidden aria-live="polite">
            <div id="grRuta"></div>
            <p class="gr-res-pie"><button type="button" class="sz-btn" id="grOtra">🔄 Empezar otra vez</button>
              <a class="sz-btn" href="comunidad-reporta.html" data-puerta="reporta">📢 Ordena tu texto antes de presentarlo</a></p>
          </div>
          <noscript><p>La brújula necesita JavaScript. En <a href="garantias-puertas.html">las seis puertas oficiales</a> está todo lo que necesitas saber.</p></noscript>
        </div>'''.format(datos=datos, opciones=opciones)

    reto_html = '''<div class="gr-reto" id="grReto">
          <div class="gr-reto-cab"><span id="grRetoAvance">Pregunta 1 de {n}</span><span id="grRetoPuntos">Aciertos: 0</span></div>
          <div class="gr-reto-barra" aria-hidden="true"><span id="grRetoBarra"></span></div>
          <p class="gr-reto-af" id="grRetoAf">…</p>
          <div class="gr-reto-ops"><button type="button" class="gr-reto-btn" data-r="1">✅ Realidad</button><button type="button" class="gr-reto-btn" data-r="0">❌ Mito</button></div>
          <div class="gr-reto-exp" id="grRetoExp" hidden aria-live="polite"></div>
          <noscript><p>El reto necesita JavaScript. Las respuestas están en <a href="garantias-derechos.html">tus diez garantías</a>.</p></noscript>
        </div>'''.format(n=len(GARANTIAS_RETO))

    bloques = {
        'brujula': brujula,
        'puertas': '<div class="gr-puertas">\n%s\n        </div>' % puertas,
        'derechos': '<ol class="gr-cartas">\n%s\n        </ol>' % cartas,
        # El reto lee sus afirmaciones del mismo JSON que la brujula.
        'reto': '<script type="application/json" id="grDatos">%s</script>\n        %s' % (datos, reto_html),
    }
    # Las fichas de cada puerta (garantias.html#puerta-ch-asf) tambien llevan a su pagina.
    anclas = dict(GARANTIAS_ARCHIVO)
    anclas.update(('puerta-' + c['id'], 'garantias-puertas.html#puerta-' + c['id']) for c in canales)
    portada = {
        'archivo': 'garantias.html', 'menu': 'Garantías cívicas', 'menu_archivo': 'participa.html',
        'padre': ('participa.html', 'Comunidad'),
        'icono': '🛡️', 'titulo': 'Garantías cívicas', 'lema': 'A qué puerta tocar y qué te protege',
        'entrada': ('Viste algo raro con el dinero público. Estas páginas responden tres preguntas: <b>a qué puerta oficial tocar</b>, '
                    '<b>qué derechos te protegen</b> y <b>qué llevar</b>. Empieza por la brújula: en tres clics te dice cuál de las '
                    '%d puertas te toca. Cada tarjeta abre su propia página.' % len(canales)),
        'estilos': ['servicios.css'],
        'antes': AVISO_GARANTIAS,
        'hash_a_pagina': anclas,
        'secciones': [{'id': 'partes', 'titulo': 'Las cuatro partes de Garantías cívicas', 'texto': '', 'sin_cab': True,
                       'tarjetas': [(g[2], g[3], g[4], g[1], None, None) for g in GARANTIAS_PARTES]}],
    }
    partes = []
    for id_, archivo, ico, tit, frase, texto in GARANTIAS_PARTES:
        partes.append({
            'archivo': archivo, 'menu': tit, 'menu_archivo': 'participa.html',
            'padre': ('participa.html', 'Comunidad'), 'padre2': ('garantias.html', 'Garantías cívicas'),
            'icono': ico, 'titulo': tit, 'lema': 'Garantías cívicas', 'entrada': texto,
            'estilos': ['servicios.css', 'garantias.css'],
            'scripts': ['garantias.js'],
            'antes': AVISO_GARANTIAS if id_ in ('brujula', 'puertas') else '',
            'pie_extra': partes_nav('Garantías cívicas', 'garantias.html', '🛡️', GARANTIAS_PARTES, archivo),
            'secciones': [{'id': id_, 'titulo': tit, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloques[id_]}],
        })
    return [portada] + partes


# Radar hacendario en su propia pagina (decision del autor, 10-10-2026): cada
# administracion con sus numeros. Era la pestana «Radar hacendario» de Datos
# (herramientas/plantillas/radar.html + radar-datos.js): cifras sueltas de
# 2026 y equivalencias por segundo. Ahora es un tablero por sexenio con
# ingresos, inversion, costo del gobierno, deuda y lo pendiente ante la ASF,
# mas el reloj de cada administracion y el duelo entre dos. Las cifras del
# ano en curso se quedan abajo, en «Hoy».
#
# Todo sale de window.AUDIT_DB: finanzas_sexenales (series anuales de
# Hacienda y deuda al recibir y al entregar), evaluacion_sexenal
# (auditorias y recuperaciones de la ASF), cuenta_publica_asf (por aclarar)
# y simulador_megaobras (las obras de cada sexenio). Aqui solo se promedia y
# se suma, y cada operacion se dice junto a su cifra.
RADAR_ADMINS = [
    # (id, nombre, corto, iniciales, anos que se le asignan, color, en curso)
    ('salinas', 'Carlos Salinas de Gortari', 'Salinas', 'CS', (1989, 1994), '#7a8aa8', False),
    ('zedillo', 'Ernesto Zedillo Ponce de León', 'Zedillo', 'EZ', (1995, 2000), '#4f9be8', False),
    ('fox', 'Vicente Fox Quesada', 'Fox', 'VF', (2001, 2006), '#23855a', False),
    ('calderon', 'Felipe Calderón Hinojosa', 'Calderón', 'FC', (2007, 2012), '#a9541a', False),
    ('epn', 'Enrique Peña Nieto', 'Peña Nieto', 'EPN', (2013, 2018), '#7d3fa6', False),
    ('amlo', 'Andrés Manuel López Obrador', 'López Obrador', 'AMLO', (2019, 2024), '#b3261e', False),
    ('sheinbaum', 'Claudia Sheinbaum Pardo', 'Sheinbaum', 'CSP', (2025, 2030), '#0f7f7a', True),
]
# Nombre de cada presidente como lo escribe simulador_megaobras.
RADAR_OBRAS_PRES = {'salinas': 'Carlos Salinas', 'zedillo': 'Ernesto Zedillo', 'fox': 'Vicente Fox',
                    'calderon': 'Felipe Calderón', 'epn': 'Enrique Peña Nieto', 'amlo': 'Andrés Manuel López Obrador',
                    'sheinbaum': 'Claudia Sheinbaum'}
# Serie anual -> (titulo, que mide, «ojo» para la suma en pesos)
RADAR_SERIES = {
    'ingresos': ('Ingresos presupuestarios', 'Todo lo que entró al sector público presupuestario: impuestos, ingresos petroleros, cuotas del IMSS e ISSSTE y ventas de la CFE. Sin deuda.'),
    'inversion': ('Inversión física', 'Obra pública y equipamiento del sector público presupuestario: carreteras, hospitales, refinerías, presas, trenes.'),
    'gasto': ('Gasto neto total', 'Todo lo que gastó el sector público presupuestario en el año, incluidos los intereses de la deuda.'),
    'costo_financiero': ('Costo financiero', 'Intereses, comisiones y gastos de la deuda, más los programas de apoyo a ahorradores y deudores de la banca.'),
}
RADAR_MONEDAS = [
    # (id, etiqueta del selector, como se lee la suma)
    ('nom', 'Pesos de cada año', 'en pesos de cada año, sin quitar la inflación'),
    ('hoy', 'Pesos de hoy', 'en pesos de septiembre de 2026: ya sin inflación'),
    ('usd', 'Dólares', 'en dólares, al tipo de cambio promedio de cada año'),
    ('eur', 'Euros', 'en euros, al tipo de cambio promedio de cada año'),
]
RADAR_OJO_MON = {
    'nom': 'Son pesos de cada año, sin quitar la inflación: un peso de 1995 no vale lo mismo que uno de 2024. Para comparar sexenios, cambia a «Pesos de hoy» o usa el promedio en % del PIB.',
    'hoy': 'Pesos de septiembre de 2026: a cada año se le quita la inflación con el INPC, así que los sexenios ya se comparan entre sí. No mide el tamaño de la economía: para eso, el % del PIB.',
    'usd': 'Dólares de cada año: cada año entre su tipo de cambio promedio. Mide lo que valían esos pesos frente al dólar en su momento, no su poder de compra; las devaluaciones de 1994-1995 y 2008 se notan aquí.',
    'eur': 'Euros de cada año: cada año entre su tipo de cambio promedio. Banxico publica el euro desde 2000, así que Salinas y Zedillo no tienen esta medida.',
}
RADAR_OJO_MDP = RADAR_OJO_MON['nom']

# «Hoy»: las cifras del ano en curso que traia el radar anterior
# (plantillas/radar.html), con las mismas fuentes y chips.
def _hoy(ico, cifra, que, fuente, chip='oficial', pend=''):
    return ('          <div class="rd-hoy-c"><span class="rd-hoy-que">%s %s</span><b>%s</b> <span class="est-chip est-%s"%s>%s</span><small>📄 %s</small></div>'
            % (ico, que, cifra, chip, (' data-pend="%s"' % pend) if pend else '', 'auditada' if chip == 'derivado' else chip, fuente))


# El contador (pedido del autor, 10-10-2026): las cifras arrancan en cero y
# el boton «Contar» las lleva a su valor; el mismo boton las regresa a cero.
# El recuadro «Durante tu visita» queda bloqueado hasta que se presiona.
# radar.js hace la animacion; sin JavaScript se ven las cifras completas.
# Desde el 12-10-2026 (pedido del autor) estas cifras viven en Numeros →
# Presupuesto → «Cuanto dinero es», junto a las de esa pagina: las dos
# repetian el total. presupuesto_modulos.cuanto() las arma; las dos primeras
# (total del PEF y gasto federalizado) no se repiten alla porque esa pagina
# ya las da con su desglose.
RADAR_HOY_CUENTA = '''<div class="rd-cuenta" id="rdCuenta" hidden>
          <button type="button" class="rd-cuenta-btn" id="rdContar" aria-pressed="false">▶ Contar</button>
          <span class="rd-cuenta-txt" id="rdCuentaTxt">Las cifras están en cero. Presiona «Contar» para verlas llegar a su valor oficial.</span>
        </div>'''
RADAR_HOY_FILAS = [
    _hoy('🏛️', '$10.19 billones', 'Presupuesto federal aprobado 2026', 'Presupuesto de Egresos de la Federación 2026, art. 1'),
    _hoy('🗺️', '$2.81 billones (27.6 %)', 'Gasto federalizado a los 32 estados', 'PEF 2026: estimación del gasto federalizado, $2,810,800 mdp; 27.6 % = ese monto ÷ $10,193,683.7 mdp del PEF', 'derivado'),
    _hoy('💰', '$5.42 billones', 'ISR, IVA e IEPS estimados en la Ley de Ingresos 2026', 'Ley de Ingresos de la Federación 2026, art. 1: ISR $3,070,149.1 + IVA $1,589,069.0 + IEPS $761,501.9 mdp', 'derivado'),
    _hoy('🤝', '$1.46 billones', 'Participaciones a estados y municipios (Ramo 28)', 'PEF 2026, Ramo General 28: $1,456,045.9 mdp'),
    _hoy('📉', '$1,572,073.3 mdp', 'Costo financiero de la deuda en 2026', 'PEF 2026, Anexo 8'),
    _hoy('🏦', '$643,695.7 mdp', 'Deuda de los 32 gobiernos estatales', 'SHCP, Sistema de Alertas, evaluación con la Cuenta Pública 2025 (29 de junio de 2026); suma de las 32 entidades', 'derivado'),
    _hoy('⚖️', '$65,169.1 mdp', 'Por aclarar ante la ASF, Cuenta Pública 2024 (no es daño comprobado)', 'ASF, Matriz de Datos Básicos de la Cuenta Pública 2024 (consolidado, feb. 2026), p. 11'),
    _hoy('⛽', 'sin cifra oficial', 'Huachicol fiscal: cuánto IEPS se deja de cobrar', '<a href="auditoria-huachicol-fiscal.html">Lo que se sabe y lo que falta ➔</a>', 'pendiente', 'huachicol-evasion'),
]
RADAR_HOY_VIVO = ('''<div class="rd-hoy-vivo" id="rdHoyVivo" role="status"><div class="rd-hoy-candado" id="rdCandado" hidden>🔒 Se desbloquea al presionar «Contar»</div><span>⏱️ Durante tu visita (<span id="rdHoyT">0:00</span>), al ritmo de 2026:</span>
          <span>intereses de la deuda <b data-tasa="49850.12">+$0.00</b></span>
          <span>pérdida neta de las megaobras <b data-tasa="{mo_tasa}">+$0.00</b></span>
          <small>Equivalencias: la cifra anual entre los 31,536,000 segundos del año ($1,572,073.3 mdp y {mo_anual}, este último la pérdida neta del año de las megaobras que publican su resultado,
          la misma de <a href="herramienta-megaobras-tabla.html">Inversión y Megaobras</a>, derivado). No son pagos que ocurran en este instante. <a href="auditoria-deuda-soberana.html">El reloj de los intereses ➔</a></small>
        </div>''')


def radar_hoy_vivo(base):
    """El contador de «Hoy» con la perdida neta de las megaobras: la medida
    unica de Inversion y Megaobras (mo_base.balance, 21-10-2026). Antes
    decia 65,050.8 mdp, un piso de la Cuenta Publica 2024."""
    import mo_base
    b = mo_base.balance(base['simulador_megaobras'])
    perd = -b['neto']
    return RADAR_HOY_VIVO.format(mo_tasa=repr(round(perd * 1e6 / 31536000, 2)), mo_anual='$' + format(perd, ',.1f') + ' mdp')


# El Radar en paginas (decision del autor, 10-10-2026): radar-hacendario.html
# es la portada con una tarjeta por parte, y cada parte vive en su pagina.
# (id, archivo, icono, titulo, de que trata)
RADAR_PARTES = [
    # «Hoy» y «Expide el estado de cuenta» son una sola tarjeta (decision del
    # autor, 10-10-2026), pero «Expide» abre su propia pagina (decision del
    # autor, 10-10-2026, mas tarde): la tarjeta lleva a radar-hoy.html, con el
    # presupuesto en curso y el acceso a la herramienta, y la herramienta se
    # queda en radar-estado-de-cuenta.html porque esa direccion va impresa en
    # el sello de los PDF (?verifica=). Desde el mismo dia la verificacion es
    # un modulo del Modo Inspector (VERIFICA_PAGINA): los sellos nuevos llevan
    # ahi y radar-estado-de-cuenta.html?verifica= redirige.
    # Desde el 12-10-2026 (pedido del autor) ya no hay tarjeta «Hoy y los
    # estados de cuenta»: el presupuesto en curso se fundio en Numeros →
    # «Cuanto dinero es», y el estado de cuenta fue la cuarta tarjeta de Datos
    # hasta el 22-10-2026, cuando paso a ser la quinta aplicacion de la Calculadora
    # (desde el 12-10-2026 el tablero ya no lleva sus botones). radar-hoy.html y
    # radar-presupuesto-en-curso.html redirigen (REDIRECCIONES).
    ('tablero', 'radar-tablero.html', '📡', 'El tablero', 'Cada administración, tarjeta por tarjeta, comparada con las demás'),
    ('peso', 'radar-peso.html', '💱', 'El peso en el tiempo', 'Inflación, dólar y euro desde 1988, con la proyección a 2032'),
    ('reloj', 'radar-reloj.html', '⏱️', 'El reloj de cada administración', 'El contador que corre al ritmo de cada sexenio'),
    ('duelo', 'radar-duelo.html', '⚔️', 'Duelo de administraciones', 'Dos administraciones, cara a cara'),
    # «Como leer estos numeros» dejo de ser tarjeta el 12-10-2026 (pedido del
    # autor): se abre en la ventana lateral desde el boton 📖 de la entrada
    # del radar ('cajon' de la pagina). radar-como-leer.html redirige ahi.
]


# «El peso en el tiempo», en tres tarjetas con su propia pagina (pedido del
# autor, 12-10-2026): (icono, pagina, titulo, descripcion, entrada, id).
RADAR_PESO_PARTES = [
    ('💱', 'radar-peso-monedas.html', 'El peso frente al dólar, el euro y la inflación',
     'Un simulador que recorre los sexenios año por año, desde cero.',
     'Cuánto vale hoy el peso y cómo ha cambiado desde 1988 frente al dólar, frente al euro y frente a los precios, '
     'con la proyección de Hacienda hasta 2032. Presiona «Recorrer los sexenios» y mira, año por año y presidente por '
     'presidente, cómo se mueve cada cifra; o elige un año, o toca a un presidente para ir a su sexenio.', 'monedas'),
    ('🧾', 'radar-peso-sexenios.html', 'El peso en cada sexenio',
     'Cuánto subieron los precios, el dólar y el euro con cada presidente.',
     'Cada administración, de lo que recibió a lo que entregó: cuánto subieron los precios, cuánto pasó a costar el dólar '
     'y cuánto el euro. Cada cifra trae su operación y su fuente.', 'sexenios'),
    ('🕰️', 'radar-peso-maquina.html', 'La máquina del tiempo del peso',
     'Lleva cualquier cantidad de un año a otro.',
     'Escribe una cantidad y elige un año: te decimos cuánto vale en pesos de hoy, en dólares y en euros de ese año, '
     'y cuánto haría falta para comprar lo mismo hasta 2032, según la proyección de Hacienda.', 'maquina'),
]


# La descripcion narrativa de cada tarjeta en la portada del Radar
# (pedido del autor, 12-10-2026): una frase corta, de unas dos lineas, sin cifras.
RADAR_NARRATIVA = {
    'tablero': 'Cada gobierno desde 1989, tarjeta por tarjeta, comparado con los demás.',
    'peso': 'Cuánto ha valido tu dinero frente al dólar y el euro.',
    'reloj': 'Mira correr, segundo a segundo, el dinero de cada sexenio.',
    'duelo': 'Dos gobiernos frente a frente; el juicio es tuyo.',
}

# El semaforo de la salud financiera (decision del autor, 10-10-2026): un
# color por indicador, sin calificacion global. Cada color sale de una regla
# escrita: el rango que van de la mejor a la peor de las administraciones
# cerradas se parte en tres tercios iguales (estado-administracion.js hace
# la cuenta y la escribe en el documento). Todo en % del PIB, para que los
# sexenios se comparen sin la inflacion de por medio.
RADAR_SEMAFORO = [
    {'id': 'balance', 'ico': '⚖️', 'tit': 'Balance presupuestario', 'u': 'pib', 'mejor': 'alto',
     'calc': ['resta', 'ingresos_pib', 'gasto_pib'],
     'que': 'Lo que entró menos lo que se gastó, en promedio al año. Negativo es déficit: se gastó más de lo que entró y la diferencia se cubrió con deuda.',
     'op': 'Ingresos presupuestarios (promedio anual, % del PIB) menos gasto neto total (promedio anual, % del PIB).'},
    {'id': 'deuda_anual', 'ico': '📉', 'tit': 'Cómo cambió la deuda, por año', 'u': 'ppa', 'mejor': 'bajo',
     'calc': ['por_anio', 'deuda_cambio'],
     'que': 'Cuánto subió (o bajó) la deuda pública, medida contra el tamaño de la economía, en promedio por cada año de gobierno.',
     'op': 'Cambio de la deuda en el periodo (puntos del PIB) entre los años que abarca.'},
    {'id': 'deuda_fin', 'ico': '🏦', 'tit': 'Deuda al cierre', 'u': 'pib', 'mejor': 'bajo',
     'calc': ['directo', 'deuda_fin'], 'excluye': {'salinas': 'Para 1994 solo existe la deuda neta de Banxico, un indicador distinto del SHRFSP: no se compara con los demás.'},
     'que': 'La deuda pública que dejó al cerrar su periodo (saldo histórico de los requerimientos financieros, SHRFSP), como parte del PIB.',
     'op': 'Tal como la publica su fuente.'},
    {'id': 'intereses', 'ico': '💸', 'tit': 'Peso de los intereses', 'u': 'pib', 'mejor': 'bajo',
     'calc': ['directo', 'costo_financiero_pib'],
     'que': 'Cuánto se fue, en promedio al año, solo en intereses y gastos de la deuda: dinero que no llega a escuelas, hospitales ni obras.',
     'op': 'Promedio anual del costo financiero, en % del PIB.'},
    {'id': 'inversion', 'ico': '🏗️', 'tit': 'Inversión física', 'u': 'pib', 'mejor': 'alto',
     'calc': ['directo', 'inversion_pib'],
     'que': 'Lo que se destinó a obra pública y equipamiento, en promedio al año: lo que deja infraestructura para los años siguientes.',
     'op': 'Promedio anual de la inversión física, en % del PIB.'},
    {'id': 'ingresos', 'ico': '💰', 'tit': 'Ingresos', 'u': 'pib', 'mejor': 'alto',
     'calc': ['directo', 'ingresos_pib'],
     'que': 'Todo lo que entró al sector público, sin deuda, en promedio al año. Más ingreso propio da más margen para gastar sin endeudarse.',
     'op': 'Promedio anual de los ingresos presupuestarios, en % del PIB.'},
]
# La segunda funcion del estado de cuenta de una administracion: la
# productividad (pedido del autor, 12-11-2026). Sin documento integrado, va
# pendiente con su porque; nunca con indicadores elegidos a ojo.
RADAR_PROD = {'pid': 'productividad-administraciones',
              'filas': ['Metas del Plan Nacional de Desarrollo que se cumplieron',
                        'Indicadores de desempeño de los programas presupuestarios',
                        'Lo que concluyeron las auditorías de desempeño de la ASF'],
              'falta': ('Las dimensiones del Planisferio muestran el país de hoy, no lo que dejó cada sexenio. Para separarlo por administración faltan sus '
                        'Informes de Gobierno, los informes de ejecución del Plan Nacional de Desarrollo y las auditorías de desempeño de la ASF: '
                        'los documentos existen y la plataforma aún no los integra.')}
def radar_prod():
    """La productividad de una administracion se lee por las dimensiones
    del Planisferio (decision del autor, 12-11-2026: «viene siendo lo de
    planisferio en sus dimensiones»). No trae cifras: lleva a cada dimension
    en el mapa y a su pagina federal del Contexto dimensional."""
    import planisferio as pl
    import dimension_social as ds
    dims = []
    for x in pl.DIMENSIONES:
        k, ico, nom, que = x[0], x[1], x[2], x[3]
        if not x[-1]:
            continue
        if k not in ds.CONTEXTO:
            raise SystemExit('radar_prod: la dimensión %s no tiene su renglón en CONTEXTO' % k)
        ctx = ds.CONTEXTO[k][0]
        for arch in (ctx[0],):
            if not os.path.exists(os.path.join(RAIZ, arch.split('#')[0])):
                raise SystemExit('radar_prod: %s no existe' % arch)
        dims.append({'ico': ico, 'n': nom, 'que': que.split(':')[0].split('.')[0] + '.', 'pl': 'planisferio.html?d=' + k, 'ctx': ctx[0], 'ctxT': ctx[1].split(':')[0]})
    r = dict(RADAR_PROD)
    r['dims'] = dims
    return r


RADAR_LEY17 = {'txt': ('La Ley Federal de Presupuesto y Responsabilidad Hacendaria (art. 17, vigente desde 2006) pide que el gasto contribuya '
                       'al equilibrio presupuestario, y permite un déficit solo de manera circunstancial, por las condiciones económicas '
                       'y sociales del país, con la justificación del Ejecutivo ante el Congreso.'),
               'url': 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPRH.pdf', 'corto': 'LFPRH, art. 17 (Cámara de Diputados)'}


HOY_TEXTO = ('Las cifras grandes de 2026: el presupuesto federal, el gasto que va a los estados, los impuestos que se esperan '
             'y lo que cuesta la deuda. El punto de partida para leer cualquier estado de cuenta.')
EXPIDE_TEXTO = ('Elige de quién: una administración presidencial, la diputación federal, la senaduría, la diputación de cualquiera '
                'de los 32 congresos locales, o la Suprema Corte con su ponencia y sus asesores. Genera su estado de cuenta con su '
                'semáforo y descárgalo en PDF con folio y sello de verificación.')


def radar_nav(actual):
    """Barra al pie de cada pagina del Radar, con sus partes."""
    return ('<nav class="bib-nav" aria-label="Radar hacendario">\n'
            '        <a class="bib-nav-tit" href="radar-hacendario.html">📡 Radar hacendario: todas sus partes</a>\n'
            '        <div class="bib-nav-fila">\n%s\n        </div>\n      </nav>' % '\n'.join(
                '          <a class="bib-nav-a" href="%s"%s><span aria-hidden="true">%s</span><span>%s</span></a>'
                % (r[1], ' aria-current="page"' if r[1] == actual else '', r[2], r[3]) for r in RADAR_PARTES))


def _peso_base(ps):
    """INPC y tipos de cambio de Banxico, en promedios anuales y mensuales."""
    def prom(serie, y):
        v = serie['mensual'].get(str(y)) or []
        return sum(v) / 12 if len(v) == 12 and None not in v else None
    def mes(serie, y, m):
        v = serie['mensual'].get(str(y)) or []
        return v[m - 1] if len(v) >= m else None
    ult = max(int(y) for y in ps['inpc']['mensual'])
    ult_m = len(ps['inpc']['mensual'][str(ult)])
    ref = mes(ps['inpc'], ult, ult_m)
    return prom, mes, ref, (ult, ult_m)


MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def _peso_admins(ps, admins_def):
    """La inflacion y el tipo de cambio de cada sexenio: al recibir (diciembre
    del ano anterior) y al entregar (diciembre del ultimo ano; en curso, el
    ultimo mes publicado)."""
    prom, mes, ref, (uy, um) = _peso_base(ps)
    filas = []
    for (aid, nombre, corto, ini, (a0, a1), col, curso) in admins_def:
        r = (a0 - 1, 12)
        e = (uy, um) if curso else (a1, 12)
        et_r = 'dic. %d' % r[0]
        et_e = ('%s %d' % (MESES[e[1] - 1][:3] + '.', e[0])) if curso else 'dic. %d' % e[0]
        f = {'id': aid, 'rec': et_r, 'ent': et_e, 'curso': curso}
        i0, i1 = mes(ps['inpc'], *r), mes(ps['inpc'], *e)
        f['infl'] = {'v': round((i1 / i0 - 1) * 100, 1), 'est': 'derivado', 'f': [ps['inpc']['f']],
                     'op': 'INPC de %s (%s) ÷ INPC de %s (%s) − 1.' % (et_e, format(i1, '.3f'), et_r, format(i0, '.3f'))}
        f['cien'] = {'v': round(100 * i0 / i1, 2), 'est': 'derivado', 'f': [ps['inpc']['f']],
                     'op': '$100 × INPC de %s ÷ INPC de %s.' % (et_r, et_e)}
        for k in ('usd', 'eur'):
            s = ps[k]
            t0, t1 = mes(s, *r), mes(s, *e)
            if t0 is None or t1 is None:
                f[k] = {'na': s.get('antes', 'Sin serie.'), 'et': 'sin serie'}
                continue
            f[k] = {'rec': t0, 'ent': t1, 'v': round((t1 / t0 - 1) * 100, 1), 'est': 'derivado', 'f': [s['f']],
                    'op': 'Promedio de %s (%s) ÷ promedio de %s (%s) − 1, en %s.' % (et_e, format(t1, '.4f'), et_r, format(t0, '.4f'), s['unidad'])}
        filas.append(f)
    return filas


def _peso_json(ps):
    """Lo que necesita la seccion «El peso en el tiempo»: series anuales,
    valor de hoy y proyeccion. Las operaciones de las graficas se dicen en
    la pagina."""
    prom, mes, ref, (uy, um) = _peso_base(ps)
    anios = list(range(1988, uy))
    inpc = {y: prom(ps['inpc'], y) for y in anios}
    usd = {y: prom(ps['usd'], y) for y in anios}
    eur = {y: prom(ps['eur'], y) for y in anios if y >= ps['eur']['desde']}
    dic = {y: mes(ps['inpc'], y, 12) for y in anios}
    pr = ps['proyeccion']
    # Precios de diciembre proyectados: diciembre del ultimo ano observado por
    # la inflacion diciembre/diciembre que estima Hacienda para cada ano.
    y0 = pr['observado']
    p = dic[y0]
    proy = []
    for y in sorted(int(x) for x in pr['inflacion_dic'] if int(x) > y0):
        p = p * (1 + pr['inflacion_dic'][str(y)] / 100)
        proy.append({'y': y, 'inpc': round(p, 4), 'infl': pr['inflacion_dic'][str(y)], 'usd': pr['usd_prom'][str(y)]})
    return {
        'anios': anios,
        'inpc': {y: round(v, 4) for y, v in inpc.items()},
        'dic': {y: v for y, v in dic.items()},
        'infl': {y: round((dic[y] / dic[y - 1] - 1) * 100, 1) for y in anios if y - 1 in dic},
        'usd': {y: round(v, 4) for y, v in usd.items()},
        'eur': {y: round(v, 4) for y, v in eur.items()},
        'ref': {'inpc': ref, 'mes': '%s de %d' % (MESES[um - 1], uy), 'y': uy, 'm': um,
                'infl12': round((ref / mes(ps['inpc'], uy - 1, um) - 1) * 100, 1),
                'inpc12': mes(ps['inpc'], uy - 1, um),
                'ytd_usd': round(sum(ps['usd']['mensual'][str(uy)]) / len(ps['usd']['mensual'][str(uy)]), 4)},
        'hoy': ps['hoy'],
        'eur_desde': ps['eur']['desde'], 'eur_antes': ps['eur']['antes'],
        'proy': proy, 'proy_obs': y0, 'proy_eur': pr['eur'], 'proy_aviso': pr['aviso'],
        'f': {'inpc': ps['inpc']['f'], 'usd': ps['usd']['f'], 'eur': ps['eur']['f'], 'hoy': ps['hoy']['f'], 'proy': pr['f']},
    }


# ---------------------------------------------------------------------------
# Estado de cuenta de quienes legislan y juzgan (10-10-2026): la diputación
# federal, la de cada congreso local y la Suprema Corte con su ponencia. Se
# expide junto al de cada administración, con el mismo folio y el mismo sello.
#
# Todo sale de window.AUDIT_DB: comparador_salarial (lo que cobra cada cargo,
# de los manuales de remuneraciones y del Anexo 23 del PEF 2026) y poderes
# (presupuesto, ejercicio y auditorías de cada institución). Aquí no se
# escribe ninguna cifra. Tampoco se reparte el presupuesto entre el número de
# personas: ese reparto no es un dato (ver el Registro de pendientes).
# Dos señales con regla escrita en la ley: el tope del art. 127 de la
# Constitución y la obligación de publicar la remuneración bruta y la neta
# (art. 65, fr. VII, de la Ley General de Transparencia).
CARGOS_FUENTES = {
    'CPEUM': {'corto': 'Constitución Política de los Estados Unidos Mexicanos (arts. 52, 56, 94 y 127)',
              'url': 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf'},
    'LGTAIP': {'corto': 'Ley General de Transparencia y Acceso a la Información Pública (DOF 20-03-2025), art. 65, fr. VII',
               'url': 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LGTAIP.pdf'},
    # La vista «como organo» (pedido del autor, 10-10-2026).
    'CONAPO': {'corto': 'CONAPO, Proyecciones de la Población 2020-2070: población a mitad de 2026',
               'url': 'https://repodatos.atdt.gob.mx/CONAPO/proyecciones/00_Pob_Mitad_1950_2070.csv'},
    'ASF_MDB': {'corto': 'ASF, Matriz de Datos Básicos de la Cuenta Pública 2024 (consolidado), p. 31',
                'url': 'https://www.asf.gob.mx/Trans/Informes/IR2024c/Documentos/Matriz/MDB_Consolidado.pdf'},
    'CP2024': {'corto': 'SHCP, Cuenta Pública 2024, datos abiertos',
               'url': 'https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/BD_Cuenta_Publica/CSV/cuenta_publica_2024_gf_ecd_epe.csv'},
}
CARGOS_ENTIDADES = {
    'Aguascalientes': 'AGS', 'Baja California': 'BC', 'Baja California Sur': 'BCS', 'Campeche': 'CAM',
    'Chiapas': 'CHIS', 'Chihuahua': 'CHIH', 'Ciudad de México': 'CDMX', 'Coahuila': 'COAH', 'Colima': 'COL',
    'Durango': 'DGO', 'Estado de México': 'MEX', 'Guanajuato': 'GTO', 'Guerrero': 'GRO', 'Hidalgo': 'HGO',
    'Jalisco': 'JAL', 'Michoacán': 'MICH', 'Morelos': 'MOR', 'Nayarit': 'NAY', 'Nuevo León': 'NL', 'Oaxaca': 'OAX',
    'Puebla': 'PUE', 'Querétaro': 'QRO', 'Quintana Roo': 'QROO', 'San Luis Potosí': 'SLP', 'Sinaloa': 'SIN',
    'Sonora': 'SON', 'Tabasco': 'TAB', 'Tamaulipas': 'TAMS', 'Tlaxcala': 'TLX', 'Veracruz': 'VER',
    'Yucatán': 'YUC', 'Zacatecas': 'ZAC',
}
CARGOS_SENALES = {
    'tope': {'ico': '⚖️', 'tit': 'Tope constitucional (art. 127)', 'ley': 'CPEUM',
             'que': 'Nadie en el servicio público puede ganar más que la persona titular del Ejecutivo Federal en el presupuesto de ese año.',
             'reglas': {
                 'tope': 'Verde si la remuneración anual completa queda por debajo de la de la Presidenta; rojo si la rebasa. '
                         'Sin color si la cifra publicada es parcial y queda por debajo: con lo que falta podría acercarse, '
                         'así que no se puede afirmar. Se compara neto contra neto (CPEUM, art. 127, fr. II).',
                 'tope-sin-neto': 'Sin color: falta la remuneración neta, y el tope se compara neto contra neto (CPEUM, art. 127, fr. II).',
                 'tope-sin-doc': 'Sin color: no hay remuneración documentada que comparar (CPEUM, art. 127, fr. II).'}},
    'transparencia': {'ico': '🔎', 'tit': 'Publica lo que paga', 'ley': 'LGTAIP',
                      'que': 'Cada institución debe publicar la remuneración bruta y la neta de todo su personal, con todas sus percepciones y su periodicidad.',
                      'reglas': {
                          'transparencia': 'Verde si el documento oficial de 2026 trae la remuneración bruta y la neta; ámbar si solo trae la bruta. '
                                           'Sin color si la plataforma no localizó el documento de 2026: puede existir y no lo hemos integrado '
                                           '(Ley General de Transparencia, art. 65, fr. VII).'}},
}
# Las fuentes de estos documentos se consultaron entre el 25 y el 28 de
# septiembre de 2026 (poderes, comparador salarial, congresos locales).
CARGOS_CORTE = 'septiembre de 2026'
CARGOS_TIPOS = [
    # (id, icono, nombre, explicacion)
    ('adm', '🏛️', 'Administración presidencial', 'Cada sexenio, de Salinas a Sheinbaum'),
    ('dip-fed', '📜', 'Diputación federal', 'Las 500 curules de la Cámara de Diputados'),
    ('senado', '🗳️', 'Senaduría', 'Los 128 escaños de la Cámara de Senadores'),
    ('dip-loc', '🗺️', 'Diputación local', 'El congreso de cada uno de los 32 estados'),
    ('scjn', '⚖️', 'Suprema Corte', 'Ministras, ministros, su ponencia y sus asesores'),
]


def radar_cargos(base):
    cs, pd = base['comparador_salarial'], base['poderes']
    cargo = {c['id']: c for c in cs['cargos']}
    remu = {r['id']: r for r in pd['remuneraciones2026']}
    fuentes = {}

    def usa(k):
        if k in fuentes:
            return k
        for cat in (CARGOS_FUENTES, pd['fuentes'], cs['fuentes']):
            if k in cat:
                c = cat[k]
                fuentes[k] = {'corto': c.get('corto') or c.get('doc', k)[:90], 'url': c.get('url', '')}
                return k
        raise SystemExit('ERROR: fuente %s sin catalogo' % k)

    def fila(t, v, u, est, f, pag='', op='', nota='', v2=None, pid='', k=''):
        r = {'t': t, 'u': u, 'est': est}
        if k:
            r['k'] = k
        if v is not None:
            r['v'] = v
        if v2 is not None and v2 != v:
            r['v2'] = v2
        if f:
            r['f'] = usa(f)
        for k, x in (('pag', pag), ('op', op), ('nota', nota), ('pid', pid)):
            if x:
                r[k] = x
        return r

    def texto(t, txt, est, f, pag='', nota=''):
        r = fila(t, None, 'txt', est, f, pag, nota=nota)
        r['txt'] = txt
        return r

    def pesos(x):
        return '$' + format(x, ',.2f' if x != int(x) else ',.0f')

    # ----- La institucion como organo (pedido del autor, 10-10-2026) -----
    # Lo que nos cuesta toda la institucion, y del dinero que ejercio a lo que
    # reviso la ASF y lo que quedo por aclarar. Las dos secciones llevan
    # 'panel': el anverso las pinta como grafica; el sello las firma igual.
    pob = base['calculadora_civica']['parametros']['poblacion']['personas']
    mdb = {o['id']: o for o in base['inspector_poderes']['organos']}

    def pct(a, b):
        return round(a / b * 100, 1)

    def costo(inst, aprobado, sp, sp_total, sp_f, sp_pag, sp_op):
        dia, hab, ps = round(aprobado / 365), round(aprobado / pob, 2), pct(sp, sp_total)
        return {'tit': 'Lo que nos cuesta %s' % inst, 'panel': 'costo', 'filas': [
            fila('Presupuesto aprobado 2026', aprobado, '$g', 'oficial', 'PEF', 'Anexo 1, DOF p. 32', k='total'),
            fila('Cada día de 2026', dia, '$', 'derivado', 'PEF', 'Anexo 1, DOF p. 32', k='dia',
                 op='%s ÷ 365 días.' % pesos(aprobado)),
            fila('A cada habitante, en el año', hab, '$', 'derivado', 'CONAPO', k='hab',
                 op='%s ÷ %s habitantes. La población es derivada: suma de las 32 entidades, las 110 edades y ambos sexos del archivo del CONAPO.' % (
                     pesos(aprobado), format(pob, ','))),
            fila('Lo que se fue en sueldos y prestaciones de todo su personal, 2025', ps, 'pct100', 'derivado', sp_f, sp_pag, k='pers',
                 op='%s del capítulo 1000 (servicios personales) ÷ %s %s × 100 = %s%%.' % (pesos(sp), pesos(sp_total), sp_op, format(ps, ',.1f'))),
        ], 'nota': 'Es toda la institución: sus integrantes, su personal, sus edificios y sus servicios. El presupuesto lo paga el erario federal, '
                   'es decir, los impuestos y demás ingresos de la Federación.'}

    def embudo_fed(oid, ejercido, ej_est, ej_f, ej_pag, ej_op, univ=None, muestra=None, res=()):
        a = mdb[oid]['asf'][0]
        fs = [fila('Ejerció en 2024', ejercido, '$g', ej_est, ej_f, ej_pag, op=ej_op, k='recibio')]
        if univ:
            fs.append(fila('Universo que seleccionó la ASF', univ['pesos'], '$g', univ['estado'], univ['fuente'], 'p. %s' % univ['pagina'], k='universo'))
        if muestra:
            fs.append(fila('Muestra que revisó la ASF', muestra['pesos'], '$g', muestra['estado'], muestra['fuente'], 'p. %s' % muestra['pagina'], k='muestra'))
            pr = pct(muestra['pesos'], ejercido)
            fs.append(fila('Parte de lo ejercido que revisó la ASF', pr, 'pct100', 'derivado', muestra['fuente'], 'p. %s' % muestra['pagina'],
                           op='%s de la muestra ÷ %s ejercidos × 100 = %s%%.' % (pesos(muestra['pesos']), pesos(ejercido), format(pr, ',.1f'))))
            fs.append(fila('Lo que quedó fuera de la muestra', ejercido - muestra['pesos'], '$g', 'derivado', muestra['fuente'], 'p. %s' % muestra['pagina'],
                           op='%s − %s. Que no se revisara no quiere decir que haya irregularidad: la ASF audita por muestra.' % (
                               pesos(ejercido), pesos(muestra['pesos']))))
        else:
            fs.append(fila('La muestra, como parte del universo que seleccionó la ASF', a['repr'], 'pct100', 'oficial', 'ASF_MDB', 'p. 31',
                           nota='La Matriz publica la representatividad de la muestra, no su monto en pesos.'))
        fs += [fila('Acciones que promovió la ASF', sum(a['acc']), 'ent', 'oficial', 'ASF_MDB', 'p. 31', k='acciones'),
               fila('Monto por aclarar', a['porAclarar'], '$', 'oficial', 'ASF_MDB', 'p. 31', k='aclarar',
                    nota='Lo que la ASF observó y la institución aún debe justificar o devolver.'),
               fila('Recuperaciones', a['recuperaciones'], '$', 'oficial', 'ASF_MDB', 'p. 31', k='recup',
                    nota='Lo que la Matriz de la ASF reporta como recuperado en esta auditoría.')]
        fs += [texto('Resultado', x['texto'], x['estado'], x['fuente'], 'p. %s' % x['pagina']) for x in res]
        return {'tit': 'Del dinero que ejerció a lo que falta aclarar: Cuenta Pública 2024', 'panel': 'embudo', 'filas': fs,
                'nota': 'Auditoría de %s (%s), %s entrega del informe de la Cuenta Pública 2024. «Sin irregularidades» se refiere a la muestra revisada, no a todo el gasto.' % (
                    a['titulo'].lower(), a['tipo'].lower(), {1: 'primera', 2: 'segunda', 3: 'tercera'}[a['entrega']])}

    tope = remu['presidencia']['netoAnual']
    tope_f = fila('Tope: remuneración total anual neta de la Presidenta', tope, '$', 'oficial', 'PEF', remu['presidencia']['pagina'])

    def senal_tope(neto, completo, op, f, pag, est='derivado'):
        pct = round(neto / tope * 100, 1)
        c = 'rojo' if neto > tope else ('verde' if completo else None)
        return {'id': 'tope', 'c': c,
                'x': fila('Remuneración anual neta', neto, '$', est, f, pag, op=op),
                'extra': [fila('Proporción del tope', pct, 'pct100', 'derivado', None,
                               op='%s ÷ %s × 100 = %s%%.' % (pesos(neto), pesos(tope), format(pct, ',.1f'))), tope_f],
                'r': 'tope'}

    def senal_transp(c, txt):
        return {'id': 'transparencia', 'c': c,
                'x': dict({'t': 'Lo que hay', 'u': 'txt', 'est': 'oficial' if c else 'pendiente', 'txt': txt},
                          **({} if c else {'pid': 'poderes-legislativo-0'})),
                'extra': [],
                'r': 'transparencia'}

    docs = []
    # ===================== Diputación federal =====================
    dr, dc, ac = remu['diputados'], cargo['diputados'], cargo['asesor_diputados']
    ho = ac['honorarios']
    leg = pd['ramos2026']['legislativo']
    dip26 = [u for u in leg['unidades'] if u['id'] == 'diputados'][0]
    cp25 = [u for u in pd['ejercicio']['cp2025']['unidades'] if u['ramo'] == '01' and u['ur'] == '100'][0]
    av26 = [u for u in pd['ejercicio']['avance2026']['unidades'] if u['ramo'] == '01' and u['ur'] == '100'][0]
    corte_av = pd['ejercicio']['avance2026']['corte']
    caps25 = pd['ejercicio']['cp2025']['capitulosLegislativo']['100']
    asf24 = [x for x in pd['legislativo']['ejercicio2024'] if x['institucion'] == 'Diputados']
    res24 = [x for x in pd['legislativo']['resultadosAsf'] if x['institucion'] == 'Diputados']
    pct_av = round(av26['pagado'] / av26['modificado'] * 100, 1)
    dif25 = round((cp25['ejercido'] - cp25['original']) / cp25['original'] * 100, 1)
    docs.append({
        'id': 'dip-fed', 'tipo': 'dip-fed', 'ini': 'DIPFED', 'col': '#7a1f3d', 'corte': CARGOS_CORTE,
        'tipoTx': 'Estado de cuenta de la diputación federal', 'n': 'Diputada o diputado federal',
        'sub': 'Cámara de Diputados · LXVI Legislatura · cifras de 2024 a 2026',
        'aviso': 'Es el estado de cuenta del cargo, no de una persona: las 500 curules cobran lo mismo, según el Manual de remuneraciones de la Cámara.',
        'senales': [
            senal_tope(dr['netoAnual'], True, 'Remuneración total anual neta del Anexo 23.3.4. El propio anexo aclara que corresponde a las percepciones de 2025.',
                       'PEF', dr['pagina'], 'oficial'),
            senal_transp('verde', 'El Manual 2026 publica la dieta neta mensual y el Anexo 23 del PEF, la bruta y la neta anuales.'),
        ],
        'secciones': [
            costo('la Cámara de Diputados', dip26['aprobado'], [c for c in caps25 if c['cap'] == '1000'][0]['ejercido'], cp25['ejercido'],
                  'CP2025', 'capítulo 1000', 'ejercidos por la Cámara en 2025'),
            embudo_fed('diputados', [x for x in asf24 if x['concepto'] == 'Pagado'][0]['pesos'], 'oficial', 'ASF_DIP', 'p. 4',
                       'Lo pagado en 2024 según la auditoría de la ASF; coincide con el modificado.',
                       [x for x in asf24 if x['concepto'].startswith('Universo')][0], [x for x in asf24 if x['concepto'].startswith('Muestra')][0], res24),
            {'tit': 'Lo que cobra una diputada o diputado', 'filas': [
                fila('Dieta neta mensual 2026', dc['mensual']['max'], '$', dc['mensualEstado'], 'DIP', 'p. 144',
                     nota='La dieta es la remuneración por la representación política; es irrenunciable.'),
                fila('Remuneración total anual bruta', dr['brutoAnual'], '$', 'oficial', 'PEF', dr['pagina']),
                fila('ISR retenido en el año', dr['isrAnual'], '$', 'oficial', 'PEF', dr['pagina']),
                fila('Remuneración total anual neta', dr['netoAnual'], '$', 'oficial', 'PEF', dr['pagina'], nota=dr['nota']),
                fila('Aguinaldo (40 días de dieta, bruto)', dr['aguinaldo'], '$', 'oficial', 'PEF', dr['pagina']),
                fila('ISR del aguinaldo que paga la Cámara, no el diputado', 67785, '$', 'oficial', 'PEF', 'Anexo 23.3.4, nota 4, DOF p. 68',
                     nota='A cualquier trabajador se le retiene el impuesto de su aguinaldo; aquí lo cubre el presupuesto.'),
            ]},
            {'tit': 'Sus asesores', 'filas': [
                fila(s['nombre'], s['min'], '$', ac['mensualEstado'], 'DIP', ac['pagina'], v2=s['max'],
                     nota='Remuneración neta mensual del nivel.') for s in ac['subniveles']] + [
                fila('Contratos por honorarios (partida 1210)', ho['contratos'], 'ent', 'oficial', 'DIP', ho['pagina']),
                fila('Lo que suman esos contratos en el año', ho['montoAnual'], '$g', 'oficial', 'DIP', ho['pagina']),
                fila('Promedio mensual por contrato', ho['promedioMensual'], '$', 'derivado', 'DIP', ho['pagina'], op=ho['operacion'] + '.'),
            ], 'nota': ac['nota']},
            {'tit': 'La Cámara de Diputados: su presupuesto', 'filas': [
                fila('Integrantes', 500, 'ent', 'oficial', 'CPEUM', 'art. 52', nota='300 de mayoría relativa y 200 de representación proporcional.'),
                fila('Pagado al ' + corte_av, av26['pagado'], '$g', 'oficial', 'AV2T2026'),
                fila('Avance del año', pct_av, 'pct100', 'derivado', 'AV2T2026',
                     op='%s pagados ÷ %s del modificado × 100 = %s%%. A la mitad del año, el ritmo parejo sería 50%%.' % (
                         pesos(av26['pagado']), pesos(av26['modificado']), format(pct_av, ',.1f'))),
                fila('Aprobado 2025', cp25['original'], '$g', 'oficial', 'CP2025'),
                fila('Ejercido 2025', cp25['ejercido'], '$g', 'oficial', 'CP2025'),
                fila('Ejercido contra aprobado, 2025', dif25, 'pct', 'derivado', 'CP2025',
                     op='(%s − %s) ÷ %s × 100 = %s%%.' % (pesos(cp25['ejercido']), pesos(cp25['original']), pesos(cp25['original']),
                                                         ('+' if dif25 > 0 else '') + format(dif25, ',.1f'))),
            ], 'nota': 'No dividimos el presupuesto entre las 500 curules: ese reparto no es lo que cuesta cada diputado, porque la Cámara también paga personal, edificios y el Canal del Congreso.'},
            {'tit': 'En qué gastó la Cámara en 2025', 'filas': [
                fila(c['concepto'], c['ejercido'], '$g', 'oficial', 'CP2025', 'capítulo ' + c['cap']) for c in caps25]},
            {'tit': 'Su nómina de 2024, partida por partida', 'filas': [
                fila('%s · %s' % (x['partida'], x['concepto']), x['pesos'], '$g', x['estado'], x['fuente'], 'p. %s' % x['pagina'])
                for x in pd['legislativo']['personalDiputados2024']],
             'nota': 'Lo que la Cámara pagó en servicios personales en 2024, según la auditoría de la ASF: dietas, sueldos, honorarios, compensaciones y prestaciones de todo su personal.'},
        ]})

    # ===================== Senaduría =====================
    sr, sc, asn = remu['senado'], cargo['senado'], cargo['asesor_senado']
    sen26 = [u for u in leg['unidades'] if u['id'] == 'senado'][0]
    scp25 = [u for u in pd['ejercicio']['cp2025']['unidades'] if u['ramo'] == '01' and u['ur'] == '200'][0]
    sav26 = [u for u in pd['ejercicio']['avance2026']['unidades'] if u['ramo'] == '01' and u['ur'] == '200'][0]
    scaps25 = pd['ejercicio']['cp2025']['capitulosLegislativo']['200']
    sasf24 = [x for x in pd['legislativo']['ejercicio2024'] if x['institucion'] == 'Senado']
    sres24 = [x for x in pd['legislativo']['resultadosAsf'] if x['institucion'] == 'Senado']
    spct_av = round(sav26['pagado'] / sav26['modificado'] * 100, 1)
    sdif25 = round((scp25['ejercido'] - scp25['original']) / scp25['original'] * 100, 1)
    docs.append({
        'id': 'senado', 'tipo': 'senado', 'ini': 'SEN', 'col': '#8a5a00', 'corte': CARGOS_CORTE,
        'tipoTx': 'Estado de cuenta de la senaduría', 'n': 'Senadora o senador de la República',
        'sub': 'Cámara de Senadores · LXVI Legislatura · cifras de 2024 a 2026',
        'aviso': 'Es el estado de cuenta del cargo, no de una persona: los 128 escaños cobran lo mismo, según el Manual de remuneraciones del Senado.',
        'senales': [
            senal_tope(sr['netoAnual'], True, 'Remuneración total anual neta del Anexo 23.2.2. El propio anexo aclara que corresponde a las percepciones de 2025.',
                       'PEF', sr['pagina'], 'oficial'),
            senal_transp('verde', 'El Manual 2026 publica la dieta neta mensual y el Anexo 23 del PEF, la bruta y la neta anuales.'),
        ],
        'secciones': [
            costo('el Senado', sen26['aprobado'], [c for c in scaps25 if c['cap'] == '1000'][0]['ejercido'], scp25['ejercido'],
                  'CP2025', 'capítulo 1000', 'ejercidos por el Senado en 2025'),
            embudo_fed('senado', [x for x in sasf24 if x['concepto'] == 'Devengado'][0]['pesos'], 'oficial', 'ASF_SEN', 'p. 5',
                       'Lo devengado en 2024 según la auditoría de la ASF; de eso, %s quedaron por pagar al cierre y se pagaron en 2025.' % pesos(
                           [x for x in sasf24 if x['concepto'].startswith('Pendiente de pago')][0]['pesos']),
                       [x for x in sasf24 if x['concepto'].startswith('Universo')][0], [x for x in sasf24 if x['concepto'].startswith('Muestra')][0], sres24),
            {'tit': 'Lo que cobra una senadora o senador', 'filas': [
                fila('Dieta neta mensual 2026', sc['mensual']['max'], '$', sc['mensualEstado'], 'SEN', 'Anexo 1',
                     nota='El Manual la publica en miles (132.9). ' + sc['nota']),
                fila('Remuneración total anual bruta', sr['brutoAnual'], '$', 'oficial', 'PEF', sr['pagina']),
                fila('ISR retenido en el año', sr['isrAnual'], '$', 'oficial', 'PEF', sr['pagina']),
                fila('Remuneración total anual neta', sr['netoAnual'], '$', 'oficial', 'PEF', sr['pagina'], nota=sr['nota']),
                fila('Aguinaldo (bruto)', sr['aguinaldo'], '$', 'oficial', 'PEF', sr['pagina'],
                     nota='El Manual dice 40 días de dieta; esta cifra equivale a unos 60 días.'),
                fila('Por qué el aguinaldo equivale a 60 días y no a 40', None, '$', 'pendiente', None, pid='prest-aguinaldo-sen',
                     nota='$382,207 ÷ ($190,023 de dieta bruta mensual ÷ 30) = 60.3 días. Ningún documento explica la diferencia con el Manual.'),
                fila('Prima del seguro de vida pagada con presupuesto', 96759, '$', 'oficial', 'PEF', sr['pagina'],
                     nota='Seguro de 40 meses de dieta (Manual, Anexo 3).'),
            ]},
            {'tit': 'Sus asesores', 'filas': [
                fila(x['nombre'], x['min'], '$', asn['mensualEstado'], 'SEN', asn['pagina'], v2=x['max'],
                     nota='Percepción mensual neta del nivel.') for x in asn['subniveles']] + [
                fila('Asesor de grupo parlamentario en el año, con el máximo del nivel', asn['anual'], '$', asn['anualEstado'], 'SEN',
                     asn['pagina'], op=asn['anualOperacion'] + '.')], 'nota': asn['nota']},
            {'tit': 'El Senado: su presupuesto', 'filas': [
                fila('Integrantes', 128, 'ent', 'oficial', 'CPEUM', 'art. 56',
                     nota='Dos por estado de mayoría relativa, uno de primera minoría y 32 de representación proporcional.'),
                fila('Pagado al ' + corte_av, sav26['pagado'], '$g', 'oficial', 'AV2T2026'),
                fila('Avance del año', spct_av, 'pct100', 'derivado', 'AV2T2026',
                     op='%s pagados ÷ %s del modificado × 100 = %s%%. A la mitad del año, el ritmo parejo sería 50%%.' % (
                         pesos(sav26['pagado']), pesos(sav26['modificado']), format(spct_av, ',.1f'))),
                fila('Aprobado 2025', scp25['original'], '$g', 'oficial', 'CP2025'),
                fila('Ejercido 2025', scp25['ejercido'], '$g', 'oficial', 'CP2025'),
                fila('Ejercido contra aprobado, 2025', sdif25, 'pct', 'derivado', 'CP2025',
                     op='(%s − %s) ÷ %s × 100 = %s%%.' % (pesos(scp25['ejercido']), pesos(scp25['original']), pesos(scp25['original']),
                                                         ('+' if sdif25 > 0 else '') + format(sdif25, ',.1f'))),
            ], 'nota': 'No dividimos el presupuesto entre los 128 escaños: ese reparto no es lo que cuesta cada senador, porque el Senado también paga personal, edificios y el Canal del Congreso.'},
            {'tit': 'En qué gastó el Senado en 2025', 'filas': [
                fila(c['concepto'], c['ejercido'], '$g', 'oficial', 'CP2025', 'capítulo ' + c['cap']) for c in scaps25]},
            {'tit': 'Lo que gastó en 2024, capítulo por capítulo', 'filas': [
                fila('%s · %s (devengado)' % (x['cap'], x['concepto']), x['devengado'], '$g', x['estado'], x['fuente'], 'p. %s' % x['pagina'])
                for x in pd['legislativo']['senadoCapitulos2024']],
             'nota': 'Según la auditoría de la ASF a la Cámara de Senadores.'},
        ]})

    # ===================== Diputación local (las 32) =====================
    loc = cargo['diputado_local']
    ents = {e['nombre']: e for e in loc['entidades']}
    cnple = {c['entidad']: c for c in pd['legislativo']['congresos2024']}
    asfc = {}
    for x in pd['legislativo']['asfCongresos2024']:
        asfc.setdefault(x['congreso'].replace('Congreso de ', ''), []).append(x)
    faltan = sorted(set(CARGOS_ENTIDADES) ^ set(cnple))
    if faltan:
        raise SystemExit('ERROR: entidades sin abreviatura o sin CNPLE: %s' % ', '.join(faltan))
    for nombre in sorted(CARGOS_ENTIDADES, key=lambda s: s.replace('Á', 'A')):
        ab, en, cn = CARGOS_ENTIDADES[nombre], ents.get(nombre), cnple[nombre]
        pago, senales = [], []
        if en:
            pago.append(fila('Remuneración bruta mensual', en['bruto'], '$', en['brutoEstado'], en['fuente'], en['pagina'],
                             v2=en.get('brutoHasta')))
            pid_neto = 'neto-%s-%s' % (loc['id'], nombre.lower().replace(' ', '-'))
            if en.get('neto') is not None:
                pago.append(fila('Remuneración neta mensual', en['neto'], '$', en['netoEstado'], en['fuente'], en['pagina']))
                anual = round(en['neto'] * 12, 2)
                pago.append(fila('Neta en el año, sin aguinaldo', anual, '$', 'derivado', en['fuente'], en['pagina'],
                                 op='12 × %s. No incluye aguinaldo ni prima vacacional, así que es parcial.' % pesos(en['neto'])))
                senales.append(senal_tope(anual, False, '12 × %s de remuneración neta mensual; sin aguinaldo ni prima vacacional.' % pesos(en['neto']),
                                          en['fuente'], en['pagina']))
                senales.append(senal_transp('verde', 'Su documento de 2026 trae la remuneración bruta y la neta.'))
            else:
                pago.append(fila('Remuneración neta mensual', None, '$', 'pendiente', None,
                                 nota='El documento publica la bruta, no la neta.', pid=pid_neto))
                senales.append({'id': 'tope', 'c': None, 'r': 'tope-sin-neto', 'extra': [tope_f],
                                'x': fila('Remuneración anual neta', None, '$', 'pendiente', None, pid=pid_neto,
                                          nota='Sin la neta no se compara con el tope, que se mide neto contra neto.')})
                senales.append(senal_transp('ambar', 'Su documento de 2026 trae la remuneración bruta, pero no la neta.'))
            pago.append(texto('Cómo se integra', en['concepto'], en['brutoEstado'], en['fuente'], en['pagina']))
        else:
            pago.append(fila('Remuneración mensual 2026', None, '$', 'pendiente', None, pid='poderes-legislativo-0',
                             nota='La plataforma no localizó el documento oficial de 2026 de este congreso.'))
            senales.append({'id': 'tope', 'c': None, 'r': 'tope-sin-doc', 'extra': [tope_f],
                            'x': fila('Remuneración anual neta', None, '$', 'pendiente', None, pid='poderes-legislativo-0')})
            senales.append(senal_transp(None, 'La plataforma no localizó su documento de 2026. Puede estar en la Plataforma Nacional de Transparencia.'))
        ej = round(cn['ejercidoMdp'] * 1e6)
        aud = asfc.get(nombre)
        secs = [{'tit': 'Lo que nos costó el congreso del estado', 'panel': 'costo', 'filas': [
            fila('Lo que ejerció en 2024', ej, '$g', cn['estado'], cn['fuente'], 'p. %s' % cn['pagina'], k='total',
                 nota='Todo el congreso: diputados, personal, edificio y órgano de fiscalización si depende de él.'),
            fila('Cada día de 2024', round(ej / 366), '$', 'derivado', cn['fuente'], 'p. %s' % cn['pagina'], k='dia',
                 op='%s ÷ 366 días (2024 fue bisiesto).' % pesos(ej))],
            'nota': 'Un congreso local no recibe dinero federal directo: lo paga el presupuesto de su estado, que se financia en buena parte con '
                    'participaciones federales (Ramo 28). Por eso la ASF puede revisar la parte que pagó con ellas. No damos el costo por habitante: '
                    'la plataforma aún no integra la población de 2024 del CONAPO, y dividir el gasto de 2024 entre la de 2026 mezclaría años. '
                    + ('' if aud else 'La plataforma solo tiene integradas las auditorías de la ASF a los congresos de Nuevo León y Tlaxcala en la '
                                      'Cuenta Pública 2024; la de este congreso, si la hubo, aún no está integrada.')}]
        if aud:
            k_asf = {'Universo seleccionado': 'universo', 'Muestra auditada': 'muestra', 'Monto por aclarar': 'aclarar',
                     'Recuperaciones; incluye cargas financieras': 'recup'}
            fs = [fila('Ejerció en 2024 (todas sus fuentes)', ej, '$g', cn['estado'], cn['fuente'], 'p. %s' % cn['pagina'], k='recibio')]
            for x in aud:
                fs.append(fila(x['concepto'], x['pesos'], '$g' if x['pesos'] >= 1e6 else '$', x['estado'], x['fuente'], 'p. %s' % x['pagina'],
                               k=k_asf.get(x['concepto'], '')))
                if x['concepto'] == 'Muestra auditada':
                    pr = pct(x['pesos'], ej)
                    fs.append(fila('Parte de lo ejercido que revisó la ASF', pr, 'pct100', 'derivado', x['fuente'], 'p. %s' % x['pagina'],
                                   op='%s de la muestra ÷ %s ejercidos (INEGI) × 100 = %s%%.' % (pesos(x['pesos']), pesos(ej), format(pr, ',.1f'))))
            secs.append({'tit': 'Del dinero que ejerció a lo que falta aclarar: Cuenta Pública 2024', 'panel': 'embudo', 'filas': fs,
                         'nota': 'Auditoría %s de la ASF. Revisó las participaciones federales que pagó este congreso, no todo su gasto. '
                                 'Lo que no aparece aquí, la Matriz no lo reporta para esta auditoría.' % aud[0]['auditoria']})
        secs += [
            {'tit': 'Lo que cobra una diputada o diputado local', 'filas': pago, 'nota': '' if en else '@local'},
            {'tit': 'Sus asesores', 'filas': [fila('Remuneración de asesores y personal de apoyo', None, '$', 'pendiente', None,
                                                   pid='asesores-congresos-locales',
                                                   nota='Cada congreso debe publicarla; la plataforma aún no integra esos tabuladores.')]},
        ]
        docs.append({
            'id': 'dip-loc-' + ab.lower(), 'tipo': 'dip-loc', 'ent': nombre, 'conDoc': bool(en), 'ini': 'DL' + ab,
            'col': '#0b6e4f', 'corte': CARGOS_CORTE,
            'tipoTx': 'Estado de cuenta de la diputación local', 'n': 'Diputada o diputado local de ' + nombre,
            'sub': 'Congreso del estado de %s · cifras de 2024 a 2026' % nombre,
            'aviso': ('Es el estado de cuenta del cargo, no de una persona. Cada congreso paga con conceptos distintos: no se compara renglón a renglón con otro estado.'
                      if en else 'De este congreso aún no tenemos el documento oficial de 2026 con lo que paga: el estado de cuenta muestra lo que sí está documentado y dice qué falta.'),
            'senales': senales, 'secciones': secs})

    # ===================== Suprema Corte, su ponencia y sus asesores =====================
    mi, se_, asr = cargo['ministro'], cargo['secretario_estudio'], cargo['asesor_scjn']
    scjn26 = [u for u in pd['ramos2026']['judicial']['unidades'] if u['id'] == 'scjn'][0]
    ago = pd['judicial']['scjnAgosto']
    c25 = {c['concepto']: c for c in pd['judicial']['scjnCortes'] if c['corte'] == '2025-12-31'}
    recorte = scjn26['proyecto'] - scjn26['aprobado']
    pct_ago = round(ago['ejercido'] / ago['modificado'] * 100, 1)

    def ponencia(c):
        r = [fila(c['cargo'] + ': sueldo neto mensual', c['mensual']['min'], '$', c['mensualEstado'], c['fuente'], c['pagina'], v2=c['mensual']['max']),
             fila('Aguinaldo y prima vacacional netos', c['aguinaldoPrima']['min'], '$', 'oficial', c['fuente'], c['pagina'], v2=c['aguinaldoPrima']['max'])]
        if c.get('asignaciones'):
            r.append(fila('Asignaciones adicionales netas', c['asignaciones']['min'], '$', 'oficial', c['fuente'], c['pagina'], v2=c['asignaciones']['max']))
        r.append(fila('En el año, con el máximo de cada rango', c['anual'], '$', c['anualEstado'], c['fuente'], c['pagina'],
                      op=c['anualOperacion'] + '. Parcial: sin seguros ni aportaciones de seguridad social.'))
        return r
    docs.append({
        'id': 'scjn', 'tipo': 'scjn', 'ini': 'SCJN', 'col': '#5b3a8c', 'corte': CARGOS_CORTE,
        'tipoTx': 'Estado de cuenta de la Suprema Corte', 'n': 'Ministra o ministro de la Suprema Corte',
        'sub': 'Con su ponencia y sus asesores · cifras de 2025 y 2026',
        'aviso': 'Es el estado de cuenta del cargo, no de una persona: las nueve ministras y ministros cobran con el mismo tabulador del Manual de remuneraciones del Poder Judicial.',
        'senales': [
            senal_tope(mi['anual'], False, mi['anualOperacion'] + '.', mi['fuente'], mi['pagina']),
            senal_transp('verde', 'El Manual 2026 publica el sueldo neto tabulado de cada puesto de la Corte.'),
        ],
        'secciones': [
            costo('la Suprema Corte', scjn26['aprobado'], c25['Servicios personales']['devengado'], c25['Total']['devengado'],
                  c25['Servicios personales']['fuente'], 'p. %s' % c25['Servicios personales']['pagina'],
                  'devengados en total por la Corte en 2025'),
            embudo_fed('scjn', round(mdb['scjn']['cp2024']['ejercido'] * 1e6), 'derivado', 'CP2024', '',
                       'Suma de la unidad responsable 100 del Ramo 03 en los datos abiertos de la Cuenta Pública 2024, en millones redondeados a un decimal.'),
            {'tit': 'Lo que cobra una ministra o ministro', 'filas': [
                fila('Sueldo neto mensual del tabulador', mi['mensual']['max'], '$', mi['mensualEstado'], mi['fuente'], 'Anexo B, p. 8'),
                fila('Aguinaldo y prima vacacional netos', mi['aguinaldoPrima']['max'], '$', 'oficial', mi['fuente'], 'Anexo B, p. 9'),
                fila('En el año', mi['anual'], '$', mi['anualEstado'], mi['fuente'], mi['pagina'], op=mi['anualOperacion'] + '.', nota=mi['nota']),
                fila('Integrantes del Pleno', 9, 'ent', 'oficial', 'CPEUM', 'art. 94'),
            ]},
            {'tit': 'Su ponencia: quien proyecta las sentencias', 'filas': ponencia(se_), 'nota': se_['nota']},
            {'tit': 'Sus asesores', 'filas': ponencia(asr) + [
                fila('Cuántas plazas tiene cada ponencia y cuánto cuesta completa', None, '$', 'pendiente', None, pid='poderes-judicial-1',
                     nota='La Corte no publica el costo desglosado por ponencia. Las cifras que circulaban (35 colaboradores, $34.2 millones por ponencia) se retiraron porque no tienen documento.')],
             'nota': asr['nota']},
            {'tit': 'La Suprema Corte: su presupuesto', 'filas': [
                fila('Proyecto 2026', scjn26['proyecto'], '$g', 'oficial', 'PEF', 'Anexo 32, DOF p. 108'),
                fila('Recorte de la Cámara de Diputados', recorte, '$g', 'derivado', 'PEF', 'Anexo 32, DOF p. 108',
                     op='%s del proyecto − %s aprobados.' % (pesos(scjn26['proyecto']), pesos(scjn26['aprobado']))),
                fila('Ejercido al 31 de agosto de 2026', ago['ejercido'], '$g', ago['estado'], ago['fuente'], 'p. %s' % ago['pagina'], nota=ago['nota']),
                fila('Avance del año', pct_ago, 'pct100', 'derivado', ago['fuente'],
                     op='%s ejercidos ÷ %s del modificado × 100 = %s%%. A fines de agosto, el ritmo parejo sería 66.7%%.' % (
                         pesos(ago['ejercido']), pesos(ago['modificado']), format(pct_ago, ',.1f'))),
            ], 'nota': 'El aprobado de 2026 está arriba, en lo que nos cuesta la Corte.'},
            {'tit': 'Lo aprobado para 2026, capítulo por capítulo', 'filas': [
                fila(c['concepto'], c['aprobado'], '$g', c['estado'], c['fuente'], 'p. %s' % c['pagina'])
                for c in pd['judicial']['capitulosPorUR']['100']]},
            {'tit': 'Cómo cerró 2025', 'filas': [
                fila(k + ' (devengado)', c25[k]['devengado'], '$g', c25[k]['estado'], c25[k]['fuente'], 'p. %s' % c25[k]['pagina'])
                for k in c25], 'nota': 'Estado analítico del ejercicio de la propia Corte, enero a diciembre de 2025.'},
        ]})
    usa('CPEUM')
    usa('LGTAIP')
    # Las dos funciones del estado de cuenta (pedido del autor, 12-11-2026):
    # finanzas publicas (todo lo de arriba) y productividad (que hizo con ese
    # dinero). La productividad lee de su modulo; nunca lleva cifras a mano.
    import gestion_judicial as gj
    CARGOS_FUENTES['CNIJF'] = {'corto': gj.CENSO, 'url': gj.URL}
    import asistente_legislativo as al_
    CARGOS_FUENTES['CNPLE_INI'] = {'corto': al_.CNPLE_INI['tx'], 'url': al_.CNPLE_INI['url']}
    cg_loc = al_.congresos_estados(base)
    ab_de = {e['name']: e['abbr'] for e in base['estados']}
    for d in docs:
        if d['tipo'] == 'scjn':
            i, c, donde = gj.FED['scjn']
            g = round(gj.PRES_FED['scjn'] * 1e6)
            fs = [
                fila('Asuntos que le entraron en 2024', i, 'ent', 'oficial', 'CNIJF', donde),
                fila('Asuntos que concluyó en 2024', c, 'ent', 'oficial', 'CNIJF', donde),
                fila('Concluyó de cada 100 que le entraron', round(100.0 * c / i, 1), 'pct100', 'derivado', 'CNIJF', donde,
                     op='%s concluidos ÷ %s que entraron × 100.' % (format(c, ','), format(i, ',')),
                     nota='No es el rezago: lo concluido en un año incluye asuntos que entraron en años anteriores.'),
                fila('Presupuesto que ejerció en 2024', g, '$g', 'oficial', 'CNIJF', 'gráfica 6, p. 13'),
                fila('Dinero por asunto concluido', round(g / c), '$', 'derivado', 'CNIJF', 'gráfica 6, p. 13',
                     op='%s ejercidos ÷ %s asuntos concluidos.' % (pesos(g), format(c, ',')),
                     nota='No es lo que cuesta un juicio: el presupuesto paga todo el órgano, no solo sus sentencias.'),
            ]
            for nom, pl, s1, s2 in gj.DUR_SCJN:
                r = fila('Días para resolver: ' + nom.lower(), None, 'txt', 'oficial', 'CNIJF', 'tabla 13, p. 23',
                         nota='Duración promedio en días naturales. Donde no aparece una Sala o el Pleno, no resolvió asuntos de ese tipo en 2024.')
                r['txt'] = ' · '.join('%s %s' % (et, format(v, ',')) for et, v in (('Pleno', pl), ('1.ª Sala', s1), ('2.ª Sala', s2)) if v)
                fs.append(r)
            d['prod'] = {'filas': fs, 'nota': 'Lo que la Corte recibió y lo que resolvió con ello, del censo del INEGI. Estas cifras no califican a nadie: comparan lo que entró con lo que salió.'}
        elif d['tipo'] == 'dip-loc':
            c = cg_loc[ab_de[d['ent']]]
            d['prod'] = {'filas': [
                fila('Iniciativas que se presentaron', c['ini'], 'ent', 'oficial', 'CNPLE_INI'),
                fila('Dictaminadas en el mismo periodo', c['idic'], 'ent', 'derivado', 'CNPLE_INI',
                     op='Aprobadas o procedentes + en dictamen + desechadas o improcedentes: así las cuenta el INEGI.'),
                fila('De cada 100 presentadas, se dictaminaron', c['idp'], 'pct100', 'oficial', 'CNPLE_INI'),
                fila('Aprobadas o procedentes', c['iapr'], 'ent', 'oficial', 'CNPLE_INI'),
                fila('Seguían en estudio al terminar el periodo', c['iest'], 'ent', 'oficial', 'CNPLE_INI'),
                fila('Gasto del congreso en 2024', round(c['g'] * 1e6), '$g', 'oficial', 'CNPLE_INI',
                     nota='Del mismo censo, p. 11. El gasto es de 2024 y las iniciativas, del primer año de la legislatura actual: no se dividen entre sí.'),
                fila('Sesiones que se celebraron', None, 'ent', 'pendiente', '', pid='productividad-legislativo'),
                fila('Asistencia a las sesiones', None, 'ent', 'pendiente', '', pid='productividad-legislativo')],
                'falta': 'Las sesiones y la asistencia de este congreso: el censo del INEGI las levanta, y la plataforma aún no las integra.',
                'nota': ('Son las iniciativas de los periodos que el congreso reportó del primer año de su legislatura, con el estatus que tenían al terminar el periodo en que se presentaron: '
                         'la que se dictaminó después no cuenta aquí. Más iniciativas no es mejor trabajo, y los periodos de cada congreso no son los mismos.')}
        else:
            loc_ = False
            d['prod'] = {'filas': [
                fila(t, None, 'ent', 'pendiente', '', pid='productividad-legislativo')
                for t in ('Iniciativas que se presentaron', 'Iniciativas que se dictaminaron y se aprobaron',
                          'Sesiones que se celebraron', 'Asistencia a las sesiones')],
                'falta': ('El INEGI publica el trabajo de cada congreso local en su censo de poderes legislativos estatales: el documento existe y la plataforma aún no lo integra.'
                          if loc_ else
                          'Cada Cámara publica su trabajo en su Gaceta Parlamentaria y Gobernación lo reúne en el Sistema de Información Legislativa: el documento existe y la plataforma aún no lo integra.'),
                'nota': 'Mientras no se integre el documento oficial, la productividad no se rellena.'}
    return {'tipos': [{'id': t[0], 'ico': t[1], 'n': t[2], 'sub': t[3]} for t in CARGOS_TIPOS],
            'senales': CARGOS_SENALES, 'notaLocal': loc['nota'], 'docs': docs, 'fuentes': fuentes}


def _rango_txt(a, b):
    return str(a) if a == b else '%d a %d' % (a, b)


def radar():
    import auditorias
    import datetime
    base = auditorias.db()
    fs = base['finanzas_sexenales']
    ps = fs['peso']
    ev = {f['id']: f for f in base['evaluacion_sexenal']['filas']}
    cp = base['cuenta_publica_asf']
    fuentes = {}
    falta = fs['faltantes']['anio']
    prom, mes, ref, (uy, um) = _peso_base(ps)
    ref_mes = '%s de %d' % (MESES[um - 1], uy)

    def usa(k, catalogo):
        if k and k not in fuentes and k in catalogo:
            c = catalogo[k]
            fuentes[k] = {'corto': c.get('corto') or c.get('doc', k)[:90], 'url': c.get('url', '')}
        return k
    for k in ps['fuentes']:
        usa(k, ps['fuentes'])

    def mdp(v):
        return format(round(v, 1), ',.1f')

    def conversiones(datos, anios, fts):
        """La suma del sexenio en pesos de hoy, en dolares y en euros."""
        filas = [(y, datos[str(y)]['mdp']) for y in anios]
        alt = {}
        alt['hoy'] = {'v': round(sum(m * ref / prom(ps['inpc'], y) for y, m in filas), 1), 'est': 'derivado',
                      'f': fts + [ps['inpc']['f']],
                      'op': 'Cada año pasado a pesos de %s: monto × INPC de %s (%s) ÷ INPC promedio de ese año; luego se suman los %d años. %s'
                            % (ref_mes, ref_mes, format(ref, '.3f'), len(filas),
                               ' · '.join('%d: %s × %s ÷ %s' % (y, mdp(m), format(ref, '.3f'), format(prom(ps['inpc'], y), '.3f')) for y, m in filas))}
        alt['usd'] = {'v': round(sum(m / prom(ps['usd'], y) for y, m in filas), 1), 'est': 'derivado',
                      'f': fts + [ps['usd']['f']],
                      'op': 'Cada año entre su tipo de cambio promedio (pesos por dólar), en millones de dólares; luego se suman. %s'
                            % ' · '.join('%d: %s ÷ %s' % (y, mdp(m), format(prom(ps['usd'], y), '.4f')) for y, m in filas)}
        def en_euros(fe):
            return {'v': round(sum(m / prom(ps['eur'], y) for y, m in fe), 1), 'est': 'derivado',
                    'f': fts + [ps['eur']['f']],
                    'op': 'Cada año entre su tipo de cambio promedio (pesos por euro), en millones de euros; luego se suman. %s'
                          % ' · '.join('%d: %s ÷ %s' % (y, mdp(m), format(prom(ps['eur'], y), '.4f')) for y, m in fe)}
        if anios[0] >= ps['eur']['desde']:
            alt['eur'] = en_euros(filas)
        else:
            alt['eur'] = {'na': ps['eur']['antes'], 'et': 'sin euro'}
            # El reloj (pedido del autor, 12-10-2026) corre con los años del
            # sexenio que si tienen cotizacion del euro, si los hay.
            con = [(y, m) for y, m in filas if y >= ps['eur']['desde']]
            if con:
                par = en_euros(con)
                par['ys'] = [con[0][0], con[-1][0]]
                par['just'] = ('En euros, el reloj corre al ritmo de %s, %s del sexenio con cotización del euro en Banxico. %s'
                               % (_rango_txt(con[0][0], con[-1][0]), 'el único año' if len(con) == 1 else 'los años',
                                  ps['eur']['antes']))
                alt['eur']['parcial'] = par
        return alt

    admins, valores, obras = [], {}, {}
    for (aid, nombre, corto, ini, (a0, a1), col, curso) in RADAR_ADMINS:
        todos = list(range(a0, a1 + 1))
        anios = [y for y in todos if str(y) in fs['anual']['ingresos']]
        faltan = [] if curso else [y for y in todos if y not in anios]
        periodo = '%d–%d · %s' % (a0, a1, 'en curso' if curso else 'seis años calendario')
        aviso = ''
        if curso:
            aviso = 'Sexenio en curso: solo %s, el único año cerrado. No se compara como sexenio completo.' % ', '.join(map(str, anios))
        elif faltan:
            aviso = 'Se mide con %d a %d: falta %s, que no está en la serie de Hacienda.' % (anios[0], anios[-1], ', '.join(map(str, faltan)))
        admins.append({'id': aid, 'n': nombre, 'c': corto, 'ini': ini, 'a': [a0, a1], 'col': col, 'curso': curso,
                       'periodo': periodo, 'aviso': aviso, 'ys': [anios[0], anios[-1]] if anios else None})
        v = {}
        rango = '%d a %d' % (anios[0], anios[-1]) if anios and anios[0] != anios[-1] else (str(anios[0]) if anios else '')
        for serie in RADAR_SERIES:
            datos = fs['anual'][serie]
            filas = [datos[str(y)] for y in anios]
            fts = []
            for x in filas:
                for k in x['f']:
                    if k not in fts:
                        fts.append(usa(k, fs['fuentes']))
            prom_pib = round(sum(x['pib'] for x in filas) / len(filas), 1)
            v[serie + '_pib'] = {'v': prom_pib, 'est': 'derivado', 'f': fts,
                                 'op': 'Promedio de %d %s (%s): (%s) ÷ %d.' % (len(filas), 'año' if len(filas) == 1 else 'años', rango,
                                       ' + '.join(str(x['pib']) for x in filas), len(filas)),
                                 'nota': (falta['motivo'] if faltan else ''), 'pid': falta['pid'] if faltan else ''}
            if faltan:
                v[serie + '_mdp'] = {'pend': falta['motivo'] + ' Una suma con cinco años no se compara con las de seis.', 'pid': falta['pid']}
                # La suma no se compara, pero el ritmo si se puede medir con
                # los años que hay: el reloj lo usa (pedido del autor, 12-10-2026).
                v[serie + '_mdp']['parcial'] = {
                    'v': round(sum(x['mdp'] for x in filas), 1), 'est': 'derivado', 'f': fts, 'ys': [anios[0], anios[-1]],
                    'op': 'Suma de %s, los años con dato, en millones de pesos de cada año: %s.' % (rango, ' + '.join(mdp(x['mdp']) for x in filas)),
                    'just': 'El reloj corre al ritmo de %s, los %d años del sexenio con dato, entre los segundos de esos %d años. %s'
                            % (rango, len(anios), len(anios), falta['motivo']),
                    'alt': conversiones(datos, anios, fts)}
                continue
            v[serie + '_mdp'] = {'v': round(sum(x['mdp'] for x in filas), 1), 'est': 'derivado', 'f': fts,
                                 'op': 'Suma de %s, en millones de pesos de cada año: %s.' % (rango, ' + '.join(mdp(x['mdp']) for x in filas)),
                                 'alt': conversiones(datos, anios, fts)}
        # Deuda al recibir y al entregar
        dd = fs['deuda'].get(aid, {})
        for k, m in (('dIni', 'deuda_ini'), ('dFin', 'deuda_fin')):
            x = dd.get(k)
            v[m] = ({'v': x['v'], 'est': 'oficial', 'f': [usa(x['f'], fs['fuentes'])], 'nota': x.get('nota', '')}
                    if x else {'na': dd.get('pend', 'Sin serie comparable para ese año.'), 'et': 'en curso' if curso else 'sin serie comparable'})
        if dd.get('dIni') and dd.get('dFin'):
            v['deuda_cambio'] = {'v': round(dd['dFin']['v'] - dd['dIni']['v'], 1), 'est': 'derivado',
                                 'f': sorted({usa(dd['dIni']['f'], fs['fuentes']), usa(dd['dFin']['f'], fs['fuentes'])}),
                                 'op': 'Deuda al entregar (%.1f%% del PIB) menos deuda al recibir (%.1f%%).' % (dd['dFin']['v'], dd['dIni']['v'])}
        else:
            v['deuda_cambio'] = {'na': dd.get('pend', 'Falta la deuda al recibir o al entregar con la misma serie.'), 'et': 'en curso' if curso else 'sin serie comparable'}
        if dd.get('mIni') and dd.get('mFin') and not curso:
            seg = (datetime.date(a1 + 1, 1, 1) - datetime.date(a0, 1, 1)).days * 86400
            ps_ = round((dd['mFin']['v'] - dd['mIni']['v']) * 1e6 / seg, 0)
            v['deuda_seg'] = {'v': ps_, 'est': 'derivado',
                              'f': sorted({usa(dd['mIni']['f'], fs['fuentes']), usa(dd['mFin']['f'], fs['fuentes'])}),
                              'op': 'Saldo de la deuda (SHRFSP) al entregar, $%s mdp, menos al recibir, $%s mdp, entre los %s segundos de sus seis años.'
                                    % (format(dd['mFin']['v'], ',.1f'), format(dd['mIni']['v'], ',.1f'), format(seg, ','))}
        else:
            v['deuda_seg'] = {'na': 'En curso: se calcula al cerrar el sexenio.' if curso else dd.get('pend', 'Falta el saldo en pesos al recibir o al entregar.'), 'et': 'en curso' if curso else 'sin serie comparable'}
        # ASF
        e = ev.get(aid)
        if e:
            a = e['auditorias']
            v['asf_aud'] = ({'v': a['total'], 'est': 'derivado', 'f': [usa(k, base['evaluacion_sexenal']['fuentes']) for k in a['fuentes']],
                             'op': a.get('operacion', ''), 'nota': a.get('nota', '')} if a.get('total') else
                            ({'na': a['motivo']} if a['estado'] == 'no_aplica' else {'pend': a.get('motivo', ''), 'pid': 'sexenal-auditorias' if a['estado'] == 'pendiente' else ''}))
            r = e['recuperaciones']
            v['asf_rec'] = ({'v': r['mdp'], 'est': 'derivado', 'f': [usa(r['fuente'], base['evaluacion_sexenal']['fuentes'])],
                             'op': r.get('operacion', ''), 'nota': r.get('nota', '')} if r.get('mdp') else
                            ({'na': r['motivo']} if r['estado'] == 'no_aplica' else ({'na': r.get('motivo', ''), 'et': 'cifra conjunta'} if r['estado'] == 'conjunta' else {'pend': r.get('motivo', ''), 'pid': 'sexenal-recuperaciones'})))
            p = e['porAclarar']
            v['asf_acl'] = ({'v': p['mdp'], 'est': 'derivado', 'f': [usa(p['fuente'], base['evaluacion_sexenal']['fuentes'])],
                             'op': p.get('operacion', ''), 'nota': p.get('nota', '')} if p.get('mdp') else
                            ({'na': p['motivo']} if p['estado'] == 'no_aplica' else {'pend': p.get('motivo', ''), 'pid': 'sexenal-porAclarar' if p['estado'] == 'pendiente' else ''}))
        else:
            c25 = cp['cp2025']
            nota = 'Solo la %s entrega de la Cuenta Pública 2025 (corte %s): faltan las otras dos.' % (c25['entrega'], c25['corte'])
            f25 = [usa(c25['fuente'], cp['fuentes'])]
            v['asf_aud'] = {'v': c25['auditorias'], 'est': 'oficial', 'f': f25, 'nota': nota}
            v['asf_rec'] = {'v': round(c25['recuperaciones'] / 1e6, 1), 'est': 'oficial', 'f': f25, 'nota': nota}
            v['asf_acl'] = {'v': round(c25['porAclarar'] / 1e6, 1), 'est': 'oficial', 'f': f25, 'nota': nota}
        valores[aid] = v
        pres = RADAR_OBRAS_PRES[aid]
        obras[aid] = [{'n': o['nombre'], 'v': o.get('inversion_real_mdp'),
                       'est': (o.get('estado_campos') or {}).get('inversion_real_mdp', 'pendiente')}
                      for o in base['simulador_megaobras']['obras'] if pres.split()[0] in o.get('presidente', '') and pres.split()[-1] in o.get('presidente', '')]

    metricas = {}
    for serie, (tit, _) in RADAR_SERIES.items():
        metricas[serie + '_pib'] = {'tit': tit + ' (promedio anual)', 'u': 'pib', 'kpi': 'del PIB al año, en promedio'}
        metricas[serie + '_mdp'] = {'tit': tit + ' (suma del sexenio)', 'u': 'mdp', 'kpi': 'en el sexenio', 'kpi2': 'Suma en pesos de cada año', 'mon': True}
    metricas.update({
        'deuda_ini': {'tit': 'Deuda al recibir', 'u': 'pib', 'kpi': 'del PIB al recibir'},
        'deuda_fin': {'tit': 'Deuda al entregar', 'u': 'pib', 'kpi': 'del PIB al entregar', 'kpi2': 'Al entregar'},
        'deuda_cambio': {'tit': 'Cambio en el sexenio', 'u': 'pp', 'kpi': 'puntos del PIB en el sexenio'},
        'deuda_seg': {'tit': 'Lo que creció por segundo', 'u': 'seg', 'kpi': 'de deuda nueva por segundo',
                      'ojo': 'Pesos de cada año: compara el ritmo, no el poder de compra.'},
        'asf_aud': {'tit': 'Auditorías practicadas', 'u': 'ent', 'kpi': 'auditorías de la ASF'},
        'asf_rec': {'tit': 'Recuperaciones operadas', 'u': 'mdp', 'kpi': 'recuperados', 'kpi2': 'Recuperado',
                    'ojo': 'Pesos de cada año. Las cuentas viejas llevan más años de solventación: comparar con esta cifra favorece a los sexenios antiguos.'},
        'asf_acl': {'tit': 'Monto por aclarar', 'u': 'mdp', 'kpi': 'por aclarar ante la ASF',
                    'ojo': 'Pesos de cada año. No es daño comprobado: es lo que, al corte, no tenía documentación que acreditara el gasto. La ASF lo mide así desde la Cuenta Pública 2019.'},
    })
    metricas['costo_financiero_pib']['kpi2'] = 'Intereses de la deuda'
    # El dinero va primero en cada dimension (pedido del autor, 12-10-2026):
    # la suma en pesos abre la comparativa y el % del PIB queda de contexto.
    dims = [
        {'id': 'ingresos', 'ico': '💰', 'tit': 'Ingresos', 'tono': 'verde', 'kpi': 'ingresos_pib',
         'que': RADAR_SERIES['ingresos'][1], 'metricas': ['ingresos_mdp', 'ingresos_pib']},
        {'id': 'inversion', 'ico': '🏗️', 'tit': 'Inversión', 'tono': 'azul', 'kpi': 'inversion_pib',
         'que': RADAR_SERIES['inversion'][1], 'metricas': ['inversion_mdp', 'inversion_pib']},
        {'id': 'costo', 'ico': '🏛️', 'tit': 'Costo del gobierno', 'tono': 'ambar', 'kpi': 'gasto_pib', 'kpi2': 'costo_financiero_pib',
         'que': RADAR_SERIES['gasto'][1] + ' Y, aparte, lo que se fue solo en intereses.',
         'metricas': ['gasto_mdp', 'costo_financiero_mdp', 'gasto_pib', 'costo_financiero_pib']},
        {'id': 'deuda', 'ico': '📉', 'tit': 'Deuda', 'tono': 'rojo', 'kpi': 'deuda_fin', 'kpi2': 'deuda_cambio',
         'que': 'Cuánta deuda pública recibió cada administración y cuánta entregó, medida contra el tamaño de la economía (saldo histórico de los requerimientos financieros del sector público, SHRFSP).',
         'metricas': ['deuda_fin', 'deuda_ini', 'deuda_cambio', 'deuda_seg']},
        {'id': 'asf', 'ico': '⚖️', 'tit': 'Pendiente ante la ASF', 'tono': 'oro', 'kpi': 'asf_acl', 'kpi2': 'asf_rec',
         'que': 'Lo que la Auditoría Superior de la Federación revisó de las Cuentas Públicas de cada sexenio, lo que se recuperó y lo que quedó por aclarar.',
         'metricas': ['asf_acl', 'asf_aud', 'asf_rec']},
    ]
    metricas['deuda_cambio']['kpi2'] = 'Cambio'
    reloj = [
        {'met': 'deuda_seg', 'porSeg': True, 'tit': '📉 Deuda nueva', 'op': 'Lo que creció el saldo de la deuda en el sexenio, entre sus segundos.'},
        {'met': 'costo_financiero_mdp', 'tit': '💸 Intereses de la deuda', 'op': 'Costo financiero del sexenio (su suma) entre los segundos de sus seis años.'},
        {'met': 'inversion_mdp', 'tit': '🏗️ Inversión física', 'op': 'Inversión física del sexenio (su suma) entre los segundos de sus seis años.'},
        {'met': 'ingresos_mdp', 'tit': '💰 Ingresos', 'op': 'Ingresos presupuestarios del sexenio (su suma) entre los segundos de sus seis años.'},
        {'met': 'gasto_mdp', 'tit': '🏛️ Gasto total', 'op': 'Gasto neto del sexenio (su suma) entre los segundos de sus seis años.'},
    ]
    monedas = [{'id': i, 'et': et, 'lee': lee, 'ojo': RADAR_OJO_MON[i]} for (i, et, lee) in RADAR_MONEDAS]
    monedas[1]['lee'] = 'en pesos de %s: ya sin inflación' % ref_mes
    monedas[1]['ojo'] = RADAR_OJO_MON['hoy'].replace('septiembre de 2026', ref_mes)
    peso = _peso_json(ps)
    peso['admins'] = _peso_admins(ps, RADAR_ADMINS)
    datos = json.dumps({'admins': admins, 'valores': valores, 'metricas': metricas, 'dims': dims, 'obras': obras,
                        'fuentes': fuentes, 'reloj': reloj, 'inicial': 'amlo', 'monedas': monedas, 'peso': peso,
                        'corte': fs['consulta'], 'semaforo': RADAR_SEMAFORO, 'ley17': RADAR_LEY17, 'prod': radar_prod(),
                        'duelo': ['ingresos_pib', 'inversion_pib', 'gasto_pib', 'costo_financiero_pib',
                                  'inversion_mdp:hoy', 'costo_financiero_mdp:hoy', 'deuda_fin', 'deuda_cambio', 'asf_aud', 'asf_rec']},
                       ensure_ascii=False).replace('</', '<\\/')

    tablero = '''<script type="application/json" id="rdDatos">{datos}</script>
        <div class="rd-tablero" id="rdTablero">
          <div class="rd-admins" id="rdAdmins" role="tablist" aria-label="Elige una administración"></div>
          <div class="rd-ficha" id="rdFicha"></div>
          <div class="rd-dim" id="rdDim"></div>
          <noscript><p>El tablero necesita JavaScript.</p></noscript>
        </div>
        <section class="rd-comp-sec" aria-labelledby="rdCompH">
          <h2 class="rd-comp-h" id="rdCompH">📊 Las administraciones, lado a lado</h2>
          <p class="rd-comp-intro">Elige qué comparar: las barras se mueven dentro de la misma gráfica y las cifras se cuentan solas.</p>
          <div id="rdComp"></div>
        </section>'''.format(datos=datos)
    # «El peso en el tiempo» se parte en tres paginas (pedido del autor,
    # 12-10-2026): las monedas y la inflacion, con un simulador que recorre
    # los sexenios año por año y arranca en ceros; el peso en cada sexenio,
    # y la maquina del tiempo. radar-peso.html queda como indice de las tres.
    peso_monedas_html = '''<div class="rd-peso" id="rdPeso">
          <div class="rd-peso-hoy" id="rdPesoHoy"></div>
          <div class="rd-graf" id="rdGraf">
            <div class="rd-mets" role="tablist" aria-label="Qué gráfica ver" id="rdGrafTabs"></div>
            <div class="rd-cuenta rd-sim-cuenta" id="rdSimCuenta" hidden>
              <button type="button" class="rd-cuenta-btn" id="rdSimPlay" aria-pressed="false">▶ Recorrer los sexenios</button>
              <button type="button" class="rd-cuenta-btn rd-cuenta-sec" id="rdSimCero">↺ Reiniciar en ceros</button>
              <span class="rd-cuenta-txt" id="rdSimTxt"></span>
            </div>
            <div class="rd-sim-marca" id="rdSimMarca" aria-live="polite"></div>
            <div class="rd-graf-lienzo" id="rdGrafSvg"></div>
            <label class="rd-sim-reg" id="rdSimReg" hidden><span>Elige un año: <b id="rdSimAnioTxt">—</b></span>
              <input type="range" id="rdSimAnio" step="1"></label>
            <div class="rd-sim-adms" id="rdSimAdms" aria-label="Ir al sexenio de"></div>
            <p class="rd-graf-lee" id="rdGrafLee" aria-live="polite"></p>
            <div class="rd-graf-pie" id="rdGrafPie"></div>
          </div>
          <noscript><p>El simulador necesita JavaScript.</p></noscript>
        </div>'''
    peso_sexenios_html = '''<div class="rd-peso" id="rdPeso">
          <div class="rd-peso-tabla" id="rdPesoTabla"></div>
          <noscript><p>Esta sección necesita JavaScript.</p></noscript>
        </div>'''
    peso_html = '''<div class="rd-peso" id="rdPeso">
          <div class="rd-maq" id="rdMaq">
            <div class="rd-maq-ctl">
              <label>Cantidad<span class="rd-maq-monto">$<input type="number" id="rdMaqMonto" min="0" step="any" value="1000" inputmode="decimal"></span></label>
              <label>Pesos del año<select id="rdMaqAnio"></select></label>
              <label>Proyectar hasta<select id="rdMaqHasta"></select></label>
            </div>
            <div id="rdMaqOut" aria-live="polite"></div>
          </div>
          <noscript><p>La máquina del tiempo necesita JavaScript.</p></noscript>
        </div>'''
    reloj_html = '''<div class="rd-reloj" id="rdReloj">
          <div class="rd-reloj-ctl">
            <label>Administración<select id="rdRelojAdm"></select></label>
            <label>Qué contar<select id="rdRelojMet"></select></label>
            <label>En qué moneda<select id="rdRelojMon"></select></label>
          </div>
          <div class="rd-reloj-pantalla">
            <small>Al ritmo de esa administración, en <span id="rdRelojSeg">0 s</span>:</small>
            <span id="rdRelojCont" aria-live="off">$0</span>
            <div class="rd-reloj-btns"><button type="button" class="sz-btn sz-btn-of" id="rdRelojPlay" aria-pressed="false">▶ Contabilizar</button>
              <button type="button" class="sz-btn" id="rdRelojCero">↺ A ceros</button></div>
          </div>
          <div id="rdRelojOut"></div>
        </div>'''
    # El duelo arranca en ceros (pedido del autor, 12-10-2026): el boton
    # «Empezar duelo» lleva cada cifra y cada barra a su valor; el mismo
    # boton las regresa a cero. Sin JavaScript no hay duelo que mostrar.
    duelo_html = '''<div class="rd-duelo" id="rdDuelo">
          <div class="rd-duelo-ctl"><select id="rdDuelo1" aria-label="Primera administración"></select><span>vs</span>
            <select id="rdDuelo2" aria-label="Segunda administración"></select></div>
          <div class="rd-cuenta rd-duelo-cuenta" id="rdDueloCuenta" hidden>
            <span class="rd-cuenta-txt" id="rdDueloTxt">Las cifras están en cero. Elige dos administraciones y presiona «Empezar duelo».</span>
            <button type="button" class="rd-cuenta-btn" id="rdDueloBtn" aria-pressed="false">▶ Empezar duelo</button>
          </div>
          <div id="rdDueloOut"></div>
        </div>'''
    lectura = '<div class="rd-lectura"><ul>%s</ul></div>' % ''.join(
        '<li>%s</li>' % x for x in [base['evaluacion_sexenal']['convencion']] + fs['advertencias'] + [ps['proyeccion']['aviso']] + base['evaluacion_sexenal']['advertencias'])
    datos_js = '<script type="application/json" id="rdDatos">%s</script>\n        ' % datos

    cargos_js = '<script type="application/json" id="exCargos">%s</script>\n        ' % json.dumps(
        radar_cargos(base), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    # La imagen del encabezado del estado de cuenta (pedido del autor,
    # 10-10-2026): si existe assets/auditor/img/encabezado-estado-de-cuenta.*
    # se pinta en todos los documentos; si no, no se pide nada al servidor.
    banda = next(('assets/auditor/img/encabezado-estado-de-cuenta.' + x for x in ('svg', 'png', 'jpg', 'jpeg', 'webp')
                  if os.path.exists(os.path.join(RAIZ, 'assets', 'auditor', 'img', 'encabezado-estado-de-cuenta.' + x))), '')
    expide_html = '''<div class="ex" id="exApp"%s>
          <div class="ex-ctl">
            <p class="ex-paso"><b>1.</b> ¿De quién?</p>
            <div class="ex-tipos" id="exTipos" role="radiogroup" aria-label="Elige de quién es el estado de cuenta"></div>
            <p class="ex-paso" id="exPaso2"><b>2.</b> <span id="exPaso2Tx">Elige la administración</span></p>
            <div class="rd-admins" id="exAdmins" role="radiogroup" aria-label="Elige una administración"></div>
            <div class="ex-ents" id="exEnts" hidden></div>
            <p class="ex-paso"><b id="exPaso3">3.</b> Revisa su estado de cuenta y descárgalo</p>
            <div class="ex-btns"><button type="button" class="sz-btn sz-btn-of" id="exGenera">🧾 Generar estado de cuenta</button>
              <button type="button" class="sz-btn" id="exPdf" disabled>⬇️ Descargar en PDF</button>
              <button type="button" class="sz-btn" id="exLiga">🔗 Copiar el enlace</button></div>
            <p class="ex-pista">Primero genéralo; luego descárgalo. Al descargar, elige «Guardar como PDF» en la ventana de impresión.</p>
          </div>
          <article class="ex-doc" id="exDoc" aria-live="polite"></article>
          <noscript><p>La herramienta necesita JavaScript.</p></noscript>
        </div>''' % ((' data-cabecera="%s"' % banda) if banda else '')
    # «Verifica un estado de cuenta» se mudo al Modo Inspector (pedido del
    # autor, 10-10-2026): es un modulo de esa herramienta con su propia pagina,
    # que carga los mismos datos y el mismo estado-administracion.js.
    verifica_html = '''<div class="ex ex-solo-ver" id="exApp">
          <section class="ex-verifica" id="exVerifica" aria-labelledby="exVerTit">
            <h3 id="exVerTit">🔏 Verifica un estado de cuenta o una ficha técnica</h3>
            <p>¿Te compartieron uno? Escribe su folio (viene arriba del documento y junto al sello) o su huella digital, y te
              decimos si coincide, cifra por cifra, con los datos vigentes de la plataforma. También sirve para las fichas
              técnicas del <a href="herramienta-inspector-entes.html">Auditor de entes públicos</a> (folios AV-FT-…).</p>
            <form class="ex-ver-f" id="exVerForm"><input type="text" id="exVerIn" placeholder="AV-AMLO-1A2B3C4D" autocomplete="off" spellcheck="false" aria-label="Folio o huella digital">
              <button type="submit" class="sz-btn sz-btn-of">Verificar</button></form>
            <div id="exVerOut" aria-live="polite"></div>
          </section>
          <section class="ex-verifica ex-ver-como" aria-labelledby="exComoTit">
            <h3 id="exComoTit">Cómo funciona</h3>
            <ol>
              <li><b>La huella.</b> Cada estado de cuenta firma sus cifras con una huella digital SHA-256: si cambia una sola cifra, cambia la huella.</li>
              <li><b>El folio.</b> Son las iniciales de quién es el documento y los primeros ocho caracteres de su huella, por ejemplo AV-AMLO-1A2B3C4D. Las fichas técnicas de los entes públicos llevan AV-FT y los ocho caracteres de la suya: su huella se recalcula en la página del Auditor de entes públicos, que tiene los datos de los tres niveles de gobierno, y allá te lleva esta página.</li>
              <li><b>La comprobación.</b> Esta página recalcula, en tu navegador, la huella de los %d estados de cuenta vigentes y busca la tuya.
                Si coincide, el documento no se alteró; si no, o se alteró o se expidió con datos anteriores: expídelo de nuevo en
                <a href="radar-estado-de-cuenta.html">Expide un estado de cuenta</a> y compara.</li>
            </ol>
            <p class="ex-pista">El sello no hace oficial al documento: dice que sus cifras son las que publica Auditavisión, cada una con su fuente.</p>
          </section>
          <noscript><p>La verificación necesita JavaScript.</p></noscript>
        </div>''' % (len(admins) + len(radar_cargos(base)['docs']))

    partes = {
        'tablero': ('Elige una administración y toca cada tarjeta para ver sus cifras: ingresos, inversión, '
                    'costo del gobierno, deuda y lo pendiente ante la Auditoría Superior, desde 1989. Abajo, una gráfica las pone '
                    'lado a lado. Las sumas en pesos se ven en pesos de cada año, en pesos de hoy, en dólares o en euros. '
                    'Cada cifra trae su documento.', tablero),
        'peso': ('Cuánto vale hoy el peso, cuánto valía en cada sexenio frente al dólar y al euro, y hacia dónde lo proyecta '
                 'Hacienda hasta 2032. Con la máquina del tiempo, lleva cualquier cantidad de un año a otro.', [
                    {'id': 'partes', 'titulo': 'Elige por dónde empezar', 'texto': 'Cada tarjeta abre su propia página.',
                     'tarjetas': [(r[0], r[2], r[3], r[1], '', '') for r in RADAR_PESO_PARTES]}]),
        'reloj': ('Elige una administración, qué contar y en qué moneda: el contador corre al ritmo promedio de su sexenio. '
                  'Es una equivalencia, no dinero que se mueva hoy.', datos_js + reloj_html),
        'duelo': ('Dos administraciones, cara a cara, en las mismas medidas. Sin ganador: los números dicen cuánto; el juicio es tuyo.',
                  datos_js + duelo_html),
    }
    paginas = [{
        'archivo': 'radar-hacendario.html', 'menu': 'Radar hacendario', 'menu_archivo': 'descarga-los-datos.html',
        'padre': ('descarga-los-datos.html', 'Datos'),
        'icono': '📡', 'titulo': 'Radar hacendario', 'lema': 'Cada administración, con sus números',
        'entrada': ('Lo que entró, lo que se invirtió, lo que costó el gobierno, la deuda que recibió y entregó, y lo que quedó '
                    'por aclarar ante la Auditoría Superior: administración por administración, desde 1989. Compáralas en pesos de '
                    'cada año, en pesos de hoy, en dólares o en euros; mira cuánto ha valido el peso y hacia dónde lo proyecta Hacienda, '
                    'y pon a correr el reloj de cada sexenio. Cada cifra trae su documento.'),
        # El boton 📖 al final de la entrada abre «Como leer estos numeros»
        # en la ventana lateral (apartados.js, data-cajon).
        'cajon': {'id': 'tplRadarLectura', 'hash': 'lectura', 'titulo_id': 'rdLecturaTit',
                  'boton': 'Cómo leer estos números: qué mide cada cifra y de dónde sale',
                  'html': '<header class="glos-drawer-cab"><span class="glos-drawer-marca"><span aria-hidden="true">📏</span> Cómo leer estos números</span>'
                          '<button type="button" class="glos-drawer-x" aria-label="Cerrar">✕</button></header>'
                          '<div class="glos-drawer-cuerpo"><span class="glos-drawer-cat">Radar hacendario · Punto de referencia</span>'
                          '<h3 id="rdLecturaTit" class="glos-drawer-tit">Cómo leer estos números</h3>'
                          '<section class="glos-drawer-sec"><h4>Antes de comparar sexenios</h4>'
                          '<p>Qué mide cada cifra, de qué serie sale y qué no se puede concluir con ella.</p>%s</section></div>'
                          '<footer class="glos-drawer-pie"><a class="glos-drawer-todo" href="fuentes-oficiales.html" style="text-align:center; text-decoration:none;">📚 Ver las fuentes oficiales ➔</a></footer>'
                          % lectura.replace('class="rd-lectura"', 'class="rd-lectura glos-drawer-lista"')},
        # Las anclas de cuando todo vivia en esta pagina llevan a la suya.
        'hash_a_pagina': dict({r[0]: r[1] for r in RADAR_PARTES}, hoy='numeros-cuanto-dinero-es.html',
                              expide='radar-estado-de-cuenta.html'),
        'pestanas': True,
        'pista': 'Cada parte del radar abre su propia página.',
        # Cada tarjeta lleva una descripcion narrativa breve (pedido del autor,
        # 12-10-2026; antes iban solo con icono y titulo). Sin cifras: lo
        # numerico, con su fuente, se queda en cada pagina.
        'secciones': [{'id': r[0], 'pagina': r[1], 'pestana': (r[2], r[3], RADAR_NARRATIVA[r[0]])} for r in RADAR_PARTES],
    }]
    for (pid, archivo, ico, tit, sub) in RADAR_PARTES:
        entrada, bloque = partes[pid]
        paginas.append({
            'archivo': archivo, 'menu': tit, 'menu_archivo': 'descarga-los-datos.html',
            'padre': ('descarga-los-datos.html', 'Datos'), 'padre2': ('radar-hacendario.html', 'Radar hacendario'),
            'icono': ico, 'titulo': tit, 'lema': 'Radar hacendario', 'entrada': entrada,
            'estilos': ['radar.css'], 'scripts': ['radar.js'], 'pie_extra': radar_nav(archivo),
            'secciones': bloque if isinstance(bloque, list) else
                         [{'id': pid, 'titulo': tit, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
        })
    # Las tres partes de «El peso en el tiempo» (pedido del autor, 12-10-2026).
    peso_bloques = {'monedas': peso_monedas_html, 'sexenios': peso_sexenios_html, 'maquina': peso_html}
    for (ico, archivo, tit, sub, entrada, pid) in RADAR_PESO_PARTES:
        paginas.append({
            'archivo': archivo, 'menu': tit, 'menu_archivo': 'descarga-los-datos.html',
            'padre': ('descarga-los-datos.html', 'Datos'), 'padre2': ('radar-hacendario.html', 'Radar hacendario'),
            'padre3': ('radar-peso.html', 'El peso en el tiempo'),
            'icono': ico, 'titulo': tit, 'lema': 'Radar hacendario', 'entrada': entrada,
            'estilos': ['radar.css'], 'scripts': ['radar.js'], 'pie_extra': radar_nav('radar-peso.html'),
            'secciones': [{'id': pid, 'titulo': tit, 'texto': '', 'sin_cab': True, 'tarjetas': [],
                           'bloque': datos_js + peso_bloques[pid]}],
        })
    # «Expide un estado de cuenta», en su propia pagina (pedido del autor, 10-10-2026).
    paginas.append({
        'archivo': 'radar-estado-de-cuenta.html', 'menu': 'Estado de cuenta administrativo', **HERR_SITIO,
        # Del 12-10-2026 al 22-10-2026 fue la cuarta tarjeta de Datos; desde
        # entonces (pedido del autor) es la quinta aplicacion de la
        # Calculadora Civica, con sus migas y su pie (nav_de_pagina).
        'padre3': ('herramienta-calculadora.html', 'Calculadora Cívica'),
        'icono': '🏛️', 'titulo': 'Estado de cuenta administrativo', 'lema': 'Calculadora Cívica · aplicación 5 de 5',
        'sin_icono_lema': True, 'icono_cab': '🏛️', 'fondo': HERR_IMG['calculadora'], 'rubro': 'calculadora',
        'entrada': EXPIDE_TEXTO + ' Cualquiera puede comprobar que no se alteró.',
        'estilos': ['radar.css', 'estado-administracion.css'], 'scripts': ['radar.js', 'estado-administracion.js'],
        'secciones': [{'id': 'expide', 'titulo': 'Expide un estado de cuenta', 'texto': '', 'sin_cab': True, 'tarjetas': [],
                       'bloque': datos_js + cargos_js + expide_html + __import__('evolucion_patrimonial').puertas()}],
    })
    h = next(x for x in HERRAMIENTAS if x[1] == 'inspector')
    i = [t[0] for t in h[7]].index('inspverifica')
    ver = herramienta_modulo(h, HERRAMIENTAS.index(h) + 1, i)
    assert ver['archivo'] == VERIFICA_PAGINA
    ver['estilos'] = ['estado-administracion.css']
    ver['scripts'] = ['estado-administracion.js']
    ver['secciones'][0]['bloque'] = datos_js + cargos_js + verifica_html
    paginas.append(ver)
    return paginas


# Glosario general en su propia pagina (decision del autor, 09-10-2026):
# lo pinta assets/auditor/js/glosario.js con los terminos de la base, sin
# cargar la portada en un marco. Los enlaces a un termino llevan a
# glosario.html#<glosario_ancla(termino)>.
GLOSARIO = {
    'archivo': 'glosario.html',
    'menu': 'Diccionario',
    'menu_archivo': 'aprende.html',
    'padre': ('aprende.html', 'Aprende'),
    'padre2': ('diccionario.html', BIB_NOMBRE),
    'icono': '📖',
    'titulo': 'Diccionario',
    'lema': 'Glosario de términos hacendarios, en lenguaje llano',
    'entrada': ('Los términos del presupuesto, la deuda, la fiscalización y los Poderes, explicados para quien no es especialista. '
                'Cada uno trae su fundamento: el artículo, la ley o el documento oficial que lo define. Busca una palabra o elige una categoría.'),
    'scripts': ['audit-database.js', 'glosario.js'],
    'pie_extra': bib_nav('glosario.html'),
    'secciones': [{
        'id': 'terminos', 'titulo': 'Los términos', 'texto': '', 'sin_cab': True, 'tarjetas': [],
        'bloque': ('<div class="gl" id="glosarioPagina">\n'
                   '          <p class="gl-carga" role="status">⏳ Cargando los términos…</p>\n'
                   '          <noscript><p>El glosario necesita JavaScript.</p></noscript>\n'
                   '        </div>'),
    }],
}



def pagina_biblioteca(archivo, titulo, lema, entrada, raiz, carga, scripts=('audit-database.js', 'biblioteca.js'), bloque=None):
    b = [x for x in BIBLIOTECA if x[0] == archivo][0]
    migas = {'menu_archivo': 'aprende.html', 'padre': ('aprende.html', 'Aprende'),
             'padre2': ('diccionario.html', BIB_NOMBRE), 'pie_extra': bib_nav(archivo)}
    return dict(migas, **{
        'archivo': archivo, 'menu': b[2],
        'icono': b[1], 'titulo': titulo, 'lema': lema, 'entrada': entrada,
        'scripts': list(scripts),
        'secciones': [{
            'id': 'contenido-' + archivo[:-5], 'titulo': titulo, 'texto': '', 'sin_cab': True, 'tarjetas': [],
            'bloque': bloque or ('<div class="bib" id="%s">\n'
                                 '          <p class="gl-carga" role="status">⏳ %s</p>\n'
                                 '          <noscript><p>Esta página necesita JavaScript.</p></noscript>\n'
                                 '        </div>' % (raiz, carga)),
        }],
    })


PAGINAS_BIBLIOTECA = [
    pagina_biblioteca(
        'preguntas-frecuentes.html', 'Preguntas frecuentes', 'Respuestas directas, con su fuente',
        'Cómo funciona el dinero público, qué revisa la Auditoría Superior y cómo auditar por tu cuenta. Cada respuesta trae '
        'el documento que la sostiene y cada cifra su etiqueta: oficial, derivado o pendiente. Busca una palabra o elige un tema.',
        'bibPreguntas', 'Cargando las preguntas…'),
    pagina_biblioteca(
        'marco-legal.html', 'Marco legal hacendario', 'Las reglas del dinero público, con su texto vigente',
        'Los preceptos que rigen cómo se planea, se cobra, se aprueba, se gasta y se revisa el dinero público. El texto de cada '
        'uno se cotejó palabra por palabra con la versión vigente que publica la Cámara de Diputados o el DOF. Cuál ley rige en cada nivel de gobierno, '
        'quién la aprueba y dónde se publica está en <a href="marco-legal-tres-niveles.html">Las leyes del dinero en los tres niveles</a>.',
        'bibMarco', 'Cargando los preceptos…'),
    pagina_biblioteca(
        'fuentes-oficiales.html', 'Referencias', 'Compendio de fuentes oficiales: cada documento que sostiene una cifra',
        'Las fichas numeradas que citan las cifras de la plataforma, con su liga al documento. Si llegaste desde una nota '
        'como [11], la ficha aparece iluminada.',
        'bibFuentes', 'Cargando el catálogo…'),
    # El Pase del Auditor Civico se retiro el 24-10-2026 (decision del
    # autor): pase-del-auditor.html redirige a Donaciones (REDIRECCIONES).
]

# Ronda 39: el Marco legal suma el bloque «Reforma 2027», con los artículos ya cotejados de docs/fiscal-2027/reforma-2027.json (fiscal_temas.marco()).
[x for x in PAGINAS_BIBLIOTECA if x['archivo'] == 'marco-legal.html'][0]['secciones'].append({
    'id': 'reforma-2027', 'titulo': 'Reforma 2027 (rige desde el 1 de enero de 2027)', 'texto': '', 'tarjetas': [], 'bloque': __import__('fiscal_temas').marco()})
[x for x in PAGINAS_BIBLIOTECA if x['archivo'] == 'marco-legal.html'][0].setdefault('estilos', []).append('asistente.css')

GUIA = '''<section class="apartado-guia" aria-labelledby="guiaTitulo">
        <h2 class="apartado-guia-titulo" id="guiaTitulo">Cómo se usa</h2>
        <ol class="apartado-pasos">
          <li><span class="apartado-paso-num" aria-hidden="true">1</span><span><b>Elige una herramienta y pulsa «Comenzar».</b> Cada color es un tema: las obras, tus impuestos, lo que revisó la Auditoría y el ambiente. Cada una abre su propia página y te cuenta qué trae.</span></li>
          <li><span class="apartado-paso-num" aria-hidden="true">2</span><span><b>Elige un módulo.</b> Cada herramienta se recorre en módulos numerados y cada uno abre su propia página; adentro hay juegos y cuentas para descubrir las cifras tú mismo.</span></li>
          <li><span class="apartado-paso-num" aria-hidden="true">3</span><span><b>Mira la etiqueta de cada cifra.</b> <span class="est-chip est-oficial">oficial</span> viene de un documento del gobierno; <span class="est-chip est-derivado">auditada</span> lo calculamos con datos oficiales y te decimos cómo; <span class="est-chip est-pendiente">pendiente</span> la dependencia responsable no lo ha transparentado en un documento oficial, y te decimos cuál.</span></li>
        </ol>
      </section>'''


def esc_attr(s):
    return html.escape(s, quote=True)


# Ronda 26D (va aquí porque agora_red() usa esc_attr): Comunidad lleva el mismo bloque que agora.html.
[x for x in APARTADOS if x['archivo'] == 'participa.html'][0].update({
    'estilos': ['servicios.css', 'agora.css'], 'scripts': ['agora.js'], 'antes': AGORA_AVISO,
    'cab_bloque': agora_banner(), **AGORA_CAB,
    'secciones': [{'id': 'agora-red', 'titulo': 'Ágora cívica', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': agora_red()}],
})


# Ronda 26B (26-11-2026, decisión del autor): la carcasa unificada. Toda página lleva la barra lateral del Auditor
# (auditor_bento.lado) en lugar de la barra superior vieja; solo el dictamen la conserva, para no tocar su diseño.
SIN_LADO = ('herramienta-inspector-dictamen.html',)
CARCASA = ('<!--carcasa-->', '<!--/carcasa-->')


def destino_lado(actual, archivo):
    """(destino de la barra lateral que se marca, nombre de su pestaña), por las marcas de MENU, como marcaba la barra
    superior vieja; las páginas de la Biblioteca del Erario marcan «Biblioteca» (son de Comunidad)."""
    import traslado
    for arch, nombre, marcan in MENU:
        if actual in marcan:
            if arch == 'participa.html' and re.match(traslado.BIBLIOTECA, archivo.split('#')[0].split('?')[0]):
                return 'diccionario.html', nombre
            return arch, nombre
    return '', ''


def cabecera(actual, sello, archivo=None):
    if archivo and archivo not in SIN_LADO:
        import auditor_bento
        dest, pest = destino_lado(actual, archivo)
        return '  %s\n  %s\n  %s\n%s' % (CARCASA[0], auditor_bento.lado(dest, len(SERVICIOS), pestana=pest), CARCASA[1], puerta())
    items = []
    for archivo, nombre, marcan in MENU:
        cur = ' aria-current="page"' if actual in marcan else ''
        items.append('      <div class="nav-menu-item"><a class="mega-menu-trigger" href="%s"%s>%s</a></div>'
                     % (archivo, cur, nombre))
    # Cuarta pestaña, solo en pantalla angosta (pedido del autor, 23-10-2026):
    # sustituye al recuadro que cerraba el menú plegado.
    items.append('      <div class="nav-menu-item nav-menu-cuentanos"><a class="mega-menu-trigger nav-cuentanos" '
                 'href="comunidad.html" data-puerta>📢 Cuéntanos lo que viste</a></div>')
    return '''  <nav class="site-top-nav" aria-label="Navegación principal">
    <div class="nav-brand-group">
      <button type="button" class="brand-logo-btn" id="apartadoPresentacion" title="Quiénes somos: qué es Auditavisión" aria-label="Quiénes somos: abrir la presentación de Auditavisión"><img src="assets/auditor/img/logo-auditavision.svg" alt="" width="72" height="56"></button>
      <a class="nav-brand-text" href="index.html" title="Ir a la página principal">
        <span class="nav-brand-title">Auditavisión</span>
        <span class="nav-brand-sub">El gasto público, a la vista</span>
      </a>
    </div>

    <button type="button" class="nav-hamburguesa" id="navHamburguesa" aria-expanded="false" aria-controls="navIndiceMovil" aria-label="Abrir el menú">
      <span class="nav-hamb-rayas" aria-hidden="true"><span></span><span></span><span></span></span>
      <span class="nav-hamb-txt">Menú</span>
    </button>

    <div class="nav-indice" id="navIndiceMovil">
    <div class="nav-center-links">
%s
    </div>

    <div class="nav-right-container">
      <div class="nav-right-actions">
        <a class="nav-action-btn nav-feedback-btn" href="comunidad.html" data-puerta title="Cuéntanos lo que viste: algo raro con el dinero público, un dato mal, un tema para investigar, compartir y fe de erratas">
          <span>📢</span>
          <span>Cuéntanos lo que viste</span>
        </a>
        <button type="button" class="nav-action-btn nav-share-btn" id="apartadoCompartir" title="Compartir esta página o copiar su enlace">
          <span>🔗</span>
          <span>Compartir</span>
        </button>
        <a href="diccionario.html" class="nav-action-btn nav-creator-badge" title="Creado por Inspector Meteoro · Biblioteca del Erario Público">
          <span>🪐</span>
          <span>Inspector Meteoro</span>
        </a>
      </div>
    </div>
    </div>
  </nav>
%s''' % ('\n'.join(items), puerta())


def tarjeta(t, modulo=False, auto=False):
    icono, nombre, desc, destino, fuente, rubro = t[:6]
    dato = t[6] if len(t) > 6 else None
    externo = destino.startswith('http')
    clase = 'apartado-tarjeta' + (' apartado-tarjeta-modulo' if modulo else '') + (' rubro-' + rubro if rubro else '')
    extra = ' target="_blank" rel="noopener noreferrer"' if externo else ''
    if modulo and rubro in HERR_IMG:
        clase += ' herr-foto'
    if auto:
        extra += ' data-auto="1"'
    titulo = ' title="%s"' % esc_attr(fuente) if fuente else ''
    accion = ('Abrir en su sitio oficial ↗' if externo else
              'Comenzar ➔' if modulo or 'moduloProemio' in destino else
              'Ver aquí ▾' if auto else 'Abrir ➔')
    partes = ['        <a class="%s" href="%s"%s%s>' % (clase, destino, extra, titulo),
              '          <span class="apartado-tarjeta-nombre">%s</span>' % nombre]
    # Las tarjetas con foto de las herramientas ya no llevan icono: vive en
    # el encabezado de su pagina (pedido del autor, 11-10-2026).
    if not (modulo and rubro in HERR_ICONO_CAB):
        partes.insert(1, '          <span class="apartado-tarjeta-icono" aria-hidden="true">%s</span>' % icono)
    if desc:
        partes.append('          <span class="apartado-tarjeta-desc">%s</span>' % desc)
    if dato:
        partes.append('          <span class="apartado-tarjeta-dato"><strong>%s</strong><span>%s</span></span>' % dato)
    partes.append('          <span class="apartado-tarjeta-accion">%s</span>' % accion)
    partes.append('        </a>')
    return '\n'.join(partes)


# Numeros (reestructura del 10-10-2026, pedido del autor): «El peso de
# 2026» arriba de los seis pasos y, en el paso 3, los tres presupuestos.
# Todas las cifras salen de window.AUDIT_DB (panoramaErario): la Ley de
# Ingresos renglon por renglon y la clasificacion funcional del gasto
# programable de los Criterios 2027 (cuadro de la p. 39). La lectura en
# tres presupuestos agrupa esas finalidades oficiales: es derivada y dice
# su operacion.
NUM_GRUPOS_ING = [
    # (grupo de la base, id, icono, nombre, que es)
    ('Impuestos', 'impuestos', '🧾', 'Impuestos',
     'ISR, IVA, IEPS, comercio exterior y los demás impuestos federales. Contribuir es una obligación del artículo 31, fracción IV de la Constitución.'),
    ('Otras contribuciones', 'contribuciones', '🏥', 'Cuotas y derechos',
     'Las cuotas de seguridad social, los derechos por usar bienes de la Nación o recibir un servicio público y las contribuciones de mejoras.'),
    ('No tributarios', 'propios', '🏭', 'Ventas y otros ingresos',
     'Lo que venden IMSS, ISSSTE, Pemex y CFE, las transferencias del Fondo Mexicano del Petróleo, productos y aprovechamientos.'),
    ('Financiamiento', 'deuda', '🏦', 'Deuda',
     'Lo que se pide prestado. La Ley de Ingresos lo cuenta como ingreso: por eso el presupuesto siempre «cuadra».'),
]


def _mdp(v, d=1):
    return '$' + format(v, ',.%df' % d) + ' mdp'


def _bill(v):
    return '$%.2f billones' % (v / 1e6)


def numeros_datos(base):
    """Datos de «El peso de 2026» y de los tres presupuestos."""
    p = base['panoramaErario']
    total = p['totalPEF']
    refs = {r['id']: r for r in base['referencias_legales']}
    eg = {r['id']: r for r in p['egresos']}

    def fuente(rid):
        r = refs[rid]
        return {'n': r['num'], 'url': 'fuentes-oficiales.html#' + rid, 't': re.sub('<[^>]+>', '', r['cita_apa'])[:160]}

    entra = []
    for grupo, gid, ico, nom, que in NUM_GRUPOS_ING:
        filas = [r for r in p['ingresos'] if r['grupo'] == grupo]
        entra.append({
            'id': gid, 'ico': ico, 'nom': nom, 'que': que, 'v': round(sum(r['montoMdp'] for r in filas), 1),
            'est': 'oficial' if len(filas) == 1 else 'derivado',
            'op': '' if len(filas) == 1 else 'Suma de %d renglones del artículo 1o. de la Ley de Ingresos 2026.' % len(filas),
            'filas': [{'n': r['nombre'], 'v': r['montoMdp'], 'g': glosario_ancla(r['glos']) if r.get('glos') else ''} for r in filas],
            'f': [fuente('ref-lif2026')], 'paso': 'origen', 'pnum': 1,
        })
    estado = eg['egr-gobierno']['montoMdp'] + eg['egr-poderes']['montoMdp']
    noprog = [eg['egr-costofin'], eg['egr-participaciones'], eg['egr-adefas']]
    sale = [
        {'id': 'social', 'ico': '🫂', 'nom': 'Presupuesto social', 'v': eg['egr-social']['montoMdp'], 'est': 'oficial',
         'que': 'Lo que se invierte en las personas: educación, salud pública, seguridad social, vivienda y esparcimiento.',
         'op': 'Finalidad «Desarrollo social» del gasto programable, tal como la publica la fuente.',
         'filas': [{'n': 'Protección social', 'pib': 6.2}, {'n': 'Educación', 'pib': 2.9}, {'n': 'Salud', 'pib': 2.5},
                   {'n': 'Vivienda y servicios a la comunidad', 'pib': 1.1}, {'n': 'Protección ambiental', 'pib': 0.0}],
         'f': [fuente('ref-cgpe2027')], 'g': glosario_ancla('Gasto Programable vs No Programable'), 'paso': 'gasta', 'pnum': 3},
        {'id': 'nacional', 'ico': '🏗️', 'nom': 'Presupuesto nacional', 'v': eg['egr-economico']['montoMdp'], 'est': 'oficial',
         'que': 'Lo que mueve al país: energía eléctrica, combustibles, carreteras, ferrocarriles, campo, ciencia y las empresas públicas.',
         'op': 'Finalidad «Desarrollo económico» del gasto programable, tal como la publica la fuente. Pemex y CFE reciben $1,071,929.6 mdp en el Anexo 1 del PEF 2026.',
         'filas': [{'n': 'Combustibles y energía', 'pib': 3.3}, {'n': 'Comunicaciones y transportes', 'pib': 0.6},
                   {'n': 'Agropecuaria, silvicultura, pesca y caza', 'pib': 0.2}, {'n': 'Asuntos económicos y laborales', 'pib': 0.2},
                   {'n': 'Ciencia, tecnología e innovación', 'pib': 0.2}],
         'f': [fuente('ref-cgpe2027'), fuente('ref-pef2026')], 'g': glosario_ancla('Rectoría Económica del Estado'), 'paso': 'gasta', 'pnum': 3},
        {'id': 'estado', 'ico': '🏛️', 'nom': 'Presupuesto del Estado', 'v': round(estado, 1), 'est': 'derivado',
         'que': 'Lo que el poder público necesita para funcionar: gobierno, justicia, seguridad, relaciones exteriores, el Congreso, los tribunales y los órganos autónomos.',
         'op': 'Finalidad «Gobierno» ($%s mdp) más poderes, órganos autónomos, INEGI y Tribunal Federal de Justicia Administrativa ($%s mdp).'
               % (format(eg['egr-gobierno']['montoMdp'], ',.1f'), format(eg['egr-poderes']['montoMdp'], ',.1f')),
         'filas': [{'n': 'Gobierno: Administración Pública Federal', 'v': eg['egr-gobierno']['montoMdp']},
                   {'n': 'Poderes, órganos autónomos, INEGI y TFJA', 'v': eg['egr-poderes']['montoMdp']}],
         'f': [fuente('ref-cgpe2027')], 'g': glosario_ancla('Hacienda Pública'), 'paso': 'decide', 'pnum': 2},
        {'id': 'fondos', 'ico': '🛟', 'nom': 'Fondos de estabilización', 'v': eg['egr-fondos']['montoMdp'], 'est': 'oficial',
         'que': 'La aportación del año a los fondos que deben amortiguar una caída de los ingresos.',
         'op': 'Renglón de la clasificación funcional, tal como lo publica la fuente.', 'filas': [],
         'f': [fuente('ref-cgpe2027')], 'g': glosario_ancla('Fondo Mexicano del Petróleo (FMP)'), 'paso': 'gasta', 'pnum': 3},
        {'id': 'comprometido', 'ico': '🔒', 'nom': 'Ya comprometido', 'v': round(sum(r['montoMdp'] for r in noprog), 1), 'est': 'derivado',
         'que': 'El gasto no programable: no compra bienes ni servicios. Paga intereses, entrega a estados y municipios lo que les toca y salda las cuentas del año anterior.',
         'op': 'Costo financiero + participaciones (Ramo 28) + ADEFAS (Ramo 30).',
         'filas': [{'n': r['nombre'], 'v': r['montoMdp'], 'g': glosario_ancla(r['glos'])} for r in noprog],
         'f': [fuente('ref-pef2026')], 'g': glosario_ancla('Gasto Programable vs No Programable'), 'paso': 'deuda', 'pnum': 5},
    ]
    suma = round(sum(x['v'] for x in sale), 1)
    return {'total': total, 'entra': entra, 'sale': sale, 'redondeo': round(total - suma, 1),
            'fTotal': [fuente('ref-lif2026'), fuente('ref-pef2026')]}


def numeros_peso(d):
    """«El peso de 2026»: el bloque que numeros.js vuelve interactivo."""
    def barra(lado, filas):
        return ''.join('<button type="button" class="np-seg np-%s" data-lado="%s" data-id="%s" style="flex-grow:%s" '
                       'aria-pressed="false"><span class="np-seg-tx"><b>%s</b> <span class="np-seg-v">%s</span></span></button>'
                       % (x['id'], lado, x['id'], '%.4f' % (x['v'] / d['total'] * 100), x['nom'], _bill(x['v'])) for x in filas)
    def leyenda(lado, filas):
        return '<div class="np-ley">%s</div>' % ''.join(
            '<button type="button" class="np-ley-b" data-lado="%s" data-id="%s" aria-pressed="false">'
            '<span class="np-ley-p np-%s" aria-hidden="true"></span>%s</button>' % (lado, x['id'], x['id'], x['nom']) for x in filas)
    return '''<section class="np" id="numPeso" aria-labelledby="npTit">
        <div class="np-cab">
          <h2 class="np-tit" id="npTit">El peso de 2026: de dónde viene y a dónde va</h2>
          <p class="np-txt">Todo el dinero federal del año, <b>%s</b>, cabe en estas dos barras. Arriba, lo que entra según la %s; abajo, lo que sale según el %s. Toca cualquier tramo.</p>
          <div class="np-modo" role="radiogroup" aria-label="Cómo ver las cifras">
            <button type="button" role="radio" aria-checked="true" data-modo="pesos">En pesos</button>
            <button type="button" role="radio" aria-checked="false" data-modo="cien">Por cada $100</button>
          </div>
        </div>
        <div class="np-fila"><span class="np-lado">⬇️ Entra</span><div class="np-barra" role="group" aria-label="Lo que entra">%s</div></div>
        %s
        <div class="np-fila"><span class="np-lado">⬆️ Sale</span><div class="np-barra" role="group" aria-label="Lo que sale">%s</div></div>
        %s
        <div class="np-det" id="npDet" aria-live="polite"></div>
        <p class="np-pie">Cifras en millones de pesos (mdp). La Ley de Ingresos y el Presupuesto de Egresos suman lo mismo por construcción: la deuda se cuenta como ingreso. %s %s</p>
        <script type="application/json" id="npDatos">%s</script>
        <noscript><p>Sin JavaScript se ven las dos barras; el detalle de cada tramo necesita JavaScript.</p></noscript>
      </section>''' % (
        _mdp(d['total']), glos('LIF (Ley de Ingresos de la Federación)', 'Ley de Ingresos'),
        glos('PEF (Presupuesto de Egresos de la Federación)', 'Presupuesto de Egresos'),
        barra('entra', d['entra']), leyenda('entra', d['entra']), barra('sale', d['sale']), leyenda('sale', d['sale']),
        nota_ref('ref-lif2026', 10, 'Ley de Ingresos de la Federación 2026'), nota_ref('ref-pef2026', 11, 'Presupuesto de Egresos de la Federación 2026'),
        json.dumps(d, ensure_ascii=False).replace('</', '<\\/'))


def numeros_tres(d):
    """Paso 3: los tres presupuestos, con su cifra oficial o derivada."""
    tot = d['total']
    s = {x['id']: x for x in d['sale']}
    def tarjeta(x):
        filas = ''.join('<li><span>%s</span><b>%s</b></li>' % (
            f['n'], ('%.1f pts. del PIB' % f['pib']) if 'pib' in f else _mdp(f['v'])) for f in x['filas'])
        return ('<article class="np3-c np3-%s"><span class="np3-ico" aria-hidden="true">%s</span><h3>%s</h3>'
                '<p class="np3-cifra"><b>%s</b> <span class="est-chip est-%s">%s</span></p>'
                '<p class="np3-cien">De cada $100: <b>$%.2f</b></p>'
                '<p class="np3-que">%s</p><ul class="np3-filas">%s</ul><p class="np3-op">%s %s</p></article>'
                % (x['id'], x['ico'], x['nom'], _mdp(x['v']), x['est'], 'auditada' if x['est'] == 'derivado' else x['est'], x['v'] / tot * 100,
                   x['que'], filas, x['op'], ' '.join(nota_ref(f['url'].split('#')[1], f['n'], f['t']) for f in x['f'])))
    return '''<div class="np3">
          <p class="np3-intro">La doctrina del derecho económico lee el presupuesto en tres renglones %s. Hacienda no los publica con esos nombres, pero sí su <b>clasificación funcional</b>: cada uno corresponde a una de sus finalidades. Aquí se juntan, con la operación a la vista.</p>
          <div class="np3-rej">%s</div>
          <div class="np3-ojo"><b>👁️ Ojo con la frontera.</b> Las dos lecturas no coinciden en todo: el agua potable y la urbanización, que la doctrina pone en el presupuesto nacional, en la clasificación oficial entran en «vivienda y servicios a la comunidad», dentro del desarrollo social. Así lo ordena el Clasificador Funcional del Gasto del CONAC, que se emite con base en la %s. Y las empresas públicas cuentan por su gasto: combustibles y energía, donde están Pemex y CFE, pesan tres cuartas partes del presupuesto nacional. Los puntos del PIB son los que publican los Criterios 2027 para 2026.</div>
          <div class="np3-fuera"><span class="np3-ico" aria-hidden="true">%s</span><div><h3>%s: %s <span class="est-chip est-%s">%s</span></h3>
            <p>%s De cada $100, <b>$%.2f</b>. %s</p>
            <ul class="np3-filas">%s</ul></div></div>
          <p class="np3-op">Además, %s (%s de cada $100) van a los %s. Las cinco partes suman %s; los %s que faltan para %s son redondeo de la fuente, que publica la clasificación funcional en miles de millones.</p>
        </div>''' % (
        nota_ref('ref-gomez-granillo-1995', 119, 'Gómez Granillo y Gutiérrez Rosas (1995)'),
        ''.join(tarjeta(s[k]) for k in ('estado', 'nacional', 'social')),
        'Ley General de Contabilidad Gubernamental ' + nota_ref('ref-lgcg', 12, 'Ley General de Contabilidad Gubernamental'),
        s['comprometido']['ico'], s['comprometido']['nom'], _mdp(s['comprometido']['v']), s['comprometido']['est'], 'auditada' if s['comprometido']['est'] == 'derivado' else s['comprometido']['est'],
        s['comprometido']['que'], s['comprometido']['v'] / tot * 100, s['comprometido']['op'],
        ''.join('<li><a href="glosario.html#%s">%s</a><b>%s</b></li>' % (f['g'], f['n'], _mdp(f['v'])) for f in s['comprometido']['filas']),
        _mdp(s['fondos']['v']), '$%.2f' % (s['fondos']['v'] / tot * 100), glos('Fondo Mexicano del Petróleo (FMP)', 'fondos de estabilización'),
        _mdp(tot - d['redondeo']), _mdp(d['redondeo']), _mdp(tot))


# Numeros en paginas (pedido del autor, 11-10-2026): la portada es como la
# del Radar hacendario, tarjetas sin numero, y cada una
# abre su propia pagina. Eran siete; el mismo dia «Presupuesto» (El peso de
# 2026) se fundio con «Se recauda» (pedido del autor), y despues «Se
# aprueba» y «Se gasta» en «Gasto publico», y «Se paga lo que se debe» y
# «Se revisa» en «Cuentas claras»: quedan cuatro, cada una con su
# descripcion breve, como las de Participa.
NUMEROS_PARTES = [
    # (id de la seccion, archivo, icono, nombre de la tarjeta, descripcion)
    ('origen', 'numeros-presupuesto.html', '💵', 'Presupuesto', 'Cuánto dinero hay en 2026 y de dónde sale cada peso'),
    ('gasta', 'numeros-gasto-publico.html', '🏛️', 'Gasto público', 'Quién lo aprueba, cómo se reparte y en qué se va'),
    ('baja', 'numeros-baja-al-territorio.html', '📍', 'Baja al territorio', 'Lo que llega a los 32 estados y a los 2,479 municipios'),
    ('cuentas', 'numeros-cuentas-claras.html', '⚖️', 'Cuentas claras', 'Lo que se debe, sexenio por sexenio, y quién revisa cómo se gastó'),
]
# Paginas de Numeros que cambiaron de nombre o se fundieron (11-10-2026).
NUMEROS_ANTES = [
    ('numeros-se-recauda.html', 'numeros-presupuesto.html', 'Se recauda',
     'Ahora se llama «Presupuesto»: las dos barras viven en «Cuánto dinero es» y los 16 orígenes del ingreso tienen su propia página.'),
    ('numeros-se-aprueba.html', 'numeros-gasto-publico.html', 'Se aprueba',
     'Se fundió con «Se gasta» en «Gasto público».'),
    ('numeros-se-gasta.html', 'numeros-gasto-publico.html', 'Se gasta: los tres presupuestos',
     'Se fundió con «Se aprueba» en «Gasto público».'),
    ('numeros-el-peso-de-2026.html', 'numeros-cuanto-dinero-es.html#numPeso', 'El peso de 2026',
     'Se fundió con «Cuánto dinero es»: las dos barras de lo que entra y lo que sale siguen ahí.'),
    ('numeros-la-deuda.html', 'numeros-cuentas-claras.html', 'Se paga lo que se debe',
     'Se fundió con «Se revisa» en «Cuentas claras».'),
    ('numeros-se-revisa.html', 'numeros-cuentas-claras.html', 'Se revisa',
     'Se fundió con «Se paga lo que se debe» en «Cuentas claras».'),
]
NUMEROS_PAGINAS = []
# ?abrir=eb-bloque: a que direccion de Numeros lleva cada bloque del motor.
NUMEROS_ABRIR = {}
# Los bloques del motor que eran tarjetas de «Presupuesto» y de «Gasto
# publico» y ahora tienen su pagina de modulo (11-10-2026):
# (ancla, archivo, icono, nombre, destino, parte).
NUMEROS_MODULOS = [
    # Abre «Presupuesto» desde el 24-10-2026 (vivia en «Gasto publico»).
    ('gp-tres', 'numeros-gasto-tres-presupuestos.html', '🧭', 'Los tres presupuestos', None, 'origen'),
    ('eb-cuanto', 'numeros-cuanto-dinero-es.html', '💰', 'Cuánto dinero es', ir('presupuesto', 'eb-cuanto'), 'origen'),
    ('nr-origenes', 'numeros-los-16-origenes.html', '🧾', 'Los 16 orígenes del ingreso', None, 'origen'),
    ('eb-equivale', 'numeros-a-que-equivale.html', '📏', '¿A qué equivale?', ir('presupuesto', 'eb-equivale'), 'origen'),
    ('eb-arquitectura', 'numeros-camino-del-dinero.html', '🏛️', 'El camino del dinero, en cuatro etapas', ir('presupuesto', 'eb-arquitectura'), 'origen'),
    ('proyeccion2027', 'numeros-paquete-2027.html', '📈', 'Paquete Económico 2027', ir('proyeccion2027'), 'origen'),
    ('poderes', 'numeros-lo-que-cuestan-los-poderes.html', '⚖️', 'Lo que cuestan el Congreso y la Judicatura', ir('poderes'), 'gasta'),
    ('eb-egresos', 'numeros-ramos-y-dependencias.html', '🏢', 'En qué se va: ramos y dependencias', ir('presupuesto', 'eb-egresos'), 'gasta'),
    ('eb-salud', 'numeros-margen-del-presupuesto.html', '🌡️', '¿Cuánto margen tiene el presupuesto?', ir('presupuesto', 'eb-salud'), 'gasta'),
    ('eb-ciegos', 'numeros-lo-que-la-cifra-no-dice.html', '🔦', 'Lo que la cifra grande no dice', ir('presupuesto', 'eb-ciegos'), 'gasta'),
    ('eb-cuenta-federal', 'numeros-estado-de-resultados.html', '📒', 'El estado de resultados del Gobierno', ir('presupuesto', 'eb-cuenta-federal'), 'cuentas'),
    # Los tres de «Baja al territorio», en pagina propia (11-10-2026):
    # territorio_modulos.py.
    ('eb-mapa', 'numeros-mapa-del-gasto-federalizado.html', '📍', 'El mapa del gasto federalizado', None, 'baja'),
    ('territorio', 'numeros-las-32-entidades.html', '🗺️', 'Las 32 entidades: del peso federal al estatal', None, 'baja'),
    ('municipios', 'numeros-los-municipios.html', '🏘️', 'Los 2,479 municipios: predial y transferencias', None, 'baja'),
]
# Las tres categorias de impuesto que el art. 1o. de la Ley de Ingresos 2026
# enumera en $0.0 (el mismo texto que ERARIO_RUBROS_CERO del motor).
NUM_INGRESO_CERO = [
    ('1.12', 'Impuestos sobre el patrimonio',
     'La Federación no grava la riqueza acumulada. No existe hoy un impuesto federal al patrimonio neto, a la herencia ni a las donaciones.'),
    ('1.15', 'Impuestos sobre nóminas y asimilables',
     'El impuesto sobre nóminas existe, pero es estatal: lo cobran las 32 entidades, no la Federación. Por eso aparece en el catálogo federal con cero.'),
    ('1.16', 'Impuestos ecológicos',
     'El catálogo federal los contempla y los presupuesta en cero. Los gravámenes ambientales que sí recauda la Federación viven dentro del IEPS (combustibles fósiles y plaguicidas), no en este rubro.'),
]


def ingreso_archivo(x):
    """Pagina de un renglon de la Ley de Ingresos: ing-isr -> numeros-ingreso-isr.html."""
    corto = {'comext': 'comercio-exterior', 'hidro': 'hidrocarburos', 'rezagos': 'ejercicios-anteriores',
             'aprovech': 'aprovechamientos', 'ventas': 'venta-de-bienes-y-servicios',
             'transf': 'fondo-mexicano-del-petroleo'}.get(x['id'][4:], x['id'][4:])
    return 'numeros-ingreso-%s.html' % corto


def _mdp0(v):
    return ('-' if v < 0 else '') + '$' + format(abs(v), ',.1f') + ' mdp'


def numeros_renglones(base, d, lleno=False):
    """Los 16 origenes del ingreso, con contador (numeros.js): arrancan en
    cero y cada renglon lleva a su pagina. Con `lleno`, ya contabilizados y
    sin el boton (la ventana lateral del Planisferio, donde numeros.js no
    corre: 03-11-2026)."""
    p = base['panoramaErario']
    total = p['totalLIF']
    mayor = max(x['montoMdp'] for x in p['ingresos'])
    grupos = []
    for x in p['ingresos']:
        if x['grupo'] not in [g[0] for g in grupos]:
            grupos.append((x['grupo'], []))
        grupos[[g[0] for g in grupos].index(x['grupo'])][1].append(x)
    bloques = []
    for nombre, filas in grupos:
        suma = sum(x['montoMdp'] for x in filas)
        bloques.append(
            '<div class="nr-grupo"><h3 class="nr-grupo-tit"><span>%s</span><span class="nr-grupo-v">%s · %s%% %s</span></h3><ol class="nr-filas">%s</ol></div>' % (
                nombre, _mdp0(suma), format(suma / total * 100, '.1f'),
                '<span class="est-chip est-derivado" title="Suma de sus renglones">auditada</span>' if len(filas) > 1 else '<span class="est-chip est-oficial">oficial</span>',
                ''.join('<li><a class="nr-fila" href="%s" data-v="%.1f" data-w="%.2f" data-pct="%.1f">'
                        '<span class="nr-ico" aria-hidden="true">%s</span><span class="nr-nom">%s</span>'
                        '<span class="nr-barra" aria-hidden="true"><span class="nr-relleno"%s></span></span>'
                        '<span class="nr-v">%s</span><span class="nr-pct">%s%%</span><span class="nr-ir" aria-hidden="true">➔</span></a></li>' % (
                            ingreso_archivo(x), x['montoMdp'], x['montoMdp'] / mayor * 100, x['montoMdp'] / total * 100,
                            x['icono'], x['nombre'], (' style="width:%.2f%%"' % (x['montoMdp'] / mayor * 100)) if lleno else '',
                            _mdp0(x['montoMdp']), format(x['montoMdp'] / total * 100, '.1f'))
                        for x in filas)))
    ceros = ''.join('<li><span class="nr-cero-clave">LIF %s</span><b>%s</b><span class="nr-cero-v">$0.0 mdp</span><p>%s</p></li>' % c
                    for c in NUM_INGRESO_CERO)
    if lleno:
        return '''<section class="nr" aria-labelledby="nrTitL">
          <p class="np-txt" id="nrTitL">Tal como los enumera el artículo 1o. de la Ley de Ingresos de la Federación 2026 %s, en cuatro familias. Toca un renglón para abrir su página en la Enciclopedia.</p>
          <div class="nr-lista">%s</div>
          <p class="np-pie">Cifras en millones de pesos (mdp), tal como las publica la ley. Cada barra se mide contra el renglón mayor (el ISR); el porcentaje es su parte del ingreso total, %s.</p>
          <details class="nr-cero">
            <summary>Y los que la ley enumera, pero deja en cero</summary>
            <p>El artículo 1o. lista tres categorías más de impuesto, presupuestadas en <b>$0.0 mdp</b> para 2026 <span class="est-chip est-oficial">oficial</span>.</p>
            <ul>%s</ul>
          </details>
        </section>''' % (nota_ref('ref-lif2026', 10, 'Ley de Ingresos de la Federación 2026'), ''.join(bloques), _mdp0(total), ceros)
    return '''<section class="nr" id="nrRenglones" aria-labelledby="nrTit">
          <div class="nr-cab">
            <h2 class="np-tit" id="nrTit">Los 16 orígenes del ingreso, renglón por renglón</h2>
            <p class="np-txt">Tal como los enumera el artículo 1o. de la %s %s, en cuatro familias. Arrancan en cero: presiona «Contabilizar» y mira crecer cada barra. Toca un renglón para abrir su página: qué grava, qué ley lo sustenta, qué efecto jurídico produce y qué trae por dentro.</p>
            <div class="nr-mandos"><button type="button" class="rd-cuenta-btn nr-btn" id="nrContar" aria-pressed="false">▶ Contabilizar</button>
            <span class="nr-estado" id="nrEstado" role="status">Los 16 renglones están en ceros.</span></div>
          </div>
          <div class="nr-lista nr-ceros" id="nrLista">%s</div>
          <p class="np-pie">Cifras en millones de pesos (mdp), tal como las publica la ley. Cada barra se mide contra el renglón mayor (el ISR); el porcentaje es su parte del ingreso total, %s.</p>
          <details class="nr-cero">
            <summary>Y los que la ley enumera, pero deja en cero</summary>
            <p>El artículo 1o. lista tres categorías más de impuesto, presupuestadas en <b>$0.0 mdp</b> para 2026 <span class="est-chip est-oficial">oficial</span>. No se grafican porque una barra de cero no se ve; se dicen porque su ausencia explica tanto como las cifras de arriba.</p>
            <ul>%s</ul>
          </details>
        </section>''' % (glos('LIF (Ley de Ingresos de la Federación)', 'Ley de Ingresos de la Federación 2026'),
                         nota_ref('ref-lif2026', 10, 'Ley de Ingresos de la Federación 2026'),
                         ''.join(bloques), _mdp0(total), ceros)


def ingreso_pagina(x, n, lista, total, refs, glosario):
    """Pagina propia de un renglon del ingreso (11-10-2026): la ficha que
    antes abria en una ventana lateral dentro del visor."""
    archivo = ingreso_archivo(x)
    r = refs[x['refKey']]
    comps = x.get('componentes') or []
    if comps:
        mayor = max(abs(c['m']) for c in comps)
        desglose = ('<ol class="ni-comps">%s</ol>' % ''.join(
            '<li class="%s"><span class="ni-comp-n">%s%s</span><span class="nr-barra"><span class="nr-relleno" style="width:%.2f%%"></span></span>'
            '<b>%s</b><span class="nr-pct">%s%%</span></li>' % (
                'ni-neg' if c['m'] < 0 else ('ni-cero' if c['m'] == 0 else ''), c['n'],
                ('<small>%s</small>' % c['d']) if c['d'] else '', abs(c['m']) / mayor * 100 if mayor else 0,
                _mdp0(c['m']), format(c['m'] / x['montoMdp'] * 100, '.1f') if x['montoMdp'] else '0.0') for c in comps)
            + '<p class="np-pie">El desglose lo trae la propia Ley de Ingresos dentro de su clave %s. El porcentaje es la parte de cada componente en el total del renglón.%s</p>' % (
                x['claveLIF'], ' Las barras rayadas en rojo <b>restan</b>: reducen el total.' if any(c['m'] < 0 for c in comps) else ''))
    else:
        desglose = ('<p class="ni-sin">La Ley de Ingresos 2026 lo autoriza en <b>un solo renglón</b> (su clave es %s): no lo parte por dentro, '
                    'ni por tipo de contribuyente ni por actividad. Por eso aquí no hay desglose: no lo inventamos.</p>' % x['claveLIF'])
    term = x['glos'] if x['glos'] in glosario else None
    ant, sig = (lista[n - 1] if n > 0 else None), (lista[n + 1] if n + 1 < len(lista) else None)
    # El ultimo renglon sigue con el modulo que va despues de los 16 origenes.
    tras = NUMEROS_MODULOS[[m[0] for m in NUMEROS_MODULOS].index('nr-origenes') + 1]
    nav = presupuesto_pie(
        (ingreso_archivo(ant), '← Anterior', ant['icono'], ant['nombre']) if ant else ('numeros-los-16-origenes.html', '← Volver a', '🧾', 'Los 16 orígenes'),
        (ingreso_archivo(sig), 'Siguiente →', sig['icono'], sig['nombre']) if sig else (tras[1], 'Siguiente →', tras[2], tras[3]),
        ('numeros-los-16-origenes.html', '🧾 Los 16 orígenes: todos los renglones') if ant else None)
    bloque = '''<div class="ni">
          <div class="ni-cifra">
            <p class="ni-monto"><b>%s</b> <span class="est-chip est-%s">%s</span></p>
            <p class="ni-datos"><span>De cada $100 que entran: <b>$%.2f</b> <span class="est-chip est-derivado">auditada</span></span>
            <span>Familia: <b>%s</b></span><span>Clave en el art. 1o. de la ley: <b>%s</b></span></p>
            <p class="np-pie">Monto autorizado por la %s %s. «De cada $100» = %s ÷ %s × 100.</p>
          </div>
          <div class="ni-rej">
            <section class="ni-c"><h2>¿Qué %s?</h2><p>%s</p></section>
            <section class="ni-c"><h2>Qué efecto jurídico produce</h2><p>%s</p></section>
            <section class="ni-c"><h2>Qué ley lo sustenta</h2><p>%s %s</p>%s</section>
          </div>
          <section class="ni-desg"><h2>Qué trae por dentro</h2>%s</section>
        </div>''' % (
        _mdp0(x['montoMdp']), x['estado'], 'auditada' if x['estado'] == 'derivado' else x['estado'], x['montoMdp'] / total * 100, x['grupo'], x['claveLIF'],
        glos('LIF (Ley de Ingresos de la Federación)', 'Ley de Ingresos de la Federación 2026, art. 1o.'),
        nota_ref('ref-lif2026', 10, 'Ley de Ingresos de la Federación 2026'), _mdp0(x['montoMdp']), _mdp0(total),
        'grava' if x['grupo'] == 'Impuestos' else 'es', x['quePaga'], x['efecto'], x['ley'],
        nota_ref(x['refKey'], r['num'], re.sub('<[^>]+>', '', r.get('cita_apa', ''))[:160].replace('"', '&quot;')),
        ('<p><a href="glosario.html#%s">📖 El concepto, en el glosario</a></p>' % glosario_ancla(term)) if term else '',
        desglose)
    return {
        'archivo': archivo, 'menu': x['nombre'], 'menu_archivo': 'sigue-el-dinero.html',
        'padre': ('sigue-el-dinero.html', 'Números'), 'padre2': ('numeros-presupuesto.html', 'Presupuesto'),
        'icono': x['icono'], 'lema': 'Presupuesto · Ley de Ingresos 2026',
        'titulo': x['nombreLargo'] if x['nombre'] in x['nombreLargo'] else '%s (%s)' % (x['nombreLargo'], x['nombre']),
        'entrada': re.sub('<[^>]+>', '', x['quePaga']),
        'estilos': ['numeros.css'], 'pie_extra': nav,
        'secciones': [{'id': 'ficha', 'titulo': x['nombre'], 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
    }


def numeros_modulo(m, tarjetas, bloque=None, script='presupuesto.js'):
    """Pagina de modulo de una parte de Numeros (11-10-2026): el bloque del
    motor a lo alto de su contenido, como los modulos de las herramientas.
    Con `bloque`, la pagina es propia y no carga el motor (los de
    «Presupuesto», presupuesto_modulos.py)."""
    ancla, archivo, ico, nombre, url, parte = m
    _, parch, pico, pnom = next(r for r in NUMEROS_PARTES if r[0] == parte)[:4]
    hermanos = [x for x in NUMEROS_MODULOS if x[5] == parte]
    i = hermanos.index(m)
    ant = hermanos[i - 1] if i > 0 else None
    sig = hermanos[i + 1] if i + 1 < len(hermanos) else None
    def paso(m, rot, cls):
        if not m:
            return '<a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>' % (
                cls, parch, '← Volver a' if cls == 'ant' else 'Terminaste · volver a', pico, pnom)
        return '<a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>' % (cls, m[1], rot, m[2], m[3])
    chips = ''.join('<a class="herr-mod-chip%s" href="%s"%s><span aria-hidden="true">%s</span> %s</a>' % (
        ' actual' if m[1] == archivo else '', m[1], ' aria-current="page"' if m[1] == archivo else '', m[2], m[3]) for m in hermanos)
    nav = ('<nav class="herr-mod-nav" aria-label="Más de %s">\n'
           '        <div class="herr-mod-pasos">\n          %s\n          %s\n        </div>\n'
           '        <span class="herr-otras-tit">Más de «%s»</span>\n'
           '        <div class="herr-mod-chips">%s</div>\n      </nav>' % (pnom, paso(ant, '← Anterior', 'ant'), paso(sig, 'Siguiente →', 'sig'), pnom, chips))
    marco = ('<div class="apartado-visor herr-modulo" style="--tarjeta: var(--rubro-dinero)">\n'
             '          <div class="apartado-visor-cuerpo">\n'
             '            <p class="apartado-visor-carga" role="status">⏳ Cargando el módulo con sus cifras y fuentes…</p>\n'
             '            <iframe class="apartado-visor-marco" title="%s" data-modulo="%s&amp;visor=1"></iframe>\n'
             '            <noscript><p>Este módulo necesita JavaScript. <a href="%s">Ábrelo en el auditor</a>.</p></noscript>\n'
             '          </div>\n'
             '        </div>' % (esc_attr(nombre), url, url))
    tarjeta = next((t for t in tarjetas if t[3] == archivo), None)
    p = {
        'archivo': archivo, 'menu': nombre, 'menu_archivo': 'sigue-el-dinero.html',
        'padre': ('sigue-el-dinero.html', 'Números'), 'padre2': (parch, pnom),
        'icono': ico, 'lema': pnom, 'titulo': nombre, 'entrada': tarjeta[2] if tarjeta else nombre,
        'pie_extra': nav + '\n\n      ' + numeros_nav(parch),
        'secciones': [{'id': ancla, 'titulo': nombre, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque or marco}],
    }
    if parte in ('origen', 'baja'):
        cuantas = {3: 'tres', 4: 'cuatro', 5: 'cinco', 6: 'seis'}.get(len(hermanos), str(len(hermanos)))
        p['pie_extra'] = presupuesto_pie(
            (ant[1], '← Anterior', ant[2], ant[3]) if ant else (parch, '← Volver a', pico, pnom),
            (sig[1], 'Siguiente →', sig[2], sig[3]) if sig else presupuesto_siguiente_parte(parte),
            (parch, '%s %s: sus %s tarjetas' % (pico, pnom, cuantas)) if ant else None)
    if bloque:
        p['estilos'] = ['numeros.css']
        p['scripts'] = list(script) if isinstance(script, (list, tuple)) else [script]
    return p


def paquete_paginas(p, partes, lista):
    """El Paquete Economico 2027 en diez paginas (pedido del autor,
    12-10-2026): su pagina queda con una tarjeta por seccion y cada seccion
    vive en la suya, con anterior y siguiente. Las anclas viejas
    (#peSim, #peSimTit...) llevan a su pagina."""
    p['pestanas'] = True
    p['pista'] = 'Cada tarjeta abre su propia página.'
    p['secciones'] = [{'id': x[0], 'pagina': x[2], 'pestana': (x[1], x[3], x[5])} for x in lista]
    p['hash_a_pagina'] = dict([(x[0], x[2]) for x in lista] + [(x[0] + 'Tit', x[2]) for x in lista] +
                              [('pe-ciego-*', next(x[2] for x in lista if x[0] == 'peCiegos'))])
    p['scripts'] = []
    out = []
    for i, (pid, ico, archivo, corto, desc, _) in enumerate(lista):
        titulo, html = partes[pid]
        ant = lista[i - 1] if i else None
        sig = lista[i + 1] if i + 1 < len(lista) else None
        out.append({
            'archivo': archivo, 'menu': corto, 'menu_archivo': 'sigue-el-dinero.html',
            'padre': ('sigue-el-dinero.html', 'Números'), 'padre2': p['padre2'], 'padre3': (p['archivo'], p['titulo']),
            'icono': ico, 'lema': p['titulo'], 'titulo': titulo, 'entrada': desc,
            'estilos': ['numeros.css'], 'scripts': ['presupuesto.js'] if pid == 'peSim' else [],
            'pie_extra': presupuesto_pie(
                (ant[2], '← Anterior', ant[1], ant[3]) if ant else (p['archivo'], '← Volver a', p['icono'], p['titulo']),
                (sig[2], 'Siguiente →', sig[1], sig[3]) if sig else (p['archivo'], 'Terminaste · volver a', p['icono'], p['titulo']),
                (p['archivo'], '%s %s: sus diez tarjetas' % (p['icono'], p['titulo'])) if ant else None),
            'secciones': [{'id': pid, 'titulo': titulo, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': html}],
        })
    return out


def presupuesto_pie(ant, sig, arriba=None):
    """Pie de las paginas de «Presupuesto» (pedido del autor, 11-10-2026):
    solo anterior y siguiente, y un enlace para subir cuando el anterior no
    es ya la pagina de arriba. Sustituye a los chips «Mas de...» y a la
    barra de Numeros, que repetian los mismos destinos. Cada paso es
    (archivo, rotulo, icono, nombre)."""
    def paso(x, cls):
        if not x:
            return '<span></span>'
        return '<a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>' % ((cls,) + x)
    sube = ('\n        <a class="np-saltos-arriba" href="%s">↑ %s</a>' % arriba) if arriba else ''
    return ('<nav class="herr-mod-nav np-saltos" aria-label="Anterior y siguiente">\n'
            '        <div class="herr-mod-pasos">\n          %s\n          %s\n        </div>%s\n      </nav>' % (
                paso(ant, 'ant'), paso(sig, 'sig'), sube))


def presupuesto_siguiente_parte(parte='origen'):
    """La parte de Numeros que sigue a `parte`."""
    ids = [r[0] for r in NUMEROS_PARTES]
    _, arch, ico, nom = NUMEROS_PARTES[ids.index(parte) + 1][:4]
    return (arch, 'Siguiente parte →', ico, nom)


def numeros_nav(actual):
    """Barra al pie de cada pagina de Numeros, con sus siete partes."""
    return ('<nav class="bib-nav" aria-label="Números">\n'
            '        <a class="bib-nav-tit" href="sigue-el-dinero.html">💰 Números: todas sus partes</a>\n'
            '        <div class="bib-nav-fila">\n%s\n        </div>\n      </nav>' % '\n'.join(
                '          <a class="bib-nav-a" href="%s"%s><span aria-hidden="true">%s</span><span>%s</span></a>'
                % (r[1], ' aria-current="page"' if r[1] == actual else '', r[2], r[3]) for r in NUMEROS_PARTES))


# «Gasto publico», dinamico (pedido del autor, 11-10-2026): quien lo aprueba
# (el ciclo, con los preceptos cotejados de preceptos_legales) y como se
# reparte (el simulador contable). Lo vuelve interactivo gasto-publico.js.
GP_CICLO = [
    # (id, icono, verbo, cuando, quien, que hace, preceptos, en los hechos)
    ('propone', '📨', 'Propone', 'A más tardar el 8 de septiembre', 'El Ejecutivo Federal, por la Secretaría de Hacienda',
     'Elabora y envía a la Cámara de Diputados el Paquete Económico: los Criterios Generales de Política Económica, la iniciativa de Ley de Ingresos y el proyecto de Presupuesto de Egresos. El secretario de Hacienda comparece a dar cuenta de ellos.',
     ['cpeum_art_74_iv', 'lfprh_art_42'],
     'La Gaceta Parlamentaria del 8 de septiembre de 2026 publica los Criterios Generales de Política Económica 2027, la pieza con que abre el paquete del año que viene. %s'),
    ('ingresos', '💵', 'Aprueba los ingresos', 'Diputados: a más tardar el 20 de octubre', 'El Congreso de la Unión: las dos Cámaras',
     'Decreta las contribuciones que cubrirán el gasto y da las bases para que el Ejecutivo pida prestado. La Ley de Ingresos fija cuánto se puede recaudar y el techo de la deuda del año.',
     ['cpeum_art_73', 'lfprh_art_42', 'lif_techo_endeudamiento'],
     'La Ley de Ingresos 2026 se publicó en el DOF el 7 de noviembre de 2025: autoriza %s de ingresos, deuda incluida, y un endeudamiento neto interno de hasta 1 billón 780 mil millones de pesos. %s'),
    ('gasto', '🗳️', 'Aprueba el gasto', 'A más tardar el 15 de noviembre', 'La Cámara de Diputados, sola',
     'Examina, discute y, en su caso, modifica el proyecto, y lo aprueba. Es su facultad exclusiva: el Senado no vota el Presupuesto de Egresos. No puede haber partidas secretas, y todo gasto que se agregue debe traer de dónde pagarse.',
     ['cpeum_art_74_iv', 'lfprh_art_17_18'],
     'El Presupuesto de Egresos 2026 se publicó en el DOF el 21 de noviembre de 2025, por %s. %s'),
    ('ejerce', '⚙️', 'Lo ejerce', 'Del 1 de enero al 31 de diciembre', 'El Ejecutivo, los Poderes Legislativo y Judicial y los órganos autónomos',
     'Gastan lo aprobado y nada más: ningún pago puede salir del presupuesto. El dinero se administra con eficiencia, eficacia, economía, transparencia y honradez, y las compras y obras se licitan por regla general.',
     ['cpeum_art_126', 'cpeum_art_134'],
     '2026 está en curso: sus cifras grandes, con su contador, están en <a href="numeros-cuanto-dinero-es.html">Cuánto dinero es</a>.'),
    ('cierra', '↩️', 'Cierra el año', '31 de diciembre, y 15 días después', 'Quien conserve dinero sin gastar',
     'Lo que no se devengó al 31 de diciembre ya no se puede gastar y se devuelve a la Tesorería de la Federación dentro de los 15 días naturales siguientes. Está prohibido gastar a última hora para no devolverlo.',
     ['lfprh_art_54'], ''),
    ('revisa', '🔍', 'Lo revisa', 'Al año siguiente', 'La Auditoría Superior de la Federación, de la Cámara de Diputados',
     'Fiscaliza después del gasto los ingresos, los egresos y la deuda, con autonomía técnica y de gestión.',
     ['cpeum_art_79'],
     'La revisión de la Cuenta Pública 2024, lo que se gastó de verdad y lo que quedó por aclarar, está en <a href="numeros-cuentas-claras.html">Cuentas claras</a>.'),
]

# Quien puede que (cada celda, con su articulo).
GP_QUIEN = [
    ('Ejecutivo Federal', ['Propone la iniciativa <small>(art. 74, fr. IV)</small>', 'Propone el proyecto y lo ejerce <small>(arts. 74, fr. IV, y 126)</small>',
                           'La contrata, por Hacienda, dentro del techo <small>(LIF 2026, art. 2o.)</small>', '—']),
    ('Cámara de Diputados', ['La aprueba, a más tardar el 20 de octubre <small>(LFPRH, art. 42, fr. IV)</small>', '<b>La aprueba sola</b>, a más tardar el 15 de noviembre <small>(art. 74, fr. IV)</small>',
                             'Da las bases y aprueba los empréstitos, como Congreso <small>(art. 73, fr. VIII)</small>', 'Por su Auditoría Superior <small>(art. 79)</small>']),
    ('Senado', ['La aprueba, como Congreso <small>(art. 73, fr. VII)</small>', '<b>No interviene</b>: es facultad exclusiva de Diputados <small>(art. 74, fr. IV)</small>',
                'Da las bases y aprueba los empréstitos, como Congreso <small>(art. 73, fr. VIII)</small>', '—']),
    ('Auditoría Superior', ['—', '—', '—', '<b>Fiscaliza</b> ingresos, egresos y deuda, en forma posterior <small>(art. 79)</small>']),
]

GP_COLOR = {'egr-social': '#1b7f4c', 'egr-economico': '#0f6f8f', 'egr-gobierno': '#6b3fa0', 'egr-poderes': '#9468c9',
            'egr-fondos': '#8a94a8', 'egr-costofin': '#b3261e', 'egr-participaciones': '#d0632a', 'egr-adefas': '#7a2a24'}


def egreso_archivo(x):
    """Pagina de un renglon del gasto: egr-social -> numeros-egreso-desarrollo-social.html."""
    return 'numeros-egreso-%s.html' % {
        'social': 'desarrollo-social', 'economico': 'desarrollo-economico', 'poderes': 'poderes-y-organos-autonomos',
        'fondos': 'fondos-de-estabilizacion', 'costofin': 'costo-financiero'}.get(x['id'][4:], x['id'][4:])


def gasto_ciclo(base):
    """«¿Quien lo aprueba?»: el ciclo del presupuesto, parada por parada."""
    pre = {x['id']: x for x in base['preceptos_legales']}
    refs = {r['id']: r for r in base['referencias_legales']}
    total = base['panoramaErario']['totalPEF']
    def ref(rid):
        r = refs[rid]
        return nota_ref(rid, r['num'], re.sub('<[^>]+>', '', r['cita_apa'])[:160].replace('"', '&quot;'))
    hechos = {'propone': ('%s', [ref('ref-cgpe2027')]), 'ingresos': ('%s %s', [_mdp(total), ref('ref-lif2026')]),
              'gasto': ('%s %s', [_mdp(total), ref('ref-pef2026')])}
    pasos, paneles = [], []
    for n, (cid, ico, verbo, cuando, quien, hace, ids, hecho) in enumerate(GP_CICLO):
        if cid in hechos:
            hecho = hecho % tuple(hechos[cid][1])
        citas = ''.join(
            '<blockquote class="gp-cita"><p class="gp-cita-cab"><b>%s</b> · %s %s</p><p>%s</p>'
            '<p class="gp-cita-pie">%s <a href="%s" rel="noopener" target="_blank">Texto oficial ↗</a> <span class="est-chip est-oficial">oficial</span></p></blockquote>'
            % (pre[i]['precepto'], pre[i]['ley'], ref(pre[i]['ref']), pre[i]['texto_oficial'], pre[i]['vigencia'], pre[i]['url_oficial'])
            for i in ids)
        pasos.append('<button type="button" class="gp-paso" role="tab" id="gpPaso-%s" aria-controls="gpPanel-%s" aria-selected="%s" data-i="%d">'
                     '<span class="gp-paso-n" aria-hidden="true">%s</span><b>%s</b><small>%s</small></button>'
                     % (cid, cid, 'true' if n == 0 else 'false', n, ico, verbo, cuando))
        paneles.append('<div class="gp-panel" role="tabpanel" id="gpPanel-%s" aria-labelledby="gpPaso-%s"%s>'
                       '<p class="gp-panel-cuando">%d de %d · %s</p><h3>%s %s: %s</h3><p class="gp-panel-hace">%s</p>%s%s</div>'
                       % (cid, cid, '' if n == 0 else ' data-oculto="1"', n + 1, len(GP_CICLO), cuando, ico, verbo, quien, hace,
                          ('<p class="gp-hecho"><b>En los hechos.</b> %s</p>' % hecho) if hecho else '', citas))
    filas = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (q, ''.join('<td>%s</td>' % c for c in celdas)) for q, celdas in GP_QUIEN)
    return '''<section class="gp gp-ciclo" id="gpAprueba" aria-labelledby="gpApruebaTit">
          <h2 class="gp-tit sr-only" id="gpApruebaTit">¿Quién lo aprueba? El ciclo del presupuesto</h2>
          <p class="gp-txt">Cada peso del presupuesto recorre estas seis paradas, del proyecto a la revisión. Cada una tiene a su autoridad, su fecha límite y el artículo que le da la facultad, citado tal como lo dice la ley. Toca una parada o avanza con las flechas.</p>
          <div class="gp-ruta" role="tablist" aria-label="Las seis paradas del presupuesto">%s</div>
          <div class="gp-mando"><button type="button" class="gp-flecha" data-dir="-1" aria-label="Parada anterior">←</button>
            <span class="gp-prog" aria-hidden="true"><span></span></span>
            <button type="button" class="gp-flecha" data-dir="1" aria-label="Parada siguiente">→</button></div>
          %s
          <h3 class="gp-sub">Quién puede qué</h3>
          <div class="gp-tabla-caja"><table class="gp-tabla">
            <thead><tr><th scope="col">Autoridad</th><th scope="col">Ley de Ingresos</th><th scope="col">Presupuesto de Egresos</th><th scope="col">Deuda</th><th scope="col">Revisión</th></tr></thead>
            <tbody>%s</tbody></table></div>
          <p class="np-pie">Los artículos sin ley son de la Constitución Política %s; LFPRH es la Ley Federal de Presupuesto y Responsabilidad Hacendaria %s. Textos cotejados con su fuente oficial.</p>
        </section>''' % ('\n'.join(pasos), '\n'.join(paneles), filas, ref('ref-cpeum'), ref('ref-lfprh'))


def gasto_reparte(base, d):
    """«¿Como se reparte?»: el simulador contable. Del total a lo
    programable y lo no programable, y de ahi a sus ocho renglones; y una
    cantidad cualquiera repartida en la misma proporcion."""
    p = base['panoramaErario']
    total = p['totalPEF']
    refs = {r['id']: r for r in base['referencias_legales']}
    def ref(rid):
        r = refs[rid]
        return nota_ref(rid, r['num'], re.sub('<[^>]+>', '', r['cita_apa'])[:160].replace('"', '&quot;'))
    eg = p['egresos']
    prog = [x for x in eg if x['grupo'] == 'Programable']
    nopr = [x for x in eg if x['grupo'] == 'No programable']
    sp, sn = round(sum(x['montoMdp'] for x in prog), 1), round(sum(x['montoMdp'] for x in nopr), 1)
    redondeo = round(total - sp - sn, 1)
    datos = {'total': total, 'redondeo': redondeo, 'grupos': [
        {'id': 'prog', 'nom': 'Gasto programable', 'v': sp, 'est': 'derivado', 'color': '#0b2a63',
         'que': 'Lo que compra bienes y presta servicios a la población: escuelas, hospitales, pensiones, carreteras, seguridad, el funcionamiento de los Poderes.',
         'op': 'Suma de las %d finalidades del gasto programable de los Criterios 2027.' % len(prog)},
        {'id': 'nopr', 'nom': 'Gasto no programable', 'v': sn, 'est': 'derivado', 'color': '#8f1d17',
         'que': 'Lo que ya está comprometido antes de empezar: intereses de la deuda, lo que les toca a estados y municipios y las cuentas del año anterior.',
         'op': 'Costo financiero + participaciones (Ramo 28) + ADEFAS (Ramo 30) del PEF 2026.'}],
        'renglones': [{'id': x['id'], 'g': 'prog' if x['grupo'] == 'Programable' else 'nopr', 'nom': x['nombre'], 'ico': x['icono'],
                       'v': x['montoMdp'], 'est': x['estado'], 'que': x['queCubre'], 'color': GP_COLOR[x['id']], 'p': egreso_archivo(x)}
                      for x in prog + nopr]}
    def seg(x, nivel):
        return ('<button type="button" class="gp-seg" data-id="%s" data-nivel="%d" style="--w:%.4f;--c:%s" aria-pressed="false">'
                '<span class="gp-seg-tx"><b>%s</b><span>%s</span></span></button>'
                % (x['id'], nivel, x['v'] / total * 100, x['color'], x['nom'], _bill(x['v'])))
    filas_rep = ''.join(
        '<li class="gp-rep-f" data-v="%s" style="--c:%s"><a href="%s"><span aria-hidden="true">%s</span> %s</a>'
        '<span class="gp-rep-barra"><span></span></span><b class="gp-rep-m">$0.00</b></li>'
        % (x['v'], x['color'], x['p'], x['ico'], x['nom']) for x in datos['renglones'])
    # Desde el 12-10-2026 el simulador y «Si el presupuesto fuera de…»
    # viven en paginas distintas: cada una lleva su copia de #gpDatos.
    jdatos = json.dumps(datos, ensure_ascii=False).replace('</', '<\\/')
    return ('''<section class="gp gp-reparte" id="gpReparte" aria-labelledby="gpReparteTit">
          <h2 class="gp-tit sr-only" id="gpReparteTit">¿Cómo se reparte? El simulador contable</h2>
          <p class="gp-txt">El gasto neto total de 2026 es de <b>%s</b> %s. Pulsa «Contabilizar» y míralo partirse: primero en lo que se programa y lo que ya está comprometido; después, en sus ocho renglones. Toca cualquier tramo para ver qué es; cada renglón tiene su propia página.</p>
          <div class="gp-cont">
            <button type="button" class="gp-boton" id="gpContar" aria-pressed="false">▶ Contabilizar</button>
            <p class="gp-cifra" aria-live="polite"><b id="gpTotal">$0.0 mdp</b><small id="gpEstado">El presupuesto está en ceros.</small></p>
          </div>
          <div class="gp-ici" id="gpIci">
            <div class="gp-nivel" data-nivel="0"><span class="gp-nivel-tit">Total</span><div class="gp-barra">%s</div></div>
            <div class="gp-nivel" data-nivel="1"><span class="gp-nivel-tit">Tipo de gasto</span><div class="gp-barra">%s</div></div>
            <div class="gp-nivel" data-nivel="2"><span class="gp-nivel-tit">Renglones</span><div class="gp-barra">%s</div></div>
          </div>
          <div class="gp-det" id="gpDet" aria-live="polite"><p class="gp-det-vacio">👆 Toca un tramo de las barras.</p></div>
          <p class="np-pie">Los ocho renglones suman %s; los %s que faltan para el total son redondeo de la fuente, que publica la clasificación funcional en miles de millones. Cifras de la clasificación funcional de los Criterios 2027 %s y del PEF 2026 %s.</p>
          <script type="application/json" id="gpDatos">%s</script>
          <noscript><p>El simulador necesita JavaScript. Los ocho renglones, con su cifra y su fuente, están en sus páginas.</p></noscript>
        </section>''' % (
        _mdp(total), ref('ref-pef2026'),
        seg({'id': 'total', 'nom': 'Gasto neto total', 'v': total, 'color': '#33415c'}, 0),
        ''.join(seg(g, 1) for g in datos['grupos']), ''.join(seg(x, 2) for x in datos['renglones']),
        _mdp(sp + sn), _mdp(redondeo), ref('ref-cgpe2027'), ref('ref-pef2026'), jdatos),
        '''<section class="gp gp-reparte gp-fuera" id="gpFuera" aria-labelledby="gpFueraTit">
          <h2 class="gp-tit sr-only" id="gpFueraTit">Si el presupuesto fuera de…</h2>
          <p class="gp-txt">Escribe una cantidad y mira cómo se repartiría en la misma proporción que el presupuesto aprobado para 2026, de <b>%s</b>. No es lo que pagas tú de impuestos (para eso está la <a href="herramienta-calculadora.html">Calculadora Cívica</a>): es la forma del gasto, en pequeño.</p>
          <div class="gp-rep-mando">
            <label for="gpMonto">Cantidad en pesos</label>
            <input type="number" id="gpMonto" min="0" step="1" value="100" inputmode="numeric">
            <span class="gp-rep-atajos">%s</span>
          </div>
          <ol class="gp-rep" id="gpRep">%s</ol>
          <p class="np-pie" id="gpRepPie">Operación: cantidad × (renglón ÷ %s) <span class="est-chip est-derivado">auditada</span>. Los ocho renglones suman %s; los %s que faltan para el total son redondeo de la fuente, que publica la clasificación funcional en miles de millones. Cifras de la clasificación funcional de los Criterios 2027 %s y del PEF 2026 %s.</p>
          <script type="application/json" id="gpDatos">%s</script>
          <noscript><p>La cuenta necesita JavaScript. Los ocho renglones, con su cifra y su fuente, están en sus páginas.</p></noscript>
        </section>''' % (
        _mdp(total), ''.join('<button type="button" data-monto="%d">$%s</button>' % (m, format(m, ',')) for m in (100, 1000, 10000, 1000000)),
        filas_rep, _mdp(total), _mdp(sp + sn), _mdp(redondeo), ref('ref-cgpe2027'), ref('ref-pef2026'), jdatos))


# «Gasto publico» en tarjetas (pedido del autor, 12-10-2026): su pagina
# queda solo con tarjetas, en dos grupos, y cada una abre la suya. Las cuatro
# primeras eran secciones de la misma pagina; las cinco de desglose ya
# tenian pagina (NUMEROS_MODULOS y el simulador de Herramientas).
# (id, icono, archivo, nombre de la tarjeta, descripcion breve, titulo, entrada, grupo)
GASTO_GRUPOS = {'como': '🗺️ Cómo se aprueba y cómo se reparte', 'desg': '🔎 Los desgloses'}
GASTO_PARTES = [
    ('gpAprueba', '🗳️', 'numeros-gasto-quien-lo-aprueba.html', '¿Quién lo aprueba?', 'Las seis paradas del presupuesto y quién puede qué',
     '¿Quién lo aprueba? El ciclo del presupuesto',
     'Del proyecto de Hacienda a la revisión de la Auditoría Superior: cada parada del presupuesto, con su autoridad, su fecha límite y el artículo que le da la facultad.', 'como'),
    ('gpReparte', '🧮', 'numeros-gasto-simulador-contable.html', 'El simulador contable', 'Mira partirse los $10.19 billones, del total a sus ocho renglones',
     '¿Cómo se reparte? El simulador contable',
     'El gasto de 2026, contabilizado desde cero: primero en lo que se programa y lo ya comprometido, después en sus ocho renglones, cada uno con su página.', 'como'),
    ('gpFuera', '🪙', 'numeros-gasto-si-fuera-de.html', 'Si el presupuesto fuera de…', 'Escribe una cantidad y mírala repartirse igual',
     'Si el presupuesto fuera de…',
     'Una cantidad cualquiera, repartida en la misma proporción que el presupuesto aprobado: la forma del gasto, en pequeño.', 'como'),
    # «Los tres presupuestos» se mudo a «Presupuesto» (24-10-2026): NUMEROS_MODULOS.
    ('reparte', '🎛️', 'simulador-presupuesto.html', 'Reparte tú el presupuesto', 'Arranca en $0, reparte los $10.19 billones y compáralo', None, None, 'desg'),
    ('poderes', '⚖️', 'numeros-lo-que-cuestan-los-poderes.html', 'Lo que cuestan el Congreso y la Judicatura', 'Presupuesto 2026, gasto auditado 2024 y sueldos netos', None, None, 'desg'),
    ('eb-egresos', '🏢', 'numeros-ramos-y-dependencias.html', 'En qué se va: ramos y dependencias', 'Cuánto recibe cada Secretaría, ramo por ramo', None, None, 'desg'),
    ('eb-salud', '🌡️', 'numeros-margen-del-presupuesto.html', '¿Cuánto margen tiene el presupuesto?', 'Lo ya comprometido antes de empezar, en un termostato', None, None, 'desg'),
    ('eb-ciegos', '🔦', 'numeros-lo-que-la-cifra-no-dice.html', 'Lo que la cifra grande no dice', 'Cinco lecturas que cambian el sentido del total', None, None, 'desg'),
]


# «Cuentas claras» en tarjetas (pedido del autor, 12-10-2026), como «Gasto
# publico»: la grafica de la deuda se parte en tres paginas; el estado de
# resultados y el Estado de Cuenta Civico se quedan (no hay otro igual en la
# plataforma). Las tres que ya son herramientas (la ASF, los Expedientes y el
# reloj de la deuda) tuvieron su grupo de enlaces y se quitaron el mismo dia:
# viven solo en Herramientas (pedido del autor).
CUENTAS_GRUPOS = {'debe': '📉 Lo que se debe', 'revisa': '🔍 Lo que se gastó y el balance'}
CUENTAS_PARTES = [
    ('dtTiempo', '📈', 'numeros-cuentas-deuda-en-el-tiempo.html', 'La deuda en el tiempo', 'De 1994 a 2027, sexenio por sexenio, con su contador',
     'La deuda a través del tiempo',
     'Lo que el país debe, de 1994 a la proyección de 2027, como parte del PIB o en billones de pesos. Pulsa «Contabilizar» y mírala crecer, recorre los años o toca un sexenio.', 'debe'),
    ('dtReglas', '⚖️', 'numeros-cuentas-quien-autoriza-la-deuda.html', '¿Quién autoriza la deuda?', 'El Congreso da las bases y la Ley de Ingresos pone el tope',
     '¿Quién autoriza la deuda?',
     'Tres reglas sostienen cada peso que se pide prestado: las bases que da el Congreso, el tope de cada año en la Ley de Ingresos y la ley con que Hacienda la contrata.', 'debe'),
    ('dtAntes', '👑', 'numeros-cuentas-antes-de-1994.html', 'Antes de 1994', 'El Porfiriato y la deuda externa de 1988 a 1994',
     'Antes de la serie: el Porfiriato y la deuda externa de 1988 a 1994',
     'Lo que hay antes de la serie comparable: el primer superávit del Porfiriato y la deuda externa que seguía el libro de 1995, cotejada con Banxico.', 'debe'),
    ('eb-cuenta-federal', '📒', 'numeros-estado-de-resultados.html', 'El estado de resultados del Gobierno', 'La Cuenta Pública 2024 leída como un negocio',
     None, None, 'revisa'),
    ('estado-de-cuenta', '🧭', 'estado-de-cuenta.html', 'Contexto dimensional', 'Seis dimensiones: 2024 frente a 2026 y 2027', None, None, 'revisa'),
]
# Paginas que una tarjeta abre pero que no entran en la fila de anterior y
# siguiente: son de Herramientas y tienen su propio pie.
FUERA_DE_FILA = {'simulador-presupuesto.html'}


def partes_portada(p, partes, grupos, entrada, extra_hash=()):
    """Una parte de Numeros queda solo con tarjetas, en grupos con su titulo
    (Gasto publico y Cuentas claras, 12-10-2026); cada una abre su pagina."""
    p.update({'pestanas': True, 'pista': 'Cada tarjeta abre su propia página.', 'scripts': [], 'pie_extra': '', 'entrada': entrada})
    p['secciones'] = [dict({'id': x[0], 'pagina': x[2], 'pestana': (x[1], x[3], x[4])},
                           **({'grupo': grupos[x[7]]} if i == 0 or partes[i - 1][7] != x[7] else {}))
                      for i, x in enumerate(partes)]
    # Las anclas de cuando todo vivia en esta pagina llevan a la suya.
    nuevas = [x for x in partes if x[5]]
    p['hash_a_pagina'] = dict([(x[0], x[2]) for x in nuevas] + [(x[0] + 'Tit', x[2]) for x in nuevas] + list(extra_hash))


def partes_paginas(partes, html, padre2, lema, scripts):
    """Las paginas nuevas de una parte (las que traen titulo y entrada)."""
    return [{
        'archivo': archivo, 'menu': corto, 'menu_archivo': 'sigue-el-dinero.html',
        'padre': ('sigue-el-dinero.html', 'Números'), 'padre2': padre2,
        'icono': ico, 'lema': lema, 'titulo': titulo, 'entrada': entrada,
        'estilos': ['numeros.css'], 'scripts': scripts.get(pid, []),
        'secciones': [{'id': pid + '-pag', 'titulo': titulo, 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': html[pid]}],
    } for pid, ico, archivo, corto, _, titulo, entrada, _ in partes if titulo]


def partes_fila(partes):
    return [x for x in partes if x[7] != 'herr' and x[2] not in FUERA_DE_FILA]


def partes_pie(partes, archivo, portada, fin):
    """Anterior y siguiente de `archivo` en la fila de su parte. `portada` es
    (archivo, icono, nombre) de la pagina de tarjetas; `fin`, el paso que
    sigue a la ultima."""
    fila = partes_fila(partes)
    i = [x[2] for x in fila].index(archivo)
    ant = fila[i - 1] if i else None
    sig = fila[i + 1] if i + 1 < len(fila) else None
    return presupuesto_pie(
        (ant[2], '← Anterior', ant[1], ant[3]) if ant else (portada[0], '← Volver a', portada[1], portada[2]),
        (sig[2], 'Siguiente →', sig[1], sig[3]) if sig else fin,
        (portada[0], '%s %s: sus %s tarjetas' % (portada[1], portada[2], {5: 'cinco', 8: 'ocho', 9: 'nueve'}.get(len(partes), len(partes)))) if ant else None)


def partes_pies(partes, portada, fin):
    por = {q['archivo']: q for q in NUMEROS_PAGINAS}
    for x in partes_fila(partes):
        if x[2] in por:  # estado-de-cuenta.html lo pone su propio generador
            por[x[2]]['pie_extra'] = partes_pie(partes, x[2], portada, fin)


CUENTAS_PORTADA = ('numeros-cuentas-claras.html', '⚖️', 'Cuentas claras')
CUENTAS_FIN = ('sigue-el-dinero.html', 'Terminaste · volver a', '💰', 'Números')


def egreso_pagina(x, n, lista, total, refs, glosario):
    """Pagina propia de un renglon del gasto (11-10-2026), como las del ingreso."""
    archivo = egreso_archivo(x)
    r = refs[x['refKey']]
    comps = x.get('componentes') or []
    if comps:
        mayor = max(abs(c['m']) for c in comps)
        desglose = ('<ol class="ni-comps">%s</ol>' % ''.join(
            '<li class="%s"><span class="ni-comp-n">%s%s</span><span class="nr-barra"><span class="nr-relleno" style="width:%.2f%%"></span></span>'
            '<b>%s</b><span class="nr-pct">%s%%</span></li>' % (
                'ni-cero' if c['m'] == 0 else '', c['n'], ('<small>%s</small>' % c['d']) if c['d'] else '',
                abs(c['m']) / mayor * 100 if mayor else 0, _mdp0(c['m']), format(c['m'] / x['montoMdp'] * 100, '.1f')) for c in comps)
            + '<p class="np-pie">El desglose lo trae el propio decreto (%s). El porcentaje es la parte de cada componente en el total del renglón.</p>' % x['clave'])
    else:
        desglose = ''
    term = x['glos'] if x['glos'] in glosario else None
    ant, sig = (lista[n - 1] if n > 0 else None), (lista[n + 1] if n + 1 < len(lista) else None)
    def paso(y, rot, cls):
        if not y:
            return '<a class="herr-mod-paso %s" href="numeros-gasto-simulador-contable.html"><small>%s</small><b>🧮 El simulador contable</b></a>' % (
                cls, '← Volver a' if cls == 'ant' else 'Terminaste · volver a')
        return '<a class="herr-mod-paso %s" href="%s"><small>%s</small><b>%s %s</b></a>' % (cls, egreso_archivo(y), rot, y['icono'], y['nombre'])
    chips = ''.join('<a class="herr-mod-chip%s" href="%s"%s><span aria-hidden="true">%s</span> %s</a>' % (
        ' actual' if y is x else '', egreso_archivo(y), ' aria-current="page"' if y is x else '', y['icono'], y['nombre']) for y in lista)
    nav = ('<nav class="herr-mod-nav" aria-label="Los ocho renglones del gasto">\n'
           '        <div class="herr-mod-pasos">\n          %s\n          %s\n        </div>\n'
           '        <span class="herr-otras-tit">Los ocho renglones del gasto</span>\n'
           '        <div class="herr-mod-chips">%s</div>\n      </nav>' % (
               paso(ant, '← Anterior', 'ant'), paso(sig, 'Siguiente →', 'sig'), chips))
    extra = ''
    if x.get('comoSeObtuvo'):
        extra += '<section class="ni-desg"><h2>Cómo se obtuvo la cifra</h2><p>%s</p></section>' % x['comoSeObtuvo']
    if x.get('pendiente'):
        extra += '<section class="ni-desg"><h2>Lo que el decreto no dice</h2><p>%s</p></section>' % x['pendiente']
    bloque = '''<div class="ni" style="--c:%s">
          <div class="ni-cifra">
            <p class="ni-monto"><b>%s</b> <span class="est-chip est-%s">%s</span></p>
            <p class="ni-datos"><span>De cada $100 que se gastan: <b>$%.2f</b> <span class="est-chip est-derivado">auditada</span></span>
            <span>Tipo: <b>gasto %s</b></span><span>Dónde está: <b>%s</b></span></p>
            <p class="np-pie">«De cada $100» = %s ÷ %s × 100.</p>
          </div>
          <div class="ni-rej">
            <section class="ni-c"><h2>¿Qué cubre?</h2><p>%s</p></section>
            <section class="ni-c"><h2>Qué ley lo sustenta</h2><p>%s %s</p>%s</section>
          </div>
          <section class="ni-desg"><h2>Por qué importa</h2><p>%s</p></section>
          %s%s
        </div>''' % (
        GP_COLOR[x['id']], _mdp0(x['montoMdp']), x['estado'], 'auditada' if x['estado'] == 'derivado' else x['estado'], x['montoMdp'] / total * 100, x['grupo'].lower(), x['clave'],
        _mdp0(x['montoMdp']), _mdp0(total), x['queCubre'], x['ley'],
        nota_ref(x['refKey'], r['num'], re.sub('<[^>]+>', '', r.get('cita_apa', ''))[:160].replace('"', '&quot;')),
        ('<p><a href="glosario.html#%s">📖 El concepto, en el glosario</a></p>' % glosario_ancla(term)) if term else '',
        x['efecto'], ('<section class="ni-desg"><h2>Qué trae por dentro</h2>%s</section>' % desglose) if desglose else '', extra)
    return {
        'archivo': archivo, 'menu': x['nombre'], 'menu_archivo': 'sigue-el-dinero.html',
        'padre': ('sigue-el-dinero.html', 'Números'), 'padre2': ('numeros-gasto-publico.html', 'Gasto público'),
        'icono': x['icono'], 'lema': 'Gasto público · Presupuesto de Egresos 2026',
        'titulo': x['nombreLargo'], 'entrada': re.sub('<[^>]+>', '', x['queCubre']),
        'estilos': ['numeros.css'], 'pie_extra': nav + '\n\n      ' + numeros_nav('numeros-gasto-publico.html'),
        'secciones': [{'id': 'ficha', 'titulo': x['nombre'], 'texto': '', 'sin_cab': True, 'tarjetas': [], 'bloque': bloque}],
    }

def numeros_preparar():
    if NUMEROS_PAGINAS:
        return
    import auditorias
    base = auditorias.db()
    d = numeros_datos(base)
    pag = {r[0]: r for r in NUMEROS_PARTES}
    pag['decide'] = pag['gasta']  # «Se aprueba» vive en «Gasto publico»
    pag['deuda'] = pag['revisa'] = pag['cuentas']  # y la deuda, en «Cuentas claras»
    for x in d['entra'] + d['sale']:
        # «Ver ...» de cada tramo lleva a su pagina; los de lo que entra,
        # a sus renglones, en la misma pagina.
        if x['paso'] == 'origen':
            x['ptit'], x['paso'] = 'Los 16 orígenes, renglón por renglón', 'numeros-los-16-origenes.html'
        else:
            x['ptit'] = pag[x['paso']][3]
            x['paso'] = pag[x['paso']][1]
        x.pop('pnum', None)
    ingresos = base['panoramaErario']['ingresos']
    por_nombre = {r['nombre']: r for r in ingresos}
    for x in d['entra']:
        for f in x['filas']:
            # Cada renglon de lo que entra abre su pagina (11-10-2026).
            f['p'] = ingreso_archivo(por_nombre[f['n']])
    eg_nombre = {r['nombre']: r for r in base['panoramaErario']['egresos']}
    for x in d['sale']:
        for f in x['filas']:
            if f['n'] in eg_nombre:
                f['p'] = egreso_archivo(eg_nombre[f['n']])
    a = next(x for x in APARTADOS if x['archivo'] == 'sigue-el-dinero.html')
    pasos = {sec['id']: sec for sec in a['secciones']}
    contable, fuera = gasto_reparte(base, d)
    gasto_html = {'gpAprueba': gasto_ciclo(base), 'gpReparte': contable, 'gpFuera': fuera}
    # La nota del libro va al pie de cada paso, no en la portada.
    comun = {k: a.pop(k) for k in ('libro', 'libro_ref', 'libro_glosario')}
    for pid, archivo, ico, nombre, desc in NUMEROS_PARTES:
        p = {'archivo': archivo, 'menu': nombre, 'menu_archivo': 'sigue-el-dinero.html',
             'padre': ('sigue-el-dinero.html', 'Números'), 'icono': ico, 'lema': 'Números',
             'estilos': ['numeros.css'], 'pie_extra': numeros_nav(archivo)}
        sec = dict(pasos[pid], sin_cab=True)
        sec.pop('num', None)
        # «Presupuesto» y «Baja al territorio» ya no llevan la nota del
        # libro: vive en el Diccionario (pedidos del autor, 11-10-2026).
        # Ni «Gasto publico» ni «Cuentas claras» (12-10-2026): el «Ayer y hoy»
        # del primero paso a las Preguntas frecuentes; el del segundo ya lo
        # cuentan sus paginas «Antes de 1994» y «¿Quien autoriza la deuda?».
        con_libro = False
        if con_libro:
            p.update(comun)
        p.update({'titulo': sec['titulo'], 'entrada': sec['texto'], 'libro_pie': con_libro, 'secciones': [sec]})
        # ?abrir=eb-bloque que llegue aqui (de una pagina vieja) va a su pagina.
        p['abrir_a_pagina'] = NUMEROS_ABRIR
        if pid == 'origen':
            # «El peso de 2026» y «Los 16 origenes» vivian aqui; desde el
            # 11-10-2026 tienen su pagina y sus anclas viejas llevan alla.
            p['hash_a_pagina'] = {'numPeso': 'numeros-cuanto-dinero-es.html#numPeso', 'nrRenglones': 'numeros-los-16-origenes.html'}
            # Solo las tarjetas, sin saltos al pie (pedido del autor, 11-10-2026).
            p['pie_extra'] = ''
        if pid == 'baja':
            # Igual que «Presupuesto»: solo sus tres tarjetas (11-10-2026).
            p['pie_extra'] = ''
        if pid == 'gasta':
            # Solo sus tarjetas, en dos grupos; cada una abre su pagina
            # (pedido del autor, 12-10-2026). partes_paginas() arma las cuatro
            # nuevas; las cinco de desglose ya la tenian.
            partes_portada(p, GASTO_PARTES, GASTO_GRUPOS,
                           'La Cámara de Diputados aprueba cada año el Presupuesto de Egresos y, con él, en qué se va cada peso. '
                           'Arriba, cómo se aprueba y cómo se reparte; abajo, cada desglose. Cada tarjeta abre su propia página.',
                           [('gpContar', GASTO_PARTES[1][2]), ('gpMonto', GASTO_PARTES[2][2]), ('gpRep', GASTO_PARTES[2][2]),
                            ('gpTres', 'numeros-gasto-tres-presupuestos.html'), ('gpTresTit', 'numeros-gasto-tres-presupuestos.html')])
            p['cierre'] = ('<p class="gp-pie-herr">🧰 ¿Buscas la inversión pública y las megaobras, o el costo ambiental? Son herramientas y viven en '
                           '<a href="herramienta-megaobras.html">Herramientas · Megaobras</a> y <a href="herramienta-ambiente.html">Herramientas · Costo ambiental</a>.</p>')
        if pid == 'cuentas':
            # Solo sus tarjetas, en tres grupos (pedido del autor, 12-10-2026).
            partes_portada(p, CUENTAS_PARTES, CUENTAS_GRUPOS,
                           'El recorrido se cierra con dos cuentas: lo que el país debe, sexenio por sexenio, y la rendición, '
                           'cuando el gobierno entrega la Cuenta Pública y la Auditoría Superior de la Federación la revisa. '
                           'Cada tarjeta abre su propia página.',
                           [('deudaTiempo', CUENTAS_PARTES[0][2])])
            # Sin cierre: «¿Y a ti, cuanto te toca?» y las tarjetas de la ASF,
            # los Expedientes y el reloj viven solo en Herramientas (pedido
            # del autor, 12-10-2026).
        for t in sec['tarjetas']:
            m = re.search(r'ancla=(eb-[\w-]+)', t[3])
            if m:
                NUMEROS_ABRIR.setdefault(m.group(1), archivo + '?abrir=' + m.group(1))
        NUMEROS_PAGINAS.append(p)
    # El desglose del ingreso y las vistas del motor, a su pagina.
    NUMEROS_ABRIR['eb-ingresos'] = 'numeros-los-16-origenes.html'
    refs = {r['id']: r for r in base['referencias_legales']}
    # Los cuatro modulos de «Presupuesto», en pagina propia y sin el motor
    # (pedido del autor, 11-10-2026): se abrian en un marco y tardaban.
    import presupuesto_modulos as pm
    def ref(rid):
        r = refs[rid]
        return nota_ref(rid, r['num'], re.sub('<[^>]+>', '', r['cita_apa'])[:160].replace('"', '&quot;'))
    # «Cuanto dinero es» lleva dentro las dos barras de «El peso de 2026».
    propios = {'gp-tres': lambda: '<section class="gp gp-tres" id="gpTres" aria-labelledby="gpTresTit"><h2 class="gp-tit sr-only" id="gpTresTit">¿Hacia dónde va? Los tres presupuestos</h2>\n        ' + numeros_tres(d) + '</section>',
               'eb-cuanto': lambda: pm.cuanto(base, ref, numeros_peso(d),
                                              (RADAR_HOY_CUENTA, RADAR_HOY_FILAS[2:], radar_hoy_vivo(base))),
               'eb-equivale': lambda: pm.equivale(base, ref),
               'eb-arquitectura': lambda: pm.camino(base, ref),
               # El titulo del bloque ya es el de la pagina: queda solo para lectores de pantalla.
               'nr-origenes': lambda: numeros_renglones(base, d).replace('class="np-tit" id="nrTit"', 'class="np-tit sr-only" id="nrTit"'),
               # Los tres de «Baja al territorio» (11-10-2026).
               'eb-mapa': lambda: tm.mapa(base, ref, RAIZ),
               'territorio': lambda: tm.entidades(base, ref, glos),
               'municipios': lambda: tm.municipios(base, ref, glos, RAIZ),
               # El estado de resultados, en pagina propia y sin el motor (12-10-2026).
               'eb-cuenta-federal': lambda: rm.construir(base, ref, glos),
               # Tres desgloses de «Gasto publico», igual (12-10-2026): gasto_modulos.py.
               'eb-salud': lambda: gm.margen(base, ref, glos),
               'eb-egresos': lambda: gm.egresos(base, ref, glos),
               'eb-ciegos': lambda: gm.ciegos(base, ref, glos),
               'poderes': lambda: pdm.construir(base, ref, glos)}
    import territorio_modulos as tm
    import resultados_modulo as rm
    import gasto_modulos as gm
    import poderes_modulo as pdm
    guion = {'gp-tres': [], 'eb-cuenta-federal': 'resultados.js', 'eb-salud': [], 'eb-egresos': [], 'eb-ciegos': [], 'poderes': [], 'eb-cuanto': ['numeros.js', 'radar.js'], 'nr-origenes': 'numeros.js', 'eb-mapa': 'territorio.js', 'territorio': 'territorio.js',
             'municipios': ['municipios-efipem.js', 'municipios-inversion.js', 'municipios-deuda.js', 'municipios-poblacion.js', 'territorio.js']}
    for m in NUMEROS_MODULOS:
        NUMEROS_ABRIR[m[0]] = m[1]
        hecho = propios.get(m[0])
        NUMEROS_PAGINAS.append(numeros_modulo(m, pasos[m[5]]['tarjetas'], hecho() if hecho else None,
                                              guion.get(m[0], 'presupuesto.js')))
        # Las cifras de «Hoy» del Radar, con su contador (12-10-2026), traen sus estilos.
        if m[0] == 'eb-cuanto':
            NUMEROS_PAGINAS[-1]['estilos'] = NUMEROS_PAGINAS[-1]['estilos'] + ['radar.css']
        if m[0] == 'poderes':
            NUMEROS_PAGINAS[-1]['estilos'] = NUMEROS_PAGINAS[-1]['estilos'] + ['poderes.css']
        if m[0] == 'proyeccion2027':
            NUMEROS_PAGINAS.extend(paquete_paginas(NUMEROS_PAGINAS[-1], pm.paquete_partes(base, ref), pm.PE_PARTES))
    NUMEROS_PAGINAS.extend(partes_paginas(GASTO_PARTES, gasto_html, ('numeros-gasto-publico.html', 'Gasto público'), 'Gasto público',
                                          {'gpAprueba': ['gasto-publico.js'], 'gpReparte': ['gasto-publico.js'], 'gpFuera': ['gasto-publico.js']}))
    partes_pies(GASTO_PARTES, ('numeros-gasto-publico.html', '🏛️', 'Gasto público'), presupuesto_siguiente_parte('gasta'))
    deuda = {pid: '<div class="dt" id="deudaTiempo" data-parte="%s">\n          <noscript><p>%s necesita JavaScript.</p></noscript>\n        </div>' % (dp, q)
             for pid, dp, q in (('dtTiempo', 'tiempo', 'La línea de tiempo'), ('dtReglas', 'reglas', 'Esta página'), ('dtAntes', 'antes', 'Esta página'))}
    NUMEROS_PAGINAS.extend(partes_paginas(CUENTAS_PARTES, deuda, CUENTAS_PORTADA[0::2], 'Cuentas claras',
                                          {k: ['deuda-tiempo.js'] for k in deuda}))
    partes_pies(CUENTAS_PARTES, CUENTAS_PORTADA, CUENTAS_FIN)
    glosario = set(t['termino'] for t in base['glosario'])
    total = base['panoramaErario']['totalLIF']
    for n, x in enumerate(ingresos):
        NUMEROS_PAGINAS.append(ingreso_pagina(x, n, ingresos, total, refs, glosario))
    # Y cada renglon del gasto, la suya (11-10-2026).
    egresos = base['panoramaErario']['egresos']
    for n, x in enumerate(egresos):
        NUMEROS_PAGINAS.append(egreso_pagina(x, n, egresos, base['panoramaErario']['totalPEF'], refs, glosario))
    # La portada: solo las tarjetas, cada una a su pagina.
    a['secciones'] = [{'id': r[0], 'pagina': r[1], 'pestana': (r[2], r[3], r[4])} for r in NUMEROS_PARTES]
    # Quinta tarjeta: las cuatro herramientas del Auditor, en su página dentro
    # de Números (pedido del autor, 29-10-2026: «una nueva tarjeta… que se
    # llamara Herramientas del Auditor»). Son las tarjetas de HERR_INDICE.
    a['secciones'].append({'id': 'herramientas', 'pagina': NUMEROS_HERR,
                           'pestana': ('🧰', 'Herramientas del Auditor', 'Megaobras, Calculadora Cívica, Modo Inspector y Costo Ambiental')})
    # Ronda 87 (12-12-2026): la página presenta las puertas de hoy (los dos Observatorios, la Estación Ciudadana y
    # Patrimonial, el Modo Inspector y los dos simuladores pilares), sin la guía ni las tarjetas con foto del formato anterior.
    import insp_estacion as _ie
    _tit = dict(herr_titulos(), **{h[0]: h[3] for h in HERRAMIENTAS if h[0] not in herr_titulos()})
    herr = {k: v for k, v in HERR_INDICE.items() if k not in ('padre', 'guia', 'nota', 'icono')}
    NUMEROS_PAGINAS.append(dict(herr, archivo=NUMEROS_HERR, menu='Herramientas del Auditor', menu_archivo='sigue-el-dinero.html',
                                padre=('sigue-el-dinero.html', 'Números'), titulo='Herramientas del Auditor', lema='Las puertas interactivas de la plataforma',
                                icono='', sin_icono_lema=True,
                                entrada=('Haz tus propias cuentas con los mismos números de la plataforma. Cada puerta abre su propia página: '
                                         'dos observatorios, una estación ciudadana, el Modo Inspector y los dos simuladores.'),
                                estilos=list(_ie.ESTILOS),
                                secciones=[{'id': 'modulos', 'titulo': 'Las puertas del Auditor', 'texto': '', 'sin_cab': True, 'tarjetas': [],
                                            'bloque': _ie.puertas(_tit, lambda f: f in _tit)}]))
    # Las anclas de cuando todo vivia en esta pagina llevan a la suya.
    a['hash_a_pagina'] = dict({r[0]: r[1] for r in NUMEROS_PARTES}, decide='numeros-gasto-publico.html', deuda='numeros-cuentas-claras.html', revisa='numeros-cuentas-claras.html', numPeso='numeros-cuanto-dinero-es.html#numPeso',
                              presupuesto='numeros-presupuesto.html', ati='herramienta-calculadora.html')
    a['abrir_a_pagina'] = NUMEROS_ABRIR
    for viejo, nuevo, nombre, texto in NUMEROS_ANTES:
        REDIRECCIONES[viejo] = (nuevo, nombre, texto)


def pagina(a, sello):
    """La página, y si es de Servicios, con sus ligas a otras pestañas pasando por el
    Auditor (decisión del autor, 19-11-2026; servicios_fichas.por_auditor_html)."""
    import traslado
    if a['archivo'] in traslado.PRIVADAS:
        # Ronda 7: las portadas de la antigua Enciclopedia, solo para la administración (ni buscadores).
        a = dict(a, noindex=True)
    texto = _pagina(a, sello)
    if a.get('bento'):
        # Ronda 21 (pedido del autor: «quitar la imagen gris que está en el encabezado del Auditor»): sin la franja
        # de cabeza; el título de la página es el del hero del lienzo (auditor_bento.py).
        texto = re.sub(r'\n    <header class="apartado-cab[^"]*"[^>]*>.*?</header>\n', '\n', texto, count=1, flags=re.S)
        # Ronda 23 (25-11-2026, diseño «Solo barra lateral» del autor): una sola navegación, la barra lateral; sin la
        # barra superior del sitio, con el logo de favicon y el pie con los conteos de la base (auditor_bento.pie()).
        import auditor_bento
        texto = re.sub(r'\n  <!--carcasa-->.*?<!--/carcasa-->\n', '\n', texto, count=1, flags=re.S)
        texto = texto.replace('</head>', marca_google.identidad() + '</head>', 1)
        # Ronda 92: el pie va dentro del centro, sobre la imagen de fondo (la marca <!--avb-pie--> de auditor_bento.bloque()).
        texto, n_pie = re.subn(r'  <footer class="apartado-pie">.*?</footer>\n?', '', texto, count=1, flags=re.S)
        if n_pie != 1 or texto.count('<!--avb-pie-->') != 1:
            raise SystemExit('apartados.py: el Auditor no trae su pie o la marca <!--avb-pie--> donde colocarlo')
        texto = texto.replace('<!--avb-pie-->', auditor_bento.pie(sello).replace('\n', '\n    '), 1)
    if a['archivo'] not in traslado.PRIVADAS and a['archivo'] != 'administracion-codigos.html':
        # Ninguna liga pública a esas portadas: cada una va a su sustituta.
        texto = traslado.sin_privadas(texto)
    import servicios_fichas as sf
    origen = sf.pestana_de(a['archivo'])
    if origen == 'Planisferio':
        # 19-11-2026: lo que el Planisferio enseña abre en sus propias páginas, no en la
        # Enciclopedia (planisferio_espejo.py).
        import planisferio_espejo
        texto = planisferio_espejo.a_espejo(texto)
    if origen in ('Servicios', 'Planisferio', 'Comunidad', 'Noticiero'):
        # 19-11-2026: todas las pestañas. La liga lleva el modo del servicio o, si no,
        # el de la página a la que va (modos.py).
        import modos
        sid = a['archivo'][len('servicio-'):-len('.html')] if a['archivo'].startswith('servicio-') else None
        texto = sf.por_auditor_html(texto, origen, sf.FICHAS[sid]['auditor'][0][1] if sid in sf.FICHAS else None, modos.modo_pagina)
        if sid in sf.FICHAS:
            # Ronda 1 (22-11-2026): en la página de un servicio, cada pregunta al Inspector abre
            # el Inspector de ese servicio (servicios-revisa.html?s=<id>), con la misma pregunta y
            # la misma página por abrir: mismos datos, el servicio ya elegido.
            texto = texto.replace('href="%s?q=' % sf.SV_CHAT, 'href="%s?s=%s&amp;q=' % (sf.SV_REVISA, sid))
        elif origen == 'Servicios' and a['archivo'] not in (sf.SV_CHAT, sf.SV_RESP, sf.SV_REVISA):
            texto = sf.a_revisa(texto)
    if a['archivo'] in SIN_EMOJI:
        # Ronda 26D: Comunidad, el Ágora y la Biblioteca van sin emojis dentro de <main> (íconos de trazo). Lo que llega de
        # piezas compartidas (la liga al Auditor por modo, las tarjetas de los servicios) se limpia aquí, no en su origen.
        i, j = texto.find('<main'), texto.rfind('</main>')
        cuerpo = re.sub(r'(<span class="apartado-tarjeta-icono"[^>]*>)\s*' + EMOJI_RE + r'\s*(</span>)', r'\1\2', texto[i:j])
        cuerpo = re.sub(EMOJI_RE + r'[ \u00a0]?', '', cuerpo)
        texto = texto[:i] + cuerpo + texto[j:]
    if a['archivo'] == 'planisferio.html':
        # Ronda 31 (27-11-2026): el Planisferio va sin emojis dentro de <main>; las flechas y el cierre pasan a trazo.
        import planisferio as _pl
        texto = _pl.limpia(texto)
    if a['archivo'] in ('participa.html', 'agora.html') and 'data-puerta' not in texto:
        # Ronda 26D: «Cuéntanos lo que viste» vive en la columna de acciones cívicas del Ágora (agora_red()).
        raise SystemExit('apartados.py: %s ya no trae «Cuéntanos lo que viste»' % a['archivo'])
    if a['archivo'] == 'servicios.html':
        # Ronda 24 (25-11-2026): el logo de favicon, como en el Auditor, y sin emojis dentro de <main> (íconos de trazo).
        import auditor_bento
        i, j = texto.find('<main'), texto.rfind('</main>')
        cuerpo = texto[i:j].replace('<span class="apartado-lema">🔎 ', '<span class="apartado-lema">').replace(' ➔', ' ' + auditor_bento.ico('flecha', 14))
        cuerpo = re.sub(r'\s*<span class="apartado-lema"></span>|\s*<p class="apartado-entrada"></p>', '', cuerpo)  # Ronda 43
        texto = texto[:i] + cuerpo + texto[j:]
    # Ronda 24 (decisión del autor, 25-11-2026): los únicos montos de la plataforma son los de la tabla del Precio
    # Fundador (monetizacion.PRECIO_FUNDADOR), dentro de su marca. Uno fuera de ella detiene la generación.
    import monetizacion
    fuera = monetizacion.montos_fuera(texto) if ('MXN' in texto and a['archivo'] in ('servicios.html', 'herramienta-inspector-pregunta.html')
                                                or monetizacion.MARCA_PRECIO[0] in texto) else []
    if fuera:
        raise SystemExit('apartados.py: %s trae montos fuera de la tabla del Precio Fundador: %s' % (a['archivo'], ', '.join(fuera[:3])))
    if a['archivo'] in ('servicios.html', 'herramienta-inspector-pregunta.html'):
        # Ronda 24: sin las imágenes del formato anterior; la única editorial del Auditor es la de la entrada.
        import auditor_bento
        auditor_bento.sin_imagenes_viejas(a['archivo'], texto)
    return texto


def _traslado_migas(a, padre):
    """Las migas y la pestaña de una página de la antigua Enciclopedia (Ronda 7, traslado.py): Planisferio › su
    dimensión › …; la Biblioteca del Erario en Comunidad; Garantías cívicas en el Noticiero; las portadas, solo en la
    administración. Ninguna miga lleva a una portada privada."""
    import traslado
    marca = a.get('menu_archivo', a['archivo'])
    t = traslado.pestana(a['archivo'])
    if not t:
        return padre, marca
    sep = ' <span aria-hidden="true">›</span> '
    fuera = set(traslado.PRIVADAS) | {'participa.html', 'index.html'}
    cadena = [x for x in (a.get('padre'), a.get('padre2'), a.get('padre3')) if x and x[0] not in fuera]
    if t == 'Planisferio':
        d = traslado.dim_de(a['archivo'])
        nom = [x for x in _dimensiones() if x[0] == d][0][2]
        cab = [(PLANISFERIO, 'Planisferio'), (traslado.DIM_PAG % d, nom)]
        marca = PLANISFERIO
    elif t == 'Comunidad':
        cab = [('participa.html', 'Comunidad')] + ([] if a['archivo'] == 'diccionario.html' else [('diccionario.html', 'Biblioteca del Erario')])
        marca = 'participa.html'
    elif t == 'Noticiero':
        cab = [('noticias-relevantes.html', 'Noticiero')]
        marca = 'noticias-relevantes.html'
    else:
        cab = [('administracion-codigos.html', 'Administración')]
        marca = ''
    vistos, cad = set(), []
    for f, n in cab + cadena:
        if f not in vistos and f != a['archivo']:
            vistos.add(f)
            cad.append((f, n))
    return ''.join('<a href="%s">%s</a>%s' % (f, n, sep) for f, n in cad), marca


def _dimensiones():
    import planisferio
    return planisferio.DIMENSIONES


def _pagina(a, sello):
    nav = nav_de_pagina(a['archivo'], a.get('padre3'), a.get('cap_nav'))
    if nav:
        a = dict(a, pie_extra=nav, pie_corto=True)
    secciones = []
    for s in a['secciones']:
        if s.get('pagina'):
            continue  # pestana que abre su propia pagina (Agora, 10-10-2026)
        num = ('<span class="apartado-cap-num" aria-hidden="true">%d</span>' % s['num']) if s.get('num') else ''
        titulo = ('Capítulo %d. ' % s['num'] if s.get('num') else '')
        ayer = ''
        if s.get('ayer') and a.get('libro_pie'):
            # Desde el 10-10-2026 (Numeros) la franja va plegada, con su
            # llamado a la nota al pie del libro.
            rid, rnum = a['libro_ref'][:2]
            ayer = '''
        <details class="apartado-ayer-plegado">
          <summary>📘 Ayer y hoy: lo que explicaba el libro y lo que dice la ley vigente <sup class="apartado-libro-llamado"><a href="#nota-%d">[%d]</a></sup></summary>
          <div class="apartado-ayer">
            <div><span class="apartado-ayer-tit">📘 En el libro (1995)</span>%s</div>
            <div><span class="apartado-ayer-tit">📍 Hoy (2026)</span>%s</div>
          </div>
        </details>''' % ((rnum, rnum) + s['ayer'])
        elif s.get('ayer'):
            ayer = '''
        <div class="apartado-ayer">
          <div><span class="apartado-ayer-tit">📘 En el libro (1995)</span>%s</div>
          <div><span class="apartado-ayer-tit">📍 Hoy (2026)</span>%s</div>
        </div>''' % s['ayer']
        bloque = ('\n        <div class="apartado-bloque">\n        %s\n        </div>' % s['bloque']) if s.get('bloque') else ''
        if s.get('sin_cab'):
            cab = '\n        <h2 class="sr-only" id="%s-tit">%s</h2>' % (s['id'], s['titulo'])
        elif s['titulo']:
            cab = '''
        <div class="apartado-seccion-cab">%s
          <h2 class="apartado-seccion-titulo" id="%s-tit">%s<span class="sr-only">%s</span>%s</h2>
          <p class="apartado-seccion-texto">%s</p>
        </div>''' % ((('\n          <p class="apartado-seccion-pre">%s</p>' % s['pre']) if s.get('pre') else ''),
                     s['id'], num, titulo, s['titulo'], s['texto'])
        else:
            cab = ''
        if s.get('mosaico'):
            # Tarjetas en mosaico, del tamano de las pestanas de Datos,
            # Aprende y Participa (Presupuesto, 11-10-2026): cada una abre
            # su pagina. Van antes de la franja «Ayer y hoy».
            mosaico = ('\n        <nav class="apartado-pestanas %s" aria-label="%s">\n%s\n        </nav>' % (
                s['mosaico'], esc_attr(s['titulo']), '\n'.join(
                    '          <a class="apartado-pestana apartado-pestana-pagina" href="%s">'
                    '<span class="apartado-pestana-ico" aria-hidden="true">%s</span>'
                    '<span class="apartado-pestana-tx"><b>%s</b><small>%s</small></span></a>' % (t[3], t[0], t[1], t[6])
                    for t in s['tarjetas'])))
            secciones.append('''      <section class="apartado-seccion" id="%s" aria-labelledby="%s-tit">%s%s%s
      </section>''' % (s['id'], s['id'], cab, mosaico, ayer))
            continue
        secciones.append('''      <section class="apartado-seccion%s" id="%s"%s%s>%s%s%s%s
      </section>''' % (' apartado-seccion-modulos' if s.get('modulos') else (' apartado-panel' if a.get('pestanas') else ''),
                       s['id'], (' aria-labelledby="%s-tit"' % s['id']) if cab else ' aria-label="Herramientas"',
                       ' role="tabpanel"' if a.get('pestanas') else s.get('atr', ''), cab, ayer, bloque,
                       ('\n        <div class="apartado-rejilla%s">\n%s\n        </div>' % (
                           ' apartado-rejilla-modulos' if s.get('modulos') else (' herr-rejilla' if s.get('sin_cab') else ''),
                           '\n'.join(tarjeta(t, s.get('modulos'), s.get('auto')) for t in s['tarjetas'])))
                       if s['tarjetas'] else ''))

    if a.get('pestanas'):
        def boton(s):
            if s.get('pagina'):
                return ('          <a class="apartado-pestana apartado-pestana-pagina" id="pestana-%s" href="%s">'
                        '<span class="apartado-pestana-ico" aria-hidden="true">%s</span>'
                        '<span class="apartado-pestana-tx"><b>%s</b><small>%s</small></span></a>'
                        % ((s['id'], s['pagina']) + s['pestana'])).replace('<small></small>', '')
            return ('          <a class="apartado-pestana" role="tab" id="pestana-%s" href="#%s" aria-controls="%s" aria-selected="false">'
                    '<span class="apartado-pestana-ico" aria-hidden="true">%s</span>'
                    '<span class="apartado-pestana-tx"><b>%s</b><small>%s</small></span></a>'
                    % ((s['id'], s['id'], s['id']) + s['pestana']))
        pista = '\n      <p class="apartado-pestanas-pista" id="pestanasPista">%s</p>' % a.get('pista', 'Elige una pestaña para abrir su contenido.')
        if any(s.get('grupo') for s in a['secciones']):
            # Tarjetas en grupos con su titulo (Gasto publico, 12-10-2026);
            # todas abren su pagina.
            grupos = []
            for s in a['secciones']:
                if s.get('grupo') or not grupos:
                    grupos.append((s.get('grupo', ''), []))
                grupos[-1][1].append(boton(s))
            en_pagina = ''.join('''
      <h2 class="apartado-pestanas-grupo">%s</h2>
      <nav class="apartado-pestanas" aria-label="%s">
%s
      </nav>''' % (g, esc_attr(re.sub(r'^\W+', '', g)), '\n'.join(b)) for g, b in grupos).lstrip('\n') + pista
        else:
            en_pagina = '''      <nav class="apartado-pestanas" role="tablist" aria-label="Pestañas de esta página"%s>
%s
      </nav>%s''' % (' data-primera="1"' if a.get('primera') else '', '\n'.join(boton(s) for s in a['secciones']), pista)
    elif len(a['secciones']) > 1 and not a.get('sin_saltos'):
        saltos = '\n'.join('          <a href="#%s">%s%s</a>' % (
            s['id'], ('<span class="apartado-cap-num" aria-hidden="true">%d</span>' % s['num']) if s.get('num') else '',
            a['saltos'][s['id']] if isinstance(a.get('saltos'), dict) else s.get('salto') or s['titulo'])
            for s in a['secciones'] if not a.get('saltos') or s['id'] in a['saltos'])
        en_pagina = '''      <nav class="apartado-saltos" aria-label="En esta página">
          <span class="apartado-saltos-tit">En esta página:</span>
%s
      </nav>''' % saltos
    else:
        en_pagina = ''
    if a.get('en_pagina'):
        # Ronda 33: una página puede traer su propio índice de secciones (el Noticiero, en columnas de diario).
        en_pagina = a['en_pagina']
    nota = ('<a class="apartado-nota" data-finanzas href="planisferio-dim-financiera.html">📖 Qué son las finanzas públicas y qué encontrarás aquí</a>'
            if a.get('nota') else '')
    guia = GUIA if a.get('guia') else ''
    guia_abajo = ''
    if a.get('guia') == 'abajo':
        guia, guia_abajo = '', '\n\n      ' + GUIA
    if a.get('libro_pie'):
        # Desde el 10-10-2026 (Numeros) la nota del libro va al pie de la
        # pagina, como nota con su numero, ligada al compendio de fuentes,
        # al glosario y al diccionario (decision del autor).
        guia_abajo += ('\n\n      ' + a['cierre'] if a.get('cierre') else '') + '\n\n      ' + libro_pie(a)
    elif a.get('cierre'):
        guia_abajo += '\n\n      ' + a['cierre']
    elif a.get('libro_ref'):
        # Desde el 09-10-2026 la nota del libro ya no es un recuadro en la
        # pagina (decision del autor): es un enlace bajo la entrada que la
        # abre en la ventana lateral (apartados.js, data-libro).
        nota = (nota + ' ' if nota else '') + libro_enlace(a)
    elif a.get('libro'):
        guia = (guia + '\n      ' if guia else '') + libro_html(a)
    estilos = ''.join('\n  <link rel="stylesheet" href="assets/auditor/css/%s?v=%s">' % (css, sello) for css in a.get('estilos', []))
    scripts = ''.join('\n  <script src="assets/auditor/js/%s?v=%s"></script>' % (js, sello) for js in a.get('scripts', []))
    titulo_doc = a.get('titulo_doc') or '%s · Auditavisión' % re.sub('<[^>]+>', '', a['menu'])
    descripcion = a.get('descripcion') or re.sub('<[^>]+>', '', a['entrada'])
    # Ronda 71 (09-12-2026): las páginas pilar dicen a los buscadores su título y su descripción de seo.py (dentro de los
    # largos que Google enseña), y suman al pie sus preguntas frecuentes con los mismos textos en sus datos estructurados.
    import seo
    if seo.meta(a['archivo']):
        titulo_doc, descripcion = seo.meta(a['archivo'])
    seo_faq, seo_ld = seo.bloques(a)
    padre = ('<a href="%s">%s</a> <span aria-hidden="true">›</span> ' % a['padre']) if a.get('padre') else ''
    if (a.get('menu_archivo', a['archivo']) in ENCICLO_MARCAN and a['archivo'] != ENCICLOPEDIA
            and (a.get('padre') or (None,))[0] != ENCICLOPEDIA):
        padre = '<a href="%s">Enciclopedia</a> <span aria-hidden="true">›</span> %s' % (ENCICLOPEDIA, padre)
    # La Enciclopedia vive en Comunidad desde el 02-11-2026: sus migas lo dicen.
    if ENCICLOPEDIA in padre and 'participa.html' not in padre:
        padre = '<a href="participa.html">Comunidad</a> <span aria-hidden="true">›</span> ' + padre
    for nivel in ('padre2', 'padre3'):
        if a.get(nivel):
            padre += '<a href="%s">%s</a> <span aria-hidden="true">›</span> ' % a[nivel]
    # Cada pagina de la Enciclopedia se pregunta al Auditor en su modo (29-10-2026).
    import modos
    if a['archivo'] != ENCICLOPEDIA and (ENCICLOPEDIA in padre or a['archivo'] in modos.ENCICLOPEDIA_EXTRA
                                         or __import__('traslado').dim_de(a['archivo']) or a['archivo'] in modos.MODO_FIJO):
        migas = re.sub(r'<[^>]+>', '', padre + a['menu'])
        enl_auditor = modos.enlace(a['archivo'], migas, re.sub('<[^>]+>', '', a['menu']))
        if a.get('auditor_pie'):
            # Ronda 94: en los simuladores el botón al Auditor va al pie, en la marca <!--auditor-pie-->; arriba queda la cuenta.
            if '<!--auditor-pie-->' not in a.get('pie_extra', ''):
                raise SystemExit('%s pide el botón del Auditor al pie y su pie no trae la marca <!--auditor-pie-->' % a['archivo'])
            a = dict(a, pie_extra=a['pie_extra'].replace('<!--auditor-pie-->', enl_auditor))
        elif a.get('auditor_bloque'):
            # Ronda 95: en las estaciones el botón al Auditor es parte de su único puente, al pie del bloque.
            if sum(x.count('<!--auditor-pie-->') for x in secciones) != 1:
                raise SystemExit('%s pide el botón del Auditor en su puente y su bloque no trae una sola marca <!--auditor-pie-->' % a['archivo'])
            secciones = [x.replace('<!--auditor-pie-->', enl_auditor) for x in secciones]
        else:
            nota = (nota + ' ' if nota else '') + enl_auditor
    # Ronda 56 (01-12-2026, decisión del autor): toda herramienta interactiva dice de qué servicio es y lo que gasta
    # revisarla en el Modo Inspector (servicios_planes.PORTAL y la tabla del Precio Fundador: ningún número aquí). La
    # liga pasa por el Auditor, en modo Inspector y con la pregunta lista: no gasta un token hasta confirmarla.
    if herr_servicio(a['archivo']):
        nota = (nota + ' ' if nota else '') + herr_servicio(a['archivo'])
    # Ronda 7 (22-11-2026): la Enciclopedia se volvió Planisferio. Las migas y la pestaña salen del traslado.
    padre, marca = _traslado_migas(a, padre)
    cab_clase, cab_estilo = 'apartado-cab', ''
    if a.get('fondo') and a.get('rubro') in CAB_LIMPIA and not a.get('foto_clase'):
        # Ronda 83: Megaobras y Costo Ambiental llevan el encabezado limpio de las páginas recientes (sin foto ni insignia).
        cab_clase += ' herr-limpia rubro-%s' % a['rubro']
        a = dict(a, icono_cab='')
    elif a.get('fondo'):
        cab_clase += ' herr-cab herr-foto rubro-%s' % a['rubro'] + (' ' + a['foto_clase'] if a.get('foto_clase') else '')
        nota = '<span class="herr-cab-credito">Imagen ilustrativa</span>' + nota
    if a.get('cab_extra'):
        cab_clase += ' ' + a['cab_extra']
    if a.get('cab_bloque'):
        # Ronda 26D: un bloque propio dentro del encabezado (el buscador de la Biblioteca).
        nota += a['cab_bloque']
    pie_extra = ('\n\n      ' + a['pie_extra']) if a.get('pie_extra') else ''
    if a['archivo'] == seo.PRED:
        # Ronda 96: la banda de cierre del simulador del predial, antes de sus preguntas frecuentes.
        pie_extra += '\n\n      ' + seo.cierre_predial()
    if seo_faq:
        pie_extra += '\n\n      ' + seo_faq + seo_ld
    entrada = a['entrada']
    if a.get('cajon'):
        # Boton 📖 al final de la entrada: abre su plantilla en la ventana
        # lateral (como el de «Auditoria en imagenes» en la portada).
        c = a['cajon']
        cabeza, ultima = entrada.rsplit(' ', 1)
        entrada = cabeza + ' <span class="apartado-cajon-ancla">' + ultima + (' <button type="button" class="hero-nota-btn apartado-cajon-btn" data-cajon="%s" data-cajon-hash="%s" data-cajon-tit="%s" '
                    'title="%s" aria-label="%s" aria-haspopup="dialog">📖</button></span>' % (c['id'], c['hash'], c['titulo_id'], c['boton'], c['boton']))
        nota += '<template id="%s">%s</template>' % (c['id'], c['html'])
    redirige = ''
    if a.get('hash_a_pagina'):
        # Anclas viejas que ahora son paginas: se mandan antes de pintar.
        # Una clave 'prefijo-*' lleva cualquier ancla con ese prefijo a su
        # pagina, conservando el ancla (las columnas, #col-<id>).
        redirige = ('\n  <script>(function () { var m = %s, h = location.hash.slice(1); '
                    'if (m[h]) { location.replace(m[h] + (/[?#]/.test(m[h]) ? \'\' : location.search)); return; } '
                    'for (var k in m) if (k.slice(-1) === \'*\' && h && h.indexOf(k.slice(0, -1)) === 0) { location.replace(m[k] + \'#\' + h); return; } '
                    '})();</script>' % json.dumps(a['hash_a_pagina']))
    if a.get('redirige'):
        # Un guion propio para mandar ligas viejas (Servicios, 11-11-2026).
        redirige += '\n  ' + a['redirige']
    if a.get('abrir_a_pagina'):
        # ?abrir=eb-bloque (Numeros, 11-10-2026): la tarjeta de ese bloque ya
        # vive en otra pagina; se manda alla con el mismo ?abrir.
        redirige += ('\n  <script>(function () { var m = %s, b = new URLSearchParams(location.search).get(\'abrir\'); '
                     'if (b && m[b]) location.replace(m[b]); })();</script>' % json.dumps(
                         {k: v for k, v in a['abrir_a_pagina'].items() if not v.startswith(a['archivo'] + '?')}))

    return '''<!DOCTYPE html>
<!-- Página generada por herramientas/apartados.py: no la edites a mano. -->
<html lang="es" data-theme="light">
<head>
  <meta charset="UTF-8">
  {csp}
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{titulo_doc}</title>
  <meta name="description" content="{descripcion}">
{sociales}
  <meta name="theme-color" content="#0b2a63">
  <meta name="color-scheme" content="light">
  {favicon}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400&family=Source+Serif+4:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/auditor/css/auditavision.css?v={sello}">
  <script src="assets/auditor/js/iconos.js?v={sello}"></script>
  <script src="assets/auditor/js/acceso.js?v={sello}"></script>
  <script src="assets/auditor/js/tokens.js?v={sello}"></script>
  <script src="assets/auditor/js/volver-auditor.js?v={sello}" defer></script>
  <link rel="stylesheet" href="assets/auditor/css/civico.css?v={sello}">
  <link rel="stylesheet" href="assets/auditor/css/apartados.css?v={sello}">
  <link rel="stylesheet" href="assets/auditor/css/puerta.css?v={sello}">{estilos}{redirige}
</head>
<body data-pagina="apartado"{body_clase}>
{cabecera}

  <main class="apartado" id="contenido">
    <header class="{cab_clase}"{cab_estilo}>
      <div class="apartado-ancho">
        <nav class="apartado-migas" aria-label="Estás en"><a href="index.html">Inicio</a> <span aria-hidden="true">›</span> {padre}<span>{menu}</span></nav>
        <span class="apartado-lema">{icono}{lema}</span>
        <h1 class="apartado-titulo">{titulo}</h1>
        <p class="apartado-entrada">{entrada}</p>
        {nota}
      </div>
    </header>

    <div class="apartado-ancho apartado-cuerpo">
{antes}{en_pagina}
      {guia}
{secciones}{guia_abajo}{pie_extra}
    </div>
  </main>

  <footer class="apartado-pie">
    <div class="apartado-ancho">
{volver}      <a class="apartado-volver" href="aviso-de-privacidad.html">🔒 Aviso de privacidad</a>
      <a class="apartado-volver" href="derecho-de-replica.html">✉️ Derecho de réplica</a>
      <span class="apartado-pie-txt">Auditavisión · Toda cifra lleva su fuente oficial. Versión publicada: <b>{sello}</b></span>
    </div>
  </footer>

  <script src="assets/auditor/js/apartados.js?v={sello}"></script>
  <script src="assets/auditor/js/comunidad.js?v={sello}"></script>{scripts}
</body>
</html>
'''.format(body_clase=' class="avb-pagina"' if a.get('bento') else ((' class="%s"' % a['body_clase']) if a.get('body_clase') else ''), csp=seguridad.meta(), titulo_doc=titulo_doc, descripcion=esc_attr(descripcion), favicon=FAVICON, sello=sello,
           sociales=sociales(a['archivo'], titulo_doc, descripcion) + ('\n  <meta name="robots" content="noindex, nofollow">' if a.get('noindex') else ''),
           cabecera=cabecera(marca, sello, a['archivo']), menu=a['menu'],
           volver='' if a.get('pie_corto') else (
               '      <a class="apartado-volver" href="index.html">← Volver al auditor</a>\n'
               '      <a class="apartado-volver apartado-indice" href="indice.html">🗂️ Índice general</a>\n'),
           padre=padre, cab_clase=cab_clase, cab_estilo=cab_estilo, pie_extra=pie_extra, redirige=redirige, icono='' if a.get('sin_icono_lema') else a['icono'] + ' ', lema=a['lema'],
           titulo=(('<span class="herr-cab-ico" aria-hidden="true">%s</span><span class="herr-cab-tit">%s</span>' % (a['icono_cab'], a['titulo']))
                   if a.get('icono_cab') else a['titulo']), entrada=entrada, nota=nota, en_pagina=en_pagina, guia=guia, guia_abajo=guia_abajo, scripts=scripts, estilos=estilos, antes=(a['antes'] + '\n\n') if a.get('antes') else '',
           secciones='\n\n'.join(secciones)).replace('\n        <span class="apartado-lema"></span>', '')   # Ronda 52: una página sin lema no deja su pastilla vacía


# Indice general (entrega 2 de la propuesta de Astra, 10-10-2026): todo lo
# que tiene la plataforma en una sola pagina, por pestana y por tema, con la
# metodologia y las novedades. Se arma solo con las listas de este archivo y
# de auditorias.py: al agregar una pagina ahi, aparece aqui.
NOVEDADES = [
    ('03-11-2026', 'La deuda de los municipios llega al Planisferio y a la Enciclopedia: lo que cada uno pagó por sus créditos y pidió prestado en 2024, según su propia cuenta al INEGI. Es lo que pagó, no lo que debe: su saldo lo publica Hacienda y sigue pendiente, con el nombre de quien lo debe.'),
    ('03-11-2026', 'Nuestro duodécimo pilar: la base de datos es un pilar de transparencia. No dependemos de solicitudes que solo ve quien las pide: armamos la transparencia con lo que se publica para todos, con la huella digital de cada documento, las cuentas rehechas y lo que falta en el Registro de pendientes, con el nombre de quien lo debe. La página de los pilares explica, paso por paso, cómo entra una cifra a la plataforma.'),
    ('02-11-2026', 'El mapa del dinero: el mapa de las 32 entidades suma dos capas que puedes operar. «No cuadra» compara lo que cada estado dice que recibió con lo que la Federación dice que le pagó, y «Obras con alerta ambiental» cuenta los proyectos del mapa ambiental en cada estado. El Auditor abre cada capa directo («mapa de la deuda»). La Mesa de redacción sigue además a ocho medios por su nombre y junta la misma historia cuando varios la cuentan. Servicios suma «A quién servimos» y la revisión de un proveedor.'),
    ('29-10-2026', 'El índice general sigue ahora el orden de las pestañas: el Auditor Virtual con sus cuatro modos, la Enciclopedia (Números, sus Herramientas, Datos y Aprende), Comunidad y Noticias, con sus tres páginas y sus secciones. Al final, las investigaciones por tema y cómo verificamos.'),
    ('28-10-2026', 'Noticias se rehace como periódico: Auditavisión Noticias. Separa la noticia (lo que pasó y lo que consta) de la opinión (la Columna del Erario, nuestro argumento con documentos) y suma cuatro secciones: Seguimiento, con los casos abiertos y lo que falta para cerrarlos; la Mesa de redacción, con los titulares que estamos jalando, sin verificar; la Agenda del erario, con las fechas que fija la ley, y Cómo trabajamos, el método del rumor al documento. Y el verificador ahora te dice quién aparece en la nota y te lleva a su estado de cuenta y su salud financiera.'),
    ('28-10-2026', 'El Modo Inspector suma su séptima aplicación: Nepotismo y parentesco. Elige un parentesco («mi cuñado», «mi suegra») y ve qué grado es y qué ley lo alcanza: darle una plaza, un contrato o su cargo en la elección. Trae el árbol de grados, cómo se investiga un cargo y por qué un apellido igual no prueba nada. Y en el chat del Auditor pregúntale «¿mi cuñado puede trabajar en mi oficina?». En Noticias, además, ya puedes verificar una noticia, proponernos una nota y leer las réplicas y posturas.'),
    ('28-10-2026', 'Noticias es ahora la cuarta pestaña del menú, junto a Auditor Virtual, Enciclopedia y Comunidad. Estrena «Al momento»: notas breves de lo que está pasando, con su fecha, lo que consta en el documento oficial y lo que falta probar, la cuenta con números redondos, nuestros datos y el glosario. La primera: el IMSS acota la Modalidad 40, cotejada contra el Diario Oficial del 21 de octubre.'),
    ('27-10-2026', 'Derecho de réplica: si una columna, una ficha o una respuesta del Auditor te alude con un dato inexacto o falso, tu aclaración se publica gratis, íntegra y sin comentarios, como manda la ley. La nueva página dice cómo pedirla, en qué plazos y nuestras reglas con la prensa y con las personas privadas. Es además el décimo de nuestros pilares.'),
    ('27-10-2026', 'El dictamen cambia de nombre: ahora es el «Dictamen cívico independiente». Dice lo mismo que antes: es el respaldo documental de una respuesta, no un peritaje ni un documento con validez ante una autoridad. También hay aviso de privacidad, al pie de cada página.'),
    ('26-10-2026', 'Auditoría en imágenes llega a 22 investigaciones. Se integran las 13 megaobras y rescates individuales (Agronitrogenados, Grupo Fertinal, Estela de Luz, Búnker de Seguridad, Refinería Bicentenario en Tula, Enciclomedia, FOBAPROA-IPAB y FARAC carretero, junto a Tren Maya, Dos Bocas, AIFA, Tren Interurbano y Megafarmacia), el panorama de Inversión y Megaobras en seis sexenios y cuatro investigaciones actuales: el presupuesto y los contratos bajo revisión en el INE, el proyecto de gas en Guaymas y la Gaceta Parlamentaria de Sonora, las compras de medicamentos y contratos del IMSS en ComprasMX, y la aprobación de la Ley de Ingresos 2027 con el techo de deuda y la nota BBB.'),
    ('26-10-2026', 'Contratos públicos: los 215 mil contratos que el gobierno federal y los gobiernos que usan ComprasMX reportaron en los expedientes de 2025 y 2026. Pregúntale al Auditor «contratos de Laboratorios Pisa» o «¿a quién le compra el IMSS?» y te dice cuántos contratos, por cuánto, cuánto fue por adjudicación directa y la liga de cada uno. Y cruzamos a todos los proveedores con la lista negra del SAT.'),
    ('26-10-2026', 'Nuestros pilares: la nueva página dice en nueve puntos qué es Auditavisión, el periodista virtual del gasto público: que la verdad sea incómoda no la vuelve falsa, evidencia con folio, contrapeso y no propaganda, y reconocimiento a quienes hacen periodismo. Y ya puedes seguir un caso: en cada columna de Noticias relevantes, «🔔 Seguir este caso» te avisa cuando la actualizamos con un documento nuevo.'),
    ('26-10-2026', 'Verificamos Guaymas: el terreno del proyecto de gas AMIGO, cotejado. La Secretaría de Energía habla de 41.7 hectáreas, no de 54; el contrato de comodato no está publicado y queda pendiente a cargo del Gobierno de Sonora; la obra está detenida por amparos. El caso también entra a Crisis ambientales, con el presupuesto de la ASEA en el Auditor ambiental.'),
    ('26-10-2026', 'Verificamos sigue el dinero: cada caso trae «Lo que sigue» (el voto, el Diario Oficial o el informe que falta revisar), y el Auditor ya reconoce a las empresas contratistas. Escribe «Cyber Robotic Solutions» o «Cajas Graf» y te dice qué consta en documentos, y dónde ver sus contratos, si está sancionada o si la autoridad la ha señalado. Nueva columna: medicinas y ventiladores del IMSS.'),
    ('26-10-2026', 'Verificamos, en Noticias relevantes: lo que circula en redes, cotejado afirmación por afirmación contra el documento oficial. Tres primeras: la Ley de Ingresos 2027 (deuda y perdón de multas), la baja de la calificación de México por HR Ratings y la renuncia de la presidenta del INE. Pregúntale al Auditor «¿es cierto que perdonaron multas a grandes contribuyentes?» y te muestra qué consta, qué tiene matices y qué solo dice la prensa; el dictamen trae el cotejo completo.'),
    ('24-10-2026', 'Noticias relevantes, en el chat del Auditor Virtual. Escribe el nombre de un personaje («García Luna», «¿quién es Omar García Harfuch?», «noticias de Elba Esther Gordillo») y te muestra lo que la plataforma pudo sostener con documentos, con sus cifras y su fuente, y también lo que circula sin pruebas y por qué se quedó fuera. Para buscar más, te deja las búsquedas listas en portales oficiales y en las noticias, marcadas como sin verificar, y la liga a Contrasta una nota.'),
    ('24-10-2026', 'Las aplicaciones que usas dentro del Auditor Virtual ya traen «Generar dictamen»: dice qué hace la aplicación, de qué documentos oficiales salen sus datos y el enlace para repetir tu cuenta. Y el chat lee mejor tu ingreso: «gano 15 mil y tengo 2 hijos» usa los 15 mil, «8 mil a la quincena» se cuenta como 16 mil al mes (con la operación a la vista), y si dices Uber, Airbnb, renta o RESICO, la calculadora abre en ese régimen.'),
    ('24-10-2026', 'El Auditor Virtual ya abre las cuatro herramientas. Además del Modo Inspector y de Inversión y Megaobras, ahora usas desde el chat las seis aplicaciones de Costo Ambiental y las cinco de la Calculadora Cívica. Dile «gano 15 mil al mes, ¿cuánto me retienen?» y abre tu estado de cuenta con tu ingreso ya puesto. Y cuando la plática toca el Tren Maya, Dos Bocas, el huachicol o el Ramo 33, te ofrece su investigación en imágenes.'),
    ('24-10-2026', 'Una sola Enciclopedia. La plataforma antigua se fusionó con Auditavisión: lo que servía ya vivía aquí con su fuente, y su dirección te trae a la pestaña Enciclopedia. De ella rescatamos cinco temas, cotejados contra la ley vigente: en Poder Judicial, los cuatro caminos para defender la Constitución, los recursos del amparo con sus plazos y cuándo llega un caso a la Suprema Corte; en Poder Legislativo, el proceso electoral etapa por etapa y cómo evaluar a una candidata o candidato. También los contesta el chat del Auditor.'),
    ('24-10-2026', 'La salud financiera de cada megaobra, en el chat del Auditor: su estado de resultados básico (ingresos, costos y gastos, ganancia bruta, intereses, resultado neto e inversión), en verde lo que suma y en rojo lo que resta, en pesos de su año y en pesos de hoy con el mismo INPC de la máquina del tiempo del peso. Y donde no hay mapa, el chat te lleva al simulador en vivo ya filtrado por la industria y el sexenio de la obra.'),
    ('24-10-2026', 'Inversión y Megaobras entra al chat del Auditor Virtual. Pregúntale por el Tren Maya, Dos Bocas, el AIFA, el FOBAPROA o cualquiera de las 13 obras y rescates: cuánto se aprobó, cuánto costó, su sobrecosto, si gana o pierde al año y qué dijo la ASF, cada cifra con su chip y su documento. También en qué invirtió cada presidente, cuál tiene más sobrecosto o pierde más, dos obras o dos sexenios frente a frente y las cuatro cifras del total. Cada respuesta lleva a la ficha y la cuenta de la obra, al estado de cuenta de su presidente, a la salud financiera de la dependencia a cargo y a los portales oficiales, y sus cinco aplicaciones se abren ahí mismo con «▶️ Úsala aquí».'),
    ('24-10-2026', 'El Modo Inspector entra al chat del Auditor Virtual. Sus seis aplicaciones se usan sin salir de la plática: escríbele un RFC o un nombre y te dice si está en la lista negra del SAT; pégale un folio y comprueba el estado de cuenta; la liga de una nota y la contrasta; pídele el diagnóstico de un ente («diagnóstico de Pemex»), un expediente de la ASF («expediente de Segalmex») o una investigación a la medida. La aplicación se abre dentro de la respuesta con «Úsala aquí», y cada respuesta que lleva a una de ellas trae su tarjeta.'),
    ('24-10-2026', 'La Biblioteca del Erario Público, al día. Referencias suma 28 fichas, de la [126] a la [153]: los acuerdos del INE de la elección judicial y del Proceso Electoral 2026-2027, en una familia nueva «Elecciones e INE»; los estados financieros del IPAB; los estados de actividades de la Cuenta Pública del Tren Maya, el AIFA, Birmex y el Gobierno Federal; las bases de datos abiertas del PEF 2026 y del proyecto 2027, la cartera de Obra Pública Abierta, CONAPO, el padrón del SAT, la AFAC, el FIX de Banxico y los informes de la ASF sobre el NAICM y la Estela de Luz. El Diccionario suma cinco términos: los tres presupuestos, la clasificación funcional del gasto, el pasivo contingente, el Proceso Electoral Federal 2026-2027 y el estado de actividades. Fe de erratas: el Presupuesto de Egresos 2026 se publicó en el DOF el 21 de noviembre de 2025, no el 28.'),
    ('24-10-2026', 'En Números, Presupuesto queda en seis tarjetas: la primera es Los tres presupuestos (del Estado, nacional y social), que se mudó desde Gasto público, y le siguen Cuánto dinero es, Los 16 orígenes del ingreso, ¿A qué equivale?, El camino del dinero y el Paquete Económico 2027. Su página y sus cifras no cambian.'),
    ('24-10-2026', 'Comunidad queda en tres tarjetas: Ágora cívica, Garantías cívicas y Donaciones. La antigua Participa se fundió con el botón «📢 Cuéntanos lo que viste» de la cabecera, que abre su cajón con las cinco rutas: algo raro con el dinero público, un dato mal, un tema para investigar, compartir el Estado de Cuenta y la fe de erratas. El Pase del Auditor Cívico se retira: la plataforma se sostendrá con donaciones o con los Servicios de investigación.'),
    ('24-10-2026', 'Cada estado y cada municipio tiene sus cuatro documentos en su ficha técnica: estado de cuenta, salud financiera, dictamen y un contador en vivo de lo que le llega al día, por hora y por segundo, con su operación a la vista. Y al Auditor ya le puedes preguntar «Zapopan, Jalisco».'),
    ('24-10-2026', 'El Auditor Virtual abre cualquier estado de cuenta: el tuyo cívico, el ambiental (antes «Tu ticket en negativo»), el de cada presidente, la diputación federal y local, la senaduría, la Corte, tu estado y tu municipio. Y al pie de cada respuesta te ofrece el mapa, el reloj, el tablero o la fiscalización que vienen al caso, ya con tu estado elegido.'),
    ('24-10-2026', 'Las Grandes investigaciones son el Modo Inspector: una sola página con sus seis aplicaciones y una imagen nueva. Las migas de cada aplicación llevan directo a ella.'),
    ('24-10-2026', 'El Auditor Virtual se rediseña: un solo logo, respuestas con más aire y la fuente en su panel, preguntas de ejemplo que cambian solo cuando tú quieres, y los botones Regresar y Limpiar. Tu plática se guarda mientras navegas, y desde la página a la que te llevó una respuesta puedes volver al Auditor. El Modo Inspector queda con sus Grandes investigaciones.'),
    ('23-10-2026', 'Las imágenes de la portada abren el chat del Auditor con la pregunta de cada investigación escrita: al enviarla, te contesta y te lleva a su página. Las nueve investigaciones tienen además su capítulo, «Auditoría en imágenes», en los Expedientes de casos de la ASF del Modo Inspector.'),
    ('23-10-2026', 'La pestaña Auditor Virtual abre directo en Pregúntale al Auditor. Junto a «Cómo platicar conmigo» está el botón «Herramientas», con las cuatro: Modo Inspector, que lleva a las Grandes investigaciones, Costo Ambiental, Calculadora Cívica e Inversión y Megaobras.'),
    ('23-10-2026', 'El menú queda en tres pestañas: Auditor Virtual, con las herramientas; Enciclopedia, que junta Números, Datos y Aprende; y Comunidad, la antigua Participa, donde la tarjeta Comunidad se llama ahora Participa. Ningún enlace cambia de dirección.'),
    ('23-10-2026', 'El Poder Judicial y el Poder Legislativo viven en Datos, cada uno con su portada y una página por tema: quién es quién, la Suprema Corte, los sueldos, el presupuesto, la elección judicial y cómo decide; las Cámaras, el calendario, las elecciones y los congresos de los estados. Pregúntale al Auditor contesta sobre los dos.'),
    ('23-10-2026', 'Cada respuesta de Pregúntale al Auditor trae «Saber más», que abre la página donde está el dato, y «Generar dictamen», que abre el dictamen sellado (hoy «Dictamen cívico independiente») en su propia página.'),
    ('23-10-2026', 'Pregúntale al Auditor es el auditor de toda la plataforma: contesta como chat con las cifras de Números y de Datos, cada una con su fuente, y verifica lo que «dicen» o la liga de una nota contra el documento oficial.'),
    ('22-10-2026', 'Costo Ambiental se reestructura: la parte informativa pasa a Datos → Medio ambiente, en nueve páginas, y la herramienta se queda con sus aplicaciones.'),
    ('22-10-2026', 'Calculadora Cívica: Tu estado de cuenta se abre en cuatro páginas (tu ingreso, lo que te retienen, a dónde va cada peso y tu estado de cuenta), y el Estado de cuenta administrativo pasa a ser su quinta aplicación.'),
    ('21-10-2026', 'Expedientes de casos de la ASF reúne lo que encontró la Auditoría Superior: cada capítulo abre su propia página, del monto por aclarar a quién más fiscaliza.'),
    ('21-10-2026', 'Inversión y Megaobras queda en cuatro aplicaciones, y Contrasta una nota lee la liga, da un veredicto con semáforo y lo sella.'),
    ('20-10-2026', 'Los emojis se ven ahora como íconos de trazo de un solo color en toda la plataforma.'),
    ('16-10-2026', 'Costo Ambiental e Inversión y Megaobras abren cada aplicación en su propia página.'),
    ('13-10-2026', 'Calculadora Cívica: Tú contra ellos y El reloj de la deuda en su propia página.'),
    ('12-10-2026', 'Números: el Paquete Económico 2027 se abre en diez páginas, el Estado de Cuenta Cívico se llama Contexto dimensional y se abre en seis, y «El peso en el tiempo» del Radar se parte en tres.'),
    ('11-10-2026', 'Datos abiertos e Informes oficiales abren su propia página, y cada tarjeta, la suya: las descargas en CSV, la base municipal del INEGI, los informes de la Cuenta Pública y el diccionario de datos.'),
    ('11-10-2026', 'Nueva página de Donaciones en Participa: una alcancía que se llena a la vista de todos con cada donativo, y unas cuentas claras de lo que entra y lo que sale. El canal para donar se abre con el lanzamiento.'),
    ('11-10-2026', 'Garantías cívicas se parte en cuatro páginas, como Comunidad: la brújula que te dice a qué puerta tocar, las seis puertas oficiales, tus diez garantías y el reto ¿Mito o realidad?'),
    ('11-10-2026', 'Comunidad ya no se despliega en Participa: abre su página, con cinco tarjetas, y cada una abre la suya: algo raro con el dinero público, un dato mal, un tema para investigar, comparte el Estado de Cuenta y la fe de erratas.'),
    ('11-10-2026', 'La portada se simplifica: el carrusel de investigaciones habla en palabras llanas y sin siglas, y la cabecera ya no trae buscador. Para encontrar algo, pregúntale al Auditor.'),
    ('11-10-2026', 'Noticias relevantes abre en su propia página, con «La Columna del Erario» en su formato de periódico.'),
    ('11-10-2026', 'El Modo Inspector se abre en dos tarjetas, cada una con su página: Grandes investigaciones, con las ocho aplicaciones, y Pregúntale al Auditor, el bot interno.'),
    ('11-10-2026', 'Pregúntale al Auditor anota lo que todavía no sabe contestar, y lo que marcas con «No era lo que buscaba», en el recuadro «Lo que aún no sé». Lo copias y nos lo mandas desde Comunidad.'),
    ('11-10-2026', 'Nace Pregúntale al Auditor, el bot interno del Modo Inspector: responde con una nota técnica sellada, armada solo con datos verificados, cada cifra con su fuente y su estado.'),
    ('11-10-2026', 'Costo Ambiental estrena encabezado verde gris con su icono y sus módulos pasan a ser cinco aplicaciones. La quinta es nueva: Crisis ambientales. Compara lo que puede costar un desastre con lo que hay para pagarlo (el fondo, el seguro y los bonos), trae una calculadora de lo que cuesta esperar si el hueco se cubre con deuda, y abre tres fichas: el huracán Otis, el huracán Simón y el agua de Guadalajara, cada cifra con su documento y lo que falta con el nombre de quien debe publicarlo.'),
    ('11-10-2026', 'Baja al territorio queda en tres tarjetas, y cada una abre su página: el mapa del gasto federalizado, con cinco lentes y las 32 entidades de mayor a menor; las 32 entidades, con los tres pisos de la hacienda, lo que baja y con qué libertad, y el circuito de cada estado; y los 2,479 municipios, con sus fondos, su predial, el punto ciego del artículo 115 y el padrón completo del INEGI. La franja «Ayer y hoy» pasa a la pregunta frecuente del Ramo 28 y el Ramo 33.'),
    ('11-10-2026', 'El Diccionario del Erario Público se llama ahora Biblioteca del Erario Público: una página con cuatro tarjetas, Diccionario, Referencias, Marco Legal Hacendario y Preguntas Frecuentes. El Pase del Auditor Cívico pasa a Participa.'),
    ('11-10-2026', 'El Diccionario del Gasto Público se llama ahora Diccionario del Erario Público.'),
    ('11-10-2026', 'Los Servicios de investigación salen de Participa y pasan a ser un módulo del Modo Inspector, en Herramientas, con todo su contenido: los cinco servicios, cómo trabajamos, el precio, la política de independencia, el formulario y el Pase del Auditor Cívico. El enlace viejo de Participa lleva ahí.'),
    ('11-10-2026', 'La página de Presupuesto queda solo con sus cinco tarjetas: sin botones de salto al pie.'),
    ('11-10-2026', 'Presupuesto se aligera: la franja «Ayer y hoy» y las notas del libro pasan al Diccionario del Gasto Público, en la pregunta frecuente sobre la acción financiera del Estado y en la ficha del libro en el Compendio de fuentes. Al pie de cada página de Presupuesto quedan solo dos botones, anterior y siguiente, sin listas que repitan los mismos destinos.'),
    ('11-10-2026', 'Presupuesto queda en cinco tarjetas compactas. El peso de 2026 se fundió con Cuánto dinero es, que ahora reúne la cifra del año, las dos barras de lo que entra y lo que sale, y lo que baja al territorio, sin repetir el reparto en columnas. El camino del dinero se concentra en quién responde, en qué plazo y con qué ley, y remite a las cifras en lugar de repetirlas.'),
    ('11-10-2026', 'La página de Presupuesto queda en seis tarjetas, y cada una abre su propia página: El peso de 2026, con las dos barras de lo que entra y lo que sale; Los 16 orígenes del ingreso, renglón por renglón y con su contador; Cuánto dinero es; ¿A qué equivale?; El camino del dinero, en cuatro etapas, y el Paquete Económico 2027.'),
    ('11-10-2026', 'Los cuatro módulos de Presupuesto ya no se despliegan dentro del auditor: cada uno es una página propia que abre al instante, con sus cifras ya puestas. Cuánto dinero es pone lo que entra y lo que sale columna contra columna; ¿A qué equivale? dibuja cada comparación con su operación; El camino del dinero muestra las cuatro etapas con quién responde, su plazo y su ley; y el Paquete Económico 2027 reúne la constitución económica, el itinerario, las cifras, el simulador de sensibilidades con los coeficientes oficiales y los puntos ciegos.'),
    ('11-10-2026', 'La página de Gasto público se vuelve dinámica. «¿Quién lo aprueba?» recorre las seis paradas del presupuesto, de la propuesta de Hacienda a la revisión de la Auditoría Superior, con su fecha límite y el artículo que da cada facultad, y una tabla de quién puede qué. «¿Cómo se reparte?» es un simulador contable que parte los $10.19 billones en programable y no programable y en sus ocho renglones, y reparte cualquier cantidad en la misma proporción. Cada renglón del gasto tiene ya su propia página. Megaobras y costo ambiental quedan solo en Herramientas.'),
    ('11-10-2026', 'En Números, «Se paga lo que se debe» y «Se revisa» son una sola página, «Cuentas claras»: la línea de tiempo de la deuda, sexenio por sexenio, y lo que pasa al año siguiente, cuando la Auditoría Superior revisa la Cuenta Pública. El estado de resultados del Gobierno abre en su propia página; el reloj de la deuda y el inspector de la ASF llevan a Herramientas. Números queda en cuatro tarjetas.'),
    ('11-10-2026', 'En Números, «Se aprueba» y «Se gasta» son una sola página, «Gasto público»: quién aprueba el presupuesto, los tres presupuestos (del Estado, nacional y social) y lo ya comprometido, con el simulador para repartirlo tú. Lo que cuestan los Poderes, los ramos y dependencias, el margen del presupuesto y lo que la cifra grande no dice abren cada uno en su página; megaobras y costo ambiental llevan a Herramientas. «Se recauda» ahora se llama «Presupuesto», y cada tarjeta de Números trae su descripción breve.'),
    ('11-10-2026', 'En Números, «Presupuesto» y «Se recauda» son una sola página: arriba, las dos barras de lo que entra y lo que sale; abajo, los 16 orígenes del ingreso con su contador. Cada renglón (ISR, IVA, IEPS, cuotas, deuda...) tiene su propia página con qué grava, su ley, su efecto jurídico y su desglose; y Cuánto dinero es, ¿A qué equivale?, El camino del dinero y el Paquete Económico 2027 abren en la suya.'),
    ('11-10-2026', 'Números se abre en siete páginas, como el Radar hacendario: el presupuesto completo (de dónde viene y a dónde va cada peso), se recauda, se aprueba, se gasta con los tres presupuestos, baja al territorio, se paga lo que se debe y se revisa. Cada tarjeta lleva a la suya.'),
    ('10-10-2026', 'Números, reorganizado: un solo recorrido de seis pasos (se recauda, se aprueba, se gasta, baja al territorio, se paga la deuda y se revisa). Arriba, «El peso de 2026», dos barras interactivas con todo lo que entra y todo lo que sale, en pesos o por cada $100; en el paso 3, los tres presupuestos: del Estado, nacional y social. La nota del libro pasa al pie.'),
    ('10-10-2026', 'Las tarjetas del Radar hacendario quedan limpias: solo el icono y el nombre de cada parte. Lo descriptivo se queda dentro de cada página.'),
    ('10-10-2026', '«Hoy: el presupuesto en curso» tiene contador: las cifras arrancan en cero y el botón «Contar» las lleva a su valor oficial; el mismo botón las regresa a cero. «Durante tu visita» se desbloquea al contar.'),
    ('10-10-2026', 'Los estados de cuenta de la diputación federal y local, el Senado y la Suprema Corte suman la institución como órgano: cuánto nos cuesta al año, al día y a cada habitante, cuánto se va en sueldos y prestaciones, y del dinero que ejerció a lo que revisó la Auditoría Superior y lo que falta aclarar.'),
    ('10-10-2026', '«Verifica un estado de cuenta» se mudó al Modo Inspector: es su módulo 7, con página propia. Escribe el folio o la huella y comprueba que el documento no se alteró; los enlaces de los PDF ya impresos llegan ahí solos.'),
    ('10-10-2026', 'El estado de cuenta se lee como una hoja por los dos lados: al frente, el termostato de la salud financiera y las cuentas, con los negativos en rojo; atrás, la justificación por secciones (qué mide cada cifra, su operación, su fundamento y su fuente) y el sello.'),
    ('10-10-2026', 'En el Radar, «Hoy y los estados de cuenta» se abre en dos páginas: «Hoy: el presupuesto en curso» y «Expide un estado de cuenta». Cada tarjeta lleva a la suya.'),
    ('10-10-2026', 'Expide un estado de cuenta abre en su propia página: eliges de quién, presionas «Generar estado de cuenta» y luego lo descargas en PDF. El encabezado del documento es más amplio y el logo, más nítido.'),
    ('10-10-2026', 'El estado de cuenta suma a las senadoras y los senadores: su dieta, su remuneración anual bruta y neta, sus asesores, el presupuesto del Senado y su auditoría de la ASF, con el mismo folio y sello.'),
    ('10-10-2026', 'El estado de cuenta ya no es solo de las administraciones: expide también el de la diputación federal, el de cada uno de los 32 congresos locales y el de la Suprema Corte con su ponencia y sus asesores. Lo que cobran, lo que gasta su institución y lo que dijo la Auditoría Superior, con dos señales con regla de ley (el tope del art. 127 y la obligación de publicar lo que pagan), en PDF con folio y sello.'),
    ('10-10-2026', 'En el Radar, «Hoy: el presupuesto en curso» y «Expide el estado de cuenta» son ya una sola tarjeta: las cifras de 2026 y el estado de cuenta de cada administración, en la misma página.'),
    ('10-10-2026', 'Expide el estado de cuenta de cada administración, de Salinas a Sheinbaum: sus números en resumen, un semáforo de su salud financiera con reglas escritas y descarga en PDF con folio y sello de verificación.'),
    ('10-10-2026', 'El Radar hacendario se abre en seis páginas: el tablero, el peso en el tiempo, el reloj de cada administración, el duelo, el presupuesto en curso y cómo leer los números. Cada una con su propia dirección para compartirla.'),
    ('10-10-2026', 'El peso en el tiempo, en el Radar hacendario: las sumas de cada sexenio en pesos de hoy, dólares o euros; inflación y tipo de cambio desde 1988 con la proyección de Hacienda a 2032, el dólar y el euro de hoy, y la máquina del tiempo del peso. Las series vienen ahora de una sola fuente de Hacienda, de 1990 a 2025.'),
    ('10-10-2026', 'Radar hacendario, en su propia página: cada administración desde 1989 con sus ingresos, inversión, costo, deuda y lo pendiente ante la ASF, más el reloj de cada sexenio y el duelo entre dos.'),
    ('10-10-2026', 'Garantías cívicas, en su propia página: una brújula que en tres clics te dice a qué puerta oficial tocar, las seis puertas, tus diez garantías y el reto «¿Mito o realidad?».'),
    ('10-10-2026', 'Ágora cívica, en su propia página: la red de réplica y diálogo, con perfil, muro, réplicas, apoyos, insignias y preguntas para empezar.'),
    ('10-10-2026', 'Una sola puerta, «📢 Cuéntanos lo que viste»: en cualquier página abre tres rutas (algo raro con el dinero público, un dato mal, un tema para investigar).'),
    ('10-10-2026', 'Comunidad, en Participa: propón un tema, señala un error con su documento, comparte el Estado de Cuenta y consulta la fe de erratas.'),
    ('10-10-2026', 'Servicios de investigación, en Participa: cinco servicios (incluida la licencia de las herramientas), cómo trabajamos, política de independencia y el formulario «Solicita una investigación». Se abren con el lanzamiento.'),
    ('10-10-2026', 'Simulador «Reparte el presupuesto», desde $0: con ejemplo oficial de 2026 y 2027, comparación de escenarios y descarga. La Calculadora Cívica también arranca en cero.'),
    ('10-10-2026', 'Aprende reúne la Biblioteca hacendaria y las Fuentes del auditor en una sola tarjeta, el Diccionario del Gasto Público; cada estante abre su propia página.'),
    ('10-10-2026', 'Registro de pendientes: cada dato que falta, con su porqué, su responsable y el enlace oficial donde debería estar. Toda etiqueta «pendiente» lleva ahí.'),
    ('10-10-2026', 'Estado de Cuenta Cívico: 2024, 2026 y 2027 comparados en % del PIB, en cuatro dimensiones y con descarga en CSV.'),
    ('10-10-2026', 'Se retiraron las cifras del «Estado de Resultados» 2024 y la ficha pericial del Tren Maya que no tenían cotejo con su documento.'),
    ('10-10-2026', 'Índice general y portada con recorrido: cada investigación lleva a sus números y a su evidencia.'),
    ('10-10-2026', 'Becas de educación básica y media superior separadas, con aprobado y devengado verificados en la ASF.'),
    ('10-10-2026', 'El Circuito del Dinero se integró a Números, con el camino del dinero en cuatro pasos.'),
    ('10-10-2026', 'Cada herramienta se divide en módulos con página propia.'),
    ('10-10-2026', 'El Diccionario del Gasto Público, en dos estantes: Biblioteca hacendaria y Fuentes del auditor.'),
    ('09-10-2026', 'Los Expedientes de casos y el radar hacendario estrenan página; el menú queda en cinco pestañas.'),
]


def _grupo(icono, titulo, enlaces, href=None, hijas=None):
    if hijas:
        # Debajo de cada enlace, sus subpaginas, si no estan ya en el grupo.
        # Se sacan del diccionario al ponerlas: una pagina que se enlaza en
        # dos grupos despliega sus subpaginas solo en el primero.
        vistos, todo = set(e[0] for e in enlaces), []
        for e in enlaces:
            todo.append(e)
            todo += [(h, '· ' + t, '') for h, t in hijas.pop(e[0], []) if h not in vistos]
        enlaces = todo
    cab = ('<a href="%s">%s %s</a>' % (href, icono, titulo)) if href else '%s %s' % (icono, titulo)
    filas = '\n'.join('              <li><a href="%s">%s</a>%s</li>' % (h, t, ('<span>%s</span>' % d) if d else '')
                      for h, t, d in enlaces)
    return ('          <div class="indice-grupo">\n            <h3 class="indice-grupo-tit">%s</h3>\n'
            '            <ul class="indice-lista">\n%s\n            </ul>\n          </div>' % (cab, filas))


def _rejilla(grupos):
    return '<div class="indice-grupos">\n%s\n        </div>' % '\n'.join(grupos)


def _a_numeros(destino):
    m = re.search(r'ir=presupuesto&(?:amp;)?ancla=(eb-[\w-]+)', destino)
    return NUMEROS_ABRIR.get(m.group(1), 'sigue-el-dinero.html?abrir=' + m.group(1)) if m else destino


def _hijas(base, ref):
    """Las subpaginas de cada pagina del indice (pedido del autor,
    23-10-2026): sin ellas, el indice se quedaba en las portadas. Salen de las
    mismas listas que arman cada pagina, asi que una nueva aparece sola."""
    import estado_cuenta, presupuesto_modulos, cc_ticket, insp_asf, datos_ambiente, asistente
    import asistente_legislativo as al, asistente_judicial as aj, gestion_salud as gs, gestion_ambiental as ga
    import administracion_publica as adm
    import padron_sat as pad
    limpio = lambda t: re.sub('<[^>]+>', '', t)
    return {
        estado_cuenta.ARCHIVO: [(p['archivo'], limpio(p.get('menu') or p['titulo'])) for p in estado_cuenta.construir()[0]
                                if p['archivo'] != estado_cuenta.ARCHIVO],
        'numeros-paquete-2027.html': [(x[2], x[3]) for x in presupuesto_modulos.PE_PARTES],
        cc_ticket.PORTADA: [(cc_ticket.paso_archivo(x[1]), x[3]) for x in cc_ticket.PASOS],
        'herramienta-inspector-asf.html': [(p['archivo'], limpio(p['menu'])) for p in insp_asf.subpaginas(base, ref)],
        ASISTENTE[0]: [(asistente.DICTAMEN, 'El dictamen cívico independiente')],
        'radar-peso.html': [(x[1], x[2]) for x in RADAR_PESO_PARTES],
        datos_ambiente.PORTADA: [(x[1], x[3]) for x in datos_ambiente.PARTES],
        al.PORTADA: [(x[0], x[2]) for x in al.PAGINAS],
        aj.PORTADA: [(x[0], x[2]) for x in aj.PAGINAS],
        gs.PORTADA: [(x[0], x[2]) for x in gs.PAGINAS],
        ga.PORTADA: [(x[0], x[2]) for x in ga.PAGINAS],
        adm.PORTADA: [(x[0], x[2]) for x in adm.PAGINAS],
        pad.PORTADA: [(x[0], x[2]) for x in pad.PAGINAS],
    }


def indice(base, ref):
    import auditorias
    import asistente_legislativo as al, asistente_judicial as aj
    hijas = _hijas(base, ref)
    def grupo(*a):
        return _grupo(*a, hijas=hijas)
    au = {a[0]: a for a in auditorias.AUDITORIAS}
    ap = {a['archivo']: a for a in APARTADOS}
    investigaciones = _rejilla([grupo(ico, tit, [(auditorias.archivo(i), au[i][5], au[i][6]) for i in ids])
                                for ico, tit, ids in auditorias.TEMAS])
    numeros = _rejilla([grupo('🧾', 'El balance', [
        ('estado-de-cuenta.html', 'Contexto dimensional', '2024, 2026 y 2027 en cuatro dimensiones'),
        ('estado-de-cuenta-2024-2027.csv', 'Descarga el contexto dimensional en CSV', 'Con periodo, fuente y estado de cada renglón')])] +
                       [grupo(p['icono'], p['titulo'],
                               ([(ingreso_archivo(x), '· ' + x['nombre'], '') for x in auditorias.db()['panoramaErario']['ingresos']]
                                if p['archivo'] == 'numeros-presupuesto.html' else []) +
                               ([(x[2], x[3], '') for x in GASTO_PARTES if x[7] == 'como'] +
                                [(egreso_archivo(x), '· ' + x['nombre'], '') for x in auditorias.db()['panoramaErario']['egresos']] +
                                [(x[2], x[3], '') for x in GASTO_PARTES if x[7] != 'como']
                                if p['archivo'] == 'numeros-gasto-publico.html' else []) +
                               ([(x[2], x[3], '') for x in CUENTAS_PARTES] if p['archivo'] == 'numeros-cuentas-claras.html' else []) +
                               [(_a_numeros(t[3]), re.sub('<[^>]+>', '', t[1]), '') for s in p['secciones'] for t in s.get('tarjetas', [])],
                               p['archivo'])
                        for p in NUMEROS_PAGINAS if p['archivo'] in [r[1] for r in NUMEROS_PARTES]])
    # El Modo Inspector se abre en dos tarjetas (11-10-2026): sus ocho
    # aplicaciones cuelgan de «Grandes investigaciones», y el bot va aparte.
    herr = _rejilla([grupo(h[2], h[3],
                            [(modulo_archivo(h[0], t[0]), t[2], t[3]) for t in h[7]],
                            h[0])
                     for h in HERRAMIENTAS])
    # El índice sigue el orden de las pestañas (pedido del autor, 29-10-2026):
    # Auditor Virtual, Enciclopedia (Números, sus Herramientas, Datos y
    # Aprende), Comunidad y Noticias; luego las investigaciones y el método.
    import asistente, noticias
    auditor = _rejilla([
        grupo('💬', ASISTENTE[1], [(ASISTENTE[0], ASISTENTE[1], ASISTENTE[2]),
                                  ('mis-respuestas.html', 'Tus respuestas', 'Lo que le pediste al Auditor y los servicios que vienen a tu caso'),
                                  ('mi-cuenta.html', 'Mi cuenta', 'Tu billetera de tokens, en cualquier dispositivo'),
                                  # Ronda 104D: el recorrido de la plataforma, en seis pasos.
                                  (__import__('recorrido').ARCHIVO, __import__('recorrido').ROTULO, 'Qué hay en la plataforma y a dónde ir, en un minuto')], ASISTENTE[0]),
        _grupo('🎛️', 'Los cuatro modos', [('%s?modo=%s' % (ASISTENTE[0], m[0]), '%s Modo %s' % (m[1], m[2]), m[3])
                                          for m in asistente.MODOS])])
    # Ronda 7 (22-11-2026): la Enciclopedia se volvió Planisferio; cada dimensión, con su página (traslado.py).
    import planisferio as _pl7
    enciclopedia = _rejilla([_grupo('🧭', 'Las %s dimensiones' % _pl7.cuantas(), [
        ('planisferio-dim-%s.html' % d[0], '%s %s' % (d[1], d[2]), d[3]) for d in _pl7.DIMENSIONES] + [
        (NUMEROS_HERR, 'Herramientas del Auditor', 'Las cuatro herramientas y sus aplicaciones'),
        ('numeros-trivia-presidentes.html', 'El examen de los presidentes', 'La trivia con el estado de cuenta de cada presidente')])])
    datos_aprende, comunidad = [], []
    for archivo in ('descarga-los-datos.html', 'aprende.html', 'participa.html'):
        a = ap[archivo]
        enl = ([('agora.html', 'Ágora cívica', 'La red de réplica y diálogo'), ('donaciones.html', 'Donaciones', 'Ayuda a sostener la plataforma'),
                ('diccionario.html', BIB_NOMBRE, 'La obra de consulta')] if archivo == 'participa.html' else
               [(x.get('pagina') or archivo + '#' + x['id'], x['pestana'][1], x['pestana'][2]) for x in a['secciones']])
        if archivo == 'descarga-los-datos.html':
            enl[1:1] = [(r[1], 'Radar · ' + r[3], r[4]) for r in RADAR_PARTES]
            for d in DATOS_PARTES:
                k = [e[0] for e in enl].index(d[1]) + 1
                enl[k:k] = [(f[1], '· ' + f[3], '') for f in d[6]]
        if archivo == 'aprende.html':
            enl += [('diccionario.html', BIB_NOMBRE, 'La obra de consulta')] + [(b[0], '· ' + b[2], b[3]) for b in BIBLIOTECA]
        if archivo == 'participa.html':
            enl = [e for e in enl if e[0] != 'comunidad.html']
            enl += [('expedientes.html', 'Expedientes de casos de la ASF', 'Los casos por aclarar')]
            comunidad.append(grupo(a['icono'], a['menu'], enl, archivo))
            # El boton de la cabecera, con sus cinco paginas (24-10-2026).
            comunidad.append(_grupo('📢', 'Cuéntanos lo que viste', [
                ('comunidad.html', 'Cuéntanos lo que viste', 'Reporta, señala errores, propón temas, comparte y fe de erratas')] + [
                (c[1], '· ' + c[3], '') for c in COMUNIDAD_PARTES]))
        else:
            datos_aprende.append(grupo(a['icono'], a['menu'], enl, archivo))
    datos_aprende.append(_grupo('🏛️', 'Los Poderes', [
        (al.PORTADA, 'Poder Legislativo', 'Las Cámaras, el calendario, las elecciones y los estados'),
        (aj.PORTADA, 'Poder Judicial', 'La Corte, los sueldos, el presupuesto y la elección judicial'),
        ('numeros-lo-que-cuestan-los-poderes.html', 'Lo que cuestan el Congreso y la Judicatura', 'Presupuesto 2026 y Cuenta Pública 2024')]))
    # Noticias: el índice de la pestaña y sus tres páginas, cada una con sus
    # secciones (las de PARTES de noticias.py, así una nueva aparece sola).
    nsec = {x[0]: x[2] for x in noticias.SECCIONES}
    diario = _rejilla([_grupo('📰', 'Noticias', [(noticias.ARCHIVO, 'Noticias', 'La pestaña: sus tres páginas en una sola puerta')], noticias.ARCHIVO)] +
                      [_grupo(ico, tit, [(arch, tit, lema)] + [('%s#%s' % (arch, i), '· ' + nsec[i], '') for i in secs], arch)
                       for arch, ico, tit, lema, _t, secs in noticias.PARTES] +
                      # Garantías cívicas vive en el Noticiero desde la Ronda 7 (22-11-2026).
                      [_grupo('🧭', 'Garantías cívicas', [('garantias.html', 'Garantías cívicas', 'A qué puerta tocar y qué te protege')] +
                              [(g[1], '· ' + g[3], '') for g in GARANTIAS_PARTES], 'garantias.html')])
    # El Planisferio y los Servicios (19-11-2026: el índice cuelga del Auditor y lleva a
    # todas las pestañas). Salen de sus mismas listas: un portal o un servicio nuevo
    # aparece solo.
    import planisferio as pl_
    E_ = sorted(auditorias.db()['estados'], key=lambda x: pl_.clave(x['name']))
    mapa_pl = _rejilla([
        _grupo('🗺️', 'Planisferio', [(PLANISFERIO, 'El mapa de México por dimensiones', 'Toca una entidad y abre su portal'),
                                     (pl_.DINERO, pl_.DINERO_TIT, 'Los contadores, cuánto dinero es y los 16 orígenes del ingreso')], PLANISFERIO),
        _grupo('📍', 'Los portales de las 32 entidades', [(pl_.portal(e['abbr']), e['name'], '') for e in E_])])
    servicios_idx = _rejilla([
        _grupo('🧰', 'Servicios', [('servicios.html', 'El tablero de Servicios', 'Todo empieza en el chat: plantéale tu caso al Auditor')] +
               [(x[1], '· ' + x[3], x[4]) for x in SV_PAGINAS], 'servicios.html'),
        _grupo('🧾', 'Cada servicio, en su página', [('servicio-%s.html' % x[0], '%s %s' % (x[1], x[2]), '') for x in SERVICIOS])])
    metodologia = (
        '<div class="indice-metodo">\n'
        '          <p>Toda cifra de la plataforma lleva su fuente oficial y uno de tres estados:</p>\n'
        '          <ul class="indice-lista indice-estados">\n'
        '            <li><span class="est-chip est-oficial">oficial</span> La tomamos tal cual de su documento (DOF, SHCP, ASF, INEGI, Banxico), con la liga para que la revises.</li>\n'
        '            <li><span class="est-chip est-derivado">auditada</span> La calculamos a partir de cifras oficiales y te decimos la operación.</li>\n'
        '            <li><span class="est-chip est-pendiente">pendiente</span> El dato no está en un documento que podamos citar. Decimos por qué y, si la dependencia obligada no lo ha publicado, la nombramos. Nunca lo estimamos.</li>\n'
        '          </ul>\n'
        '          <p>Las imágenes de las investigaciones son ilustraciones y lo dicen en una etiqueta: no son evidencia de ningún hecho. '
        'La evidencia está en los documentos de las <a href="fuentes-oficiales.html">Referencias</a> de la Biblioteca del Erario Público.</p>\n'
        '          <p><a href="pendientes.html"><b>⏳ Registro de pendientes</b></a>: cada dato que falta, por qué falta, quién debe publicarlo y el enlace oficial donde debería estar.</p>\n'
        '          <h3 class="indice-grupo-tit">🆕 Novedades</h3>\n'
        '          <ul class="indice-lista indice-novedades">\n%s\n          </ul>\n'
        '        </div>') % '\n'.join('            <li><b>%s</b> %s</li>' % n for n in NOVEDADES)
    secc = [
        ('auditor', '🔍 Auditor Virtual', 'El chat que te contesta todo, en sus cuatro modos, con su dictamen.', auditor),
        ('planisferio', '🗺️ Planisferio', 'El mapa de México y el portal de cada entidad, con sus temas en páginas propias.', mapa_pl),
        ('enciclopedia', '🧭 Planisferio · las %s dimensiones' % _pl7.cuantas(), 'Lo que era la Enciclopedia (Números, Datos y Aprende), repartido en las dimensiones del Planisferio.', enciclopedia),
        ('numeros', '💰 Planisferio · el recorrido del dinero', 'Del impuesto a la rendición de cuentas, cada parte en su propia página.', numeros),
        ('herramientas', '🧰 Planisferio · Herramientas del Auditor', 'Cada herramienta y sus aplicaciones, con página propia.', herr),
        ('mas', '📊 Planisferio · los datos', 'Las descargas, el radar, el ambiente, los Poderes de la Unión y la Biblioteca del Erario Público.', _rejilla(datos_aprende)),
        ('comunidad', '🤝 Comunidad', 'El Ágora, las donaciones, la Biblioteca del Erario y «Cuéntanos lo que viste».', _rejilla(comunidad)),
        ('noticias', '📰 Noticiero', 'Auditavisión Noticias, el verificador, el seguimiento de cada caso y tus garantías cívicas.', diario),
        ('servicios', '🧰 Servicios', 'Lo que hacemos por encargo: cada servicio con su página, y todo empieza en el chat.', servicios_idx),
        ('investigaciones', '🖼️ Auditoría en imágenes, por tema', 'Las investigaciones. Cada una explica el caso y lleva a sus números y a su evidencia.', investigaciones),
        ('metodologia', '🔎 Cómo verificamos', 'La regla que sigue cada cifra y lo último que cambió.', metodologia),
    ]
    return {
        'archivo': 'indice.html', 'menu': 'Índice general', 'menu_archivo': 'indice.html', 'padre': (AUDITOR_VIRTUAL, 'Auditor'),
        'icono': '🗂️', 'titulo': 'Índice general', 'lema': 'Todo lo que sabe el Auditor, en una página',
        'entrada': ('El Auditor es la puerta de la plataforma y este es su índice: todo lo que puede contestarte, en el orden de sus pestañas. '
                    'Pregúntale lo que sea en el chat, o abre aquí la página que buscas. Primero el Auditor Virtual y sus modos; el Planisferio, '
                    'con sus %s dimensiones, el recorrido del dinero, las herramientas y los datos; ' % _pl7.cuantas() +
                    'Comunidad, el Noticiero y Servicios. Al final, las investigaciones por tema y cómo verificamos cada cifra. '
                    'Cada enlace abre su propia página.'),
        'secciones': [{'id': i, 'titulo': t, 'texto': x, 'tarjetas': [], 'bloque': b} for i, t, x, b in secc],
    }


# Paginas que dejaron de existir y redirigen a donde se mudo su contenido.
# Busca y verifica se fusiono con el Modo Inspector el 09-10-2026.
REDIRECCIONES = {
    # Las herramientas se mudaron a la Enciclopedia el 29-10-2026 (decisión
    # del autor): su índice es la quinta tarjeta de Números.
    'herramientas.html': (NUMEROS_HERR, 'Herramientas', 'Las cuatro herramientas viven ahora en la Enciclopedia: Números › Herramientas del Auditor.'),
    # El nepotismo fue pagina de Aprende la tarde del 28-10-2026; esa noche
    # (pedido del autor) paso a ser la septima aplicacion del Modo Inspector.
    # Ronda 103: el nombre con que se encargó el analizador lleva a su página del Modo Inspector.
    'herramienta-evolucion-patrimonial.html': ('herramienta-inspector-patrimonial.html', 'Analizador de evolución patrimonial',
                                               'Es una herramienta del Modo Inspector: Analizador de evolución patrimonial.'),
    'nepotismo-y-cargos-publicos.html': ('herramienta-inspector-nepotismo.html', 'Nepotismo y cargos públicos',
                                         'Es ahora una aplicación del Modo Inspector: Nepotismo y parentesco.'),
    # El Pase del Auditor Civico se retiro el 24-10-2026 (decision del autor).
    'pase-del-auditor.html': ('donaciones.html', 'Pase del Auditor Cívico',
                              'El Pase se retiró. Para sostener la plataforma están las donaciones y los Servicios de investigación.'),
    # «El Congreso y las elecciones» se mudó a Datos el 23-10-2026 (pedido del
    # autor): su ancla (#leg-<tema>) viaja y la portada la manda a su página.
    'congreso-y-elecciones.html': ('datos-poder-legislativo.html', 'El Congreso y las elecciones',
                                   'Está ahora en la pestaña Datos, como «Poder Legislativo», con una página por tema.'),
    # Las cuatro aplicaciones de Inversion y Megaobras se fundieron en
    # capitulos el 21-10-2026 (pedido del autor): el pulso ya no tiene
    # pagina propia; sus cinco partes son capitulos.
    'herramienta-megaobras-pulso.html': ('herramienta-megaobras.html', 'El pulso del gasto',
                                         'Sus partes están ahora en las cuatro aplicaciones de Inversión y Megaobras.'),
    # Los nueve capitulos se fundieron en cuatro aplicaciones el mismo dia
    # (pedido del autor, mo_capitulos.py): los que se quedaron sin pagina
    # llevan a la aplicacion donde vive su contenido; el ancla viaja con la
    # redireccion cuando el destino no trae la suya.
    'herramienta-megaobras-sexenios.html': ('herramienta-megaobras-tabla.html', 'Los seis sexenios',
                                            'La línea del tiempo y la comparación de dos sexenios están ahora en la aplicación «En qué invirtió cada presidente».'),
    'herramienta-megaobras-pulso-cifras.html': ('herramienta-megaobras-cero.html#mpCifras', 'Las cuatro cifras y los rescates',
                                                'Están ahora en la aplicación «Las cuatro cifras y los rescates», junto con De cero al resultado.'),
    'herramienta-megaobras-pulso-composicion.html': ('herramienta-megaobras-sector.html#mpCompo', 'De qué está hecho el total',
                                                     'Está ahora al pie de la aplicación «Obra por obra, por industria».'),
    'herramienta-megaobras-pulso-ritmo.html': ('herramienta-megaobras-pulso-cuenta.html#mpRitmo', 'El ritmo de la pérdida',
                                               'Está ahora en la aplicación «La cuenta de cada obra y el ritmo de la pérdida».'),
    'herramienta-megaobras-pulso-calculo.html': ('herramienta-megaobras-cero.html#como-se-calcula', 'Cómo se calcula',
                                                 'Ahora se abre desde el botón «¿Cómo se calcula?» de cada aplicación de Inversión y Megaobras.'),
    # El directorio del Auditor de entes publicos volvio a su pagina el
    # 21-10-2026 (pedido del autor): un solo navegador con el buscador, los
    # niveles y los filtros. ?nivel=, ?q= y #ente= viajan con la redireccion.
    # El Radar por entidad se fusiono con la ficha estatal (21-10-2026).
    'herramienta-inspector-radar.html': ('herramienta-inspector-entes.html?nivel=estatal&orden=radInt#ie-dir', 'Radar por entidad',
                                         'El radar de cada estado está ahora en su ficha técnica, y los 32 estados se ordenan en el directorio del Auditor de entes públicos.'),
    'herramienta-inspector-entes-directorio.html': ('herramienta-inspector-entes.html', 'Directorio de entes públicos',
                                                    'El directorio, el buscador y los filtros están ahora juntos en el Auditor de entes públicos.'),
    # Los tres pasos de Contrasta una nota se juntaron en una sola pagina el
    # 21-10-2026 (pedido del autor); la ?liga= de un veredicto compartido
    # viaja con la redireccion.
    'herramienta-inspector-nota-liga.html': ('herramienta-inspector-nota.html', 'Contrasta una nota · la nota',
                                             'Ahora pegas la nota y ves el veredicto en una sola página.'),
    'herramienta-inspector-nota-cifras.html': ('herramienta-inspector-nota.html', 'Contrasta una nota · las cifras',
                                               'Ahora pegas la nota y ves el veredicto en una sola página.'),
    'herramienta-inspector-nota-veredicto.html': ('herramienta-inspector-nota.html', 'Contrasta una nota · el veredicto',
                                                  'Ahora pegas la nota y ves el veredicto en una sola página.'),
    # «Hoy y los estados de cuenta» se repartio el 12-10-2026 (pedido del
    # autor): el presupuesto en curso, a «Cuanto dinero es»; el estado de
    # cuenta, al tablero (radar-estado-de-cuenta.html no cambia de direccion).
    'radar-como-leer.html': ('radar-hacendario.html#lectura', 'Cómo leer estos números',
                             'Ahora se abre desde el botón 📖 de la entrada del Radar hacendario.'),
    'radar-hoy.html': ('numeros-cuanto-dinero-es.html', 'Hoy y los estados de cuenta',
                       'Las cifras de 2026 viven ahora en Números → Presupuesto → Cuánto dinero es; el estado de cuenta se expide desde el tablero del Radar hacendario.'),
    'radar-presupuesto-en-curso.html': ('numeros-cuanto-dinero-es.html', 'Hoy: el presupuesto en curso',
                                        'Las cifras de 2026, con su contador, viven ahora en Números → Presupuesto → Cuánto dinero es.'),
    # «Basura y proteccion» dejo de ser aplicacion de Costo Ambiental el
    # 22-10-2026 (pedido del autor): sus bloques viven en Datos → Medio
    # ambiente, y sus anclas (#abBasura, #abLeyes...) llevan a su pagina.
    'herramienta-ambiente-basura.html': ('datos-medio-ambiente.html', 'Basura y protección',
                                         'Ahora vive en Datos → Medio ambiente, una página por tema.'),
    INVESTIGACIONES: (MODO_INSPECTOR, 'Grandes investigaciones',
                      'Desde el 24-10-2026 las Grandes investigaciones son el Modo Inspector: sus aplicaciones están en su página.'),
    # La plataforma Enciclopedia antigua (9 pestañas, con assets/css, js y
    # data) se retiró el 24-10-2026 por decisión del autor: lo que servía ya
    # vive en Auditavisión. Su dirección lleva a la pestaña Enciclopedia; el
    # código original queda en el historial (commit 490233d).
    'enciclopedia.html': ('planisferio.html', 'La Enciclopedia antigua',
                          'Lo que servía de ella ya vive en el Planisferio, repartido en sus dimensiones (Ronda 7, 22-11-2026).'),
    'busca-y-verifica.html': ('herramienta-inspector-entes.html', 'Busca y verifica',
                              'Ahora vive dentro del Modo Inspector, en la parte «Busca y verifica».'),
    # Los dos estantes del Diccionario se fundieron en la Biblioteca del
    # Erario Publico el 11-10-2026 (decision del autor).
    'biblioteca-hacendaria.html': ('diccionario.html', 'Biblioteca hacendaria',
                                   'Sus apartados (Diccionario, Marco Legal y Preguntas Frecuentes) viven ahora en la Biblioteca del Erario Público.'),
    'fuentes-del-auditor.html': ('diccionario.html', 'Fuentes del auditor',
                                 'Las Referencias viven ahora en la Biblioteca del Erario Público.'),
}


def redireccion(destino, nombre, texto):
    return '''<!DOCTYPE html>
<!-- Página generada por herramientas/apartados.py: no la edites a mano. -->
<html lang="es">
<head>
  <meta charset="UTF-8">
  {csp}
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{nombre} · Auditavisión</title>
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url={destino}">
  {favicon}
  <script>(function () {{ var u = '{url}'; if (!/[?#]/.test(u)) u += location.search + location.hash; window.location.replace(u); }})();</script>
</head>
<body style="font-family:system-ui,sans-serif;background:#ffffff;color:#1c2a44;padding:24px">
  <p><b>{nombre}</b> cambió de lugar. {texto} <a href="{destino}">Ir ahora ➔</a></p>
</body>
</html>
'''.format(csp=seguridad.meta(), nombre=nombre, destino=destino, favicon=FAVICON, url=destino.replace('&amp;', '&'), texto=texto)


# Ronda 83 (11-12-2026): las familias de herramientas que ya llevan el encabezado limpio (el de los simuladores recientes):
# fondo claro, título en azul marino y un filete del color de su rubro; sin ilustración ni insignia. Las demás (la
# Calculadora Cívica y el Modo Inspector) conservan su foto hasta su propia ronda.
# Ronda 87: el Modo Inspector y sus aplicaciones, también; el dictamen (foto_clase) conserva su encabezado.
CAB_LIMPIA = {'obras', 'ambiente', 'calculadora', 'inspector'}


def revisa_ir_portada():
    """Ronda 83 (11-12-2026): quien entra directo a index.html?ir=… (una liga vieja, un resultado de buscador) ya no ve la
    portada antigua: el guion del <head> de index.html lo manda a la página de hoy con el mapa /*ir-mapa*/. Aquí se revisa
    que cada página de ese mapa exista y no sea una portada privada, y que cada entidad tenga su portal del Planisferio."""
    import traslado
    d = open(os.path.join(RAIZ, 'index.html'), 'rb').read().decode('utf-8')
    m = re.search(r'/\*ir-mapa\*/(\{.*?\})/\*fin-ir-mapa\*/', d)
    e = re.search(r'/\*ir-entidades\*/(\[.*?\])/\*fin-ir-entidades\*/', d)
    if not m or not e:
        raise SystemExit('ERROR: index.html perdió el mapa de las ligas viejas (?ir=): /*ir-mapa*/ o /*ir-entidades*/.')
    for k, v in json.loads(m.group(1)).items():
        if v in traslado.PRIVADAS or not os.path.exists(os.path.join(RAIZ, v)):
            raise SystemExit('ERROR: index.html manda la liga vieja «?ir=%s» a %s, que no existe o es una portada privada.' % (k, v))
    for c in json.loads(e.group(1)):
        if not os.path.exists(os.path.join(RAIZ, 'planisferio-%s.html' % c)):
            raise SystemExit('ERROR: index.html nombra la entidad «%s» y no existe planisferio-%s.html.' % (c, c))


def generar(sello=None):
    revisa_ir_portada()
    # Los expedientes de investigación (16-11-2026): su módulo lee auditorias.py,
    # que importa este; por eso entra aquí y no arriba.
    import expedientes_inv
    import modos as _modos
    _modos.PREGUNTA.update({expedientes_inv.INDICE: 'Expedientes de control interno'})
    _modos.PREGUNTA.update({expedientes_inv.archivo(_i): expedientes_inv.pregunta(_i) for _i in expedientes_inv.auditorias.TEMA_BOT})
    numeros_preparar()
    if sello is None:
        d = open(os.path.join(RAIZ, 'index.html'), 'rb').read().decode('utf-8')
        m = re.search(r'id="selloVersion">([0-9a-z]+)<', d)
        if not m:
            print('ERROR: no encontré el sello en index.html')
            return 1
        sello = m.group(1)
    for a in APARTADOS:
        texto = pagina(a, sello).replace('\r\n', '\n').replace('\n', '\r\n')
        open(os.path.join(RAIZ, a['archivo']), 'wb').write(texto.encode('utf-8'))
    import auditorias
    base_nat = auditorias.db()
    refs_nat = {r['id']: r for r in base_nat['referencias_legales']}
    def ref_nat(rid):
        r = refs_nat[rid]
        return nota_ref(rid, r['num'], re.sub('<[^>]+>', '', r['cita_apa'])[:160].replace('"', '&quot;'))
    for n, h in enumerate(HERRAMIENTAS, 1):
        hp = herramienta(h, n)
        if h[1] == 'ambiente':
            ambiente_portada(hp, base_nat, ref_nat)
        if h[1] == 'calculadora':
            calculadora_portada(hp, base_nat, ref_nat)
        if h[1] == 'inspector':
            inspector_portada(hp, h)
        if h[1] == 'obras':
            megaobras_portada(hp, base_nat, ref_nat)
            for sp in megaobras_pulso(h, n, base_nat, ref_nat):
                texto = pagina(sp, sello).replace('\r\n', '\n').replace('\n', '\r\n')
                open(os.path.join(RAIZ, sp['archivo']), 'wb').write(texto.encode('utf-8'))
        for pg in [hp] + hp.pop('_extra', []):
            texto = pagina(pg, sello).replace('\r\n', '\n').replace('\n', '\r\n')
            open(os.path.join(RAIZ, pg['archivo']), 'wb').write(texto.encode('utf-8'))
        for i, t in enumerate(h[7]):
            if t[0].endswith('.html') or t[0] in MODULOS_PROPIOS:
                continue
            m = herramienta_modulo(h, n, i)
            if t[0] in INSP_NATIVAS and os.path.exists(os.path.join(RAIZ, 'herramientas', INSP_NATIVAS[t[0]] + '.py')):
                insp_nativa(m, t[0], base_nat, ref_nat)
                for sp in insp_subpaginas(m, t[0], base_nat, ref_nat):
                    texto = pagina(sp, sello).replace('\r\n', '\n').replace('\n', '\r\n')
                    open(os.path.join(RAIZ, sp['archivo']), 'wb').write(texto.encode('utf-8'))
            texto = pagina(m, sello).replace('\r\n', '\n').replace('\n', '\r\n')
            open(os.path.join(RAIZ, m['archivo']), 'wb').write(texto.encode('utf-8'))
    # La quinta aplicacion de Costo Ambiental trae su propio contenido
    # (herramientas/crisis_ambientales.py, 11-10-2026).
    import auditorias
    import crisis_ambientales as ca
    base = auditorias.db()
    refs = {r['id']: r for r in base['referencias_legales']}
    def ref(rid):
        r = refs[rid]
        return nota_ref(rid, r['num'], re.sub('<[^>]+>', '', r['cita_apa'])[:160].replace('"', '&quot;'))
    n, h = next((k, x) for k, x in enumerate(HERRAMIENTAS, 1) if x[1] == 'ambiente')
    i = next(k for k, t in enumerate(h[7]) if t[0] == ca.ARCHIVO)
    m = herramienta_modulo(h, n, i, bloque=ca.pagina(base, ref))
    m.update({'archivo': ca.ARCHIVO, 'estilos': ['crisis.css'], 'scripts': ['crisis.js']})
    texto = pagina(m, sello).replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(RAIZ, ca.ARCHIVO), 'wb').write(texto.encode('utf-8'))
    import datos_ambiente
    import periodistas, acceso
    import metodologia_auditoria
    import fraude
    import recursos_naturales
    import planisferio
    import leyes_niveles
    import presupuesto_modulos
    import mis_respuestas
    for extra in [mis_respuestas.pagina(SERVICIOS, COBRO, __import__('asistente').MODOS, AUDITOR_VIRTUAL), __import__('cuenta').pagina(AUDITOR_VIRTUAL)] + planisferio.paginas(base, ref, numeros_datos(base), numeros_tres(numeros_datos(base)), presupuesto_modulos.cuanto(base, ref, '', ('', [], '')), numeros_renglones(base, numeros_datos(base), lleno=True)) + [leyes_niveles.pagina(base, planisferio._padron()), __import__('recorrido').pagina(recorrido_ctx(base)), __import__('fiscal_temas').pagina(), __import__('fiscal_simulador').pagina(), __import__('pld_simulador').pagina(), __import__('penal_riesgo').pagina(), DICCIONARIO, *BIB_PAGINAS, metodologia_auditoria.pagina(), fraude.pagina(), recursos_naturales.pagina(), *noticias(base, ref), PILARES, AVISO, REPLICA, periodistas.pagina(), *acceso.paginas(), contratos_publicos(), GLOSARIO, indice(base, ref), simulador(), *servicios(), agora(), donaciones()] + datos_paginas() + poderes_paginas(base) + garantias() + comunidad() + radar() + datos_ambiente.paginas(base, ref) + NUMEROS_PAGINAS + PAGINAS_BIBLIOTECA + [dict(x, pie_extra=(x.get('pie_extra') or '') + bib_nav(expedientes_inv.INDICE)) for x in expedientes_inv.paginas()]:
        texto = pagina(extra, sello).replace('\r\n', '\n').replace('\n', '\r\n')
        open(os.path.join(RAIZ, extra['archivo']), 'wb').write(texto.encode('utf-8'))
    # Ronda 7 (22-11-2026): la Enciclopedia se volvió Planisferio; cada dimensión, con todo lo que trae (traslado.py).
    import traslado
    dims_pag = traslado.paginas_dim()
    for extra in [TRIVIA] + dims_pag:
        texto = pagina(extra, sello).replace('\r\n', '\n').replace('\n', '\r\n')
        open(os.path.join(RAIZ, extra['archivo']), 'wb').write(texto.encode('utf-8'))
    # Ronda 31 (27-11-2026): cada panel del Planisferio cierra con «Todo lo de esta dimensión», que sale de esas mismas
    # páginas. Si una marca se queda sin llenar, la generación se detiene.
    _pm = os.path.join(RAIZ, planisferio.ARCHIVO)
    texto = open(_pm, 'rb').read().decode('utf-8')
    for _d, _h in planisferio.todo_dim(dims_pag).items():
        texto = texto.replace(planisferio.TODO_MARCA % _d, _h)
    if '<!--pl-todo:' in texto:
        raise SystemExit('apartados.py: el Planisferio trae una dimensión sin su «Todo lo de esta dimensión»')
    open(_pm, 'wb').write(texto.encode('utf-8'))
    for archivo, datos in REDIRECCIONES.items():
        texto = redireccion(*datos).replace('\n', '\r\n')
        open(os.path.join(RAIZ, archivo), 'wb').write(texto.encode('utf-8'))
    print('apartados: %d páginas y %d herramientas generadas con el sello %s' % (len(APARTADOS), len(HERRAMIENTAS), sello))
    if poner_puerta():
        return 1
    # Las paginas de Auditoria en imagenes comparten cabecera y sello.
    import auditorias
    import estado_cuenta
    import pendientes
    import fuentes
    if auditorias.generar(sello) or estado_cuenta.generar(sello) or pendientes.generar(sello) or fuentes.generar(sello):
        return 1
    # El bot interno del Modo Inspector: su base se arma con las paginas ya
    # escritas (herramientas/asistente.py, 11-10-2026).
    import asistente
    cuenta = asistente.escribir_base()
    texto = pagina(herramienta_asistente(asistente.pagina(cuenta, CANAL_COMUNIDAD, HERR_MENU)), sello).replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(RAIZ, asistente.ARCHIVO), 'wb').write(texto.encode('utf-8'))
    texto = pagina(herramienta_dictamen(asistente.dictamen_pagina()), sello).replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(RAIZ, asistente.DICTAMEN), 'wb').write(texto.encode('utf-8'))
    for arch, pag in ((asistente.SV_CHAT, servicios_chat(asistente.pagina(cuenta, CANAL_COMUNIDAD, solo='inspector'))),
                      (asistente.SV_RESPUESTA, servicios_chat(asistente.respuesta_pagina(), resp=True))):
        texto = pagina(pag, sello).replace('\r\n', '\n').replace('\n', '\r\n')
        open(os.path.join(RAIZ, arch), 'wb').write(texto.encode('utf-8'))
    print('asistente: %s con %d fichas %s' % (asistente.ARCHIVO, sum(cuenta.values()), cuenta))
    # La entrada de la versión de prueba (códigos de acceso), con su molde propio.
    import acceso
    acceso.escribir_entrada(sello)
    # Las páginas propias del Planisferio, al final: se escriben desde las páginas ya
    # generadas de la Enciclopedia (planisferio_espejo.py, 19-11-2026).
    import planisferio_espejo
    planisferio_espejo.generar()
    import sitemap
    return sitemap.generar(sello)


if __name__ == '__main__':
    sys.exit(generar())
