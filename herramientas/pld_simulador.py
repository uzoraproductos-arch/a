#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El Simulador y Proyector de Cumplimiento Antilavado (LFPIORPI) · Cero Contraseña (Ronda 55).

La página `pld-simulador-antilavado.html` (Planisferio › Financiera) tiene cuatro módulos que corren en el navegador,
sin subir nada: el simulador de umbrales (¿caigo en Actividad Vulnerable?), el proyector del organigrama de cumplimiento
(un diagrama SVG por perfil), el simulador de escenarios y sanciones y la lista de blindaje con el calendario 2026-2028.

Aquí no se escribe ninguna cifra, fecha ni artículo: todo se pide a la base antilavado (docs/pld-2027/, con los lectores
de antilavado.py) y a la UMA de docs/fiscal-2027/. `datos()` arma lo único que el navegador recibe; las fórmulas de este
módulo y las de assets/auditor/js/pld-simulador.js son gemelas, y la prueba las compara.

    python3 herramientas/pld_simulador.py --prueba

La prueba (corre en revision.py) revisa que ningún número de la página salga de fuera de la base, que ni este módulo ni
el JavaScript traigan un número escrito a mano, los casos conocidos (el salto de cada umbral, el ejemplo que circula, el
piso y el techo de cada multa) y que Python y el navegador den lo mismo.
"""
import html
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tokenize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import antilavado as al   # noqa: E402
import fiscal_simulador as fs   # noqa: E402  (Ronda 94: el puente al Auditor y los plegables, compartidos)

ARCHIVO = 'pld-simulador-antilavado.html'
TITULO = 'Simulador y Proyector de Cumplimiento Antilavado'
JS = os.path.join(al.RAIZ, 'assets', 'auditor', 'js', 'pld-simulador.js')
LLAVE = 'av-pld-blindaje'   # la lista de blindaje, solo en el navegador (aviso de privacidad: _AV_NAVEGADOR)
NOTA = 'noticias-al-momento-%s.html' % al.ID_NOTA
NO_ASESORIA = ('No es una asesoría legal ni dice si tú cumples: dice lo que está escrito en la ley y en el Diario Oficial, y hace la cuenta. '
               'Nada de lo que escribes sale de tu navegador.')
D, V, P, F, A, N, PX = al.D, al.V, al.P, al.F, al.A, al.N, al.PX
e = html.escape

# Los giros que el simulador calcula: los que ya tienen su cita cotejada en la base. (id, nombre, umbral de identificación o
# None si la fracción no fija monto para identificar, umbral de Aviso.)
GIROS = [
    ('arrendamiento', 'Arrendamiento de inmuebles (rentas)', 'renta-identificacion', 'renta-aviso'),
    ('compraventa', 'Construcción, desarrollo o intermediación en la compraventa de inmuebles', None, 'inmueble-aviso'),
    ('desarrollo', 'Recibir recursos para un desarrollo inmobiliario', None, 'desarrollo-aviso'),
    ('prestamos', 'Préstamos, créditos o mutuo (sin ser entidad financiera)', None, 'prestamos-aviso'),
    ('joyas', 'Metales y piedras preciosas, joyas o relojes', 'joyas-identificacion', 'joyas-aviso'),
    ('arte', 'Obras de arte', 'arte-identificacion', 'arte-aviso'),
    ('vehiculos', 'Vehículos nuevos o usados', 'vehiculos-identificacion', 'vehiculos-aviso'),
]
MULTAS = [('i', 'multa-i'), ('ii', 'multa-ii'), ('iii', 'multa-iii')]
# Los escenarios: (id, lo que pasó, la infracción del art. 53, su multa del art. 54, las obligaciones que toca, ¿pide el valor de la operación?)
ESCENARIOS = [
    ('omitir', 'Omití presentar un Aviso', 'inf-omitir-aviso', 'iii', ['ob-avisos', 'ob-plazo-aviso'], True),
    ('tarde', 'Presenté un Aviso fuera de tiempo', 'inf-aviso-tarde', 'i', ['ob-plazo-aviso'], False),
    ('kyc', 'No tengo el expediente de identificación de mi cliente o de su Beneficiario Controlador', 'inf-obligaciones', 'i',
     ['ob-identificar', 'ob-beneficiario-moral', 'ob-beneficiario-fisica'], False),
    ('conservar', 'No conservé la documentación de mis operaciones', 'inf-obligaciones', 'i', ['ob-conservar'], False),
    ('estructura', 'No me di de alta en el padrón, o no tengo manual, evaluación de riesgos o capacitación', 'inf-obligaciones', 'i',
     ['ob-padron', 'ob-manual', 'ob-riesgos', 'ob-capacitacion'], False),
    ('requerimiento', 'No atendí un requerimiento de la autoridad', 'inf-requerimientos', 'i', ['ob-visitas'], False),
    ('efectivo', 'Acepté efectivo en una operación de inmueble por encima del límite', 'inf-efectivo', 'iii', ['efectivo-inmuebles'], True),
    ('falso', 'Entregué datos o documentos falsos para un Aviso', None, None, ['delito-falsedad'], False),
]
PADRON, CUMPLE, CONSERVA, RIESGOS = ('herramienta-inspector-padron.html', 'herramienta-inspector-cumplimiento.html',
                                     'herramienta-inspector-conservacion.html', 'herramienta-inspector-riesgos.html')
# Los perfiles del proyector: (id, nombre, ¿persona moral?, los giros que suelen tocarle)
PERFILES = [
    ('asesor', 'Asesor inmobiliario independiente (persona física)', False, ['compraventa', 'arrendamiento']),
    ('inmobiliaria', 'Inmobiliaria o desarrolladora (persona moral)', True, ['compraventa', 'desarrollo', 'arrendamiento']),
    ('arrendador', 'Arrendador (persona física que renta sus inmuebles)', False, ['arrendamiento']),
    ('empresa', 'Empresa con otra Actividad Vulnerable (persona moral)', True, ['prestamos', 'joyas', 'arte', 'vehiculos']),
]


def _n(i, k):
    return D(i)['valor'][k]


# ---------------------------------------------------------------- los datos que recibe el navegador
def datos():
    """Todo lo que el simulador calcula sale de aquí, y esto sale de la base."""
    def giro(nom, ident, aviso):
        return {'nom': nom, 'ident': _n(ident, 'veces_uma_diaria') if ident else None, 'estricto': bool(ident) and D(ident)['criterio'] == 'superior a',
                'aviso': _n(aviso, 'veces_uma_diaria'), 'mensual': D(aviso)['periodo'] == 'mensual',
                'artIdent': A(ident) if ident else A(aviso), 'citaIdent': al.cita(ident) if ident else al.cita(aviso), 'artAviso': A(aviso), 'citaAviso': al.cita(aviso)}

    def multa(i):
        v = D(i)['valor']
        return {'min': v['veces_min'], 'max': v['veces_max'], 'pct': [v['pct_min'], v['pct_max']] if 'pct_min' in v else None, 'art': A(i), 'cita': al.cita(i)}

    return {
        'uma': al.uma(),
        'meses': _n('acumulacion-ley', 'meses'),
        'giros': {g[0]: giro(*g[1:]) for g in GIROS},
        'acum': {'art': A('acumulacion-ley'), 'cita': al.cita('acumulacion-ley')},
        'multas': {k: multa(i) for k, i in MULTAS},
        'esc': {x[0]: {'multa': x[3], 'valor': x[5], 'remite': 'ii' if x[0] == 'tarde' else None} for x in ESCENARIOS},
        'cal': _calendario(),
        'llave': LLAVE,
    }


def _calendario():
    """Las fechas del calendario, en orden: [fecha ISO, qué pasa ese día]."""
    out = []
    for d in al._base()['doc']['calendario']:
        v = d['valor']
        out.append([v.get('fecha') or v['desde'], d['concepto']])
    return sorted(out)


# ---------------------------------------------------------------- las fórmulas (gemelas de pld-simulador.js)
def r2(x):
    return math.floor(x * 100 + 0.5) / 100


def umbral(K, giro, monto, acumulado):
    """Un monto contra los umbrales de su fracción: las veces de la UMA, si identifica, si da Aviso y cuánto falta."""
    G, uma = K['giros'][giro], K['uma']
    p_aviso = r2(G['aviso'] * uma)
    p_ident = None if G['ident'] is None else r2(G['ident'] * uma)
    if p_ident is None:
        identifica = monto > 0
    elif G['estricto']:
        identifica = monto > p_ident
    else:
        identifica = monto >= p_ident
    return {'veces': r2(monto / uma), 'pIdent': p_ident, 'pAviso': p_aviso, 'identifica': identifica, 'aviso': monto >= p_aviso,
            'faltaIdent': None if p_ident is None else r2(max(0, p_ident - monto)), 'faltaAviso': r2(max(0, p_aviso - monto)),
            'acumula': acumulado > p_aviso, 'vecesAcum': r2(acumulado / uma)}


def multa(K, clave, valor):
    """El rango de una multa del art. 54: en pesos, y contra el porcentaje del valor de la operación cuando la ley lo prevé."""
    M, uma = K['multas'][clave], K['uma']
    lo, hi = r2(M['min'] * uma), r2(M['max'] * uma)
    out = {'min': lo, 'max': hi, 'pMin': None, 'pMax': None, 'piso': lo, 'techo': hi}
    if M['pct'] and valor > 0:
        out['pMin'], out['pMax'] = r2(valor * M['pct'][0] / 100), r2(valor * M['pct'][1] / 100)
        out['piso'], out['techo'] = max(lo, out['pMin']), max(hi, out['pMax'])
    return out


# ---------------------------------------------------------------- la página
OFI = '<span class="est-chip est-oficial">oficial</span>'
AUD = '<span class="est-chip est-derivado">auditada</span>'


def ico(nombre, tam=26):
    import auditor_bento
    return auditor_bento.ico(nombre, tam, 'fsim-ico')


def liga(i, n=0):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(al.url(i, n), quote=True), e(A(i, n)))


def textual(i, n=0):
    return '<p class="fis-cita">La ley lo dice así: «%s» (%s) %s</p>' % (e(al.cita(i, n)), liga(i, n), al.chip(i))


def campo(i, etq, ayuda='', ej='$'):
    return ('<label class="fsim-campo" for="%s"><span class="fsim-etq" id="%s-e">%s</span><input class="fsim-inp" id="%s" type="text" inputmode="decimal" autocomplete="off" '
            'placeholder="%s"%s>%s</label>') % (i, i, etq, i, ej, ' aria-describedby="%s-a"' % i if ayuda else '',
                                               '<small class="fsim-ayuda" id="%s-a">%s</small>' % (i, ayuda) if ayuda else '')


def selector(i, etq, opciones):
    return ('<label class="fsim-campo" for="%s"><span class="fsim-etq">%s</span><select class="fsim-inp" id="%s">%s</select></label>'
            % (i, etq, i, ''.join('<option value="%s">%s</option>' % (k, e(t)) for k, t in opciones)))


def botones(verbo='Calcular'):
    return '<p class="fsim-botones"><button type="submit" class="fsim-pri">%s</button> <button type="reset" class="fsim-sec">Limpiar</button></p>' % verbo


# Ronda 94: el puente de cada módulo al Auditor, en Modo Inspector: (pregunta del banco). Sin montos: el tema, no el caso del lector.
PUENTE_GIRO = {'arrendamiento': '¿Desde qué renta mensual tengo que dar aviso por arrendamiento?',
               'compraventa': '¿Desde qué monto la compraventa de un inmueble es Actividad Vulnerable?',
               'desarrollo': 'Soy desarrollador inmobiliario, ¿qué obligaciones antilavado tengo?'}
PUENTE_GIRO_OTRO = '¿Qué es una actividad vulnerable?'
PUENTE_ESC = {'omitir': '¿Qué multa hay por no presentar un aviso antilavado?', 'tarde': '¿Qué pasa si presento tarde un aviso de la LFPIORPI?',
              'efectivo': '¿Puedo recibir efectivo por la venta de una casa?',
              'conservar': '¿Cuánto tiempo se guarda el expediente de un cliente en una actividad vulnerable?'}
PUENTE_ESC_OTRO = '¿Qué multa hay por no presentar un aviso antilavado?'
PUENTE_PERFIL = '¿Qué estructura de cumplimiento antilavado necesita una inmobiliaria?'
PUENTE_PERFIL_OTRO = 'organigrama de cumplimiento antilavado'
PUENTE_BLINDAJE = '¿Cuál es el calendario antilavado?'


def puente(pregunta, clave=''):
    return fs.puente('inspector', pregunta, clave)


def reglas(*partes):
    return fs.mas('Fundamento legal, citas textuales y reglas', *partes)


def tabla(caption, cols, filas):
    th = ''.join('<th scope="col">%s</th>' % c for c in cols)
    tb = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (f[0], ''.join('<td>%s</td>' % x for x in f[1:])) for f in filas)
    return '<div class="leg-tabla-caja"><table class="leg-tabla fis-tabla fsim-tabla"><caption>%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (caption, th, tb)


def oficial_auditada():
    """La leyenda, una sola vez, al pie de la página."""
    return ('<p class="pa-chico fsim-leyenda">%s las veces de la UMA, los plazos y las fechas, como están en la ley y en el DOF. '
            '%s los pesos (veces por el valor diario de la UMA) y cada resultado del simulador. %s</p>' % (OFI, AUD, NO_ASESORIA))


def _veces_pesos(i):
    return '%s veces (%s)' % (V(i), P(i))


def _m_umbrales():
    renta, meses, seis = al.CIRCULA['renta'], al.CIRCULA['meses'], _n('acumulacion-ley', 'meses')
    form = '<form class="fsim-form" id="psF1" novalidate>%s<div class="fsim-campos">%s%s%s</div>%s</form>' % (
        fs.rapido({'ps1g': 'arrendamiento', 'ps1m': str(renta), 'ps1a': str(renta * seis)}, 'data-ps-ej', 'Cargar el ejemplo que circula'),
        selector('ps1g', '¿Qué haces?', [(g[0], g[1]) for g in GIROS]),
        campo('ps1m', 'Renta mensual pactada', 'En arrendamiento, la renta de un mes; en lo demás, el monto del acto u operación.'),
        campo('ps1a', 'Suma con ese cliente en los últimos %s meses (opcional)' % N('acumulacion-ley', 'meses'), 'Solo si quieres ver la regla de la acumulación.'),
        botones())
    filas = []
    for gid, nom, ident, aviso in GIROS:
        filas.append([e(nom), _veces_pesos(ident) if ident else 'La fracción no fija monto: la actividad ya lo es', _veces_pesos(aviso),
                      D(aviso)['periodo'], ' · '.join(liga(x) for x in (ident, aviso) if x)])
    um = al._base()['uma']
    pts = [puente(q, g) for g, q in PUENTE_GIRO.items()] + [puente(PUENTE_GIRO_OTRO)]
    return (form + '<div class="fsim-res" id="psR1" aria-live="polite"></div>' + fs.puentes('psP1', pts) + reglas(
            '<p>Elige tu actividad y escribe el monto. El simulador lo pasa a veces el valor diario de la UMA (%s %s) y te dice si toca '
            '<b>identificar</b> a tu cliente, presentar <b>Aviso</b> o las dos cosas, con su artículo.</p>' % (al.UMA(), OFI),
            '<p class="fis-op"><b>El ejemplo que circula, rotulado.</b> En redes se repite una renta de %s multiplicada por %s meses (%s). No es un dato de la plataforma: '
            'es lo que cotejamos en <a href="%s">la nota del Noticiero</a>. La ley mide la renta de cada mes.</p>'
            % (al._pesos(renta), al.n_(meses), al._pesos(renta * meses), NOTA),
            tabla('Los umbrales cotejados, con la UMA de la base %s' % AUD, ['Actividad', 'Identificar desde', 'Aviso desde', 'Se mide', 'Fundamento'], filas),
            '<p class="pa-chico">%s. Los pesos cambian cuando cambia la UMA; las veces, solo si se reforma la ley.</p>' % e(um['nota'].split('. ')[0]),
            '<h4 class="fsim-h4">La acumulación de %s meses, con sus dos citas</h4>' % N('acumulacion-ley', 'meses'),
            textual('acumulacion-ley'), textual('acumulacion-reglas', 0), textual('acumulacion-reglas', 1),
            '<h4 class="fsim-h4">Un inmueble en copropiedad</h4>', textual('copropietarios'),
            '<p><b>Lo que el simulador no calcula todavía:</b></p><ul class="pa-lista">%s</ul>' % pend('otras-fracciones')))


def pend(i):
    d = D(i)
    return '<li><b>%s</b> %s. %s Quién lo debe: %s.</li>' % (e(d['concepto']), al.chip(i), e(d['motivo']), e(d['quien']))


# ---- Módulo 2: el organigrama (un SVG por perfil, sin librerías)
def _bloques(moral):
    """Los siete bloques de la estructura: (título en dos renglones, obligaciones, documentos, fechas del calendario, herramientas)."""
    cap = 'del %s al %s' % (al.fecha(_n('capacitacion', 'desde')), al.fecha(_n('capacitacion', 'hasta')))
    aud = 'del %s al %s' % (al.fecha(_n('auditoria', 'desde')), al.fecha(_n('auditoria', 'hasta')))
    resp = (('Representante', 'de cumplimiento'), ['ob-representante', 'ob-sin-representante', 'ob-representante-capacitacion'],
            ['La designación de tu persona Representante Encargada del Cumplimiento ante la Secretaría, vigente.',
             'La constancia de su capacitación de cada año.'], [], []) if moral else (
           ('Tú, personal', 'y directamente'), ['ob-persona-fisica'],
           ['No designas a nadie: como persona física cumples tú, personal y directamente.'], [], [])
    return [
        resp,
        (('Alta en', 'el padrón'), ['ob-padron'],
         ['Tu alta y registro en el Padrón de personas que realizan Actividades Vulnerables, por el Portal en Internet.',
          'El formato oficial vigente: el nuevo aplica desde el %s.' % F('formato-alta')], ['formato-alta'], []),
        (('Expediente del cliente', 'y Beneficiario Controlador'), ['ob-identificar', 'ob-actividad', 'ob-beneficiario-moral', 'ob-beneficiario-fisica', 'ob-abstenerse'],
         ['Copia del documento de identificación oficial de tu cliente.',
          'Si hay relación de negocios: la información de su actividad u ocupación.',
          'Cliente persona moral o fideicomiso: los documentos que identifiquen a su Beneficiario Controlador.',
          'Cliente persona física: su declaración de si sabe o no de un Beneficiario Controlador.'], ['capitulos-cliente'],
         [(PADRON, 'Revisa a tu contraparte (69-B, OFAC y ONU)'), (PADRON + '#lote', 'La matriz de toda tu cartera de clientes')]),
        (('Manual de políticas', 'y evaluación de riesgos'), ['ob-riesgos', 'ob-manual'],
         ['Tu evaluación con enfoque basado en Riesgos: a disposición de la autoridad desde el %s.' % F('evaluacion-riesgo'),
          'Tu Manual de Políticas Internas, con criterios, medidas y procedimientos: desde el %s.' % F('manual')], ['evaluacion-riesgo', 'manual'],
         [(CUMPLE, '¿Cumples con tus papeles?'), (RIESGOS, 'Tu matriz de riesgos documentales')]),
        (('Capacitación', 'anual'), ['ob-capacitacion'],
         ['Tu programa de capacitación del año: el primer periodo va %s.' % cap, 'Tu proceso de selección de personal.'], ['capacitacion'], []),
        (('Sistema', 'de Avisos'), ['ob-avisos', 'ob-plazo-aviso', 'ob-aviso-sospecha', 'ob-automatizados'],
         ['Los Avisos e Informes que presentas ante la Secretaría: a más tardar el día %s del mes siguiente a la operación.' % N('ob-plazo-aviso', 'dia_mes'),
          'Ante una sospecha: Aviso dentro de las %s horas, aunque la operación no se haya hecho.' % N('ob-aviso-sospecha', 'horas'),
          'Tus mecanismos automatizados de monitoreo y acumulación: a más tardar el %s.' % F('automatizados'),
          'Los nuevos formatos de avisos e informes: desde el %s.' % F('formatos-avisos')], ['automatizados', 'formatos-avisos'], []),
        (('Conservación', 'y auditoría'), ['ob-conservar', 'ob-auditoria', 'ob-visitas'],
         ['El soporte de cada operación, sus registros y la identificación de tus clientes, por al menos %s años.' % N('ob-conservar', 'anios'),
          'El dictamen de tu revisión anual de auditoría: el primer periodo va %s.' % aud], ['auditoria'],
         [(CONSERVA, '¿Hasta cuándo guardas tus papeles?')]),
    ]


def _svg(pid, nombre, bloques):
    """El organigrama de un perfil: la cabeza y sus siete bloques, en columna, con su flecha. Cada bloque lleva a su detalle."""
    ancho, alto_n, hueco, x0 = 340, 58, 24, 20
    partes, y = [], 12
    for n, (tit, _obs, _docs, _fechas, _herr) in enumerate(bloques):
        cabeza = n == 0
        if n:
            partes.append('<path class="pldo-flecha" d="M%d %d v%d m-5 -6 l5 6 l5 -6"/>' % (ancho // 2, y - hueco + 2, hueco - 5))
        partes.append('<a href="#pldo-%s-%d"><g class="pldo-nodo%s"><rect x="%d" y="%d" width="%d" height="%d" rx="10"/>'
                      '<circle cx="%d" cy="%d" r="15"/><text class="pldo-num" x="%d" y="%d">%d</text>'
                      '<text class="pldo-tx" x="%d" y="%d"><tspan x="%d">%s</tspan><tspan x="%d" dy="19">%s</tspan></text></g></a>'
                      % (pid, n + 1, ' pldo-cabeza' if cabeza else '', x0, y, ancho - 2 * x0, alto_n, x0 + 28, y + alto_n // 2, x0 + 28, y + alto_n // 2 + 5, n + 1,
                         x0 + 56, y + 25, x0 + 56, e(tit[0]), x0 + 56, e(tit[1])))
        y += alto_n + hueco
    alto = y - hueco + 12
    return ('<svg class="pldo-svg" viewBox="0 0 %d %d" role="img" aria-label="Organigrama de cumplimiento: %s" xmlns="http://www.w3.org/2000/svg">%s</svg>'
            % (ancho, alto, e(nombre, quote=True), ''.join(partes)))


def _perfil(pid, nombre, moral, giros):
    bloques = _bloques(moral)
    items = []
    for n, (tit, obs, docs, fechas, herr) in enumerate(bloques):
        h = '<ul class="pldo-docs">%s</ul>' % ''.join('<li>%s</li>' % d for d in docs)
        h += '<p class="pa-chico"><b>Fundamento:</b> %s</p>' % ' · '.join(liga(o) for o in obs + fechas)
        if herr:
            h += '<p class="pldo-herr">%s</p>' % ' '.join('<a class="fsim-sec" href="%s">%s</a>' % (u, e(t)) for u, t in herr)
        items.append('<li class="pldo-item" id="pldo-%s-%d"><details><summary><span class="pldo-n">%d</span> <b>%s</b></summary><div class="pldo-c">%s</div></details></li>'
                     % (pid, n + 1, n + 1, e(' '.join(tit)), h))
    um = []
    for g in GIROS:
        if g[0] in giros:
            um.append('<li><b>%s:</b> %sAviso desde %s.</li>' % (e(g[1]), 'identificas desde %s; ' % _veces_pesos(g[2]) if g[2] else '', _veces_pesos(g[3])))
    return ('<div class="pldo-perfil" data-pld-perfil="%s"><h3 class="fsim-h3">%s</h3><div class="pldo-dos"><div class="pldo-lienzo">%s</div>'
            '<div class="pldo-detalle"><p><b>Tus umbrales:</b></p><ul class="pa-lista">%s</ul><ol class="pldo-lista">%s</ol></div></div></div>'
            % (pid, e(nombre), _svg(pid, nombre, bloques), ''.join(um), ''.join(items)))


def _m_organigrama():
    form = ('<form class="fsim-form" id="psF2" novalidate><div class="fsim-campos">%s</div></form>'
            % selector('ps2p', '¿Cuál es tu perfil?', [(p[0], p[1]) for p in PERFILES]))
    pts = fs.puentes('psP2', [puente(PUENTE_PERFIL, 'inmobiliaria'), puente(PUENTE_PERFIL_OTRO)], True)
    return (form + '<p class="fsim-guia">Toca un bloque para abrir sus documentos, sus fechas y la herramienta que te ayuda.</p>' +
            '<div id="psPerfiles">%s</div>' % ''.join(_perfil(*p) for p in PERFILES) + pts + reglas(
            '<p class="pa-chico">Los documentos de cada bloque salen de los artículos de la ley que se citan abajo y del calendario del DOF. '
            'El perfil es una guía: si eres persona física o moral lo dice tu propia situación, no el nombre de tu negocio.</p>',
            ''.join(textual(i) for i in ('ob-representante', 'ob-sin-representante', 'ob-persona-fisica', 'ob-padron', 'ob-identificar', 'ob-beneficiario-moral',
                                         'ob-beneficiario-fisica', 'ob-abstenerse', 'ob-riesgos', 'ob-manual', 'ob-capacitacion', 'ob-avisos', 'ob-plazo-aviso',
                                         'ob-aviso-sospecha', 'ob-automatizados', 'ob-conservar', 'ob-auditoria')),
            '<p><b>Lo que todavía no está cotejado:</b></p><ul class="pa-lista">%s</ul>' % pend('reglas-detalle')))


# ---- Módulo 3: los escenarios
def _rango(i):
    return 'de <b>%s</b> a <b>%s</b> veces el valor diario de la UMA %s: de <b>%s</b> a <b>%s</b> %s' % (
        N(i, 'veces_min'), N(i, 'veces_max'), OFI, PX(i, 'veces_min'), PX(i, 'veces_max'), AUD)


def _escenario(eid, titulo, inf, clave, obs, con_valor):
    mid = dict(MULTAS).get(clave)
    h, citas = '<h3 class="fsim-h3">%s</h3>' % e(titulo), []
    if inf:
        h += '<p><b>La infracción.</b> %s.</p>' % e(D(inf)['concepto'])
        citas.append(textual(inf))
        h += '<p><b>La multa.</b> %s.</p>' % (_rango(mid)[0].upper() + _rango(mid)[1:])
        if 'pct_min' in D(mid)['valor']:
            h += ('<p>O del <b>%s</b> al <b>%s</b> por ciento del valor del acto u operación, cuando se puede medir en dinero: <b>la que resulte mayor</b>. '
                  'Escribe arriba el valor de la operación para ver las dos.</p>' % (N(mid, 'pct_min'), N(mid, 'pct_max')))
        citas.append(textual(mid))
    if eid == 'tarde':
        h += ('<p class="fsim-aviso fsim-pend"><b>Ojo con los %s días.</b> Esa multa vale si presentas el Aviso a más tardar dentro de los %s días siguientes a su fecha. '
              'Si te pasas, la ley remite, al pie de la letra, a «la sanción prevista para el caso de omisión en el artículo 54, fracción II»: %s. '
              'Pero la fracción que el propio artículo 54 asigna a omitir un Aviso es la III: %s. Aquí están las dos, tal como están escritas; no elegimos por ti.</p>'
              % (N('inf-aviso-tarde', 'dias'), N('inf-aviso-tarde', 'dias'), _rango('multa-ii'), _rango('multa-iii')))
        citas += [textual('multa-ii'), textual('multa-iii')]
    if eid == 'efectivo':
        h += ('<p><b>El límite del efectivo en inmuebles.</b> Está prohibido pagar o aceptar el pago en efectivo desde %s veces el valor diario de la UMA: %s %s.</p>'
              % (V('efectivo-inmuebles'), P('efectivo-inmuebles'), AUD))
        citas += [textual('efectivo-inmuebles', 0), textual('efectivo-inmuebles', 1)]
    if eid == 'falso':
        d = D('delito-falsedad')['valor']
        h += ('<p><b>No es una multa administrativa: es un delito.</b> Prisión de <b>%s a %s años</b> y de <b>%s a %s días multa</b> %s. Los días multa se fijan conforme al '
              'Código Penal Federal, con el ingreso de la persona sentenciada: por eso aquí no se pasan a pesos. La ley admite la comisión culposa.</p>'
              % (al.n_(d['prision'][0]), al.n_(d['prision'][1]), al.n_(d['dias_multa'][0]), al.n_(d['dias_multa'][1]), OFI))
        citas += [textual('delito-falsedad', 0), textual('delito-falsedad', 1), textual('delito-falsedad', 2)]
    extra = [o for o in obs if o not in ('efectivo-inmuebles', 'delito-falsedad')]
    if extra:
        citas.append('<p><b>La obligación que se incumple:</b></p>' + ''.join(textual(o) for o in extra))
    return '<div class="plde" data-pld-esc="%s">%s%s</div>' % (eid, h, fs.mas('Citas textuales de este escenario', *citas))


def _m_escenarios():
    form = '<form class="fsim-form" id="psF3" novalidate><div class="fsim-campos">%s%s</div>%s</form>' % (
        selector('ps3e', '¿Qué pasó?', [(x[0], x[1]) for x in ESCENARIOS]),
        campo('ps3v', 'Valor del acto u operación (opcional)', 'Solo cuenta donde la ley mide la multa también contra el valor de la operación.'),
        botones(verbo='Ver el escenario'))
    comun = ('<h3 class="fsim-h3">Lo que la ley dice de todas las multas</h3><ul class="fis-lista">'
             '<li>%s (%s).</li><li>%s (%s).</li><li>%s (%s): hasta en un <b>%s</b> por ciento.</li><li>%s (%s).</li><li>%s (%s).</li></ul>'
             % (e(D('abstencion')['concepto']), liga('abstencion'), e(D('credito-fiscal')['concepto']), liga('credito-fiscal'),
                e(D('reduccion')['concepto']), liga('reduccion'), N('reduccion', 'pct'), e(D('criterios')['concepto']), liga('criterios'),
                e(D('suspension')['concepto']), liga('suspension')))
    pts = [puente(q, k) for k, q in PUENTE_ESC.items()] + [puente(PUENTE_ESC_OTRO)]
    return (form + '<p class="fsim-guia"><b>Es el rango de la ley, no un pronóstico</b>: la multa de cada caso la fija la autoridad.</p>' +
            '<div class="fsim-res" id="psR3" aria-live="polite"></div>' + fs.puentes('psP3', pts) +
            '<div id="psEscenarios">%s</div>' % ''.join(_escenario(*x) for x in ESCENARIOS) + reglas(comun,
            tabla('Las multas del artículo 54, con la UMA de la base', ['Multa', 'Aplica a las fracciones del artículo 53', 'Veces la UMA diaria %s' % OFI, 'En pesos %s' % AUD],
                  [[liga(i), ', '.join(D(i)['fracciones_53']), '%s a %s' % (N(i, 'veces_min'), N(i, 'veces_max')), '%s a %s' % (PX(i, 'veces_min'), PX(i, 'veces_max'))]
                   for _k, i in MULTAS]),
            ''.join(textual(i) for i in ('abstencion', 'reduccion', 'credito-fiscal', 'criterios', 'suspension'))))


# ---- Módulo 4: la lista de blindaje y el calendario
def _punto(i, titulo, cuerpo, ids):
    return ('<li class="fsim-punto"><label class="fsim-casilla"><input type="checkbox" data-ps-punto="%s"><span><b>%s</b></span></label>'
            '<details class="fsim-punto-d"><summary>Detalle y fundamento</summary><div class="fsim-punto-c"><p>%s</p><p class="pa-chico">%s</p></div></details></li>') % (i, titulo, cuerpo, ' · '.join(liga(x) for x in ids))


def _m_blindaje():
    cap = 'del %s al %s' % (al.fecha(_n('capacitacion', 'desde')), al.fecha(_n('capacitacion', 'hasta')))
    aud = 'del %s al %s' % (al.fecha(_n('auditoria', 'desde')), al.fecha(_n('auditoria', 'hasta')))
    puntos = [
        _punto('actividad', 'Ya sé si lo que hago es Actividad Vulnerable y desde qué monto',
               'Hazlo con el primer módulo: tu monto contra los umbrales de tu fracción. En arrendamiento la medida es la renta de cada mes.', ['renta-identificacion', 'inmueble-aviso']),
        _punto('padron', 'Estoy dado de alta en el padrón, con el formato vigente',
               'El nuevo formato de alta y registro aplica desde el <b>%s</b>.' % F('formato-alta'), ['ob-padron', 'formato-alta']),
        _punto('responsable', 'Está claro quién responde del cumplimiento',
               'Las personas morales designan a su Representante ante la Secretaría; las personas físicas cumplen personal y directamente.', ['ob-representante', 'ob-persona-fisica']),
        _punto('expediente', 'Tengo el expediente de cada cliente y sé quién es su Beneficiario Controlador',
               'Las nuevas reglas de identificación aplican a las operaciones desde el <b>%s</b>. Revisa a cada contraparte en el '
               '<a href="%s">padrón de contrapartes</a>.' % (F('capitulos-cliente'), PADRON), ['ob-identificar', 'ob-beneficiario-moral', 'capitulos-cliente']),
        _punto('riesgos', 'Tengo mi evaluación con enfoque basado en riesgos',
               'Debe estar a disposición de la autoridad, previo requerimiento, desde el <b>%s</b>.' % F('evaluacion-riesgo'), ['ob-riesgos', 'evaluacion-riesgo']),
        _punto('manual', 'Tengo mi Manual de Políticas Internas',
               'Con su metodología de riesgo, desde el <b>%s</b>.' % F('manual'), ['ob-manual', 'manual']),
        _punto('capacitacion', 'Tengo mi programa de capacitación del año',
               'El primer periodo anual va <b>%s</b>.' % cap, ['ob-capacitacion', 'capacitacion']),
        _punto('avisos', 'Sé cuándo y cómo presento mis Avisos',
               'A más tardar el día <b>%s</b> del mes siguiente a la operación; ante una sospecha, dentro de las <b>%s</b> horas. Los nuevos formatos entran en vigor el <b>%s</b>.'
               % (N('ob-plazo-aviso', 'dia_mes'), N('ob-aviso-sospecha', 'horas'), F('formatos-avisos')), ['ob-plazo-aviso', 'ob-aviso-sospecha', 'formatos-avisos']),
        _punto('automatizados', 'Tengo mis mecanismos automatizados de monitoreo y acumulación',
               'A más tardar el <b>%s</b>, con las operaciones realizadas desde esa fecha.' % F('automatizados'), ['ob-automatizados', 'automatizados']),
        _punto('conservacion', 'Conservo la documentación de cada operación',
               'Por al menos <b>%s</b> años desde la operación. Calcula tus fechas en <a href="%s">¿Hasta cuándo guardas tus papeles?</a>'
               % (N('ob-conservar', 'anios'), CONSERVA), ['ob-conservar']),
        _punto('auditoria', 'Tengo prevista mi revisión de auditoría',
               'El primer periodo de revisión va <b>%s</b>.' % aud, ['ob-auditoria', 'auditoria']),
        _punto('efectivo', 'No acepto efectivo por encima del límite en operaciones de inmuebles',
               'Desde %s veces el valor diario de la UMA (%s) está prohibido pagar o aceptar el pago en efectivo.' % (V('efectivo-inmuebles'), P('efectivo-inmuebles')), ['efectivo-inmuebles']),
    ]
    filas = []
    for d in sorted(al._base()['doc']['calendario'], key=lambda d: d['valor'].get('fecha') or d['valor']['desde']):
        v = d['valor']
        cuando = al.fecha(v['fecha']) if 'fecha' in v else 'Del %s al %s' % (al.fecha(v['desde']), al.fecha(v['hasta']))
        filas.append([cuando, e(d['concepto']) + ' ' + al.chip(d['id']), liga(d['id'])])
    import fiscal_temas as ft
    uma27 = ft.D('uma-2027')
    pendientes = pend('otras-fracciones') + pend('reglas-detalle') + (
        '<li><b>%s</b> %s. %s Quién lo debe: %s. Con ella cambian todos los pesos de este simulador.</li>'
        % (e(uma27['concepto']), ft.chip('uma-2027'), e(uma27['motivo']), e(uma27['quien'])))
    return ('<p>Marca lo que ya tienes resuelto. La lista se guarda solo en este navegador, sin montos ni datos tuyos ni de tus clientes.</p>'
            '<p class="fsim-avance" id="psAvance" aria-live="polite"></p><ul class="fsim-lista">%s</ul>'
            '<p class="fsim-botones"><button type="button" class="fsim-sec" id="psBorra">Borrar mi lista de este navegador</button></p>'
            '<h3 class="fsim-h3">Calendario antilavado 2026–2028</h3><p class="fsim-prox" id="psProx" aria-live="polite"></p>%s%s%s') % (
        ''.join(puntos),
        fs.mas('Ver el calendario antilavado completo', tabla('Las fechas del Acuerdo y de las Resoluciones de formatos, cada una con su transitorio', ['Fecha', 'Qué pasa', 'Fundamento'], filas)),
        fs.mas('Lo que falta (pendiente)', '<p>Cada renglón dice quién lo debe y por qué.</p><ul class="pa-lista">%s</ul>' % pendientes),
        fs.puentes('psP4', [puente(PUENTE_BLINDAJE)], True))


def pagina():
    secc = [
        {'id': 'umbrales', 'pestana': (ico('lupa'), 'Simulador de umbrales', '¿Caigo en Actividad Vulnerable? Identificación y Aviso'),
         'titulo': 'Simulador de umbrales: ¿caigo en Actividad Vulnerable?',
         'texto': 'Tu monto contra los umbrales de tu fracción del artículo 17, en veces la UMA y en pesos.', 'tarjetas': [], 'bloque': _m_umbrales()},
        {'id': 'organigrama', 'pestana': (ico('personas'), 'Proyector de organigrama', 'Tu estructura de cumplimiento, bloque por bloque'),
         'titulo': 'Proyector de organigrama y estructura de cumplimiento',
         'texto': 'Quién responde, qué documentos necesitas y desde cuándo, según tu perfil.', 'tarjetas': [], 'bloque': _m_organigrama()},
        {'id': 'escenarios', 'pestana': (ico('info'), '¿Qué puede pasar si…?', 'Infracciones, rangos de multa y su artículo'),
         'titulo': 'Escenarios y riesgos: ¿qué puede pasar si…?',
         'texto': 'La infracción, el rango de la multa que fija la ley y lo que la reduce.', 'tarjetas': [], 'bloque': _m_escenarios()},
        {'id': 'blindaje', 'pestana': (ico('escudo'), 'Blindaje 2026–2028', 'Tu lista y el calendario del DOF'),
         'titulo': 'Lista de blindaje antilavado y calendario 2026–2028',
         'texto': 'Lo que conviene tener en orden, con su artículo, y las fechas oficiales.', 'tarjetas': [], 'bloque': _m_blindaje()},
    ]
    cero = ('Todo se calcula en tu navegador: no pedimos tu Contraseña del SAT ni tu e.firma, '
            'y tus montos y los datos de tus clientes no se envían ni se guardan.')
    # Ronda 94: la descripción completa sigue en los datos estructurados y, plegada, al pie; arriba va una sola frase.
    entrada = 'Calcula si tu operación es Actividad Vulnerable, qué estructura te pide la ley y el rango de cada multa, con su artículo.'
    descripcion = ('Si rentas, vendes, construyes o intermedias inmuebles, o haces otra Actividad Vulnerable: desde qué monto aplica la ley antilavado, '
               'qué estructura de cumplimiento te pide, qué puede pasar si omites algo y qué fechas vienen. '
               'Cada umbral, plazo y multa sale de la base, con su artículo y su cita; lo que falta va como pendiente.')
    return {
        'archivo': ARCHIVO, 'menu': TITULO, 'menu_archivo': 'aprende.html', 'padre': ('aprende.html', 'Aprende'), 'padre2': ('aprende-auditoria.html', 'Metodología de auditoría'),
        'icono': '', 'sin_icono_lema': True, 'titulo': TITULO + ' · Cero Contraseña', 'lema': '', 'body_clase': 'sim-pag', 'auditor_pie': True,
        'estilos': ['asistente.css', 'fiscal-simulador.css', 'pld-simulador.css'], 'scripts': ['pld-simulador.js'], 'pestanas': True, 'primera': True,
        'pista': 'Elige un módulo.',
        'entrada': entrada,
        'cab_bloque': jsonld(secc, descripcion) + fs.linea_aviso() + '<script type="application/json" id="psDatos">%s</script>' % json.dumps(datos(), ensure_ascii=False).replace('</', '<\\/'),
        'pie_extra': (oficial_auditada() + fs.mas('Qué hace este simulador y de dónde salen sus cifras', '<p>%s</p><p><b>Cero Contraseña.</b> %s</p>' % (descripcion, cero)) +
                      '<p class="fsim-pie"><a class="fsim-sec" href="%s">Leer el cotejo en el Noticiero</a> <!--auditor-pie--></p>' % NOTA),
        'secciones': secc}


# ---------------------------------------------------------------- el chat (D.pld)
def _fu(i):
    """Las fuentes de un dato, en el formato del chat."""
    b = al._base()
    out = []
    for c in D(i)['citas']:
        f = b['F'][c['fuente']]
        out.append({'que': D(i)['concepto'], 'e': 'oficial', 'fu': {'tx': '%s, %s (%s)' % (f['nombre'], c['articulo'], f['publicacion']), 'url': f['url']}})
    return out


def _tema(tit, ancla, rx, parrafos, ids, ci, sug, citas=()):
    h = ''.join('<p>%s</p>' % p for p in parrafos) + ''.join(textual(c) for c in citas)
    h += '<p class="pa-chico">%s</p>' % NO_ASESORIA
    return {'tit': tit, 'rx': rx, 'h': h, 'fu': [x for i in ids for x in _fu(i)], 'ci': ci, 'ir': [ARCHIVO + '#' + ancla, TITULO], 'sug': sug}


# ---------------------------------------------------------------- el mapa completo del artículo 17 (Ronda 97)
# Cada fracción con su nombre en corto (nuestro) y los datos de la base de donde sale lo que se dice de ella: (fracción, nombre,
# umbral de identificación o None, umbral de Aviso o None, la regla que la describe cuando no fija monto, lo que se agrega). Ningún
# número se escribe aquí: las veces y los pesos se piden con V() y P().
MAPA_17 = [
    ('I', 'Juegos con apuesta, concursos y sorteos', 'juegos-identificacion', 'juegos-aviso', None, ''),
    ('II', 'Tarjetas de servicios, de crédito y prepagadas, vales y monederos (emitidos por quien no es Entidad Financiera)', 'tarjetas-credito-identificacion', 'tarjetas-credito-aviso', 'tarjetas-actividad',
     'Eso es para las tarjetas de servicios o de crédito, por el gasto mensual acumulado. Las prepagadas (desde <b>{V:tarjetas-prepago-identificacion} veces</b>) y los instrumentos de valor monetario (desde <b>{V:monederos-identificacion} veces</b>) se miden por operación, '
     'y ese mismo monto es el de su Aviso ({P:tarjetas-prepago-aviso}).'),
    ('III', 'Cheques de viajero (emitidos por quien no es Entidad Financiera)', None, 'cheques-aviso', 'cheques-actividad', ''),
    ('IV', 'Préstamos, créditos y mutuo (ofrecidos por quien no es Entidad Financiera)', None, 'prestamos-aviso', 'prestamos-actividad', ''),
    ('V', 'Construcción, desarrollo e intermediación en la compraventa de inmuebles', None, 'inmueble-aviso', None, ''),
    ('V Bis', 'Recibir recursos para un desarrollo inmobiliario que se venderá o rentará', None, 'desarrollo-aviso', None, ''),
    ('VI', 'Metales y piedras preciosas, joyas y relojes', 'joyas-identificacion', 'joyas-aviso', None, ''),
    ('VII', 'Subasta y venta de obras de arte', 'arte-identificacion', 'arte-aviso', None, ''),
    ('VIII', 'Vehículos nuevos o usados: aéreos, marítimos o terrestres', 'vehiculos-identificacion', 'vehiculos-aviso', None, ''),
    ('IX', 'Blindaje de vehículos terrestres y de inmuebles', 'blindaje-identificacion', 'blindaje-aviso', None, ''),
    ('X', 'Traslado o custodia de dinero o valores', None, 'traslado-aviso', 'traslado-actividad', 'Si el monto no se puede determinar, hay Aviso en todos los casos.'),
    ('XI', 'Servicios profesionales independientes (contadores, abogados y otros) que preparan o hacen operaciones a nombre de su cliente', None, None, 'profesionales-actividad',
     'La ley no fija monto: cuentan la compraventa de inmuebles, el manejo de recursos, valores o cuentas del cliente y la constitución, operación o administración de sociedades y fideicomisos. '
     'Hay Aviso cuando el profesionista hace, a nombre de su cliente, una operación financiera relacionada con ellas, con respeto al secreto profesional.'),
    ('XII', 'Fe pública: notarios, corredores públicos y servidores públicos que dan fe', None, None, 'fedatarios-actividad',
     'Ante notario, la transmisión o constitución de derechos reales sobre inmuebles da Aviso desde <b>{V:notarios-inmuebles-aviso} veces</b> ({P:notarios-inmuebles-aviso}) y los fideicomisos traslativos de dominio o de garantía, '
     'desde <b>{V:notarios-fideicomisos-aviso} veces</b> ({P:notarios-fideicomisos-aviso}); los poderes irrevocables para actos de administración o dominio y la constitución de personas morales, sus cambios de capital y la compraventa de '
     'sus acciones son <b>siempre</b> objeto de Aviso. Ante corredor público, los avalúos de bienes desde <b>{V:corredores-avaluos} veces</b> ({P:corredores-avaluos}).'),
    ('XIII', 'Donativos que reciben asociaciones y sociedades sin fines de lucro', 'donativos-identificacion', 'donativos-aviso', None, ''),
    ('XIV', 'Comercio exterior: agentes y agencias aduanales, y quien despacha sin ellos, ciertas mercancías', None, None, 'aduanal-actividad',
     'Hay Aviso en todos los casos. Vehículos, máquinas de juegos y sorteos, equipo para elaborar tarjetas de pago y materiales de resistencia balística: cualquiera que sea su valor. '
     'Joyas, relojes, piedras y metales preciosos: desde <b>{V:aduanal-joyas} veces</b> ({P:aduanal-joyas}) de valor individual; obras de arte: desde <b>{V:aduanal-arte} veces</b> ({P:aduanal-arte}).'),
    ('XV', 'Arrendamiento de inmuebles (la medida es la renta de un mes)', 'renta-identificacion', 'renta-aviso', None, ''),
    ('XVI', 'Intercambio de activos virtuales en plataformas (por quien no es Entidad Financiera)', None, 'virtuales-aviso', 'virtuales-actividad',
     'También hay Aviso cuando la contraprestación que cobra la plataforma es de <b>{V:virtuales-contraprestacion} veces</b> ({P:virtuales-contraprestacion}) o más.'),
]


def _llena(tx):
    """Pone en un texto del mapa las veces y los pesos de la base: {V:id} y {P:id}."""
    return re.sub(r'\{([VP]):([a-z0-9-]+)\}', lambda m: (V if m.group(1) == 'V' else P)(m.group(2)), tx)


def mapa17():
    """El artículo 17 completo, fracción por fracción: [(fracción, nombre, lo que se dice, ids de la base)]. Se detiene si una fracción del mapa no
    tiene dato en la base o si un dato del artículo 17 de la base no está en el mapa."""
    out, usados = [], set()
    for fr, nom, ident, aviso, regla, mas in MAPA_17:
        ids = [x for x in (ident, aviso, regla) if x] + re.findall(r'\{[VP]:([a-z0-9-]+)\}', mas)
        ids = [x for n, x in enumerate(ids) if x not in ids[:n]]
        for i in ids:
            if D(i).get('fraccion') != fr:
                raise SystemExit('pld_simulador: el dato %s no es de la fracción %s del artículo 17' % (i, fr))
        partes = []
        if ident:
            partes.append('se identifica al cliente desde <b>%s veces</b> la UMA diaria (%s)' % (V(ident), P(ident)))
        elif aviso:
            partes.append('la ley no fija monto para identificar (la actividad ya lo es)')
        if aviso:
            partes.append('hay Aviso desde <b>%s veces</b> (%s)' % (V(aviso), P(aviso)))
        tx = ('; '.join(partes) + '. ' if partes else '') + _llena(mas)
        out.append((fr, nom, tx[0].upper() + tx[1:], ids))
        usados.update(ids)
    for g in ('umbrales', 'reglas'):
        for d in al._base()['doc'][g]:
            if d.get('fraccion') and d['id'] not in usados:
                raise SystemExit('pld_simulador: el dato %s (fracción %s) no está en MAPA_17' % (d['id'], d['fraccion']))
    return out


def _sectores(ci, sug):
    """El tema «sectores» del chat: el mapa completo de las Actividades Vulnerables, con el umbral de cada fracción."""
    m = mapa17()
    b = al._base()['F']['LFPIORPI']
    h = ('<p><b>La ley antilavado no habla de «sectores vulnerables»: enlista %s Actividades Vulnerables</b> (%s). Quien hace una de ellas identifica a su cliente y, '
         'desde cierto monto, presenta Aviso ante la Secretaría de Hacienda. Los montos están en <b>veces el valor diario de la UMA</b> (%s); los pesos son nuestra cuenta con la UMA vigente.</p>'
         % (al.n_(len(m)), liga('art17-definicion'), al.UMA()))
    h += '<div class="pd-tiempo"><p><b>El artículo 17, fracción por fracción</b></p><ul class="pa-lista pld-mapa">%s</ul></div>' % ''.join(
        '<li><b>Fracción %s · %s.</b> %s</li>' % (fr, e(nom), tx) for fr, nom, tx, _ in m)
    h += ('<div class="pd-tiempo"><p><b>Tres reglas que valen para todas</b></p><ul class="pa-lista">'
          '<li>Quien actúa por medio de un fideicomiso u otra figura jurídica también realiza la Actividad Vulnerable (%s).</li>'
          '<li>Por debajo de los montos no hay obligación; pero si en %s meses la suma de tus operaciones supera el monto de Aviso, «podrá ser considerada» como operación sujeta a Aviso (%s). Lo decimos con las palabras de la ley, sin interpretarlas.</li>'
          '<li>Que una actividad sea «vulnerable» no quiere decir que sea ilegal ni sospechosa: quiere decir que la ley le pide identificar a sus clientes y avisar.</li></ul></div>'
          % (liga('figuras-juridicas'), N('acumulacion-ley', 'meses'), liga('acumulacion-ley')))
    h += ('<p>En el <b>simulador</b> escribes tu monto y te dice si identificas, si das Aviso y cuánto te falta; hoy calcula las fracciones de inmuebles, préstamos, joyas, arte y vehículos, '
          'y las demás las lees aquí con su cita %s.</p>' % al.chip('otras-fracciones'))
    h += '<p class="pa-chico">%s</p>' % NO_ASESORIA
    fu = [{'que': 'Fracción %s: %s' % (fr, nom), 'e': 'oficial', 'fu': {'tx': '%s, art. 17, fracción %s (%s)' % (b['corto'], fr, b['publicacion']), 'url': b['url']}} for fr, nom, _, _ in m]
    fu += _fu('acumulacion-ley') + _fu('figuras-juridicas')
    return {'tit': 'Las Actividades Vulnerables de la ley antilavado (artículo 17 completo)', 'h': h, 'fu': fu, 'entera': 1,
            'rx': (r'(sectores?|giros?|negocios?|rubros?|industrias?|actividades)( son| mas)* vulnerables|(cuales|lista|listado|catalogo|mapa|todas)[a-z ]* actividades vulnerables'
                   r'|actividades vulnerables (hay|existen|que (hay|existen|marca|senala|enlista|rige)|de la ley|del articulo)'
                   r'|(a quien(es)?|que (sectores|giros|negocios|actividades|empresas)|quien(es)?) [a-z ]*(aplica|obliga|regula|rige|alcanza|vigila|supervisa|estan obligad|debe cumplir)[a-z ]* %(l)s'
                   r'|%(l)s[a-z ]* (a quien(es)? (aplica|obliga|regula|rige)|que (sectores|giros|negocios|actividades) (regula|rige|abarca|cubre|vigila))'
                   r'|articulo 17 (completo )?de la (lfpiorpi|ley antilavado)' % {'l': r'(ley )?(federal )?(de |para la )?(prevencion (e identificacion )?de(l)? )?(antilavado|lavado de dinero|lfpiorpi|operaciones con recursos de procedencia ilicita)'}),
            'ci': [ci(al.n_(len(m)), 'Actividades Vulnerables enlista el artículo 17 (contando la fracción V Bis)'), ci(P('inmueble-aviso'), 'compraventa de inmuebles: Aviso', 'derivado'),
                   ci(P('vehiculos-aviso'), 'vehículos: Aviso', 'derivado'), ci(P('renta-aviso'), 'renta mensual: Aviso', 'derivado'), ci(al.UMA(), 'valor diario de la UMA con que se hace la cuenta')],
            'ir': [ARCHIVO + '#umbrales', TITULO], 'sug': sug}


# Ronda 58: de lo particular a lo general. El Aviso tardío va antes que las multas; el efectivo, el calendario y la acumulación, antes que
# la estructura y los umbrales.
ORDEN = ['tarde', 'multas', 'efectivo', 'calendario', 'acumulacion', 'organigrama', 'sectores', 'obligaciones', 'umbrales', 'simulador']   # Ronda 97: «sectores», el artículo 17 completo


def chat():
    """D.pld del chat: nueve temas (cuatro de la Ronda 55 y cinco de la Ronda 58, para contadores e inmobiliarias) que contestan con la cifra de la base y abren su módulo del simulador. Las expresiones van
    sin acentos (el chat las prueba sobre la pregunta en plano) y sin lookbehind. Lo que es de la nota del Noticiero (la reforma,
    desde qué renta aplica) sigue yendo a la nota: aquí solo entra quien pide el umbral, la multa, la estructura o el simulador."""
    ci = lambda v, etq, est='oficial': {'v': v, 'etq': etq, 'e': est}
    sug = ['¿Qué multa hay por no presentar un aviso antilavado?', 'organigrama de cumplimiento antilavado', 'reforma antilavado inmobiliarias']
    ley = r'(antilavado|lavado de dinero|lfpiorpi|actividad(es)? vulnerables?|\bpld\b)'
    # Ronda 58: quien pregunta desde su oficio (inmobiliaria, desarrolladora, corredor, arrendador) o por la operación.
    inm = r'(inmobiliari[oa]s?|desarrollador(a|as|es)?|corredor(a|as|es)? inmobiliari|arrendador(a|as|es)?|compraventa|venta de (un |una |mi |su )?(inmueble|casa|terreno|departamento|local))'
    tarde = r'(tarde|tardi[oa]|extemporane[oa]|fuera de (tiempo|plazo)|con retraso|atrasad[oa])'
    cap = 'del %s al %s' % (al.fecha(_n('capacitacion', 'desde')), al.fecha(_n('capacitacion', 'hasta')))
    aud = 'del %s al %s' % (al.fecha(_n('auditoria', 'desde')), al.fecha(_n('auditoria', 'hasta')))
    rango = lambda i: '%s a %s' % (PX(i, 'veces_min'), PX(i, 'veces_max'))
    t = {
        'umbrales': _tema('Los umbrales de la ley antilavado', 'umbrales',
                          r'umbral(es)? (de |del |de la |para )?(la )?(ley )?%s|caigo en (una )?actividad vulnerable|soy (una )?actividad vulnerable|\brent[oa]\b.*actividad vulnerable|actividad vulnerable.*\brent[oa]\b'
                          r'|(compraventa|compra|venta|desarroll|constru|intermedi)[a-z ]*.*(actividad vulnerable|aviso (antilavado|de la lfpiorpi|a la uif))'
                          r'|(dar|doy|presentar|presento|presenta) (el |un )?aviso[a-z ]*.*(arrendamiento|arrend[oa]|\brentas?\b|compraventa|inmueble)|aviso (por|de|del) arrendamiento|cuantas? (veces la )?uma[a-z ]*.*(aviso|%s)' % (ley, ley),
                          ['La ley fija los umbrales en <b>veces el valor diario de la UMA</b> (%s). Rentar un inmueble es Actividad Vulnerable cuando la renta de <b>un mes</b> es superior a '
                           '<b>%s veces</b> (%s) y se presenta Aviso desde <b>%s veces</b> (%s). En la construcción, el desarrollo y la intermediación en la compraventa de inmuebles, '
                           'el Aviso va desde <b>%s veces</b> (%s) por acto u operación.'
                           % (al.UMA(), V('renta-identificacion'), P('renta-identificacion'), V('renta-aviso'), P('renta-aviso'), V('inmueble-aviso'), P('inmueble-aviso')),
                           'La renta no se multiplica por los meses del año: la medida es mensual. En el <b>simulador</b> escribes tu monto y te dice si identificas, si das Aviso y cuánto te falta.'],
                          ['renta-identificacion', 'renta-aviso', 'inmueble-aviso'],
                          [ci(P('renta-identificacion'), 'renta mensual: desde aquí se identifica', 'derivado'), ci(P('renta-aviso'), 'renta mensual: desde aquí hay Aviso', 'derivado'),
                           ci(P('inmueble-aviso'), 'compraventa de inmuebles: Aviso', 'derivado'), ci(al.UMA(), 'valor diario de la UMA con que se hace la cuenta')], sug,
                          ['renta-identificacion', 'renta-aviso', 'inmueble-aviso']),
        'tarde': _tema('Presentar un Aviso antilavado fuera de tiempo', 'escenarios',
                       r'%s[a-z ]*.*aviso.*%s|aviso.*%s.*%s|aviso.*%s[a-z ]*.*%s|aviso (tardio|extemporaneo)' % (tarde, ley, ley, tarde, tarde, ley),
                       ['Presentar un Aviso fuera de tiempo se multa con <b>%s a %s veces</b> el valor diario de la UMA (de %s a %s), si lo presentas a más tardar dentro de los <b>%s días</b> '
                        'siguientes a su fecha.' % (N('multa-i', 'veces_min'), N('multa-i', 'veces_max'), PX('multa-i', 'veces_min'), PX('multa-i', 'veces_max'), N('inf-aviso-tarde', 'dias')),
                        'Si te pasas de ese plazo, la ley remite, al pie de la letra, a «la sanción prevista para el caso de omisión en el artículo 54, fracción II»: de <b>%s a %s veces</b> (de %s a %s). '
                        'Pero la fracción que el propio artículo 54 asigna a omitir un Aviso es la III: de <b>%s a %s veces</b> (de %s a %s). <b>Te enseñamos las dos lecturas, tal como están escritas; no elegimos por ti.</b>'
                        % (N('multa-ii', 'veces_min'), N('multa-ii', 'veces_max'), PX('multa-ii', 'veces_min'), PX('multa-ii', 'veces_max'),
                           N('multa-iii', 'veces_min'), N('multa-iii', 'veces_max'), PX('multa-iii', 'veces_min'), PX('multa-iii', 'veces_max')),
                        'Es el rango de la ley, <b>no un pronóstico</b>: la multa la fija la autoridad, y la ley prevé no sancionar, por única ocasión, a quien se regulariza por su cuenta. '
                        'El <b>simulador</b> trae este escenario con sus citas.'],
                       ['inf-aviso-tarde', 'multa-i', 'multa-ii', 'multa-iii', 'abstencion'],
                       [ci(rango('multa-i'), 'Aviso tarde, dentro del plazo', 'derivado'), ci(N('inf-aviso-tarde', 'dias') + ' días', 'el plazo para que valga esa multa'),
                        ci(rango('multa-ii'), 'pasado el plazo: lectura de la fracción II', 'derivado'), ci(rango('multa-iii'), 'pasado el plazo: lectura de la fracción III', 'derivado')],
                       ['¿Qué multa hay por no presentar un aviso antilavado?', 'calendario antilavado', 'organigrama de cumplimiento antilavado'], ['inf-aviso-tarde']),
        'efectivo': _tema('El límite del efectivo en operaciones de inmuebles', 'escenarios',
                          r'efectivo.{0,60}(compraventa|venta|vend[eio]|compra|compr[oae]|inmueble|inmobiliari)|(compraventa|venta|vend[eio]|compra|compr[oae]|inmueble|inmobiliari).{0,60}efectivo|efectivo[a-z ]*.*%s|%s[a-z ]*.*efectivo' % (ley, ley),
                          ['En las operaciones de inmuebles está <b>prohibido pagar o aceptar el pago en efectivo</b> desde <b>%s veces</b> el valor diario de la UMA (%s).'
                           % (V('efectivo-inmuebles'), P('efectivo-inmuebles')),
                           'Participar en una operación en efectivo que la ley prohíbe se multa con <b>%s a %s veces</b> (de %s a %s), o del %s al %s por ciento del valor de la operación, la que resulte mayor. '
                           'Es el rango de la ley, <b>no un pronóstico</b>: la multa la fija la autoridad.'
                           % (N('multa-iii', 'veces_min'), N('multa-iii', 'veces_max'), PX('multa-iii', 'veces_min'), PX('multa-iii', 'veces_max'), N('multa-iii', 'pct_min'), N('multa-iii', 'pct_max')),
                           'Los pesos son veces × la UMA diaria (%s): cambian cuando entra la UMA nueva. El <b>simulador</b> trae el escenario con sus citas.' % al.UMA()],
                          ['efectivo-inmuebles', 'inf-efectivo', 'multa-iii'],
                          [ci(P('efectivo-inmuebles'), 'desde aquí no se paga ni se acepta efectivo por un inmueble', 'derivado'), ci(V('efectivo-inmuebles') + ' veces', 'el límite, en veces la UMA diaria'),
                           ci(rango('multa-iii'), 'multa por participar en una operación en efectivo prohibida', 'derivado')],
                          ['umbrales antilavado inmobiliarias', '¿Qué multa hay por no presentar un aviso antilavado?', 'calendario antilavado'], ['efectivo-inmuebles']),
        'calendario': _tema('El calendario antilavado del DOF', 'blindaje',
                            r'(calendario|fechas?|plazos?|cuando (entra|entran|inicia|empieza|vence))[a-z0-9 ]*.*%s|%s[a-z0-9 ]*.*(calendario|fechas? clave|cuando (entra|entran|empieza))' % (ley, ley),
                            ['El Acuerdo que modifica las Reglas de la ley antilavado entró en vigor el <b>%s</b>. Sus obligaciones nuevas llegan por fechas, cada una con su transitorio:' % F('vigor'),
                             '<b>%s</b>: nuevo formato de alta y registro en el padrón. <b>%s</b>: la evaluación con enfoque basado en riesgo, el Manual de Políticas Internas y las nuevas reglas de identificación del cliente. '
                             '<b>%s</b>: los mecanismos automatizados y los nuevos formatos de Avisos e informes.' % (F('formato-alta'), F('manual'), F('automatizados')),
                             'El primer periodo anual de capacitación va <b>%s</b>, y el primer periodo de revisión de auditoría, <b>%s</b>. En el <b>simulador</b> marcas lo que ya tienes en tu lista de blindaje.' % (cap, aud)],
                            ['vigor', 'formato-alta', 'evaluacion-riesgo', 'manual', 'capitulos-cliente', 'capacitacion', 'automatizados', 'formatos-avisos', 'auditoria'],
                            [ci(F('vigor'), 'entró en vigor el Acuerdo que modifica las Reglas'), ci(F('formato-alta'), 'nuevo formato de alta en el padrón'),
                             ci(F('manual'), 'Manual, evaluación de riesgo y reglas de identificación'), ci(F('automatizados'), 'mecanismos automatizados y nuevos formatos de Avisos')],
                            ['organigrama de cumplimiento antilavado', '¿Qué obligaciones antilavado tiene una inmobiliaria?', 'umbrales antilavado inmobiliarias'], ['vigor']),
        'acumulacion': _tema('La acumulación de seis meses en la ley antilavado', 'umbrales',
                             r'acumula[a-z]*[a-z0-9 ]*.*(%s|aviso|seis meses|6 meses|umbral)|(suma|sumo|sumar|junt[oa])[a-z ]*.*(seis|6) meses.*(aviso|%s)' % (ley, ley),
                             ['Una operación por debajo del umbral no da lugar a obligación. Pero si con la misma persona sumas, en <b>%s meses</b>, más que el monto de Aviso de tu fracción, la ley dice que '
                              '<b>«podrá ser considerada»</b> como operación sujeta a Aviso. Te lo decimos con sus dos citas, la de la ley y la de las Reglas, sin interpretarlas.' % N('acumulacion-ley', 'meses'),
                              'En arrendamiento la medida sigue siendo la renta de <b>un mes</b>: el Aviso va desde %s veces la UMA diaria (%s). El <b>simulador</b> hace la suma con tus montos, en tu navegador.'
                              % (V('renta-aviso'), P('renta-aviso'))],
                             ['acumulacion-ley', 'acumulacion-reglas', 'renta-aviso'],
                             [ci(N('acumulacion-ley', 'meses') + ' meses', 'el periodo en que se suman las operaciones'), ci(P('renta-aviso'), 'renta mensual: monto de Aviso', 'derivado'),
                              ci(P('inmueble-aviso'), 'compraventa de inmuebles: monto de Aviso', 'derivado')],
                             ['umbrales antilavado inmobiliarias', 'calendario antilavado', '¿Qué multa hay por no presentar un aviso antilavado?'], ['acumulacion-ley', 'acumulacion-reglas']),
        'obligaciones': _tema('Tus obligaciones antilavado si rentas, vendes o desarrollas inmuebles', 'organigrama',
                              r'(obligaci[a-z]*|requisitos?|que (debo|tengo que|me toca|hay que) (hacer|cumplir|tener)|(debo|tengo que|hay que) identificar|identificar a (mis|los|sus) clientes?|cumplimiento)[a-z ]*.*(%s|%s)|(%s|%s)[a-z ]*.*(obligaci[a-z]*|requisitos?|(debo|tengo que) identificar|identificar a (mis|los|sus) clientes?|que (debo|tengo que|me toca) (hacer|cumplir))' % (ley, inm, ley, inm),
                              ['Si lo que haces es Actividad Vulnerable, el artículo 18 de la ley te pide: <b>identificar</b> a tu cliente y a su Beneficiario Controlador, <b>darte de alta</b> en el padrón, '
                               '<b>presentar tus Avisos</b> (a más tardar el día <b>%s</b> del mes siguiente a la operación; ante una sospecha, dentro de las <b>%s horas</b>), tener tu evaluación de riesgos, '
                               'tu Manual de Políticas Internas, capacitación anual, mecanismos automatizados y una revisión anual de auditoría, y <b>conservar</b> la documentación por al menos <b>%s años</b>.'
                               % (N('ob-plazo-aviso', 'dia_mes'), N('ob-aviso-sospecha', 'horas'), N('ob-conservar', 'anios')),
                               'Rentar un inmueble es Actividad Vulnerable desde una renta mensual superior a <b>%s veces</b> la UMA diaria (%s); en la construcción, el desarrollo y la intermediación en la '
                               'compraventa, la ley no fija un monto para identificar: la actividad ya lo es, y el Aviso va desde <b>%s veces</b> (%s).'
                               % (V('renta-identificacion'), P('renta-identificacion'), V('inmueble-aviso'), P('inmueble-aviso')),
                               'Persona física o moral lo decide tu situación, no tu oficio: las morales designan a su Representante; las físicas cumplen personal y directamente. '
                               'El <b>proyector</b> del simulador dibuja tu estructura con los documentos de cada bloque y sus fechas del DOF; el detalle de las Reglas sigue pendiente de integrar.'],
                              ['ob-identificar', 'ob-beneficiario-moral', 'ob-padron', 'ob-avisos', 'ob-plazo-aviso', 'ob-aviso-sospecha', 'ob-riesgos', 'ob-manual', 'ob-capacitacion', 'ob-automatizados',
                               'ob-auditoria', 'ob-conservar', 'ob-representante', 'ob-persona-fisica'],
                              [ci('día ' + N('ob-plazo-aviso', 'dia_mes'), 'del mes siguiente: límite para presentar el Aviso'), ci(N('ob-aviso-sospecha', 'horas') + ' horas', 'para el Aviso ante una sospecha'),
                               ci(N('ob-conservar', 'anios') + ' años', 'conservación de la documentación'), ci(P('inmueble-aviso'), 'compraventa de inmuebles: Aviso', 'derivado')],
                              ['organigrama de cumplimiento antilavado', 'calendario antilavado', '¿Puedo recibir efectivo por la venta de un inmueble?'], ['ob-identificar', 'ob-plazo-aviso']),
        'multas': _tema('Las multas de la ley antilavado', 'escenarios',
                        r'(multa|sancion|sanciones|castigo|que (me )?pasa si)[a-z ]*.*%s|(omit|no present|no di|no doy)[a-z ]*.*aviso.*%s' % (ley, ley),
                        ['Omitir un Aviso se multa con <b>%s a %s veces</b> el valor diario de la UMA (de %s a %s), o del %s al %s por ciento del valor de la operación, la que resulte mayor. '
                         'Incumplir una obligación del artículo 18 (el expediente del cliente, el padrón, la conservación) o presentar un Aviso tarde: de <b>%s a %s veces</b> (de %s a %s).'
                         % (N('multa-iii', 'veces_min'), N('multa-iii', 'veces_max'), PX('multa-iii', 'veces_min'), PX('multa-iii', 'veces_max'), N('multa-iii', 'pct_min'), N('multa-iii', 'pct_max'),
                            N('multa-i', 'veces_min'), N('multa-i', 'veces_max'), PX('multa-i', 'veces_min'), PX('multa-i', 'veces_max')),
                         'Es el rango de la ley, <b>no un pronóstico</b>: la multa de cada caso la fija la autoridad, y la ley prevé no sancionar, por única ocasión, a quien se regulariza por su cuenta. '
                         'El <b>simulador</b> tiene ocho escenarios, cada uno con su artículo.'],
                        ['multa-iii', 'multa-i', 'inf-omitir-aviso', 'abstencion'],
                        [ci('%s a %s' % (PX('multa-iii', 'veces_min'), PX('multa-iii', 'veces_max')), 'omitir un Aviso', 'derivado'),
                         ci('%s a %s' % (PX('multa-i', 'veces_min'), PX('multa-i', 'veces_max')), 'incumplir una obligación del art. 18', 'derivado')], sug, ['multa-iii', 'multa-i']),
        'organigrama': _tema('Tu estructura de cumplimiento antilavado', 'organigrama',
                             r'organigrama|estructura de cumplimiento|(representante|encargad[oa]|oficial|responsable) (de|del) cumplimiento',
                             ['La ley pide una estructura: quién responde (las personas morales designan a una persona <b>Representante Encargada del Cumplimiento</b>; las personas físicas cumplen '
                              'personal y directamente), el alta en el padrón, el expediente de cada cliente y de su Beneficiario Controlador, el Manual de Políticas Internas y la evaluación de riesgos, '
                              'la capacitación anual, los Avisos y la conservación por al menos <b>%s años</b>, con su auditoría.' % N('ob-conservar', 'anios'),
                              'El <b>proyector</b> del simulador la dibuja según tu perfil, con los documentos de cada bloque y sus fechas del DOF.'],
                             ['ob-representante', 'ob-persona-fisica', 'ob-conservar'], [ci(N('ob-conservar', 'anios') + ' años', 'conservación de la documentación')], sug,
                             ['ob-representante', 'ob-persona-fisica']),
        'simulador': _tema(TITULO, 'umbrales', r'(simulador|simula|proyector|calcula(r|dora)?|blindaje)[a-z ]*.*%s' % ley,
                           ['El <b>%s</b> tiene cuatro módulos que corren en tu navegador: tu monto contra los umbrales de la ley, tu organigrama de cumplimiento, los rangos de multa '
                            'de cada escenario y tu lista de blindaje con el calendario del DOF. No pide tu Contraseña del SAT ni guarda tus montos.' % TITULO],
                           ['renta-identificacion', 'multa-iii', 'vigor'], [ci(F('vigor'), 'entra en vigor el Acuerdo que modifica las Reglas')], sug),
    }
    t['sectores'] = _sectores(ci, ['¿Desde qué renta mensual tengo que dar aviso por arrendamiento?', '¿Qué obligaciones antilavado tiene una inmobiliaria?', '¿Qué multa hay por no presentar un aviso antilavado?'])
    assert sorted(t) == sorted(ORDEN)
    return {'t': t, 'orden': ORDEN}


# Preguntas que el chat debe contestar con cada tema, y las que siguen siendo de la nota del Noticiero (la prueba las compara en Python).
CHAT_CASOS = [('que pasa si presento tarde un aviso de la lfpiorpi', 'tarde'), ('aviso antilavado fuera de plazo', 'tarde'),
              ('puedo recibir efectivo por la venta de una casa', 'efectivo'), ('me pagan un terreno en efectivo es legal por la ley antilavado', 'efectivo'),
              ('cual es el calendario antilavado 2026 2028', 'calendario'), ('fechas de la reforma a las reglas de la lfpiorpi', 'calendario'),
              ('que es la acumulacion de seis meses en antilavado', 'acumulacion'),
              ('soy desarrollador inmobiliario que obligaciones antilavado tengo', 'obligaciones'), ('soy corredor inmobiliario tengo que identificar a mis clientes', 'obligaciones'),
              ('que obligaciones antilavado tiene una inmobiliaria', 'obligaciones'),
              ('desde que monto la compraventa de un inmueble es actividad vulnerable', 'umbrales'), ('desde que renta mensual tengo que dar aviso por arrendamiento', 'umbrales'),
              ('que estructura de cumplimiento antilavado necesita una inmobiliaria', 'organigrama'),
              ('pago en efectivo del predial de mi casa', None), ('depositos en efectivo que informa el banco al sat', None), ('cuando entra en vigor el iva del 7', None),
              ('cuales son los sectores mas vulnerables que rige la ley de prevencion de lavado de dinero', 'sectores'), ('cuales son las actividades vulnerables', 'sectores'),
              ('a quien aplica la ley antilavado', 'sectores'), ('que dice el articulo 17 de la lfpiorpi', 'sectores'), ('que requisitos debo cumplir en materia antilavado', 'obligaciones'),
              ('simulador antilavado', 'simulador'), ('que multa hay por no presentar un aviso antilavado', 'multas'), ('organigrama de cumplimiento antilavado', 'organigrama'),
              ('caigo en actividad vulnerable si rento en 15 mil pesos', 'umbrales'), ('umbrales antilavado inmobiliarias', 'umbrales'),
              ('desde que renta mensual aplica la ley antilavado a quien arrienda un inmueble', None), ('reforma antilavado inmobiliarias', None),
              ('que es una actividad vulnerable', None), ('cuanto tiempo se guarda el expediente de un cliente en una actividad vulnerable', None)]


def tema_de(plano):
    c = chat()
    for k in c['orden']:
        if re.search(c['t'][k]['rx'], plano):
            return k
    return None


def jsonld(secc, entrada):
    """Los datos estructurados de la página (SoftwareApplication), con sus propios textos: ninguna cifra."""
    ld = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': TITULO, 'inLanguage': 'es-MX',
          'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Web', 'isAccessibleForFree': True,
          'description': entrada, 'featureList': [s['titulo'] for s in secc],
          'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'MXN'},
          'publisher': {'@type': 'Organization', 'name': 'Auditavisión'}}
    return '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')


# ---------------------------------------------------------------- la prueba
PERMITIDOS = {'0', '1', '2', '100', '0.5'}   # aritmética, nunca un dato de la ley: cero, uno, dos decimales, por ciento y el medio centavo del redondeo
ANIO = re.compile(r'^(19|20)\d\d$')


def _literales_py(ruta):
    src = open(ruta, encoding='utf-8').read()
    src = src[src.index('# ' + '-' * 64 + ' las fórmulas'):src.index('# ' + '-' * 64 + ' la página')]
    return [t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.NUMBER]


def _literales_js(ruta):
    src = open(ruta, encoding='utf-8').read()
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    src = re.sub(r"'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"", "''", src)
    src = re.sub(r'//[^\n]*', ' ', src)
    return re.findall(r'(?<![A-Za-z_$\d.])\d+(?:\.\d+)?', src)


def _permitidos():
    """Los números que la página puede decir: los que entregó un lector de la base y los que la base trae en sus artículos y sus fuentes."""
    ok = set()
    for x in al.EMIT:
        ok.update(re.findall(r'\d[\d,]*(?:\.\d+)?', x))
    crudo = al._base()['doc']
    for f in crudo['fuentes'].values():
        ok.update(re.findall(r'\d[\d,]*(?:\.\d+)?', ' '.join((f['nombre'], f['publicacion'], f['corto']))))
    for g in al.GRUPOS + ('pendientes',):
        for d in crudo[g]:
            ok.update(re.findall(r'\d[\d,]*(?:\.\d+)?', d['concepto'] + ' ' + d.get('motivo', '') + ' ' + ' '.join(c['articulo'] + ' ' + c['cita'] for c in d.get('citas', []))))
    ok.update(re.findall(r'\d[\d,]*(?:\.\d+)?', al._base()['uma']['nota']))
    return ok | {x.rstrip(',') for x in ok}


def _sueltos(texto, ok):
    """Los números de un texto que no salieron de la base. Los números de paso del organigrama (1 a 7) son su orden, no un dato."""
    texto = re.sub(r'<text class="pldo-num".*?</text>|<span class="pldo-n">.*?</span>|<script.*?</script>', ' ', texto, flags=re.S)
    plano = html.unescape(re.sub(r'<[^>]+>', ' ', texto)).replace('69-B', ' ')
    malos = []
    for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', plano):
        x = m.group(0).rstrip(',')
        if x in ok or ANIO.match(x):
            continue
        malos.append(plano[max(0, m.start() - 40):m.end() + 20].strip())
    return malos


def _casos(K):
    """Casos al azar, con semilla fija, para comparar Python con el navegador."""
    rnd = random.Random(len(K['giros']))
    tope = K['multas']['iii']['max'] * K['uma']
    out = []
    for _ in range(150):
        g = rnd.choice(sorted(K['giros']))
        techo = K['giros'][g]['aviso'] * K['uma'] * 2
        out.append(['umbral', g, round(rnd.uniform(0, techo), 2), round(rnd.uniform(0, techo * 2), 2)])
        out.append(['multa', rnd.choice(sorted(K['multas'])), rnd.choice([0, round(rnd.uniform(0, tope * 2), 2)])])
    for g, G in sorted(K['giros'].items()):   # justo en cada umbral, un centavo abajo y un centavo arriba
        for veces in (G['ident'], G['aviso']):
            if veces is not None:
                p = r2(veces * K['uma'])
                out += [['umbral', g, p, p], ['umbral', g, r2(p - 0.01), p], ['umbral', g, r2(p + 0.01), r2(p + 0.01)]]
    return out


def _corre(K, caso):
    return {'umbral': umbral, 'multa': multa}[caso[0]](K, *caso[1:])


def _igual(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(_igual(a[k], b[k]) for k in a)
    if isinstance(a, bool) or a is None or isinstance(a, str):
        return a == b
    return b is not None and not isinstance(b, (bool, str)) and abs(a - b) < 0.006


def prueba():
    errores, _avisos = al.revisa()
    al.EMIT.clear()
    K = datos()
    pg = pagina()
    ok = _permitidos()
    # 1. Ningún número de la página sale de fuera de la base.
    for s in pg['secciones']:
        for x in _sueltos(s['titulo'] + ' ' + s['texto'] + ' ' + s['bloque'] + ' ' + ' '.join(s['pestana'][1:]), ok):
            errores.append('módulo %s: un número que no sale de la base: «…%s…»' % (s['id'], x))
        if 'fsim-reglas' not in s['bloque'] and s['id'] != 'blindaje':
            errores.append('módulo %s: sin su desplegable de reglas y fundamento' % s['id'])
    for x in _sueltos(pg['entrada'] + ' ' + pg['lema'] + ' ' + pg['cab_bloque'] + ' ' + pg['pie_extra'], ok):
        errores.append('entrada: un número que no sale de la base: «…%s…»' % x)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', pg['cab_bloque'], re.S).group(1))
    ld.pop('offers')   # su precio es cero: de lectura abierta
    for x in _sueltos(json.dumps(ld, ensure_ascii=False), ok):
        errores.append('datos estructurados: un número que no sale de la base: «…%s…»' % x)
    # 2. Ni este módulo ni el JavaScript escriben un número: solo aritmética.
    for ruta, lee in ((os.path.abspath(__file__), _literales_py), (JS, _literales_js)):
        for n in sorted(set(lee(ruta)) - PERMITIDOS):
            errores.append('%s: el número %s está escrito a mano; todo dato de la ley se lee de docs/pld-2027/' % (os.path.basename(ruta), n))
    todo = ''.join(s['bloque'] for s in pg['secciones'])
    # 3. Sin emojis, con los pendientes a la vista y con la advertencia de que el rango no es un pronóstico.
    if re.search('[\U0001F000-\U0001FAFF☀-➿]', todo + pg['cab_bloque'] + pg['pie_extra']):
        errores.append('la página lleva un emoji: van trazos')
    for d in al._base()['doc']['pendientes']:
        if 'data-pend="%s%s"' % (al.PRE, d['id']) not in pg['secciones'][-1]['bloque']:
            errores.append('blindaje: el pendiente %s no está en la lista de lo que falta' % d['id'])
    if 'no un pronóstico' not in pg['secciones'][2]['bloque'] or 'no elegimos por ti' not in pg['secciones'][2]['bloque']:
        errores.append('escenarios: el rango se dice como rango de la ley, y la remisión del art. 53, fracción III, tal como está escrita')
    for p in PERFILES:
        if todo.count('data-pld-perfil="%s"' % p[0]) != 1 or any(g not in K['giros'] for g in p[3]):
            errores.append('organigrama: el perfil %s va una vez y con giros que el simulador calcula' % p[0])
    for u in (PADRON, CUMPLE, CONSERVA, RIESGOS, NOTA):
        if not os.path.isfile(os.path.join(al.RAIZ, u)) and u != NOTA:
            errores.append('la página liga a %s, que no existe' % u)
        if u not in todo + pg['pie_extra']:
            errores.append('la página no liga a %s' % u)
    # 4. Los casos conocidos.
    uma = K['uma']
    for g, G in K['giros'].items():
        pa = r2(G['aviso'] * uma)
        if not umbral(K, g, pa, 0)['aviso'] or umbral(K, g, r2(pa - 0.01), 0)['aviso']:
            errores.append('giro %s: el Aviso salta justo en su umbral («igual o superior»)' % g)
        if umbral(K, g, pa, pa)['acumula'] or not umbral(K, g, 0, r2(pa + 0.01))['acumula']:
            errores.append('giro %s: la acumulación solo cuenta cuando la suma supera el monto de Aviso' % g)
        if G['ident'] is None:
            if not umbral(K, g, 0.01, 0)['identifica']:
                errores.append('giro %s: sin monto de identificación, cualquier operación identifica' % g)
            continue
        pi = r2(G['ident'] * uma)
        en = umbral(K, g, pi, 0)['identifica']
        if en == G['estricto'] or not umbral(K, g, r2(pi + 0.01), 0)['identifica'] or umbral(K, g, r2(pi - 0.01), 0)['identifica']:
            errores.append('giro %s: la identificación no salta donde dice su criterio' % g)
    renta, meses = al.CIRCULA['renta'], al.CIRCULA['meses']
    x = umbral(K, 'arrendamiento', renta, renta * K['meses'])
    if x['identifica'] or x['aviso'] or x['acumula'] or umbral(K, 'arrendamiento', renta * meses, 0)['identifica']:
        errores.append('el ejemplo que circula ya no queda por debajo de los umbrales (ni su suma del año por debajo del umbral de un mes): vuelve a cotejar')
    for k, M in K['multas'].items():
        m0 = multa(K, k, 0)
        if m0['piso'] != r2(M['min'] * uma) or m0['techo'] != r2(M['max'] * uma) or m0['pMin'] is not None:
            errores.append('multa %s: sin valor de la operación, el rango es el de las veces de la UMA' % k)
        grande = r2(M['max'] * uma * 100)
        mg = multa(K, k, grande)
        if M['pct'] and (mg['piso'] != mg['pMin'] or mg['techo'] != mg['pMax'] or abs(mg['pMax'] - grande * M['pct'][1] / 100) > 0.006):
            errores.append('multa %s: con una operación grande manda el porcentaje de su valor («la que resulte mayor»)' % k)
        if not M['pct'] and mg != m0:
            errores.append('multa %s: no se mide contra el valor de la operación' % k)
    if K['multas']['i']['max'] != K['multas']['ii']['min'] or K['multas']['ii']['max'] != K['multas']['iii']['min']:
        errores.append('multas: los tres rangos del artículo 54 son continuos')
    # 4 bis. El chat: cada pregunta de prueba cae en su tema, y lo de la nota sigue siendo de la nota; ningún número de fuera.
    for q, k in CHAT_CASOS:
        if tema_de(q) != k:
            errores.append('chat: «%s» debía ir a %s y va a %s' % (q, k, tema_de(q)))
    ok = _permitidos()
    for k, x in chat()['t'].items():
        for y in _sueltos(x['h'] + ' ' + ' '.join(c['v'] + ' ' + c['etq'] for c in x['ci']), ok):
            errores.append('chat, tema %s: un número que no sale de la base: «…%s…»' % (k, y))
    # 5. Python y el navegador dan lo mismo.
    casos = _casos(K)
    if shutil.which('node'):
        guion = ('const S=require(%s);const K=%s;const C=%s;'
                 'process.stdout.write(JSON.stringify(C.map(c=>S[c[0]].apply(null,[K].concat(c.slice(1))))));') % (json.dumps(JS), json.dumps(K), json.dumps(casos))
        r = subprocess.run(['node', '-e', guion], capture_output=True, text=True)
        if r.returncode:
            errores.append('pld-simulador.js no corre en node: %s' % r.stderr.strip()[:300])
        else:
            for c, js in zip(casos, json.loads(r.stdout)):
                py = _corre(K, c)
                if not _igual(py, js):
                    errores.append('Python y JavaScript no dan lo mismo en %s: %s contra %s' % (c, py, js))
                    break
    else:
        errores.append('falta node para comparar las fórmulas de Python con las del navegador')
    if errores:
        for x in errores:
            print('pld_simulador: ERROR:', x)
        return 1
    print('pld_simulador: %d módulos, %d giros, %d perfiles y %d escenarios; ningún número fuera de la base; saltos de umbral, rangos de multa y %d casos iguales en Python y en JavaScript'
          % (len(pg['secciones']), len(GIROS), len(PERFILES), len(ESCENARIOS), len(casos)))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
