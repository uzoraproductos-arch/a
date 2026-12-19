# -*- coding: utf-8 -*-
"""«Pregúntale al Auditor»: el bot interno de Auditavision (pedido del autor,
11-10-2026). Vive en el Modo Inspector, aparte de las siete aplicaciones de
«Grandes investigaciones».

Es un bot interno, no una IA generativa: no redacta cifras. Cada respuesta
sale de una ficha que ya esta publicada y verificada en la plataforma
(glosario, expedientes, entidades, fuentes oficiales, pendientes y las
paginas mismas). Si la pregunta no tiene ficha, el bot lo dice: inventar una
respuesta es inventar un dato (AGENTS.md, §2).

Este modulo escribe dos cosas:
  - assets/auditor/js/asistente-base.js: la base de fichas
    (window.AUDITOR_BASE), armada desde window.AUDIT_DB, el Registro de
    pendientes y las paginas generadas;
  - el bloque de la pagina (el chat), que apartados.generar() monta con
    herramienta_modulo.
La busqueda y la nota tecnica sellada viven en assets/auditor/js/asistente.js.
"""
import glob
import html
import json
import os
import re
import subprocess

from apartados import RAIZ, glosario_ancla

ARCHIVO = 'herramienta-inspector-pregunta.html'
# El dictamen de cada respuesta, en su propia pagina (pedido del autor, 23-10-2026).
DICTAMEN = 'herramienta-inspector-dictamen.html'
# Dos chats, reflejo uno del otro (pedido del autor, 21-11-2026: «crear dos chats…
# ambos se alimentan de lo mismo»). El del Auditor trabaja en tres modos (Periodista,
# Ciudadano y Ambientalista); el modo Inspector, con sus aplicaciones, vive en la
# pestaña Servicios. Ahí contesta en corto, y la respuesta completa abre en su
# propia página, que cierra con «Generar dictamen».
SV_CHAT = 'servicios-inspector.html'
SV_RESPUESTA = 'servicios-respuesta.html'
ASF_INFORMES = 'https://www.asf.gob.mx/Section/58_Informes_de_auditoria'
ALERTAS = 'https://www.disciplinafinanciera.hacienda.gob.mx/'
BASE_JS = os.path.join(RAIZ, 'assets', 'auditor', 'js', 'asistente-base.js')


def limpio(t):
    return html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', str(t or '')))).strip()


def _fichas(d):
    out = []

    # 1. El glosario (251 terminos, cada uno con su ley).
    for g in d['glosario']:
        out.append({'t': 'glosario', 'tit': limpio(g['termino']), 'txt': limpio(g['definicion']),
                    'fu': [{'tx': limpio(g['ley'])}] if g.get('ley') else [],
                    'ir': ['glosario.html#' + glosario_ancla(g['termino']), 'Glosario'],
                    'k': limpio(g.get('categoria'))})

    # 2. Los expedientes de casos por aclarar (cifras con su estado).
    for f in d['expedientes']['fichas']:
        out.append({'t': 'expediente', 'tit': limpio(f['titulo']), 'txt': limpio(f['hallazgo']),
                    'ci': [{'v': c['valor'], 'etq': c['etq'], 'e': c['estado']} for c in f.get('cifras', [])],
                    'fu': [{'tx': limpio(f['fuente']), 'url': ASF_INFORMES}], 'nota': limpio(f.get('alcance')),
                    'ir': ['expedientes.html#exp-' + f['id'], 'Expedientes de casos de la ASF'],
                    'k': limpio(f.get('ente')) + ' ' + f['id'].replace('-', ' ')})

    # 3. Las 32 entidades: deuda (SHCP), lo que la ASF dejo por aclarar y su
    # radar (21-10-2026): por cada $100 revisados y su lugar entre los 32.
    import insp_radar
    rad = insp_radar.datos(d['cuenta_publica_asf'])
    for e in d['estados']:
        ci, fu = [], []
        if e.get('deuda') is not None and e.get('deudaFuente'):
            ci.append({'v': '$' + format(e['deuda'], ',.1f') + ' mdp', 'etq': 'deuda pública', 'e': 'oficial'})
            if e.get('deudaIld') is not None:
                ci.append({'v': format(e['deudaIld'], '.1f') + '%', 'etq': 'deuda entre ingresos de libre disposición', 'e': 'oficial'})
            if e.get('semaforoDeuda'):
                ci.append({'v': e['semaforoDeuda'], 'etq': 'semáforo del Sistema de Alertas', 'e': 'oficial'})
            fu.append({'tx': limpio(e['deudaFuente']), 'url': ALERTAS})
        if e.get('asfMontoObservado') is not None and e.get('asfFuente'):
            ci.append({'v': '$' + format(e['asfMontoObservado'], ',.1f') + ' mdp', 'etq': 'por aclarar ante la ASF (Cuenta Pública 2024)', 'e': 'oficial'})
            if e.get('asfAuditorias') is not None:
                ci.append({'v': str(e['asfAuditorias']), 'etq': 'auditorías de la ASF', 'e': 'oficial'})
            fu.append({'tx': limpio(e['asfFuente']), 'url': d['cuenta_publica_asf']['fuentes']['MDB2024']['url']})
        r = rad['est'].get(e['abbr'])
        if r:
            ci.append({'v': '$%.2f de cada $100 revisados (lugar %d de 32; promedio nacional $%.2f)' % (r['v'][0], r['l'][0], rad['prom']),
                       'etq': 'por aclarar en proporción a lo auditado: %s' % rad['sem'][r['s']][1].lower(), 'e': 'derivado'})
        if not ci:
            continue
        out.append({'t': 'entidad', 'tit': e['name'],
                    'txt': ('Ámbito estatal (el gobierno del estado, no sus municipios). Lo que la plataforma tiene verificado de %s: su deuda pública según el Sistema de Alertas de Hacienda, '
                            'lo que la Auditoría Superior dejó por aclarar del dinero federal que recibió en 2024 y su lugar en el radar de los 32 estados. '
                            'Un monto por aclarar no es un desfalco comprobado: es lo que carecía de documentación al cierre de la auditoría.') % e['name'],
                    'ci': ci, 'fu': fu, 'ir': ['herramienta-inspector-entes.html#ente=estatal:' + e['abbr'], 'el Auditor de entes públicos'],
                    'k': '%s %s estado entidad deuda asf radar bandera roja ficha tecnica' % (e['abbr'], e.get('capital', ''))})

    # 4. Lo que gana cada cargo (Tu contra ellos): neto mensual y anual, con
    #    su estado; el derivado dice su operacion.
    cs = d['comparador_salarial']
    for c in cs['cargos']:
        m = c['mensual']
        mens = ('$' + format(m['max'], ',.2f').replace('.00', '') if m.get('min') in (None, m['max']) else
                'de $%s a $%s' % (format(m['min'], ',.2f').replace('.00', ''), format(m['max'], ',.2f').replace('.00', '')))
        ci = [{'v': mens, 'etq': 'al mes · ' + limpio(c['mensualConcepto']), 'e': c['mensualEstado']},
              {'v': '$' + format(c['anual'], ',.2f').replace('.00', ''), 'etq': 'al año · ' + limpio(c.get('anualConcepto') or 'remuneración neta anual'),
               'e': c['anualEstado'], 'op': limpio(c.get('anualOperacion'))}]
        fx = cs['fuentes'].get(c['fuente'], {})
        out.append({'t': 'cargo', 'tit': 'Cuánto gana: ' + c['cargo'], 'txt': limpio(c.get('detalle')) + '. ' + limpio(c.get('nota')),
                    'ci': ci, 'fu': [{'tx': limpio(fx.get('corto', c['fuente'])) + ' · ' + limpio(c.get('pagina')), 'url': fx.get('url')}],
                    'ir': ['herramienta-calculadora-compara.html', 'Tú contra ellos'],
                    'k': 'sueldo salario gana remuneracion ' + c['id'].replace('_', ' ') + ' ' + c['grupo']})

    # 6. Quien fiscaliza (21-10-2026): las diez autoridades de «Expedientes de
    # casos de la ASF», con su fundamento y su expediente oficial.
    import fiscalizadores as fz
    for a in fz.AUTORIDADES:
        clave, grupo, ico, nom, fund, que, exp, url, rid, integ, plat = a
        g = next(x for x in fz.GRUPOS if x[0] == grupo)
        out.append({'t': 'autoridad', 'tit': nom, 'txt': '%s Su expediente oficial: %s En Auditavisión: %s' % (que, exp, limpio(plat)),
                    'fu': [{'tx': fund + (' · portal oficial' if url else ''), 'url': url}],
                    'nota': limpio(plat),
                    'ir': ['herramienta-inspector-asf-autoridades.html#fz-' + clave, 'Quién fiscaliza'],
                    'k': '%s %s fiscaliza fiscalizacion autoridad sanciona investiga corrupcion %s' % (g[2], limpio(g[3]), fund)})

    # 7. El seguimiento de 2024 a 2027: lo que vio el agente en su ultima vuelta.
    rep = fz.reporte() or {}
    hoy = rep.get('fecha') or ''
    for cp in (2024, 2025, 2026, 2027):
        filas = []
        for e in (x for x in fz.ENTREGAS if x[1] == cp):
            st = fz.estado_entrega(e, rep.get('entregas', {}), hoy) if hoy else 'esperada'
            filas.append('%s (%s): %s' % (e[3], fz.fecha(e[4]), fz.ESTADOS[st][2].lower()))
        out.append({'t': 'entrega', 'tit': 'Cuenta Pública %d: el seguimiento de su fiscalización' % cp,
                    'txt': '. '.join(filas) + '.' + ((' Lo revisó el agente de seguimiento el %s; las cifras de una entrega nueva entran a la plataforma solo al extraerlas de su documento oficial.' % fz.fecha(hoy)) if hoy else ''),
                    'fu': [{'tx': 'LFRCF, art. 35, y CPEUM, art. 74, fr. VI', 'url': None}],
                    'nota': ('Revisado por el agente de seguimiento el %s.' % fz.fecha(hoy)) if hoy else '',
                    'ir': ['herramienta-inspector-asf-calendario.html#ia-seguimiento', 'El seguimiento 2024–2027'],
                    'k': 'cuenta publica %d entrega entregas asf informe calendario seguimiento agente' % cp})
    prox = next((e for e in fz.ENTREGAS if e[4] > (hoy or '0') and e[6]), None)
    if prox:
        out.append({'t': 'entrega', 'tit': 'La próxima entrega de la Auditoría Superior',
                    'txt': ('La próxima es la %s de la Cuenta Pública %d: la ley la fija para el %s. En cuanto aparezca, el agente de seguimiento la marca '
                            'y sus cifras entran a la plataforma al extraerlas de su documento oficial.') % (prox[3][0].lower() + prox[3][1:], prox[1], fz.fecha(prox[4])),
                    'fu': [{'tx': prox[5], 'url': None}],
                    'ir': ['herramienta-inspector-asf-calendario.html#ia-seguimiento', 'El seguimiento 2024–2027'],
                    'k': 'proxima siguiente cuando sale saldra publica entrega asf auditoria superior informe fecha'})

    # 8. Los estados de cuenta que expide la plataforma (pedido del autor,
    # 21-10-2026: «el bot debe identificar cualquier dato que obre en su
    # contenido»): de cada administracion, de 1989 a la fecha, y de cada
    # cargo (diputaciones, Senado, Suprema Corte). Las cifras salen del mismo
    # JSON con que radar-estado-de-cuenta.html los expide, ya generado.
    out += _estados_de_cuenta()

    # 9. Las fichas tecnicas del Auditor de entes publicos: cada ente federal
    # y cada municipio (los estados ya estan en el punto 3).
    fichas, _ = _fichas_tecnicas(d)
    out += fichas

    # 10. El catalogo de cifras oficiales (Contrasta una nota): cada cifra,
    # con su documento.
    import insp_nota
    for c in insp_nota.catalogo(d):
        if c.get('v') is None:
            continue
        out.append({'t': 'cifra', 'tit': limpio(c['n']), 'txt': 'Cifra del catálogo de cifras oficiales de Auditavisión (%s).' % c['a'],
                    'ci': [{'v': '$' + format(c['v'], ',.1f') + ' mdp', 'etq': limpio(c['n']), 'e': c['e']}],
                    'fu': [{'tx': limpio(c['f']), 'url': c.get('u')}],
                    'ir': [insp_nota.CATALOGO, 'Catálogo de cifras oficiales'],
                    'k': '%s %s cifra dato monto' % (c['g'], c['a'])})

    # 11. Los artículos de ley que la plataforma cotejó (23-10-2026): qué
    # dicen, en corto, con su texto vigente.
    for p in d.get('preceptos_legales', []):
        out.append({'t': 'ley', 'tit': '%s · %s' % (limpio(p['precepto']), limpio(p['denominacion'])),
                    'txt': limpio(p.get('precepto_resumen')), 'nota': limpio(p.get('vigencia')),
                    'fu': [{'tx': limpio(p['ley']) + ', ' + limpio(p['precepto']), 'url': p.get('url_oficial')}],
                    'ir': ['fuentes-oficiales.html#' + p['ref'] if p.get('ref') else p.get('url_oficial'), 'la ley en Fuentes oficiales'],
                    'k': '%s %s ley articulo que dice %s' % (limpio(p['ley']), limpio(p['precepto']), limpio(p.get('analisis_civico'))[:300])})

    # 12. Las preguntas del Diccionario, con su respuesta y sus referencias.
    refs = {r['id']: r for r in d['referencias_legales']}
    for c in d.get('preguntas_casillas', []):
        for it in c['items']:
            fu = [{'tx': limpio(refs[r]['cita_apa'])[:160], 'url': refs[r].get('url')} for r in it.get('refs', []) if r in refs]
            out.append({'t': 'faq', 'tit': limpio(it['q']), 'txt': limpio(it['a']), 'fu': fu[:4],
                        'ir': ['fuentes-oficiales.html#' + it['refs'][0] if it.get('refs') else 'diccionario.html', 'sus fuentes oficiales'],
                        'k': limpio(c.get('bloque')) + ' pregunta'})

    # 5. Las fuentes oficiales (leyes, informes, decretos).
    for r in d['referencias_legales']:
        out.append({'t': 'fuente', 'tit': limpio(r['cita_apa'])[:180], 'txt': limpio(r.get('descripcion')),
                    'fu': [{'tx': limpio(r['cita_apa']), 'url': r.get('url')}],
                    'ir': ['fuentes-oficiales.html#' + r['id'], 'Fuentes oficiales · [%02d]' % r['num']],
                    'k': limpio(r.get('categoria_nombre'))})
    return out


EXPIDE = 'radar-estado-de-cuenta.html'


def _num_ec(v, u):
    """Una cifra de un estado de cuenta, en su unidad."""
    if u in ('$', '$g'):
        return '$' + (format(v, ',.0f') if abs(v) >= 1000 else format(v, ',.2f'))
    if u == 'mdp':
        return '$' + format(v, ',.1f') + ' mdp'
    if u == 'pib':
        return format(v, '.1f') + ' % del PIB'
    if u == 'pp':
        return ('+' if v > 0 else '') + format(v, '.1f') + ' puntos del PIB'
    if u in ('pct100', 'pct'):
        return format(v, '.1f') + ' %'
    if u == 'ent':
        return format(v, ',.0f')
    return None


def _estados_de_cuenta():
    s = open(os.path.join(RAIZ, EXPIDE), encoding='utf-8').read()
    D = json.loads(re.search(r'id="rdDatos">(.*?)</script>', s, re.S).group(1))
    C = json.loads(re.search(r'id="exCargos">(.*?)</script>', s, re.S).group(1))
    out = []
    claves = ['ingresos_pib', 'gasto_pib', 'inversion_pib', 'costo_financiero_pib', 'deuda_ini', 'deuda_fin', 'deuda_cambio',
              'asf_aud', 'asf_acl', 'asf_rec']
    for a in D['admins']:
        V = D['valores'].get(a['id'], {})
        ci, fu = [], []
        for k in claves:
            x, m = V.get(k), D['metricas'].get(k)
            t = x and x.get('v') is not None and _num_ec(x['v'], m.get('u'))
            if not t:
                continue
            ci.append({'v': t, 'etq': m['tit'], 'e': x.get('est') or 'oficial'})
            for f in x.get('f') or []:
                g = D['fuentes'].get(f)
                if g and not any(z['tx'] == g['corto'] for z in fu):
                    fu.append({'tx': g['corto'], 'url': g.get('url')})
        out.append({'t': 'estado', 'tit': 'Estado de cuenta de la administración de %s (%d–%d)' % (a['n'], a['a'][0], a['a'][1]),
                    'txt': 'Las cuentas de la administración %s: lo que entró, lo que se gastó, la deuda que recibió y la que entregó, y lo que la ASF dejó por aclarar. %s%s'
                           % (a['periodo'], a.get('aviso') or '', ' Está en curso.' if a.get('curso') else ''),
                    'ci': ci, 'fu': fu[:6], 'ir': ['%s?adm=%s' % (EXPIDE, a['id']), 'Expide su estado de cuenta'],
                    'k': '%s %s %s presidente presidenta sexenio administracion gobierno estado de cuenta' % (a['c'], a['n'], a['ini'])})
    for d in C['docs']:
        ci, fu = [], []
        filas = [x['x'] for x in d.get('senales', [])] + [f for sec in d.get('secciones', []) for f in sec.get('filas', [])]
        for x in filas:
            t = x.get('v') is not None and _num_ec(x['v'], x.get('u'))
            if not t or len(ci) >= 8:
                continue
            ci.append({'v': t, 'etq': limpio(x.get('t')), 'e': x.get('est') or 'oficial'})
            g = C['fuentes'].get(x.get('f'))
            if g and not any(z['tx'] == g['corto'] for z in fu):
                fu.append({'tx': g['corto'], 'url': g.get('url')})
        out.append({'t': 'estado', 'tit': '%s: %s' % (d['tipoTx'], d['n']), 'txt': '%s. %s' % (limpio(d['sub']), limpio(d.get('aviso'))),
                    'ci': ci, 'fu': fu[:6], 'ir': ['%s?doc=%s' % (EXPIDE, d['id']), 'Expide su estado de cuenta'],
                    'k': '%s %s cargo sueldo gana remuneracion legislador estado de cuenta' % (d['id'].replace('-', ' '), limpio(d['n']))})
    return out


def _fichas_tecnicas(d):
    import insp_entes
    E = insp_entes.datos(d)
    F = d['inspector_federal']['fuentes']
    out = []
    for f in E['fed']:
        cp = f.get('cp2025') or {}
        ci = [{'v': '$' + format(cp[k], ',.1f') + ' mdp', 'etq': et, 'e': 'oficial'}
              for k, et in (('original', 'aprobado 2025'), ('ejercido', 'ejercido 2025'), ('pagado', 'pagado 2025')) if cp.get(k) is not None]
        out.append({'t': 'ficha', 'tit': limpio(f['nombre']),
                    'txt': 'Ámbito federal. %s · Ramo %s. Su ficha técnica en el Auditor de entes públicos dice si gastó lo que aprobó la Cámara, si rindió cuentas y qué quedó por aclarar ante la ASF.'
                           % (limpio(f.get('tipo')), f.get('ramo')),
                    'hom': 'Es la del Gobierno de México: la de un estado o un municipio con un nombre parecido es otra, con su propio presupuesto, y no está en esta ficha.',
                    'ci': ci, 'fu': [{'tx': F['cp2025']['corto'], 'url': F['cp2025'].get('url')}],
                    'ir': ['herramienta-inspector-entes.html#ente=federal:' + f['id'], 'su ficha técnica'],
                    'k': '%s ramo %s %s ficha tecnica dependencia ente federal' % (f['id'], f.get('ramo'), f.get('poder', ''))})
    s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'municipios-efipem.js'), encoding='utf-8').read()
    nombres = {e['abbr']: e['name'] for e in d['estados']}
    # Los 2,479 municipios van compactos ([clave, nombre, estado, ingresos
    # 2024 en mdp o None]); asistente.js arma su ficha al cargar.
    mun = []
    for m in re.finditer(r'"([A-ZÉ]+)": \{ cve: "(\d\d)".*?lista: \[(.*?)\] \}', s, re.S):
        ab, cve = m.group(1), m.group(2)
        for r in re.finditer(r'\["(\d{3})","([^"]+)"((?:,\d+)*)\]', m.group(3)):
            ing = r.group(3).split(',')[1] if r.group(3) else None
            mun.append([cve + r.group(1), r.group(2), nombres.get(ab, ab), round(int(ing) / 1e6, 1) if ing else None])
    return out, mun


def _pendientes():
    import pendientes
    out = []
    for x in pendientes.recolectar():
        out.append({'t': 'pendiente', 'tit': limpio(x['que']), 'txt': '',
                    # ap: las paginas donde aparece; la nota del Periodista dice lo que falta en la pagina de la respuesta.
                    'pend': {'pq': limpio(x['porque']), 'quien': x['responsable'], 'donde': x['enlace'], 'donde_tx': x['enlace_txt'], 'id': x['id'],
                             'ap': sorted({a[0].split('#')[0] for a in x.get('aparece') or []})},
                    'ir': ['pendientes.html#' + x['id'], 'Registro de pendientes'],
                    'k': limpio(x['tema']) + ' falta pendiente'})
    return out


# Palabras con que la gente pide una pagina sin decir su nombre (24-10-2026:
# «¿cómo apoyo a la plataforma?» debe llevar a Donaciones y a Servicios, que
# son las dos vias para sostenerla desde que se retiro el Pase).
PAGINA_K = {
    'index.html': ' sistema civico de fiscalizacion plataforma',
    'donaciones.html': ' apoyar apoyo sostener sostenerla donar donativo aportar ayudar plataforma pase civico auditor',
    'servicios.html': ' prevenir prevencion fraude lavado pld antilavado temporada electoral candidatura candidaturas campana radiografia entrega recepcion contratar contrato medida servicio servicios investigacion encargo cotizacion suscripcion creditos sostener plataforma despacho despachos contador contadores abogado abogados cumplimiento taller talleres debida diligencia vigia proveedores perfil',
    'comunidad.html': ' participa participar reportar denunciar error corregir proponer tema',
    'informes-documentar-para-sancionar.html': ' sancion sancionar sanciones castigo impunidad responsabilidad administrativa falta grave desvio abuso de funciones desacato ipra expediente matrices irregularidad',
    'derecho-de-replica.html': ' replica rectificacion aclaracion aclarar corregir me aludieron me mencionaron me nombraron nombran difamacion inexacto falso agravio prensa periodistas personas privadas responder',
    'aviso-de-privacidad.html': ' privacidad datos personales mis datos guardan guardas cookies rastreo analitica borrar derechos arco'
                                ' protegen proteger proteccion seguridad seguro fuga fugas filtracion vulneracion hackeo robo de datos cifrado',
}


def migas_de(s):
    """Las migas de una pagina generada, sin Inicio: «Enciclopedia › Números › …»."""
    m = re.search(r'<nav class="apartado-migas".*?</nav>', s, re.S)
    if not m:
        return ''
    partes = [limpio(x) for x in re.findall(r'<(?:a|span)\b[^>]*>(.*?)</(?:a|span)>', m.group(0))]
    return ' › '.join(x for x in partes if x and x != '›')


def enciclopedia_de(n, s):
    """{'e': 1, 'm': modo} si la pagina es de la Enciclopedia; {} si no."""
    import modos
    mg = migas_de(s)
    if not modos.es_enciclopedia(n, mg):
        return {}
    return {'e': 1, 'm': modos.modo_pagina(n, mg)}


def _paginas():
    """Cada pagina de la plataforma, por su titulo y su descripcion: para las
    preguntas de «¿donde encuentro...?»."""
    out = []
    for p in sorted(glob.glob(os.path.join(RAIZ, '*.html'))):
        n = os.path.basename(p)
        # Las notas «Al momento» con página propia (para buscadores, 31-10-2026) ya
        # están en el chat como columnas: su página no compite con su ficha.
        # Las páginas propias del Planisferio son reflejos de la Enciclopedia
        # (planisferio_espejo.py): el chat contesta con la original.
        # La portada de acceso es la puerta, no una respuesta (Ronda 6: su «¿Qué es Auditavisión?» le ganaba a la portada).
        if n in (ARCHIVO, DICTAMEN, 'canjea-tu-codigo.html', 'administracion-codigos.html') or n.startswith('noticias-al-momento-') or n.startswith('planisferio-ficha-'):
            continue
        s = open(p, encoding='utf-8').read()
        if 'http-equiv="refresh"' in s or 'name="robots" content="noindex' in s:
            continue
        t = re.search(r'<title>(.*?)</title>', s, re.S)
        m = re.search(r'<meta name="description" content="(.*?)"', s, re.S)
        if not t or not m:
            continue
        tit = limpio(t.group(1)).split(' · ')[0].split(' | ')[0]
        if n == 'index.html':
            # «Auditavisión», a secas: si no, «¿Qué es Auditavisión?» se iba a Auditavisión Noticias (29-10-2026).
            tit = tit.split(' — ')[0]
        # Las paginas de la Enciclopedia llevan su modo (29-10-2026): el chat
        # las ofrece en «En la Enciclopedia», primero las del modo elegido.
        enc = enciclopedia_de(n, s)
        out.append(dict({'t': 'pagina', 'tit': tit, 'txt': limpio(m.group(1)), 'ir': [n, tit],
                         'k': n[:-5].replace('-', ' ') + PAGINA_K.get(n, '')}, **enc))
        # Cada seccion con titulo propio: lleva al lugar exacto de la pagina.
        vistos = set()
        for h in re.finditer(r'<h([23])[^>]*\bid="([^"]+)"[^>]*>(.*?)</h\1>', s, re.S):
            # La ventana de «Cuéntanos lo que viste» (ids pt*) se repite en todas las paginas.
            if 'sr-only' in h.group(3) or h.group(2).startswith('pt'):
                continue
            ht = limpio(h.group(3))
            if len(ht) < 4 or ht in vistos or ht == tit:
                continue
            vistos.add(ht)
            resto = s[h.end():h.end() + 60000]
            sig = re.search(r'<h2[^>]*\bid="|<footer|class="herr-mod-nav|class="herr-otras', resto)
            cuerpo = limpio(re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', ' ', resto[:sig.start()] if sig else resto, flags=re.S))[:6000]
            # Solo las palabras distintas: la busqueda no necesita el orden y la base pesa menos.
            unicas = []
            for w in re.findall(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{3,}', cuerpo):
                if w.lower() not in unicas:
                    unicas.append(w.lower())
            cuerpo = ' '.join(unicas)
            pm = re.search(r'<p[^>]*>(.*?)</p>', resto, re.S)
            tx = limpio(pm.group(1)) if pm else ''
            if len(tx) > 420:
                tx = tx[:420].rsplit(' ', 1)[0] + '…'
            # k lleva el texto de toda la seccion: se busca en el, se muestra el primer parrafo.
            out.append(dict({'t': 'seccion', 'tit': ht, 'txt': tx, 'ir': ['%s#%s' % (n, h.group(2)), tit], 'k': tit + ' ' + cuerpo}, **enc))
    return out


def _charla(d):
    """Los datos con que el bot conversa (pedido del autor, 23-10-2026: «que
    funcione literalmente como un chat»): cada cifra en numero, con su estado
    y su fuente, para que asistente-charla.js pueda ordenar, comparar y
    sacar porcentajes sin escribir ninguna cifra propia. Los municipios no
    van aqui: la pagina carga municipios-efipem.js."""
    refs = {r['id']: r for r in d['referencias_legales']}
    FE = d['fiscalEntidades']
    C = FE['campos']
    E = d['estados']

    def fu(tx, rid=None, url=None):
        return {'tx': limpio(tx), 'url': url or (refs.get(rid) or {}).get('url')}
    sin = C['dep'].get('sinFuente', [])
    import insp_radar
    rad = insp_radar.datos(d['cuenta_publica_asf'])
    import asistente_legislativo as al
    cg = al.congresos_estados(d)
    import gestion_judicial as gj
    pj = gj.judiciales_estados(d)
    fj = lambda donde: fu('INEGI, Censo Nacional de Impartición de Justicia Federal y Estatal 2025, reporte de resultados, ' + donde, 'ref-inegi-cnijfe2025-rr')
    # m: metrica -> nombre, unidad, estado, fuente, si se suma entre estados,
    # y si «mas» es peor (para «el peor» y «el mejor»).
    met = {
        'deuda': {'n': 'deuda pública', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'peor': 'max',
                  'fu': fu(sorted(set(e['deudaFuente'] for e in E), key=len)[0], 'ref-shcp-alertas')},
        'ild': {'n': 'deuda entre ingresos de libre disposición', 'u': 'pct', 'e': 'oficial', 'peor': 'max',
                'fu': fu(sorted(set(e['deudaFuente'] for e in E), key=len)[0], 'ref-shcp-alertas')},
        # Los otros dos indicadores del Sistema de Alertas (03-11-2026, los
        # pinta el Planisferio en su dimensión de deuda).
        'sd': {'n': 'pago de la deuda y obligaciones entre ingresos de libre disposición', 'u': 'pct', 'e': 'oficial', 'peor': 'max',
               'fu': fu(sorted(set(e['deudaFuente'] for e in E), key=len)[0], 'ref-shcp-alertas')},
        'ocp': {'n': 'deudas de corto plazo, con proveedores y contratistas, menos lo que tiene en caja, entre ingresos totales', 'u': 'pct', 'e': 'oficial', 'peor': 'max',
                'fu': fu(sorted(set(e['deudaFuente'] for e in E), key=len)[0], 'ref-shcp-alertas')},
        'asf': {'n': 'monto por aclarar ante la ASF (Cuenta Pública 2024)', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'peor': 'max',
                'fu': fu(E[0]['asfFuente'], 'ref-asf-mdb2024')},
        'aud': {'n': 'auditorías de la ASF (Cuenta Pública 2024)', 'u': 'ent', 'e': 'oficial', 'suma': 1,
                'fu': fu(E[0]['asfFuente'], 'ref-asf-mdb2024')},
        'radar': {'n': 'pesos por aclarar de cada $100 que revisó la ASF (gobierno, municipios y otros entes del estado)', 'u': 'pesos2', 'e': 'derivado', 'peor': 'max',
                  'fu': fu(E[0]['asfFuente'], 'ref-asf-mdb2024'), 'op': 'monto por aclarar ÷ monto auditado × 100', 'prom': round(rad['prom'], 2)},
        'gasto': {'n': 'lo que recibe en 2026 por los Ramos 28 y 33', 'u': 'mdp', 'e': 'derivado', 'suma': 1,
                  'fu': fu('Acuerdos de distribución de los Ramos 28 y 33 (DOF 12-12-2025 y 09-07-2026)', 'ref-dof-distribucion-2026'),
                  'op': 'Ramo 28 + Ramo 33 de la entidad'},
        'r28': {'n': 'participaciones (Ramo 28) de 2026', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'fu': fu(C['ramo28']['fuente'], C['ramo28']['ref'])},
        'r33': {'n': 'aportaciones (Ramo 33) de 2026', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'fu': fu(C['ramo33']['fuente'], C['ramo33']['ref'])},
        'pc': {'n': 'Ramos 28 y 33 por habitante en 2026', 'u': 'pesos', 'e': 'derivado',
               'fu': fu('Acuerdos de distribución (DOF) y población del CONAPO a mitad de 2026', url=C['pc']['url']),
               'op': '(Ramo 28 + Ramo 33) ÷ población del CONAPO'},
        'dep': {'n': 'dependencia de la Federación en 2024', 'u': 'pct', 'e': 'derivado', 'peor': 'max',
                'fu': fu('INEGI, Estadística de Finanzas Públicas Estatales (EFIPEM) 2024', C['dep']['ref']),
                'op': '(participaciones + aportaciones) ÷ ingresos de 2024 sin deuda × 100', 'sin': sin, 'pend': 'entidades-' + '-'.join(sin).lower()},
        'propia': {'n': 'lo que recaudó por su cuenta en 2024', 'u': 'mdp', 'e': 'derivado', 'suma': 1, 'peor': 'min',
                   'fu': fu('INEGI, Estadística de Finanzas Públicas Estatales (EFIPEM) 2024', C['recaudacionPropia']['ref']),
                   'op': 'impuestos + cuotas de seguridad social + contribuciones de mejoras + derechos + productos + aprovechamientos', 'sin': sin,
                   'pend': 'entidades-' + '-'.join(sin).lower()},
        # La inversión del gobierno del estado (03-11-2026, dimensión del
        # Planisferio): las dos vías no se suman.
        'inv': {'n': 'obra que hizo el gobierno del estado en 2024 (su capítulo de inversión pública)', 'u': 'mdp', 'e': 'oficial', 'suma': 1,
                'fu': fu('INEGI, Estadística de Finanzas Públicas Estatales (EFIPEM) 2024, capítulo «Inversión pública»', C['invPub']['ref']),
                'sin': C['invPub']['sinFuente'], 'pend': 'entidades-' + '-'.join(C['invPub']['sinFuente']).lower()},
        'invt': {'n': 'lo que el gobierno del estado les pasó a sus organismos de obra en 2024', 'u': 'mdp', 'e': 'oficial', 'suma': 1,
                 'fu': fu('INEGI, Estadística de Finanzas Públicas Estatales (EFIPEM) 2024, subpartida «Instituciones y programas de infraestructura»', C['invInfra']['ref']),
                 'sin': C['invInfra']['sinFuente'], 'pend': 'entidades-' + '-'.join(C['invInfra']['sinFuente']).lower()},
        # Los 32 congresos locales (03-11-2026, dimensión legislativa del
        # Planisferio): INEGI, CNPLE 2025, y el tope del art. 116, fr. II.
        'cong': {'n': 'lo que gastó su congreso en 2024', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'peor': 'max',
                 'fu': fu('INEGI, Censo Nacional de Poderes Legislativos Estatales 2025, gasto ejercido en 2024 por congreso, p. 11', 'ref-inegi-cnple2025')},
        'congx': {'n': 'gasto de su congreso por curul en 2024', 'u': 'mdp', 'e': 'derivado', 'peor': 'max',
                  'fu': fu('INEGI, Censo Nacional de Poderes Legislativos Estatales 2025 (p. 11 y tabla 8)', 'ref-inegi-cnple2025'),
                  'op': 'gasto ejercido del congreso en 2024 ÷ personas legisladoras en activo'},
        'congp': {'n': 'gasto de su congreso frente al egreso del gobierno del estado en 2024', 'u': 'pct2', 'e': 'derivado', 'peor': 'max',
                  'fu': fu('INEGI, Censo Nacional de Poderes Legislativos Estatales 2025, p. 11, y finanzas públicas estatales 2024', 'ref-inegi-cnple2025'),
                  'op': 'gasto del congreso en 2024 ÷ total de egresos del gobierno del estado en 2024 × 100', 'tope': al.TOPE_116,
                  'sin': [a for a, c in cg.items() if c['p'] is None], 'pend': 'entidades-' + '-'.join(a for a, c in cg.items() if c['p'] is None).lower()},
        'congn': {'n': 'personas legisladoras de su congreso', 'u': 'ent', 'e': 'oficial', 'suma': 1,
                  'fu': fu('INEGI, Censo Nacional de Poderes Legislativos Estatales 2025, tabla 8', 'ref-inegi-cnple2025')},
        # Lo que trabajó cada congreso local (12-11-2026): tabla 20 del mismo censo.
        'congi': {'n': 'iniciativas presentadas en su congreso (primer año de su legislatura)', 'u': 'ent', 'e': 'oficial', 'suma': 1,
                  'fu': fu(al.CNPLE_INI['tx'], 'ref-inegi-cnple2025')},
        'congd': {'n': 'iniciativas que su congreso dictaminó en el mismo periodo en que se presentaron', 'u': 'ent', 'e': 'derivado', 'suma': 1,
                  'fu': fu(al.CNPLE_INI['tx'], 'ref-inegi-cnple2025'),
                  'op': 'aprobadas o procedentes + en dictamen + desechadas o improcedentes, como las cuenta el INEGI'},
        # Los 32 poderes judiciales estatales (03-11-2026, dimensión judicial
        # del Planisferio): INEGI, CNIJF-E 2025, primera instancia.
        'pjg': {'n': 'lo que ejerció su Poder Judicial en 2024', 'u': 'mdp', 'e': 'oficial', 'suma': 1, 'peor': 'max', 'fu': fj('gráfica 7, p. 14')},
        'pjc': {'n': 'asuntos que concluyó su Poder Judicial de cada 100 que le entraron en 2024', 'u': 'pct', 'e': 'derivado', 'peor': 'min',
                'fu': fj('tabla 23, p. 39'), 'op': 'asuntos concluidos ÷ asuntos ingresados en primera instancia × 100'},
        'pja': {'n': 'lo que ejerció su Poder Judicial por asunto concluido en 2024', 'u': 'pesos', 'e': 'derivado', 'peor': 'max',
                'fu': fj('gráfica 7, p. 14, y tabla 23, p. 39'), 'op': 'presupuesto ejercido en 2024 ÷ asuntos concluidos en primera instancia'},
        'pjr': {'n': 'causas penales pendientes de concluir en su Poder Judicial al cierre de 2024', 'u': 'ent', 'e': 'oficial', 'suma': 1, 'peor': 'max',
                'fu': fj('tabla 25, p. 45')},
        'pjj': {'n': 'personas juzgadoras de su Poder Judicial', 'u': 'ent', 'e': 'oficial', 'suma': 1, 'fu': fj('tabla 6, p. 12')},
        'pob': {'n': 'habitantes a mitad de 2026', 'u': 'gente', 'e': 'derivado', 'suma': 1,
                'fu': fu('CONAPO, proyecciones de población 2020-2070', url=C['pob']['url'])},
    }
    edo = []
    for e in E:
        r = rad['est'].get(e['abbr'])
        x = {'a': e['abbr'], 'n': e['name'], 'deuda': e.get('deuda'), 'ild': e.get('deudaIld'), 'sem': e.get('semaforoDeuda'),
             'sd': e.get('deudaSd'), 'ocp': e.get('deudaOcp'),
             'asf': e.get('asfMontoObservado'), 'aud': e.get('asfAuditorias'), 'radar': round(r['v'][0], 2) if r else None,
             'gasto': e['gasto'], 'r28': e['ramo28'], 'r33': e['ramo33'], 'pc': e['pc'], 'pob': e.get('pobPersonas'),
             'inv': e.get('invPub'), 'invt': e.get('invInfra'), 'egr': e.get('egr2024'),
             'cong': cg[e['abbr']]['g'], 'congx': cg[e['abbr']]['x'], 'congp': cg[e['abbr']]['p'], 'congn': cg[e['abbr']]['n'], 'congi': cg[e['abbr']]['ini'], 'congd': cg[e['abbr']]['idic'], 'congdp': cg[e['abbr']]['idp'], 'congia': cg[e['abbr']]['iapr'],
             'pjg': pj[e['abbr']]['g'], 'pjc': pj[e['abbr']]['c100'], 'pja': pj[e['abbr']]['xa'], 'pjr': pj[e['abbr']]['p'], 'pjj': pj[e['abbr']]['j']}
        for k in ('dep', 'propia'):
            x[k] = None if e['abbr'] in sin else e[{'dep': 'dep', 'propia': 'recaudacionPropia'}[k]]
        edo.append(x)

    # Lo que gana cada cargo, contra el salario minimo.
    cs = d['comparador_salarial']
    cargos = []
    for c in cs['cargos']:
        fx = cs['fuentes'].get(c['fuente'], {})
        cargos.append({'id': c['id'], 'n': c['cargo'], 'min': c['mensual'].get('min'), 'max': c['mensual']['max'], 'e': c['mensualEstado'],
                       'anual': c['anual'], 'ea': c['anualEstado'], 'op': limpio(c.get('anualOperacion')),
                       'fu': {'tx': limpio(fx.get('corto', c['fuente'])), 'url': fx.get('url')}})
    sm = d['calculadora_civica']['parametros']['salario_minimo']
    smin = {'dia': sm['general'], 'mes': sm['mensual_general'], 'fu': fu(sm['fuente'], 'ref-conasami2026')}

    # Las administraciones, de 1989 a la fecha (las mismas cifras con que se
    # expide su estado de cuenta).
    s = open(os.path.join(RAIZ, EXPIDE), encoding='utf-8').read()
    D = json.loads(re.search(r'id="rdDatos">(.*?)</script>', s, re.S).group(1))
    claves = ('ingresos_pib', 'gasto_pib', 'inversion_pib', 'costo_financiero_pib', 'costo_financiero_mdp', 'deuda_ini', 'deuda_fin',
              'deuda_cambio', 'asf_aud', 'asf_acl', 'asf_rec', 'ingresos_mdp', 'inversion_mdp', 'gasto_mdp', 'deuda_seg')
    adm = []
    for a in D['admins']:
        V = D['valores'].get(a['id'], {})
        v = {}
        for k in claves:
            x = V.get(k)
            # Sin cifra completa: lo que falta y por qué (y la suma parcial, si la hay).
            if x and x.get('v') is None and (x.get('pend') or x.get('na')):
                v[k] = {'v': None, 'na': limpio(x.get('pend') or x.get('na')), 'pid': x.get('pid')}
                x = x.get('parcial')
                if x and x.get('v') is not None:
                    g = D['fuentes'].get((x.get('f') or [None])[0]) or {}
                    v[k]['parcial'] = {'v': x['v'], 'e': x.get('est') or 'derivado', 'op': limpio(x.get('op')), 'ys': x.get('ys'), 'fu': {'tx': g.get('corto', ''), 'url': g.get('url')},
                                       'hoy': {'v': x['alt']['hoy']['v'], 'op': limpio(x['alt']['hoy'].get('op'))} if (x.get('alt') or {}).get('hoy') else None}
                continue
            if x and x.get('v') is not None:
                g = D['fuentes'].get((x.get('f') or [None])[0]) or {}
                v[k] = {'v': x['v'], 'e': x.get('est') or 'oficial', 'op': limpio(x.get('op')), 'fu': {'tx': g.get('corto', ''), 'url': g.get('url')}}
                if x.get('nota'):
                    v[k]['nota'] = limpio(x['nota'])
                # La misma suma en pesos de hoy, en dólares y en euros (el Radar).
                for m, z in (x.get('alt') or {}).items():
                    if isinstance(z, dict) and z.get('v') is not None:
                        v[k][m] = {'v': z['v'], 'op': limpio(z.get('op'))}
        adm.append({'id': a['id'], 'n': a['n'], 'c': a['c'], 'ini': a['ini'], 'a': a['a'], 'curso': a.get('curso'), 'aviso': limpio(a.get('aviso')), 'v': v})
    admet = {k: {'n': D['metricas'][k]['tit'], 'u': D['metricas'][k]['u']} for k in claves}
    import insp_nota
    import puntos_ciegos
    nota = {'cat': insp_nota.catalogo_lector(d), 'fiscal': insp_nota.FISCAL, 'temas': insp_nota._temas(), 'pagina': insp_nota.PAGINA,
            'ciegos': puntos_ciegos.datos(), 'ciegos_pag': puntos_ciegos.PAGINA}
    # Las cifras de la pestaña Números (23-10-2026): ingresos, gasto, ramos,
    # gasto federalizado, Poderes, Paquete 2027 y Cuenta Pública.
    import asistente_numeros
    num = asistente_numeros.datos(d)
    # Las de la pestaña Datos (23-10-2026): medio ambiente, basura, Ramo 16,
    # la ASF en la Cuenta Pública, el peso en el tiempo y las descargas.
    import asistente_datos
    # El Poder Legislativo y las elecciones (23-10-2026), cotejados contra la
    # Constitución, la LGIPE, el INE y el INEGI; la Enciclopedia solo guió los temas.
    import asistente_legislativo
    # El Poder Judicial (23-10-2026), cotejado contra la Constitución, los
    # acuerdos del INE, el Manual de remuneraciones y el PEF 2026.
    import asistente_judicial
    # «Documentar para sancionar», el informe especial de la ASF (27-10-2026):
    # de la irregularidad a la sanción, cotejado con la LGRA y la LFRCF.
    import informe_sancion
    # Salud pública, auditoría de gestión (27-10-2026): IMSS, ISSSTE e IMSS-Bienestar.
    import gestion_salud
    import gestion_ambiental
    import nepotismo
    return {'nota': nota, 'met': met, 'edo': edo, 'cargos': cargos, 'smin': smin, 'adm': adm, 'admet': admet, 'expide': EXPIDE,
            'mapa': 'numeros-mapa-del-gasto-federalizado.html', 'num': num, 'datos': asistente_datos.datos(d, num, D),
            'leg': asistente_legislativo.legislativo(), 'jud': asistente_judicial.judicial(d),
            # Los servicios (servicios_fichas.py) con quién puede pedirlos y los datos de la capa de cada modo (asistente_servicios.py, 19-11-2026).
            'san': informe_sancion.bot(__import__('asistente_servicios').enriquece(__import__('territorio_modulos').temas_bot(d))), 'sal': gestion_salud.salud(d), 'amg': gestion_ambiental.temas(d), 'apu': __import__('administracion_publica').chat(d), 'soc': __import__('dimension_social').chat(d), 'viv': __import__('cc_predial').chat_shf(),
            # El padrón del SAT, las donatarias y las asociaciones religiosas (padron_sat.py, 19-11-2026).
            'pad': __import__('padron_sat').chat(d),
            # La base fiscal 2026-2027 (fiscal_temas.py, Ronda 39): ninguna cifra se escribe aquí, todas salen de docs/fiscal-2027/.
            # Ronda 41: `calc` son los datos del simulador y el fundamento de cada cuenta que el chat hace al vuelo (fiscal_calculo.py).
            'fis': dict(__import__('fiscal_temas').chat(), calc=__import__('fiscal_calculo').chat()),
            # La ley antilavado (pld_simulador.py, Ronda 55): umbrales, multas y estructura, de docs/pld-2027/; «Saber más» abre el módulo del simulador.
            'pld': __import__('pld_simulador').chat(),
            # El fraude, la pregunta general (fraude.py, Ronda 57): cuatro cifras, las dos mediciones, la ley, qué hacer y lo que falta.
            'fra': __import__('fraude').chat(),
            # Ronda 97: el buscador de artículos (cada uno con la cita de su base) y las respuestas de compliance y requisitos fiscales (fundamentos.py).
            'fun': __import__('fundamentos').chat(),
            # Ronda 64: por qué preguntarle al Auditor y no a una IA general (diferencia.py): respuesta de la plataforma, sin ficha.
            'dif': __import__('diferencia').chat(),
            # Ronda 99H: la Evaluación Territorial de Inversión y Desarrollo (territorial.py): la expresión, el recordatorio antilavado y su pendiente.
            'ter': __import__('territorial').chat(),
            # Ronda 99I: lo que se elige en cada entidad (dimension_electoral.py), para «¿qué se elige en Jalisco?».
            'ele': __import__('dimension_electoral').chat(d['estados']),
            # Ronda 99M: el empleo y la informalidad de cada entidad (dimension_laboral.py, ENOE del INEGI).
            'lab': __import__('dimension_laboral').chat(d['estados']),
            # Ronda 101: el rezago educativo y el Rezago Social de cada entidad (dimension_educacion.py).
            'edu': __import__('dimension_educacion').chat(d['estados']),
            # Ronda 102: la actividad económica de cada entidad (dimension_economia.py, ITAEE del INEGI).
            'eco': __import__('dimension_economia').chat(d['estados']),
            # Ronda 64: el Auditor contesta sobre la propia plataforma (negocio, guía, independencia y privacidad).
            'ide': __import__('identidad_auditor').chat(),
            # Ronda 59: la respuesta de despacho de los demás temas troncales (troncales.py) y el seguimiento contextual por tema y por modo.
            'tro': {k: v for k, v in __import__('troncales').chat(d, num).items() if k != '_base'}, 'sig': __import__('troncales').sigue(),
            # Los rangos del semáforo del Sistema de Alertas, con sus Acuerdos del DOF (sistema_alertas.py, Ronda 14).
            'sda': __import__('sistema_alertas').visual(), 'sdaR': __import__('sistema_alertas').chat(),
            # Nepotismo y cargos publicos (28-10-2026): la tabla de la calculadora.
            'nep': nepotismo.bot(),
            # Contratos × lista 69-B × ASF (04-11-2026): el hallazgo o el antecedente, y su sección.
            'cru': __import__('cruce_contratos').bot(),
            # La memoria de promesas (01-11-2026): promesa → Presupuesto → Cuenta Pública → ASF.
            'prom': __import__('promesas').datos(),
            # Agenda del erario de Noticias (28-10-2026): las fechas que fija la ley.
            'agenda': __import__('noticias').AGENDA,
            # Las aplicaciones del chat son servicios (19-11-2026): qué servicio aprovecha cada página.
            'srv': _servicios_chat(),
            # Ronda 56 (01-12-2026): el portal de cada herramienta en el Modo Inspector (servicios_planes.PORTAL):
            # {página: [servicio, nombre del servicio, clase ('sim' o 'rev'), nombre de la herramienta]}. Lo que gasta
            # lo lee el navegador de tokens.js: aquí no va un número.
            'port': _portal_chat(),
            # Cada servicio, para el capítulo «el servicio» del dictamen (19-11-2026): ícono, nombre y forma de cobro. Nunca un monto.
            'srvs': {x[0]: [x[1], x[2], __import__('apartados').COBRO[x[0]]] for x in __import__('apartados').SERVICIOS}}


def _portal_chat():
    import apartados
    import servicios_planes as sp
    nom = {x[0]: x[2] for x in apartados.SERVICIOS}
    tit = apartados.herr_titulos()
    return {pg: [sid, nom[sid], clase, tit[pg]] for pg, (sid, clase) in sorted(sp.PORTAL.items())}


def _servicios_chat():
    import apartados
    import servicios_fichas
    return servicios_fichas.mapa_chat(apartados.SERVICIOS, apartados.COBRO)


def _inspector():
    """Las ocho aplicaciones del Modo Inspector, para usarlas desde el chat
    (pedido del autor, 24-10-2026). asistente.js las reconoce por su nombre
    o por lo que el lector trae (un RFC, un folio, una liga, un ente, un
    caso) y las abre en un marco de la respuesta; la lista negra del SAT la
    contesta el chat mismo, con las situaciones que define insp_efos.py."""
    import apartados
    import insp_efos
    h = next(x for x in apartados.HERRAMIENTAS if x[1] == 'inspector')
    apps = [{'id': t[0], 'k': i + 1, 'ico': t[1], 'n': t[2], 'frase': t[3], 'desc': limpio(t[4]),
             'url': apartados.modulo_archivo(h[0], t[0])} for i, t in enumerate(h[7])]
    for a in apps:
        if not os.path.exists(os.path.join(RAIZ, a['url'])):
            raise SystemExit('asistente.py: la aplicacion %s no tiene pagina (%s)' % (a['id'], a['url']))
    sit = {k: {'t': nom if k != 'S' else 'Sentencia favorable', 'i': ico, 'corto': corto, 'txt': txt}
           for k, nom, cl, ico, corto, txt in insp_efos.SITUACIONES}
    return {'apps': apps, 'pagina': h[0], 'sat': sit}


# Cómo se dice en la calle cada aplicación de Costo Ambiental y de la
# Calculadora Cívica (24-10-2026): el chat la reconoce por su nombre o por
# estas frases, sin acentos. Las que no traen frase solo entran por su nombre.
ALIAS_APPS = {
    'amticket': ['estado de cuenta ambiental', 'ticket ambiental'],
    'amreloj': ['reloj del dano ambiental', 'reloj ambiental', 'reloj y el ano'],
    'ampib': ['crecimiento es real', 'pib que no alcanza', 'pib ecologico', 'pib verde'],
    'aminversion': ['simulador de inversion ambiental', 'inversion ambiental'],
    'amauditor': ['auditor ambiental', 'organo por organo'],
    'herramienta-ambiente-crisis.html': ['crisis ambientales', 'crisis ambiental'],
    'ccticket': ['estado de cuenta civico', 'ticket civico', 'calcula mi isr', 'calcular mi isr'],
    'cccompara': ['tu contra ellos', 'yo contra ellos'],
    'ccreloj': ['reloj de la deuda'],
    'ccinmueble': ['vendo mi casa', 'vender mi casa', 'venta de mi casa', 'vendo un terreno', 'vender un terreno', 'venta de un inmueble', 'vender un inmueble', 'isr por la venta', 'isr de la venta', 'enajenacion de inmuebles', 'simulador de venta'],
    'ccbolsa': ['vendo acciones', 'vender acciones', 'venta de acciones', 'vendi acciones', 'acciones en bolsa', 'ganancia en bolsa', 'ganancias en bolsa', 'isr de mis acciones', 'isr por acciones', 'isr de dividendos', 'isr por dividendos', 'retencion de dividendos', 'mis dividendos', 'invierto en la bolsa', 'inversion en bolsa'],
    'inspconservacion': ['hasta cuando guardo', 'hasta cuando debo guardar', 'hasta cuando se guarda', 'cuanto tiempo guardo', 'cuanto tiempo debo guardar',
                         'cuanto tiempo se guarda', 'cuantos anos guardo', 'cuantos anos debo guardar', 'cuantos anos se guarda', 'conservar mis facturas',
                         'conservar la contabilidad', 'conservacion de documentos', 'conservacion de la contabilidad', 'calendario de conservacion',
                         'plazo de conservacion', 'destruir mis papeles', 'tirar mis papeles', 'destruir documentos', 'depurar el archivo'],
    'inspcumplimiento': ['autodiagnostico', 'cumples con tus papeles', 'cumplo con mis papeles', 'cumplo con la ley', 'estoy cumpliendo',
                         'que me falta para cumplir', 'checklist de cumplimiento', 'lista de cumplimiento', 'diagnostico de cumplimiento',
                         'cumplimiento documental', 'cumplo con la lfpdppp', 'cumplo con datos personales'],
    'insppatrimonial': ['evolucion patrimonial', 'declaracion patrimonial', 'declaraciones patrimoniales', 'declaracion de intereses', 'declaraciones de intereses',
                        'declaranet', 'situacion patrimonial', 'patrimonio de un funcionario', 'patrimonio de un servidor publico', 'analizador patrimonial',
                        'patrimonio declarado'],
    'inspriesgos': ['matriz de riesgos documentales', 'mapa de riesgos documentales', 'riesgos documentales', 'riesgos de mis papeles',
                    'por donde empiezo a cumplir', 'que atiendo primero', 'priorizar el cumplimiento'],
    'cclaboral': ['finiquito', 'liquidacion laboral', 'mi liquidacion', 'me corrieron', 'me despidieron', 'me van a correr', 'me quieren correr',
                  'despido injustificado', 'renuncie', 'voy a renunciar', 'quiero renunciar', 'si renuncio', 'prima de antiguedad',
                  'aguinaldo proporcional', 'vacaciones proporcionales', 'indemnizacion por despido', 'simulador laboral', 'cuanto me toca de liquidacion',
                  'salarios caidos', 'salarios vencidos', 'cuanto me toca de utilidades', 'cuanto me toca de ptu', 'mi reparto de utilidades',
                  'calcula mi ptu', 'finiquito de burocrata', 'liquidacion de burocrata', 'finiquito apartado b',
                  'contrato por tiempo determinado', 'contrato eventual', 'se vencio mi contrato', 'termino mi contrato', 'finiquito eventual',
                  'repartidor de plataforma', 'liquidacion de repartidor', 'finiquito de uber', 'me desactivaron de la plataforma', 'me dieron de baja de la app'],
    'ccpatronal': ['costo patronal', 'costo de una plaza', 'cuesta contratar', 'cuesta una plaza', 'cuesta un empleado', 'cuesta un trabajador',
                   'cuotas patronales', 'carga patronal', 'costo de la nomina', 'cuanto pago de imss por un trabajador', 'calculadora patronal',
                   'cuanto le cuesta a una empresa'],
    'ccpredial': ['predial', 'impuesto predial', 'pago del predial', 'pagar el predial', 'calcula mi predial', 'cuanto pago de predial', 'simulador del predial', 'debo predial', 'adeudo de predial', 'mandamiento de ejecucion', 'requerimiento de pago del predial', 'recargos del predial', 'valor fiscal', 'valor catastral'],
    'simulador-presupuesto.html': ['reparte el presupuesto', 'simulador del presupuesto'],
    'radar-estado-de-cuenta.html': ['estado de cuenta administrativo'],
}


def _apps_de(clave):
    """Las aplicaciones de Costo Ambiental o de la Calculadora Cívica, para
    usarlas desde el chat como las del Modo Inspector y las de Inversión y
    Megaobras (pedido del autor, 24-10-2026). No llevan cifras: solo dicen
    qué hay y dónde, y el chat las abre en un marco de la respuesta."""
    import apartados
    h = next(x for x in apartados.HERRAMIENTAS if x[1] == clave)
    apps = [{'id': t[0], 'k': i + 1, 'ico': t[1], 'n': t[2], 'frase': t[3], 'desc': limpio(t[4]),
             'url': apartados.modulo_archivo(h[0], t[0]), 'al': ALIAS_APPS.get(t[0], [])} for i, t in enumerate(h[7])]
    for a in apps:
        if not os.path.exists(os.path.join(RAIZ, a['url'])):
            raise SystemExit('asistente.py: la aplicacion %s no tiene pagina (%s)' % (a['id'], a['url']))
    # Ronda 87: el nombre de hoy de su portada (el Observatorio Ambiental, la Estación Ciudadana y Patrimonial), para
    # que el chat la abra también por ese nombre. Sale de apartados.herr_titulos(): nunca escrito aquí.
    return {'apps': apps, 'pagina': h[0], 'nombre': h[3], 'ico': h[2], 'tit': apartados.herr_titulos().get(h[0], '')}


OFICIAL = re.compile(r'https?://([\w-]+\.)*(gob\.mx|inegi\.org\.mx|banxico\.org\.mx|ine\.mx|scjn\.gob\.mx|coneval\.org\.mx)/')


def _fuentes_app(url, refs, salto=True):
    """Las fuentes que cita una aplicacion en su pagina y en sus subpaginas
    (pedido del autor, 24-10-2026: el dictamen de lo que se usa en el chat).
    Solo documentos oficiales: las referencias de fuentes-oficiales.html, los
    enlaces a dominios de gobierno y los que trae en sus datos; el dictamen no
    agrega ninguna. Si la pagina remite sus fuentes a una de la Enciclopedia
    («De donde salen… estan en datos-…»), se toman de ahi."""
    raiz = url.split('?')[0].split('#')[0]
    tallo = raiz[:-5]
    pags = [raiz] + sorted(os.path.basename(x) for x in glob.glob(os.path.join(RAIZ, tallo + '-*.html')))
    vistos, fu, remite = set(), [], []

    def suma(tx, href):
        if href in vistos:
            return
        vistos.add(href)
        fu.append({'tx': tx, 'url': href})

    for pg in pags:
        s = open(os.path.join(RAIZ, pg), encoding='utf-8').read()
        s = re.sub(r'<(header|footer|nav)\b.*?</\1>', '', s, flags=re.S)
        for href, tx in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', s, re.S):
            href = html.unescape(href)
            tx = limpio(html.unescape(re.sub(r'<[^>]+>', '', tx)).replace('↗', '').replace('➔', '').strip())
            if tx.startswith('Ver la página'):
                continue  # la fe de erratas del cajon de Comunidad, en todas las paginas
            generico = not tx or re.match(r'^(\[\d+\]|ver\b|aqu[ií]\b|archivo\b|pdf\b)', tx, re.I)
            m = re.match(r'fuentes-oficiales\.html#(ref-[\w-]+)$', href)
            if m and m.group(1) in refs:
                r = refs[m.group(1)]
                cita = limpio(r['cita_apa'])
                if r.get('url'):
                    suma(cita[:117] + '…' if generico and len(cita) > 120 else (cita if generico else tx[:120]), r['url'])
            elif OFICIAL.match(href):
                suma(re.sub(r'^www\.', '', href.split('/')[2]) if generico else (tx if len(tx) <= 120 else tx[:117] + '…'), href)
            elif re.match(r'(datos|numeros|aprende)-[\w-]+\.html$', href.split('#')[0]):
                remite.append(href.split('#')[0])
        for js in re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', s, re.S):
            for tx, href in re.findall(r'"fuente"\s*:\s*"([^"]{4,200})"[^{}]*?"url"\s*:\s*"(https?://[^"]+)"', js):
                if OFICIAL.match(href):
                    suma(limpio(tx)[:120], href)
            for href in re.findall(r'"(https?://[^"]+)"', js):
                host = re.sub(r'^www\.', '', href.split('/')[2])
                if OFICIAL.match(href) and not any(x['tx'] == host for x in fu):
                    suma(host, href)
    if not fu and salto:
        for pg in dict.fromkeys(remite):
            if os.path.exists(os.path.join(RAIZ, pg)):
                for x in _fuentes_app(pg, refs, False):
                    suma(x['tx'], x['url'])
    return fu


def escribir_base():
    import pendientes
    d = pendientes.db()
    # Las columnas de Noticias relevantes (24-10-2026), con sus documentos.
    import asistente_personajes
    # Periodismo en riesgo (29-10-2026): las cifras del Mecanismo de Protección.
    import periodistas
    # Las leyes del dinero en los tres niveles (03-11-2026).
    import leyes_niveles
    fichas = _fichas(d) + asistente_personajes.fichas() + periodistas.fichas() + __import__('fraude').fichas() + leyes_niveles.fichas(d) + __import__('identidad_auditor').fichas() + _pendientes() + _paginas()
    cuenta = {}
    for f in fichas:
        cuenta[f['t']] = cuenta.get(f['t'], 0) + 1
    cuenta['municipio'] = len(_fichas_tecnicas(d)[1])
    # Las investigaciones de Auditoría en imágenes (23-10-2026): aparte de la
    # búsqueda, para contestar la pregunta con que la portada abre el chat.
    import auditorias
    inv = auditorias.bot_fichas()
    cuenta['investigacion'] = len(inv)
    # Los estados de cuenta y los mapas, relojes y simuladores (24-10-2026).
    import asistente_recursos
    dat = _charla(d)
    rec = asistente_recursos.base([(e['a'], e['n']) for e in dat['edo']])
    dat['insp'] = _inspector()
    # Costo Ambiental y la Calculadora Cívica, dentro del chat (24-10-2026).
    dat['amb'] = _apps_de('ambiente')
    dat['calc'] = _apps_de('calculadora')
    # Los regimenes que el chat reconoce en «gano…» (lo calcula la calculadora).
    regs = d['calculadora_civica']['regimenes']
    dat['calc']['reg'] = {r['id']: r['nombre'] for r in regs if not r.get('hereda')}
    dat['calc']['plat'] = {t['id']: t['nombre'] for r in regs for t in r.get('tasas', [])}
    # Los municipios con su predial cotejado (19-11-2026): «¿cuánto pago de predial en
    # Vallarta?» abre el simulador con el municipio ya puesto, antes que su ficha.
    import cc_predial
    import unicodedata
    def _pl(t):
        return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')
    # El nombre corto (lo de antes de « de ») sirve si no es de otro lugar: «san juan» también es San Juan del Río.
    _corto = lambda n: [n.split(' de ')[0]] if ' de ' in n and not n.startswith('san ') else []
    pred = [[m['id'], _pl(m['nombre'])] + _corto(_pl(m['nombre']))
            for m in cc_predial.MUNICIPIOS] + [
        ['vallarta', 'vallarta'], ['tlaquepaque', 'tlaquepaque'], ['zapotlan', 'ciudad guzman', 'zapotlan'], ['tlajomulco', 'tlajomulco'],
        ['cdmx005', 'gustavo a madero', 'gam'], ['cdmx008', 'magdalena contreras']]
    # Homónimos (Ronda 6, 22-11-2026): cada municipio con su entidad, y en qué otras entidades hay uno con el mismo
    # nombre (padrón del INEGI). El chat nunca toma un municipio solo por su nombre sin decir de qué estado es.
    porm = {m['id']: m for m in cc_predial.MUNICIPIOS}
    padron = json.loads(subprocess.run(['node', '-e', 'global.window={};require(%s);var E=window.AUDIT_MUNICIPIOS.ent,o={};'
                                        'Object.keys(E).forEach(function(k){o[k]=E[k].lista.map(function(r){return [r[0],r[1]]})});'
                                        'process.stdout.write(JSON.stringify(o));' % json.dumps(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'municipios-efipem.js'))],
                                       check=True, capture_output=True, text=True).stdout)
    donde = {}
    for e, lista in padron.items():
        for _c, n in lista:
            donde.setdefault(_pl(n), set()).add(e)
    dat['calc']['pred'] = [{'id': r[0], 'e': porm[r[0]]['ent'] if r[0] in porm else 'JAL',
                            'nom': porm[r[0]]['nombre'] if r[0] in porm else r[1].title(),
                            'h': sorted(x for x in donde.get(_pl(porm[r[0]]['nombre']) if r[0] in porm else r[1], ()) if x != (porm[r[0]]['ent'] if r[0] in porm else 'JAL')),
                            'n': r[1:]} for r in pred]
    # Ronda 25 (Semáforo Patrimonial): la clave del INEGI, la ley y el artículo de su tarifa, para decir con qué ley se cobra
    # el predial del municipio elegido (los mismos campos que lee el simulador; ninguna cifra).
    for x in dat['calc']['pred']:
        m = porm.get(x['id'])
        if m:
            x.update({'c': m['cve'], 'ley': m['ley'], 'url': m['url'], 'art': m['art_tarifa']})
    dat['calc']['predEnt'] = {e: n for e, n in cc_predial.ENTIDADES.items()}
    # El nombre corto de un municipio en espera («Ecatepec» por «Ecatepec de Morelos») solo si en todo el padrón lo lleva uno solo.
    cortos = {}
    for _n in donde:
        if ' de ' in _n:
            cortos.setdefault(_n.split(' de ')[0], set()).add(_n)
    _cesp = lambda n: [n.split(' de ')[0]] if ' de ' in n and len(n.split(' de ')[0]) >= 6 and len(cortos.get(n.split(' de ')[0], ())) == 1 \
        and n.split(' de ')[0] not in donde and not n.startswith(('san ', 'santa ', 'santo ', 'villa ', 'valle ')) else []
    dat['calc']['predEsp'] = [{'k': k, 'n': [_pl(w['nombre'])] + _cesp(_pl(w['nombre'])), 'nom': w['nombre'], 'm': w['motivo']}
                              for k, w in cc_predial.ESPERA.items()]
    # El calendario de conservación contesta el plazo en el chat (Ronda 32): las reglas, con su ley y su cita.
    dat['cons'] = __import__('insp_conservacion').chat()
    # Inversión y Megaobras, dentro del chat (24-10-2026): sus obras, sus
    # sexenios, sus cifras y sus cinco aplicaciones.
    import asistente_megaobras
    dat['mo'] = asistente_megaobras.datos(d, dat['datos']['peso'])
    # Los personajes de Noticias relevantes y las búsquedas en internet.
    dat['per'] = asistente_personajes.datos()
    # Los grupos empresariales y sus filiales (17-11-2026).
    dat['gru'] = __import__('empresas_grupos').datos()
    # Las fuentes de cada aplicacion, para su dictamen cuando se usa en el chat.
    refs = {r['id']: r for r in d['referencias_legales']}
    import traslado
    import planisferio
    # Ronda 97: la dimensión del Planisferio de cada herramienta (la misma regla de traslado.py), para la tarjeta del chat.
    dat['dims'] = {x[0]: x[2] for x in planisferio.DIMENSIONES}
    for k in ('insp', 'mo', 'amb', 'calc'):
        for a in dat[k]['apps']:
            fu = _fuentes_app(a['url'], refs)
            a['fu'], a['fun'] = fu[:15], len(fu)
            dm = traslado.dim_de(a['url'])
            if dm:
                if dm not in dat['dims']:
                    raise SystemExit('asistente.py: la herramienta %s va a una dimensión que no existe (%s)' % (a['id'], dm))
                a['dim'] = dm

    # Ronda 98: los temas de despacho que el chat contesta sin ficha (compliance, requisitos fiscales, la ley antilavado y el
    # fraude), como fichas que solo lee el agente lector de auditor-ia. Van aparte, en «agente»: el buscador de la página no
    # las ve, así que ninguna respuesta del chat cambia. Y el catálogo de lo que el agente puede recomendar.
    agente = __import__('fundamentos').fichas_agente()
    __import__('catalogo_agente').escribir()

    js = ('/* Auditavisión · Base de fichas de «Pregúntale al Auditor». La escribe\r\n'
          '   herramientas/asistente.py desde window.AUDIT_DB, el Registro de\r\n'
          '   pendientes y las páginas generadas: no se edita a mano. */\r\n'
          'window.AUDITOR_BASE = ' + json.dumps({'fichas': fichas, 'inv': inv, 'dat': dat, 'rec': rec, 'cuenta': cuenta, 'agente': agente}, ensure_ascii=False, separators=(',', ':')) + ';\r\n')
    open(BASE_JS, 'wb').write(js.encode('utf-8'))
    return cuenta


# Preguntas de ejemplo, dichas como se habla (23-10-2026). Se muestran por
# tandas que van rotando (pedido del autor, 23-10-2026): el orden alterna
# temas para que cada tanda mezcle estados, sueldos, impuestos, Poderes,
# conceptos y verificacion. Desde el 24-10-2026 la primera tanda abre con los
# estados de cuenta y entran los mapas y relojes. Cada una se probo en el chat: solo entran las
# que el Auditor contesta con su dato y su fuente.
EJEMPLOS = [
    ('Dame mi estado de cuenta cívico', '🧾'),
    ('¿Cuánto debe Jalisco?', '🗺️'),
    ('Mi estado de cuenta ambiental', '🌎'),
    ('Estado de cuenta de AMLO', '🏛️'),
    ('¿Cuánta lana le llega a Zapopan?', '🏙️'),
    ('Muéstrame el mapa de la deuda de los estados', '🗺️'),
    ('Estado de cuenta de un diputado', '🏛️'),
    ('¿Cuánto gana un diputado?', '💰'),
    ('¿Quién preside la Suprema Corte?', '⚖️'),
    ('¿Cuánto se recauda de IVA?', '🧾'),
    ('El reloj de la deuda', '⏱️'),
    ('¿Qué es un pliego de observaciones?', '📘'),
    ('Estado de cuenta de un senador', '🏛️'),
    ('¿Es cierto que Jalisco debe 50 mil millones?', '🔎'),
    ('Estado de cuenta de Jalisco', '🗺️'),
    ('¿Cuántos diputados hay?', '🏛️'),
    ('¿Cuánto vale hoy el dólar?', '💱'),
    ('¿Cuánto dejó por aclarar la ASF?', '🔎'),
    ('Estado de cuenta de Zapopan', '🏙️'),
    ('¿Qué es un amparo?', '📘'),
    ('¿Cuánta basura se genera en México?', '🗑️'),
    ('¿Qué estados de cuenta hay?', '🧾'),
    ('¿Qué estado debe más?', '📊'),
    ('¿Cuánto gana un ministro de la Corte?', '💰'),
    ('Estado de cuenta de la Suprema Corte', '⚖️'),
    ('¿En qué se gasta el presupuesto?', '🏛️'),
    ('¿Cuándo es la próxima elección judicial?', '🗳️'),
    ('¿Qué es el Ramo 33?', '📘'),
    ('Estado de cuenta de los presidentes', '🏛️'),
    ('¿Cuánto valen 1,000 pesos de 2000 hoy?', '💱'),
    ('Compara Nuevo León con Jalisco', '⚖️'),
    ('¿Cuánto gana la presidenta?', '💰'),
    ('¿Cuánto se recauda de ISR?', '🧾'),
    ('¿Cuántos senadores hay?', '🏛️'),
    ('¿Cuánto cuesta el daño ambiental?', '🌎'),
    ('El reloj del daño ambiental', '⏱️'),
    ('¿Cuánto es el 16 % de 2,500 millones?', '🧮'),
    ('¿Qué municipio recibe más?', '🏙️'),
    ('¿Cuánto le cuesta al país la Suprema Corte?', '⚖️'),
    ('¿Cuánta deuda dejó AMLO?', '🧾'),
    ('¿Cuándo es la elección de 2027?', '🗳️'),
    ('¿Cuántos circuitos judiciales hay?', '🗺️'),
    ('¿Qué es el Paquete Económico 2027?', '📘'),
    ('¿Cuánto gana un senador?', '💰'),
]
# El Modo Inspector desde el chat (24-10-2026): sus preguntas se intercalan
# desde la segunda tanda, para que cada una traiga una investigación.

for _i, _e in enumerate([('¿Mi proveedor está en la lista negra del SAT?', '🧾'), ('Diagnóstico de Pemex', '🏢'),
                         ('Expediente de Segalmex', '📂'), ('Contrasta una nota', '📰'),
                         ('Verifica un estado de cuenta', '🔏'), ('¿Qué puedo investigar en el Modo Inspector?', '🔍'),
                         ('Quiero pedir una investigación', '🔎')]):
    EJEMPLOS.insert(7 + _i * 7, _e)
# Inversión y Megaobras desde el chat (24-10-2026): también intercaladas,
# desde la segunda tanda, a la mitad de cada una.
for _i, _e in enumerate([('¿Cuánto costó el Tren Maya?', '🚆'), ('¿En qué obras invirtió AMLO?', '🏗️'),
                         ('¿Qué megaobra tiene más sobrecosto?', '📈'), ('¿Cuánto pierde Dos Bocas al año?', '🛢️'),
                         ('Compara el AIFA con el Tren Maya', '⚖️'), ('¿Cuánto han costado las megaobras?', '🏗️'),
                         ('¿Cuánto nos cuesta el FOBAPROA?', '🏦')]):
    EJEMPLOS.insert(12 + _i * 8, _e)
# Noticias relevantes desde el chat (24-10-2026): sus personajes, al final
# de la tercera y la quinta tanda.
for _i, _e in enumerate([('¿Quién es Genaro García Luna?', '📰'), ('Noticias de Elba Esther Gordillo', '📰')]):
    EJEMPLOS.insert(17 + _i * 16, _e)
# Lo que la gente cuenta y la plataforma verifica (28-10-2026, pedido del
# autor: «añade preguntas predeterminadas de estas consideraciones»): los
# testimonios de Verificamos y las auditorías de gestión. La primera entra
# en la primera tanda, después de los estados de cuenta; las demás, una por
# tanda.
EJEMPLOS.insert(3, ('¿Es cierto que con el Seguro Popular se atendieron más de 51 millones?', '🔎'))
for _i, _e in enumerate([('¿Cuánta gente se quedó sin acceso a la salud?', '🩺'), ('¿Qué le observó la ASF al Seguro Popular?', '🏥'),
                         ('¿Es cierto que el ISSSTESON pagó pensiones a personas fallecidas?', '🔎'),
                         ('¿Auditarán las oficinas de los consejeros del INE?', '🗳️'), ('¿Qué pasó con el Seguro Popular?', '🏥'),
                         ('¿Cuántas consultas da el IMSS?', '🩺'), ('¿Cuántos asuntos resuelve el Poder Judicial?', '⚖️'),
                         ('¿Cuántas denuncias atiende la PROFEPA?', '🌎')]):
    EJEMPLOS.insert(9 + _i * 6, _e)
# «Al momento» de Noticias (28-10-2026): la noticia del día entra en la
# primera tanda, al principio, y «noticias de hoy» en la segunda.
EJEMPLOS.insert(0, ('¿Qué pasó con la Modalidad 40 del IMSS?', '⏱️'))
EJEMPLOS.insert(7, ('Noticias de hoy', '📰'))
EJEMPLOS.insert(14, ('¿Mi cuñado puede trabajar en mi oficina?', '👪'))
# El modo Ambientalista (29-10-2026) trae además las suyas: cada pregunta se
# muestra solo en su modo (modo_de), así que estas no estorban en los otros.
EJEMPLOS.extend([('Mapa ambiental de megaobras por estado', '🗺️'), ('¿Es cierto que el Tren Maya contamina?', '🚆'),
                 ('¿Cuánto multa la PROFEPA?', '⚖️'), ('¿Cuánto presupuesto tiene la PROFEPA?', '🌎')])
# Y el modo Periodista, las que muestran su nota (29-10-2026): una obra, un
# concepto y una auditoría, contados con lo que casi nadie cuenta.
EJEMPLOS.extend([('¿Qué pasó con Dos Bocas?', '🛢️'), ('¿Qué es el huachicol fiscal?', '⛽'),
                 ('¿Qué dejó por aclarar la ASF en el Tren Maya?', '🚆')])

# Ronda 58 (02-12-2026): el modo Inspector, con las dudas de contadores e inmobiliarias. Cada una la contesta la base
# (los temas antilavado de pld_simulador.py, los del simulador fiscal y el padrón de contrapartes): ninguna promete lo pendiente.
EJEMPLOS.extend([('¿Desde qué monto la compraventa de un inmueble es Actividad Vulnerable?', '🏠'),
                 ('Soy desarrollador inmobiliario, ¿qué obligaciones antilavado tengo?', '🏢'),
                 ('¿Cuál es el calendario antilavado?', '📅'),
                 ('¿Me conviene el RESICO o actividad empresarial?', '🧮'),
                 ('¿Cómo reviso los RFC de mis proveedores contra la lista 69-B?', '🧾')])



# Los cuatro modos del Auditor (decisión del autor, 29-10-2026): las
# herramientas se mudaron a la Enciclopedia y el Auditor trabaja como sus
# «versiones», igual que un asistente de IA en el que eliges el modelo. El
# modo cambia cómo investiga y cómo contesta, nunca los datos: en los cuatro
# las cifras salen de la misma base, con su fuente y su estado (AGENTS.md §2).
# (id, icono, nombre, lema, qué hace, herramientas cuyas aplicaciones usa,
#  preguntas extra para sus aplicaciones, saludo)
# Ronda 21 (25-11-2026, decisión del autor): el Auditor reúne otra vez sus cuatro modos, con el Inspector primero.
# Ronda 28B (26-11-2026): abre en Ciudadano, el modo de la pregunta sencilla, para que nadie gaste por accidente lo del
# Inspector · Pro en su primera prueba; el Inspector se elige a propósito.
MODO_INICIAL = 'ciudadano'
ORDEN_AUDITOR = ('inspector', 'ciudadano', 'periodista', 'ambientalista')
MODOS = [
    ('inspector', '🔍', 'Inspector', 'La investigación más completa',
     'Toda la base de datos, a fondo: expedientes de la ASF, entes públicos, estados de cuenta, RFC y lista negra del SAT, '
     'nepotismo, contratos y megaobras. Te doy la cifra, la cuenta y todas sus fuentes.',
     ('inspector', 'obras'), (),
     '<p>Estoy en <b>modo Inspector</b>: investigo con toda la base de datos de la plataforma. Pégame un <b>RFC</b>, un <b>folio</b> o la liga de una nota, '
     'pídeme el <b>diagnóstico de un ente</b> («diagnóstico de Pemex»), un <b>expediente de la ASF</b> o la cuenta de una <b>megaobra</b>.</p>'
     '<p>Te contesto con la cifra, la operación y sus documentos. Si quieres el respaldo completo, toca <b>«Generar dictamen»</b>.</p>'),
    # El objetivo del modo, en palabras del autor (29-10-2026): «el reportero
    # se convierte como en un chismoso… información que igual no puede
    # encontrar en cualquier otra parte… aquel que te transmite información
    # privilegiada». Privilegiada por estar enterrada en documentos públicos
    # que casi nadie lee, nunca por ser un rumor (AGENTS.md §2 bis).
    ('periodista', '📰', 'Periodista', 'Lo que casi nadie te cuenta, con documento',
     'Pregúntame por un concepto, una obra, una auditoría o lo que circula en redes, y te lo cuento como periodista: '
     'lo que dice el documento, lo que casi nadie te cuenta (lo que la ASF dejó por aclarar, lo que ninguna dependencia ha publicado), '
     'el ruido y qué consta de él, y lo que sigue. Aquí viven el verificador de notas, las Auditorías en imágenes (cada investigación con su '
     'expediente y tu portafolio) y el Noticiero.',
     (), (('📰', 'Noticias de hoy'), ('🔎', 'Contrasta una nota'), ('📂', 'Expediente de Segalmex'),
          ('👪', 'Nepotismo y parentesco'), ('📰', '¿Quién es Genaro García Luna?'), ('🧾', 'Contratos públicos'),
          ('🏢', 'Empresas contratistas'), ('🏗️', '¿Qué obras no han publicado sus cifras?'), ('🛡️', 'Periodismo en riesgo')),
     '<p>Estoy en <b>modo Periodista</b>: te cuento <b>lo que casi nadie te cuenta</b>. No son rumores: es lo que está enterrado en documentos públicos que casi nadie lee, '
     'como lo que la ASF dejó por aclarar, lo que una dependencia no ha publicado (y quién lo debe) o lo que circula en redes y qué consta de ello.</p>'
     '<p>Pregúntame por un <b>concepto</b> («¿qué es el huachicol fiscal?»), una <b>obra</b> («¿qué pasó con Dos Bocas?»), una <b>auditoría</b> o <b>si es cierto</b> lo que circula, '
     'o pégame la liga de una nota y la <b>verifico contra los documentos oficiales</b>. También te llevo a las <b>Auditorías en imágenes</b>, nuestras investigaciones con su expediente, '
     'y al <b>Noticiero</b>. Una nota de prensa es mi punto de partida, nunca mi fuente, y <b>una acusación no es una condena</b>.</p>'),
    ('ciudadano', '🙋', 'Ciudadano', 'Te lo explico como un amigo',
     'Lo más sencillo: preguntas de todos los días, en corto y con un ejemplo. Cuánto te retienen, cuánto debe tu estado, '
     'qué significa una palabra. Aquí viven tu estado de cuenta y la Calculadora Cívica.',
     ('calculadora',), (),
     '<p>¡Hola! Soy el Auditor y estoy en <b>modo Ciudadano</b>. Pregúntame lo que quieras del dinero público, como se lo preguntarías a un amigo: '
     '<b>cuánto te retienen</b> de tu sueldo, <b>cuánto debe tu estado</b>, <b>cuánta lana le llega a tu municipio</b> o <b>qué significa</b> algún término.</p>'
     '<p>Te contesto en corto y con datos oficiales. Si quieres ir a fondo, toca <b>«Saber más»</b>; y si quieres investigar en serio, cámbiame a otro modo arriba.</p>'),
    ('ambientalista', '🌎', 'Ambientalista', 'El costo y el daño ambiental',
     'Todo lo que tiene que ver con el ambiente: cuánto cuesta el daño, a dónde va la basura, cuánto se invierte en protegerlo, '
     'qué resuelve la PROFEPA y quién paga cada proyecto. Aquí vive el Costo Ambiental.',
     ('ambiente',), (('🗑️', '¿Cuánta basura se genera en México?'),),
     '<p>Estoy en <b>modo Ambientalista</b>: investigo el <b>costo y el daño ambiental</b>. Pregúntame cuánto le cuesta al país el daño, '
     '<b>a dónde va la basura</b>, cuánto se invierte en protegerlo o qué resuelve la <b>PROFEPA</b>.</p>'
     '<p>El deterioro del ambiente también es gasto público: lo pagamos en agua, aire, suelo y basura. Y te digo quién paga cada proyecto, el gobierno o un privado.</p>'),
]
# A qué modo pertenece cada pregunta de ejemplo (sin acentos ni signos);
# la que no cae en ninguno es del modo Inspector.
MODO_EJEMPLO = [
    ('ambientalista', r'ambiental|basura|profepa|contamina'),
    ('periodista', r'^es cierto|noticia|nota$|que paso|huachicol fiscal|por aclarar|quien es|auditaran|observo|sin acceso|consultas|asuntos resuelve|cunado'),
    ('ciudadano', r'civico|^que es|cuanto gana|dolar|valen|reloj de la deuda|%|cuantos (diputados|senadores)|quien preside|'
                  r'cuanto se recauda|eleccion|circuitos|en que se gasta|cuanto debe|lana|que estados de cuenta'),
]


def modo_de(q):
    import unicodedata
    t = unicodedata.normalize('NFD', limpio(q).lower())
    t = re.sub(r'[^a-z0-9% ]', '', t).strip()
    return next((m for m, rx in MODO_EJEMPLO if re.search(rx, t)), 'inspector')


MESES = {m: i for i, m in enumerate(('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
                                      'septiembre', 'octubre', 'noviembre', 'diciembre'), 1)}


def _fecha_col(t):
    """La primera fecha de «actualizado» («28 de octubre de 2026» o «28-10-2026»), como (año, mes, día)."""
    m = re.search(r'(\d{1,2}) de (\w+) de (\d{4})', t or '')
    if m and m.group(2) in MESES:
        return int(m.group(3)), MESES[m.group(2)], int(m.group(1))
    m = re.search(r'(\d{1,2})-(\d{1,2})-(\d{4})', t or '')
    return (int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else (0, 0, 0)


def _sabias():
    """«¿Sabías esto?» del modo Periodista (pedido del autor, 29-10-2026: «muy
    actualizadas… unas que no hicieron tanto ruido en el pasado y que
    posiblemente deben de retomarse hoy en día»): las tres columnas
    verificadas más nuevas y tres casos de Personajes y Hechos que llevan más
    tiempo sin moverse. Desde el mismo día no van en el saludo («para dejar
    como libre un poquito el chat»): se reparten entre las preguntas de
    ejemplo del modo, con su seña. Da [(columna, seña)], nuevas y viejas
    alternadas."""
    import asistente_personajes
    cols = asistente_personajes.columnas()[0]
    nuevas = sorted((c for c in cols if c.get('seccion') in ('Verificado', 'Al momento')), key=lambda c: _fecha_col(c.get('actualizado')), reverse=True)[:3]
    viejas = sorted((c for c in cols if c.get('seccion') in ('Personajes', 'Hechos')), key=lambda c: _fecha_col(c.get('actualizado')))[:3]
    out = []
    for n, v in zip(nuevas, viejas):
        out += [(n, '🆕 ¿Sabías esto?'), (v, '🗂️ Para retomar')]
    return out


def _ejemplos():
    """Las preguntas de ejemplo: (pregunta, texto, icono, modo, seña). Las de
    «¿Sabías esto?» entran a las del Periodista, una cada tres, y quitan la
    pregunta de ejemplo que ya llevaba a la misma columna (según el banco de
    pruebas, preguntas_auditor.json)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preguntas_auditor.json'), encoding='utf-8') as f:
        lleva = {x['q']: x.get('ir', '') for x in json.load(f)['preguntas']}
    ej = [(q, q, i, modo_de(q), '') for q, i in EJEMPLOS]
    for k, (c, sena) in enumerate(_sabias()):
        ej = [e for e in ej if lleva.get(e[0], '').split('#')[-1] != 'col-' + c['id']]
        t = limpio(c['titulo'])
        corto = t if len(t) <= 80 else t[:78].rsplit(' ', 1)[0] + '…'
        rep = [n for n, e in enumerate(ej) if e[3] == 'periodista']
        pos = rep[min(k * 3 + 1, len(rep) - 1)] if rep else len(ej)
        ej.insert(pos, (t, corto, c.get('icono') or '📰', 'periodista', sena))
    return ej


def modos_de(solo=None):
    """Los modos de cada chat: el de Servicios, solo el Inspector; el del Auditor, los cuatro con el
    Inspector primero (Ronda 21, decisión del autor, 25-11-2026: Inspector · Ciudadano · Periodista · Ambientalista)."""
    if solo:
        return [m for m in MODOS if m[0] == solo]
    return sorted(MODOS, key=lambda m: ORDEN_AUDITOR.index(m[0]))


def _modos_html(solo=None):
    """El selector de modo de la cabecera, la franja con las aplicaciones del
    modo elegido y su saludo. Cada aplicación es una pregunta: el chat la
    reconoce por su nombre y la abre en su respuesta, como hasta ahora."""
    import apartados
    opciones, franjas, holas = [], [], []
    inicial = solo or MODO_INICIAL
    for mid, ico, nom, lema, que, herrs, extra, hola in modos_de(solo):
        apps = [(t[1], t[2]) for clave in herrs for t in next(h for h in apartados.HERRAMIENTAS if h[1] == clave)[7]] + list(extra)
        opciones.append('              <li><button type="button" class="pa-modo-op" data-pa-modo="%s" data-nom="Modo %s" data-lema="%s" aria-pressed="false">'
                        '<span class="pa-modo-ico" aria-hidden="true">%s</span><span><b>Modo %s</b><small>%s</small></span></button></li>'
                        % (mid, html.escape(nom), html.escape(lema[0].lower() + lema[1:], quote=True), ico, html.escape(nom), html.escape(lema)))
        franjas.append(
            '          <details class="pa-modo-franja" data-modo="%s"%s>\n'
            '            <summary><span aria-hidden="true">%s</span> <b>Modo %s</b><span class="pa-modo-lema"> · %s</span>'
            '<span class="pa-modo-n">%d herramientas ▾</span></summary>\n'
            '            <p>%s</p>\n            <div class="pa-modo-apps">\n%s\n            </div>\n          </details>' % (
                mid, '' if mid == inicial else ' hidden', ico, html.escape(nom), html.escape(lema), len(apps), html.escape(que),
                '\n'.join('              <button type="button" class="pa-modo-app" data-pa-pregunta="%s"><span aria-hidden="true">%s</span> %s</button>'
                          % (html.escape(n, quote=True), i, html.escape(n)) for i, n in apps)))
        holas.append('                <div class="pa-hola-modo" data-modo="%s"%s>%s</div>' % (mid, '' if mid == inicial else ' hidden', SV_HOLA if solo else hola))
    return '\n'.join(opciones), '\n'.join(franjas), '\n'.join(holas)


INSP_LI = '<li><b>Investigo contigo.</b> Las herramientas del Modo Inspector se piden desde aquí: pégame un <b>RFC</b> o un nombre y te digo si está en la lista negra del SAT; un <b>folio</b> (AV-…) y compruebo el estado de cuenta; la <b>liga de una nota</b> y la contrasto; pídeme el <b>diagnóstico de un ente</b> («diagnóstico de Pemex»), un <b>expediente de la ASF</b> («expediente de Segalmex») o una <b>investigación a la medida</b>. Cada herramienta se abre en su propia página, con el botón de la respuesta.</li>'

SV_HOLA = ('<p>Soy el <b>Inspector</b> de Servicios: investigo con toda la base de datos de la plataforma. Pégame un <b>RFC</b>, un <b>folio</b> o la liga de una nota, '
           'pídeme el <b>diagnóstico de un ente</b>, un <b>expediente de la ASF</b>, los <b>contratos</b> de una empresa o la cuenta de una <b>megaobra</b>.</p>'
           '<p>Aquí te contesto <b>en corto</b>. Todo lo demás (las cifras, sus documentos, los mapas del Planisferio, el servicio que toca) abre en '
           '<b>su propia página</b>, que cierra con <b>«Generar dictamen»</b>.</p>')


def pagina(cuenta, canal='', herramientas=(), solo=None):
    """herramientas ya no se usa (29-10-2026: el menú «Herramientas» de la
    cabecera es ahora el selector de modo); se queda para no romper a quien
    lo llame. Con solo='inspector', el chat de Servicios (21-11-2026)."""
    total = sum(cuenta.values())
    opciones, franjas, holas = _modos_html(solo)
    vale = {m[0] for m in modos_de(solo)}
    ej = '\n'.join('              <button type="button" class="pa-ej%s" data-pa-pregunta="%s" data-modo="%s">%s<span aria-hidden="true">%s</span> %s</button>'
                   % (' pa-ej-sabias' if sena else '', html.escape(q, quote=True), m, '<small class="pa-ej-sena">%s</small>' % sena if sena else '',
                      i, html.escape(t)) for q, t, i, m, sena in _ejemplos() if m in vale)
    import apartados  # «Lo que aún no sé» llega a pregunta-bot cuando hay base (paso 2.8)
    funcion = (' data-funcion="%s/pregunta-bot"' % html.escape(apartados.FUNCIONES.rstrip('/'), quote=True)) if apartados.FUNCIONES else ''
    if solo:
        cab = ('<div><b>El Inspector de Servicios</b><small><span class="pa-enlinea" aria-hidden="true"></span> En línea · contesta en corto, con datos oficiales</small></div>\n'
               '            <span class="pa-cab-acc">\n'
               '            <span class="pa-como-abre pa-herr-abre pa-modo-fijo" id="paHerrAbre"><span class="pa-modo-actual" id="paModoActual">🔍 Modo Inspector</span></span>')
        modos_tx = ('<li><b>Soy el modo Inspector</b>, con todas sus herramientas. Los otros tres modos (Periodista, Ciudadano y Ambientalista) viven en el '
                    '<a href="%s">chat del Auditor</a>; los datos son los mismos.</li>' % ARCHIVO)
        resp_tx = ('<li><b>Te contesto en corto, aquí.</b> Con «📄 Ver la respuesta completa» abres su página: la cifra, sus documentos, el Planisferio, '
                   'el expediente y el servicio que toca, y al final, «🧾 Generar dictamen».</li>')
    else:
        cab = ('<div><b>Pregúntale al Auditor</b><small><span class="pa-enlinea" aria-hidden="true"></span> En línea · contesta con datos oficiales</small></div>\n'
               '            <span class="pa-cab-acc">\n'
               '            <button type="button" class="pa-como-abre pa-herr-abre" id="paHerrAbre" aria-controls="paHerr" aria-expanded="false" aria-label="Cambiar el modo del Auditor">'
               '<span class="pa-modo-actual" id="paModoActual">🔍 Modo Inspector</span> <span class="pa-herr-flecha" aria-hidden="true">▾</span></button>')
        modos_tx = ('<li><b>Elige mi modo</b> arriba: <b>🔍 Inspector</b> (la investigación más completa, con todas sus herramientas), <b>🙋 Ciudadano</b> (en corto, como un amigo), '
                    '<b>📰 Periodista</b> (un tema contado como nota, con las Noticias) o <b>🌎 Ambientalista</b> (el costo y el daño ambiental). Cada modo trae sus herramientas y sus preguntas de ejemplo; '
                    'los datos son los mismos en los cuatro. El Inspector también te atiende en <a href="%s">Servicios</a>, con la respuesta completa en su propia página.</li>' % SV_CHAT)
        resp_tx = ''
    insp_tx = INSP_LI
    return '''<div class="pa" id="paApp" data-canal="%s"%s data-modo="%s"%s>
        <div class="pa-chat">
          <div class="pa-chat-cab">
            <img src="assets/auditor/img/logo-auditavision.svg" alt="" width="52" height="40">
            %s
            <button type="button" class="pa-como-abre" id="paComoAbre" aria-controls="paComo" aria-expanded="false"><span aria-hidden="true">❓</span> Cómo platicar conmigo</button>
            </span>
            <div class="pa-herr pa-modos" id="paHerr" role="group" aria-label="Modos del Auditor" hidden>
              <p>Elige cómo quieres que investigue. Los datos son los mismos en todos los modos; cambia la forma de buscar y de contestarte.</p>
              <ul>
%s
              </ul>
            </div>
          </div>
%s
          <ol class="pa-hilo" id="paHilo" aria-live="polite">
            <li class="pa-msg pa-bot pa-hola">
              <div class="pa-burbuja">
%s
              </div>
            </li>
          </ol>
          <div class="pa-ejs" id="paEjs" role="group" aria-label="Preguntas de ejemplo">
            <div class="pa-ejs-cab"><span>💡 Prueba con:</span>
              <button type="button" class="pa-ejs-otras" id="paEjsOtras" hidden>🔄 Otras preguntas</button></div>
            <div class="pa-ejs-lista" id="paEjsLista">
%s
            </div>
          </div>
          <div class="pa-pie">
            <form class="pa-form" id="paForm" autocomplete="off">
              <label class="sr-only" for="paPregunta">Tu pregunta</label>
              <input id="paPregunta" type="text" maxlength="600" placeholder="Pregúntame lo que quieras…" required>
              <button type="submit">Enviar ➔</button>
            </form>
            <div class="pa-control" role="group" aria-label="Controles de la plática">
              <button type="button" class="pa-ctl" id="paRegresa" disabled><span aria-hidden="true">↩️</span> Regresar</button>
              <button type="button" class="pa-ctl" id="paLimpia" disabled><span aria-hidden="true">🗑️</span> Limpiar</button>
              <a class="pa-ctl" href="mis-respuestas.html" title="Lo que le preguntaste y los servicios que vienen a tu caso"><span aria-hidden="true">📋</span> Tus respuestas</a>
              <a class="pa-ctl" href="indice.html" title="Todo lo que sabe el Auditor, en una página"><span aria-hidden="true">🗂️</span> Índice general</a>
              <span class="pa-control-nota">Tu plática se guarda mientras navegas por la plataforma.</span>
            </div>
          </div>
        </div>
        <div class="glos-drawer-overlay" id="paComoOv"></div>
        <aside class="pa-como glos-drawer" id="paComo" role="dialog" aria-modal="true" aria-labelledby="paComoT">
          <header class="glos-drawer-cab"><span class="glos-drawer-marca"><span aria-hidden="true">❓</span> Guía del chat</span>
            <button type="button" class="glos-drawer-x" id="paComoX" aria-label="Cerrar la guía">✕</button></header>
          <div class="glos-drawer-cuerpo">
          <h3 id="paComoT">Cómo platicar conmigo</h3>
          <ol>
            %s%s
            <li><b>Escríbeme como hablas.</b> Entiendo «lana», «varo», «¿cuánto se clavaron?», siglas como CDMX o Edomex, y preguntas que siguen a la anterior: «¿y Nuevo León?», «¿y por habitante?», «¿y el que menos?».</li>
            <li><b>Te contesto en corto:</b> la cifra, qué quiere decir y en qué lugar queda. Sé de los 32 estados, de los municipios, de los sueldos de los cargos públicos, de cada sexenio desde 1989, de %s términos del glosario y de las páginas de la plataforma.</li>
            <li><b>Saco cuentas:</b> ordeno, comparo, sumo y saco porcentajes y márgenes. Cuando hago una cuenta, te digo cuál fue.</li>
            <li><b>Verifico lo que oyes:</b> «¿es cierto que…?», «dicen que…» o la liga de una nota. Comparo la cifra con su documento oficial y te digo si coincide, si se acerca o si no cuadra.</li>
            %s
            <li><b>Sigo cada megaobra.</b> Pregúntame por el <b>Tren Maya</b>, <b>Dos Bocas</b>, el <b>AIFA</b> o el <b>FOBAPROA</b>: cuánto se aprobó, cuánto costó, su sobrecosto, si gana o pierde al año y qué dijo la ASF. También <b>en qué invirtió cada presidente</b> («obras de Calderón»), cuál tiene <b>más sobrecosto</b> y las cinco herramientas de Inversión y Megaobras, que también se abren aquí.</li>
            <li><b>Toca «📎 Fuente»</b> para ver la fuente de cada cifra y su estado: <span class="est-chip est-oficial">oficial</span> <span class="est-chip est-derivado">auditada</span> <span class="est-chip est-pendiente">pendiente</span>.</li>
            <li><b>¿Quieres ir a fondo?</b> «📖 Saber más» te lleva a la página de la plataforma donde está la información completa.</li>
            <li><b>¿Necesitas el respaldo?</b> «🧾 Generar dictamen» abre, en otra pestaña, el dictamen cívico independiente de Auditavisión: tu pregunta, la respuesta, sus cifras, sus fuentes y el método, con folio, sello y huella digital (SHA-256).</li>
          </ol>
          <p class="pa-beta"><b>🛠️ En mejora continua.</b> Cada dato que integra la plataforma me vuelve más preciso. Si algo no lo sé, <a href="comunidad.html">cuéntanos</a> y lo agregamos.</p>
          <section class="pa-pendq" id="paSinResp" aria-labelledby="paSinRespT">
            <h3 id="paSinRespT">Lo que aún no sé</h3>
            <p>Cuando no encuentro respuesta, o me dices que no era lo que buscabas, anoto tu pregunta aquí. Esa lista nos dice qué agregar primero.</p>
            <p class="pa-chico" id="paSinRespVacio">Todavía no hay preguntas anotadas en este navegador.</p>
            <ol id="paSinRespLista" hidden></ol>
            <p class="pa-pendq-acc" id="paSinRespAcc" hidden>
              <a class="pa-copiar" id="paSinRespEnviar" hidden>✉️ Enviarlas a Auditavisión</a>
              <button type="button" class="pa-copiar" id="paSinRespCopiar">📋 Copiar la lista</button>
              <button type="button" class="pa-copiar" id="paSinRespBorrar">🗑️ Borrar</button>
            </p>
            <p class="pa-chico" id="paSinRespNota">La lista se guarda solo en tu navegador: nadie más la ve y no se envía sola. Para hacérnosla llegar, cópiala y pégala en <a href="comunidad-tema.html" data-puerta="tema">📢 Cuéntanos lo que viste › Un tema que deberíamos investigar</a>, el botón de arriba a la izquierda.</p>
          </section>
          <p class="pa-aviso"><b>Platico como chat, pero no invento.</b> No soy una inteligencia artificial que redacta: entiendo tu pregunta y contesto solo con cifras que la plataforma ya publicó con su documento (%s fichas y %s municipios). Si no lo tengo, te lo digo. Tu pregunta no sale de tu navegador.</p>
          </div>
        </aside>
      </div>''' % (html.escape(canal, quote=True), funcion, solo or MODO_INICIAL, ' data-solo="%s"' % solo if solo else '', cab, opciones, franjas, holas, ej, modos_tx, resp_tx, insp_tx, format(cuenta.get('glosario', 0), ','),
                 format(total - cuenta.get('municipio', 0), ','), format(cuenta.get('municipio', 0), ','))


def dictamen_pagina():
    """La pagina del dictamen (pedido del autor, 23-10-2026): «Generar
    dictamen» la abre con la pregunta en la direccion (?q=, y las preguntas
    previas en &c= para seguir la platica). asistente.js vuelve a contestar
    con la misma base y arma el dictamen: nada de lo que se ve viaja en el
    enlace, asi que nadie puede fabricar un dictamen con cifras propias."""
    return '''<div class="dic" id="dicApp">
        <p class="dic-acc dic-no-imprime">
          <a class="pa-boton" href="%s">← Volver al chat</a>
          <button type="button" class="pa-boton" id="dicImprime" hidden>🖨️ Imprimir o guardar en PDF</button>
          <button type="button" class="pa-boton" id="dicEnlace" hidden>🔗 Copiar el enlace</button>
        </p>
        <div id="dicDoc" aria-live="polite">
          <p>Armando el dictamen…</p>
          <noscript><p>El dictamen se arma en tu navegador y necesita JavaScript.</p></noscript>
        </div>
      </div>''' % ARCHIVO


def respuesta_pagina():
    """La respuesta completa del Inspector de Servicios (21-11-2026, pedido del autor:
    «toda esa información se desglose en una nueva página completa y al final venga
    la parte de generar dictamen»). Como el dictamen, la página vuelve a contestar la
    pregunta del enlace con la misma base: nada de lo que se ve viaja en él."""
    return '''<div class="pa-pagina" id="respApp">
        <p class="dic-acc"><a class="pa-boton" href="%s">← Volver al Inspector</a></p>
        <div id="respDoc" aria-live="polite">
          <p>Armando la respuesta…</p>
          <noscript><p>La respuesta se arma en tu navegador y necesita JavaScript.</p></noscript>
        </div>
      </div>''' % SV_CHAT
