#!/usr/bin/env python3
"""Ronda 74 (09-12-2026): cuatro notas «Al momento» de diciembre de 2026.

Las escribe integrar_al_momento.py (NOTAS) en columnas.js; aquí vive su texto. Piezas que
pasó el autor: cuatro publicaciones de Instagram (se cita la cuenta; ninguna trajo la liga
de la publicación). Los sitios de los medios no abren desde la sesión: de ellos solo se
guardan titular, medio, fecha y liga (la hemeroteca), tal como los indexaba el buscador
el 09-12-2026. Lo que dice la prensa nunca va como dato de la plataforma.

Documentos cotejados (abiertos desde la sesión el 09-12-2026):
- CONASAMI, Boletín 09/2026 (07-12-2026): el salario mínimo general de 2027 y la
  recuperación del poder adquisitivo «de 2018 a la fecha». Su texto está en
  investigaciones/noticias/conasami-boletin-09-2026.txt, con su huella.
- CONASAMI, «El impacto del salario mínimo en la pobreza 2018-2024» (29-08-2025): las
  personas que salieron de la pobreza por el salario mínimo. Texto en
  investigaciones/noticias/conasami-salario-minimo-pobreza-2018-2024.txt, con su huella.
- Ley de Ingresos 2027, art. 1o. (presupuesto_modulos.lif27(), con su huella): ISR, IVA e
  IEPS. Se leen; los porcentajes son cuenta nuestra (derivado).
- CFF, art. 69 (investigaciones/leyes/CFF.pdf): la reserva de los datos de los contribuyentes.
- LFT, art. 112 (Cámara de Diputados, última reforma DOF 14-05-2026; SHA-256 del PDF
  12f09393a1951a91…) y Constitución, arts. 14, 17, 116, fr. VI, y 123 (última reforma
  DOF 07-10-2026; SHA-256 cefb525ae8dfc97a…).
- PEF 2026, Anexo 1: el presupuesto del IMSS-Bienestar (Ramo 56), leído de la base.
No se pudo abrir: el expediente civil de Veracruz ni el mercantil de la Ciudad de México,
el oficio de la CNBV, el posicionamiento de Oxfam México ni los estados financieros del
IMSS-Bienestar. Todo eso va como pendiente, con quién lo debe.

A las personas privadas no se les nombra (AGENTS.md §2 bis): el empresario demandado en
Veracruz no es servidor público ni buscó un cargo, y ningún documento oficial abierto lo
nombra; tampoco se nombra a la financiera ni a las empresas que protestaron.
"""
import hashlib
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DOCS = RAIZ / 'investigaciones' / 'noticias'
AL_MOMENTO_PAG = 'noticias-al-momento-%s.html'

CPEUM = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf'
LFT = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf'
CFF = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf'
PJ_VER = 'https://www.pjeveracruz.gob.mx/'
CNBV = 'https://www.gob.mx/cnbv'
SEFIPLAN = 'https://www.veracruz.gob.mx/finanzas/'
IMSSB = 'https://www.imssbienestar.gob.mx/'
ASF = 'https://www.asf.gob.mx/'
OXFAM = 'https://oxfammexico.org/'
CONASAMI_BOL = ('https://www.gob.mx/conasami/prensa/salario-minimo-aumenta-10-5-en-2027-y-alcanza-10-588-pesos-mensuales-'
                'avanza-la-recuperacion-del-poder-adquisitivo-442558')
CONASAMI_POB = 'https://www.gob.mx/conasami/es/articulos/el-impacto-del-salario-minimo-en-la-pobreza-durante-el-periodo-2018-2024'
CMX = 'contratos-publicos.html'

IG_NAHLE = 'https://www.instagram.com/rocionahle/'
IG_MIENTRAS = 'https://www.instagram.com/mientrastantoenmexico/'
IG_JORNADA = 'https://www.instagram.com/lajornadaonline/'
IG_DERECHA = 'https://www.instagram.com/derechadiariomx/'

FALTA_PJ = ('Falta de transparencia del Poder Judicial del Estado de Veracruz: la versión pública de la sentencia y de lo actuado para cobrarla '
            'no está en un portal que hayamos podido abrir.')
FALTA_MERC = ('El expediente mercantil y la orden del juez no son públicos, y ni la Secretaría de Finanzas y Planeación de Veracruz ni la '
              'Comisión Nacional Bancaria y de Valores han publicado un documento con el número de cuentas inmovilizadas.')
FALTA_OXFAM = ('Falta de la plataforma: el posicionamiento de Oxfam México y su nota metodológica están en su sitio, que no abre desde '
               'nuestra sesión.')
FALTA_IMSSB = ('El IMSS-Bienestar no ha publicado un corte de lo que debe a sus proveedores ni un calendario de pagos; sus estados '
               'financieros de 2026 llegan con la Cuenta Pública.')

# Los dos documentos de la CONASAMI, con su huella y las citas que se usan: si el archivo cambia o una cita ya no está, se detiene.
_DOC = {
    'bol': ('conasami-boletin-09-2026.txt', '794c6f569e7cb2acf07aa033a59f8e7ae1203b595984689ad9c3d68f04561404'),
    'pob': ('conasami-salario-minimo-pobreza-2018-2024.txt', 'b9d97f297ca819bdb941dbb7b1a6201bba7b9d651b512ddc9926971d9f872e15'),
    # Ronda 76: el texto de la ley catastral (pdftotext de investigaciones/leyes/LGFACR.pdf, con los espacios en uno).
    'cat': ('lgfacr-dof-23-10-2026.txt', '32ffd63a41758814151ebcb3ad2826194b5e5f183ee7fed8981a867589f8858f'),
}
CITA_173 = 'Con este incremento se acumulará una recuperación del poder adquisitivo de 173% de 2018 a la fecha'
CITA_2027 = 'el salario mínimo general pasa de 315.04 a 348.12 pesos diarios'
CITA_INC = 'incrementar en 10.5% el salario mínimo general'
CITA_POB = ('de las 13.4 millones de personas que salieron de la pobreza en el periodo, 6.6 millones se pueden atribuir exclusivamente a los '
            'incrementos del salario mínimo')
SM_2027, SM_ALZA, REC_2027, POB_SM, POB_TOT = 348.12, 10.5, 173, 6.6, 13.4
# Lo que circuló (nunca dato de la plataforma): lo leen también las Auditorías en imágenes de la Ronda 75 (auditorias_base.py).
RECLAMO_IMSSB = 800                      # millones de pesos que reclaman los contratistas
OXFAM_CONSUMO, OXFAM_RICOS = 65, 21      # pesos y centavos de cada 100, según Oxfam México


def _doc(k, *citas):
    arch, sha = _DOC[k]
    t = (DOCS / arch).read_text(encoding='utf-8')
    if hashlib.sha256(t.encode('utf-8')).hexdigest() != sha:
        raise SystemExit('notas_diciembre: %s cambió de huella: vuelve a cotejar sus citas' % arch)
    for c in citas:
        if c not in t:
            raise SystemExit('notas_diciembre: la cita «%s» ya no está en %s' % (c[:50], arch))
    return t


def _g(t):
    from apartados import glosario_ancla
    return {'t': t.split(' (')[0], 'url': 'glosario.html#' + glosario_ancla(t)}


def _sm_2026():
    import json
    T = json.load(open(RAIZ / 'docs' / 'fiscal-2027' / 'tarifas-y-topes.json', encoding='utf-8'))
    return [x for x in T['salario_minimo'] if x['id'] == 'salario-minimo-general-2026'][0]['valor']['diario']


def _imssb():
    """El presupuesto del IMSS-Bienestar, de la base (el mismo renglón de la respuesta de salud del chat)."""
    import pendientes
    import troncales
    B = troncales.Base(pendientes.db())
    return B.N('ramo-56')


def _lif():
    import presupuesto_modulos as pm
    L = pm.lif27()
    A, D = L['articulo_1'], L['_pres'][0]['desglose']
    ing = A['ingresos_presupuestarios_mdp']
    return {'ing': ing, 'isr': D['11_isr'], 'iva': D['13_01_iva'], 'ieps': D['13_02_ieps'], 'url': L['fuentes']['diputados_pdf']['url']}


def _m(v):
    return '$%s millones' % format(v, ',.1f')


def veracruz_dano_moral():
    return {
        'id': 'veracruz-dano-moral-juicio-civil-14-millones',
        'seccion': 'Al momento',
        'icono': '⚖️',
        'temas': ['dano moral', 'exhibir una mansion', 'embargo de cuentas', 'embargaron las cuentas', 'juicio de nahle', 'demanda de nahle',
                  'nahle y el empresario', '1365 2024'],
        'fecha': '09-12-2026',
        'titulo': 'Veracruz: la condena de 14 millones no es por un «delito»; es un juicio civil por daño moral, y su sentencia no es pública',
        'balazo': ('Circula que un empresario fue «condenado por el delito de exhibir una mansión» de la gobernadora Rocío Nahle. Según la '
                   'prensa, es un juicio civil por daño moral (expediente 1365/2024): se paga con dinero, no con cárcel. El monto, el embargo '
                   'y cómo se notificó la demanda solo los cuentan las partes y los medios: la sentencia no está en un portal público.'),
        'nota': {'medio': 'AM', 'titulo': 'Juicio por daño moral congela cuentas de empresario tras caso Nahle', 'fecha': '09-12-2026',
                 'url': 'https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html'},
        'circula': {'red': 'Instagram', 'cuenta': 'publicaciones que mencionan a @rocionahle', 'fecha': 'diciembre de 2026',
                    'texto': ('Condenan a un empresario por el «delito» de exhibir una mansión de la gobernadora de Veracruz: deberá pagar 14 '
                              'millones de pesos y le embargaron sus cuentas.')},
        'cuerpo': [
            ('Lo que pasó, según la prensa. La gobernadora de Veracruz, Rocío Nahle, demandó en 2024 por daño moral a un empresario que durante '
             'la campaña publicó señalamientos sobre propiedades que le atribuye. Los medios reportan que el juicio es el ordinario civil '
             '1365/2024, que la sentencia de marzo de 2025 lo condenó a pagar cerca de 14 millones de pesos y que en diciembre de 2026 el '
             'empresario dijo que sus cuentas bancarias quedaron inmovilizadas. La gobernadora confirmó el embargo, según esas notas.'),
            ('El primer punto ciego: no es un delito. Un juicio civil por daño moral no lo lleva una fiscalía ni termina en cárcel: lo promueve '
             'quien se dice afectado y, si gana, se le paga una indemnización. La Constitución separa los juicios «del orden criminal» de los '
             '«del orden civil» (art. 14) y dice que «nadie puede ser aprisionado por deudas de carácter puramente civil» (art. 17). Decir '
             '«condenado por el delito de» confunde las dos vías.'),
            ('El segundo: nadie ha enseñado la sentencia. El monto, la fecha, el juzgado y el embargo vienen de lo que dicen las partes y de '
             'lo que publican los medios. Mientras el Poder Judicial de Veracruz no ponga a la vista la versión pública, van como pendientes; '
             'tampoco consta si hay una apelación o un amparo en trámite.'),
            ('Las dos posturas, en sus términos. El empresario sostiene que no fue notificado para defenderse, que no se retracta y que mantiene '
             'denuncias ante la Fiscalía General de la República; medios de 2025 reportaron que el juzgado lo declaró en rebeldía por no '
             'contestar. La gobernadora sostiene que el juicio siguió su curso, que las publicaciones la difamaron, y dijo que el dinero se '
             'destinará a la sierra de Huayacocotla. Ninguna de las dos cosas está probada aquí: una denuncia no es una condena, y una '
             'sentencia civil no prueba ni desmiente lo que se denunció por la vía penal.'),
            ('A quién no nombramos. El demandado es un particular: no es servidor público ni buscó un cargo, y ningún documento oficial que '
             'hayamos abierto lo nombra. La prensa sí lo hace; aquí no, por regla de la plataforma.'),
        ],
        'cotejo': [
            {'dice': 'Lo condenaron por el «delito» de exhibir una mansión', 'res': 'matiz',
             'explica': ('Según todas las notas, es un juicio civil por daño moral, no un proceso penal: no hay delito ni pena de cárcel, sino una '
                         'indemnización. La Constitución distingue los juicios del orden criminal de los del orden civil y prohíbe la prisión '
                         'por deudas puramente civiles. La sentencia misma sigue sin versión pública.'),
             'fuente': 'Constitución, arts. 14 y 17', 'url': CPEUM},
            {'dice': 'Deberá pagar 14 millones de pesos', 'res': 'pendiente',
             'explica': ('Lo reportan varios medios como «cerca de 14 millones», con la sentencia de marzo de 2025 del expediente 1365/2024. '
                         'La versión pública de la sentencia no está a la vista, ni si está firme o impugnada.'),
             'fuente': 'Poder Judicial del Estado de Veracruz', 'url': PJ_VER, 'quien': FALTA_PJ, 'donde': PJ_VER},
            {'dice': 'Le embargaron sus cuentas bancarias', 'res': 'pendiente',
             'explica': ('Lo dijo el empresario y, según la prensa, lo confirmó la gobernadora como parte del cobro de la sentencia. El '
                         'acuerdo del juzgado que lo ordena no es público.'),
             'fuente': 'Poder Judicial del Estado de Veracruz', 'url': PJ_VER, 'quien': FALTA_PJ, 'donde': PJ_VER},
        ],
        'medios': [
            {'medio': 'Instagram (lo que circula)', 'titulo': 'Publicaciones sobre la sentencia y el embargo, con mención a @rocionahle', 'fecha': '',
             'url': IG_NAHLE},
            {'medio': 'AM', 'titulo': 'Juicio por daño moral congela cuentas de empresario tras caso Nahle', 'fecha': '09-12-2026',
             'url': 'https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html'},
            {'medio': 'Cinco Radio', 'titulo': 'Empresario acusa inmovilización de sus cuentas tras sentencia por daño moral a Rocío Nahle', 'fecha': '',
             'url': 'https://cincoradio.com.mx/empresario-acusa-inmovilizaci-n-de-sus-cuentas-tras-sentencia-por-da-o-moral-a-roc-o-nahle-cr-0e87eae25ea1296daf87d4fb9af3a7df/'},
        ],
        'datos': [
            {'ico': '🗺️', 'tx': 'Veracruz en el Planisferio', 'url': 'planisferio-ver.html',
             'de': 'Su dinero, su deuda y sus municipios, con los documentos de cada cifra.'},
            {'ico': '⚖️', 'tx': 'Derecho de réplica', 'url': 'derecho-de-replica.html',
             'de': 'Por qué no nombramos a particulares y cómo se publica una réplica.'},
        ],
        'glosario': [],
        'red': 'Nahle juicio daño moral 1365/2024 sentencia 14 millones embargo',
        'sigue': [
            {'que': 'La versión pública de la sentencia del expediente 1365/2024 y si está firme', 'url': PJ_VER},
            {'que': 'Si hay apelación o amparo, y qué resuelven', 'url': PJ_VER},
            {'que': 'A dónde va el dinero si se cobra: la gobernadora dijo que a la sierra de Huayacocotla; falta el documento', 'url': 'planisferio-ver.html'},
        ],
        'fuentes': [
            {'nombre': 'Constitución, arts. 14 y 17 (texto vigente, Cámara de Diputados)', 'url': CPEUM},
            {'nombre': 'Pendiente: versión pública de la sentencia (Poder Judicial del Estado de Veracruz)', 'url': PJ_VER},
            {'nombre': 'Punto de partida: AM y Cinco Radio (diciembre de 2026)', 'url': 'https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html'},
        ],
        'actualizado': '09-12-2026',
    }


def veracruz_cuentas_nomina():
    return {
        'id': 'veracruz-cuentas-nomina-sofomes',
        'seccion': 'Al momento',
        'icono': '🏦',
        'temas': ['cuentas congeladas', 'congelaron cuentas', 'congelan cuentas', 'congelamiento de cuentas', 'bloqueo de cuentas', 'cuentas de nomina',
                  'sofom', 'sofomes', 'cuentas de trabajadores', 'descuento via nomina', 'descuentos via nomina'],
        'fecha': '09-12-2026',
        'titulo': ('Veracruz: las cuentas congeladas de trabajadores del estado vienen de un pleito con una financiera; el expediente y el '
                   'número de afectados siguen sin documento'),
        'balazo': ('Circula que un juez congeló las cuentas de la Secretaría de Finanzas de Veracruz y de miles de trabajadores. Según la '
                   'gobernadora, lo ordenó un juez de la Ciudad de México por la demanda de una financiera, tras cancelarse los convenios de '
                   'descuento por nómina. Ni el expediente ni la cifra de cuentas son públicos. La ley protege el salario contra embargos.'),
        'nota': {'medio': 'Proceso', 'titulo': 'Congelan cuentas de la Secretaría de Finanzas y de miles de trabajadores del gobierno de Veracruz',
                 'fecha': '07-12-2026',
                 'url': 'https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html'},
        'circula': {'red': 'Instagram', 'cuenta': '@mientrastantoenmexico', 'fecha': 'diciembre de 2026',
                    'texto': 'Un juez congeló las cuentas de la Secretaría de Finanzas de Veracruz y de miles de trabajadores del gobierno estatal.'},
        'cuerpo': [
            ('Lo que pasó, según la prensa. El 7 de diciembre, trabajadores del gobierno de Veracruz encontraron inmovilizadas sus cuentas de '
             'nómina. La gobernadora Rocío Nahle dijo que lo ordenó un juez de la Ciudad de México, por medio de la Comisión Nacional Bancaria '
             'y de Valores, a pedido de una sociedad financiera (SOFOM): su gobierno canceló los convenios con los que esas financieras '
             'cobraban sus préstamos con descuentos directos a la nómina, y dijo que no los restablecerá. También dijo que los sueldos y '
             'aguinaldos se pagarían por otra vía y, el 8 de diciembre, que la resolución ya había sido revocada, según un medio.'),
            ('El punto ciego: hay otra versión. Trabajadores citados por un medio local dicen que la Secretaría sí les descontó, pero no '
             'entregó a tiempo ese dinero a quien se le debía. Las dos versiones no se excluyen y ninguna tiene documento a la vista: el '
             'expediente mercantil no es público.'),
            ('Lo que sí consta en la ley. «Los salarios de los trabajadores no podrán ser embargados, salvo el caso de pensiones alimenticias» '
             '(Ley Federal del Trabajo, art. 112), y la Constitución exceptúa al salario mínimo «de embargo, compensación o descuento» '
             '(art. 123, A, fr. VIII). Ojo: a quienes trabajan para un estado los rige la ley burocrática de ese estado (Constitución, '
             'art. 116, fr. VI), que aquí no hemos cotejado. Y una cosa es embargar el salario y otra inmovilizar una cuenta donde se '
             'deposita: si la orden alcanzó salarios ya pagados es justo lo que habría que leer en el expediente.'),
            ('Lo que falta. El número de expediente y el juzgado, el nombre de la financiera, cuántas cuentas se inmovilizaron y el oficio que '
             'las libera. «Miles» es una palabra de la prensa, no una cifra con documento.'),
        ],
        'cotejo': [
            {'dice': 'Un juez congeló las cuentas de la Secretaría de Finanzas y de miles de trabajadores estatales', 'res': 'pendiente',
             'explica': ('Lo reportan varios medios y lo explicó la gobernadora: un juez de la Ciudad de México, por la demanda de una '
                         'financiera. El expediente, la orden y el número de cuentas no están en ningún documento público.'),
             'fuente': 'Comisión Nacional Bancaria y de Valores', 'url': CNBV, 'quien': FALTA_MERC, 'donde': CNBV},
            {'dice': 'El salario no se puede embargar', 'res': 'matiz',
             'explica': ('La Ley Federal del Trabajo lo dice así, salvo por pensiones alimenticias (art. 112). A los trabajadores de un estado '
                         'los rige su ley burocrática local, que no hemos cotejado, y la orden no es pública: no consta si tocó salarios o '
                         'cuentas de la dependencia.'),
             'fuente': 'Ley Federal del Trabajo, art. 112; Constitución, arts. 116, fr. VI, y 123', 'url': LFT},
            {'dice': 'La resolución ya fue revocada y las cuentas se liberan', 'res': 'pendiente',
             'explica': 'Lo dijo la gobernadora el 8 de diciembre, según un medio. Falta el oficio de desbloqueo.',
             'fuente': 'Secretaría de Finanzas y Planeación de Veracruz', 'url': SEFIPLAN, 'quien': FALTA_MERC, 'donde': SEFIPLAN},
        ],
        'medios': [
            {'medio': 'Instagram (lo que circula)', 'titulo': 'Publicación de @mientrastantoenmexico sobre el bloqueo de cuentas', 'fecha': '',
             'url': IG_MIENTRAS},
            {'medio': 'Proceso', 'titulo': 'Congelan cuentas de la Secretaría de Finanzas y de miles de trabajadores del gobierno de Veracruz',
             'fecha': '07-12-2026',
             'url': 'https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html'},
            {'medio': 'La Silla Rota', 'titulo': 'Las 5 claves del bloqueo de cuentas a trabajadores del estado de Veracruz', 'fecha': '08-12-2026',
             'url': 'https://lasillarota.com/veracruz/estado/2026/12/8/las-5-claves-del-bloqueo-de-cuentas-a-trabajadores-del-estado-de-veracruz-540917.html'},
            {'medio': 'Excélsior', 'titulo': 'Orden judicial bloquea cuentas de nómina de miles de trabajadores en Veracruz', 'fecha': '',
             'url': 'https://www.excelsior.com.mx/nacional/bloqueo-cuentas-nomina-veracruz'},
            {'medio': 'Imagen del Golfo', 'titulo': 'Veracruz pagará salarios y aguinaldos pese a bloqueo de cuentas bancarias: Rocío Nahle',
             'fecha': '07-12-2026',
             'url': 'https://imagendelgolfo.mx/estado/veracruz-pagara-salarios-y-aguinaldos-pese-a-bloqueo-de-cuentas-bancarias-rocio-nahle-20261207-0031.html'},
            {'medio': 'Plumas Libres', 'titulo': ('Afectados denuncian que SEFIPLAN aplicó descuentos a sus salarios, pero no pagó a las aseguradoras '
                                                  'y juez ordenó bloquear cuentas'), 'fecha': '07-12-2026',
             'url': 'https://plumaslibres.com.mx/2026/12/07/afectados-denuncian-que-sefiplan-aplico-descuentos-a-sus-salarios-pero-no-pago-a-las-aseguradoras-y-juez-ordeno-bloquear-cuentas-a-cientos-de-empleados-de-salud-seguridad-y-sev/'},
        ],
        'datos': [
            {'ico': '🗺️', 'tx': 'Veracruz en el Planisferio', 'url': 'planisferio-ver.html',
             'de': 'Lo que le entra al estado, lo que debe y a quién se lo debe.'},
            {'ico': '🧮', 'tx': 'Simulador laboral', 'url': 'herramienta-calculadora-laboral.html',
             'de': 'Lo que la Ley Federal del Trabajo da en cada caso, artículo por artículo.'},
        ],
        'glosario': [],
        'red': 'Veracruz cuentas congeladas trabajadores SEFIPLAN SOFOM juez CNBV',
        'sigue': [
            {'que': 'El oficio de la CNBV que libera las cuentas, y cuántas eran', 'url': CNBV},
            {'que': 'El expediente mercantil: qué juzgado, qué financiera y qué se reclama', 'url': SEFIPLAN},
            {'que': 'Si la Secretaría entregó a tiempo lo que descontó de la nómina: lo que diga la auditoría del estado', 'url': 'planisferio-ver.html'},
        ],
        'fuentes': [
            {'nombre': 'Ley Federal del Trabajo, art. 112 (texto vigente, Cámara de Diputados)', 'url': LFT},
            {'nombre': 'Constitución, arts. 116, fr. VI, y 123 (texto vigente)', 'url': CPEUM},
            {'nombre': 'Pendiente: orden judicial y oficio de la CNBV', 'url': CNBV},
            {'nombre': 'Punto de partida: Proceso, La Silla Rota y Excélsior (07 y 08-12-2026)',
             'url': 'https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html'},
        ],
        'actualizado': '09-12-2026',
    }


def oxfam_salario_impuestos():
    _doc('bol', CITA_173, CITA_2027, CITA_INC)
    _doc('pob', CITA_POB)
    sm26 = _sm_2026()
    if CITA_2027.split(' de ')[1].split(' a ')[0] != format(sm26, '.2f'):
        raise SystemExit('notas_diciembre: el salario mínimo 2026 de la base ya no es el que cita el boletín de la CONASAMI')
    L = _lif()
    cons = L['iva'] + L['ieps']
    tres = cons + L['isr']
    pc = lambda v: format(v / L['ing'] * 100, '.1f')
    return {
        'id': 'oxfam-salario-minimo-recaudacion',
        'seccion': 'Al momento',
        'icono': '💵',
        'temas': ['oxfam', 'milmillonarios', '21 centavos', '65 de cada 100', 'quien paga los impuestos', 'quien paga mas impuestos',
                  'recuperacion del poder adquisitivo', '173 por ciento'],
        'fecha': '09-12-2026',
        'titulo': ('Oxfam, el salario mínimo y quién paga los impuestos: el 173 % y los 6.6 millones son cifras de la CONASAMI; el «65 de cada '
                   '100 pesos» es una estimación sin documento a la vista'),
        'balazo': ('Circula que el salario mínimo recuperó 173 % «entre 2018 y 2024», que sacó de la pobreza a 6.6 millones y que de cada 100 '
                   'pesos de impuestos, 65 salen del consumo y el trabajo y 21 centavos de los milmillonarios. El 173 % es de la CONASAMI, pero '
                   'de 2018 a 2027; los 6.6 millones son su estimación para 2018-2024; lo de los milmillonarios no se puede cotejar: el SAT '
                   'no publica lo que paga cada contribuyente.'),
        'nota': {'medio': 'La Jornada', 'titulo': 'Celebra Oxfam avances recientes del minisalario, pero pide gravar riqueza', 'fecha': '09-12-2026',
                 'url': 'https://www.jornada.com.mx/2026/12/09/economia/019n1eco'},
        'circula': {'red': 'Instagram', 'cuenta': '@lajornadaonline', 'fecha': 'diciembre de 2026',
                    'texto': ('Oxfam México: los aumentos permitieron al salario mínimo recuperar 173 por ciento de su valor entre 2018 y 2024 y '
                              'contribuyeron a que 6.6 millones de personas salieran de la pobreza. De cada 100 pesos que recauda el gobierno '
                              'federal, el consumo y el trabajo de la mayoría aportan 65; los milmillonarios, 21 centavos.')},
        'cuerpo': [
            ('Lo que sí está en un documento: el 173 %%. La Comisión Nacional de los Salarios Mínimos lo dice en su Boletín 09/2026, del 7 de '
             'diciembre: «%s». Es decir, cuenta el aumento de %s %% que rige desde el 1 de enero de 2027, con el que el salario mínimo general '
             'pasa de $%s a $%s diarios. El periodo es 2018-2027, no «2018-2024»: quien lo cite con esas fechas mezcla dos cosas.'
             % (CITA_173, SM_ALZA, format(sm26, '.2f'), format(SM_2027, '.2f'))),
            ('Lo que también: los 6.6 millones. No es un cálculo de Oxfam ni un conteo del censo: es una estimación de la propia CONASAMI '
             '(29 de agosto de 2025), con un modelo estadístico: «%s». Es una estimación oficial, con su método; no una medición directa.'
             % CITA_POB),
            ('Lo que no se puede cotejar: los 65 pesos y los 21 centavos. Es una estimación de Oxfam México; su nota metodológica no abre '
             'desde la plataforma. Lo que dice la ley: para 2027, la Ley de Ingresos estima %s de ingresos presupuestarios; de ellos, %s son '
             'del impuesto sobre la renta, %s del IVA y %s del IEPS. De cada 100 pesos, el IVA y el IEPS (el consumo) ponen %s; el ISR, %s; '
             'los tres juntos, %s (cuenta nuestra). Pero la ley no separa el ISR de los sueldos del de las empresas, así que con ella no se '
             'puede decir cuánto viene «del trabajo de la mayoría».'
             % (_m(L['ing']), _m(L['isr']), _m(L['iva']), _m(L['ieps']), pc(cons), pc(L['isr']), pc(tres))),
            ('Por qué nadie puede comprobar lo de los milmillonarios. El Código Fiscal obliga a la autoridad a «guardar absoluta reserva en '
             'lo concerniente a las declaraciones y datos suministrados por los contribuyentes» (art. 69). El SAT no publica cuánto paga cada '
             'persona ni un grupo de fortunas: cualquier cifra así es una estimación de quien la hace, y vale lo que valga su método.'),
        ],
        'ejemplo': {
            'tit': 'De cada 100 pesos que la Ley de Ingresos 2027 espera recibir',
            'txt': 'Con el artículo 1o. de la Ley de Ingresos 2027 (rige desde el 1 de enero de 2027). No es la cuenta de Oxfam: es la que se puede hacer con la ley.',
            'filas': [
                ['Impuesto sobre la renta (sueldos y empresas, sin separar)', '$' + pc(L['isr']), '%s ÷ %s × 100' % (_m(L['isr']), _m(L['ing']))],
                ['IVA e IEPS (consumo)', '$' + pc(cons), '(%s + %s) ÷ %s × 100' % (_m(L['iva']), _m(L['ieps']), _m(L['ing']))],
                ['Los tres juntos', '$' + pc(tres), 'Suma de los dos renglones'],
            ],
            'nota': 'Son estimaciones de la ley para 2027, no lo recaudado. Los ingresos presupuestarios incluyen también cuotas, derechos y los ingresos de organismos y empresas públicas.',
        },
        'cotejo': [
            {'dice': 'El salario mínimo recuperó 173 % de su poder adquisitivo entre 2018 y 2024', 'res': 'matiz',
             'explica': ('La cifra es de la CONASAMI, pero «de 2018 a la fecha» y contando el aumento de %s %% de 2027 (a $%s diarios). No es '
                         'la recuperación a 2024.' % (SM_ALZA, format(SM_2027, '.2f'))),
             'fuente': 'CONASAMI, Boletín 09/2026 (07-12-2026)', 'url': CONASAMI_BOL},
            {'dice': '6.6 millones de personas salieron de la pobreza por los aumentos al salario mínimo', 'res': 'matiz',
             'explica': ('Es una estimación de la CONASAMI para 2018-2024, hecha con un modelo: %s de los %s millones que salieron de la pobreza '
                         'en el periodo. No es un conteo directo.' % (POB_SM, POB_TOT)),
             'fuente': 'CONASAMI, «El impacto del salario mínimo en la pobreza 2018-2024» (29-08-2025)', 'url': CONASAMI_POB},
            {'dice': 'De cada 100 pesos que recauda el gobierno federal, 65 vienen del consumo y el trabajo de la mayoría', 'res': 'pendiente',
             'explica': ('Es una estimación de Oxfam México. Con la Ley de Ingresos 2027, el ISR, el IVA y el IEPS suman %s de cada 100 pesos '
                         'de ingresos presupuestarios, pero ahí el ISR incluye el de las empresas: no es la misma cuenta.' % pc(tres)),
             'fuente': 'Oxfam México (posicionamiento y nota metodológica)', 'url': OXFAM, 'quien': FALTA_OXFAM, 'donde': OXFAM},
            {'dice': 'Los milmillonarios aportan 21 centavos de cada 100 pesos', 'res': 'no consta',
             'explica': ('No hay documento oficial que lo diga ni puede haberlo: el SAT está obligado a reservar los datos de cada '
                         'contribuyente (CFF, art. 69). Es una estimación de Oxfam México, con su propio método.'),
             'fuente': 'Código Fiscal de la Federación, art. 69', 'url': CFF},
        ],
        'medios': [
            {'medio': 'Instagram (lo que circula)', 'titulo': 'Publicación de @lajornadaonline sobre el posicionamiento de Oxfam México', 'fecha': '',
             'url': IG_JORNADA},
            {'medio': 'La Jornada', 'titulo': 'Celebra Oxfam avances recientes del minisalario, pero pide gravar riqueza', 'fecha': '09-12-2026',
             'url': 'https://www.jornada.com.mx/2026/12/09/economia/019n1eco'},
            {'medio': 'Proceso', 'titulo': 'Oxfam respalda política salarial de Sheinbaum pero pide gravar más a ultrarricos', 'fecha': '08-12-2026',
             'url': 'https://www.proceso.com.mx/economia/2026/12/8/oxfam-respalda-politica-salarial-pero-pide-gravar-mas-a-ultrarricos-385128.html'},
            {'medio': 'La Jornada San Luis', 'titulo': 'Salarios suben 173%, pero milmillonarios pagan solo 21 centavos de cada 100 pesos recaudados: Oxfam',
             'fecha': '', 'url': 'https://lajornadasanluis.com.mx/salarios-suben-173-pero-milmillonarios-pagan-solo-21-centavos-de-cada-100-pesos-recaudados-oxfam/'},
        ],
        'datos': [
            {'ico': '🧾', 'tx': 'Reforma fiscal 2027: lo que cambia y lo que sigue pendiente', 'url': 'fiscal-reforma-2027.html',
             'de': 'Las tasas, los topes y las fechas, cada una con su cita del Diario Oficial.'},
            {'ico': '🧮', 'tx': 'Simulador laboral', 'url': 'herramienta-calculadora-laboral.html',
             'de': 'Con el salario mínimo vigente y la ley, artículo por artículo.'},
        ],
        'glosario': [_g('Salario Mínimo (CONASAMI)'), _g('Pobreza Multidimensional')],
        'red': 'Oxfam México salario mínimo 173 milmillonarios 21 centavos 65 de cada 100 pesos',
        'sigue': [
            {'que': 'La nota metodológica de Oxfam México: de dónde salen los 65 pesos y los 21 centavos', 'url': OXFAM},
            {'que': 'Los salarios mínimos de 2027 publicados en el Diario Oficial', 'url': 'https://dof.gob.mx/'},
            {'que': 'Cuánto del ISR viene de sueldos y cuánto de empresas: los informes trimestrales de Hacienda', 'url': 'https://www.finanzaspublicas.hacienda.gob.mx/'},
        ],
        'fuentes': [
            {'nombre': 'CONASAMI, Boletín 09/2026 (07-12-2026)', 'url': CONASAMI_BOL},
            {'nombre': 'CONASAMI, «El impacto del salario mínimo en la pobreza 2018-2024» (29-08-2025)', 'url': CONASAMI_POB},
            {'nombre': 'Ley de Ingresos de la Federación 2027, art. 1o. (DOF 13-11-2026)', 'url': L['url']},
            {'nombre': 'Código Fiscal de la Federación, art. 69', 'url': CFF},
            {'nombre': 'Punto de partida: La Jornada y Proceso (08 y 09-12-2026)', 'url': 'https://www.jornada.com.mx/2026/12/09/economia/019n1eco'},
        ],
        'actualizado': '09-12-2026',
    }


def imss_bienestar_proveedores():
    ib = _imssb()
    if not RECLAMO_IMSSB < ib['x'] * 0.01:
        raise SystemExit('notas_diciembre: los 800 millones reclamados ya no son menos del 1 % del presupuesto del IMSS-Bienestar')
    return {
        'id': 'imss-bienestar-proveedores-adeudos',
        'seccion': 'Al momento',
        'icono': '🏥',
        'temas': ['proveedores del imss bienestar', 'contratistas del imss bienestar', 'adeudo del imss bienestar', 'adeudos del imss bienestar',
                  'deuda del imss bienestar', 'imss bienestar debe', 'imss bienestar les debe', 'debe mas de 800 millones', 'impermeabilizacion', 'le debe a proveedores', 'les debe a sus proveedores'],
        'fecha': '09-12-2026',
        'titulo': ('IMSS-Bienestar: la protesta de contratistas es un hecho; los «más de 800 millones» son lo que ellos reclaman, y el '
                   'organismo no ha publicado cuánto debe'),
        'balazo': ('Circula que el IMSS-Bienestar debe más de 800 millones de pesos a contratistas que impermeabilizaron y dieron '
                   'mantenimiento a más de 200 hospitales. La protesta del 8 de diciembre en la Ciudad de México la reportan varios medios; '
                   'el monto es el que dicen los manifestantes. Para %s, al organismo le aprobaron %s: lo que no existe es un corte público '
                   'de lo que debe.' % (ib['y'], ib['v'])),
        'nota': {'medio': 'La Revista Peninsular', 'titulo': 'Contratistas del IMSS-Bienestar protestan por adeudos superiores a 800 millones de pesos',
                 'fecha': '08-12-2026',
                 'url': 'https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857'},
        'circula': {'red': 'Instagram', 'cuenta': '@derechadiariomx', 'fecha': 'diciembre de 2026',
                    'texto': ('Proveedores del IMSS-Bienestar denunciaron falta de pagos por más de 800 millones de pesos por trabajos de '
                              'impermeabilización y mantenimiento en más de 200 hospitales.')},
        'cuerpo': [
            ('Lo que pasó, según la prensa. El 8 de diciembre, contratistas y proveedores del IMSS-Bienestar se manifestaron en la Ciudad de '
             'México para exigir pagos que, dicen, suman más de 800 millones de pesos. Lo que circula agrega que son unas 30 empresas, que '
             'los trabajos fueron de impermeabilización y mantenimiento en más de 200 hospitales y que se hicieron desde 2025: esos detalles '
             'solo los dan los manifestantes. En noviembre hubo protestas parecidas de otros proveedores en Puebla, según medios locales.'),
            ('El primer punto ciego: reclamar no es lo mismo que constar. Los 800 millones son la cuenta de quien cobra. Para que sea una '
             'deuda con documento hace falta el contrato, el trabajo recibido y la factura sin pagar: eso está en la contabilidad del '
             'organismo, que no ha publicado un corte ni un calendario de pagos. Un proveedor dijo a la prensa que le explicaron que '
             'Hacienda no había liberado el dinero: es su dicho, no una postura oficial.'),
            ('El segundo: el tamaño. Al IMSS-Bienestar le aprobaron %s para %s (%s). Los 800 millones reclamados serían menos del 1 %% de '
             'ese presupuesto, si se confirman (cuenta con la cifra de quien reclama, sin chip). Una investigación periodística habla de '
             'un adeudo total con proveedores mucho mayor; tampoco tiene documento oficial a la vista, y por eso no repetimos su cifra.'
             % (ib['v'], ib['y'], ib['fu']['tx'])),
            ('Dónde se podrá comprobar. En los contratos (los que el organismo reportó están en el catálogo de contratos de la plataforma: '
             'importe contratado no es pagado), en su Cuenta Pública 2026, que llega en abril de 2027, y en lo que revise la Auditoría '
             'Superior. A las empresas que protestaron no se les nombra: ningún documento oficial las liga todavía a este reclamo.'),
        ],
        'cotejo': [
            {'dice': 'Contratistas del IMSS-Bienestar protestaron en la Ciudad de México por falta de pago', 'res': 'pendiente',
             'explica': ('Lo reportan varios medios con fecha del 8 de diciembre de 2026. El organismo no ha publicado una postura ni un '
                         'calendario de pagos que hayamos podido abrir.'),
             'fuente': 'IMSS-Bienestar', 'url': IMSSB, 'quien': FALTA_IMSSB, 'donde': IMSSB},
            {'dice': 'El adeudo es de más de 800 millones de pesos, por obras en más de 200 hospitales', 'res': 'no consta',
             'explica': ('Es la cifra de los manifestantes. No hay un corte oficial de contratos recibidos y no pagados; importe contratado '
                         'no es pagado, y una factura reclamada no es todavía un adeudo reconocido.'),
             'fuente': 'IMSS-Bienestar (estados financieros y Cuenta Pública 2026)', 'url': IMSSB},
            {'dice': 'El IMSS-Bienestar tiene presupuesto para pagar', 'res': 'matiz',
             'explica': ('Le aprobaron %s para %s. Tener presupuesto aprobado no dice cuánto se ha ejercido ni cuándo se paga: eso se sabrá con '
                         'la Cuenta Pública.' % (ib['v'], ib['y'])),
             'fuente': ib['fu']['tx'], 'url': ib['fu']['url']},
        ],
        'medios': [
            {'medio': 'Instagram (lo que circula)', 'titulo': 'Publicación de @derechadiariomx sobre la denuncia de proveedores del IMSS-Bienestar',
             'fecha': '', 'url': IG_DERECHA},
            {'medio': 'La Revista Peninsular', 'titulo': 'Contratistas del IMSS-Bienestar protestan por adeudos superiores a 800 millones de pesos',
             'fecha': '08-12-2026',
             'url': 'https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857'},
            {'medio': 'En Blanco y Negro', 'titulo': 'Contratistas del IMSS-Bienestar salen a protestar en CDMX por adeudo que supera los 800 millones de pesos',
             'fecha': '08-12-2026',
             'url': 'https://enblancoynegro.com.mx/2026/12/08/contratistas-del-imss-bienestar-salen-a-protestar-en-cdmx-por-adeudo-que-supera-los-800-millones-de-pesos/'},
            {'medio': 'Intolerancia Diario', 'titulo': 'Reclaman pagos al IMSS-Bienestar; bloquean calles en Puebla', 'fecha': '03-11-2026',
             'url': 'https://intoleranciadiario.com/articles/salud/2026/11/03/1059942-reclaman-pagos-al-imss-bienestar-bloquean-calles-en-puebla.html'},
        ],
        'datos': [
            {'ico': '🏥', 'tx': 'Salud pública: el dinero junto a lo que se atendió', 'url': 'datos-salud-publica.html',
             'de': 'IMSS, ISSSTE e IMSS-Bienestar, cada uno con su documento.'},
            {'ico': '📑', 'tx': 'Catálogo de contratos públicos', 'url': CMX,
             'de': 'Busca una institución o una empresa: importe contratado, antes de impuestos.'},
            {'ico': '💊', 'tx': 'Auditoría en imágenes: los medicamentos del IMSS', 'url': 'auditoria-medicamentos-imss.html',
             'de': 'Otra revisión del gasto en salud, con sus documentos.'},
        ],
        'glosario': [],
        'red': 'IMSS-Bienestar contratistas protesta adeudo 800 millones hospitales impermeabilización',
        'sigue': [
            {'que': 'La postura del IMSS-Bienestar: cuánto reconoce que debe y cuándo paga', 'url': IMSSB},
            {'que': 'Sus estados financieros en la Cuenta Pública 2026 (abril de 2027): el pasivo con proveedores', 'url': 'https://www.cuentapublica.hacienda.gob.mx/'},
            {'que': 'Lo que revise la Auditoría Superior de la Federación', 'url': ASF},
        ],
        'fuentes': [
            {'nombre': ib['fu']['tx'], 'url': ib['fu']['url']},
            {'nombre': 'Pendiente: corte de adeudos y calendario de pagos (IMSS-Bienestar)', 'url': IMSSB},
            {'nombre': 'Punto de partida: La Revista Peninsular y En Blanco y Negro (08-12-2026)',
             'url': 'https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857'},
        ],
        'actualizado': '09-12-2026',
    }


# ---- Ronda 76 (10-12-2026): la ley catastral y el predial ----
LGFACR = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf'
DOF = 'https://dof.gob.mx/'
CAT_OBJ = 'fortalecer, modernizar, homologar, actualizar e interoperar los catastros y los registros públicos de la propiedad'
CAT_115 = 'con pleno respeto al ámbito competencial de los municipios en términos del artículo 115 de la Constitución'
CAT_MOD = 'Módulo de gestión del impuesto predial'
CAT_ACT = 'Impulsar la actualización permanente de la información catastral'
CAT_CART = 'Mantener actualizada su cartografía catastral'
CAT_SUP = 'Supervisar que las Autoridades Catastrales mantengan actualizada su cartografía catastral'
CAT_REC = 'medidas recaudatorias'
CAT_28 = 'no constituirá, por sí misma, prueba plena de propiedad, posesión, superficie o colindancias'
CAT_2027 = 'a más tardar el 31 de diciembre de 2026, a fin de que entren en operación el 1 de enero de 2027'
CAT_CAL = 'conforme al calendario que dé a conocer la Agencia'
CAT_180 = 'a más tardar dentro de los ciento ochenta días posteriores a la entrada en vigor'
CAT_30 = 'En un plazo no mayor a treinta días hábiles'
CAT_OCT = 'no se autorizarán recursos adicionales'
CAT_LLAVE = 'será con Llave MX'
# Palabras que la ley NO trae: si una reforma las mete, la nota se vuelve a cotejar.
CAT_AUSENTES = [r'\bvalor(es)?\b', r'\btasas?\b', r'\btarifas?\b', r'\bcuotas?\b', r'aval[uú]o']
FALTA_CAT = ('Falta de la plataforma: todavía no cotejamos en el Diario Oficial si ya salieron los lineamientos y el calendario. A quien le '
             'toca publicarlos es a la Agencia de Transformación Digital y Telecomunicaciones, y los de la clave única, junto con la SEDATU.')


def _cat():
    import re
    t = _doc('cat', CAT_OBJ, CAT_115, CAT_MOD, CAT_ACT, CAT_CART, CAT_SUP, CAT_REC, CAT_28, CAT_2027, CAT_CAL, CAT_180, CAT_30, CAT_OCT, CAT_LLAVE)
    for rx in CAT_AUSENTES:
        if re.search(rx, t.lower()):
            raise SystemExit('notas_diciembre: la ley catastral ya trae «%s»: vuelve a cotejar la nota' % rx)
    return t


def ley_catastral_predial():
    _cat()
    return {
        'id': 'ley-catastral-predial-valor-catastral',
        'seccion': 'Al momento',
        'icono': '🏠',
        'temas': ['ley catastral', 'ley de catastro', 'ley general de catastro', 'armonizacion catastral', 'clave unica catastral',
                  'cedula unica catastral', 'plataforma catastral'],
        'fecha': '10-12-2026',
        'titulo': 'Ley catastral: no toca la tasa del predial ni la fórmula del valor catastral, pero sí manda poner al día el catastro',
        'balazo': ('Circula que la nueva ley catastral «no modifica la forma del cálculo del valor catastral» ni «la tasa o tarifas del '
                   'impuesto predial». Es cierto: la ley ni siquiera trae esas palabras. El punto ciego es otro: ordena mantener al día la '
                   'cartografía y la información de cada predio, y de esos datos sale la base sobre la que tu municipio cobra.'),
        'nota': {'medio': 'Telediario', 'titulo': '¿Subirá el predial? Esto dice la nueva Ley Catastral; aquí TODOS los cambios que implica',
                 'fecha': '', 'url': 'https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026'},
        'circula': {'red': 'Video en redes sociales', 'cuenta': 'Video en redes sociales (nos llegó su texto, sin la liga)', 'fecha': 'diciembre de 2026',
                    'texto': ('«El valor catastral se determina partiendo de lo que es la superficie del suelo y las construcciones adheridas a '
                              'él. Es importante señalar que esta nueva ley no propone modificar la forma del cálculo del valor catastral, ni '
                              'siquiera modifica la tasa o tarifas del impuesto predial. […] su objetivo es modernizar las plataformas '
                              'digitales para que se permitan homologar todos los registros y tener bases consistentes de los valores de los '
                              'inmuebles.»')},
        'cuerpo': [
            ('De qué ley se habla. La Ley General para el Fortalecimiento y Armonización Catastral y Registral se publicó en el Diario '
             'Oficial el 23 de octubre de 2026 y entró en vigor al día siguiente. Su objeto, en sus palabras, es «%s» (art. 1). Crea dos '
             'plataformas digitales, una Clave Única Catastral para cada predio y una cédula que la une con su folio del Registro Público.' % CAT_OBJ),
            ('Lo que el video dice bien. La ley no fija tasas, tarifas ni cuotas, y no dice cómo se calcula el valor de un inmueble: esas '
             'palabras no aparecen en su texto. Además manda aplicar su plan «%s» (art. 12). Ese artículo de la Constitución deja a cada '
             'ayuntamiento proponer a su congreso local las cuotas, las tarifas y las tablas de valores de suelo y construcción con las que '
             'se cobra el predial. Por eso cada municipio tiene su propia cuenta, y esta ley no la cambia.' % CAT_115),
            ('El punto ciego: la tasa no es todo el recibo. El predial sale de aplicar la tarifa de tu municipio al valor que el catastro '
             'tiene anotado de tu predio. La ley no mueve la tarifa, pero sí obliga a las autoridades catastrales a «%s» (art. 8), encarga '
             'a una agencia federal «%s» (art. 7) y pone entre sus metas «%s» (art. 11). Si el catastro tenía tu terreno con menos metros '
             'o sin una construcción que sí existe, al ponerse al día cambia la base, y con la misma tarifa el recibo puede subir. La ley '
             'no lo ordena ni dice cuánto: lo abre.' % (CAT_CART, CAT_SUP, CAT_ACT)),
            ('El predial sí está en la ley. Decir que solo «moderniza plataformas» se queda corto: la plataforma de los municipios trae un '
             '«%s» (art. 17) y otro de pagos digitales, y el primer principio de la ley habla de «%s» (art. 3). Los trámites se harán con '
             'Llave MX, la identificación digital ligada a la CURP (art. 18).' % (CAT_MOD, CAT_REC)),
            ('Lo que tampoco consta: que vaya a subir al doble. Algunos medios lo publicaron así. En el texto de la ley no hay un aumento, '
             'un porcentaje ni una orden de igualar el valor catastral al comercial. Cuánto cambie un recibo, si cambia, lo decidirán el '
             'catastro de cada municipio y las tablas de valores que apruebe su congreso.'),
            ('Lo que falta por verse. Las plataformas deben adoptarse «%s», pero «%s» (transitorio Quinto); los lineamientos de la clave '
             'única tenían treinta días hábiles para salir (transitorio Tercero) y los congresos locales, ciento ochenta días para adecuar '
             'sus leyes (transitorio Sexto). Todo, sin dinero federal nuevo: «%s» (transitorio Octavo). Y una advertencia de la propia ley: '
             'la clave única «%s» (art. 28).' % (CAT_2027, CAT_CAL, CAT_OCT, CAT_28)),
            ('Qué puedes hacer tú. Revisa en tu recibo o en tu catastro qué superficie de terreno y de construcción tienen anotada: si '
             'coincide con la realidad, la puesta al día no debería moverte la base. La cuenta de tu municipio, con su ley de este año, '
             'está en el simulador del predial de la plataforma. Esto no es una asesoría.'),
        ],
        'cotejo': [
            {'dice': 'La nueva ley no modifica la forma del cálculo del valor catastral', 'res': 'consta',
             'explica': ('La ley no define el valor catastral ni cómo se calcula: la palabra «valor» no aparece en su texto. Eso sigue en las '
                         'leyes locales y en las tablas de valores de cada municipio (Constitución, art. 115, fracción IV).'),
             'fuente': 'Ley General para el Fortalecimiento y Armonización Catastral y Registral (DOF 23-10-2026)', 'url': LGFACR},
            {'dice': 'Ni siquiera modifica la tasa o tarifas del impuesto predial', 'res': 'consta',
             'explica': ('No trae tasas, tarifas ni cuotas, y su art. 12 manda respetar la competencia de los municipios conforme al art. 115 '
                         'de la Constitución. Pero la tasa no es todo el recibo: también cuenta la base, que sale de los datos del catastro.'),
             'fuente': 'Ley General para el Fortalecimiento y Armonización Catastral y Registral, art. 12', 'url': LGFACR},
            {'dice': 'Su objetivo es modernizar las plataformas digitales para homologar los registros', 'res': 'matiz',
             'explica': ('Es parte de su objeto, no todo: el art. 1 también dice «actualizar» los catastros; los arts. 7, 8 y 11 mandan '
                         'mantener al día la cartografía y la información catastral, y la plataforma municipal incluye un módulo de gestión '
                         'del impuesto predial (art. 17).'),
             'fuente': 'Ley General para el Fortalecimiento y Armonización Catastral y Registral, arts. 1, 7, 8, 11 y 17', 'url': LGFACR},
            {'dice': 'Con la nueva ley el predial puede subir al doble (lo que también circula)', 'res': 'no consta',
             'explica': ('La ley no trae un aumento, un porcentaje ni la orden de igualar el valor catastral al comercial. Que un recibo '
                         'cambie depende de lo que el catastro de cada municipio actualice y de sus tablas de valores.'),
             'fuente': 'Ley General para el Fortalecimiento y Armonización Catastral y Registral', 'url': LGFACR},
            {'dice': 'Las plataformas y la clave única operan desde el 1 de enero de 2027', 'res': 'pendiente',
             'explica': ('La ley lo ordena (transitorio Quinto), pero conforme a un calendario que debe publicar la Agencia de Transformación '
                         'Digital y Telecomunicaciones, y con lineamientos que tenían treinta días hábiles para salir (transitorio Tercero).'),
             'fuente': 'Diario Oficial de la Federación', 'url': DOF, 'quien': FALTA_CAT, 'donde': DOF},
        ],
        'medios': [
            {'medio': 'Telediario', 'titulo': '¿Subirá el predial? Esto dice la nueva Ley Catastral; aquí TODOS los cambios que implica', 'fecha': '',
             'url': 'https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026'},
            {'medio': 'Xataka México', 'titulo': 'Es oficial: México tiene una nueva Ley Catastral. Esto sucederá con las casas y terrenos en 2027',
             'fecha': '', 'url': 'https://www.xataka.com.mx/legislacion-y-derechos/oficial-mexico-tiene-nueva-ley-catastral-esto-sucedera-casas-terrenos-2027'},
            {'medio': 'IDC Online', 'titulo': 'Nueva Ley Catastral: Trámites digitales y Clave Única', 'fecha': '26-10-2026',
             'url': 'https://idconline.mx/corporativo/2026/10/26/nueva-ley-catastral-tramites-digitales-y-clave-unica'},
            {'medio': 'Ruptura 360', 'titulo': 'Nueva Ley Catastral en México: por qué tu pago de predial podría subir al doble', 'fecha': '',
             'url': 'https://ruptura360.mx/periodismo-de-servicio/ley-armonizacion-catastral-registral-mexico-predial/'},
        ],
        'datos': [
            {'ico': '🏠', 'tx': 'Simulador del predial', 'url': 'herramienta-calculadora-predial.html',
             'de': 'La cuenta de tu municipio con su Ley de Ingresos de este año, artículo por artículo.'},
            {'ico': '⚖️', 'tx': 'Las leyes del dinero en los tres niveles', 'url': 'marco-legal-tres-niveles.html',
             'de': 'Qué ley rige el dinero federal, el estatal y el municipal, y quién la aprueba.'},
        ],
        'glosario': [_g('Impuesto Predial')],
        'red': 'Ley General Fortalecimiento Armonización Catastral Registral predial valor catastral Clave Única',
        'sigue': [
            {'que': 'Los lineamientos de la Clave Única Catastral y de los planes nacionales (treinta días hábiles desde el 24-10-2026)', 'url': DOF},
            {'que': 'El calendario de la Agencia para que cada catastro adopte las plataformas', 'url': DOF},
            {'que': 'Las reformas de cada congreso local (ciento ochenta días) y las tablas de valores de 2027 de cada municipio', 'url': 'marco-legal-tres-niveles.html'},
        ],
        'fuentes': [
            {'nombre': 'Ley General para el Fortalecimiento y Armonización Catastral y Registral (DOF 23-10-2026; texto vigente, Cámara de Diputados)', 'url': LGFACR},
            {'nombre': 'Constitución, art. 115, fracción IV (texto vigente, Cámara de Diputados)', 'url': CPEUM},
            {'nombre': 'Pendiente: lineamientos y calendario de la Agencia de Transformación Digital y Telecomunicaciones (Diario Oficial)', 'url': DOF},
            {'nombre': 'Punto de partida: el texto de un video que circula en redes, y Telediario', 'url': 'https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026'},
        ],
        'actualizado': '10-12-2026',
    }


NOTAS = [veracruz_dano_moral, veracruz_cuentas_nomina, oxfam_salario_impuestos, imss_bienestar_proveedores, ley_catastral_predial]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(RAIZ / 'herramientas'))
    for f in NOTAS:
        n = f()
        print(n['id'], len(n['cotejo']), 'cotejos')
