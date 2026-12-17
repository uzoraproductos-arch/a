#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La Capa 1 de leyes y reglamentos federales (Ronda 99I, 16-12-2026, encargo del autor).

Lee `docs/leyes/capa1-federal.json`, que escribe `anclar_capa1.py` recortando cada cita del PDF vigente de la Cámara de
Diputados guardado con su huella en `investigaciones/leyes/`. **Ninguna fecha, artículo ni cita se escribe aquí**: lo
único nuestro es la línea que dice para qué sirve cada documento (`QUE`) y a qué tema de las leyes en los tres niveles va.

Lo leen:
  - leyes_niveles.py (`filas_niveles()`): cada documento entra a su tema, con sus fechas leídas del PDF;
  - fundamentos.py (`filas_indice()`): el buscador de artículos del chat («¿qué dice el artículo 28 de la LGEEPA?»);
  - planisferio.py (`bloque()`): «El marco federal de esta dimensión» en las páginas ambiental, electoral y de vivienda
    de cada entidad;
  - revision.py (`--prueba`): vuelve a buscar cada cita, palabra por palabra, en su PDF.

**Un documento nuevo entra en `anclar_capa1.py` (con al menos un artículo recortado) y aquí en `QUE` y `TEMA`**, o la
prueba se detiene. Una cita nunca se teclea.
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiscal_2027 as fb

RAIZ = fb.RAIZ
RUTA = os.path.join(RAIZ, 'docs', 'leyes', 'capa1-federal.json')
PAGINA = ('marco-legal-tres-niveles.html', 'Las leyes del dinero en los tres niveles')
# Para qué sirve cada documento, en una línea y sin cifras (lo demás se lee del PDF).
QUE = {
    'CPEUM': 'La ley suprema: de ella salen el derecho a un medio ambiente sano y a una vivienda adecuada, la organización de las elecciones y las reglas del dinero público.',
    'LGEEPA': 'La ley marco del ambiente: los principios de la política ambiental y la evaluación del impacto ambiental de las obras.',
    'RLGEEPA-EIA': 'Qué obras necesitan autorización de impacto ambiental antes de empezar y cómo se presenta y se evalúa su manifestación (MIA).',
    'LGDFS': 'El manejo de los bosques y las selvas, y cuándo se puede autorizar el cambio de uso de suelo en un terreno forestal.',
    'LGVS': 'La conservación y el aprovechamiento sustentable de la vida silvestre y de su hábitat.',
    'LGIPE': 'Cómo se organizan las elecciones federales y locales: el INE, los organismos públicos locales, el proceso electoral y las campañas.',
    'LGPP': 'Los partidos políticos nacionales y locales: sus derechos, sus obligaciones y su financiamiento.',
    'LGSMIME': 'Cómo se impugna un acto o una resolución electoral ante el Tribunal Electoral.',
    'LFT': 'Las relaciones de trabajo del apartado A: el salario, el aguinaldo, las vacaciones y la aportación patronal para vivienda.',
    'LINFONAVIT': 'El Instituto que administra el Fondo Nacional de la Vivienda: las aportaciones del patrón y los créditos de quien trabaja.',
    'LViv': 'La política nacional de vivienda y qué se entiende por vivienda adecuada.',
    'LGAHOTDU': 'El ordenamiento del territorio y el desarrollo urbano: quién decide los usos del suelo y la zonificación.',
    'RCFF': 'El detalle de las obligaciones del Código Fiscal de la Federación: los avisos al RFC y qué integra la contabilidad.',
    'RLISR': 'El detalle de la Ley del Impuesto sobre la Renta: cómo se cumplen los requisitos de las deducciones y otras reglas de cálculo.',
    'RLFPIORPI': 'El detalle de la ley antilavado: el alta ante el SAT de quien realiza una Actividad Vulnerable y la conservación de sus avisos.',
}
# A qué tema de leyes_niveles.TEMAS va cada documento.
TEMA = {
    'CPEUM': 'constitucion', 'LGEEPA': 'ambiental', 'RLGEEPA-EIA': 'ambiental', 'LGDFS': 'ambiental', 'LGVS': 'ambiental',
    'LGIPE': 'electoral', 'LGPP': 'electoral', 'LGSMIME': 'electoral',
    'LFT': 'vivienda', 'LINFONAVIT': 'vivienda', 'LViv': 'vivienda', 'LGAHOTDU': 'vivienda',
    'RCFF': 'ingresos', 'RLISR': 'ingresos', 'RLFPIORPI': 'responsabilidades',
}
# Las dimensiones del Planisferio que enseñan su marco federal (planisferio.py).
DIMS = ('ambiental', 'electoral', 'vivienda')
_B = {}


def base():
    if not _B:
        _B.update(json.load(open(RUTA, encoding='utf-8')))
    return _B


def clave(sig):
    """El id de un documento en marco-legal-tres-niveles.html («RLGEEPA-EIA» → «rlgeepa-eia»)."""
    return sig.lower()


def filas_niveles():
    """Los renglones para leyes_niveles.FEDERALES: (id, tema, nombre, siglas, pdf, publicada, última reforma, qué hace, alcance)."""
    out = []
    for sig, f in base()['fuentes'].items():
        out.append((clave(sig), TEMA[sig], f['nombre'], sig, f['url'], f['publicada'], f['reforma'], QUE[sig], 'pais'))
    return out


def filas_indice():
    """Para el buscador de artículos (fundamentos.indice()): las fuentes y (siglas, artículo, qué es, cita, [página, nombre])."""
    b = base()
    return ([(k, f['nombre'], f['publicacion'], f['url']) for k, f in b['fuentes'].items()],
            [(x['fuente'], x['articulo'], x['concepto'], x['cita'], ('%s#ley-%s' % (PAGINA[0], clave(x['fuente'])), PAGINA[1])) for x in b['datos']])


def de_dim(dim):
    """Los artículos anclados de una dimensión, en el orden de la base."""
    return [x for x in base()['datos'] if x['dim'] == dim]


def bloque(dim, titulo):
    """«El marco federal de esta dimensión»: cada artículo con su ley, su cita textual plegada y la liga a su documento.
    Sin cifras propias: todo sale de la base."""
    b = base()
    filas = []
    for x in de_dim(dim):
        f = b['fuentes'][x['fuente']]
        filas.append('<li><b>%s</b> <small>%s, %s</small><details class="pl-ley-cita"><summary>Leer la cita textual</summary><blockquote>«%s»</blockquote>'
                     '<p class="pl-piso-f"><a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>, %s (huella SHA-256 <code>%s…</code>).</p></details></li>' % (
                         html.escape(x['concepto']), html.escape(f['nombre']), html.escape(x['articulo']), html.escape(x['cita']),
                         html.escape(f['url']), html.escape(x['fuente']), html.escape(f['publicacion']), f['sha256'][:12]))
    if not filas:
        raise SystemExit('capa1: la dimensión %s no tiene artículos anclados' % dim)
    return ('<article class="pl-piso pl-piso-ley"><h3>%s</h3><ul class="pl-ley-l">%s</ul>'
            '<p class="pl-piso-f">Son leyes federales o generales: valen igual en todo el país. La explicación en corto es nuestra; manda el texto oficial. '
            '<a href="%s">Las leyes en los tres niveles</a>.</p></article>') % (html.escape(titulo), ''.join(filas), PAGINA[0])


def readme():
    """Los renglones de investigaciones/leyes/README.md de estos documentos (para comprobar que están)."""
    return {os.path.basename(f['archivo']): f['sha256'][:16] for f in base()['fuentes'].values()}


def revisa():
    """Devuelve lo que falla: un documento sin su línea, una huella que cambió, una cita que ya no está en su PDF,
    una cita con anotación de reforma, un artículo que el buscador no sabría encontrar o una dimensión sin marco."""
    import shutil
    import fundamentos as fu
    b = base()
    mal = []
    for sig, f in b['fuentes'].items():
        if sig not in QUE or sig not in TEMA:
            mal.append('%s no tiene su línea en QUE o su tema en TEMA' % sig)
        elif re.search(r'\d', QUE[sig]):
            mal.append('la línea de %s trae una cifra' % sig)
        if sig not in fu.ALIAS:
            mal.append('%s no está en fundamentos.ALIAS: el buscador de artículos no la encontraría' % sig)
        ruta = os.path.join(RAIZ, f['archivo'])
        if not os.path.exists(ruta):
            mal.append('falta %s' % f['archivo'])
        elif fb.sha(ruta) != f['sha256']:
            mal.append('la huella de %s cambió: vuelve a correr anclar_capa1.py' % f['archivo'])
    lm = open(os.path.join(RAIZ, 'investigaciones', 'leyes', 'README.md'), encoding='utf-8').read()
    for arch, h in readme().items():
        if '| %s |' % arch not in lm or h not in lm:
            mal.append('investigaciones/leyes/README.md no trae %s con su huella' % arch)
    sin = sorted(set(b['fuentes']) - set(x['fuente'] for x in b['datos']))
    if sin:
        mal.append('sin artículo anclado: ' + ', '.join(sin))
    textos = {}
    for x in b['datos']:
        if x['fuente'] not in b['fuentes']:
            mal.append('%s cita una fuente que no está' % x['id'])
            continue
        if not fu.claves(x['articulo']):
            mal.append('%s: el buscador no sabría leer «%s»' % (x['id'], x['articulo']))
        if re.search(r'(reformad|adicionad|derogad)[oa]s? DOF|\[', x['cita']):
            mal.append('%s: la cita trae una anotación de reforma o un corchete' % x['id'])
        if re.search(r'\d', x['concepto']):
            mal.append('%s: la explicación en corto trae una cifra (va en la cita)' % x['id'])
        if shutil.which('pdftotext'):
            f = b['fuentes'][x['fuente']]
            if x['fuente'] not in textos:
                textos[x['fuente']] = fb.texto(os.path.join(RAIZ, f['archivo']))
            if x['cita'] not in textos[x['fuente']]:
                mal.append('%s: su cita ya no está, palabra por palabra, en %s' % (x['id'], f['archivo']))
    for d in DIMS:
        if not de_dim(d):
            mal.append('la dimensión %s no tiene marco federal anclado' % d)
    return mal


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        m = revisa()
        if m:
            sys.exit('capa1:\n  ' + '\n  '.join(m))
        b = base()
        print('capa1: %d documentos y %d artículos, cada cita en su PDF con su huella' % (len(b['fuentes']), len(b['datos'])))
