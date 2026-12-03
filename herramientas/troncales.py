# -*- coding: utf-8 -*-
"""Ronda 59 (02-12-2026): la «respuesta de despacho» de los temas troncales y el seguimiento contextual.

El molde es el del fraude (fraude.py, Ronda 57): una pregunta amplia de un tema central no se contesta con una ficha de
un renglón. Aquí viven las de la **deuda pública**, el **presupuesto y el Paquete Económico**, los **contratistas y la
lista 69-B**, la **salud** y la **educación** (`D.tro` del chat; `troResp()` de asistente-charla.js). Cada una abre con
sus cifras clave (las cuatro primeras de `ci` son los mosaicos), dice lo que no se mezcla, lo que la base no cubre con
su chip de pendiente, y cierra con lo que sigue.

**Ninguna cifra, año ni fecha se escribe en este módulo.** Cada número se pide por su clave:
- `N`: un renglón de la pestaña Números (asistente_numeros.datos());
- `K`: una cifra del catálogo (insp_nota.catalogo());
- `C`: un conteo de la base (monetizacion.contadores());
- `L`: la cuenta de la lista 69-B (fraude.lista_69b());
- `P`: un pendiente del Registro (pendientes.recolectar()).
`--prueba` (corre en revision.py) detiene la revisión si aparece un número que no salió de ahí, si la expresión de una
pregunta amplia atrapa una pregunta que tiene su propia ficha, si un mosaico no trae su chip o si un chip de «Sigue
preguntando» no está en el banco del Auditor.

`sigue()` es el seguimiento contextual (`D.sig`): por tema y por modo, las preguntas que llevan del dato general a la
acción concreta. Todas son preguntas del banco (preguntas_auditor.json): el chat ya las contesta.
"""

import html
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_chip = lambda e, p=None: '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s"' % p if p else '', 'auditada' if e == 'derivado' else e)


def _liga(url, tx):
    ext = url.startswith('http')
    return '<a href="%s"%s>%s%s</a>' % (html.escape(url), ' target="_blank" rel="noopener noreferrer"' if ext else '', tx, ' ↗' if ext else '')


def _m(v):
    """Millones de pesos, dichos como los dice el chat."""
    v = abs(v)
    return '$%s billones' % format(v / 1e6, '.2f') if v >= 1e6 else '$%s millones' % format(v, ',.1f')


class Base(object):
    """Lo único de donde sale un número: cada cifra con su valor ya escrito, su estado, su año y su fuente."""

    def __init__(self, d, num=None):
        import asistente_numeros
        import fraude
        import insp_nota
        import monetizacion
        import pendientes
        num = num or asistente_numeros.datos(d)
        self.n = {f['id']: f for f in num['filas']}
        self.k = {c['id']: c for c in insp_nota.catalogo(d)}
        self.c = {c[0]: c for c in monetizacion.contadores()}
        self.l = fraude.lista_69b()
        self.p = {p['id']: p for p in pendientes.recolectar()}
        self.limpio = pendientes.limpio
        self.usadas = []

    def _da(self, x):
        self.usadas.append(x)
        return x

    def N(self, i):
        f = self.n[i]
        return self._da({'v': _m(f['v']), 'x': f['v'], 'e': f['e'], 'y': str(f.get('y') or ''), 'n': f['n'], 'fu': dict(f['fu'])})

    def K(self, i):
        c = self.k[i]
        return self._da({'v': _m(c['v']), 'x': c['v'], 'e': c.get('e', 'oficial'), 'y': str(c.get('a') or ''), 'n': c['n'], 'fu': {'tx': c.get('f', ''), 'url': c.get('u', '')}})

    def C(self, i):
        c = self.c[i]
        return self._da({'v': format(c[1], ','), 'x': c[1], 'e': 'derivado', 'y': '', 'n': c[2], 'op': 'Conteo: ' + c[3], 'fu': {'tx': c[4], 'url': c[5]}})

    def L(self, i):
        s = self.l
        return self._da({'v': format(s[i], ','), 'x': s[i], 'e': 'derivado', 'y': '', 'n': 'lista 69-B',
                         'op': 'Conteo de los renglones del listado del SAT, por situación',
                         'fu': {'tx': 'SAT, Listado completo de contribuyentes del artículo 69-B del CFF, corte «%s»' % s['meta'].get('corte', ''), 'url': s['meta']['url']}})

    def P(self, i):
        p = self.p[i]
        return {'id': i, 'que': self.limpio(p['que']), 'quien': p['responsable'], 'url': p['enlace'], 'tx': p['enlace_txt']}


# --- la pregunta amplia de cada tema, en plano (sin acentos ni signos) y sin lookbehind: vale igual en Python y en el navegador ---
_G = (r'(que (me )?(puedes|podrias|pueden) (decir|contar)|hablame|cuentame|platicame|explicame|que (sabes|saben|tienes|tienen|hay)|'
      r'como (esta|estan|va|van|anda|andan)|panorama|resumen|cifras|datos|numeros|estadisticas?|situacion|informacion|todo)')
_PAIS = r'( (de|en|del) (mexico|el pais|pais|gobierno( federal)?))?'
_ANIO = r'( (de|del|para|en)? ?(este ano|202[67]))?'
_GASTA = r'(se )?(gasta|gastan|gastamos|destina|destinan|invierte|invierten|va|dan|le dan)'

RX = {
    'deuda': (r'^(la )?deuda( publica| nacional| federal)?%(p)s$'
              r'|%(g)s\b.*\b(la )?deuda( publica| nacional| federal)?%(p)s$'
              r'|^(de )?cuanto (debe|debemos|deben) (mexico|el pais|el gobierno( federal)?|los mexicanos)$'
              r'|^(de )?(cuanto|cuanta) es la deuda( publica| nacional| federal)?%(p)s$') % {'g': _G, 'p': _PAIS},
    'presupuesto': (r'^(el )?(presupuesto|pef|paquete economico|gasto publico)( federal| publico| nacional| de egresos( de la federacion)?)?%(p)s%(a)s$'
                    r'|%(g)s\b.*\b(presupuesto|paquete economico|gasto publico)( federal| publico| de egresos( de la federacion)?)?%(p)s%(a)s$'
                    r'|^(de )?cuanto es el presupuesto( federal| publico| de egresos( de la federacion)?)?%(p)s%(a)s$') % {'g': _G, 'p': _PAIS, 'a': _ANIO},
    'contratistas': (r'^(los |las )?(contratistas|proveedores del gobierno|contratos publicos|contrataciones publicas|compras publicas|compras del gobierno)( del gobierno( federal)?| del estado)?( (de|en) (mexico|el pais))?$'
                     r'|%(g)s\b.*\b(contratistas|proveedores del gobierno|contratos publicos|contrataciones publicas|compras publicas)( del gobierno( federal)?)?( (de|en) (mexico|el pais))?$') % {'g': _G},
    'lista69b': (r'^(la )?lista 69 ?b( del sat)?$|^que es (la )?lista 69 ?b( del sat)?$'
                 r'|%(g)s\b.*\b(lista 69 ?b|lista negra del sat|empresas fantasma)( (de|en) (mexico|el pais))?$'
                 r'|^(las )?empresas fantasma (en|de) (mexico|el pais)$') % {'g': _G},
    'salud': (r'^(la |el )?(salud( publica)?|sistema de salud|sector salud|gasto en salud|presupuesto (de|en|para) (la )?salud)( (de|en) (mexico|el pais))?$'
              r'|%(g)s\b.*\b(la salud( publica)?|sistema de salud|sector salud|gasto en salud)( (de|en) (mexico|el pais))?$'
              r'|^(de )?cuanto %(q)s( el gobierno| mexico| el pais)? (en|a|para) (la )?salud( publica)?( (de|en) (mexico|el pais))?$') % {'g': _G, 'q': _GASTA},
    'educacion': (r'^(la |el )?(educacion( publica)?|sistema educativo|sector educativo|gasto en educacion|gasto educativo|presupuesto (de|en|para) (la )?educacion)( (de|en) (mexico|el pais))?$'
                  r'|%(g)s\b.*\b(la educacion( publica)?|sistema educativo|gasto en educacion|gasto educativo)( (de|en) (mexico|el pais))?$'
                  r'|^(de )?cuanto %(q)s( el gobierno| mexico| el pais)? (en|a|para) (la )?educacion( publica)?( (de|en) (mexico|el pais))?$') % {'g': _G, 'q': _GASTA},
}
# Lo que no es la pregunta amplia: tiene su ficha, su página o su herramienta.
NO = r'es cierto|dicen que|verifica|salud financiera|\bque es (la deuda|el presupuesto|el paquete|el gasto)|\bque son\b|significa'
ORDEN = ['deuda', 'presupuesto', 'lista69b', 'contratistas', 'salud', 'educacion']

# Preguntas que SÍ son la amplia de su tema y preguntas que NO (tienen su ficha). Las prueba --prueba.
SI = {
    'deuda': ['deuda publica', 'la deuda', 'cuanto debe mexico', 'como va la deuda del pais', 'que me puedes decir de la deuda publica', 'cuanto es la deuda publica', 'deuda de mexico'],
    'presupuesto': ['presupuesto', 'el presupuesto federal', 'paquete economico 2027', 'cuanto es el presupuesto de 2027', 'hablame del presupuesto', 'presupuesto de egresos de la federacion'],
    'contratistas': ['contratistas', 'contratos publicos', 'proveedores del gobierno', 'que me puedes decir de los contratistas del gobierno'],
    'lista69b': ['lista 69 b', 'que es la lista 69 b', 'hablame de las empresas fantasma', 'empresas fantasma en mexico'],
    'salud': ['salud', 'la salud publica', 'cuanto se gasta en salud', 'gasto en salud', 'como esta el sistema de salud'],
    'educacion': ['educacion', 'cuanto se gasta en educacion', 'gasto educativo', 'presupuesto de educacion', 'hablame de la educacion publica'],
}
NULOS = ['que es la deuda publica', 'cuanto debe jalisco', 'cuanto se paga de intereses de la deuda', 'cual es el techo de endeudamiento 2027', 'la deuda publica subio',
         'es cierto que la deuda bajo', 'cuanta deuda dejo amlo', 'cuanto debe pemex', 'que es el paquete economico', 'en que se gasta el presupuesto',
         'cuanto presupuesto tiene la profepa', 'cuando se aprueba el presupuesto de egresos', 'contratos de pemex', 'a quien le compra el imss',
         'que contratistas estan en la lista negra del sat', 'lista negra del sat', 'empresas fantasma', 'cuanto facturaron las empresas fantasma',
         'quiero que me avisen cuando cambie la situacion de mis proveedores', 'proveedores', 'secretaria de salud', 'salud financiera de chiapas', 'cuanto gasta el imss en salud', 'cuantas consultas da el imss', 'secretaria de educacion publica']


def _pend(ps, extra=()):
    li = ''.join('<li>%s %s<br><span class="pa-chico">%s</span></li>' % (html.escape(p['que']), _chip('pendiente', p['id']), html.escape(p['quien'])) for p in ps)
    li += ''.join('<li>%s</li>' % x for x in extra)
    return ('<div class="pd-tiempo"><p><b>Lo que la base todavía no cubre</b></p><ul class="pa-lista">%s</ul>'
            '<p class="pa-chico">Lo que no tiene documento, no lo afirmamos ni lo negamos.</p></div>' % li)


def _sigue_h(ls):
    return '<div class="pd-tiempo"><p><b>Qué sigue</b></p><ul class="pa-lista">%s</ul></div>' % ''.join('<li>%s</li>' % x for x in ls)


def _ci(x, etq, **kw):
    return dict({'v': x['v'], 'etq': etq, 'e': x['e']}, **({'op': x['op']} if x.get('op') else {}), **kw)


def _fu(x, que=None, **kw):
    return dict({'que': que or x['n'], 'e': x['e'], 'fu': x['fu']}, **({'op': x['op']} if x.get('op') else {}), **kw)


def _fup(p):
    return {'que': p['que'], 'e': 'pendiente', 'p': p['id'], 'fu': {'tx': p['tx'], 'url': p['url']}}


def _deuda(B):
    s26, s27 = B.K('pq26-f-shrfsp'), B.K('pq27-f-shrfsp')
    cf, cf27 = B.N('egr-costofin'), B.N('pq-f-costofin')
    r24, emp = B.N('egr-costofin-c0'), B.N('egr-costofin-c1')
    nueva, techo = B.N('ing-deuda'), B.N('lif27-deuda')
    rpu = B.C('rpu')
    pm = B.P('deuda-municipios')
    h = (
        '<p><b>La deuda del país no es una sola cifra.</b> Hay tres cosas que suelen confundirse y que no se suman: lo que se debe, '
        'lo que cuesta al año y lo nuevo que se autoriza pedir.</p>'
        '<div class="pd-tiempo"><p><b>Tres medidas que no se mezclan</b></p><ul class="pa-lista">'
        '<li><b>Lo que se debe (el saldo):</b> <b>%s</b> en lo aprobado para %s, y el Paquete Económico propone <b>%s</b> para %s. %s Es la medida más amplia de la deuda del '
        'sector público (el Saldo Histórico de los Requerimientos Financieros del Sector Público). <span class="pa-chico">Son la cifra aprobada y la propuesta, no el saldo '
        'observado: ese lo publica Hacienda cada trimestre.</span></li>'
        '<li><b>Lo que cuesta al año (los intereses):</b> <b>%s</b> de costo financiero aprobado para %s. %s De ahí, %s son del %s y %s, de Pemex y la CFE. '
        'Para %s, el Paquete propone %s.</li>'
        '<li><b>Lo nuevo que se autoriza pedir:</b> la Ley de Ingresos de %s cuenta <b>%s</b> de deuda entre sus ingresos, y la de %s, ya publicada, fija un techo de endeudamiento '
        'interno neto del Gobierno Federal de hasta <b>%s</b> (rige desde el 1 de enero de %s). %s <span class="pa-chico">Un techo es el máximo que se autoriza, no lo que se va a pedir.</span></li>'
        '</ul></div>'
        % (s26['v'], s26['y'], s27['v'], s27['y'], _chip('oficial'), cf['v'], cf['y'], _chip('oficial'), r24['v'], html.escape(r24['n']), emp['v'],
           cf27['y'], cf27['v'], nueva['y'], nueva['v'], techo['y'], techo['v'], techo['y'], _chip('oficial'))
        + '<div class="pd-tiempo"><p><b>Los estados y los municipios, aparte</b></p>'
        '<p>Su deuda se mide con otro instrumento, el Sistema de Alertas de Hacienda, y se lee estado por estado en %s. Además, el Registro Público Único trae <b>%s</b> %s %s: '
        'ahí se ve a quién le debe cada gobierno. <span class="pa-chico">Son cortes distintos: el saldo del Registro no se suma ni se compara con el del Sistema de Alertas.</span></p></div>'
        % (_liga('planisferio.html?d=deuda', 'la dimensión de deuda del Planisferio'), rpu['v'], html.escape(rpu['n']), _chip('derivado'))
        + _pend([pm], ['El saldo observado de la deuda federal, trimestre por trimestre: Hacienda lo publica y la plataforma aún no lo integra (falta de la plataforma).'])
        + _sigue_h(['Pregunta por tu estado («¿Cuánto debe Jalisco?») o por sus acreedores («¿A quién le debe Nuevo León?»).',
                    'Mira correr la cuenta en %s.' % _liga('herramienta-calculadora-reloj.html', 'el reloj de la deuda'),
                    'Si quieres llevarte esta respuesta con sus fuentes, toca «Generar ficha» o «Generar dictamen».'])
    )
    return {
        'tit': 'La deuda pública de México: lo que se debe, lo que cuesta y lo que se pide', 'h': h, 'ir': ['numeros-ingreso-deuda.html', 'Deuda en Números'],
        'ci': [_ci(s26, 'debe el sector público en su medida más amplia (SHRFSP), en lo aprobado para %s' % s26['y']),
               _ci(s27, 'propone el Paquete Económico como saldo de la deuda para %s' % s27['y']),
               _ci(cf, 'cuesta la deuda en intereses y comisiones, aprobado para %s' % cf['y']),
               _ci(techo, 'es el techo de endeudamiento interno neto del Gobierno Federal para %s' % techo['y'])],
        'fu': [_fu(s26, 'Saldo de la deuda (SHRFSP), aprobado %s' % s26['y']), _fu(s27, 'Saldo de la deuda (SHRFSP), propuesta %s' % s27['y']),
               _fu(cf, 'Costo financiero de la deuda, %s' % cf['y']), _fu(nueva, 'Deuda en la Ley de Ingresos de %s' % nueva['y']),
               _fu(techo, 'Techo de endeudamiento interno, %s' % techo['y']), _fu(rpu, 'Créditos y obligaciones en el Registro Público Único'), _fup(pm)],
        'corto': 'El país debe %s en su medida más amplia y pagar esa deuda cuesta %s al año: son dos cifras distintas, y ninguna es lo nuevo que se autoriza pedir.' % (s26['v'], cf['v']),
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>Los intereses se pagan con impuestos: tu %s te dice cuánto de lo que pagas se va a la deuda. '
                 'Y si lo que te importa es tu estado, pregúntame cuánto debe.</p>' % _liga('herramienta-calculadora-ticket.html', 'estado de cuenta cívico')),
    }


def _presupuesto(B):
    import presupuesto_modulos
    g, ing, deu = B.N('egr-total'), B.N('ing-total'), B.N('ing-deuda')
    soc, cf, par, fed = B.N('egr-social'), B.N('egr-costofin'), B.N('egr-participaciones'), B.N('fed-total')
    pq, pq26, lif = B.N('pq-f-gasto'), B.N('pq26-f-gasto'), B.N('lif27-total')
    pr = B.P('prog-resultados')
    pef = presupuesto_modulos.pef27()
    falta = [] if pef else ['El Presupuesto de Egresos de %s: entra a la plataforma con su decreto publicado en el Diario Oficial de la Federación, no con cifras de dictamen.' % pq['y']]
    h = (
        '<p><b>El presupuesto federal es el permiso de gasto de un año, y siempre va en pareja con la ley que dice de dónde saldrá el dinero.</b> '
        'Aprobado, propuesto y ejercido son tres momentos distintos, y aquí va cada uno con su documento.</p>'
        '<div class="pd-tiempo"><p><b>Hoy: lo aprobado para %s</b></p><ul class="pa-lista">'
        '<li><b>Lo que se puede gastar:</b> <b>%s</b> de gasto neto total. %s</li>'
        '<li><b>De dónde sale:</b> la Ley de Ingresos autoriza la misma cantidad (%s), y de ella %s es deuda. %s</li>'
        '<li><b>A dónde va, en grande:</b> %s a %s, %s al %s y %s a %s. El desglose completo está en %s.</li>'
        '<li><b>Lo que baja a estados y municipios:</b> <b>%s</b> de gasto federalizado. %s</li></ul></div>'
        % (g['y'], g['v'], _chip(g['e']), ing['v'], deu['v'], _chip(ing['e']), soc['v'], html.escape(soc['n'].lower()), cf['v'], html.escape(cf['n'].lower()),
           par['v'], html.escape(par['n'].lower()), _liga('numeros-gasto-simulador-contable.html', 'los ocho renglones del gasto'), fed['v'], _chip(fed['e']))
        + '<div class="pd-tiempo"><p><b>Lo que viene: %s</b></p><ul class="pa-lista">'
        '<li><b>La propuesta de gasto:</b> el Paquete Económico propone <b>%s</b> de gasto neto pagado (en lo aprobado para %s fueron %s, en la misma medida). %s</li>'
        '<li><b>La Ley de Ingresos, ya publicada:</b> estima <b>%s</b> de ingreso total y rige desde el 1 de enero de %s. %s <span class="pa-chico">%s.</span></li></ul>'
        '<p class="pa-chico">«Gasto neto total» y «gasto neto pagado» son dos medidas: no se comparan una con otra. Y una propuesta no es un presupuesto aprobado.</p></div>'
        % (pq['y'], pq['v'], pq26['y'], pq26['v'], _chip(pq['e']), lif['v'], lif['y'], _chip(lif['e']), html.escape(lif['fu']['tx']))
        + '<div class="pd-tiempo"><p><b>Lo que el presupuesto no dice</b></p>'
        '<p>Lo aprobado es un permiso, no lo gastado: lo que de verdad se ejerció se sabe con la Cuenta Pública, y lo que quedó por aclarar, con la Auditoría Superior. '
        'Está en %s.</p></div>' % _liga('numeros-estado-de-resultados.html', 'el estado de resultados')
        + _pend([pr], falta)
        + _sigue_h(['Pregunta por una dependencia («¿Cuánto presupuesto tiene la PROFEPA?») o por un renglón («¿En qué se gasta el presupuesto?»).',
                    'Mira lo que le baja a tu estado en %s.' % _liga('planisferio.html', 'el Planisferio'),
                    'Si quieres llevarte esta respuesta con sus fuentes, toca «Generar ficha» o «Generar dictamen».'])
    )
    return {
        'tit': 'El presupuesto federal: lo aprobado, lo propuesto y lo que falta', 'h': h, 'ir': ['numeros-presupuesto.html', 'Presupuesto'],
        'ci': [_ci(g, 'de gasto neto total aprobado para %s' % g['y']),
               _ci(pq, 'de gasto neto pagado propone el Paquete Económico para %s' % pq['y']),
               _ci(lif, 'de ingreso total estima la Ley de Ingresos de %s, ya publicada' % lif['y']),
               _ci(fed, 'de gasto federalizado baja a estados y municipios en %s' % fed['y'])],
        'fu': [_fu(g), _fu(ing), _fu(fed), _fu(pq, 'Gasto neto pagado, propuesta %s' % pq['y']), _fu(lif), _fup(pr)],
        'corto': 'Para %s se aprobaron %s de gasto, y para %s el Paquete propone %s: lo aprobado es un permiso y lo propuesto, un proyecto; lo gastado se sabe después.' % (g['y'], g['v'], pq['y'], pq['v']),
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>Ese dinero sale, sobre todo, de impuestos: tu %s te dice cuánto pagas y a qué renglón del gasto se va cada peso.</p>'
                 % _liga('herramienta-calculadora-ticket.html', 'estado de cuenta cívico')),
    }


def _contratistas(B, lista=False):
    con, pro, san = B.C('contratos'), B.C('proveedores'), B.C('sancionados')
    tot, F, P, S, D = B.L('total'), B.L('F'), B.L('P'), B.L('S'), B.L('D')
    p1, p2, p3 = B.P('cmx-recursos-propios'), B.P('cnet-historico'), B.P('fraude-efos-monto')
    efos, cmx = 'herramienta-inspector-efos.html', 'contratos-publicos.html'
    define = ('<b>La lista 69-B es el listado que publica el SAT de contribuyentes que facturaron operaciones que no existieron</b> (las llamadas «empresas fantasma» o EFOS), '
              'según el artículo 69-B del Código Fiscal de la Federación.')
    if lista:
        entra = '<p>%s Hoy trae <b>%s</b> contribuyentes, cada uno con su situación, y la plataforma la cruza con los contratos públicos y con el directorio de sancionados.</p>' % (define, tot['v'])
    else:
        entra = ('<p><b>Venderle al gobierno no es una irregularidad: lo que se revisa son las señales.</b> La plataforma cruza tres bases públicas: los contratos, '
                 'la lista 69-B del SAT y el directorio de proveedores sancionados.</p>')
    h = (
        entra
        + '<div class="pd-tiempo"><p><b>Lo que hay en la base</b></p><ul class="pa-lista">'
        '<li><b>Contratos:</b> <b>%s</b> %s, de <b>%s</b> %s. %s</li>'
        '<li><b>Lista 69-B del SAT:</b> <b>%s</b> contribuyentes: %s definitivos, %s presuntos, %s con sentencia favorable y %s desvirtuados. %s</li>'
        '<li><b>Sancionados:</b> <b>%s</b> %s. %s</li></ul></div>'
        % (con['v'], html.escape(con['n']), pro['v'], html.escape(pro['n']), _chip('derivado'), tot['v'], F['v'], P['v'], S['v'], D['v'], _chip('derivado'),
           san['v'], html.escape(san['n']), _chip('derivado'))
        + ('' if lista else '<div class="pd-tiempo"><p><b>Qué es la lista 69-B</b></p><p>%s</p></div>' % define)
        + '<div class="pd-tiempo"><p><b>Lo que una coincidencia no quiere decir</b></p><ul class="pa-lista">'
        '<li><b>Presunto no es definitivo:</b> solo las facturas de quien queda definitivo «no producen ni produjeron efecto fiscal alguno». Quien fue desvirtuado o ganó su sentencia nunca es señal.</li>'
        '<li><b>Estar en la lista no es una condena penal:</b> es una determinación administrativa del SAT.</li>'
        '<li><b>Tener contratos no es una irregularidad</b>, y una adjudicación directa tampoco. El importe de un contrato es lo contratado, no lo pagado.</li>'
        '<li><b>Coincidir es una señal para revisar</b>, nunca una acusación.</li></ul></div>'
        + _pend([p1, p2, p3], ['Los renglones de contratos que la institución reportó sin RFC no se publican ni entran a la ficha de un proveedor. Las personas físicas tampoco se publican.'])
        + _sigue_h(['Escríbeme un RFC o el nombre de una empresa: te digo si está en la lista y qué contratos tiene.',
                    'Pregunta por una institución («¿A quién le compra el IMSS?») o mira %s.' % _liga('herramienta-inspector-cruce.html', 'el cruce de contratos con la lista 69-B'),
                    'Si quieres llevarte esta respuesta con sus fuentes, toca «Generar ficha» o «Generar dictamen».'])
    )
    return {
        'tit': 'La lista 69-B del SAT: qué es, cuántos hay y qué no quiere decir' if lista else 'Contratistas del gobierno: los contratos, la lista 69-B y los sancionados',
        'h': h, 'ir': [efos, 'Lista negra del SAT'] if lista else [cmx, 'Contratos públicos'],
        'ci': ([_ci(tot, 'contribuyentes en la lista 69-B del SAT'), _ci(F, 'en situación definitiva: sus facturas no producen efecto fiscal'),
                _ci(P, 'presuntos: todavía pueden desvirtuar'), _ci(con, con['n'])] if lista else
               [_ci(con, con['n']), _ci(pro, pro['n']), _ci(tot, 'contribuyentes en la lista 69-B del SAT, con su situación'), _ci(san, san['n'])]),
        'fu': [_fu(con, 'Contratos en el catálogo'), _fu(pro, 'Proveedores en el catálogo'), _fu(tot, 'Contribuyentes en la lista 69-B'), _fu(san, 'Empresas sancionadas'),
               _fup(p1), _fup(p2), _fup(p3)],
        'corto': ('La lista 69-B trae %s contribuyentes y %s ya son definitivos: antes de pagarle a un proveedor, busca su RFC.' % (tot['v'], F['v']) if lista else
                  'La base cruza %s contratos con la lista 69-B (%s contribuyentes) y con %s empresas sancionadas: una coincidencia es una señal para revisar, no una acusación.' % (con['v'], tot['v'], san['v'])),
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>Antes de contratar o de pagarle a un proveedor, %s. Leer la lista es gratis; '
                 'la revisión completa en el Modo Inspector dice lo que gasta antes de empezar.</p>' % _liga(efos, 'busca su RFC en la lista 69-B')),
    }


def _salud(B):
    imss, iss, ib, ss, fas = B.K('fed-pef-imss'), B.K('fed-pef-issste'), B.N('ramo-56'), B.N('ramo-12'), B.N('fed-r33-c3')
    ej = B.K('fed-cp-salud')
    p1, p2 = B.P('salud-tiempos-espera'), B.P('salud-imss-bienestar')
    h = (
        '<p><b>El gasto en salud no está en una sola bolsa.</b> Lo ejercen varias instituciones, cada una con su presupuesto, y aquí no se suman: '
        'la cifra del IMSS y la del ISSSTE son todo el presupuesto de cada instituto, no solo su atención médica.</p>'
        '<div class="pd-tiempo"><p><b>Quién tiene el dinero, aprobado para %s</b></p><ul class="pa-lista">'
        '<li><b>IMSS:</b> <b>%s</b>. %s</li>'
        '<li><b>ISSSTE:</b> <b>%s</b>. %s</li>'
        '<li><b>IMSS-Bienestar</b> (%s): <b>%s</b>. %s</li>'
        '<li><b>%s:</b> <b>%s</b>. %s En %s ejerció %s.</li>'
        '<li><b>Lo que baja a los estados</b> (%s): <b>%s</b>. %s</li></ul>'
        '<p class="pa-chico">Preguntar «¿cuánto se gasta en salud?» y contestar solo con la Secretaría de Salud deja fuera casi todo: por eso van juntas, sin sumarse.</p></div>'
        % (imss['y'], imss['v'], _chip(imss['e']), iss['v'], _chip(iss['e']), html.escape(ib['n']), ib['v'], _chip(ib['e']),
           html.escape(ss['n']), ss['v'], _chip(ss['e']), ej['y'], ej['v'], html.escape(fas['n']), fas['v'], _chip(fas['e']))
        + '<div class="pd-tiempo"><p><b>Lo que se hace con ese dinero</b></p>'
        '<p>El dinero va siempre junto a lo que se atendió con él: las consultas, las cirugías y el personal del IMSS están en %s; el ISSSTE y el IMSS-Bienestar, en %s, '
        'y cada estado, en %s. Lo que una institución anuncia se coteja contra su propio documento estadístico.</p></div>'
        % (_liga('datos-salud-imss.html', 'la auditoría de gestión del IMSS'), _liga('datos-salud-sistema.html', 'el sistema de salud'),
           _liga('planisferio.html?d=salud', 'la dimensión de salud del Planisferio'))
        + _pend([p1, p2])
        + _sigue_h(['Pregunta por una institución («¿Cuántas consultas da el IMSS?», «¿Cuántos derechohabientes tiene el ISSSTE?»).',
                    'Pregunta por tu estado («¿Qué estado tiene menos camas del IMSS?»).',
                    'Si quieres llevarte esta respuesta con sus fuentes, toca «Generar ficha» o «Generar dictamen».'])
    )
    return {
        'tit': 'El gasto en salud: quién tiene el dinero y qué falta saber', 'h': h, 'ir': ['datos-salud-sistema.html', 'El sistema de salud'],
        'ci': [_ci(imss, 'es todo el presupuesto del IMSS aprobado para %s' % imss['y']), _ci(iss, 'es todo el presupuesto del ISSSTE aprobado para %s' % iss['y']),
               _ci(ib, 'le aprobaron al IMSS-Bienestar para %s' % ib['y']), _ci(ss, 'le aprobaron a la Secretaría de Salud para %s' % ss['y'])],
        'fu': [_fu(imss), _fu(iss), _fu(ib), _fu(ss), _fu(fas), _fu(ej), _fup(p1), _fup(p2)],
        'corto': 'El dinero de la salud está repartido: %s el IMSS, %s el ISSSTE, %s el IMSS-Bienestar y %s la Secretaría de Salud. No se suman.' % (imss['v'], iss['v'], ib['v'], ss['v']),
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>Si cotizas, parte de tu sueldo va al IMSS o al ISSSTE: tu %s lo desglosa, junto a lo que pone tu patrón.</p>'
                 % _liga('herramienta-calculadora-ticket.html', 'estado de cuenta cívico')),
    }


def _educacion(B):
    fone, sep, r25, fae = B.N('fed-r33-c0'), B.N('ramo-11'), B.N('ramo-25'), B.N('fed-r33-c6')
    ej = B.K('fed-cp-sep')
    pr = B.P('prog-resultados')
    if not fone['x'] > sep['x']:
        raise SystemExit('troncales.py: el FONE ya no es mayor que el presupuesto de la SEP; la respuesta de educación se vuelve a cotejar')
    h = (
        '<p><b>El renglón federal más grande de la educación no es el de la SEP: es el fondo que baja a los estados para pagar la nómina educativa.</b> '
        'El dinero está en varios renglones del Presupuesto, y aquí va cada uno con su documento, sin sumarse.</p>'
        '<div class="pd-tiempo"><p><b>Dónde está el dinero, aprobado para %s</b></p><ul class="pa-lista">'
        '<li><b>%s:</b> <b>%s</b>, que baja a los estados. %s</li>'
        '<li><b>%s:</b> <b>%s</b>. %s En %s ejerció %s.</li>'
        '<li><b>%s:</b> <b>%s</b>. %s</li>'
        '<li><b>%s:</b> <b>%s</b>. %s</li></ul>'
        '<p class="pa-chico">No los sumamos: el gasto educativo completo incluye además otros fondos y lo que cada estado pone de su propia bolsa.</p></div>'
        % (fone['y'], html.escape(fone['n']), fone['v'], _chip(fone['e']), html.escape(sep['n']), sep['v'], _chip(sep['e']), ej['y'], ej['v'],
           html.escape(r25['n']), r25['v'], _chip(r25['e']), html.escape(fae['n']), fae['v'], _chip(fae['e']))
        + '<div class="pd-tiempo"><p><b>Dónde se lee completo</b></p>'
        '<p>La SEP, con lo que le aprobaron, lo que ejerció y lo que le observó la Auditoría Superior, está en %s; los fondos que bajan a cada estado, en %s, '
        'y todos los ramos del Presupuesto, en %s.</p></div>'
        % (_liga('herramienta-inspector-entes.html#ente=federal:sep', 'su ficha del Auditor de entes'), _liga('numeros-las-32-entidades.html', 'las 32 entidades'),
           _liga('numeros-ramos-y-dependencias.html', 'ramos y dependencias'))
        + _pend([pr], ['Lo que cada estado gasta en educación con recursos propios, y los resultados (cobertura y aprendizaje) junto al dinero: no están integrados en la plataforma.'])
        + _sigue_h(['Pregunta por la dependencia («Secretaría de Educación Pública») o por lo que le baja a tu estado.',
                    'Si quieres llevarte esta respuesta con sus fuentes, toca «Generar ficha» o «Generar dictamen».'])
    )
    return {
        'tit': 'El gasto federal en educación: dónde está el dinero y qué falta saber', 'h': h, 'ir': ['numeros-ramos-y-dependencias.html', 'Ramos y dependencias'],
        'ci': [_ci(fone, 'baja a los estados para la nómina educativa (FONE) en %s' % fone['y']), _ci(sep, 'le aprobaron a la SEP para %s' % sep['y']),
               _ci(r25, 'del ramo de previsiones y aportaciones para la educación básica, en %s' % r25['y']), _ci(ej, 'ejerció la SEP en %s' % ej['y'])],
        'fu': [_fu(fone), _fu(sep), _fu(r25), _fu(fae), _fu(ej), _fup(pr)],
        'corto': 'Para %s, el fondo de la nómina educativa de los estados (%s) es mayor que todo el presupuesto de la SEP (%s).' % (fone['y'], fone['v'], sep['v']),
        'toca': ('<p class="pa-rep-s">¿Y a ti en qué te toca?</p><p>La educación pública se paga con impuestos: tu %s te dice cuánto pagas y a qué renglón del gasto se va cada peso.</p>'
                 % _liga('herramienta-calculadora-ticket.html', 'estado de cuenta cívico')),
    }


# --- el seguimiento contextual («Sigue preguntando»): por tema y por modo, del dato general a la acción concreta ---
# `pags`: las páginas de «Saber más» que hacen de un tema (con «#» o «?», la liga debe empezar así). Cada pregunta está en el banco.
SIGUE = [
    {'id': 'fraude', 'pags': ['aprende-fraude-en-numeros.html', 'planisferio.html?d=penal'],
     'd': ['¿Cuántos fraudes hubo en Guadalajara?', '¿Está en la lista negra del SAT el RFC EYA840229LX3?', '¿Cómo denuncio un fraude?'],
     'm': {'inspector': ['¿Cómo reviso a un proveedor antes de contratarlo?', '¿Cómo reviso los RFC de mis proveedores contra la lista 69-B?', '¿Cuánto le cuesta un fraude a una empresa?'],
           'periodista': ['¿De cada 100 fraudes cuántos llegan a una carpeta de investigación?', 'Municipios con más fraude en Jalisco', '¿Cuánto facturaron las empresas fantasma?']}},
    {'id': 'antilavado', 'pags': ['pld-simulador-antilavado.html', 'noticias-auditavision.html#col-antilavado', 'noticias-al-momento-antilavado'],
     'd': ['simulador antilavado', '¿Qué multa hay por no presentar un aviso antilavado?', '¿Cuál es el calendario antilavado?'],
     'm': {'inspector': ['¿Desde qué monto la compraventa de un inmueble es Actividad Vulnerable?', '¿Qué estructura de cumplimiento antilavado necesita una inmobiliaria?',
                         '¿Qué multa hay por no presentar un aviso antilavado?', '¿Cuál es el calendario antilavado?'],
           'periodista': ['reforma antilavado inmobiliarias', '¿Qué pasa si presento tarde un aviso de la LFPIORPI?', '¿Qué es la acumulación de seis meses en antilavado?']}},
    {'id': 'fiscal', 'pags': ['fiscal-reforma-2027.html', 'fiscal-simulador-2027.html'],
     'd': ['¿Me conviene el RESICO?', 'Quiero calcular mi declaración anual', 'Tengo un XML de una factura, ¿lo puedes leer?'],
     'm': {'inspector': ['¿Cuánto IVA pago en RESICO en 2027, 7 o 16?', '¿Cómo hago mi declaración anual con sueldos y deducciones?',
                         'Soy contador, ¿cómo verifico facturas de mis clientes contra la 69-B?'],
           'periodista': ['¿Cuál es el tope del RESICO en 2027?', '¿Qué plazo tengo si mi proveedor cayó en la lista 69-B?', '¿Cuántos contribuyentes hay en RESICO?']}},
    {'id': 'deuda', 'pags': ['numeros-ingreso-deuda.html', 'numeros-egreso-costo-financiero.html', 'planisferio.html?d=deuda'],
     'd': ['¿Cuánto debe Jalisco?', '¿Cuánto se paga de intereses de la deuda?', 'El reloj de la deuda'],
     'm': {'inspector': ['¿A quién le debe Nuevo León?', '¿Qué municipios tienen deuda elevada?', '¿Cuál es el techo de endeudamiento 2027?'],
           'periodista': ['¿La deuda pública subió?', '¿Qué estado debe más?', '¿Cuánta deuda dejó AMLO?']}},
    {'id': 'gasto', 'pags': ['numeros-presupuesto.html', 'numeros-paquete-2027-cifras.html', 'numeros-gasto-simulador-contable.html', 'numeros-gasto-publico.html'],
     'd': ['¿En qué se gasta el presupuesto?', '¿Cuánto debe México?', '¿Cuándo se aprueba el presupuesto de egresos?'],
     'm': {'inspector': ['Secretaría de Salud', '¿Cuánto presupuesto tiene la PROFEPA?', '¿Cuál es el techo de endeudamiento 2027?'],
           'periodista': ['¿Cuánto propone el Paquete 2027 para el Tren Maya?', '¿Cuánto debe México?', '¿Cuándo se aprueba el presupuesto de egresos?']}},
    {'id': 'contratistas', 'pags': ['contratos-publicos.html', 'herramienta-inspector-efos.html', 'herramienta-inspector-cruce.html'],
     'd': ['¿A quién le compra el IMSS?', '¿Está en la lista negra del SAT el RFC EYA840229LX3?', '¿Qué es el dictamen cívico independiente?'],
     'm': {'inspector': ['¿Cómo reviso los RFC de mis proveedores contra la lista 69-B?', 'Cruce de contratos con la lista 69-B y la ASF', 'Contratos de la CONAGUA'],
           'periodista': ['Cruce de contratos con la lista 69-B y la ASF', 'Señales de fraccionamiento del IMSS', '¿Cuánto facturaron las empresas fantasma?']}},
    {'id': 'salud', 'pags': ['datos-salud-sistema.html', 'datos-salud-imss.html'],
     'd': ['¿Cuántas consultas da el IMSS?', '¿Cuántos derechohabientes tiene el ISSSTE?', '¿Qué estado tiene menos camas del IMSS?'],
     'm': {'periodista': ['¿Es cierto que el IMSS hizo 1.78 millones de cirugías?', '¿Cuánta gente se quedó sin acceso a servicios de salud?', '¿Cuánto gasta el IMSS en salud?']}},
]
# Los de un tema que no tiene página propia de «Saber más»: los lleva la respuesta de despacho.
SIGUE_TEMA = {
    'educacion': ['Secretaría de Educación Pública', '¿En qué se gasta el presupuesto?', '¿Cuánto se gasta en salud?'],
}
TEMA_SIGUE = {'deuda': 'deuda', 'presupuesto': 'gasto', 'contratistas': 'contratistas', 'lista69b': 'contratistas', 'salud': 'salud'}


def sigue():
    """D.sig del chat: [[páginas], por defecto, {modo: preguntas}]."""
    return [[s['pags'], s['d'], s.get('m', {})] for s in SIGUE]


def chat(d, num=None):
    """D.tro del chat: por tema, su expresión y su respuesta armada. `ci` son sus cifras (las cuatro primeras, los mosaicos)."""
    B = Base(d, num)
    arma = {'deuda': _deuda, 'presupuesto': _presupuesto, 'contratistas': _contratistas, 'lista69b': lambda b: _contratistas(b, True), 'salud': _salud, 'educacion': _educacion}
    def_ = {s['id']: s['d'] for s in SIGUE}
    t = {}
    for k in ORDEN:
        x = arma[k](B)
        x['rx'] = RX[k]
        x['sug'] = SIGUE_TEMA.get(k) or def_[TEMA_SIGUE[k]]
        t[k] = x
    return {'orden': ORDEN, 'no': NO, 't': t, '_base': B}


def _plano(s):
    import unicodedata
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def tema_de(q, D=None):
    """El tema troncal de una pregunta ya en plano, o None: la misma regla que troResp() del navegador (sin el filtro de estados)."""
    if re.search(NO, q):
        return None
    for k in ORDEN:
        if re.search(RX[k], q):
            return k
    return None


def prueba():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pendientes
    D = chat(pendientes.db())
    B = D['_base']
    nums = lambda s: set(re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>|data-pend="[^"]*"', '', s)))
    base = ' '.join('%s %s %s %s %s' % (x['v'], x['y'], x['n'], x.get('op', ''), x['fu']['tx']) for x in B.usadas)
    base += ' ' + ' '.join(B.limpio(p['que']) + ' ' + p['responsable'] for p in B.p.values())
    ok = nums(base)
    total = 0
    for k in ORDEN:
        t = D['t'][k]
        visto = t['h'] + ' ' + t['corto'] + ' ' + t['toca'] + ' ' + t['tit'] + ' ' + ' '.join(c['v'] + ' ' + c['etq'] for c in t['ci'])
        fuera = sorted(nums(visto) - ok)
        if fuera:
            raise SystemExit('troncales.py --prueba: en «%s» hay números que no salieron de la base: %s' % (k, ', '.join(fuera)))
        total += len(nums(visto))
        if len(t['ci']) < 3 or any(c['e'] not in ('oficial', 'derivado') or not c['v'] or not c['etq'] for c in t['ci'][:4]):
            raise SystemExit('troncales.py --prueba: «%s» necesita al menos tres mosaicos, cada uno con su cifra, su etiqueta y su chip' % k)
        if 'est-pendiente' not in t['h']:
            raise SystemExit('troncales.py --prueba: «%s» no enseña ningún pendiente' % k)
        if re.search(r'<li>\s*</li>', t['h']):
            raise SystemExit('troncales.py --prueba: «%s» trae una viñeta vacía' % k)
        for u in re.findall(r'href="([^"#?]+\.html)', visto) + [t['ir'][0].split('#')[0].split('?')[0]]:
            if not os.path.exists(os.path.join(RAIZ, u)):
                raise SystemExit('troncales.py --prueba: «%s» liga a una página que no existe: %s' % (k, u))
        for p in re.findall(r'data-pend="([^"]+)"', t['h']):
            if p not in B.p:
                raise SystemExit('troncales.py --prueba: «%s» cita un pendiente sin ficha: %s' % (k, p))
    mal = ['%s: %s' % (k, q) for k, qs in SI.items() for q in qs if tema_de(q) != k] + ['(no) ' + q for q in NULOS if tema_de(q)]
    if mal:
        raise SystemExit('troncales.py --prueba: la expresión de la pregunta amplia falla en: %s' % '; '.join(mal))
    for rx in list(RX.values()) + [NO]:
        if '(?<' in rx:
            raise SystemExit('troncales.py --prueba: una expresión usa lookbehind o grupos con nombre; el navegador y Python deben leerla igual')
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {p['q'] for p in json.load(f)['preguntas']}
    chips = [q for s in SIGUE for q in s['d'] + [x for l in s.get('m', {}).values() for x in l]] + [q for l in SIGUE_TEMA.values() for q in l]
    faltan = sorted({q for q in chips if q not in banco})
    if faltan:
        raise SystemExit('troncales.py --prueba: chips de «Sigue preguntando» que no están en el banco del Auditor: %s' % '; '.join(faltan))
    for s in SIGUE:
        for pg in s['pags']:
            b = pg.split('#')[0].split('?')[0]
            if b.endswith('.html') and not os.path.exists(os.path.join(RAIZ, b)):
                raise SystemExit('troncales.py --prueba: el seguimiento «%s» apunta a una página que no existe: %s' % (s['id'], b))
    print('troncales: %d respuestas de despacho con solo cifras de la base (%d números), %d preguntas amplias, %d que no lo son y %d chips de seguimiento en el banco'
          % (len(ORDEN), total, sum(len(v) for v in SI.values()), len(NULOS), len(set(chips))))


if __name__ == '__main__':
    import sys
    if '--prueba' in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        prueba()
