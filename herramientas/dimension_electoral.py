#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La dimensión electoral del Planisferio (Ronda 99I, 16-12-2026, decisión del autor: se separa de la legislativa).

Qué se elige en cada entidad el día de la jornada: su gubernatura, si toca, sus diputaciones locales, sus ayuntamientos
(o alcaldías), sus sindicaturas, regidurías, concejalías y el cuarto orden de gobierno. **Ninguna cifra se escribe
aquí**: salen de `docs/electoral/cargos-2027-entidades.json`, que `anclar_elecciones_2027.py` lee de la página oficial
del INE (su texto guardado con huella) y cuadra contra los totales del tema «elecciones» del chat.

Lo que NO está y se dice como pendiente: el financiamiento público local que aprueba cada organismo electoral (OPLE)
y la Lista Nominal por entidad. No se toman de la prensa ni de memoria.

Reglas de lectura que van siempre: **más cargos en juego no quiere decir una elección más importante ni más cara**
(depende sobre todo de cuántos municipios tiene el estado), y una entidad que no renueva su congreso o sus
ayuntamientos va en gris como «no se renueva en esta elección», nunca en cero.

Lo leen planisferio.py (las lentes, la ficha y la página de cada portal), pendientes.py y fuentes.py.
"""
import hashlib, html, json, os, re, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, 'docs', 'electoral', 'cargos-2027-entidades.json')
PEND_FIN = 'electoral-financiamiento-local'
PEND_LN = 'electoral-lista-nominal'
LN_URL = 'https://ine.mx/credencial/estadisticas-lista-nominal-padron-electoral/'
PORTAL = ('datos-legislativo-elecciones.html', 'Las elecciones')
# El nombre de cada cargo, en el orden en que se enseña (clave, singular, plural).
CARGOS = [('gub', 'gubernatura', 'gubernaturas'), ('mr', 'diputación local de mayoría relativa', 'diputaciones locales de mayoría relativa'),
          ('rp', 'diputación local de representación proporcional', 'diputaciones locales de representación proporcional'),
          ('pm', 'presidencia municipal', 'presidencias municipales'), ('alc', 'alcaldía', 'alcaldías'), ('sind', 'sindicatura', 'sindicaturas'),
          ('reg', 'regiduría', 'regidurías'), ('conc', 'concejalía', 'concejalías'),
          ('cuarto', 'cargo del cuarto orden de gobierno', 'cargos del cuarto orden de gobierno (juntas municipales o presidencias de comunidad)')]
_B = {}


def _plano(s):
    """El nombre de la entidad en corto, para empatar el del INE con el de la base («Estado de México» y «México»)."""
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^estado de | de zaragoza$| de ocampo$| de ignacio de la llave$', '', re.sub(r'\s+', ' ', s).strip())
    return s


def base():
    if not _B:
        b = json.load(open(RUTA, encoding='utf-8'))
        f = b['fuente']
        txt = open(os.path.join(RAIZ, f['archivo']), encoding='utf-8').read()
        if hashlib.sha256(txt.encode('utf-8')).hexdigest() != f['sha256']:
            raise SystemExit('dimension_electoral: cambió %s; vuelve a correr anclar_elecciones_2027.py' % f['archivo'])
        if len(b['entidades']) != 32:
            raise SystemExit('dimension_electoral: la base no trae a las 32 entidades')
        for k, _s, _p in CARGOS:
            if sum(e[k] for e in b['entidades']) != b['totales'][k]:
                raise SystemExit('dimension_electoral: los cargos «%s» de las entidades no suman el total' % k)
        _B.update(b)
    return _B


def jornada():
    """El día de la jornada, tal como lo tiene cotejado el tema «elecciones» del chat (LGIPE, art. 22)."""
    import asistente_legislativo as al
    return al.legislativo()['t']['elecciones']['ci'][0]['v']


def estados(estados_base):
    """{abbr: {cada cargo, dip, ayu, tot}}. dip y ayu van en None cuando la entidad no los renueva."""
    b = base()
    por = {}
    for e in b['entidades']:
        n = _plano(e['nombre'])
        por[n] = e
    out = {}
    for e in estados_base:
        x = por.get(_plano(e['name']))
        if not x:
            raise SystemExit('dimension_electoral: falta %s en la base del INE' % e['name'])
        dip, ayu = x['mr'] + x['rp'], x['pm'] + x['alc']
        out[e['abbr']] = dict({k: x[k] for k, _s, _p in CARGOS}, dip=dip or None, ayu=ayu or None, tot=sum(x[k] for k, _s, _p in CARGOS))
    if len(out) != 32:
        raise SystemExit('dimension_electoral: no salieron las 32 entidades')
    return out


def total():
    return sum(base()['totales'].values())


def fuente_txt():
    f = base()['fuente']
    return ('%s (<a href="%s">página oficial</a>, consultada el %s; el texto de su sección «Elección Local» va guardado con huella SHA-256 '
            '<code>%s…</code> en <code>%s</code>)') % (html.escape(f['nombre']), html.escape(f['url']), '-'.join(reversed(f['consultado'].split('-'))),
                                                       f['sha256'][:12], f['archivo'])


def pendientes():
    """Para el Registro de pendientes (pendientes.py)."""
    import pendientes as P
    ap = [('planisferio.html?d=electoral', 'Planisferio · dimensión electoral')]
    return [
        {'id': PEND_FIN, 'tema': 'Planisferio · dimensión electoral',
         'que': 'El financiamiento público local de los partidos políticos en cada entidad, para el año de la elección',
         'porque': ('Lo aprueba el organismo público local electoral (OPLE) de cada entidad con la regla de su ley local, y lo publica en su propio portal y en su '
                    'periódico oficial. La plataforma aún no integra esos 32 acuerdos; mientras, no se dice ningún monto.'),
         'responsable': P.PLATAFORMA, 'enlace': base()['fuente']['url'], 'enlace_txt': 'INE, Elecciones 2027 (de ahí se llega a cada proceso local)', 'aparece': ap},
        {'id': PEND_LN, 'tema': 'Planisferio · dimensión electoral',
         'que': 'El Padrón Electoral y la Lista Nominal de cada entidad',
         'porque': ('El INE publica su estadística del Padrón Electoral y de la Lista Nominal por entidad, y la actualiza cada semana; la plataforma aún no la integra con su '
                    'corte y su huella.'),
         'responsable': P.PLATAFORMA, 'enlace': LN_URL, 'enlace_txt': 'INE, estadísticas del Padrón Electoral y la Lista Nominal', 'aparece': ap},
    ]


def chat(estados_base):
    """Para el chat (D.ele, eleEdo() de asistente-charla.js): lo que se elige en cada entidad, con su fuente. Sin cifras propias."""
    E = estados(estados_base)
    f = base()['fuente']
    return {'j': jornada(), 'tot': total(), 'fu': {'tx': f['nombre'], 'url': f['url']}, 'pend': [PEND_FIN, PEND_LN],
            'est': [[a] + [z[k] for k, _s, _p in CARGOS] + [z['tot']] for a, z in sorted(E.items())]}


def nota(filas):
    """Los puntos ciegos de la dimensión, dichos con las cifras de la base."""
    from presupuesto_modulos import chip
    t = sorted(filas, key=lambda x: -x['elT'])
    g = [x for x in filas if x['ele']['gub']]
    sin_d = [x['n'] for x in filas if x['elD'] is None]
    sin_a = [x['n'] for x in filas if x['elA'] is None]
    return ('<b>Más cargos en juego no es una elección más importante ni más cara.</b> %s renueva %s cargos locales %s y %s, %s: la diferencia la hacen sobre todo '
            'sus regidurías, que dependen de cuántos municipios tiene cada estado. <b>La gubernatura no se cuenta por número:</b> %d entidades la renuevan %s, y en el mapa '
            'cuenta como un cargo más. <b>No todas renuevan todo:</b> %s no %s su congreso y %s no %s sus ayuntamientos en esta elección; van en gris, no en cero. '
            '<b>Lo que falta:</b> el financiamiento público local que aprueba cada organismo electoral %s y la Lista Nominal por entidad %s. No los tomamos de la prensa.') % (
        t[0]['n'], format(t[0]['elT'], ','), chip('derivado'), t[-1]['n'], format(t[-1]['elT'], ','),
        len(g), chip('oficial'),
        _y(sin_d), 'renueva' if len(sin_d) == 1 else 'renuevan', _y(sin_a), 'renueva' if len(sin_a) == 1 else 'renuevan',
        chip('pendiente', PEND_FIN), chip('pendiente', PEND_LN))


def _y(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1]


def portal(estados_base, e):
    """Lo que se elige en la entidad: un renglón por cargo, su total, lo pendiente y el marco federal."""
    from presupuesto_modulos import chip
    import capa1
    E = estados(estados_base)
    a, nom = e['abbr'], e['name']
    z = E[a]
    filas = []
    filas.append('<dt>Gubernatura</dt><dd>%s %s</dd>' % ('Sí se renueva en esta elección' if z['gub'] else 'No se renueva en esta elección', chip('oficial')))
    for k, s, p in CARGOS[1:]:
        if z[k]:
            filas.append('<dt>%s</dt><dd><b class="num-tabular">%s</b> %s</dd>' % (p[0].upper() + p[1:], format(z[k], ','), chip('oficial')))
    if z['dip'] is None:
        filas.append('<dt>Diputaciones locales</dt><dd>No renueva su congreso en esta elección %s</dd>' % chip('oficial'))
    if z['ayu'] is None:
        filas.append('<dt>Ayuntamientos</dt><dd>No renueva sus ayuntamientos en esta elección %s</dd>' % chip('oficial'))
    lug = sorted(E, key=lambda b: -E[b]['tot']).index(a) + 1
    op = ' + '.join(format(z[k], ',') for k, _s, _p in CARGOS if z[k])
    p1 = ('<article class="pl-piso"><h3>Lo que se elige en %s el %s</h3><dl class="pl-dl">%s'
          '<dt>Cargos locales en juego</dt><dd><b class="num-tabular">%s</b> %s <small>%s; lugar %d de 32; en el país, %s</small></dd></dl>'
          '<p class="pl-piso-f">%s. El total es la suma de sus renglones: la cuenta es nuestra. Ese mismo día todo el país vota además la Cámara de Diputados federal.</p></article>') % (
              html.escape(nom), jornada(), ''.join(filas), format(z['tot'], ','), chip('derivado'), op, lug, format(total(), ','), fuente_txt())
    p2 = ('<article class="pl-piso"><h3>Lo que todavía no está en la base</h3><dl class="pl-dl">'
          '<dt>Financiamiento público local de los partidos</dt><dd>Lo aprueba su organismo electoral (OPLE) con la regla de su ley local; aún no lo integramos %s</dd>'
          '<dt>Padrón Electoral y Lista Nominal</dt><dd>Los publica el INE por entidad; aún no los integramos con su corte %s</dd></dl>'
          '<p class="pl-piso-f">Mientras no entren con su documento, no decimos ningún monto ni ningún conteo.</p></article>') % (
              chip('pendiente', PEND_FIN), chip('pendiente', PEND_LN))
    ciego = ('<p class="pl-dim-nota"><b>Lo que estas cifras no dicen.</b> Son los cargos que se eligen, no lo que cuesta la elección ni cuánta gente vota. '
             'Más cargos en juego no quiere decir una elección más importante: depende sobre todo de cuántos municipios tiene el estado. '
             'Las candidaturas, los resultados y las impugnaciones no están aquí.</p>')
    ir = ('<p class="pl-ficha-ir"><a href="planisferio.html?d=electoral&amp;e=%s">Lo que se elige en los 32 estados, en el mapa ➔</a> '
          '<a href="%s">%s: el calendario y las reglas ➔</a></p>') % (a, PORTAL[0], PORTAL[1])
    return '<div class="pl-pisos">%s%s</div>%s%s%s' % (p1, p2, capa1.bloque('electoral', 'El marco federal de las elecciones'), ciego, ir)
