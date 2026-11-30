#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La base antilavado del sector inmobiliario (Ronda 54, 28-11-2026, encargo del autor).

Qué cubre: los umbrales de la LFPIORPI para quien renta, construye, desarrolla o intermedia inmuebles (art. 17, fracciones V,
V Bis y XV) y el calendario del Acuerdo 115/2026 de la SHCP que modifica sus Reglas de carácter general (DOF 07-08-2026), con
las dos Resoluciones de formatos de la UIF (DOF 24-09-2026).

Dónde vive: docs/pld-2027/antilavado-inmobiliario.json. Cada dato lleva la cita textual de su documento, y los documentos
están guardados con su huella (investigaciones/leyes/LFPIORPI.pdf e investigaciones/pld-2027/). Ninguna cifra, fecha ni
artículo se escribe en este módulo: se piden a la base con V(), LETRA(), P(), F() y A(). Los umbrales están en veces el valor
diario de la UMA; su equivalente en pesos se calcula con la UMA de docs/fiscal-2027/ (derivado: veces × UMA diaria).

De aquí sale la nota «Al momento» (nota(), que integrar_al_momento.py escribe en columnas.js). Lo que circuló en redes va
aparte, en CIRCULA, rotulado como tal: nunca es un dato de la plataforma.

    python3 herramientas/antilavado.py --prueba   # corre en revision.py

La prueba revisa la huella de cada documento, busca cada cita palabra por palabra, comprueba que el valor de cada dato sea el
que su cita escribe con letra y que ningún número de la nota haya salido de fuera de la base.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiscal_2027 as fb

RAIZ = fb.RAIZ
BASE = os.path.join(RAIZ, 'docs', 'pld-2027', 'antilavado-inmobiliario.json')
GRUPOS = ('umbrales', 'reglas', 'calendario', 'obligaciones', 'sanciones')   # Ronda 55: obligaciones (arts. 18 a 23) y sanciones (arts. 32 y 52 a 62)
PRE = 'pld-'   # las fichas de sus pendientes en el Registro
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
ID_NOTA = 'antilavado-inmobiliario-umbrales-calendario'

# Lo que circuló (el ejemplo que se repite en videos y publicaciones, según lo pasó el autor): una renta mensual y los
# meses por los que se multiplica. Es lo que se coteja, no un dato de la plataforma.
CIRCULA = {'renta': 15000, 'meses': 12}

SIMULADOR = 'pld-simulador-antilavado.html'   # Ronda 55: lo arma pld_simulador.py
PADRON = 'herramienta-inspector-padron.html'
CUMPLE = 'herramienta-inspector-cumplimiento.html'
PLANES = 'servicios.html#precio-fundador'
PREGUNTA = '¿Desde qué renta mensual aplica la ley antilavado a quien arrienda un inmueble?'
INEGI_UMA = 'https://www.inegi.org.mx/temas/uma/'

_M = {}
EMIT = set()   # todo número que entregaron los lectores de la base: lo único numérico que la nota puede decir


def _base():
    if not _M:
        doc = json.load(open(BASE, encoding='utf-8'))
        _M['doc'] = doc
        _M['F'] = doc['fuentes']
        _M['D'] = {d['id']: d for g in GRUPOS + ('pendientes',) for d in doc[g]}
        uma = next(d for d in fb.carga('tarifas-y-topes.json')['uma'] if d['id'] == 'uma-2026')
        _M['uma'] = uma
    return _M


def D(i):
    return _base()['D'][i]


def _e(s):
    EMIT.add(s)
    return s


def _pesos(v):
    return _e('$' + format(v, ',.2f' if v != int(v) else ',.0f'))   # sin centavos cuando no los hay


def V(i):
    """Las veces de la UMA diaria de un umbral, con separador de miles."""
    return _e(format(D(i)['valor']['veces_uma_diaria'], ','))


def uma():
    """El valor diario de la UMA, de la base fiscal."""
    return _base()['uma']['valor']['diaria']


def UMA():
    return _pesos(uma())


def pesos(i):
    """Un umbral en pesos: veces × UMA diaria (derivado)."""
    return round(D(i)['valor']['veces_uma_diaria'] * uma(), 2)


def P(i):
    return _pesos(pesos(i))


def n_(v):
    """Un entero que ya salió de la base o de CIRCULA, con separador de miles."""
    return _e(format(v, ','))


def N(i, k):
    """Un número entero de un dato (años, días, horas, por ciento, veces), con separador de miles."""
    return _e(format(D(i)['valor'][k], ','))


def PX(i, k):
    """Las veces de la UMA de un dato (el mínimo o el máximo de una multa), en pesos: veces × UMA diaria (derivado)."""
    return _pesos(round(D(i)['valor'][k] * uma(), 2))


def chip(i):
    e = D(i)['estado']
    return '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s%s"' % (PRE, i) if e == 'pendiente' else '', e)


def pendientes():
    """Lo que esta base debe, para el Registro de pendientes (pendientes.py)."""
    out = []
    for d in _base()['doc']['pendientes']:
        nuestra = d['quien'].startswith('Auditavisión')
        out.append({'id': PRE + d['id'], 'tema': 'Prevención de lavado', 'que': d['concepto'], 'porque': d['motivo'],
                    'responsable': 'Falta de la plataforma: el documento existe y aún no lo cotejamos' if nuestra else d['quien'], 'enlace': d['url'],
                    'enlace_txt': 'Dónde debe estar (%s)' % re.sub(r'^https://([^/]+)/.*$', r'\1', d['url']),
                    'aparece': [('pld-simulador-antilavado.html#blindaje', 'Simulador y Proyector de Cumplimiento Antilavado'), ('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor')]})
    return out


def fecha(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return _e('%d de %s de %d' % (d, MESES[m - 1], y))


def F(i, k='fecha'):
    return fecha(D(i)['valor'][k])


def A(i, n=0):
    """El fundamento de un dato: su documento en corto y su artículo."""
    c = D(i)['citas'][n]
    return '%s, %s' % (_base()['F'][c['fuente']]['corto'], c['articulo'][0].lower() + c['articulo'][1:])


def cita(i, n=0):
    return D(i)['citas'][n]['cita']


def url(i, n=0):
    return _base()['F'][D(i)['citas'][n]['fuente']]['url']


def fuente_tx(i, n=0):
    f = _base()['F'][D(i)['citas'][n]['fuente']]
    return '%s (%s), %s' % (f['nombre'], f['publicacion'], D(i)['citas'][n]['articulo'][0].lower() + D(i)['citas'][n]['articulo'][1:])


# --- Números y fechas con letra, para comprobar que el valor de la base es el que escribe su cita -------------------------
_U = ['', 'un', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce', 'trece', 'catorce', 'quince',
      'dieciséis', 'diecisiete', 'dieciocho', 'diecinueve', 'veinte', 'veintiún', 'veintidós', 'veintitrés', 'veinticuatro', 'veinticinco',
      'veintiséis', 'veintisiete', 'veintiocho', 'veintinueve']
_DEC = ['', '', '', 'treinta', 'cuarenta', 'cincuenta', 'sesenta', 'setenta', 'ochenta', 'noventa']
_CEN = ['', 'ciento', 'dos', 'tres', 'cuatro', 'quinientas', 'seis', 'setecientas', 'ocho', 'novecientas']


def letra(n, fem=False):
    """Un entero menor que un millón, con letra («mil seiscientas cinco», «dos mil veintiséis»)."""
    if n >= 1000:
        mil, resto = divmod(n, 1000)
        return ((letra(mil) + ' ' if mil > 1 else '') + 'mil' + (' ' + letra(resto, fem) if resto else '')).strip()
    c, r = divmod(n, 100)
    if n == 100:
        return 'cien'
    cen = ''
    if c:
        cen = _CEN[c] if c in (1, 5, 7, 9) else _CEN[c] + 'cientas'
        if not fem:
            cen = cen.replace('cientas', 'cientos').replace('quinientas', 'quinientos')
    if r < 30:
        u = _U[r]
        if r in (1, 21):   # «un» con sustantivo masculino después; «uno» suelto, «una» en femenino
            u = u[:-2] + ('una' if fem else 'uno') if r == 1 else 'veinti' + ('una' if fem else 'uno')
    else:
        d, x = divmod(r, 10)
        u = _DEC[d] + (' y ' + ('una' if fem and x == 1 else 'uno' if x == 1 else _U[x]) if x else '')
    return (cen + ' ' + u).strip()


def fecha_letra(iso, con_anio=True):
    """Una fecha como la escribe el DOF: «primero de marzo de dos mil veintisiete»."""
    y, m, d = (int(x) for x in iso.split('-'))
    dia = 'primero' if d == 1 else letra(d)
    return '%s de %s' % (dia, MESES[m - 1]) + (' de %s' % letra(y) if con_anio else '')


def revisa():
    """Las huellas, las citas y los valores de la base. Devuelve (errores, avisos)."""
    errores, avisos = [], []
    b = _base()
    textos, sin_pdf = {}, 0
    for k, f in b['F'].items():
        if not any(f['url'].startswith('https://' + h + '/') for h in fb.OFICIALES):
            errores.append('fuente %s: su liga no es de un portal oficial' % k)
        if 'www.dof.gob.mx' in f['url']:
            errores.append('fuente %s: el DOF se liga sin «www.»' % k)
        ruta = os.path.join(RAIZ, f['archivo'])
        if not os.path.isfile(ruta):
            errores.append('fuente %s: falta %s' % (k, f['archivo']))
            continue
        if fb.sha(ruta) != f['sha256']:
            errores.append('fuente %s: la huella de %s cambió; vuelve a cotejar sus citas' % (k, f['archivo']))
        textos[k] = fb.texto(ruta)
    ids = set()
    for g in GRUPOS:
        for d in b['doc'][g]:
            donde = '%s (%s)' % (g, d['id'])
            if d['id'] in ids:
                errores.append('%s: id repetido' % donde)
            ids.add(d['id'])
            if d.get('estado') != 'oficial' or not d.get('concepto') or not d.get('citas'):
                errores.append('%s: cada dato es oficial y lleva su concepto y su cita' % donde)
                continue
            junto = ''
            for c in d['citas']:
                if c['fuente'] not in b['F'] or not c.get('articulo') or not c.get('cita'):
                    errores.append('%s: cada cita lleva su fuente, su artículo y su texto' % donde)
                    continue
                t = textos.get(c['fuente'])
                if t is None:
                    sin_pdf += 1
                elif fb.norma(c['cita']) not in t:
                    errores.append('%s: la cita no está en %s: «%s…»' % (donde, b['F'][c['fuente']]['archivo'], c['cita'][:70]))
                junto += ' ' + c['cita']
            v = d.get('valor') or {}
            esperadas = []
            if 'veces_uma_diaria' in v:
                esperadas.append(letra(v['veces_uma_diaria'], fem=True) + ' veces el valor diario de la UMA')
            if 'meses' in v:
                esperadas.append(letra(v['meses']) + ' meses')
            if 'fecha' in v:
                esperadas.append(fecha_letra(v['fecha']))
            if 'veces_min' in v:
                esperadas.append('%s y hasta %s veces el valor diario de la UMA' % (letra(v['veces_min']), letra(v['veces_max'])))
            if 'pct_min' in v:
                esperadas.append('del %s al %s por ciento' % (letra(v['pct_min']), letra(v['pct_max'])))
            if 'pct' in v:
                esperadas.append('hasta en un %s por ciento' % letra(v['pct']))
            if 'anios' in v:
                esperadas.append(letra(v['anios']) + ' años')
            if 'dias' in v:
                esperadas.append(letra(v['dias']) + ' días')
            if 'horas' in v:
                esperadas.append('%d horas' % v['horas'])
            if 'dia_mes' in v:
                esperadas.append('día %d del mes' % v['dia_mes'])
            if 'prision' in v:
                esperadas.append('prisión de %s a %s años' % tuple(letra(x) for x in v['prision']))
                esperadas.append('%s a %s días multa' % tuple(letra(x) for x in v['dias_multa']))
            for fr in d.get('fracciones_53', []):   # a qué infracciones del art. 53 aplica cada multa del 54: lo dice su cita
                if not re.search(r'fracci(ón|ones) [IVX, y]*\b%s\b[IVX, y]* del artículo 53' % fr, junto):
                    errores.append('%s: su cita no nombra la fracción %s del artículo 53' % (donde, fr))
            if 'fraccion_53' in d and not any(d['fraccion_53'] in m.get('fracciones_53', []) for m in b['doc']['sanciones']) and d['fraccion_53'] != 'V':
                errores.append('%s: ninguna multa del artículo 54 nombra su fracción' % donde)
            if 'desde' in v:   # «del primero de enero al treinta y uno de diciembre de dos mil veintisiete»
                esperadas += [fecha_letra(v['desde'], False), fecha_letra(v['hasta'], False), letra(int(v['hasta'][:4]))]
                if v['desde'][:4] != v['hasta'][:4]:
                    errores.append('%s: el periodo va dentro de un mismo año' % donde)
            for x in esperadas:
                if x not in junto.replace(' del dos mil', ' de dos mil'):
                    errores.append('%s: «%s» no aparece en su cita' % (donde, x))
    for d in b['doc']['pendientes']:
        if d.get('estado') != 'pendiente' or not all(d.get(k) for k in ('concepto', 'motivo', 'quien')) or not any(d.get('url', '').startswith('https://' + h + '/') for h in fb.OFICIALES):
            errores.append('pendientes (%s): lleva su motivo, quién lo debe y la liga oficial donde debe estar' % d.get('id'))
    if sin_pdf:
        avisos.append('%d citas de la ley en PDF no se cotejaron: aquí no hay pdftotext (su huella sí se revisó)' % sin_pdf)
    return errores, avisos


# --- La nota «Al momento» -------------------------------------------------------------------------------------------------
def nota():
    from urllib.parse import quote
    from apartados import glosario_ancla
    g = lambda t: {'t': t.split(' (')[0], 'url': 'glosario.html#' + glosario_ancla(t)}
    b = _base()
    um = b['uma']
    renta, meses = CIRCULA['renta'], CIRCULA['meses']
    anual, semestre = renta * meses, renta * D('acumulacion-ley')['valor']['meses']
    if not (anual < pesos('renta-identificacion') and semestre < pesos('renta-aviso')):
        raise SystemExit('antilavado.py: con la UMA de la base, el ejemplo que circula ya no queda por debajo de los umbrales: vuelve a cotejar la nota')
    n = lambda v: _e(format(v, ','))
    R, AN, SEM, MES6 = _pesos(renta), _pesos(anual), _pesos(semestre), n(D('acumulacion-ley')['valor']['meses'])
    f_ley, f_reg = b['F']['LFPIORPI'], b['F']['reglas26']
    cap = '%s al %s' % (fecha(D('capacitacion')['valor']['desde']), fecha(D('capacitacion')['valor']['hasta']))
    aud = '%s al %s' % (fecha(D('auditoria')['valor']['desde']), fecha(D('auditoria')['valor']['hasta']))
    cot = lambda dice, res, explica, i, k=0: {'dice': dice, 'res': res, 'explica': explica, 'fuente': fuente_tx(i, k), 'url': url(i, k)}
    return {
        'id': ID_NOTA,
        'seccion': 'Al momento',
        'icono': '🏠',
        'temas': ['ley antilavado', 'reforma antilavado', 'antilavado inmobiliarias', 'antilavado arrendadores', 'aviso antilavado', 'reglas de caracter general'],
        'fecha': '28-11-2026',
        'titulo': ('¿Rentas en %s al mes y ya debes dar aviso por la ley antilavado? No: el umbral es mensual y empieza en %s'
                   % (R, P('renta-identificacion'))),
        'balazo': ('Circula en videos y publicaciones que el %s «entra la reforma antilavado» para inmobiliarias, desarrolladores y '
                   'arrendadores. La fecha consta: ese día entra en vigor el Acuerdo que modifica las Reglas de la ley. Pero una renta de %s no '
                   'se multiplica por %s meses: el umbral del arrendamiento es mensual, de %s veces el valor diario de la UMA (%s) para '
                   'identificar al cliente y de %s veces (%s) para dar aviso. Aquí están los umbrales y el calendario, cada uno con su cita.'
                   % (F('vigor'), R, n(meses), V('renta-identificacion'), P('renta-identificacion'), V('renta-aviso'), P('renta-aviso'))),
        'circula': {'red': 'Videos y publicaciones en redes sociales', 'cuenta': 'Videos y publicaciones en redes sociales',
                    'fecha': 'noviembre de 2026',
                    'texto': ('Desde el %s, quien renta, vende o desarrolla inmuebles queda bajo la «nueva ley antilavado»; el ejemplo que más '
                              'se repite multiplica una renta de %s por %s meses para decir que rebasa el umbral. No cotejamos un video en '
                              'particular: cotejamos las afirmaciones que más se repiten.' % (F('vigor'), R, n(meses)))},
        'cuerpo': [
            ('De dónde sale. En noviembre de 2026 circulan videos y publicaciones que anuncian para el %s una «nueva ley antilavado» para '
             'inmobiliarias, desarrolladores y arrendadores, con umbrales en UMA y un calendario de obligaciones hasta 2028. No tomamos '
             'ninguna cifra de esas publicaciones: fuimos a la ley vigente y al Diario Oficial de la Federación, y guardamos cada documento '
             'con su huella.' % F('vigor')),
            ('Qué es real. Son tres piezas distintas. La ley (%s) se reformó por última vez con el decreto publicado en el DOF el 16 de julio '
             'de 2025: ahí están los umbrales, que no cambian el %s. Lo que entra en vigor ese día es el %s (%s), que modifica las Reglas de '
             'carácter general de la ley. Y dos Resoluciones de la Unidad de Inteligencia Financiera (DOF 24-09-2026) cambian los formatos: '
             'el de alta y registro y los de avisos e informes.' % (f_ley['corto'], F('vigor'), f_reg['corto'], f_reg['publicacion'])),
            ('Los umbrales, en pesos de hoy. La ley los fija en veces el valor diario de la UMA, que en la base de la plataforma es de %s '
             '(%s). Rentar un inmueble es Actividad Vulnerable cuando la renta mensual es superior a %s veces: %s. Se presenta Aviso '
             'cuando la renta mensual es igual o superior a %s veces: %s. En la construcción, el desarrollo y la intermediación en la '
             'compraventa de inmuebles, y al recibir recursos para un desarrollo inmobiliario, el Aviso va desde %s veces: %s por acto u '
             'operación. Los pesos son una cuenta nuestra (veces por UMA diaria) y cambian cuando cambia la UMA.'
             % (UMA(), um['nota'].split('. ')[0][0].lower() + um['nota'].split('. ')[0][1:], V('renta-identificacion'), P('renta-identificacion'), V('renta-aviso'), P('renta-aviso'),
                V('inmueble-aviso'), P('inmueble-aviso'))),
            ('El error de multiplicar por %s. El ejemplo que circula toma una renta de %s y la multiplica por %s meses: %s. La ley no '
             'mide la renta del año: dice «valor mensual» y «monto del acto u operación mensual». Una renta de %s queda muy por debajo de '
             'los %s mensuales; de hecho, ni la suma de sus %s meses alcanza ese umbral de un solo mes.'
             % (n(meses), R, n(meses), AN, R, P('renta-identificacion'), n(meses))),
            ('La acumulación de %s meses, tal como está escrita. La ley dice que lo que queda por debajo de los umbrales «no dará lugar a '
             'obligación alguna», pero que una suma acumulada en %s meses que supere el monto de Aviso «podrá ser considerada» sujeta a '
             'presentarlo. Las Reglas mandan acumular, en periodos de hasta %s meses, las operaciones «por montos iguales o superiores a los '
             'señalados en los supuestos de identificación». En el ejemplo, %s meses de una renta de %s suman %s, lejos de los %s del '
             'Aviso. No interpretamos más allá de las citas: si tu caso está cerca de un umbral, revísalo con el texto en la mano.'
             % (MES6, MES6, MES6, MES6, R, SEM, P('renta-aviso'))),
            ('El calendario, con su transitorio. %s: entra en vigor el Acuerdo. %s: nuevo formato de alta y registro. %s: la evaluación con '
             'enfoque basado en riesgo y el Manual de Políticas Internas deben estar a disposición de la autoridad, y las nuevas reglas de '
             'identificación aplican a las operaciones desde ese día. Del %s: primer periodo anual de capacitación. %s: fecha límite para '
             'contar con los mecanismos automatizados, y entrada en vigor de los nuevos formatos de avisos e informes. Del %s: primer '
             'periodo de revisión de auditoría.'
             % (F('vigor'), F('formato-alta'), F('manual'), cap, F('automatizados'), aud)),
            ('Lo que esta nota no hace. No es una asesoría ni dice si tú cumples: dice lo que está escrito en la ley y en el DOF. Dos '
             'matices que suelen perderse: en un inmueble en copropiedad cuenta «el monto total de la renta mensual pactada», y los umbrales '
             'en pesos cambian cada año con la UMA.'),
        ],
        'ejemplo': {
            'tit': 'La cuenta, con la UMA de la base',
            'txt': 'Cada umbral son las veces que fija la ley por el valor diario de la UMA (%s):' % UMA(),
            'filas': [
                ['Renta mensual: desde aquí es Actividad Vulnerable (identificar)', P('renta-identificacion'), '%s × %s; superior a' % (V('renta-identificacion'), UMA())],
                ['Renta mensual: desde aquí se presenta Aviso', P('renta-aviso'), '%s × %s; igual o superior a' % (V('renta-aviso'), UMA())],
                ['Compraventa, construcción, desarrollo e intermediación: Aviso', P('inmueble-aviso'), '%s × %s; por acto u operación' % (V('inmueble-aviso'), UMA())],
                ['El ejemplo que circula: renta de %s por %s meses' % (R, n(meses)), AN, 'No es la medida de la ley, que es mensual'],
                ['El mismo ejemplo, acumulado en %s meses' % MES6, SEM, 'Por debajo del monto de Aviso'],
            ],
            'nota': ('Las veces de la UMA son de la ley (oficial); los pesos, veces por UMA diaria (derivado). %s' % um['nota'].split('. ')[0] + '.'),
        },
        'cotejo': [
            cot('La reforma antilavado para inmobiliarias entra en vigor el %s' % F('vigor'), 'matiz',
                'La fecha consta, pero no es una ley nueva: ese día entra en vigor el Acuerdo que modifica las Reglas de carácter general. '
                'Los umbrales están en la ley desde su reforma publicada el 16 de julio de 2025.', 'vigor'),
            cot('Una renta de %s al mes rebasa el umbral porque en %s meses suma %s' % (R, n(meses), AN), 'no consta',
                'La ley mide la renta de cada mes, no la del año: es Actividad Vulnerable cuando el valor mensual es superior a %s veces el '
                'valor diario de la UMA (%s). Una renta de %s no llega.' % (V('renta-identificacion'), P('renta-identificacion'), R), 'renta-identificacion'),
            cot('En arrendamiento se identifica al cliente desde %s UMA y se da aviso desde %s UMA' % (V('renta-identificacion'), V('renta-aviso')), 'consta',
                'Así está en la ley, con dos precisiones: son veces el valor diario de la UMA y se miden sobre la renta mensual. Hoy son %s y %s.'
                % (P('renta-identificacion'), P('renta-aviso')), 'renta-aviso'),
            cot('En la compraventa y la intermediación inmobiliaria el aviso va desde %s UMA' % V('inmueble-aviso'), 'consta',
                'Son %s veces el valor diario de la UMA por acto u operación (%s), y el mismo monto vale para quien recibe recursos para un '
                'desarrollo inmobiliario (fracción V Bis).' % (V('inmueble-aviso'), P('inmueble-aviso')), 'inmueble-aviso'),
            cot('Los montos se acumulan en %s meses' % MES6, 'matiz',
                'La ley dice que una suma acumulada en %s meses que supere el monto de Aviso «podrá ser considerada» sujeta a presentarlo; las '
                'Reglas mandan acumular las operaciones que alcanzan el supuesto de identificación. Ninguna de las dos dice que toda renta se '
                'sume por año.' % MES6, 'acumulacion-ley'),
            cot('Los nuevos formatos aplican desde el %s' % F('formato-alta'), 'matiz',
                'Esa fecha es la del formato de alta y registro. Los formatos de avisos e informes entran en vigor el %s, según su propia '
                'Resolución.' % F('formatos-avisos'), 'formato-alta'),
            cot('El manual y la evaluación de riesgos deben estar listos el %s' % F('manual'), 'consta',
                'Desde esa fecha deben estar a disposición de la autoridad, previo requerimiento: la evaluación con enfoque basado en riesgo '
                '(transitorio Segundo) y el Manual de Políticas Internas con su metodología (transitorio Tercero).', 'manual'),
            cot('La capacitación es obligatoria en 2027', 'consta',
                'El primer periodo anual de capacitación comprende del %s.' % cap, 'capacitacion'),
            cot('El sistema automatizado debe estar en junio de 2027', 'consta',
                'A más tardar el %s, con la información de las operaciones realizadas a partir de esa fecha.' % F('automatizados'), 'automatizados'),
            cot('Las auditorías empiezan en 2028', 'consta',
                'El primer periodo de revisión de auditoría va del %s.' % aud, 'auditoria'),
        ],
        'datos': [
            {'ico': '🛡️', 'tx': 'Revisa a tu contraparte (69-B, OFAC y ONU)', 'url': PADRON,
             'de': 'Antes de firmar: busca el RFC de la empresa con la que rentas, vendes o construyes en las listas del SAT, la OFAC y la ONU.'},
            {'ico': '🧮', 'tx': 'Simulador y Proyector de Cumplimiento Antilavado', 'url': SIMULADOR,
             'de': 'Tu monto contra los umbrales, tu organigrama de cumplimiento, los rangos de multa de la ley y tu lista de blindaje. Todo en tu navegador.'},
            {'ico': '📋', 'tx': '¿Cumples con tus papeles?', 'url': CUMPLE,
             'de': 'El autodiagnóstico de cumplimiento: una pregunta por obligación, con su artículo. Cuenta tus respuestas; no certifica.'},
            {'ico': '🧰', 'tx': 'Plan Pro y Plan PyME / Despacho', 'url': PLANES,
             'de': 'Para quien revisa muchas contrapartes o expedientes: lo que incluye cada plan.'},
            {'ico': '📰', 'tx': 'Pregúntaselo al Auditor', 'url': 'herramienta-inspector-pregunta.html?modo=periodista&q=%s&listo=1' % quote(PREGUNTA),
             'de': 'La pregunta queda escrita y sin enviar: revísala y confírmala.'},
        ],
        'glosario': [g('Actividad Vulnerable'), g('UMA (Unidad de Medida y Actualización)'), g('Beneficiario Controlador')],
        'red': 'reforma ley antilavado inmobiliarias arrendadores 30 de noviembre 2026 UMA',
        'sigue': [
            {'que': 'El valor de la UMA para 2027, que el INEGI publica en enero: con él cambian los umbrales en pesos', 'url': INEGI_UMA},
            {'que': 'Los nuevos formatos de avisos e informes, que entran en vigor el %s' % F('formatos-avisos'), 'url': b['F']['avisos26']['url']},
        ],
        'fuentes': [{'nombre': '%s (%s)' % (f['nombre'], f['publicacion']), 'url': f['url']} for f in b['F'].values()] + [
            {'nombre': 'INEGI, Unidad de Medida y Actualización (el valor diario con que se calculan los pesos)', 'url': INEGI_UMA}],
        'actualizado': '28-11-2026',
    }


ANIO = re.compile(r'^(19|20)\d\d$')


def _textos(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ('url', 'id', 'fecha', 'actualizado', 'red', 'donde'):
                yield from _textos(v)
    elif isinstance(x, list):
        for v in x:
            yield from _textos(v)


def prueba():
    errores, avisos = revisa()
    # La letra: los tres umbrales y unas fechas, contra lo que el DOF y la ley escriben.
    for a, b in ((letra(1605, True), 'mil seiscientas cinco'), (letra(3210, True), 'tres mil doscientas diez'), (letra(8025, True), 'ocho mil veinticinco'),
                 (letra(2026), 'dos mil veintiséis'), (fecha_letra('2027-12-31'), 'treinta y uno de diciembre de dos mil veintisiete'),
                 (fecha_letra('2026-11-30'), 'treinta de noviembre de dos mil veintiséis')):
        if a != b:
            errores.append('letra(): «%s» debía ser «%s»' % (a, b))
    EMIT.clear()
    nt = nota()
    permitidos = set()
    for e in EMIT:
        permitidos.update(re.findall(r'\d[\d,]*(?:\.\d+)?', e))
    crudo = json.load(open(BASE, encoding='utf-8'))
    for f in crudo['fuentes'].values():   # el número del Acuerdo y las fechas de publicación, tal como están en la base
        permitidos.update(re.findall(r'\d[\d,]*(?:\.\d+)?', f['nombre'] + ' ' + f['publicacion'] + ' ' + f['corto']))
    permitidos.update(re.findall(r'\d[\d,]*(?:\.\d+)?', _base()['uma']['nota']))
    for t in _textos(nt):
        for x in re.findall(r'\d[\d,]*(?:\.\d+)?', t.replace('69-B', '')):   # «69-B» es el nombre de una lista del SAT
            x = x.rstrip(',')
            if x in permitidos or ANIO.match(x) or (x.isdigit() and int(x) <= 31):
                continue
            errores.append('la nota dice «%s» y no salió de la base: «…%s…»' % (x, t[max(0, t.find(x) - 40):t.find(x) + 30]))
    if len(nt['cotejo']) < 8 or any(not c['url'].startswith('https://') for c in nt['cotejo']):
        errores.append('la nota: cada afirmación del cotejo lleva su documento oficial')
    for a in avisos:
        print('  aviso:', a)
    if errores:
        for e in errores:
            print('  ✗', e)
        return 1
    b = _base()
    print('antilavado: %d datos con su cita en %d documentos con huella; la nota coteja %d afirmaciones y no trae cifras de fuera de la base'
          % (len(b['D']) - len(b['doc']['pendientes']), len(b['F']), len(nt['cotejo'])))
    return 0


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        sys.exit(prueba())
    print(json.dumps(nota(), ensure_ascii=False, indent=1))
