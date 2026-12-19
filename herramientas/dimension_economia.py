#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La dimensión de economía y energía del Planisferio (Ronda 102, decisión del autor, 17-12-2026).

Reúne, por entidad federativa, la evolución oficial de la actividad económica del
Indicador Trimestral de la Actividad Económica Estatal (ITAEE, INEGI, Boletín de
Indicador 640/26, segundo trimestre de 2026, publicado el 29 de octubre de 2026):
  - variación real trimestral y anual desestacionalizada (Cuadro 1);
  - variación real anual original total y contribución al crecimiento nacional (Gráfica 2);
  - variación real anual de actividades primarias (Gráfica 3), secundarias —que incluyen
    energía, minería, manufactura y construcción— (Gráfica 4) y terciarias (Gráfica 5).

**Ninguna cifra se escribe aquí**: salen de `docs/economia/itaee-2t2026-entidades.json`,
cuya fuente oficial (`investigaciones/economia/inegi-itaee-2t2026.pdf`) se valida con
su huella SHA-256.

Lo que NO está todavía por entidad y se dice como pendiente:
  - PIB estatal en millones de pesos (PIBE, INEGI);
  - Inversión Extranjera Directa (IED) por entidad (Secretaría de Economía);
  - generación eléctrica, capacidad instalada y tarifas por entidad (SENER / CFE).

Reglas de lectura que van siempre:
  - **El ITAEE es un indicador de tendencia y dirección económica de corto plazo**
    (cifras preliminares): una tasa porcentual alta en una economía estatal pequeña
    aporta menos puntos al crecimiento nacional que una tasa moderada en CDMX,
    Estado de México, Jalisco o Nuevo León.
  - **Las actividades secundarias agrupan minería, energía eléctrica, agua y gas,
    construcción y manufacturas**: el boletín no las separa, así que de la energía de
    cada estado no dice nada por sí solo (va como pendiente).
  - **Las cifras desestacionalizadas y las originales no se mezclan**, y el orden entre
    estados no califica a ningún gobierno.
  - **Nada de esto es una recomendación de inversión.**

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
RUTA = os.path.join(RAIZ, 'docs', 'economia', 'itaee-2t2026-entidades.json')

PEND_PIBE = 'economia-pibe-estatal'
PEND_IED = 'economia-ied-estatal'
PEND_ENER = 'economia-energia-estatal'

PIBE_URL = 'https://www.inegi.org.mx/programas/pibent/2018/'
IED_URL = 'https://www.gob.mx/se/acciones-y-programas/competitividad-y-normatividad-inversion-extranjera-directa'
ENER_URL = 'https://www.gob.mx/sener'
AUD_ENE = ('auditoria-pemex-cfe-erario.html', 'Pemex y la CFE frente al erario')
_B = {}


def _plano(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^estado de | de zaragoza$| de ocampo$| de ignacio de la llave$', '', re.sub(r'\s+', ' ', s).strip())
    return s


def base():
    """Carga el JSON estatal del ITAEE 2T 2026 y valida SHA-256 del PDF + las 32 entidades."""
    if not _B:
        b = json.load(open(RUTA, encoding='utf-8'))
        f = b['fuente']
        pdf = open(os.path.join(RAIZ, f['archivo']), 'rb').read()
        if hashlib.sha256(pdf).hexdigest() != f['sha256']:
            raise SystemExit('dimension_economia: cambió %s; revisa la huella SHA-256' % f['archivo'])
        if len(b['entidades']) != 32:
            raise SystemExit('dimension_economia: la base no trae a las 32 entidades')
        _B.update(b)
    return _B


def estados(estados_base):
    """{abbr: {var_trim, var_anual_desest, var_anual_orig, contrib, prim, sec, terc}}."""
    b = base()
    por = {_plano(e['nombre']): e for e in b['entidades']}
    out = {}
    for e in estados_base:
        x = por.get(_plano(e['name']))
        if not x:
            raise SystemExit('dimension_economia: falta %s en el ITAEE 2T 2026' % e['name'])
        out[e['abbr']] = {
            'var_trim': x['var_trim'],
            'var_anual_desest': x['var_anual_desest'],
            'var_anual_orig': x['var_anual_orig'],
            'contrib': x['contrib'],
            'prim': x['prim'],
            'sec': x['sec'],
            'terc': x['terc'],
        }
    if len(out) != 32:
        raise SystemExit('dimension_economia: no salieron las 32 entidades')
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
    ap = [('planisferio.html?d=economia', 'Planisferio · dimensión economía y energía')]
    return [
        {'id': PEND_PIBE, 'tema': 'Planisferio · dimensión economía y energía',
         'que': 'Producto Interno Bruto por Entidad Federativa (PIBE) en millones de pesos corrientes y constantes',
         'porque': ('El ITAEE mide tasas de crecimiento trimestrales; el tamaño en pesos de la economía de cada estado (PIBE) '
                    'se integra por separado desde los tabulados anuales del INEGI.'),
         'responsable': P.PLATAFORMA, 'enlace': PIBE_URL, 'enlace_txt': 'INEGI · PIBE (Año base 2018)', 'aparece': ap},
        {'id': PEND_IED, 'tema': 'Planisferio · dimensión economía y energía',
         'que': 'Inversión Extranjera Directa (IED) captada por entidad federativa',
         'porque': ('La Secretaría de Economía publica cada trimestre los flujos de IED por estado y país de origen; '
                    'la plataforma aún no integra el tabulado estatal con huella verificada.'),
         'responsable': P.PLATAFORMA, 'enlace': IED_URL, 'enlace_txt': 'Secretaría de Economía · Inversión Extranjera Directa', 'aparece': ap},
        {'id': PEND_ENER, 'tema': 'Planisferio · dimensión economía y energía',
         'que': 'Generación eléctrica, capacidad instalada y tarifas promedio por entidad federativa',
         'porque': ('Los reportes estatales de generación eléctrica (SENER/CENACE) y tarifas de CFE aún no se integran '
                    'en tabla verificada por entidad; hoy constan las cifras federales de Pemex y CFE y las siete refinerías.'),
         'responsable': P.PLATAFORMA, 'enlace': ENER_URL, 'enlace_txt': 'Secretaría de Energía', 'aparece': ap},
    ]


def chat(estados_base):
    """Para el chat (D.eco): ITAEE 2T 2026 por entidad."""
    b = base()
    E = estados(estados_base)
    f = b['fuente']
    n = b['nacional']
    return {
        'corte': f['corte'],
        'nac': [n['var_anual_orig'], n['prim'], n['sec'], n['terc']],
        'fu': {'tx': f['nombre'], 'url': f['url']},
        'pend': [PEND_PIBE, PEND_IED, PEND_ENER],
        'est': [[a, z['var_trim'], z['var_anual_desest'], z['var_anual_orig'], z['contrib'], z['prim'], z['sec'], z['terc']]
                for a, z in sorted(E.items())],
    }


def _sig(v):
    return '+%.1f%%' % v if v > 0 else '%.1f%%' % v


def _sig2(v):
    return '+%.2f' % v if v > 0 else '%.2f' % v


def nota(filas):
    """Los puntos ciegos y reglas de lectura de la dimensión, dichos con las cifras de la base."""
    from presupuesto_modulos import chip
    an = sorted(filas, key=lambda x: -x['ecoAn'])
    ct = sorted(filas, key=lambda x: -x['ecoCt'])
    return ('<b>Una tasa alta no quiere decir mayor peso en el país.</b> En el %s, con cifras desestacionalizadas, '
            'la variación anual fue de %s en %s a %s en %s %s; con cifras originales, la entidad que más aportó a la variación nacional fue %s, '
            'con %s puntos porcentuales %s, porque la contribución depende del tamaño de cada economía. '
            '<b>Las cifras desestacionalizadas y las originales no se mezclan</b>, son preliminares y el INEGI las revisa. '
            '<b>Las actividades secundarias juntan minería, energía, construcción y manufacturas:</b> el boletín no las separa. '
            'El orden entre estados no califica a ningún gobierno. '
            '<b>Lo que falta por entidad:</b> el PIB estatal en pesos (PIBE) %s, la Inversión Extranjera Directa %s '
            'y la generación y las tarifas eléctricas por estado %s. Nada de esto es una recomendación de inversión.') % (
        html.escape(base()['fuente']['corte']), _sig(an[0]['ecoAn']), an[0]['n'], _sig(an[-1]['ecoAn']), an[-1]['n'], chip('oficial'),
        ct[0]['n'], _sig2(ct[0]['ecoCt']), chip('oficial'),
        chip('pendiente', PEND_PIBE), chip('pendiente', PEND_IED), chip('pendiente', PEND_ENER))


def portal(estados_base, e):
    """La actividad económica estatal (ITAEE 2T 2026), sectores (incluye energía/industria), vínculos y pendientes."""
    from presupuesto_modulos import chip
    b = base()
    E = estados(estados_base)
    a, nom = e['abbr'], e['name']
    z = E[a]
    nac = b['nacional']
    lug_an = sorted(E, key=lambda b_: -E[b_]['var_anual_desest']).index(a) + 1
    lug_ct = sorted(E, key=lambda b_: -E[b_]['contrib']).index(a) + 1

    p1 = ('<article class="pl-piso"><h3>Actividad económica en %s · %s</h3><dl class="pl-dl">'
          '<dt>Variación anual real (desestacionalizada)</dt><dd><b class="num-tabular">%s</b> %s <small>lugar %d de 32</small></dd>'
          '<dt>Variación trimestral real (frente al trimestre anterior, desestacionalizada)</dt><dd><b class="num-tabular">%s</b> %s</dd>'
          '<dt>Variación anual real (cifras originales)</dt><dd><b class="num-tabular">%s</b> %s <small>nacional: %s</small></dd>'
          '<dt>Contribución a la variación nacional</dt><dd><b class="num-tabular">%s pp</b> %s <small>lugar %d de 32</small></dd>'
          '</dl><p class="pl-piso-f">%s.</p></article>') % (
              html.escape(nom), html.escape(b['fuente']['corte']),
              _sig(z['var_anual_desest']), chip('oficial'), lug_an,
              _sig(z['var_trim']), chip('oficial'),
              _sig(z['var_anual_orig']), chip('oficial'), _sig(nac['var_anual_orig']),
              _sig2(z['contrib']), chip('oficial'), lug_ct,
              fuente_txt())

    p2 = ('<article class="pl-piso"><h3>Por gran sector (variación anual real, cifras originales)</h3><dl class="pl-dl">'
          '<dt>Actividades primarias (agropecuario)</dt><dd><b class="num-tabular">%s</b> %s <small>nacional: %s</small></dd>'
          '<dt>Actividades secundarias (minería, energía, construcción y manufacturas)</dt><dd><b class="num-tabular">%s</b> %s <small>nacional: %s</small></dd>'
          '<dt>Actividades terciarias (comercio y servicios)</dt><dd><b class="num-tabular">%s</b> %s <small>nacional: %s</small></dd>'
          '</dl><p class="pl-piso-f">Cifras preliminares del Sistema de Cuentas Nacionales de México (INEGI), frente al mismo trimestre del año anterior. '
          'Las actividades secundarias juntan la minería, la energía eléctrica, el agua y el gas, la construcción y las manufacturas: el boletín no las separa.</p></article>') % (
              _sig(z['prim']), chip('oficial'), _sig(nac['prim']),
              _sig(z['sec']), chip('oficial'), _sig(nac['sec']),
              _sig(z['terc']), chip('oficial'), _sig(nac['terc']))

    p3 = ('<article class="pl-piso"><h3>Energía, empresas productivas y evaluación territorial</h3>'
          '<p>Cruza el pulso económico de %s con la salud financiera, la deuda, el entorno ambiental y las empresas energéticas del país:</p>'
          '<ul><li><a href="%s">%s</a></li>'
          '<li><a href="planisferio.html?d=ambiental&amp;e=%s">El ambiente en %s, eje rector del mapa</a></li>'
          '<li><a href="planisferio.html?d=laboral&amp;e=%s">El empleo y la informalidad en %s, en el mapa</a></li></ul>'
          '<p class="pl-piso-f">Pendiente por entidad: PIB estatal en pesos %s, Inversión Extranjera Directa %s '
          'y generación y tarifas eléctricas %s.</p></article>') % (
              html.escape(nom), AUD_ENE[0], html.escape(AUD_ENE[1]),
              a, html.escape(nom), a, html.escape(nom),
              chip('pendiente', PEND_PIBE), chip('pendiente', PEND_IED), chip('pendiente', PEND_ENER))

    ciego = ('<p class="pl-dim-nota"><b>Lo que estas cifras no dicen.</b> El ITAEE es un indicador preliminar de tendencia de corto plazo, que el INEGI revisa: '
             'no dice el tamaño de la economía del estado, ni cuánta energía genera, ni la rentabilidad de un negocio. Las cifras desestacionalizadas y las originales '
             'no se mezclan, y el lugar entre los estados no califica a ningún gobierno. Esto no es una recomendación de inversión.</p>')
    ir = ('<p class="pl-ficha-ir"><a href="planisferio.html?d=economia&amp;e=%s">La economía de los 32 estados, en el mapa ➔</a> '
          '<a href="%s">Pemex y la CFE frente al erario ➔</a></p>') % (a, AUD_ENE[0])
    return '<div class="pl-pisos">%s%s%s</div>%s%s' % (p1, p2, p3, ciego, ir)


def prueba():
    """Comprueba SHA-256, 32 entidades, extremos oficiales del Boletín 640/26 y render del portal."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'audit-database.js'), encoding='utf-8').read()
    db = json.loads(s[s.index('{'):s.rindex('}') + 1])
    ests = db['estados']
    E = estados(ests)
    assert len(E) == 32
    c = chat(ests)
    assert len(c['est']) == 32
    assert E['HGO']['var_anual_desest'] == 8.5 and E['HGO']['var_anual_orig'] == 9.5
    assert E['MOR']['var_anual_desest'] == -5.8 and E['CDMX']['contrib'] == 0.37
    h = portal(ests, ests[13])  # Jalisco
    assert 'Jalisco' in h and '+2.2%' in h and 'pl-pisos' in h
    print('dimension_economia: 32 entidades, SHA-256 y extremos oficiales del ITAEE 2T 2026 verificados')
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
