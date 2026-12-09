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
import re

SITIO = 'https://auditavision.com.mx/'
MARCA = 'Auditavisión'
T_MAX = 65
D_MIN, D_MAX = 135, 160
LOGO = 'assets/auditor/img/favicon-512.png'

PLD = 'pld-simulador-antilavado.html'
FSIM = 'fiscal-simulador-2027.html'
FREF = 'fiscal-reforma-2027.html'
CMX = 'contratos-publicos.html'
PRED = 'herramienta-calculadora-predial.html'
PILARES = (PLD, FSIM, FREF, CMX, PRED)
# Qué tipos de datos estructurados debe traer cada página pilar (lo revisa la prueba).
TIPOS = {PLD: ('SoftwareApplication', 'FAQPage'), FSIM: ('SoftwareApplication',), FREF: ('FAQPage',),
         CMX: ('SoftwareApplication', 'FAQPage'), PRED: ('SoftwareApplication', 'FAQPage')}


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
    import cc_predial as cp
    ents = _predial_ents()
    mejor = None
    for k in range(len(ents), 0, -1):
        d = ('Calcula tu predial %d con la Ley de Ingresos de tu municipio en %s y más: descuentos, recargos y adeudos, con su artículo.'
             % (cp.ANIO, ', '.join(ents[:k])))
        if D_MIN <= len(d) <= D_MAX:
            mejor = d
            break
    if not mejor:
        raise SystemExit('seo.py: la descripción del predial no cabe entre %d y %d caracteres con ninguna lista de entidades.' % (D_MIN, D_MAX))
    return mejor


def meta(archivo):
    """(título, descripción) de una página pilar, o None si no lo es."""
    if archivo not in PILARES:
        return None
    if archivo == PLD:
        t = 'Simulador antilavado LFPIORPI para inmobiliarias · ' + MARCA
        d = ('Calcula si tu renta o venta de inmuebles es Actividad Vulnerable: umbrales LFPIORPI en UMA y pesos, '
             'calendario del DOF y organigrama de cumplimiento. Cero CIEC.')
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
    else:
        import cc_predial as cp
        t = 'Calculadora del predial %d por municipio · %s' % (cp.ANIO, MARCA)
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
FAQ_PRED = [
    ('¿Cómo se calcula el impuesto predial?',
     'Cada municipio lo cobra con su propia Ley de Ingresos: al valor fiscal de tu predio se le aplica la tabla de esa ley, y sobre el '
     'resultado van sus descuentos por pago anticipado y sus beneficios. La calculadora hace esa cuenta paso por paso y cita el artículo de cada cifra.'),
    ('¿Qué municipios cubre la calculadora del predial?', None),
    ('¿De dónde sale el valor fiscal de mi predio?',
     'Es el valor catastral que viene en tu recibo o en tu estado de cuenta predial. Lo fija el catastro con las tablas de valores unitarios '
     'que aprueba el Congreso de tu estado; si no lo tienes, la página te ayuda a armarlo con los metros de tu terreno y de tu construcción.'),
    ('¿Qué pasa si debo bimestres o años de predial?',
     'Dices desde cuándo debes y la calculadora suma los recargos, la multa y los gastos de cobranza que fija la ley de tu municipio, cada '
     'uno con su artículo. Lo que una ley no deja claro se enseña como pendiente y no se suma.'),
    ('¿El resultado es un recibo oficial o un avalúo?',
     'No. Es una cuenta hecha con la ley publicada de tu municipio: no sustituye el recibo de tu tesorería, no es un avalúo ni una asesoría, '
     'y el valor fiscal no es el precio de mercado de tu casa.'),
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
    return [(q, '<p>%s</p>' % html.escape(r or cubre), r or cubre) for q, r in FAQ_PRED]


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
    if arch not in (PLD, CMX, PRED):
        return '', ''
    nombre = re.sub(r'<[^>]+>', '', a.get('titulo') or a['menu'])
    t, d = meta(arch)
    if arch == PLD:
        faq, ld = _faq_pld(), []          # su SoftwareApplication ya la pone pld_simulador.jsonld()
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
