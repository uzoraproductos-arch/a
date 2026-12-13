#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 71 (09-12-2026): lo que cada página pilar le dice a los buscadores.

Tres cosas, y un solo lugar para las tres:

1. El título y la descripción de las cinco páginas pilar (`meta()`), escritos como la gente busca en México y dentro de
   los largos que Google enseña sin cortar (título hasta 65 caracteres; descripción de 135 a 160). Si uno se sale, la
   generación se detiene. Ningún número se escribe: el año sale del título o del módulo de cada página.
2. Las preguntas frecuentes y sus datos estructurados (`bloques()`): `FAQPage` en el simulador antilavado, el catálogo
   de contratos y el predial, y `SoftwareApplication` donde faltaba. Lo que va en los datos estructurados es lo mismo
   que se lee en la página. Las del simulador antilavado son preguntas del banco del Auditor y su respuesta es el tema
   del chat que las contesta, tal cual (ya validado por `pld_simulador.py --prueba`); las de contratos y del predial
   se escriben aquí sin cifras: sus números, si los hay, son los que la propia página ya dice.
3. El `Article` de cada Auditoría en imágenes (`articulo()`): su título, su pregunta, su ilustración y quién publica.
   No lleva fechas ni cifras: nada del cuerpo de esas páginas se toca.

`prueba_seo.py` (corre en `revision.py`) lo revisa todo sobre las páginas ya generadas.
"""
import html
import json
import os
import re

SITIO = 'https://auditavision.com.mx/'
MARCA = 'Auditavisión'
T_MAX = 65
D_MIN, D_MAX = 135, 160
LOGO = 'assets/auditor/img/favicon-512.png'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PLD = 'pld-simulador-antilavado.html'
FSIM = 'fiscal-simulador-2027.html'
FREF = 'fiscal-reforma-2027.html'
CMX = 'contratos-publicos.html'
PRED = 'herramienta-calculadora-predial.html'
PENAL = 'penal-riesgo-economico.html'   # Ronda 98B
PILARES = (PLD, FSIM, FREF, CMX, PRED, PENAL)
# Qué tipos de datos estructurados debe traer cada página pilar (lo revisa la prueba).
TIPOS = {PLD: ('SoftwareApplication', 'FAQPage'), FSIM: ('SoftwareApplication',), FREF: ('FAQPage',),
         CMX: ('SoftwareApplication', 'FAQPage'), PRED: ('SoftwareApplication', 'FAQPage'), PENAL: ('FAQPage',)}


def _plano(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)).replace('↗', ' ')).replace(' .', '.').replace(' ,', ',').replace('( ', '(').replace(' )', ')').strip()


def _guion(ld):
    return '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')


def _anio(texto):
    """El último año que dice un título («Reforma fiscal 2026 → 2027» → 2027): así no se escribe aquí."""
    return re.findall(r'\b(20\d\d)\b', texto)[-1]


# ---------------------------------------------------------------- títulos y descripciones
def _predial_ents():
    """Las entidades con más municipios cotejados, de más a menos (el empate, por nombre): las que caben en la descripción."""
    import cc_predial as cp
    n = {}
    for m in cp.MUNICIPIOS:
        n[m['ent']] = n.get(m['ent'], 0) + 1
    return [cp.ENTIDADES[e] for e in sorted(n, key=lambda e: (-n[e], cp.ENTIDADES[e]))]


def _predial_desc():
    """Ronda 96: la descripción de temporada. Los dos conteos se cuentan de los municipios cotejados (nunca escritos) y el
    año es el de las leyes integradas (cc_predial.ANIO): no se promete el del año que viene antes de cotejar su ley."""
    import cc_predial as cp
    ents = _predial_ents()
    n_mun, n_ent = len(cp.MUNICIPIOS), len(ents)
    return ('Simulador del predial %d: calcula cuánto vas a pagar, con descuentos por pronto pago y recargos, en %d municipios y '
            'alcaldías de %d entidades. Sin registro.' % (cp.ANIO, n_mun, n_ent))


def meta(archivo):
    """(título, descripción) de una página pilar, o None si no lo es."""
    if archivo not in PILARES:
        return None
    if archivo == PLD:
        t = 'Simulador antilavado LFPIORPI para inmobiliarias · ' + MARCA
        d = ('Calcula si tu renta o venta de inmuebles es Actividad Vulnerable: umbrales LFPIORPI en UMA y pesos, '
             'calendario del DOF y organigrama. Cero Contraseña.')
    elif archivo == FSIM:
        import fiscal_simulador as fs
        y = _anio(fs.TITULO)
        t = 'Simulador RESICO %s, IVA y declaración anual · %s' % (y, MARCA)
        d = ('Simula tu RESICO %s, el IVA opcional y tu declaración anual en México sin Contraseña del SAT: '
             'cada tasa y cada tope sale de la ley, con su artículo.' % y)
    elif archivo == FREF:
        import fiscal_temas as ft
        y = _anio(ft.TITULO)
        t = 'Reforma fiscal %s: RESICO, IVA y calendario SAT · %s' % (y, MARCA)
        d = ('Qué cambia con la reforma fiscal %s en México: RESICO, IVA, declaración anual y calendario del SAT, '
             'con el artículo y la cita del DOF de cada dato.' % y)
    elif archivo == CMX:
        t = 'Contratos públicos y RFC en la lista 69-B del SAT · ' + MARCA
        d = ('Consulta un RFC en la lista 69-B del SAT y el catálogo histórico de contratos públicos de CompraNet y ComprasMX: '
             'por empresa, institución y año.')
    elif archivo == PENAL:
        t = 'Riesgo penal de empresas en México y compliance · ' + MARCA
        d = ('Responsabilidad penal de empresas en México: lavado de dinero, facturas falsas, defraudación fiscal y cohecho, con la pena y el '
             'artículo de cada delito.')
    else:
        import cc_predial as cp
        t = 'Calcula tu impuesto predial %d por municipio · %s' % (cp.ANIO, MARCA)
        d = _predial_desc()
    if len(t) > T_MAX:
        raise SystemExit('seo.py: el título de %s mide %d caracteres (máximo %d): %s' % (archivo, len(t), T_MAX, t))
    if not D_MIN <= len(d) <= D_MAX:
        raise SystemExit('seo.py: la descripción de %s mide %d caracteres (de %d a %d): %s' % (archivo, len(d), D_MIN, D_MAX, d))
    return t, d


# ---------------------------------------------------------------- preguntas frecuentes
# El simulador antilavado: cada pregunta está en el banco del Auditor y su respuesta es el tema del chat (D.pld).
FAQ_PLD = [('¿Desde qué monto la compraventa de un inmueble es Actividad Vulnerable?', 'umbrales'),
           ('¿Qué multa hay por no presentar un aviso antilavado?', 'multas'),
           ('¿Qué pasa si presento tarde un aviso de la LFPIORPI?', 'tarde'),
           ('¿Cuál es el calendario antilavado?', 'calendario'),
           ('¿Qué es la acumulación de seis meses en antilavado?', 'acumulacion'),
           ('Soy desarrollador inmobiliario, ¿qué obligaciones antilavado tengo?', 'obligaciones'),
           ('¿Qué estructura de cumplimiento antilavado necesita una inmobiliaria?', 'organigrama')]

# El catálogo de contratos: la primera respuesta es la primera oración de la entrada de la página (sus cifras salen de
# la ficha técnica del catálogo); las demás no llevan cifras.
FAQ_CMX = [
    ('¿Qué cubre el catálogo de contratos públicos?', None),
    ('¿Qué significa que una empresa esté en la lista 69-B del SAT?',
     'Que el SAT la publicó en el listado del artículo 69-B del Código Fiscal de la Federación, el de las empresas que facturan operaciones '
     'inexistentes. Aparecer no es una condena: cada empresa lleva su situación (presunta, definitiva, desvirtuada o con sentencia favorable), '
     'y aquí es una señal para revisar, nunca una acusación.'),
    ('¿Tener contratos con el gobierno es una irregularidad?',
     'No. Venderle al gobierno es legal y la mayoría de los contratos no tiene ninguna señal. El catálogo dice a quién le compró cada '
     'institución, por cuánto y por qué procedimiento, para que cualquiera pueda revisarlo.'),
    ('¿El importe de un contrato es lo que se pagó?',
     'No necesariamente. Es el importe contratado antes de impuestos, tal como lo reportó la institución; en un contrato abierto suele ser '
     'el máximo, no lo pagado. Las sumas son una cuenta nuestra y no se convierten monedas.'),
    ('¿Están los contratos de los estados y los municipios?',
     'Solo los que reportaron en CompraNet o ComprasMX. Sus compras con recursos propios no están integradas: pocos contratos de un gobierno '
     'local aquí no quieren decir que compre poco.'),
    ('¿Aparecen las personas físicas con contratos?',
     'No. Su RFC es un dato personal y no se publica. Los renglones que el archivo oficial trae sin RFC cuentan en los totales de su '
     'institución, pero no entran a la ficha de ninguna empresa.'),
    ('¿Cómo busco los contratos de una empresa por su RFC?',
     'Escribe su RFC, su nombre o las siglas de una institución en el buscador de la página. La ficha de cada empresa dice cuántos contratos '
     'tiene, con qué instituciones, por qué procedimiento y la liga oficial de cada uno.'),
]

# El predial: sin cifras. La lista de entidades sale de los municipios cotejados.
# Ronda 96: las dudas de la temporada (diciembre y enero), tal como se buscan. Siguen sin cifras: un descuento o un recargo
# se dice con la ley de cada municipio dentro de la calculadora, nunca aquí como regla general.
FAQ_PRED = [
    ('¿Cómo saber cuánto voy a pagar de predial?',
     'Cada municipio lo cobra con su propia Ley de Ingresos: al valor fiscal de tu predio se le aplica la tabla de esa ley, y sobre el '
     'resultado van sus descuentos por pago anticipado y sus beneficios. Eliges tu municipio, escribes el valor fiscal de tu recibo y la '
     'calculadora hace esa cuenta paso por paso, con el artículo de cada cifra.'),
    ('¿Qué descuentos por pronto pago tiene el predial?',
     'Depende de la Ley de Ingresos de cada municipio: muchas dan un descuento por pagar el año completo en los primeros meses, con un '
     'porcentaje y una fecha límite distintos en cada una; otras no lo traen o lo dejan a otra norma. Al elegir tu municipio, la calculadora '
     'enseña las opciones que su ley da, con su artículo, y no aplica un descuento que la ley no diga.'),
    ('¿Qué municipios y entidades cubre el simulador del predial?', None),
    ('¿Con qué leyes calcula y sirve para el predial del año que viene?', 'VIGENCIA'),
    ('¿De dónde sale el valor fiscal de mi predio?',
     'Es el valor catastral que viene en tu recibo o en tu estado de cuenta predial. Lo fija el catastro con las tablas de valores unitarios '
     'que aprueba el Congreso de tu estado; si no lo tienes, la página te ayuda a armarlo con los metros de tu terreno y de tu construcción.'),
    ('¿Cómo se calculan los recargos si debo predial?',
     'Dices desde cuándo debes y la calculadora suma los recargos, la multa y los gastos de cobranza que fija la ley de tu municipio, cada '
     'uno con su artículo. Lo que una ley no deja claro se enseña como pendiente y no se suma.'),
    ('¿El resultado sustituye mi boleta o mi recibo oficial?',
     'No. Es una cuenta orientativa hecha con la ley publicada de tu municipio: no sustituye la boleta ni el recibo de tu tesorería, no es '
     'un avalúo ni una asesoría, y el valor fiscal no es el precio de mercado de tu casa.'),
    ('¿Se guardan o se envían mis datos?',
     'No. La cuenta la hace tu navegador: lo que escribes no se guarda ni se envía a ningún servidor.'),
]


def _faq_pld():
    import pld_simulador as ps
    c = ps.chat()
    out = []
    for q, k in FAQ_PLD:
        plano = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9% ]', ' ', _sin_acentos(q.lower()))).strip()
        if ps.tema_de(plano) != k:
            raise SystemExit('seo.py: la pregunta frecuente «%s» ya no llega al tema «%s» del chat antilavado.' % (q, k))
        out.append((q, c['t'][k]['h'], _plano(c['t'][k]['h'])))
    return out


def _faq_penal():
    """Ronda 98B: cada pregunta está en el banco del Auditor y su respuesta es su tema del chat (D.fun), tal cual."""
    import penal_riesgo as pr
    t = pr.temas()
    out = []
    for q, k in pr.FAQ:
        if pr.tema_de(q) != k:
            raise SystemExit('seo.py: la pregunta frecuente «%s» ya no llega al tema «%s» del riesgo penal.' % (q, k))
        out.append((q, t[k]['h'], _plano(t[k]['h'])))
    return out


def _sin_acentos(t):
    import unicodedata
    return ''.join(ch for ch in unicodedata.normalize('NFD', t) if unicodedata.category(ch) != 'Mn')


def _faq_cmx(a):
    primera = re.sub(r'<[^>]+>', '', a['entrada']).split('. ')[0] + '.'
    return [(q, '<p>%s</p>' % html.escape(r or primera), r or primera) for q, r in FAQ_CMX]


def _faq_pred(a):
    import cc_predial as cp
    ents = sorted({cp.ENTIDADES[m['ent']] for m in cp.MUNICIPIOS})
    cubre = ('Municipios y alcaldías de %s y %s. Un municipio entra solo cuando su Ley de Ingresos ya se cotejó contra el documento '
             'oficial; de los demás, la página dice que su ley está pendiente de integrar.' % (', '.join(ents[:-1]), ents[-1]))
    # La vigencia, sin escribir un año: el de las leyes integradas ya lo dice la página (su título y su descripción).
    vigencia = ('Calcula con la Ley de Ingresos vigente de cada municipio, la que ya se cotejó contra su documento oficial, y la página dice '
                'de qué año es. Esas leyes valen un año: cada enero cambian sus tablas, sus descuentos y sus recargos. La del año que viene '
                'entra cuando se publica y se coteja; antes de eso no se adelanta ninguna tasa.')
    fijas = {None: cubre, 'VIGENCIA': vigencia}
    return [(q, '<p>%s</p>' % html.escape(fijas.get(r, r)), fijas.get(r, r)) for q, r in FAQ_PRED]


# Ronda 96: la banda de cierre del simulador del predial. Cada liga al Auditor lleva solo una pregunta del banco, su modo y
# `&listo=1` (nada se gasta hasta confirmarla); los tokens salen de monetizacion.consumo(), nunca escritos.
CIERRE_PRED = (('ciudadano', 'Revisar la deuda de los municipios', '¿Qué municipios tienen deuda elevada?'),
               ('inspector', 'Estado de cuenta de un municipio', 'Estado de cuenta de Guadalajara'))
CIERRE_LIGAS = ((PLD, 'Simulador Antilavado', 'si compras, vendes o rentas un inmueble'),
                ('herramienta-calculadora.html#patrimonio', 'Estación Ciudadana · Patrimonio', 'vender un inmueble, la bolsa y el predial, en una sola estación'))


def cierre_predial():
    import monetizacion as mo
    import modos
    from urllib.parse import quote
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {x['q'] for x in json.load(f)['preguntas']}
    bot = []
    for modo, rotulo, q in CIERRE_PRED:
        if q not in banco:
            raise SystemExit('seo.py: la banda de cierre del predial lleva una pregunta que no está en el banco del Auditor: %s' % q)
        bot.append('<a class="cp-cierre-b" href="herramienta-inspector-pregunta.html?modo=%s&amp;q=%s&amp;listo=1"><span>%s</span>'
                   '<small>Auditor · Modo %s</small></a>' % (modo, quote(q), html.escape(rotulo), modos.MODOS_NOMBRE[modo]))
    for u, _n, _x in CIERRE_LIGAS:
        if not os.path.exists(os.path.join(RAIZ, u.split('#')[0])):
            raise SystemExit('seo.py: la banda de cierre del predial liga a una página que no existe: %s' % u)
    ligas = ''.join('<li><a href="%s">%s</a>: %s.</li>' % (u, html.escape(n), html.escape(x)) for u, n, x in CIERRE_LIGAS)
    return ('<section class="cp-cierre" id="revisa-tu-municipio" aria-labelledby="cpCierreT">'
            '<h2 id="cpCierreT">¿Quieres revisar las finanzas de tu municipio o tu patrimonio?</h2>'
            '<p>Hacer esta cuenta y leer sus fuentes no gasta tokens. En el Auditor, una pregunta gasta %d tokens y en el Modo Inspector, %d: '
            'la pregunta llega escrita y nada se gasta hasta que tú la envías. Ahí cambias el municipio por el tuyo.</p>'
            '<p class="cp-cierre-bs">%s</p><ul class="cp-cierre-l">%s</ul></section>'
            % (mo.consumo('pregunta'), mo.consumo('inspector'), ''.join(bot), ligas))


def _faq_ld(nombre, faq):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': 'es-MX', 'name': nombre,
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, _h, x in faq]}


def _app_ld(nombre, descripcion, categoria, rasgos=None):
    ld = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': nombre, 'inLanguage': 'es-MX',
          'applicationCategory': categoria, 'operatingSystem': 'Web', 'isAccessibleForFree': True, 'description': descripcion,
          'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'MXN'},
          'publisher': {'@type': 'Organization', 'name': MARCA}}
    if rasgos:
        ld['featureList'] = rasgos
    return ld


def _faq_html(faq):
    return ('<section class="seo-faq" id="preguntas-frecuentes" aria-labelledby="seoFaqT"><h2 id="seoFaqT">Preguntas frecuentes</h2>%s</section>'
            % ''.join('<details class="seo-faq-p"><summary>%s</summary><div class="seo-faq-r">%s</div></details>' % (html.escape(q), h)
                      for q, h, _x in faq))


def bloques(a):
    """(lo que se ve al pie de la página, los datos estructurados) de una página pilar; ('', '') si no le toca nada nuevo."""
    arch = a['archivo']
    if arch not in (PLD, CMX, PRED, PENAL):
        return '', ''
    nombre = re.sub(r'<[^>]+>', '', a.get('titulo') or a['menu'])
    t, d = meta(arch)
    if arch == PLD:
        faq, ld = _faq_pld(), []          # su SoftwareApplication ya la pone pld_simulador.jsonld()
    elif arch == PENAL:
        faq, ld = _faq_penal(), []
    elif arch == CMX:
        faq = _faq_cmx(a)
        ld = [_app_ld(nombre, d, 'BusinessApplication', [re.sub(r'<[^>]+>', '', s['titulo']) for s in a.get('secciones', []) if s.get('titulo')])]
    else:
        faq = _faq_pred(a)
        ld = [_app_ld(nombre, d, 'FinanceApplication')]
    if not 6 <= len(faq) <= 8:
        raise SystemExit('seo.py: %s debe llevar de 6 a 8 preguntas frecuentes y trae %d.' % (arch, len(faq)))
    ld.append(_faq_ld(nombre, faq))
    return _faq_html(faq), ''.join(_guion(x) for x in ld)


# ---------------------------------------------------------------- las Auditorías en imágenes
def titulo_auditoria(titulo):
    """El título de la pestaña: completo si cabe en lo que Google enseña; si no, sin el rótulo de la sección."""
    t = re.sub(r'<[^>]+>', '', titulo)
    largo = '%s · Auditoría en imágenes · %s' % (t, MARCA)
    return largo if len(largo) <= T_MAX else '%s · %s' % (t, MARCA)


def articulo(archivo, titulo, pregunta, img):
    """El Article de una Auditoría en imágenes: solo su título, su pregunta, su ilustración y quién publica."""
    url = SITIO + archivo
    org = {'@type': 'Organization', 'name': MARCA, 'url': SITIO,
           'logo': {'@type': 'ImageObject', 'url': SITIO + LOGO, 'width': 512, 'height': 512}}
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'inLanguage': 'es-MX', 'isAccessibleForFree': True,
          'headline': re.sub(r'<[^>]+>', '', titulo), 'description': re.sub(r'<[^>]+>', '', pregunta),
          'image': [SITIO + img], 'articleSection': 'Auditoría en imágenes',
          'author': {'@type': 'Organization', 'name': MARCA, 'url': SITIO}, 'publisher': org,
          'mainEntityOfPage': {'@type': 'WebPage', '@id': url}, 'url': url}
    return _guion(ld)
