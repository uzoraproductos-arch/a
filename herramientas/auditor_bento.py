#!/usr/bin/env python3
"""La página del Auditor (herramienta-inspector-pregunta.html).

Ronda 21 (25-11-2026): barra lateral en azul marino y lienzo modular. Ronda 22: una sola caja de pregunta.
Ronda 23 (25-11-2026, «Solo barra lateral, tipo Claude.ai»): una sola navegación, sin emojis.
Ronda 24 (25-11-2026, decisión del autor): **la Estación de Auditoría en tres paneles**.

- **Izquierda**: la barra lateral de la Ronda 23 (marca, los seis destinos, con la Biblioteca al final, «Mi portafolio»,
  «Cómo funciona (3 pasos)» y la cuenta que llena acceso.js).
- **Centro**: el Auditor, con la imagen de la entrada de fondo bajo un velo claro (su huella es la de
  acceso.FOTO_ENTRADA), una barra fina (insignia y «Herramientas» / «Ocultar herramientas»), el encabezado editorial (logo,
  «¿Quiénes somos?» de acceso.QUIENES_ENTRADA y las preguntas de acceso.PREGUNTAS_ENTRADA, una cada 4 s: **se cambian
  allá, nunca aquí**; desde la Ronda 99E «¿Quiénes somos?» ya no se pinta: lo abre el logo, y las preguntas que rotan
  viven dentro de la caja, en el mismo bloque de «Ideas para preguntar»), la única caja (con «Probar XML de muestra», que arma en el navegador un CFDI ficticio con RFC
  genéricos del SAT), los ejemplos, la plática y el lector local.
- **Derecha, la Mesa de Trabajo**: «Herramientas» (los accesos destacados y, desde la Ronda 73, todos los servicios por familia, _todos(); los accesos van con los dos pilares al frente y su etiqueta, leída de
  monetizacion.PRECIO_FUNDADOR, y el resumen de planes). Ronda 90: es una sola vista, con el título «Herramientas»; el
  «Expediente vivo» se retiró (las fuentes, el dictamen y el guardado viven bajo cada respuesta del chat).
- **El pie** va en una línea (Ronda 91): las ligas obligadas y la versión. Los cinco conteos de monetizacion.contadores()
  (**ninguna cifra escrita a mano**) viven en «Cómo clasificamos los datos» de la barra lateral y en base-al-dia.html.

Los únicos montos van dentro de <!--precio-fundador--> y salen de monetizacion.PRECIO_FUNDADOR. No trae datos propios ni
entra a la huella del dictamen. Sin emojis: íconos SVG de trazo, sin librerías.
"""
import html
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANJE = 'canjea-tu-codigo.html'
PANEL = 'administracion-codigos.html'
PLANES_LIGA = 'servicios.html#precio-fundador'

# Íconos de trazo (24 × 24, stroke="currentColor"): solo trazos propios, sin librerías.
TRAZOS = {
    'lupa': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    'maletin': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M3 13h18"/>',
    'mapa': '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    'periodico': '<path d="M4 5h12v14a2 2 0 0 0 2 2H6a2 2 0 0 1-2-2z"/><path d="M16 9h4v10a2 2 0 0 1-2 2"/><path d="M8 9h4M8 13h4M8 17h2"/>',
    'personas': '<circle cx="9" cy="8" r="3.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8"/><path d="M18 14.6c1.8.8 3 2.7 3 5.4"/>',
    'mas': '<path d="M12 5v14M5 12h14"/>',
    'documento': '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>',
    'llave': '<circle cx="8" cy="15" r="4"/><path d="m10.8 12.2 9.2-9.2"/><path d="m17 6 3 3"/><path d="m14.5 8.5 2 2"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'escudo': '<path d="M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    'factura': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    'casa': '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    'edificio': '<path d="M4 9.5 12 4l8 5.5"/><path d="M3 21h18"/><path d="M6 10v8M10 10v8M14 10v8M18 10v8"/>',
    'campana': '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21a2 2 0 0 0 4 0"/>',
    'clip': '<path d="m20.5 11.5-8.4 8.4a5 5 0 0 1-7.1-7.1l8.4-8.4a3.4 3.4 0 0 1 4.8 4.8l-8.4 8.4a1.7 1.7 0 0 1-2.4-2.4L15 7.6"/>',
    'flecha': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'usuario': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/>',
    'pluma': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    'hoja': '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/><path d="M2 21c0-3 1.9-5.4 5.2-6"/>',
    'panel': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/>',
    'ayuda': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 0 1 4.9.7c0 1.7-2.4 2.3-2.4 3.8"/><path d="M12 17h.01"/>',
    'boleto': '<path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M14 6v12" stroke-dasharray="2 2"/>',
    'matraz': '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 15h9"/>',
    'cerrar': '<path d="M6 6l12 12M18 6 6 18"/>',
    'abajo': '<path d="m6 9 6 6 6-6"/>',
    'refresca': '<path d="M20 11a8 8 0 0 0-14.3-4.3L4 8.5"/><path d="M4 4v4.5h4.5"/><path d="M4 13a8 8 0 0 0 14.3 4.3L20 15.5"/><path d="M20 20v-4.5h-4.5"/>',
    'carpeta': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    'marcador': '<path d="M6 3h12v18l-6-4-6 4z"/>',
    'barra': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
    'moneda': '<circle cx="12" cy="12" r="8"/><path d="M12 8v8M9.5 10.2c0-1 1.1-1.7 2.5-1.7s2.5.7 2.5 1.7-1.1 1.5-2.5 1.8-2.5.8-2.5 1.8 1.1 1.7 2.5 1.7 2.5-.7 2.5-1.7"/>',
    'liga': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    'herramientas': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
    'pausa': '<path d="M9 5v14M15 5v14"/>',
    'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v6"/><path d="M12 7.5h.01"/>',
    'libro': '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/><path d="M9 7h6"/>',
}


def ico(nombre, tam=18, clase='avb-i'):
    """Un ícono de trazo fino, decorativo (aria-hidden)."""
    return ('<svg class="%s" width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>') % (clase, tam, tam, TRAZOS[nombre])


# Los destinos de la barra lateral, en el orden del menú (el primero es esta página). **La Biblioteca va siempre al
# final** (decisión del autor, 25-11-2026): un destino nuevo entra antes que ella, y revisa() lo comprueba.
BIBLIOTECA = 'diccionario.html'
NAV = [('herramienta-inspector-pregunta.html', 'lupa', 'Auditor'),
       ('servicios.html', 'maletin', 'Servicios y Planes'),
       ('planisferio.html', 'mapa', 'Planisferio'),
       ('noticias-relevantes.html', 'periodico', 'Noticiero'),
       ('participa.html', 'personas', 'Comunidad'),
       (BIBLIOTECA, 'libro', 'Biblioteca')]
# Las imágenes del formato anterior: no van ni en esta página ni en servicios.html (Ronda 24, decisión del autor).
# La única imagen editorial del Auditor es la de la entrada (acceso.FOTO_ENTRADA), de fondo del centro.
IMAGENES_VIEJAS = ('servicios-encabezado', 'herr-auditor-foroptero', 'herr-inspector-ilustracion', 'showcase_')
# Los cuatro modos (el orden de asistente.ORDEN_AUDITOR) y su pista corta.
SEGMENTOS = [('inspector', 'lupa', 'Inspector', 'Investigación completa, con dictamen sellado'),
             ('ciudadano', 'usuario', 'Ciudadano', 'En corto, como te lo diría un amigo'),
             ('periodista', 'pluma', 'Periodista', 'Contado como nota, con sus documentos'),
             ('ambientalista', 'hoja', 'Ambientalista', 'El costo y el daño ambiental')]
# Las preguntas de ejemplo: cada una ya la contesta el chat (preguntas_auditor.json). Ronda 28B: ya no van como fila de
# botones bajo la caja; rotan en «Pregúntale al Auditor», después de las de acceso.PREGUNTAS_ENTRADA (que no se tocan).
CHIPS = ['Dame mi estado de cuenta cívico', 'Mi estado de cuenta ambiental', 'Estado de cuenta administrativo',
         '¿Mi proveedor está en la lista negra del SAT?', '¿Cuánto debe Jalisco?',
         '¿Cuánto costó el Tren Maya?', 'Diagnóstico de Pemex', 'Semáforo Patrimonial de Zapopan, Jalisco']
TITULO = 'Las cuentas del gobierno, con sus documentos'
# Ronda 48 (28-11-2026, encargo del autor): las «Ideas para preguntar» viven DENTRO de la caja, bajo el costo. Doce por
# modo en Ciudadano, Periodista y Ambientalista (el Inspector no las lleva): se ven cuatro a la vez y «Refrescar» pasa
# al siguiente lote. Cada una está en el banco de pruebas (preguntas_auditor.json): si falta, la generación se detiene.
IDEAS_LOTE = 4
EMOJI = re.compile('[\u2190-\u21ff\u2300-\u27bf\u2b00-\u2bff\ufe0f\U0001f000-\U0001faff]')
IDEAS = {
    'ciudadano': [
        'Dame mi estado de cuenta cívico', '¿Cuánto debe Jalisco?',
        '¿Qué es el IVA opcional del 7 % para RESICO?', '¿El SAT cobra impuesto por depósitos de 15 mil pesos?',
        'Gano 15 mil al mes, ¿cuánto me retienen?', '¿Quién está obligado a presentar declaración anual?',
        '¿Qué es la visita del artículo 49 Bis?', 'Contratos de Pemex',
        '¿Qué perdona el estímulo de regularización 2027?', '¿Mi proveedor está en la lista negra del SAT?',
        '¿Cuánta lana le llega a Zapopan?', '¿Cuánto gana un diputado?'],
    'periodista': [
        'Noticias de hoy', '¿Qué pasó con Dos Bocas?',
        'Cruce de contratos con la lista 69-B y la ASF', '¿Qué cambia para el RESICO de personas morales en 2027?',
        '¿Qué es el huachicol fiscal?', '¿Es cierto que Jalisco debe 50 mil millones?',
        'Contratos de Grupo Carso', '¿Sigue el IVA del 8 % en la frontera en 2027?',
        '¿Qué dejó por aclarar la ASF en el Tren Maya?', '¿Qué pasó con lo que prometieron para el agua de Guadalajara?',
        '¿Es cierto que Huawei tiene total acceso al IMSS y al SAT?', '¿Qué estado da más contratos por adjudicación directa?'],
    'ambientalista': [
        'Mi estado de cuenta ambiental', 'Mapa ambiental de megaobras por estado',
        '¿Es cierto que el Tren Maya contamina?', '¿Cuánto multa la PROFEPA?',
        '¿Cuánto cuesta el daño ambiental?', 'Contratos de la CONAGUA',
        '¿Qué estado tuvo más incendios forestales?', '¿Cómo está el agua subterránea de Aguascalientes?',
        'El reloj del daño ambiental', '¿Dónde están las refinerías de Pemex en el mapa?',
        '¿Qué megaobras hay en Sonora?', '¿Cuántas denuncias atiende la PROFEPA?'],
}
# Los accesos de la Mesa de Trabajo: (ícono, etiqueta, título, una línea, servicio o liga, precio). El precio es
# ('gratis',), ('consumo', clave de PRECIO_FUNDADOR['consumo']) o ('plan', id de PRECIO_FUNDADOR['planes']): la
# etiqueta se arma de la tabla, nunca se escribe aquí.
# Ronda 56 (01-12-2026, decisión del autor): los dos pilares van al frente (el simulador antilavado y los simuladores
# fiscales y patrimoniales), ya nada dice «Gratis» (revisar en el Modo Inspector gasta lo de su servicio) y el destino
# 'h:<página>' es el portal de esa herramienta (servicios_planes.portal_liga()).
ACCESOS = [
    ('escudo', 'Pilar · Antilavado', 'Simulador Antilavado LFPIORPI',
     'Tus umbrales, tu organigrama de cumplimiento, los escenarios y tu lista de blindaje.', 'h:pld-simulador-antilavado.html', ('consumo', 'servicio')),
    ('casa', 'Pilar · Simuladores', 'Blindaje Fiscal 2027',
     'Tu régimen, tu declaración anual y el comparador, con las tasas de la base fiscal.', 'h:fiscal-simulador-2027.html', ('consumo', 'servicio')),
    ('casa', 'Simuladores', 'Semáforo Patrimonial',
     'Antes de comprar o rentar: el predial de su ley, el Índice SHF y con quién firmas.', 'simulacion', ('consumo', 'semaforo')),
    ('escudo', 'Prevención', 'Contrapartes y 69-B',
     'Tu cartera contra las listas del SAT, Sancionados, la OFAC y la ONU.', 'contrapartes', ('consumo', 'servicio')),
    ('factura', 'Facturas', 'Facturas XML · Cero Contraseña',
     'Tus CFDI y recibos revisados por proveedor, con su cruce con la 69-B.', 'facturas', ('consumo', 'lote')),
    ('edificio', 'Proveedores', 'Catálogo de contratistas',
     'Los contratos de una empresa con el gobierno, la 69-B, Sancionados y la ASF.', 'h:contratos-publicos.html', ('consumo', 'servicio')),
    ('mapa', 'Gobiernos', 'Estados y municipios',
     'Lo que le entra y lo que gasta, su deuda, su inversión y lo pendiente ante la ASF.', 'radiografia', ('consumo', 'servicio')),
    ('campana', 'Vigilancia', 'Vigía 69-B',
     'Cada semana, las altas, los cambios de situación y las bajas de la lista del SAT.', 'servicio-seguimiento.html#vigia', ('plan', 'pro')),
]
# Los tres pasos del recorrido «Cómo funciona» (auditor-bento.js): (a qué apunta, título, texto).
TOUR = [('avbForm', 'La caja del Auditor y sus cuatro modos',
         'Escribe tu pregunta en tus palabras. Arriba eliges el modo: Inspector, Ciudadano, Periodista o Ambientalista. '
         'El modo cambia la forma de contestar, nunca los datos.'),
        ('avbAdjuntos', 'Tus archivos, sin Contraseña del SAT',
         'Adjunta tus XML o un CSV de RFC, o prueba con el XML de muestra. Se leen en este navegador: nada se sube.'),
        ('avbMesa', 'Herramientas y Mi portafolio',
         'En «Herramientas» están los accesos directos, cada simulador por su nombre y todos los servicios, con lo que gasta cada uno. «Guardar en '
         'mi portafolio», bajo cada respuesta, deja la investigación en la pestaña «Mi portafolio», solo en este navegador. '
         'Se abre con el botón «Herramientas».')]
# Los conteos de la base que enseña el Auditor (claves de monetizacion.contadores()). Ronda 91: ya no van en el pie, sino en
# «Cómo clasificamos los datos» de su barra lateral y, destacados, en base-al-dia.html (fuentes.py los pide a conteos()).
CONTEOS = ('69b', 'contratos', 'municipios', 'predial', 'boveda')
ACEPTA = '.xml,.csv,.txt,text/xml,application/xml,text/csv,text/plain'


def _e(x):
    return html.escape(x, quote=True)


def _liga(destino):
    if destino.startswith('h:'):
        import servicios_planes
        return servicios_planes.portal_liga(destino[2:])
    return destino if '.html' in destino else 'servicios-revisa.html?s=' + destino


def etiqueta(precio):
    """La etiqueta de un acceso, leída de monetizacion.PRECIO_FUNDADOR."""
    import monetizacion
    if precio[0] == 'gratis':
        return 'Gratis'
    if precio[0] == 'consumo':
        t = monetizacion.consumo(precio[1])
        return '%d token%s' % (t, '' if t == 1 else 's')
    if precio[0] == 'plan':
        return monetizacion.plan(precio[1])['nombre']
    raise SystemExit('auditor_bento.py: precio desconocido %r' % (precio,))


def revisa(servicios):
    """Detiene la generación si una liga, un servicio, la imagen o un paso del recorrido no existen."""
    import acceso
    acceso._foto_ok()
    if NAV[-1][0] != BIBLIOTECA:
        raise SystemExit('auditor_bento.py: la Biblioteca (%s) debe ir al final de la barra lateral' % BIBLIOTECA)
    for u in [n[0] for n in NAV] + [_liga(a[4]) for a in ACCESOS] + [CANJE, PANEL, 'base-al-dia.html', 'indice.html', 'servicios.html']:
        if not os.path.exists(os.path.join(RAIZ, u.split('#')[0].split('?')[0])):
            raise SystemExit('auditor_bento.py: la liga %s no existe' % u)
    for a in ACCESOS:
        if '.html' not in a[4] and a[4] not in servicios:
            raise SystemExit('auditor_bento.py: el servicio %s no está en SERVICIOS' % a[4])
        etiqueta(a[5])
        if a[5][0] == 'gratis':
            raise SystemExit('auditor_bento.py: ningún acceso de la Mesa es gratis desde la Ronda 56 (%s)' % a[2])
    import servicios_planes
    if [a[4][2:] for a in ACCESOS[:len(servicios_planes.PILARES)]] != [p[4][0] for p in servicios_planes.PILARES]:
        raise SystemExit('auditor_bento.py: la Mesa abre con los dos pilares de servicios_planes.PILARES, en su orden')
    if not open(os.path.join(RAIZ, 'servicio-seguimiento.html'), encoding='utf-8').read().count('id="vigia"'):
        raise SystemExit('auditor_bento.py: servicio-seguimiento.html ya no tiene #vigia')
    import asistente
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {x['q'] for x in json.load(f)['preguntas']}
    modos = [m for m, _i, _n, _p in SEGMENTOS if m != 'inspector']
    if sorted(IDEAS) != sorted(modos) or asistente.MODO_INICIAL not in IDEAS:
        raise SystemExit('auditor_bento.py: IDEAS lleva un banco por cada modo menos el Inspector (%s)' % ', '.join(modos))
    for m, qs in IDEAS.items():
        if len(qs) != 12 or len(set(qs)) != 12:
            raise SystemExit('auditor_bento.py: el modo %s lleva 12 ideas distintas (trae %d)' % (m, len(set(qs))))
        for q in qs:
            if q not in banco:
                raise SystemExit('auditor_bento.py: la idea «%s» (%s) no está en preguntas_auditor.json' % (q, m))
            if EMOJI.search(q):
                raise SystemExit('auditor_bento.py: la idea «%s» lleva un emoji' % q)
    if not acceso.PREGUNTAS_ENTRADA or not acceso.QUIENES_ENTRADA:
        raise SystemExit('auditor_bento.py: faltan las preguntas o el «¿Quiénes somos?» de la entrada (acceso.py)')


def sin_imagenes_viejas(nombre, texto):
    """Detiene la generación si la página trae una imagen del formato anterior."""
    for v in IMAGENES_VIEJAS:
        if v in texto:
            raise SystemExit('auditor_bento.py: %s trae una imagen del formato anterior (%s)' % (nombre, v))


AUDITOR = NAV[0][0]
# Ronda 26B (26-11-2026, decisión del autor): la misma barra lateral en todas las páginas (cabecera() de apartados.py
# la pone en lugar de la barra superior vieja). Bajo la Biblioteca va «Cómo clasificamos los datos»: los tres sellos.
LEYENDA = [('oficial', 'oficial', 'Cifra textual de un documento público: DOF, SHCP, SAT, ASF, INEGI.'),
           ('derivado', 'auditada', 'Cruce o cálculo verificable que hacemos sobre documentos oficiales, con su operación.'),
           ('pendiente', 'pendiente', 'La autoridad no lo ha publicado o la ley aún no está cotejada: nunca lo inventamos.')]


def conteos():
    """Los conteos de CONTEOS, tal como los cuenta monetizacion.contadores(): [(cifra con comas, etiqueta, operación, fuente)].
    Ninguna cifra se escribe aquí; si falta uno, la generación se detiene."""
    import monetizacion
    c = {x[0]: x for x in monetizacion.contadores()}
    falta = [k for k in CONTEOS if k not in c]
    if falta:
        raise SystemExit('auditor_bento.py: monetizacion.contadores() ya no trae %s' % ', '.join(falta))
    return [(format(c[k][1], ','), c[k][2], c[k][3], c[k][4]) for k in CONTEOS]


def _ley_conteos():
    """Ronda 91: los conteos de la base dentro de «Cómo clasificamos los datos», solo en el Auditor (antes iban en su pie)."""
    li = '\n'.join('            <li><b>%s</b> <span>%s</span></li>' % (v, html.escape(et)) for v, et, _op, _fu in conteos())
    return ('<div class="avb-ley-con">\n          <p>La base, contada <span class="est-chip est-derivado">auditada</span></p>\n          <ul>\n%s\n          </ul>\n        </div>\n        ' % li)


def lado(actual, n_serv, en_auditor=False, pestana=''):
    """La barra lateral: en el Auditor, con sus botones («Nueva auditoría», «Cómo funciona»); en las demás páginas,
    «Cómo funciona» es una liga al Auditor. Ronda 96: ya ninguna página lleva el desplegable «Tu portafolio»; en el
    Auditor el portafolio es la pestaña «Mi portafolio» del panel derecho, y en las demás, una liga a PORTAFOLIO (el
    renglón «Mi portafolio» y el marcador de la barra compacta). `actual`: el destino de NAV que se marca, o ''."""
    nav = []
    for u, i_, t in NAV:
        # Ronda 56: la pastilla sigue contando los servicios (las herramientas se reúnen dentro de ellos: servicios_planes.PORTAL).
        pastilla = ' <span class="avb-pastilla" title="%d servicios">%d</span>' % (n_serv, n_serv) if u == 'servicios.html' else ''
        # Ronda 73: con la barra compacta solo se ve el ícono; el nombre queda en title y aria-label.
        nav.append('        <a href="%s" title="%s" aria-label="%s"%s>%s<span>%s</span>%s</a>' % (
            u, _e(t), _e(t), ' aria-current="page"' if u == actual else '', ico(i_), t, pastilla))
    ley = '\n'.join('          <li><span class="est-chip est-%s">%s</span> %s</li>' % (c, n, html.escape(x)) for c, n, x in LEYENDA)
    if en_auditor:
        tour = '<button type="button" class="avb-tour-btn" id="avbTourBtn">%s Cómo funciona (3 pasos)</button>' % ico('ayuda')
        # Ronda 34: en celular, la franja del Auditor enseña la billetera, y la Mesa vive en el menú (la insignia se quitó en la Ronda 77).
        movil = ('<div class="avb-lado-movil">\n        <button type="button" class="avb-mesa-btn-m" id="avbMesaBtnM" aria-controls="avbMesa">'
                 '%s<span>Herramientas</span></button>\n        <button type="button" class="avb-mesa-btn-m" id="avbPortBtnM" aria-controls="avbMesa">'
                 '%s<span>Mi portafolio</span></button>\n      </div>' % (ico('panel'), ico('marcador')))
        # Ronda 93: en el Auditor el portafolio vive en un solo lugar, la pestaña «Mi portafolio» del panel derecho;
        # el marcador de la barra compacta la abre (volver-auditor.js avisa con «avb-portafolio»).
        port = ''
        mini = ('<button type="button" class="avb-mini-b" id="avbMiniPort" title="Mi portafolio" aria-label="Abrir mi portafolio">%s</button>'
                % ico('marcador', 20))
    else:
        tour = '<a class="avb-tour-btn" href="%s?tour=1">%s Cómo funciona (3 pasos)</a>' % (AUDITOR, ico('ayuda'))
        movil = ''
        # Ronda 96: fuera del Auditor, un renglón discreto y el marcador de la barra compacta llevan al portafolio completo.
        port = '<a class="avb-tour-btn avb-port-liga" href="%s">%s Mi portafolio</a>' % (PORTAFOLIO, ico('marcador'))
        mini = ('<a class="avb-mini-b" id="avbMiniPort" href="%s" title="Mi portafolio" aria-label="Abrir mi portafolio">%s</a>'
                % (PORTAFOLIO, ico('marcador', 20)))
    # Ronda 104D: un renglón discreto lleva al recorrido de la plataforma (recorrido.py), en toda página.
    tour = __import__('recorrido').liga_lado() + '\n      ' + tour
    return LADO % (_e(pestana or ('Auditor' if en_auditor else '')), AUDITOR, ico('barra', 20), ico('panel'), '\n'.join(nav), ley,
                   _ley_conteos() if en_auditor else '', ico('flecha', 14),
                   port, tour, mini, CANJE, ico('moneda', 20), CANJE, ico('llave'), movil)


# Ronda 96: el portafolio completo fuera del Auditor (la tercera pestaña del Centro de Investigaciones).
PORTAFOLIO = 'expedientes-investigacion.html#portafolio'
LADO = '''<aside class="avb-lado" id="avbLado" data-pestana="%s" aria-label="Navegación de Auditavisión">
      <div class="avb-lado-cab">
        <div class="avb-marca">
          <button type="button" class="avb-logo-btn" id="apartadoPresentacion" title="Quiénes somos: abrir la presentación de Auditavisión" aria-label="Quiénes somos: abrir la presentación de Auditavisión"><img src="assets/auditor/img/logo-auditavision.svg" alt="" width="64" height="50"></button>
          <a class="avb-marca-tx" href="%s"><b>Auditavisión</b></a>
        </div>
        <button type="button" class="avb-lado-plega" id="avbLadoPlega" aria-controls="avbLadoCuerpo" aria-expanded="true" title="Contraer la barra lateral" aria-label="Contraer la barra lateral">%s</button>
        <button type="button" class="avb-lado-menu" id="avbLadoMenu" aria-controls="avbLadoCuerpo" aria-expanded="false">%s<span>Menú</span></button>
      </div>
      <div class="avb-lado-cuerpo" id="avbLadoCuerpo">
      <nav class="avb-nav" aria-label="Destinos">
%s
      </nav>
      <details class="avb-leyenda">
        <summary>Cómo clasificamos los datos</summary>
        <ul>
%s
        </ul>
        %s<a href="base-al-dia.html">Cómo se alimenta la base %s</a>
      </details>
      %s
      %s
      <div class="avb-mini" id="avbMini">
        %s
        <a class="avb-mini-b avb-mini-tk" id="avbMiniTk" href="%s" title="Tu cuenta y tus tokens" aria-label="Tu cuenta y tus tokens">%s<b data-av-saldo></b></a>
      </div>
      <div class="avb-acceso" id="avbAcceso">
        <a class="avb-ingresa" href="%s">%s Ingresar / Canjear código</a>
      </div>
      %s
      </div>
    </aside>'''


def _lado(n_serv):
    return lado(AUDITOR, n_serv, True)


def _barra():
    return '''<div class="avb-barra">
        <p class="avb-barra-tk" id="avbBarraTk"><b class="avb-barra-saldo" id="avbBarraSaldo"></b><a href="%s">Canjear / Solicitar código</a></p>
        <button type="button" class="avb-mesa-btn" id="avbMesaBtn" aria-controls="avbMesa" aria-expanded="false">%s<span>Herramientas</span></button>
      </div>''' % (CANJE, ico('panel'))


def _cab():
    """Ronda 99E: el encabezado es solo el título. «¿Quiénes somos?» ya no va como recuadro (lo abre el logo de la barra):
    su texto, que sigue siendo acceso.QUIENES_ENTRADA, queda en la página, oculto, para que apartados.js lo sume a la
    presentación. Las preguntas que rotan se mudaron a la caja, junto a las «Ideas para preguntar» (_ideas())."""
    import acceso
    return '''<header class="avb-cab">
        <div class="avb-cab-tit">
          <img src="assets/auditor/img/logo-auditavision.svg" alt="" width="100" height="79">
          <h1 class="avb-tit" id="avbTit">%s</h1>
        </div>
        <div id="avbQuienes" hidden><p>%s</p></div>
      </header>''' % (html.escape(TITULO), html.escape(acceso.QUIENES_ENTRADA))


def _ideas(ini):
    """Ronda 99E: un solo bloque de sugerencias, dentro de la caja y junto a «¿Qué quieres auditar hoy?». Cerrado (así
    abre, con JavaScript) enseña en un renglón el vínculo «Ideas para preguntar» y una pregunta que rota: las de
    acceso.PREGUNTAS_ENTRADA (se cambian allá) y luego CHIPS. Al tocar el vínculo, el renglón que rota cede su lugar a
    las cuatro ideas del modo (IDEAS, Ronda 48) con «Refrescar»: nunca se ven las dos listas a la vez. En el Inspector
    no hay ideas del modo: queda solo la pregunta que rota. Sin JavaScript se ven las cuatro ideas del modo inicial."""
    import acceso
    pre = '\n'.join('              <li><button type="button" class="avb-rota-q" data-avb-q="%s">%s</button></li>' % (_e(q), html.escape(q))
                    for q in list(acceso.PREGUNTAS_ENTRADA) + [c for c in CHIPS if c not in acceso.PREGUNTAS_ENTRADA])
    lis = '\n'.join('            <li data-avb-idea="%s"%s><button type="button" data-avb-q="%s">%s</button></li>' % (
        m, '' if m == ini and k < IDEAS_LOTE else ' hidden', _e(q), html.escape(q))
        for m in [x[0] for x in SEGMENTOS if x[0] in IDEAS] for k, q in enumerate(IDEAS[m]))
    return '''        <div class="avb-ideas" id="avbIdeas" data-lote="%d">
          <div class="avb-ideas-cab">
            <button type="button" class="avb-ideas-abre" id="avbIdeasBtn" aria-expanded="true" aria-controls="avbIdeasL"><span id="avbIdeasT">Ideas para preguntar</span>%s</button>
            <div class="avb-rota" id="avbRota">
              <ul aria-labelledby="avbIdeasT">
%s
              </ul>
            </div>
            <button type="button" class="avb-ideas-ref" id="avbIdeasRef" title="Ver otras cuatro preguntas de este modo">%s<span>Refrescar</span></button>
          </div>
          <ul class="avb-ideas-l" id="avbIdeasL" aria-labelledby="avbIdeasT">
%s
          </ul>
        </div>''' % (IDEAS_LOTE, ico('abajo', 16), pre, ico('refresca', 16), lis)


def _caja():
    # Ronda 27A: el Modo Inspector lleva su insignia «Pro» (gasta lo de 'inspector' en monetizacion.PRECIO_FUNDADOR).
    import asistente
    ini = asistente.MODO_INICIAL
    seg = '\n'.join('              <button type="button" data-avb-modo="%s" data-pista="%s" title="%s" aria-pressed="%s">%s<span>%s</span>%s</button>' % (
        m, _e(p), _e(p), 'true' if m == ini else 'false', ico(i), n,
        ' <i class="avb-pro" aria-label="Pro">Pro</i>' if m == 'inspector' else '') for m, i, n, p in SEGMENTOS)
    return '''<form class="avb-box" id="avbForm" autocomplete="off" aria-labelledby="avbCajaT">
        <p class="avb-caja-t" id="avbCajaT"><span id="avbCajaTx">¿Qué quieres auditar hoy?</span><button type="button" class="avb-caja-flecha" id="avbCajaBtn" aria-controls="avbCajaCuerpo" aria-expanded="true" aria-label="Mostrar u ocultar la caja de pregunta">%s</button></p>
        <div class="avb-box-cuerpo" id="avbCajaCuerpo">
%s
        <div class="avb-box-arriba">
          <div class="avb-seg" role="group" aria-label="Modo del Auditor">
%s
          </div>
          <p class="avb-pista" id="avbPista" aria-live="polite">%s</p>
        </div>
        <label class="sr-only" for="avbQ">Pregunta por un RFC, un municipio, una megaobra o una nota</label>
        <textarea id="avbQ" rows="3" maxlength="600" placeholder="Escribe tu pregunta" required></textarea>
        <div class="avb-box-abajo">
          <div class="avb-adjuntos" id="avbAdjuntos">
            <label class="avb-adjunta" id="avbSuelta" for="avbArch" title="Se leen en tu navegador: nada se sube y nunca te pedimos la Contraseña del SAT">
              %s<span>Adjuntar XML / CSV <small>· Cero Contraseña</small></span>
              <input type="file" id="avbArch" multiple accept="%s">
            </label>
            <button type="button" class="avb-muestra" id="avbMuestra" title="Una factura ficticia, armada en tu navegador con RFC genéricos de prueba del SAT">%s<span>Probar XML de muestra</span></button>
          </div>
          <button type="submit" id="avbEnvia"><span>Dictaminar</span>%s</button>
        </div>
        <p class="avb-lista" id="avbLista" role="status" hidden>%s<span></span></p>
        <p class="avb-costo" id="avbCosto" aria-live="polite"></p>
        </div>
      </form>''' % (ico('abajo'), _ideas(ini), seg, html.escape(next(p for m, _i, _n, p in SEGMENTOS if m == ini)), ico('clip'), ACEPTA, ico('matraz'), ico('flecha'),
                   ico('check', 16))


def _chat(chat):
    """Ronda 22: la plática original sigue aquí con su motor, sin su cabecera, su selector de modos, sus ejemplos ni
    su caja (auditor-bento.css); la tarjeta solo aparece cuando ya hay una pregunta (auditor-bento.js).
    Ronda 29: con una pregunta, la tarjeta sube arriba de la caja y abre con su barra fija (la última pregunta, lo que
    gastó en tokens y «Hacer otra pregunta»); cada respuesta se ordena como hoja de resultado en auditor-bento.js."""
    return '''<section class="avb-chatcard" id="avbChat" aria-labelledby="avbChatT" hidden>
        <div class="avb-rbar" id="avbRbar">
          <div class="avb-rbar-q">
            <h2 id="avbChatT">Tu plática con el Auditor</h2>
            <p id="avbRQ"></p>
          </div>
          <p class="avb-rbar-tk" id="avbRTk" aria-live="polite"></p>
          <button type="button" class="avb-rbar-otra" id="avbOtra">%s<span>Hacer otra pregunta</span></button>
        </div>
%s
      </section>''' % (ico('pluma'), chat)


def _planes():
    """El resumen de planes de la Mesa: sale de monetizacion.PRECIO_FUNDADOR, dentro de su marca."""
    import monetizacion as mo
    F, M = mo.PRECIO_FUNDADOR, mo.MARCA_PRECIO
    pro, pyme, paq = mo.plan('pro'), mo.plan('pyme'), F['paquetes'][0]
    return '''%s<div class="avb-mplan">
          <p class="avb-mplan-t">%s Planes y Precio Fundador</p>
          <ul>
            <li><b>%s</b> %s · %s</li>
            <li><b>Tokens</b> desde %s (%d tokens)</li>
            <li><b>%s</b> %s al mes · Precio Fundador</li>
            <li><b>%s</b> %s al mes · Precio Fundador</li>
          </ul>
          <p class="avb-mplan-t avb-mplan-t2">%s Lo que gasta cada acción</p>
          <ul class="avb-tabu">
%s
          </ul>
          <p class="avb-mplan-n">Recibes %d tokens gratis cada mes en este navegador. Gratis siempre: %s. Los pagos en línea se activan próximamente; hoy se recarga con códigos piloto y promocionales.</p>
          <a href="%s">Ver planes y códigos promocionales %s</a>
        </div>%s''' % (M[0], ico('boleto', 16), F['libre']['nombre'], mo.pesos(0), F['libre']['nota'].lower(), mo.pesos(paq['precio']),
                       paq['tokens'], pro['nombre'], mo.pesos(pro['precio']), pyme['nombre'], mo.pesos(pyme['precio']), ico('check', 16), tabulador(),
                       F['libre']['bienvenida'], html.escape(_lista([x[0].lower() + x[1:] for x in F['gratis']])), PLANES_LIGA, ico('flecha', 14), M[1])


def _lista(xs):
    return ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else ''.join(xs)


def tabulador():
    """Ronda 27A: lo que gasta cada acción, leído de monetizacion.PRECIO_FUNDADOR (el mismo que cobra tokens.js)."""
    import monetizacion as mo
    return '\n'.join('            <li>%s <b>%d tokens</b></li>' % (html.escape(q), t) for _k, q, t in mo.PRECIO_FUNDADOR['consumo'])


# Ronda 70 (09-12-2026): cada acceso dice qué abre. Sale de su destino, nunca escrito: 'h:<página>' es una herramienta
# del portal (servicios_planes.PORTAL dice si es simulador o aplicación), un servicio es una revisión del Inspector y
# una página es la ficha del servicio.
TIPOS = {'sim': 'Abre un simulador', 'rev': 'Abre una herramienta', 'insp': 'Revisión del Inspector', 'ficha': 'Ficha del servicio'}


def tipo(destino):
    """(clave, rótulo) de lo que abre un acceso de la Mesa."""
    import servicios_planes
    if destino.startswith('h:'):
        k = servicios_planes.PORTAL[destino[2:]][1]
    else:
        k = 'ficha' if '.html' in destino else 'insp'
    return k, TIPOS[k]


def _sims(servicios, titulos):
    """Ronda 104B (encargo del autor: «intégralos como herramientas»): **cada simulador de la plataforma, por su nombre,
    dentro de «Herramientas»**. Salen solos de servicios_planes.PORTAL (los de clase 'sim'), agrupados por su servicio, con
    el nombre de apartados.herr_titulos(), su portal en el Inspector (portal_liga()) y lo que gasta (etiqueta_de()):
    ningún nombre, liga ni número se escribe aquí, y un simulador nuevo de PORTAL entra solo."""
    import servicios_planes as sp
    nom = {s[0]: s[2] for s in servicios}
    orden, por = [], {}
    for pag, (sid, clase) in sp.PORTAL.items():
        if clase != 'sim':
            continue
        if pag not in titulos:
            raise SystemExit('auditor_bento.py: el simulador %s de PORTAL no tiene nombre en herr_titulos()' % pag)
        if sid not in por:
            orden.append(sid)
            por[sid] = []
        por[sid].append(pag)
    if not orden:
        raise SystemExit('auditor_bento.py: PORTAL no trae simuladores para la Mesa de Trabajo')
    grupos = '\n'.join(
        '          <section class="avb-srvs-g" data-avb-g><h4>%s</h4><ul>%s</ul></section>' % (
            html.escape(nom[sid]), ''.join(
                '<li data-avb-s="%s"><a href="%s"><span><b>%s</b><small>%s</small></span><em class="avb-et">%s</em></a></li>' % (
                    _e((titulos[p] + ' simulador ' + nom[sid]).lower()), _e(sp.portal_liga(p)), html.escape(titulos[p]),
                    html.escape(TIPOS['sim']), html.escape(sp.etiqueta_de(sid)))
                for p in por[sid]))
        for sid in orden)
    return sum(len(v) for v in por.values()), grupos


def _todos(servicios, lineas, titulos):
    """Ronda 73 (encargo del autor): **todos los servicios, dentro de la Mesa**, por familia y con los pilares al frente
    (servicios_planes.familias(), el mismo orden del selector del Inspector). Cada uno abre su revisión en el Inspector
    (servicios-revisa.html?s=<id>) y dice lo que gasta, leído de la tabla del Precio Fundador: ningún número se escribe
    aquí, ni el de la cuenta. El buscador filtra en el navegador (auditor-bento.js); sin JavaScript se ven todos.
    Ronda 104B: arriba van los simuladores, uno por uno (_sims()), y el mismo buscador filtra las dos listas."""
    import servicios_planes as sp
    import servicios_fichas as sf
    nom = {s[0]: s[2] for s in servicios}
    fams = sp.familias(servicios, lineas)
    if sorted(i for _t, ids in fams for i in ids) != sorted(nom):
        raise SystemExit('auditor_bento.py: la Mesa de Trabajo no trae todos los servicios de SERVICIOS')
    pil = {x[3] for x in sp.PILARES}
    n_sims, sims = _sims(servicios, titulos)
    grupos = '\n'.join(
        '          <section class="avb-srvs-g" data-avb-g><h4>%s</h4><ul>%s</ul></section>' % (
            html.escape(t), ''.join(
                '<li data-avb-s="%s"><a href="%s"><span><b>%s</b>%s<small>%s</small></span><em class="avb-et">%s</em></a></li>' % (
                    _e((nom[i] + ' ' + sp.CORTA[i]).lower()), _e(sf.revisa_liga(i)), html.escape(nom[i]),
                    ' <i class="avb-srv-pilar">Pilar</i>' if i in pil else '', html.escape(sp.CORTA[i]), html.escape(sp.etiqueta_de(i)))
                for i in ids))
        for t, ids in fams)
    return '''<div class="avb-srvs" id="avbSrvs">
          <label class="avb-srvs-b">%s<input type="search" id="avbSrvsQ" aria-label="Buscar un simulador o un servicio" placeholder="Buscar un simulador o un servicio" autocomplete="off" aria-controls="avbSimsL avbSrvsL"></label>
          <h3 id="avbSimsT">Simuladores <span class="avb-srvs-n">%d</span></h3>
          <div id="avbSimsL" class="avb-srvs-l" aria-labelledby="avbSimsT">
%s
          </div>
          <h3 id="avbSrvsT">Todos los servicios <span class="avb-srvs-n">%d</span></h3>
          <div id="avbSrvsL" class="avb-srvs-l" aria-labelledby="avbSrvsT">
%s
          </div>
          <p class="avb-srvs-vacio" id="avbSrvsVacio" hidden>Ningún simulador ni servicio con esas palabras.</p>
          <p class="avb-srvs-nota">Cada uno abre en el Inspector, que dice lo que gasta antes de empezar. Leer la página propia de un simulador sigue siendo gratis.</p>
        </div>''' % (ico('lupa', 16), n_sims, sims, len(nom), grupos)


def _mesa(servicios, lineas, titulos):
    tarjetas = '\n'.join('''          <a class="avb-acc" href="%s">
            <span class="avb-acc-ico">%s</span>
            <span class="avb-acc-tx"><small>%s</small><b>%s</b><span>%s</span><i class="avb-acc-tipo avb-acc-tipo-%s">%s</i></span>
            <em class="avb-et%s">%s</em>
          </a>''' % (_e(_liga(d)), ico(i, 20), html.escape(et), html.escape(t), html.escape(tx), tipo(d)[0], html.escape(tipo(d)[1]),
                     ' avb-et-libre' if pr[0] == 'gratis' else '', html.escape(etiqueta(pr))) for i, et, t, tx, d, pr in ACCESOS)
    return '''<aside class="avb-mesa" id="avbMesa" aria-labelledby="avbMesaT">
      <div class="avb-mesa-cab">
        <h2 id="avbMesaT">Herramientas</h2>
        <button type="button" class="avb-mesa-x" id="avbMesaX" aria-label="Cerrar las herramientas">%s<span class="avb-mesa-x-tx">Cerrar</span></button>
      </div>
      <div class="avb-mesa-tabs" role="tablist" aria-label="Lo que trae este panel">
        <button type="button" role="tab" id="avbTabH" aria-controls="avbPanH" aria-selected="true">Herramientas</button>
        <button type="button" role="tab" id="avbTabP" aria-controls="avbPanP" aria-selected="false">Mi portafolio <span id="avbPortN"></span></button>
      </div>
      <div class="avb-tabpanel" id="avbPanP" role="tabpanel" aria-labelledby="avbTabP">
        <button type="button" class="avb-pf-nueva" id="avbNuevaP">%s Nueva auditoría</button>
        <ol class="avb-pf" id="avbPf" hidden></ol>
        <p class="avb-pf-vacio" id="avbPfVacio">Aún no guardas investigaciones. «Guardar en mi portafolio», bajo cada respuesta del Auditor, en una Auditoría en imágenes, en un expediente o en el Inspector de Servicios, las deja aquí.</p>
        <a class="avb-pf-todo" href="expedientes-investigacion.html#portafolio">Abrir mi portafolio en el Centro de Investigaciones %s</a>
        <p class="avb-pf-nota" id="avbPfNota">Guardado solo en este navegador. <a href="%s">Canjea un código</a> o <a href="mi-cuenta.html">inicia sesión</a> para ampliar tus tokens y llevar tu acceso a otros dispositivos.</p>
      </div>
      <div class="avb-tabpanel" id="avbPanH" role="tabpanel" aria-labelledby="avbTabH">
        <div class="avb-accs">
%s
        </div>
        %s
        %s
      </div>
    </aside>
    <div class="avb-velo" id="avbVelo" hidden></div>''' % (ico('cerrar'), ico('mas', 16), ico('flecha', 14), CANJE, tarjetas, _todos(servicios, lineas, titulos), _planes())


def _tour():
    import json
    datos = json.dumps([{'id': i, 't': t, 'x': x} for i, t, x in TOUR], ensure_ascii=False).replace('</', '<\\/')
    return '''<div class="avb-tour" id="avbTour" role="dialog" aria-modal="true" aria-labelledby="avbTourT" hidden>
      <div class="avb-tour-luz" id="avbTourLuz"></div>
      <div class="avb-tour-card" id="avbTourCard">
        <p class="avb-tour-n" id="avbTourN"></p>
        <h2 id="avbTourT"></h2>
        <p id="avbTourX"></p>
        <p class="avb-tour-acc"><button type="button" id="avbTourCierra">Cerrar</button><button type="button" id="avbTourSig">Siguiente</button></p>
      </div>
      <script type="application/json" id="avbTourDatos">%s</script>
    </div>''' % datos


def pie(sello):
    """El pie de esta página, en una línea (Ronda 91): las ligas obligadas y la versión, sin «Volver al auditor». Los conteos
    de la base se mudaron a «Cómo clasificamos los datos» y a base-al-dia.html. En celular va plegado (Ronda 37).
    Ronda 92: va dentro de .avb-centro (la marca <!--avb-pie--> de bloque()), sobre la imagen de fondo, pegado abajo."""
    return '''<footer class="apartado-pie avb-pie" role="contentinfo">
    <div class="apartado-ancho">
      <details class="avb-pie-det" id="avbPieDet" open>
      <summary>%s<span>Información de la base y avisos</span></summary>
      <div class="avb-pie-cuerpo">
      <nav class="avb-pie-ligas" aria-label="Pie de página">
        <a href="aviso-de-privacidad.html">Aviso de privacidad</a>
        <a href="derecho-de-replica.html">Derecho de réplica</a>
        <a href="indice.html">Índice general</a>
        <a href="base-al-dia.html">La base al día</a>
        <span>Auditavisión · Versión publicada: <b>%s</b></span>
      </nav>
      </div>
      </details>
    </div>
  </footer>''' % (ico('info', 18), sello)


def bloque(chat, servicios, todos, lineas, titulos):
    """La Estación completa alrededor del chat del Auditor. `servicios`: los id de SERVICIOS de apartados.py; `todos` y
    `lineas`: SERVICIOS y LINEAS enteros, para la lista de la Mesa de Trabajo (Ronda 73); `titulos`: apartados.herr_titulos(),
    para los simuladores (Ronda 104B)."""
    revisa(servicios)
    return '''<div class="avb avb-sin-mesa" id="avb">
    %s
    <div class="avb-centro">
      %s
      <div class="avb-lienzo">
      %s
      %s
      %s
      <section class="avb-lector" id="avbLector" hidden aria-labelledby="avbLecT">
        <h2 id="avbLecT">Tu revisión, en este navegador</h2>
        <iframe id="avbMarco" class="av-en-chat" title="Lector de tus archivos"></iframe>
      </section>
      </div>
      <!--avb-pie-->
    </div>
    %s
    %s
  </div>''' % (_lado(len(servicios)), _barra(), _cab(), _caja(), _chat(chat), _mesa(todos, lineas, titulos), _tour())
