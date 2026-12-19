#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El buscador de artículos y las respuestas de cumplimiento del chat (Ronda 97, 13-12-2026, encargo del autor).

Qué hace: arma D.fun del chat, con dos cosas.

1. El índice de fundamentos (`indice()`): cada artículo de una ley que la plataforma ya tiene cotejado con su cita textual, tal
   como está en su base: la fiscal (docs/fiscal-2027/), la antilavado (docs/pld-2027/), el calendario de conservación
   (insp_conservacion.REGLAS), el autodiagnóstico de cumplimiento (insp_cumplimiento.PREGUNTAS) y la definición del fraude
   (art. 386 del Código Penal Federal, fraude.cpf()). El chat lo usa para contestar «¿qué dice el artículo 18 de la LFPIORPI?»
   o «¿qué artículo fundamenta…?» con la ley, el artículo, la cita y la herramienta que le toca (artResp() de asistente-charla.js).
2. Dos temas en lenguaje llano: qué es el compliance y por qué conviene, y los requisitos fiscales de un negocio, cada uno con su
   artículo y su fracción.

Ninguna cita, artículo ni cifra se escribe aquí: todo se lee de esas bases, que ya validan sus citas contra el documento guardado
con su huella. Este módulo solo ordena. No es asesoría legal, y lo dice.

    python3 herramientas/fundamentos.py --prueba   # corre en revision.py
"""
import html
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import antilavado as al   # noqa: E402
import fiscal_2027 as fb   # noqa: E402

RAIZ = fb.RAIZ
e = html.escape
SIM_PLD = ('pld-simulador-antilavado.html', 'Simulador y Proyector de Cumplimiento Antilavado')
SIM_FIS = ('fiscal-simulador-2027.html', 'Simulador y Blindaje Fiscal 2027')
REFORMA = ('fiscal-reforma-2027.html', 'Reforma fiscal 2026 → 2027 y calendario fiscal')
CONSERVA = ('herramienta-inspector-conservacion.html', '¿Hasta cuándo guardas tus papeles?')
CUMPLE = ('herramienta-inspector-cumplimiento.html', '¿Cumples con tus papeles?')
RIESGOS = ('herramienta-inspector-riesgos.html', 'Tu matriz de riesgos documentales')
PADRON = ('herramienta-inspector-padron.html', 'Revisa a tu contraparte')
EFOS = ('herramienta-inspector-efos.html', 'Lista negra del SAT')
FRAUDE = ('aprende-fraude-en-numeros.html', 'El fraude en números')
PAGINAS = (SIM_PLD, SIM_FIS, REFORMA, CONSERVA, CUMPLE, RIESGOS, PADRON, EFOS, FRAUDE)   # la del riesgo penal la revisa penal_riesgo.py
# A qué módulo del simulador antilavado lleva cada grupo de su base.
ANCLA_PLD = {'umbrales': '#umbrales', 'reglas': '#umbrales', 'obligaciones': '#organigrama', 'sanciones': '#escenarios', 'calendario': '#blindaje'}
NO_ASESORIA = 'Esto es orientación con las leyes vigentes y sus citas, no asesoría legal ni fiscal: tu caso lo decide tu situación, y conviene revisarlo con tu contador o tu abogado.'

# Cómo nombra la gente cada ley (en plano: minúsculas y sin acentos). Una ley que no esté aquí no entra al índice.
ALIAS = {
    'LFPIORPI': ['lfpiorpi', 'antilavado', 'lavado de dinero', 'ley antilavado', 'ley de prevencion de lavado de dinero', 'ley de lavado de dinero', 'ley contra el lavado de dinero',
                 'ley federal para la prevencion e identificacion de operaciones con recursos de procedencia ilicita'],
    'CFF': ['cff', 'codigo fiscal de la federacion', 'codigo fiscal'],
    'LISR': ['lisr', 'ley del impuesto sobre la renta', 'ley del isr', 'ley de isr'],
    'LIVA': ['liva', 'ley del impuesto al valor agregado', 'ley del iva', 'ley de iva'],
    'RLIVA': ['rliva', 'reglamento de la ley del iva', 'reglamento de la ley del impuesto al valor agregado', 'reglamento del iva'],
    'LFPCA': ['lfpca', 'ley federal de procedimiento contencioso administrativo'],
    'CCom': ['ccom', 'codigo de comercio'],
    'LSS': ['lss', 'ley del seguro social', 'ley del imss'],
    'LFT': ['lft', 'ley federal del trabajo'],
    'LFPDPPP': ['lfpdppp', 'ley federal de proteccion de datos personales en posesion de los particulares', 'ley federal de proteccion de datos personales', 'ley de proteccion de datos personales', 'ley de proteccion de datos'],
    'LGA': ['lga', 'ley general de archivos'],
    'CPF': ['cpf', 'codigo penal federal', 'codigo penal'],
    'CNPP': ['cnpp', 'codigo nacional de procedimientos penales', 'codigo de procedimientos penales'],
    'LGRA': ['lgra', 'ley general de responsabilidades administrativas', 'ley de responsabilidades administrativas', 'ley de responsabilidades'],    # Ronda 99I: la Capa 1 de leyes y reglamentos federales (capa1.py).
    'CPEUM': ['cpeum', 'constitucion politica de los estados unidos mexicanos', 'constitucion politica', 'constitucion', 'carta magna'],
    'LGEEPA': ['lgeepa', 'ley general del equilibrio ecologico y la proteccion al ambiente', 'ley general del equilibrio ecologico', 'ley del equilibrio ecologico', 'ley ambiental'],
    'RLGEEPA-EIA': ['reglamento de impacto ambiental', 'reglamento de la lgeepa en materia de evaluacion del impacto ambiental', 'reglamento de la lgeepa', 'reglamento de evaluacion del impacto ambiental', 'rlgeepa'],
    'LGDFS': ['lgdfs', 'ley general de desarrollo forestal sustentable', 'ley forestal'],
    'LGVS': ['lgvs', 'ley general de vida silvestre', 'ley de vida silvestre'],
    'LGIPE': ['lgipe', 'legipe', 'ley general de instituciones y procedimientos electorales', 'ley electoral'],
    'LGPP': ['lgpp', 'ley general de partidos politicos', 'ley de partidos politicos', 'ley de partidos'],
    'LGSMIME': ['lgsmime', 'ley general del sistema de medios de impugnacion en materia electoral', 'ley de medios de impugnacion', 'ley de medios'],
    'LINFONAVIT': ['linfonavit', 'ley del infonavit', 'ley del instituto del fondo nacional de la vivienda para los trabajadores', 'ley infonavit'],
    'LViv': ['lviv', 'ley de vivienda'],
    'LGAHOTDU': ['lgahotdu', 'ley general de asentamientos humanos ordenamiento territorial y desarrollo urbano', 'ley general de asentamientos humanos', 'ley de asentamientos humanos', 'ley de desarrollo urbano'],
    'RCFF': ['rcff', 'reglamento del codigo fiscal de la federacion', 'reglamento del codigo fiscal', 'reglamento del cff'],
    'RLISR': ['rlisr', 'reglamento de la ley del impuesto sobre la renta', 'reglamento de la ley del isr', 'reglamento del isr', 'reglamento de isr'],
    'RLFPIORPI': ['rlfpiorpi', 'reglamento de la lfpiorpi', 'reglamento de la ley antilavado', 'reglamento antilavado',
                  'reglamento de la ley federal para la prevencion e identificacion de operaciones con recursos de procedencia ilicita'],
}


def plano(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9ñ ]', ' ', ''.join(c for c in s if unicodedata.category(c) != 'Mn' or c == '̃').replace('ñ', 'ñ'))).strip()


def claves(art):
    """Los números de artículo de una referencia («Art. 17-H Bis» → ['17-h bis']; «arts. 38 y 46» → ['38', '46']), en plano."""
    t = unicodedata.normalize('NFD', art.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    m = re.match(r'\s*arts?\.\s*(.*)$', t)
    if not m:
        return []
    cab = re.split(r',|\(| fr\.| frs\.| fraccion| apartado| parrafo| primer| segundo| tercer| ultimo| tabla| texto', m.group(1))[0]
    out = []
    for x in re.split(r'\s+(?:y|a|e)\s+', cab):
        x = re.sub(r'o\.(?=-|$)', '', x.strip().rstrip('.'))
        n = re.match(r'^(\d+)(?:\s*-\s*([a-z]))?(?:\s+(bis|ter|quater|quinquies|sexies|septies))?(?:\s+(\d+))?$', x)
        if n:
            out.append(n.group(1) + ('-' + n.group(2) if n.group(2) else '') + (' ' + n.group(3) if n.group(3) else '') + (' ' + n.group(4) if n.group(4) else ''))
    return out


def _art(a):
    a = a.strip()
    return a[0].upper() + a[1:]


def _ley_fiscal():
    return json.load(open(os.path.join(RAIZ, 'docs', 'fiscal-2027', 'fuentes.json'), encoding='utf-8'))['fuentes']


def _datos_fiscales():
    """Cada dato de la base fiscal que trae citas, con el archivo de donde sale."""
    out = []

    def anda(x, arch):
        if isinstance(x, dict):
            if x.get('concepto') and isinstance(x.get('citas'), list) and x['citas']:
                out.append((arch, x))
            for v in x.values():
                anda(v, arch)
        elif isinstance(x, list):
            for v in x:
                anda(v, arch)
    for arch in ('tarifas-y-topes.json', 'reforma-2027.json', 'fiscalizacion-y-plazos.json', 'calendario-y-pendientes-2027.json'):
        anda(fb.carga(arch), arch)
    return out


def indice():
    """El índice: {'ley': {siglas: {n, pub, url, al}}, 'a': [[siglas, artículo, claves, qué es, cita, [página, nombre]]]}."""
    leyes, filas, vistos = {}, [], set()

    def ley(sig, nombre, pub, url):
        if sig in ALIAS and sig not in leyes:
            leyes[sig] = {'n': nombre, 'pub': pub, 'url': url, 'al': ALIAS[sig]}
        return sig in ALIAS

    def fila(sig, art, que, cita, pag):
        ks = claves(art)
        k = (sig, plano(art), plano(cita))
        if not ks or k in vistos:
            return
        vistos.add(k)
        filas.append([sig, _art(art), ks, que, cita, list(pag)])

    # 1. La base antilavado.
    b = al._base()
    for g in al.GRUPOS:
        for d in b['doc'][g]:
            for c in d['citas']:
                f = b['F'][c['fuente']]
                if c['fuente'] == 'LFPIORPI' and ley('LFPIORPI', f['nombre'], f['publicacion'], f['url']):
                    fila('LFPIORPI', c['articulo'], d['concepto'], c['cita'], (SIM_PLD[0] + ANCLA_PLD[g], SIM_PLD[1]))
    # 2. La base fiscal.
    F = _ley_fiscal()
    for arch, d in _datos_fiscales():
        for c in d['citas']:
            f = F.get(c['fuente'])
            if f and c.get('cita') and ley(c['fuente'], f['nombre'], f.get('publicacion', ''), f['url']):
                fila(c['fuente'], c['articulo'], d['concepto'], c['cita'], SIM_FIS if arch == 'tarifas-y-topes.json' else REFORMA)
    # 3. El calendario de conservación y el autodiagnóstico de cumplimiento.
    import insp_conservacion as ic
    import insp_cumplimiento as cu
    for mod, lista, pag, que in ((ic, ic.REGLAS, CONSERVA, lambda r: '%s Plazo: %s.' % (r['doc'], r['plazo'])), (cu, cu.PREGUNTAS, CUMPLE, lambda r: r['q'])):
        for r_ in lista:
            L = mod.LEYES[r_['ley']]
            if ley(L[1], re.sub(r'\s*\(DOF [^)]*\)', '', L[0]), 'texto vigente, ' + L[2], L[3]):
                fila(L[1], r_['art'], que(r_), r_['cita'], pag)
    # 4. La definición del fraude.
    import fraude
    cp = fraude.cpf()
    if ley('CPF', cp['ley'], 'última reforma DOF ' + cp['reforma'], cp['url']):
        fila('CPF', 'Art. ' + cp['articulo'], 'Qué es el delito de fraude (el tipo penal federal; cada estado tiene además su propio código)', cp['cita'], FRAUDE)
    # 5. El riesgo penal económico (Ronda 98B): la empresa como responsable penal, el lavado, los delitos fiscales y la corrupción.
    import penal_riesgo as pr
    fu_p, filas_p = pr.filas_indice()
    for sig, nombre, pub, url in fu_p:
        ley(sig, nombre, pub, url)
    for sig, art, que, cita, pag in filas_p:
        if sig in leyes:
            fila(sig, art, que, cita, pag)
    # 6. La Capa 1 de leyes y reglamentos federales (Ronda 99I): el derecho ambiental, lo electoral, la vivienda y los reglamentos.
    import capa1
    fu_c, filas_c = capa1.filas_indice()
    for sig, nombre, pub, url in fu_c:
        ley(sig, nombre, pub, url)
    for sig, art, que, cita, pag in filas_c:
        if sig in leyes:
            fila(sig, art, que, cita, pag)
    # 7. Las declaraciones patrimoniales y de intereses (Ronda 103): la LGRA y los arts. 108 y 127 de la Constitución.
    import evolucion_patrimonial as ep
    fu_e, filas_e = ep.filas_indice()
    for sig, nombre, pub, url in fu_e:
        ley(sig, nombre, pub, url)
    for sig, art, que, cita, pag in filas_e:
        if sig in leyes:
            fila(sig, art, que, cita, pag)
    return {'ley': leyes, 'a': filas}


# ---------------------------------------------------------------- los dos temas en lenguaje llano
OFI = '<span class="est-chip est-oficial">oficial</span>'


def _liga(pag, tx=None):
    return '<a href="%s">%s</a>' % (e(pag[0], quote=True), e(tx or pag[1]))


def _ext(url, tx):
    return '<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>' % (e(url, quote=True), e(tx))


def _cu():
    import insp_cumplimiento as cu
    return cu


def _req(area):
    """Las preguntas del autodiagnóstico de un área, cada una con su ley y su artículo."""
    cu = _cu()
    out = []
    for p in cu.PREGUNTAS:
        if p['area'] == area:
            L = cu.LEYES[p['ley']]
            out.append('<li>%s <span class="pa-chico">(%s, %s)</span></li>' % (e(p['q']), _ext(L[3], L[1]), e(p['art'])))
    return ''.join(out)


def _fu_req(area):
    cu = _cu()
    return [{'que': p['q'], 'e': 'oficial', 'fu': {'tx': '%s, %s (%s)' % (cu.LEYES[p['ley']][0], p['art'], cu.LEYES[p['ley']][2]), 'url': cu.LEYES[p['ley']][3]}}
            for p in cu.PREGUNTAS if p['area'] == area]


def _fis(i):
    """Un dato de la base fiscal por su id: (concepto, fundamento, cita, url)."""
    F = _ley_fiscal()
    for _, d in _datos_fiscales():
        if d.get('id') == i:
            c = d['citas'][0]
            return {'que': d['concepto'], 'art': '%s, %s' % (c['fuente'] if c['fuente'] in ALIAS else F[c['fuente']]['nombre'], c['articulo'][0].lower() + c['articulo'][1:]),
                    'cita': c['cita'], 'url': F[c['fuente']]['url'], 'ley': F[c['fuente']]['nombre'], 'pub': F[c['fuente']].get('publicacion', '')}
    raise SystemExit('fundamentos.py: la base fiscal ya no trae el dato %s' % i)


def _fu_fis(i):
    x = _fis(i)
    return {'que': x['que'], 'e': 'oficial', 'fu': {'tx': '%s (%s)' % (x['art'], x['pub']), 'url': x['url']}}


def _herr(*pags):
    return '<ul class="pa-lista">%s</ul>' % ''.join('<li><b>%s</b>: %s</li>' % (_liga(p), tx) for p, tx in pags)


def temas():
    import pld_simulador as ps
    cu = _cu()
    areas = {a[0]: a[2] for a in cu.AREAS}
    rango = lambda i: 'de %s a %s veces el valor diario de la UMA (de %s a %s)' % (al.N(i, 'veces_min'), al.N(i, 'veces_max'), al.PX(i, 'veces_min'), al.PX(i, 'veces_max'))
    b69, buzon, op = _fis('lista-69b-receptor'), _fis('buzon-tributario-que-es'), _fis('opinion-cumplimiento-32d')
    ci = lambda v, etq, est='oficial': {'v': v, 'etq': etq, 'e': est}
    n_preg = al.n_(len(cu.PREGUNTAS))
    t = {}
    t['compliance'] = {
        'tit': 'Compliance: qué es y por qué te conviene',
        'rx': (r'\bcompliance\b|cumplimiento (normativo|regulatorio|corporativo)|programa de cumplimiento'
               r'|(que es|para que sirve|por que|me conviene|necesito|como (hago|armo|empiezo))[a-z ]* cumplimiento (legal|de mi (empresa|negocio)|en mi (empresa|negocio))'),
        'no': r'organigrama|estructura de cumplimiento|(representante|encargad[oa]|oficial|responsable) (de|del) cumplimiento|opinion de(l)? cumplimiento|32 ?-? ?d',
        'h': (
            '<p><b>Compliance, o cumplimiento normativo, es tener en orden lo que la ley le pide a tu negocio y poder probarlo con documentos.</b> '
            'No es un trámite ni un certificado: es saber qué obligaciones te tocan, quién responde de cada una y dónde está el papel que lo demuestra.</p>'
            '<div class="pd-tiempo"><p><b>Por qué te conviene: lo que la ley prevé cuando falta</b></p><ul class="pa-lista">'
            '<li><b>Multas de la ley antilavado.</b> Incumplir una obligación del artículo 18 (identificar al cliente, el padrón, conservar el expediente): %s. '
            'Omitir un Aviso: %s, o un porcentaje del valor de la operación, lo que resulte mayor (%s). Es el rango de la ley, no un pronóstico: la multa la fija la autoridad.</li>'
            '<li><b>La lista 69-B del SAT.</b> Si un proveedor tuyo queda en el listado definitivo, tienes un plazo para acreditar que la operación existió o corregir tu declaración: '
            '«%s» (%s). Estar en una lista es una señal para revisar, no una condena.</li>'
            '<li><b>Tus papeles.</b> Cada documento tiene su plazo de ley, y manda el más largo: %s lo calcula con su artículo.</li>'
            '<li><b>Tu patrimonio y tu nombre.</b> Revisar con quién firmas antes de pagar cuesta menos que aclararlo después; la plataforma te enseña lo que dicen los documentos públicos, '
            'pero no cumple por ti ni evita un fraude.</li></ul></div>'
            % (rango('multa-i'), rango('multa-iii'), ps.liga('multa-iii'), e(b69['cita']), _ext(b69['url'], b69['art']), _liga(CONSERVA, 'el calendario de conservación'))
            + '<div class="pd-tiempo"><p><b>Por dónde empezar: %s preguntas, cada una con su artículo</b></p>'
            '<p>El autodiagnóstico te pregunta lo que la ley pide en %s. Estas son las de prevención de lavado, si haces una Actividad Vulnerable:</p><ul class="pa-lista">%s</ul>'
            '<p>Y las fiscales, que le tocan a todo negocio:</p><ul class="pa-lista">%s</ul></div>'
            % (n_preg, ', '.join(x.lower() for x in list(areas.values())[:-1]) + ' y ' + list(areas.values())[-1].lower(), _req('pld'), _req('fiscal'))
            + '<div class="pd-tiempo"><p><b>Las herramientas que lo vuelven práctico</b></p>%s</div>'
            % _herr((CUMPLE, 'el autodiagnóstico: contesta y ve qué te falta. Cuenta tus respuestas; no certifica ni dice que cumples ante una autoridad.'),
                    (RIESGOS, 'ordena lo que falta por probabilidad y gravedad, con su consecuencia legal.'),
                    (SIM_PLD, 'tu monto contra los umbrales de la ley antilavado, tu organigrama y los rangos de multa.'),
                    (PADRON, 'tu cliente o proveedor contra las listas del SAT, sancionados, la OFAC y la ONU.'))
            + '<p class="pa-chico">%s</p>' % NO_ASESORIA),
        'fu': ps._fu('multa-i') + ps._fu('multa-iii') + [_fu_fis('lista-69b-receptor')] + _fu_req('pld') + _fu_req('fiscal'),
        'ci': [ci('%s a %s' % (al.PX('multa-i', 'veces_min'), al.PX('multa-i', 'veces_max')), 'rango de multa por incumplir una obligación del art. 18 de la ley antilavado', 'derivado'),
               ci('%s a %s' % (al.PX('multa-iii', 'veces_min'), al.PX('multa-iii', 'veces_max')), 'rango de multa por omitir un Aviso antilavado', 'derivado'),
               ci(al.N('ob-conservar', 'anios') + ' años', 'conservación del expediente antilavado, como mínimo'),
               ci(n_preg, 'obligaciones revisa el autodiagnóstico, cada una con su artículo')],
        'ir': list(CUMPLE), 'entera': 1,
        'corto': 'Compliance es tener en orden lo que la ley te pide y poder probarlo; empieza por el autodiagnóstico, que te dice qué te falta con su artículo.',
        'sug': ['¿Qué requisitos debo cumplir en materia antilavado?', '¿Qué requisitos debo cumplir en materia fiscal?', '¿Cuáles son las actividades vulnerables?'],
    }
    t['fiscal'] = {
        'tit': 'Los requisitos fiscales de un negocio, con su artículo',
        'rx': (r'(requisitos?|obligaciones)[a-z ]* (en materia |de materia |de tipo )?(fiscal(es)?|tributari[oa]s?|ante el sat|con el sat|del sat|con hacienda)\b'
               r'|que (debo|tengo que|me toca|hay que) (cumplir|hacer|tener)[a-z ]* (en materia fiscal|fiscalmente|ante el sat|con el sat|con hacienda|en lo fiscal)'
               r'|cumplimiento fiscal'),
        'no': r'resico|plataformas|opinion de(l)? cumplimiento|32 ?-? ?d|\biva\b|sueldos|asalariad|arrendamiento|honorarios|deducci',
        'h': (
            '<p><b>Lo fiscal que le toca a todo negocio se resume en tres cosas: llevar tu contabilidad, guardar tus papeles el tiempo que marca la ley y estar localizable para el SAT.</b> '
            'Cada una tiene su artículo; lo demás (qué impuestos pagas y con qué tasa) depende de tu régimen.</p>'
            '<div class="pd-tiempo"><p><b>Lo que la ley te pide, con su artículo</b></p><ul class="pa-lista">%s'
            '<li>%s <span class="pa-chico">(%s)</span></li><li>%s <span class="pa-chico">(%s)</span></li></ul></div>'
            % (_req('fiscal'), e(buzon['que']), _ext(buzon['url'], buzon['art']), e(op['que']), _ext(op['url'], op['art']))
            + '<div class="pd-tiempo"><p><b>Lo que no está aquí</b></p><p>Los impuestos de tu régimen (ISR, IVA, RESICO) y sus cambios de 2027 se leen en %s; '
            'si tienes trabajadores, lo laboral y de seguridad social está en el autodiagnóstico. Lo que la plataforma aún no tiene cotejado no lo afirma.</p></div>'
            % _liga(REFORMA, 'la reforma fiscal y su calendario')
            + '<div class="pd-tiempo"><p><b>Qué sigue</b></p>%s</div>'
            % _herr((CUMPLE, 'contesta el autodiagnóstico y ve qué te falta, con su artículo.'), (CONSERVA, 'la fecha hasta la que guardas cada papel.'),
                    (SIM_FIS, 'tu régimen, tu declaración anual y tu lista de blindaje.'), (EFOS, 'revisa el RFC de un proveedor antes de pagarle.'))
            + '<p class="pa-chico">%s</p>' % NO_ASESORIA),
        'fu': _fu_req('fiscal') + [_fu_fis('buzon-tributario-que-es'), _fu_fis('opinion-cumplimiento-32d')],
        'ci': [], 'ir': list(CUMPLE), 'entera': 1,
        'corto': 'Lleva tu contabilidad, guarda tus papeles el plazo de ley y ten tu buzón tributario al día; el autodiagnóstico te dice qué te falta.',
        'sug': ['¿Cuánto tiempo guardo mi contabilidad?', '¿Qué es un compliance y por qué me conviene?', '¿Qué es el buzón tributario?'],
    }
    # Ronda 98B: los seis temas del riesgo penal económico (penal_riesgo.py), cada uno con sus penas y sus citas de la base penal.
    import penal_riesgo as pr
    t.update(pr.temas())
    return t


# Los temas penales van antes: «¿pueden sancionar penalmente a mi empresa si no tengo compliance?» es de ellos, no del compliance genérico.
ORDEN = __import__('penal_riesgo').ORDEN + ['compliance', 'fiscal']
# Los chips de una respuesta del buscador de artículos: preguntas del banco del Auditor.
SUG = ['¿Qué dice el artículo 18 de la LFPIORPI?', '¿Qué artículo fundamenta la conservación de la contabilidad?', '¿Qué es un compliance y por qué me conviene?']


def chat():
    i = indice()
    return {'t': temas(), 'orden': ORDEN, 'ley': i['ley'], 'a': i['a'], 'aviso': NO_ASESORIA, 'sug': SUG}


def fichas_agente():
    """Ronda 98: lo que el chat contesta sin ficha (el compliance, los requisitos fiscales, la ley antilavado tema por tema,
    con el artículo 17 completo, y el fraude), como fichas para el agente lector de auditor-ia (AUDITOR_BASE.agente).
    Es el mismo texto del chat, con sus mismas cifras y documentos: nada se escribe aquí. El buscador de la página no las lee."""
    import fraude
    import identidad_auditor
    import pld_simulador as ps
    # El agente lee de cada ficha un tramo corto (su tope de texto): lo demás lo pide con sus herramientas de datos.
    corta = lambda s, n=1600: s if len(s) <= n else s[:n].rsplit(' ', 1)[0].rstrip(' ,;:(') + '…'
    out = []
    for claves_, temas_ in (('compliance cumplimiento normativo requisitos obligaciones negocio empresa', temas()),
                            ('antilavado lavado de dinero lfpiorpi actividad vulnerable prevencion', ps.chat()['t']),
                            ('fraude estafa delito victimas carpetas denuncia', fraude.chat()['t'])):
        for k, t in temas_.items():
            out.append({'t': 'tema', 'tit': t['tit'], 'txt': corta(identidad_auditor._plano_html(t['h'])),
                        'ci': [{'v': c['v'], 'etq': c['etq'], 'e': c['e']} for c in t.get('ci', [])],
                        'fu': [dict({'tx': '%s · %s' % (x['que'], x['fu']['tx'])}, **({'url': x['fu']['url']} if x['fu'].get('url') else {})) for x in t.get('fu', [])][:8],
                        'ir': list(t['ir']), 'k': '%s %s %s' % (k, claves_, plano(t.get('corto', '')))})
    if len({x['tit'] for x in out}) != len(out) or any(not x['txt'] or not x['ir'] for x in out):
        raise SystemExit('fundamentos.py: dos temas del agente repiten su título, o uno viene sin texto o sin página')
    return out


# ---------------------------------------------------------------- la prueba
SI = [('que es un compliance y por que me conviene', 'compliance'), ('para que sirve el compliance', 'compliance'), ('que es el cumplimiento normativo', 'compliance'),
      ('que requisitos debo cumplir en materia fiscal', 'fiscal'), ('que obligaciones fiscales tiene mi negocio', 'fiscal'), ('que tengo que cumplir ante el sat', 'fiscal')]
NULOS = ['organigrama de cumplimiento antilavado', 'que hace el oficial de cumplimiento', 'opinion de cumplimiento 32-d', 'obligaciones fiscales del resico', 'que requisitos debo cumplir en materia antilavado',
         'requisitos para deducir colegiaturas', 'que es el buzon tributario']
# Artículos que el índice debe traer (los ejemplos del encargo) y uno que no existe.
ARTS = [('CNPP', '421'), ('CNPP', '422'), ('CPF', '11 bis'), ('CPF', '400 bis'), ('CPF', '222'), ('CPF', '223'), ('CPF', '214'), ('CFF', '113 bis'), ('CFF', '108'), ('CFF', '109'), ('LFPIORPI', '62'), ('LGRA', '66'), ('LGRA', '70'), ('LGRA', '81'),
        ('LFPIORPI', '18'), ('LFPIORPI', '17'), ('CFF', '30'), ('CFF', '69-b'), ('LISR', '96'), ('CPF', '386'), ('CFF', '17-h bis')]


def tema_de(q):
    t = temas()
    for k in ORDEN:
        if re.search(t[k]['rx'], q) and not re.search(t[k]['no'], q):
            return k
    return None


def prueba():
    errores = []
    al.EMIT.clear()
    d = chat()
    # 1. Cada cita del índice es la de su base, y sus bases validan las citas contra el documento: aquí se revisa que nada se haya escrito de más.
    if len(d['a']) < 100:
        errores.append('el índice trae %d artículos: algo dejó de leerse' % len(d['a']))
    for sig, art, ks, que, cita, pag in d['a']:
        if sig not in d['ley'] or not ks or not que or not cita:
            errores.append('índice: %s, %s viene incompleto' % (sig, art))
        if not os.path.isfile(os.path.join(RAIZ, pag[0].split('#')[0])):
            errores.append('índice: %s, %s lleva a %s, que no existe' % (sig, art, pag[0]))
    tengo = {(a[0], k) for a in d['a'] for k in a[2]}
    for par in ARTS:
        if par not in tengo:
            errores.append('índice: falta el artículo %s de %s' % (par[1], par[0]))
    for sig, L in d['ley'].items():
        if not L['url'].startswith('https://') or 'www.dof.gob.mx' in L['url']:
            errores.append('ley %s: su liga debe ser https y oficial' % sig)
        for a in L['al']:
            if a != plano(a):
                errores.append('ley %s: el alias «%s» va en plano' % (sig, a))
    # 2. Los temas: ningún número de fuera de las bases, sin emojis, con ligas que existen y chips del banco.
    banco = json.load(open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8'))
    preguntas = {plano(x['q']) for g in banco.values() if isinstance(g, list) for x in g if isinstance(x, dict) and 'q' in x}
    import insp_cumplimiento as cu
    import pld_simulador as ps
    base = ' '.join(al.EMIT) + ' ' + json.dumps(al._base()['doc'], ensure_ascii=False) + ' ' + json.dumps(cu.PREGUNTAS, ensure_ascii=False, default=str)
    base += ' ' + json.dumps([x for _, x in _datos_fiscales()], ensure_ascii=False) + json.dumps(_ley_fiscal(), ensure_ascii=False) + json.dumps({k: list(v) for k, v in cu.LEYES.items()}, ensure_ascii=False)
    nums = lambda s: set(x.rstrip(',') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>', ' ', s)))
    ok = nums(base) | {x.rstrip(',') for x in ps._permitidos()} | __import__('penal_riesgo').permitidos() | nums(json.dumps(__import__('fraude').cpf(), ensure_ascii=False))
    for k, x in d['t'].items():
        visto = x['h'] + ' ' + x['corto'] + ' ' + x['tit'] + ' ' + ' '.join(c['v'] + ' ' + c['etq'] for c in x['ci'])
        fuera = sorted(n for n in nums(visto) - ok if not re.match(r'^(19|20)\d\d$', n))
        if fuera:
            errores.append('tema %s: números que no salieron de las bases: %s' % (k, ', '.join(fuera)))
        if re.search('[\U0001F000-\U0001FAFF☀-➿]', visto.replace('↗', '')):
            errores.append('tema %s: lleva un emoji' % k)
        for u in re.findall(r'href="([^"#?:]+\.html)', visto):
            if not os.path.isfile(os.path.join(RAIZ, u)):
                errores.append('tema %s: liga a %s, que no existe' % (k, u))
        for s in x['sug'] + SUG:
            if plano(s) not in preguntas:
                errores.append('tema %s: el chip «%s» no está en el banco del Auditor' % (k, s))
        if 'no asesoría' not in visto and 'no es asesoría' not in visto.lower():
            errores.append('tema %s: debe decir que no es asesoría' % k)
    for pag, nombre in PAGINAS:
        ruta = os.path.join(RAIZ, pag)
        if not os.path.isfile(ruta) or html.escape(nombre, quote=False) not in open(ruta, encoding='utf-8').read():
            errores.append('la página %s no existe o ya no se llama «%s»' % (pag, nombre))
    for q, k in SI:
        if tema_de(q) != k:
            errores.append('«%s» debía ir a %s y va a %s' % (q, k, tema_de(q)))
    for q in NULOS:
        if tema_de(q):
            errores.append('«%s» tiene su propia respuesta y la atrapa %s' % (q, tema_de(q)))
    if errores:
        for x in errores:
            print('fundamentos: ERROR:', x)
        return 1
    print('fundamentos: %d artículos de %d leyes en el índice, cada uno con la cita de su base; %d temas sin números de fuera, sin emojis y con chips del banco'
          % (len(d['a']), len(d['ley']), len(d['t'])))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
