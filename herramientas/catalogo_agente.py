#!/usr/bin/env python3
"""El catálogo que el agente lector de auditor-ia usa para recomendar (Ronda 98, 13-12-2026).

Encargo del autor: que el agente cierre sus respuestas llevando al lector a la página propia que le toca:
una Herramienta, un portal insignia o una de las Auditorías en imágenes con su expediente, y a su
dimensión del Planisferio. Este módulo arma ese catálogo y lo pone, entre sus marcas, en
supabase/functions/_comun/catalogo_herramientas.ts (como monetizacion.escribir_catalogo_mp()).

**Nada de lo que ve el lector se escribe aquí** (solo COMO_SE_DICE, las palabras para encontrar una puerta): el nombre y la frase de cada Herramienta son los de apartados.HERRAMIENTAS;
las puertas, las de insp_estacion.PUERTAS; los destinos insignia, los de traslado.INSIGNIA; cada
Auditoría en imágenes, su renglón de auditorias.vinculo() con su expediente; la dimensión, la regla de
traslado.py; y el modo del Auditor, el de modos.py. Ninguna cifra: lo que el agente recomienda es una
página, y el resultado de su herramienta nunca entra a la evidencia de las cifras.

    python3 herramientas/catalogo_agente.py            escribe el catálogo
    python3 herramientas/catalogo_agente.py --prueba   revisa que el archivo diga lo mismo que Python
"""
import html
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
ARCHIVO_TS = os.path.join(RAIZ, 'supabase', 'functions', '_comun', 'catalogo_herramientas.ts')
TIPOS = ('portal', 'herramienta', 'auditoria')
# Cómo se pide en la calle una puerta cuyo nombre no lo dice (como ALIAS_APPS del chat): solo sirve para encontrarla;
# nunca se le enseña al lector. Una página que no esté en el catálogo detiene la generación.
COMO_SE_DICE = {
    'penal-riesgo-economico.html': ['riesgo penal', 'responsabilidad penal', 'persona juridica', 'delito', 'pena', 'carcel', 'prision', 'facturas falsas', 'efos', 'defraudacion fiscal', 'lavado de dinero',
                                    'cohecho', 'soborno', 'colusion', 'corrupcion', 'compliance penal', 'inversionista', 'debido control'],
    'pld-simulador-antilavado.html': ['lavado de dinero', 'prevencion de lavado', 'ley antilavado', 'actividad vulnerable', 'compliance', 'cumplimiento', 'aviso', 'umbral', 'multa'],
    'fiscal-simulador-2027.html': ['impuestos', 'isr', 'iva', 'resico', 'declaracion anual', 'regimen fiscal', 'sat', 'deducciones'],
    'herramienta-calculadora.html': ['sueldo', 'salario', 'nomina', 'impuestos', 'patrimonio'],
    'herramienta-megaobras.html': ['obras publicas', 'sobrecosto', 'rescates'],
    'herramienta-ambiente.html': ['medio ambiente', 'ecologia', 'contaminacion'],
    'recorre-auditavision.html': ['recorrido', 'recorrer la plataforma', 'tour', 'que es auditavision', 'que tiene la plataforma', 'por donde empiezo', 'primera vez'],
}
# Ronda 98B: «El fraude en números» fue el destino insignia de la dimensión penal hasta que entró el portal de riesgo penal económico;
# sigue siendo la puerta de las cifras del fraude, y el agente la sigue recomendando.
OTRAS_PUERTAS = [('aprende-fraude-en-numeros.html', 'Lo que mide la encuesta de victimización, las carpetas de investigación por fraude y lo que nadie ha publicado, sin mezclar una medición con otra.'),
                 # Ronda 104D: el recorrido de la plataforma, para quien llega por primera vez.
                 ('recorre-auditavision.html', 'Qué hay en la plataforma y a dónde ir: el Auditor, el Planisferio, los simuladores, el Noticiero, la Biblioteca y los Servicios, paso a paso.')]
_PAGINA = re.compile(r'[a-z0-9-]+\.html(#[a-z0-9-]+)?')


def _limpio(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', s or ''))).strip()


def _plano(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-z0-9ñ]+', ' ', ''.join(c for c in s if unicodedata.category(c) != 'Mn')).strip()


def _corta(s, n=260):
    """La descripción, cortada en frontera de palabra."""
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def _id(pag):
    """El id de una entrada: el nombre de su página, sin dígitos (lo que lee el agente no trae ni un número)."""
    return re.sub(r'-+', '-', re.sub(r'\d+[a-z]?', '', re.sub(r'\.html', '', pag).replace('#', '-'))).strip('-')


def _descripcion(pag):
    """La descripción para buscadores de una página ya generada: sirve para encontrarla por su tema."""
    m = re.search(r'<meta name="description" content="([^"]*)"', open(os.path.join(RAIZ, pag), encoding='utf-8').read(20000))
    return _limpio(m.group(1)) if m else ''


def _titulo_pagina(pag):
    """El título de una página ya generada (sin el nombre del sitio)."""
    ruta = os.path.join(RAIZ, pag.split('#')[0])
    if not os.path.exists(ruta):
        raise SystemExit('catalogo_agente.py: la página %s no existe' % pag)
    m = re.search(r'<title>([^<]+)</title>', open(ruta, encoding='utf-8').read(20000))
    if not m:
        raise SystemExit('catalogo_agente.py: %s no tiene título' % pag)
    return html.unescape(m.group(1)).split(' · Auditavisión')[0].strip()


def catalogo():
    """[{id, tipo, tit, que, d, pag, dim, modo, exp, k}], en orden: portales, herramientas y auditorías."""
    import apartados
    import asistente
    import auditorias
    import insp_estacion
    import modos
    import planisferio
    import traslado
    dims = {x[0] for x in planisferio.DIMENSIONES}
    titulos = apartados.herr_titulos()
    out, vistas = [], set()

    def suma(tipo, pag, tit, que, modo, dim=None, exp=None, k=(), d=''):
        base = pag.split('#')[0]
        if pag in vistas:
            return
        if not os.path.exists(os.path.join(RAIZ, base)) or not _PAGINA.fullmatch(pag):
            raise SystemExit('catalogo_agente.py: la página %s no existe o su nombre no sirve' % pag)
        dim = dim or traslado.dim_de(base)
        if dim and dim not in dims:
            raise SystemExit('catalogo_agente.py: %s va a una dimensión que no existe (%s)' % (pag, dim))
        if modo not in modos.MODOS_NOMBRE:
            raise SystemExit('catalogo_agente.py: %s pide un modo que no existe (%s)' % (pag, modo))
        if exp and not os.path.exists(os.path.join(RAIZ, exp)):
            raise SystemExit('catalogo_agente.py: el expediente %s no existe' % exp)
        vistas.add(pag)
        out.append({'id': _id(pag), 'tipo': tipo, 'tit': _limpio(tit), 'que': _limpio(que), 'd': _corta(_limpio(d) or _descripcion(base)),
                    'pag': pag, 'dim': dim or '', 'modo': modo, 'exp': exp or '', 'k': ' '.join(sorted({_plano(x) for x in list(k) + COMO_SE_DICE.get(pag, []) if x}))})

    grupo = {apartados.modulo_archivo(h[0], t[0]): h[3] for h in apartados.HERRAMIENTAS for t in h[7]}
    grupo.update({h[0]: h[3] for h in apartados.HERRAMIENTAS})
    # 1. Las puertas de hoy (los dos Observatorios, la Estación, el Modo Inspector y los dos simuladores pilar).
    for pag, _trazo, frase in insp_estacion.PUERTAS:
        suma('portal', pag, titulos.get(pag) or _titulo_pagina(pag), frase, modos.modo_pagina(pag, grupo.get(pag, '')))
    # 2. El destino insignia de cada dimensión del Planisferio (el que no sea ya una puerta).
    for dim, (pag, frase) in traslado.INSIGNIA.items():
        if '#' in pag:
            # El ancla de una puerta (el reloj de la deuda en la Estación): su nombre es el de la dimensión.
            suma('portal', pag, '%s · %s' % (titulos.get(pag.split('#')[0]) or _titulo_pagina(pag), dimensiones()[dim]), frase, modos.modo_pagina(pag, grupo.get(pag.split('#')[0], '')), dim)
        else:
            suma('portal', pag, _titulo_pagina(pag), frase, modos.modo_pagina(pag), dim)
    # 2 bis. Las puertas temáticas que no son el destino insignia de su dimensión (Ronda 98B).
    for pag, frase in OTRAS_PUERTAS:
        suma('portal', pag, _titulo_pagina(pag), frase, modos.modo_pagina(pag))
    # 3. Cada Herramienta, con cómo se dice en la calle (los mismos alias del chat).
    for h in apartados.HERRAMIENTAS:
        for t in h[7]:
            pag = apartados.modulo_archivo(h[0], t[0])
            suma('herramienta', pag, t[2], t[3], modos.modo_pagina(pag, h[3]), k=[h[3]] + asistente.ALIAS_APPS.get(t[0], []), d=t[4])
    # 4. Las Auditorías en imágenes, cada una con su expediente, su canal y las frases con que el chat la reconoce.
    dim_au = {}
    for dim, ids in traslado.DIM_AUDITORIAS.items():
        for i in ids:
            dim_au.setdefault(i, dim)
    for a in auditorias.AUDITORIAS:
        v = auditorias.vinculo(a[0])
        suma('auditoria', v['au'], v['tit'], a[6], modos.modo_pagina(v['au']), dim_au.get(a[0]), v['ex'],
             k=list(auditorias.TEMA_BOT.get(a[0], [])), d=v['canal'][1])
    if set(COMO_SE_DICE) - vistas:
        raise SystemExit('catalogo_agente.py: COMO_SE_DICE nombra páginas que no están en el catálogo: %s' % sorted(set(COMO_SE_DICE) - vistas))
    if len({x['id'] for x in out}) != len(out):
        raise SystemExit('catalogo_agente.py: dos entradas repiten su id')
    if sum(1 for x in out if x['tipo'] == 'auditoria') != len(auditorias.AUDITORIAS):
        raise SystemExit('catalogo_agente.py: no están todas las Auditorías en imágenes')
    return out


def dimensiones():
    """{id: nombre} de las dimensiones del Planisferio, para la liga «su dimensión»."""
    import planisferio
    return {x[0]: _limpio(x[2]) for x in planisferio.DIMENSIONES}


def _valores():
    return (('catalogo', json.dumps(catalogo(), ensure_ascii=False, separators=(',', ':'))),
            ('dimensiones', json.dumps(dimensiones(), ensure_ascii=False, separators=(',', ':'))))


def _con(t):
    for marca, valor in _valores():
        nuevo = '/*%s*/%s/*fin-%s*/' % (marca, valor, marca)
        t2 = re.sub(r'/\*%s\*/.*?/\*fin-%s\*/' % (marca, marca), lambda m: nuevo, t, count=1, flags=re.S)
        if t2 == t and nuevo not in t:
            raise SystemExit('catalogo_agente.py: no encontré las marcas /*%s*/ en catalogo_herramientas.ts' % marca)
        t = t2
    return t


def escribir():
    """Pone el catálogo y las dimensiones en catalogo_herramientas.ts, entre sus marcas."""
    t = open(ARCHIVO_TS, encoding='utf-8').read()
    t2 = _con(t)
    if t2 != t:
        open(ARCHIVO_TS, 'w', encoding='utf-8', newline='').write(t2)


def prueba():
    t = open(ARCHIVO_TS, encoding='utf-8').read()
    if _con(t) != t:
        raise SystemExit('catalogo_agente: catalogo_herramientas.ts no dice lo mismo que Python; corre python3 herramientas/catalogo_agente.py')
    c = catalogo()
    n = {k: sum(1 for x in c if x['tipo'] == k) for k in TIPOS}
    if not all(n.values()) or any(x['tipo'] not in TIPOS or not x['tit'] or not x['que'] for x in c):
        raise SystemExit('catalogo_agente: una entrada no trae su tipo, su nombre o su frase')
    print('catalogo_agente: %d entradas (%d portales, %d herramientas y %d Auditorías en imágenes), iguales en Python y en la función'
          % (len(c), n['portal'], n['herramienta'], n['auditoria']))
    return c


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        prueba()
    else:
        escribir()
        print('catalogo_agente: escrito %s' % os.path.relpath(ARCHIVO_TS, RAIZ))
