#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La dimensión de vivienda y patrimonio del Planisferio (Ronda 99I, 16-12-2026, decisión del autor).

Junta, por entidad, lo que la base ya tiene sobre la vivienda y lo que se paga por tenerla:
  - el Índice SHF de Precios de la Vivienda (cc_predial.shf(), de docs/vivienda/shf-precios-vivienda.json);
  - el predial que cobraron sus municipios según su cuenta al INEGI (el padrón municipal, EFIPEM) y cuánto pesa en su ingreso;
  - los municipios cuya Ley de Ingresos ya está cotejada en el simulador del predial (cc_predial.MUNICIPIOS);
  - el umbral de la ley antilavado para quien construye, desarrolla o intermedia inmuebles (territorial._pld(), de docs/pld-2027/).

**No trae cifras propias**: cada una sale del módulo que ya la publica. Reglas de lectura que van siempre: el Índice SHF
no es un avalúo ni el valor de un predio y no se compara con el valor catastral; el predial cobrado no dice si la tasa es
alta o baja (depende del catastro, de la base y de cuánta gente paga); un municipio sin ley cotejada es una falta de la
plataforma, nunca una tasa adivinada; y nada de esto es una recomendación de compra ni de inversión.

Lo leen planisferio.py (las lentes, la ficha y la página de cada portal).
"""
import html

PEND_LEY = 'leyes-municipales'
SIM = ('herramienta-calculadora-predial.html', 'Simulador del impuesto predial')


def estados(estados_base, padron):
    """{abbr: {i, var, p25, p50, p75, prT (mdp), prI (% del ingreso municipal), cot [(id, nombre)], nmun, con}}."""
    import cc_predial as ccp
    shf = ccp.shf()
    out = {}
    for e in estados_base:
        a = e['abbr']
        v = shf['est'].get(a)
        if not v:
            raise SystemExit('dimension_vivienda: el Índice SHF no trae a %s' % a)
        m = padron['ent'][a]
        t = m['tot'] if m['conCifra'] else None
        out[a] = {'i': v['i'], 'var': v['var'], 'p25': v['precios']['p25'], 'p50': v['precios']['p50'], 'p75': v['precios']['p75'],
                  'prT': round(t['predial'] / 1e6, 1) if t else None,
                  'prI': round(t['predial'] * 100 / t['ing'], 1) if t and t['ing'] else None,
                  'cot': sorted(((x['id'], x['nombre']) for x in ccp.MUNICIPIOS if x['ent'] == a), key=lambda y: y[1]),
                  'nmun': m['n'], 'con': m['conCifra']}
    return out


def nota(filas, padron):
    """Los puntos ciegos de la dimensión, dichos con las cifras de la base."""
    from presupuesto_modulos import chip, mdp, pct
    s = sorted(filas, key=lambda x: -x['shfM'])
    con = sorted((x for x in filas if x['prI'] is not None), key=lambda x: -x['prI'])
    cot = sum(x['viv']['cot'] for x in filas)
    ents = sum(1 for x in filas if x['viv']['cot'])
    return ('<b>El Índice SHF no es un avalúo.</b> Mide la vivienda que se compró con crédito hipotecario: el precio mediano va de %s en %s a %s en %s %s, '
            'pero no es el valor de ningún predio ni se compara con el valor catastral. <b>El predial cobrado no dice si la tasa es alta.</b> En %s el predial fue %s '
            'de cada $100 que ingresaron sus municipios en %d y en %s, %s %s: pesa más donde el catastro está al día y más gente paga, no donde la tasa es mayor. '
            '<b>Lo que falta:</b> la tarifa del predial solo está cotejada con su ley en %d municipios y alcaldías de %d entidades; los demás siguen pendientes %s, '
            'y no se les adivina una tasa.') % (
        '$' + format(s[-1]['shfM'], ',.0f'), s[-1]['n'], '$' + format(s[0]['shfM'], ',.0f'), s[0]['n'], chip('oficial'),
        con[0]['n'], '$' + format(con[0]['prI'], '.1f'), padron['anio'], con[-1]['n'], '$' + format(con[-1]['prI'], '.1f'), chip('derivado'),
        cot, ents, chip('pendiente', PEND_LEY))


def portal(estados_base, padron, e):
    """La vivienda y el predial de la entidad, el recordatorio antilavado y el marco federal."""
    from presupuesto_modulos import chip, mdp
    import capa1
    import cc_predial as ccp
    import territorial
    V = estados(estados_base, padron)
    shf = ccp.shf()
    a, nom = e['abbr'], e['name']
    z = V[a]
    lug = lambda k: sorted(V, key=lambda b: -V[b][k]).index(a) + 1
    p1 = ('<article class="pl-piso"><h3>El precio de la vivienda en %s · %s</h3><dl class="pl-dl">'
          '<dt>Índice SHF de precios de la vivienda</dt><dd><b class="num-tabular">%s</b> %s <small>lugar %d de 32</small></dd>'
          '<dt>Cuánto subió en un año</dt><dd><b class="num-tabular">%s%%</b> %s <small>lugar %d de 32</small></dd>'
          '<dt>Precio mediano</dt><dd><b class="num-tabular">$%s</b> %s <small>lugar %d de 32</small></dd>'
          '<dt>La cuarta parte más barata se vendió hasta en</dt><dd><b class="num-tabular">$%s</b> %s</dd>'
          '<dt>La cuarta parte más cara, desde</dt><dd><b class="num-tabular">$%s</b> %s</dd></dl>'
          '<p class="pl-piso-f">%s, %s (<a href="%s">informe</a>, huella SHA-256 <code>%s…</code>). Es la vivienda comprada con crédito hipotecario: '
          'no es un avalúo ni el valor de tu predio, y no se compara con el valor catastral.</p></article>') % (
              html.escape(nom), html.escape(shf['corte']), format(z['i'], ',.1f'), chip('oficial'), lug('i'), format(z['var'], '.1f'), chip('oficial'), lug('var'),
              format(z['p50'], ',.0f'), chip('oficial'), lug('p50'), format(z['p25'], ',.0f'), chip('oficial'), format(z['p75'], ',.0f'), chip('oficial'),
              html.escape(shf['fuente']), html.escape(shf['corte']), html.escape(shf['inf']['url']), shf['inf']['sha256'][:12])
    if z['prT'] is not None:
        cob = ('<dt>Predial que cobraron sus municipios · %d</dt><dd><b class="num-tabular">%s</b> %s <small>suma de los %d municipios que rindieron cuenta, de %d</small></dd>'
               '<dt>De cada $100 que ingresaron sus municipios</dt><dd><b class="num-tabular">$%s</b> %s</dd>') % (
                   padron['anio'], mdp(z['prT']), chip('derivado'), z['con'], z['nmun'], format(z['prI'], '.1f'), chip('derivado'))
    else:
        cob = '<dt>Predial que cobraron sus municipios</dt><dd>Sus demarcaciones no rinden cuenta municipal al INEGI: el predial lo cobra el gobierno de la entidad.</dd>'
    if z['cot']:
        ley = ('<dt>Con su Ley de Ingresos cotejada</dt><dd><b class="num-tabular">%d</b> de %d %s: %s</dd>' % (
            len(z['cot']), z['nmun'], chip('derivado'),
            ', '.join('<a href="%s?mun=%s">%s</a>' % (SIM[0], i, html.escape(n)) for i, n in z['cot'][:12]) +
            (' y %d más, en el simulador' % (len(z['cot']) - 12) if len(z['cot']) > 12 else '')))
    else:
        ley = '<dt>Con su Ley de Ingresos cotejada</dt><dd>Todavía ninguno: es una falta de la plataforma %s. No se le adivina una tasa.</dd>' % chip('pendiente', PEND_LEY)
    p2 = ('<article class="pl-piso"><h3>El predial de sus municipios</h3><dl class="pl-dl">%s%s</dl>'
          '<p class="pl-piso-f">Lo cobrado: %s, lo que cada municipio reportó; la suma y la división son nuestras. La tarifa de cada municipio sale de su propia '
          'Ley de Ingresos, en el <a href="%s">%s</a>. Un descuento o un recargo es de la ley de su municipio, no una regla general.</p></article>') % (
              cob, ley, html.escape(padron['fuente'].split('.')[0] + '. EFIPEM %d' % padron['anio']), SIM[0], SIM[1])
    pld = territorial._pld()
    p3 = ('<article class="pl-piso"><h3>Si construyes, desarrollas o intermedias inmuebles</h3><p>%s</p>'
          '<p class="pl-piso-f">Vale igual en todo el país. <a href="%s">%s</a>.</p></article>') % (pld['h'], pld['ir'][0], html.escape(pld['ir'][1]))
    ciego = ('<p class="pl-dim-nota"><b>Lo que estas cifras no dicen.</b> El Índice SHF no es un avalúo ni se compara con el valor catastral. El predial cobrado no dice '
             'si la tasa es alta o baja. El uso de suelo, el programa de desarrollo urbano y el reglamento de construcción los decide cada municipio y aún no están '
             'integrados %s. Nada de esto es una recomendación de compra ni de inversión.</p>') % chip('pendiente', 'ter-uso-suelo')
    ir = ('<p class="pl-ficha-ir"><a href="planisferio.html?d=vivienda&amp;e=%s">La vivienda de los 32 estados, en el mapa ➔</a> '
          '<a href="%s">%s ➔</a> <a href="herramienta-calculadora-inmueble.html">Si vendes un inmueble: cuánto ISR ➔</a></p>') % (a, SIM[0], SIM[1])
    return '<div class="pl-pisos">%s%s%s</div>%s%s%s' % (p1, p2, p3, capa1.bloque('vivienda', 'El marco federal de la vivienda y el suelo'), ciego, ir)
