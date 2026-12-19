#!/usr/bin/env python3
"""La Enciclopedia se vuelve Planisferio (Ronda 7, decisión del autor, 22-11-2026).

«La antigua Enciclopedia se convierte en Planisferio»: lo que vivía en Números,
Datos y Aprende se reparte en las diez dimensiones del Planisferio, cada página
autónoma, con sus migas «Planisferio › <Dimensión> › …» y la pestaña Planisferio
marcada. La Biblioteca del Erario (el diccionario, el glosario, las fuentes, el
marco legal, las preguntas frecuentes y los expedientes de control interno) se
queda en Comunidad; Garantías cívicas se muda al Noticiero, y las cuatro portadas
de la Enciclopedia quedan solo para la administración.

Ningún archivo cambia de nombre (las ligas viejas siguen sirviendo) y ninguna
cifra se mueve: cambian la pestaña, las migas y por dónde se llega.

La regla va por el nombre del archivo, porque la usan tres lugares que deben dar
lo mismo: servicios_fichas.pestana_de() (Python), volver-auditor.js (el
navegador) y vinculos_auditor.py (la revisión). `python3 traslado.py --prueba`
compara la regla de Python con la de volver-auditor.js sobre todas las páginas.
"""
import glob
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Las cuatro portadas de la Enciclopedia: solo para la administración (acceso.js las cierra a quien no lo es).
PRIVADAS = ('enciclopedia-auditavision.html', 'sigue-el-dinero.html', 'descarga-los-datos.html', 'aprende.html')
# A dónde lleva hoy una liga pública que apuntaba a una portada privada.
SUSTITUTA = {'enciclopedia-auditavision.html': 'planisferio.html', 'sigue-el-dinero.html': 'planisferio-dim-financiera.html',
             'descarga-los-datos.html': 'planisferio.html', 'aprende.html': 'diccionario.html'}
# Una liga vieja con ancla o ?abrir= que ya tiene su página propia.
ANCLAS = {'aprende.html#trivia': 'numeros-trivia-presidentes.html', 'sigue-el-dinero.html?abrir=eb-cuenta-federal': 'numeros-estado-de-resultados.html'}
# La Biblioteca del Erario se queda en Comunidad (su portada es diccionario.html).
BIBLIOTECA = r'^(diccionario|biblioteca-(?:colecciones|base|terminos|encargo)|glosario|fuentes-oficiales|marco-legal|preguntas-frecuentes|expedientes-investigacion|expediente-[a-z0-9-]+)\.html$'
# Garantías cívicas va al Noticiero.
NOTICIERO = r'^garantias(-[a-z0-9-]+)?\.html$'
# Cada página de la antigua Enciclopedia, a su dimensión. La primera regla que coincide gana (van de lo particular a lo general).
REGLAS = [
    (r'^(numeros-egreso-(adefas|costo-financiero)|numeros-la-deuda)\.html$', 'deuda'),
    (r'^(herramienta-megaobras(-[a-z0-9-]+)?|contratos-publicos)\.html$', 'inversion'),
    (r'^(herramienta-ambiente(-[a-z0-9-]+)?|datos-(medio-ambiente|ambiente-[a-z0-9-]+|justicia-ambiental(-[a-z0-9-]+)?)|aprende-recursos-naturales|contexto-dimensional-ambiental)\.html$', 'ambiental'),
    # Ronda 99I: las dos dimensiones nuevas van antes que la regla general de su familia.
    (r'^datos-legislativo-elecciones\.html$', 'electoral'),
    (r'^herramienta-calculadora-(predial|inmueble)\.html$', 'vivienda'),
    # Ronda 99M: el simulador laboral y la calculadora de costo patronal son de la dimensión laboral.
    (r'^herramienta-calculadora-(laboral|patronal)\.html$', 'laboral'),
    (r'^(datos-(poder-legislativo|legislativo-[a-z0-9-]+)|marco-legal-tres-niveles)\.html$', 'legislativa'),
    (r'^datos-(poder-judicial|judicial-[a-z0-9-]+)\.html$', 'judicial'),
    (r'^datos-salud(-[a-z0-9-]+)?\.html$', 'salud'),
    (r'^contexto-dimensional-social\.html$', 'social'),
    (r'^(aprende-fraude-en-numeros|penal-[a-z0-9-]+)\.html$', 'penal'),   # Ronda 98B: el portal de riesgo penal económico
    (r'^(herramienta-inspector(-[a-z0-9-]+)?|expedientes|informes-[a-z0-9-]+|datos-administracion-publica(-[a-z0-9-]+)?|aprende-auditoria|numeros-herramientas-del-auditor)\.html$', 'administracion'),
    (r'^fiscal-[a-z0-9-]+\.html$', 'financiera'),
    (r'^pld-[a-z0-9-]+\.html$', 'financiera'),   # Ronda 55: el simulador antilavado
    (r'^(numeros-[a-z0-9-]+|datos-[a-z0-9-]+|radar-[a-z0-9-]+|contexto-dimensional-[a-z0-9-]+|herramienta-calculadora(-[a-z0-9-]+)?|simulador-presupuesto)\.html$', 'financiera'),
]
# Las del Auditor que empiezan como herramienta del Inspector, pero son del chat.
DEL_AUDITOR = ('herramienta-inspector-pregunta.html', 'herramienta-inspector-dictamen.html')

# Lo que dice cada dimensión de sí misma en su página (las mismas de planisferio.DIMENSIONES, con su índice de páginas).
DIM_PAG = 'planisferio-dim-%s.html'


def dim_de(archivo):
    """La dimensión del Planisferio de una página de la antigua Enciclopedia, o None."""
    a = archivo.split('#')[0].split('?')[0]
    if a in DEL_AUDITOR or a in PRIVADAS:
        return None
    for rx, d in REGLAS:
        if re.match(rx, a):
            return d
    return None


def pestana(archivo):
    """La pestaña que manda el traslado, o None si la página no es de la antigua Enciclopedia."""
    a = archivo.split('#')[0].split('?')[0]
    if a in PRIVADAS:
        return 'Administración'
    if re.match(BIBLIOTECA, a):
        return 'Comunidad'
    if re.match(NOTICIERO, a):
        return 'Noticiero'
    if dim_de(a):
        return 'Planisferio'
    return None


def js():
    """La misma regla para el navegador (volver-auditor.js la lleva escrita; la prueba compara)."""
    return {'priv': list(PRIVADAS), 'bib': BIBLIOTECA, 'not': NOTICIERO, 'reglas': REGLAS, 'aud': list(DEL_AUDITOR)}


def sin_privadas(texto):
    """Ninguna liga pública a las portadas de la Enciclopedia: cada una va a su sustituta (Planisferio o la Biblioteca).
    Las anclas se conservan solo si la sustituta las tiene; si no, se quitan."""
    def cambia(m):
        f, resto = m.group(3), m.group(4) or ''
        return '%s%s="%s"' % (m.group(1), m.group(2), ANCLAS.get(f + resto) or _resuelve(f, resto) or SUSTITUTA[f])
    return re.sub(r'(\s)(href|data-numeros)="(%s)([?#][^"]*)?"' % '|'.join(re.escape(p) for p in PRIVADAS), cambia, texto)


_MAPAS = {}


def _resuelve(f, resto):
    """Una liga vieja con ?abrir= o #ancla, a la página que ya tiene su portada (abrir_a_pagina y hash_a_pagina de apartados.py)."""
    if not resto:
        return None
    if f not in _MAPAS:
        # Ronda 62B: si apartados.py corre como programa (el flujo diario), sus mapas viven en __main__; importarlo
        # de nuevo traia una copia sin llenar y la liga caia en la sustituta general.
        import sys
        apartados = sys.modules.get('__main__') if hasattr(sys.modules.get('__main__'), 'NUMEROS_ABRIR') else None
        if apartados is None:
            import apartados
        a = next((x for x in apartados.APARTADOS if x['archivo'] == f), {})
        _MAPAS[f] = (a.get('abrir_a_pagina') or {}, a.get('hash_a_pagina') or {})
    ab, ha = _MAPAS[f]
    q = re.search(r'[?&]abrir=([A-Za-z0-9_-]+)', resto)
    h = resto.split('#', 1)[1] if '#' in resto else ''
    return (q and ab.get(q.group(1))) or (h and ha.get(h)) or None


def _txt(t):
    import html as _h
    return _h.unescape(re.sub(r'<[^>]+>', '', t or '')).strip()


def _corta(t, tope=110):
    """La descripción de una tarjeta, en una línea: la primera oración si cabe; si no, hasta la última palabra entera."""
    t = re.sub(r'\s+', ' ', t or '').strip()
    t = re.sub(r'\s*…$', '', t)  # la descripción de la página ya puede venir cortada
    if len(t) <= tope:
        return t
    for m in re.finditer(r'\.(?=\s)', t[:tope]):
        o = t[:m.end()]
        if len(o) >= 30 and not re.search(r'\b(arts?|núm|fr|p|pp|vs|etc|Lic|Dr|Sr|Sra|[A-Z])\.$|\d\.$', o):
            return o
    c = t[:tope + 1]
    c = c[:c.rfind(' ')] if ' ' in c else c[:tope]
    c = re.sub(r'(?:[\s,;:(«—-]+(?:de|del|a|al|y|o|la|el|los|las|en|que|lo|su|sus|con|por|para|un|una|se))+$', '', c.rstrip(' ,;:(«—-'), flags=re.I)
    return c.rstrip(' ,;:(«—-') + '…'


# Ronda 83 (11-12-2026): el destino insignia de una dimensión, la página interactiva por la que conviene empezar.
# (página o página#pestaña, frase). Sale primero en planisferio-dim-<id>.html; si la página no existe, se detiene.
INSIGNIA = {
    'inversion': ('herramienta-megaobras.html', 'El observatorio interactivo de la dimensión: el pulso en vivo, los sexenios, tu propia investigación y la huella ambiental.'),
    # Ronda 85: la Estación Ciudadana y Patrimonial, en la dimensión financiera y, por su pestaña, en la de deuda.
    'financiera': ('herramienta-calculadora.html', 'La estación interactiva de la dimensión: tu sueldo y tus impuestos, tu predial y tu patrimonio, el reloj de la deuda y el presupuesto que repartes tú.'),
    'deuda': ('herramienta-calculadora.html#deuda', 'El reloj de la deuda pública, en la Estación Ciudadana y Patrimonial: lo que el país debe y paga, por segundo, con su operación a la vista.'),
    'ambiental': ('herramienta-ambiente.html', 'El observatorio interactivo de la dimensión: el reloj del daño, tu factura ambiental, el presupuesto y las crisis, y el auditor del sector con los proyectos en el mapa.'),
    # Ronda 87 (12-12-2026): las diez dimensiones tienen su destino insignia. Donde no hay un observatorio, es el portal
    # ya cotejado de la dimensión. **Una dimensión nueva de planisferio.DIMENSIONES necesita aquí su renglón**
    # (revisa_insignia(), que corre en --prueba y al generar): con una página que exista y sea del Planisferio, y sin cifras.
    'administracion': ('herramienta-inspector.html', 'La estación de investigación de la dimensión: los expedientes de la Auditoría Superior, el auditor de entes de los tres niveles, las listas del SAT y los contratos, por familia y con filtros.'),
    # Ronda 98B: la dimensión penal mira el riesgo penal económico de empresas e inversionistas, no la nota roja.
    'penal': ('penal-riesgo-economico.html', 'La puerta de la dimensión, para empresas, inversionistas y despachos: lo que la ley prevé sobre la responsabilidad penal de una empresa, el lavado de dinero, las facturas falsas, el fraude y la corrupción en contratos públicos, con cada artículo citado.'),
    'judicial': ('datos-poder-judicial.html', 'El portal de la dimensión: la estructura del Poder Judicial, su presupuesto, sus sueldos, la elección judicial y lo que resuelve con su dinero.'),
    'legislativa': ('datos-poder-legislativo.html', 'El portal de la dimensión: quiénes legislan, cómo se eligen, cuándo sesionan y lo que gastan los congresos de los estados.'),
    'salud': ('datos-salud-publica.html', 'El portal de la dimensión: lo que gasta el sistema público de salud y lo que resuelve con ese dinero, institución por institución.'),
    'social': ('contexto-dimensional-social.html', 'El contexto de la dimensión: a dónde llegan los programas sociales y qué se sabe de sus resultados.'),
    # Ronda 99I (16-12-2026): las doce dimensiones tienen su destino insignia.
    'electoral': ('datos-legislativo-elecciones.html', 'El portal de la dimensión: qué se vota en la próxima jornada, las etapas del proceso, cómo evaluar una candidatura y quién puede reelegirse.'),
    # Ronda 102: la economía tampoco tiene observatorio propio; su puerta es donde ya vive el gasto federal en desarrollo económico.
    'economia': ('numeros-egreso-desarrollo-economico.html', 'La consulta de la dimensión: lo que el Gobierno federal gasta en desarrollo económico, de la energía y los combustibles al campo, el transporte y la ciencia.'),
    # Ronda 101: la educación todavía no tiene observatorio propio; su puerta es donde ya vive el gasto federal en educación.
    'educacion': ('numeros-ramos-y-dependencias.html', 'La consulta de la dimensión: en qué ramos y dependencias está el gasto federal en educación, de la Secretaría de Educación Pública al fondo de la nómina educativa.'),
    'laboral': ('herramienta-calculadora-laboral.html', 'El simulador de la dimensión: tu finiquito o tu liquidación con la Ley Federal del Trabajo, renglón por renglón, junto al empleo y la informalidad de tu estado.'),
    'vivienda': ('herramienta-calculadora-predial.html', 'El simulador de la dimensión: cuánto predial te toca con la Ley de Ingresos de tu municipio, junto al precio de la vivienda en tu estado.'),
}


# Ronda 87: las Auditorías en imágenes que tocan cada dimensión, para la banda al pie de planisferio-dim-<id>.html.
# **Solo sus ids** (lectura nuestra de a qué dimensión toca cada investigación): el título, la página, el expediente y la
# miniatura salen del catálogo único (mo_observatorio.relacionadas()). Una investigación que no exista detiene la
# generación; una dimensión sin investigaciones que le toquen de verdad se queda sin banda, no se rellena.
DIM_AUDITORIAS = {
    'financiera': ['reforma-fiscal-2027', 'salario-recaudacion', 'ramo-33', 'huachicol-fiscal', 'impuesto-predial-mexico', 'nomina-aguinaldo-isr', 'multas-recargos-fiscales-2027',
                   'compras-municipales-ramo33', 'empleo-formal-costo-patronal'],
    'deuda': ['deuda-soberana', 'deuda-congreso-2027', 'fobaproa', 'farac-carretero', 'semaforo-deuda-estados'],
    'inversion': ['inversion-megaobras', 'tren-maya', 'dos-bocas', 'aifa', 'tren-toluca', 'refineria-tula', 'pemex-cfe-erario'],
    'ambiental': ['crisis-ambiental', 'agua-sequia-estados', 'aire-emisiones-transicion', 'guaymas-gas', 'obras-alerta-ambiental'],
    'legislativa': ['deuda-congreso-2027', 'congreso-remuneraciones', 'elecciones-2027-dinero'],
    # Ronda 99D: la judicial ya tiene una investigación que le toca de verdad.
    'judicial': ['poder-judicial-cuentas'],
    'salud': ['medicamentos-imss', 'megafarmacia', 'imss-bienestar-proveedores', 'imss-viabilidad-2035', 'seguro-popular'],
    'social': ['programas-sociales-2027', 'universidades-becas-asf', 'ramo-33', 'salario-recaudacion', 'empleo-formal-costo-patronal'],
    'administracion': ['contratos-69b', 'publicidad-oficial', 'ine-contratos', 'nepotismo-conflictos-interes'],
    # Ronda 99I: las investigaciones que tocan lo electoral y la vivienda.
    'electoral': ['elecciones-2027-dinero', 'ine-contratos'],
    'vivienda': ['impuesto-predial-mexico', 'antilavado-inmobiliario'],
    # Ronda 99M: las investigaciones que tocan el trabajo.
    'laboral': ['empleo-formal-costo-patronal', 'nomina-aguinaldo-isr', 'salario-recaudacion'],
    # Ronda 102: la investigación que toca la economía y la energía.
    'economia': ['pemex-cfe-erario'],
    # Ronda 101: la investigación que toca la educación.
    'educacion': ['universidades-becas-asf'],
    'penal': ['riesgo-penal-compliance', 'fraude-mexico', 'fraudes-financieros-condusef', 'seguridad-guardia-nacional', 'antilavado-inmobiliario', 'huachicol-fiscal'],
}


def revisa_insignia():
    """Ronda 87: ninguna dimensión del Planisferio se queda sin destino insignia. Devuelve la lista de lo que falla:
    una dimensión sin renglón, un renglón de una dimensión que no existe, una página que no existe o que no es de una
    dimensión del Planisferio, una frase vacía o con una cifra."""
    import planisferio
    dims = [d[0] for d in planisferio.DIMENSIONES]
    mal = ['la dimensión %s no tiene destino insignia' % d for d in dims if d not in INSIGNIA]
    mal += ['INSIGNIA nombra una dimensión que no existe (%s)' % d for d in INSIGNIA if d not in dims]
    mal += ['DIM_AUDITORIAS nombra una dimensión que no existe (%s)' % d for d in DIM_AUDITORIAS if d not in dims]
    for d, (f, texto) in sorted(INSIGNIA.items()):
        pag = f.split('#')[0]
        if not os.path.exists(os.path.join(RAIZ, pag)):
            mal.append('el destino insignia de %s (%s) no existe' % (d, pag))
        elif not dim_de(pag):
            mal.append('el destino insignia de %s (%s) no es una página de una dimensión del Planisferio' % (d, pag))
        if not texto.strip() or re.search(r'\d', texto):
            mal.append('la frase del destino insignia de %s va vacía o trae una cifra' % d)
    return mal


def paginas_dim():
    """Las diez páginas del Planisferio con todo lo que trae cada dimensión (planisferio-dim-<id>.html). Se arman con las
    páginas ya generadas: su título, su entrada y su sección (la miga que va antes de ella). No traen cifras."""
    import html as _h
    import planisferio
    por = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, '*.html'))):
        b = os.path.basename(f)
        d = dim_de(b)
        if not d:
            continue
        s = open(f, encoding='utf-8', errors='ignore').read()
        if re.search(r'http-equiv="refresh"|location\.replace\(\'[^\']+\'\);\s*</script>\s*</head>', s[:3000]) or '<h1' not in s:
            continue  # una redirección
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        de = re.search(r'<meta name="description" content="([^"]*)"', s)
        mg = re.search(r'<nav class="apartado-migas".*?</nav>', s, re.S)
        cr = re.findall(r'<a href="([^"]+)">([^<]+)</a>', mg.group(0)) if mg else []
        grupo = cr[-1][1] if cr and cr[-1][0] not in (DIM_PAG % d, 'planisferio.html', 'index.html') else ''
        tit = _txt(h1.group(1)) if h1 else b
        desc = _txt(_h.unescape(de.group(1))) if de else ''
        por.setdefault(d, {}).setdefault(grupo, []).append((tit, _corta(desc), b))
    out = []
    mal = revisa_insignia()
    if mal:
        raise SystemExit('traslado.py: ' + '; '.join(mal))
    todas = {b: (t, x) for G in por.values() for v in G.values() for t, x, b in v}
    for d, ico, nom, que, *_ in planisferio.DIMENSIONES:
        G = por.get(d, {})
        n = sum(len(v) for v in G.values())
        secs = []
        ins = INSIGNIA[d][0].split('#')[0] if d in INSIGNIA else ''
        if d in INSIGNIA:
            # Ronda 83: el destino insignia de la dimensión va primero, con el título y la entrada de su propia página.
            f, texto = INSIGNIA[d]
            if f.split('#')[0] not in todas:
                raise SystemExit('traslado.py: el destino insignia de la dimensión %s (%s) no existe' % (d, f))
            t, x = todas[f.split('#')[0]]
            secs.append({'id': 'insignia', 'titulo': 'Empieza por aquí', 'texto': texto,
                         'tarjetas': [('', _h.escape(t), _h.escape(x), f, '', '')]})
        # Ronda 99F (16-12-2026, decisión del autor): arriba van solo tres bloques (el destino insignia, las Auditorías en
        # imágenes de la dimensión y el mapa por estado); las páginas de consulta, que eran decenas de tarjetas sueltas,
        # quedan vivas pero plegadas al pie, en un solo desplegable cerrado, agrupadas como antes. Sin cifras propias:
        # el conteo se cuenta de lo que se lista.
        if DIM_AUDITORIAS.get(d):
            import mo_observatorio
            secs.append({'id': 'auditorias', 'titulo': 'Auditorías en imágenes de esta dimensión', 'texto': '', 'sin_cab': True, 'tarjetas': [],
                         'n': len(DIM_AUDITORIAS[d]),
                         'bloque': '<div class="mob">%s</div>' % mo_observatorio.relacionadas(
                             DIM_AUDITORIAS[d], 'Auditorías en imágenes de esta dimensión',
                             'Investigaciones de la plataforma que tocan esta dimensión, paso a paso y con su expediente. '
                             'Guárdalas en tu portafolio para seguirlas.')})
        secs.append({'id': 'por-estado', 'titulo': 'Explorar esta dimensión por estado', 'texto': '', 'sin_cab': True, 'tarjetas': [],
                     'bloque': ('<div class="mob"><section class="mob-rels pl-dim-mapa" aria-labelledby="plDimMapaTit">'
                                '<h2 class="mob-rels-tit" id="plDimMapaTit">Explorar esta dimensión por estado</h2>'
                                '<p class="mob-lead">El mapa de las 32 entidades con las lentes de esta dimensión: toca un estado para ver su ficha y entrar a su portal.</p>'
                                '<p><a class="pl-dim-mapa-b" href="planisferio.html?d=%s">%s<span>Abrir el mapa en la dimensión %s</span></a></p>'
                                '</section></div>' % (d, planisferio.trazo(d, 20), _h.escape(nom.lower())))})
        grupos, cuenta = [], 0
        for g in sorted(G, key=lambda g: (g != '', -len(G[g]), g)):
            if [x[2] for x in G[g]] == [ins]:
                continue  # Ronda 87: el grupo que solo trae el destino insignia ya está arriba, en «Empieza por aquí»
            cuenta += len(G[g])
            grupos.append('<section class="pl-arch-g"><h3>%s <small>%d %s</small></h3><ul>%s</ul></section>' % (
                _h.escape(g or 'Lo principal'), len(G[g]), 'página' if len(G[g]) == 1 else 'páginas',
                ''.join('<li><a href="%s"><b>%s</b>%s</a></li>' % (f, _h.escape(t), ('<span>%s</span>' % _h.escape(x)) if x else '')
                        for t, x, f in G[g])))
        if grupos:
            secs.append({'id': 'archivo', 'titulo': 'Archivo de consulta detallada', 'texto': '', 'sin_cab': True, 'tarjetas': [], 'n': cuenta,
                         'bloque': ('<details class="pl-arch"><summary><span>Archivo de consulta detallada · %d %s</span>'
                                    '<small>Las páginas de consulta de esta dimensión, agrupadas por tema, cada una con sus fuentes.</small></summary>'
                                    '<div class="pl-arch-c">%s</div></details>'
                                    % (cuenta, 'página' if cuenta == 1 else 'páginas', ''.join(grupos)))})
        out.append({
            'archivo': DIM_PAG % d, 'menu': '%s · todo lo de esta dimensión' % nom, 'menu_archivo': 'planisferio.html',
            'padre': ('planisferio.html', 'Planisferio'), 'icono': ico, 'sin_icono_lema': True, 'lema': 'Planisferio · dimensión %s' % nom.lower(),
            'titulo': 'Dimensión %s: todo lo que trae' % nom.lower(),
            'entrada': _h.escape(que),
            'secciones': secs or [{'id': 'g-vacia', 'titulo': 'Por ahora, solo el mapa', 'texto': 'Esta dimensión aún no tiene páginas propias fuera del mapa y los portales.', 'tarjetas': []}],
            'estilos': ['mo-observatorio.css', 'planisferio.css'], 'sin_saltos': True})
    return out


def prueba():
    archivos = sorted(os.path.basename(f) for f in glob.glob(os.path.join(RAIZ, '*.html')))
    py = {f: pestana(f) for f in archivos}
    prog = ("global.window={location:{pathname:'/x.html',search:''}};global.document={addEventListener:function(){},querySelector:function(){return null}};"
            "global.sessionStorage={getItem:function(){return null},setItem:function(){}};"
            "var s=require('fs').readFileSync(%s,'utf8');var m=s.match(/\\/\\* traslado \\*\\/([\\s\\S]*?)\\/\\* fin traslado \\*\\//);"
            "eval(m[1]);console.log(JSON.stringify(%s.map(function(f){return traslado(f)})));"
            % (json.dumps(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'volver-auditor.js')), json.dumps(archivos)))
    r = subprocess.run(['node', '-e', prog], capture_output=True, text=True)
    if r.returncode:
        print('✗ traslado: no corrió la regla de volver-auditor.js', r.stderr[:400])
        return 1
    nav = dict(zip(archivos, json.loads(r.stdout)))
    mal = [(f, py[f], nav[f]) for f in archivos if py[f] != nav[f]]
    for f, a, b in mal[:20]:
        print('✗ traslado: %s es %s en Python y %s en el navegador' % (f, a, b))
    cuenta = {}
    for f in archivos:
        d = dim_de(f)
        if d:
            cuenta[d] = cuenta.get(d, 0) + 1
    if mal:
        return 1
    ins = revisa_insignia()
    for x in ins:
        print('✗ traslado: ' + x)
    if ins:
        return 1
    print('✓ traslado: las %d dimensiones del Planisferio tienen su destino insignia' % len(INSIGNIA))
    print('✓ traslado: %d páginas al Planisferio (%s), la misma regla en Python y en el navegador'
          % (sum(cuenta.values()), ', '.join('%s %d' % kv for kv in sorted(cuenta.items()))))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(json.dumps(js(), ensure_ascii=False, indent=1))
