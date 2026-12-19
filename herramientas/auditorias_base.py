#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 62B (03-12-2026): las Auditorías en imágenes que se arman con la base ya verificada.

Tres investigaciones no tienen bloque propio en window.AUDIT_DB: su lectura breve, sus cuentas y su expediente salen, cada
vez que se genera el sitio, de los módulos que ya cotejan esas cifras:

  antilavado-inmobiliario   antilavado.py  (docs/pld-2027/ y la UMA de docs/fiscal-2027/)
  fraude-mexico             fraude.py      (ENVIPE, SESNSP, el art. 386 del CPF anclado y las rutas de denuncia)
  contratos-69b             cruce_contratos.py y monetizacion.contadores() (catálogo de contratos y lista 69-B del SAT)
  imss-viabilidad-2035      notas_diciembre.imss_cifras() (Ronda 90: el Comunicado y el Informe del IMSS, con sus citas)
  riesgo-penal-compliance   penal_riesgo.py (docs/penal/, cada pena con su cita) y la lista 69-B de cruce_contratos (Ronda 99D)
  congreso-remuneraciones   notas_diciembre._dip_base() (el Manual, el anexo del Presupuesto y la Constitución, con sus citas)
  poder-judicial-cuentas    asistente_judicial.py y gestion_judicial.py (el Presupuesto, el informe de fideicomisos y el censo del INEGI)
  semaforo-deuda-estados    sistema_alertas.py (los Acuerdos de la SHCP con su huella) y los estados y municipios medidos
  impuesto-predial-mexico   cc_predial.MUNICIPIOS y ESPERA (cada ley con su huella) y el cotejo de la ley catastral
  obras-alerta-ambiental    am_basura.OBRAS_MAPA, gestion_ambiental.py (PROFEPA) y el presupuesto del ramo ambiental
  elecciones-2027-dinero    asistente_legislativo.py (la Constitución y la LGIPE) y el Presupuesto del INE (Ronda 99E)
  programas-sociales-2027   la pestaña Números y la dimensión social (los programas del Presupuesto y la pobreza del INEGI)
  nomina-aguinaldo-isr      la base fiscal, la Calculadora Cívica (cc_ticket.py) y la LFT de cc_laboral.py
  agua-sequia-estados       recursos_naturales.acuiferos() (el Acuerdo de la CONAGUA) y el presupuesto del ramo ambiental
  pemex-cfe-erario          la pestaña Números, las megaobras y las refinerías de recursos_naturales.py
  multas-recargos-fiscales-2027  fiscal_temas.py: los cuatro cotejos de «Verificado» y la base fiscal, con sus citas
  fraudes-financieros-condusef   fraude.py: los dos tipos de la ENVIPE y los comunicados de la CONDUSEF (Ronda 99G)
  seguridad-guardia-nacional     los ramos de la Defensa, la Marina y Seguridad en la pestaña Números y su ficha de ente, la ENVIPE y la ASF
  universidades-becas-asf        el ramo de la SEP, las dos becas de la Cuenta Pública y la columna de los convenios con universidades
  compras-municipales-ramo33     los dos fondos municipales del Presupuesto, el catálogo de contratos por nivel y la ASF
  aire-emisiones-transicion      las cuentas económicas y ecológicas del INEGI y los ramos de ambiente y de energía
  nepotismo-conflictos-interes   nepotismo.py (las tres leyes y la calculadora), el Directorio de sancionados y el informe semestral de la ASF
  empleo-formal-costo-patronal   cc_patronal.py (las cuotas de la base) y empleo_formal.py (los boletines del IMSS y el acuerdo del IEPS, con sus citas)

Ninguna cifra, fecha ni artículo se escribe aquí: se piden a su módulo, y todo texto que llega de la base pasa por b(),
que anota sus números. `--prueba` (corre en revision.py) detiene la revisión si en una entrada aparece un número que no
salió de la base. Como la base se pone al día sola (la lista 69-B y el catálogo, cada semana), estas páginas cambian con
ella: por eso no se guarda una copia en audit-database.js. La página recibe su entrada en `#auBase` (JSON, como los
simuladores) y la pinta auditoria-imagen.js (desdeBase()).

    python3 herramientas/auditorias_base.py --prueba
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IDS = ('antilavado-inmobiliario', 'fraude-mexico', 'contratos-69b', 'reforma-fiscal-2027', 'publicidad-oficial', 'crisis-ambiental',
       'imss-bienestar-proveedores', 'salario-recaudacion', 'imss-viabilidad-2035',
       'riesgo-penal-compliance', 'congreso-remuneraciones', 'poder-judicial-cuentas', 'semaforo-deuda-estados', 'impuesto-predial-mexico',
       'obras-alerta-ambiental',
       'elecciones-2027-dinero', 'programas-sociales-2027', 'nomina-aguinaldo-isr', 'agua-sequia-estados', 'pemex-cfe-erario', 'multas-recargos-fiscales-2027',
       'fraudes-financieros-condusef', 'seguridad-guardia-nacional', 'universidades-becas-asf', 'compras-municipales-ramo33', 'aire-emisiones-transicion',
       'nepotismo-conflictos-interes', 'empleo-formal-costo-patronal')
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
FIJOS = {'69'}   # «lista 69-B» es el nombre de la lista, no una cifra
_OK = set()
_M = {}


def _tok(s):
    return {t.rstrip(',') for t in NUM.findall(str(s))}


def b(s):
    """Un texto que llega de la base: se anotan sus números, lo único numérico que una entrada puede decir."""
    _OK.update(_tok(s))
    return s


def n(v):
    """Un número de la base, con separador de miles."""
    return b(format(v, ','))


def _fu(pares):
    """Fuentes sin repetir, en su orden: [(documento, liga)] → [{doc, url}]."""
    out, vistos = [], set()
    for doc, url in pares:
        if url and url not in vistos:
            vistos.add(url)
            out.append({'doc': b(doc), 'url': url})
    return out


def _pend(pid):
    import pendientes
    if 'P' not in _M:
        _M['P'] = {p['id']: p for p in pendientes.recolectar()}
    if pid not in _M['P']:
        raise SystemExit('auditorias_base.py: el pendiente %s ya no está en el Registro' % pid)
    return _M['P'][pid]


def _falta(ids):
    return ' '.join('%s: %s.' % (b(_pend(i)['que']).rstrip('.'), b(_pend(i)['responsable']).rstrip('.')) for i in ids)


# ---------------------------------------------------------------- 1. La ley antilavado en inmuebles
def _antilavado():
    import antilavado as al
    import servicios_planes as sp
    F = al._base()['F']
    cal = al._base()['doc']['calendario']
    V, P, A = (lambda i: b(al.V(i))), (lambda i: b(al.P(i))), (lambda i: b(al.A(i)))
    uma = b(al.UMA())

    def fecha(d):
        v = d['valor']
        return b(al.F(d['id'])) if 'fecha' in v else 'Del %s al %s' % (b(al.F(d['id'], 'desde')), b(al.F(d['id'], 'hasta')))

    def umbral(i, tit, ico):
        d = al.D(i)
        return {'ico': ico, 'tit': tit, 'txt': P(i),
                'etq': '%s %s veces el valor diario de la UMA, %s (%s × %s) · %s' % (d.get('criterio', 'desde'), V(i), d.get('periodo', 'por acto u operación'), V(i), uma, A(i)),
                'est': 'derivado'}

    def rango(i):
        return 'de %s a %s veces el valor diario de la UMA: de %s a %s' % (b(al.N(i, 'veces_min')), b(al.N(i, 'veces_max')), b(al.PX(i, 'veces_min')), b(al.PX(i, 'veces_max')))

    remite = 'la sanción prevista para el caso de omisión en el artículo 54, fracción II'
    if remite not in al.cita('inf-aviso-tarde'):
        raise SystemExit('auditorias_base.py: la cita del Aviso tardío ya no dice a qué fracción remite: vuelve a cotejarla')
    b(remite)
    dias = b(al.N('inf-aviso-tarde', 'dias'))
    art_inf = b(re.sub(r', fracción.*$', '', al.A('inf-aviso-tarde')))   # el artículo de las infracciones, de la cita de una de ellas
    m3 = al.D('multa-iii')['valor']
    reglas = F[al.D('vigor')['citas'][0]['fuente']]
    ult = max(cal, key=lambda d: d['valor'].get('hasta') or d['valor'].get('fecha'))
    serie = [('renta-identificacion', 'Renta: identificar al cliente'), ('renta-aviso', 'Renta: presentar Aviso'),
             ('inmueble-aviso', 'Compraventa: presentar Aviso'), ('desarrollo-aviso', 'Desarrollo inmobiliario: presentar Aviso'),
             ('efectivo-inmuebles', 'Inmuebles: efectivo prohibido')]
    multas = ('multa-i', 'multa-ii', 'multa-iii')
    pend = [al.PRE + d['id'] for d in al._base()['doc']['pendientes']]
    nota = 'noticias-al-momento-%s.html' % al.ID_NOTA
    return {
        'que': ('La ley antilavado (%s) trata como Actividad Vulnerable a quien renta, construye, desarrolla o intermedia inmuebles desde ciertos montos, '
                'que la ley fija en veces el valor diario de la UMA (%s). Quien renta identifica a su cliente cuando la renta mensual es %s %s veces (%s) y '
                'presenta Aviso cuando es %s %s veces (%s): la medida es mensual, una renta no se multiplica por doce. En la compraventa, el Aviso va desde '
                '%s veces (%s), y desde ese mismo valor está prohibido pagar o aceptar efectivo. El %s (%s) entra en vigor el %s y reparte sus obligaciones '
                'nuevas hasta el %s. Las multas van %s; %s; y %s. Ojo con el Aviso tardío: pasados %s días, la ley remite al pie de la letra a «%s», aunque la '
                'fracción que el propio artículo asigna a omitir un Aviso es la III. Van las dos lecturas, tal como están escritas, sin elegir. Una multa se '
                'dice como el rango de la ley, nunca como pronóstico: la fija la autoridad. Esto no es asesoría.'
                % (b(F['LFPIORPI']['corto']), uma, al.D('renta-identificacion')['criterio'], V('renta-identificacion'), P('renta-identificacion'),
                   al.D('renta-aviso')['criterio'], V('renta-aviso'), P('renta-aviso'), V('inmueble-aviso'), P('inmueble-aviso'),
                   b(reglas['corto']), b(reglas['publicacion']), b(al.F('vigor')), b(al.F(ult['id'], 'hasta' if 'hasta' in ult['valor'] else 'fecha')),
                   rango('multa-i'), rango('multa-ii'), rango('multa-iii'), dias, remite)),
        'quien': ('Cumple quien renta, construye, desarrolla o intermedia inmuebles. La Secretaría de Hacienda y Crédito Público emite las Reglas de carácter '
                  'general y es ante quien se presentan los Avisos; la Unidad de Inteligencia Financiera publicó los formatos de alta y de avisos. '
                  'El Congreso fija los umbrales en la ley y el INEGI publica el valor de la UMA.'),
        'falta': _falta(pend) + ' El equivalente en pesos cambia cuando el INEGI publique la UMA nueva: los umbrales en veces no se mueven.',
        'pendiente_id': pend[-1],
        'mapaTit': 'Los montos, paso a paso', 'mapaBtn': 'Ver montos',
        'rotulos': ('Qué dice la ley', 'Desde qué montos'),
        'cont': [
            umbral('renta-identificacion', 'Renta: identificas a tu cliente', '🔍'),
            umbral('renta-aviso', 'Renta: presentas Aviso', '📄'),
            umbral('inmueble-aviso', 'Compraventa: presentas Aviso', '🏛️'),
            umbral('efectivo-inmuebles', 'Efectivo prohibido en inmuebles', '💰'),
            {'ico': '📉', 'tit': 'Multa menor', 'txt': '%s a %s' % (b(al.PX('multa-i', 'veces_min')), b(al.PX('multa-i', 'veces_max'))),
             'etq': '%s a %s veces la UMA: el rango de la ley, que fija la autoridad · %s' % (b(al.N('multa-i', 'veces_min')), b(al.N('multa-i', 'veces_max')), A('multa-i')),
             'est': 'derivado'},
            {'ico': '📈', 'tit': 'Multa por omitir un Aviso', 'txt': '%s a %s' % (b(al.PX('multa-iii', 'veces_min')), b(al.PX('multa-iii', 'veces_max'))),
             'etq': '%s a %s veces la UMA, o del %s al %s por ciento del valor de la operación: la que resulte mayor · %s'
                    % (b(al.N('multa-iii', 'veces_min')), b(al.N('multa-iii', 'veces_max')), b(al.N('multa-iii', 'pct_min')), b(al.N('multa-iii', 'pct_max')), A('multa-iii')),
             'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Lo que falta cotejar', 'txt': 'Pendiente', 'etq': b(_pend(pend[-1])['que']), 'est': 'pendiente', 'pend': pend[-1]},
        ],
        'serieTit': 'Los umbrales del sector inmobiliario, en veces la UMA diaria',
        'serieTxt': ('Las veces son de la ley (oficial); los pesos son nuestra cuenta: veces × %s, el valor diario de la UMA (auditada). '
                     'Cuando entre la UMA nueva cambian los pesos, no las veces.' % uma),
        'serie': [{'k': k, 'v': al.D(i)['valor']['veces_uma_diaria'], 'tx': '%s veces · %s' % (V(i), P(i)),
                   'sub': '%s · %s' % (b(al.D(i)['concepto']), A(i)), 'est': b(al.D(i)['estado']), 'url': al.url(i)} for i, k in serie],
        'rastroTit': 'Los rangos de multa, tal como los escribe la ley',
        'rastroEst': 'derivado',
        'rastro': [{'k': b(al.D(i)['concepto']), 'v': al.D(i)['valor']['veces_max'],
                    'tx': '%s a %s' % (b(al.PX(i, 'veces_min')), b(al.PX(i, 'veces_max'))),
                    'sub': '%s a %s veces el valor diario de la UMA · %s · por las infracciones del %s, fracciones %s%s'
                           % (b(al.N(i, 'veces_min')), b(al.N(i, 'veces_max')), A(i), art_inf, b(', '.join(al.D(i)['fracciones_53'])),
                                                                        ' · o del %s al %s por ciento del valor de la operación, la que resulte mayor' % (b(al.N(i, 'pct_min')), b(al.N(i, 'pct_max'))) if 'pct_min' in al.D(i)['valor'] else ''),
                    'url': al.url(i), 'est': 'derivado'} for i in multas],
        'agendaTit': 'El calendario que fija el Diario Oficial',
        'agendaTxt': 'Cada fecha con su documento. Una fecha que no está en el DOF no se publica.',
        'agenda': [{'k': fecha(d), 'tx': b(d['concepto']), 'sub': A(d['id']), 'url': al.url(d['id']), 'est': b(d['estado'])}
                   for d in sorted(cal, key=lambda d: d['valor'].get('fecha') or d['valor'].get('desde'))],
        'fuentes': _fu([('%s (%s)' % (f['nombre'], f['publicacion']), f['url']) for f in F.values()] + [('INEGI, valor de la UMA', al.INEGI_UMA)]),
        'acciones': [
            {'txt': 'Simular mi caso: umbrales, organigrama y multas', 'href': al.SIMULADOR},
            {'txt': 'Abrir el simulador en el Modo Inspector (dice lo que gasta antes de empezar)', 'href': sp.portal_liga(al.SIMULADOR)},
            {'txt': 'Leer el cotejo de lo que circula sobre la renta y la ley antilavado', 'href': nota},
            {'txt': 'Revisar a mi contraparte en las listas del SAT, la OFAC y la ONU', 'href': al.PADRON},
        ],
        '_ruta': (al.SIMULADOR, 'Simula tu caso', 'El simulador y proyector de cumplimiento: tus umbrales, tu organigrama y el rango de cada multa', 'Abrir el simulador',
                  nota, 'El cotejo, afirmación por afirmación, de lo que circula sobre la renta', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- 2. El fraude: víctimas y carpetas
def _fraude():
    import fraude as fr
    import servicios_planes as sp
    C = {c[0]: c for c in fr.cifras()}
    k = fr._sesnsp()
    cpf = fr.cpf()
    ico = {'tasa': '📈', 'perdida': '💰', 'oculta': '🔍', 'carpetas': '🏛️', 'carpetas100': '➕'}
    claves = ('tasa', 'perdida', 'oculta', 'carpetas', 'carpetas100')
    pend = ['fraude-condusef', 'fraude-rutas-condusef']

    def paso(c):
        return {'ico': ico[c], 'tit': b(C[c][1]), 'txt': b(C[c][2]), 'etq': b(C[c][3]) + (('. Operación: ' + b(C[c][5])) if C[c][5] else ''), 'est': C[c][4]}

    def frase(c):
        return '%s %s.' % (b(C[c][2]), b(C[c][3]))

    return {
        'que': ('%s %s La encuesta y las carpetas son dos mediciones distintas. Una carpeta es una investigación: no es una víctima ni una condena, y más '
                'carpetas no quiere decir más fraude. El tipo penal federal es el artículo %s del %s: «%s» Cada estado tiene además su propio código penal, '
                'que no está integrado aquí. Para reportar, la Guardia Nacional da el %s. Esto no es asesoría legal.'
                % (' '.join(frase(c) for c in ('primero', 'tasa', 'perdida', 'oculta')), ' '.join(frase(c) for c in ('carpetas', 'carpetas100')),
                   b(cpf['articulo']), b(cpf['ley']), b(cpf['cita']), b(fr.GN_CITA))),
        'quien': ('El INEGI mide a las víctimas con su encuesta en hogares (ENVIPE). Las fiscalías de los estados abren las carpetas de investigación y el '
                  'Secretariado Ejecutivo del Sistema Nacional de Seguridad Pública (SESNSP) las publica. La Guardia Nacional recibe reportes y la CONDUSEF '
                  'atiende las reclamaciones contra instituciones financieras.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'Las cifras, paso a paso', 'mapaBtn': 'Ver cifras',
        'rotulos': ('Qué se sabe', 'Las cifras'),
        'cont': [paso(c) for c in claves] + [
            {'ico': '⏳', 'tit': 'Reclamaciones ante la CONDUSEF', 'txt': 'Sin documento', 'etq': b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]}],
        'serieTit': 'Las carpetas de investigación por fraude, año por año',
        'serieTxt': ('Carpetas que abrieron las fiscalías de los estados. Una carpeta es una investigación, no una víctima ni una condena; '
                     'que suban puede querer decir que se denuncia más, no que hay más fraude.'),
        'serie': [{'k': b(a), 'v': v, 'tx': '%s carpetas' % n(v), 'est': 'oficial', 'url': k['url']} for a, v in sorted(k['serie'].items())],
        'rastroTit': 'Dos mediciones que no se mezclan: la encuesta y las carpetas',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'Fraudes que estima la encuesta del INEGI', 'v': k['env'], 'tx': '%s fraudes estimados' % n(k['env']),
             'sub': 'Fraude bancario y al consumidor contra personas adultas, medido en los hogares · INEGI, ENVIPE, tabulados básicos', 'url': k['tab'], 'est': 'oficial'},
            {'k': 'Carpetas de investigación por fraude', 'v': k['n'], 'tx': '%s carpetas' % n(k['n']),
             'sub': 'Las que abrieron las fiscalías de los estados; incluyen a empresas · ' + b(k['tx']), 'url': k['url'], 'est': 'oficial'},
        ],
        'fuentes': _fu([C[c][7] for c in ('primero',) + claves] + [('%s, artículo %s (texto vigente)' % (cpf['ley'], cpf['articulo']), cpf['url']), fr.GN_088,
                                                                  ('CONDUSEF, portal del Gobierno de México', fr.CONDUSEF_URL)]),
        'acciones': [
            {'txt': 'Revisar un RFC o una contraparte antes de pagar, en el Modo Inspector', 'href': sp.portal_liga('herramienta-inspector-padron.html')},
            {'txt': 'Ver todas las cifras del fraude, con las de las empresas y la CONDUSEF', 'href': fr.ARCHIVO},
            {'txt': 'Buscar una empresa en la lista 69-B del SAT', 'href': 'herramienta-inspector-efos.html'},
            {'txt': 'Ver el fraude estado por estado en el Planisferio', 'href': 'planisferio.html?d=penal'},
        ],
        '_ruta': (fr.ARCHIVO, 'Explora los números', 'El fraude en números: las personas, las empresas, las facturas y las reclamaciones, cada cifra con su documento', 'Ver las cifras',
                  sp.portal_liga('herramienta-inspector-padron.html'), 'Revisa a tu contraparte antes de pagar: las listas del SAT, los sancionados, la OFAC y la ONU', 'Abrir el Inspector'),
    }


# ---------------------------------------------------------------- 3. Contratos públicos × lista 69-B
def _contratos():
    import cruce_contratos as cc
    import monetizacion
    import servicios_planes as sp
    D = cc.datos()
    K = {c[0]: c for c in monetizacion.contadores()}
    sat, cmx = D['sat'], D['cmx']
    cs, sen, ants = D['contratos'], D['senales'], D['ants']
    emp = len({c['rfc'] for c in cs})
    emp_sen = len({c['rfc'] for c in sen})
    por = {t: sum(1 for c in sen if c['tipo'] == t) for t in cc.TIPOS_SENAL}
    firma = sum(1 for c in sen if c['campo'] == 'firma')
    desde, hasta = b(str(D['desde'])), b(str(D['hasta']))
    pend = [cc.P_PRES, cc.P_EMPRESA, cc.P_CNET, cc.P_FIRMA]
    fu_sat = ('%s, corte del %s' % (sat['fuente'], sat['corte']), sat['url'])
    fu_cmx = (cmx['fuente'], cmx['url'])
    tipos = '; '.join('%s en «%s»' % (n(por[t]), cc.TIPOS_SENAL[t][1].lower()) for t in cc.TIPOS_SENAL if por[t])
    return {
        'que': ('El catálogo de la plataforma guarda %s %s, y la lista 69-B del SAT (corte del %s) tiene %s contribuyentes. Al cruzarlos por RFC, %s empresas de la '
                'lista aparecen con %s contratos. La plataforma compara entonces dos fechas: la del contrato y la de publicación de la empresa en la lista. '
                '%s contratos, de %s empresas, quedan como señal para revisar: %s. Los otros %s son antecedentes: contratos anteriores a la publicación, o de '
                'empresas que desvirtuaron la presunción o ganaron una sentencia, que nunca son señal. Lo que declaró la autoridad (la situación en la lista y el '
                'contrato) es oficial; la señal es una comparación nuestra de fechas, no una irregularidad ni una acusación. Tener contratos no es una '
                'irregularidad, y las personas físicas no se publican.'
                % (n(K['contratos'][1]), b(K['contratos'][2]), b(sat['corte']), n(sat['total']), n(emp), n(len(cs)), n(len(sen)), n(emp_sen), tipos, n(len(ants)))),
        'quien': ('El SAT publica la lista del artículo 69-B del Código Fiscal de la Federación, con la situación de cada contribuyente. Las instituciones '
                  'públicas reportan sus contratos en CompraNet y ComprasMX, que publica la Secretaría Anticorrupción y Buen Gobierno. La Auditoría Superior de '
                  'la Federación revisa el gasto federal. La comparación de fechas es de Auditavisión.'),
        'falta': _falta(pend) + ' ' + b(cmx['nota']),
        'pendiente_id': pend[0],
        'mapaTit': 'El cruce, paso a paso', 'mapaBtn': 'Ver el cruce',
        'rotulos': ('Qué encontró el cruce', 'Cuántos contratos'),
        'cont': [
            {'ico': '📄', 'tit': 'Contratos en el catálogo', 'v': K['contratos'][1], 'f': 'entero', 'txt': n(K['contratos'][1]),
             'etq': '%s · %s' % (b(K['contratos'][2]), b(K['contratos'][3])), 'est': 'derivado'},
            {'ico': '🏛️', 'tit': 'Proveedores que puedes revisar', 'v': K['proveedores'][1], 'f': 'entero', 'txt': n(K['proveedores'][1]),
             'etq': b(K['proveedores'][3]), 'est': 'derivado'},
            {'ico': '🔍', 'tit': 'Contribuyentes en la lista 69-B', 'v': sat['total'], 'f': 'entero', 'txt': n(sat['total']),
             'etq': 'renglones del listado del SAT, corte del %s' % b(sat['corte']), 'est': 'derivado'},
            {'ico': '➕', 'tit': 'Contratos de empresas de la lista', 'v': len(cs), 'f': 'entero', 'txt': n(len(cs)),
             'etq': 'de %s empresas, de %s a %s. Operación: cruce por RFC del catálogo con la lista' % (n(emp), desde, hasta), 'est': 'derivado'},
            {'ico': '🔎', 'tit': 'Señales para revisar', 'v': len(sen), 'f': 'entero', 'txt': n(len(sen)),
             'etq': 'contratos hechos con la empresa ya publicada en la lista; %s con fecha de firma y %s con la de publicación del contrato. No son irregularidades'
                    % (n(firma), n(len(sen) - firma)), 'est': 'derivado'},
            {'ico': '📉', 'tit': 'Antecedentes, que no son señal', 'v': len(ants), 'f': 'entero', 'txt': n(len(ants)),
             'etq': 'contratos anteriores a la publicación, o de empresas que salieron de la lista', 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Lo que falta', 'txt': 'Pendiente', 'etq': b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'Los contratos de empresas de la lista 69-B, año por año',
        'serieTxt': ('Contratos del catálogo cuyo proveedor está en la lista del SAT, por el año de su expediente, y cuántos de ellos son señal para revisar. '
                     'Pocos contratos en un año no quiere decir que se compró poco: los renglones sin RFC no entran al cruce.'),
        'serie': [{'k': b(str(x['a'])), 'v': x['c'], 'tx': '%s contratos · %s con señal' % (n(x['c']), n(x['senal'])),
                   'sub': '%s empresas · %s' % (n(x['empresas']), x['fuente'] or ''), 'est': 'derivado'} for x in D['anios'] if x['c']],
        'rastroTit': 'La lista 69-B del SAT, por situación',
        'rastroEst': 'derivado',
        'rastro': [{'k': s, 'v': v, 'tx': '%s contribuyentes' % n(v), 'url': sat['url'], 'est': 'derivado',
                    'sub': {'Definitivo': 'El SAT resolvió que sus operaciones son inexistentes', 'Presunto': 'En revisión: la presunción puede desvirtuarse',
                            'Desvirtuado': 'Probó sus operaciones: nunca es señal', 'Sentencia Favorable': 'Un tribunal le dio la razón: nunca es señal'}.get(s, '')}
                   for s, v in sorted(sat['porSituacion'].items(), key=lambda x: (-x[1], x[0]))],
        'fuentes': _fu([fu_cmx, fu_sat, (D['asf']['doc'], D['asf']['url']), ('Código Fiscal de la Federación, artículo 69-B', cc.CFF)]),
        'acciones': [
            {'txt': 'Abrir el cruce completo: cada señal con su contrato y su fecha', 'href': cc.PAGINA},
            {'txt': 'Buscar una empresa en el catálogo histórico de contratistas', 'href': 'contratos-publicos.html'},
            {'txt': 'Revisarla en el Modo Inspector (dice lo que gasta antes de empezar)', 'href': sp.portal_liga('contratos-publicos.html')},
            {'txt': 'Buscar un RFC en la lista 69-B del SAT', 'href': 'herramienta-inspector-efos.html'},
        ],
        '_ruta': ('contratos-publicos.html', 'Explora los contratos', 'El catálogo histórico de contratistas: cada proveedor con sus contratos, por año y por nivel de gobierno', 'Abrir el catálogo',
                  cc.PAGINA, 'El cruce de contratos con la lista 69-B y la ASF: cada señal con su contrato y su fecha', 'Abrir el cruce'),
    }


# ---------------------------------------------------------------- 4. La reforma fiscal y la Ley de Ingresos que viene (Ronda 67)
def _plano(h):
    import html
    return b(html.unescape(re.sub(r'<[^>]+>', '', h)).strip())


def _mdp(v):
    """Millones de pesos de la base, como los dice el chat."""
    import troncales
    return b(troncales._m(v))


def _reforma():
    import fiscal_temas as ft
    import presupuesto_modulos as pm
    import servicios_planes as sp
    T = ft.temas()
    L = pm.lif27()
    A = L['articulo_1']
    ley = b(L['documento'])
    url_lif = L['fuentes']['dof_nota']['url']
    pend = ['fiscal-rmf-2027', 'fiscal-isr-tarifas-2027', 'fiscal-uma-2027', 'fiscal-salario-minimo-2027']

    def paso(ico, tit, tema, i):
        c = T[tema]['ci'][i]
        return {'ico': ico, 'tit': tit, 'txt': b(c['v']), 'etq': b(c['etq']), 'est': c['e']}

    def barra(k, i):
        c = ft.D(i)['citas'][0]
        return {'k': k, 'v': ft._v(i), 'tx': b(ft.P(i)), 'sub': b(ft.A(i)), 'url': ft._url(c['fuente']), 'est': ft.estado(i)}

    ids = ['resico-pf-tope-2026', 'resico-pf-tope-2027', 'resico-pm-tope-2026', 'resico-pm-tope-2027', 'iva-opcional-resico-7',
           'iva-opcional-resico-sin-acreditamiento', 'iva-opcional-resico-aviso']
    fuentes = [(ley + ', Diario Oficial de la Federación', url_lif)]
    for i in ids:
        fuentes += [(f['fu']['tx'], f['fu']['url']) for f in ft.fu(i)]
    return {
        'que': ('La %s se publicó en el Diario Oficial el %s y %s. Prevé ingresos por %s: %s sin deuda y %s de financiamiento. Con el paquete cambian reglas '
                'de impuestos. El tope del RESICO de personas físicas pasa de %s a %s al año, y el de personas morales, de %s a %s. Quien tributa en el RESICO '
                'puede optar por pagar el IVA con una tasa de %s sobre lo que cobró, como pago definitivo, a cambio de no acreditar el IVA que le trasladaron; '
                'la tasa general sigue en %s. La retención sobre intereses pasa de %s a %s. Hasta que termine el año valen las cifras vigentes. %s %s'
                % (ley, b(ft.fecha(L['fecha_publicacion_dof'])), b(ft.RIGE), _mdp(A['total_lif_mdp']), _mdp(A['ingresos_presupuestarios_mdp']),
                   _mdp(A['ingresos_derivados_financiamientos_mdp']), b(ft.P('resico-pf-tope-2026')), b(ft.P('resico-pf-tope-2027')),
                   b(ft.P('resico-pm-tope-2026')), b(ft.P('resico-pm-tope-2027')), b(ft.T('iva-opcional-resico-7')), b(ft.T('sin-cambio-iva-general')),
                   b(T['intereses']['ci'][0]['v']), b(T['intereses']['ci'][1]['v']), _plano(pm.pef27_estado()), b(ft.NO_ASESORIA))),
        'quien': ('El Ejecutivo propone el Paquete Económico por conducto de la Secretaría de Hacienda. El Congreso de la Unión aprueba la Ley de Ingresos y las '
                  'reformas a las leyes fiscales, y la Cámara de Diputados, el Presupuesto de Egresos. El SAT publica cada año la Resolución Miscelánea Fiscal y '
                  'sus anexos, con las tarifas; el INEGI, la Unidad de Medida y Actualización, y la CONASAMI, el salario mínimo.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'La reforma, paso a paso', 'mapaBtn': 'Ver los cambios',
        'rotulos': ('Qué cambia', 'Las cifras de la reforma'),
        'cont': [
            {'ico': '🏛️', 'tit': 'Ingresos totales de la Ley de Ingresos que viene', 'txt': _mdp(A['total_lif_mdp']),
             'etq': '%s, artículo primero; incluye %s de financiamiento' % (ley, _mdp(A['ingresos_derivados_financiamientos_mdp'])), 'est': 'oficial'},
            paso('🧾', 'RESICO de personas físicas, hoy', 'resico_pf', 0),
            paso('📈', 'RESICO de personas físicas, con la reforma', 'resico_pf', 1),
            paso('💼', 'RESICO de personas morales, con la reforma', 'resico_pm', 1),
            paso('➕', 'IVA opcional para el RESICO', 'iva7', 0),
            paso('📉', 'Retención sobre intereses, con la reforma', 'intereses', 1),
            {'ico': '⏳', 'tit': 'Lo que falta por publicar', 'txt': 'Pendiente', 'etq': b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'De dónde saldrá el dinero: los ingresos sin deuda, por rubro',
        'serieTxt': ('Los rubros del artículo primero de la ley, en millones de pesos. Son lo que la ley prevé recaudar, no lo recaudado: '
                     'lo que de verdad entre se sabrá con la Cuenta Pública.'),
        'serie': [{'k': b(re.sub(r' \(FMPED\)$', '', r['concepto'])), 'v': r['mdp'], 'tx': _mdp(r['mdp']), 'est': 'oficial', 'url': url_lif} for r in L['_pres']],
        'rastroTit': 'Los topes del RESICO, antes y después',
        'rastroEst': 'oficial',
        'rastro': [barra('Personas físicas, tope vigente', 'resico-pf-tope-2026'), barra('Personas físicas, tope con la reforma', 'resico-pf-tope-2027'),
                   barra('Personas morales, tope vigente', 'resico-pm-tope-2026'), barra('Personas morales, tope con la reforma', 'resico-pm-tope-2027')],
        'fuentes': _fu(fuentes),
        'acciones': [
            {'txt': 'Simular tu caso: tu régimen, tu declaración anual y tu lista de blindaje', 'href': ft.SIMULADOR},
            {'txt': 'Leer la reforma completa, con cada cita de la ley', 'href': ft.ARCHIVO},
            {'txt': 'Abrir el simulador en el Modo Inspector (dice lo que gasta antes de empezar)', 'href': sp.portal_liga(ft.SIMULADOR)},
            {'txt': 'Ver lo que falta por publicar, con quién lo debe', 'href': ft.ARCHIVO + '#pendientes'},
        ],
        '_ruta': (ft.ARCHIVO, 'Explora los números', 'La reforma fiscal y el calendario: cada tope, cada tasa y cada fecha con su cita de la ley', 'Leer la reforma',
                  ft.SIMULADOR, 'El Simulador y Blindaje Fiscal: tu régimen, tu declaración anual y el comparador, con las tasas de la base', 'Abrir el simulador'),
    }


# ---------------------------------------------------------------- 5. La publicidad oficial en los contratos públicos (Ronda 67)
def _publicidad():
    import integrar_al_momento as im
    import servicios_planes as sp
    meta = im._cmx_meta()
    grupos, deps = im._pub_cmx()
    anios = [b(a) for a in im.PUB_ANIOS]
    rango = '%s y %s' % (anios[0], anios[-1])
    mill = lambda v: b('$%s millones' % format(v / 1e6, ',.1f'))
    circ = lambda v: b('$%s millones' % format(v, ',.0f'))
    tot, ctos = sum(x['m'] for x in grupos), sum(x['c'] for x in grupos)
    emp = [e for x in grupos for e in x['emp']]
    pend = ['red-publicidad-oficial-televisa-multimedios-jornada-1', 'red-publicidad-oficial-televisa-multimedios-jornada-3']
    nota = 'noticias-al-momento-publicidad-oficial-televisa-multimedios-jornada.html'
    fu_cmx = (b(meta['fuente']), meta['url'])
    ico = ['📡', '📰', '📄']
    return {
        'que': ('Circuló en medios que el gobierno federal destinó %s a publicidad oficial y que tres grupos de medios concentran %s. Esas dos cifras son lo que '
                'circuló: no tienen un desglose oficial que la plataforma haya podido cotejar, y quedan como pendientes. Lo que sí está en la base son los '
                'contratos: en el catálogo de CompraNet y ComprasMX, las %s razones sociales de esos tres grupos suman %s en %s contratos de %s, todos por '
                'adjudicación directa (%s). Tres límites del catálogo: de cada proveedor guarda solo sus cinco contratos más grandes, los renglones sin RFC no '
                'se publican y el tipo de procedimiento no viene separado por año. Un importe contratado no es lo pagado: lo ejercido se lee en la Cuenta '
                'Pública. Tener contratos no es una irregularidad, y una adjudicación directa tampoco lo es por sí sola.'
                % (circ(im.CIRCULA_PUB['total']), circ(im.CIRCULA_PUB['grupos']), n(len(emp)), mill(tot), n(ctos), rango,
                   '; '.join('%s, %s en %s contratos' % (b(x['n']), mill(x['m']), n(x['c'])) for x in grupos))),
        'quien': ('Las dependencias y entidades federales contratan su comunicación social y reportan sus contratos en CompraNet y ComprasMX, que publica la '
                  'Secretaría Anticorrupción y Buen Gobierno. La Secretaría de Gobernación lleva la política de comunicación social, y la Secretaría de '
                  'Hacienda publica lo ejercido en la Cuenta Pública. La suma por grupo es de Auditavisión.'),
        'falta': _falta(pend) + ' ' + b(meta['nota']),
        'pendiente_id': pend[0],
        'mapaTit': 'Los contratos, paso a paso', 'mapaBtn': 'Ver los contratos',
        'rotulos': ('Qué dicen los contratos', 'Cuánto se contrató'),
        'cont': [{'ico': ico[i % len(ico)], 'tit': b(x['n']), 'txt': mill(x['m']),
                  'etq': '%s contratos de %s, todos por adjudicación directa. Operación: suma de los importes, antes de impuestos, de sus razones sociales en el catálogo'
                         % (n(x['c']), rango), 'est': 'derivado'} for i, x in enumerate(grupos)] + [
            {'ico': '➕', 'tit': 'Los tres grupos juntos', 'txt': mill(tot),
             'etq': '%s contratos de %s razones sociales. Importe contratado, no pagado' % (n(ctos), n(len(emp))), 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'El total que circuló', 'txt': circ(im.CIRCULA_PUB['total']),
             'etq': 'Es la cifra de la afirmación que se coteja, no un dato de la plataforma. ' + b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'Los contratos, razón social por razón social',
        'serieTxt': ('Importe contratado de %s, antes de impuestos, de cada razón social en el catálogo. Solo empresas: las personas físicas no se publican.' % rango),
        'serie': [{'k': b(e['n']), 'v': round(sum(e['m'].values()) / 1e6, 1), 'tx': mill(sum(e['m'].values())),
                   'sub': '%s contratos · RFC %s' % (n(sum(e['c'].values())), b(e['rfc'])), 'est': 'derivado', 'url': meta['url']} for e in emp],
        'rastroTit': 'Lo contratado a los tres grupos, año por año',
        'rastroEst': 'derivado',
        'rastro': [{'k': a, 'v': round(sum(e['m'][a] for e in emp) / 1e6, 1), 'tx': mill(sum(e['m'][a] for e in emp)),
                    'sub': '%s contratos de las %s razones sociales' % (n(sum(e['c'][a] for e in emp)), n(len(emp))), 'url': meta['url'], 'est': 'derivado'}
                   for a in im.PUB_ANIOS],
        'fuentes': _fu([fu_cmx, ('Punto de partida, sin verificar: lo que circuló en medios', im.PUB_IP)]),
        'acciones': [
            {'txt': 'Buscar a cualquier proveedor en el catálogo histórico de contratistas', 'href': im.CONTRATOS_PAG},
            {'txt': 'Revisarlo en el Modo Inspector (dice lo que gasta antes de empezar)', 'href': sp.portal_liga(im.CONTRATOS_PAG)},
            {'txt': 'Leer el cotejo completo, afirmación por afirmación', 'href': nota},
        ],
        '_ruta': (im.CONTRATOS_PAG, 'Explora los contratos', 'El catálogo histórico de contratistas: cada proveedor con sus contratos, por año y por nivel de gobierno', 'Abrir el catálogo',
                  sp.portal_liga(im.CONTRATOS_PAG), 'El Modo Inspector: los contratos de una empresa, la lista del SAT, los sancionados y la ASF', 'Abrir el Inspector'),
    }


# ---------------------------------------------------------------- 6. Agua, fuego y presupuesto ambiental (Ronda 67)
def _ambiental():
    import pendientes
    import recursos_naturales as rn
    d = pendientes.db()
    T = rn.temas()
    C = d['cuentas_ecologicas']
    PR = d['ambiente']['presupuesto']
    FA = d['ambiente']['fuentes']
    refs = {r['id']: r for r in d['referencias_legales']}
    anio_c = b(str(C['ejercicio']))
    dano, prot = C['ctada'], C['gasto_proteccion_ambiental']
    url_c = refs[C['ref_fuente']]['url']
    pesos = lambda v: _mdp(v / 1e6)
    pend = ['acuiferos-disponibilidad-nueva', 'ambiente-2', 'ambiente-profepa-rezago']
    ag, inc = T['rn_agua'], T['rn_incendios']

    def paso(ico, tit, t, i):
        c = t['ci'][i]
        return {'ico': ico, 'tit': tit, 'txt': b(c['v']), 'etq': b(c['etq']) + (('. Operación: ' + b(c['op'])) if c.get('op') else ''), 'est': c['e']}

    fuentes = [(f['fu']['tx'], f['fu']['url']) for t in (ag, inc) for f in t['fu'][:2]]
    fuentes += [('INEGI, %s %s' % (C['titulo'], C['ejercicio']), url_c), (FA['PEF']['doc'], FA['PEF']['url']), (FA['AV2T2026']['doc'], FA['AV2T2026']['url'])]
    return {
        'que': ('Tres mediciones que no se mezclan. El agua del subsuelo: %s %s, y lo que se les debe (la %s) es de %s; la disponibilidad es el agua que todavía se puede '
                'concesionar, no el agua que queda, y un acuífero sin disponibilidad no es lo mismo que uno sobreexplotado: son dos mediciones distintas de la '
                'CONAGUA. El fuego: %s %s, con %s de %s; %s %s, así que la superficie afectada no es bosque perdido: casi toda es pasto y matorral. '
                'Y el dinero: el INEGI calcula que el daño ambiental de %s costó %s (%s %% del PIB), mientras el sector público gastó %s en proteger el ambiente; '
                'son dos cuentas distintas y una no se resta de la otra. El presupuesto ambiental federal (Ramo %s, %s) tiene aprobados %s, de los que se '
                'habían pagado %s al %s.'
                % (b(ag['ci'][0]['v']), b(ag['ci'][0]['etq']), b(ag['ci'][1]['etq']), b(ag['ci'][1]['v']),
                   b(inc['ci'][0]['v']), b(inc['ci'][0]['etq']), b(inc['ci'][1]['v']), b(inc['ci'][1]['etq']), b(inc['ci'][2]['v']), b(inc['ci'][2]['etq']),
                   anio_c, _mdp(dano['total_mdp']), b(str(dano['pct_pib'])), _mdp(prot['monto_mdp']), b(PR['ramo']), b(PR['nombre']),
                   pesos(PR['aprobado2026']['valor']), pesos(PR['pagado2026']['valor']), b(PR['pagado2026']['corte']))),
        'quien': ('La Comisión Nacional del Agua (CONAGUA) mide y publica la disponibilidad de cada acuífero. La Comisión Nacional Forestal (CONAFOR) publica '
                  'el cierre de cada temporada de incendios. El INEGI calcula el costo del daño ambiental en sus cuentas económicas y ecológicas. La Cámara de '
                  'Diputados aprueba el presupuesto ambiental, la SEMARNAT y sus órganos lo ejercen y la PROFEPA vigila que se cumpla la ley ambiental.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'El agua, el fuego y el dinero, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué se sabe', 'Las cifras'),
        'cont': [
            paso('💧', 'Acuíferos sin disponibilidad', ag, 0),
            paso('📉', 'El agua que se le debe al subsuelo', ag, 1),
            paso('🔥', 'Incendios forestales', inc, 0),
            paso('🌲', 'Superficie afectada por el fuego', inc, 1),
            {'ico': '💰', 'tit': 'Lo que costó el daño ambiental', 'txt': _mdp(dano['total_mdp']),
             'etq': '%s, en %s: %s %% del PIB. Es el costo de agotar y degradar la naturaleza, no un gasto del gobierno' % (b(dano['nombre']), anio_c, b(str(dano['pct_pib']))),
             'est': dano['estado']},
            {'ico': '🛡️', 'tit': 'Lo que gastó el sector público en proteger', 'txt': _mdp(prot['monto_mdp']),
             'etq': 'gasto en protección ambiental de %s; %s' % (anio_c, b(prot['cobertura'])), 'est': prot['estado']},
            {'ico': '🏛️', 'tit': 'Presupuesto ambiental federal aprobado', 'txt': pesos(PR['aprobado2026']['valor']),
             'etq': 'Ramo %s, %s; pagado al %s: %s' % (b(PR['ramo']), b(PR['nombre']), b(PR['pagado2026']['corte']), pesos(PR['pagado2026']['valor'])),
             'est': PR['aprobado2026']['estado']},
            {'ico': '⏳', 'tit': 'Lo que falta', 'txt': 'Pendiente', 'etq': b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'El presupuesto ambiental federal, órgano por órgano',
        'serieTxt': ('Lo aprobado a cada órgano del ramo ambiental, en millones de pesos. Es gasto público para cuidar el ambiente: '
                     'no mide el daño ni dice cuánto se reparó.'),
        'serie': [{'k': b(pendientes.limpio(u['nombre'])), 'v': round(u['aprobado'] / 1e6, 1), 'tx': pesos(u['aprobado']),
                   'sub': 'pagado al %s: %s' % (b(PR['pagado2026']['corte']), pesos(u['pagado'])), 'est': 'oficial', 'url': FA['PEF']['url']}
                  for u in sorted(PR['unidades'], key=lambda u: (-u['aprobado'], u['nombre']))],
        'rastroTit': 'El daño y la protección: dos cuentas que no se restan',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'Costo del daño ambiental', 'v': dano['total_mdp'], 'tx': _mdp(dano['total_mdp']),
             'sub': 'Lo que costó agotar y degradar la naturaleza para producir · INEGI, cuentas económicas y ecológicas', 'url': url_c, 'est': dano['estado']},
            {'k': 'Gasto público en protección ambiental', 'v': prot['monto_mdp'], 'tx': _mdp(prot['monto_mdp']),
             'sub': b(prot['cobertura']), 'url': url_c, 'est': prot['estado']},
        ],
        'fuentes': _fu(fuentes),
        'acciones': [
            {'txt': 'Ver el ambiente estado por estado en el Planisferio', 'href': 'planisferio.html?d=ambiental'},
            {'txt': 'Todo lo de la dimensión ambiental, página por página', 'href': 'planisferio-dim-ambiental.html'},
            {'txt': 'Preguntarle al Auditor en Modo Ambientalista', 'href': 'herramienta-inspector-pregunta.html?modo=ambientalista'},
            {'txt': 'Leer el agua, los incendios y los bosques, con cada documento', 'href': rn.ARCHIVO},
        ],
        '_ruta': (rn.ARCHIVO, 'Explora los números', 'Los recursos naturales: los acuíferos, los incendios y la superficie forestal, estado por estado', 'Ver las cifras',
                  'planisferio.html?d=ambiental', 'La dimensión ambiental del Planisferio: cada lente con su mapa y su documento', 'Abrir el Planisferio'),
    }


# ---------------------------------------------------------------- 7. El IMSS-Bienestar y sus proveedores (Ronda 75)
def _chat(preg):
    """La liga al Auditor con la pregunta escrita y sin enviar (no gasta un token hasta confirmar)."""
    import auditorias
    from urllib.parse import quote
    return '%s?q=%s&listo=1' % (auditorias.CHAT, quote(preg))


def _cmx_inst(siglas):
    """La ficha de una institución en el catálogo de contratos, por sus siglas: debe haber una sola."""
    ruta_i = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'auditor', 'data', 'comprasmx', 'inst.js')
    t = open(ruta_i, encoding='utf-8').read()
    d = json.loads(t[t.index('{'):t.rindex('}') + 1])
    x = [v for v in d['i'].values() if v.get('s') == siglas]
    if len(x) != 1:
        raise SystemExit('auditorias_base.py: en el catálogo de contratos hay %d instituciones con las siglas %s' % (len(x), siglas))
    return x[0], d['meta']


def _imss_bienestar():
    import integrar_al_momento as im
    import notas_diciembre as nd
    import pendientes
    import troncales
    B = troncales.Base(pendientes.db())
    imss, iss, ib, ss, fas = B.K('fed-pef-imss'), B.K('fed-pef-issste'), B.N('ramo-56'), B.N('ramo-12'), B.N('fed-r33-c3')
    I, meta = _cmx_inst('IMSS-BIENESTAR')
    nota = nd.AL_MOMENTO_PAG % nd.imss_bienestar_proveedores()['id']
    mill = lambda v: b('$%s millones' % format(v / 1e6, ',.1f'))
    anios = sorted(I['a'])
    rango = '%s a %s' % (b(anios[0]), b(anios[-1]))
    recl = b('$%s millones' % format(nd.RECLAMO_IMSSB, ','))
    pend = ['red-imss-bienestar-proveedores-adeudos-1', 'salud-imss-bienestar']
    ult = anios[-1]
    fu_cmx = (b(meta['fuente']), meta['url'])
    salud = [('IMSS', imss), ('ISSSTE', iss), ('IMSS-Bienestar', ib), ('Secretaría de Salud', ss), ('Lo que baja a los estados para salud (FASSA)', fas)]
    return {
        'que': ('Circuló que el IMSS-Bienestar debe más de %s a contratistas que dieron mantenimiento a sus hospitales. Esa cifra es la de quienes reclaman: el organismo '
                'no ha publicado un corte de lo que debe ni un calendario de pagos, y un monto reclamado no es un adeudo reconocido. Lo que sí está en la base: para %s '
                'le aprobaron %s (%s). Y en el catálogo de CompraNet y ComprasMX reportó %s contratos por %s de %s; de ellos, %s fueron por adjudicación directa (%s). '
                'Es importe contratado, antes de impuestos: no es lo pagado ni lo que se debe, y en un contrato abierto suele ser el máximo. Tener contratos no es una '
                'irregularidad, y una adjudicación directa tampoco lo es por sí sola. A las empresas que protestaron no se les nombra: ningún documento oficial las liga '
                'todavía a este reclamo.'
                % (recl, b(ib['y']), b(ib['v']), b(ib['fu']['tx']), n(I['c']), mill(I['m']), rango, n(I['ad']), mill(I['mad']))),
        'quien': ('El IMSS-Bienestar es un organismo público descentralizado: contrata, recibe los trabajos y paga con su presupuesto, que aprueba la Cámara de Diputados. '
                  'Reporta sus contratos en CompraNet y ComprasMX, que publica la Secretaría Anticorrupción y Buen Gobierno; lo que de verdad pagó y lo que debe se lee '
                  'en sus estados financieros, dentro de la Cuenta Pública que integra la Secretaría de Hacienda, y lo revisa la Auditoría Superior de la Federación.'),
        'falta': _falta(pend) + ' ' + b(meta['nota']),
        'pendiente_id': pend[0],
        'mapaTit': 'El reclamo, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '🏥', 'tit': 'Presupuesto aprobado al IMSS-Bienestar', 'txt': b(ib['v']),
             'etq': '%s; aprobado para %s. Aprobado no es ejercido' % (b(ib['fu']['tx']), b(ib['y'])), 'est': ib['e']},
            {'ico': '📄', 'tit': 'Lo que contrató, según el catálogo', 'txt': mill(I['m']),
             'etq': '%s contratos de %s. Operación: suma de los importes que reportó, antes de impuestos. Contratado no es pagado' % (n(I['c']), rango), 'est': 'derivado'},
            {'ico': '➕', 'tit': 'De eso, por adjudicación directa', 'txt': mill(I['mad']),
             'etq': '%s de sus %s contratos. Una adjudicación directa no es una irregularidad por sí sola' % (n(I['ad']), n(I['c'])), 'est': 'derivado'},
            {'ico': '📈', 'tit': 'Lo contratado en el año más reciente del catálogo', 'txt': mill(I['a'][ult][1]),
             'etq': '%s contratos de %s; el catálogo se descargó el %s' % (n(I['a'][ult][0]), b(ult), b(meta['descarga'])), 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'El adeudo que circuló', 'txt': recl,
             'etq': 'Es la cifra de quienes reclaman, no un dato de la plataforma. ' + b(_pend(pend[0])['responsable']), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'Quién tiene el dinero de la salud',
        'serieTxt': ('Presupuesto aprobado para %s, en millones de pesos. No se suman: la cifra del IMSS y la del ISSSTE son todo el presupuesto de cada instituto, '
                     'no solo su atención médica.' % b(ib['y'])),
        'serie': [{'k': k, 'v': x['x'], 'tx': b(x['v']), 'sub': b(x['fu']['tx']), 'est': x['e'], 'url': x['fu']['url']} for k, x in salud],
        'rastroTit': 'Lo que contrató el IMSS-Bienestar, año por año',
        'rastroEst': 'derivado',
        'rastro': [{'k': b(a), 'v': round(I['a'][a][1] / 1e6, 1), 'tx': mill(I['a'][a][1]), 'sub': '%s contratos reportados' % n(I['a'][a][0]),
                    'url': meta['url'], 'est': 'derivado'} for a in anios],
        'fuentes': _fu([(ib['fu']['tx'], ib['fu']['url']), fu_cmx, (imss['fu']['tx'], imss['fu']['url']), (fas['fu']['tx'], fas['fu']['url']),
                        ('Pendiente: corte de adeudos y calendario de pagos del IMSS-Bienestar', nd.IMSSB)]),
        'acciones': [
            {'txt': 'Buscar al IMSS-Bienestar y a cualquier proveedor en el catálogo de contratos', 'href': im.CONTRATOS_PAG},
            {'txt': 'Leer el cotejo completo de lo que circuló, afirmación por afirmación', 'href': nota},
            {'txt': 'Ver la Auditoría en imágenes de los medicamentos del IMSS', 'href': 'auditoria-medicamentos-imss.html'},
            {'txt': 'Preguntarle al Auditor: ¿Cuánto se gasta en salud?', 'href': _chat('¿Cuánto se gasta en salud?')},
        ],
        '_ruta': (im.CONTRATOS_PAG, 'Explora los contratos', 'El catálogo histórico de contratistas: cada institución y cada proveedor con sus contratos, por año', 'Abrir el catálogo',
                  nota, 'El cotejo de lo que circuló: cada afirmación con su resultado y con quién debe el documento', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- 8. El salario mínimo y quién paga los impuestos (Ronda 75)
def _salario():
    import fiscal_temas as ft
    import notas_diciembre as nd
    import presupuesto_modulos as pm
    nd._doc('bol', nd.CITA_173, nd.CITA_2027, nd.CITA_INC)
    nd._doc('pob', nd.CITA_POB)
    N0 = nd.oxfam_salario_impuestos()
    nota = nd.AL_MOMENTO_PAG % N0['id']
    L = pm.lif27()
    A, D = L['articulo_1'], L['_pres'][0]['desglose']
    ing, isr, iva, ieps = A['ingresos_presupuestarios_mdp'], D['11_isr'], D['13_01_iva'], D['13_02_ieps']
    ley = b(L['documento'])
    url_lif = L['fuentes']['dof_nota']['url']
    pc = lambda v: b(format(v / ing * 100, '.1f'))
    pesos = lambda v: b('$' + format(v, ',.2f'))
    sm26 = nd._sm_2026()
    pend = ['red-oxfam-salario-minimo-recaudacion-3', 'fiscal-salario-minimo-2027']
    de_cien = 'de cada cien pesos de ingresos presupuestarios'

    def barra(k, v, sub):
        return {'k': k, 'v': float(format(v / ing * 100, '.1f')), 'tx': '$' + pc(v), 'sub': sub, 'url': url_lif, 'est': 'derivado'}

    return {
        'que': ('Dos cuentas que suelen contarse juntas y no son la misma. La primera, el salario mínimo: la CONASAMI anunció que el general pasa de %s a %s diarios, '
                'un aumento de %s %%, y dice: «%s». Ese periodo incluye el aumento del año que viene; no es la recuperación a una fecha anterior. La propia CONASAMI '
                'estima, con un modelo, que «%s»: es una estimación oficial, no un conteo directo. La segunda, quién paga los impuestos: circuló, con una estimación '
                'de Oxfam México, que de cada cien pesos que recauda el gobierno federal %s vienen del consumo y el trabajo de la mayoría, y %s centavos, de los '
                'milmillonarios. Esas dos cifras son lo que circuló: su nota metodológica no se pudo abrir y quedan sin cotejar. Lo que sí dice la ley: la %s (%s) '
                'estima %s de ingresos presupuestarios; de ellos, %s son del impuesto sobre la renta, %s del IVA y %s del IEPS. De cada cien pesos, el ISR pone %s; '
                'el IVA y el IEPS, que gravan el consumo, %s; los tres juntos, %s (cuenta nuestra). La ley no separa el ISR de los sueldos del de las empresas, así '
                'que con ella no se puede decir cuánto viene del trabajo. Y lo que paga cada contribuyente no es público: el artículo 69 del Código Fiscal obliga a '
                'la autoridad a guardar reserva. Son estimaciones de la ley, no lo recaudado.'
                % (pesos(sm26), pesos(nd.SM_2027), b(str(nd.SM_ALZA)), b(nd.CITA_173), b(nd.CITA_POB), b(str(nd.OXFAM_CONSUMO)), b(str(nd.OXFAM_RICOS)),
                   ley, b(ft.RIGE), _mdp(ing), _mdp(isr), _mdp(iva), _mdp(ieps), pc(isr), pc(iva + ieps), pc(isr + iva + ieps))),
        'quien': ('La CONASAMI fija el salario mínimo y lo publica en el Diario Oficial. El Congreso de la Unión aprueba cada año la Ley de Ingresos, con lo que se '
                  'espera recaudar de cada impuesto; el SAT cobra, y la Secretaría de Hacienda informa lo recaudado en sus informes trimestrales y en la Cuenta '
                  'Pública. Oxfam México es una organización civil: su estimación vale lo que valga su método.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'Las dos cuentas, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '💵', 'tit': 'Salario mínimo general, hoy', 'txt': pesos(sm26) + ' diarios',
             'etq': 'CONASAMI, resolución vigente, en la base fiscal de la plataforma', 'est': 'oficial'},
            {'ico': '📈', 'tit': 'Salario mínimo general anunciado', 'txt': pesos(nd.SM_2027) + ' diarios',
             'etq': 'Boletín de la CONASAMI: aumento de %s %%. Su resolución en el Diario Oficial sigue pendiente' % b(str(nd.SM_ALZA)), 'est': 'oficial'},
            {'ico': '🏛️', 'tit': 'Ingresos presupuestarios que estima la ley', 'txt': _mdp(ing), 'etq': '%s, artículo primero. Estimado, no recaudado' % ley, 'est': 'oficial'},
            {'ico': '🧾', 'tit': 'Impuesto sobre la renta', 'txt': _mdp(isr),
             'etq': '%s. Son $%s %s. Sueldos y empresas, sin separar' % (ley, pc(isr), de_cien), 'est': 'oficial'},
            {'ico': '➕', 'tit': 'IVA e IEPS: los impuestos al consumo', 'txt': _mdp(iva + ieps),
             'etq': 'Operación: %s del IVA más %s del IEPS. Son $%s %s' % (_mdp(iva), _mdp(ieps), pc(iva + ieps), de_cien), 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Lo que circuló sobre quién paga', 'txt': 'Pendiente',
             'etq': 'Los %s pesos y los %s centavos son la estimación que se coteja, no un dato de la plataforma. %s'
                    % (b(str(nd.OXFAM_CONSUMO)), b(str(nd.OXFAM_RICOS)), b(_pend(pend[0])['responsable'])), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'Lo que la ley espera de cada impuesto',
        'serieTxt': ('Los tres impuestos más grandes del artículo primero de la %s, en millones de pesos. Es lo que la ley prevé recaudar, no lo recaudado: '
                     'lo que de verdad entre se sabrá con la Cuenta Pública.' % ley),
        'serie': [{'k': k, 'v': v, 'tx': _mdp(v), 'est': 'oficial', 'url': url_lif}
                  for k, v in (('Impuesto sobre la renta (ISR)', isr), ('Impuesto al valor agregado (IVA)', iva), ('Impuesto especial sobre producción y servicios (IEPS)', ieps))],
        'rastroTit': 'De cada cien pesos de ingresos presupuestarios',
        'rastroEst': 'derivado',
        'rastro': [barra('ISR: sueldos y empresas, sin separar', isr, 'Operación: %s entre %s' % (_mdp(isr), _mdp(ing))),
                   barra('IVA', iva, 'Operación: %s entre %s' % (_mdp(iva), _mdp(ing))),
                   barra('IEPS', ieps, 'Operación: %s entre %s' % (_mdp(ieps), _mdp(ing))),
                   barra('Los tres juntos', isr + iva + ieps, 'El resto son otros impuestos, cuotas, derechos y los ingresos de organismos y empresas públicas')],
        'fuentes': _fu([(ley + ', Diario Oficial de la Federación', url_lif)] + [(f['nombre'], f['url']) for f in N0['fuentes'][:2]]
                       + [('Código Fiscal de la Federación, artículo 69', nd.CFF), ('Punto de partida, sin verificar: Oxfam México', nd.OXFAM)]),
        'acciones': [
            {'txt': 'Leer la reforma fiscal completa, con cada cita de la ley', 'href': ft.ARCHIVO},
            {'txt': 'Abrir el simulador laboral, con el salario mínimo vigente', 'href': 'herramienta-calculadora-laboral.html'},
            {'txt': 'Leer el cotejo completo de lo que circuló, afirmación por afirmación', 'href': nota},
            {'txt': 'Preguntarle al Auditor: ¿Qué cambia en los impuestos en 2027?', 'href': _chat('¿Qué cambia en los impuestos en 2027?')},
        ],
        '_ruta': (ft.ARCHIVO, 'Explora los números', 'La reforma fiscal y el calendario: cada tope, cada tasa y cada fecha con su cita de la ley', 'Leer la reforma',
                  nota, 'El cotejo de lo que circuló: cada afirmación con su resultado y con quién debe el documento', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- 9. El IMSS rumbo a 2035: lo guardado frente al pasivo laboral (Ronda 90)
def _imss_viabilidad():
    import notas_diciembre as nd
    import pendientes
    import troncales
    C = nd.imss_cifras()            # cada cifra, leída de la cita que _imss_2035() comprueba en el documento guardado
    N0 = nd.imss_viabilidad_2035()
    nota = nd.AL_MOMENTO_PAG % N0['id']
    pres = troncales.Base(pendientes.db()).K('fed-pef-imss')
    c = lambda k: b(str(C[k]))
    com, cap10, cap8 = [b(f['nombre']) for f in N0['fuentes'][:3]]
    mmd = lambda k: '$%s mil millones' % c(k)
    bill = lambda k: '$%s billones' % c(k)
    pend = [p['id'] for p in pendientes.recolectar() if p['id'].startswith('red-%s-' % N0['id'])]
    desglose, piezas = [i for i in pend if nd.FALTA_IMSS_RES == _pend(i)['responsable']], [i for i in pend if nd.FALTA_IMSS_MED == _pend(i)['responsable']]
    if len(desglose) != 1 or len(piezas) != 1:
        raise SystemExit('auditorias_base.py: los pendientes del cotejo del IMSS ya no son los de la nota: vuelve a cotejarla')
    desglose, piezas = desglose[0], piezas[0]
    return {
        'que': ('El IMSS dijo en su Asamblea General que su suficiencia financiera llega hasta %s y que, entre reservas y Fondo Laboral, tiene %s. Las dos cifras '
                'constan en su comunicado. Lo que casi nadie contó está en el Informe que el propio Instituto manda al Ejecutivo y al Congreso. Uno: el horizonte se '
                'acortó. Sus horizontes recientes, «%s»; hoy es de %s años, y el Instituto lo explica por lo que decidió invertir. Dos: no todo son reservas. La suma '
                'incluye el Fondo Laboral, que respalda las jubilaciones y pensiones del personal del propio IMSS; solo los recursos de su Subcuenta 2 «%s». Ese '
                'dinero ya tiene destino. Tres: del otro lado de la balanza, el valor de hoy de sus obligaciones laborales «%s»; de ese total, %s son del Régimen de '
                'Jubilaciones y Pensiones. Con esas dos cifras el aumento es de %s %% (cuenta nuestra); el %s %% que imprime el Informe no sale de ellas, y se dice '
                'sin elegir. El propio Informe aclara que el salto se debe a la tasa de descuento, no a pagos mayores: «%s». Lo que sí crece es el pago de cada año: '
                '«%s». «Viable hasta %s» quiere decir que, con el modelo del Instituto, hasta ese año los ingresos y las reservas alcanzan para el gasto: no es una '
                'garantía ni dice qué pasa después. Los medicamentos, las plazas y el equipo constan como anuncio, sin estadística publicada: piezas entregadas no es abasto.'
                % (c('hasta'), mmd('suma'), b(nd.X_13), c('horizonte'), b(nd.V_SUB2), b(nd.V_PAS), bill('rjp'), c('sube'), c('impreso'), b(nd.V_NOPAGO),
                   b(nd.V_MAX), c('hasta'))),
        'quien': ('El IMSS administra sus reservas y el Fondo Laboral, y cada año entrega al Ejecutivo Federal y al Congreso de la Unión un Informe con su situación '
                  'financiera y sus riesgos, que dictamina un auditor externo. Su Consejo Técnico aprueba el uso de las reservas; su presupuesto lo aprueba la Cámara de '
                  'Diputados, y la Auditoría Superior de la Federación revisa su Cuenta Pública. El pasivo laboral es lo que el Instituto debe, como patrón, a su propio '
                  'personal: no son las pensiones de las y los asegurados.'),
        'falta': _falta([desglose, piezas]),
        'pendiente_id': desglose,
        'mapaTit': 'La balanza del IMSS, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '⏳', 'tit': 'Horizonte de suficiencia financiera', 'txt': '%s años: hasta %s' % (c('horizonte'), c('hasta')),
             'etq': '%s. En promedio, los horizontes recientes superaron los %s años: hoy es más corto' % (cap10, c('promedio')), 'est': 'oficial'},
            {'ico': '🏦', 'tit': 'Reservas más Fondo Laboral', 'txt': mmd('suma'),
             'etq': '%s. Es la suma de las dos cosas, no solo reservas; el comunicado no da su desglose' % com, 'est': 'oficial'},
            {'ico': '👥', 'tit': 'Fondo Laboral, Subcuenta 2', 'txt': '$%s millones' % c('sub2'),
             'etq': '%s. Dinero apartado para las pensiones del personal del propio IMSS: ya tiene destino' % cap8, 'est': 'oficial'},
            {'ico': '⚖️', 'tit': 'Pasivo laboral, a valor de hoy', 'txt': bill('pasivo25'),
             'etq': '%s. Un año antes era de %s; %s son del Régimen de Jubilaciones y Pensiones. El salto es por la tasa de descuento, no por pagos mayores'
                    % (cap8, bill('pasivo24'), bill('rjp')), 'est': 'oficial'},
            {'ico': '📈', 'tit': 'Cuánto subió el pasivo laboral', 'txt': '%s %%' % c('sube'),
             'etq': 'Operación: (%s ÷ %s − 1) × 100. El Informe imprime %s %%, que no sale de sus dos cifras' % (c('pasivo25'), c('pasivo24'), c('impreso')), 'est': 'derivado'},
            {'ico': '➗', 'tit': 'Por cada peso de ese pasivo hay guardados', 'txt': '%s centavos' % c('centavos'),
             'etq': ('Operación: %s mil millones ÷ %s billones × 100. Mezcla dos fechas y no quiere decir que hoy falte el resto: esas obligaciones se pagan año con año, '
                     'sobre todo con las cuotas' % (c('suma'), c('pasivo25'))), 'est': 'derivado'},
            {'ico': '🏥', 'tit': 'Presupuesto aprobado al IMSS', 'txt': b(pres['v']),
             'etq': '%s; aprobado para %s. Es todo su presupuesto, no solo la atención médica' % (b(pres['fu']['tx']), b(pres['y'])), 'est': pres['e']},
            {'ico': '⏳', 'tit': 'El desglose de lo guardado', 'txt': 'Pendiente',
             'etq': 'Cuánto de los %s es cada reserva y cuánto el Fondo Laboral. %s' % (mmd('suma'), b(_pend(desglose)['responsable'])), 'est': 'pendiente', 'pend': desglose},
            {'ico': '💊', 'tit': 'Medicamentos: anuncio, sin estadística', 'txt': 'Pendiente',
             'etq': 'El comunicado dice que se entregaron %s millones de piezas, sin fecha de corte. %s' % (c('piezas'), b(_pend(piezas)['responsable'])),
             'est': 'pendiente', 'pend': piezas},
        ],
        'serieTit': 'Lo guardado frente a lo que el IMSS debe a su personal',
        'serieTxt': ('En miles de millones de pesos, con las cifras del propio Instituto. No se restan: lo guardado es de %s y el pasivo, del cierre del año anterior; '
                     'y de lo guardado, una parte son reservas de los seguros, que tienen otro destino.' % b(pres['y'])),
        'serie': [
            {'k': 'Reservas más Fondo Laboral', 'v': float(C['suma']), 'tx': mmd('suma'), 'sub': com, 'est': 'oficial', 'url': nd.IMSS_631},
            {'k': 'Pasivo laboral, un año antes', 'v': float(C['pasivo24']) * 1000, 'tx': bill('pasivo24'), 'sub': cap8, 'est': 'oficial', 'url': nd.IMSS_C08},
            {'k': 'Pasivo laboral, último cierre', 'v': float(C['pasivo25']) * 1000, 'tx': bill('pasivo25'), 'sub': cap8, 'est': 'oficial', 'url': nd.IMSS_C08},
        ],
        'rastroTit': 'El horizonte de suficiencia, en años, según el propio IMSS',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'Promedio de los horizontes recientes: más de', 'v': float(C['promedio']), 'tx': '%s años' % c('promedio'), 'sub': cap10, 'url': nd.IMSS_C10, 'est': 'oficial'},
            {'k': 'Hoy: hasta %s' % c('hasta'), 'v': float(C['horizonte']), 'tx': '%s años' % c('horizonte'),
             'sub': 'Ya considera la inversión en hospitales, equipo y personal que está en marcha', 'url': nd.IMSS_C10, 'est': 'oficial'},
        ],
        'fuentes': _fu([(f['nombre'], f['url']) for f in N0['fuentes'][:3]] + [(pres['fu']['tx'], pres['fu']['url']),
                       ('Pendiente: el desglose de las reservas y del Fondo Laboral, en los informes del IMSS', nd.IMSS_INF)]),
        'acciones': [
            {'txt': 'Leer el cotejo completo de lo que se dijo en la Asamblea, afirmación por afirmación', 'href': nota},
            {'txt': 'Ver lo que cuesta y lo que resuelve el IMSS, con su propia estadística', 'href': 'datos-salud-imss.html'},
            {'txt': 'Ver la Auditoría en imágenes del IMSS-Bienestar y sus proveedores', 'href': 'auditoria-imss-bienestar-proveedores.html'},
            {'txt': 'Preguntarle al Auditor: ¿Cuánto se gasta en salud?', 'href': _chat('¿Cuánto se gasta en salud?')},
        ],
        '_ruta': ('datos-salud-imss.html', 'Explora los números', 'El IMSS: su gasto, sus consultas y cirugías, y lo que anuncia contra lo que registra su propia estadística',
                  'Ver las cifras', nota, 'El cotejo de lo que se dijo: cada afirmación con su resultado y con quién debe el documento', 'Leer el cotejo'),
    }


# ================================================================ Ronda 99D (16-12-2026): la Oleada 1, seis investigaciones más
# ---------------------------------------------------------------- El riesgo penal económico, la lista 69-B y el compliance (id: riesgo-penal-compliance)
def _riesgo_penal():
    import cruce_contratos as cc
    import fraude
    import penal_riesgo as pr
    B = pr._base()
    sat = cc.datos()['sat']
    cp = fraude.cpf()
    D = pr.D
    lee = lambda i: b(pr.lee(i))
    art = lambda i: b(pr.art(i))
    con = lambda i: b(D(i)['concepto'])
    url = lambda i: pr.fuente(i)['url']
    num_art = lambda i: b(re.sub(r',.*$', '', D(i)['articulo'])[len('Art. '):])   # «11 Bis», «388»: el número, leído del dato

    def tope(i):
        """El máximo en años de un rango «de … a N años», leído de las cantidades del dato; si la frase cambia de forma, se detiene."""
        c = D(i)['cantidades']
        if not re.search(r'a %s años' % re.escape(pr.num(c[1])), pr.lee(i)):
            raise SystemExit('auditorias_base.py: la pena de %s ya no se lee «de … a N años»: vuelve a armar su barra' % i)
        return c[1]

    # El catálogo federal nombra al fraude con el artículo de la administración fraudulenta, no con el que lo define: se comprueba en la cita.
    cita_cat = D('pj-cat-fraude')['cita']
    a_admin, a_def = num_art('fraude-administracion'), b(str(cp['articulo']))
    if a_admin not in cita_cat or a_def in cita_cat:
        raise SystemExit('auditorias_base.py: el catálogo del fraude de las personas jurídicas ya no cita el mismo artículo: vuelve a cotejarlo')
    for s in ('Definitivo', 'Presunto'):
        if s not in sat['porSituacion']:
            raise SystemExit('auditorias_base.py: la lista 69-B ya no trae la situación «%s»' % s)
    pend = [pr.PRE + x['id'] for x in B['pendientes']]
    p_fraude, p_sent, p_edos = pr.PRE + 'fraude-penas', pr.PRE + 'sentencias-personas-juridicas', pr.PRE + 'codigos-estatales'
    for i in (p_fraude, p_sent, p_edos):
        if i not in pend:
            raise SystemExit('auditorias_base.py: el pendiente %s ya no está en la base del riesgo penal' % i)
    p_efos = 'fraude-efos-monto'
    prision = [('orpi-pena', 'Lavado de dinero'), ('cohecho-pena-mayor', 'Cohecho, cuando la dádiva pasa del límite'),
               ('pld-delito-63', 'Divulgar información ligada a un Aviso antilavado'), ('efos-pena', 'Facturas de operaciones inexistentes'),
               ('defraudacion-pena-iii', 'Defraudación fiscal, escalón más alto'), ('pld-delito-62', 'Falsear lo que va en un Aviso antilavado')]
    empresa = ['pj-lim-prohibicion', 'pj-lim-suspension', 'pj-lim-clausura', 'pj-lim-inhabilitacion', 'pj-lim-intervencion']
    return {
        'que': ('En México una empresa puede ser llevada a proceso penal por sí misma, además de sus directivos: responde por los delitos cometidos a su nombre, por su '
                'cuenta, en su beneficio o con sus medios, cuando además faltó el debido control en su organización (%s). No por cualquier delito: solo por los de un '
                'catálogo (%s), donde están el lavado de dinero, la defraudación fiscal, los comprobantes de operaciones inexistentes y el cohecho. Ese catálogo nombra '
                'al fraude así: «%s»; no cita el artículo %s, que es el que lo define, y se dice como está escrito. Lo que la ley escribe: por lavado, %s (%s); '
                'por expedir, vender o comprar facturas de operaciones que no existieron, %s (%s), para quien vende y para quien compra; por defraudación '
                'fiscal, en su escalón más alto, %s (%s). Tener, antes del hecho, un órgano de control permanente permite atenuar la sanción de la empresa %s (%s): el '
                'compliance atenúa, no exime. Son rangos de la ley, no pronósticos: la pena la fija un juez, y los días multa no se pasan a pesos. Aparte va lo '
                'administrativo: el listado del artículo 69-B del Código Fiscal tiene %s contribuyentes (corte del %s); %s en situación de definitivo y %s de presunto. '
                'Estar en esa lista es una señal para revisar, nunca una acusación, y el delito se persigue por separado. Una acusación no es una condena. Las penas '
                'del fraude están escritas en «veces el salario» y no se pasan a pesos ni a UMA. Esto no es asesoría ni defensa penal.'
                % (art('pj-responsabilidad'), art('pj-catalogo'), b(cita_cat.rstrip(';')), a_def, lee('orpi-pena'), art('orpi-pena'), lee('efos-pena'), art('efos-pena'),
                   lee('defraudacion-pena-iii'), art('defraudacion-pena-iii'), lee('pj-atenuante'), art('pj-atenuante'),
                   n(sat['total']), b(sat['corte']), n(sat['porSituacion']['Definitivo']), n(sat['porSituacion']['Presunto']))),
        'quien': ('El Congreso de la Unión escribe los delitos y sus rangos de pena en las leyes federales; cada entidad federativa tiene además su propio código penal. '
                  'El Ministerio Público investiga y acusa, y un juez decide si hubo delito y fija la pena dentro del rango. En los delitos fiscales hace falta la '
                  'querella de la Secretaría de Hacienda y Crédito Público (%s). El SAT publica el listado del artículo 69-B, que es un procedimiento administrativo '
                  'aparte: el delito se persigue sin esperarlo (%s). Las faltas graves de particulares en contrataciones públicas se sancionan por la vía '
                  'administrativa, con la Ley General de Responsabilidades Administrativas. A la empresa le toca el debido control: es lo que el juez pesa primero al '
                  'graduar la sanción, según el %s.' % (art('efos-querella'), art('efos-independiente'), art('pj-criterio-control'))),
        'falta': _falta(pend + [p_efos]),
        'pendiente_id': p_fraude,
        'mapaTit': 'El riesgo, paso a paso', 'mapaBtn': 'Ver lo que dice la ley',
        'rotulos': ('Qué dice la ley', 'Los rangos, cada uno con su artículo'),
        'cont': [
            {'ico': '🏛️', 'tit': 'La empresa responde penalmente', 'txt': 'Solo por un catálogo de delitos',
             'etq': '%s · %s. El catálogo federal está en el %s' % (con('pj-responsabilidad'), art('pj-responsabilidad'), art('pj-catalogo')), 'est': 'oficial'},
            {'ico': '🛡️', 'tit': 'Lo que cambia el compliance', 'txt': 'Atenúa ' + lee('pj-atenuante'),
             'etq': 'Con un órgano de control permanente, anterior al hecho. Atenúa, no exime · %s' % art('pj-atenuante'), 'est': 'oficial'},
            {'ico': '💰', 'tit': 'Lavado de dinero', 'txt': lee('orpi-pena'),
             'etq': 'El rango de la ley; la pena la fija un juez. Los días multa no se pasan a pesos · %s' % art('orpi-pena'), 'est': 'oficial'},
            {'ico': '🧾', 'tit': 'Facturas de operaciones inexistentes', 'txt': lee('efos-pena'),
             'etq': 'Para quien las expide o las vende y para quien las compra. El rango de la ley, no un pronóstico · %s' % art('efos-pena'), 'est': 'oficial'},
            {'ico': '📈', 'tit': 'Defraudación fiscal, escalón más alto', 'txt': lee('defraudacion-pena-iii'),
             'etq': 'Si es calificada, la pena aumenta %s (%s). El rango de la ley, no un pronóstico · %s'
                    % (lee('defraudacion-calificada'), art('defraudacion-calificada'), art('defraudacion-pena-iii')), 'est': 'oficial'},
            {'ico': '💼', 'tit': 'Cohecho: también para quien da', 'txt': lee('cohecho-pena-mayor'),
             'etq': '%s. El rango de la ley, no un pronóstico; los días multa no se pasan a pesos · %s' % (con('cohecho-particular'), art('cohecho-pena-mayor')), 'est': 'oficial'},
            {'ico': '🔎', 'tit': 'Contribuyentes en la lista 69-B del SAT', 'v': sat['total'], 'f': 'entero', 'txt': n(sat['total']),
             'etq': ('Operación: renglones del listado del SAT, corte del %s. Estar en la lista es una señal para revisar, nunca una acusación' % b(sat['corte'])),
             'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Las penas del fraude, en pesos de hoy', 'txt': 'Pendiente',
             'etq': 'Están escritas en «veces el salario» y no se pasan a pesos ni a UMA. %s' % b(_pend(p_fraude)['responsable']), 'est': 'pendiente', 'pend': p_fraude},
            {'ico': '⏳', 'tit': 'Cuántas empresas han sido procesadas', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(p_sent)['que']), b(_pend(p_sent)['responsable'])), 'est': 'pendiente', 'pend': p_sent},
        ],
        'serieTit': 'El máximo de prisión que escribe la ley, delito por delito',
        'serieTxt': ('En años, el tope del rango de cada artículo, para las personas. No es un pronóstico ni se suma: la pena la fija un juez dentro del rango, '
                     'caso por caso, y una acusación no es una condena. El fraude no va en la lista: sus penas están en «veces el salario» y siguen pendientes.'),
        'serie': [{'k': k, 'v': tope(i), 'tx': lee(i), 'sub': '%s · %s' % (con(i), art(i)), 'est': b(D(i)['estado']), 'url': url(i)} for i, k in prision],
        'rastroTit': 'Lo que le pueden imponer a la empresa, y por cuánto tiempo',
        'rastroEst': 'oficial',
        'rastro': [{'k': con(i), 'v': tope(i), 'tx': lee(i), 'sub': '%s. Es el límite de la ley: lo gradúa un juez' % art(i), 'url': url(i), 'est': b(D(i)['estado'])}
                   for i in empresa],
        'fuentes': _fu([('%s (%s)' % (f['nombre'], f['publicacion']), f['url']) for f in B['fuentes'].values()]
                       + [('%s, corte del %s' % (sat['fuente'], sat['corte']), sat['url'])]),
        'acciones': [
            {'txt': 'Leer cada riesgo, con sus penas y sus citas textuales', 'href': pr.ARCHIVO},
            {'txt': 'Buscar el RFC de un proveedor en la lista 69-B del SAT', 'href': pr.H['efos'][0]},
            {'txt': 'Simular mi caso ante la ley antilavado: umbrales, organigrama y multas', 'href': pr.H['pld'][0]},
            {'txt': 'Preguntarle al Auditor: ¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?',
             'href': _chat('¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?')},
        ],
        '_ruta': (pr.ARCHIVO, 'Explora los riesgos', 'Cada pena y cada sanción, riesgo por riesgo, con su artículo y su cita textual', 'Leer cada riesgo',
                  pr.H['efos'][0], 'La lista del artículo 69-B del SAT: busca un RFC y lee su situación, que es una señal para revisar', 'Buscar un RFC'),
    }


# ---------------------------------------------------------------- Dietas, aguinaldo y bonos en la Cámara de Diputados (id: congreso-remuneraciones)
def _congreso():
    import notas_diciembre as nd
    import pendientes
    d = nd._dip_base()               # la dieta, el aguinaldo y el ISR que cubre la Cámara: de la base, comprobados en el texto de su documento
    N0 = nd.diputados_bono_diciembre()
    nota = nd.AL_MOMENTO_PAG % N0['id']
    cur = d['curules']
    p0 = lambda v: b('$' + format(v, ',.0f'))
    p2 = lambda v: b('$' + format(v, ',.2f'))
    mill = lambda v: b('$%s millones' % format(v / 1e6, ',.1f'))
    enmill = lambda v: round(v / 1e6, 1)
    manual, anexo, cpeum = [b(f['nombre']) for f in N0['fuentes'][:3]]
    dias = b(str(nd.AGUI_DIAS))
    limpia = lambda c: b(re.sub(r'^\(\d+\)\s*', '', c).rstrip('.'))   # la nota del anexo, sin su número de llamada: sigue siendo su texto
    n_isr, n_perc = limpia(nd.P_ISR_N), limpia(nd.P_2025)
    doc = d['dieta'] + d['agui']     # lo documentado de diciembre: dieta neta + aguinaldo bruto del anexo
    bono, bono_total = nd.BONO_DIP, nd.BONO_DIP * cur
    prensa_total = nd.DIC_PRENSA_MIL * 1000 * cur
    if bono_total != nd.COSTO_RED_MILL * 1e6:
        raise SystemExit('auditorias_base.py: el bono que circula por las curules ya no da el costo que circula: vuelve a cotejar la nota')
    mil_red, mil_prensa, costo_red = b(str(nd.DIC_RED_MIL)), b(str(nd.DIC_PRENSA_MIL)), b(str(nd.COSTO_RED_MILL))
    pend = [p['id'] for p in pendientes.recolectar() if p['id'].startswith('red-%s-' % N0['id'])]
    p_bono = [i for i in pend if _pend(i)['responsable'] == nd.FALTA_BONO]
    if len(p_bono) != 1:
        raise SystemExit('auditorias_base.py: el pendiente del bono de los diputados ya no es el de la nota: vuelve a cotejarla')
    p_bono = p_bono[0]
    apoyos = [s for s in N0['sigue'] if 'asistencia legislativa' in s['que']]
    if len(apoyos) != 1:
        raise SystemExit('auditorias_base.py: la nota del bono ya no dice que falta el monto de los apoyos')
    sin_monto = 'Sin monto'
    return {
        'que': ('Circuló que las y los diputados «se aprobaron un bono navideño» de más de %s mil pesos, con un costo de %s millones. Son dos cuentas mezcladas, y '
                'ninguna de las dos cifras es un dato de la plataforma: son lo que circuló. Lo que sí consta en documentos: el Manual de remuneraciones de la Cámara '
                'fija la dieta neta mensual en %s y el «%s»; el Presupuesto pone ese aguinaldo en %s por curul y agrega %s como «%s»: el impuesto del aguinaldo lo '
                'cubre la Cámara, no quien lo recibe. El propio anexo aclara: «%s». Dieta neta más aguinaldo dan %s por curul en diciembre (cuenta nuestra, con el '
                'aguinaldo bruto). Nada de eso se aprobó en diciembre. Lo que no se mezcla: la prensa llega a unos %s mil pesos por persona sumando la dieta, el '
                'aguinaldo, los apoyos de asistencia legislativa y de atención ciudadana y un bono extra de %s; esa suma no es «un bono». Y los %s millones son solo '
                'ese bono extra multiplicado por las %s curules, no el costo de todo lo que la misma frase le atribuye a cada quien. Lo que falta: el bono extra no '
                'aparece en el Manual ni en el Presupuesto, cuyo anexo trae sin monto las percepciones extraordinarias, la gratificación de fin de año y la ayuda '
                'para despensa del puesto. Solo lo reporta la prensa. No decimos que sea ilegal: decimos que falta el acuerdo que lo autorizó y el contrato. Los '
                'apoyos tampoco están en el Manual, y su monto no se toma de la prensa. La Constitución cuenta los bonos como remuneración y ordena que «%s».'
                % (mil_red, costo_red, p2(d['dieta']), b(nd.M_AGUI), p0(d['agui']), p0(d['isr']), n_isr, n_perc, p2(doc), mil_prensa, p0(bono),
                   costo_red, n(cur), b(nd.C_127V))),
        'quien': ('La Cámara de Diputados aprueba cada año el Presupuesto de Egresos, con el anexo de la remuneración de sus propias curules, y publica su Manual de '
                  'remuneraciones en el Diario Oficial. Sus órganos de gobierno y su Comité de Administración autorizan el gasto interno: a la Cámara le toca '
                  'publicar el acuerdo y el contrato de cualquier percepción adicional. La Auditoría Superior de la Federación revisa su Cuenta Pública. La '
                  'Constitución fija cuántas curules hay y manda que las remuneraciones y sus tabuladores sean públicos.'),
        'falta': '%s %s.' % (_falta([p_bono]), b(apoyos[0]['que'])),
        'pendiente_id': p_bono,
        'mapaTit': 'Las cuentas de diciembre, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '💵', 'tit': 'Dieta neta mensual', 'txt': p2(d['dieta']), 'etq': manual, 'est': 'oficial'},
            {'ico': '🧾', 'tit': 'Aguinaldo por curul', 'txt': p0(d['agui']),
             'etq': '%s: %s días de la dieta bruta, según el Manual. Es bruto, y el anexo aclara: «%s»' % (anexo, dias, n_perc), 'est': 'oficial'},
            {'ico': '🏛️', 'tit': 'El impuesto del aguinaldo, que cubre la Cámara', 'txt': p0(d['isr']),
             'etq': '%s, que lo anota así: «%s»' % (anexo, n_isr), 'est': 'oficial'},
            {'ico': '📄', 'tit': 'Remuneración total anual neta del puesto', 'txt': p0(d['neto']), 'etq': anexo, 'est': 'oficial'},
            {'ico': '➕', 'tit': 'Lo documentado de diciembre, por curul', 'txt': p2(doc),
             'etq': 'Operación: %s de dieta neta más %s de aguinaldo bruto. No incluye apoyos ni el bono que circuló' % (p2(d['dieta']), p0(d['agui'])), 'est': 'derivado'},
            {'ico': '👥', 'tit': 'El aguinaldo de todas las curules', 'txt': mill(d['agui'] * cur),
             'etq': 'Operación: %s × %s curules (%s). Aparte, el impuesto que cubre la Cámara: %s' % (p0(d['agui']), n(cur), cpeum, mill(d['isr'] * cur)), 'est': 'derivado'},
            {'ico': '🔍', 'tit': 'Percepciones extraordinarias en el anexo', 'txt': sin_monto,
             'etq': '%s: trae sin monto las percepciones extraordinarias, la gratificación de fin de año y la ayuda para despensa' % anexo, 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'El bono extra que circuló', 'txt': p0(bono),
             'etq': 'Es la cifra de la prensa, no un dato de la plataforma, y no decimos que sea ilegal. ' + b(_pend(p_bono)['responsable']), 'est': 'pendiente', 'pend': p_bono},
        ],
        'serieTit': 'Lo que el Presupuesto le asigna a una curul en el año',
        'serieTxt': ('Renglones del %s, en pesos por curul. No se suman entre sí: el sueldo base y el aguinaldo son brutos y forman parte de la remuneración '
                     'total, que el anexo da neta. Ninguna barra es de lo que circuló.' % anexo),
        'serie': [
            {'k': 'Remuneración total anual neta', 'v': d['neto'], 'tx': p0(d['neto']), 'sub': 'Todo lo que el anexo le asigna al puesto en el año, después de impuestos',
             'est': 'oficial', 'url': nd.PEF_2026},
            {'k': 'Sueldo base anual (la dieta, bruta)', 'v': d['base'], 'tx': p0(d['base']), 'sub': 'Antes de impuestos', 'est': 'oficial', 'url': nd.PEF_2026},
            {'k': 'Aguinaldo', 'v': d['agui'], 'tx': p0(d['agui']), 'sub': '%s días de la dieta bruta, según el Manual' % dias, 'est': 'oficial', 'url': nd.PEF_2026},
            {'k': 'Impuesto del aguinaldo, que cubre la Cámara', 'v': d['isr'], 'tx': p0(d['isr']), 'sub': 'El anexo lo anota como «%s»' % n_isr,
             'est': 'oficial', 'url': nd.PEF_2026},
        ],
        'rastroTit': 'Cuatro cuentas por todas las curules, que no son la misma',
        'rastroEst': 'derivado',
        'rastro': [
            {'k': 'Documento: el aguinaldo de las %s curules' % n(cur), 'v': enmill(d['agui'] * cur), 'tx': mill(d['agui'] * cur),
             'sub': 'Operación: %s × %s. Aguinaldo bruto del anexo' % (p0(d['agui']), n(cur)), 'url': nd.PEF_2026, 'est': 'derivado'},
            {'k': 'Documento: el impuesto de ese aguinaldo, que cubre la Cámara', 'v': enmill(d['isr'] * cur), 'tx': mill(d['isr'] * cur),
             'sub': 'Operación: %s × %s' % (p0(d['isr']), n(cur)), 'url': nd.PEF_2026, 'est': 'derivado'},
            {'k': 'Lo que circuló: el bono extra que reporta la prensa', 'v': enmill(bono_total), 'tx': mill(bono_total),
             'sub': 'Cuenta sobre una cifra de prensa, no un dato de la plataforma: %s × %s. Falta el acuerdo y el contrato' % (p0(bono), n(cur)),
             'url': nd.GACETA, 'est': 'pendiente'},
            {'k': 'Lo que circuló: todo diciembre, según la suma de la prensa', 'v': enmill(prensa_total), 'tx': mill(prensa_total),
             'sub': ('Cuenta sobre una cifra de prensa, no un dato de la plataforma: $%s mil × %s. Mezcla dieta, aguinaldo, apoyos y el bono: no es «un bono»'
                     % (mil_prensa, n(cur))), 'url': nd.GACETA, 'est': 'pendiente'},
        ],
        'fuentes': _fu([(f['nombre'], f['url']) for f in N0['fuentes'][:3]]
                       + [('Pendiente: el acuerdo que autorizó el bono y su contrato, en la Gaceta Parlamentaria', nd.GACETA)]),
        'acciones': [
            {'txt': 'Leer el cotejo completo de lo que circuló, afirmación por afirmación', 'href': nota},
            {'txt': 'Comparar tu sueldo con el de una diputación, con cada cifra en su documento', 'href': 'herramienta-calculadora-compara.html'},
            {'txt': 'Ver el Poder Legislativo en datos: cuántos son, cómo se eligen y cuánto cuesta', 'href': 'datos-poder-legislativo.html'},
            {'txt': 'Preguntarle al Auditor: ¿Cuánto gana un diputado?', 'href': _chat('¿Cuánto gana un diputado?')},
        ],
        '_ruta': ('herramienta-calculadora-compara.html', 'Explora los números', 'Tú contra ellos: tu sueldo frente al de una diputación, con la dieta del Manual y el anexo del Presupuesto',
                  'Abrir la comparación', nota, 'El cotejo de lo que circuló: cada afirmación con su resultado y con quién debe el documento', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- El Poder Judicial: presupuesto, fideicomisos y cuentas
def _judicial():
    import asistente_judicial as aj
    import gestion_judicial as gj
    import pendientes
    import troncales
    d = pendientes.db()
    T = aj.judicial(d)['t']                     # los temas del chat: cada cifra con su estado, su operación y su documento
    pje = gj.chequeo(d)                         # lo ejercido por cada poder judicial estatal; comprueba el censo contra la base
    R = troncales.Base(d).N('ramo-03')
    r03 = d['poderes']['ramos2026']['judicial']
    F = aj._fuentes_base(d)
    pres, corte, fid, ges, gest, rez = (T[k] for k in ('presupuesto', 'scjn_gasto', 'fideicomisos', 'gestion', 'gestion_estados', 'rezago'))
    if pres['ci'][0]['v'] != R['v']:
        raise SystemExit('auditorias_base.py: el Ramo %s de la pestaña Números ya no es el del tema del Poder Judicial' % r03['ramo'])
    pend = ['judicial-fideicomisos-monto', 'judicial-rezago-civil', 'judicial-tiempos-juzgados']
    if [f['p'] for f in fid['fu'] if f.get('p')] != pend[:1]:
        raise SystemExit('auditorias_base.py: el pendiente de los fideicomisos judiciales ya no es el del tema: vuelve a cotejarlo')
    preg = '¿Cuántos asuntos resuelve el Poder Judicial?'
    banco = json.load(open(os.path.join(os.path.dirname(os.path.abspath(aj.__file__)), 'preguntas_auditor.json'), encoding='utf-8'))['preguntas']
    if preg not in {p.get('q') for p in banco}:
        raise SystemExit('auditorias_base.py: «%s» ya no está en el banco del Auditor' % preg)
    m = re.search(r'\d{4}', rez['ci'][0]['etq'])
    if not m:
        raise SystemExit('auditorias_base.py: el tema del rezago ya no dice el año del censo')
    anio_c = b(m.group())                       # el año que mide el censo del INEGI
    mill = lambda v: b(aj._mdp(v))              # pesos de la base → «$… millones», como los dice el tema
    mm = lambda v: b('$%s millones' % format(v, ',.1f'))   # millones del censo, tal como los publica
    num = lambda v: b(gj._n(v))
    op = lambda f: b(f['op'])
    recorte = mill(r03['proyecto'] - r03['aprobado'])
    ramo = 'Ramo %s' % b(r03['ramo'])
    est_i, est_c = gj.EST_TOTAL[0], gj.EST_TOTAL[1]
    est_g = sum(pje[a] for a in sorted(pje))
    orden = ('oaj', 'scjn', 'tepjf')

    def organo(k):
        ing, egr, _ = gj.FED[k]
        g = gj.PRES_FED[k]
        return {'k': gj.FED_NOMBRE[k], 'v': round(g * 1e6 / egr), 'tx': '%s por asunto' % b(gj._pesos(g * 1e6 / egr)),
                'sub': 'Ejerció %s en %s; le entraron %s asuntos y resolvió o concluyó %s. Operación: lo ejercido ÷ los asuntos que salieron'
                       % (mm(g), anio_c, num(ing), num(egr)), 'est': 'derivado', 'url': gj.URL}

    return {
        'que': ('Para %s, la Cámara de Diputados le aprobó al Poder Judicial de la Federación %s (%s). Había pedido %s, así que le recortaron %s, y %s se va %s. '
                'Aprobado no es ejercido: lo que de verdad se gastó se lee en la Cuenta Pública. De la Suprema Corte sí hay un corte: llevaba %s de su presupuesto '
                'modificado (%s). Los fideicomisos: la reforma judicial ordenó, en su transitorio décimo, extinguir los que no estuvieran previstos en una ley y '
                'entregar su dinero a la Tesorería de la Federación, y en ese mismo transitorio fijó la liquidación de quienes dejaron el cargo por no ser electos; '
                'desde entonces la Constitución prohíbe crear otros (%s). Consta lo de la Corte: %s %s. Del antiguo Consejo de la Judicatura Federal no hay un '
                'informe equivalente, y sigue pendiente. El dinero va junto a lo que se resolvió con él, con lo que cada órgano le reportó al INEGI de %s: a los '
                'juzgados y tribunales federales les entraron %s asuntos y salieron %s; con lo que ejercieron, salen %s %s. Es una división nuestra para comparar, '
                'no lo que cuesta un juicio: el presupuesto paga todo el órgano y un asunto resuelto puede ser una sentencia o un desechamiento. En los %s poderes '
                'judiciales de los estados fueron %s %s; esa proporción no es el rezago: como ingresada se cuenta toda demanda, también la que se desecha. El rezago que el '
                'censo publica completo es el penal: %s %s. Son cifras de órganos: aquí no se califica a ninguna persona juzgadora.'
                % (b(R['y']), b(R['v']), b(R['fu']['tx']), mill(r03['proyecto']), recorte, b(pres['ci'][1]['v']), b(pres['ci'][1]['etq']),
                   b(corte['ci'][0]['v']) + ' ejercido', b(corte['fu'][0]['que']).lower(), b(fid['fu'][1]['que']).split('(')[1].rstrip(')'),
                   b(fid['ci'][0]['v']), b(fid['ci'][0]['etq']), anio_c, num(gj.FED['oaj'][0]), num(gj.FED['oaj'][1]), b(ges['ci'][0]['v']), b(ges['ci'][0]['etq']),
                   n(len(gj.EST)), b(gest['ci'][0]['v']), b(gest['ci'][0]['etq']), b(rez['ci'][0]['v']), b(rez['ci'][0]['etq']))),
        'quien': ('La Cámara de Diputados aprueba el presupuesto del Poder Judicial de la Federación. Lo administra el Órgano de Administración Judicial, que '
                  'sustituyó al Consejo de la Judicatura Federal, y el Tribunal de Disciplina Judicial investiga y sanciona a su personal. La Suprema Corte y el '
                  'Tribunal Electoral ejercen cada uno su parte. Los fideicomisos extintos se entregan a la Tesorería de la Federación, y cada órgano debe '
                  'informarlo en el Diario Oficial. Los asuntos que entran y salen los reporta cada órgano de sí mismo al INEGI, en su censo de impartición de '
                  'justicia; a los poderes judiciales de los estados les aprueba el dinero su propio congreso. La Auditoría Superior de la Federación revisa la '
                  'Cuenta Pública del Poder Judicial de la Federación.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'El dinero del Poder Judicial y lo que resolvió con él, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '🏛️', 'tit': 'Presupuesto aprobado al Poder Judicial de la Federación', 'txt': b(R['v']),
             'etq': '%s; %s, aprobado para %s. Aprobado no es ejercido' % (b(R['fu']['tx']), ramo, b(R['y'])), 'est': R['e']},
            {'ico': '📉', 'tit': 'Lo que le recortaron a su proyecto', 'txt': recorte,
             'etq': 'Operación: %s. Es lo pedido menos lo aprobado, no un ahorro' % op(pres['fu'][1]), 'est': pres['fu'][1]['e']},
            {'ico': '👥', 'tit': 'Lo que se va en sueldos y prestaciones', 'txt': b(pres['ci'][1]['v']),
             'etq': '%s. Operación: %s' % (b(pres['fu'][2]['que']), op(pres['fu'][2])), 'est': pres['ci'][1]['e']},
            {'ico': '🧾', 'tit': 'Lo que llevaba ejercido la Suprema Corte', 'txt': b(corte['ci'][0]['v']),
             'etq': '%s. Operación: %s. «Ejercido» es la palabra de la Corte: no es lo mismo que pagado' % (b(corte['fu'][0]['que']), op(corte['fu'][1])),
             'est': corte['ci'][0]['e']},
            {'ico': '🏦', 'tit': 'Fideicomisos de la Suprema Corte, ya extintos', 'txt': b(fid['ci'][0]['v']),
             'etq': '%s. %s' % (b(fid['ci'][0]['etq']), b(aj.SCJN_FID_DOF['tx'])), 'est': fid['ci'][0]['e']},
            {'ico': '➗', 'tit': 'Dinero por asunto resuelto en los juzgados federales', 'txt': b(ges['ci'][0]['v']),
             'etq': ('Operación: %s, con lo ejercido y lo resuelto en %s. No es lo que cuesta un juicio: el presupuesto paga todo el órgano y, en el federal, también la defensoría pública. Sirve para comparar'
                     % (op(ges['ci'][0]), anio_c)), 'est': ges['ci'][0]['e']},
            {'ico': '⚖️', 'tit': 'Lo que concluyeron los poderes judiciales de los estados', 'txt': '%s de cada %s' % (b(gest['ci'][0]['v']), n(100)),
             'etq': ('%s, en %s. Operación: %s ÷ %s × %s. No es el rezago: como ingresada se cuenta toda demanda, también la que se desecha'
                     % (b(gest['ci'][0]['etq']), anio_c, num(est_c), num(est_i), n(100))), 'est': gest['ci'][0]['e']},
            {'ico': '📈', 'tit': 'El rezago penal, el único que se publica completo', 'txt': b(rez['ci'][0]['v']),
             'etq': '%s; %s. En los estados se cuenta a cada persona procesada, no cada expediente' % (b(rez['ci'][0]['etq']), b(rez['ci'][2]['v'] + ' ' + rez['ci'][2]['etq'])),
             'est': rez['ci'][0]['e']},
            {'ico': '⏳', 'tit': 'Los fideicomisos del antiguo Consejo de la Judicatura', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(pend[0])['que']), b(_pend(pend[0])['responsable'])), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'Cómo se reparte el presupuesto del Poder Judicial de la Federación',
        'serieTxt': ('Lo aprobado a cada unidad del %s para %s, en millones de pesos. Es lo que se autorizó gastar, no lo que se gastó; lo que pidió cada una '
                     'va debajo de su barra.' % (ramo, b(R['y']))),
        'serie': [{'k': b(pendientes.limpio(u['nombre'])), 'v': round(u['aprobado'] / 1e6, 1), 'tx': mill(u['aprobado']),
                   'sub': 'Su proyecto pedía %s' % mill(u['proyecto']), 'est': r03['estado'], 'url': F['PEF']['url']}
                  for u in sorted(r03['unidades'], key=lambda u: (-u['aprobado'], u['id']))],
        'rastroTit': 'El dinero junto a lo que se resolvió con él, órgano por órgano',
        'rastroEst': 'derivado',
        'rastro': [organo(k) for k in orden] + [
            {'k': 'Poderes judiciales de los estados, juntos', 'v': round(est_g * 1e6 / est_c), 'tx': '%s por asunto' % b(gj._pesos(est_g * 1e6 / est_c)),
             'sub': 'Ejercieron %s en %s; les entraron %s asuntos y concluyeron %s. No es lo que cuesta un juicio: es una división para comparar'
                    % (mm(est_g), anio_c, num(est_i), num(est_c)), 'est': 'derivado', 'url': gj.URL}],
        'fuentes': _fu([(R['fu']['tx'], R['fu']['url']), (F['COG']['tx'], F['COG']['url']), (corte['fu'][0]['fu']['tx'], corte['fu'][0]['fu']['url']),
                        (aj.SCJN_FID_DOF['tx'], aj.SCJN_FID_DOF['url']), (fid['fu'][1]['fu']['tx'], fid['fu'][1]['fu']['url']), (gj.CENSO, gj.URL),
                        (rez['fu'][4]['fu']['tx'], rez['fu'][4]['fu']['url']),
                        ('Pendiente: %s' % _pend(pend[0])['que'], _pend(pend[0])['enlace'])]),
        'acciones': [
            {'txt': 'Ver a los poderes judiciales estado por estado en el Planisferio', 'href': 'planisferio.html?d=judicial'},
            {'txt': 'Leer lo que cuesta y lo que resuelve cada órgano, con el censo del INEGI', 'href': gj.PAGINA},
            {'txt': 'Leer el presupuesto y lo que pasó con los fideicomisos, con cada documento', 'href': aj.PAGINA_DE['fideicomisos'][0]},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (gj.PAGINA, 'Explora los números', 'Lo que cuesta y lo que resuelve el Poder Judicial: asuntos, rezago y tiempos, junto al dinero de cada órgano',
                  'Ver las cifras', aj.PAGINA_DE['fideicomisos'][0],
                  'El presupuesto del Poder Judicial: lo aprobado, en qué se va y los fideicomisos, cada cifra con su documento', 'Leer el presupuesto'),
    }


# ---------------------------------------------------------------- El semáforo de deuda de estados y municipios (Sistema de Alertas)
def _semaforo():
    import integrar_expedientes as ie
    import pendientes
    import sistema_alertas as sa
    d = pendientes.db()
    S = sa.carga()                               # los límites, con la huella de sus tres documentos revisada
    LE, LM = S['entidades_federativas'], S['municipios']
    FS = S['fuentes']
    color = {v[0]: k for k, v in sa.NIVELES.items()}            # Verde → sostenible…
    orden = sorted(sa.NIVELES, key=lambda k: list(sa.NIVELES).index(k))
    campo = (('i1', 'deudaIld'), ('i2', 'deudaSd'), ('i3', 'deudaOcp'))
    E = sorted((e for e in d['estados'] if e.get('deudaSd') is not None), key=lambda e: e['abbr'])
    NM = sorted((e for e in d['estados'] if e.get('deudaSd') is None), key=lambda e: e['abbr'])
    if not E or len({e['deudaFuente'] for e in E}) != 1:
        raise SystemExit('auditorias_base.py: los estados medidos por el Sistema de Alertas ya no tienen una sola evaluación')
    eval_e = b(E[0]['deudaFuente'])
    # El color lo da Hacienda; el rango de cada indicador es nuestro, con el límite del Acuerdo.
    por_color = {k: [e for e in E if color[e['semaforoDeuda']] == k] for k in orden}
    rng = {i: {r: [e for e in E if sa.rango('e', i, e[c]) == r] for r in ('bajo', 'medio', 'alto')} for i, c in campo}
    repro = [e for e in E if sa.nivel_de(*[sa.rango('e', i, e[c]) for i, c in campo]) == color[e['semaforoDeuda']]]
    if len(repro) != len(E):
        raise SystemExit('auditorias_base.py: la regla del Reglamento ya no reproduce el color de algún estado: corre sistema_alertas.py --prueba')
    # Los municipios: se cuentan del archivo que escribe anclar_deuda_municipios.py y se comparan con su resumen.
    M = sa._mun_sda()
    c = M['campos']
    js, j1, j2, j3 = (c.index(k) for k in ('sem', 'ildPct', 'sdPct', 'ocpPct'))
    sem = {1: 'sostenible', 2: 'observacion', 3: 'elevado'}
    filas = [M['m'][k] for k in sorted(M['m'])]
    mun = {k: [r for r in filas if sem.get(r[js]) == k] for k in orden}
    medidos = [r for r in filas if r[js] in sem]
    sin = [r for r in filas if r[js] not in sem]
    R = M['resumen']
    if (len(filas), len(medidos), len(sin)) != (R['inscritos'], R['medidos'], R['sinInfo']) or \
            [len(mun[k]) for k in orden] != [R['verde'], R['amarillo'], R['rojo']]:
        raise SystemExit('auditorias_base.py: los municipios del Sistema de Alertas no dan el resumen de su archivo')
    hueco = [r for r in medidos if sa.nivel_de(sa.rango('m', 'i1', r[j1]), sa.rango('m', 'i2', r[j2]), sa.rango('m', 'i3', r[j3])) is None]
    rpu_t = open(os.path.join(sa.RAIZ, 'assets', 'auditor', 'data', 'deuda-rpu.js'), encoding='utf-8').read()
    rpu = json.loads(rpu_t[rpu_t.index('{'):rpu_t.rindex('}') + 1])['meta']
    pend = ['deuda-municipios']
    preg = '¿Cuáles son los rangos del semáforo del Sistema de Alertas?'
    banco = json.load(open(os.path.join(sa.RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8'))['preguntas']
    if preg not in {p.get('q') for p in banco}:
        raise SystemExit('auditorias_base.py: «%s» ya no está en el banco del Auditor' % preg)

    pct = lambda v: b(sa._pct(v))
    lim = lambda x, r: b(x[r]['texto'])
    nom = lambda k: sa.NIVELES[k][0].lower()                      # verde, amarillo, rojo
    cuantos = lambda L, uno, varios: '%s %s' % (n(len(L)), uno if len(L) == 1 else varios)
    lista = lambda L: ', '.join(L[:-1]) + (' y ' if len(L) > 1 else '') + L[-1]
    ild = sorted(E, key=lambda e: (e['deudaIld'], e['abbr']))
    colores_e = lista(['%s en %s (%s)' % (n(len(por_color[k])), nom(k), sa.NIVELES[k][1].lower()) for k in orden if por_color[k]])
    colores_m = lista(['%s en %s' % (n(len(mun[k])), nom(k)) for k in orden])
    saldo = sum(e['deuda'] for e in E)
    porque = b(NM[0]['deudaFuente'].split('). ', 1)[1].split(': ', 1)[1]).rstrip('.') if NM else ''   # lo que la base dice de quien no se mide
    no_mide = ('%s no se mide: %s; no es un pendiente ni una calificación. ' % (lista([e['name'] for e in NM]), porque.split(': ')[0])) if NM else ''
    hueco_tx = b(sa.HUECO)[0].lower() + sa.HUECO[1:]
    fdoc = lambda k: '%s, DOF %s' % (FS[k]['titulo'], sa._fecha(FS[k]['dof']))

    def ind(ico, tit, i, x, cola):
        r = rng[i]
        vals = sorted(e[dict(campo)[i]] for e in E)
        return {'ico': ico, 'tit': tit, 'txt': '%s en rango bajo' % cuantos(r['bajo'], 'estado', 'estados'),
                'etq': ('%s en rango medio y %s en rango alto. Límites: bajo %s; medio %s; alto %s (%s). Entre los medidos va de %s a %s. '
                        'Operación: la cifra de Hacienda comparada con el límite del Acuerdo. %s'
                        % (n(len(r['medio'])), n(len(r['alto'])), lim(x, 'bajo'), lim(x, 'medio'), lim(x, 'alto'), b(x['articulo']), pct(vals[0]), pct(vals[-1]), cola)),
                'est': 'derivado'}

    def barra(e):
        return {'k': b(e['name']), 'v': e['deudaIld'], 'tx': pct(e['deudaIld']),
                'sub': 'Hacienda le dio %s · saldo: %s · lo que pagó de deuda: %s de sus ingresos de libre disposición'
                       % (nom(color[e['semaforoDeuda']]), _mdp(e['deuda']), pct(e['deudaSd'])), 'est': 'oficial', 'url': ie.SDA_PAGINA}

    extremos = ild[-6:][::-1] + ild[:6][::-1] if len(ild) > 12 else ild[::-1]
    return {
        'que': ('El Sistema de Alertas de la Secretaría de Hacienda mide con tres indicadores a los gobiernos que tienen deuda inscrita en el Registro Público Único '
                'y les da un color. Su evaluación más reciente de los estados es esta: %s. Midió a %s: %s. %sEl color lo da Hacienda. El rango de cada indicador '
                'lo ponemos nosotros, al comparar su cifra oficial con el límite que la propia Secretaría publicó en el Diario Oficial; ningún límite sale de otro '
                'lado. Y el verde junta a estados muy distintos: la deuda frente a los ingresos de libre disposición va de %s en %s a %s en %s, y el rango bajo es '
                '%s. Además, %s en rango medio por lo que %s de deuda y %s por sus obligaciones de corto plazo, y conservan su color porque así resulta de la regla '
                'del Reglamento. De los municipios, Hacienda midió a %s de los %s con deuda inscrita: %s; %s no entregaron información suficiente y no tienen color. '
                'Un rango alto o un color rojo es una señal para revisar, nunca un pronóstico de que ese gobierno dejará de pagar, y el semáforo no califica a nadie: '
                'mide la deuda inscrita frente al dinero del que se dispone, y lo que se debe por otras vías no entra. Su saldo no se suma ni se compara con el del '
                'Registro Público Único crédito por crédito (saldo al %s): son cortes distintos. La regla tiene un hueco, y no lo rellenamos: %s'
                % (eval_e, cuantos(E, 'estado', 'estados'), colores_e, no_mide, pct(ild[0]['deudaIld']), b(ild[0]['name']), pct(ild[-1]['deudaIld']),
                   b(ild[-1]['name']), lim(LE[0], 'bajo'), cuantos(rng['i2']['medio'], 'estado está', 'estados están'),
                   'paga' if len(rng['i2']['medio']) == 1 else 'pagan', n(len(rng['i3']['medio'])), n(len(medidos)), n(len(filas)), colores_m,
                   n(len(sin)), b(rpu['corteTxt']), hueco_tx)),
        'quien': ('La Secretaría de Hacienda y Crédito Público lleva el Registro Público Único, donde los estados y los municipios inscriben sus financiamientos, '
                  'y publica el Sistema de Alertas con la información que cada gobierno le entrega. La propia Secretaría fijó en el Diario Oficial los límites de '
                  'los rangos. Con el nivel que resulta, la Ley de Disciplina Financiera le fija a cada gobierno un techo de financiamiento neto; la deuda la autoriza el congreso de cada '
                  'estado y la contrata su gobierno o su ayuntamiento. Un municipio que no entrega su información se queda sin medición.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'Del indicador al color, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué dicen los documentos', 'Las cifras, cada una con su estado'),
        'cont': [
            {'ico': '🏛️', 'tit': 'Estados que midió Hacienda', 'txt': cuantos(E, 'estado', 'estados'),
             'etq': '%s. %s' % (eval_e, ('%s no se mide: %s' % (lista([e['name'] for e in NM]), porque))
                                if NM else 'Midió a todas las entidades'), 'est': 'oficial'},
            {'ico': '🛡️', 'tit': 'El color que les dio', 'txt': '%s en %s' % (n(len(por_color[orden[0]])), nom(orden[0])),
             'etq': ('%s; %s en %s y %s en %s. El color lo da Hacienda, y junta en un mismo color a estados muy distintos'
                     % (sa.NIVELES[orden[0]][1], n(len(por_color[orden[1]])), nom(orden[1]), n(len(por_color[orden[2]])), nom(orden[2]))), 'est': 'oficial'},
            ind('🔎', 'Indicador uno: deuda frente a ingresos de libre disposición', 'i1', LE[0], 'El rango es nuestro; la cifra, de Hacienda'),
            ind('💵', 'Indicador dos: lo que se paga de deuda', 'i2', LE[1], 'Con el primer indicador en rango bajo, uno solo de los otros dos en rango medio no cambia el color'),
            ind('🧾', 'Indicador tres: corto plazo, proveedores y contratistas', 'i3', LE[2], 'Una cifra negativa quiere decir que la caja es mayor que esas obligaciones'),
            {'ico': '⚖️', 'tit': 'La regla, al pie de la letra', 'txt': '%s de %s' % (n(len(repro)), n(len(E))),
             'etq': ('estados cuyo color sale de aplicar la regla a sus tres rangos. Operación: los tres rangos de cada estado, pasados por la regla del Reglamento '
                     'y comparados con el color de Hacienda. %s En ese caso %s; su color es el que publicó Hacienda'
                     % (b(sa.HUECO), 'cae %s' % cuantos(hueco, 'municipio medido', 'municipios medidos') if len(hueco) == 1 else 'caen %s' % cuantos(hueco, 'municipio medido', 'municipios medidos'))),
             'est': 'derivado'},
            {'ico': '💰', 'tit': 'Deuda y obligaciones de los estados medidos', 'txt': _mdp(saldo),
             'etq': ('Operación: suma de los saldos de %s. No se suma ni se compara con el Registro Público Único crédito por crédito, que tiene otro corte (%s)'
                     % (cuantos(E, 'estado', 'estados'), b(rpu['corteTxt']))), 'est': 'derivado'},
            {'ico': '🏦', 'tit': 'Municipios que midió Hacienda', 'txt': '%s de %s' % (n(len(medidos)), n(len(filas))),
             'etq': ('%s: %s. Sus límites son otros: en deuda, bajo %s y alto %s (%s)'
                     % (b(M['fuente']), colores_m, lim(LM[0], 'bajo'), lim(LM[0], 'alto'), b(LM[0]['articulo']))), 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'Municipios con deuda inscrita y sin medición', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(pend[0])['que']), b(_pend(pend[0])['responsable'])), 'est': 'pendiente', 'pend': pend[0]},
        ],
        'serieTit': 'El mismo color, deudas muy distintas',
        'serieTxt': ('La deuda de cada estado como porcentaje de sus ingresos de libre disposición, según Hacienda: los que más y los que menos. '
                     'El rango bajo es %s y el alto, %s; cuál rango le toca a cada cifra es una comparación nuestra. No es una calificación ni un orden de mejor a peor: '
                     'dice cuánto pesa la deuda inscrita frente al dinero libre.' % (lim(LE[0], 'bajo'), lim(LE[0], 'alto'))),
        'serie': [barra(e) for e in extremos],
        'rastroTit': 'Los municipios con deuda inscrita, por el color que les dio Hacienda',
        'rastroEst': 'oficial',
        'rastro': [{'k': '%s: %s' % (sa.NIVELES[k][0], sa.NIVELES[k][1].lower()), 'v': len(mun[k]), 'tx': cuantos(mun[k], 'municipio', 'municipios'),
                    'sub': 'Un color es una señal para revisar, no un pronóstico de impago' if k != orden[0] else 'El verde también junta a municipios muy distintos',
                    'url': M['pagina'], 'est': 'oficial'} for k in orden] + [
                   {'k': 'Sin color: no entregaron información suficiente', 'v': len(sin), 'tx': cuantos(sin, 'municipio', 'municipios'),
                    'sub': b(_pend(pend[0])['responsable']), 'url': M['pagina'], 'est': 'pendiente'}],
        'fuentes': _fu([(E[0]['deudaFuente'], ie.SDA_PAGINA), (M['fuente'], M['pagina']), (fdoc('reglamento'), FS['reglamento']['url']),
                        (fdoc('acuerdo_entidades'), FS['acuerdo_entidades']['url']), (fdoc('acuerdo_municipios'), FS['acuerdo_municipios']['url']),
                        ('%s, saldo al %s' % (rpu['fuente'], rpu['corteTxt']), rpu['pagina']),
                        ('Pendiente: %s' % _pend(pend[0])['que'], _pend(pend[0])['enlace'])]),
        'acciones': [
            {'txt': 'Ver la deuda estado por estado, y municipio por municipio, en el Planisferio', 'href': 'planisferio.html?d=deuda'},
            {'txt': 'Todo lo de la dimensión de deuda, página por página', 'href': 'planisferio-dim-deuda.html'},
            {'txt': 'Leer las leyes de la deuda en los tres niveles de gobierno', 'href': 'marco-legal-tres-niveles.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('planisferio.html?d=deuda', 'Explora los números', 'La deuda en el Planisferio: cada estado con sus tres indicadores, sus rangos y el color que le dio Hacienda',
                  'Abrir el mapa', 'planisferio-dim-deuda.html', 'La dimensión de deuda: el Sistema de Alertas, a quién le debe cada gobierno y las reglas de su deuda',
                  'Ver las páginas'),
    }


# ---------------------------------------------------------------- El impuesto predial, municipio por municipio
def _predial():
    import cc_predial as cp
    import notas_diciembre as nd
    import pendientes
    import seo
    M = cp.MUNICIPIOS
    N0 = nd.ley_catastral_predial()         # llama a _cat(): las citas y lo que la ley NO dice (CAT_AUSENTES) siguen en su texto
    nota = nd.AL_MOMENTO_PAG % N0['id']
    anio = b(str(cp.ANIO))
    g = lambda v: b('%g' % v)               # una tasa o un porcentaje, como lo guarda la base
    limpio = lambda s: b(pendientes.limpio(s))

    # --- los conteos: todos se cuentan de MUNICIPIOS y de ESPERA
    ents = seo._predial_ents()              # la misma cuenta de la descripción del simulador (de más a menos; el empate, por nombre)
    por_ent = {}
    for m in M:
        por_ent.setdefault(m['ent'], []).append(m)
    orden = sorted(por_ent, key=lambda e: (-len(por_ent[e]), cp.ENTIDADES[e]))
    if [cp.ENTIDADES[e] for e in orden] != ents:
        raise SystemExit('auditorias_base.py: las entidades del predial ya no se cuentan como en seo._predial_ents()')
    leyes = {}
    for m in M:
        leyes.setdefault(m['sha256'], []).append(m)
    comunes = sorted((v for v in leyes.values() if len(v) > 1), key=lambda v: (-len(v), v[0]['ent']))
    en_comun = sum(len(v) for v in comunes)
    rangos = [m for m in M if len(m['tramos']) > 1]
    millar = [m for m in M if m.get('tarifa') == 'millar']
    if len(rangos) + len(millar) != len(M) or any(len(m['tramos']) > 1 for m in millar):
        raise SystemExit('auditorias_base.py: hay un municipio del predial que no cobra ni por rangos ni con una tasa al millar: vuelve a leer esta entrada')
    minimo = [m for m in M if m.get('minimo')]
    pronto = [m for m in M if m['pronto']]
    con_rec = [m for m in M if m.get('recargo')]
    sin_rec = len(M) - len(con_rec)
    tasas = sorted({m['recargo']['pct'] for m in con_rec})
    espera = cp.ESPERA
    esp_noms = ', '.join(sorted(b(e['nombre']) for e in espera.values()))

    def uno(nombre):
        x = [m for m in M if m['nombre'] == nombre]
        if len(x) != 1 or not x[0].get('recargo'):
            raise SystemExit('auditorias_base.py: %s ya no trae sus recargos del predial como estaban: vuelve a leer esta entrada' % nombre)
        return x[0]
    tij, cue = uno('Tijuana'), uno('Cuernavaca')
    if not tij['recargo'].get('anual') or not cue['recargo'].get('cfm') or 'facultad' not in cue.get('pronto_nota', ''):
        raise SystemExit('auditorias_base.py: los recargos de Tijuana o los estímulos de Cuernavaca cambiaron en la base: vuelve a leer esta entrada')

    # --- los pendientes: las leyes que faltan (falta de la plataforma) y el calendario de la ley catastral
    P_LEYES = 'leyes-municipales'
    p_cat = [p['id'] for p in pendientes.recolectar() if p['id'].startswith('red-%s-' % N0['id'])]
    if len(p_cat) != 1:
        raise SystemExit('auditorias_base.py: el pendiente del cotejo de la ley catastral ya no es uno solo: vuelve a cotejar la nota')
    p_cat = p_cat[0]
    ley_cat = b(N0['cotejo'][0]['fuente'])

    def nom_ley(m):
        return b(m.get('ley_corta') or m['ley'])

    def ley_de(v):
        """Cómo se rige el predial en una entidad: una sola ley para todos sus municipios cotejados, o cada uno con la suya."""
        if len({m['sha256'] for m in v}) == 1 and len(v) > 1:
            return 'Una sola ley fija la tarifa para todos: %s' % nom_ley(v[0])
        if len(v) == 1:
            return '%s: %s, %s' % (b(v[0]['nombre']), nom_ley(v[0]), b(v[0]['art_tarifa']))
        return 'Cada municipio con su propia Ley de Ingresos de %s' % anio

    # --- el descuento del primer plazo de pago anticipado, en la primera ley cotejada de cada entidad (en el orden de la base)
    primeras, vistos = [], set()
    for m in M:
        if m['ent'] not in vistos and m['pronto']:
            vistos.add(m['ent'])
            primeras.append(m)

    def barra_desc(m):
        p = m['pronto'][0]
        pct = round((1 - p['f']) * 100, 2)
        sub = '%s (%s, %s)' % (b(p['et']), nom_ley(m), b(p['art']))
        if m is cue:
            sub += '. La ley dice que el ayuntamiento «podrá conceder» este estímulo: es una facultad, no un derecho'
        comun = len(leyes[m['sha256']])
        k = ('%s: la misma ley para sus %s cotejados' % (cp.ENTIDADES[m['ent']], n(comun))) if comun > 1 else '%s, %s' % (b(m['nombre']), cp.ENTIDADES[m['ent']])
        return {'k': k, 'v': pct, 'tx': '%s %% de descuento' % g(pct), 'sub': sub,
                'url': m['url'], 'est': 'oficial'}

    return {
        'que': ('No existe «el predial de México»: existe el de cada municipio. La Constitución deja a cada ayuntamiento proponer a su congreso local las '
                'cuotas, las tarifas y las tablas de valores, y por eso la cuenta cambia de un lugar a otro. La plataforma tiene cotejadas, con su documento y '
                'su artículo, las reglas de %s de %s municipios y alcaldías en %s entidades. %s cobran por rangos de valor (una cuota fija más un factor '
                'sobre el excedente) y %s con una tasa al millar; %s traen además una cuota mínima. No son %s leyes distintas: %s municipios comparten una ley '
                'o un código estatal que fija la tarifa para todos. Los descuentos y los recargos son de la ley de cada uno, nunca una regla general: %s '
                'escriben un descuento por pagar el año por adelantado, y en Cuernavaca la ley dice que el ayuntamiento «podrá conceder» ese estímulo, que es '
                'una facultad y no un derecho. En recargos, Tijuana escribe %s %% por mes o fracción (%s) y Cuernavaca %s %% (%s). Otras %s leyes se leyeron y '
                'quedaron en espera, porque escriben su tasa o su cobranza de forma ambigua y una ley ambigua no se interpreta. Sobre la ley catastral que circula: no trae '
                'tasas, tarifas ni cuotas, pero manda a los catastros «%s»; que no cambie la tasa no quiere decir que no cambie el recibo, y la ley no dice '
                'que vaya a subir ni cuánto. Nada de esto es un recibo ni un avalúo: el adeudo oficial lo da la tesorería de tu municipio, y el predial del '
                'año que viene no se calcula hasta cotejar su ley.'
                % (anio, n(len(M)), n(len(ents)), n(len(rangos)), n(len(millar)), n(len(minimo)), n(len(M)), n(en_comun), n(len(pronto)),
                   g(tij['recargo']['pct']), b(tij['recargo']['art']), g(cue['recargo']['pct']), b(cue['recargo']['art']), n(len(espera)), b(nd.CAT_CART))),
        'quien': ('El ayuntamiento propone y el congreso de su estado aprueba, cada año, la Ley de Ingresos del municipio y sus tablas de valores de suelo y '
                  'construcción; en algunas entidades la tarifa la fija una ley o un código estatal para todos sus municipios, y en la Ciudad de México cobra '
                  'la Tesorería de la Ciudad, no la alcaldía. El catastro anota la superficie y el valor de cada predio, que son la base del cobro. La tesorería '
                  'municipal cobra, aplica los descuentos y los recargos de su ley y es la única que da el adeudo oficial. La ley catastral encarga a la Agencia '
                  'de Transformación Digital y Telecomunicaciones publicar el calendario de sus plataformas, y a los congresos locales, adecuar sus leyes. '
                  'El cotejo de cada ley y las cuentas son de Auditavisión.'),
        'falta': ('%s Además, %s leyes se leyeron completas y quedaron en espera porque no se pueden calcular sin interpretarlas (%s): la ficha de cada '
                  'municipio lo dice, con el motivo. En %s de los municipios cotejados la plataforma todavía no calcula los recargos, porque los fija otra '
                  'ley que falta cotejar o porque su ley no deja calcularlos sin interpretarla: ahí el adeudo se pide a la tesorería.'
                  % (_falta([P_LEYES, p_cat]), n(len(espera)), esp_noms, n(sin_rec))),
        'pendiente_id': P_LEYES,
        'mapaTit': 'El predial, ley por ley', 'mapaBtn': 'Ver la cuenta',
        'rotulos': ('Qué está cotejado', 'Los conteos, cada uno con su estado'),
        'cont': [
            {'ico': '📄', 'tit': 'Municipios y alcaldías con su ley cotejada', 'v': len(M), 'f': 'entero', 'txt': n(len(M)),
             'etq': 'en %s entidades, con las leyes de %s. Operación: conteo de los municipios que el simulador ya calcula, cada uno con su ley, su huella y '
                    'el artículo de cada cifra' % (n(len(ents)), anio), 'est': 'derivado'},
            {'ico': '🏛️', 'tit': 'Leyes y códigos distintos que los rigen', 'v': len(leyes), 'f': 'entero', 'txt': n(len(leyes)),
             'etq': 'Operación: conteo de documentos distintos, por su huella. %s'
                    % '; '.join('%s rige a %s en %s' % (nom_ley(v[0]), n(len(v)), cp.ENTIDADES[v[0]['ent']]) for v in comunes), 'est': 'derivado'},
            {'ico': '📈', 'tit': 'Cobran por rangos de valor', 'v': len(rangos), 'f': 'entero', 'txt': n(len(rangos)),
             'etq': 'tarifa progresiva: a cada rango del valor fiscal o catastral le toca una cuota fija más un factor sobre el excedente. '
                    'Operación: conteo de los que traen más de un rango', 'est': 'derivado'},
            {'ico': '➗', 'tit': 'Cobran con una tasa al millar', 'v': len(millar), 'f': 'entero', 'txt': n(len(millar)),
             'etq': 'una sola tasa sobre el valor del predio; %s de los %s cotejados traen además una cuota mínima en su ley. Operación: conteo'
                    % (n(len(minimo)), n(len(M))), 'est': 'derivado'},
            {'ico': '💵', 'tit': 'Con descuento por pago anticipado en su ley', 'v': len(pronto), 'f': 'entero', 'txt': n(len(pronto)),
             'etq': 'en los otros %s la ley cotejada no lo trae, lo que no quiere decir que no exista: puede fijarlo otra ley que falta cotejar. '
                    'Cada descuento es de la ley de su municipio, con sus fechas y condiciones' % n(len(M) - len(pronto)), 'est': 'derivado'},
            {'ico': '⚖️', 'tit': 'Con recargos que ya se pueden calcular', 'v': len(con_rec), 'f': 'entero', 'txt': n(len(con_rec)),
             'etq': 'la tasa por mes que escribe cada ley va de %s %% a %s %%, según el municipio; no hay una tasa general. En los otros %s el adeudo se '
                    'pide a la tesorería' % (g(tasas[0]), g(tasas[-1]), n(sin_rec)), 'est': 'derivado'},
            {'ico': '🔎', 'tit': 'Leyes leídas que quedaron en espera', 'v': len(espera), 'f': 'entero', 'txt': n(len(espera)),
             'etq': 'escriben su tasa o su cobranza de forma ambigua, y una ley ambigua no se interpreta para sacar una tasa: %s' % esp_noms,
             'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Las leyes de los demás municipios', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_LEYES)['que']), b(_pend(P_LEYES)['responsable'])), 'est': 'pendiente', 'pend': P_LEYES},
            {'ico': '⏳', 'tit': 'El calendario de la ley catastral', 'txt': 'Pendiente',
             'etq': b(_pend(p_cat)['porque']), 'est': 'pendiente', 'pend': p_cat},
        ],
        'serieTit': 'Hasta dónde llega el cotejo: municipios y alcaldías por entidad',
        'serieTxt': ('Cuántos municipios y alcaldías de cada entidad tienen su ley cotejada en la plataforma. No mide quién cobra más ni qué estado cumple '
                     'mejor: mide el avance de nuestro cotejo. Donde una sola ley estatal fija la tarifa, cotejarla cubre a todos sus municipios; donde cada '
                     'municipio tiene su Ley de Ingresos, se avanza de una en una. Lo que falta es falta de la plataforma, no del municipio.'),
        'serie': [{'k': cp.ENTIDADES[e], 'v': len(por_ent[e]), 'tx': '%s con ley cotejada' % n(len(por_ent[e])), 'sub': ley_de(por_ent[e]),
                   'url': por_ent[e][0]['url'], 'est': 'derivado'} for e in orden],
        'rastroTit': 'El descuento del primer plazo de pago anticipado que escribe cada ley: la primera cotejada de cada entidad, no una regla general',
        'rastroEst': 'oficial',
        'rastro': [barra_desc(m) for m in primeras],
        'fuentes': _fu([('%s, %s' % (nom_ley(v[0]), b(v[0]['art_tarifa'])), v[0]['url']) for v in comunes]
                       + [('%s, %s' % (b(m['ley']), b(m['recargo']['art'])), m['url']) for m in (tij, cue)]
                       + [(ley_cat, nd.LGFACR),
                          ('Pendiente: %s (%s)' % (b(_pend(P_LEYES)['que']), b(_pend(P_LEYES)['enlace_txt'])), _pend(P_LEYES)['enlace'])]),
        'acciones': [
            {'txt': 'Hacer la cuenta de tu municipio en el simulador del predial, con su ley', 'href': 'herramienta-calculadora-predial.html'},
            {'txt': 'Leer el cotejo de la ley catastral, afirmación por afirmación', 'href': nota},
            {'txt': 'Ver el predial junto a la venta de un inmueble, en la Estación Ciudadana y Patrimonial', 'href': 'herramienta-calculadora.html#patrimonio'},
            {'txt': 'Preguntarle al Auditor: Simulador del impuesto predial', 'href': _chat('Simulador del impuesto predial')},
        ],
        '_ruta': ('herramienta-calculadora-predial.html', 'Explora los números',
                  'El simulador del predial: la tarifa, los descuentos y los recargos que escribe la ley de tu municipio, con el artículo de cada cifra', 'Abrir el simulador',
                  nota, 'El cotejo de la ley catastral: lo que dice, lo que no dice y lo que falta por publicarse', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- Obras y concesiones con alerta ambiental: quién las paga y quién vigila
def _obras():
    import am_basura
    import gestion_ambiental as ga
    import pendientes
    d = pendientes.db()
    O = am_basura.OBRAS_MAPA                 # cada proyecto con quién lo paga, su alerta y el estado de su permiso, tal como está en la base
    u_profepa, FA = ga.chequeo(d)            # los cuadres de los Informes de la PROFEPA; devuelve su unidad del ramo ambiental
    T = ga.temas(d)['t']
    PR = d['ambiente']['presupuesto']
    limpio = lambda s: b(pendientes.limpio(s))
    pesos = lambda v: _mdp(v / 1e6)

    # --- los proyectos: todos los conteos se cuentan de OBRAS_MAPA
    pub = [m for m in O if m['paga'] == 'publico']
    priv = [m for m in O if m['paga'] == 'privado']
    if len(pub) + len(priv) != len(O):
        raise SystemExit('auditorias_base.py: hay un proyecto del mapa ambiental que no dice quién lo paga')
    mia = [m for m in O if m['miaEst'] == 'pendiente']
    con_costo = [m for m in pub if m.get('realMdp')]
    costo = sum(m['realMdp'] for m in con_costo)                      # la misma suma del mapa ambiental: solo el gasto público
    con_exp = [m for m in O if am_basura.EXPEDIENTE.get(m['id']) and m.get('asfEst') == 'derivado']
    if any(m['paga'] != 'publico' for m in con_exp):
        raise SystemExit('auditorias_base.py: un proyecto privado trae expediente de la ASF: vuelve a leer esta entrada')
    aclarar = sum(m['asfMdp'] for m in con_exp)
    tipos = []
    for m in O:
        if m['tipoNom'] not in tipos:
            tipos.append(m['tipoNom'])
    por_tipo = ', '.join('%s en «%s»' % (n(sum(1 for m in O if m['tipoNom'] == t)), b(t.lower())) for t in tipos)
    P_MIA = 'ambiente-0'
    n_mia0 = sum(1 for m in mia if m['miaPend'] == P_MIA)
    p_priv = sorted({m['miaPend'] for m in priv if m.get('miaPend')})
    noms_priv = ' y '.join(limpio(m['nombre']) for m in priv)

    # --- quien vigila: la PROFEPA, con las cifras de sus propios Informes de Actividades
    den, fgr = ga.DEN[-1], ga.FGR[-1]
    anio = b(str(den[0]))
    multas_n, multas_m = ga.MULTAS_IND_2024
    if fgr[0] != den[0] or not _plano(T['multas']['h']).startswith('En %d' % den[0]) or ga._m(multas_m) not in _plano(T['multas']['h']):
        raise SystemExit('auditorias_base.py: las multas y las denuncias de la PROFEPA ya no son del mismo informe: vuelve a leer esta entrada')
    informe = ga.INF[den[0]]
    P_REZ, P_COBRO, P_FGR, P_INF = ga.PEND_REZ['p'], ga.PEND_COBRO['p'], ga.PEND_FGR['p'], ga.PEND_2025['p']
    rez = ga.REZ_1923['pendientes']
    rez_txt = b(_pend(P_REZ)['porque'])
    if format(rez, ',') not in rez_txt:
        raise SystemExit('auditorias_base.py: el rezago de la PROFEPA ya no es el de su ficha del Registro: vuelve a leer esta entrada')
    rez_frase = rez_txt.split('. ')[0] + '.'

    def unidad(ur):
        x = [u for u in PR['unidades'] if u['ur'] == ur]
        if len(x) != 1:
            raise SystemExit('auditorias_base.py: el ramo ambiental ya no trae la unidad %s' % ur)
        return x[0]
    vigilan = sorted([u_profepa, unidad('G00'), unidad('F00')], key=lambda u: (-u['aprobado'], u['nombre']))
    asea = unidad('G00')
    que_hace = {u_profepa['ur']: 'Inspecciona, atiende las denuncias populares y sanciona',
                'G00': 'Evalúa y vigila los proyectos del sector hidrocarburos',
                'F00': 'Cuida las áreas naturales protegidas'}

    def barra_asf(m):
        return {'k': limpio(m['nombre']), 'v': m['asfMdp'], 'tx': '%s por aclarar' % _mdp(m['asfMdp']),
                'sub': '%s Por aclarar no es un daño probado ni una sanción' % b(m['asfTxt']), 'url': m['exp'], 'est': 'derivado'}

    return {
        'que': ('La base sigue %s proyectos por su huella ambiental: %s. Lo primero es separar quién paga. %s son gasto público, del presupuesto federal o de '
                'una empresa del Estado; %s, inversión privada (%s), que se dice con su nombre y sin monto, porque no hay un documento oficial que lo dé. Solo '
                'el gasto público se suma: %s en los %s proyectos públicos que tienen su costo en la base, cada uno en pesos de su año. Una alerta ambiental es '
                'una señal para revisar, no una sanción: describe el ecosistema que toca la obra y lo que conviene preguntar. El documento que debería responder sigue pendiente '
                'en los %s: en %s es la manifestación de impacto ambiental o su resolutivo, que la plataforma aún no integra, y eso no prueba que la obra no lo '
                'tenga. Un permiso, una concesión o un comodato tampoco son, por sí mismos, una irregularidad. La Auditoría Superior de la Federación dejó %s por aclarar en los expedientes de %s de esos proyectos; un monto por aclarar '
                'no es un daño probado. Del otro lado está quien vigila. La PROFEPA tiene aprobados %s; en %s recibió %s denuncias populares, investigó %s y '
                'turnó %s a otra autoridad, y ese año impuso %s multas en la inspección industrial por %s. Pero imponer no es cobrar: su informe no dice cuánto '
                'se pagó. Tampoco dice cuántos procedimientos quedaron sin resolver, ni en qué terminaron sus %s denuncias ante la Fiscalía. Lo que la '
                'institución anuncia se coteja contra sus propias tablas, y lo que no publica se queda como pendiente, con su nombre.'
                % (n(len(O)), por_tipo, n(len(pub)), n(len(priv)), noms_priv, _mdp(costo), n(len(con_costo)), n(len(mia)), n(n_mia0), _mdp(aclarar), n(len(con_exp)),
                   pesos(u_profepa['aprobado']), anio, n(den[1]), n(den[3]), n(den[2]), n(multas_n), b(ga._m(multas_m)), n(fgr[1]))),
        'quien': ('La SEMARNAT evalúa la manifestación de impacto ambiental de cada proyecto y emite su resolutivo; en el sector hidrocarburos lo hace la ASEA, la '
                  'agencia ambiental de ese sector. La PROFEPA inspecciona, atiende las denuncias populares, impone las sanciones y puede denunciar ante '
                  'la Fiscalía General de la República; la sanción la decide la autoridad, no una alerta. La Auditoría Superior de la Federación revisa el gasto '
                  'federal de las obras públicas, no la inversión privada. La Cámara de Diputados aprueba el presupuesto de quienes vigilan. Quién paga cada '
                  'proyecto, las sumas y los conteos son lectura de Auditavisión sobre esos documentos.'),
        'falta': '%s %s' % (_falta([P_MIA, P_COBRO, P_REZ, P_FGR, P_INF]),
                            ' '.join('%s %s.' % (b(_pend(i)['porque']), b(_pend(i)['responsable']).rstrip('.')) for i in p_priv)),
        'pendiente_id': P_MIA,
        'mapaTit': 'Quién paga y quién vigila, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en la base', 'Los proyectos y quien los vigila'),
        'cont': [
            {'ico': '📄', 'tit': 'Proyectos con alerta ambiental en la base', 'v': len(O), 'f': 'entero', 'txt': n(len(O)),
             'etq': '%s. Operación: conteo de los proyectos del mapa ambiental. Una alerta es una señal para revisar, no una sanción' % por_tipo,
             'est': 'derivado'},
            {'ico': '🏛️', 'tit': 'De gasto público', 'v': len(pub), 'f': 'entero', 'txt': n(len(pub)),
             'etq': 'se pagan con el presupuesto federal o con el de una empresa del Estado. Operación: conteo', 'est': 'derivado'},
            {'ico': '💼', 'tit': 'De inversión privada', 'v': len(priv), 'f': 'entero', 'txt': n(len(priv)),
             'etq': ' '.join('%s. %s' % (limpio(m['nombre']), b(m['pagaTxt'])) for m in priv) + ' No se suma con el gasto público', 'est': 'derivado'},
            {'ico': '➕', 'tit': 'Costo de los proyectos de gasto público', 'txt': _mdp(costo),
             'etq': 'Operación: suma del costo real, o del gasto reportado, de los %s proyectos públicos que lo traen en la base, cada uno en pesos de su año; los otros %s no '
                    'tienen su costo en un documento integrado' % (n(len(con_costo)), n(len(pub) - len(con_costo))), 'est': 'derivado'},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF', 'txt': _mdp(aclarar),
             'etq': 'Operación: suma de lo que la ASF dejó por aclarar en los expedientes de %s proyectos de gasto público. '
                    'Por aclarar no es un daño probado' % n(len(con_exp)), 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'Permiso ambiental sin integrar', 'txt': '%s de %s' % (n(len(mia)), n(len(O))),
             'etq': 'En %s falta la manifestación de impacto ambiental o su resolutivo; en los demás, el documento que la base señala en su ficha. %s'
                    % (n(n_mia0), b(_pend(P_MIA)['porque'])), 'est': 'pendiente', 'pend': P_MIA},
            {'ico': '🛡️', 'tit': 'Presupuesto aprobado a la PROFEPA', 'txt': pesos(u_profepa['aprobado']),
             'etq': '%s, Ramo %s; pagado al %s: %s. A la ASEA, que vigila los hidrocarburos: %s'
                    % (b(FA['PEF']['corto']), b(PR['ramo']), b(PR['pagado2026']['corte']), pesos(u_profepa['pagado']), pesos(asea['aprobado'])),
             'est': 'oficial'},
            {'ico': '⚖️', 'tit': 'Multas que impuso en la inspección industrial', 'txt': b(ga._m(multas_m)),
             'etq': '%s multas en %s (%s). Imponer no es cobrar: el informe no dice cuánto se pagó, se impugnó o se conmutó'
                    % (n(multas_n), anio, b(informe['tx'])), 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'Cuánto de esas multas se cobró', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_COBRO)['que']), b(_pend(P_COBRO)['responsable'])), 'est': 'pendiente', 'pend': P_COBRO},
        ],
        'serieTit': 'Quien vigila: el presupuesto aprobado a tres órganos ambientales',
        'serieTxt': ('Lo que la Cámara de Diputados aprobó a los tres órganos del ramo ambiental que inspeccionan, evalúan o resguardan, en millones de '
                     'pesos. Es el dinero para vigilar todo el país, no estos proyectos: no dice cuántas inspecciones se hicieron en cada obra. '
                     'Del rezago de la PROFEPA, el Registro de pendientes anota: %s' % rez_frase),
        'serie': [{'k': limpio(u['nombre']), 'v': round(u['aprobado'] / 1e6, 1), 'tx': pesos(u['aprobado']),
                   'sub': '%s · pagado al %s: %s' % (que_hace[u['ur']], b(PR['pagado2026']['corte']), pesos(u['pagado'])),
                   'est': 'oficial', 'url': FA['PEF']['url']} for u in vigilan],
        'rastroTit': 'Lo que la ASF dejó por aclarar, proyecto por proyecto (solo gasto público)',
        'rastroEst': 'derivado',
        'rastro': [barra_asf(m) for m in sorted(con_exp, key=lambda m: (-m['asfMdp'], m['id']))],
        'fuentes': _fu([(informe['tx'], informe['url']), (ga.LGEEPA['tx'], ga.LGEEPA['url']), (FA['PEF']['doc'], FA['PEF']['url']),
                        (FA['AV2T2026']['doc'], FA['AV2T2026']['url']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_MIA)['que']), 'portal de la SEMARNAT'), _pend(P_MIA)['enlace']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_COBRO)['que']), b(_pend(P_COBRO)['enlace_txt'])), _pend(P_COBRO)['enlace'])]),
        'acciones': [
            {'txt': 'Ver los proyectos con alerta ambiental, uno por uno, con quién los paga', 'href': 'herramienta-ambiente.html#mapa'},
            {'txt': 'Leer lo que la PROFEPA resuelve y lo que deja sin resolver, con sus informes', 'href': ga.PORTADA},
            {'txt': 'Ver las obras con alerta ambiental estado por estado, en el Planisferio', 'href': 'planisferio.html?d=ambiental'},
            {'txt': 'Preguntarle al Auditor: ¿Cuánto rezago tiene la PROFEPA?', 'href': _chat('¿Cuánto rezago tiene la PROFEPA?')},
        ],
        '_ruta': ('herramienta-ambiente.html#mapa', 'Explora los proyectos',
                  'El Observatorio Ambiental: cada proyecto con su ecosistema, su alerta, el estado de su permiso y quién lo paga', 'Abrir el Observatorio',
                  ga.PORTADA, 'La justicia ambiental: las denuncias, el rezago, las multas y lo que llega a la Fiscalía, con los informes de la PROFEPA', 'Ver los informes'),
    }


# ================================================================ Ronda 99E: la Oleada 2 (seis investigaciones más)
# Lo que estas investigaciones todavía no pueden afirmar y no tenía ficha en el Registro de pendientes. Cada uno dice por
# qué falta y a quién le toca; donde el documento puede existir y la plataforma no lo ha integrado, se dice como falta de
# la plataforma, sin culpar a nadie. Los lee pendientes.recolectar().
AU = lambda i, t: ('auditoria-%s.html' % i, 'Auditoría en imágenes · %s' % t)


def pendientes():
    import integrar_al_momento as im
    import asistente_legislativo as al
    import pendientes as pe
    import presupuesto_modulos as pm
    if pm.pef27() is not None:
        raise SystemExit('auditorias_base.py: el Presupuesto de Egresos 2027 ya tiene su decreto en la base: quita su pendiente y vuelve a leer la Oleada 2')
    el, ps, ag, pc = (AU('elecciones-2027-dinero', 'Elecciones 2027'), AU('programas-sociales-2027', 'Programas sociales'),
                      AU('agua-sequia-estados', 'Agua y sequía por estado'), AU('pemex-cfe-erario', 'Pemex y CFE'))
    return [
        {'id': 'pef-2027-decreto', 'tema': 'Presupuesto 2027',
         'que': 'El Presupuesto de Egresos de la Federación del año que viene, ramo por ramo y programa por programa',
         'porque': pe.limpio(pm.pef27_estado()) + ' Sin su decreto, la plataforma no afirma ningún monto aprobado para ese año: lo que hay del gasto es la propuesta.',
         'responsable': 'La Cámara de Diputados lo aprueba y el Ejecutivo Federal lo publica en el Diario Oficial; la plataforma no lo ha encontrado publicado',
         'enlace': 'https://dof.gob.mx/', 'enlace_txt': 'Diario Oficial de la Federación', 'aparece': [el, ps, pc]},
        {'id': 'ine-financiamiento-partidos', 'tema': 'Elecciones',
         'que': 'El financiamiento público de los partidos políticos nacionales para la elección que viene y los topes de gasto de campaña',
         'porque': ('Los fija el Consejo General del INE en sus acuerdos. La plataforma todavía no tiene archivado ninguno con su huella, así que no afirma '
                    'cuánto recibe cada partido ni cuánto puede gastar una campaña, y no toma esas cifras de la prensa.'),
         'responsable': 'Falta de la plataforma: aún no archivamos los acuerdos del Consejo General del INE', 'enlace': al.INE_PEF, 'enlace_txt': 'INE, elecciones del año que viene', 'aparece': [el]},
        {'id': 'prog-padrones-beneficiarios', 'tema': 'Programas sociales',
         'que': 'Los padrones de beneficiarios de los programas sociales: cuántas personas reciben cada apoyo',
         'porque': ('Cada dependencia publica el padrón de sus programas. La plataforma no ha integrado ninguno con su huella y su cuadre: una cifra de '
                    'beneficiarios no se toma de un anuncio ni de un informe de gobierno sin cotejar su padrón.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://www.gob.mx/bienestar', 'enlace_txt': 'Secretaría de Bienestar', 'aparece': [ps]},
        {'id': 'sequia-monitor', 'tema': 'Medio ambiente',
         'que': 'La sequía por estado y por municipio (Monitor de Sequía de México)',
         'porque': ('Lo publica el Servicio Meteorológico Nacional, de la CONAGUA. La plataforma todavía no lo integra con su huella, así que no dice qué '
                    'estados están en sequía ni desde cuándo. La disponibilidad de los acuíferos no mide la sequía: son dos mediciones distintas.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://smn.conagua.gob.mx/es/climatologia/monitor-de-sequia/monitor-de-sequia-en-mexico',
         'enlace_txt': 'Servicio Meteorológico Nacional, Monitor de Sequía', 'aparece': [ag]},
        {'id': 'cfe-deuda-financiera', 'tema': 'Empresas públicas',
         'que': 'La deuda financiera y el resultado neto de la CFE',
         'porque': ('La CFE los reporta en los estados financieros que envía a la Bolsa. La plataforma solo tiene cotejado el trimestre de Pemex: de la CFE '
                    'no afirma cuánto debe ni cuánto ganó o perdió.'),
         'responsable': pe.PLATAFORMA, 'enlace': im.BMV, 'enlace_txt': 'Bolsa Mexicana de Valores', 'aparece': [pc]},
    ] + _pendientes_o3(pe) + _pendientes_empleo()


def _pendientes_empleo():
    """Ronda 99L: lo que circuló sobre el empleo formal y no tiene documento (empleo_formal.pendientes())."""
    import empleo_formal
    return empleo_formal.pendientes()


def _pendientes_o3(pe):
    """Ronda 99G: lo que la Oleada 3 todavía no puede afirmar. Ninguno trae una cifra: dicen qué falta, por qué y dónde debe estar."""
    import fraude as fr
    import nepotismo as ne
    fa = pe.db()['ambiente']['fuentes']['PEF']   # el Presupuesto vigente, como lo cita la base (sin pasar por los contadores: leen este Registro)
    pef = {'tx': fa['doc'], 'url': fa['url']}
    sg, un, ai, nep = (AU('seguridad-guardia-nacional', 'Seguridad y Guardia Nacional'), AU('universidades-becas-asf', 'Universidades y becas'),
                       AU('aire-emisiones-transicion', 'Aire y emisiones'), AU('nepotismo-conflictos-interes', 'Nepotismo y conflictos de interés'))
    return [
        {'id': 'gn-presupuesto-desglose', 'tema': 'Seguridad',
         'que': 'El presupuesto de la Guardia Nacional: cuánto tiene aprobado y cuánto ha ejercido',
         'porque': ('El Presupuesto de Egresos lo trae por unidad responsable dentro de un ramo, no como ramo propio. La plataforma tiene integrado el '
                    'presupuesto por ramo y todavía no por unidad responsable, así que no afirma ningún monto de la Guardia Nacional ni lo toma de la prensa.'),
         'responsable': pe.PLATAFORMA, 'enlace': pef['url'], 'enlace_txt': pef['tx'], 'aparece': [sg]},
        {'id': 'sesnsp-incidencia-completa', 'tema': 'Seguridad',
         'que': 'La incidencia delictiva completa: las carpetas de investigación de todos los delitos, por estado y por año',
         'porque': ('El Secretariado Ejecutivo del Sistema Nacional de Seguridad Pública las publica en datos abiertos. La plataforma solo ha integrado, '
                    'con su huella y su cuadre, las carpetas por fraude: de homicidio, robo, extorsión y los demás delitos no afirma ninguna cifra.'),
         'responsable': pe.PLATAFORMA, 'enlace': fr._sesnsp()['url'], 'enlace_txt': 'SESNSP, datos abiertos de incidencia delictiva', 'aparece': [sg]},
        {'id': 'univ-subsidio-auditorias', 'tema': 'Educación',
         'que': 'El subsidio federal de cada universidad pública y las auditorías que la ASF les ha hecho, universidad por universidad',
         'porque': ('El subsidio va dentro del ramo de Educación Pública y cada auditoría tiene su informe individual. La plataforma tiene el ramo completo '
                    'y un solo caso cotejado con su documento: no afirma cuánto recibe cada universidad ni cuánto le han observado, y no lo toma de la prensa.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://www.asf.gob.mx/', 'enlace_txt': 'Auditoría Superior de la Federación, informes de auditoría', 'aparece': [un]},
        {'id': 'inecc-inventario-emisiones', 'tema': 'Medio ambiente',
         'que': 'El inventario nacional de emisiones: cuántas toneladas se emiten al aire y de qué sector salen',
         'porque': ('Lo elabora el Instituto Nacional de Ecología y Cambio Climático. La plataforma no lo ha integrado con su huella y su cuadre, así que '
                    'no dice cuánto se emite ni qué sector emite más: lo que tiene es el costo económico que calcula el INEGI, que es otra medición.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://www.gob.mx/inecc', 'enlace_txt': 'Instituto Nacional de Ecología y Cambio Climático', 'aparece': [ai]},
        {'id': 'aire-calidad-ciudades', 'tema': 'Medio ambiente',
         'que': 'La calidad del aire ciudad por ciudad: las mediciones de las estaciones de monitoreo',
         'porque': ('Las estaciones las operan los gobiernos locales y sus datos se reúnen en el Sistema Nacional de Información de la Calidad del Aire. La '
                    'plataforma no los ha integrado: no dice en qué ciudad se respira peor ni cuántos días se rebasó una norma.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://sinaica.inecc.gob.mx/', 'enlace_txt': 'Sistema Nacional de Información de la Calidad del Aire', 'aparece': [ai]},
        {'id': 'energia-transicion-gasto', 'tema': 'Medio ambiente',
         'que': 'Cuánto del presupuesto federal va a la transición energética y a las energías limpias, programa por programa',
         'porque': ('La base tiene el presupuesto de la Secretaría de Energía y de la SEMARNAT como ramos completos. Sin el desglose por programa, cotejado '
                    'contra el Presupuesto de Egresos, la plataforma no afirma cuánto es para transición energética ni si se cumple una meta.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://www.gob.mx/sener', 'enlace_txt': 'Secretaría de Energía', 'aparece': [ai]},
        {'id': 'nepotismo-sanciones', 'tema': 'Responsabilidades',
         'que': 'Cuántos servidores públicos han sido sancionados por nepotismo o por actuar con conflicto de interés',
         'porque': ('Las sanciones a servidores públicos las registra la Secretaría Anticorrupción y Buen Gobierno, y las faltas graves las resuelve el '
                    'tribunal. La plataforma solo tiene integrado el directorio de proveedores y contratistas sancionados, que son empresas: no afirma '
                    'cuántas sanciones hay por nepotismo ni las toma de la prensa.'),
         'responsable': pe.PLATAFORMA, 'enlace': 'https://www.gob.mx/buengobierno', 'enlace_txt': 'Secretaría Anticorrupción y Buen Gobierno', 'aparece': [nep]},
    ]


def _banco(preg):
    """Una pregunta que se ofrece debe estar en el banco del Auditor: si no, la generación se detiene."""
    if 'banco' not in _M:
        _M['banco'] = {p.get('q') for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preguntas_auditor.json'),
                                                           encoding='utf-8'))['preguntas']}
    if preg not in _M['banco']:
        raise SystemExit('auditorias_base.py: «%s» ya no está en el banco del Auditor' % preg)
    return preg


def _entero(tx):
    """El número entero de una cifra de la base escrita como texto («19,561»)."""
    return int(b(tx).replace(',', ''))


# ---------------------------------------------------------------- Elecciones: el dinero del INE y lo que falta de los partidos
def _elecciones():
    import asistente_judicial as aj
    import asistente_legislativo as al
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    T = al.legislativo(d)['t'] if al.legislativo.__code__.co_argcount else al.legislativo()['t']
    J = (aj.judicial(d) if aj.judicial.__code__.co_argcount else aj.judicial())['t']['eleccion2025']
    el = T['elecciones']
    jornada, dips, gubs, locales = el['ci'][:4]
    if 'jornada' not in jornada['etq'] or 'diputaciones' not in dips['etq'] or 'gubernaturas' not in gubs['etq'] or 'cargos locales' not in locales['etq']:
        raise SystemExit('auditorias_base.py: el tema de las elecciones ya no trae sus cuatro cifras como estaban: vuelve a leer esta entrada')
    ente = [x for x in d['inspector_federal']['entes'] if x['id'] == 'ine']
    if len(ente) != 1:
        raise SystemExit('auditorias_base.py: el INE ya no está una sola vez entre los entes federales')
    ente = ente[0]
    cp, av = ente['cp2025'], ente['av2026']
    FI = d['inspector_federal']['fuentes']
    R, KC, KP = B.N('ramo-%s' % ente['ramo']), B.K('fed-cp-ine'), B.K('fed-pef-ine')
    if R['x'] != av['aprobado'] or KC['x'] != cp['ejercido'] or KP['x'] != av['aprobado']:
        raise SystemExit('auditorias_base.py: el presupuesto del INE ya no es el mismo en la pestaña Números y en su ficha de ente')
    cif = d['auditorias_actuales']['ine-contratos']['cifras']
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']
    jud = [c for c in J['ci'] if 'presupuesto' in c['etq']]
    p_jud = [f['p'] for f in J['fu'] if f.get('p')]
    if len(jud) != 1 or p_jud != ['judicial-2025-costo']:
        raise SystemExit('auditorias_base.py: el tema de la elección judicial ya no trae su presupuesto o su pendiente: vuelve a leer esta entrada')
    a25, a26 = b(KC['y']), b(R['y'])
    corte = b(FI['av2026']['corte'])
    mm = lambda v: _mdp(v)
    P_PEF, P_PART, P_JUD = 'pef-2027-decreto', 'ine-financiamiento-partidos', p_jud[0]
    preg = _banco('¿Cuándo es la elección de 2027?')
    pag = el['ir'][0]
    ficha = 'herramienta-inspector-entes.html#ente=federal:ine'
    avance = round(av['pagado'] / av['calendarioAlCorte'] * 100, 1)

    def barra(c):
        return {'k': b(c['etq'][0].upper() + c['etq'][1:]), 'v': _entero(c['v']), 'tx': b(c['v']), 'sub': 'Operación: %s' % b(c['op']) if c.get('op') else 'Como lo publica el INE',
                'url': al.INE_PEF, 'est': c['e']}

    return {
        'que': ('La próxima jornada electoral es el %s: se renuevan las %s diputaciones federales y, en las entidades, %s gubernaturas y %s cargos locales. '
                'Organizarla le toca al INE, y su dinero sale del presupuesto federal. Para %s la Cámara de Diputados le aprobó %s; al %s había pagado %s de '
                'los %s que tenía calendarizados. En %s ejerció %s, más que su presupuesto original de %s: ese año organizó además la elección judicial, para '
                'la que su propio informe reporta %s aprobados. Por eso un año no se compara con otro sin decir qué elecciones hubo, y el presupuesto del INE '
                'no es «lo que cuesta la elección»: es el de todo el instituto en el año, con su operación de siempre. Lo que todavía no se puede afirmar es lo '
                'que más se discute. El presupuesto del año de la elección no tiene decreto publicado, así que no hay un monto aprobado para el INE ni para '
                'los partidos; y el financiamiento público de cada partido y los topes de gasto de campaña los fija el INE en acuerdos que la plataforma aún '
                'no tiene archivados. Ninguna de esas cifras se toma de la prensa. Del lado de la revisión, la Auditoría Superior de la Federación hizo %s '
                'auditorías al sector electoral en la Cuenta Pública más reciente que ha fiscalizado y dejó %s por aclarar; un monto por aclarar no es un daño probado.'
                % (b(jornada['v']), b(dips['v']), b(gubs['v']), b(locales['v']), a26, mm(av['aprobado']), corte, mm(av['pagado']), mm(av['calendarioAlCorte']),
                   a25, mm(cp['ejercido']), mm(cp['original']), b(jud[0]['v']), n(cif['asf_cp2024_auditorias']), mm(cif['asf_cp2024_por_aclarar_mdp']))),
        'quien': ('El INE organiza la elección federal y coordina las locales con los institutos de cada entidad; su Consejo General aprueba su anteproyecto '
                  'de presupuesto, el financiamiento de los partidos y los topes de campaña. La Cámara de Diputados aprueba cada año el Presupuesto de '
                  'Egresos, donde va el ramo del INE. La Secretaría de Hacienda publica lo ejercido en la Cuenta Pública y el avance trimestral. La Auditoría '
                  'Superior de la Federación revisa ese gasto, y la Unidad Técnica de Fiscalización del INE, el de los partidos. Las sumas y la lectura son de Auditavisión.'),
        'falta': _falta([P_PEF, P_PART, P_JUD]),
        'pendiente_id': P_PART,
        'mapaTit': 'El dinero de la elección, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'El presupuesto del INE y lo que falta'),
        'cont': [
            {'ico': '🗳️', 'tit': 'Jornada electoral', 'txt': b(jornada['v']),
             'etq': '%s diputaciones federales, %s gubernaturas y %s cargos locales en juego. La fecha es cuenta nuestra sobre la ley electoral: el primer domingo de junio'
                    % (b(dips['v']), b(gubs['v']), b(locales['v'])), 'est': jornada['e']},
            {'ico': '🏛️', 'tit': 'Presupuesto aprobado al INE para %s' % a26, 'txt': mm(av['aprobado']),
             'etq': '%s. Es el de todo el instituto en el año, no el costo de la elección' % b(R['fu']['tx']), 'est': R['e']},
            {'ico': '📅', 'tit': 'Pagado al %s' % corte, 'txt': mm(av['pagado']),
             'etq': 'de %s calendarizados a esa fecha (%s). Operación: pagado ÷ calendarizado = %s %%' % (mm(av['calendarioAlCorte']), b(FI['av2026']['corto']), b('%g' % avance)),
             'est': 'oficial'},
            {'ico': '📊', 'tit': 'Ejercido en %s' % a25, 'txt': mm(cp['ejercido']),
             'etq': 'contra un presupuesto original de %s y uno modificado de %s (%s). Ese año hubo además elección judicial'
                    % (mm(cp['original']), mm(cp['modificado']), b(FI['cp2025']['corto'])), 'est': KC['e']},
            {'ico': '⚖️', 'tit': 'Aprobado al INE para la elección judicial', 'txt': b(jud[0]['v']),
             'etq': '%s. Cuánto costó al final sigue pendiente' % b(aj.INE_NUMERALIA_2025['tx']), 'est': jud[0]['e']},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en el sector electoral', 'txt': mm(cif['asf_cp2024_por_aclarar_mdp']),
             'etq': '%s auditorías y %s pliegos de observaciones (%s). Por aclarar no es un daño probado'
                    % (n(cif['asf_cp2024_auditorias']), n(cif['asf_cp2024_po']), b(asf['corto'])), 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'El presupuesto del INE para el año de la elección', 'txt': 'Pendiente',
             'etq': b(_pend(P_PEF)['porque']), 'est': 'pendiente', 'pend': P_PEF},
            {'ico': '⏳', 'tit': 'El dinero de los partidos y los topes de campaña', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_PART)['que']), b(_pend(P_PART)['porque'])), 'est': 'pendiente', 'pend': P_PART},
            {'ico': '⏳', 'tit': 'Lo que costó al final la elección judicial', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_JUD)['que']), b(_pend(P_JUD)['responsable'])), 'est': 'pendiente', 'pend': P_JUD},
        ],
        'serieTit': 'El dinero del INE, de un año con elección judicial al año previo a la elección federal',
        'serieTxt': ('Lo que el INE tuvo y ejerció, en millones de pesos, según la Cuenta Pública y el avance trimestral de Hacienda. No es una tendencia: '
                     'cada año organiza elecciones distintas, y el corte del último es a medio año.'),
        'serie': [
            {'k': 'Presupuesto original de %s' % a25, 'v': cp['original'], 'tx': mm(cp['original']), 'sub': b(FI['cp2025']['corto']), 'url': FI['cp2025']['url'], 'est': 'oficial'},
            {'k': 'Ejercido en %s' % a25, 'v': cp['ejercido'], 'tx': mm(cp['ejercido']), 'sub': 'Año con elección judicial', 'url': FI['cp2025']['url'], 'est': 'oficial'},
            {'k': 'Aprobado para %s' % a26, 'v': av['aprobado'], 'tx': mm(av['aprobado']), 'sub': b(R['fu']['tx']), 'url': R['fu']['url'], 'est': 'oficial'},
            {'k': 'Pagado al %s' % corte, 'v': av['pagado'], 'tx': mm(av['pagado']), 'sub': b(FI['av2026']['corto']), 'url': FI['av2026']['url'], 'est': 'oficial'},
        ],
        'rastroTit': 'Lo que se elige en la jornada: los cargos en juego',
        'rastroEst': 'oficial',
        'rastro': [barra(c) for c in (locales, dips, gubs)],
        'fuentes': _fu([(R['fu']['tx'], R['fu']['url']), (FI['cp2025']['corto'], FI['cp2025']['url']), (FI['av2026']['corto'], FI['av2026']['url']),
                        (al.LGIPE['tx'], al.LGIPE['url']), (al.INE469['tx'], al.INE469['url']), (al.INE_PEF_DOC['tx'], al.INE_PEF_DOC['url']),
                        (aj.INE_NUMERALIA_2025['tx'], aj.INE_NUMERALIA_2025['url']), (asf['doc'], asf['url']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_PEF)['que']), b(_pend(P_PEF)['enlace_txt'])), _pend(P_PEF)['enlace'])]),
        'acciones': [
            {'txt': 'Leer qué se elige, las fechas y la ruta de la elección, con sus acuerdos', 'href': pag},
            {'txt': 'Abrir la ficha del INE: lo aprobado, lo pagado y lo que revisó la ASF', 'href': ficha},
            {'txt': 'Ver la investigación sobre el INE y sus contratos en revisión', 'href': 'auditoria-ine-contratos.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (ficha, 'Explora los números', 'La ficha del INE en el Auditor de entes: su estado de cuenta, su salud financiera y lo que la ASF dejó por aclarar', 'Abrir la ficha',
                  pag, 'La elección en documentos: qué se elige, las precampañas, las campañas y la jornada, con sus acuerdos del INE', 'Leer la ruta'),
    }


# ---------------------------------------------------------------- Programas sociales: lo ejercido, lo propuesto y lo que no se mide
def _programas():
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    MIR = d['cuentaFederal2024']['evaluacion_social_mir']
    S = d['paquete_2027']['sociales']
    if any(m['estado_montos'] != 'oficial' for m in MIR) or len(MIR) < 2:
        raise SystemExit('auditorias_base.py: los montos de los programas sociales ya no son todos oficiales: vuelve a leer esta entrada')
    TOT, R20 = B.N('soc27-total'), B.N('ramo-20')
    if round(sum(f['m'] for f in S['filas']), 1) != S['total'] or TOT['x'] != S['total']:
        raise SystemExit('auditorias_base.py: los programas de la propuesta ya no suman su total')
    a_cp = b(B.N('mir-S176')['y'])
    a_pef, a_prop = b(R20['y']), b(TOT['y'])
    sec = [s for g in d['cuenta_publica_asf']['cp2024']['grupos'] if g['grupo'] == 'Desarrollo Social' for s in g['sectores'] if s['nombre'] == 'Bienestar']
    if len(sec) != 1:
        raise SystemExit('auditorias_base.py: el sector Bienestar ya no está una sola vez en la Matriz de la ASF')
    sec = sec[0]
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']
    pesos = lambda v: _mdp(v / 1e6)
    P_RES, P_PAD, P_PEF = 'prog-resultados', 'prog-padrones-beneficiarios', 'pef-2027-decreto'
    preg = _banco('¿Cuánto cuesta la pensión de adultos mayores?')
    filas = sorted(S['filas'], key=lambda f: (-f['m'], f['n']))
    mayor = filas[0]
    grupos = {}
    for f in S['filas']:
        grupos[f['g']] = grupos.get(f['g'], 0) + f['m']
    pct_mayor = round(mayor['m'] / S['total'] * 100, 1)

    def gastado(m):
        """Lo que la Cuenta Pública dice que se gastó: el ejercido o el devengado, con su nombre (no son la misma medida)."""
        return ('ejercido', m['ejercido_mdp']) if m.get('ejercido_mdp') else ('devengado', m['devengado_mdp'])

    def barra_cp(m):
        como, v = gastado(m)
        return {'k': '%s (%s)' % (b(m['programa']), b(m['clave'])), 'v': round(v, 1), 'tx': '%s %ss' % (_mdp(v), como),
                'sub': 'Aprobado: %s. Ramo: %s. %s' % (_mdp(m['aprobado_mdp']), b(m['ramo']), b(m['fuente_montos'].split(':')[0].split(' (miles')[0])),
                'url': m['url'], 'est': m['estado_montos']}

    pension = next(m for m in MIR if m['clave'] == 'S176')
    return {
        'que': ('De los programas sociales hay tres cuentas que no se mezclan. La primera es lo que ya se gastó: la Cuenta Pública de %s, reproducida por la '
                'Auditoría Superior de la Federación, da el aprobado y lo gastado de %s programas; el mayor, la %s, tuvo %s aprobados y %s ejercidos. '
                'La segunda es lo aprobado para %s, que la base tiene por ramo y no por programa: a la Secretaría de Bienestar le tocaron %s, que es todo su '
                'presupuesto. La tercera es la propuesta para %s: los Criterios Generales de Política Económica enumeran %s programas prioritarios por %s, '
                '%s %% del PIB, y de cada cien pesos de esa lista %s serían para la %s. Es una propuesta: ese presupuesto no tiene decreto publicado, así que ningún '
                'monto está aprobado. Lo que no está en la base es justo lo que más se afirma: cuántas personas reciben cada apoyo y qué resultado tiene. Los '
                'padrones de beneficiarios no están integrados, y el propósito, la cobertura y el impacto de cada programa siguen sin cotejar; un monto gastado '
                'no dice a cuánta gente llegó ni si funcionó. De la revisión: en la Cuenta Pública de %s la ASF hizo %s auditorías al sector Bienestar, con %s '
                'pliegos de observaciones y %s por aclarar; un monto por aclarar no es un daño probado, y es de todo el sector, no de un programa.'
                % (a_cp, n(len(MIR)), b(pension['programa']), _mdp(pension['aprobado_mdp']), _mdp(pension['ejercido_mdp']), a_pef, b(R20['v']), a_prop,
                   n(len(S['filas'])), b(TOT['v']), b('%g' % S['pibPct']), b('%g' % pct_mayor), b(mayor['n']), a_cp, n(sec['auditorias']), n(sec['PO']),
                   pesos(sec['porAclarar']))),
        'quien': ('El Ejecutivo propone el presupuesto de cada programa y la Cámara de Diputados lo aprueba. La Secretaría de Bienestar opera las pensiones, y '
                  'la de Educación Pública, las becas; cada una lleva el padrón de quienes reciben el apoyo. La Secretaría de Hacienda publica lo gastado en la '
                  'Cuenta Pública. La Auditoría Superior de la Federación revisa ese gasto. La medición de resultados la coordinaba el CONEVAL, cuyas funciones '
                  'pasaron al INEGI. Los porcentajes y las sumas son cuenta de Auditavisión.'),
        'falta': _falta([P_PAD, P_RES, P_PEF]),
        'pendiente_id': P_PAD,
        'mapaTit': 'Los programas sociales, cuenta por cuenta', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'Lo gastado, lo aprobado y lo propuesto'),
        'cont': [
            {'ico': '📊', 'tit': 'Lo que se ejerció en la %s en %s' % (b(pension['programa']), a_cp), 'txt': _mdp(pension['ejercido_mdp']),
             'etq': 'de %s aprobados. %s' % (_mdp(pension['aprobado_mdp']), b(pension['fuente_montos'].split(':')[0])), 'est': pension['estado_montos']},
            {'ico': '🏛️', 'tit': 'Aprobado a la Secretaría de Bienestar para %s' % a_pef, 'txt': b(R20['v']),
             'etq': '%s. Es todo el ramo, no un programa: la base no tiene ese presupuesto programa por programa' % b(R20['fu']['tx']), 'est': R20['e']},
            {'ico': '📝', 'tit': 'Programas prioritarios en la propuesta para %s' % a_prop, 'txt': b(TOT['v']),
             'etq': '%s programas, %s %% del PIB (%s). Es la propuesta del Ejecutivo, no un monto aprobado' % (n(len(S['filas'])), b('%g' % S['pibPct']), b(TOT['fu']['tx'])),
             'est': TOT['e']},
            {'ico': '➗', 'tit': 'De cada cien pesos de esa propuesta, para la %s' % b(mayor['n']), 'txt': '%s %%' % b('%g' % pct_mayor),
             'etq': 'Operación: %s ÷ %s' % (_mdp(mayor['m']), b(TOT['v'])), 'est': 'derivado'},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en el sector Bienestar', 'txt': pesos(sec['porAclarar']),
             'etq': '%s auditorías, %s pliegos de observaciones y %s recuperados en la Cuenta Pública de %s (%s). Es de todo el sector; por aclarar no es un daño probado'
                    % (n(sec['auditorias']), n(sec['PO']), pesos(sec['recuperaciones']), a_cp, b(asf['corto'])), 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'Cuántas personas reciben cada apoyo', 'txt': 'Pendiente',
             'etq': b(_pend(P_PAD)['porque']), 'est': 'pendiente', 'pend': P_PAD},
            {'ico': '⏳', 'tit': 'Qué resultado tiene cada programa', 'txt': 'Pendiente',
             'etq': b(_pend(P_RES)['porque']), 'est': 'pendiente', 'pend': P_RES},
            {'ico': '⏳', 'tit': 'Lo aprobado para %s' % a_prop, 'txt': 'Pendiente',
             'etq': b(_pend(P_PEF)['porque']), 'est': 'pendiente', 'pend': P_PEF},
        ],
        'serieTit': 'La propuesta para %s: los programas prioritarios, de mayor a menor' % a_prop,
        'serieTxt': ('Lo que el Ejecutivo propuso para cada programa prioritario, en millones de pesos, tal como lo enumeran los Criterios Generales de '
                     'Política Económica. No es lo aprobado ni lo gastado, y no dice cuántas personas lo reciben. Por grupo: %s.'
                     % '; '.join('%s, %s' % (b(g.lower()), _mdp(v)) for g, v in sorted(grupos.items(), key=lambda x: (-x[1], x[0])))),
        'serie': [{'k': b(f['n']), 'v': f['m'], 'tx': _mdp(f['m']), 'sub': b(f['g']), 'url': TOT['fu']['url'], 'est': 'oficial'} for f in filas],
        'rastroTit': 'Lo que ya se gastó: los programas con su monto en la Cuenta Pública de %s' % a_cp,
        'rastroEst': 'oficial',
        'rastro': [barra_cp(m) for m in sorted(MIR, key=lambda m: (-gastado(m)[1], m['clave']))],
        'fuentes': _fu([(TOT['fu']['tx'], TOT['fu']['url']), (R20['fu']['tx'], R20['fu']['url'])]
                       + [('ASF, auditoría a %s (%s)' % (b(m['programa']), b(m['clave'])), m['url']) for m in MIR]
                       + [(asf['doc'], asf['url']),
                          ('Pendiente: %s (%s)' % (b(_pend(P_PAD)['que']), b(_pend(P_PAD)['enlace_txt'])), _pend(P_PAD)['enlace']),
                          ('Pendiente: %s (%s)' % (b(_pend(P_RES)['que']).split(':')[0], b(_pend(P_RES)['enlace_txt'])), _pend(P_RES)['enlace'])]),
        'acciones': [
            {'txt': 'Ver la propuesta de gasto del año que viene, programa por programa', 'href': 'numeros-paquete-2027-gasto.html'},
            {'txt': 'Leer el estado de resultados del gobierno, con sus programas sociales', 'href': 'numeros-estado-de-resultados.html'},
            {'txt': 'Ver la pobreza de cada estado junto a lo que recibe, en el Planisferio', 'href': 'planisferio.html?d=social'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('numeros-paquete-2027-gasto.html', 'Explora los números',
                  'La propuesta de gasto: los programas prioritarios con su monto, junto al resto del presupuesto', 'Abrir la propuesta',
                  'numeros-estado-de-resultados.html', 'El estado de resultados: lo aprobado y lo gastado de cada programa, con su auditoría de la ASF', 'Ver los resultados'),
    }


# ---------------------------------------------------------------- Tu nómina, el aguinaldo y el ISR: lo que dice la tarifa y lo que falta del año nuevo
def _nomina():
    import inspect
    import cc_laboral as cl
    import cc_ticket
    import fiscal_temas as ft
    import notas_diciembre as nd
    import pendientes
    d = pendientes.db()
    C = d['calculadora_civica']
    D = cl.datos(d)
    T = ft.temas()
    nd._doc('bol', nd.CITA_2027)                 # el salario mínimo anunciado sigue en el boletín de la CONASAMI, palabra por palabra
    sm, sub, tar = C['parametros']['salario_minimo'], C['parametros']['subsidio_empleo'], C['tarifa_mensual']
    if sm['general'] != nd._sm_2026() or D['sub']['tope'] != sub['tope_ingreso_mensual'] or len(tar['renglones']) != len(D['tarifa']):
        raise SystemExit('auditorias_base.py: el salario mínimo, el subsidio o la tarifa de la Calculadora ya no son los de la base fiscal: vuelve a leer esta entrada')
    # La regla del salario mínimo, tal como la dice la Calculadora Cívica (Ronda 93): no se escribe aquí de memoria.
    m = re.search(r'no se retiene ISR \((art\. [^)]+)\)[^(]*\((art\. [^)]+)\)', inspect.getsource(cc_ticket))
    if not m:
        raise SystemExit('auditorias_base.py: la Calculadora Cívica ya no dice por qué un salario mínimo no lleva retención: vuelve a leer esta entrada')
    art_isr, art_lss = b(m.group(1)), b(m.group(2))
    ag, subt = T['aguinaldo'], T['subsidio']
    ex_ag, ex_pv, ex_ptu = ag['ci'][:3]
    s_mes, s_tope = subt['ci'][:2]
    if 'aguinaldo' not in ex_ag['etq'] or 'subsidio' not in s_mes['etq'] or 'ingreso' not in s_tope['etq']:
        raise SystemExit('auditorias_base.py: los temas del aguinaldo y del subsidio ya no traen sus cifras como estaban: vuelve a leer esta entrada')
    p2 = lambda v: b('$' + format(v, ',.2f'))
    g = lambda v: b('%g' % v)
    anio = b(str(C['ejercicio'])) if str(C.get('ejercicio', '')).isdigit() else b(re.search(r'\d{4}', tar['ley']).group())
    tope = sub['tope_ingreso_mensual']
    isr_tope = round(cl.isr_tarifa(D, tope), 2)
    sub_mes = float(s_mes['v'].replace('$', '').replace(',', ''))
    ret_tope = round(isr_tope - sub_mes, 2)
    R = tar['renglones']
    obrero = [r for r in C['imss_obrero']['ramos'] if r['base'] == 'sbc']
    exced = [r for r in C['imss_obrero']['ramos'] if r['base'] != 'sbc']
    if len(exced) != 1 or R[-1]['ls'] is not None:
        raise SystemExit('auditorias_base.py: las cuotas obreras o la tarifa mensual cambiaron de forma: vuelve a leer esta entrada')
    cuota = round(sum(r['pct'] for r in obrero), 3)
    P_TAR, P_UMA, P_SM, P_SUB = 'fiscal-isr-tarifas-2027', 'fiscal-uma-2027', 'fiscal-salario-minimo-2027', 'fiscal-subsidio-empleo-2027'
    preg = _banco('¿Cuánto del aguinaldo está exento?')
    art_ag = b(ft.A('exencion-aguinaldo'))
    f_tar, f_sm, f_sub, f_ag, f_uma = (ft.fu(i)[0]['fu'] for i in ('isr-tarifa-mensual-2026', 'salario-minimo-general-2026', 'subsidio-empleo-2026',
                                                                 'exencion-aguinaldo', 'uma-2026'))

    def barra(r, k):
        hasta = ('de %s a %s al mes' % (p2(r['li']), p2(r['ls']))) if r['ls'] is not None else ('de %s al mes en adelante' % p2(r['li']))
        return {'k': 'Renglón %s: %s' % (n(k), hasta), 'v': r['pct'], 'tx': '%s %% sobre el excedente' % g(r['pct']),
                'sub': 'Cuota fija: %s. La tasa se aplica solo a lo que pasa del límite inferior, no a todo el ingreso' % p2(r['cf']),
                'url': f_tar['url'], 'est': tar['estado']}

    def exento(c, de):
        return {'k': de, 'v': float(c['v'].replace('$', '').replace(',', '')), 'tx': '%s exentos' % b(c['v']),
                'sub': '%s. La ley dice «salario mínimo» y se lee en UMA: la cuenta es nuestra' % art_ag, 'url': f_ag['url'], 'est': c['e']}

    return {
        'que': ('Lo que te descuentan del sueldo no es un porcentaje parejo: sale de una tarifa por renglones. La de %s tiene %s, y la tasa de cada uno, que va de '
                '%s %% a %s %%, se aplica solo a lo que pasa de su límite inferior, más una cuota fija; por eso subir de renglón no hace que ganes menos. A eso '
                'se le resta el subsidio para el empleo: %s al mes para quien no gana más de %s. Con esas dos piezas, a quien gana justo ese tope la tarifa le '
                'marca %s y, restado el subsidio, la retención queda en %s al mes; es una cuenta nuestra con la tarifa oficial, no tu recibo. Con un salario '
                'mínimo, que hoy es de %s diarios, la cuenta sale en cero por ley: no se retiene ISR (%s) y, si cotizas al IMSS, tu cuota la paga el patrón (%s). '
                'Arriba de eso, al Seguro Social le aportas %s %% de tu salario base de cotización, más %s %% de lo que pase de tres veces la UMA. Del aguinaldo '
                'no pagas impuesto hasta %s; lo que pase de ahí sí lo paga. Para el año que viene, la CONASAMI anunció '
                'un salario mínimo de %s diarios, pero su resolución, la UMA, la tarifa y el subsidio nuevos no estaban publicados: hasta entonces, toda cuenta '
                'del año que viene es una suposición, y aquí no se hace. Nada de esto es asesoría ni sustituye a tu recibo de nómina.'
                % (anio, n(len(R)), g(R[0]['pct']), g(R[-1]['pct']), b(s_mes['v']), b(s_tope['v']), p2(isr_tope), p2(ret_tope), p2(sm['general']), art_isr, art_lss,
                   g(cuota), g(exced[0]['pct']), b(ex_ag['v']), p2(nd.SM_2027))),
        'quien': ('El Congreso fija en la Ley del ISR cómo se calcula el impuesto, y el SAT publica cada año la tarifa actualizada en los anexos de la Resolución '
                  'Miscelánea Fiscal. Tu patrón hace la cuenta, te retiene el impuesto y las cuotas y los entera. La CONASAMI fija el salario mínimo; el INEGI, '
                  'el valor de la UMA; el Ejecutivo, por decreto, el subsidio para el empleo. El IMSS recibe las cuotas que marca la Ley del Seguro Social. '
                  'Las cuentas de esta página son de Auditavisión, con esos documentos.'),
        'falta': _falta([P_TAR, P_UMA, P_SM, P_SUB]),
        'pendiente_id': P_TAR,
        'mapaTit': 'Tu nómina, pieza por pieza', 'mapaBtn': 'Ver la cuenta',
        'rotulos': ('Qué consta en los documentos', 'La tarifa, el subsidio, las cuotas y el aguinaldo'),
        'cont': [
            {'ico': '📈', 'tit': 'Renglones de la tarifa mensual del ISR', 'v': len(R), 'f': 'entero', 'txt': n(len(R)),
             'etq': 'de %s %% a %s %% sobre el excedente de cada renglón, más su cuota fija (%s)' % (g(R[0]['pct']), g(R[-1]['pct']), b(f_tar['tx'])), 'est': tar['estado']},
            {'ico': '💵', 'tit': 'Subsidio para el empleo', 'txt': b(s_mes['v']),
             'etq': 'al mes, para quien no gana más de %s (%s). Operación: el porcentaje del decreto sobre la UMA mensual' % (b(s_tope['v']), b(f_sub['tx'])), 'est': s_mes['e']},
            {'ico': '🧮', 'tit': 'Retención de ISR de quien gana justo el tope del subsidio', 'txt': p2(ret_tope),
             'etq': 'Operación: lo que marca la tarifa mensual (%s) menos el subsidio (%s). Es una cuenta con la tarifa oficial, no un recibo' % (p2(isr_tope), b(s_mes['v'])),
             'est': 'derivado'},
            {'ico': '🙋', 'tit': 'Retención de ISR con un salario mínimo', 'txt': p2(0),
             'etq': 'El salario mínimo general es de %s diarios (%s). No se retiene ISR (%s) y la cuota obrera del IMSS la paga el patrón (%s)'
                    % (p2(sm['general']), b(f_sm['tx']), art_isr, art_lss), 'est': 'oficial'},
            {'ico': '🏥', 'tit': 'Tu cuota al IMSS', 'txt': '%s %%' % g(cuota),
             'etq': 'de tu salario base de cotización. Operación: suma de %s ramos (%s). Además, %s %% de lo que pase de tres veces la UMA. %s'
                    % (n(len(obrero)), '; '.join('%s, %s %%' % (b(r['ramo']).lower(), g(r['pct'])) for r in obrero), g(exced[0]['pct']), b(C['imss_obrero']['fuente'])),
             'est': 'derivado'},
            {'ico': '🎁', 'tit': 'Del aguinaldo, exento de ISR', 'txt': b(ex_ag['v']),
             'etq': '%s. La ley dice «salario mínimo» y desde la desindexación se lee en UMA: por eso va como cuenta nuestra' % art_ag, 'est': ex_ag['e']},
            {'ico': '📣', 'tit': 'Salario mínimo anunciado para el año que viene', 'txt': p2(nd.SM_2027),
             'etq': 'diarios, %s %% más. Lo anunció la CONASAMI en su boletín; mientras su resolución no esté en el Diario Oficial, va como anuncio' % g(nd.SM_ALZA),
             'est': 'pendiente', 'pend': P_SM},
            {'ico': '⏳', 'tit': 'La tarifa del ISR del año que viene', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_TAR)['que']), b(_pend(P_TAR)['responsable'])), 'est': 'pendiente', 'pend': P_TAR},
            {'ico': '⏳', 'tit': 'La UMA y el subsidio del año que viene', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_UMA)['que']), b(_pend(P_UMA)['responsable'])), 'est': 'pendiente', 'pend': P_UMA},
        ],
        'serieTit': 'La tarifa mensual del ISR de %s: la tasa sobre el excedente, renglón por renglón' % anio,
        'serieTxt': ('La tasa que la tarifa aplica a lo que pasa del límite inferior de cada renglón. No es el porcentaje de tu sueldo que se va en ISR: ese '
                     'siempre es menor, porque los primeros pesos pagan las tasas de abajo. Tu cuenta completa, con el subsidio y las cuotas, la hace la '
                     'Calculadora Cívica.'),
        'serie': [barra(r, k) for k, r in enumerate(R, 1)],
        'rastroTit': 'Lo que no paga ISR: el aguinaldo, la prima vacacional y la PTU',
        'rastroEst': 'derivado',
        'rastro': [exento(ex_ag, 'Aguinaldo'), exento(ex_pv, 'Prima vacacional'), exento(ex_ptu, 'Reparto de utilidades (PTU)')],
        'fuentes': _fu([(f_tar['tx'], f_tar['url']), (f_sub['tx'], f_sub['url']), (f_sm['tx'], f_sm['url']), (f_uma['tx'], f_uma['url']),
                        (f_ag['tx'], f_ag['url']), (C['imss_obrero']['fuente'], C['imss_patronal']['url']), (cl.LFT['tx'], cl.LFT['url']),
                        ('CONASAMI, boletín del salario mínimo del año que viene', nd.CONASAMI_BOL),
                        ('Pendiente: %s (%s)' % (b(_pend(P_TAR)['que']), b(_pend(P_TAR)['enlace_txt'])), _pend(P_TAR)['enlace'])]),
        'acciones': [
            {'txt': 'Hacer la cuenta de tu sueldo, con el subsidio y las cuotas, en la Estación Ciudadana', 'href': 'herramienta-calculadora.html#sueldo'},
            {'txt': 'Calcular tu finiquito y tu aguinaldo proporcional, con la Ley Federal del Trabajo', 'href': 'herramienta-calculadora-laboral.html'},
            {'txt': 'Leer las tarifas y los topes de este año y lo que cambia el que viene', 'href': 'fiscal-reforma-2027.html#tarifas'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('herramienta-calculadora.html#sueldo', 'Haz tu cuenta',
                  'La Estación Ciudadana y Patrimonial: tu estado de cuenta cívico, con la retención, el subsidio, las cuotas y lo que pone tu patrón', 'Abrir la Estación',
                  'fiscal-reforma-2027.html#tarifas', 'Las tarifas y los topes con su cita textual, y lo que sigue pendiente del año que viene', 'Ver las tarifas'),
    }


# ---------------------------------------------------------------- El agua del subsuelo estado por estado, la sequía que falta medir y las obras anunciadas
def _agua():
    import integrar_al_momento as im
    import pendientes
    import planisferio
    import promesas
    import recursos_naturales as rn
    d = pendientes.db()
    A = rn.acuiferos()
    nom = {e['abbr']: e['name'] for e in d['estados']}
    if sorted(A) != sorted(nom) or (sum(v['n'] for v in A.values()), sum(v['sin'] for v in A.values())) != (rn.ACU_TOT[0], rn.ACU_TOT[2]):
        raise SystemExit('auditorias_base.py: los acuíferos por entidad ya no suman el total del Acuerdo de la CONAGUA')
    hm = lambda v: b(rn._hm3(v))
    T = (rn.temas(d) if rn.temas.__code__.co_argcount else rn.temas())['rn_agua']
    nac, deficit = T['ci'][0], T['ci'][1]
    con_def = sorted((k for k in A if A[k]['def'] > 0), key=lambda k: (-A[k]['def'], nom[k]))
    todos = sorted((k for k in A if A[k]['sin'] == A[k]['n']), key=lambda k: nom[k])
    ninguno = sorted((k for k in A if A[k]['sin'] == 0), key=lambda k: nom[k])
    primero = con_def[0]
    parte = round(A[primero]['def'] / rn.ACU_SUMAS[0] * 100, 1)
    # --- las obras anunciadas: el agua de Guadalajara, con el cotejo de sus dos notas y su promesa
    NG, NC = im.agua_guadalajara_federal(), im.pef27_comision_agua()
    PR = promesas._agua()
    if PR['prometido'] != im.AGUA_FED_2810 or NG['cotejo'][1]['res'] != 'consta' or [c['res'] for c in NC['cotejo'][1:]] != ['pendiente', 'pendiente']:
        raise SystemExit('auditorias_base.py: el cotejo del agua de Guadalajara cambió: vuelve a leer esta entrada')
    nota_g = b(im.AL_MOMENTO_PAG % NG['id'])      # el nombre de la página trae la cifra anunciada
    PRES = d['ambiente']['presupuesto']
    FA = d['ambiente']['fuentes']
    cna = [u for u in PRES['unidades'] if u['ur'] == 'B00']
    if len(cna) != 1:
        raise SystemExit('auditorias_base.py: la CONAGUA ya no está una sola vez en el ramo ambiental')
    cna = cna[0]
    pesos = lambda v: _mdp(v / 1e6)
    corte = b(PRES['pagado2026']['corte'])
    P_SEQ, P_ACU, P_PEF = 'sequia-monitor', 'acuiferos-disponibilidad-nueva', 'promesa-agua-guadalajara-pef'
    P_OBR, P_DIC = 'red-%s-3' % NG['id'], 'red-%s-2' % NC['id']
    preg = _banco('¿Qué estado tiene más acuíferos en déficit?')
    mapa = 'planisferio.html?d=ambiental&l=acuP'

    def barra(k):
        v = A[k]
        return {'k': b(nom[k]), 'v': v['def'], 'tx': '%s de déficit al año' % hm(v['def']),
                'sub': '%s de sus %s acuíferos sin disponibilidad (%s %%)' % (n(v['sin']), n(v['n']), b('%g' % v['ps'])), 'url': rn.ACU['url'], 'est': 'derivado'}

    return {
        'que': ('El agua del subsuelo se mide acuífero por acuífero. El acuerdo de la CONAGUA que la plataforma tiene cotejado dice que %s no tienen disponibilidad: '
                'ya no hay agua que concesionar, y la suma de sus déficits es de %s al año. Repartido por entidad, %s tienen al menos un acuífero en déficit. '
                'La que más concentra es %s, con %s (%s %% de la suma nacional) en %s de sus %s acuíferos. En %s entidades ninguno de sus acuíferos tiene '
                'disponibilidad (%s), y en %s todos la tienen (%s). Tres cosas no se dicen con esta cifra. «Sin disponibilidad» no es «sobreexplotado»: son dos '
                'mediciones distintas de la CONAGUA. La disponibilidad es el agua que aún se puede concesionar, no el agua que queda. Y nada de esto mide la '
                'sequía: el Monitor de Sequía no está integrado, así que aquí no se dice qué estados la padecen. De las obras anunciadas, la plataforma sigue '
                'una: la Presidencia anunció %s para el agua de Guadalajara, y consta en su comunicado cómo se reparten; lo que no consta es en qué programa '
                'del presupuesto está ese dinero. Circuló que un dictamen de comisión traía %s, menos de la mitad, y ese dictamen no está cotejado. Un anuncio '
                'no es un presupuesto: a la CONAGUA le aprobaron %s para todo el país y al %s había pagado %s.'
                % (b(nac['v']), b(deficit['v']), n(len(con_def)), b(nom[primero]), hm(A[primero]['def']), b('%g' % parte), n(A[primero]['sin']), n(A[primero]['n']),
                   n(len(todos)), ', '.join(b(nom[k]) for k in todos), n(len(ninguno)), ', '.join(b(nom[k]) for k in ninguno),
                   _mdp(im.AGUA_FED_2810), _mdp(im.AGUA_PEF27_COMISION), pesos(cna['aprobado']), corte, pesos(cna['pagado']))),
        'quien': ('La CONAGUA mide la disponibilidad de cada acuífero, la publica en el Diario Oficial y otorga las concesiones; su Servicio Meteorológico '
                  'Nacional publica el Monitor de Sequía. La Cámara de Diputados aprueba su presupuesto. La Presidencia anunció la inversión para Guadalajara, '
                  'que ejercería la CONAGUA. Los estados y los municipios operan el agua potable. El reparto por entidad, los lugares y los porcentajes son '
                  'cuenta de Auditavisión sobre el acuerdo de la CONAGUA.'),
        'falta': _falta([P_SEQ, P_ACU, P_PEF, P_OBR]),
        'pendiente_id': P_SEQ,
        'mapaTit': 'El agua del subsuelo, estado por estado', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'Los acuíferos, lo anunciado y lo que falta medir'),
        'cont': [
            {'ico': '💧', 'tit': 'Acuíferos sin disponibilidad', 'txt': b(nac['v']),
             'etq': '%s. Sin disponibilidad quiere decir que ya no hay agua que concesionar, no que el acuífero esté sobreexplotado' % b(rn.ACU['tx']), 'est': nac['e']},
            {'ico': '➕', 'tit': 'Suma de sus déficits', 'txt': b(deficit['v']),
             'etq': 'al año. Operación: %s' % b(deficit['op']), 'est': deficit['e']},
            {'ico': '🗺️', 'tit': 'Entidades con al menos un acuífero en déficit', 'v': len(con_def), 'f': 'entero', 'txt': n(len(con_def)),
             'etq': 'Operación: conteo sobre el reparto por entidad del acuerdo. En %s ninguno tiene disponibilidad: %s'
                    % (n(len(todos)), ', '.join(b(nom[k]) for k in todos)), 'est': 'derivado'},
            {'ico': '📍', 'tit': 'La entidad con más déficit: %s' % b(nom[primero]), 'txt': hm(A[primero]['def']),
             'etq': 'al año, en %s de sus %s acuíferos. Operación: suma de los déficits de sus acuíferos; es %s %% de la suma nacional'
                    % (n(A[primero]['sin']), n(A[primero]['n']), b('%g' % parte)), 'est': 'derivado'},
            {'ico': '🏛️', 'tit': 'Presupuesto aprobado a la CONAGUA', 'txt': pesos(cna['aprobado']),
             'etq': '%s; pagado al %s: %s. En el proyecto del año que viene: %s, que es una propuesta'
                    % (b(FA['PEF']['corto']), corte, pesos(cna['pagado']), pesos(cna['proyecto2027'])), 'est': 'oficial'},
            {'ico': '📣', 'tit': 'Anunciado para el agua de Guadalajara', 'txt': _mdp(im.AGUA_FED_2810),
             'etq': 'Consta el anuncio, con su reparto: «%s». Que se haya anunciado no quiere decir que esté presupuestado' % b(NG['cotejo'][1]['dice']), 'est': 'oficial'},
            {'ico': '⏳', 'tit': 'Lo que circuló del dictamen del presupuesto', 'txt': _mdp(im.AGUA_PEF27_COMISION),
             'etq': 'Es la cifra que circuló, no un dato: %s. %s' % (b(_pend(P_DIC)['que']), b(_pend(P_DIC)['responsable'])), 'est': 'pendiente', 'pend': P_DIC},
            {'ico': '⏳', 'tit': 'La sequía por estado', 'txt': 'Pendiente',
             'etq': b(_pend(P_SEQ)['porque']), 'est': 'pendiente', 'pend': P_SEQ},
            {'ico': '⏳', 'tit': 'La disponibilidad más reciente', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_ACU)['que']), b(_pend(P_ACU)['responsable'])), 'est': 'pendiente', 'pend': P_ACU},
        ],
        'serieTit': 'El déficit del agua subterránea, entidad por entidad',
        'serieTxt': ('La suma de los déficits de los acuíferos de cada entidad, en hectómetros cúbicos al año, de mayor a menor. No mide la sequía ni la '
                     'lluvia, y no califica a ningún gobierno: un acuífero cruza límites estatales y su déficit viene de décadas de concesiones. Las '
                     'entidades que no aparecen no tienen acuíferos en déficit en ese acuerdo.'),
        'serie': [barra(k) for k in con_def],
        'rastroTit': 'El dinero: lo aprobado a la CONAGUA para todo el país junto a lo anunciado para una ciudad',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'CONAGUA: aprobado', 'v': round(cna['aprobado'] / 1e6, 1), 'tx': pesos(cna['aprobado']), 'sub': b(FA['PEF']['corto']), 'url': FA['PEF']['url'], 'est': 'oficial'},
            {'k': 'CONAGUA: pagado al %s' % corte, 'v': round(cna['pagado'] / 1e6, 1), 'tx': pesos(cna['pagado']), 'sub': b(FA['AV2T2026']['corto']),
             'url': FA['AV2T2026']['url'], 'est': 'oficial'},
            {'k': 'Anunciado para el agua de Guadalajara', 'v': im.AGUA_FED_2810, 'tx': _mdp(im.AGUA_FED_2810),
             'sub': 'Es un anuncio de la Presidencia: no es parte del presupuesto aprobado ni se compara con él como si lo fuera', 'url': im.PRES_2810,
             'est': 'oficial'},
            {'k': 'Lo que circuló del dictamen', 'v': im.AGUA_PEF27_COMISION, 'tx': _mdp(im.AGUA_PEF27_COMISION),
             'sub': 'Cifra de prensa, pendiente: el dictamen no está cotejado', 'url': _pend(P_DIC)['enlace'], 'est': 'pendiente'},
        ],
        'fuentes': _fu([(rn.ACU['tx'], rn.ACU['url']), (FA['PEF']['doc'], FA['PEF']['url']), (FA['AV2T2026']['doc'], FA['AV2T2026']['url']),
                        (FA['PPEF2027']['doc'], FA['PPEF2027']['url']), (NG['cotejo'][1]['fuente'], im.PRES_2810),
                        ('Pendiente: %s (%s)' % (b(_pend(P_SEQ)['que']), b(_pend(P_SEQ)['enlace_txt'])), _pend(P_SEQ)['enlace']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_ACU)['que']), b(_pend(P_ACU)['enlace_txt'])), _pend(P_ACU)['enlace'])]),
        'acciones': [
            {'txt': 'Ver los acuíferos en el mapa, entidad por entidad, en el Planisferio', 'href': mapa},
            {'txt': 'Abrir el Observatorio Ambiental: el pulso, la factura y el presupuesto del ambiente', 'href': 'herramienta-ambiente.html#presupuesto'},
            {'txt': 'Leer el cotejo del anuncio para el agua de Guadalajara, afirmación por afirmación', 'href': nota_g},
            {'txt': 'Seguir la promesa: en qué etapa va el dinero anunciado', 'href': 'noticias-seguimiento.html#promesa-%s' % PR['id']},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (mapa, 'Explora el mapa', 'El Planisferio, en su dimensión ambiental: los acuíferos de cada entidad y cuántos ya no tienen agua que concesionar', 'Abrir el mapa',
                  nota_g, 'El cotejo del anuncio para Guadalajara: lo que consta, lo que es matiz y lo que sigue sin documento', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- Pemex y la CFE: lo que gastan, lo que deben y lo que pone el erario
def _pemex_cfe():
    import integrar_al_momento as im
    import pendientes
    import presupuesto_modulos as pm
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    N0 = im.pemex_3t_2026()
    nota = im.AL_MOMENTO_PAG % N0['id']
    im._pemex()                                    # comprueba que el Presupuesto y los Criterios sigan diciendo lo de la nota
    E = {x['id']: x for x in d['inspector_federal']['entes'] if x['id'] in ('pemex', 'cfe')}
    if sorted(E) != ['cfe', 'pemex']:
        raise SystemExit('auditorias_base.py: Pemex o la CFE ya no están entre los entes federales')
    FI = d['inspector_federal']['fuentes']
    pp, pc_, pf, cf = B.N('ramo-TYY'), B.N('ramo-TVV'), B.N('ramo-TYY-cf'), B.N('ramo-TVV-cf')
    juntos = B.N('egr-costofin-c1')
    vp, vc = B.N('ing-ventas-c0'), B.N('ing-ventas-c1')
    if round(pp['x'] + pf['x'], 1) != E['pemex']['av2026']['aprobado'] or round(pc_['x'] + cf['x'], 1) != E['cfe']['av2026']['aprobado'] \
            or round(pf['x'] + cf['x'], 1) != juntos['x']:
        raise SystemExit('auditorias_base.py: el presupuesto de Pemex y de la CFE ya no cuadra entre el Anexo del decreto y su ficha de ente')
    a26, a25 = b(pp['y']), b(B.K('fed-cp-pemex')['y'])
    deuda = N0['cifras'][0]
    perdida = N0['cotejo'][0]
    if 'deuda financiera' not in deuda['etq'] or perdida['res'] != 'consta' or 'pérdida neta' not in perdida['dice']:
        raise SystemExit('auditorias_base.py: la nota del trimestre de Pemex ya no trae su deuda o su pérdida como estaban: vuelve a cotejarla')
    cg = [c for c in d['paquete_2027']['ciegos'] if c['id'] == 'c-pemex']
    m = re.search(r'«([^»]+)» «en \d{4} contó con recursos por <b>([\d,.]+) millones de pesos</b>, y para \d{4} se proponen únicamente <b>([\d,.]+) millones</b>»', cg[0]['documento']) if len(cg) == 1 else None
    if not m:
        raise SystemExit('auditorias_base.py: los Criterios ya no dicen el apoyo a Pemex como lo citaba la base: vuelve a leer esta entrada')
    prog, ap_hoy, ap_prop = b(m.group(1)), b('$%s millones' % m.group(2)), b('$%s millones' % m.group(3))
    f_cg = B.N('inv27-pemex')['fu']
    a27 = b(B.N('inv27-pemex')['y'])
    L = pm.lif27()
    tp, tc = L['techos_endeudamiento']['articulo_4_pemex'], L['techos_endeudamiento']['articulo_4_cfe']
    url_lif = L['fuentes']['dof_nota']['url']
    mdd = lambda v: b('%s millones de dólares' % format(v, ',.1f'))
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']

    def sector(nombre):
        s = [x for g in d['cuenta_publica_asf']['cp2024']['grupos'] for x in g['sectores'] if x['nombre'] == nombre]
        if not s:
            raise SystemExit('auditorias_base.py: la Matriz de la ASF ya no trae a %s' % nombre)
        return sum(x['auditorias'] for x in s), sum(x['PO'] for x in s), sum(x['porAclarar'] for x in s) / 1e6
    sp, sc = sector('Petróleos Mexicanos'), sector('Comisión Federal de Electricidad')
    P_CFE, P_PEF = 'cfe-deuda-financiera', 'pef-2027-decreto'
    preg = _banco('¿Cuánto debe Pemex?')
    corte = b(FI['av2026']['corte'])
    de_cien = round(pf['x'] / (pp['x'] + pf['x']) * 100, 1)

    def barra(k, r, sub):
        return {'k': k, 'v': r['x'], 'tx': b(r['v']), 'sub': sub, 'url': r['fu']['url'], 'est': r['e']}

    return {
        'que': ('Pemex y la CFE son empresas del Estado: gastan con su propio presupuesto, que aprueba la Cámara de Diputados, y venden. Para %s el Presupuesto '
                'le aprobó a Pemex %s de gasto programable y %s más para pagar los intereses de su deuda: de cada cien pesos que tiene aprobados, %s son '
                'intereses. A la CFE, %s y %s de costo financiero. Del otro lado, la Ley de Ingresos estima que Pemex venderá %s y la CFE %s; es una estimación, '
                'no lo cobrado. Estas cifras no se suman con el resto del gasto sin cuidado: el decreto resta los apoyos que el Gobierno Federal les da, para '
                'no contar el mismo peso dos veces. De la deuda, lo que consta es de Pemex: su boletín reporta %s de deuda financiera, y consta que «%s». '
                'De la CFE la plataforma no tiene cotejado ni su deuda ni su resultado. ¿Y lo que pone el erario? Los Criterios Generales dicen que el '
                'programa «%s» tuvo %s en %s y que para %s se proponen %s: presentado como apoyo parece dinero nuevo; es una baja frente al año anterior, y '
                'sigue siendo una propuesta, porque ese presupuesto no tiene decreto publicado. Para ese mismo año la Ley de Ingresos, que sí está publicada, '
                'autoriza a Pemex un endeudamiento interno neto de hasta %s y a la CFE de hasta %s: un techo es un máximo, no lo que se pedirá. '
                'Una pérdida de un trimestre no es el costo para el erario, y un apoyo no es una pérdida: son cuentas distintas.'
                % (a26, b(pp['v']), b(pf['v']), b('%g' % de_cien), b(pc_['v']), b(cf['v']), b(vp['v']), b(vc['v']), b(deuda['valor']), b(perdida['dice']),
                   prog, ap_hoy, a26, a27, ap_prop, _mdp(tp['interno_neto_hasta_mdp']), _mdp(tc['interno_neto_hasta_mdp']))),
        'quien': ('La Cámara de Diputados aprueba el presupuesto de las dos empresas y el Congreso, en la Ley de Ingresos, su techo de endeudamiento. La '
                  'Secretaría de Hacienda propone los apoyos y publica lo ejercido. Pemex y la CFE reportan sus resultados y su deuda a la Bolsa, porque '
                  'emiten deuda en los mercados. La Auditoría Superior de la Federación revisa su gasto. Las sumas y los porcentajes son cuenta de Auditavisión.'),
        'falta': _falta([P_CFE, P_PEF]) + ' ' + b(pendientes.limpio(im.FALTA_PEMEX)),
        'pendiente_id': P_CFE,
        'mapaTit': 'Pemex y la CFE frente al erario, paso a paso', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'El presupuesto, la deuda y los apoyos'),
        'cont': [
            {'ico': '🛢️', 'tit': 'Gasto programable aprobado a Pemex para %s' % a26, 'txt': b(pp['v']),
             'etq': '%s. Más %s de costo financiero: en total, %s' % (b(pp['fu']['tx']), b(pf['v']), _mdp(E['pemex']['av2026']['aprobado'])), 'est': pp['e']},
            {'ico': '💸', 'tit': 'Intereses de la deuda de Pemex', 'txt': b(pf['v']),
             'etq': 'el costo financiero aprobado. Operación: de cada cien pesos aprobados a Pemex, %s son intereses (%s ÷ %s)'
                    % (b('%g' % de_cien), b(pf['v']), _mdp(E['pemex']['av2026']['aprobado'])), 'est': 'oficial'},
            {'ico': '⚡', 'tit': 'Gasto programable aprobado a la CFE para %s' % a26, 'txt': b(pc_['v']),
             'etq': '%s. Más %s de costo financiero: en total, %s' % (b(pc_['fu']['tx']), b(cf['v']), _mdp(E['cfe']['av2026']['aprobado'])), 'est': pc_['e']},
            {'ico': '🏦', 'tit': 'Deuda financiera de Pemex', 'txt': b(deuda['valor']),
             'etq': '%s (%s). Está en dólares y no se pasa a pesos aquí' % (b(deuda['etq']), b(deuda['fuente'])), 'est': deuda['estado']},
            {'ico': '📊', 'tit': 'Ejercido por Pemex en %s' % a25, 'txt': _mdp(E['pemex']['cp2025']['ejercido']),
             'etq': 'contra un presupuesto original de %s; la CFE ejerció %s de %s originales (%s)'
                    % (_mdp(E['pemex']['cp2025']['original']), _mdp(E['cfe']['cp2025']['ejercido']), _mdp(E['cfe']['cp2025']['original']), b(FI['cp2025']['corto'])),
             'est': 'oficial'},
            {'ico': '🤝', 'tit': 'El apoyo a Pemex en la propuesta para %s' % a27, 'txt': ap_prop,
             'etq': 'en el programa «%s», que en %s tuvo %s (%s). Es una propuesta, no un monto aprobado' % (prog, a26, ap_hoy, b(f_cg['tx'])), 'est': 'oficial'},
            {'ico': '📜', 'tit': 'Techo de endeudamiento de Pemex para %s' % a27, 'txt': _mdp(tp['interno_neto_hasta_mdp']),
             'etq': 'de endeudamiento interno neto, y hasta %s de externo; a la CFE, hasta %s y %s (%s). Un techo es un máximo, no lo que se pedirá'
                    % (mdd(tp['externo_neto_hasta_mdd']), _mdp(tc['interno_neto_hasta_mdp']), mdd(tc['externo_neto_hasta_mdd']), b(L['documento'])), 'est': 'oficial'},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en Pemex', 'txt': _mdp(sp[2]),
             'etq': '%s auditorías y %s pliegos de observaciones; en la CFE, %s por aclarar en %s auditorías (%s). Operación: suma de sus renglones en la Matriz. '
                    'Por aclarar no es un daño probado' % (n(sp[0]), n(sp[1]), _mdp(sc[2]), n(sc[0]), b(asf['corto'])), 'est': 'derivado'},
            {'ico': '⏳', 'tit': 'La deuda y el resultado de la CFE', 'txt': 'Pendiente',
             'etq': b(_pend(P_CFE)['porque']), 'est': 'pendiente', 'pend': P_CFE},
            {'ico': '⏳', 'tit': 'Lo aprobado a las dos empresas para %s' % a27, 'txt': 'Pendiente',
             'etq': b(_pend(P_PEF)['porque']), 'est': 'pendiente', 'pend': P_PEF},
        ],
        'serieTit': 'Lo aprobado para %s y lo que se estima que vendan, en millones de pesos' % a26,
        'serieTxt': ('El gasto programable y el costo financiero que el Presupuesto aprobó a cada empresa, junto a las ventas que estima la Ley de Ingresos. '
                     'No es su estado de resultados: el presupuesto es flujo de efectivo aprobado, y las ventas, una estimación. No se restan para sacar una '
                     '«ganancia».'),
        'serie': [
            barra('Pemex: ventas estimadas', vp, b(vp['fu']['tx'])),
            barra('Pemex: gasto programable', pp, b(pp['fu']['tx'])),
            barra('Pemex: costo financiero', pf, 'Los intereses de su deuda'),
            barra('CFE: ventas estimadas', vc, b(vc['fu']['tx'])),
            barra('CFE: gasto programable', pc_, b(pc_['fu']['tx'])),
            barra('CFE: costo financiero', cf, 'Los intereses de su deuda'),
        ],
        'rastroTit': 'Lo pagado al %s frente a lo calendarizado' % corte,
        'rastroEst': 'oficial',
        'rastro': [{'k': '%s: pagado' % nom, 'v': E[k]['av2026']['pagado'], 'tx': _mdp(E[k]['av2026']['pagado']),
                    'sub': 'de %s calendarizados a esa fecha y %s aprobados para el año' % (_mdp(E[k]['av2026']['calendarioAlCorte']), _mdp(E[k]['av2026']['aprobado'])),
                    'url': FI['av2026']['url'], 'est': 'oficial'} for k, nom in (('pemex', 'Pemex'), ('cfe', 'CFE'))],
        'fuentes': _fu([(pp['fu']['tx'], pp['fu']['url']), (vp['fu']['tx'], vp['fu']['url']), (FI['cp2025']['corto'], FI['cp2025']['url']),
                        (FI['av2026']['corto'], FI['av2026']['url']), (deuda['fuente'], deuda['url']), (f_cg['tx'], f_cg['url']),
                        (L['documento'], url_lif), (asf['doc'], asf['url']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_CFE)['que']), b(_pend(P_CFE)['enlace_txt'])), _pend(P_CFE)['enlace'])]),
        'acciones': [
            {'txt': 'Abrir el Observatorio de Megaobras y Rescates: las obras de energía y lo que costaron', 'href': 'herramienta-megaobras.html#sexenios'},
            {'txt': 'Leer el cotejo del trimestre de Pemex: la pérdida, la deuda y su punto ciego', 'href': nota},
            {'txt': 'Abrir la ficha de Pemex: su estado de cuenta y lo que revisó la ASF', 'href': 'herramienta-inspector-entes.html#ente=federal:pemex'},
            {'txt': 'Ver cuánto se va en intereses de toda la deuda pública', 'href': 'numeros-egreso-costo-financiero.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('herramienta-megaobras.html#sexenios', 'Explora los números',
                  'El Observatorio de Megaobras y Rescates: las refinerías y las plantas de energía, obra por obra, con lo que costaron', 'Abrir el Observatorio',
                  nota, 'El cotejo del trimestre de Pemex: lo que dice su boletín, lo que dice su reporte a la Bolsa y lo que falta', 'Leer el cotejo'),
    }


# ---------------------------------------------------------------- Reglas, multas y mitos fiscales: lo que dice el texto oficial frente a lo que circula
def _multas():
    import fiscal_temas as ft
    import noticias
    import pendientes
    COL = ft.columnas()
    ids = ['fiscal-depositos-15-mil', 'fiscal-plataformas-2-5', 'fiscal-estimulo-2027', 'fiscal-multa-buzon-2027']
    if [c['id'] for c in COL] != ids:
        raise SystemExit('auditorias_base.py: los cotejos fiscales de «Verificado» ya no son los cuatro que cita esta entrada: vuelve a leerla')
    dep, pla, est, buz = COL
    afirm = [x for c in COL for x in c['cotejo']]
    cuenta = lambda r: sum(1 for x in afirm if x['res'] == r)
    if cuenta('consta') + cuenta('matiz') + cuenta('no consta') + cuenta('pendiente') != len(afirm):
        raise SystemExit('auditorias_base.py: un cotejo fiscal trae un resultado que esta entrada no cuenta')
    rot = noticias.RES_TX
    T, P, F, A = (lambda *a: b(ft.T(*a))), (lambda *a: b(ft.P(*a))), (lambda *a: b(ft.F(*a))), (lambda *a: b(ft.A(*a)))
    vt = lambda i: b(ft._valor_txt(i))
    if ft.D('recargos-prorroga-2026')['valor'] != ft.D('recargos-prorroga-2027')['valor'] or ft.D('recargos-mora-2026')['valor'] != ft.D('recargos-mora-2027')['valor'] \
            or ft.D('retencion-plataformas-lif')['valor'] != ft.D('sin-cambio-plataformas')['valor']:
        raise SystemExit('auditorias_base.py: los recargos o la retención de plataformas ya no son iguales de un año a otro: vuelve a leer esta entrada')
    P_ANX, P_RMF, P_TRA, P_RES = 'fiscal-multas-anexo-5-arts-82-84', 'fiscal-rmf-2027', 'red-%s-4' % est['id'], 'fiscal-buzon-excepcion-resico'
    preg = _banco('¿Cuánto es la multa del buzón tributario?')
    f_buz, f_rec, f_par = ft.fu('multa-buzon-tributario')[0]['fu'], ft.fu('recargos-prorroga-2027')[0]['fu'], ft.fu('recargos-parcialidades-2027')[0]['fu']
    f_dep, f_pla, f_est, f_mor = (ft.fu(i)[0]['fu'] for i in ('depositos-efectivo-informe', 'sin-cambio-plataformas', 'estimulo-regularizacion-100', 'recargos-mora-2027'))
    num = lambda s: float(s.replace('%', '').replace('$', '').replace(',', '').strip())
    pag = lambda c: 'noticias-auditavision.html#col-%s' % c['id']

    def mito(c):
        return '«%s»: %s' % (b(c['circula']['texto']).rstrip('.'), b(rot[c['cotejo'][0]['res']][1]).lower())

    def tasa(k, i, clave=None, sub=''):
        v = T(i, clave) if clave else T(i)
        return {'k': k, 'v': num(v), 'tx': '%s al mes' % v, 'sub': '%s. %s' % (A(i), sub) if sub else A(i), 'url': ft.fu(i)[0]['fu']['url'], 'est': ft.estado(i)}

    return {
        'que': ('Cada fin de año circulan los mismos avisos sobre el SAT. La plataforma cotejó cuatro contra el texto oficial, afirmación por afirmación: de %s '
                'afirmaciones, %s constan, %s son ciertas a medias, %s no constan y %s siguen pendientes de un documento. Lo que sí dice la ley: no existe un '
                'impuesto a los depósitos; lo que hay es un informe que los bancos dan al SAT de los depósitos en efectivo de más de %s al mes, y una '
                'transferencia no es un depósito en efectivo (%s). La retención de %s en plataformas digitales no nace el año que viene: ya estaba en la ley de '
                'este año (%s) y sigue igual (%s). El estímulo del año que viene perdona multas, recargos y gastos de ejecución, no el impuesto: %s (%s). Y la '
                'multa por no habilitar el buzón tributario va de %s a %s (%s) y se aplica desde el %s; no alcanza a todos, porque hay quien puede optar por '
                'no habilitarlo. Los recargos tampoco suben: %s al mes por prórroga y %s por mora, los mismos de un año a otro. Lo que no está: la tabla '
                'completa de multas del Código Fiscal y las reglas del año que viene, que dependen de una resolución que el SAT aún no publica. Es lo que dice '
                'el texto oficial, no una asesoría: tu caso puede tener particularidades.'
                % (n(len(afirm)), n(cuenta('consta')), n(cuenta('matiz')), n(cuenta('no consta')), n(cuenta('pendiente')), P('depositos-efectivo-informe'),
                   A('depositos-efectivo-informe'), T('retencion-plataformas-lif'), A('retencion-plataformas-lif'), A('sin-cambio-plataformas'),
                   vt('estimulo-regularizacion-100'), A('estimulo-regularizacion-100'), P('multa-buzon-tributario', 'minima'), P('multa-buzon-tributario', 'maxima'),
                   A('multa-buzon-tributario'), F('multa-buzon-desde'), T('recargos-prorroga-2027'), T('recargos-mora-2027'))),
        'quien': ('El Congreso fija las multas en el Código Fiscal de la Federación y, cada año, las tasas de recargos y los estímulos en la Ley de Ingresos. El '
                  'SAT actualiza los montos y publica las reglas de operación en la Resolución Miscelánea Fiscal y sus anexos; también impone las multas, que se '
                  'pueden impugnar. Los bancos informan al SAT de los depósitos en efectivo. El cotejo de lo que circula es de Auditavisión.'),
        'falta': _falta([P_ANX, P_RMF, P_TRA, P_RES]),
        'pendiente_id': P_RMF,
        'mapaTit': 'Lo que circula frente a lo que dice la ley', 'mapaBtn': 'Ver el cotejo',
        'rotulos': ('Qué dice el texto oficial', 'Las reglas, con su artículo'),
        'cont': [
            {'ico': '🔎', 'tit': 'Afirmaciones cotejadas en cuatro avisos que circulan', 'v': len(afirm), 'f': 'entero', 'txt': n(len(afirm)),
             'etq': '%s constan, %s son ciertas a medias, %s no constan y %s siguen pendientes. Operación: conteo de los cotejos de la sección «Verificado». %s'
                    % (n(cuenta('consta')), n(cuenta('matiz')), n(cuenta('no consta')), n(cuenta('pendiente')), '; '.join(mito(c) for c in COL)), 'est': 'derivado'},
            {'ico': '🏦', 'tit': 'Depósitos en efectivo que el banco informa al SAT', 'txt': P('depositos-efectivo-informe'),
             'etq': 'al mes, sumados (%s). Es un informe, no un impuesto, y una transferencia electrónica no es un depósito en efectivo' % A('depositos-efectivo-informe'),
             'est': ft.estado('depositos-efectivo-informe')},
            {'ico': '📱', 'tit': 'Retención de ISR en plataformas por vender o prestar servicios', 'txt': T('sin-cambio-plataformas'),
             'etq': 'la misma de un año a otro (%s y %s). No es un impuesto nuevo: es una retención a cuenta del ISR' % (A('retencion-plataformas-lif'), A('sin-cambio-plataformas')),
             'est': ft.estado('sin-cambio-plataformas')},
            {'ico': '📬', 'tit': 'Multa por no habilitar el buzón tributario', 'txt': 'de %s a %s' % (P('multa-buzon-tributario', 'minima'), P('multa-buzon-tributario', 'maxima')),
             'etq': '%s; se aplica desde el %s (%s). No alcanza a quien puede optar por no habilitarlo' % (A('multa-buzon-tributario'), F('multa-buzon-desde'), A('multa-buzon-desde')),
             'est': ft.estado('multa-buzon-tributario')},
            {'ico': '⚖️', 'tit': 'Recargos por mora', 'txt': '%s al mes' % T('recargos-mora-2027'),
             'etq': 'Operación: la tasa de prórroga (%s, %s) más la mitad, como manda el %s. Es la misma de un año a otro'
                    % (T('recargos-prorroga-2027'), A('recargos-prorroga-2027'), A('recargos-mora-2027')), 'est': ft.estado('recargos-mora-2027')},
            {'ico': '🎁', 'tit': 'Lo que perdona el estímulo del año que viene', 'txt': T('estimulo-regularizacion-100', 'porcentaje'),
             'etq': 'de multas, recargos y gastos de ejecución, no del impuesto: %s (%s)' % (vt('estimulo-regularizacion-100'), A('estimulo-regularizacion-100')),
             'est': ft.estado('estimulo-regularizacion-100')},
            {'ico': '✂️', 'tit': 'Reducción de multas si corriges durante una auditoría', 'txt': vt('reduccion-multas-auditoria'),
             'etq': '%s. La multa la impone la autoridad y se puede impugnar' % A('reduccion-multas-auditoria'), 'est': ft.estado('reduccion-multas-auditoria')},
            {'ico': '⏳', 'tit': 'La tabla completa de multas del Código Fiscal', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_ANX)['que']), b(_pend(P_ANX)['responsable'])), 'est': 'pendiente', 'pend': P_ANX},
            {'ico': '⏳', 'tit': 'Las reglas del año que viene', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_RMF)['que']), b(_pend(P_RMF)['porque'])), 'est': 'pendiente', 'pend': P_RMF},
            {'ico': '⏳', 'tit': 'El trámite para pedir el estímulo', 'txt': 'Pendiente',
             'etq': b(_pend(P_TRA)['porque']), 'est': 'pendiente', 'pend': P_TRA},
        ],
        'serieTit': 'Los recargos federales del año que viene, tasa por tasa',
        'serieTxt': ('La tasa mensual que la Ley de Ingresos fija para cada caso. Los recargos no son una multa: son lo que se paga por pagar tarde, y se '
                     'suman a la actualización. Las tasas de prórroga y de mora son las mismas de este año.'),
        'serie': [
            tasa('Prórroga', 'recargos-prorroga-2027'),
            tasa('Pago en parcialidades de hasta un año', 'recargos-parcialidades-2027', 'hasta_12_meses'),
            tasa('Parcialidades de más de uno y hasta dos años', 'recargos-parcialidades-2027', 'de_12_a_24_meses'),
            tasa('Parcialidades de más de dos años, o pago diferido', 'recargos-parcialidades-2027', 'mas_de_24_meses_o_diferido'),
            tasa('Mora', 'recargos-mora-2027', None, 'Cuenta nuestra: la tasa de prórroga más la mitad'),
        ],
        'rastroTit': 'La multa del buzón tributario: el mínimo y el máximo que escribe el Código',
        'rastroEst': 'oficial',
        'rastro': [{'k': k, 'v': num(P('multa-buzon-tributario', c)), 'tx': P('multa-buzon-tributario', c),
                    'sub': '%s. Es el rango de la ley: el monto lo fija la autoridad' % A('multa-buzon-tributario'), 'url': f_buz['url'], 'est': 'oficial'}
                   for k, c in (('Mínima', 'minima'), ('Máxima', 'maxima'))],
        'fuentes': _fu([(f_buz['tx'], f_buz['url']), (f_rec['tx'], f_rec['url']), (f_mor['tx'], f_mor['url']), (f_dep['tx'], f_dep['url']),
                        (f_pla['tx'], f_pla['url']), (f_est['tx'], f_est['url']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_RMF)['que']), b(_pend(P_RMF)['enlace_txt'])), _pend(P_RMF)['enlace']),
                        ('Pendiente: %s (%s)' % (b(_pend(P_ANX)['que']), b(_pend(P_ANX)['enlace_txt'])), _pend(P_ANX)['enlace'])]),
        'acciones': [
            {'txt': 'Abrir el simulador fiscal y su lista de blindaje, con el calendario', 'href': 'fiscal-simulador-2027.html#blindaje'},
            {'txt': 'Leer las reglas de fiscalización y los plazos, cada una con su cita textual', 'href': 'fiscal-reforma-2027.html#fiscalizacion'},
            {'txt': 'Leer el cotejo de la multa del buzón tributario, afirmación por afirmación', 'href': b(pag(buz))},
            {'txt': 'Leer el cotejo del estímulo: qué perdona y qué no', 'href': b(pag(est))},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('fiscal-simulador-2027.html#blindaje', 'Haz tu lista',
                  'El Simulador y Blindaje Fiscal: tu lista de pendientes con el SAT y el calendario, sin subir ningún archivo', 'Abrir el simulador',
                  'fiscal-reforma-2027.html#fiscalizacion', 'Las reglas de fiscalización: el buzón, los recargos, los depósitos y los plazos de defensa, con su cita', 'Ver las reglas'),
    }


# ================================================================ Ronda 99G: la Oleada 3 (de 44 a 50 investigaciones)
def _ente(d, id_):
    """Un ente federal del Auditor de entes, por su id: debe haber uno solo."""
    x = [e for e in d['inspector_federal']['entes'] if e['id'] == id_]
    if len(x) != 1:
        raise SystemExit('auditorias_base.py: el ente %s ya no está una sola vez entre los entes federales' % id_)
    return x[0]


def _sector(d, grupo, nombre):
    """Un sector de la Matriz de Datos Básicos de la ASF, en su grupo funcional: debe haber uno solo."""
    x = [s for g in d['cuenta_publica_asf']['cp2024']['grupos'] if g['grupo'] == grupo for s in g['sectores'] if s['nombre'] == nombre]
    if len(x) != 1:
        raise SystemExit('auditorias_base.py: el sector «%s» ya no está una sola vez en el grupo «%s» de la Matriz de la ASF' % (nombre, grupo))
    return x[0]


def _col(id_):
    """Una columna de columnas.js, tal como está publicada: sus cifras se leen de ahí, nunca se escriben."""
    if 'cols' not in _M:
        import asistente_personajes as ap
        _M['cols'] = {c['id']: c for c in ap.columnas()[0]}
    if id_ not in _M['cols']:
        raise SystemExit('auditorias_base.py: la columna %s ya no está en columnas.js' % id_)
    return _M['cols'][id_]


def _pend_paso(tit, pid, campo='porque'):
    return {'ico': '⏳', 'tit': tit, 'txt': 'Pendiente', 'etq': b(_pend(pid)[campo]), 'est': 'pendiente', 'pend': pid}


def _pend_fu(pid):
    return ('Pendiente: %s (%s)' % (b(_pend(pid)['que']).split(':')[0], b(_pend(pid)['enlace_txt'])), _pend(pid)['enlace'])


# ---------------------------------------------------------------- Fraudes financieros: lo que estima el INEGI y lo que falta de la CONDUSEF
def _fraudes_fin():
    import fraude as fr
    import servicios_planes as sp
    C = {c[0]: c for c in fr.cifras()}
    k = fr._sesnsp()
    co = fr.condusef()
    T = fr.chat()['t']['frecuente']
    ban = [c for c in T['ci'] if 'fraude bancario' in c['etq']]
    con = [c for c in T['ci'] if 'fraude al consumidor' in c['etq']]
    fu_tab = [f['fu'] for f in T['fu'] if 'tabulados' in f['fu']['tx']]
    if len(ban) != 1 or len(con) != 1 or not fu_tab or (k['env_b'], k['env_c']) != (_entero(ban[0]['v']), _entero(con[0]['v'])):
        raise SystemExit('auditorias_base.py: el tema del fraude más frecuente ya no trae los dos tipos de la encuesta como estaban: vuelve a leer esta entrada')
    ban, con, fu_tab = ban[0], con[0], fu_tab[0]
    t1 = co['081']
    pend = ['fraude-condusef', 'fraude-rutas-condusef']
    preg = _banco('¿Cuántas reclamaciones por fraude recibe la CONDUSEF?')
    hermana = 'auditoria-fraude-mexico.html'

    def paso(ico, c):
        return {'ico': ico, 'tit': b(C[c][1]), 'txt': b(C[c][2]), 'etq': b(C[c][3]), 'est': C[c][4]}

    return {
        'que': ('La encuesta del INEGI separa dos tipos de fraude contra las personas: %s %s, y %s %s. %s %s. Del lado de las instituciones financieras, '
                'lo que consta son comunicados: el %s %s. Y también: %s %s. Son mediciones que no se mezclan ni se restan: la encuesta estima delitos en los '
                'hogares, las carpetas son investigaciones de las fiscalías y una reclamación es una queja contra una institución financiera, no un fraude '
                'probado. Lo que todavía no se puede afirmar es lo que más se pregunta: cuántas reclamaciones hubo en todo el año anterior, cuánto dinero se '
                'reclamó y cuánto se devolvió. Ese documento de la CONDUSEF no se ha podido abrir ni cotejar, así que ninguna de esas cifras se toma de la '
                'prensa. Tampoco están cotejadas las páginas de su registro de instituciones financieras ni de su Portal de Fraudes Financieros: mientras, '
                'la ruta que sí consta es la página de la CONDUSEF en el portal del Gobierno de México y, para reportar, lo que da la Guardia Nacional: el %s. El '
                'panorama completo del fraude, con las carpetas, las empresas y las facturas falsas, está en la investigación «El fraude en México»: aquí '
                'no se repite. Esto no es asesoría legal ni financiera.'
                % (b(ban['v']), b(ban['etq']), b(con['v']), b(con['etq']), b(C['perdida'][2]), b(C['perdida'][3]), b(C['condusef_t1'][2]), b(C['condusef_t1'][3]),
                   b(C['condusef_may'][2]).lower(), b(C['condusef_may'][3]), b(fr.GN_CITA))),
        'quien': ('El INEGI mide a las víctimas con su encuesta en hogares (ENVIPE) y separa el fraude bancario del fraude al consumidor. La CONDUSEF recibe '
                  'las reclamaciones contra bancos y otras instituciones financieras y publica sus cifras en comunicados y en su estadística. Las fiscalías '
                  'de los estados abren las carpetas de investigación. La Guardia Nacional recibe reportes. La lectura conjunta es de Auditavisión.'),
        'falta': _falta(pend),
        'pendiente_id': pend[0],
        'mapaTit': 'El fraude financiero, medición por medición', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'La encuesta del INEGI y las reclamaciones'),
        'cont': [
            {'ico': '🏦', 'tit': 'Fraude bancario', 'txt': b(ban['v']), 'etq': b(ban['etq']), 'est': ban['e']},
            {'ico': '🛒', 'tit': 'Fraude al consumidor', 'txt': b(con['v']), 'etq': b(con['etq']), 'est': con['e']},
            paso('💰', 'perdida'), paso('🔍', 'oculta'), paso('📨', 'condusef_t1'), paso('📈', 'condusef_may'),
            {'ico': '⏳', 'tit': 'Lo reclamado y lo devuelto en un año completo', 'txt': 'Pendiente', 'etq': b(_pend(pend[0])['que']), 'est': 'pendiente', 'pend': pend[0]},
            {'ico': '⏳', 'tit': 'El registro de financieras y el Portal de Fraudes', 'txt': 'Pendiente', 'etq': b(_pend(pend[1])['que']), 'est': 'pendiente', 'pend': pend[1]},
        ],
        'serieTit': 'Los dos tipos de fraude que mide la encuesta del INEGI',
        'serieTxt': ('Delitos estimados por la encuesta en hogares, por tipo. Son estimaciones de una encuesta a personas adultas: no son denuncias, '
                     'carpetas ni reclamaciones, y no dicen cuánto dinero se perdió en total.'),
        'serie': [
            {'k': 'Fraude bancario', 'v': k['env_b'], 'tx': '%s delitos estimados' % n(k['env_b']), 'sub': b(fu_tab['tx']), 'url': fu_tab['url'], 'est': ban['e']},
            {'k': 'Fraude al consumidor', 'v': k['env_c'], 'tx': '%s delitos estimados' % n(k['env_c']), 'sub': b(fu_tab['tx']), 'url': fu_tab['url'], 'est': con['e']},
        ],
        'rastroTit': 'Tres mediciones que no se suman ni se restan',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'Fraudes que estima la encuesta del INEGI', 'v': k['env'], 'tx': '%s fraudes estimados' % n(k['env']),
             'sub': 'Bancario y al consumidor, contra personas adultas · ' + b(fu_tab['tx']), 'url': fu_tab['url'], 'est': 'derivado'},
            {'k': 'Carpetas de investigación por fraude', 'v': k['n'], 'tx': '%s carpetas' % n(k['n']),
             'sub': 'Las que abrieron las fiscalías de los estados, sin separar el tipo · ' + b(k['tx']), 'url': k['url'], 'est': 'oficial'},
            {'k': 'Reclamaciones ante la CONDUSEF en un trimestre', 'v': t1['reclamaciones'], 'tx': '%s reclamaciones' % n(t1['reclamaciones']),
             'sub': 'Todas las recibidas en %s, no solo las de fraude · %s' % (b(t1['periodo']), b(C['condusef_t1'][7][0])), 'url': t1['url'], 'est': 'oficial'},
        ],
        'fuentes': _fu([(fu_tab['tx'], fu_tab['url']), C['perdida'][7], C['tasa'][7], C['condusef_t1'][7], C['condusef_may'][7], (k['tx'], k['url']), fr.GN_088,
                        ('CONDUSEF, portal del Gobierno de México', fr.CONDUSEF_URL), _pend_fu(pend[0])]),
        'acciones': [
            {'txt': 'Ver todas las cifras del fraude, con las reclamaciones ante la CONDUSEF', 'href': fr.ARCHIVO},
            {'txt': 'Abrir la investigación «El fraude en México»: la encuesta, las carpetas y la ley', 'href': hermana},
            {'txt': 'Revisar a una contraparte antes de pagar, en el Modo Inspector', 'href': sp.portal_liga('herramienta-inspector-padron.html')},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (fr.ARCHIVO, 'Explora los números', 'El fraude en números: las personas, las empresas y las reclamaciones, cada cifra con su documento', 'Ver las cifras',
                  hermana, 'La investigación hermana: el fraude en México, con las carpetas año por año y el tipo penal', 'Abrir la investigación'),
    }


# ---------------------------------------------------------------- Seguridad: el presupuesto frente a lo que se mide del delito
def _seguridad():
    import fraude as fr
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    C = {c[0]: c for c in fr.cifras()}
    FI = d['inspector_federal']['fuentes']
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']
    ids = ('defensa', 'marina', 'sspc')
    E = [_ente(d, i) for i in ids]
    R = [B.N('ramo-%s' % e['ramo']) for e in E]
    if any(r['x'] != e['av2026']['aprobado'] for r, e in zip(R, E)):
        raise SystemExit('auditorias_base.py: el presupuesto de un ramo de seguridad ya no es el mismo en la pestaña Números y en su ficha de ente')
    S = [_sector(d, 'Gobierno', s) for s in ('Defensa Nacional', 'Marina', 'Seguridad y Protección Ciudadana')]
    SF = _sector(d, 'Gasto Federalizado', 'Seguridad')
    r33 = d['panoramaErario']['federalizado']['componentes'][1]
    fasp = [c for c in r33['componentes'] if c['n'].startswith('FASP')]
    if len(fasp) != 1:
        raise SystemExit('auditorias_base.py: el fondo de seguridad ya no está una sola vez entre los del Ramo de aportaciones')
    fasp = fasp[0]
    a26, a25, corte = b(R[0]['y']), 'el año anterior', b(FI['av2026']['corte'])
    nom = [b(e['nombre']) for e in E]
    suma = round(sum(e['av2026']['aprobado'] for e in E), 1)
    aclarar = sum(s['porAclarar'] for s in S)
    pesos = lambda v: _mdp(v / 1e6)
    P_GN, P_INC, P_PEF = 'gn-presupuesto-desglose', 'sesnsp-incidencia-completa', 'pef-2027-decreto'
    ficha = lambda i: 'herramienta-inspector-entes.html#ente=federal:%s' % i

    return {
        'que': ('Tres ramos del Presupuesto concentran el gasto federal en seguridad y defensa. Para %s la Cámara de Diputados aprobó %s a la %s, %s a la %s '
                'y %s a la %s; al %s habían pagado %s, %s y %s. Sumados, lo aprobado da %s: es cuenta nuestra y no es «el gasto en seguridad» del país, porque '
                'deja fuera a las fiscalías, a los estados y a los municipios, e incluye tareas que no son de seguridad pública. De la Guardia Nacional no hay '
                'una cifra que afirmar: en la base el presupuesto está por ramo, no por unidad responsable, y ningún ramo lleva su nombre; su desglose va como '
                'pendiente. A los estados les baja además el fondo de seguridad del ramo de aportaciones (%s), con %s. Frente a ese dinero, lo que se mide del delito: según la encuesta del INEGI, el %s %s. '
                'De las carpetas de investigación, la base solo tiene integradas las de fraude: %s %s. La incidencia completa, delito por delito, sigue '
                'pendiente. El presupuesto y la incidencia se ponen lado a lado, nunca como causa y efecto: más dinero no prueba menos delito, ni al revés, y '
                'más carpetas puede querer decir que se denuncia más. De la revisión: en el grupo funcional de gobierno, la Auditoría Superior de la Federación '
                'hizo %s auditorías a la Defensa, %s a la Marina y %s a Seguridad y Protección Ciudadana, y dejó %s por aclarar entre las tres (%s); un monto '
                'por aclarar no es un daño probado.'
                % (a26, _mdp(E[0]['av2026']['aprobado']), nom[0], _mdp(E[1]['av2026']['aprobado']), nom[1], _mdp(E[2]['av2026']['aprobado']), nom[2], corte,
                   _mdp(E[0]['av2026']['pagado']), _mdp(E[1]['av2026']['pagado']), _mdp(E[2]['av2026']['pagado']), _mdp(suma),
                   b(fasp['n']), _mdp(fasp['m']), b(C['oculta'][2]), b(C['oculta'][3]), b(C['carpetas'][2]), b(C['carpetas'][3]),
                   n(S[0]['auditorias']), n(S[1]['auditorias']), n(S[2]['auditorias']), pesos(aclarar), b(asf['corto']))),
        'quien': ('La Cámara de Diputados aprueba cada año el presupuesto de la Defensa, la Marina y la Secretaría de Seguridad y Protección Ciudadana; la '
                  'Secretaría de Hacienda publica lo ejercido en la Cuenta Pública y el avance trimestral. El INEGI mide a las víctimas con su encuesta en '
                  'hogares. Las fiscalías abren las carpetas de investigación y el Secretariado Ejecutivo del Sistema Nacional de Seguridad Pública las '
                  'publica. La Auditoría Superior de la Federación revisa el gasto. Las sumas y la lectura son de Auditavisión.'),
        'falta': _falta([P_GN, P_INC, P_PEF]),
        'pendiente_id': P_GN,
        'mapaTit': 'El dinero de la seguridad y lo que se mide del delito', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'El presupuesto y la incidencia, lado a lado'),
        'cont': [
            {'ico': '🪖', 'tit': 'Aprobado a la %s para %s' % (nom[0], a26), 'txt': _mdp(E[0]['av2026']['aprobado']),
             'etq': '%s. Pagado al %s: %s' % (b(R[0]['fu']['tx']), corte, _mdp(E[0]['av2026']['pagado'])), 'est': R[0]['e']},
            {'ico': '⚓', 'tit': 'Aprobado a la %s para %s' % (nom[1], a26), 'txt': _mdp(E[1]['av2026']['aprobado']),
             'etq': '%s. Pagado al %s: %s' % (b(R[1]['fu']['tx']), corte, _mdp(E[1]['av2026']['pagado'])), 'est': R[1]['e']},
            {'ico': '🚓', 'tit': 'Aprobado a la %s para %s' % (nom[2], a26), 'txt': _mdp(E[2]['av2026']['aprobado']),
             'etq': '%s. Pagado al %s: %s' % (b(R[2]['fu']['tx']), corte, _mdp(E[2]['av2026']['pagado'])), 'est': R[2]['e']},
            {'ico': '➕', 'tit': 'Los tres ramos, sumados', 'txt': _mdp(suma),
             'etq': 'Operación: %s + %s + %s. No es el gasto en seguridad del país: faltan las fiscalías, los estados y los municipios'
                    % (_mdp(E[0]['av2026']['aprobado']), _mdp(E[1]['av2026']['aprobado']), _mdp(E[2]['av2026']['aprobado'])), 'est': 'derivado'},
            {'ico': '🗺️', 'tit': 'El fondo de seguridad que baja a los estados', 'txt': _mdp(fasp['m']),
             'etq': '%s, dentro del %s (%s)' % (b(fasp['n']), b(r33['nombre']), b(r33['clave'])), 'est': r33['estado']},
            {'ico': '🔍', 'tit': b(C['oculta'][1]), 'txt': b(C['oculta'][2]), 'etq': b(C['oculta'][3]), 'est': C['oculta'][4]},
            {'ico': '🏛️', 'tit': 'Carpetas de investigación por fraude, las únicas integradas', 'txt': b(C['carpetas'][2]),
             'etq': '%s. Una carpeta es una investigación, no una víctima ni una condena' % b(C['carpetas'][3]), 'est': C['carpetas'][4]},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en los tres sectores', 'txt': pesos(aclarar),
             'etq': 'Operación: %s (Defensa) + %s (Marina) + %s (Seguridad y Protección Ciudadana), en el grupo de gobierno (%s). Por aclarar no es un daño probado'
                    % (pesos(S[0]['porAclarar']), pesos(S[1]['porAclarar']), pesos(S[2]['porAclarar']), b(asf['corto'])), 'est': 'derivado'},
            _pend_paso('El presupuesto de la Guardia Nacional', P_GN),
            _pend_paso('La incidencia delictiva completa', P_INC),
        ],
        'serieTit': 'Lo aprobado para %s: los tres ramos y el fondo que baja a los estados' % a26,
        'serieTxt': ('Lo que la Cámara de Diputados aprobó, en millones de pesos. Cada ramo es el de toda la secretaría, con tareas que no son de seguridad '
                     'pública; el fondo es dinero federal que ejercen los estados.'),
        'serie': [{'k': nom[i], 'v': E[i]['av2026']['aprobado'], 'tx': _mdp(E[i]['av2026']['aprobado']), 'sub': b(R[i]['fu']['tx']), 'url': R[i]['fu']['url'],
                   'est': R[i]['e']} for i in range(len(E))]
                 + [{'k': b(fasp['n']), 'v': round(fasp['m'], 1), 'tx': _mdp(fasp['m']), 'sub': '%s (%s)' % (b(r33['nombre']), b(r33['clave'])),
                     'url': R[0]['fu']['url'], 'est': r33['estado']}],
        'rastroTit': 'Lo que ejercieron %s, según la Cuenta Pública' % a25,
        'rastroEst': 'oficial',
        'rastro': [{'k': nom[i], 'v': E[i]['cp2025']['ejercido'], 'tx': '%s ejercidos' % _mdp(E[i]['cp2025']['ejercido']),
                    'sub': 'Presupuesto original: %s · %s' % (_mdp(E[i]['cp2025']['original']), b(FI['cp2025']['corto'])), 'url': FI['cp2025']['url'], 'est': 'oficial'}
                   for i in range(len(E))],
        'fuentes': _fu([(R[0]['fu']['tx'], R[0]['fu']['url']), (FI['cp2025']['corto'], FI['cp2025']['url']), (FI['av2026']['corto'], FI['av2026']['url']),
                        C['oculta'][7], C['carpetas'][7], (asf['doc'], asf['url']), _pend_fu(P_GN), _pend_fu(P_INC)]),
        'acciones': [
            {'txt': 'Abrir la ficha de la Defensa: lo aprobado, lo pagado y lo que revisó la ASF', 'href': ficha('defensa')},
            {'txt': 'Abrir la ficha de Seguridad y Protección Ciudadana', 'href': ficha('sspc')},
            {'txt': 'Ver el fraude y la cifra oculta estado por estado, en el Planisferio', 'href': 'planisferio.html?d=penal'},
            {'txt': 'Ver todos los ramos del Presupuesto, uno junto al otro', 'href': 'numeros-ramos-y-dependencias.html'},
        ],
        '_ruta': (ficha('defensa'), 'Explora los números', 'La ficha de cada dependencia en el Auditor de entes: su estado de cuenta y lo que la ASF dejó por aclarar', 'Abrir la ficha',
                  'planisferio.html?d=penal', 'La dimensión penal del Planisferio: la encuesta del INEGI y las carpetas por fraude, estado por estado', 'Abrir el Planisferio'),
    }


# ---------------------------------------------------------------- Universidades, becas y lo que observó la ASF
def _universidades():
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    sep = _ente(d, 'sep')
    R = B.N('ramo-%s' % sep['ramo'])
    if R['x'] != sep['av2026']['aprobado']:
        raise SystemExit('auditorias_base.py: el presupuesto de la SEP ya no es el mismo en la pestaña Números y en su ficha de ente')
    MIR = {m['clave']: m for m in d['cuentaFederal2024']['evaluacion_social_mir']}
    becas = [MIR[c] for c in ('S072', 'S311') if c in MIR]
    if len(becas) != 2 or any(m['estado_montos'] != 'oficial' or not m.get('devengado_mdp') for m in becas):
        raise SystemExit('auditorias_base.py: las dos becas ya no traen su monto oficial de la Cuenta Pública: vuelve a leer esta entrada')
    a_cp = b(B.N('mir-S176')['y'])
    FI = d['inspector_federal']['fuentes']
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']
    S_ep, S_gf = _sector(d, 'Desarrollo Social', 'Educación Pública'), _sector(d, 'Gasto Federalizado', 'Educación')
    col = _col('robles-sedesol-convenios-universidades')
    cif = col['cifras']
    miles = [c for c in cif if c['valor'].endswith('miles de pesos')]
    if len(miles) < 3 or any(c['estado'] != 'oficial' for c in miles):
        raise SystemExit('auditorias_base.py: la columna de los convenios con universidades ya no trae sus cifras como estaban: vuelve a leer esta entrada')
    rev, recup = miles[0], [c for c in miles if 'Recuperaciones' in c['etq']]
    if len(recup) != 1:
        raise SystemExit('auditorias_base.py: la columna de los convenios ya no trae las recuperaciones probables')
    recup = recup[0]
    a26, corte = b(R['y']), b(FI['av2026']['corte'])
    pesos = lambda v: _mdp(v / 1e6)
    P_UNI, P_PAD, P_RES = 'univ-subsidio-auditorias', 'prog-padrones-beneficiarios', 'prog-resultados'
    preg = _banco('¿Cuánto se gasta en educación?')
    ficha = 'herramienta-inspector-entes.html#ente=federal:sep'
    num = lambda c: float(c['valor'].split(' ')[0].replace(',', ''))

    def beca(m):
        return '%s (%s): %s aprobados y %s devengados' % (b(m['programa']), b(m['clave']), _mdp(m['aprobado_mdp']), _mdp(m['devengado_mdp']))

    return {
        'que': ('Para %s la Secretaría de Educación Pública tiene aprobados %s, de los que al %s había pagado %s. Es todo el ramo: ahí van la operación de la '
                'secretaría, las becas y los subsidios a las universidades, y la base no lo tiene programa por programa. De las becas sí consta lo que ya se '
                'gastó: en la Cuenta Pública de %s, reproducida por la Auditoría Superior de la Federación, %s; y %s. «Devengado» es lo que se reconoció como '
                'gasto, no lo que recibió cada estudiante: cuántas personas tienen cada beca y qué resultado da siguen pendientes. De las universidades '
                'públicas, lo cotejado es un caso con su documento, el de los %s: %s, y %s de recuperaciones probables. Son presunciones de '
                'daño que se tienen que aclarar, no un desvío probado, y una acusación no es una condena. Lo que no está en la base es el panorama: el '
                'subsidio federal de cada universidad pública y las auditorías que la ASF les ha hecho en los años siguientes van como pendiente, sin cifras '
                'de prensa. De la revisión más reciente: en el sector Educación Pública la ASF hizo %s auditorías, con %s pliegos de observaciones y %s por '
                'aclarar; y en el dinero de educación que baja a los estados, %s auditorías y %s por aclarar (%s). Un monto por aclarar no es un daño probado.'
                % (a26, b(R['v']), corte, _mdp(sep['av2026']['pagado']), a_cp, beca(becas[0]), beca(becas[1]), b(rev['etq']), b(rev['valor']),
                   b(recup['valor']), n(S_ep['auditorias']), n(S_ep['PO']), pesos(S_ep['porAclarar']), n(S_gf['auditorias']), pesos(S_gf['porAclarar']), b(asf['corto']))),
        'quien': ('La Cámara de Diputados aprueba el presupuesto de la Secretaría de Educación Pública, que opera las becas y transfiere los subsidios a las '
                  'universidades públicas. Cada universidad ejerce su dinero y rinde cuentas de él. La Secretaría de Hacienda publica lo gastado en la '
                  'Cuenta Pública. La Auditoría Superior de la Federación revisa a la secretaría, a las universidades y el dinero de educación que baja a '
                  'los estados. La lectura conjunta es de Auditavisión.'),
        'falta': _falta([P_UNI, P_PAD, P_RES]),
        'pendiente_id': P_UNI,
        'mapaTit': 'La educación pública, cuenta por cuenta', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'El ramo, las becas y lo que observó la ASF'),
        'cont': [
            {'ico': '🏛️', 'tit': 'Aprobado a la Secretaría de Educación Pública para %s' % a26, 'txt': b(R['v']),
             'etq': '%s. Es todo el ramo, no solo las becas ni las universidades. Pagado al %s: %s' % (b(R['fu']['tx']), corte, _mdp(sep['av2026']['pagado'])), 'est': R['e']},
        ] + [
            {'ico': '🎒', 'tit': 'Devengado en %s' % b(m['programa']), 'txt': _mdp(m['devengado_mdp']),
             'etq': 'de %s aprobados en %s. %s' % (_mdp(m['aprobado_mdp']), a_cp, b(m['fuente_montos'].split(':')[0])), 'est': m['estado_montos']} for m in becas
        ] + [
            {'ico': '🧾', 'tit': 'Convenios con universidades que revisó la ASF', 'txt': b(rev['valor']), 'etq': b(rev['etq']), 'est': rev['estado']},
            {'ico': '⚖️', 'tit': 'Recuperaciones probables de esa auditoría', 'txt': b(recup['valor']),
             'etq': '%s. Es una presunción que se tiene que aclarar, no un desvío probado' % b(recup['fuente']), 'est': recup['estado']},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en el sector Educación Pública', 'txt': pesos(S_ep['porAclarar']),
             'etq': '%s auditorías y %s pliegos de observaciones (%s). Por aclarar no es un daño probado' % (n(S_ep['auditorias']), n(S_ep['PO']), b(asf['corto'])),
             'est': 'oficial'},
            {'ico': '🗺️', 'tit': 'Por aclarar en la educación que baja a los estados', 'txt': pesos(S_gf['porAclarar']),
             'etq': '%s auditorías y %s pliegos de observaciones en el gasto federalizado (%s)' % (n(S_gf['auditorias']), n(S_gf['PO']), b(asf['corto'])), 'est': 'oficial'},
            _pend_paso('El subsidio y las auditorías de cada universidad', P_UNI),
            _pend_paso('Cuántos estudiantes reciben cada beca', P_PAD),
            _pend_paso('Qué resultado tienen las becas', P_RES),
        ],
        'serieTit': 'Las dos becas en la Cuenta Pública de %s: lo aprobado y lo devengado' % a_cp,
        'serieTxt': ('Lo que la Cuenta Pública da de cada beca, en millones de pesos. No dice cuántos estudiantes la recibieron ni si siguieron en la '
                     'escuela: eso lo dirían su padrón y sus evaluaciones, que siguen pendientes.'),
        'serie': [x for m in becas for x in (
            {'k': '%s · aprobado' % b(m['clave']), 'v': round(m['aprobado_mdp'], 1), 'tx': _mdp(m['aprobado_mdp']), 'sub': b(m['programa']), 'url': m['url'], 'est': m['estado_montos']},
            {'k': '%s · devengado' % b(m['clave']), 'v': round(m['devengado_mdp'], 1), 'tx': _mdp(m['devengado_mdp']), 'sub': b(m['programa']), 'url': m['url'], 'est': m['estado_montos']})],
        'rastroTit': 'El caso cotejado: los convenios con universidades que auditó la ASF',
        'rastroEst': 'oficial',
        'rastro': [{'k': b(c['etq']), 'v': num(c), 'tx': b(c['valor']), 'sub': b(c['fuente']), 'url': c['url'], 'est': c['estado']}
                   for c in sorted(miles, key=lambda c: (-num(c), c['etq']))],
        'fuentes': _fu([(R['fu']['tx'], R['fu']['url']), (FI['av2026']['corto'], FI['av2026']['url'])]
                       + [('ASF, auditoría a %s (%s)' % (b(m['programa']), b(m['clave'])), m['url']) for m in becas]
                       + [(f['nombre'], f['url']) for f in col['fuentes'][:2]]
                       + [(asf['doc'], asf['url']), _pend_fu(P_UNI), _pend_fu(P_PAD)]),
        'acciones': [
            {'txt': 'Abrir la ficha de la SEP: lo aprobado, lo pagado y lo que revisó la ASF', 'href': ficha},
            {'txt': 'Ver la investigación de los programas sociales: lo gastado, lo aprobado y lo propuesto', 'href': 'auditoria-programas-sociales-2027.html'},
            {'txt': 'Leer el estado de resultados del gobierno, con las becas y su auditoría', 'href': 'numeros-estado-de-resultados.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (ficha, 'Explora los números', 'La ficha de la SEP en el Auditor de entes: su estado de cuenta, su salud financiera y lo que la ASF dejó por aclarar', 'Abrir la ficha',
                  'numeros-estado-de-resultados.html', 'El estado de resultados: lo aprobado y lo gastado de cada beca, con su auditoría de la ASF', 'Ver los resultados'),
    }


# ---------------------------------------------------------------- Compras municipales y obra con los fondos municipales del Ramo de aportaciones
def _compras_mun():
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    M = d['panoramaErario']['municipal']
    F = {f['nombre']: f for f in M['fuentes']}
    if sorted(F) != ['FISMDF', 'FORTAMUN'] or any(f['estado'] != 'oficial' for f in F.values()) \
            or round(sum(f['montoMdp'] for f in F.values()), 1) != round(M['etiquetadoMdp'], 1):
        raise SystemExit('auditorias_base.py: los dos fondos municipales ya no suman lo que la base cifra como municipal')
    r33 = d['panoramaErario']['federalizado']['componentes'][1]
    R = B.N('ramo-33')
    if round(r33['montoMdp'], 1) != R['x']:
        raise SystemExit('auditorias_base.py: el Ramo de aportaciones ya no es el mismo en la pestaña Números y en el panorama del erario')
    a26 = b(R['y'])
    S = _sector(d, 'Gasto Federalizado', 'Infraestructura Social')
    asf = d['cuenta_publica_asf']['fuentes']['MDB2024']
    ruta_i = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'auditor', 'data', 'comprasmx', 'inst.js')
    tx_i = open(ruta_i, encoding='utf-8').read()
    meta = json.loads(tx_i[tx_i.index('{'):tx_i.rindex('}') + 1])['meta']
    NV = meta['niveles']
    rot = (('APF', 'Federal'), ('GE', 'Estatal'), ('GM', 'Municipal'))
    if any(k not in NV for k, _ in rot):
        raise SystemExit('auditorias_base.py: el catálogo de contratos ya no trae sus tres niveles de gobierno')
    gm = NV['GM']
    col = _col('abelina-lopez-corte-invalida-auditoria-estatal')
    pliego = col['cifras'][0]
    if 'invalidado' not in pliego['etq'] or pliego['estado'] != 'oficial':
        raise SystemExit('auditorias_base.py: la columna de la auditoría estatal de Acapulco ya no abre con su pliego invalidado: vuelve a leer esta entrada')
    pesos = lambda v: _mdp(v / 1e6)
    P_CMX, P_MUN, P_LEY = 'cmx-recursos-propios', 'municipios-sin-cuenta', 'leyes-municipales'
    preg = _banco('¿Qué es el Ramo 33?')
    anios = '%s a %s' % (b(meta['anios'][0]), b(meta['anios'][-1]))
    hermana = 'auditoria-ramo-33.html'

    return {
        'que': ('A los municipios les llegan dos fondos del %s con el destino fijado por la ley: el %s, con %s, y el %s, con %s, para %s. Juntos son %s, lo '
                'único que el Presupuesto identifica como municipal de origen. Aunque los ejerza el ayuntamiento, siguen siendo dinero federal, y por eso '
                'los revisa la Auditoría Superior de la Federación: en la infraestructura social del gasto federalizado hizo %s auditorías, con %s pliegos de '
                'observaciones y %s por aclarar (%s). Un monto por aclarar no es un daño probado. De las compras, el catálogo de contratos de %s tiene %s '
                'contratos rotulados como municipales, por %s. Son solo los que los ayuntamientos reportaron en CompraNet o ComprasMX, que la ley pide cuando '
                'la compra lleva recursos federales: lo que un municipio compra con sus ingresos propios no está ahí, así que pocos contratos nunca se leen '
                'como «compra poco», e importe contratado no es pagado. Un caso cotejado enseña quién puede auditar ese dinero: la Suprema Corte dejó sin '
                'efecto una auditoría estatal al fondo de infraestructura de un municipio (%s: %s). La Corte resolvió quién tiene facultades para revisarlo, '
                'no si el dinero se gastó bien o mal. Cómo nació el ramo y cómo se reparte está en su propia investigación: aquí no se repite.'
                % (b(r33['nombre']), b(F['FORTAMUN']['nombreLargo']), _mdp(F['FORTAMUN']['montoMdp']), b('FISMDF'), _mdp(F['FISMDF']['montoMdp']), a26,
                   _mdp(M['etiquetadoMdp']), n(S['auditorias']), n(S['PO']), pesos(S['porAclarar']), b(asf['corto']), anios, n(gm[0]), pesos(gm[1]),
                   b(pliego['valor']), b(pliego['etq'][0].lower() + pliego['etq'][1:]))),
        'quien': ('El Congreso de la Unión fija los fondos en la Ley de Coordinación Fiscal y la Cámara de Diputados aprueba su monto cada año. Los estados '
                  'los entregan a los municipios, y cada ayuntamiento decide las obras y las contrata. La Auditoría Superior de la Federación revisa ese '
                  'dinero federal; el congreso de cada estado revisa la cuenta pública municipal. La Secretaría Anticorrupción y Buen Gobierno publica los '
                  'contratos reportados. La lectura conjunta es de Auditavisión.'),
        'falta': _falta([P_CMX, P_MUN, P_LEY]),
        'pendiente_id': P_CMX,
        'mapaTit': 'El dinero municipal, del fondo al contrato', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'Los fondos, los contratos y la revisión'),
        'cont': [
            {'ico': '🏛️', 'tit': '%s para %s' % (b(F['FORTAMUN']['nombre']), a26), 'txt': _mdp(F['FORTAMUN']['montoMdp']),
             'etq': '%s (%s; %s)' % (b(F['FORTAMUN']['nombreLargo']), b(F['FORTAMUN']['clave']), b(F['FORTAMUN']['ley'])), 'est': F['FORTAMUN']['estado']},
            {'ico': '🚰', 'tit': '%s para %s' % (b(F['FISMDF']['nombre']), a26), 'txt': _mdp(F['FISMDF']['montoMdp']),
             'etq': '%s (%s; %s)' % (b(F['FISMDF']['nombreLargo']), b(F['FISMDF']['clave']), b(F['FISMDF']['ley'])), 'est': F['FISMDF']['estado']},
            {'ico': '➕', 'tit': 'Los dos fondos municipales, sumados', 'txt': _mdp(M['etiquetadoMdp']),
             'etq': 'Operación: %s + %s. Es lo único que el Presupuesto cifra como municipal de origen' % (_mdp(F['FORTAMUN']['montoMdp']), _mdp(F['FISMDF']['montoMdp'])),
             'est': 'derivado'},
            {'ico': '🧾', 'tit': 'Contratos rotulados como municipales en el catálogo', 'txt': n(gm[0]),
             'etq': 'por %s, de %s. Solo lo que los municipios reportaron en CompraNet o ComprasMX; importe contratado no es pagado' % (pesos(gm[1]), anios),
             'est': 'derivado'},
            {'ico': '🔎', 'tit': 'Por aclarar ante la ASF en infraestructura social', 'txt': pesos(S['porAclarar']),
             'etq': '%s auditorías y %s pliegos de observaciones en el gasto federalizado (%s). Por aclarar no es un daño probado'
                    % (n(S['auditorias']), n(S['PO']), b(asf['corto'])), 'est': 'oficial'},
            {'ico': '⚖️', 'tit': 'El caso de quién puede auditar el fondo', 'txt': b(pliego['valor']),
             'etq': '%s (%s). La Corte resolvió la competencia, no si el dinero se gastó bien o mal' % (b(pliego['etq']), b(pliego['fuente'])), 'est': pliego['estado']},
            _pend_paso('Las compras con recursos propios', P_CMX),
            _pend_paso('Los municipios que no reportaron su cuenta', P_MUN),
        ],
        'serieTit': 'Los fondos del ramo de aportaciones para %s: dos son municipales' % a26,
        'serieTxt': ('Lo aprobado a cada fondo, en millones de pesos. Solo el de fortalecimiento municipal y la parte municipal del de infraestructura '
                     'social llegan al ayuntamiento; los demás los ejercen los estados.'),
        'serie': [{'k': b(c['n']), 'v': round(c['m'], 1), 'tx': _mdp(c['m']), 'sub': '%s (%s)' % (b(r33['nombre']), b(r33['clave'])), 'url': R['fu']['url'], 'est': r33['estado']}
                  for c in sorted(r33['componentes'], key=lambda c: (-c['m'], c['n']))],
        'rastroTit': 'Los contratos del catálogo, por el nivel de gobierno que los reportó',
        'rastroEst': 'derivado',
        'rastro': [{'k': t, 'v': NV[k][0], 'tx': '%s contratos' % n(NV[k][0]), 'sub': 'por %s · conteo de Auditavisión sobre los Datos Abiertos, %s' % (pesos(NV[k][1]), anios),
                    'url': meta['url'], 'est': 'derivado'} for k, t in rot],
        'fuentes': _fu([(R['fu']['tx'], R['fu']['url']), (asf['doc'], asf['url']), (meta['fuente'], meta['url'])]
                       + [(f['nombre'], f['url']) for f in col['fuentes'][:2]] + [_pend_fu(P_CMX), _pend_fu(P_MUN)]),
        'acciones': [
            {'txt': 'Buscar los contratos de un municipio en el catálogo', 'href': 'contratos-publicos.html?niv=GM'},
            {'txt': 'Abrir la investigación del ramo: cómo nació y cómo se reparte', 'href': hermana},
            {'txt': 'Ver lo que recibe y lo que gasta cada municipio, en el Planisferio', 'href': 'planisferio.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': ('contratos-publicos.html?niv=GM', 'Explora los números', 'El catálogo de contratos, filtrado por el nivel municipal: cada institución con lo que reportó', 'Abrir el catálogo',
                  hermana, 'La investigación hermana: el origen del ramo y el reparto de sus fondos', 'Abrir la investigación'),
    }


# ---------------------------------------------------------------- El aire, las emisiones y el gasto en energía y ambiente
def _aire():
    import pendientes
    import troncales
    d = pendientes.db()
    B = troncales.Base(d)
    C = d['cuentas_ecologicas']
    refs = {r['id']: r for r in d['referencias_legales']}
    url_c = refs[C['ref_fuente']]['url']
    deg, ago, prot, dano = C['degradacion'], C['agotamiento'], C['gasto_proteccion_ambiental'], C['ctada']
    aire = [c for c in deg['componentes'] if c['id'] == 'aire']
    hid = [c for c in ago['componentes'] if c['id'] == 'hidrocarburos']
    if len(aire) != 1 or len(hid) != 1 or aire[0]['estado'] != 'oficial' or max(c['monto_mdp'] for c in deg['componentes']) != aire[0]['monto_mdp']:
        raise SystemExit('auditorias_base.py: las emisiones al aire ya no son el mayor renglón oficial de la degradación: vuelve a leer esta entrada')
    aire, hid = aire[0], hid[0]
    amb, ene = _ente(d, 'semarnat'), _ente(d, 'energia')
    R16, R18 = B.N('ramo-%s' % amb['ramo']), B.N('ramo-%s' % ene['ramo'])
    if R16['x'] != amb['av2026']['aprobado'] or R18['x'] != ene['av2026']['aprobado']:
        raise SystemExit('auditorias_base.py: el presupuesto de los ramos de ambiente o de energía ya no es el mismo en la pestaña Números y en su ficha')
    FI = d['inspector_federal']['fuentes']
    anio_c, a26, corte = b(str(C['ejercicio'])), b(R16['y']), b(FI['av2026']['corte'])
    pct_aire = round(aire['monto_mdp'] / dano['total_mdp'] * 100, 1)
    P_INV, P_CAL, P_TRA, P_CEEM = 'inecc-inventario-emisiones', 'aire-calidad-ciudades', 'energia-transicion-gasto', 'ambiente-2'
    preg = _banco('¿Cuánto cuesta el daño ambiental?')
    obs = 'herramienta-ambiente.html'
    fu_c = 'INEGI, %s %s' % (C['titulo'], C['ejercicio'])

    return {
        'que': ('El INEGI le pone precio al aire sucio. En sus cuentas económicas y ecológicas de %s, las emisiones al aire costaron %s, %s %% del PIB: es '
                'el renglón más caro de toda la cuenta ambiental, %s de cada cien pesos del costo total por agotamiento y degradación (%s). Es una valoración '
                'económica del daño, no una medición de la calidad del aire: no dice cuántas toneladas se emitieron, en qué ciudad se respira peor ni '
                'cuántos días hubo contingencia. Junto a esa cuenta, el agotamiento de hidrocarburos costó %s. Del otro lado está lo que se gasta: el sector '
                'público destinó %s a proteger el ambiente (%s); son dos cuentas distintas y una no se resta de la otra. En el presupuesto federal de %s, '
                'el ramo ambiental tiene aprobados %s y el de energía, %s; al %s habían pagado %s y %s. Ninguno de los dos es «gasto en transición energética»: '
                'cada uno es todo el presupuesto de su secretaría, y la base no lo tiene desglosado por programa, así que no se afirma cuánto va a energías '
                'limpias ni cuánto a combustibles. Tampoco están en la base el inventario nacional de emisiones ni la calidad del aire ciudad por ciudad: '
                'van como pendientes, sin cifras de prensa ni metas que no consten en un documento cotejado.'
                % (anio_c, _mdp(aire['monto_mdp']), b(str(aire['pct_pib'])), b('%g' % pct_aire), _mdp(dano['total_mdp']), _mdp(hid['monto_mdp']),
                   _mdp(prot['monto_mdp']), b(prot['cobertura'][0].lower() + prot['cobertura'][1:]).replace(' (', ': ').replace(')', ''), a26, b(R16['v']), b(R18['v']), corte,
                   _mdp(amb['av2026']['pagado']), _mdp(ene['av2026']['pagado']))),
        'quien': ('El INEGI calcula el costo del daño ambiental en sus cuentas económicas y ecológicas. El Instituto Nacional de Ecología y Cambio '
                  'Climático elabora el inventario de emisiones y reúne el monitoreo de la calidad del aire que operan los gobiernos locales. La Cámara de '
                  'Diputados aprueba el presupuesto de la SEMARNAT y de la Secretaría de Energía, y Hacienda publica su avance. Los porcentajes son cuenta '
                  'de Auditavisión.'),
        'falta': _falta([P_INV, P_CAL, P_TRA, P_CEEM]),
        'pendiente_id': P_INV,
        'mapaTit': 'El aire en las cuentas: lo que cuesta y lo que se gasta', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'El costo del aire sucio y el presupuesto'),
        'cont': [
            {'ico': '🏭', 'tit': 'Lo que costaron las emisiones al aire en %s' % anio_c, 'txt': _mdp(aire['monto_mdp']),
             'etq': '%s %% del PIB (%s). Es una valoración económica del daño, no una medición de la calidad del aire' % (b(str(aire['pct_pib'])), b(fu_c)), 'est': aire['estado']},
            {'ico': '➗', 'tit': 'De cada cien pesos del daño ambiental, por el aire', 'txt': '%s %%' % b('%g' % pct_aire),
             'etq': 'Operación: %s ÷ %s (%s)' % (_mdp(aire['monto_mdp']), _mdp(dano['total_mdp']), b(dano['nombre'])), 'est': 'derivado'},
            {'ico': '🛢️', 'tit': b(hid['nombre']), 'txt': _mdp(hid['monto_mdp']),
             'etq': 'en %s, dentro del agotamiento de recursos naturales (%s)' % (anio_c, b(fu_c)), 'est': hid['estado']},
            {'ico': '🛡️', 'tit': 'Lo que gastó el sector público en proteger el ambiente', 'txt': _mdp(prot['monto_mdp']),
             'etq': '%s. No se resta del costo del daño: son dos cuentas distintas' % b(prot['cobertura']), 'est': prot['estado']},
            {'ico': '🌿', 'tit': 'Aprobado al ramo ambiental para %s' % a26, 'txt': b(R16['v']),
             'etq': '%s (%s). Pagado al %s: %s' % (b(R16['n']), b(R16['fu']['tx']), corte, _mdp(amb['av2026']['pagado'])), 'est': R16['e']},
            {'ico': '⚡', 'tit': 'Aprobado al ramo de energía para %s' % a26, 'txt': b(R18['v']),
             'etq': '%s (%s). Es todo el ramo, no el gasto en transición energética. Pagado al %s: %s' % (b(R18['n']), b(R18['fu']['tx']), corte, _mdp(ene['av2026']['pagado'])),
             'est': R18['e']},
            _pend_paso('Cuánto se emite: el inventario nacional', P_INV),
            _pend_paso('La calidad del aire, ciudad por ciudad', P_CAL),
            _pend_paso('Cuánto se gasta en transición energética', P_TRA),
        ],
        'serieTit': 'La degradación del ambiente en %s, renglón por renglón' % anio_c,
        'serieTxt': ('Lo que el INEGI calcula que costó cada tipo de degradación, en millones de pesos. Es el costo del daño, no un gasto del gobierno, '
                     'y no mide cuánta contaminación hubo.'),
        'serie': [{'k': b(c['nombre']), 'v': c['monto_mdp'], 'tx': _mdp(c['monto_mdp']), 'sub': b(fu_c), 'url': url_c, 'est': c['estado']}
                  for c in sorted(deg['componentes'], key=lambda c: (-c['monto_mdp'], c['nombre']))],
        'rastroTit': 'Cuatro cuentas que no se restan: el daño, la protección y dos ramos',
        'rastroEst': 'oficial',
        'rastro': [
            {'k': 'Costo de las emisiones al aire', 'v': aire['monto_mdp'], 'tx': _mdp(aire['monto_mdp']), 'sub': 'Valoración del INEGI para %s · %s' % (anio_c, b(fu_c)),
             'url': url_c, 'est': aire['estado']},
            {'k': 'Gasto público en protección ambiental', 'v': prot['monto_mdp'], 'tx': _mdp(prot['monto_mdp']), 'sub': b(prot['cobertura']), 'url': url_c, 'est': prot['estado']},
            {'k': 'Ramo de energía, aprobado para %s' % a26, 'v': R18['x'], 'tx': b(R18['v']), 'sub': b(R18['fu']['tx']), 'url': R18['fu']['url'], 'est': R18['e']},
            {'k': 'Ramo ambiental, aprobado para %s' % a26, 'v': R16['x'], 'tx': b(R16['v']), 'sub': b(R16['fu']['tx']), 'url': R16['fu']['url'], 'est': R16['e']},
        ],
        'fuentes': _fu([(fu_c, url_c), (R16['fu']['tx'], R16['fu']['url']), (FI['av2026']['corto'], FI['av2026']['url']), _pend_fu(P_INV), _pend_fu(P_CAL), _pend_fu(P_TRA)]),
        'acciones': [
            {'txt': 'Abrir el Observatorio Ambiental: el reloj del daño, el PIB verde y el presupuesto', 'href': obs},
            {'txt': 'Ver el costo del daño ambiental, renglón por renglón', 'href': 'datos-ambiente-desglose.html'},
            {'txt': 'Ver el ambiente estado por estado en el Planisferio', 'href': 'planisferio.html?d=ambiental'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (obs, 'Explora los números', 'El Observatorio Ambiental: lo que cuesta el daño, lo que se gasta en proteger y los proyectos con alerta', 'Abrir el Observatorio',
                  'datos-ambiente-desglose.html', 'El desglose del daño ambiental: el agotamiento y la degradación, con el documento del INEGI', 'Ver el desglose'),
    }


# ---------------------------------------------------------------- Nepotismo y conflictos de interés: lo que prohíbe la ley y lo que no se publica
def _nepotismo():
    import informe_semestral as ise
    import monetizacion
    import nepotismo as ne
    import servicios_planes as sp
    N = ne.bot()
    L = {x['k']: x for x in N['l']}
    if sorted(L) != ['cpf', 'ele', 'lgra']:
        raise SystemExit('auditorias_base.py: la calculadora de parentesco ya no lee sus tres leyes: vuelve a leer esta entrada')
    alc = {k: sum(1 for p in N['p'] if p['r'][k] == 'si') for k in L}
    tot = len(N['p'])
    san = [c for c in monetizacion.contadores() if c[0] == 'sancionados']
    den = dict(ise.DENUNCIAS)
    if len(san) != 1 or 'Sentencia' not in den or sum(den.values()) != ise.DH_TOTAL:
        raise SystemExit('auditorias_base.py: el Directorio de sancionados o las denuncias del informe semestral ya no están como estaban')
    san = san[0]
    P_NEP, P_ASF = 'nepotismo-sanciones', 'asf-sanciones-efectividad'
    preg = _banco('¿Hasta qué grado de parentesco es nepotismo?')
    plano = lambda s: b(s[0].lower() + s[1:].rstrip('.'))

    return {
        'que': ('La ley castiga tres conductas distintas y no las mezcla. La primera está en la ley de responsabilidades (%s). %s La segunda, en el '
                'código penal (%s). %s La tercera, en la Constitución (%s): impide a un familiar %s. Cada una alcanza a parientes distintos: de los %s parentescos de la '
                'calculadora, a %s los alcanza la falta administrativa, a %s el delito y a %s la regla electoral. Tener un pariente en el gobierno no es una '
                'falta: lo es usar el cargo para nombrarlo o para darle un contrato. Un apellido igual es una pista para pedir documentos, nunca una prueba; '
                'a los familiares que no son servidores públicos no se les nombra, y una acusación no es una condena. Lo que no se puede afirmar es cuánto '
                'se castiga: cuántas personas han sido sancionadas por nepotismo no está en la base, y el directorio que sí está integrado es de proveedores '
                'y contratistas (%s %s), no de servidores públicos. De la Auditoría Superior de la Federación consta lo que promueve, no cómo termina: de sus '
                '%s denuncias penales, %s dicen «Sentencia» sin decir si fue condenatoria ni la pena, y cuántas de sus observaciones acaban en una sanción '
                'firme sigue pendiente. La ASF no audita parentescos: revisa el dinero, y lo que encuentra lo manda a quien sí puede sancionar.'
                % (b(L['lgra']['a']), b(L['lgra']['d']), b(L['cpf']['a']), b(L['cpf']['d']), b(L['ele']['a']), plano(L['ele']['d']),
                   n(tot), n(alc['lgra']), n(alc['cpf']), n(alc['ele']), n(san[1]), b(san[2]), n(ise.DH_TOTAL), n(den['Sentencia']))),
        'quien': ('El Congreso de la Unión escribió las tres reglas: la falta grave en la Ley General de Responsabilidades Administrativas, el delito en el '
                  'Código Penal Federal y la regla electoral en la Constitución. Los órganos internos de control investigan la falta y el tribunal la '
                  'sanciona; la fiscalía y el juez deciden sobre el delito. La Secretaría Anticorrupción y Buen Gobierno publica el directorio de '
                  'proveedores sancionados. La Auditoría Superior de la Federación revisa el dinero y promueve responsabilidades. Los conteos son de Auditavisión.'),
        'falta': _falta([P_NEP, P_ASF]),
        'pendiente_id': P_NEP,
        'mapaTit': 'El parentesco ante la ley, regla por regla', 'mapaBtn': 'Ver las reglas',
        'rotulos': ('Qué dice la ley', 'Las tres reglas y lo que no se publica'),
        'cont': [
            {'ico': '🏢', 'tit': b(L['lgra']['n']), 'txt': b(L['lgra']['a']),
             'etq': '%s Alcanza a %s de los %s parentescos de la calculadora' % (b(L['lgra']['d']), n(alc['lgra']), n(tot)), 'est': 'oficial'},
            {'ico': '🧾', 'tit': b(L['cpf']['n']), 'txt': b(L['cpf']['a']),
             'etq': '%s Alcanza a %s de los %s parentescos, y además a terceros con vínculos afectivos o económicos: lo deciden la fiscalía y el juez'
                    % (b(L['cpf']['d']), n(alc['cpf']), n(tot)), 'est': 'oficial'},
            {'ico': '🗳️', 'tit': b(L['ele']['n']), 'txt': b(L['ele']['a']),
             'etq': '%s Alcanza a %s de los %s parentescos' % (b(L['ele']['d']), n(alc['ele']), n(tot)), 'est': 'oficial'},
            {'ico': '📋', 'tit': 'Proveedores y contratistas sancionados, el directorio integrado', 'txt': n(san[1]),
             'etq': '%s (%s). Son empresas, no servidores públicos: no dice nada del nepotismo' % (b(san[2]), b(san[3])), 'est': 'derivado'},
            {'ico': '⚖️', 'tit': 'Denuncias penales de la ASF que dicen «Sentencia»', 'txt': n(den['Sentencia']),
             'etq': 'de %s denuncias (%s). El informe no dice si la sentencia fue condenatoria ni la pena' % (n(ise.DH_TOTAL), b(ise.DOC['tx'])), 'est': 'oficial'},
            _pend_paso('Cuántas sanciones hay por nepotismo', P_NEP),
            _pend_paso('Cuántas observaciones de la ASF acaban en sanción', P_ASF, 'que'),
        ],
        'serieTit': 'A cuántos parentescos alcanza cada regla',
        'serieTxt': ('De los parentescos que lee la calculadora, los que alcanza cada una de las tres reglas. Es un conteo de Auditavisión sobre el texto '
                     'de cada ley: no dice cuántos casos hay ni cuántos se han sancionado.'),
        'serie': [{'k': b(L[k]['a']), 'v': alc[k], 'tx': '%s de %s parentescos' % (n(alc[k]), n(tot)), 'sub': b(L[k]['n']), 'url': L[k]['u'], 'est': 'derivado'}
                  for k in ('lgra', 'cpf', 'ele')],
        'rastroTit': 'En qué van las denuncias penales de la ASF',
        'rastroEst': 'oficial',
        'rastro': [{'k': b(t), 'v': v, 'tx': '%s denuncias' % n(v), 'sub': b(ise.DOC['tx']), 'url': ise.DOC['url'], 'est': 'oficial'}
                   for t, v in sorted(ise.DENUNCIAS, key=lambda x: (-x[1], x[0]))],
        'fuentes': _fu([(L[k]['a'], L[k]['u']) for k in ('lgra', 'cpf', 'ele')] + [(san[4], san[5]), (ise.DOC['tx'], ise.DOC['url']), _pend_fu(P_NEP), _pend_fu(P_ASF)]),
        'acciones': [
            {'txt': 'Abrir la calculadora de parentesco: qué grado es y qué ley lo alcanza', 'href': ne.ARCHIVO},
            {'txt': 'Revisar a una empresa en el directorio de sancionados, en el Modo Inspector', 'href': sp.portal_liga('herramienta-inspector-padron.html')},
            {'txt': 'Leer en qué van las observaciones y las denuncias de la ASF', 'href': ise.ARCHIVO},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (ne.ARCHIVO, 'Explora las reglas', 'Nepotismo y parentesco: la calculadora, el árbol de grados, las tres leyes y el método para revisar un cargo', 'Abrir la herramienta',
                  ise.ARCHIVO, 'El informe semestral de la ASF: en qué van sus observaciones, sus procedimientos y sus denuncias', 'Leer el informe'),
    }


# ---------------------------------------------------------------- Empleo formal: lo que cuesta una plaza, lo que llega al bolsillo y los puestos del IMSS (Ronda 99L)
def _empleo():
    import inspect
    import cc_laboral as cl
    import cc_patronal as cp
    import cc_ticket
    import empleo_formal as ef
    import fiscal_temas as ft
    import notas_diciembre as nd
    import pendientes
    d = pendientes.db()
    C = d['calculadora_civica']
    ip, sm = C['imss_patronal'], C['parametros']['salario_minimo']
    E = {k: b(v) for k, v in ef.cifras().items()}
    nd._doc('bol', nd.CITA_2027)                 # el salario mínimo anunciado sigue en el boletín de la CONASAMI, palabra por palabra
    if sm['general'] != nd._sm_2026():
        raise SystemExit('auditorias_base.py: el salario mínimo de la Calculadora ya no es el de la base fiscal: vuelve a leer esta entrada')
    m = re.search(r'no se retiene ISR \((art\. [^)]+)\)', inspect.getsource(cc_ticket))
    if not m:
        raise SystemExit('auditorias_base.py: la Calculadora Cívica ya no dice por qué un salario mínimo no lleva retención: vuelve a leer esta entrada')
    art_isr, art36 = b(m.group(1)), b(ip['art36'])
    D = cp.datos(d)
    sal = round(D['sm']['general'] * D['baseDias'], 2)
    # La plaza de un salario mínimo, sin impuesto sobre nóminas (cada estado fija el suyo y aquí no está cotejado) y en la clase de menor riesgo.
    r = cp.calcula(D, {'salM': sal, 'zona': 'gen', 'n': 1, 'anios': 1, 'rt': D['patron']['rt'][0]['pct'], 'isn': 0, 'escalon': False})
    if not r['esSm'] or r['isrM'] or r['imssOTrab'] or r['isnM'] or r['netoM'] != r['salM']:
        raise SystemExit('auditorias_base.py: la plaza de un salario mínimo ya no sale como la describe esta entrada: vuelve a leerla')
    p2 = lambda v: b('$' + format(v, ',.2f'))
    g = lambda v: b('%g' % v)
    cuotas = round(r['imssP'] + r['imssOPatron'], 2)
    de_cien = lambda v: b(format(v / r['costoM'] * 100, '.1f'))
    P_SM, P_ISN, P_PROY = 'fiscal-salario-minimo-2027', cp.ISN_PEND, ef.PROY_PEND
    proy, proy_a = b(ef.PROY_COLUMNA), b(ef.PROY_ANIO)
    preg = _banco(cp.PREGUNTA)
    f_sm = ft.fu('salario-minimo-general-2026')[0]['fu']
    n014, n583, nieps = b(ef.N_014), b(ef.N_583), b(ef.N_IEPS)
    gas = b(ef.E_CERO.rsplit(' ', 1)[0]).lower()   # el combustible, como lo nombra el Acuerdo
    lss = b(ip['fuente'])
    supone = ('Supuestos: mes de %s días, primer año de antigüedad, prestaciones mínimas de la Ley Federal del Trabajo, la prima media de riesgos de trabajo '
              'de la clase %s y sin impuesto sobre nóminas' % (n(D['baseDias']), b(D['patron']['rt'][0]['id'])))

    def parte(k, v, sub):
        return {'k': k, 'v': v, 'tx': p2(v), 'sub': '%s. Son $%s de cada cien pesos del costo' % (sub, de_cien(v)), 'url': ip['url'], 'est': 'derivado'}

    return {
        'que': ('Tres cuentas que suelen contarse como una sola. La primera, lo que cuesta una plaza: contratar a una persona con el salario mínimo general, '
                'que es de %s al mes, le cuesta a la empresa %s al mes, %s %% más que el salario, antes del impuesto sobre nóminas de su estado. La diferencia no '
                'es un impuesto: son las cuotas al Seguro Social (%s), la aportación al INFONAVIT (%s) y la provisión del aguinaldo y de la prima vacacional (%s). '
                'Es una cuenta nuestra con las cuotas de la ley, no la liquidación de ninguna empresa. La segunda, el bolsillo: esa persona recibe íntegros sus %s, '
                'porque con un salario mínimo no se retiene ISR (%s) y la cuota obrera la paga el patrón. %s Lo que sí paga son impuestos al consumo: por ejemplo, '
                'el IEPS de la %s, la que se vende como Magna, que el Diario Oficial fijó en %s pesos por litro para la semana del %s, '
                'sin estímulo. La tercera, los puestos: el IMSS reportó %s puestos de trabajo afiliados al %s, %s más que al cierre del año anterior; %s %% son '
                'permanentes. Un puesto de trabajo no es lo mismo que una afiliación, y el propio Instituto advierte que «%s». Para el año que viene, la CONASAMI '
                'anunció un salario mínimo de %s diarios: mientras su resolución no esté en el Diario Oficial va como anuncio, y aquí no mueve ninguna cuenta de hoy. '
                'Y la proyección de «%s» a %s que circula sobre el empleo formal es de una columna de opinión: no es un dato del IMSS ni de ninguna autoridad. '
                'Nada de esto es asesoría.'
                % (p2(sal), p2(r['costoM']), g(r['sobrecostoPct']), p2(cuotas), p2(r['infonavit']), p2(r['prestaM']), p2(r['netoM']), art_isr, art36,
                   gas, E['ieps'], E['ieps_semana'], E['puestos'], E['corte'], E['anio'], E['perm'], b(ef.C_PAT_NO), p2(nd.SM_2027), proy, proy_a)),
        'quien': ('El Congreso fija en la Ley del Seguro Social las cuotas que pagan el patrón y quien trabaja, y en la Ley Federal del Trabajo, las prestaciones '
                  'mínimas. La CONASAMI fija el salario mínimo. El IMSS cobra las cuotas y publica cada mes cuántos puestos de trabajo tiene afiliados. Hacienda '
                  'publica cada semana, en el Diario Oficial, la cuota del IEPS de los combustibles y su estímulo. Cada congreso local fija el impuesto sobre '
                  'nóminas de su estado. Las cuentas de esta página son de Auditavisión, con esos documentos.'),
        'falta': _falta([P_ISN, P_SM, P_PROY]),
        'pendiente_id': P_ISN,
        'mapaTit': 'La plaza, el bolsillo y los puestos', 'mapaBtn': 'Ver las cifras',
        'rotulos': ('Qué consta en los documentos', 'Lo que cuesta, lo que llega y lo que reporta el IMSS'),
        'cont': [
            {'ico': '🏢', 'tit': 'Costo mensual de una plaza con salario mínimo', 'txt': p2(r['costoM']),
             'etq': '%s %% más que el salario de %s. Operación: salario, cuotas al Seguro Social, INFONAVIT y provisión de aguinaldo y prima vacacional. %s'
                    % (g(r['sobrecostoPct']), p2(sal), supone), 'est': 'derivado'},
            {'ico': '🙋', 'tit': 'Lo que recibe esa persona', 'txt': p2(r['netoM']),
             'etq': 'Íntegro: con un salario mínimo no se retiene ISR (%s) y la cuota obrera la paga el patrón. El salario mínimo general es de %s diarios (%s)'
                    % (art_isr, p2(sm['general']), b(f_sm['tx'])), 'est': 'oficial'},
            {'ico': '🏥', 'tit': 'Cuotas al Seguro Social por esa plaza', 'txt': p2(cuotas),
             'etq': 'al mes. Operación: %s de cuotas patronales más %s de cuota obrera que, en un salario mínimo, también paga el patrón. %s'
                    % (p2(r['imssP']), p2(r['imssOPatron']), lss), 'est': 'derivado'},
            {'ico': '👷', 'tit': 'Puestos de trabajo afiliados al IMSS', 'txt': E['puestos'],
             'etq': 'al %s; %s %% permanentes y %s %% eventuales (%s)' % (E['corte'], E['perm'], E['even'], n583), 'est': 'oficial'},
            {'ico': '📈', 'tit': 'Puestos creados en lo que va del año', 'txt': E['anio'],
             'etq': 'Cuadra con los dos boletines: %s al %s más %s da %s. En doce meses, el aumento fue de %s puestos (%s %%)'
                    % (E['puestos0'], E['corte0'], E['anio'], E['puestos'], E['doce'], E['tasa']), 'est': 'oficial'},
            {'ico': '💵', 'tit': 'Salario base de cotización promedio', 'txt': '$%s diarios' % E['sbc'],
             'etq': 'de los puestos de trabajo afiliados al IMSS, al %s (%s). Es un promedio: no dice cuánto gana la mayoría' % (E['corte'], n583), 'est': 'oficial'},
            {'ico': '🏭', 'tit': 'Registros patronales', 'txt': E['patrones'],
             'etq': '%s %% menos que un año antes. El IMSS advierte que «%s» y que «%s»' % (E['pat_anual'], b(ef.C_PAT_NO), b(ef.C_PAT_NO2)), 'est': 'oficial'},
            {'ico': '⛽', 'tit': 'IEPS por litro de %s' % gas, 'txt': '$%s' % E['ieps'],
             'etq': 'La cuota de la semana del %s, sin estímulo (%s). Hacienda puede bajarla cada semana con un estímulo; va dentro del precio que pagas'
                    % (E['ieps_semana'], nieps), 'est': 'oficial'},
            {'ico': '📣', 'tit': 'Salario mínimo anunciado para el año que viene', 'txt': p2(nd.SM_2027),
             'etq': 'diarios, %s %% más. Lo anunció la CONASAMI en su boletín; mientras su resolución no esté en el Diario Oficial, va como anuncio y no mueve las cuentas de hoy'
                    % g(nd.SM_ALZA), 'est': 'pendiente', 'pend': P_SM},
            {'ico': '⏳', 'tit': 'El impuesto sobre nóminas de cada estado', 'txt': 'Pendiente',
             'etq': '%s. %s' % (b(_pend(P_ISN)['que']), b(_pend(P_ISN)['responsable'])), 'est': 'pendiente', 'pend': P_ISN},
            {'ico': '⏳', 'tit': 'La proyección de «%s» a %s' % (proy, proy_a), 'txt': 'Sin documento oficial',
             'etq': 'Es lo que circuló, no un dato de la plataforma. %s' % b(_pend(P_PROY)['responsable']), 'est': 'pendiente', 'pend': P_PROY},
        ],
        'serieTit': 'De qué está hecho el costo de una plaza con salario mínimo',
        'serieTxt': ('Lo que la empresa desembolsa cada mes por una persona que gana el salario mínimo general, pieza por pieza. El salario llega íntegro a la '
                     'persona; las cuotas y el INFONAVIT financian su atención médica, su pensión y su vivienda; el aguinaldo y la prima vacacional se le pagan '
                     'después. %s. Con otro salario, otra clase de riesgo o el impuesto de tu estado, la cuenta cambia: hazla en la calculadora.' % supone),
        'serie': [parte('Salario mensual', r['salM'], 'Lo que recibe la persona, íntegro'),
                  parte('Cuotas patronales al Seguro Social', r['imssP'], 'Enfermedades y maternidad, invalidez y vida, retiro, cesantía y vejez, guarderías y riesgos de trabajo'),
                  parte('Cuota obrera que paga el patrón', r['imssOPatron'], 'Solo en un salario mínimo'),
                  parte('Aportación al INFONAVIT', r['infonavit'], 'Va a la subcuenta de vivienda de la persona'),
                  parte('Aguinaldo y prima vacacional', r['prestaM'], 'La provisión mensual de las dos prestaciones mínimas')],
        'rastroTit': 'Los puestos de trabajo afiliados al IMSS, en sus dos cortes',
        'rastroEst': 'oficial',
        'rastro': [{'k': 'Al %s' % E['corte0'], 'v': int(E['puestos0'].replace(',', '')), 'tx': E['puestos0'], 'sub': n014, 'url': ef.IMSS_014, 'est': 'oficial'},
                   {'k': 'Al %s' % E['corte'], 'v': int(E['puestos'].replace(',', '')), 'tx': E['puestos'],
                    'sub': '%s. De ellos, %s son personas de plataformas digitales que superaron el umbral de ingreso' % (n583, E['plataformas']),
                    'url': ef.IMSS_583, 'est': 'oficial'}],
        'fuentes': _fu([(n583, ef.IMSS_583), (n014, ef.IMSS_014), (ip['fuente'], ip['url']), (cl.LFT['tx'], cl.LFT['url']),
                        (f_sm['tx'], f_sm['url']), ('CONASAMI, boletín del salario mínimo del año que viene', nd.CONASAMI_BOL), (ef.N_IEPS, ef.DOF_IEPS),
                        ('Pendiente: %s (%s)' % (b(_pend(P_ISN)['que']), b(_pend(P_ISN)['enlace_txt'])), _pend(P_ISN)['enlace'])]),
        'acciones': [
            {'txt': 'Calcular lo que cuesta una plaza con tu salario, tu clase de riesgo y el impuesto de tu estado', 'href': cp.ARCHIVO},
            {'txt': 'Hacer la cuenta de tu sueldo: lo que te retienen y lo que pone tu patrón', 'href': 'herramienta-calculadora.html#sueldo'},
            {'txt': 'Calcular un finiquito o una liquidación, con la Ley Federal del Trabajo', 'href': 'herramienta-calculadora-laboral.html'},
            {'txt': 'Preguntarle al Auditor: %s' % preg, 'href': _chat(preg)},
        ],
        '_ruta': (cp.ARCHIVO, 'Haz tu cuenta', 'La calculadora de costo patronal: lo que desembolsa la empresa y lo que recibe la persona, con tu salario', 'Abrir la calculadora',
                  'herramienta-calculadora.html#sueldo', 'La Estación Ciudadana: tu estado de cuenta cívico, con la retención, las cuotas y lo que pone tu patrón', 'Abrir la Estación'),
    }


_ARMA = {'antilavado-inmobiliario': _antilavado, 'fraude-mexico': _fraude, 'contratos-69b': _contratos,
         'reforma-fiscal-2027': _reforma, 'publicidad-oficial': _publicidad, 'crisis-ambiental': _ambiental,
         'imss-bienestar-proveedores': _imss_bienestar, 'salario-recaudacion': _salario, 'imss-viabilidad-2035': _imss_viabilidad,
         'riesgo-penal-compliance': _riesgo_penal, 'congreso-remuneraciones': _congreso, 'poder-judicial-cuentas': _judicial,
         'semaforo-deuda-estados': _semaforo, 'impuesto-predial-mexico': _predial, 'obras-alerta-ambiental': _obras,
         'elecciones-2027-dinero': _elecciones, 'programas-sociales-2027': _programas, 'nomina-aguinaldo-isr': _nomina, 'agua-sequia-estados': _agua, 'pemex-cfe-erario': _pemex_cfe, 'multas-recargos-fiscales-2027': _multas,
         # Ronda 99G: la Oleada 3.
         'fraudes-financieros-condusef': _fraudes_fin, 'seguridad-guardia-nacional': _seguridad, 'universidades-becas-asf': _universidades,
         'compras-municipales-ramo33': _compras_mun, 'aire-emisiones-transicion': _aire, 'nepotismo-conflictos-interes': _nepotismo,
         # Ronda 99L: el empleo formal.
         'empleo-formal-costo-patronal': _empleo}


def entrada(id_):
    if id_ not in _M:
        _M[id_] = _ARMA[id_]()
    return _M[id_]


def datos(id_):
    """La lectura breve, en el molde de auditorias._datos()."""
    import html
    x = entrada(id_)
    return {'que': x['que'], 'quien': x['quien'], 'falta': x['falta'], 'rotulos': x['rotulos'],
            'cuanto': [(p['txt'], p['tit'] + ': ' + p['etq'], p['est'], p.get('pend')) for p in x['cont']],
            'docs': ['<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>' % (html.escape(f['url'], quote=True), html.escape(f['doc'])) for f in x['fuentes']]}


def ruta(id_):
    """Los pasos 2 y 3 del recorrido: (liga, título, detalle, botón) × 2. Van a la herramienta donde se revisa el caso."""
    r = entrada(id_)['_ruta']
    return r[:4], (r[4], 'Revisa la evidencia', r[5], r[6])


def para_pagina(id_):
    """El JSON que la página lleva en #auBase para auditoria-imagen.js; sin las claves internas."""
    x = {k: v for k, v in entrada(id_).items() if not k.startswith('_')}
    return json.dumps(x, ensure_ascii=False, sort_keys=True).replace('<', '\\u003c')


def _textos(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ('url', 'href', 'v', 'f', 'pend', 'pendiente_id'):
                for t in _textos(v):
                    yield t
    elif isinstance(x, (list, tuple)):
        for v in x:
            for t in _textos(v):
                yield t
    elif isinstance(x, str):
        yield x


def prueba():
    mal = []
    for i in IDS:
        x = entrada(i)
        for t in _textos(x):
            fuera = _tok(t) - _OK - FIJOS
            if fuera:
                mal.append('%s: número de fuera de la base (%s) en «%s»' % (i, ', '.join(sorted(fuera)), t[:90]))
        if not any(p['est'] == 'pendiente' and p.get('pend') for p in x['cont']):
            mal.append('%s: la entrada no enseña un pendiente con su ficha' % i)
        for p in x['cont']:
            if not p.get('est') or not p.get('txt'):
                mal.append('%s: el paso «%s» no trae su valor o su estado' % (i, p.get('tit')))
        for a in x['acciones']:
            if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), a['href'].split('?')[0].split('#')[0])):
                mal.append('%s: la liga %s no existe' % (i, a['href']))
        if json.dumps(_ARMA[i](), ensure_ascii=False, sort_keys=True) != json.dumps(x, ensure_ascii=False, sort_keys=True):
            mal.append('%s: la entrada no sale igual dos veces seguidas' % i)
    if mal:
        print('auditorias_base.py: %d fallas' % len(mal))
        for m in mal:
            print('  ✗ ' + m)
        return 1
    print('auditorias_base.py: %d investigaciones armadas con la base; ningún número de fuera, cada una con su pendiente y sus ligas' % len(IDS))
    return 0


def a_portada():
    """Agrega a la portada (index.html, CRLF) la diapositiva y el punto de cada investigación de IDS que aún no esté.
    Se corre una vez, a mano; se puede repetir. El título, la imagen y la pregunta salen de auditorias.AUDITORIAS."""
    import auditorias
    from urllib.parse import quote
    ruta_idx = os.path.join(auditorias.RAIZ, 'index.html')
    raw = open(ruta_idx, 'rb').read().decode('utf-8')
    nl = '\r\n'
    for a in auditorias.AUDITORIAS:
        id_, img, nota_img, alt, badge, tit, preg = a
        href = auditorias.archivo(id_)
        if id_ not in IDS or 'data-caso="%s"' % href in raw:
            continue
        num = len(re.findall(r'<a class="showcase-slide" ', raw))
        slide = nl.join([
            '',
            '          <!-- Slide %d: %s -->' % (num + 1, href),
            '          <a class="showcase-slide" href="%s?p=%s&modo=%s" data-caso="%s">' % (auditorias.CHAT, quote(preg), auditorias.MODO_PORTADA, href),
            '            <img src="%s" alt="%s" loading="lazy">' % (img, alt),
            '            <span class="showcase-ia">%s</span>' % nota_img,
            '            <div class="showcase-slide-gradient"></div>',
            '            <div class="showcase-slide-content">',
            '              <span class="showcase-slide-badge">%s</span>' % badge,
            '              <h3 class="showcase-slide-q">%s</h3>' % preg,
            '              <div class="showcase-click-cue">',
            '                <span>📰 Pregúntale al Periodista</span> ➔',
            '              </div>',
            '            </div>',
            '          </a>',
        ])
        fin = nl + '        </div>' + nl + nl + '        <!-- Flechas de navegación del carrusel -->'
        dot = re.findall(r'        <button type="button" class="showcase-dot" onclick="window\.AuditEngine\.showcaseGoTo\(%d\)"[^\r\n]*' % (num - 1), raw)
        if raw.count(fin) != 1 or len(dot) != 1:
            raise SystemExit('auditorias_base.py: no encuentro el final del carrusel o su último punto')
        raw = raw.replace(fin, slide + fin, 1)
        raw = raw.replace(dot[0], dot[0] + nl + '        <button type="button" class="showcase-dot" onclick="window.AuditEngine.showcaseGoTo(%d)" '
                          'aria-label="Ir a %s"></button>' % (num, tit), 1)
        print('index.html: diapositiva %d agregada (%s)' % (num + 1, id_))
    open(ruta_idx, 'wb').write(raw.encode('utf-8'))
    bb = raw.encode('utf-8')
    print('index.html: CR sueltos: %d' % (bb.count(b'\r') - bb.count(b'\r\n')))


if __name__ == '__main__':
    if '--portada' in sys.argv:
        a_portada()
    else:
        sys.exit(prueba() if '--prueba' in sys.argv else 0)
