#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La dimensión laboral del Planisferio (Ronda 99M, decisión del autor, 17-12-2026).

Reúne, por entidad federativa, la radiografía oficial del mercado de trabajo de la
Encuesta Nacional de Ocupación y Empleo (ENOE, INEGI, Boletín de Indicador 703/26,
tercer trimestre de 2026, Cuadro 5):
  - población ocupada y población desocupada;
  - tasa de participación económica y tasa de desocupación (TD);
  - tasa de trabajo asalariado y tasa de subocupación;
  - tasa de informalidad laboral 1 (TIL1) y ocupación en el sector informal 1 (TOSI1);
  - tasa de condiciones críticas de ocupación (TCCO).

**Ninguna cifra se escribe aquí**: salen de `docs/laboral/enoe-3t2026-entidades.json`,
cuya fuente oficial (`investigaciones/laboral/inegi-enoe-3t2026.pdf`) se comprueba
con su huella SHA-256 y cuadra al individuo contra el total nacional publicado.

Lo que NO está todavía por entidad y se dice como pendiente:
  - puestos afiliados y Salario Base de Cotización (SBC) del IMSS por entidad;
  - carreras, ocupaciones e ingresos promedio del Observatorio Laboral (STPS);
  - cargas, rezago y resoluciones de los Tribunales Laborales y Centros de Conciliación.

Reglas de lectura que van siempre:
  - **Baja desocupación no equivale a buenos empleos**: quien trabaja en la informalidad
    cuenta como ocupado. Son dos mediciones distintas y no se explica una con la otra.
  - Es una encuesta en los hogares, con su margen de error: no califica a ningún gobierno.
  - **TCCO estatal (nota 4 del INEGI)**: se construye con salarios mínimos nominales;
    para compararla en el tiempo hay que usar salarios mínimos equivalentes.

Lo leen planisferio.py (las lentes, la ficha y la página de cada portal),
pendientes.py, asistente.py (el chat) y fuentes.py.
"""
import hashlib
import html
import json
import os
import re
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, 'docs', 'laboral', 'enoe-3t2026-entidades.json')

PEND_IMSS = 'laboral-imss-estatal'
PEND_OBS = 'laboral-observatorio-stps'
PEND_JUST = 'laboral-justicia-cnije'

IMSS_URL = 'https://datos.imss.gob.mx/'
# El portal del Observatorio Laboral no respondió al cotejo (19-12-2026): la liga es la de la Secretaría que lo publica.
OBS_URL = 'https://www.gob.mx/stps'
CNIJE_URL = 'https://www.inegi.org.mx/programas/cnije/2025/'

SIM_LAB = ('herramienta-calculadora-laboral.html', 'Tu finiquito o tu liquidación, con la Ley Federal del Trabajo')
SIM_PAT = ('herramienta-calculadora-patronal.html', 'Lo que cuesta una plaza formal: el costo patronal real')
_B = {}


def _plano(s):
    """Normaliza el nombre de la entidad para empatar INEGI con la base («México» / «Estado de México»)."""
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^estado de | de zaragoza$| de ocampo$| de ignacio de la llave$', '', re.sub(r'\s+', ' ', s).strip())
    return s


def base():
    """Carga el JSON estatal de la ENOE y valida SHA-256 del PDF + cuadres exactos."""
    if not _B:
        b = json.load(open(RUTA, encoding='utf-8'))
        f = b['fuente']
        pdf = open(os.path.join(RAIZ, f['archivo']), 'rb').read()
        if hashlib.sha256(pdf).hexdigest() != f['sha256']:
            raise SystemExit('dimension_laboral: cambió %s; revisa la huella SHA-256' % f['archivo'])
        if len(b['entidades']) != 32:
            raise SystemExit('dimension_laboral: la base no trae a las 32 entidades')
        for k in ('ocupada', 'desocupada'):
            if sum(e[k] for e in b['entidades']) != b['nacional'][k]:
                raise SystemExit('dimension_laboral: la suma estatal de «%s» no cuadra con el total nacional' % k)
        _B.update(b)
    return _B


def estados(estados_base):
    """{abbr: {ocupada, desocupada, participacion, desocupacion, asalariado, subocupacion, tcco, informalidad, sector_informal}}."""
    b = base()
    por = {_plano(e['nombre']): e for e in b['entidades']}
    out = {}
    for e in estados_base:
        x = por.get(_plano(e['name']))
        if not x:
            raise SystemExit('dimension_laboral: falta %s en la base de la ENOE' % e['name'])
        out[e['abbr']] = {
            'ocupada': x['ocupada'],
            'desocupada': x['desocupada'],
            'participacion': x['participacion'],
            'desocupacion': x['desocupacion'],
            'asalariado': x['asalariado'],
            'subocupacion': x['subocupacion'],
            'tcco': x['tcco'],
            'informalidad': x['informalidad'],
            'sector_informal': x['sector_informal'],
        }
    if len(out) != 32:
        raise SystemExit('dimension_laboral: no salieron las 32 entidades')
    return out


def fuente_txt():
    f = base()['fuente']
    return ('%s (<a href="%s" target="_blank" rel="noopener noreferrer">boletín oficial PDF ↗</a>, publicado el %s; '
            'archivado con huella SHA-256 <code>%s…</code> en <code>%s</code>)') % (
        html.escape(f['nombre']), html.escape(f['url']),
        '-'.join(reversed(f['publicado'].split('-'))), f['sha256'][:12], f['archivo'])


def pendientes():
    """Para el Registro de pendientes (pendientes.py)."""
    import pendientes as P
    ap = [('planisferio.html?d=laboral', 'Planisferio · dimensión laboral')]
    return [
        {'id': PEND_IMSS, 'tema': 'Planisferio · dimensión laboral',
         'que': 'Puestos afiliados al IMSS y Salario Base de Cotización (SBC) promedio por entidad federativa',
         'porque': ('El IMSS publica cada mes sus bases abiertas (ASG) con desglose por entidad y salario base de cotización; '
                    'la plataforma aún no integra el corte mensual estatal con huella verificada.'),
         'responsable': P.PLATAFORMA, 'enlace': IMSS_URL, 'enlace_txt': 'IMSS · Portal de Datos Abiertos (ASG)', 'aparece': ap},
        {'id': PEND_OBS, 'tema': 'Planisferio · dimensión laboral',
         'que': 'Carreras, ocupaciones e ingresos promedio por profesión del Observatorio Laboral (STPS)',
         'porque': ('La Secretaría del Trabajo publica el Observatorio Laboral con ingresos promedio y ocupación por carrera; '
                    'la plataforma aún no integra sus tabulados por entidad y profesión.'),
         'responsable': P.PLATAFORMA, 'enlace': OBS_URL, 'enlace_txt': 'Secretaría del Trabajo y Previsión Social (publica el Observatorio Laboral)', 'aparece': ap},
        {'id': PEND_JUST, 'tema': 'Planisferio · dimensión laboral',
         'que': 'Cargas de trabajo, rezago y resoluciones de los Tribunales Laborales y Centros de Conciliación por entidad',
         'porque': ('El Censo Nacional de Impartición de Justicia Estatal (INEGI) y los reportes de la STPS recogen el desempeño '
                    'de la justicia laboral local; la plataforma aún no integra esos expedientes por estado.'),
         'responsable': P.PLATAFORMA, 'enlace': CNIJE_URL, 'enlace_txt': 'INEGI · Censo Nacional de Impartición de Justicia Estatal', 'aparece': ap},
    ]


def chat(estados_base):
    """Para el chat (D.lab, labEdo() de asistente-charla.js): ENOE 3T 2026 por entidad. Sin cifras propias."""
    b = base()
    E = estados(estados_base)
    f = b['fuente']
    n = b['nacional']
    return {
        'corte': f['corte'],
        'nac': [n['ocupada'], n['desocupada'], n['participacion'], n['desocupacion'],
                n['asalariado'], n['subocupacion'], n['tcco'], n['informalidad'], n['sector_informal']],
        'fu': {'tx': f['nombre'], 'url': f['url']},
        'pend': [PEND_IMSS, PEND_OBS, PEND_JUST],
        'pub': '-'.join(reversed(f['publicado'].split('-'))),
        'est': [[a, z['ocupada'], z['desocupada'], z['participacion'], z['desocupacion'],
                 z['asalariado'], z['subocupacion'], z['tcco'], z['informalidad'], z['sector_informal']]
                for a, z in sorted(E.items())],
    }


def nota(filas):
    """Los puntos ciegos y reglas de lectura de la dimensión, dichos con las cifras de la base."""
    from presupuesto_modulos import chip
    inf = sorted(filas, key=lambda x: -x['labInf'])
    des = sorted(filas, key=lambda x: x['labDes'])
    return ('<b>Baja desocupación no quiere decir buenos empleos.</b> %s tuvo la desocupación más baja (%.1f%%) y, a la vez, %.1f%% de informalidad laboral %s. '
            'Son dos mediciones distintas: la desocupación cuenta a quien no tiene trabajo y lo busca; quien trabaja en la informalidad cuenta como ocupado. '
            'La informalidad más alta fue la de %s (%.1f%%) y la más baja, la de %s (%.1f%%) %s. '
            '<b>Es una encuesta</b>, con su margen de error: sirve para preguntar, no para calificar a un gobierno, y las tasas no se suman entre sí. '
            '<b>Condiciones críticas (TCCO):</b> el cuadro por entidad del INEGI usa salarios mínimos nominales (nota 4 del boletín); '
            'para compararla en el tiempo hay que usar la serie de salarios mínimos equivalentes que publica el propio INEGI. '
            '<b>Lo que falta por entidad:</b> los puestos y el salario promedio del IMSS %s, las carreras y los ingresos del Observatorio Laboral %s '
            'y la justicia laboral de cada estado %s.') % (
        des[0]['n'], des[0]['labDes'], des[0]['labInf'], chip('oficial'),
        inf[0]['n'], inf[0]['labInf'], inf[-1]['n'], inf[-1]['labInf'], chip('oficial'),
        chip('pendiente', PEND_IMSS), chip('pendiente', PEND_OBS), chip('pendiente', PEND_JUST))


def _bloque_marco_laboral():
    """Extrae de capa1-federal.json los artículos anclados de LFT y LINFONAVIT sin duplicar citas."""
    import capa1
    b = capa1.base()
    filas = []
    for x in b['datos']:
        if x['fuente'] in ('LFT', 'LINFONAVIT'):
            f = b['fuentes'][x['fuente']]
            filas.append(
                '<li><b>%s</b> <small>%s, %s</small><details class="pl-ley-cita"><summary>Leer la cita textual</summary>'
                '<blockquote>«%s»</blockquote><p class="pl-piso-f"><a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>, '
                '%s (huella SHA-256 <code>%s…</code>).</p></details></li>' % (
                    html.escape(x['concepto']), html.escape(f['nombre']), html.escape(x['articulo']),
                    html.escape(x['cita']), html.escape(f['url']), html.escape(x['fuente']),
                    html.escape(f['publicacion']), f['sha256'][:12]))
    if not filas:
        return ''
    return ('<article class="pl-piso pl-piso-ley"><h3>El marco federal del trabajo</h3><ul class="pl-ley-l">%s</ul>'
            '<p class="pl-piso-f">Son leyes federales: valen igual en todo el país. La explicación en corto es nuestra; '
            'manda el texto oficial. <a href="%s">Las leyes en los tres niveles</a>.</p></article>') % (
        ''.join(filas), capa1.PAGINA[0])


def portal(estados_base, e):
    """La radiografía laboral de la entidad (ENOE 3T 2026), herramientas laborales, pendientes y marco federal."""
    from presupuesto_modulos import chip
    b = base()
    E = estados(estados_base)
    a, nom = e['abbr'], e['name']
    z = E[a]
    nac = b['nacional']
    lug = lambda k: sorted(E, key=lambda b_: -E[b_][k]).index(a) + 1

    p1 = ('<article class="pl-piso"><h3>Empleo y desocupación en %s · %s</h3><dl class="pl-dl">'
          '<dt>Población ocupada</dt><dd><b class="num-tabular">%s</b> personas %s <small>lugar %d de 32</small></dd>'
          '<dt>Población desocupada</dt><dd><b class="num-tabular">%s</b> personas %s</dd>'
          '<dt>Tasa de participación económica</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>nacional: %.1f%% · lugar %d de 32</small></dd>'
          '<dt>Tasa de desocupación (TD)</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>nacional: %.1f%% · lugar %d de 32</small></dd>'
          '<dt>Trabajo asalariado</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>de la población ocupada · nacional: %.1f%%</small></dd>'
          '</dl><p class="pl-piso-f">%s.</p></article>') % (
              html.escape(nom), html.escape(b['fuente']['corte']),
              format(z['ocupada'], ','), chip('oficial'), lug('ocupada'),
              format(z['desocupada'], ','), chip('oficial'),
              z['participacion'], chip('oficial'), nac['participacion'], lug('participacion'),
              z['desocupacion'], chip('oficial'), nac['desocupacion'], lug('desocupacion'),
              z['asalariado'], chip('oficial'), nac['asalariado'],
              fuente_txt())

    p2 = ('<article class="pl-piso"><h3>Informalidad y condiciones de ocupación</h3><dl class="pl-dl">'
          '<dt>Informalidad laboral (TIL1)</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>nacional: %.1f%% · lugar %d de 32 (mayor a menor)</small></dd>'
          '<dt>Ocupación en el sector informal (TOSI1)</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>nacional: %.1f%%</small></dd>'
          '<dt>Subocupación</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>nacional: %.1f%%</small></dd>'
          '<dt>Condiciones críticas de ocupación (TCCO)</dt><dd><b class="num-tabular">%.1f%%</b> %s <small>salarios mínimos nominales · nacional: %.1f%%</small></dd>'
          '</dl><p class="pl-piso-f">La informalidad laboral incluye a quienes trabajan en micronegocios no registrados y a quienes laboran sin seguridad social '
          'incluso en empresas o instituciones registradas. Las tasas no se suman entre sí.</p></article>') % (
              z['informalidad'], chip('oficial'), nac['informalidad'], lug('informalidad'),
              z['sector_informal'], chip('oficial'), nac['sector_informal'],
              z['subocupacion'], chip('oficial'), nac['subocupacion'],
              z['tcco'], chip('oficial'), nac['tcco'])

    p3 = ('<article class="pl-piso"><h3>Herramientas laborales y lo que sigue pendiente</h3>'
          '<p>Haz tus cuentas en tu navegador, sin subir nada: lo que te toca al terminar una relación de trabajo o lo que cuesta una plaza formal.</p>'
          '<ul><li><a href="%s">%s</a></li><li><a href="%s">%s</a></li><li><a href="herramienta-calculadora.html">Estación Ciudadana y Patrimonial: tu sueldo, tus impuestos y tu patrimonio</a></li></ul>'
          '<p class="pl-piso-f">Pendiente por entidad: puestos y salario del IMSS %s, carreras e ingresos del Observatorio Laboral STPS %s '
          'y desempeño de los Tribunales Laborales estatales %s.</p></article>') % (
              SIM_LAB[0], html.escape(SIM_LAB[1]), SIM_PAT[0], html.escape(SIM_PAT[1]),
              chip('pendiente', PEND_IMSS), chip('pendiente', PEND_OBS), chip('pendiente', PEND_JUST))

    ciego = ('<p class="pl-dim-nota"><b>Lo que estas cifras no dicen.</b> Una tasa baja de desocupación no significa empleo formal ni bien pagado. '
             'Es una encuesta en los hogares, con su margen de error, y el lugar entre las 32 entidades ordena, no califica. La TCCO por entidad usa salarios mínimos nominales (nota 4 del boletín del INEGI). Nada de esto sustituye una asesoría laboral o contable.</p>')
    ir = ('<p class="pl-ficha-ir"><a href="planisferio.html?d=laboral&amp;e=%s">El empleo en los 32 estados, en el mapa ➔</a> '
          '<a href="%s">Tu finiquito o tu liquidación ➔</a> <a href="%s">Lo que cuesta una plaza formal ➔</a></p>') % (a, SIM_LAB[0], SIM_PAT[0])
    return '<div class="pl-pisos">%s%s%s</div>%s%s%s' % (p1, p2, p3, _bloque_marco_laboral(), ciego, ir)


def prueba():
    """Comprueba SHA-256, cuadres nacionales exactos, las 32 entidades y el render del portal."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'audit-database.js'), encoding='utf-8').read()
    db = json.loads(s[s.index('{'):s.rindex('}') + 1])
    ests = db['estados']
    E = estados(ests)
    assert len(E) == 32
    c = chat(ests)
    assert len(c['est']) == 32
    # Verificar extremos oficiales del Boletín 703/26 (Oaxaca 80.6 %, Coahuila 34.8 %, Guerrero 1.1 % desocupación)
    assert E['OAX']['informalidad'] == 80.6, E['OAX']
    assert E['COAH']['informalidad'] == 34.8, E['COAH']
    assert E['GRO']['desocupacion'] == 1.1, E['GRO']
    h = portal(ests, ests[13])  # Jalisco
    assert 'Jalisco' in h and '48.5%' in h and 'pl-pisos' in h
    print('dimension_laboral: 32 entidades, SHA-256 y cuadres nacionales exactos (60,162,442 ocupadas; 1,800,080 desocupadas)')
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
