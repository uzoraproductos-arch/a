#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La dimensión de educación del Planisferio (Ronda 101, decisión del autor, 17-12-2026).

Reúne, por entidad federativa, dos fuentes oficiales del INEGI ya verificadas con huella:
  1. Carencia por rezago educativo (Pobreza Multidimensional 2024, ENIGH 2024,
     leída de `dimension_social.doc()` sin duplicar cifras).
  2. Índice y Grado de Rezago Social 2025 (INEGI, Reporte de Resultados 72/26,
     publicado el 14 de diciembre de 2026 con base en la Encuesta Intercensal 2025;
     tres de sus once indicadores insumo son de educación: analfabetismo, inasistencia
     escolar y educación básica incompleta, Cuadro 1), leído de
     `docs/educacion/rezago-social-2025-entidades.json` con verificación SHA-256 del PDF.
     **El índice no es una medida de la educación**: resume además salud, vivienda,
     servicios y bienes, y el reporte no dice cuánto pesa cada indicador.

Lo que NO está todavía por entidad y se dice como pendiente:
  - matrícula, escuelas, docentes y abandono escolar por nivel educativo (SEP);
  - grado promedio de escolaridad por entidad de la Encuesta Intercensal 2025 (INEGI);
  - distribución estatal del gasto educativo federalizado (FONE / Ramo 33, SHCP).

Reglas de lectura que van siempre:
  - **El Grado de Rezago Social (GRS) mide posición relativa en 2025, no es comparable
    en puntaje absoluto contra años previos ni equivale a pobreza multidimensional**
    (ficha metodológica del INEGI, p. 2).
  - **La carencia por rezago educativo y el Rezago Social son dos mediciones distintas**
    (otra fuente, otro año, otro método): van lado a lado y no se mezclan.
  - **Ninguna califica a un gobierno ni mide la calidad de la escuela.**

Lo leen planisferio.py, pendientes.py, asistente.py y fuentes.py.
"""
import hashlib
import html
import json
import os
import re
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, 'docs', 'educacion', 'rezago-social-2025-entidades.json')

PEND_SEP = 'educacion-sep-estatal'
PEND_ESC = 'educacion-escolaridad-eic2025'
PEND_FONE = 'educacion-fone-estatal'

# El portal de planeación de la SEP y el de Transparencia Presupuestaria no respondieron al cotejo (19-12-2026):
# van las páginas oficiales que sí respondieron.
SEP_URL = 'https://www.gob.mx/sep'
EIC_URL = 'https://www.inegi.org.mx/programas/eic/2025/'
FONE_URL = 'https://dof.gob.mx/'
AUD_UNI = ('auditoria-universidades-becas-asf.html', 'Universidades públicas, becas y auditorías de la ASF')
_B = {}


def _plano(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^estado de | de zaragoza$| de ocampo$| de ignacio de la llave$', '', re.sub(r'\s+', ' ', s).strip())
    return s


def base():
    """Carga el JSON estatal de Rezago Social 2025 y valida SHA-256 del PDF + conteos exactos."""
    if not _B:
        b = json.load(open(RUTA, encoding='utf-8'))
        f = b['fuente']
        pdf = open(os.path.join(RAIZ, f['archivo']), 'rb').read()
        if hashlib.sha256(pdf).hexdigest() != f['sha256']:
            raise SystemExit('dimension_educacion: cambió %s; revisa la huella SHA-256' % f['archivo'])
        if len(b['entidades']) != 32:
            raise SystemExit('dimension_educacion: la base no trae a las 32 entidades')
        lugares = sorted(e['lugar'] for e in b['entidades'])
        if lugares != list(range(1, 33)):
            raise SystemExit('dimension_educacion: los lugares nacionales no van del 1 al 32')
        conteo = {}
        for e in b['entidades']:
            conteo[e['grs']] = conteo.get(e['grs'], 0) + 1
        if conteo != b['distribucion_grs']:
            raise SystemExit('dimension_educacion: la distribución de GRS no cuadra con el Cuadro 4')
        _B.update(b)
    return _B


def estados(estados_base):
    """{abbr: {rez_edu, irs, grs, lugar_rs, pm_url}} combinando PM 2024 (dimension_social) y RS 2025."""
    import dimension_social as ds
    b = base()
    pm = ds.doc()['estados']
    por = {_plano(e['nombre']): e for e in b['entidades']}
    out = {}
    for e in estados_base:
        a = e['abbr']
        x = por.get(_plano(e['name']))
        if not x:
            raise SystemExit('dimension_educacion: falta %s en RS 2025' % e['name'])
        p = pm.get(a)
        if not p:
            raise SystemExit('dimension_educacion: falta %s en pobreza-entidades-2024.json' % a)
        out[a] = {
            'rez_edu': p['car']['rez'],
            'irs': x['irs'],
            'grs': x['grs'],
            'lugar_rs': x['lugar'],
            'pm_url': p['url'],
        }
    if len(out) != 32:
        raise SystemExit('dimension_educacion: no salieron las 32 entidades')
    return out


def fuente_txt():
    f = base()['fuente']
    return ('%s (<a href="%s" target="_blank" rel="noopener noreferrer">reporte oficial PDF ↗</a>, publicado el %s; '
            'archivado con huella SHA-256 <code>%s…</code> en <code>%s</code>)') % (
        html.escape(f['nombre']), html.escape(f['url']),
        '-'.join(reversed(f['publicado'].split('-'))), f['sha256'][:12], f['archivo'])


def pendientes():
    """Para el Registro de pendientes (pendientes.py)."""
    import pendientes as P
    ap = [('planisferio.html?d=educacion', 'Planisferio · dimensión educación')]
    return [
        {'id': PEND_SEP, 'tema': 'Planisferio · dimensión educación',
         'que': 'Matrícula, escuelas, docentes y abandono escolar por entidad y nivel educativo (SEP)',
         'porque': ('La Secretaría de Educación Pública divulga las Principales Cifras del Sistema Educativo Nacional por estado; '
                    'la plataforma aún no integra sus cuadros estatales con huella verificada.'),
         'responsable': P.PLATAFORMA, 'enlace': SEP_URL, 'enlace_txt': 'Secretaría de Educación Pública', 'aparece': ap},
        {'id': PEND_ESC, 'tema': 'Planisferio · dimensión educación',
         'que': 'Grado promedio de escolaridad y tasa de analfabetismo por entidad de la Encuesta Intercensal 2025 (INEGI)',
         'porque': ('Los tabulados estatales completos de escolaridad de la Encuesta Intercensal 2025 aún no se integran '
                    'con su corte y su huella; mientras, solo se publican los totales nacionales cotejados en el Reporte 72/26.'),
         'responsable': P.PLATAFORMA, 'enlace': EIC_URL, 'enlace_txt': 'INEGI · Encuesta Intercensal 2025', 'aparece': ap},
        {'id': PEND_FONE, 'tema': 'Planisferio · dimensión educación',
         'que': 'Distribución estatal del Fondo de Aportaciones para la Nómina Educativa y Gasto Operativo (FONE)',
         'porque': ('El Ramo 33 agrega varios fondos; el desglose exclusivo del FONE y el gasto educativo por alumno estatal '
                    'aún no se integra en tabla dedicada.'),
         'responsable': P.PLATAFORMA, 'enlace': FONE_URL, 'enlace_txt': 'Diario Oficial de la Federación (acuerdo de distribución de los Ramos 28 y 33)', 'aparece': ap},
    ]


def ds_fuente():
    """La fuente de la carencia por rezago educativo: la de dimension_social (Pobreza multidimensional 2024)."""
    import dimension_social as ds
    return ds.fuente()


def chat(estados_base):
    """Para el chat (D.edu): rezago educativo 2024 y grado de rezago social 2025 por entidad."""
    b = base()
    E = estados(estados_base)
    f = b['fuente']
    ne = b['nacional_educacion']
    pf, pu = ds_fuente()
    return {
        'corte': f['corte'], 'pm': {'tx': pf, 'url': pu},
        'nac': [ne['analfabetismo_15_mas'], ne['inasistencia_6_14'], ne['basica_incompleta_15_mas']],
        'fu': {'tx': f['nombre'], 'url': f['url']},
        'pend': [PEND_SEP, PEND_ESC, PEND_FONE],
        'est': [[a, z['rez_edu'], z['irs'], z['grs'], z['lugar_rs']] for a, z in sorted(E.items())],
    }


def nota(filas):
    """Los puntos ciegos y reglas de lectura de la dimensión, dichos con las cifras de la base."""
    from presupuesto_modulos import chip
    b = base()
    ne = b['nacional_educacion']
    rez = sorted(filas, key=lambda x: -x['eduRez'])
    return ('<b>Dos mediciones que no se mezclan.</b> La carencia por rezago educativo va de %.1f%% en %s a %.1f%% en %s %s '
            '(Pobreza multidimensional 2024, INEGI). El Rezago Social 2025 es otra medición: un índice que resume once indicadores, '
            'de los que tres son de educación; en el país, %.1f%% de la población de 15 años o más era analfabeta, '
            '%.1f%% de 6 a 14 años no asistía a la escuela y %.1f%% de 15 años y más tenía la educación básica incompleta %s. '
            '<b>El Grado de Rezago Social ordena a las 32 entidades entre sí en ese año</b>: no es comparable con años previos, '
            'no mide la pobreza y no califica a ningún gobierno ni la calidad de la escuela. '
            '<b>Lo que falta por entidad:</b> matrícula y abandono de la SEP %s, grado promedio de escolaridad estatal %s y el FONE desglosado %s.') % (
        rez[0]['eduRez'], rez[0]['n'], rez[-1]['eduRez'], rez[-1]['n'], chip('oficial'),
        ne['analfabetismo_15_mas'], ne['inasistencia_6_14'], ne['basica_incompleta_15_mas'], chip('oficial'),
        chip('pendiente', PEND_SEP), chip('pendiente', PEND_ESC), chip('pendiente', PEND_FONE))


def portal(estados_base, e):
    """La radiografía educativa de la entidad: carencia por rezago educativo (2024), RS 2025, auditoría y pendientes."""
    from presupuesto_modulos import chip
    b = base()
    E = estados(estados_base)
    a, nom = e['abbr'], e['name']
    z = E[a]
    ne = b['nacional_educacion']
    lug_rez = sorted(E, key=lambda b_: -E[b_]['rez_edu']).index(a) + 1

    p1 = ('<article class="pl-piso"><h3>Rezago educativo y rezago social en %s</h3><dl class="pl-dl">'
          '<dt>Carencia por rezago educativo (2024)</dt><dd><b class="num-tabular">%.1f%%</b> de la población %s <small>lugar %d de 32 (mayor a menor)</small></dd>'
          '<dt>Grado de Rezago Social (2025)</dt><dd><b>%s</b> %s <small>lugar %d de 32 (1 = mayor rezago)</small></dd>'
          '<dt>Índice de Rezago Social (IRS 2025)</dt><dd><b class="num-tabular">%.3f</b> %s</dd>'
          '</dl><p class="pl-piso-f">Carencia educativa: INEGI, Pobreza Multidimensional 2024 (<a href="%s" target="_blank" rel="noopener noreferrer">infografía estatal ↗</a>). '
          'Rezago Social 2025: %s.</p></article>') % (
              html.escape(nom), z['rez_edu'], chip('oficial'), lug_rez,
              html.escape(z['grs']), chip('oficial'), z['lugar_rs'],
              z['irs'], chip('oficial'), html.escape(z['pm_url']), fuente_txt())

    p2 = ('<article class="pl-piso"><h3>Referencia nacional de educación · 2025 (EIC 2025)</h3><dl class="pl-dl">'
          '<dt>Población de 15 años o más analfabeta</dt><dd><b class="num-tabular">%.1f%%</b> %s</dd>'
          '<dt>Población de 6 a 14 años que no asiste a la escuela</dt><dd><b class="num-tabular">%.1f%%</b> %s</dd>'
          '<dt>Población de 15 años y más con educación básica incompleta</dt><dd><b class="num-tabular">%.1f%%</b> %s</dd>'
          '</dl><p class="pl-piso-f">Cifras nacionales del Cuadro 3 del Reporte 72/26 (Encuesta Intercensal 2025). '
          'Son tres de los once indicadores que el INEGI resume en el Índice de Rezago Social; los demás miden salud, vivienda, servicios y bienes (Cuadro 1).</p></article>') % (
              ne['analfabetismo_15_mas'], chip('oficial'),
              ne['inasistencia_6_14'], chip('oficial'),
              ne['basica_incompleta_15_mas'], chip('oficial'))

    p3 = ('<article class="pl-piso"><h3>Auditorías educativas y lo que sigue pendiente</h3>'
          '<p>Revisa cómo se audita el dinero público de educación superior y becas en la plataforma:</p>'
          '<ul><li><a href="%s">%s</a></li><li><a href="planisferio.html?d=laboral&amp;e=%s">El empleo y la informalidad en %s, en el mapa</a></li></ul>'
          '<p class="pl-piso-f">Pendiente por entidad: matrícula, escuelas y abandono escolar de la SEP %s, '
          'grado promedio de escolaridad estatal %s y el FONE desglosado %s.</p></article>') % (
              AUD_UNI[0], html.escape(AUD_UNI[1]), a, html.escape(nom),
              chip('pendiente', PEND_SEP), chip('pendiente', PEND_ESC), chip('pendiente', PEND_FONE))

    ciego = ('<p class="pl-dim-nota"><b>Lo que estas cifras no dicen.</b> El Grado de Rezago Social (GRS) 2025 mide posición relativa entre entidades '
             'en ese año y no es comparable en puntaje absoluto con mediciones anteriores ni equivale a pobreza multidimensional. '
             'Resume once indicadores, de los que solo tres son de educación: no es una medida de la escuela. '
             'La carencia por rezago educativo es otra medición, de otra fuente y otro año; ninguna de las dos califica a un gobierno.</p>')
    ir = ('<p class="pl-ficha-ir"><a href="planisferio.html?d=educacion&amp;e=%s">La educación en los 32 estados, en el mapa ➔</a> '
          '<a href="%s">Universidades, becas y la ASF ➔</a></p>') % (a, AUD_UNI[0])
    return '<div class="pl-pisos">%s%s%s</div>%s%s' % (p1, p2, p3, ciego, ir)


def prueba():
    """Comprueba SHA-256, 32 entidades, lugares 1..32, distribución de GRS y render del portal."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'audit-database.js'), encoding='utf-8').read()
    db = json.loads(s[s.index('{'):s.rindex('}') + 1])
    ests = db['estados']
    E = estados(ests)
    assert len(E) == 32
    c = chat(ests)
    assert len(c['est']) == 32
    assert E['CHIS']['lugar_rs'] == 1 and E['CHIS']['grs'] == 'Muy alto'
    assert E['NL']['lugar_rs'] == 32 and E['NL']['grs'] == 'Muy bajo'
    h = portal(ests, ests[13])  # Jalisco
    assert 'Jalisco' in h and 'Muy bajo' in h and 'pl-pisos' in h
    print('dimension_educacion: 32 entidades, SHA-256, lugares 1..32 y cuadre GRS exactos')
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
