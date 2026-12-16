# -*- coding: utf-8 -*-
"""La pestaña Noticias, reestructurada como periódico (pedido del autor,
28-10-2026: «una nueva reestructuración tanto de diseño como de la
información… partiendo de una metodología u objetivo»).

Objetivo: que ninguna noticia sobre el dinero público se quede sin cotejar.
La página es un diario con nueve secciones y un método de siete pasos, del
rumor al documento. Separa la noticia (lo que pasó y lo que consta) de la
opinión (la Columna del Erario, nuestro argumento), y junta en el mismo lugar
el verificador, la réplica y la postura, el seguimiento de los casos, la mesa
de redacción (titulares que jalamos, rotulados «sin verificar») y la agenda
del erario (las fechas que fija la ley).

Las columnas y las notas siguen viviendo en columnas.js (COLUMNAS), que las
reparte: «Al momento» y «Verificado» son noticia; «Personajes», «Hechos» e
«Historia», la Columna. Aquí solo va el armazón, el método, la agenda y las
búsquedas de la mesa de redacción, que leen noticias.js y
recolectar_noticias.py. Ninguna cifra se escribe en este módulo.
"""
import json
import re
from urllib.parse import quote

ARCHIVO = 'noticias-relevantes.html'

# Desde el 29-10-2026 (pedido del autor: «quiero que aquí existan tres
# tarjetas… y que nos desglosen a cada una de sus páginas») la pestaña es un
# índice con tres tarjetas, y el diario se reparte en tres páginas. Cada
# sección vive en una sola: (archivo, ícono, nombre, lema, entrada, secciones).
DIARIO = 'noticias-auditavision.html'
VERIFICA = 'noticias-verifica.html'
SEGUIMIENTO = 'noticias-seguimiento.html'
PARTES = [
    (DIARIO, '🗞️', 'Auditavisión Noticias', 'La columna periodística: la noticia, verificada, y la opinión, con documentos',
     'El periódico de la plataforma: la noticia, cotejada afirmación por afirmación, y la opinión, parada en documentos. Elige una sección en la barra.',
     ('portada', 'al-momento', 'columnas')),
    (VERIFICA, '⚖️', 'Verifica una noticia', 'Del rumor al documento',
     'Pega la liga o el texto de lo que viste y lo ponemos junto al documento oficial, afirmación por afirmación.',
     ('verifica', 'hemeroteca', 'mesa', 'metodo', 'replica')),
    (SEGUIMIENTO, '🔔', 'Seguimiento: el caso no se olvida', 'Qué documento falta para cerrar cada caso, y cuándo debe llegar',
     'Cada caso abierto dice qué documento falta para cerrarlo. En la misma vista: los puntos ciegos, la memoria de promesas y la agenda del erario.',
     ('seguir', 'puntos-ciegos', 'promesas', 'agenda')),
]
# Las anclas viejas del diario de una sola página (noticias-relevantes.html#…),
# a la página donde viven ahora. «col-*» son las columnas.
ANCLAS = dict([(sid, arch + '#' + sid) for arch, *_r, secs in PARTES for sid in secs] +
              [('propon', VERIFICA + '#propon'), ('seguimientos', SEGUIMIENTO + '#seguimientos'), ('col-*', DIARIO)])
# Ronda 99D (16-12-2026, decisión del autor): el Noticiero queda sin doble barra. «Verifica» y «Seguimiento» comparten una
# sola barra de dos vistas (VISTAS): cada vista es una página y enseña juntas sus secciones. Las secciones que no están en
# una vista (la hemeroteca, cómo trabajamos, réplica y postura) se abren solas, por su ancla, desde las ligas discretas del
# colofón; la mesa de redacción queda como herramienta interna, sin liga pública. La réplica se mudó del diario viejo a
# «Verifica», y los puntos ciegos, a «Seguimiento»: sus anclas viejas se mandan solas a su página (mudadas(), noticias.js).
# (rótulo, página, id de la vista, secciones que enseña juntas)
VISTAS = (('Verificador de notas', VERIFICA, 'verifica', ('verifica',)),
          ('Seguimiento y puntos ciegos', SEGUIMIENTO, 'seguir', ('seguir', 'puntos-ciegos', 'promesas', 'agenda')))
# Las anclas de adentro de una sección, por su prefijo, y la página donde viven hoy.
PREFIJOS = (('ciego-', SEGUIMIENTO), ('promesa-', SEGUIMIENTO), ('col-', DIARIO))
# El formato anterior (noticias-auditavision.html) sigue vivo por sus ligas viejas y por los buscadores, pero ninguna liga
# pública del Noticiero lleva ya a él: estas secciones no se ofrecen en el cabezal, en los bloques ni en el colofón.
SIN_LIGA = ('portada', 'al-momento', 'columnas', 'mesa')


def vista_de(sid):
    """El id de la vista a la que pertenece una sección; la que no está en una vista se ve sola."""
    return next((v for _n, _p, v, secs in VISTAS if sid in secs), sid)


def mudadas(archivo):
    """Las anclas que ya no viven en esta página, con la página donde viven hoy: noticias.js manda ahí al lector."""
    m = {sid: arch for arch, *_r, secs in PARTES for sid in secs if arch != archivo}
    m.update({'propon': VERIFICA, 'seguimientos': SEGUIMIENTO})
    return {'ids': {k: v for k, v in m.items() if v != archivo}, 'prefijos': [[p, a] for p, a in PREFIJOS if a != archivo]}
BANDEJA = 'docs/noticias/bandeja.json'

CPEUM = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf'
LFPRH = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPRH.pdf'
LFRCF = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFRCF.pdf'

ESTILOS = ['noticias.css']
SCRIPTS = ['noticias.js']

# Las secciones del diario, en su orden: (id, ícono, nombre en la barra,
# título de la sección, entradilla). Los id «verifica», «al-momento»,
# «columnas», «replica», «seguir» y «propon» ya tenían enlaces de fuera
# (chat, preguntas de prueba, Aprende): no se cambian.
SECCIONES = [
    ('portada', '🗞️', 'Portada', 'Portada',
     'Lo más reciente, en corto: la noticia principal, lo que está pasando «Al momento» y lo último de la Columna.'),
    ('verifica', '⚖️', 'Verifica', 'El verificador: pega la nota y la cotejamos',
     'Pega la liga de una nota, un portal o un video, o el texto o la transcripción de lo que viste en redes. Leemos lo que dice, '
     'encontramos sus cifras, las ponemos junto al documento oficial y te damos nuestro dictamen, con la salud financiera de quien aparece en la nota.'),
    ('al-momento', '📰', 'Noticias', 'Noticias: lo que pasó y lo que consta',
     'Notas breves del día y el cotejo de lo que circula en redes, afirmación por afirmación. Aquí no opinamos: decimos qué consta en el '
     'documento oficial, qué tiene matices y qué falta probar.'),
    ('columnas', '✒️', 'Opinión', 'La Columna del Erario: nuestra opinión',
     'Aquí sí argumentamos: lo que pensamos del uso del dinero público y por qué, siempre parados en un documento. Personajes, hechos e historia '
     'que vale la pena conocer.'),
    ('replica', '✉️', 'Réplica y postura', 'Réplica y postura',
     'Quien es aludido puede responder, y lo que la parte aludida dijo en su propio documento se publica en sus palabras.'),
    ('seguir', '🔔', 'Casos abiertos', 'Casos abiertos: lo que falta para cerrarlos',
     'Cada caso abierto dice qué documento falta para cerrarlo. Síguelo y te avisamos cuando llegue, o pídele al Auditor que siga uno nuevo.'),
    # El detector de puntos ciegos (pedido del autor, 01-11-2026): lo que las
    # notas suelen esconder, en reglas que el verificador y el chat aplican solos.
    ('puntos-ciegos', '🔦', 'Puntos ciegos', 'Puntos ciegos: lo que una nota suele esconder',
     '%s preguntas que conviene hacerle a cualquier nota sobre el dinero público antes de creerle. El verificador y el Auditor las '
     'buscan solos en lo que pegues. Toca una para abrirla.'),
    # La hemeroteca (pedido del autor, 31-10-2026: «seguimiento como Animal
    # Político, La Jornada… vincular toda la información que gira sobre
    # finanzas públicas»): las notas de prensa que ya cotejamos, por medio.
    ('hemeroteca', '🗂️', 'Hemeroteca', 'Hemeroteca: las notas que ya cotejamos',
     'Lo que publicaron los medios sobre el dinero público y que ya pusimos junto al documento oficial: Animal Político, La Jornada, '
     'El Financiero y los demás, cada titular con su liga y con la nota donde lo cotejamos. Solo guardamos el titular, el medio y la fecha, '
     '<b>sin verificar</b>: lo que consta está en nuestro cotejo, no en el titular.'),
    ('mesa', '📡', 'Mesa de redacción', 'Mesa de redacción: lo que estamos jalando',
     'Titulares sobre finanzas públicas que juntamos de los buscadores de noticias para alimentar nuestra base. Llegan <b>sin verificar</b>: '
     'son la materia prima, no la noticia. Cualquiera la puedes mandar al verificador.'),
    # La memoria de promesas (pedido del autor, 01-11-2026): cada cifra que anuncia
    # un gobierno, seguida por Presupuesto, Cuenta Pública y ASF (promesas.py).
    ('promesas', '📣', 'Promesas', 'Memoria de promesas: lo que se anunció y lo que llegó',
     'Cada cifra que anuncia un gobierno, con su fecha y su documento, seguida hasta el Presupuesto, la Cuenta Pública y la Auditoría Superior.'),
    ('agenda', '🗓️', 'Agenda', 'Agenda del erario: lo que viene',
     'Las fechas que la ley fija para el dinero público: cuándo llega el Paquete Económico, cuándo se aprueba, cuándo informa Hacienda y cuándo entrega la Auditoría Superior.'),
    ('metodo', '🧭', 'Cómo trabajamos', 'Cómo trabajamos: del rumor al documento',
     'El método de la pestaña en siete pasos, y cómo nos puedes proponer una nota.'),
]

# El método (el objetivo de la pestaña dicho en pasos).
METODO = [
    ('📥', 'Captamos', 'Lo que circula: notas, portales, videos, transcripciones y publicaciones en redes. Llega por ti (el verificador y '
     '«Propón una nota») o por la mesa de redacción. Todo entra rotulado <b>sin verificar</b>.'),
    ('✂️', 'Desarmamos', 'Cada nota se parte en afirmaciones que se pueden comprobar y en cifras con su unidad: «se acotó», «lo paga el Estado», «mil millones».'),
    ('🔍', 'Cotejamos', 'Cada afirmación contra el documento oficial: ✅ consta, ⚠️ consta con matices, ❌ sin documento oficial o ⏳ pendiente. '
     'Lo pendiente dice a quién le toca publicarlo y entra al <a href="pendientes.html">Registro de pendientes</a>.'),
    ('📊', 'Interpretamos', 'Qué quiere decir con nuestros datos: el estado de resultados o la salud financiera de la institución, la cuenta con números '
     'redondos y las palabras del glosario que hacen falta.'),
    ('🗞️', 'Publicamos, por separado', 'La <b>noticia</b> (lo que pasó y lo que consta, sin opinión) y la <b>columna</b> (nuestro argumento, con documentos). '
     'Citamos al medio y a quien firma; no copiamos la nota.'),
    ('✉️', 'Escuchamos', 'La réplica de quien considera inexacto un dato nuestro se publica íntegra y sin comentarios; la postura de la parte aludida, en sus palabras.'),
    ('🔔', 'Seguimos', '«Lo que sigue» dice qué documento falta. Cuando llega, la nota cambia, quien la sigue recibe el aviso y el dato entra a la base '
     'que consulta el Auditor.'),
]

# La agenda del erario: fechas que fija la ley, cada una con su artículo.
# m: mes; d: día; ult: el último día hábil del mes (lo calcula noticias.js
# saltando sábados y domingos, sin días festivos, y lo dice). cuenta: la
# fecha no la dice la ley, es nuestra cuenta a partir de ella (derivado).
AGENDA = [
    {'m': 1, 'd': 30, 'que': 'Informe trimestral de Hacienda (octubre a diciembre)', 'quien': 'SHCP al Congreso',
     'ley': 'LFPRH, art. 107, fr. I', 'url': LFPRH, 'cuenta': '30 días naturales después del cierre del trimestre'},
    {'m': 2, 'd': 20, 'que': 'Informe General e informes individuales de la Cuenta Pública (tercera entrega)', 'quien': 'ASF a la Cámara de Diputados',
     'ley': 'LFRCF, arts. 33 y 35', 'url': LFRCF},
    {'m': 4, 'd': 1, 'que': 'Precriterios: objetivos y escenarios para el presupuesto del año siguiente', 'quien': 'SHCP al Congreso',
     'ley': 'LFPRH, art. 42, fr. I', 'url': LFPRH},
    {'m': 4, 'd': 30, 'que': 'Cuenta Pública del año anterior: lo que de verdad se gastó', 'quien': 'Ejecutivo a la Cámara de Diputados',
     'ley': 'Constitución, art. 74, fr. VI', 'url': CPEUM},
    {'m': 4, 'd': 30, 'que': 'Informe trimestral de Hacienda (enero a marzo)', 'quien': 'SHCP al Congreso',
     'ley': 'LFPRH, art. 107, fr. I', 'url': LFPRH, 'cuenta': '30 días naturales después del cierre del trimestre'},
    {'m': 5, 'd': 1, 'que': 'Informe semestral: cómo van las observaciones de la ASF', 'quien': 'ASF a la Cámara de Diputados',
     'ley': 'LFRCF, art. 38', 'url': LFRCF},
    {'m': 6, 'd': 30, 'que': 'Estructura programática del presupuesto que viene', 'quien': 'SHCP a la Cámara de Diputados',
     'ley': 'LFPRH, art. 42, fr. II', 'url': LFPRH},
    {'m': 6, 'ult': True, 'que': 'Informes individuales de auditoría (primera entrega)', 'quien': 'ASF a la Cámara de Diputados',
     'ley': 'LFRCF, art. 35', 'url': LFRCF},
    {'m': 7, 'd': 30, 'que': 'Informe trimestral de Hacienda (abril a junio)', 'quien': 'SHCP al Congreso',
     'ley': 'LFPRH, art. 107, fr. I', 'url': LFPRH, 'cuenta': '30 días naturales después del cierre del trimestre'},
    {'m': 9, 'd': 8, 'que': 'Paquete Económico: Ley de Ingresos, Presupuesto de Egresos y Criterios', 'quien': 'Ejecutivo al Congreso',
     'ley': 'Constitución, art. 74, fr. IV; LFPRH, art. 42, fr. III', 'url': CPEUM,
     'nota': 'El año en que cambia el Presidente, a más tardar el 15 de noviembre (Constitución, art. 74, fr. IV).'},
    {'m': 10, 'd': 20, 'que': 'Diputados aprueban la Ley de Ingresos', 'quien': 'Cámara de Diputados',
     'ley': 'LFPRH, art. 42, fr. IV', 'url': LFPRH},
    {'m': 10, 'd': 30, 'que': 'Informe trimestral de Hacienda (julio a septiembre)', 'quien': 'SHCP al Congreso',
     'ley': 'LFPRH, art. 107, fr. I', 'url': LFPRH, 'cuenta': '30 días naturales después del cierre del trimestre'},
    {'m': 10, 'ult': True, 'que': 'Informes individuales de auditoría (segunda entrega)', 'quien': 'ASF a la Cámara de Diputados',
     'ley': 'LFRCF, art. 35', 'url': LFRCF},
    {'m': 10, 'd': 31, 'que': 'El Senado aprueba la Ley de Ingresos', 'quien': 'Cámara de Senadores',
     'ley': 'LFPRH, art. 42, fr. IV', 'url': LFPRH},
    {'m': 11, 'd': 1, 'que': 'Informe semestral: cómo van las observaciones de la ASF', 'quien': 'ASF a la Cámara de Diputados',
     'ley': 'LFRCF, art. 38', 'url': LFRCF},
    {'m': 11, 'd': 15, 'que': 'Diputados aprueban el Presupuesto de Egresos', 'quien': 'Cámara de Diputados',
     'ley': 'Constitución, art. 74, fr. IV; LFPRH, art. 42, fr. V', 'url': CPEUM},
]

# Lo que jala la mesa de redacción: búsquedas en los buscadores de noticias
# (Bing Noticias y, de respaldo, Google Noticias). Solo se guardan el
# titular, el medio, la fecha y la liga; nunca el texto de la nota.
MESA = [
    ('presupuesto', '💰 Presupuesto y Paquete Económico', 'presupuesto de egresos Hacienda México'),
    ('deuda', '📉 Deuda pública', 'deuda pública México Hacienda'),
    ('asf', '🔎 Auditoría Superior', 'Auditoría Superior de la Federación'),
    ('impuestos', '🧾 Impuestos y SAT', 'SAT recaudación impuestos México'),
    ('contratos', '📑 Contratos y licitaciones', 'licitación adjudicación directa gobierno México'),
    ('empresas', '🛢️ Pemex y CFE', 'Pemex CFE finanzas deuda'),
    ('salud', '🏥 IMSS, ISSSTE y salud', 'IMSS ISSSTE presupuesto'),
    ('estados', '🗺️ Estados y municipios', 'participaciones federales estados municipios'),
    ('medios', '📰 Lo que publican los medios', 'finanzas públicas en los medios que seguimos por nombre'),
]

# Los medios que la mesa sigue por nombre (pedido del autor, 02-11-2026:
# «un agente de seguimiento de publicaciones… Animal Político, La Jornada, El
# Financiero, El Informador… Latinus»). Cada uno se busca con su dominio y
# TEMAS_MEDIOS; lo que junta va al tema «medios» de la bandeja, rotulado «sin
# verificar», y la misma historia contada por varios medios se agrupa.
MEDIOS = [
    ('Animal Político', 'animalpolitico.com'),
    ('La Jornada', 'jornada.com.mx'),
    ('El Financiero', 'elfinanciero.com.mx'),
    ('El Informador', 'informador.mx'),
    ('Latinus', 'latinus.us'),
    ('El Economista', 'eleconomista.com.mx'),
    ('Proceso', 'proceso.com.mx'),
    ('Expansión', 'expansion.mx'),
]
TEMAS_MEDIOS = 'presupuesto OR deuda OR "Auditoría Superior" OR licitación OR Hacienda OR desvío'


# El tablero del Noticiero (reestructura del autor, 16-11-2026: «verificación
# y reestructuración de la pestaña Noticiero teniendo en cuenta las novedades
# de los servicios… y el objetivo… del modo Periodista»). La pestaña es un
# tablero: cada sección tiene su tarjeta, agrupada por su página (PARTES), y
# cada página muestra una sección a la vez (pestañas de noticias.js). Una
# sección nueva necesita aquí su línea de tarjeta, o la generación se detiene.
TARJETA = {
    'portada': 'Lo más reciente, de un vistazo',
    'al-momento': 'Las notas del día y el cotejo de lo que circula',
    'columnas': 'La Columna del Erario: nuestro argumento, con documentos',
    'replica': 'Lo que responde quien fue aludido',
    'verifica': 'Pega la liga o el texto y lo cotejamos',
    'puntos-ciegos': 'Lo que una nota suele esconder',
    'hemeroteca': 'Las notas de los medios que ya cotejamos',
    'mesa': 'Los titulares que estamos jalando, sin verificar',
    'metodo': 'Del rumor al documento, en siete pasos, y propón una nota',
    'seguir': 'Qué documento falta para cerrar cada caso',
    'promesas': 'Lo que se anunció y lo que llegó',
    'agenda': 'Las fechas que la ley fija para el dinero público',
}
GRUPO = {DIARIO: '🗞️ Lee: el periódico', VERIFICA: '⚖️ Verifica: del rumor al documento', SEGUIMIENTO: '🔔 Sigue: el caso no se olvida'}
PERIODISMO = 'periodismo-en-riesgo.html'
CHAT = 'herramienta-inspector-pregunta.html'

# El puente al modo Periodista y a Servicios, al pie de cada página y en el
# tablero: (título, texto, preguntas para el modo Periodista, servicios). Las
# preguntas son de las que ya contesta el chat (preguntas_auditor.json); los
# servicios se leen de SERVICIOS y COBRO de apartados.py: nunca un monto.
PUENTE = {
    ARCHIVO: ('¿Trabajas en una redacción o investigas por tu cuenta?', None,
              ('Noticias de hoy', '¿Qué pasó con Dos Bocas?', 'Segalmex', '¿Qué obras no han publicado sus cifras?'),
              ('temporada', 'revision', 'expediente', 'seguimiento')),
    DIARIO: ('¿Tu redacción necesita esto en campaña?',
             'El verificador y la memoria de promesas, con acompañamiento, para tu equipo.',
             ('Noticias de hoy', '¿Qué pasó con Dos Bocas?', 'Tren Maya'), ('temporada',)),
    VERIFICA: ('¿Necesitas cotejar algo más grande que una nota?',
               'Una pregunta delimitada o un caso completo, revisado contra los documentos públicos que lo responden.',
               ('¿Qué es el huachicol fiscal?', 'Modalidad 40', 'Segalmex'), ('revision', 'expediente')),
    SEGUIMIENTO: ('¿Quieres que vigilemos un tema por ti?',
                  'Un tema que cambia (contratos, presupuesto, auditorías), vigilado, con aviso de cada cambio y su documento.',
                  ('¿Qué obras no han publicado sus cifras?', 'Tren Maya', 'Segalmex'), ('seguimiento', 'expediente')),
}


def _q(t):
    from urllib.parse import quote
    return '%s?modo=periodista&amp;q=%s' % (CHAT, quote(t))


# Ronda 99C (16-12-2026, decisión del autor): Garantías cívicas y Periodismo en riesgo salen de las tarjetas de la portada
# y del cabezal; quedan como ligas discretas en el colofón de toda página del Noticiero. Las dos páginas no cambian.
# Ronda 99D: se suman la hemeroteca, cómo trabajamos y réplica y postura, que dejaron de ser pestañas.
COLOFON_LIGAS = (('Hemeroteca', VERIFICA + '#hemeroteca'), ('Cómo trabajamos', VERIFICA + '#metodo'),
                 ('Réplica y postura', VERIFICA + '#replica'), ('Garantías cívicas', 'garantias.html'), ('Periodismo en riesgo', PERIODISMO))


def _colofon_ligas():
    return ('  <p class="nt-col-ligas"><span>También en el Noticiero:</span> %s</p>\n'
            % ' <span aria-hidden="true">·</span> '.join('<a href="%s">%s</a>' % (u, n) for n, u in COLOFON_LIGAS))


def puente(archivo, colofon=False):
    """La franja al pie: el modo Periodista (con preguntas que ya contesta) y
    los servicios que vienen al caso, con su forma de cobro. Nunca un monto.
    Ronda 99C: en la portada el modo Periodista ya va arriba, en la banda del Verificador (prime()), así que su colofón
    trae solo los servicios; toda página cierra con las ligas discretas de COLOFON_LIGAS."""
    import html as h
    import apartados
    tit, tx, preguntas, servs = PUENTE[archivo]
    por_id = {x[0]: x for x in apartados.SERVICIOS}
    if tx is None:
        tx = next(p[3] for p in apartados.PERFILES if p[1].startswith('Periodismo'))
    lis = '\n'.join(
        '      <li><a class="nt-pu-serv" href="%s#sv-%s"><span aria-hidden="true">%s</span><span><b>%s</b><small>%s</small>'
        '<em>%s</em></span></a></li>' % (apartados.SV_CATALOGO, sid, por_id[sid][1], h.escape(por_id[sid][2]), h.escape(por_id[sid][3]),
                                         h.escape(apartados.COBRO[sid])) for sid in servs)
    chips = ' '.join('<a class="nt-chip" href="%s">%s</a>' % (_q(q), h.escape(q)) for q in preguntas)
    modo = ('  <div class="nt-pu-modo">\n'
            '    <h2 class="nt-pu-tit"><span aria-hidden="true">📰</span> Pregúntaselo al Auditor en modo Periodista</h2>\n'
            '    <p>Te cuenta <b>lo que casi nadie te cuenta, con documento</b>: lo que la ASF dejó por aclarar, lo que una dependencia no ha '
            'publicado y quién lo debe, y qué consta de lo que circula. Nunca un rumor ni una filtración.</p>\n'
            '    <p class="nt-pu-chips">%s</p>\n'
            '    <p class="nt-acciones"><a class="nt-btn" href="%s?modo=periodista">📰 Abrir el modo Periodista</a></p>\n'
            '  </div>\n') % (chips, CHAT)
    sola = archivo == ARCHIVO
    return ('<aside class="nt-puente%s%s" aria-label="%s">\n'
            '%s'
            '  <div class="nt-pu-servs">\n'
            '    <h2 class="nt-pu-tit"><span aria-hidden="true">🧰</span> %s</h2>\n'
            '    <p>%s</p>\n'
            '    <ul class="nt-pu-lista">\n%s\n    </ul>\n'
            '    <p class="nt-acciones"><a class="nt-btn nt-btn-sec" href="servicios-tu-perfil.html">👤 Servicios para periodismo</a> '
            '<a class="nt-btn nt-btn-sec" href="%s">📝 Solicita una cotización</a></p>\n'
            '    <p class="nt-pie">Leer, verificar y seguir un caso aquí es gratis. Lo de pago es el trabajo a la medida, y nunca cambia '
            'lo que publicamos.</p>\n'
            '  </div>\n'
            '%s'
            '</aside>') % (' nt-colofon' if colofon else '', ' nt-colofon-uno' if sola else '',
                           'Los servicios para redacciones' if sola else 'El modo Periodista y los servicios',
                           '' if sola else modo, h.escape(tit), h.escape(tx), lis, apartados.SV_COTIZA, _colofon_ligas())


def tablero():
    """Las tarjetas del índice: [(grupo, id, página, (ícono, nombre, lema))]."""
    falta = [i for i, *_r in SECCIONES if i not in TARJETA]
    if falta:
        raise SystemExit('noticias.py: falta la línea de tarjeta (TARJETA) de: %s' % ', '.join(falta))
    out = []
    for arch, *_r, secs in PARTES:
        for n, sid in enumerate(secs):
            _i, ico, nom, _t, _e = next(x for x in SECCIONES if x[0] == sid)
            out.append((GRUPO[arch] if n == 0 else '', 'ir-' + sid, arch + '#' + sid, (ico, nom, TARJETA[sid])))
    out.append(('🛡️ Quienes informan', 'ir-periodismo', PERIODISMO,
                ('🛡️', 'Periodismo en riesgo', 'Las agresiones a la prensa, con el informe del Mecanismo de Protección')))
    # Ronda 7 (22-11-2026, decisión del autor): Garantías cívicas se muda de Comunidad al Noticiero.
    out.append(('🧭 Tus garantías', 'ir-garantias', 'garantias.html',
                ('🧭', 'Garantías cívicas', 'A qué puerta tocar si viste algo raro con el dinero público, y qué te protege')))
    return out


# Ronda 99G: el veredicto de una verificación se dice con los mismos rótulos de su página (RES_TX), sin emoji: cuántas de
# sus afirmaciones constan, cuántas llevan matiz, cuántas no tienen documento y cuántas siguen pendientes. Sin calificación.
VEREDICTO = (('consta', 'nt-ver-ok', 'consta', 'constan'), ('matiz', 'nt-ver-mat', 'con matices', 'con matices'),
             ('no consta', 'nt-ver-no', 'sin documento oficial', 'sin documento oficial'), ('pendiente', 'nt-ver-pen', 'pendiente', 'pendientes'))


def _veredicto(c):
    ct = c.get('cotejo') or []
    falta = sorted({x['res'] for x in ct} - {v[0] for v in VEREDICTO})
    if falta:
        raise SystemExit('noticias.py: un resultado del cotejo no tiene rótulo en VEREDICTO: %s' % ', '.join(falta))
    out = []
    for res, clase, uno, varios in VEREDICTO:
        k = sum(1 for x in ct if x['res'] == res)
        if k:
            out.append('<span class="nt-ver %s">%d %s</span>' % (clase, k, uno if k == 1 else varios))
    return ''.join(out)


# La investigación que se arma con las mismas citas de una verificación (auditorias_base.py lee esa misma nota o su
# módulo): se dice aquí para que la liga lleve a la suya y no a otra que solo la menciona. Nota o investigación que no
# exista detiene la generación. Las demás notas siguen la regla del expediente (expedientes_inv._cita()).
NOTA_AUDITORIA = {
    'diputados-bono-aguinaldo-diciembre-2026': 'congreso-remuneraciones',
    'ley-catastral-predial-valor-catastral': 'impuesto-predial-mexico',
    'imss-viabilidad-2035-reservas-pasivo-laboral': 'imss-viabilidad-2035',
    'imss-bienestar-proveedores-adeudos': 'imss-bienestar-proveedores',
    'oxfam-salario-minimo-recaudacion': 'salario-recaudacion',
    'publicidad-oficial-televisa-multimedios-jornada': 'publicidad-oficial',
    'antilavado-inmobiliario-umbrales-calendario': 'antilavado-inmobiliario',
}


def _caso_de(c, cols=None):
    """La Auditoría en imágenes a la que pertenece una verificación, si la hay: la de NOTA_AUDITORIA o, si no está ahí, la
    primera del catálogo que cumpla la regla del expediente (la nombra, la cita con su liga o está en VINCULOS)."""
    import auditorias as au
    import expedientes_inv
    ids = [a[0] for a in au.AUDITORIAS]
    if cols is not None:
        mal = [k for k, v in NOTA_AUDITORIA.items() if k not in cols or v not in ids]
        if mal:
            raise SystemExit('noticias.py: NOTA_AUDITORIA nombra una nota o una investigación que no existe: %s' % ', '.join(mal))
    if c['id'] in NOTA_AUDITORIA:
        return NOTA_AUDITORIA[c['id']]
    for i in ids:
        if expedientes_inv._cita(i, c):
            return i
    return None


def ultimas(n=5):
    """«Últimas verificaciones del día» (Ronda 99G; antes «Verificaciones recientes», Ronda 99D): las notas «Al momento»
    más nuevas, compactas (cinco como mucho), cada una con su veredicto a la vista (_veredicto()) y, cuando pertenece a
    una investigación, la liga a su Auditoría en imágenes (directa, servicios_fichas.DIRECTAS) y a su expediente (por el
    Auditor, como toda liga entre pestañas). La nota completa sigue en su página propia."""
    import html as h
    import asistente_personajes
    import auditorias as au
    todas = {c['id'] for c in asistente_personajes.columnas()[0]}
    cols = [c for c in asistente_personajes.columnas()[0] if c['seccion'] == 'Al momento']
    cols.sort(key=lambda c: (_dia(c), c['id']), reverse=True)

    def li(c):
        y, m, d = _dia(c)
        caso = _caso_de(c, todas)
        pie = ''
        if caso:
            v = au.vinculo(caso)
            pie = ('<p class="nt-ult-pie"><a href="%s" data-directa="seo">Su auditoría en imágenes<span class="nt-vh">: %s</span></a> %s</p>'
                   % (au.archivo(caso), h.escape(v['tit']), _expediente(caso)))
        return ('    <li><a class="nt-ult-a" href="%s"><time datetime="%04d-%02d-%02d">%d de %s de %d</time><b>%s</b>'
                '<span class="nt-ver-fila">%s</span></a>%s</li>'
                % (AL_MOMENTO % c['id'], y, m, d, d, _MES[m - 1], y, h.escape(c['titulo']), _veredicto(c), pie))
    return ('<section class="nt-ix nt-ix-lista nt-ix-dia" id="verificaciones" aria-labelledby="ntUltTit">\n'
            '  <p class="nt-kicker">Al momento</p>\n'
            '  <h2 class="nt-ix-tit" id="ntUltTit">Últimas verificaciones del día</h2>\n'
            '  <p class="nt-galeria-txt">Lo que circuló, puesto junto al documento oficial, afirmación por afirmación. Cada una dice su veredicto '
            'y, si pertenece a una investigación, lleva a ella.</p>\n'
            # Ronda 50: noticiero-vivo.js pone aquí arriba las notas que la administración publicó desde la mesa de
            # redacción (tabla noticiero_notas). Sin red, la lista queda con estas, escritas en la página.
            '  <ol class="nt-ix-ult" data-nt-vivo>\n%s\n  </ol>\n'
            '  <p class="nt-acciones"><a class="nt-btn nt-btn-sec" href="%s#verifica">Verificar otra nota</a> '
            '<a class="nt-btn nt-btn-sec" href="%s#seguir">Casos en seguimiento</a></p>\n'
            '</section>') % ('\n'.join(li(c) for c in cols[:n]), VERIFICA, SEGUIMIENTO)


def cierre_indice():
    # Ronda 7: «Lo último, verificado» sube al arranque del portal (portada()); aquí queda el puente.
    return '<div class="nt-indice">\n%s\n</div>' % puente(ARCHIVO, colofon=True)


def _expediente(id_, clase=''):
    """La liga al expediente de una investigación (auditorias.vinculo()). Es de otra pestaña: pasa por el Auditor, como
    toda liga entre pestañas; su texto completo («Su expediente de …») es la pregunta con que llega."""
    import html as h
    import auditorias as au
    v = au.vinculo(id_)
    return ('<a%s href="%s">Su expediente<span class="nt-vh"> de %s</span></a>'
            % ((' class="%s"' % clase) if clase else '', v['ex'], h.escape(v['tit'])))


def _mini(id_):
    """La miniatura ligera de una investigación (miniaturas.py): la ilustración original no se toca."""
    import os
    mini = 'assets/auditor/img/mini/%s.webp' % id_
    if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), mini)):
        raise SystemExit('noticias.py: falta la miniatura de %s (corre herramientas/miniaturas.py)' % id_)
    return mini


def _galeria():
    """«Auditorías en imágenes · Expedientes abiertos»: el catálogo completo, cada investigación con su liga directa
    (data-directa="seo", servicios_fichas.DIRECTAS), su expediente y «Guardar en mi portafolio». Ronda 99D: con el filtro en
    3 vías de la plataforma (mo_observatorio.filtro3() y filtros3.js): por modo del Auditor, por tema (auditorias.CANALES) y
    por palabra. Todo sale del catálogo único (auditorias.AUDITORIAS, vinculo(), canal_de() y modo_de()); los conteos se
    cuentan, y van sin fecha porque ninguna está cotejada (Ronda 71)."""
    import html as h
    import asistente
    import auditorias as au
    import mo_observatorio as ob
    nom = {m[0]: m[2] for m in asistente.MODOS}
    tarj, modos = [], []
    for id_, _img, _nota, alt, etq, tit, _q in au.AUDITORIAS:
        modo = au.modo_de(id_)
        if modo not in nom:
            raise SystemExit('noticias.py: el modo de %s (%s) no es un modo del Auditor' % (id_, modo))
        if modo not in modos:
            modos.append(modo)
        tarj.append('    <li data-f3-item data-canal="%s" data-p="%s"><a class="nt-gal-a" href="%s" data-directa="seo">'
                    '<img src="%s" alt="%s" loading="lazy" width="320" height="180">'
                    '<small>%s</small><b>%s</b></a><p class="nt-gal-pie">%s %s</p></li>'
                    % (au.canal_de(id_)[0], modo, au.archivo(id_), _mini(id_), h.escape(alt, quote=True), h.escape(_sin_emoji(etq)), h.escape(tit),
                       _expediente(id_), au.guarda(id_, tit, 'nt-guarda')))
    orden = [m[0] for m in asistente.MODOS]
    filtro = ob.filtro3('ntGalLista', 'auditorías', [(m, 'Modo ' + nom[m]) for m in sorted(modos, key=orden.index)],
                        [('canal', 'Tema', [(c[0], c[1]) for c in au.CANALES])], 'busca por palabra: tren, deuda, predial', art='las')
    return ('<section class="nt-galeria" id="auditorias" aria-labelledby="ntGalTit">\n'
            # Ronda 99G: el conteo va en el rótulo y se cuenta del catálogo, nunca se escribe.
            '  <p class="nt-kicker">%d Auditorías en imágenes</p>\n'
            '  <h2 class="nt-ix-tit" id="ntGalTit">Expedientes abiertos</h2>\n'
            '  <p class="nt-galeria-txt">El cuerpo de investigaciones del diario: cada auditoría con su lectura breve, sus cifras, sus documentos '
            'y su expediente. Fíltralas por modo, por tema o por palabra, y guarda las que quieras seguir. Leerlas es gratis.</p>\n'
            '  %s\n'
            '  <ul id="ntGalLista">\n%s\n  </ul>\n'
            '  <p class="nt-acciones"><a class="nt-btn" href="%s" data-directa="seo">Explorar por tema en el Centro de Investigaciones</a> '
            '<a class="nt-btn nt-btn-sec" href="%s" data-directa="seo">Mi portafolio</a></p>\n'
            '</section>') % (len(tarj), filtro, '\n'.join(tarj), au.centro_liga(), au.centro_liga(pestana='portafolio'))


def _sin_emoji(t):
    """El rótulo de una investigación sin su emoji de arranque: la portada va sin emojis."""
    return re.sub(r'^[^\wÁÉÍÓÚÑáéíóúñ¿¡«(]+', '', t)


# Ronda 99C: la banda de arriba del Noticiero es el Verificador, con el modo Periodista a un toque. Sus preguntas son del
# banco del Auditor (si una deja de estar, la generación se detiene) y llevan &listo=1: nada se gasta hasta confirmarlas.
PRIME = ('Noticias de hoy', '¿Qué pasó con Dos Bocas?', 'Segalmex')


def prime():
    import html as h
    import os
    banco = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preguntas_auditor.json'), encoding='utf-8'))
    hay = {x['q'] for x in banco['preguntas']}
    falta = [q for q in PRIME if q not in hay]
    if falta:
        raise SystemExit('noticias.py: las preguntas de PRIME deben estar en preguntas_auditor.json; falta: %s' % ', '.join(falta))
    chips = ' '.join('<a class="nt-chip" href="%s&amp;listo=1">%s</a>' % (_q(q), h.escape(q)) for q in PRIME)
    return ('<section class="nt-prime" aria-labelledby="ntPrimeTit">\n'
            '  <div class="nt-prime-tx">\n'
            '    <p class="nt-kicker">Verifica una noticia</p>\n'
            '    <h2 id="ntPrimeTit">¿Viste una nota o un video sobre dinero público?</h2>\n'
            '    <p>Contrasta sus cifras contra los documentos oficiales: pega la liga o el texto y lo ponemos junto al documento, '
            'afirmación por afirmación. Una nota es el punto de partida, nunca la fuente.</p>\n'
            '  </div>\n'
            '  <div class="nt-prime-acc">\n'
            '    <p class="nt-acciones"><a class="nt-btn" href="%s#verifica">Verificar una nota</a></p>\n'
            '    <p class="nt-prime-chips"><span>O pregúntale al Periodista:</span> %s</p>\n'
            '  </div>\n'
            '</section>') % (VERIFICA, chips)


_MES = ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre')


def _dia(c):
    """La fecha de una columna, para ordenar: (año, mes, día). «Al momento» la trae como dd-mm-aaaa; las demás, en su
    «actualizado», como dd-mm-aaaa o «28 de noviembre de 2026»."""
    import re
    t = c.get('fecha') or c.get('actualizado') or ''
    m = re.match(r'(\d{1,2})-(\d{1,2})-(\d{4})', t)
    if m:
        return int(m.group(3)), int(m.group(2)), int(m.group(1))
    m = re.match(r'(\d{1,2}) de (\w+) de (\d{4})', t)
    if m and m.group(2) in _MES:
        return int(m.group(3)), _MES.index(m.group(2)) + 1, int(m.group(1))
    raise SystemExit('noticias.py: no se pudo leer la fecha de la columna %s (%r)' % (c['id'], t))


# Ronda 33 (27-11-2026, encargo del autor: la portada como diario clásico de gran formato). El cabezal lleva la línea de
# edición (la fecha viva) y la barra de secciones.
# Ronda 99C (16-12-2026, decisión del autor): la barra queda en tres destinos, y las tarjetas del tablero, en dos bloques
# (BLOQUES).
# Ronda 99G (16-12-2026, decisión del autor): la barra queda en dos destinos. «Archivo y Mi portafolio» se quitó y no vuelve:
# duplicaba la galería de la portada, y «Mi portafolio» ya vive en la barra lateral y en el panel del Auditor. El Centro de
# Investigaciones sigue vivo como archivo: se llega a él desde los botones al pie de la galería (directos, DIRECTAS).
CENTRO = 'expedientes-investigacion.html'
CABEZAL_NAV = (('Portada y Auditorías', ARCHIVO), ('Verifica y da seguimiento', VERIFICA))
# La página interior que marca cada destino del cabezal (Seguimiento vive con Verifica).
CABEZAL_DE = {SEGUIMIENTO: VERIFICA}
# Los dos bloques de «Secciones del diario»: (rótulo, título, renglones). Un renglón es el id de una sección de SECCIONES
# (con su nombre y su lema de TARJETA, o los que aquí se digan) o una liga propia: (id, nombre, lema, liga). Toda sección
# de SECCIONES debe estar en un bloque, o la generación se detiene.
BLOQUES = (
    ('Del rumor al documento', 'Verifica y da seguimiento',
     ('verifica', 'seguir', 'puntos-ciegos', 'promesas', 'agenda')),
    ('Lo publicado y lo guardado', 'Archivo e investigaciones',
     (('auditorias', 'Auditorías en imágenes', 'El catálogo completo, con filtro por tema y por modo', '#auditorias'),
      ('centro', 'Centro de Investigaciones', 'Cada auditoría con su expediente, por canal', CENTRO + '#auditorias'),
      ('portafolio', 'Mi portafolio', 'Lo que guardaste, solo en tu navegador', CENTRO + '#portafolio'))),
)
# Ronda 99D: la hemeroteca, cómo trabajamos y réplica y postura van solo en el colofón (COLOFON_LIGAS); las secciones del
# formato anterior y la mesa de redacción (SIN_LIGA) no se ofrecen.
EN_COLOFON = ('hemeroteca', 'metodo', 'replica')


# Ronda 53: el papel y el cabezal van en todas las páginas del Noticiero (PAPEL lo leen apartados.noticias() y
# paginas_al_momento()); «nt-papel-int» distingue a las interiores de la portada.
PAPEL = {'body_clase': 'nt-papel nt-papel-int', 'cab_extra': 'nt-portal-cab', 'sin_icono_lema': True}


def cabezal(actual=ARCHIVO):
    marca = CABEZAL_DE.get(actual, actual)

    def a(n, u):
        return '<a href="%s"%s%s>%s</a>' % (u, ' data-directa="seo"' if u == CENTRO else '', ' aria-current="page"' if u == marca else '', n)
    ligas = ''.join(a(n, u) for n, u in CABEZAL_NAV)
    return ('<p class="nt-cab-fecha"><time id="ntHoy"></time></p>'
            '<p class="nt-cab-edic">México · Edición verificada</p>'
            '<nav class="nt-cab-nav" aria-label="Secciones del diario">%s</nav>'
            # La fecha viva: en la portada la pinta además el guion de portada(); aquí va para todas.
            '<script>(function () { var t = document.getElementById(\'ntHoy\'); if (t) t.textContent = new Date().toLocaleDateString(\'es-MX\', '
            '{ weekday: \'long\', day: \'numeric\', month: \'long\', year: \'numeric\' }); })();</script>' % ligas)


def secciones_diario():
    """Ronda 99C: las secciones del diario, en dos bloques (BLOQUES). Las ligas y los id («pestana-ir-<sección>») de las
    secciones son los de tablero(); las dos ligas al Centro de Investigaciones van directas."""
    import html as h
    tab = {sid[3:]: (pag, nom, lema) for _g, sid, pag, (_ico, nom, lema) in tablero() if sid[3:] in TARJETA}
    puestas, cols = set(), []
    for _k, _t, filas in BLOQUES:
        lis = []
        for f in filas:
            f = (f, None, None) if isinstance(f, str) else f
            if len(f) == 4:
                sid, nom, lema, pag = f
                extra = '' if pag.startswith('#') else ' data-directa="seo"'
            else:
                sid, nom, lema = f
                if sid not in tab:
                    raise SystemExit('noticias.py: BLOQUES nombra una sección que no existe: %s' % sid)
                pag, nom, lema, extra = tab[sid][0], nom or tab[sid][1], lema or tab[sid][2], ''
                puestas.add(sid)
            lis.append('          <li><a id="pestana-ir-%s" href="%s"%s><b>%s</b><small>%s</small></a></li>' % (sid, pag, extra, h.escape(nom), h.escape(lema)))
        cols.append(lis)
    en_col = {u.split('#')[1] for _n, u in COLOFON_LIGAS if '#' in u}
    falta = [s for s in tab if s not in puestas and s not in SIN_LIGA and s not in EN_COLOFON]
    sobra = [s for s in puestas if s in SIN_LIGA] + [s for s in EN_COLOFON if s not in en_col]
    if falta or sobra:
        raise SystemExit('noticias.py: cada sección va en un bloque de BLOQUES, en el colofón (EN_COLOFON) o en SIN_LIGA, y solo en uno. Revisa: %s'
                         % ', '.join(falta + sobra))
    return ('      <section class="nt-secs nt-secs-dos" aria-labelledby="ntSecsTit">\n'
            '        <h2 class="nt-secs-tit" id="ntSecsTit">Secciones del diario</h2>\n'
            '        <div class="nt-secs-cols">\n%s\n        </div>\n      </section>') % '\n'.join(
        '        <div class="nt-secs-col">\n          <p class="nt-secs-k">%s</p>\n          <h3>%s</h3>\n          <ul>\n%s\n          </ul>\n        </div>'
        % (h.escape(k), h.escape(tt), '\n'.join(c)) for (k, tt, _f), c in zip(BLOQUES, cols))


def portada():
    """El arranque del portal. Ronda 99D (decisión del autor): bajo la banda del Verificador (prime()) van solo dos bloques,
    «Al momento · Últimas verificaciones del día» (ultimas(): cinco, con su veredicto y su investigación; Ronda 99G) y
    «Auditorías en imágenes · Expedientes abiertos» (_galeria()), sin investigación destacada ni carrusel; cierra el recuadro
    de las alertas por correo."""
    return ('<div class="nt-indice nt-portal nt-diario nt-dos">\n%s\n%s\n%s\n%s\n</div>') % (
        prime(), ultimas(), _galeria(), __import__('alertas').recuadro())


def datos():
    return {'agenda': AGENDA, 'mesa': [{'id': i, 't': t, 'q': q} for i, t, q in MESA], 'bandeja': BANDEJA,
            'medios': [{'n': n, 'd': d} for n, d in MEDIOS], 'temasMedios': TEMAS_MEDIOS}


def _sec(id_, ico, tit, entrada, cuerpo, clase=''):
    return ('<section class="nt-sec%s" id="%s" data-nt-vista="%s" aria-labelledby="%s-tit">\n'
            '  <header class="nt-sec-cab"><h2 class="nt-tit" id="%s-tit"><span aria-hidden="true">%s</span> %s</h2>\n'
            '  <p class="nt-entrada">%s</p></header>\n%s\n</section>') % (clase, id_, vista_de(id_), id_, id_, ico, tit, entrada, cuerpo)


def _metodo():
    pasos = '\n'.join('    <li><span class="nt-paso-n" aria-hidden="true">%s</span><div><b>%d. %s</b><p>%s</p></div></li>' % (i, n, t, x)
                      for n, (i, t, x) in enumerate(METODO, 1))
    return ('  <p class="nt-objetivo"><b>Nuestro objetivo:</b> que ninguna noticia sobre el dinero público se quede sin cotejar. '
            'Lo que circula es el punto de partida; el documento oficial, la última palabra.</p>\n'
            '  <ol class="nt-metodo">\n%s\n  </ol>\n'
            '  <div class="nt-propon" id="propon">\n'
            '    <h3 class="nt-sub" id="propon-tit">✍️ Propón una nota</h3>\n'
            '    <p>Mándanos la liga de la nota, el video o la publicación, con lo que te llamó la atención. Pasa por los siete pasos, y si '
            'tiene que ver con el dinero público, se publica como nota «Al momento», como cotejo de Verificamos o da pie a una columna.</p>\n'
            '    <p class="nt-acciones"><a class="nt-btn" href="comunidad-tema.html" data-puerta="tema">💡 Proponer una nota</a> '
            '<a class="nt-btn nt-btn-sec" href="#verifica">⚖️ Mejor la verifico yo</a></p>\n'
            '    <p class="nt-pie">No publicamos el nombre de personas privadas, y una acusación no es una condena. Las reglas completas: '
            '<a href="pilares.html">nuestros pilares</a> y <a href="https://github.com/uzoraproductos-arch/a/blob/claude/funny-turing-imtm54/docs/VERIFICAMOS.md" target="_blank" rel="noopener">el protocolo de Verificamos ↗</a>.</p>\n'
            '  </div>') % pasos


def construir(base, ref, archivo=DIARIO):
    import insp_nota
    import promesas
    import puntos_ciegos
    parte = next(p for p in PARTES if p[0] == archivo)
    mias = [x for x in SECCIONES if x[0] in parte[5]]
    if archivo == DIARIO:
        # El formato anterior conserva sus propias secciones como vistas, para seguirse pudiendo leer.
        nav = '\n'.join('    <a href="#%s" data-nt-ver="%s">%s</a>' % (i, i, n) for i, _ico, n, _t, _e in mias)
    else:
        nav = '\n'.join('    <a href="%s#%s" data-nt-ver="%s"%s>%s</a>' % ('' if pag == archivo else pag, v, v, ' aria-current="page"' if pag == archivo else '', n)
                        for n, pag, v, _s in VISTAS)
    # Ronda 99E: dentro de una vista con varias secciones se ve una a la vez, con píldoras (como las sub-vistas de la Estación
    # Ciudadana, Ronda 95). El ancla de cada píldora es el id de su sección, así que toda liga de adentro (#puntos-ciegos,
    # #ciego-<id>, #promesa-<id>, #agenda) abre la suya; sin JavaScript se ven todas, una tras otra, y las píldoras son ligas.
    juntas = next((secs for _n, pag, _v, secs in VISTAS if pag == archivo and len(secs) > 1), ())
    indice = ('<nav class="nt-pils" data-nt-vista="%s" aria-label="Las partes de esta vista">\n%s\n</nav>\n' % (
        vista_de(juntas[0]), '\n'.join(
            '    <a href="#%s" data-nt-pil="%s"%s>%s</a>' % (i, i, ' aria-current="true"' if i == juntas[0] else '', n)
            for i, _ico, n, _t, _e in mias if i in juntas))) if juntas else ''
    cuerpos = {
        'portada': ('<div id="noticiasPortada" class="nt-portada-raiz"><noscript><p>La portada necesita JavaScript.</p></noscript></div>'),
        'verifica': insp_nota.construir(base, ref) +
                    '\n<p class="nt-pie">Es la misma aplicación «Contrasta una nota» de Herramientas y del Auditor. Para un cotejo frase por frase, '
                    'pregúntale al Auditor «¿es cierto que…?», o <a href="#propon">propón la nota</a> para que la publiquemos.</p>',
        'al-momento': '<div id="noticiasDiario" class="col-diario"><noscript><p>Las noticias necesitan JavaScript.</p></noscript></div>',
        'columnas': '<div id="columnasDiario" class="col-diario col-opinion"><noscript><p>Las columnas necesitan JavaScript.</p></noscript></div>',
        'replica': ('<div class="nt-dos">\n'
                    '  <div class="nt-caja"><h3 class="nt-sub">✉️ La réplica</h3><p>La pide quien considera que un dato nuestro sobre él es inexacto o falso. '
                    'Se publica gratis, íntegra y sin comentarios, en la misma nota o columna, y si prueba un error nuestro va además a la '
                    '<a href="comunidad-erratas.html">fe de erratas</a>.</p>'
                    '<p><a class="nt-btn" href="derecho-de-replica.html">Cómo ejercer tu derecho de réplica</a></p></div>\n'
                    '  <div class="nt-caja"><h3 class="nt-sub">🗣️ La postura</h3><p>Lo que la institución o la persona aludida dijo en su propio documento: '
                    'un comunicado, una respuesta oficial, una tarjeta informativa. Va con su liga y en sus palabras, y no la calificamos.</p></div>\n'
                    '</div>\n'
                    '<h3 class="nt-sub">Las que hemos recibido</h3>\n'
                    '<div class="col-replicas" id="columnasReplicas"><noscript><p>La lista de réplicas necesita JavaScript.</p></noscript></div>'),
        'seguir': ('<div id="noticiasSeguimiento"><noscript><p>El seguimiento necesita JavaScript.</p></noscript></div>\n'
                   '<div class="nt-caja nt-pide">\n'
                   '  <h3 class="nt-sub">🕵️ Pídele al Auditor que siga un caso</h3>\n'
                   '  <p>¿Hay un contrato, una obra, una promesa o una investigación que quieres que no se olvide? Dinos qué es y qué documento '
                   'esperas (un informe de la ASF, una votación, una sentencia, la Cuenta Pública). Si lo podemos sostener con documentos, abre su caso aquí.</p>\n'
                   '  <p class="nt-acciones"><a class="nt-btn" href="comunidad-tema.html" data-puerta="tema">🔔 Pedir un seguimiento</a></p>\n'
                   '</div>'),
        'hemeroteca': '<div id="noticiasHemeroteca" class="nt-hem"><noscript><p>La hemeroteca necesita JavaScript.</p></noscript></div>',
        'mesa': ('<div id="noticiasMesa" class="nt-mesa"><noscript><p>La mesa de redacción necesita JavaScript.</p></noscript></div>'),
        'agenda': ('<div id="noticiasAgenda" class="nt-agenda"><noscript><p>La agenda necesita JavaScript.</p></noscript></div>\n'
                   '<p class="nt-pie">Son los plazos máximos que fija la ley: el documento puede llegar antes. Cuando la fecha cae en día inhábil '
                   'o la ley prevé una prórroga, puede moverse. Los «días que faltan» son nuestra cuenta ' + insp_nota_chip('derivado') + '.</p>'),
        'metodo': _metodo(),
        'puntos-ciegos': puntos_ciegos.seccion(lambda t: __import__('html').escape(str(t or ''), quote=False)),
        'promesas': promesas.seccion(lambda t: __import__('html').escape(str(t or ''), quote=False),
                                     lambda e, p=None: '<span class="est-chip est-%s"%s>%s</span>' % (e, (' data-pend="%s"' % p) if p else '', 'auditada' if e == 'derivado' else e)),
    }
    clases = {'columnas': ' nt-sec-opinion', 'verifica': ' nt-sec-verifica', 'portada': ' nt-sec-portada'}
    cifra = {13: 'Trece'}.get(len(puntos_ciegos.REGLAS), str(len(puntos_ciegos.REGLAS)))
    partes = [_sec(i, ico, t, (e % cifra) if i == 'puntos-ciegos' else e, cuerpos[i], clases.get(i, '')) for i, ico, _n, t, e in mias]
    # Ronda 53: el cabezal del periódico es el encabezado de la página (cabezal(), por cab_bloque), en las tres; el que
    # vivía dentro del diario se quitó para no repetirlo. El cierre es el colofón, como en la portada.
    return ('<div class="nt-diario nt-sin-cabezal">\n'
            '<nav class="nt-vistas" aria-label="%s">\n%s\n</nav>\n%s%s\n%s\n'
            '<script type="application/json" id="noticiasDatos">%s</script>\n'
            '</div>') % ('Secciones de esta página' if archivo == DIARIO else 'Las dos vistas: verificar una nota y dar seguimiento',
                         nav, indice, '\n'.join(partes), puente(archivo, colofon=True),
                         json.dumps(dict(datos(), mudadas=mudadas(archivo)), ensure_ascii=False).replace('</', '<\\/'))


def insp_nota_chip(estado):
    return '<span class="est-chip est-%s">%s</span>' % (estado, 'auditada' if estado == 'derivado' else estado)


# Cada nota «Al momento» con su página propia (pedido del autor, 31-10-2026:
# «que el usuario, al momento de llevar a cabo una búsqueda en Google, nos
# encuentre»). El diario las pinta con JavaScript, y un buscador necesita el
# texto en la página: aquí va escrita, con su NewsArticle (schema.org) y su
# dirección estable, que entra sola a sitemap.xml. Es la misma nota de
# columnas.js (la escribe integrar_al_momento.py): no se redacta otra vez.
AL_MOMENTO = 'noticias-al-momento-%s.html'
RES_TX = {'consta': ('✅', 'Consta'), 'matiz': ('⚠️', 'Consta, con matices'), 'no consta': ('❌', 'Sin documento oficial'),
          'pendiente': ('⏳', 'Pendiente')}


def _iso(f):
    d, m, a = f.split('-')
    return '%s-%s-%s' % (a, m, d)


def claim_review(c, sitio):
    """El marcado ClaimReview (schema.org) de una nota: uno por cada afirmación de su cotejo, armado solo con los campos
    que la nota ya trae (lo que se dijo, quién lo dijo, nuestro resultado y su liga). El veredicto es el rótulo que se ve en
    la página (RES_TX); no se le pone una calificación numérica, porque «sin documento oficial» y «pendiente» no quieren
    decir «falso». Una nota sin cotejo no lleva marcado."""
    url = sitio + AL_MOMENTO % c['id']
    cir, nota = c.get('circula') or {}, c.get('nota') or {}
    quien = cir.get('cuenta') or nota.get('medio')
    if not c.get('cotejo') or not quien:
        return []
    item = {'@type': 'Claim', 'author': {'@type': 'Organization', 'name': quien}}
    if nota.get('url'):
        item['appearance'] = {'@type': 'CreativeWork', 'url': nota['url'], 'headline': nota.get('titulo', '')[:110]}
    return [{'@context': 'https://schema.org', '@type': 'ClaimReview', 'url': '%s#cotejo-%d' % (url, k),
             'claimReviewed': x['dice'], 'datePublished': _iso(c.get('actualizado', c['fecha'])), 'inLanguage': 'es-MX',
             'author': {'@type': 'Organization', 'name': 'Auditavisión', 'url': sitio},
             'itemReviewed': item,
             'reviewRating': {'@type': 'Rating', 'alternateName': RES_TX[x['res']][1], 'ratingExplanation': x['explica']}}
            for k, x in enumerate(c['cotejo'], 1)]


def _nota_html(c, sitio):
    import html as h
    e = lambda t: h.escape(str(t or ''), quote=True)
    liga = lambda u, t, rel='noopener noreferrer': '<a href="%s" target="_blank" rel="%s">%s ↗</a>' % (e(u), rel, e(t))
    partes = ['<article class="nt-nota-propia">']
    partes += ['<p%s>%s</p>' % (' class="col-capitular"' if k == 0 else '', e(p)) for k, p in enumerate(c.get('cuerpo', []))]
    if c.get('nota'):
        n = c['nota']
        partes.append('<p class="col-nota">📰 <b>De dónde salió:</b> %s · %s. Es el punto de partida: lo cotejamos contra el documento oficial.</p>'
                      % (liga(n['url'], '%s, «%s»' % (n['medio'], n['titulo'])), e(n['fecha'])))
    if c.get('cotejo'):
        partes.append('<h2 class="nt-sub" id="cotejo">🔍 Cotejo, afirmación por afirmación</h2><ol class="nt-cotejo">')
        for k, x in enumerate(c['cotejo'], 1):
            ico, tx = RES_TX[x['res']]
            chip = (' class="est-chip est-pendiente" data-pend="red-%s-%d"' % (e(c['id']), k)) if x['res'] == 'pendiente' else ''
            partes.append('<li id="cotejo-%d"><p class="col-dice">«%s»</p><p><span%s>%s %s</span> %s</p><small>%s</small></li>'
                          % (k, e(x['dice']), chip, ico, tx, e(x['explica']), liga(x['url'], x['fuente']) if x.get('url') else e(x['fuente'])))
        partes.append('</ol>')
    if c.get('medios'):
        partes.append('<h2 class="nt-sub" id="medios">🗞️ Cómo lo contaron otros medios</h2>'
                      '<p>Titulares tal como los publicaron, <b>sin verificar</b>: son el punto de partida, no la fuente.</p><ul class="nt-medios">')
        partes += ['<li><b>%s</b>%s: %s</li>' % (e(m['medio']), (' · ' + e(m['fecha'])) if m.get('fecha') else '',
                                                 liga(m['url'], m['titulo'], 'noopener noreferrer nofollow')) for m in c['medios']]
        partes.append('</ul>')
    if c.get('sigue'):
        partes.append('<h2 class="nt-sub" id="sigue">🗓️ Lo que sigue</h2><ul>')
        partes += ['<li>%s</li>' % liga(x['url'], x['que']) for x in c['sigue']]
        partes.append('</ul>')
    # Ronda 54: lo que la plataforma ya tiene para revisarlo (el campo «datos» de la nota), también en su página propia.
    internos = [x for x in c.get('datos', []) if re.match(r'^[a-z0-9-]+\.html', x['url'])]
    if internos:
        partes.append('<h2 class="nt-sub" id="revisalo">Revísalo con la plataforma</h2><ul class="nt-revisa">')
        partes += ['<li><a href="%s"><b>%s</b></a>%s</li>' % (e(x['url']), e(x['tx']), (': ' + e(x['de'])) if x.get('de') else '') for x in internos]
        partes.append('</ul>')
    partes.append('<h2 class="nt-sub" id="fuentes">📎 Documentos que la sostienen</h2><ol>')
    partes += ['<li>%s</li>' % liga(f['url'], f['nombre']) for f in c.get('fuentes', [])]
    partes.append('</ol><p class="col-act">Verificado al %s.</p>' % e(c.get('actualizado', c.get('fecha'))))
    # Ronda 99D: sin botón al formato anterior; la nota se profundiza en el Auditor y se sigue en «Seguimiento».
    partes.append('<p class="nt-acciones"><a class="nt-btn" href="herramienta-inspector-pregunta.html?modo=periodista&amp;q=%s&amp;listo=1">💬 Pregúntale al Auditor</a> '
                  '<a class="nt-btn nt-btn-sec" href="%s#verifica">⚖️ Verificar otra nota</a></p>'
                  % (e(quote(c['titulo'][:120])), VERIFICA))
    partes.append('<p class="col-replica-pie">¿Esta nota te alude con un dato inexacto o falso? <a href="derecho-de-replica.html">Ejerce tu derecho de réplica</a>: se publica gratis, íntegra y sin comentarios.</p>')
    partes.append('</article>')
    partes.append(puente(VERIFICA, colofon=True))
    url = sitio + AL_MOMENTO % c['id']
    ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': c['titulo'][:110], 'description': c['balazo'],
          'datePublished': _iso(c['fecha']), 'dateModified': _iso(c.get('actualizado', c['fecha'])), 'inLanguage': 'es-MX',
          'mainEntityOfPage': url, 'url': url,
          'author': {'@type': 'Organization', 'name': 'Redacción Auditavisión', 'url': sitio},
          'publisher': {'@type': 'Organization', 'name': 'Auditavisión', 'url': sitio},
          'isBasedOn': [x['url'] for x in ([c['nota']] if c.get('nota') else []) + c.get('medios', [])],
          'citation': [f['url'] for f in c.get('fuentes', []) if f['url'].startswith('http')]}
    partes.append('<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))
    cr = claim_review(c, sitio)
    if cr:
        partes.append('<script type="application/ld+json">%s</script>' % json.dumps(cr, ensure_ascii=False).replace('</', '<\\/'))
    return '\n'.join(partes)


def paginas_al_momento():
    import asistente_personajes
    from apartados import SITIO
    cols, _ = asistente_personajes.columnas()
    out = []
    for c in cols:
        if c['seccion'] != 'Al momento':
            continue
        out.append(dict(PAPEL, **{
            'cab_bloque': cabezal(ARCHIVO),
            'archivo': AL_MOMENTO % c['id'], 'menu': c['titulo'], 'menu_archivo': ARCHIVO,
            'padre': (ARCHIVO, 'Noticiero'),
            'icono': c.get('icono', '⏱️'), 'titulo': c['titulo'], 'lema': 'Al momento · %s · Redacción Auditavisión' % c['fecha'],
            'entrada': c['balazo'],
            'estilos': ['columnas.css'] + ESTILOS,
            'secciones': [{'id': 'nota', 'titulo': c['titulo'], 'texto': '', 'sin_cab': True, 'tarjetas': [],
                           'bloque': _nota_html(c, SITIO)}],
        }))
    return out
