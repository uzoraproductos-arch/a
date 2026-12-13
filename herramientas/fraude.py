#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""El fraude en números (pedido del autor, 05-11-2026: «los números que hay de
los fraudes… para nosotros defender nuestros servicios… sería auditor»).

Página de Aprende (`aprende-fraude-en-numeros.html`) y fichas del chat. La
investigación completa, con lo que dice la prensa y por qué no se usa, está en
docs/FRAUDE-MERCADO-Y-HOSPEDAJE.md §1. Cotejado contra el documento oficial:

- INEGI, ENVIPE 2026 (datos de 2025), Comunicado de prensa 50/26, 10-09-2026.
- INEGI, ENVE 2024 (datos de 2023), Comunicado de prensa 780/24, 10-12-2024, y
  el fraude contra las empresas de sus tabulados y su presentación de resultados,
  anclados con su huella por anclar_enve_fraude.py (07-11-2026).
- SESNSP, incidencia delictiva del fuero común (datos abiertos, estatal): las
  carpetas por fraude, ancladas con su huella por anclar_sesnsp_fraude.py y
  leídas de dimension_penal.py (07-11-2026), igual que el Planisferio.
- SAT, Listado completo del artículo 69-B del CFF: la cuenta se hace aquí
  mismo sobre `assets/auditor/data/sat-69b.js` (la copia con huella), así que
  cambia sola cuando se actualiza la lista.
- SAT, comunicado del 25-06-2019 («SAT combate la evasión fiscal por
  operaciones simuladas»): lo único oficial sobre cuánto facturaron las EFOS,
  anclado con la huella de su texto por anclar_sat_efos.py (07-11-2026).
- CONDUSEF, comunicados 081 (28-05-2026), 090 (18-06-2026) y 096 (09-07-2026):
  las reclamaciones por posible fraude a nivel nacional en 2026, ancladas con la
  huella de su texto por anclar_condusef_fraude.py (07-11-2026). El 096 habla de
  «asuntos relacionados con posibles afectaciones financieras», no de fraudes.

- Código Penal Federal, art. 386 (Ronda 57): la definición del fraude, del texto
  vigente de la Cámara de Diputados guardado con su huella y anclado por
  anclar_cpf_fraude.py. Solo la definición: las penas no se pasan a pesos.
- Guardia Nacional, Comunicado de Prensa Nacional/141 (25-11-2026): el 088,
  citado tal cual (cotejado el 01-12-2026).

Cada cifra sirve para una sola idea: el fraude es frecuente, casi nadie lo
denuncia y por eso conviene revisar antes de pagar. **La plataforma no dice que
«evita el fraude»**: da señales para revisar con documento oficial.
"""

import html
import json
import os

ARCHIVO = 'aprende-fraude-en-numeros.html'
TITULO = 'El fraude en números'
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ENVIPE = 'https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/envipe/ENVIPE2026_CP.pdf'
ENVIPE_TX = 'INEGI, ENVIPE 2026, Comunicado de prensa 50/26 (10-09-2026), datos de 2025'
ENVE = 'https://inegi.org.mx/contenidos/saladeprensa/boletines/2024/ENVE/ENVE24.pdf'
ENVE_TX = 'INEGI, ENVE 2024, Comunicado de prensa 780/24 (10-12-2024), datos de 2023'
SAT_TX = 'SAT, Listado completo de contribuyentes del artículo 69-B del CFF'

# ENVIPE 2026 (comunicado 50/26).
ENVIPE_FRAUDE, ENVIPE_FRAUDE_24 = 8290, 7574  # tasa total por cada 100 mil, 2025 y 2024 (presentación nacional, gráfica de los delitos más frecuentes)
ENVIPE_PRES = 'https://www.inegi.org.mx/contenidos/programas/envipe/2026/doc/envipe2026_presentacion_nacional.pdf'
ENVIPE_FRAUDE_M, ENVIPE_FRAUDE_H = 7947, 8688  # tasa de fraude por cada 100 mil mujeres y hombres (gráfica 1)
ENVIPE_PERDIDA = 7551                          # pesos que perdió en promedio cada víctima de fraude
ENVIPE_OCULTA, ENVIPE_DELITOS = 93.4, 33.8     # % no denunciado o no investigado, de millones de delitos
ENVIPE_COSTO, ENVIPE_PIB = 267.3, 1.06         # mil millones de pesos y % del PIB, costo del delito en hogares

# ENVE 2024 (comunicado 780/24).
ENVE_PCT, ENVE_UE = 27.2, 1.3                  # % y millones de unidades económicas víctimas
ENVE_GRANDES = 47.3                            # % de las unidades económicas grandes víctimas
ENVE_OCULTA = 90.3                             # % de delitos sin denuncia o sin carpeta
ENVE_COSTO, ENVE_PIB, ENVE_PREV = 124.3, 0.51, 67.2  # mil millones, % del PIB, mil millones en prevención


# Ronda 57: las rutas para denunciar, cada una con su documento oficial. Lo que no se pudo abrir va como pendiente.
GN_088 = ('Guardia Nacional, Comunicado de Prensa Nacional/141 (25-11-2026)',
          'https://www.gob.mx/guardianacional/prensa/guardia-nacional-realiza-actividades-de-seguridad-proximidad-social-y-prevencion-del-delito-en-baja-california')
GN_CITA = 'número telefónico 088 de atención ciudadana, donde se reciben reportes y se canalizan denuncias por posibles delitos'
CONDUSEF_URL = 'https://www.gob.mx/condusef'


def cpf():
    """El art. 386 del Código Penal Federal, del archivo anclado por anclar_cpf_fraude.py. Si el PDF guardado ya no es el
    de la huella, la generación se detiene: hay que volver a cotejar la cita."""
    import hashlib
    with open(os.path.join(RAIZ, 'docs', 'seguridad', 'cpf-fraude.json'), encoding='utf-8') as f:
        d = json.load(f)
    with open(os.path.join(RAIZ, d['archivo']), 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != d['sha256']:
            raise SystemExit('fraude.py: %s cambió: corre anclar_cpf_fraude.py y vuelve a cotejar el art. %s' % (d['archivo'], d['articulo']))
    return d


def _n(x):
    return format(x, ',')


def _chip(e, p=None):
    return '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s"' % p if p else '', 'auditada' if e == 'derivado' else e)


def enve():
    """El fraude contra las empresas de la ENVE 2024, del archivo anclado por
    anclar_enve_fraude.py (tabulados en CSV y presentación, con sus huellas)."""
    with open(os.path.join(RAIZ, 'docs', 'seguridad', 'enve-2024-fraude.json'), encoding='utf-8') as f:
        d = json.load(f)
    if round(d['costo_total_2018'] / 1e9, 1) != ENVE_COSTO or round(d['prevencion_2018'] / 1e9, 1) != ENVE_PREV:
        raise SystemExit('fraude.py: los tabulados de la ENVE no dan el costo del comunicado (%s y %s)' % (ENVE_COSTO, ENVE_PREV))
    return d


def efos():
    """Lo que facturaron las EFOS según el SAT (comunicado del 25-06-2019), del
    archivo anclado por anclar_sat_efos.py con la huella del texto."""
    with open(os.path.join(RAIZ, 'docs', 'seguridad', 'sat-efos-2019.json'), encoding='utf-8') as f:
        return json.load(f)


def condusef():
    """Las reclamaciones por posible fraude de los comunicados de la CONDUSEF de
    2026, del archivo anclado por anclar_condusef_fraude.py (081, 090 y 096)."""
    with open(os.path.join(RAIZ, 'docs', 'seguridad', 'condusef-fraude-2026.json'), encoding='utf-8') as f:
        d = json.load(f)
    c = {x['numero']: x for x in d['comunicados']}
    if sorted(c) != ['081', '090', '096']:
        raise SystemExit('fraude.py: faltan comunicados de la CONDUSEF en condusef-fraude-2026.json')
    return c


def lista_69b():
    """La cuenta de la 69-B sobre la copia de la plataforma: por situación y por
    tipo de persona. Sale del archivo, nunca de un número escrito a mano."""
    with open(os.path.join(RAIZ, 'assets', 'auditor', 'data', 'sat-69b.js'), encoding='utf-8') as f:
        t = f.read()
    d = json.loads(t[t.index('{"meta"'):t.rindex('}') + 1])
    c = {}
    for r in d['r']:
        k = (r[2], 'f' if len(r[0]) == 13 else 'm')
        c[k] = c.get(k, 0) + 1
    tot = lambda s: c.get((s, 'm'), 0) + c.get((s, 'f'), 0)
    return {'meta': d['meta'], 'F': tot('F'), 'Fm': c.get(('F', 'm'), 0), 'Ff': c.get(('F', 'f'), 0),
            'P': tot('P'), 'S': tot('S'), 'D': tot('D'), 'total': len(d['r'])}


def pendientes():
    """Para el Registro de pendientes (pendientes.py)."""
    aqui = [(ARCHIVO, 'Aprende · El fraude en números')]
    plat = 'Falta de la plataforma: el documento existe y aún no lo integramos'
    return [
        {'id': 'fraude-enve-costo', 'tema': 'El fraude en números',
         'que': 'Cuánto le costó el fraude, en total, a las empresas en 2023 (ENVE 2024)',
         'porque': ('El INEGI publica lo que costó en promedio el fraude (${:,} en pesos de julio de 2018), pero no el total ni si ese promedio '
                    'es por delito o por empresa víctima. Multiplicarlo por los fraudes no sirve: hecho con los nueve delitos que se llaman '
                    'igual en la lámina y en los tabulados da ${:.1f} mil millones, más que los ${:.1f} mil millones que perdieron las empresas '
                    'por todos los delitos. Y los microdatos de la encuesta no son públicos: el INEGI los guarda por confidencialidad (Ley del SNIEG, '
                    'art. 37) y solo los abre en su Laboratorio de microdatos a personas acreditadas, o como tabulado especial con costo '
                    '(revisado el 07-11-2026 en su catálogo).').format(enve()['costo_promedio']['Fraude']['2023'], enve()['producto_9'] / 1e9, enve()['perdidas_2018'] / 1e9),
         'responsable': ('Nadie lo publica, y no se puede reprochar como omisión: ninguna ley obliga al INEGI a dar ese total. Es la cifra que '
                         'le faltaría a sus tabulados del costo del delito'),
         'enlace': 'https://www.inegi.org.mx/rnm/index.php/catalog/1058', 'enlace_txt': 'ENVE 2024, catálogo de microdatos (INEGI)', 'aparece': aqui},
        {'id': 'fraude-condusef', 'tema': 'El fraude en números',
         'que': 'Las reclamaciones por posible fraude de todo 2025 en el país, y de cualquier año cuánto dinero se reclamó y cuánto se devolvió (CONDUSEF)',
         'porque': ('Son dos cifras que no se suman: las reclamaciones que llegan a la CONDUSEF (decenas de miles al semestre, en su '
                    'Informe de Autoevaluación) y las que la gente presenta ante su propio banco (millones, en la estadística de la '
                    'CONDUSEF). Un buscador dio la dirección de un «Informe de Autoevaluación enero-diciembre 2025», pero no la '
                    'pudimos abrir (el 07-11-2026 el portal de la CONDUSEF respondió con error 503 o cortó la conexión) y, abierta '
                    'desde México ese mismo día, la página dice que no existe. De 2026 sí hay cifras nacionales en sus comunicados '
                    '(081 y 090), pero son parciales y no dan montos. Así que no tenemos ningún documento de la CONDUSEF con el '
                    'total de 2025 ni con el dinero: las cifras que repite la prensa, o el fragmento que da un buscador, no entran.'),
         'responsable': 'Falta de la plataforma: no hemos podido abrir ni cotejar un documento de la CONDUSEF con el total de 2025 (07-11-2026)',
         'enlace': 'https://www.condusef.gob.mx/?p=estadisticas',
         'enlace_txt': 'CONDUSEF, Estadísticas', 'aparece': aqui},
        {'id': 'fraude-efos-monto', 'tema': 'El fraude en números',
         'que': 'Cuánto han facturado las empresas de la lista 69-B (operaciones simuladas), con cifra exacta y al día',
         'porque': ('Lo único oficial es un comunicado del SAT del 25-06-2019: «un monto aproximado de {} billones de pesos» en {:,} facturas '
                    'falsas de {:,} empresas, de 2014 a esa fecha. Es una cifra redonda, de hace más de siete años, y no dice si esas '
                    'empresas son las definitivas de la lista. Desde entonces el SAT no ha vuelto a publicar el monto (revisado el '
                    '07-11-2026 en su sala de prensa y en su Informe Tributario y de Gestión), aunque la lista sigue creciendo. Las '
                    'cifras de 2 billones o más que repite la prensa no tienen documento del SAT.').format(
                        efos()['monto_billones'], efos()['facturas'], efos()['efos']),
         'responsable': ('SAT: es la única dependencia que tiene esas facturas. Lo dijo una vez, en 2019, y no ha publicado la cifra '
                         'exacta ni su actualización'), 'enlace': 'https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336',
         'enlace_txt': 'SAT, listados del artículo 69-B', 'aparece': aqui},
        {'id': 'fraude-rutas-condusef', 'tema': 'El fraude en números',
         'que': 'Las ligas del SIPRES (el registro donde se revisa si una financiera existe) y del Portal de Fraudes Financieros de la CONDUSEF',
         'porque': ('El 01-12-2026 el portal propio de la CONDUSEF (condusef.gob.mx) cortó la conexión desde la plataforma, así que no pudimos '
                    'abrir ni cotejar esas dos páginas. Una liga que no respondió al cotejo no se publica: mientras, la respuesta lleva a la '
                    'página de la CONDUSEF en el portal del Gobierno, que sí abrió.'),
         'responsable': 'Falta de la plataforma: no hemos podido abrir ni cotejar esas dos páginas (01-12-2026)',
         'enlace': 'https://www.condusef.gob.mx/', 'enlace_txt': 'CONDUSEF, portal propio', 'aparece': aqui},
    ]


def _sesnsp():
    """Las carpetas por fraude del SESNSP y los fraudes que estima la ENVIPE,
    de los mismos archivos anclados que lee el Planisferio."""
    import dimension_penal as dpe
    d = dpe.sesnsp()
    ef = dpe.nacional()['delitos_fraude']
    n, n0 = d['nacional'][dpe.ANIO], d['nacional'][dpe.ANT]
    env = ef['bancario'] + ef['consumidor']
    return {'n': n, 'n0': n0, 'cam': round((n - n0) * 100.0 / n0, 1), 'env': env, 'env_b': ef['bancario'], 'env_c': ef['consumidor'], 'c100': round(n * 100.0 / env, 1),
            'serie': d['nacional'], 'tx': 'SESNSP, incidencia delictiva del fuero común, datos abiertos estatales (archivo %s, corte %s)' % (d['archivo'], d['corte']),
            'url': d['pagina'], 'tab': dpe.tabulado()['url']}


def cifras():
    """(clave, título, valor, etiqueta, estado, operación, sección, fuente)."""
    s = lista_69b()
    k = _sesnsp()
    a0 = min(k['serie'])
    corte = s['meta'].get('corte', '')
    e = (ENVIPE_TX, ENVIPE)
    v = (ENVE_TX, ENVE)
    n = enve()
    nf = n['costo_promedio']['Fraude']
    vt = ('INEGI, ENVE 2024, tabulados en datos abiertos (1.8, 1.16 y 3.4)', n['zip']['url'])
    vp = ('INEGI, ENVE 2024, presentación de resultados, lámina «Costo del delito según tipo de delito»', n['pdf']['url'])
    f = efos()
    c = condusef()
    c81, c90 = c['081'], c['090']
    l = (SAT_TX + (', corte «%s»' % corte if corte else ''), s['meta']['url'])
    return [
        ('primero', 'El delito más frecuente en México', 'El fraude',
         'es el delito más frecuente contra las personas en 2025, por delante de la extorsión y del robo en la calle o en el transporte (incluye el fraude bancario y el fraude al consumidor)',
         'oficial', '', 'personas', e),
        ('tasa', 'Qué tanto pasa el fraude', _n(ENVIPE_FRAUDE),
         'fraudes por cada 100 mil habitantes en 2025 (en 2024 fueron %s; el INEGI marca el cambio como estadísticamente significativo). Por sexo: %s por cada 100 mil hombres y %s por cada 100 mil mujeres'
         % (_n(ENVIPE_FRAUDE_24), _n(ENVIPE_FRAUDE_H), _n(ENVIPE_FRAUDE_M)), 'oficial', '', 'personas', ('INEGI, ENVIPE 2026, presentación nacional de resultados', ENVIPE_PRES)),
        ('perdida', 'Cuánto pierde una víctima de fraude', '$%s' % _n(ENVIPE_PERDIDA),
         'perdió en promedio cada víctima de fraude en 2025', 'oficial', '', 'personas', e),
        ('oculta', 'Cuántos delitos no se denuncian', '%s %%' % ENVIPE_OCULTA,
         'de los %s millones de delitos de 2025 no se denunció o no se investigó (la cifra oculta)' % ENVIPE_DELITOS, 'oficial', '', 'personas', e),
        ('carpetas', 'Cuántas denuncias por fraude llegan a una fiscalía', _n(k['n']),
         'carpetas de investigación por fraude abrieron las fiscalías de los estados en 2025 (%s en 2024; %s en %s)' % (_n(k['n0']), _n(k['serie'][a0]), a0),
         'oficial', '', 'denuncias', (k['tx'], k['url'])),
        ('carpetas100', 'De cada 100 fraudes, cuántos llegan a una carpeta', 'Unas %s' % k['c100'],
         'carpetas por cada 100 fraudes que estima la encuesta del INEGI en 2025 (%s fraudes bancarios y al consumidor). No se restan: la encuesta cuenta a personas adultas en sus hogares y las carpetas incluyen a empresas'
         % _n(k['env']), 'derivado', '%s carpetas (SESNSP) × 100 ÷ %s fraudes estimados (INEGI, ENVIPE 2026, tabulado básico, cuadro 1.20)' % (_n(k['n']), _n(k['env'])),
         'denuncias', (k['tx'] + ' · INEGI, ENVIPE 2026, tabulados básicos', k['url'])),
        ('empresas', 'Cuántas empresas sufren un delito', '%s %%' % ENVE_PCT,
         'de las unidades económicas del país (%s millones) fue víctima de algún delito en 2023; entre las grandes, el %s %%' % (ENVE_UE, ENVE_GRANDES),
         'oficial', '', 'empresas', v),
        ('costo_empresas', 'Cuánto le cuesta el delito a las empresas', '$%s mil millones' % ENVE_COSTO,
         'costó la inseguridad y el delito a las unidades económicas en 2023, en pesos de julio de 2018 (en pesos de 2023 fueron $%.1f mil millones), '
         'el %s %% del PIB; $%s mil millones fueron gasto en protegerse y $%.1f mil millones, pérdidas por los delitos'
         % (n['costo_total_corrientes'] / 1e9, ENVE_PIB, ENVE_PREV, n['perdidas_2018'] / 1e9), 'oficial', '', 'empresas',
         (ENVE_TX + ' · tabulados 6.1 y 6.8', ENVE)),
        ('fraude_empresas', 'Cuántos fraudes sufren las empresas', _n(n['fraudes']),
         'fraudes contra unidades económicas en 2023 (bancarios y al consumo del establecimiento): el %s %% de los %s delitos contra empresas, '
         '%s por cada 10 mil unidades económicas' % (n['fraude_pct'], _n(n['delitos']), n['fraude_tasa']), 'oficial', '', 'empresas', vt),
        ('costo_fraude_empresas', 'Cuánto le cuesta un fraude a una empresa', '$%s' % _n(nf['2023']),
         'costó en promedio el fraude a las empresas en 2023, en pesos de julio de 2018 (en 2021, $%s; el INEGI %s el cambio como '
         'estadísticamente significativo). Es un promedio: el INEGI no publica cuánto costó el fraude en total'
         % (_n(nf['2021']), 'marca' if nf['significativo'] else 'no marca'), 'oficial', '', 'empresas', vp),
        ('oculta_empresas', 'Cuántos delitos contra empresas no se denuncian', '%s %%' % ENVE_OCULTA,
         'de los delitos contra unidades económicas de 2023 no se denunció o no se abrió carpeta de investigación; en el fraude, el %s %% (%s fraudes)'
         % (n['fraude_cifra_negra'], _n(n['fraude_sin_carpeta'])), 'oficial', '', 'empresas', (ENVE_TX + ' · tabulado 3.4', ENVE)),
        ('definitivos', 'Empresas fantasma en definitivo (lista 69-B)', _n(s['F']),
         'contribuyentes en situación definitiva en la lista 69-B (%s empresas y %s personas físicas): sus facturas «no producen ni produjeron efecto fiscal alguno» (CFF art. 69-B, párrafo quinto)'
         % (_n(s['Fm']), _n(s['Ff'])), 'derivado', 'conteo de los renglones con situación «Definitivo» en el listado del SAT', 'facturas', l),
        ('lista', 'Cuántos hay en la lista 69-B', _n(s['total']),
         'contribuyentes en la lista: %s definitivos, %s presuntos, %s con sentencia favorable y %s desvirtuados'
         % (_n(s['F']), _n(s['P']), _n(s['S']), _n(s['D'])), 'derivado', 'conteo de los renglones del listado del SAT, por situación', 'facturas', l),
        ('monto_efos', 'Cuánto facturaron las empresas fantasma', 'Unos $%s billones' % f['monto_billones'],
         'en %s facturas falsas de %s empresas que facturan operaciones simuladas, de 2014 al 25 de junio de 2019, según el SAT, que lo dio '
         'como «monto aproximado» y calculó una evasión de $%s millones, el %s %% del PIB. Es la única vez que el SAT ha publicado ese monto'
         % (_n(f['facturas']), _n(f['efos']), _n(f['evasion_mdp']), f['evasion_pib']), 'oficial', '', 'facturas', (f['fuente'], f['url'])),
        ('condusef_t1', 'Cuántas quejas (reclamaciones) por fraude llegan a la CONDUSEF', '%s %%' % c81['fraude_pct'],
         'de las %s reclamaciones que recibió la CONDUSEF en todo el país de enero a marzo de 2026 fueron por posible fraude; de ésas, '
         'el %s %% contra la banca múltiple' % (_n(c81['reclamaciones']), c81['banca_pct']), 'oficial', '', 'reclamaciones',
         ('CONDUSEF, Comunicado %s (%s)' % (c81['numero'], '28-05-2026'), c81['url'])),
        ('condusef_may', 'Cuántas reclamaciones por fraude van en 2026', 'Más de %s mil' % c90['fraude_mas_de_mil'],
         'reclamaciones por posible fraude ante la CONDUSEF de enero a mayo de 2026: en la banca múltiple, %s %% más que en el mismo '
         'periodo de 2025, y cerca de %s %% más en Sofipos y Sofomes' % (c90['banca_cambio_pct'], c90['sofi_cambio_pct']), 'oficial', '',
         'reclamaciones', ('CONDUSEF, Comunicado %s (%s)' % (c90['numero'], '18-06-2026'), c90['url'])),
    ]


CONTEXTO = ('Por eso conviene revisar antes de pagar: lo que no se denuncia no llega a ninguna estadística. En Auditavisión puedes buscar '
            'un RFC en la lista 69-B, leer una factura sin subirla y ver los contratos públicos de una empresa.')


def fichas():
    """Fichas del chat, con la misma cifra, su estado y su documento."""
    k = (' fraude fraudes estafa estafas defraudacion victimas delito delitos denuncia cifra negra cifra oculta envipe enve inegi empresas '
         'negocios facturas falsas empresas fantasma factureras 69-b efos cuanto pierde costo del delito condusef reclamaciones quejas banco bancos')
    out = []
    for clave, tit, v, etq, e, op, sec, fu in cifras():
        c = {'v': v, 'etq': etq, 'e': e}
        if op:
            c['op'] = op
        out.append({'t': 'ficha', 'tit': tit, 'txt': CONTEXTO, 'ci': [c], 'fu': [{'tx': fu[0], 'url': fu[1]}],
                    'ir': ['%s#fr-%s' % (ARCHIVO, sec), TITULO], 'k': tit + k})
    return out


def _cifra(clave):
    c = next(x for x in cifras() if x[0] == clave)
    return '<li><b>%s</b> %s %s%s</li>' % (c[2], html.escape(c[3]), _chip(c[4]),
                                           '<br><small>Operación: %s</small>' % html.escape(c[5]) if c[5] else '')


def _fuente(fu):
    return '<p class="pa-chico">Fuente: <a href="%s" target="_blank" rel="noopener">%s ↗</a>.</p>' % (fu[1], html.escape(fu[0]))


def _pend(p):
    return '<li>%s %s<br><small>%s</small></li>' % (html.escape(p['que']), _chip('pendiente', p['id']), html.escape(p['porque']))


ENTRADA = ('El fraude es el delito que más le pasa a la gente en México, y casi nadie lo denuncia. Aquí están las cifras que el INEGI, el SAT y la CONDUSEF '
           'publican, con su documento, y lo que todavía nadie ha publicado. Sirven para una sola idea: <b>conviene revisar antes de pagar</b>.')


def pagina():
    """El diccionario de la página para apartados.py (tarjeta de Aprende)."""
    s = lista_69b()
    return {
        'archivo': ARCHIVO, 'menu': TITULO, 'menu_archivo': 'aprende.html',
        'padre': ('aprende.html', 'Aprende'),
        'icono': '🚨', 'titulo': TITULO, 'lema': 'Lo que el INEGI, el SAT y la CONDUSEF registran del fraude, y lo que nadie ha publicado',
        'estilos': ['asistente.css'], 'entrada': ENTRADA,
        'secciones': [
            {'id': 'fr-personas', 'titulo': 'A las personas: el delito más frecuente', 'texto': 'Encuesta de victimización del INEGI, datos de 2025.', 'tarjetas': [],
             'bloque': '<ul class="leg-cifras">%s%s%s%s</ul>%s' % (_cifra('primero'), _cifra('tasa'), _cifra('perdida'), _cifra('oculta'),
                                                                 _fuente((ENVIPE_TX, ENVIPE)))},
            {'id': 'fr-denuncias', 'titulo': 'Lo que llega a una fiscalía: casi nada', 'texto': 'Las carpetas de investigación por fraude que reportan las fiscalías de los estados (SESNSP).', 'tarjetas': [],
             'bloque': ('<ul class="leg-cifras">%s%s</ul><p>Una carpeta es una investigación, no una víctima: puede juntar a varias. Y más carpetas en un estado puede '
                        'querer decir más denuncia, no más fraude. <a href="planisferio.html?d=penal&amp;l=pnC">Las carpetas de cada estado, en el Planisferio</a>.</p>%s')
                       % (_cifra('carpetas'), _cifra('carpetas100'), _fuente((_sesnsp()['tx'], _sesnsp()['url'])))},
            {'id': 'fr-reclamaciones', 'titulo': 'Lo que llega a la CONDUSEF: las reclamaciones', 'texto': 'Lo que la CONDUSEF ha dicho del país en sus comunicados de 2026.', 'tarjetas': [],
             'bloque': ('<ul class="leg-cifras">%s%s</ul><p>Son de 2026 y de meses distintos: el total de 2025, y cuánto dinero se reclamó y se '
                        'devolvió, siguen %s. Las dos cifras no cuadran a simple vista: con el %s %% de %s, en tres meses serían unas 8,300, y en '
                        'cinco ya son más de %s mil; los comunicados no dicen si cuentan lo mismo, así que no se restan ni se suman. Los '
                        '«%s asuntos» de enero a junio que repite la prensa son, en palabras de la CONDUSEF, «asuntos relacionados con posibles '
                        'afectaciones financieras», no fraudes. Y una reclamación es una queja contra una institución financiera, no una '
                        'denuncia: no se compara con las carpetas de las fiscalías.</p>%s%s')
                       % (_cifra('condusef_t1'), _cifra('condusef_may'), _chip('pendiente', 'fraude-condusef'), condusef()['081']['fraude_pct'],
                          _n(condusef()['081']['reclamaciones']), condusef()['090']['fraude_mas_de_mil'], _n(condusef()['096']['asuntos']),
                          _fuente(('CONDUSEF, Comunicado 081 (28-05-2026)', condusef()['081']['url'])),
                          _fuente(('CONDUSEF, Comunicado 090 (18-06-2026)', condusef()['090']['url'])))},
            {'id': 'fr-empresas', 'titulo': 'A las empresas: una de cada cuatro', 'texto': 'Encuesta de victimización de empresas del INEGI, datos de 2023.', 'tarjetas': [],
             'bloque': ('<ul class="leg-cifras">%s%s%s%s%s</ul><p>En las empresas el delito más frecuente fue la extorsión. Los costos de la ENVE '
                        'están en pesos de julio de 2018, para compararlos entre años: no se suman con pesos de hoy. Cuánto costó el fraude '
                        'en total sigue %s: el INEGI da solo el promedio, y un promedio por el número de fraudes no da el total.</p>%s%s')
                       % (_cifra('empresas'), _cifra('fraude_empresas'), _cifra('costo_empresas'), _cifra('costo_fraude_empresas'),
                          _cifra('oculta_empresas'), _chip('pendiente', 'fraude-enve-costo'), _fuente((ENVE_TX, ENVE)),
                          _fuente(('INEGI, ENVE 2024, tabulados y presentación de resultados', enve()['pagina'])))},
            {'id': 'fr-facturas', 'titulo': 'Las facturas de empresas fantasma', 'texto': 'La lista 69-B del SAT, contada sobre la copia de la plataforma, y lo único que el SAT ha dicho de cuánto facturaron.', 'tarjetas': [],
             'bloque': ('<ul class="leg-cifras">%s%s</ul><p>Una factura de un contribuyente en definitivo no sirve para deducir, y la lista cambia: '
                        'el Vigía 69-B la compara cada semana. <a href="herramienta-inspector-efos.html">Busca un RFC en la lista</a> o '
                        '<a href="herramienta-inspector-factura.html">lee una factura sin subirla</a>.</p>%s')
                       % (_cifra('definitivos'), _cifra('lista'), _fuente((SAT_TX, s['meta']['url'])))
                       + ('<ul class="leg-cifras">%s</ul><p>Esa cifra tiene más de siete años y es redonda: la exacta y la de hoy siguen %s.</p>%s'
                          % (_cifra('monto_efos'), _chip('pendiente', 'fraude-efos-monto'), _fuente((efos()['fuente'], efos()['url']))))},
            {'id': 'fr-pendientes', 'titulo': 'Lo que todavía nadie ha publicado', 'texto': 'Cada uno con su ficha en el Registro de pendientes.', 'tarjetas': [],
             'bloque': '<ul>%s</ul>' % ''.join(_pend(p) for p in pendientes())},
            {'id': 'fr-ley', 'titulo': 'Qué dice la ley y qué hacer si te pasó', 'texto': 'El tipo penal federal y las rutas para denunciar, cada una con su documento.', 'tarjetas': [],
             'bloque': ('<p>«%s» (%s, artículo %s; texto vigente, última reforma DOF %s). %s <a href="%s" target="_blank" rel="noopener">Ver el Código ↗</a></p>'
                        '<p>Es el tipo penal federal: cada estado tiene además su propio código penal, que la plataforma no tiene integrado. La pena sube con el valor de lo '
                        'defraudado; aquí no la pasamos a pesos. Una denuncia no es una condena.</p>'
                        '<ol>\n<li><b>Denuncia ante el Ministerio Público:</b> la fiscalía de tu estado. Sin denuncia no hay carpeta.</li>\n'
                        '<li><b>Si fue con un banco u otra institución financiera:</b> además, la reclamación ante la <a href="%s" target="_blank" rel="noopener">CONDUSEF ↗</a>. '
                        'Las ligas de su registro de financieras (SIPRES) y de su Portal de Fraudes Financieros siguen %s: su portal no nos respondió.</li>\n'
                        '<li><b>El 088 de la Guardia Nacional:</b> «%s» (<a href="%s" target="_blank" rel="noopener">%s ↗</a>).</li>\n</ol>'
                        '<p>Esto es orientación con documentos públicos, no asesoría legal.</p>')
                       % (html.escape(cpf()['cita']), cpf()['ley'], cpf()['articulo'], cpf()['reforma'], _chip('oficial'), cpf()['url'], CONDUSEF_URL,
                          _chip('pendiente', 'fraude-rutas-condusef'), html.escape(GN_CITA), GN_088[1], html.escape(GN_088[0]))},
            {'id': 'fr-revisar', 'titulo': 'Antes de pagarle a alguien', 'texto': 'Lo que puedes revisar hoy con documento oficial: leer cada página es gratis; la revisión en el Modo Inspector dice lo que gasta antes de empezar.', 'tarjetas': [],
             'bloque': ('<ol>\n<li><a href="herramienta-inspector-efos.html">El RFC en la lista 69-B</a>: si está en definitivo, sus facturas no tienen efecto fiscal.</li>\n'
                        '<li><a href="herramienta-inspector-factura.html">La factura</a>: se lee en tu navegador, no se sube, y rehace la cuenta.</li>\n'
                        '<li><a href="contratos-publicos.html">Sus contratos públicos</a>: qué le ha vendido al gobierno y a quién.</li>\n'
                        '<li><a href="aprende-auditoria.html">Cómo se audita</a>: los tres factores del fraude y la prueba que aguanta un juicio.</li>\n'
                        '<li>¿Necesitas revisar a muchos proveedores? <a href="servicios.html">Pide un servicio</a>.</li>\n</ol>')},
            {'id': 'fr-no-dice', 'titulo': 'Lo que estas cifras no dicen', 'texto': 'Para leerlas bien.', 'tarjetas': [],
             'bloque': ('<ul>\n<li>Las encuestas del INEGI cuentan lo que las personas y las empresas <b>dicen</b> haber sufrido; las carpetas del SESNSP, lo que llegó a una fiscalía; las reclamaciones de la CONDUSEF, las quejas contra una institución financiera. Son tres mediciones distintas.</li>\n'
                        '<li>Estar en la lista 69-B en situación de presunto <b>no es una condena</b>: tiene 15 días para desvirtuarlo (CFF art. 69-B, párrafo segundo).</li>\n'
                        '<li>Revisar la lista y las facturas da <b>señales para revisar</b>: no evita un fraude ni sustituye la asesoría de un profesional.</li>\n'
                        '<li>Las cifras de personas son de 2025 y las de empresas de 2023: no se suman ni se comparan entre sí.</li>\n</ul>')},
        ],
    }


# ---------------------------------------------------------------------------------------------------------------------
# Ronda 57: la respuesta completa del chat a la pregunta general («¿qué me puedes decir del fraude?»). Es el molde de
# «respuesta de despacho»: cuatro cifras clave, las dos mediciones que no se mezclan, los otros planos, la ley, qué hacer
# y lo que falta. Ninguna cifra se escribe aquí: todas salen de cifras(), y --prueba lo revisa.
# ---------------------------------------------------------------------------------------------------------------------

# La pregunta general, en plano (sin acentos) y sin lookbehind: vale igual en Python y en el navegador.
_FR = r'(fraudes?|estafas?|defraudacion(es)?)'
CHAT_RX = (r'^(el |los |la |las )?%(f)s( en (mexico|el pais))?$'
           r'|(que (me )?(puedes|podrias|pueden) (decir|contar)|hablame|cuentame|platicame|que (sabes|saben|tienes|tienen|hay)|que es|como (esta|va|anda)|'
           r'panorama|resumen|cifras|datos|numeros|estadisticas?|situacion|informacion|todo)\b.*\b%(f)s\b'
           r'|\b%(f)s\b.*\b(en (mexico|el pais)|en numeros|en cifras)$'
           r'|(que (hago|hacer|puedo hacer)|a donde (voy|acudo)|donde (denuncio|denunciar|reporto|reportar)|como (denuncio|denunciar|reporto|reportar))\b.*\b(%(f)s|estafaron|defraudaron|robaron)'
           r'|\b(me|nos) (estafaron|defraudaron)\b|victima de (un |una )?%(f)s') % {'f': _FR}
# Lo que no es la pregunta general: tiene su propia ficha, su página o su herramienta.
CHAT_NO = (r'electoral|fiscal|a la ley|triangulo|modalidad 40|empresas?|negocios?|compania|unidades economicas|condusef|reclamacion|quejas?|bancos?|bancario|'
           r'69 ?b|facturas?|fantasma|efos|carpetas?|cuant[oa]s? |pierde|cuesta|costo|municipios?|alcaldias?|mapa|servicios?|lavado|es cierto|dicen que')
CHAT_TIT = 'El fraude en México: lo que se mide y lo que falta'
# Ronda 97: «¿cuál es el fraude más visto en México?» pide el tipo de fraude más frecuente, no el panorama.
CHAT_RXF = (r'%(f)s (que )?mas (vist[oa]s?|comun(es)?|frecuentes?|habitual(es)?|repetid[oa]s?|denunciad[oa]s?|se (da|dan|comete|cometen|ve|ven))'
            r'|(cual(es)?|que) (es|son) (el|los|la|las) (principal(es)? |mayor(es)? )?(tipos? de )?%(f)s (que )?(mas|principal|mayor)'
            r'|(tipos?|clases?|modalidad(es)?) de %(f)s( (mas|que))?' % {'f': _FR})
CHAT_NOF = r'electoral|fiscal|triangulo|modalidad 40|empresas?|negocios?|municipios?|alcaldias?|mapa|es cierto|dicen que|por estado'


def _liga(url, tx):
    ext = url.startswith('http')
    return '<a href="%s"%s>%s%s</a>' % (html.escape(url), ' target="_blank" rel="noopener noreferrer"' if ext else '', tx, ' ↗' if ext else '')


def chat():
    """D.fra del chat. `h` es la respuesta armada; `ci`, sus cifras (las cuatro primeras son los mosaicos); `fu`, de dónde
    sale cada una; `corto` y `toca`, lo que el modo Ciudadano dice en su capa para no repetir el primer renglón ni ofrecer
    la calculadora de impuestos en una pregunta de fraude."""
    import servicios_planes as sp
    C = {x[0]: x for x in cifras()}
    k = _sesnsp()
    ley = cpf()
    pag = lambda sec: '%s#fr-%s' % (ARCHIVO, sec)
    v = lambda c: C[c][2]
    portal = sp.portal_liga('herramienta-inspector-efos.html')
    op100 = C['carpetas100'][5]
    h = (
        '<p><b>El fraude es el delito más frecuente contra las personas en México, y casi ninguno llega a una fiscalía.</b> '
        'Lo dicen dos mediciones oficiales que no se mezclan, y hay cosas que todavía nadie ha publicado.</p>'
        '<div class="pd-tiempo"><p><b>Dos mediciones que no se mezclan</b></p><ul class="pa-lista">'
        '<li><b>La encuesta a los hogares (INEGI, ENVIPE):</b> lo que la gente dice haber sufrido. En 2025 hubo <b>%s</b> fraudes por cada 100 mil habitantes '
        '(en 2024 fueron %s); cada víctima perdió en promedio <b>%s</b>, y el <b>%s</b> de los delitos no se denunció o no se investigó (la cifra oculta, que es de todos los delitos, no solo del fraude). %s</li>'
        '<li><b>Las carpetas de investigación (SESNSP):</b> lo que sí llegó a una fiscalía. En 2025 fueron <b>%s</b> carpetas por fraude (%s en 2024). '
        '<b>Una carpeta es una investigación, no una víctima ni una condena</b>: puede juntar a varias personas, y más carpetas puede querer decir más denuncia, no más fraude. %s</li>'
        '<li><b>La razón entre las dos:</b> %s carpetas por cada 100 fraudes que estima la encuesta. %s <span class="pa-chico">Operación: %s. No se restan una de la otra: '
        'la encuesta cuenta a personas adultas en sus hogares y las carpetas incluyen a empresas.</span></li></ul></div>'
        % (v('tasa'), _n(ENVIPE_FRAUDE_24), v('perdida'), v('oculta'), _chip('oficial'), v('carpetas'), _n(k['n0']), _chip('oficial'),
           v('carpetas100').lower(), _chip('derivado'), html.escape(op100))
        + '<div class="pd-tiempo"><p><b>Otros planos del fraude, cada uno en su página</b></p>'
        '<p class="pa-chico">La encuesta de arriba mide el fraude contra personas, en sus hogares. Esto otro se mide aparte y no se suma:</p><ul class="pa-lista">'
        '<li><b>A las empresas</b> (INEGI, ENVE): %s</li>'
        '<li><b>Reclamaciones contra bancos y financieras</b> (CONDUSEF): son quejas contra una institución, no denuncias. %s</li>'
        '<li><b>Facturas de empresas fantasma</b> (lista 69-B del SAT): %s</li>'
        '<li><b>Con dinero público</b> (ASF): %s Un monto por aclarar no es un daño probado.</li>'
        '<li><b>Por estado y por municipio:</b> %s</li></ul></div>'
        % (_liga(pag('empresas'), 'el fraude contra las empresas'), _liga(pag('reclamaciones'), 'lo que llega a la CONDUSEF'),
           _liga(pag('facturas'), 'cuántas hay en la lista') + ' y ' + _liga('herramienta-inspector-efos.html', 'busca un RFC'),
           _liga('expedientes.html', 'los casos por aclarar ante la Auditoría Superior') + '.',
           _liga('planisferio.html?d=penal', 'la dimensión penal del Planisferio') + '.')
        + '<div class="pd-tiempo"><p><b>Qué dice la ley</b></p>'
        '<p>«%s» (%s, artículo %s; texto vigente, última reforma DOF %s). %s %s</p>'
        '<p class="pa-chico">Es el tipo penal federal. Cada estado tiene además su propio código penal, que la plataforma no tiene integrado. '
        'La pena sube con el valor de lo defraudado; aquí no la pasamos a pesos. Una denuncia no es una condena.</p></div>'
        % (html.escape(ley['cita']), ley['ley'], ley['articulo'], ley['reforma'], _chip('oficial'), _liga(ley['url'], 'Ver el Código en la Cámara de Diputados'))
        + '<div class="pd-tiempo"><p><b>Qué hacer si te pasó</b></p><ol class="pa-lista">'
        '<li><b>Denuncia ante el Ministerio Público:</b> la fiscalía de tu estado. Sin denuncia no hay carpeta, y sin carpeta el fraude no llega a ninguna estadística.</li>'
        '<li><b>Si fue con un banco u otra institución financiera:</b> además, la reclamación ante la %s. %s</li>'
        '<li><b>El 088 de la Guardia Nacional:</b> «%s» (%s).</li>'
        '<li><b>Antes de volver a pagarle a alguien:</b> %s (leerla es gratis) o, para la revisión completa de una empresa, %s.</li></ol>'
        '<p class="pa-chico">Esto es orientación con documentos públicos, no asesoría legal.</p></div>'
        % (_liga(CONDUSEF_URL, 'CONDUSEF'),
           'Las ligas de su registro de financieras (SIPRES) y de su Portal de Fraudes Financieros siguen %s: su portal no nos respondió.' % _chip('pendiente', 'fraude-rutas-condusef'),
           html.escape(GN_CITA), _liga(GN_088[1], GN_088[0]),
           _liga('herramienta-inspector-efos.html', 'busca su RFC en la lista 69-B'), _liga(portal, 'ábrela en el Modo Inspector'))
        + '<div class="pd-tiempo"><p><b>Lo que todavía no se sabe</b></p><ul class="pa-lista">%s</ul>'
        '<p class="pa-chico">Lo que no tiene documento, no lo afirmamos ni lo negamos.</p></div>'
        % ''.join('<li>%s %s<br><span class="pa-chico">%s</span></li>' % (html.escape(p['que']), _chip('pendiente', p['id']), html.escape(p['responsable'])) for p in pendientes())
    )
    f = lambda c, que=None, **kw: dict({'que': que or C[c][1], 'e': C[c][4], 'fu': {'tx': C[c][7][0], 'url': C[c][7][1]}}, **kw)
    fu = [f('tasa'), f('perdida'), f('oculta'), f('carpetas'), f('carpetas100', op=op100),
          {'que': 'La definición del fraude (art. %s)' % ley['articulo'], 'e': 'oficial', 'fu': {'tx': '%s, texto vigente (última reforma DOF %s)' % (ley['ley'], ley['reforma']), 'url': ley['url']}},
          {'que': 'El 088 de atención ciudadana', 'e': 'oficial', 'fu': {'tx': GN_088[0], 'url': GN_088[1]}}]
    fu += [{'que': p['que'], 'e': 'pendiente', 'p': p['id'], 'fu': {'tx': p['enlace_txt'], 'url': p['enlace']}} for p in pendientes()]
    c = lambda cl, etq, **kw: dict({'v': v(cl), 'etq': etq, 'e': C[cl][4]}, **kw)
    ci = [c('tasa', 'fraudes por cada 100 mil habitantes en 2025 (ENVIPE; en 2024 fueron %s)' % _n(ENVIPE_FRAUDE_24)),
          c('perdida', 'perdió en promedio cada víctima de fraude en 2025 (ENVIPE)'),
          c('oculta', 'de los delitos de 2025 no se denunció o no se investigó (ENVIPE, cifra oculta)'),
          c('carpetas', 'carpetas de investigación por fraude en 2025 (SESNSP): %s por cada 100 fraudes estimados' % v('carpetas100').lower()),
          c('carpetas100', 'carpetas por cada 100 fraudes que estima la encuesta del INEGI en 2025', op=op100)]
    # Ronda 97: el tipo de fraude más frecuente, con los dos que separa la encuesta del INEGI (cuadro 1.20 del tabulado).
    import dimension_penal as dpe
    tab = dpe.tabulado()
    tipos = sorted([('fraude bancario', k['env_b']), ('fraude al consumidor', k['env_c'])], key=lambda x: -x[1])
    hf = (
        '<p><b>De los dos tipos de fraude que mide la encuesta del INEGI, el más frecuente en 2025 fue el %s: %s delitos estimados, frente a %s del %s.</b> %s '
        'Sumados, hacen del fraude el delito más frecuente contra las personas: <b>%s</b> por cada 100 mil habitantes.</p>'
        '<div class="pd-tiempo"><p><b>Lo que revisamos</b></p><ul class="pa-lista">'
        '<li><b>La encuesta a los hogares (INEGI, ENVIPE):</b> es lo que la gente dice haber sufrido, lo haya denunciado o no. Solo separa esos dos tipos. %s</li>'
        '<li><b>Las carpetas de investigación (SESNSP):</b> en 2025 fueron <b>%s</b> por fraude, sin separar el tipo. Una carpeta es una investigación, no una víctima ni una condena, '
        'y no se resta de la encuesta.</li></ul></div>'
        '<div class="pd-tiempo"><p><b>Lo que la base no cubre</b></p><p>Un orden por modalidad (llamadas, compras en línea, suplantación, inversiones falsas) no está en los documentos que la plataforma tiene cotejados: '
        'las listas que circulan en redes y en notas no entran sin su documento. De las reclamaciones contra bancos y financieras, el total de 2025 sigue %s.</p></div>'
        '<div class="pd-tiempo"><p><b>Qué sigue</b></p><p>%s trae cada cifra con su documento y qué hacer si te pasó; %s lo enseña estado por estado. '
        'Antes de pagarle a alguien, %s.</p><p class="pa-chico">Esto es orientación con documentos públicos, no asesoría legal.</p></div>'
        % (tipos[0][0], _n(tipos[0][1]), _n(tipos[1][1]), tipos[1][0], _chip('oficial'), v('tasa'),
           _liga(tab['url'], 'Ver el tabulado del INEGI'), v('carpetas'), _chip('pendiente', 'fraude-condusef'),
           _liga(ARCHIVO, 'El fraude en números'), _liga('planisferio.html?d=penal', 'la dimensión penal del Planisferio'),
           _liga('herramienta-inspector-efos.html', 'busca su RFC en la lista 69-B')))
    tabf = {'tx': 'INEGI, ENVIPE 2026, tabulados básicos, cuadro 1.20: total de delitos ocurridos por tipo de delito, 2025', 'url': tab['url']}
    frecuente = {
        'tit': 'El fraude más frecuente en México, según la encuesta del INEGI', 'h': hf, 'ir': [ARCHIVO, TITULO],
        'fu': [{'que': 'Delitos de %s estimados en 2025' % t0[0], 'e': 'oficial', 'fu': tabf} for t0 in tipos] + [f('tasa'), f('carpetas')]
              + [{'que': p['que'], 'e': 'pendiente', 'p': p['id'], 'fu': {'tx': p['enlace_txt'], 'url': p['enlace']}} for p in pendientes() if p['id'] == 'fraude-condusef'],
        'ci': [{'v': _n(tipos[0][1]), 'etq': 'delitos de %s estimados en 2025 (ENVIPE): el tipo más frecuente' % tipos[0][0], 'e': 'oficial'},
               {'v': _n(tipos[1][1]), 'etq': 'delitos de %s estimados en 2025 (ENVIPE)' % tipos[1][0], 'e': 'oficial'},
               c('tasa', 'fraudes por cada 100 mil habitantes en 2025 (ENVIPE)'), c('carpetas', 'carpetas de investigación por fraude en 2025 (SESNSP), sin separar el tipo')],
        'sug': ['¿Qué hago si me estafaron?', 'Mapa del fraude por estado', '¿Cuántas reclamaciones por fraude recibe la CONDUSEF?'],
        'corto': 'En 2025 hubo más delitos de %s que de %s, según la encuesta del INEGI; un orden por modalidad no está en documentos cotejados.'
                 % (tipos[0][0], tipos[1][0])}
    return {
        'rx': CHAT_RX, 'no': CHAT_NO, 'rxf': CHAT_RXF, 'nof': CHAT_NOF, 'pag': ARCHIVO,
        't': {'frecuente': frecuente, 'panorama': {
            'tit': CHAT_TIT, 'h': h, 'fu': fu, 'ci': ci, 'ir': [ARCHIVO, TITULO],
            'sug': ['¿Cuánto le cuesta un fraude a una empresa?', '¿Cuántas reclamaciones por fraude recibe la CONDUSEF?', 'Mapa del fraude por estado'],
            'corto': ('De cada 100 fraudes que estima el INEGI, %s llegan a una carpeta de investigación: denunciar cuenta, y revisar antes de pagar, más.'
                      % v('carpetas100').lower())}},
        # El cierre del modo Ciudadano en cualquier respuesta de fraude: prevención y revisión, no la calculadora de impuestos.
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>Antes de pagarle a alguien, %s; si es una financiera, pregunta por ella a la %s; '
                 'y si quieres la revisión completa de una empresa, %s. Leer la lista es gratis; la revisión en el Modo Inspector dice lo que gasta antes de empezar.</p>'
                 % (_liga('herramienta-inspector-efos.html', 'busca su RFC en la lista 69-B'), _liga(CONDUSEF_URL, 'CONDUSEF'), _liga(portal, 'ábrela en el Modo Inspector'))),
    }


# Preguntas que SÍ son la general y preguntas que NO (tienen su ficha): las prueba --prueba, y las mismas van en el banco del Auditor.
CHAT_SI = ['que me puedes decir del fraude en mexico', 'el fraude en mexico', 'fraude', 'cifras de fraude', 'que es el fraude', 'hablame de las estafas',
           'que hago si me estafaron', 'fui victima de un fraude', 'como denuncio un fraude', 'estadisticas de fraude en el pais']
CHAT_FREC = ['cual es el fraude mas visto en mexico', 'cual es el fraude mas comun', 'que tipos de fraude hay', 'los fraudes mas frecuentes en mexico', 'el fraude mas comun en el pais']
CHAT_NULOS = ['cuanto pierde una victima de fraude', 'cuanto le cuesta un fraude a una empresa', 'mapa del fraude por estado', 'cuantas denuncias por fraude hubo en 2025',
              'de cada 100 fraudes cuantos llegan a una carpeta de investigacion', 'cuantas reclamaciones por fraude recibe la condusef', 'que es el triangulo del fraude',
              'que servicios tienen para prevenir fraude y lavado de dinero', 'cuantos fraudes hubo en guadalajara', 'municipios con mas fraude en jalisco',
              'es cierto que la modalidad 40 tenia un fraude de gestores', 'fraude electoral', 'fraude fiscal']


def prueba():
    """Ronda 57: ningún número de la respuesta del chat salió de fuera de la base, y la expresión separa la pregunta general."""
    import re
    d = chat()
    t = d['t']['panorama']
    tf = d['t']['frecuente']
    base = ' '.join('%s %s %s' % (x[2], x[3], x[5]) for x in cifras()) + ' ' + ' '.join(json.dumps(cpf(), ensure_ascii=False).split()) + ' ' + GN_CITA + ' ' + GN_088[0]
    base += ' ' + ' '.join(p['que'] + ' ' + p['responsable'] for p in pendientes())
    nums = lambda s: set(re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>|data-pend="[^"]*"', '', s)))
    ok = nums(base) | {'100'}
    base += ' %d %d %s' % (_sesnsp()['env_b'], _sesnsp()['env_c'], __import__('dimension_penal').tabulado()['titulo'])
    base += ' ' + _n(_sesnsp()['env_b']) + ' ' + _n(_sesnsp()['env_c'])
    ok = nums(base) | {'100'}
    visto = t['h'] + ' ' + t['corto'] + ' ' + d['toca'] + ' ' + ' '.join(c['v'] + ' ' + c['etq'] for c in t['ci'] + tf['ci']) + ' ' + tf['h'] + ' ' + tf['corto']
    fuera = sorted(nums(visto) - ok)
    if fuera:
        raise SystemExit('fraude.py --prueba: números de la respuesta del chat que no salieron de la base: %s' % ', '.join(fuera))
    if len(t['ci']) < 4 or [c['e'] for c in t['ci'][:4]] != ['oficial'] * 4:
        raise SystemExit('fraude.py --prueba: los cuatro mosaicos deben ser las cuatro cifras oficiales')
    rx, no = re.compile(d['rx']), re.compile(d['no'])
    es = lambda q: bool(rx.search(q)) and not no.search(q)
    mal = [q for q in CHAT_SI if not es(q)] + ['(no) ' + q for q in CHAT_NULOS if es(q)]
    rxf, nof = re.compile(d['rxf']), re.compile(d['nof'])
    esf = lambda q: bool(rxf.search(q)) and not nof.search(q)
    mal += ['(frecuente) ' + q for q in CHAT_FREC if not esf(q)] + ['(no frecuente) ' + q for q in CHAT_SI + CHAT_NULOS if esf(q)]
    if len(tf['ci']) < 4 or [c['e'] for c in tf['ci'][:4]] != ['oficial'] * 4 or 'pd-tiempo' not in tf['h'] or 'data-pend="fraude-condusef"' not in tf['h']:
        raise SystemExit('fraude.py --prueba: el fraude más frecuente va con sus cuatro cifras oficiales, sus tiempos y su pendiente')
    if mal:
        raise SystemExit('fraude.py --prueba: la expresión de la pregunta general falla en: %s' % '; '.join(mal))
    for u in re.findall(r'href="([^"#?]+\.html)', visto):
        if not os.path.exists(os.path.join(RAIZ, u)):
            raise SystemExit('fraude.py --prueba: la respuesta liga a una página que no existe: %s' % u)
    if '<li></li>' in t['h'] or re.search(r'<li>\s*</li>', t['h']):
        raise SystemExit('fraude.py --prueba: la respuesta trae una viñeta vacía')
    print('fraude: la respuesta del chat usa solo cifras de la base (%d números), %d preguntas generales y %d que no lo son' % (len(nums(visto)), len(CHAT_SI), len(CHAT_NULOS)))


if __name__ == '__main__':
    import sys
    if '--prueba' in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        prueba()
