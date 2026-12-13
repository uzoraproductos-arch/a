# -*- coding: utf-8 -*-
"""Costo Ambiental › el Observatorio Ambiental (Ronda 84, 12-12-2026).

La portada de la herramienta (herramienta-ambiente.html) deja de ser la lista
de «las 6 aplicaciones» y pasa a ser una estación en cuatro pestañas, con el
mismo molde del Observatorio de Megaobras (mo_observatorio.py: sus pestañas,
su filtro en 3 vías, su banda de Auditorías en imágenes y sus botones al
Auditor). **No trae cifras propias ni copia ninguna cuenta**: cada pestaña
lleva entero el bloque de su aplicación (el mismo construir() de am_reloj,
am_ticket, am_pib, am_inversion, am_auditor y crisis_ambientales, que siguen
vivas en su página) y el cruce con los proyectos del mapa ambiental
(am_basura.OBRAS_MAPA).

Cada aplicación conserva su raíz y su guion; ninguna repite un id de otra
(revisa() lo comprueba: si dos chocan, la generación se detiene).
"""
import re

import am_auditor
import am_basura
import am_inversion
import am_pib
import am_reloj
import am_ticket
import crisis_ambientales
import mo_observatorio as ob

ARCHIVO = 'herramienta-ambiente.html'
TITULO = 'Observatorio Ambiental'
ESTILOS = ['puerta.css', 'am-reloj.css', 'am-ticket.css', 'am-pib.css', 'am-inversion.css', 'am-auditor.css', 'crisis.css',
           'mo-observatorio.css']
SCRIPTS = ['am-reloj.js', 'am-ticket.js', 'am-pib.js', 'am-inversion.js', 'am-auditor.js', 'crisis.js', 'mo-observatorio.js',
           'filtros3.js']

# (ancla, nombre, trazo de auditor_bento.TRAZOS, frase)
PESTANAS = [
    ('pulso', 'Pulso y reloj ambiental', 'barra', 'El daño que corre mientras lees y un año en veinte segundos'),
    ('factura', 'Tu factura ambiental', 'factura', 'Lo que ya te cargaron a tu nombre'),
    ('presupuesto', 'Presupuesto, PIB y crisis', 'panel', 'El crecimiento real, la inversión y las crisis'),
    ('mapa', 'Auditor, megaobras y mapa', 'mapa', 'Órgano por órgano y proyecto por proyecto'),
]

# Las preguntas de los dos botones al Auditor: deben estar en el banco (preguntas_auditor.json).
PREGUNTA_AMBIENTAL = 'Mi estado de cuenta ambiental'
PREGUNTA_INSPECTOR = 'Auditor ambiental'

# Ronda 95: el puente de cada vista (clave de la pestaña o de la sub-vista, modo, pregunta del banco, frase, trazo).
PUENTE_CTX = [
    ('pulso', 'ambientalista', 'El reloj del daño ambiental', 'El ritmo del daño, con el documento de cada cifra', 'hoja'),
    ('factura', 'ambientalista', PREGUNTA_AMBIENTAL, 'Tu parte del daño ambiental, con sus fuentes', 'hoja'),
    ('pib', 'ambientalista', '¿Cuánto del crecimiento es real?', 'El crecimiento, descontado el daño ambiental', 'hoja'),
    ('inversion', 'ambientalista', 'Simulador de inversión ambiental', 'Lo que alcanzaría si se invirtiera en el ambiente', 'hoja'),
    ('crisis', 'ambientalista', 'Crisis ambientales', 'Las investigaciones, ficha por ficha', 'hoja'),
    ('auditor', 'inspector', PREGUNTA_INSPECTOR, 'El presupuesto de cada órgano y lo que observó la ASF', 'lupa'),
    ('proyectos', 'ambientalista', 'Muéstrame el mapa de obras con alerta ambiental por estado', 'Las obras con alerta ambiental, entidad por entidad', 'hoja'),
]

MEGAOBRAS = 'herramienta-megaobras.html#ambiental'
PL_AMBIENTAL = 'planisferio.html?d=ambiental'


def revisa(bloques):
    vistos = {}
    for nombre, h in bloques:
        for i in re.findall(r'\bid="([^"]+)"', h):
            if i in vistos and vistos[i] != nombre:
                raise SystemExit('am_observatorio.py: el id «%s» está en %s y en %s' % (i, vistos[i], nombre))
            vistos[i] = nombre


def _cruce(sm):
    """Los proyectos del mapa ambiental, con el filtro en 3 vías: por quién paga, por tipo de proyecto y por texto."""
    megas = {o['id'] for o in sm['obras']}
    tipos = []
    filas = []
    for x in am_basura.OBRAS_MAPA:
        if (x['tipo'], x['tipoNom']) not in tipos:
            tipos.append((x['tipo'], x['tipoNom']))
        p = [x['paga']] + (['mega'] if x['id'] in megas else [])
        filas.append(ob.amb_ficha(x, x['nombre'], ' data-f3-item data-tipo="%s" data-p="%s"' % (ob.esc(x['tipo']), ' '.join(p))))
    return (
        '<section class="mob-sec" aria-labelledby="mobCruceTit"><h2 class="mob-sec-tit" id="mobCruceTit">Los proyectos con alerta ambiental</h2>'
        '<p class="mob-lead">Megaobras, obras hidráulicas y proyectos privados que la base sigue por su huella ambiental: su ecosistema, su alerta, '
        'el estado de su permiso, quién lo paga y dónde está. Toca una entidad para abrir su portal del Planisferio.</p>'
        '%s<ol class="mob-ambs" id="mobCruce">%s</ol>'
        '<p class="mob-nota">Una alerta ambiental es una señal para revisar, no una sanción: la sanción la decide la autoridad ambiental. '
        'Solo el gasto público se suma en las cuentas de la plataforma; la inversión privada se dice con su nombre.</p></section>'
        % (ob.filtro3('mobCruce', 'proyectos',
                      [('publico', 'Gasto público'), ('privado', 'Inversión privada'), ('mega', 'Megaobras del Observatorio')],
                      [('tipo', 'Tipo de proyecto', tipos)],
                      'busca un proyecto, un estado o un ecosistema'), ''.join(filas)))


def temprano():
    # #aa-<órgano> es del Auditor ambiental y #g=… del simulador del PIB: abren su pestaña.
    return ob.temprano_de(PESTANAS, {'aa-': 'mapa', 'g=': 'presupuesto'})


def construir(base, ref):
    import auditorias
    sm = base['simulador_megaobras']
    reloj = am_reloj.construir(base, ref)
    ticket = am_ticket.construir(base, ref)
    pib = am_pib.construir(base, ref)
    inversion = am_inversion.construir(base, ref)
    auditor = am_auditor.construir(base, ref)
    crisis = crisis_ambientales.pagina(base, ref)
    # El rótulo «Costo Ambiental · aplicación N» es de la página de cada aplicación: aquí la pestaña ya dice dónde estás.
    sin = lambda h: re.sub(r'\s*<p class="a[a-z]-kicker">[^<]*</p>', '', h)
    reloj, ticket, pib, inversion, auditor = sin(reloj), sin(ticket), sin(pib), sin(inversion), sin(auditor)
    cruce = _cruce(sm)
    revisa([('el reloj', reloj), ('la factura', ticket), ('el PIB', pib), ('la inversión', inversion), ('el auditor', auditor),
            ('las crisis', crisis), ('el cruce', cruce)])

    # Ronda 95: «primero actúas». Un motor a la vez en las pestañas que traían varios, los documentos plegados y «A fondo» en un renglón.
    P = PESTANAS
    reloj, ticket, pib, inversion, auditor = (ob.arranque(x, q) for x, q in (
        (reloj, 'el reloj'), (ticket, 'la factura'), (pib, 'el PIB'), (inversion, 'la inversión'), (auditor, 'el auditor')))
    reloj = ob.pliega(reloj, r'<section class="ar-panel" id="arDocs".*?</section>', 'los documentos del reloj', 'Los documentos de cada cifra')
    p1 = (reloj + ob.propia('herramienta-ambiente-reloj.html') +
          ob._fondo([('datos-medio-ambiente.html', 'Datos · Medio ambiente', 'Las cifras de referencia del INEGI, con su fuente')]))
    p2 = (ticket + ob.propia('herramienta-ambiente-ticket.html') +
          ob._fondo([('herramienta-calculadora.html', 'Estación Ciudadana y Patrimonial', 'Tu sueldo, tus impuestos y a dónde van')]))
    p3 = ob.vistas('Los tres motores del presupuesto', [
        ('pib', 'apRaiz', 'PIB verde', pib + ob.propia('herramienta-ambiente-pib.html')),
        ('inversion', 'aiRaiz', 'Inversión ambiental', inversion + ob.propia('herramienta-ambiente-inversion.html')),
        ('crisis', '', 'Crisis ambientales', crisis + ob.propia('herramienta-ambiente-crisis.html'))])
    p4 = (ob.vistas('El auditor y los proyectos', [
              ('auditor', 'aaRaiz', 'Auditor ambiental', auditor + ob.propia('herramienta-ambiente-auditor.html')),
              ('proyectos', '', 'Proyectos con alerta ambiental', cruce)]) +
          '<div class="mob-mapas">'
          '<a class="mob-mapa" href="%s">%s<b>Mapa ambiental del Planisferio</b><span>Refinerías, minas, agua, bosques y pesca, entidad por entidad</span></a>'
          '<a class="mob-mapa" href="%s">%s<b>La huella de las megaobras</b><span>La pestaña ambiental del Observatorio de Megaobras</span></a>'
          '</div>' % (PL_AMBIENTAL, ob.ico('mapa', 22), MEGAOBRAS, ob.ico('edificio', 22)) +
          ob._fondo([(ob.AMBIENTE, 'La huella de las megaobras', 'El mapa ambiental, proyecto por proyecto')]))
    canal = next(c for c in auditorias.CANALES if c[0] == 'ambiente')
    return ('<div class="mob mob-amb-raiz" id="mobRaiz">\n'
            '<div class="mob-tabs" id="mobTabs" role="tablist" aria-label="Las cuatro vistas del Observatorio">%s</div>\n'
            '%s\n%s\n%s\n%s\n%s\n%s\n</div>'
            % (ob.tabs(P), ob.panel(P, 'pulso', p1), ob.panel(P, 'factura', p2), ob.panel(P, 'presupuesto', p3), ob.panel(P, 'mapa', p4),
               ob.relacionadas(list(canal[3]), 'Auditorías en imágenes relacionadas',
                               'Las investigaciones del canal «%s», paso a paso y con su expediente. Guárdalas en tu portafolio para seguirlas.' % ob.esc(canal[1])),
               ob.puente([('ambientalista', 'Ambientalista', PREGUNTA_AMBIENTAL, 'Tu parte del daño ambiental, con sus fuentes', 'hoja'),
                          ('inspector', 'Inspector', PREGUNTA_INSPECTOR, 'El presupuesto de cada órgano y lo que observó la ASF', 'lupa')],
                         PUENTE_CTX, 'ambientalista')))
