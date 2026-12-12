#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 62B (03-12-2026): las Auditorías en imágenes que se arman con la base ya verificada.

Tres investigaciones no tienen bloque propio en window.AUDIT_DB: su lectura breve, sus cuentas y su expediente salen, cada
vez que se genera el sitio, de los módulos que ya cotejan esas cifras:

  antilavado-inmobiliario   antilavado.py  (docs/pld-2027/ y la UMA de docs/fiscal-2027/)
  fraude-mexico             fraude.py      (ENVIPE, SESNSP, el art. 386 del CPF anclado y las rutas de denuncia)
  contratos-69b             cruce_contratos.py y monetizacion.contadores() (catálogo de contratos y lista 69-B del SAT)
  imss-viabilidad-2035      notas_diciembre.imss_cifras() (Ronda 90: el Comunicado y el Informe del IMSS, con sus citas)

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
       'imss-bienestar-proveedores', 'salario-recaudacion', 'imss-viabilidad-2035')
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


_ARMA = {'antilavado-inmobiliario': _antilavado, 'fraude-mexico': _fraude, 'contratos-69b': _contratos,
         'reforma-fiscal-2027': _reforma, 'publicidad-oficial': _publicidad, 'crisis-ambiental': _ambiental,
         'imss-bienestar-proveedores': _imss_bienestar, 'salario-recaudacion': _salario, 'imss-viabilidad-2035': _imss_viabilidad}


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
