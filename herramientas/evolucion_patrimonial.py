#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analizador de Evolución Patrimonial (Ronda 103, 19-12-2026, encargo del autor).

Aplicación del Modo Inspector (apartados.INSP_NATIVAS['insppatrimonial']): la persona captura, o pega como texto, los
rubros PÚBLICOS de dos declaraciones patrimoniales de un mismo cargo (la inicial o anterior y la de modificación o de
conclusión) y la herramienta hace tres cuentas en el navegador:

  1. La variación neta del patrimonio declarado (bienes menos adeudos) frente a los ingresos netos del periodo.
  2. La remuneración anual neta del cargo frente al tope del artículo 127 constitucional, que es un tope a la
     REMUNERACIÓN, nunca al patrimonio: son dos cuentas distintas y no se mezclan.
  3. La liga para cruzar una empresa de la declaración de intereses con el padrón de contrapartes (lista 69-B,
     sancionados), solo personas morales.

Reglas que no se rompen:
- **Nada se sube ni se guarda**: ni un campo va a un servidor, a la dirección de la página ni al navegador.
- **No hay campo para el nombre de nadie**, y lo que el lector pega nunca se vuelve a pintar: solo sus sumas.
- **Ninguna cifra oficial se escribe aquí**: el tope y los escenarios de un clic salen de `comparador_salarial` de la
  base (el Anexo 23 del PEF), y solo los cargos cuya remuneración anual es `oficial`. Las reglas salen de
  `docs/patrimonial/declaraciones.json`, que escribe `anclar_declaraciones.py` recortando cada cita de su PDF.
- **El resultado es una señal aritmética (`derivado`)**: nunca se dice «enriquecimiento ilícito» como conclusión ni
  se acusa a nadie. Quién pide la aclaración y quién investiga lo dice la LGRA (arts. 30, 36 y 37).
- `calcula()` y `lee()` son gemelas de `assets/auditor/js/evolucion-patrimonial.js` (`--prueba`).
"""
import html
import json
import os
import re
import subprocess
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape

ARCHIVO = 'herramienta-inspector-patrimonial.html'
TITULO = 'Analizador de evolución patrimonial'
ESTILOS = ['evolucion-patrimonial.css']
SCRIPTS = ['evolucion-patrimonial.js']
BASE = os.path.join(RAIZ, 'docs', 'patrimonial', 'declaraciones.json')
PADRON = 'herramienta-inspector-padron.html'
PEND = 'patrimonial-interconexion-pdn'
ANIOS_MAX = 40
AVISO = 'Solo versiones públicas oficiales; análisis aritmético orientativo, no sustituye a un órgano interno de control (OIC), a la ASF ni a un juez.'
# Las preguntas del banco del Auditor que abren esta herramienta (preguntas_auditor.json).
PREGUNTA = '¿Cómo reviso la evolución patrimonial de un servidor público?'
PREGUNTA_PUERTAS = '¿Dónde consulto las declaraciones patrimoniales de los funcionarios?'

# Los cuatro rubros que se capturan de cada declaración: (clave, rótulo, ayuda).
RUBROS = [
    ('inm', 'Inmuebles', 'Suma del valor declarado de casas, departamentos y terrenos'),
    ('veh', 'Vehículos', 'Suma del valor declarado de automóviles, camionetas y motocicletas'),
    ('inv', 'Inversiones y cuentas', 'Saldos declarados de cuentas bancarias, fondos, valores y ahorro'),
    ('ade', 'Adeudos', 'Saldo declarado de créditos, hipotecas y préstamos'),
]
# Cómo reconoce el lector de texto cada renglón pegado (sin acentos, en minúsculas). El orden importa: un «crédito
# hipotecario» es un adeudo antes que un inmueble. Lo usan lee() y su gemela del navegador, que lo recibe en #evpDatos.
LEE = [
    ('ade', r'adeudo|pasivo|credito|hipoteca|prestamo|deuda'),
    ('rem', r'remuneracion|ingreso neto|ingresos netos|sueldo|percepcion'),
    ('inm', r'inmueble|casa|departamento|terreno|predio|local'),
    ('veh', r'vehiculo|automovil|camioneta|motocicleta|auto\b'),
    ('inv', r'inversion|cuenta|ahorro|fondo|afore|valores'),
]
MONTO = r'\$?\s*(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)'

# Las puertas oficiales para consultar una declaración. Solo entran ligas que respondieron al cotejo (AGENTS.md):
# (clave, nombre, qué se consulta ahí, liga).
PUERTAS = [
    ('declaranet', 'DeclaraNet · consulta pública', 'Las declaraciones de las personas servidoras públicas federales, en versión pública',
     'https://servidorespublicos.gob.mx/'),
    ('pdn', 'Plataforma Digital Nacional · Sistema 1 de declaraciones', 'El buscador que reúne las declaraciones de las instituciones federales, estatales y municipales ya conectadas',
     'https://www.plataformadigitalnacional.org/declaraciones'),
    # La Plataforma Nacional de Transparencia rechazó el cotejo automático (19-12-2026, muro de su servidor): va con su
    # nombre y «liga por cotejar», sin dirección y sin el número de fracción, que tampoco está cotejado contra la ley vigente.
    ('pnt', 'Plataforma Nacional de Transparencia · obligaciones de transparencia', 'Cada institución publica ahí las versiones públicas de las declaraciones de su personal', None),
]


def plano(t):
    t = unicodedata.normalize('NFD', str(t).lower())
    return ''.join(c for c in t if unicodedata.category(c) != 'Mn')


def _base():
    return json.load(open(BASE, encoding='utf-8'))


def dato(i):
    return next(x for x in _base()['datos'] if x['id'] == i)


def datos(base):
    """Lo único que recibe el navegador (#evpDatos): el tope y los escenarios de la base, los rubros y las reglas del
    lector de texto. Ninguna cifra se escribe aquí."""
    cs = base['comparador_salarial']
    of = [c for c in cs['cargos'] if c.get('anualEstado') == 'oficial' and isinstance(c.get('anual'), (int, float))]
    pres = next(c for c in of if c['id'] == 'presidencia')
    fu = cs['fuentes'][pres['fuente'].split()[0]]
    return {
        'tope': {'anual': pres['anual'], 'cargo': pres['cargo'], 'concepto': pres['anualConcepto'], 'fuente': fu['corto'], 'pagina': pres['pagina'], 'url': fu['url']},
        'presets': [{'id': c['id'], 'cargo': c['cargo'], 'anual': c['anual'], 'concepto': c['anualConcepto'],
                     'fuente': '%s, %s' % (cs['fuentes'][c['fuente'].split()[0]]['corto'], c['pagina'])} for c in of],
        'rubros': [[k, n] for k, n, _a in RUBROS],
        'lee': [[k, rx] for k, rx in LEE],
        'monto': MONTO,
        'aniosMax': ANIOS_MAX,
        'padron': PADRON,
    }


def _n(v):
    try:
        return max(0.0, float(v or 0))
    except (TypeError, ValueError):
        return 0.0


def calcula(D, x):
    """Las tres cuentas. Gemela exacta de window.EvolucionPatrimonial.calcula(D, x)."""
    a, b = x.get('a') or {}, x.get('b') or {}
    A = {k: _n(a.get(k)) for k, _n2 in D['rubros']}
    B = {k: _n(b.get(k)) for k, _n2 in D['rubros']}
    rem, otros = _n(x.get('rem')), _n(x.get('otros'))
    anios = min(D['aniosMax'], max(1, int(_n(x.get('anios')) or 1)))
    if not (sum(A.values()) + sum(B.values())):
        return {'error': 'Escribe al menos un rubro de las dos declaraciones.'}
    bien_a, bien_b = A['inm'] + A['veh'] + A['inv'], B['inm'] + B['veh'] + B['inv']
    pat_a, pat_b = bien_a - A['ade'], bien_b - B['ade']
    var = pat_b - pat_a
    ing_cargo = rem * anios
    ing = ing_cargo + otros
    dif = var - ing
    tope = D['tope']['anual']
    return {
        'bienA': round(bien_a, 2), 'bienB': round(bien_b, 2), 'adeA': round(A['ade'], 2), 'adeB': round(B['ade'], 2),
        'patA': round(pat_a, 2), 'patB': round(pat_b, 2), 'var': round(var, 2),
        'rubros': [[k, round(B[k] - A[k], 2)] for k, _n2 in D['rubros']],
        'anios': anios, 'ingCargo': round(ing_cargo, 2), 'otros': round(otros, 2), 'ing': round(ing, 2),
        'dif': round(dif, 2),
        # La señal: 'sin' (faltan los ingresos), 'cabe' (el aumento no rebasa los ingresos) o 'rebasa'.
        'senal': 'sin' if ing <= 0 else ('rebasa' if dif > 0 else 'cabe'),
        'prop': round(var / ing * 100, 1) if ing > 0 else None,
        'rem': round(rem, 2), 'tope': tope,
        'remPct': round(rem / tope * 100, 1) if rem > 0 else None,
        'remRebasa': (rem > tope) if rem > 0 else None,
    }


def lee(D, texto):
    """Lee renglones pegados de una versión pública («Inmuebles: $1,200,000»): cada renglón se asigna a un rubro por
    sus palabras y aporta su último monto. Devuelve las sumas por rubro, cuántos renglones leyó y cuántos traían un
    monto que no supo dónde poner. Gemela de window.EvolucionPatrimonial.lee(D, texto)."""
    out = {k: 0.0 for k, _rx in D['lee']}
    leidos = sin = 0
    for ren in str(texto or '').split('\n'):
        ms = re.findall(D['monto'], ren)
        if not ms:
            continue
        v = float(ms[-1].replace(',', ''))
        p = plano(ren)
        k = next((k for k, rx in D['lee'] if re.search(rx, p)), None)
        if k is None:
            sin += 1
            continue
        out[k] += v
        leidos += 1
    return dict({k: round(v, 2) for k, v in out.items()}, leidos=leidos, sin=sin)


def pendientes():
    """Lo que la plataforma todavía no puede afirmar: qué entidades y municipios ya publican sus declaraciones en la
    Plataforma Digital Nacional."""
    import pendientes as pe
    return [{'id': PEND, 'tema': 'Rendición de cuentas',
             'que': 'El corte de interconexión al Sistema de evolución patrimonial y de declaración de intereses de la Plataforma Digital Nacional, por entidad federativa y por municipio',
             'porque': ('La Ley General de Responsabilidades Administrativas pone ese sistema en la Plataforma Digital Nacional, que lleva la Secretaría Ejecutiva del Sistema '
                        'Nacional Anticorrupción. La plataforma todavía no ha archivado, con su huella, un corte oficial que diga qué gobiernos ya publican ahí sus declaraciones: '
                        'mientras no lo tenga, no afirma ningún porcentaje ni dice que un estado o un municipio esté o no conectado.'),
             'responsable': pe.PLATAFORMA, 'enlace': 'https://www.sesna.gob.mx/', 'enlace_txt': 'Secretaría Ejecutiva del Sistema Nacional Anticorrupción',
             'aparece': [(ARCHIVO, 'Modo Inspector · Analizador de evolución patrimonial'),
                         ('radar-estado-de-cuenta.html', 'Estado de cuenta administrativo')]}]


def _cita(i, abre=False):
    x, F = dato(i), _base()['fuentes']
    f = F[x['fuente']]
    return ('<details class="evp-cita"%s><summary><b>%s, %s.</b> %s <span class="est-chip est-oficial">oficial</span></summary>'
            '<blockquote>«%s»</blockquote><p class="evp-chico"><a href="%s" target="_blank" rel="noopener noreferrer">%s</a>, %s.</p></details>') % (
                ' open' if abre else '', esc(f['nombre']), esc(x['articulo']), esc(x['concepto']), esc(x['cita']), esc(f['url'], quote=True), esc(f['nombre']), esc(f['publicacion']))


def puertas(con_analizador=True, titulo='h3'):
    """El bloque compacto «Rendición de cuentas y declaraciones patrimoniales»: lo llevan esta página, el estado de cuenta
    administrativo y la página de administración pública de cada portal del Planisferio. Sin cifras: ligas oficiales que
    respondieron al cotejo, la regla de publicidad con su artículo y lo que sigue pendiente."""
    p, f = dato('publicidad'), _base()['fuentes']['LGRA']
    filas = ''.join(('<li><a href="%s" target="_blank" rel="noopener noreferrer">%s</a><span>%s</span></li>' % (esc(u, quote=True), esc(n), esc(q))) if u
                    else ('<li><b>%s</b><span>%s · liga por cotejar</span></li>' % (esc(n), esc(q))) for _k, n, q, u in PUERTAS)
    if con_analizador:
        filas += '<li><a href="%s">%s</a><span>Compara dos declaraciones públicas de un mismo cargo, en tu navegador: nada se sube ni se guarda</span></li>' % (ARCHIVO, esc(TITULO))
    return ('<section class="evp-puertas" aria-label="Rendición de cuentas y declaraciones patrimoniales">'
            '<%(h)s class="evp-puertas-t">Rendición de cuentas y declaraciones patrimoniales</%(h)s>'
            '<p class="evp-puertas-x">Las declaraciones patrimoniales y de intereses son públicas, salvo los rubros que afecten la vida privada o los datos personales '
            '(<a href="%(url)s" target="_blank" rel="noopener noreferrer">%(ley)s</a>, %(art)s) <span class="est-chip est-oficial">oficial</span>. '
            'Las presentan las personas, no las instituciones, y se consultan en su versión pública:</p>'
            '<ul class="evp-puertas-l">%(filas)s</ul>'
            '<p class="evp-puertas-x">Qué estados y municipios ya publican las suyas en la Plataforma Digital Nacional sigue '
            '<span class="est-chip est-pendiente" data-pend="%(pend)s">pendiente</span>: la plataforma no afirma ningún porcentaje mientras no archive el corte oficial.</p>'
            '</section>') % {'h': titulo, 'url': esc(f['url'], quote=True), 'ley': esc(f['nombre']), 'art': esc(p['articulo']), 'filas': filas, 'pend': PEND}


def _campo(pref, k, nombre, ayuda):
    return ('<div class="evp-campo"><label for="evp%s%s">%s</label><input id="evp%s%s" type="number" inputmode="decimal" min="0" step="0.01" placeholder="0.00" aria-describedby="evp%s%sA">'
            '<small id="evp%s%sA">%s</small></div>') % (pref, k, esc(nombre), pref, k, pref, k, pref, k, esc(ayuda))


def bloque(base):
    D = datos(base)
    t = D['tope']
    pres = ''.join('<button type="button" class="evp-rap-btn" data-rem="%s" aria-pressed="false">%s ($%s al año)</button>' % (p['anual'], esc(p['cargo']), format(p['anual'], ',.0f'))
                   for p in D['presets'])
    fu_pres = ''.join('<li><b>%s:</b> %s. %s.</li>' % (esc(p['cargo']), esc(p['concepto']), esc(p['fuente'])) for p in D['presets'])
    col = lambda pref, tit, sub: ('<fieldset class="evp-col"><legend>%s <small>%s</small></legend>%s</fieldset>' % (
        esc(tit), esc(sub), ''.join(_campo(pref, k, n, a) for k, n, a in RUBROS)))
    datos_json = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
    from urllib.parse import quote
    q = lambda p: 'herramienta-inspector-pregunta.html?modo=inspector&amp;q=%s&amp;listo=1' % quote(p)
    return ("""<div class="evp" id="evpRaiz">
  <section class="evp-cab" aria-labelledby="evpTit">
    <p class="evp-kicker">Modo Inspector · rendición de cuentas</p>
    <h2 class="evp-grande" id="evpTit">¿Cuánto cambió el patrimonio declarado frente a los ingresos del cargo?</h2>
    <p class="evp-txt">Captura los rubros <b>públicos</b> de dos declaraciones de un mismo cargo y la herramienta hace la resta. Corre en tu navegador: <b>nada se sube ni se guarda</b>, y no hay campo para el nombre de nadie.</p>
    <p class="evp-aviso" role="note">%(aviso)s</p>
  </section>

  <form class="evp-form" id="evpForm" novalidate>
    <div class="evp-rapido" id="evpRapido" role="group" aria-label="Remuneración anual neta oficial de un cargo, en un clic">
      <p class="evp-rapido-et">Remuneración anual neta oficial, en un clic</p>
      <div class="evp-rapido-fila">%(pres)s</div>
      <p class="evp-chico">Solo llenan la remuneración del cargo, con la cifra del Presupuesto de Egresos. Los bienes y los adeudos los escribes tú, de la declaración que consultaste.</p>
    </div>

    <div class="evp-dos">
      %(col_a)s
      %(col_b)s
    </div>

    <div class="evp-grid">
      <div class="evp-campo"><label for="evpRem">Remuneración anual neta del cargo (pesos)</label><input id="evpRem" type="number" inputmode="decimal" min="0" step="0.01" placeholder="0.00" aria-describedby="evpRemA"><small id="evpRemA">La que declara por su cargo público. Si cambió de un año a otro, escribe el promedio</small></div>
      <div class="evp-campo"><label for="evpAnios">Años entre las dos declaraciones</label><input id="evpAnios" type="number" inputmode="numeric" min="1" max="%(amax)s" step="1" value="1"></div>
      <div class="evp-campo"><label for="evpOtros">Otros ingresos netos declarados en el periodo (pesos)</label><input id="evpOtros" type="number" inputmode="decimal" min="0" step="0.01" placeholder="0.00" aria-describedby="evpOtrosA"><small id="evpOtrosA">Actividad empresarial, rentas, intereses, venta de bienes u otros que la propia declaración haga públicos</small></div>
    </div>

    <details class="evp-plega" id="evpPega">
      <summary>Pegar el texto de una versión pública, en vez de escribir cada rubro</summary>
      <div class="evp-plega-cuerpo">
        <p class="evp-chico">Pega renglones con su concepto y su monto, como «Inmuebles: $1,200,000». El texto se lee aquí mismo, no se envía y no se vuelve a mostrar: solo llena los campos de arriba. <b>Revisa cada cifra antes de calcular</b>: una versión pública puede venir en otro orden.</p>
        <div class="evp-campo"><label for="evpTexto">Texto de la declaración</label><textarea id="evpTexto" rows="6" spellcheck="false" autocomplete="off"></textarea></div>
        <div class="evp-campo"><label for="evpCual">¿De cuál declaración es?</label><select id="evpCual"><option value="A">La inicial o anterior</option><option value="B">La de modificación o de conclusión</option></select></div>
        <p class="evp-acciones"><button type="button" class="evp-btn evp-btn-2" id="evpLee">Leer el texto y llenar los campos</button></p>
        <p class="evp-chico" id="evpLeeEst" aria-live="polite"></p>
      </div>
    </details>

    <p class="evp-acciones"><button type="submit" class="evp-btn">Hacer la cuenta</button> <button type="reset" class="evp-btn evp-btn-2" id="evpLimpia">Limpiar todo</button></p>
  </form>

  <section class="evp-res" id="evpRes" aria-live="polite" hidden></section>

  <section class="evp-cruce" aria-labelledby="evpCruceT">
    <h3 id="evpCruceT">Cruza una empresa de la declaración de intereses</h3>
    <p class="evp-txt">Si la declaración de intereses nombra una empresa, revísala en el padrón de contrapartes: lista 69-B del SAT, sancionados y contratos públicos. <b>Solo empresas</b> (personas morales): de una persona física no se busca nada. Una coincidencia es una señal para revisar, nunca una acusación.</p>
    <form class="evp-cruce-f" id="evpCruce" action="%(padron)s" method="get">
      <div class="evp-campo"><label for="evpEmp">RFC o razón social de la empresa</label><input id="evpEmp" name="q" type="text" autocomplete="off" maxlength="120"></div>
      <button type="submit" class="evp-btn evp-btn-2">Revisarla en el padrón de contrapartes</button>
    </form>
  </section>

  %(puertas)s

  <details class="evp-plega" id="evpComo">
    <summary>Cómo se calcula, lo que no dice y su fundamento legal</summary>
    <div class="evp-plega-cuerpo">
      <ul>
        <li><b>Las cifras que escribes son tuyas y el resultado es una cuenta nuestra</b> <span class="est-chip est-derivado">auditada</span>: patrimonio declarado = inmuebles + vehículos + inversiones y cuentas − adeudos; variación = el de la segunda declaración menos el de la primera; ingresos del periodo = remuneración anual neta × años + otros ingresos declarados.</li>
        <li><b>Lo que la resta no dice.</b> El valor declarado de un bien suele ser el de adquisición, no el de mercado. La cuenta no resta lo que la persona gastó para vivir, así que no mide cuánto pudo ahorrar. Una herencia, una donación, un crédito o la venta de un bien explican un aumento sin que haya nada irregular. Y la versión pública deja fuera rubros protegidos, como los bienes de la pareja o de los dependientes.</li>
        <li><b>Quién decide.</b> Si el patrimonio crece más de lo que explica la remuneración, quien pide la aclaración y, en su caso, investiga es la Secretaría o el órgano interno de control; un delito solo lo declara un juez. Esta herramienta no sustituye a ninguno.</li>
        <li><b>El tope del artículo 127 es a la remuneración, no al patrimonio</b>: se compara la remuneración anual neta del cargo con la de la persona titular del Ejecutivo Federal (%(tcargo)s: $%(tope)s, %(tconcepto)s; %(tfuente)s, %(tpag)s <span class="est-chip est-oficial">oficial</span>). Es la cifra de ese Presupuesto: una remuneración de otro año se compara con el tope de su propio año.</li>
      </ul>
      <p class="evp-fu-t">De dónde salen las remuneraciones de un clic</p>
      <ul class="evp-fu">%(fu_pres)s</ul>
      <p class="evp-fu-t">Lo que dice la ley, palabra por palabra</p>
      %(citas)s
    </div>
  </details>

  <p class="evp-puente"><a class="evp-btn evp-btn-2" href="%(q1)s">Profundizar este tema en el Auditor · Modo Inspector</a></p>
  <script type="application/json" id="evpDatos">%(json)s</script>
</div>""" % {
        'aviso': esc(AVISO), 'pres': pres, 'amax': ANIOS_MAX, 'padron': PADRON,
        'col_a': col('A', 'Declaración inicial o anterior', 'el punto de partida'),
        'col_b': col('B', 'Declaración de modificación o de conclusión', 'el punto de llegada'),
        'puertas': puertas(con_analizador=False),
        'tcargo': esc(t['cargo']), 'tope': format(t['anual'], ',.0f'), 'tconcepto': esc(t['concepto'][0].lower() + t['concepto'][1:]),
        'tfuente': esc(t['fuente']), 'tpag': esc(t['pagina']), 'fu_pres': fu_pres,
        'citas': ''.join(_cita(i) for i in ('obligacion-constitucional', 'obligacion-lgra', 'publicidad', 'plataforma', 'datos-publicos', 'plazos', 'intereses',
                                             'verificacion', 'investigacion', 'aclaracion', 'ocultamiento', 'tope-remuneracion')),
        'q1': q(PREGUNTA), 'json': datos_json})


def construir(base, ref):
    return bloque(base)


def filas_indice():
    """Las filas del buscador de artículos del chat (fundamentos.indice()): (siglas, artículo, qué es, cita, [página, nombre])."""
    b = _base()
    return ([(k, f['nombre'], f['publicacion'], f['url']) for k, f in b['fuentes'].items()],
            [(x['fuente'], x['articulo'], x['concepto'], x['cita'], (ARCHIVO, TITULO)) for x in b['datos']])


def prueba():
    """Las citas siguen en su PDF, palabra por palabra; ninguna cifra oficial de la página viene de fuera de la base; no
    aparece una acusación; y Python y el navegador dan lo mismo en calcula() y en lee()."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import auditorias
    import fiscal_2027 as fb
    b = _base()
    T = {}
    for k, f in b['fuentes'].items():
        ruta = os.path.join(RAIZ, f['archivo'])
        if fb.sha(ruta) != f['sha256']:
            raise SystemExit('evolucion_patrimonial: cambió %s: corre anclar_declaraciones.py y vuelve a cotejar las citas' % f['archivo'])
        T[k] = fb.texto(ruta)
    for x in b['datos']:
        if T[x['fuente']] is not None and fb.norma(x['cita']) not in T[x['fuente']]:
            raise SystemExit('evolucion_patrimonial: la cita de %s ya no está en %s' % (x['id'], x['fuente']))
    base = auditorias.db()
    D = datos(base)
    if D['tope']['anual'] != max(p['anual'] for p in D['presets']):
        raise SystemExit('evolucion_patrimonial: un cargo de la base rebasa la remuneración de la Presidencia: se vuelve a cotejar el Anexo 23')
    # Ningún número de la página viene de fuera: los de la base (cargos y fuentes), los de las citas y los propios de la forma.
    h = bloque(base)
    visible = re.sub(r'<script[^>]*>.*?</script>', ' ', h, flags=re.S)
    visible = re.sub(r'<[^>]+>', ' ', visible)
    ok = set(re.findall(r'\d[\d,]*(?:\.\d+)?', json.dumps(D, ensure_ascii=False) + json.dumps(b, ensure_ascii=False)))
    ok |= {format(p['anual'], ',.0f') for p in D['presets']} | {'1,200,000', '0.00', '1', '69', '127'}
    fuera = sorted(n for n in set(re.findall(r'\d[\d,]*(?:\.\d+)?', visible)) if n.rstrip(',') not in ok and n not in ok)
    if fuera:
        raise SystemExit('evolucion_patrimonial: números que no salen de la base: %s' % fuera)
    js_tx = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'evolucion-patrimonial.js'), encoding='utf-8').read()
    for malo in ('enriquecimiento ilícito', 'corrupto', 'culpable', 'desvío', 'delincuente'):
        if malo in plano_ac(visible) or malo in plano_ac(js_tx):
            raise SystemExit('evolucion_patrimonial: la herramienta no acusa: sobra «%s»' % malo)
    if re.search(r'localStorage|sessionStorage|fetch\(|XMLHttpRequest|sendBeacon|document\.cookie', js_tx):
        raise SystemExit('evolucion_patrimonial: el guion no guarda ni envía nada')
    if AVISO not in html.unescape(h) or 'name="q"' not in h:
        raise SystemExit('evolucion_patrimonial: falta el aviso legal o el cruce con el padrón')
    casos = [
        {'a': {'inm': 1500000, 'veh': 250000, 'inv': 100000, 'ade': 600000}, 'b': {'inm': 1500000, 'veh': 250000, 'inv': 400000, 'ade': 450000}, 'rem': D['presets'][-1]['anual'], 'anios': 1, 'otros': 0},
        {'a': {'inm': 0, 'veh': 0, 'inv': 50000, 'ade': 0}, 'b': {'inm': 4200000, 'veh': 650000, 'inv': 80000, 'ade': 0}, 'rem': 480000, 'anios': 3, 'otros': 120000.5},
        {'a': {'inm': 2000000, 'veh': 0, 'inv': 0, 'ade': 0}, 'b': {'inm': 1000000, 'veh': 0, 'inv': 0, 'ade': 300000}, 'rem': D['tope']['anual'] + 1, 'anios': 2, 'otros': 0},
        {'a': {'inm': 900000}, 'b': {'inm': 950000}, 'rem': 0, 'anios': 0, 'otros': 0},
        {'a': {}, 'b': {}, 'rem': 100, 'anios': 1, 'otros': 0},
    ]
    textos = ['Inmuebles: $1,200,000.00\nVehículo (automóvil): $250,000\nCuenta bancaria 12 meses $80,500.75\nCrédito hipotecario: saldo $600,000\nRemuneración anual neta: $480,000\nFolio 12345 sin concepto\nTexto sin monto',
              'casa habitación 3,000,000\nTerreno 500000\nAdeudo con tarjeta 12,300.10\nAfore 99', '']
    llaves = ['patA', 'patB', 'var', 'ing', 'dif', 'senal', 'prop', 'remPct', 'remRebasa', 'error']
    py = [[calcula(D, c).get(k) for k in llaves] for c in casos] + [lee(D, t) for t in textos]
    js = os.path.join(RAIZ, 'assets', 'auditor', 'js', 'evolucion-patrimonial.js')
    prog = ("global.window={};global.document={getElementById:function(){return null}};require(%s);var E=window.EvolucionPatrimonial,D=%s;"
            "var o=%s.map(function(c){var r=E.calcula(D,c);return %s.map(function(k){return r[k]===undefined?null:r[k];});});"
            "console.log(JSON.stringify(o.concat(%s.map(function(t){return E.lee(D,t);}))));"
            % (json.dumps(js), json.dumps(D), json.dumps(casos), json.dumps(llaves), json.dumps(textos)))
    out = json.loads(subprocess.run(['node', '-e', prog], check=True, capture_output=True, text=True).stdout)
    if json.loads(json.dumps(py)) != out:
        for i, (p, j) in enumerate(zip(json.loads(json.dumps(py)), out)):
            if p != j:
                raise SystemExit('evolucion_patrimonial: el caso %d difiere:\n  py=%s\n  js=%s' % (i, p, j))
    r0, r2 = calcula(D, casos[0]), calcula(D, casos[2])
    if r0['var'] != 450000 or r0['senal'] != 'cabe' or r2['remRebasa'] is not True or calcula(D, casos[1])['senal'] != 'rebasa' or calcula(D, casos[3])['senal'] != 'sin':
        raise SystemExit('evolucion_patrimonial: una cuenta de referencia cambió')
    l0 = lee(D, textos[0])
    if (l0['inm'], l0['veh'], l0['inv'], l0['ade'], l0['rem'], l0['leidos'], l0['sin']) != (1200000.0, 250000.0, 80500.75, 600000.0, 480000.0, 5, 1):
        raise SystemExit('evolucion_patrimonial: el lector de texto cambió: %s' % l0)
    print('evolucion_patrimonial: %d citas en su PDF, %d cuentas y %d lecturas idénticas en Python y JavaScript, sin números de fuera ni acusaciones' % (len(b['datos']), len(casos), len(textos)))
    return 0


def plano_ac(t):
    return str(t).lower()


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(__doc__)
