#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Calculadora de Costo Patronal Real (Ronda 99L, decisión del autor, 17-12-2026).

Calcula cuánto cuesta realmente a una empresa mantener a una o varias personas
trabajadoras en nómina formal en México —en base contable estándar de 30 días
al mes (año comercial/fiscal de 360 días)— separando con claridad:
  1. Lo que recibe neto el trabajador (salario − ISR − IMSS obrero).
  2. Seguridad social, vivienda y ahorro del trabajador (IMSS patrón, IMSS obrero
     absorbido por el patrón en salario mínimo por art. 36 LSS, INFONAVIT 5 % y
     Retiro/Cesantía y Vejez).
  3. Provisión mensual de prestaciones mínimas de ley (aguinaldo LFT art. 87 y
     prima vacacional LFT arts. 76 y 80).
  4. Impuestos (ISR retenido e Impuesto Sobre Nóminas estatal elegido).

Todas las tasas, la UMA, el salario mínimo, el subsidio al empleo y la tarifa de
ISR salen de `base['calculadora_civica']` (nunca se escriben montos inventados
a mano). Los presets de un clic usan únicamente cifras oficiales de la base.
`calcula()` y `assets/auditor/js/cc-patronal.js` son gemelas (`--prueba`).
"""
import html
import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape

# La página propia (apartados.INSP_NATIVAS['ccpatronal']): herramienta-calculadora-patronal.html.
ARCHIVO = 'herramienta-calculadora-patronal.html'
ESTILOS = ['cc-patronal.css']
SCRIPTS = ['cc-patronal.js']
ANIOS_MAX = 50   # hasta dónde llega el campo de antigüedad

# El impuesto sobre nóminas lo fija cada congreso local en su ley de hacienda, y la plataforma todavía no tiene cotejada
# ninguna: por eso el selector solo ofrece tasas para que el lector ponga la de su estado, sin decir de quién es cada una.
ISN_OPCIONES = [0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
ISN_PEND = 'isn-tasas-estatales'
PREGUNTA = '¿Cuánto le cuesta a una empresa contratar a una persona?'


def _vac_dias(D, anios):
    """Días de vacaciones del año de servicios (LFT, art. 76): la tabla es la del simulador laboral, que llega en D['vac']."""
    a = min(len(D['vac']), max(1, int(anios or 1)))
    return D['vac'][a - 1]


def datos(base):
    """Extrae de `base['calculadora_civica']` los parámetros oficiales vigentes."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cc_laboral
    import cc_ticket
    dt = cc_ticket.datos_js(base)
    pat = dict(dt['pat'])
    info_pct = 5.0
    imss_ramos = []
    for r in pat['ramos']:
        if 'INFONAVIT' in r['ramo'].upper():
            info_pct = float(r['pct'])
        else:
            imss_ramos.append(r)
    pat['ramos'] = imss_ramos
    return {
        'uma': dt['par']['uma'],
        'sm': dt['par']['sm'],
        'sub': dt['par']['sub'],
        'tarifa': dt['tarifa'],
        'imss': dt['imss'],
        'patron': pat,
        'infonavitPct': info_pct,
        'vac': [cc_laboral.vac_tabla(k) for k in range(1, ANIOS_MAX + 1)],
        'baseDias': 30,
        'anioDias': 360,
        'fiDias': 365,
    }


def _isr_mensual(D, bruto, es_sm):
    if bruto <= 0 or es_sm:
        return 0.0, 0.0
    ren = D['tarifa'][-1]
    for r in D['tarifa']:
        if r['ls'] is None or bruto <= r['ls']:
            ren = r
            break
    isr = ren['cf'] + max(0.0, bruto - ren['li']) * (ren['pct'] / 100.0)
    sub = 0.0
    if bruto <= D['sub']['tope']:
        sub = D['uma']['mensual'] * (D['sub']['pct'] / 100.0)
    return max(0.0, isr - sub), min(isr, sub)


def _cv_tasa(D, sbc_d, es_sm):
    """Devuelve (pct, rango) de Cesantía y Vejez patrón según la tabla oficial en D['patron']['cv']."""
    cv = D['patron']['cv']
    if es_sm:
        return cv[0]['pct'], cv[0]['rango']
    umas = sbc_d / D['uma']['diaria']
    for r in cv[1:]:
        if r['h'] is None or umas <= r['h']:
            return r['pct'], r['rango']
    return cv[-1]['pct'], cv[-1]['rango']


def calcula(D, x):
    """Calcula el costo patronal mensual (base 30 días / año 360) y anual (×12).
    Gemela exacta de `window.AuditorPatronal.calcula(D, x)` en `cc-patronal.js`."""
    sal_m = float(x.get('salM') or 0)
    if sal_m <= 0:
        return {'error': 'Escribe un salario mensual bruto mayor a cero.'}
    zona = 'fro' if x.get('zona') == 'fro' else 'gen'
    n_emp = max(1, int(x.get('n') or 1))
    anios = max(1, int(x.get('anios') or 1))
    agd = max(15.0, float(x.get('agd') or 15.0))
    pv = max(25.0, float(x.get('pv') or 25.0))
    rt_pct = float(x.get('rt') or 0) if float(x.get('rt') or 0) > 0 else D['patron']['rt'][0]['pct']
    isn_pct = max(0.0, float(x.get('isn') or 0.0))
    escalon = bool(x.get('escalon', False))

    d = D['baseDias']  # 30 días (año comercial 360)
    sd = sal_m / d
    sm_d = D['sm']['frontera_norte'] if zona == 'fro' else D['sm']['general']
    es_sm = sd <= sm_d + 0.01

    vac = _vac_dias(D, anios)
    fi = 1.0 + (agd / D['fiDias']) + ((vac * (pv / 100.0)) / D['fiDias'])
    sbc_d_raw = sd * fi
    tope_d = D['uma']['diaria'] * D['imss']['tope']
    sbc_d = min(sbc_d_raw, tope_d)
    sbc_m = sbc_d * d
    uma_d = D['uma']['diaria']
    exc_d = max(0.0, sbc_d - 3.0 * uma_d)

    # 1. IMSS Patrón
    fija = uma_d * (D['patron']['fija'] / 100.0) * d
    imss_p_items = [('Cuota fija Enfermedades y Maternidad', round(fija, 2), D['patron']['fijaLey'])]
    imss_p = fija
    for r in D['patron']['ramos']:
        base_m = exc_d * d if r['base'] == 'excedente_3_uma' else sbc_m
        m = base_m * (r['pct'] / 100.0)
        imss_p += m
        imss_p_items.append((r['ramo'], round(m, 2), r['ley']))
    rt_m = sbc_m * (rt_pct / 100.0)
    imss_p += rt_m
    imss_p_items.append(('Riesgos de trabajo (%.5g %%)' % rt_pct, round(rt_m, 2), D['patron']['rtLey']))

    cv_pct, cv_rango = _cv_tasa(D, sbc_d, es_sm and not escalon)
    cv_m = sbc_m * (cv_pct / 100.0)
    imss_p += cv_m
    imss_p_items.append(('Cesantía y vejez patrón (%.3f %%, %s)' % (cv_pct, cv_rango), round(cv_m, 2), D['patron']['cvLey']))

    # 2. IMSS Obrero (art. 36 LSS: en salario mínimo lo absorbe el patrón)
    imss_o = 0.0
    for r in D['imss']['ramos']:
        base_m = exc_d * d if r['base'] == 'excedente_3_uma' else sbc_m
        imss_o += base_m * (r['pct'] / 100.0)
    imss_o_patron = imss_o if es_sm else 0.0
    imss_o_trab = 0.0 if es_sm else imss_o

    # 3. INFONAVIT 5 % sobre SBC
    infonavit = sbc_m * (D['infonavitPct'] / 100.0)

    # 4. Prestaciones mensualizadas (aguinaldo y prima vacacional)
    ag_m = (sd * agd) / 12.0
    pv_m = (sd * vac * (pv / 100.0)) / 12.0
    presta_m = ag_m + pv_m

    # 5. ISN estatal sobre erogaciones pagadas (salario + prestaciones mensualizadas)
    isn_m = (sal_m + presta_m) * (isn_pct / 100.0)

    # 6. ISR del trabajador (art. 96 LISR: sin retención en 1 salario mínimo)
    isr_m, sub_m = _isr_mensual(D, sal_m, es_sm)
    neto_m = max(0.0, sal_m - isr_m - imss_o_trab)

    costo_m = sal_m + imss_p + imss_o_patron + infonavit + isn_m + presta_m
    seg_social_total = imss_p + imss_o_patron + imss_o_trab + infonavit
    impuestos_total = isr_m + isn_m

    return {
        'salM': round(sal_m, 2),
        'sd': round(sd, 2),
        'esSm': es_sm,
        'fi': round(fi, 6),
        'sbcD': round(sbc_d, 2),
        'sbcM': round(sbc_m, 2),
        'imssP': round(imss_p, 2),
        'imssPItems': imss_p_items,
        'imssO': round(imss_o, 2),
        'imssOPatron': round(imss_o_patron, 2),
        'imssOTrab': round(imss_o_trab, 2),
        'infonavit': round(infonavit, 2),
        'agM': round(ag_m, 2),
        'pvM': round(pv_m, 2),
        'prestaM': round(presta_m, 2),
        'isnM': round(isn_m, 2),
        'isrM': round(isr_m, 2),
        'subM': round(sub_m, 2),
        'netoM': round(neto_m, 2),
        'costoM': round(costo_m, 2),
        'costoAnual': round(costo_m * 12.0, 2),
        'costoPlantillaM': round(costo_m * n_emp, 2),
        'costoPlantillaAnual': round(costo_m * 12.0 * n_emp, 2),
        'n': n_emp,
        'segSocial': round(seg_social_total, 2),
        'impuestos': round(impuestos_total, 2),
        'sobrecostoPct': round(((costo_m - sal_m) / sal_m) * 100.0, 1),
        'cvPct': cv_pct,
        'cvRango': cv_rango,
    }


def pendientes():
    """Lo que la calculadora no puede afirmar: la tasa del impuesto sobre nóminas de cada estado."""
    import pendientes as pe
    return [{'id': ISN_PEND, 'tema': 'Trabajo y nómina',
             'que': 'La tasa y la base del impuesto sobre nóminas de cada entidad federativa',
             'porque': ('Cada congreso local las fija en su ley de hacienda o en su código fiscal, y pueden cambiar cada año. La plataforma todavía no '
                        'tiene cotejada ninguna de esas leyes con su huella: por eso la calculadora no dice qué tasa cobra cada estado y deja que la '
                        'persona escriba la suya.'),
             'responsable': pe.PLATAFORMA, 'enlace': 'https://www.ordenjuridico.gob.mx/', 'enlace_txt': 'Orden Jurídico Nacional, legislación de las entidades',
             'aparece': [(ARCHIVO, 'Calculadora Cívica · Costo patronal real'),
                         ('auditoria-empleo-formal-costo-patronal.html', 'Auditoría en imágenes · Empleo formal y costo patronal')]}]


def bloque(base):
    """HTML autónomo de la Calculadora de Costo Patronal Real (sin emojis). Ninguna cifra oficial se escribe aquí: los tres
    escenarios, las clases de riesgo y las leyes salen de base['calculadora_civica']."""
    import cc_laboral
    C = base['calculadora_civica']
    D = datos(base)
    P, ip = C['parametros'], C['imss_patronal']
    sm_g = round(D['sm']['general'] * D['baseDias'], 2)
    sm_f = round(D['sm']['frontera_norte'] * D['baseDias'], 2)
    sub_t = round(D['sub']['tope'], 2)
    rt_ops = ''.join('<option value="%s"%s>Clase %s (%s %%)</option>' % (c['pct'], ' selected' if i == 0 else '', esc(c['id']), c['pct'])
                     for i, c in enumerate(D['patron']['rt']))
    isn_ops = ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if not v else '', 'Sin tasa elegida (0 %)' if not v else '%g %%' % v)
                      for v in ISN_OPCIONES)
    datos_json = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
    liga = lambda u, t: '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (esc(u, quote=True), esc(t))
    fuentes = ''.join('<li>%s</li>' % x for x in (
        liga(ip['url'], ip['fuente']), liga(ip['decreto_url'], 'Decreto del DOF 16-12-2020: la tabla de cesantía y vejez, año por año'),
        liga(cc_laboral.LFT['url'], cc_laboral.LFT['tx']), esc(P['salario_minimo']['fuente']), esc(P['uma']['fuente']),
        esc(P['subsidio_empleo']['fuente']), esc(C['tarifa_mensual']['ley'])))
    return ("""<div class="cpat" id="cpPatRaiz">
  <section class="cp-cab" aria-labelledby="cpPatTit">
    <p class="cp-kicker">Calculadora Cívica · simulador</p>
    <h2 class="cp-grande" id="cpPatTit">¿Cuánto cuesta en realidad una plaza formal?</h2>
    <p class="cp-txt">Escribe el salario y la calculadora separa, en mes de <b>%(dias)s días</b> (año de %(anio)s), lo que desembolsa la empresa y lo que recibe la persona: <b>seguridad social, vivienda y retiro</b>, <b>prestaciones de ley</b> e <b>impuestos</b>. Corre en tu navegador: nada se guarda ni se envía.</p>
  </section>

  <form class="cp-form" id="cpPatForm" novalidate>
    <div class="cp-rapido" id="cpPatRapido" role="group" aria-label="Escenarios con cifras oficiales, en un clic">
      <p class="cp-rapido-et">Escenarios con cifras oficiales, en un clic</p>
      <div class="cp-rapido-fila">
        <button type="button" class="cp-rap-btn" data-sal="%(smg)s" data-zona="gen" aria-pressed="true">Salario mínimo general ($%(smg_t)s al mes)</button>
        <button type="button" class="cp-rap-btn" data-sal="%(smf)s" data-zona="fro" aria-pressed="false">Salario mínimo de la frontera norte ($%(smf_t)s al mes)</button>
        <button type="button" class="cp-rap-btn" data-sal="%(sub)s" data-zona="gen" aria-pressed="false">Tope del subsidio para el empleo ($%(sub_t)s al mes)</button>
      </div>
    </div>

    <div class="cp-grid">
      <div class="cp-campo"><label for="cpSal">Salario mensual bruto (%(dias)s días, en pesos)</label><input id="cpSal" type="number" inputmode="decimal" min="1" step="0.01" value="%(smg)s" required></div>
      <div class="cp-campo"><label for="cpN">Número de personas con ese salario</label><input id="cpN" type="number" inputmode="numeric" min="1" max="5000" step="1" value="1"></div>
      <div class="cp-campo"><label for="cpZona">Zona del salario mínimo</label><select id="cpZona"><option value="gen">Resto del país</option><option value="fro">Zona Libre de la Frontera Norte</option></select></div>
      <div class="cp-campo"><label for="cpRt">Prima de riesgos de trabajo (prima media de la clase)</label><select id="cpRt">%(rt)s</select></div>
      <div class="cp-campo"><label for="cpIsn">Impuesto sobre nóminas de tu estado</label><select id="cpIsn" aria-describedby="cpIsnNota">%(isn)s</select></div>
      <div class="cp-campo"><label for="cpAnios">Antigüedad en años (define los días de vacaciones)</label><input id="cpAnios" type="number" inputmode="numeric" min="1" max="%(amax)s" step="1" value="1"></div>
    </div>
    <p class="cp-nota" id="cpIsnNota">La tasa del impuesto sobre nóminas la fija cada congreso local y aquí no está cotejada <span class="est-chip est-pendiente" data-pend="%(pend)s">pendiente</span>: elige la de tu estado. Sin tasa elegida, ese renglón sale en cero y el costo real es mayor.</p>

    <label class="cp-check"><input type="checkbox" id="cpEscalon"> <span>En un salario mínimo, calcular la cesantía y vejez con el renglón que le toca al salario ya integrado, y no con el de «1.00 salario mínimo» (la otra lectura de la tabla)</span></label>
    <p class="cp-acciones"><button type="submit" class="cp-btn">Calcular el costo de la plaza</button></p>
  </form>

  <section class="cp-res" id="cpPatRes" aria-live="polite" hidden></section>

  <details class="cp-plega" id="cpPatComo">
    <summary>Cómo se calcula, lo que supone y sus fuentes</summary>
    <div class="cp-plega-cuerpo">
      <ul>
        <li><b>Las cuotas son de la ley</b> <span class="est-chip est-oficial">oficial</span> <b>y el resultado es una cuenta nuestra</b> <span class="est-chip est-derivado">auditada</span>: no es la liquidación del SUA ni la de tu contador, y no es asesoría.</li>
        <li><b>Mes de %(dias)s días y año de %(anio)s.</b> El salario diario es el mensual entre %(dias)s. El salario base de cotización suma al salario diario la parte diaria del aguinaldo y de la prima vacacional, que sí se reparten entre %(fi)s días; el Seguro Social cobra en realidad por los días naturales de cada mes.</li>
        <li><b>Prestaciones mínimas de la Ley Federal del Trabajo</b>: aguinaldo de quince días (art. 87), vacaciones según la antigüedad (art. 76) y prima vacacional de veinticinco por ciento (art. 80), repartidos en doce meses. Un contrato con más prestaciones cuesta más.</li>
        <li><b>Con un salario mínimo</b>, no se retiene ISR y la cuota obrera la paga el patrón: %(art36)s Por eso esa cuota se suma al costo de la plaza.</li>
        <li><b>La cesantía y vejez patronal sube cada primero de enero hasta 2030.</b> %(cv)s La casilla de arriba enseña las dos lecturas de su primer renglón cuando el salario integrado rebasa el mínimo; la calculadora no elige cuál aplica el Instituto.</li>
        <li><b>Riesgos de trabajo</b>: se ofrece la prima media de cada clase. %(rtley)s</li>
        <li><b>El ISR es una retención aproximada</b>, con la tarifa mensual y el subsidio para el empleo, como si el salario fuera todo el ingreso del mes.</li>
        <li><b>El impuesto sobre nóminas</b> se aplica aquí al salario más la provisión mensual de aguinaldo y prima vacacional: es un supuesto nuestro, porque cada estado define su base.</li>
        <li><b>Lo que no incluye</b>: reparto de utilidades, horas extra, vales, bonos, el costo de un despido ni las obligaciones de cada contrato.</li>
      </ul>
      <p class="cp-fu-t">Documentos</p>
      <ul class="cp-fu">%(fuentes)s</ul>
    </div>
  </details>
  <script type="application/json" id="cpPatDatos">%(json)s</script>
</div>""" % {'dias': D['baseDias'], 'anio': D['anioDias'], 'fi': D['fiDias'], 'smg': sm_g, 'smg_t': format(sm_g, ',.2f'), 'smf': sm_f,
              'smf_t': format(sm_f, ',.2f'), 'sub': sub_t, 'sub_t': format(sub_t, ',.2f'), 'rt': rt_ops, 'isn': isn_ops, 'amax': ANIOS_MAX,
              'pend': ISN_PEND, 'art36': esc(ip['art36']), 'cv': esc(ip['cesantia_2026']['ley']), 'rtley': esc(ip['riesgo_trabajo']['ley']),
              'fuentes': fuentes, 'json': datos_json})


def construir(base, ref):
    return bloque(base)


def prueba():
    """Comprueba que Python y JavaScript producen resultados idénticos."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import auditorias
    D = datos(auditorias.db())
    casos = [
        {'salM': round(D['sm']['general'] * 30.0, 2), 'zona': 'gen', 'n': 1, 'anios': 1, 'rt': 0.5, 'isn': 3.0, 'escalon': False},
        {'salM': round(D['sm']['general'] * 30.0, 2), 'zona': 'gen', 'n': 5, 'anios': 1, 'rt': 0.5, 'isn': 3.0, 'escalon': True},
        {'salM': round(D['sm']['frontera_norte'] * 30.0, 2), 'zona': 'fro', 'n': 1, 'anios': 3, 'rt': 1.13065, 'isn': 3.0, 'escalon': False},
        {'salM': 18000.0, 'zona': 'gen', 'n': 1, 'anios': 1, 'rt': 0.54355, 'isn': 4.0, 'escalon': False},
        {'salM': 45000.0, 'zona': 'gen', 'n': 10, 'anios': 6, 'rt': 2.5984, 'isn': 3.0, 'escalon': False},
    ]
    py = [[r['costoM'], r['netoM'], r['imssP'], r['imssOPatron'], r['infonavit'], r['isnM'], r['isrM'], r['prestaM']]
          for r in (calcula(D, c) for c in casos)]
    js = os.path.join(RAIZ, 'assets', 'auditor', 'js', 'cc-patronal.js')
    prog = ("global.window={};global.document={getElementById:function(){return null}};require(%s);"
            "var D=%s;console.log(JSON.stringify(%s.map(function(x){var r=window.AuditorPatronal.calcula(D,x);"
            "return [r.costoM,r.netoM,r.imssP,r.imssOPatron,r.infonavit,r.isnM,r.isrM,r.prestaM];})));"
            % (json.dumps(js), json.dumps(D), json.dumps(casos)))
    out = json.loads(subprocess.run(['node', '-e', prog], check=True, capture_output=True, text=True).stdout)
    for i, (a, b) in enumerate(zip(py, out)):
        if any(abs(x - y) > 0.02 for x, y in zip(a, b)):
            raise SystemExit('cc_patronal: caso %d difiere: py=%s js=%s' % (i, a, b))
    print('cc_patronal: %d casos idénticos en Python y JavaScript (base 30/360 días)' % len(casos))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
