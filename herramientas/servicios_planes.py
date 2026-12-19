#!/usr/bin/env python3
"""Los bloques de servicios.html (Ronda 24, decisión del autor, 25-11-2026; reordenados en la Ronda 30, 27-11-2026:
un solo encabezado con la regla del cobro, los planes con su botón, la banda del código y el catálogo como mostrador
con filtro por perfil y por objetivo, que reúne «¿A quién va dirigido?» y «Los servicios»). Lo que sigue describe
las piezas; el orden lo pone apartados.py.

Ronda 46 (28-11-2026, encargo del autor): la página va en **cuatro pestañas autónomas** (`PESTANAS`: Planes, abierta
al entrar, Servicios, Lo que arriesgas y Preguntas), bajo un encabezado de dos renglones (`cabeza()`). Se quitaron el
encabezado grande con sus dos botones, la regla del cobro en tres tarjetas y «Cuatro revisiones para empezar».

1. Planes: las tarjetas (`precios()`), la tabla comparativa (`comparativa()`), el aviso del piloto con el canje y la
   tabla de consumo, plegada. **Los montos salen solo de monetizacion.PRECIO_FUNDADOR** y van dentro de su marca
   (<!--precio-fundador-->); apartados.pagina() detiene la generación si aparece uno fuera.
2. Servicios: el mostrador (`catalogo()`), con los filtros «Soy» (`GRUPOS`, que reúnen los diez de `PERFILES` de
   apartados.py: **un perfil nuevo necesita aquí su grupo**) y «Busco» (las familias de `LINEAS`, con su nombre corto
   en `LINEAS_CORTO`), cada servicio con «Gratis» o sus tokens (`ACCESO`: **un servicio nuevo necesita ahí su renglón**).
3. Lo que arriesgas y 4. Preguntas: los arma apartados.py.

Sin emojis: íconos SVG de trazo (auditor_bento.ico). Los pagos en línea siguen apagados: hoy se opera con códigos
piloto y promocionales; la página lo dice junto a los botones.
"""
import html
import os

from auditor_bento import ico

CANJE = 'canjea-tu-codigo.html'
COTIZA = 'servicios-cotiza.html'
AUDITOR = 'herramienta-inspector-pregunta.html'

# (ícono, nombre, para qué, [nombres de PERFILES de apartados.py])
GRUPOS = [
    ('usuario', 'Ciudadanos y familias', 'Saber en qué se va tu dinero, revisar el predial antes de comprar y entender a tu municipio.',
     ['Ciudadanía']),
    ('maletin', 'Empresas, PyMEs y contadores', 'Antes de pagarle a un proveedor o de aceptar a un cliente: la 69-B, tus facturas y tu nómina.',
     ['Contaduría y despachos contables', 'Empresas y áreas de compras', 'Derecho y cumplimiento']),
    ('pluma', 'Periodistas, investigadores y ONG', 'Cotejar una nota, seguir una promesa de gasto y armar un expediente con sus documentos.',
     ['Periodismo e investigación', 'Universidades y academia', 'Auditoría, control interno y auditoría forense']),
    ('edificio', 'Despachos y gobiernos locales', 'La radiografía de un gobierno, la entrega-recepción y talleres para tu equipo.',
     ['Gobiernos y dependencias', 'Regidurías, congresos y su asesoría', 'Candidaturas y equipos de campaña']),
]
# Cada servicio: 'gratis' (lo haces tú en la plataforma, sin costo; el encargo a la medida se cotiza) o 'tokens'.
ACCESO = {
    'diligencia': 'tokens', 'contrapartes': 'tokens', 'radiografia': 'tokens', 'escenarios': 'tokens',
    'seguimiento': 'tokens', 'facturas': 'tokens', 'nomina': 'tokens', 'gobernanza': 'tokens', 'temporada': 'tokens',
    'entrega': 'tokens', 'revision': 'tokens', 'expediente': 'tokens', 'capacitacion': 'tokens', 'licencia': 'tokens',
    'simulacion': 'tokens',
}
# Ronda 56 (01-12-2026, decisión del autor): **el mapa único de herramientas ↔ servicios ↔ tokens**. Toda aplicación o
# herramienta interactiva de la plataforma es parte de un servicio y se revisa en el Modo Inspector (su portal es
# servicios-revisa.html?s=<servicio>&h=<página>); lo que gasta es lo de su servicio, leído de PRECIO_FUNDADOR (nunca
# un número aquí). Abrir la página de la herramienta sigue siendo lectura abierta. **Una herramienta nueva no está
# terminada hasta que tiene aquí su renglón**: revisa_portal() detiene la generación si una aplicación de HERRAMIENTAS
# de apartados.py no está, si su página no existe o si su servicio no está en SERVICIOS.
# página: (servicio, clase), con clase 'sim' (un simulador: «puedes simular tu caso») o 'rev' (una revisión).
PORTAL = {
    # Los dos pilares: prevención antilavado y cumplimiento, y los simuladores fiscales y patrimoniales.
    'pld-simulador-antilavado.html': ('gobernanza', 'sim'),
    'herramienta-inspector-cumplimiento.html': ('gobernanza', 'rev'),
    'herramienta-inspector-conservacion.html': ('gobernanza', 'rev'),
    'herramienta-inspector-riesgos.html': ('gobernanza', 'rev'),
    # Ronda 104C: el Autodiagnóstico de riesgo penal y compliance (la primera pestaña del portal penal, Ronda 99K).
    'penal-riesgo-economico.html': ('gobernanza', 'sim'),
    'fiscal-simulador-2027.html': ('simulacion', 'sim'),
    'herramienta-calculadora-predial.html': ('simulacion', 'sim'),
    'herramienta-calculadora-ticket.html': ('simulacion', 'sim'),
    'herramienta-calculadora-inmueble.html': ('simulacion', 'sim'),
    'herramienta-calculadora-bolsa.html': ('simulacion', 'sim'),
    'herramienta-calculadora-laboral.html': ('simulacion', 'sim'),
    'herramienta-calculadora-patronal.html': ('simulacion', 'sim'),
    'herramienta-calculadora-compara.html': ('simulacion', 'sim'),
    'herramienta-ambiente-ticket.html': ('simulacion', 'sim'),
    # Prevención: con quién tratas.
    'contratos-publicos.html': ('diligencia', 'rev'),
    'herramienta-inspector-efos.html': ('diligencia', 'rev'),
    'herramienta-inspector-cruce.html': ('diligencia', 'rev'),
    'herramienta-inspector-padron.html': ('contrapartes', 'rev'),
    'herramienta-inspector-mia.html': ('seguimiento', 'rev'),
    'herramienta-inspector-factura.html': ('facturas', 'rev'),
    'herramienta-inspector-resultados.html': ('facturas', 'rev'),
    # Gobiernos, notas y casos.
    'herramienta-inspector-entes.html': ('radiografia', 'rev'),
    'radar-estado-de-cuenta.html': ('radiografia', 'rev'),
    'herramienta-inspector-nota.html': ('temporada', 'rev'),
    'herramienta-inspector-verifica.html': ('revision', 'rev'),
    'herramienta-inspector-asf.html': ('expediente', 'rev'),
    'herramienta-inspector-nepotismo.html': ('expediente', 'rev'),
    'herramienta-inspector-patrimonial.html': ('expediente', 'sim'),
    # Escenarios del presupuesto, de las obras y del ambiente.
    'simulador-presupuesto.html': ('escenarios', 'sim'),
    'herramienta-calculadora-reloj.html': ('escenarios', 'sim'),
    # Ronda 83: el Observatorio (la portada de Inversión y Megaobras) reúne sus aplicaciones en cuatro pestañas.
    'herramienta-megaobras.html': ('escenarios', 'rev'),
    'herramienta-megaobras-investiga.html': ('escenarios', 'sim'),
    'herramienta-megaobras-tabla.html': ('escenarios', 'rev'),
    'herramienta-megaobras-sector.html': ('escenarios', 'rev'),
    'herramienta-megaobras-cero.html': ('escenarios', 'rev'),
    'herramienta-megaobras-pulso-cuenta.html': ('escenarios', 'rev'),
    # Ronda 84: el Observatorio Ambiental (la portada de Costo Ambiental).
    'herramienta-ambiente.html': ('escenarios', 'sim'),
    # Ronda 85: la Estación Ciudadana y Patrimonial (la portada de la Calculadora Cívica).
    'herramienta-calculadora.html': ('simulacion', 'sim'),
    'herramienta-ambiente-reloj.html': ('escenarios', 'sim'),
    'herramienta-ambiente-pib.html': ('escenarios', 'sim'),
    'herramienta-ambiente-inversion.html': ('escenarios', 'sim'),
    'herramienta-ambiente-auditor.html': ('escenarios', 'rev'),
    'herramienta-ambiente-crisis.html': ('escenarios', 'rev'),
}
# Ronda 66 (05-12-2026): el mapa único que liga cada servicio del Inspector con el resto de la plataforma, para la barra
# «Explora este tema en la plataforma» de servicios-revisa.html. Ronda 87 (12-12-2026): cada servicio declara **todas**
# las dimensiones del Planisferio que toca: (dimensiones, modo del Auditor que le toca). Las dimensiones van en el orden
# en que se enseñan (la primera es la principal); () solo si el servicio es de verdad transversal al mapa entero (los
# talleres y la licencia de las herramientas). La pregunta del Auditor es el primer ejemplo de SV_ENTRADA del servicio
# (que el chat ya contesta) y va con &listo=1: no gasta un token hasta confirmar. **Un servicio nuevo necesita aquí su
# renglón**: revisa_explora() detiene la generación si falta uno, si una dimensión no existe o se repite, o si el modo
# no es de los cuatro.
EXPLORA = {
    # Con quién tratas: las listas, los sancionados y sus contratos con el gobierno.
    'diligencia': (('administracion', 'financiera'), 'inspector'),
    'contrapartes': (('financiera', 'administracion'), 'inspector'),
    'seguimiento': (('financiera',), 'inspector'),
    'facturas': (('financiera',), 'inspector'),
    'nomina': (('financiera',), 'ciudadano'),
    # La ley antilavado, el fraude y los papeles que piden las leyes fiscales.
    'gobernanza': (('penal', 'financiera'), 'inspector'),
    # Un municipio o un estado: sus presupuestos, lo que debe y cómo lo administra.
    # (Ronda 87: con lo que baja para salud y para lo social, el Ramo 33 de cada entidad.)
    # Ronda 101: la radiografía de un gobierno toca también su educación (lo que baja del Ramo 33 y su rezago).
    'radiografia': (('financiera', 'deuda', 'administracion', 'salud', 'social', 'educacion'), 'ciudadano'),
    # Ronda 99I: la temporada electoral revisa además lo que se elige en cada entidad.
    'temporada': (('electoral', 'legislativa', 'judicial'), 'periodista'),
    'entrega': (('deuda', 'financiera', 'administracion'), 'inspector'),
    'revision': (('inversion', 'administracion'), 'periodista'),
    # Los expedientes de investigación ya cubren casos de salud y de gasto social (auditorias.CANALES).
    # Ronda 102: los expedientes de investigación tocan también la economía y la energía (Pemex y la CFE).
    'expediente': (('inversion', 'administracion', 'salud', 'social', 'economia'), 'periodista'),
    'capacitacion': ((), 'ciudadano'),
    'licencia': ((), 'inspector'),
    # Ronda 99I: los simuladores del predial y de la venta de un inmueble son de la dimensión de vivienda y patrimonio.
    # Ronda 99M: el simulador laboral y la calculadora de costo patronal son de la dimensión laboral.
    'simulacion': (('financiera', 'vivienda', 'laboral'), 'ciudadano'),
    'escenarios': (('inversion', 'ambiental', 'financiera'), 'ambientalista'),
}


def revisa_explora(servicios, dimensiones, modos):
    """Se detiene si EXPLORA no cubre justo los servicios, o si nombra una dimensión o un modo que no existen."""
    ids = [x[0] for x in servicios]
    if sorted(ids) != sorted(EXPLORA):
        raise SystemExit('Servicios: EXPLORA no coincide con SERVICIOS (%s)' % ', '.join(sorted(set(ids) ^ set(EXPLORA))))
    for sid, (dims, modo) in EXPLORA.items():
        if not isinstance(dims, tuple):
            raise SystemExit('Servicios: EXPLORA de %s debe declarar sus dimensiones como tupla' % sid)
        for dim in dims:
            if dim not in dimensiones:
                raise SystemExit('Servicios: EXPLORA de %s nombra una dimensión del Planisferio que no existe (%s)' % (sid, dim))
        if len(set(dims)) != len(dims):
            raise SystemExit('Servicios: EXPLORA de %s repite una dimensión' % sid)
        if modo not in modos:
            raise SystemExit('Servicios: EXPLORA de %s nombra un modo del Auditor que no existe (%s)' % (sid, modo))
    # Ronda 87: las dimensiones del Planisferio, todas, quedan cubiertas por algún servicio que ya existe.
    sin = [d for d in dimensiones if not any(d in dims for dims, _m in EXPLORA.values())]
    if sin:
        raise SystemExit('Servicios: ningún servicio de EXPLORA declara la dimensión %s del Planisferio' % ', '.join(sin))


def explora_dims(sid, dimensiones):
    """[[texto, liga]] al Planisferio: una por cada dimensión que declara el servicio (o el mapa entero si no declara
    ninguna). Ronda 87 (decisión del autor): van directas, en un clic (servicios_fichas.DIRECTAS; quien las pinta les
    pone data-directa="seo")."""
    dims = EXPLORA[sid][0]
    if not dims:
        return [['Planisferio · el mapa de México', 'planisferio.html']]
    return [['Planisferio · ' + dimensiones[d], 'planisferio.html?d=' + d] for d in dims]


def explora_auditor(sid, ejemplo, modos, chat):
    """[texto, liga] al Auditor: el modo del servicio, su primer ejemplo y &listo=1 (no gasta hasta confirmar)."""
    from urllib.parse import quote
    modo = EXPLORA[sid][1]
    return ['Preguntar en el Auditor · Modo %s' % modos[modo], '%s?modo=%s&q=%s&listo=1' % (chat, modo, quote(ejemplo))]


def explora(sid, nombre, ejemplo, dimensiones, modos, por_auditor, chat):
    """Las ligas de la barra de un servicio: [[texto, liga]]. Las del Planisferio (una por dimensión declarada) van
    directas; la del Auditor lleva el modo, la pregunta y &listo=1."""
    if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'servicio-%s.html' % sid)):
        raise SystemExit('Servicios: EXPLORA liga a una ficha que no existe (servicio-%s.html)' % sid)
    return (explora_dims(sid, dimensiones) +
            [['Ficha del servicio', 'servicio-%s.html' % sid],
             ['Catálogo de Servicios', 'servicios.html#necesitas'],
             explora_auditor(sid, ejemplo, modos, chat)])


# Lo que está en HERRAMIENTAS y no es una herramienta: la pestaña de Servicios misma.
NO_HERRAMIENTA = {'servicios.html'}
# Los dos pilares al frente (decisión del autor): (ícono, nombre, una línea, servicio, [sus herramientas estrella]).
# Van primero en el mostrador de servicios.html y en la Mesa de Trabajo del Auditor.
PILARES = [
    ('escudo', 'Prevención Antilavado y Cumplimiento',
     'La LFPIORPI en tu caso: umbrales, estructura, papeles y plazos, cada uno con su artículo.', 'gobernanza',
     ['pld-simulador-antilavado.html', 'herramienta-inspector-cumplimiento.html', 'herramienta-inspector-conservacion.html',
      'herramienta-inspector-riesgos.html']),
    ('casa', 'Simuladores Fiscales y Patrimoniales',
     'Tu régimen, tu declaración, tu predial y tu patrimonio, con tus números y la ley a la vista.', 'simulacion',
     ['fiscal-simulador-2027.html', 'herramienta-calculadora-predial.html', 'herramienta-calculadora-inmueble.html',
      'herramienta-calculadora-laboral.html']),
]
SV_REVISA = 'servicios-revisa.html'


def portal_liga(pagina):
    """El portal de una herramienta en el Modo Inspector: su servicio ya elegido y la herramienta lista para abrirse
    (sin correr nada: no gasta un token hasta que el lector la abre)."""
    return '%s?s=%s&h=%s' % (SV_REVISA, PORTAL[pagina][0], pagina)


def tokens_de(sid):
    """Lo que gasta revisar un servicio en el Modo Inspector, de la tabla del Precio Fundador (0 si es gratis)."""
    import monetizacion as mo
    return mo.consumo('servicio') if ACCESO[sid] == 'tokens' else 0


def etiqueta_de(sid):
    t = tokens_de(sid)
    return '%d token%s' % (t, '' if t == 1 else 's') if t else 'Gratis'


def herramientas_de(sid, titulos):
    """[(página, nombre)] de las herramientas de un servicio, en el orden de PORTAL. `titulos` da el nombre de cada página."""
    return [(p, titulos[p]) for p, (s, _c) in PORTAL.items() if s == sid]


def revisa_portal(servicios, herramientas, modulo_archivo, raiz):
    """Ninguna herramienta interactiva queda huérfana: cada aplicación de HERRAMIENTAS (apartados.py) tiene su servicio."""
    import os
    ids = {s[0] for s in servicios}
    apps = {modulo_archivo(h[0], t[0]) for h in herramientas for t in h[7]} - NO_HERRAMIENTA
    falta = sorted(apps - set(PORTAL))
    if falta:
        raise SystemExit('servicios_planes.py: herramientas sin servicio en PORTAL: %s' % ', '.join(falta))
    for p, (sid, clase) in PORTAL.items():
        if sid not in ids or clase not in ('sim', 'rev'):
            raise SystemExit('servicios_planes.py: PORTAL[%s] apunta a un servicio o a una clase que no existe' % p)
        if not os.path.exists(os.path.join(raiz, p)):
            raise SystemExit('servicios_planes.py: la herramienta %s de PORTAL no tiene página' % p)
    for _i, n, _t, sid, hs in PILARES:
        if sid not in ids or any(PORTAL.get(h, ('',))[0] != sid for h in hs):
            raise SystemExit('servicios_planes.py: el pilar «%s» nombra un servicio o una herramienta que no es suya' % n)


# Ronda 30: el nombre corto de cada grupo de GRUPOS, para el filtro «Soy» del catálogo (mismo orden).
GRUPOS_CORTO = ['Ciudadanos', 'Empresas y contadores', 'Periodistas e investigadores', 'Gobiernos y despachos']
# Ronda 46: el nombre corto de cada familia de LINEAS, para el filtro «Busco» y la etiqueta de cada tarjeta.
LINEAS_CORTO = {'prevencion': 'Prevención 69-B / PLD', 'electoral': 'Electoral', 'formacion': 'Formación',
                'investigacion': 'Investigación', 'simuladores': 'Simuladores'}
# Ronda 70 (09-12-2026): los filtros rápidos por perfil del Inspector de Servicios (servicios-revisa.html), arriba del
# selector. (id, rótulo, índice de su grupo en GRUPOS o None, servicios propios). Con grupo, sus servicios son los del
# filtro «Soy» del catálogo (los perfiles de PERFILES de apartados.py): los dos filtros dicen lo mismo. **«Inmobiliarias»
# no es un perfil de PERFILES**: es una lectura nuestra de qué servicios traen las herramientas del sector (la LFPIORPI
# del pilar antilavado, el predial, la venta de un inmueble y el Semáforo Patrimonial, y la revisión de con quién se
# firma); sus servicios van escritos aquí y rapidos() detiene la generación si uno no existe. «Todos» lo pone el panel.
RAPIDOS = [
    ('inmobiliarias', 'Inmobiliarias', None, ['gobernanza', 'simulacion', 'contrapartes', 'diligencia']),
    ('contadores', 'Contadores', 1, []),
    ('periodistas', 'Periodistas', 2, []),
    ('ciudadanos', 'Ciudadanos', 0, []),
]


def orden_familias(servicios, lineas):
    """Las familias de LINEAS con las de los dos pilares al frente (el mismo orden del catálogo de servicios.html)."""
    fam = {s[0]: s[6] for s in servicios}
    pil = [fam[x[3]] for x in PILARES]
    return pil + [l[0] for l in lineas if l[0] not in pil]


def familias(servicios, lineas):
    """[(título de la familia, [ids])] para el selector del Inspector: los pilares primero y, dentro, su servicio."""
    pil = [x[3] for x in PILARES]
    tit = {l[0]: l[2] for l in lineas}
    out = []
    for lid in orden_familias(servicios, lineas):
        ids = [s[0] for s in sorted(servicios, key=lambda x: x[0] not in pil) if s[6] == lid]
        if ids:
            out.append((tit[lid], ids))
    return out


def rapidos(servicios, perfiles):
    """[(id, rótulo, [servicios])] de los filtros por perfil del Inspector, en el orden del selector."""
    ids = [s[0] for s in servicios]
    por = {p[1]: p for p in perfiles}
    out = []
    for rid, rot, g, propios in RAPIDOS:
        de = {sid for n in GRUPOS[g][3] for sid in por[n][4]} if g is not None else set(propios)
        if not de or de - set(ids):
            raise SystemExit('servicios_planes.py: el filtro rápido «%s» no trae servicios o nombra uno que no existe' % rot)
        out.append((rid, rot, [i for i in ids if i in de]))
    return out


# Ronda 46: las cuatro pestañas de servicios.html: (id de su sección, rótulo, ícono). La primera abre al entrar. **El id
# de cada una es su ancla de siempre**: una liga a servicios.html#necesitas abre esa pestaña.
PESTANAS = [('precio-fundador', 'Planes', 'boleto'), ('necesitas', 'Servicios', 'maletin'),
            ('arriesgas', 'Lo que arriesgas', 'escudo'), ('preguntas-f', 'Preguntas', 'ayuda')]
# Las anclas que viven dentro de una pestaña (o que vivieron en un bloque que ya no está): a cuál llevan.
ANCLAS = {'codigo-promocional': 'precio-fundador', 'comparativa': 'precio-fundador', 'nuevo': 'necesitas', 'abierto': 'necesitas', 'pilares': 'necesitas',
          'para-quien': 'necesitas', 'que-haces': 'necesitas', 'propuesta': 'precio-fundador'}
ICO_LINEA = {'prevencion': 'escudo', 'electoral': 'edificio', 'formacion': 'pluma', 'investigacion': 'lupa', 'simuladores': 'casa'}


def _e(x):
    return html.escape(x, quote=True)


def revisa(servicios, perfiles, lineas):
    nom = [p[1] for p in perfiles]
    agrupados = [n for g in GRUPOS for n in g[3]]
    if sorted(agrupados) != sorted(nom):
        raise SystemExit('servicios_planes.py: GRUPOS no reúne exactamente los perfiles de PERFILES (faltan: %s; sobran: %s)'
                         % (', '.join(set(nom) - set(agrupados)) or '—', ', '.join(set(agrupados) - set(nom)) or '—'))
    ids = {s[0] for s in servicios}
    if set(ACCESO) != ids or set(ACCESO.values()) - {'gratis', 'tokens'}:
        raise SystemExit('servicios_planes.py: ACCESO no trae los mismos servicios que SERVICIOS')
    if set(ICO_LINEA) != {l[0] for l in lineas}:
        raise SystemExit('servicios_planes.py: cada línea de LINEAS necesita su ícono en ICO_LINEA')
    if len(GRUPOS_CORTO) != len(GRUPOS):
        raise SystemExit('servicios_planes.py: cada grupo de GRUPOS necesita su nombre corto en GRUPOS_CORTO')
    if set(LINEAS_CORTO) != {l[0] for l in lineas}:
        raise SystemExit('servicios_planes.py: cada línea de LINEAS necesita su nombre corto en LINEAS_CORTO')


def cabeza():
    """El encabezado de la página (Ronda 46): el título, una frase y las cuatro pestañas. Sin JavaScript las pestañas
    son ligas a su sección y se ven todas."""
    tabs = ''.join(
        '<a class="svp-tab" role="tab" id="svpTab-%s" href="#%s" aria-controls="%s" aria-selected="%s">%s<span>%s</span></a>' % (
            pid, pid, pid, 'true' if j == 0 else 'false', ico(i, 18), html.escape(t))
        for j, (pid, t, i) in enumerate(PESTANAS))
    return ('<div class="svp-cabeza"><p class="svp-cabeza-tit" aria-hidden="true">Servicios y Planes</p>'
            '<p class="svp-cabeza-tx">Lo que dicen los documentos, antes de que decidas.</p></div>\n'
            '        <div class="svp-nav" id="svpTabs" role="tablist" aria-label="Secciones de Servicios y Planes">%s</div>') % tabs


def atr():
    """Los atributos de la sección que es panel de una pestaña (apartados.pagina() los pone en su <section>)."""
    return ' role="tabpanel" data-svp-panel tabindex="-1"'


def temprano():
    """El guion del <head>: deja elegida la pestaña (la de la dirección o la primera) antes de pintar, para que la
    página no brinque. Lo demás lo hace sv-pestanas.js."""
    import json
    m = dict({p[0]: p[0] for p in PESTANAS}, **ANCLAS)
    return ('<script>(function () { var m = %s, h = \'\'; try { h = decodeURIComponent(location.hash.slice(1)); } catch (e) {} '
            'document.documentElement.setAttribute(\'data-svp\', m[h] || %s); })();</script>') % (
        json.dumps(m, sort_keys=True), json.dumps(PESTANAS[0][0]))


def tira(contadores):
    """La base en cuatro conteos (de monetizacion.contadores(): ninguno se escribe aquí), al pie de la pestaña Servicios."""
    lis = ''.join('<li><b>%s</b> <span>%s</span></li>' % (format(v, ','), html.escape(et))
                  for k, v, et, *_ in contadores if k in ('69b', 'contratos', 'municipios', 'predial'))
    return ('<a class="svp-tira" href="base-al-dia.html"><ul>%s</ul><span>La base, al día: conteos de sus archivos '
            '<span class="est-chip est-derivado">auditada</span></span></a>') % lis


# Ronda 46: cada viñeta de las tarjetas de los planes, en corto. Solo recorta el texto de PRECIO_FUNDADOR['incluye']
# (el detalle va en la tabla comparativa); **nunca quita «(próximamente)» ni cambia una cantidad**.
ABREVIA = [(r'^Avisos del Vigía por correo, hasta [\d,]+ RFC', 'Vigía por correo'), (r'^Portafolio ampliado en la nube', 'Portafolio en la nube'),
           (r' con tus [\d,]+ tokens$', ''), (r'^La página de cada herramienta, abierta para leerla$', 'Cada herramienta, abierta para leerla'),
           (r'^El Noticiero y las Auditorías en imágenes$', 'Noticiero y Auditorías en imágenes')]


def _corta(x):
    import re
    for pat, rep in ABREVIA:
        x = re.sub(pat, rep, x)
    return x


def comparativa():
    """La tabla comparativa (Ronda 46): qué trae cada plan, de un vistazo. **Ninguna cantidad se escribe aquí**: los
    tokens salen de PRECIO_FUNDADOR, los dictámenes son tokens ÷ lo que gasta un dictamen (derivado) y los RFC del Vigía
    se leen de 'incluye'. Lo que el servidor todavía no hace lleva «(próximamente)». Gobierno / Corporativo se arma a medida."""
    import re
    import monetizacion as mo
    F = mo.PRECIO_FUNDADOR
    L, (pro, pyme), med = F['libre'], F['planes'], F['medida']
    si = '<span class="svp-si">%s<span class="sr-only">Incluido</span></span>' % ico('check', 18)
    no = '<span class="svp-no" aria-hidden="true">—</span><span class="sr-only">No incluido</span>'
    am = 'A medida'
    dic, lote = mo.consumo('dictamen'), mo.consumo('lote')
    n = lambda x: format(x, ',')

    def vigia(p):
        for x in p['incluye']:
            m = re.search(r'Vigía por correo, hasta ([\d,]+) RFC( \(próximamente\))?', x)
            if m:
                return 'Hasta %s RFC%s' % (m.group(1), m.group(2) or '')
        return no
    masivo = si if any('Cero Contraseña masivo' in x for x in pyme['incluye']) else None
    if masivo is None or vigia(pro) == no or vigia(pyme) == no or not any('Soporte dedicado' in x for x in med['incluye']):
        raise SystemExit('servicios_planes.py: la tabla comparativa ya no coincide con lo que incluye cada plan en PRECIO_FUNDADOR')
    con = 'Con tus tokens'
    # Ronda 73 (encargo del autor): la tabla dice también lo que la plataforma ya ofrece y es de lectura abierta (el Centro
    # de Investigaciones, el Ágora y las alertas por correo, que no son los avisos del Vigía) y nombra los dos pilares y el
    # catálogo de contratistas, que se revisan en el Modo Inspector con tokens. Los nombres de los pilares salen de PILARES.
    import alertas
    al = 'Gratis' if alertas.ENVIOS else 'Gratis (envíos próximamente)'
    filas = [
        ('El Auditor, en sus cuatro modos', si, si, si, si),
        ('Planisferio, Noticiero y Biblioteca', si, si, si, si),
        ('Centro de Investigaciones: Auditorías en imágenes, expedientes y tu portafolio', si, si, si, si),
        ('El Ágora: el muro cívico, con moderación previa', si, si, si, si),
        ('Alertas por correo, por tema', al, al, al, al),
        ('Servicios y herramientas en el Modo Inspector', con, con, con, am),
    ] + [('Pilar · %s' % x[1], con, con, con, am) for x in PILARES] + [
        ('Catálogo de contratistas del gobierno, en el Modo Inspector', con, con, con, am),
        ('Tokens al mes', n(L['bienvenida']), n(pro['tokens_mes']), n(pyme['tokens_mes']), am),
        ('Lotes XML / CSV · Cero Contraseña', con, con, 'Masivo', am),
        ('Avisos del Vigía por correo, por RFC', no, vigia(pro), vigia(pyme), am),
        ('Dictámenes con huella SHA-256', 'Hasta %s al mes' % n(L['bienvenida'] // dic), 'Hasta %s al mes' % n(pro['tokens_mes'] // dic),
         'Hasta %s al mes' % n(pyme['tokens_mes'] // dic), am),
        ('Soporte dedicado', no, no, no, si),
    ]
    cols = [L['nombre'], pro['nombre'], pyme['nombre'], med['nombre']]
    return ('<details class="svp-consumo svp-comp" id="comparativa"><summary>%s Compara los planes en detalle</summary>'
            '<div class="svp-comp-env" tabindex="0" role="region" aria-label="Tabla comparativa de los planes"><table class="svp-comp-t">'
            '<thead><tr><th scope="col">Qué incluye</th>%s</tr></thead><tbody>%s</tbody></table></div>'
            '<p class="svp-nota">Un lote gasta %d tokens y un dictamen, %d: «hasta» es si los usas solo en eso (auditada). '
            'Los paquetes de tokens suman saldo a cualquier plan.</p></details>') % (
        ico('panel', 18),
        ''.join('<th scope="col">%s</th>' % html.escape(c) for c in cols),
        ''.join('<tr><th scope="row">%s</th>%s</tr>' % (html.escape(f[0]), ''.join('<td>%s</td>' % c for c in f[1:])) for f in filas),
        lote, dic)


def precios():
    """Los planes, cada uno con su botón (Ronda 30, decisión del autor). Los pagos en línea siguen apagados: los botones
    de pago llevan a «Solicitar código» de la entrada, con el plan anotado (?interes=), y la página lo dice."""
    import monetizacion as mo
    from urllib.parse import quote
    F, M = mo.PRECIO_FUNDADOR, mo.MARCA_PRECIO
    L = F['libre']
    lis = lambda xs: ''.join('<li>%s<span>%s</span></li>' % (ico('check', 16), html.escape(_corta(x))) for x in xs)
    pide = lambda que, txt, of=False: ('<a class="svp-btn svp-plan-btn%s" href="%s?pedir=1&amp;interes=%s" data-directa="seo">%s</a>'
                                       % (' svp-btn-of' if of else '', CANJE, quote(que), html.escape(txt)))
    libre = ('<article class="svp-plan"><h3>%s</h3><p class="svp-precio">%s <small>%s</small></p>'
             '<ul>%s<li>%s<span>%d tokens gratis cada mes</span></li></ul>'
             '<a class="svp-btn svp-plan-btn svp-btn-mar" href="%s">Empezar gratis</a></article>') % (
        L['nombre'], mo.pesos(0), html.escape(L['nota'].lower()), lis(L['incluye']), ico('check', 16), L['bienvenida'], AUDITOR)
    paq = ('<article class="svp-plan"><h3>Paquetes de tokens</h3><p class="svp-precio">Pago único <small>sin mensualidad</small></p><ul>%s</ul>'
           '<p class="svp-plan-n">Para cuando se acaban los gratis del mes.</p>%s</article>') % (
        ''.join('<li>%s<span><b>%s</b> · %d tokens</span></li>' % (ico('check', 16), mo.pesos(p['precio']), p['tokens']) for p in F['paquetes']),
        pide('Paquete de tokens', 'Solicitar código de recarga'))
    planes = ''.join(
        ('<article class="svp-plan%s"><p class="svp-fund">Precio Fundador</p><h3>%s</h3><p class="svp-precio">%s <small>al mes</small></p>'
         '<p class="svp-plan-n">Congelado para los primeros %d · regular %s al mes · anual %s (dos meses gratis)</p>'
         '<p class="svp-para">%s</p><ul>%s</ul>%s</article>') % (
            ' svp-plan-dest' if j == 0 else '', html.escape(p['nombre']), mo.pesos(p['precio']), F['fundadores'], mo.pesos(p['regular']),
            mo.pesos(p['anual']), html.escape(p['para']), lis(p['incluye']), pide(p['nombre'], 'Apartar Precio Fundador', j == 0))
        for j, p in enumerate(F['planes']))
    med = F['medida']
    medida = ('<article class="svp-plan"><h3>%s</h3><p class="svp-precio">A medida <small>desde %s al mes</small></p><ul>%s</ul>'
              '<p class="svp-plan-n">Se arma contigo y se cotiza por escrito.</p>'
              '<a class="svp-btn svp-plan-btn" href="%s">Solicitar cotización</a></article>') % (
        html.escape(med['nombre']), mo.pesos(med['desde']), lis(med['incluye']), COTIZA)
    consumo = ''.join('<tr><th scope="row">%s</th><td>%d token%s</td></tr>' % (html.escape(q), t, '' if t == 1 else 's')
                      for _k, q, t in F['consumo'])
    # Ronda 27A: lo que nunca gasta tokens, junto a la tabla (la billetera, tokens.js, lee la misma lista).
    gratis = ''.join('<tr class="svp-gratis"><th scope="row">%s</th><td>Gratis</td></tr>' % html.escape(g) for g in F['gratis'])
    tabla = lambda cap, cab2, filas: ('<table><caption>%s</caption><thead><tr><th scope="col">Acción</th><th scope="col">%s</th></tr></thead>'
                                      '<tbody>%s</tbody></table>') % (cap, cab2, filas)
    return '''%s<div class="svp-planes">
          %s
          %s
          %s
          %s
        </div>
        %s
        <div class="svp-codigo" id="codigo-promocional">
          <span class="svp-ico svp-ico-oro">%s</span>
          <p><b>Nada se cobra en esta página: hoy se opera con códigos piloto.</b> Cada botón abre la solicitud de tu código.</p>
          <a class="svp-btn svp-btn-of" href="%s" data-directa="seo">%s Canjear mi código</a>
        </div>
        <details class="svp-consumo">
          <summary>%s Qué gasta tokens y qué es gratis</summary>
          <div class="svp-consumo-dos">
            %s
            %s
          </div>
          <p class="svp-nota">Precios en pesos mexicanos, publicados el %s. Tu saldo vive en tu navegador; un código de recarga le suma tokens.</p>
        </details>%s''' % (
        M[0], libre, planes, paq, medida, comparativa(), ico('boleto', 22), CANJE, ico('llave', 16), ico('boleto', 18),
        tabla('Lo que gasta tokens', 'Tokens', consumo), tabla('Lo que siempre es gratis', 'Costo', gratis), F['decision'], M[1])


# Ronda 43 (28-11-2026): la línea de cada tarjeta del mostrador, en corto. La descripción completa sigue en la ficha del
# servicio (SERVICIOS de apartados.py): aquí no va ninguna cifra ni se dice que un servicio mide lo que no mide.
CORTA = {
    'diligencia': 'Lo que los documentos públicos dicen de una empresa: contratos, lista 69-B, sancionados y ASF.',
    'contrapartes': 'Tus clientes y proveedores, todos a la vez, contra las listas del SAT, Sancionados, la OFAC y la ONU.',
    'seguimiento': 'Tu cartera contra la lista 69-B cada semana, o un tema que cambia, vigilado por ti.',
    'facturas': 'Cientos de facturas (XML) de una vez: resumen por proveedor, cruce con la 69-B y señales para revisar.',
    'nomina': 'Una segunda mirada a la nómina que ya calculó tu sistema: los recibos (XML) contra la ley.',
    'gobernanza': 'Qué papeles guarda tu empresa, hasta cuándo y con qué ley.',
    'radiografia': 'Un gobierno en un solo documento: lo que le entra, lo que gasta, su deuda y lo que dejó por aclarar.',
    'temporada': 'El verificador de notas y la memoria de promesas para tu redacción durante la campaña.',
    'entrega': 'Para el gobierno que entra: lo que dicen los documentos de lo que recibe, antes de firmar.',
    'revision': 'Una pregunta delimitada, revisada contra los documentos públicos que la responden.',
    'expediente': 'Un caso completo: quién, cuánto, cuándo y qué documento lo acredita.',
    'capacitacion': 'Talleres con casos mexicanos reales: la ASF, las facturas y la 69-B, y cómo leer el presupuesto.',
    'licencia': 'Las herramientas y los datos de la plataforma, dentro de tu institución.',
    'simulacion': 'Tu caso pasado por los simuladores de la plataforma, con tus números.',
    'escenarios': 'Qué pasa si…: el presupuesto repartido de otra forma y las megaobras en el tiempo.',
}


# Ronda 73 (encargo del autor): lo que la plataforma ya ofrece y no gasta tokens, a la vista en la pestaña Servicios:
# (ícono, nombre, una línea, página). Sin cifras. Las ligas a otra pestaña pasan solas por el Auditor (apartados.pagina()).
ABIERTO = [
    ('carpeta', 'Centro de Investigaciones', 'Las Auditorías en imágenes, sus expedientes y tu portafolio, en un solo lugar.', 'expedientes-investigacion.html'),
    ('personas', 'El Ágora, en vivo', 'El muro cívico de Comunidad: cada publicación pasa por revisión antes de verse.', 'participa.html'),
    ('campana', 'Alertas por correo, por tema', 'Suscripción gratuita, con confirmación y baja en un clic. No son los avisos del Vigía por RFC.', 'noticias-relevantes.html#alertas'),
    ('edificio', 'Catálogo de contratistas', 'Leer su página es gratis; revisarlo en el Modo Inspector gasta lo de su servicio.', 'contratos-publicos.html'),
]


def abierto(raiz):
    """La franja «También en la plataforma, de lectura abierta» de la pestaña Servicios. Una página o un ancla que ya no
    exista detiene la generación."""
    import alertas
    for _i, n, _t, u in ABIERTO:
        arch, _s, ancla = u.partition('#')
        ruta = os.path.join(raiz, arch)
        if not os.path.exists(ruta) or (ancla and 'id="%s"' % ancla not in open(ruta, encoding='utf-8').read()):
            raise SystemExit('servicios_planes.py: «%s» de ABIERTO apunta a una página o a un ancla que no existe (%s)' % (n, u))
    cards = ''.join('<li><a href="%s"><span class="svp-ico">%s</span><span><b>%s</b><small>%s%s</small></span></a></li>' % (
        _e(u), ico(i, 20), html.escape(n), html.escape(t),
        ' Los envíos todavía no empiezan.' if u.startswith('noticias-relevantes') and not alertas.ENVIOS else '') for i, n, t, u in ABIERTO)
    return ('<div class="svp-abierto" id="abierto"><p class="svp-pilares-t">También en la plataforma, de lectura abierta</p>'
            '<ul class="svp-abierto-l">%s</ul></div>' % cards)


def pilares(titulos):
    """Los dos pilares, al frente del mostrador (Ronda 56): cada uno con sus herramientas estrella, que abren en su portal
    del Modo Inspector, y lo que gasta, leído de la tabla."""
    if not titulos:
        return ''
    cards = ''.join(
        '<article class="svp-pilar"><span class="svp-ico">%s</span><h3>%s</h3><p>%s</p><ul>%s</ul>'
        '<p class="svp-pilar-pie"><em class="svp-et">%s por revisión</em><a class="svp-btn svp-btn-of" href="%s?s=%s">Abrir en el Inspector %s</a></p></article>' % (
            ico(i, 22), html.escape(n), html.escape(tx),
            ''.join('<li><a href="%s">%s<span>%s</span></a></li>' % (_e(portal_liga(h)), ico('check', 16), html.escape(titulos[h])) for h in hs),
            etiqueta_de(sid), SV_REVISA, sid, ico('flecha', 14))
        for i, n, tx, sid, hs in PILARES)
    return ('<div class="svp-pilares" id="pilares" aria-label="Los dos pilares de la plataforma"><p class="svp-pilares-t">Al frente: los dos pilares</p>'
            '<div class="svp-pilares-fila">%s</div></div>' % cards)


def catalogo(servicios, lineas, cobro, perfiles, sf, operan=True, titulos=None):
    """El mostrador (Ronda 30): los servicios en tarjetas, con dos filtros que se combinan, «Soy» (los grupos de GRUPOS)
    y «Busco» (las familias de LINEAS). Sin JavaScript se ven todos. La etiqueta de cada uno sale de ACCESO y de la
    tabla del Precio Fundador: nunca se escribe un número aquí."""
    import monetizacion as mo
    por = {p[1]: p for p in perfiles}
    de_grupo = [{sid for n in g[3] for sid in por[n][4]} for g in GRUPOS]
    nom_l = LINEAS_CORTO
    # Ronda 56: los dos pilares van al frente (sus familias primero y, dentro, el servicio del pilar).
    pil = [x[3] for x in PILARES]
    fam = {s[0]: s[6] for s in servicios}
    orden = orden_familias(servicios, lineas)
    titulos = titulos or {}
    tok = mo.consumo('servicio')
    falta = [s[0] for s in servicios if s[0] not in CORTA]
    if falta:
        raise SystemExit('servicios_planes.py: falta la línea corta (CORTA) de %s' % ', '.join(falta))
    chips = lambda grupo, ops: ''.join(
        '<button type="button" class="svp-chip" data-svp-f="%s" data-v="%s" aria-pressed="%s">%s</button>' % (
            grupo, v, 'true' if v == '' else 'false', html.escape(t)) for v, t in ops)
    filtros = ('<div class="svp-filtros" id="svpFiltros">'
               '<p class="svp-filtro"><span id="svpFG">Soy</span><span class="svp-chips" role="group" aria-labelledby="svpFG">%s</span></p>'
               '<p class="svp-filtro"><span id="svpFL">Busco</span><span class="svp-chips" role="group" aria-labelledby="svpFL">%s</span></p>'
               '<p class="svp-cuenta" id="svpCuenta" aria-live="polite">%d servicios</p></div>') % (
        chips('g', [('', 'Todos')] + [('g%d' % i, c) for i, c in enumerate(GRUPOS_CORTO)]),
        chips('l', [('', 'Todo')] + [(lid, nom_l[lid]) for lid in orden]), len(servicios))
    tarjetas = []
    for s in sorted(servicios, key=lambda x: (orden.index(x[6]), x[0] not in pil)):
        sid = s[0]
        hs = herramientas_de(sid, titulos) if titulos else []
        herr = ('<details class="svp-srv-herr"><summary>%s %d herramienta%s en el Modo Inspector</summary><ul>%s</ul></details>' % (
            ico('lupa', 14), len(hs), '' if len(hs) == 1 else 's',
            ''.join('<li><a href="%s">%s</a></li>' % (_e(portal_liga(pg)), html.escape(nm)) for pg, nm in hs))) if hs else ''
        gs = ' '.join('g%d' % i for i, d in enumerate(de_grupo) if sid in d)
        libre = ACCESO[sid] == 'gratis'
        tarjetas.append(
            '          <li class="svp-srv%s" data-g="%s" data-l="%s"><span class="svp-srv-l">%s %s%s</span>'
            '<a class="svp-srv-n" href="%s">%s</a><p class="svp-srv-tx">%s</p>%s'
            '<p class="svp-srv-pie"><em class="svp-et%s">%s</em><span>Por encargo: %s</span></p>'
            '<p class="svp-srv-acc"><a class="svp-srv-ir" href="%s" aria-label="Revisar: %s">Revisar %s</a>'
            '<a class="svp-srv-ficha" href="servicio-%s.html" aria-label="Ficha de %s">Ver su ficha</a></p></li>' % (
                ' svp-srv-pilar' if sid in pil else '', gs, s[6], ico(ICO_LINEA[s[6]], 16), html.escape(nom_l[s[6]]),
                ' <b class="svp-pilar-et">Pilar</b>' if sid in pil else '', _e(sf.revisa_liga(sid)), html.escape(s[2]), html.escape(CORTA[sid]), herr,
                ' svp-et-libre' if libre else '', 'Gratis' if libre else '%d tokens' % tok,
                html.escape(cobro[sid][0].lower() + cobro[sid][1:]), _e(sf.revisa_liga(sid)), _e(s[2]), ico('flecha', 14), sid, _e(s[2])))
    return ('%s\n        %s\n        <ul class="svp-mostrador" id="svpMostrador">\n%s\n        </ul>\n'
            '        <p class="svp-vacio" id="svpVacio" hidden>Ningún servicio con esos dos filtros. <button type="button" class="svp-chip" id="svpTodos">Ver todos</button></p>\n'
            '        <p class="svp-nota"><b>%d tokens</b>: lo que gasta revisar un servicio o abrir una de sus herramientas en el Modo Inspector; te lo '
            'decimos antes de correrlo. Leer la plataforma es gratis. <b>Por encargo</b> se cotiza por escrito%s. '
            'Revisar no te libra de nada ni cumple por ti ante una autoridad. Cada perfil, en <a href="servicios-tu-perfil.html">Tu perfil</a>.</p>') % (
        pilares(titulos), filtros, '\n'.join(tarjetas), tok, ' (hoy, con código vigente)' if operan else ' (abre con el lanzamiento)')
