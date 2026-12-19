"""Los estados de cuenta y los recursos interactivos que el Auditor Virtual
ofrece al contestar (pedido del autor, 24-10-2026).

Dos catalogos, escritos a mano y comprobados al generar:

- ESTADOS_CUENTA: cada estado de cuenta que la plataforma expide (el civico,
  el ambiental, el de cada presidente, el de la diputacion federal y local,
  el de la senaduria, el de la Corte, el de cada estado y el de cada
  municipio). El bot los reconoce cuando le piden «estado de cuenta de…» y
  lleva directo al documento.
- RECURSOS: los mapas, relojes, contadores, tableros y simuladores de la
  Enciclopedia y de las herramientas. El bot los ofrece al pie de una
  respuesta («Ver mapa», «Ver fiscalizacion», «Ver reloj»…) cuando la
  pregunta toca su tema, y los abre directo si se los piden («el mapa de la
  deuda»).

Un mapa, reloj o simulador nuevo no esta terminado hasta que tiene su renglon
aqui (AGENTS.md §5 ter). Ninguno lleva cifras: solo dicen que hay y donde.
Si un archivo o un ancla deja de existir, la generacion se detiene."""
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPIDE = 'radar-estado-de-cuenta.html'

# (id, pregunta de ejemplo, icono, titulo, enlace, que trae, palabras con que
# se pide). Ante un empate gana el primero: por eso el congreso local va antes
# que la diputacion federal («diputado local» lleva las dos palabras).
# El enlace con %s recibe la clave del estado (JAL, NL…); el del congreso
# local, el documento de ese congreso (dip-loc-jal), que sale de 'dl'.
ESTADOS_CUENTA = [
    ('civico', 'Dame mi estado de cuenta cívico', '🧾', 'Tu estado de cuenta cívico', 'herramienta-calculadora-ticket.html',
     'Escribe lo que ganas y ve lo que te retienen y a dónde va cada peso de tu impuesto, en un documento con folio y huella.',
     'civico mi tu personal propio impuesto impuestos isr sueldo ingreso retienen calculadora'),
    ('ambiental', 'Mi estado de cuenta ambiental', '🌎', 'Tu estado de cuenta ambiental', 'herramienta-ambiente-ticket.html',
     'Lo que ya te cargaron a tu nombre: tu parte de la deuda, de sus intereses y del daño ambiental, con tu basura del año.',
     'ambiental ambiente ecologico naturaleza contaminacion dano basura'),
    ('presidentes', 'Estado de cuenta de los presidentes', '🏛️', 'El estado de cuenta de cada presidente', EXPIDE,
     'De Salinas a Sheinbaum: lo que entró, lo que se gastó, la deuda que recibió y la que entregó y lo que la ASF dejó por aclarar, con su semáforo.',
     'presidente presidentes presidenta sexenio sexenios administracion administraciones gobierno federal ejecutivo'),
    ('dip-loc', 'Estado de cuenta de un diputado local', '🏛️', 'El estado de cuenta de un congreso local', EXPIDE + '?doc=dip-loc-%s',
     'El cargo de diputada o diputado local en cualquiera de los 32 congresos, con lo que su congreso tiene documentado.',
     'local locales congreso congresos estatal legislatura'),
    ('dip-fed', 'Estado de cuenta de un diputado', '🏛️', 'El estado de cuenta de la diputación federal', EXPIDE + '?doc=dip-fed',
     'El cargo de diputada o diputado federal: su dieta, su remuneración anual, sus asesores y lo que cuesta la Cámara.',
     'diputado diputados diputada diputadas diputacion camara federal federales curul'),
    ('senado', 'Estado de cuenta de un senador', '🏛️', 'El estado de cuenta de la senaduría', EXPIDE + '?doc=senado',
     'El cargo de senadora o senador: su dieta, su remuneración anual bruta y neta, sus asesores y la auditoría de la ASF al Senado.',
     'senador senadores senadora senadoras senado senaduria escano'),
    ('scjn', 'Estado de cuenta de la Suprema Corte', '⚖️', 'El estado de cuenta de la Suprema Corte', EXPIDE + '?doc=scjn',
     'El cargo de ministra o ministro: su remuneración, su ponencia y sus asesores.',
     'corte suprema ministro ministros ministra ministras scjn judicial'),
    ('estado', 'Estado de cuenta de mi estado', '🗺️', 'El estado de cuenta de tu estado', 'herramienta-inspector-entes.html#ente=estatal:%s',
     'La ficha técnica de cada uno de los 32 gobiernos estatales: si gastó lo que aprobó, si rindió cuentas, qué dejó por aclarar, su salud financiera, su dictamen y su ritmo en vivo.',
     'estado estados entidad entidades estatal gobierno salud financiera dictamen'),
    ('municipio', 'Estado de cuenta de mi municipio', '🏙️', 'El estado de cuenta de tu municipio', 'herramienta-inspector-entes.html?nivel=municipal',
     'La ficha técnica de cada uno de los 2,479 municipios: sus cuentas ante el INEGI, sus fondos federales, lo que observó la ASF, su salud financiera, su dictamen y su ritmo en vivo.',
     'municipio municipios municipal alcaldia ayuntamiento salud financiera dictamen'),
]

# (id, icono, verbo del boton, nombre, enlace, enlace con estado o None,
#  tipo, palabras de su tema). El tipo es lo que el lector pide («mapa»,
#  «reloj», «contador»…); las palabras deciden cuando se ofrece.
RECURSOS = [
    ('mapa-gasto', '🗺️', 'Ver mapa', 'El mapa del gasto federalizado', 'numeros-mapa-del-gasto-federalizado.html',
     'numeros-mapa-del-gasto-federalizado.html?e=%s', 'mapa',
     'estado estados entidad entidades participaciones aportaciones ramo 28 33 federalizado habitante dependencia estatal recibe llega'),
    # Las lentes del mapa del dinero (02-11-2026): cada una abre el mapa ya
    # puesto en lo que el lector pidió (?l=), y con su estado si lo nombró.
    ('mapa-deuda', '🗺️', 'Ver mapa de la deuda', 'La deuda de los 32 estados, en el mapa', 'numeros-mapa-del-gasto-federalizado.html?l=deuda',
     'numeros-mapa-del-gasto-federalizado.html?l=deuda&e=%s', 'mapa',
     'deuda deudas debe deben endeudado endeudados endeudamiento semaforo alertas estatal estados entidad entidades mapa'),
    ('mapa-asf', '🗺️', 'Ver mapa de la ASF', 'Lo que la ASF dejó por aclarar, estado por estado', 'numeros-mapa-del-gasto-federalizado.html?l=asf',
     'numeros-mapa-del-gasto-federalizado.html?l=asf&e=%s', 'mapa',
     'asf aclarar observado observaciones fiscalizacion auditoria estados entidad entidades mapa'),
    ('mapa-cuadre', '🗺️', 'Ver qué no cuadra', 'No cuadra: lo que dice cada estado contra lo que dice la Federación', 'numeros-mapa-del-gasto-federalizado.html?l=cuadre',
     'numeros-mapa-del-gasto-federalizado.html?l=cuadre&e=%s', 'mapa',
     'cuadra cuadran incongruencia incongruencias diferencia diferencias transparencia opacidad inegi recibio pago estados entidad mapa'),
    ('mapa-obras', '🗺️', 'Ver obras en el mapa', 'Obras con alerta ambiental, estado por estado', 'numeros-mapa-del-gasto-federalizado.html?l=obras',
     'numeros-mapa-del-gasto-federalizado.html?l=obras&e=%s', 'mapa',
     'obras obra alerta ambiental ambiente contaminacion inversion megaobras estados entidad entidades mapa'),
    ('circuito', '🔄', 'Ver su circuito', 'El circuito del dinero de cada estado', 'numeros-las-32-entidades.html#circuito',
     'numeros-las-32-entidades.html?e=%s#circuito', 'mapa',
     'estado estados entidad estatal recauda recaudacion propia convenios ramo 25 circuito'),
    # El mapa de los municipios del Planisferio (03-11-2026): con un estado
    # que ya tiene sus límites del INEGI, lleva directo a su portal (m=1).
    ('mapa-mun', '🗺️', 'Ver el mapa de sus municipios', 'El mapa de los municipios de tu estado', 'planisferio.html#mapa',
     'planisferio.html?e=%s&m=1', 'mapa',
     'mapa municipios municipio municipal alcaldias alcaldia limites territorio'),
    ('padron', '🏘️', 'Ver sus municipios', 'Los municipios, uno por uno', 'numeros-los-municipios.html#padron',
     'numeros-los-municipios.html?e=%s#padron', 'mapa',
     'municipio municipios municipal alcaldia ayuntamiento predial fortamun fismdf padron'),
    ('asf-estado', '🔎', 'Ver fiscalización', 'Tu estado ante la Auditoría Superior', 'herramienta-inspector-asf-estado.html', None, 'fiscalizacion',
     'asf auditoria auditorias auditado fiscalizacion fiscaliza aclarar observaciones pliego estado estados entidad'),
    ('asf-casos', '📂', 'Ver fiscalización', 'Expedientes de casos de la ASF', 'herramienta-inspector-asf.html', None, 'fiscalizacion',
     'asf auditoria auditorias fiscalizacion aclarar observaciones pliego cuenta publica expediente caso casos recuperado'),
    ('entes', '🏢', 'Ver ficha técnica', 'Auditor de entes públicos', 'herramienta-inspector-entes.html',
     'herramienta-inspector-entes.html#ente=estatal:%s', 'fiscalizacion',
     'ente entes dependencia dependencias secretaria organismo diagnostico aprobado ejercido subejercicio rindio'),
    ('reloj-deuda', '⏱️', 'Ver reloj', 'El reloj de la deuda', 'herramienta-calculadora-reloj.html', None, 'reloj',
     'deuda intereses costo financiero debe debemos reloj contador segundo'),
    ('reloj-adm', '⏱️', 'Ver contador', 'El reloj de cada administración', 'radar-reloj.html', None, 'reloj',
     'presidente presidenta sexenio administracion amlo pena calderon fox zedillo salinas sheinbaum lopez obrador ritmo contador reloj'),
    ('reloj-amb', '⏱️', 'Ver reloj', 'El reloj del daño ambiental', 'herramienta-ambiente-reloj.html', None, 'reloj',
     'ambiental ambiente dano contaminacion agotamiento naturaleza degradacion reloj contador'),
    ('pib-amb', '📉', 'Ver contador', 'El PIB que no alcanza', 'datos-ambiente-pib.html', None, 'reloj',
     'pib crecimiento ecologico ambiental verde real'),
    ('tablero', '📊', 'Ver tablero', 'El tablero de cada administración', 'radar-tablero.html', None, 'tablero',
     'presidente presidenta sexenio administracion ingresos inversion costo gobierno deuda recibio entrego'),
    ('duelo', '⚔️', 'Comparar', 'Duelo de administraciones', 'radar-duelo.html', None, 'tablero',
     'compara comparar comparacion contra versus duelo presidente sexenio administracion'),
    ('maquina', '💱', 'Usar la máquina del tiempo', 'La máquina del tiempo del peso', 'radar-peso-maquina.html', None, 'simulador',
     'peso pesos dolar dolares euro inflacion valen vale valia hoy antes poder adquisitivo'),
    ('fiscal-sim', '🧮', 'Ver simulador', 'Simulador y Blindaje Fiscal 2027', 'fiscal-simulador-2027.html', None, 'simulador',
     'resico iva opcional declaracion anual saldo favor regimen regimenes fiscal blindaje buzon tributario isr deducciones simulador'),
    ('pld-sim', '🧮', 'Ver simulador', 'Simulador y Proyector de Cumplimiento Antilavado', 'pld-simulador-antilavado.html', None, 'simulador',
     'antilavado lavado lfpiorpi actividad vulnerable umbral umbrales aviso avisos uif beneficiario controlador organigrama cumplimiento multa multas inmobiliaria arrendador simulador'),
    ('simulador', '🧮', 'Ver simulador', 'Reparte el presupuesto', 'simulador-presupuesto.html', None, 'simulador',
     'presupuesto egresos reparte repartir gasto simulador escenario'),
    ('expide', '🧾', 'Ver estado de cuenta', 'Estado de cuenta administrativo', EXPIDE, None, 'tablero',
     'diputado diputados diputada senador senadores senadora ministro ministros corte cargo dieta legislador legisladores presidente presidenta sexenio administracion'),
    ('obras', '🏗️', 'Ver obras', 'La cuenta de cada megaobra', 'herramienta-megaobras-pulso-cuenta.html', None, 'tablero',
     'obra obras megaobra megaobras tren maya dos bocas refineria aifa aeropuerto interoceanico inversion'),
    # Inversión y Megaobras (24-10-2026): el contador en vivo, la línea del
    # tiempo, el duelo de sexenios y la huella ambiental de las obras.
    ('obras-vivo', '🚦', 'Ver contador', 'Lo que gana o pierde cada obra, en vivo', 'herramienta-megaobras-tabla.html', None, 'reloj',
     'obra obras megaobra megaobras gana pierde perdida ganancia contador vivo presidente sexenio invirtio'),
    ('obras-linea', '🕰️', 'Ver línea del tiempo', 'Las megaobras de 1988 a 2024', 'herramienta-megaobras-tabla.html#mxLinea', None, 'tablero',
     'obra obras megaobra megaobras sexenio sexenios presidente presidentes linea tiempo historia invirtio construyo'),
    ('obras-duelo', '⚖️', 'Comparar', 'Dos sexenios frente a frente, por sus obras', 'herramienta-megaobras-tabla.html#mxComparar', None, 'tablero',
     'obra obras megaobra megaobras compara comparar contra versus sexenio sexenios presidente'),
    # Sus simuladores (pedido del autor, 24-10-2026: «no hay mapas pero sí
    # simuladores»): la simulación en vivo, el ritmo y el bolsillo.
    ('obras-sim', '⏱️', 'Ver simulador', 'Simulación en vivo de las megaobras', 'herramienta-megaobras-sector.html#ms-vivo', None, 'simulador',
     'obra obras megaobra megaobras simulador simulacion vivo industria sector mandato presidente pierde gana tren maya dos bocas aifa'),
    ('obras-ritmo', '📆', 'Ver simulador', 'El ritmo de la pérdida de las megaobras', 'herramienta-megaobras-pulso-cuenta.html#mpRitmo', None, 'simulador',
     'obra obras megaobra megaobras ritmo perdida pierden dia mes trimestre semestre ano simulador'),
    ('obras-bolsillo', '👛', 'Ver simulador', 'Las megaobras, de la cifra a tu bolsillo', 'herramienta-megaobras-cero.html#mcMesa3', None, 'simulador',
     'obra obras megaobra megaobras bolsillo contribuyente cada uno me toca te toca sobrecosto simulador'),
    ('mapa-amb', '🗺️', 'Ver mapa ambiental', 'El mapa ambiental de megaobras por estado', 'datos-ambiente-megaobras.html#abMapaObras',
     'datos-ambiente-megaobras.html?e=%s#abMapaObras', 'mapa',
     'mapa ambiental ambiente megaobra megaobras obra obras infraestructura estado estados entidad entidades tren maya dos bocas refineria aifa aeropuerto huella impacto alerta selva manglar agua'),
    ('obras-huella', '🌳', 'Ver huella', 'La huella ambiental de las megaobras', 'datos-ambiente-megaobras.html',
     'datos-ambiente-megaobras.html?e=%s#abMapaObras', 'tablero',
     'obra obras megaobra megaobras tren maya dos bocas ambiental ambiente huella impacto selva deforestacion manifestacion'),
    # El Planisferio (pedido del autor, 02-11-2026): la segunda pestaña, México
    # en un mapa por dimensiones; con un estado, abre el mapa con él elegido.
    ('planisferio', '🗺️', 'Ver en el Planisferio', 'El Planisferio: México en un mapa', 'planisferio.html',
     'planisferio.html?e=%s', 'mapa',
     'planisferio mapa mexico republica tres presupuestos pisos federal estatal municipal municipios dimension dimensiones portal territorio'),
    # Después del Planisferio general: en un empate («abre el planisferio»)
    # gana el de arriba, y este solo cuando se pide la deuda.
    ('pl-deuda', '🏦', 'Ver la deuda en el Planisferio', 'La deuda de los 32 estados y sus tres indicadores, en el Planisferio', 'planisferio.html?d=deuda',
     'planisferio.html?d=deuda&e=%s', 'mapa',
     'deuda deudas debe deben endeudado endeudamiento semaforo alertas planisferio indicadores servicio pagar corto plazo libre disposicion mapa'),
    ('pl-inversion', '🏗️', 'Ver la inversión en el Planisferio', 'La obra de los gobiernos estatales y lo que dejó la ASF, en el Planisferio', 'planisferio.html?d=inversion',
     'planisferio.html?d=inversion&e=%s', 'mapa',
     'inversion invierte invirtio obra obras publica infraestructura organismos caminos planisferio mapa'),
    # El precio de la vivienda (21-11-2026): el Índice SHF por estado, la
    # lente que comparte con el simulador del predial.
    ('pl-vivienda', '🏘️', 'Ver el precio de la vivienda en el Planisferio', 'El Índice SHF de precios de la vivienda de los 32 estados, en el Planisferio',
     'planisferio.html?d=vivienda&l=shfI', 'planisferio.html?d=vivienda&l=shfI&e=%s', 'mapa',
     'vivienda viviendas precio precios shf sociedad hipotecaria federal indice avaluo avaluos plusvalia inmobiliario hipotecario hipotecaria mercado planisferio mapa'),
    # Ronda 99I: la dimensión electoral, lo que se elige en cada entidad.
    ('pl-electoral', '🗳️', 'Ver lo que se elige en el Planisferio', 'Los cargos locales que se eligen en los 32 estados, en el Planisferio', 'planisferio.html?d=electoral',
     'planisferio.html?d=electoral&e=%s', 'mapa',
     'elecciones eleccion electoral gubernatura gubernaturas cargos locales ayuntamientos regidurias jornada votar vota planisferio mapa'),
    # Ronda 102: la dimensión de economía y energía, el ITAEE del INEGI por entidad.
    ('pl-economia', '📈', 'Ver la actividad económica en el Planisferio', 'La actividad económica de los 32 estados, por trimestre y por sector, en el Planisferio', 'planisferio.html?d=economia',
     'planisferio.html?d=economia&e=%s', 'mapa',
     'economia actividad economica crecimiento economico itaee sectores industria energia planisferio mapa'),
    # Ronda 101: la dimensión de educación, el rezago educativo y el Rezago Social del INEGI por entidad.
    ('pl-educacion', '🎓', 'Ver la educación y el rezago social en el Planisferio', 'El rezago educativo y el rezago social de los 32 estados, en el Planisferio', 'planisferio.html?d=educacion',
     'planisferio.html?d=educacion&e=%s', 'mapa',
     'educacion rezago educativo rezago social analfabetismo escolaridad escuela planisferio mapa'),
    # Ronda 99M: la dimensión laboral, la ENOE del INEGI por entidad.
    ('pl-laboral', '👷', 'Ver el empleo y la informalidad en el Planisferio', 'El empleo, la desocupación y la informalidad de los 32 estados, en el Planisferio', 'planisferio.html?d=laboral',
     'planisferio.html?d=laboral&e=%s', 'mapa',
     'empleo desempleo desocupacion informalidad informal subocupacion ocupacion enoe mercado laboral trabajo planisferio mapa'),
    # La dimensión penal (07-11-2026): la ENVIPE por estado.
    ('pl-penal', '🚨', 'Ver el fraude en el Planisferio', 'El fraude y la cifra oculta de los 32 estados, en el Planisferio', 'planisferio.html?d=penal',
     'planisferio.html?d=penal&e=%s', 'mapa',
     'fraude fraudes estafa estafas delito delitos penal victimas victimizacion envipe cifra oculta negra denuncia denuncian seguridad planisferio mapa'),
]


def _existe(enlace):
    """El archivo existe y, si lleva ancla, la pagina tiene ese id."""
    archivo, _, ancla = enlace.partition('#')
    archivo = archivo.split('?')[0]
    ruta = os.path.join(RAIZ, archivo)
    if not os.path.exists(ruta):
        return False
    if ancla and '=' not in ancla:
        return ('id="%s"' % ancla) in open(ruta, encoding='utf-8').read()
    return True


def _en_planisferio(ir, ire):
    """Dónde vive este mapa en el Planisferio, la matriz de los mapas
    (04-11-2026), o None: {'pl': enlace, 'ple': enlace con estado, 'pld':
    nombre de la dimensión, 'pll': cómo se rotula, 'plk': la llave con que el
    chat junta dos mapas que abren lo mismo}. Un mapa del Planisferio vive ahí
    mismo; una lente del mapa de la Enciclopedia, en su par (PLANISFERIO y
    OTROS_MAPAS de territorio_modulos.py). El chat junta en un solo renglón
    los mapas que viven en el Planisferio."""
    import planisferio
    import territorio_modulos as tm
    nombres = {i: nom for i, _, nom, *_r in planisferio.DIMENSIONES}
    primera, nom_l = {}, {}
    for l in planisferio.LENTES:
        primera.setdefault(l['dim'], l['id'])
        nom_l[l['id']] = re.sub(r'^\d+ · ', '', l['nom']).split(':')[0]

    def sale(liga, ligae, d, l):
        if not d:
            return {'pl': liga, 'ple': ligae, 'pld': '', 'pll': '', 'plk': liga.split('?')[0].split('#')[0] + (ligae or '')}
        l = l or primera[d]
        rot = nombres[d] if l == primera[d] else '%s · %s' % (nombres[d], nom_l[l])
        return {'pl': liga, 'ple': ligae, 'pld': nombres[d], 'pll': rot, 'plk': d + '/' + l}
    archivo = ir.split('#')[0].split('?')[0]
    if archivo.startswith('planisferio'):
        d = re.search(r'[?&]d=([a-z]+)', ir)
        l = re.search(r'[?&]l=([A-Za-z]+)', ir)
        return sale(ir, ire, d.group(1) if d else None, l.group(1) if l else None)
    if archivo in tm.OTROS_MAPAS:
        d, l = tm.OTROS_MAPAS[archivo]
    elif archivo == tm.MAPA:
        m = re.search(r'[?&]l=([a-z]+)', ir)
        p = tm.PLANISFERIO.get(m.group(1) if m else 'gasto')
        if not p:
            return None
        d, l = p
    else:
        return None
    liga = 'planisferio.html?d=%s&l=%s' % (d, l)
    return sale(liga, liga + '&e=%s', d, l)


def _docs_expide():
    s = open(os.path.join(RAIZ, EXPIDE), encoding='utf-8').read()
    C = json.loads(re.search(r'id="exCargos">(.*?)</script>', s, re.S).group(1))
    return C['docs']


def base(estados):
    """Lo que el bot recibe: {'ec': [...], 'rec': [...], 'dl': {...}}.
    estados son (clave, nombre) de las 32 entidades. El congreso local se
    busca por el nombre del estado: sus claves no son las mismas (MÉX es
    dip-loc-mex, TAM es dip-loc-tams)."""
    lista = _docs_expide()
    docs = {d['id'] for d in lista}
    por_nombre = {d.get('ent'): d['id'] for d in lista if d.get('tipo') == 'dip-loc'}
    dl = {a: por_nombre.get(n) for a, n in estados}
    malos = []
    ec = []
    for i, q, ico, tit, ir, txt, k in ESTADOS_CUENTA:
        if not _existe(ir.replace('%s', '')):
            malos.append(ir)
        for doc in re.findall(r'\?doc=([a-z-]+)(?![a-z%-])', ir):
            if doc not in docs:
                malos.append(ir)
        if 'dip-loc-%s' in ir:
            faltan = [a for a, v in dl.items() if not v]
            if faltan:
                malos.append('dip-loc de ' + ', '.join(faltan))
            ir = ir.replace('dip-loc-%s', '%s')
        ec.append({'id': i, 'q': q, 'ico': ico, 'tit': tit, 'ir': ir, 'txt': txt, 'k': k})
    rec = []
    for i, ico, verbo, nom, ir, ire, tipo, k in RECURSOS:
        for e in (ir, (ire % 'X') if ire else None):
            if e and not _existe(e):
                malos.append(e)
        x = {'id': i, 'q': q, 'ico': ico, 'v': verbo, 'n': nom, 'ir': ir, 'ire': ire, 'tipo': tipo, 'k': k}
        if tipo == 'mapa':
            x.update(_en_planisferio(ir, ire) or {})
        rec.append(x)
    if malos:
        raise SystemExit('asistente_recursos: enlaces que no existen: ' + '; '.join(malos))
    return {'ec': ec, 'rec': rec, 'dl': dl}
