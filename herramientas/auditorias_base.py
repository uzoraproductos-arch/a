#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 62B (03-12-2026): las Auditorías en imágenes que se arman con la base ya verificada.

Tres investigaciones no tienen bloque propio en window.AUDIT_DB: su lectura breve, sus cuentas y su expediente salen, cada
vez que se genera el sitio, de los módulos que ya cotejan esas cifras:

  antilavado-inmobiliario   antilavado.py  (docs/pld-2027/ y la UMA de docs/fiscal-2027/)
  fraude-mexico             fraude.py      (ENVIPE, SESNSP, el art. 386 del CPF anclado y las rutas de denuncia)
  contratos-69b             cruce_contratos.py y monetizacion.contadores() (catálogo de contratos y lista 69-B del SAT)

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

IDS = ('antilavado-inmobiliario', 'fraude-mexico', 'contratos-69b')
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


_ARMA = {'antilavado-inmobiliario': _antilavado, 'fraude-mexico': _fraude, 'contratos-69b': _contratos}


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
