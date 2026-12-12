# -*- coding: utf-8 -*-
"""Modo Inspector › la estación de investigación y las puertas del Auditor (Ronda 87, 12-12-2026).

Cierra la modernización de los índices heredados con el molde de los
Observatorios y de la Estación Ciudadana (mo_observatorio.py: sus trazos, su
filtro en 3 vías y sus botones al Auditor):

- herramienta-inspector.html deja de ser la lista numerada de «las N
  aplicaciones» y es una estación: sus herramientas agrupadas por la familia
  de su servicio (servicios_planes.PORTAL y familias()), con el filtro en 3
  vías (por perfil, por familia y por lo que abre, más la búsqueda libre) y,
  en cada tarjeta, su página, su portal en el Inspector de Servicios y la
  pregunta lista en el Auditor (modo Inspector, &listo=1).
- numeros-herramientas-del-auditor.html presenta las puertas de hoy: los dos
  Observatorios, la Estación Ciudadana y Patrimonial, el Modo Inspector y los
  dos simuladores pilares.

**No trae cifras propias**: el nombre, la frase y la descripción de cada
herramienta son los de HERRAMIENTAS (apartados.py); su servicio, su familia,
su tipo y lo que gasta salen de servicios_planes (PORTAL, etiqueta_de());
los perfiles, de rapidos(). El conteo del filtro lo cuenta el navegador de lo
que queda a la vista. Una herramienta sin servicio en PORTAL (salvo las de
NO_HERRAMIENTA) detiene la generación.
"""
from urllib.parse import quote

import auditor_bento
import mo_observatorio as ob
import servicios_planes as sp

ARCHIVO = 'herramienta-inspector.html'
ESTILOS = ['mo-observatorio.css']
SCRIPTS = ['filtros3.js']
ZONA = 'ieApps'

# Las preguntas de los botones al Auditor: deben estar en el banco (preguntas_auditor.json).
PREGUNTA_INSPECTOR = '¿Qué puedo investigar en el Modo Inspector?'
PREGUNTA_PUERTAS = 'Modo Inspector'

# Las puertas de numeros-herramientas-del-auditor.html: (página, trazo, frase). El nombre sale del título de la página
# (apartados.herr_titulos()); una página que no exista o un trazo que no esté en auditor_bento.TRAZOS detiene la generación.
PUERTAS = [
    ('herramienta-megaobras.html', 'edificio', 'Las megaobras de cada sexenio y los rescates: lo prometido, lo pagado y la diferencia.'),
    ('herramienta-ambiente.html', 'hoja', 'El gasto que no aparece en el recibo: el daño ambiental, su presupuesto y sus crisis.'),
    ('herramienta-calculadora.html', 'casa', 'Tu sueldo y tus impuestos, tu predial y tu patrimonio, la deuda y el presupuesto.'),
    (ARCHIVO, 'lupa', 'Las herramientas de investigación, por familia y con filtros: listas, contratos, facturas y expedientes.'),
    ('pld-simulador-antilavado.html', 'escudo', 'Los umbrales de tu actividad, tu estructura de cumplimiento y el calendario, con su artículo.'),
    ('fiscal-simulador-2027.html', 'moneda', 'Tu régimen, tu declaración anual y la lista de blindaje, con la ley a la vista.'),
]


def _apps(h, modulo_archivo):
    """[(página, nombre, frase, descripción, servicio, tipo)] de las herramientas del Modo Inspector, en su orden."""
    out = []
    for clave, _ico, nombre, frase, desc in h[7]:
        pag = modulo_archivo(h[0], clave)
        if pag in sp.NO_HERRAMIENTA:
            continue
        if pag not in sp.PORTAL:
            raise SystemExit('insp_estacion.py: %s no tiene servicio en servicios_planes.PORTAL' % pag)
        out.append((pag, nombre, frase, desc, sp.PORTAL[pag][0], sp.PORTAL[pag][1]))
    return out


def construir(h, servicios, lineas, perfiles, modulo_archivo, pregunta_de):
    """El bloque de la estación. pregunta_de(página, nombre): la pregunta con que el Auditor abre esa herramienta."""
    apps = _apps(h, modulo_archivo)
    nom_sv = {s[0]: s[2] for s in servicios}
    fam_sv = {s[0]: s[6] for s in servicios}
    linea = {l[0]: l for l in lineas}
    vistas = sp.rapidos(servicios, perfiles)
    por = {}
    for a in apps:
        por.setdefault(fam_sv[a[4]], []).append(a)
    orden = [lid for lid in sp.orden_familias(servicios, lineas) if lid in por]
    if sum(len(v) for v in por.values()) != len(apps) or set(por) - set(orden):
        raise SystemExit('insp_estacion.py: una herramienta quedó fuera de las familias de Servicios')
    tipos = [k for k in ('sim', 'rev') if any(a[5] == k for a in apps)]
    secs = []
    for lid in orden:
        tarjetas = []
        for pag, nombre, frase, desc, sid, tipo in por[lid]:
            p = ' '.join(rid for rid, _rot, ids in vistas if sid in ids)
            tarjetas.append(
                '<li class="ie-app" data-f3-item data-fam="%s" data-tipo="%s" data-p="%s">'
                '<p class="ie-frase">%s%s</p><h3 class="ie-nom"><a href="%s">%s</a></h3><p class="ie-desc">%s</p>'
                '<p class="ie-meta"><span class="ie-chip">%s</span> Servicio: <b>%s</b> · %s en el Modo Inspector</p>'
                '<p class="ie-acc"><a class="ie-b ie-b1" href="%s">Abrir su página</a>'
                '<a class="ie-b" href="%s">Abrir en el Inspector de Servicios</a>'
                '<a class="ie-b" href="herramienta-inspector-pregunta.html?modo=inspector&amp;q=%s&amp;listo=1" data-modo="inspector">Preguntar al Auditor</a></p></li>'
                % (lid, tipo, p, ob.ico('panel' if tipo == 'sim' else 'lupa', 18), ob.esc(frase), pag, ob.esc(nombre), desc,
                   ob.esc(auditor_bento.TIPOS[tipo]), ob.esc(nom_sv[sid]), sp.etiqueta_de(sid),
                   pag, ob.esc(sp.portal_liga(pag)), quote(pregunta_de(pag, nombre))))
        secs.append('<section class="mob-sec ie-fam" data-f3-grupo aria-labelledby="ieFam-%s">'
                    '<h2 class="mob-sec-tit" id="ieFam-%s">%s%s</h2><p class="mob-lead">%s</p><ul class="ie-lista">%s</ul></section>'
                    % (lid, lid, ob.ico(sp.ICO_LINEA[lid], 22), ob.esc(linea[lid][2]), linea[lid][3], ''.join(tarjetas)))
    filtro = ob.filtro3(
        ZONA, 'herramientas', [(rid, rot) for rid, rot, _ids in vistas],
        [('fam', 'Familia', [(lid, sp.LINEAS_CORTO[lid]) for lid in orden]),
         ('tipo', 'Qué abre', [(k, auditor_bento.TIPOS[k]) for k in tipos])],
        'busca una herramienta, una lista o un trámite',
        'Las vistas por perfil son las del Inspector de Servicios. Leer la página de cada herramienta es gratis; revisarla en el '
        'Modo Inspector gasta lo que dice su tarjeta, y el Inspector te lo dice antes de empezar.', 'las')
    otras = [t for t in h[7] if modulo_archivo(h[0], t[0]) in sp.NO_HERRAMIENTA]
    mas = ''.join('<a class="mob-mapa" href="%s">%s<b>%s</b><span>%s</span></a>' % (modulo_archivo(h[0], t[0]), ob.ico('maletin', 22), ob.esc(t[2]), t[4])
                  for t in otras)
    return ('<div class="mob ie" id="mobRaiz">\n'
            '<p class="mob-lead">Cada herramienta pertenece a un servicio del Modo Inspector. Fíltralas por tu perfil, por su familia o por lo que '
            'abren, o escribe lo que buscas; después abre su página, llévala al Inspector de Servicios o deja la pregunta lista en el Auditor.</p>\n'
            '%s\n<div id="%s">\n%s\n</div>\n%s\n%s\n</div>'
            % (filtro, ZONA, '\n'.join(secs), ('<div class="mob-mapas">%s</div>' % mas) if mas else '',
               ob.puente([('inspector', 'Inspector', PREGUNTA_INSPECTOR, 'Lo que revisa cada herramienta y por dónde empezar', 'lupa')])))


def puertas(titulos, existe):
    """El bloque de numeros-herramientas-del-auditor.html: las puertas de hoy, cada una a su página."""
    tarjetas = []
    for pag, trazo, frase in PUERTAS:
        if pag not in titulos or not existe(pag):
            raise SystemExit('insp_estacion.py: la puerta %s no existe o no tiene título en herr_titulos()' % pag)
        if trazo not in auditor_bento.TRAZOS:
            raise SystemExit('insp_estacion.py: el trazo «%s» no está en auditor_bento.TRAZOS' % trazo)
        tarjetas.append('<a class="mob-mapa ie-puerta" href="%s">%s<b>%s</b><span>%s</span></a>' % (pag, ob.ico(trazo, 22), ob.esc(titulos[pag]), ob.esc(frase)))
    return ('<div class="mob ie" id="mobRaiz">\n<div class="mob-mapas ie-puertas">%s</div>\n'
            '<p class="mob-nota">Leer cada página es gratis. Las cifras llevan su etiqueta: oficial, del documento del gobierno; auditada, calculada '
            'con datos oficiales y con su operación a la vista; pendiente, la que aún no se ha transparentado, con quién la debe.</p>\n%s\n</div>'
            % (''.join(tarjetas),
               ob.puente([('inspector', 'Inspector', PREGUNTA_PUERTAS, 'Las herramientas de investigación, desde la plática', 'lupa')])))
