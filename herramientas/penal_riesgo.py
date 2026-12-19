#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El portal de riesgo penal económico, fiscal y de compliance (Ronda 98B, 13-12-2026, encargo del autor).

Qué hace: arma `penal-riesgo-economico.html` (Planisferio › Penal, su destino insignia), seis temas del chat (D.fun, por
fundamentos.py), las filas del buscador de artículos y sus pendientes del Registro. Va dirigido a empresas, inversionistas,
despachos y áreas de cumplimiento: cinco pilares (la empresa como responsable penal, el lavado de dinero, las facturas
falsas y los delitos fiscales, el fraude y la corrupción en contratos públicos), sin nota roja.

Ninguna pena, multa, plazo ni artículo se escribe aquí: todo sale de `docs/penal/riesgo-penal-economico.json`, que escribe
`anclar_penal_riesgo.py` recortando cada cita del PDF vigente de la Cámara de Diputados guardado con su huella. Las penas
se enseñan con `lee()` (las cantidades del dato puestas en su frase); los artículos, con `art()`. Los días multa no se pasan
a pesos y las penas del fraude (escritas en «veces el salario») tampoco: van como pendiente. Una pena se dice siempre como
el rango de la ley, nunca como pronóstico: la fija un juez. No es asesoría ni defensa penal, y lo dice.

    python3 herramientas/penal_riesgo.py --prueba   # corre en revision.py
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import antilavado as al   # noqa: E402
import fiscal_2027 as fb   # noqa: E402

RAIZ = fb.RAIZ
e = html.escape
ARCHIVO = 'penal-riesgo-economico.html'
TITULO = 'Riesgo penal económico, fiscal y de compliance en México'
# Ronda 104C: el nombre con que la página sale como herramienta del portal (PORTAL de servicios_planes.py).
TITULO_PORTAL = 'Autodiagnóstico de riesgo penal y compliance'
JSON = os.path.join(RAIZ, 'docs', 'penal', 'riesgo-penal-economico.json')
PRE = 'penal-'
AVISO = ('Es información documental para prevenir y cumplir, con la cita de cada artículo: no es asesoría legal ni sustituye la defensa de un abogado penalista. '
         'Una pena se dice como el rango que escribe la ley; la fija un juez, y una acusación no es una condena.')
OFI = '<span class="est-chip est-oficial">oficial</span>'
SIGLAS = {'CNPP': 'CNPP', 'CPF': 'Código Penal Federal', 'CFF': 'CFF', 'LFPIORPI': 'LFPIORPI', 'LGRA': 'LGRA'}

_B = {}


def _base():
    if not _B:
        j = json.load(open(JSON, encoding='utf-8'))
        _B.update(j, D={x['id']: x for x in j['datos']})
    return _B


def D(i):
    try:
        return _base()['D'][i]
    except KeyError:
        raise SystemExit('penal_riesgo.py: la base ya no trae el dato %s' % i)


def num(x):
    return x if isinstance(x, str) else format(x, ',')


def lee(i):
    """La pena o la sanción de un dato, con sus cantidades (las de la base, comprobadas con letra en su cita)."""
    d = D(i)
    return d['lee'].format(*[num(x) for x in d.get('cantidades', [])])


def fuente(i):
    return _base()['fuentes'][D(i)['fuente']]


def art(i, largo=False):
    """«CPF, art. 400 Bis, primer párrafo»; con largo, el nombre entero de la ley."""
    d = D(i)
    return '%s, %s' % (fuente(i)['nombre'] if largo else SIGLAS[d['fuente']], d['articulo'][0].lower() + d['articulo'][1:])


def liga(i):
    return '<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>' % (e(fuente(i)['url'], quote=True), e(art(i)))


def textual(i):
    return '<p class="fis-cita">«%s» (%s) %s</p>' % (e(D(i)['cita']), liga(i), OFI)


def _fu(*ids):
    return [{'que': D(i)['concepto'], 'e': 'oficial', 'fu': {'tx': '%s (%s)' % (art(i, True), fuente(i)['publicacion']), 'url': fuente(i)['url']}} for i in ids]


def _pag(pag, tx):
    return '<a href="%s">%s</a>' % (e(pag, quote=True), e(tx))


# ---------------------------------------------------------------- las herramientas con que se reduce cada riesgo
H = {
    'pld': ('pld-simulador-antilavado.html', 'Simulador y Proyector de Cumplimiento Antilavado', 'tu operación contra los umbrales de la ley antilavado, tu organigrama de cumplimiento y los rangos de multa.'),
    'padron': ('herramienta-inspector-padron.html', 'Revisa a tu contraparte', 'tu cliente o tu proveedor contra las listas del SAT, los sancionados, la OFAC y la ONU, antes de firmar.'),
    'efos': ('herramienta-inspector-efos.html', 'Lista negra del SAT', 'el RFC de un proveedor en el listado del artículo 69-B, con su situación.'),
    'factura': ('herramienta-inspector-factura.html', 'Lector de facturas CFDI', 'tus facturas XML contra ese listado, en tu navegador y sin subirlas.'),
    'contratos': ('contratos-publicos.html', 'Catálogo histórico de contratistas', 'los contratos públicos de una empresa, por institución, año y procedimiento.'),
    'cruce': ('herramienta-inspector-cruce.html', 'Cruce de contratos, lista 69-B y ASF', 'las empresas del listado del SAT que además tienen contratos públicos.'),
    'cumple': ('herramienta-inspector-cumplimiento.html', '¿Cumples con tus papeles?', 'el autodiagnóstico: qué te pide la ley, pregunta por pregunta, con su artículo.'),
    'riesgos': ('herramienta-inspector-riesgos.html', 'Tu matriz de riesgos documentales', 'lo que falta, ordenado por probabilidad y gravedad.'),
    'fraude': ('aprende-fraude-en-numeros.html', 'El fraude en números', 'lo que miden la encuesta del INEGI y las carpetas de investigación, sin mezclarlas.'),
    'au69b': ('auditoria-contratos-69b.html', 'Auditoría en imágenes: contratos y lista 69-B', 'la investigación con el cruce completo.'),
    'aufraude': ('auditoria-fraude-mexico.html', 'Auditoría en imágenes: el fraude en México', 'la investigación con las cifras y sus límites.'),
}


def _herr(*claves):
    return '<ul class="pa-lista">%s</ul>' % ''.join('<li><b>%s</b>: %s</li>' % (_pag(H[k][0], H[k][1]), e(H[k][2])) for k in claves)


# ---------------------------------------------------------------- los cinco pilares
def _rango_pld(i):
    return 'de %s a %s veces el valor diario de la UMA (de %s a %s)' % (al.N(i, 'veces_min'), al.N(i, 'veces_max'), al.PX(i, 'veces_min'), al.PX(i, 'veces_max'))


def _f69():
    import fundamentos
    return fundamentos._fis('lista-69b-receptor')


def pilares():
    """Cada pilar: su nombre, su riesgo en llano, sus penas (datos con `lee`), lo que la ley dice, lo que cubre el compliance,
    lo que hay que leer con cuidado y sus herramientas. Los textos son nuestros; los números y los artículos, de la base."""
    import fraude
    import pld_simulador as ps
    cp, f69 = fraude.cpf(), _f69()
    return [
        {'id': 'empresa', 'ico': 'edificio', 'nombre': 'Tu empresa ante un delito', 'sub': 'La persona jurídica como responsable penal',
         'riesgo': ('En México una empresa puede ser llevada a proceso penal por sí misma, además de sus directivos. Responde por los delitos cometidos a su nombre, por su cuenta, '
                    'en su beneficio o con los medios que ella da, cuando además faltó el debido control en su organización. No aplica a cualquier delito: solo a los de un catálogo.'),
         'penas': ['pj-lim-suspension', 'pj-lim-clausura', 'pj-lim-prohibicion', 'pj-lim-inhabilitacion', 'pj-lim-intervencion'],
         'penas_tit': 'Consecuencias para la empresa y por cuánto tiempo',
         'dice': ['pj-responsabilidad', 'pj-autonoma', 'pj-solo-catalogo', 'pj-sanciones', 'pj-consecuencias', 'pj-fusion', 'pj-disolucion-aparente', 'pj-disolucion-pondera',
                  'pj-catalogo', 'pj-cat-lavado', 'pj-cat-defraudacion', 'pj-cat-facturas', 'pj-cat-cohecho', 'pj-cat-influencia', 'pj-cat-fraude'],
         'cubre': [('pj-atenuante', 'Un órgano de control permanente, anterior al hecho, permite que la sanción se atenúe %s. Es el único beneficio que la ley federal escribe para el compliance: atenúa, no exime.' % lee('pj-atenuante')),
                   ('pj-criterio-control', 'El juez gradúa la sanción, antes que nada, por qué tanto faltó el debido control: tenerlo documentado es lo que se puede probar.'),
                   ('pj-criterio-cumplimiento', 'También pesa el grado de cumplimiento de las disposiciones legales y reglamentarias de la empresa.')],
         'ojo': ['<b>El catálogo federal nombra al fraude con el artículo 388</b> (administración fraudulenta), no con el 386. Aquí se dice como está escrito, sin interpretarlo.',
                 'El peculado y el ejercicio ilícito de servicio público no están en el catálogo: son delitos de personas, no de la empresa.',
                 'Cada entidad federativa tiene su propio catálogo, que la plataforma aún no coteja %s.' % _chip_pend('codigos-estatales')],
         'herr': ['cumple', 'riesgos', 'padron'], 'puente': ('inspector', '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?')},
        {'id': 'lavado', 'ico': 'moneda', 'nombre': 'Lavado de dinero', 'sub': 'Recursos de procedencia ilícita y delitos de la ley antilavado',
         'riesgo': ('El delito no exige haber cometido el delito de origen: basta mover, guardar, invertir u ocultar recursos sabiendo que son producto de una actividad ilícita. '
                    'Además, quien hace una Actividad Vulnerable tiene obligaciones propias, y falsear lo que va en un Aviso es delito aparte.'),
         'penas': ['orpi-pena', 'pld-delito-62', 'pld-delito-63'], 'penas_tit': 'Penas de prisión que escribe la ley',
         'dice': ['orpi-conducta-i', 'orpi-conducta-ii', 'orpi-producto', 'orpi-denuncia', 'pld-delito-62-i', 'pld-delito-62-ii', 'pld-delito-62-culposa', 'pld-delito-63-ii', 'pld-delito-64', 'pld-delito-65'],
         'extra': ('<p><b>Además de lo penal, las multas administrativas de la misma ley.</b> Incumplir una obligación de identificación o de conservación: %s. Omitir un Aviso: %s, '
                   'o un porcentaje del valor de la operación, lo que resulte mayor (%s). Los pesos son cuenta nuestra con la UMA vigente <span class="est-chip est-derivado">auditada</span>.</p>'
                   % (_rango_pld('multa-i'), _rango_pld('multa-iii'), ps.liga('multa-iii'))),
         'cubre': [('orpi-producto', 'Poder acreditar la procedencia legítima de los recursos: el expediente de identificación del cliente y de la operación es esa prueba.'),
                   ('pld-delito-62-culposa', 'Corregir a tiempo: el error vencible que se corrige espontáneamente, antes de que la autoridad lo conozca, no se sanciona.'),
                   ('pj-cat-lavado', 'El lavado está en el catálogo de delitos por los que responde la empresa: el control interno también la protege a ella.')],
         'ojo': ['«Tener conocimiento» es parte del delito: la ley no castiga recibir un pago, sino hacerlo sabiendo de dónde viene.',
                 'Los días multa no se pasan aquí a pesos: su valor lo fija el juez con el ingreso de la persona.'],
         'herr': ['pld', 'padron', 'cumple'], 'puente': ('inspector', '¿Cuál es la pena por lavado de dinero en México (art. 400 Bis)?')},
        {'id': 'fiscal', 'ico': 'factura', 'nombre': 'Facturas falsas y delitos fiscales', 'sub': 'Empresas fantasma, comprobantes de operaciones inexistentes y defraudación',
         'riesgo': ('Comprar una factura de una operación que no existió es delito para quien la vende y para quien la compra. Y deducir con ella, declarar de menos o simular un contrato '
                    'puede ser defraudación fiscal. El procedimiento administrativo del SAT y el penal corren por separado.'),
         'penas': ['efos-pena', 'defraudacion-pena-i', 'defraudacion-pena-ii', 'defraudacion-pena-iii', 'defraudacion-indeterminada'], 'penas_tit': 'Penas de prisión que escribe el Código Fiscal',
         'dice': ['efos-falsos', 'efos-independiente', 'efos-plataformas', 'efos-querella', 'efos-simultaneo', 'defraudacion-que-es', 'defraudacion-lavado', 'defraudacion-calificada',
                  'defraudacion-cal-falsos', 'defraudacion-cal-contabilidad', 'defraudacion-cal-corrupcion', 'equiparable-que-es', 'equiparable-retenciones', 'equiparable-simulacion'],
         'extra': ('<p><b>El lado administrativo: el listado del artículo 69-B.</b> %s: «%s» (<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>). '
                   'Estar en ese listado es una señal para revisar, no una condena; el delito de comprobantes falsos se persigue aparte.</p>'
                   % (e(f69['que']), e(f69['cita']), e(f69['url'], quote=True), e(f69['art']))),
         'cubre': [('defraudacion-espontaneo', 'Pagar lo omitido de manera espontánea, con recargos y actualización, antes de que la autoridad lo descubra o lo requiera: en ese caso no se formula querella.'),
                   ('defraudacion-restitucion', 'Restituir de inmediato y en una sola exhibición permite que la pena se atenúe %s.' % lee('defraudacion-restitucion')),
                   ('efos-pena', 'Revisar al proveedor antes de pagarle y guardar la prueba de que la operación existió (contrato, entregables, pago): es lo que distingue una compra real de un comprobante simulado.')],
         'ojo': ['Las cantidades de la defraudación fiscal se actualizan: son las del texto vigente guardado con su huella.',
                 'Cuando el delito es calificado, la pena aumenta %s.' % lee('defraudacion-calificada'),
                 'Para proceder por estos delitos hace falta la querella de la Secretaría de Hacienda.'],
         'herr': ['efos', 'factura', 'padron', 'cruce', 'au69b'], 'puente': ('inspector', '¿Qué pena tiene comprar facturas falsas o tratar con EFOS (art. 113 Bis)?')},
        {'id': 'fraude', 'ico': 'escudo', 'nombre': 'Fraude patrimonial', 'sub': 'Engaño, administración fraudulenta y lo que miden las cifras',
         'riesgo': ('El fraude es el delito patrimonial que más toca a empresas y personas: obtener algo ilícitamente con engaño o aprovechando un error. '
                    'Dentro de una empresa, su forma más cercana es la administración fraudulenta: quien cuida bienes ajenos y altera cuentas o inventa gastos.'),
         'penas': [], 'penas_tit': '',
         'dice': ['fraude-administracion', 'pj-cat-fraude'],
         'extra': ('<p><b>La definición federal del fraude.</b> «%s» (<a href="%s" target="_blank" rel="noopener noreferrer">Código Penal Federal, art. %s ↗</a>) %s</p>'
                   '<p>Sus penas están escritas en «veces el salario» y aquí no se pasan a pesos ni a UMA %s. Cada estado tiene además su propio código penal.</p>'
                   % (e(cp['cita']), e(cp['url'], quote=True), e(cp['articulo']), OFI, _chip_pend('fraude-penas'))),
         'cubre': [('fraude-administracion', 'Separar funciones y conciliar cuentas: la administración fraudulenta se comete alterando cuentas, inventando operaciones o gastos, u ocultando valores.'),
                   ('pj-cat-fraude', 'Revisar con quién firmas antes de pagar. La plataforma enseña lo que dicen los documentos públicos; no evita un fraude ni cumple por ti.')],
         'ojo': ['Una carpeta de investigación no es una víctima ni una condena, y la encuesta del INEGI y las carpetas del SESNSP no se mezclan.'],
         'herr': ['fraude', 'padron', 'aufraude'], 'puente': ('ciudadano', '¿Cuánto le cuesta un fraude a una empresa?')},
        {'id': 'corrupcion', 'ico': 'maletin', 'nombre': 'Corrupción y contratos públicos', 'sub': 'Cohecho, peculado y las faltas graves de particulares',
         'riesgo': ('Quien le vende al gobierno tiene dos frentes. El penal: dar o prometer un beneficio a un servidor público es cohecho también para quien lo da. '
                    'Y el administrativo: el soborno, la colusión o el uso de información falsa en una contratación son faltas graves de particulares, con sanción económica e inhabilitación para la empresa.'),
         'penas': ['cohecho-pena-menor', 'cohecho-pena-mayor', 'peculado-pena-menor', 'peculado-pena-mayor', 'ejercicio-ilicito-pena-i', 'ejercicio-ilicito-pena-iii',
                   'lgra-sancion-pm-economica', 'lgra-sancion-pm-inhabilitacion', 'lgra-sancion-pm-suspension', 'lgra-sancion-pf-economica', 'lgra-sancion-pf-inhabilitacion'],
         'penas_tit': 'Penas del Código Penal Federal y sanciones administrativas',
         'dice': ['cohecho-particular', 'cohecho-no-devuelve', 'cohecho-extranjero', 'peculado-servidor', 'peculado-particular', 'ejercicio-ilicito-que-es', 'ejercicio-ilicito-documentos',
                  'lgra-moral', 'lgra-soborno', 'lgra-colusion', 'lgra-colusion-competidores', 'lgra-informacion-falsa', 'lgra-participacion-ilicita', 'lgra-influencias', 'lgra-uso-indebido',
                  'lgra-exservidores', 'lgra-sancion-pm-disolucion', 'lgra-agravante'],
         'cubre': [('lgra-integridad', 'Una política de integridad: la ley manda valorarla al determinar la responsabilidad de la persona moral.'),
                   ('lgra-integridad-control', 'Sus piezas mínimas: código de conducta, sistemas de control, vigilancia y auditoría, y un canal de denuncia con consecuencias reales.'),
                   ('lgra-atenuante', 'Denunciar y colaborar con la investigación, y resarcir el daño, atenúa la sanción; callar lo que se conoce la agrava.')],
         'ojo': ['Tener contratos con el gobierno no es una irregularidad, y una coincidencia en una lista es una señal para revisar, nunca una acusación.',
                 'El peculado y el ejercicio ilícito de servicio público son, sobre todo, delitos de servidores públicos; al particular lo alcanza el peculado solo si maneja recursos públicos federales.',
                 'La sanción económica administrativa se mide en veces el valor diario de la UMA cuando no hubo beneficio; si lo hubo, por tantos de ese beneficio.'],
         'herr': ['contratos', 'cruce', 'padron', 'au69b'], 'puente': ('inspector', '¿Qué sanciones tiene un particular por soborno o colusión en contratos públicos?')},
    ]


def _chip_pend(i):
    return '<span class="est-chip est-pendiente" data-pend="%s%s">pendiente</span>' % (PRE, i)


def _tabla(caption, cols, filas):
    th = ''.join('<th scope="col">%s</th>' % c for c in cols)
    tb = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (f[0], ''.join('<td>%s</td>' % x for x in f[1:])) for f in filas)
    return '<p class="pr-tabla-t"><b>%s</b></p><div class="leg-tabla-caja"><table class="leg-tabla fis-tabla"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (caption, th, tb)


def _bloque(p):
    import fiscal_simulador as fs
    h = '<p class="pr-riesgo">%s</p>' % p['riesgo']
    if p['penas']:
        h += _tabla('%s %s' % (e(p['penas_tit']), OFI), ['Qué se sanciona', 'Lo que escribe la ley', 'Fundamento'],
                    [(e(D(i)['concepto']), '<b>%s</b>' % e(lee(i)), liga(i)) for i in p['penas']])
        h += '<p class="pa-chico">Es el rango de la ley, no un pronóstico: la pena la fija un juez en cada caso.</p>'
    h += p.get('extra', '')
    h += '<div class="pr-caja"><h3>Qué riesgo cubre el compliance</h3><ul class="pa-lista">%s</ul></div>' % ''.join(
        '<li>%s <span class="pa-chico">(%s)</span></li>' % (tx, liga(i)) for i, tx in p['cubre'])
    h += '<div class="pr-caja pr-ojo"><h3>Para leerlo bien</h3><ul class="pa-lista">%s</ul></div>' % ''.join('<li>%s</li>' % x for x in p['ojo'])
    h += '<div class="pr-caja"><h3>Herramientas para revisarlo</h3>%s</div>' % _herr(*p['herr'])
    h += fs.mas('Lo que dice la ley, artículo por artículo: las citas textuales',
                ''.join('<div class="pr-cita"><p><b>%s</b></p>%s%s</div>' % (e(D(i)['concepto']), textual(i), '<p class="pa-chico">%s</p>' % e(D(i)['nota']) if D(i).get('nota') else '')
                        for i in p['penas'] + p['dice']))
    h += fs.puentes('prPuente-' + p['id'], [fs.puente(p['puente'][0], p['puente'][1], p['id'])], visible=True)
    return h


def _pend_html():
    b = _base()
    return '<ul class="pa-lista">%s</ul>' % ''.join(
        '<li><b>%s</b> %s. %s Quién lo debe: %s.</li>' % (e(x['concepto']), _chip_pend(x['id']), e(x['motivo']),
                                                         'falta de la plataforma, que aún no lo coteja' if x['quien'].startswith('Auditavisión') else e(x['quien']))
        for x in b['pendientes'])


def pendientes():
    out = []
    for x in _base()['pendientes']:
        out.append({'id': PRE + x['id'], 'tema': 'Justicia', 'que': x['concepto'], 'porque': x['motivo'],
                    'responsable': 'Falta de la plataforma: el documento existe y aún no lo cotejamos' if x['quien'].startswith('Auditavisión') else x['quien'],
                    'enlace': x['url'], 'enlace_txt': 'Dónde debe estar (%s)' % re.sub(r'^https://([^/]+)/.*$', r'\1', x['url']),
                    'aparece': [(ARCHIVO + '#pendientes', TITULO), ('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor')]})
    return out


def _fuentes_html():
    b = _base()
    return '<ul class="pa-lista">%s</ul>' % ''.join(
        '<li><a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a> (%s). Huella SHA-256 del archivo cotejado: <code>%s…</code></li>'
        % (e(f['url'], quote=True), e(f['nombre']), e(f['publicacion']), f['sha256'][:16]) for f in b['fuentes'].values())


def _autodiagnostico_html():
    """Autodiagnóstico interactivo de exposición en los cinco frentes (Ronda 99K).
    Corre en el navegador (penal-diagnostico.js); sin números escritos a mano en el HTML."""
    return ('<div class="prd" id="prdRaiz">'
            '<p class="pr-riesgo">Responde ocho preguntas rápidas sobre tu operación. Tu navegador calcula al instante '
            'en cuál de los cinco pilares tienes mayor exposición documental y qué herramienta conviene usar primero. '
            'Nada se guarda ni se envía.</p>'
            '<p class="prd-prog" id="prdProg" aria-live="polite">Responde las preguntas para ver tu gráfica.</p>'
            '<div class="prd-lista" id="prdLista"><noscript><p>Activa JavaScript para contestar el autodiagnóstico.</p></noscript></div>'
            '<div class="prd-res" id="prdRes" aria-live="polite" hidden></div>'
            '</div>')


def pagina():
    import fiscal_simulador as fs
    import pld_simulador as ps
    P = pilares()
    secc = [{'id': 'autodiagnostico', 'pestana': (ps.ico('escudo'), 'Autodiagnóstico', 'Mide tu exposición en cinco frentes'),
             'titulo': 'Autodiagnóstico de riesgo penal y compliance',
             'texto': 'Ocho preguntas de opción múltiple, con gráfica visual y rutas a cada herramienta.', 'tarjetas': [],
             'bloque': _autodiagnostico_html()}]
    secc += [{'id': p['id'], 'pestana': (ps.ico(p['ico']), p['nombre'], p['sub']), 'titulo': p['nombre'], 'texto': p['sub'] + '.', 'tarjetas': [], 'bloque': _bloque(p)} for p in P]
    secc.append({'id': 'pendientes', 'pestana': (ps.ico('info'), 'Lo que falta', 'Pendientes y documentos cotejados'), 'titulo': 'Lo que falta y de dónde sale cada cita',
                 'texto': 'Lo que esta página todavía no afirma, y los documentos contra los que se cotejó cada artículo.', 'tarjetas': [],
                 'bloque': '<div class="pr-caja"><h3>Pendientes</h3>%s</div><div class="pr-caja"><h3>Documentos cotejados</h3>%s'
                           '<p class="pa-chico">Cada cita se busca palabra por palabra en el texto vigente de la Cámara de Diputados; si una ley se reforma, se vuelve a cotejar.</p></div>'
                           % (_pend_html(), _fuentes_html())})
    descripcion = ('Portal documental para empresas, inversionistas, despachos y áreas de cumplimiento: lo que las leyes federales mexicanas prevén sobre la responsabilidad penal de las '
                   'personas jurídicas, el lavado de dinero, los comprobantes fiscales de operaciones inexistentes, la defraudación fiscal, el fraude y la corrupción en contrataciones públicas. '
                   'Cada pena y cada sanción lleva su artículo y su cita textual, cotejada contra el texto vigente de la Cámara de Diputados.')
    aviso = ('<p class="sim-linea">%s<span>Información documental con fines de prevención y cumplimiento; no sustituye defensa ni asesoría penal</span></p>' % ps.ico('escudo', 18))
    return {
        'archivo': ARCHIVO, 'menu': TITULO, 'menu_archivo': 'aprende.html', 'padre': ('aprende.html', 'Aprende'),
        'icono': '', 'sin_icono_lema': True, 'titulo': TITULO, 'lema': '', 'body_clase': 'sim-pag pr-pag', 'auditor_pie': True,
        'estilos': ['asistente.css', 'fiscal-simulador.css', 'penal-riesgo.css'], 'scripts': ['penal-diagnostico.js'], 'pestanas': True, 'primera': True,
        'pista': 'Elige el autodiagnóstico o un riesgo.',
        'entrada': 'Lo que la ley mexicana prevé para una empresa en lavado, facturas falsas, fraude y corrupción, con cada artículo citado.',
        'descripcion': descripcion,
        'cab_bloque': aviso,
        'pie_extra': ('<p class="pa-chico fsim-leyenda">%s penas, sanciones y plazos, como están en su ley. %s</p>' % (OFI, AVISO)
                      + fs.mas('Qué es esta página y de dónde salen sus citas', '<p>%s</p>' % descripcion)
                      + '<p class="fsim-pie"><!--auditor-pie--></p>'),
        'secciones': secc}


# ---------------------------------------------------------------- los temas del chat (entran a D.fun por fundamentos.py)
def _li(*ids):
    return ''.join('<li>%s: <b>%s</b> <span class="pa-chico">(%s)</span></li>' % (e(D(i)['concepto']), e(lee(i)), liga(i)) if D(i).get('lee')
                   else '<li>%s <span class="pa-chico">(%s)</span></li>' % (e(D(i)['concepto']), liga(i)) for i in ids)


def _sigue(ancla, *claves):
    portal = '<li><b>%s</b>: los cinco riesgos, con sus penas y sus citas textuales.</li>' % _pag(ARCHIVO + '#' + ancla, TITULO)
    return '<div class="pd-tiempo"><p><b>Qué sigue</b></p><ul class="pa-lista">%s%s</ul></div>' % (
        portal, ''.join('<li><b>%s</b>: %s</li>' % (_pag(H[k][0], H[k][1]), e(H[k][2])) for k in claves))


def _ci(v, etq):
    return {'v': v, 'etq': etq, 'e': 'oficial'}


def _anios(i, a=0, b=1):
    c = D(i)['cantidades']
    return '%s a %s años' % (num(c[a]), num(c[b]))


def temas():
    ley = lambda tit, *ids: '<div class="pd-tiempo"><p><b>%s</b> %s</p><ul class="pa-lista">%s</ul></div>' % (tit, OFI, _li(*ids))
    cierre = '<p class="pa-chico">%s</p>' % AVISO
    f69 = _f69()
    t = {}
    t['penal_empresa'] = {
        'tit': 'La responsabilidad penal de una empresa en México',
        'rx': (r'penalmente a (mi|una|la|las|tu) (empresas?|persona (juridica|moral)|sociedad|compania|negocio)'
               r'|(responsabilidad|sancion(es)?|consecuencias?|delitos?|proceso) penal(es)? (de|a|para|contra) (mi |una |la |las |tu )?(empresas?|personas? (juridicas?|morales?)|sociedad(es)?|compania)'
               r'|responsabilidad penal [a-z ]*(empresas?|personas? (juridicas?|morales?))|(empresas?|personas? (juridicas?|morales?)) [a-z ]*(responsab[a-z]* penal|responde[n]? penalmente|comet[a-z]* (un )?delitos?)'
               r'|debido control|(pueden|puede un juez) (cerrar|clausurar|disolver|suspender) (mi|una|la) empresa por un delito'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>Sí: en México una empresa puede ser procesada penalmente por sí misma, además de sus directivos.</b> Responde por los delitos cometidos a su nombre, por su cuenta, '
              'en su beneficio o con sus medios, cuando además faltó el debido control en su organización. No aplica a cualquier delito: solo a los de un catálogo, donde están el lavado de dinero, '
              'la defraudación fiscal, las facturas de operaciones inexistentes y el cohecho.</p>'
              + textual('pj-responsabilidad')
              + ley('Lo que le pueden imponer, y por cuánto tiempo', 'pj-sanciones', 'pj-lim-suspension', 'pj-lim-clausura', 'pj-lim-prohibicion', 'pj-lim-inhabilitacion', 'pj-lim-intervencion')
              + '<div class="pd-tiempo"><p><b>Lo que cambia si tienes compliance</b></p><p>La sanción puede atenuarse <b>%s</b> si antes del hecho la empresa ya tenía un órgano de control permanente '
              'que vigilara el cumplimiento y sus políticas de prevención del delito (%s). Atenúa, no exime; y el juez gradúa la sanción por qué tanto faltó ese control (%s).</p></div>'
              % (lee('pj-atenuante'), liga('pj-atenuante'), liga('pj-criterio-control'))
              + '<div class="pd-tiempo"><p><b>Lo que la base no cubre</b></p><p>Cada entidad federativa tiene su propio catálogo de delitos para personas jurídicas, que la plataforma aún no coteja %s. '
              'El catálogo federal nombra al fraude con el artículo 388, no con el 386: se dice como está escrito.</p></div>' % _chip_pend('codigos-estatales')
              + _sigue('empresa', 'cumple', 'riesgos', 'padron') + cierre),
        'fu': _fu('pj-responsabilidad', 'pj-solo-catalogo', 'pj-sanciones', 'pj-consecuencias', 'pj-lim-suspension', 'pj-lim-prohibicion', 'pj-atenuante', 'pj-criterio-control'),
        'ci': [_ci('%s meses a %s años' % tuple(num(x) for x in D('pj-lim-suspension')['cantidades']), 'suspensión de actividades de la empresa (CPF, art. 11 Bis)'),
               _ci('%s meses a %s años' % tuple(num(x) for x in D('pj-lim-prohibicion')['cantidades']), 'prohibición de realizar la actividad en que se cometió el delito'),
               _ci('%s meses a %s años' % tuple(num(x) for x in D('pj-lim-inhabilitacion')['cantidades']), 'inhabilitación para contratar con el sector público'),
               _ci('una cuarta parte', 'lo más que puede atenuarse la sanción con un órgano de control previo')],
        'ir': [ARCHIVO + '#empresa', TITULO], 'entera': 1,
        'corto': 'Sí: una empresa responde penalmente por los delitos de un catálogo si faltó el debido control; un órgano de control previo permite atenuar la sanción.',
        'sug': ['¿Cuál es la pena por lavado de dinero en México (art. 400 Bis)?', '¿Qué pena tiene comprar facturas falsas o tratar con EFOS (art. 113 Bis)?', '¿Qué es un compliance y por qué me conviene?'],
    }
    t['penal_efos'] = {
        'tit': 'Comprar o vender facturas falsas: la pena del artículo 113 Bis',
        'rx': (r'(pena|carcel|prision|delito|castigo)[a-z ]*(compr[a-z]*|vend[a-z]*|usar|uso|expedir|emitir|adquirir|deducir|tratar)[a-z ]* (facturas? (falsas?|apocrifas?|simuladas?|de operaciones inexistentes)|efos|edos|factureras?|empresas? fantasma)'
               r'|facturas? (falsas?|apocrifas?)[a-z ]*(pena|carcel|prision|delito)|(es delito|hay carcel|voy a la carcel)[a-z ]*(facturas?|efos)|\b113 bis\b|comprobantes? (fiscales )?(falsos?|de operaciones inexistentes)[a-z ]*(pena|carcel|prision|delito)'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>Comprar, vender, expedir o adquirir una factura de una operación que no existió se castiga con %s, y la pena es la misma para quien la vende y para quien la compra.</b> '
              'No hace falta que el SAT termine antes su procedimiento: el delito se persigue por separado.</p>' % lee('efos-pena')
              + textual('efos-pena')
              + ley('Lo que dice el artículo', 'efos-falsos', 'efos-independiente', 'efos-plataformas', 'efos-querella', 'efos-simultaneo', 'pj-cat-facturas')
              + '<div class="pd-tiempo"><p><b>EFOS, EDOS y el listado del SAT</b></p><p>Así se les dice a las empresas que facturan operaciones simuladas (EFOS) y a quienes deducen con esas facturas (EDOS). '
              'El listado del artículo 69-B es el lado administrativo: %s (<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>). '
              'Estar en ese listado es una señal para revisar, no una condena.</p></div>' % (e(f69['que'][0].lower() + f69['que'][1:]), e(f69['url'], quote=True), e(f69['art']))
              + '<div class="pd-tiempo"><p><b>Cómo te proteges</b></p><p>Revisa el RFC de tu proveedor antes de pagarle y guarda la prueba de que la operación existió: contrato, entregables y pago. '
              'Si además declaraste de menos con esas facturas, puede sumarse la defraudación fiscal.</p></div>'
              + _sigue('fiscal', 'efos', 'factura', 'padron', 'cruce') + cierre),
        'fu': _fu('efos-pena', 'efos-falsos', 'efos-independiente', 'efos-querella', 'efos-simultaneo', 'pj-cat-facturas') + [
            {'que': f69['que'], 'e': 'oficial', 'fu': {'tx': '%s (%s)' % (f69['art'], f69['pub']), 'url': f69['url']}}],
        'ci': [_ci(_anios('efos-pena'), 'prisión por comprar o vender comprobantes de operaciones inexistentes (CFF, art. 113 Bis)'),
               _ci('%s meses a %s años' % tuple(num(x) for x in D('pj-lim-inhabilitacion')['cantidades']), 'inhabilitación para contratar con el sector público, si se sanciona a la empresa (CPF, art. 11 Bis)'),
               _ci(_anios('defraudacion-pena-iii'), 'prisión por defraudación fiscal en su escalón más alto, si además se declaró de menos (CFF, art. 108)')],
        'ir': [ARCHIVO + '#fiscal', TITULO], 'entera': 1,
        'corto': 'Comprar o vender facturas de operaciones inexistentes se castiga con %s; revisa a tu proveedor antes de pagarle.' % lee('efos-pena'),
        'sug': ['¿Qué pena tiene la defraudación fiscal?', '¿Qué es un EFOS?', '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?'],
    }
    t['penal_defraudacion'] = {
        'tit': 'La defraudación fiscal y sus penas',
        'rx': (r'(pena|carcel|prision|delito|castigo)[a-z ]*(defraudacion fiscal|evasion fiscal|evadir impuestos|no pagar impuestos|defraudar al (fisco|sat))'
               r'|(evasion fiscal|evadir impuestos|no pagar impuestos)[a-z ]*(pena|carcel|prision|es delito)|que es la defraudacion fiscal|defraudacion fiscal (equiparable|calificada)'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>La defraudación fiscal es omitir el pago de una contribución, u obtener un beneficio indebido, con engaños o aprovechando errores. Su pena depende de cuánto se defraudó.</b></p>'
              + textual('defraudacion-que-es')
              + ley('Las penas, por monto', 'defraudacion-pena-i', 'defraudacion-pena-ii', 'defraudacion-pena-iii', 'defraudacion-indeterminada')
              + '<p class="pa-chico">Cuando el delito es calificado (por ejemplo, por usar documentos falsos o no llevar contabilidad), la pena aumenta %s (%s).</p>' % (lee('defraudacion-calificada'), liga('defraudacion-calificada'))
              + ley('Lo que se castiga igual', 'equiparable-que-es', 'equiparable-retenciones', 'equiparable-simulacion')
              + '<div class="pd-tiempo"><p><b>Lo que la ley da a quien corrige</b></p><ul class="pa-lista">%s</ul></div>' % _li('defraudacion-espontaneo', 'defraudacion-restitucion')
              + _sigue('fiscal', 'cumple', 'efos', 'factura') + cierre),
        'fu': _fu('defraudacion-que-es', 'defraudacion-pena-i', 'defraudacion-pena-ii', 'defraudacion-pena-iii', 'defraudacion-indeterminada', 'defraudacion-calificada', 'defraudacion-espontaneo', 'equiparable-que-es'),
        'ci': [_ci('%s meses a %s años' % (num(D('defraudacion-pena-i')['cantidades'][0]), num(D('defraudacion-pena-i')['cantidades'][1])), 'prisión en el primer escalón de la defraudación fiscal'),
               _ci(_anios('defraudacion-pena-ii'), 'prisión en el segundo escalón'),
               _ci(_anios('defraudacion-pena-iii'), 'prisión en el tercer escalón, el de mayor monto'),
               _ci('$' + D('defraudacion-pena-iii')['cantidades'][2], 'monto defraudado desde el que aplica el tercer escalón (CFF, art. 108)')],
        'ir': [ARCHIVO + '#fiscal', TITULO], 'entera': 1,
        'corto': 'La defraudación fiscal se castiga con prisión según el monto; quien paga de manera espontánea antes de que la autoridad lo descubra no enfrenta querella.',
        'sug': ['¿Qué pena tiene comprar facturas falsas o tratar con EFOS (art. 113 Bis)?', '¿Qué requisitos debo cumplir en materia fiscal?', '¿Cuánto tiempo guardo mi contabilidad?'],
    }
    t['penal_lavado'] = {
        'tit': 'La pena por lavado de dinero (artículo 400 Bis)',
        'rx': (r'(pena|carcel|prision|delitos?|castigo)[a-z ]*(lavado de dinero|lavar dinero|blanqueo de (dinero|capitales)|operaciones con recursos de procedencia ilicita|ley antilavado|antilavado)'
               r'|(lavado de dinero|lavar dinero)[a-z ]*(pena|carcel|prision|es (un )?delito)|\b400 bis\b'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>El lavado de dinero (operaciones con recursos de procedencia ilícita) se castiga con %s.</b> No hace falta haber cometido el delito de origen: '
              'basta mover, guardar, invertir u ocultar recursos sabiendo que son producto de una actividad ilícita.</p>' % lee('orpi-pena')
              + textual('orpi-pena')
              + ley('Las conductas y cómo se persigue', 'orpi-conducta-i', 'orpi-conducta-ii', 'orpi-producto', 'orpi-denuncia', 'pj-cat-lavado')
              + ley('Los delitos propios de la ley antilavado', 'pld-delito-62', 'pld-delito-63', 'pld-delito-64', 'pld-delito-62-culposa')
              + '<div class="pd-tiempo"><p><b>No lo confundas con las multas</b></p><p>Incumplir una obligación de la ley antilavado (identificar al cliente, presentar un Aviso) es una infracción administrativa, '
              'con multa en veces el valor diario de la UMA; se calcula en el simulador. Lo de arriba es lo penal.</p></div>'
              + _sigue('lavado', 'pld', 'padron', 'cumple') + cierre),
        'fu': _fu('orpi-pena', 'orpi-conducta-i', 'orpi-conducta-ii', 'orpi-producto', 'orpi-denuncia', 'pld-delito-62', 'pld-delito-63', 'pj-cat-lavado'),
        'ci': [_ci(_anios('orpi-pena'), 'prisión por lavado de dinero (CPF, art. 400 Bis)'),
               _ci('%s a %s días multa' % (num(D('orpi-pena')['cantidades'][2]), num(D('orpi-pena')['cantidades'][3])), 'multa que acompaña a la prisión; su valor en pesos lo fija el juez'),
               _ci(_anios('pld-delito-62'), 'prisión por dar información falsa para un Aviso (LFPIORPI, art. 62)'),
               _ci(_anios('pld-delito-63'), 'prisión por divulgar que alguien está vinculado con un Aviso (LFPIORPI, art. 63)')],
        'ir': [ARCHIVO + '#lavado', TITULO], 'entera': 1,
        'corto': 'El lavado de dinero se castiga con %s; el expediente de tu cliente es la prueba de la procedencia legítima.' % lee('orpi-pena'),
        'sug': ['¿Qué multa hay por no presentar un aviso antilavado?', '¿Cuáles son los sectores más vulnerables que rige la ley de prevención de lavado de dinero?', '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?'],
    }
    t['penal_cohecho'] = {
        'tit': 'El cohecho y el peculado: qué son y qué pena tienen',
        'rx': (r'(pena|carcel|prision|delito|castigo)[a-z ]*(cohecho|peculado|soborn[a-z]*|mordida|ejercicio ilicito)|(cohecho|peculado)[a-z ]*(pena|carcel|prision|delito)'
               r'|que es (el|un) (cohecho|peculado)|ejercicio ilicito de(l)? servicio publico'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>El cohecho es el soborno visto desde el Código Penal Federal, y lo comete también quien da o promete el beneficio, no solo el servidor público que lo recibe.</b> '
              'El peculado es distraer de su objeto recursos públicos; el ejercicio ilícito de servicio público, entre otros casos, callar un daño al patrimonio público o destruir documentos.</p>'
              + textual('cohecho-particular')
              + ley('Las penas del cohecho', 'cohecho-pena-menor', 'cohecho-pena-mayor', 'cohecho-no-devuelve', 'cohecho-extranjero', 'pj-cat-cohecho')
              + ley('El peculado y el ejercicio ilícito de servicio público', 'peculado-servidor', 'peculado-particular', 'peculado-pena-menor', 'peculado-pena-mayor', 'ejercicio-ilicito-que-es', 'ejercicio-ilicito-pena-i', 'ejercicio-ilicito-pena-iii')
              + '<div class="pd-tiempo"><p><b>Para leerlo bien</b></p><p>El cohecho de quien da sí está en el catálogo de delitos por los que responde una empresa; el peculado y el ejercicio ilícito no. '
              'Los días multa no se pasan aquí a pesos, y una acusación no es una condena.</p></div>'
              + _sigue('corrupcion', 'contratos', 'cruce', 'padron') + cierre),
        'fu': _fu('cohecho-particular', 'cohecho-pena-menor', 'cohecho-pena-mayor', 'cohecho-extranjero', 'peculado-servidor', 'peculado-particular', 'peculado-pena-mayor', 'ejercicio-ilicito-que-es'),
        'ci': [_ci(_anios('cohecho-pena-mayor'), 'prisión por cohecho cuando la dádiva pasa del límite (CPF, art. 222)'),
               _ci('%s meses a %s años' % (num(D('cohecho-pena-menor')['cantidades'][0]), num(D('cohecho-pena-menor')['cantidades'][1])), 'prisión por cohecho cuando no lo pasa o no es valuable'),
               _ci(num(D('cohecho-pena-mayor')['cantidades'][4]) + ' veces', 'el valor diario de la UMA: el límite que separa los dos escalones'),
               _ci(_anios('peculado-pena-mayor'), 'prisión por peculado cuando lo distraído pasa de ese límite (CPF, art. 223)')],
        'ir': [ARCHIVO + '#corrupcion', TITULO], 'entera': 1,
        'corto': 'El cohecho lo comete también quien da el beneficio; su pena depende de si la dádiva pasa de un límite medido en veces la UMA.',
        'sug': ['¿Qué sanciones tiene un particular por soborno o colusión en contratos públicos?', '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?', '¿Qué es un compliance y por qué me conviene?'],
    }
    t['penal_corrupcion'] = {
        'tit': 'Soborno y colusión en contratos públicos: las sanciones a particulares',
        'rx': (r'(sancion(es)?|pena|castigo|multa|inhabilita[a-z]*|que (le )?pasa)[a-z ]*(particular(es)?|empresas?|proveedor(es)?|contratistas?|persona moral)[a-z ]*(soborn[a-z]*|colusion|coludi[a-z]*|corrupcion|trafico de influencias)'
               r'|(soborn[a-z]*|colusion|coludi[a-z]*)[a-z ]*(contrat[a-z]* public[a-z]*|licitaci[a-z]*|con el gobierno|servidor(es)? public[a-z]*|funcionari[a-z]*)'
               r'|faltas? (administrativas? )?graves? de (los )?particulares|politica de integridad'),
        'no': r'\bzzzz\b',
        'h': ('<p><b>Un particular que soborna, se colude o presenta información falsa en una contratación pública comete una falta administrativa grave, y la sanción alcanza también a su empresa.</b> '
              'Es una vía distinta de la penal, y las dos pueden correr a la vez.</p>'
              + textual('lgra-soborno') + textual('lgra-colusion')
              + ley('Las sanciones a una persona moral', 'lgra-sancion-pm-economica', 'lgra-sancion-pm-inhabilitacion', 'lgra-sancion-pm-suspension', 'lgra-sancion-pm-disolucion')
              + ley('Las sanciones a una persona física', 'lgra-sancion-pf-economica', 'lgra-sancion-pf-inhabilitacion')
              + ley('Otras faltas graves de particulares', 'lgra-informacion-falsa', 'lgra-participacion-ilicita', 'lgra-influencias', 'lgra-uso-indebido', 'lgra-exservidores')
              + '<div class="pd-tiempo"><p><b>Lo que cambia si tienes una política de integridad</b></p><ul class="pa-lista">%s</ul></div>' % _li('lgra-integridad', 'lgra-integridad-control', 'lgra-atenuante', 'lgra-agravante')
              + '<p class="pa-chico">En lo penal, dar o prometer un beneficio a un servidor público es además cohecho: %s (%s). Tener contratos con el gobierno no es una irregularidad.</p>'
              % (lee('cohecho-pena-mayor'), liga('cohecho-pena-mayor'))
              + _sigue('corrupcion', 'contratos', 'cruce', 'padron') + cierre),
        'fu': _fu('lgra-soborno', 'lgra-colusion', 'lgra-sancion-pm-economica', 'lgra-sancion-pm-inhabilitacion', 'lgra-sancion-pf-economica', 'lgra-sancion-pf-inhabilitacion', 'lgra-integridad', 'cohecho-pena-mayor'),
        'ci': [_ci('%s meses a %s años' % tuple(num(x) for x in D('lgra-sancion-pm-inhabilitacion')['cantidades']), 'inhabilitación de una persona moral para contratar con el gobierno (LGRA, art. 81)'),
               _ci('%s a %s veces' % tuple(num(x) for x in D('lgra-sancion-pm-economica')['cantidades']), 'el valor diario de la UMA: sanción económica a una persona moral si no hubo beneficio'),
               _ci('%s meses a %s años' % tuple(num(x) for x in D('lgra-sancion-pf-inhabilitacion')['cantidades']), 'inhabilitación de una persona física'),
               _ci(_anios('cohecho-pena-mayor'), 'prisión por cohecho, en lo penal, cuando la dádiva pasa del límite (CPF, art. 222)')],
        'ir': [ARCHIVO + '#corrupcion', TITULO], 'entera': 1,
        'corto': 'El soborno y la colusión en contratos públicos son faltas graves de particulares: sanción económica e inhabilitación, también para la empresa.',
        'sug': ['¿Qué pena tiene el cohecho?', '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?', '¿Qué es un compliance y por qué me conviene?'],
    }
    return t


# El orden importa: el cohecho (lo penal) antes que las faltas de particulares; todos van antes que el compliance genérico.
ORDEN = ['penal_efos', 'penal_defraudacion', 'penal_lavado', 'penal_cohecho', 'penal_corrupcion', 'penal_empresa']
# Las preguntas frecuentes de la página (seo.py): cada una está en el banco del Auditor y su respuesta es su tema del chat, tal cual.
FAQ = [('¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?', 'penal_empresa'),
       ('¿Cuál es la pena por lavado de dinero en México (art. 400 Bis)?', 'penal_lavado'),
       ('¿Qué pena tiene comprar facturas falsas o tratar con EFOS (art. 113 Bis)?', 'penal_efos'),
       ('¿Qué pena tiene la defraudación fiscal?', 'penal_defraudacion'),
       ('¿Qué pena tiene el cohecho?', 'penal_cohecho'),
       ('¿Qué sanciones tiene un particular por soborno o colusión en contratos públicos?', 'penal_corrupcion')]
SI = [(q, k) for q, k in FAQ] + [
    ('¿Qué responsabilidad penal tiene una persona jurídica?', 'penal_empresa'), ('¿Es delito comprar facturas falsas?', 'penal_efos'),
    ('¿Cuántos años de cárcel dan por lavado de dinero?', 'penal_lavado'), ('¿Qué es el peculado?', 'penal_cohecho'),
    ('¿Qué son las faltas graves de particulares?', 'penal_corrupcion'), ('¿Hay cárcel por evasión fiscal?', 'penal_defraudacion')]
NULOS = ['¿Qué es un EFOS?', '¿Qué multa hay por no presentar un aviso antilavado?', '¿Qué es un compliance y por qué me conviene?', '¿Cuál es el delito más frecuente en México?',
         '¿Cuánto rezago penal hay?', 'Esta factura es de una empresa fantasma', '¿Cuánto facturaron las empresas fantasma?', '¿Qué servicios tienen para prevenir fraude y lavado de dinero?',
         '¿Cuáles son los sectores más vulnerables que rige la ley de prevención de lavado de dinero?', 'Contratos de Pemex']


def tema_de(q):
    import fundamentos
    p = fundamentos.plano(q)
    t = temas()
    for k in ORDEN:
        if re.search(t[k]['rx'], p) and not re.search(t[k]['no'], p):
            return k
    return None


def filas_indice():
    """Las filas del buscador de artículos (fundamentos.indice()): (siglas, artículo, qué es, cita, [página, nombre])."""
    b = _base()
    pil = {x['id']: x['pilar'] for x in b['datos']}
    return ([(k, f['nombre'], f['publicacion'], f['url']) for k, f in b['fuentes'].items()],
            [(x['fuente'], x['articulo'], x['concepto'] + (': ' + lee(x['id']) if x.get('lee') else ''), x['cita'], (ARCHIVO + '#' + pil[x['id']], TITULO)) for x in b['datos']])


def permitidos():
    """Los números que estas respuestas y la página pueden decir: los de la base, en la forma en que se enseñan."""
    b = _base()
    tx = json.dumps(b, ensure_ascii=False) + ' ' + ' '.join(lee(x['id']) for x in b['datos'] if x.get('lee'))
    tx += ' ' + ' '.join(num(c) for x in b['datos'] for c in x.get('cantidades', []))
    return set(x.rstrip(',') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', tx))


# ---------------------------------------------------------------- la prueba
def _letras(n):
    """Las formas en que una cantidad puede estar escrita con letra en su cita."""
    if isinstance(n, str):
        return [n]
    if n >= 1000000:
        m, r = divmod(n, 1000000)
        cab = 'un millón' if m == 1 else al.letra(m) + ' millones'
        return [(cab + ' ' + x).strip() for x in _letras(r)] if r else [cab]
    if n >= 1000 and n % 1000 == 0:   # «quinientas mil veces»: el femenino también va en los millares
        return [al.letra(n), (al.letra(n // 1000, True) + ' mil') if n >= 2000 else 'mil']
    return [al.letra(n), al.letra(n, True)]


def revisa():
    errores, avisos = [], []
    b = _base()
    textos, sin_pdf = {}, 0
    for k, f in b['fuentes'].items():
        ruta = os.path.join(RAIZ, f['archivo'])
        if not f['url'].startswith('https://www.diputados.gob.mx/LeyesBiblio/'):
            errores.append('fuente %s: su liga no es la de la Cámara de Diputados' % k)
        if not os.path.isfile(ruta):
            errores.append('fuente %s: falta %s' % (k, f['archivo']))
            continue
        if fb.sha(ruta) != f['sha256']:
            errores.append('fuente %s: la huella de %s cambió; corre anclar_penal_riesgo.py y vuelve a cotejar' % (k, f['archivo']))
        textos[k] = fb.texto(ruta)
    ids = set()
    for x in b['datos']:
        donde = 'dato %s' % x['id']
        if x['id'] in ids:
            errores.append('%s: id repetido' % donde)
        ids.add(x['id'])
        if x.get('estado') != 'oficial' or not all(x.get(k) for k in ('concepto', 'cita', 'articulo', 'pilar')) or x['fuente'] not in b['fuentes']:
            errores.append('%s: cada dato es oficial y lleva su concepto, su artículo, su fuente y su cita' % donde)
            continue
        t = textos.get(x['fuente'])
        if t is None:
            sin_pdf += 1
        elif fb.norma(x['cita']) not in t:
            errores.append('%s: la cita no está en %s: «%s…»' % (donde, b['fuentes'][x['fuente']]['archivo'], x['cita'][:70]))
        if re.search(r'\d', re.sub(r'\$[\d,.]+|\b\d+ (Bis|bis)\b|art[ií]culos? [\d, y]+(?:Bis)?|\b\d+ y \d+\b', '', re.sub(r'\{\d\}', '', x.get('lee', '')))):
            errores.append('%s: su frase trae un número escrito a mano' % donde)
        cita = x['cita']
        for n in x.get('cantidades', []):
            if not any(l in cita for l in _letras(n)):
                errores.append('%s: la cantidad %s no está escrita en su cita' % (donde, n))
        if x.get('lee') and not x.get('cantidades') and x['lee'] not in cita:
            errores.append('%s: «%s» no aparece en su cita' % (donde, x['lee']))
        if x.get('lee') and len(re.findall(r'\{\d\}', x['lee'])) != len(x.get('cantidades', [])):
            errores.append('%s: su frase no usa todas sus cantidades' % donde)
    for x in b['pendientes']:
        if x.get('estado') != 'pendiente' or not all(x.get(k) for k in ('concepto', 'motivo', 'quien')) or not any(x.get('url', '').startswith('https://' + h + '/') for h in fb.OFICIALES):
            errores.append('pendiente %s: lleva su motivo, quién lo debe y la liga oficial donde debe estar' % x.get('id'))
    if sin_pdf:
        avisos.append('%d citas no se cotejaron contra el PDF: aquí no hay pdftotext (la huella de cada archivo sí se revisó)' % sin_pdf)
    return errores, avisos


def prueba():
    import fundamentos
    import pld_simulador as ps
    errores, avisos = revisa()
    b = _base()
    al.EMIT.clear()
    pag, tem = pagina(), temas()
    P = pilares()
    # 1. Cada dato de la base se usa en su pilar, y cada pilar solo nombra datos que existen (D() se detiene si no).
    usados = {i for p in P for i in p['penas'] + p['dice'] + [c[0] for c in p['cubre']]}
    for x in b['datos']:
        if x['id'] not in usados:
            errores.append('el dato %s no sale en ningún pilar de la página' % x['id'])
    # 2. Ningún número de fuera de las bases, en la página ni en el chat.
    f69, cp = _f69(), __import__('fraude').cpf()
    ok = permitidos() | {x.rstrip(',') for x in ps._permitidos()} | set(re.findall(r'\d[\d,]*(?:\.\d+)?', ' '.join(al.EMIT) + json.dumps(al._base()['doc'], ensure_ascii=False) + json.dumps([f69, cp], ensure_ascii=False)))
    nums = lambda s: set(x.rstrip(',') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>|<code>[^<]*</code>|<svg.*?</svg>|id="[^"]*"|href="[^"]*"', ' ', s, flags=re.S)))
    vistas = {'página': ' '.join([pag['entrada'], pag['descripcion'], pag['cab_bloque'], pag['pie_extra']] + [s['titulo'] + s['texto'] + s['bloque'] for s in pag['secciones']])}
    for k, x in tem.items():
        vistas['tema ' + k] = ' '.join([x['h'], x['corto'], x['tit']] + [c['v'] + ' ' + c['etq'] for c in x['ci']])
    banco = json.load(open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8'))['preguntas']
    preguntas = {fundamentos.plano(x['q']) for x in banco}
    for k, v in vistas.items():
        fuera = sorted(n for n in nums(v) - ok if not re.match(r'^(19|20)\d\d$', n))
        if fuera:
            errores.append('%s: números que no salieron de las bases: %s' % (k, ', '.join(fuera)))
        if re.search('[\U0001F000-\U0001FAFF☀-➿]', v.replace('↗', '')):
            errores.append('%s: lleva un emoji' % k)
        for u in re.findall(r'href="([^"#?:]+\.html)', v):
            if not os.path.isfile(os.path.join(RAIZ, u)) and u != ARCHIVO:
                errores.append('%s: liga a %s, que no existe' % (k, u))
        if re.search(r'compliance (te |la |lo )?(salva|libra|exime|garantiza)|evita (la|una) (pena|sanción|condena)', v):
            errores.append('%s: no se promete que el compliance libra de una pena' % k)
    if 'no sustituye defensa ni asesoría penal' not in vistas['página'] or 'no un pronóstico' not in vistas['página']:
        errores.append('la página debe decir que no sustituye defensa ni asesoría penal y que una pena es el rango de la ley, no un pronóstico')
    for k, x in tem.items():
        if 'no es asesoría' not in x['h']:
            errores.append('tema %s: debe decir que no es asesoría' % k)
        if not 1 <= len(x['ci']) <= 4 or any(not c['v'] for c in x['ci']):
            errores.append('tema %s: abre con una a cuatro cifras clave' % k)
        for s in x['sug']:
            if fundamentos.plano(s) not in preguntas:
                errores.append('tema %s: el chip «%s» no está en el banco del Auditor' % (k, s))
    if sorted(tem) != sorted(ORDEN):
        errores.append('ORDEN no trae los mismos temas que temas()')
    # 3. Cada pregunta llega a su tema, y las que tienen su propia respuesta no se atrapan.
    for q, k in SI:
        if tema_de(q) != k:
            errores.append('«%s» debía ir a %s y va a %s' % (q, k, tema_de(q)))
    for q, _k in FAQ:
        if fundamentos.plano(q) not in preguntas:
            errores.append('la pregunta frecuente «%s» no está en el banco del Auditor' % q)
    for q in NULOS:
        if tema_de(q):
            errores.append('«%s» tiene su propia respuesta y la atrapa %s' % (q, tema_de(q)))
    for p in P:
        if fundamentos.plano(p['puente'][1]) not in preguntas:
            errores.append('pilar %s: su puente al Auditor no está en el banco' % p['id'])
    # 4. Las herramientas existen y se llaman como aquí se dice.
    for k, (u, nombre, _tx) in H.items():
        if not os.path.isfile(os.path.join(RAIZ, u)):
            errores.append('la herramienta %s (%s) no existe' % (k, u))
    # 5. Las letras: unas cantidades de la base, contra como las escribe la ley.
    for n, esp in ((1500000, 'un millón quinientas mil'), (150000, 'ciento cincuenta mil'), (5000, 'cinco mil')):
        if esp not in _letras(n):
            errores.append('_letras(%d) debía dar «%s»' % (n, esp))
    for x in avisos:
        print('penal_riesgo: aviso:', x)
    if errores:
        for x in errores:
            print('penal_riesgo: ERROR:', x)
        return 1
    print('penal_riesgo: %d datos de %d leyes, cada uno con su cita en el texto vigente y sus cantidades escritas con letra; %d pilares, %d temas del chat y %d pendientes, sin números de fuera'
          % (len(b['datos']), len(b['fuentes']), len(P), len(tem), len(b['pendientes'])))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
