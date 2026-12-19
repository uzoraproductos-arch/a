#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A qué modo del Auditor pertenece cada página de la Enciclopedia
(pedido del autor, 29-10-2026: «que el contenido que se encuentra en la
enciclopedia quede integrado a nuestro auditor en sus correspondientes
modos»).

La Enciclopedia es la base de datos física del Auditor: cada página suya se
indexa en la base del chat (asistente.py, _paginas()) con su modo, y cada
página lleva en su cabecera «Pregúntale al Auditor · Modo X», que abre el
chat en ese modo con la pregunta ya hecha. El modo cambia la forma de
investigar, nunca los datos (AGENTS.md §2): aquí solo se decide desde qué
modo se pregunta por la página.

La regla se lee en orden: la primera que toca decide. Se mira el nombre del
archivo y las migas («Números › Presupuesto › …»). Lo que no cae en ninguna
es del modo Inspector, la investigación más completa.
"""

import re

MODOS_NOMBRE = {'inspector': 'Inspector', 'periodista': 'Periodista',
                'ciudadano': 'Ciudadano', 'ambientalista': 'Ambientalista'}
MODOS_ICONO = {'inspector': '🔍', 'periodista': '📰', 'ciudadano': '🙋', 'ambientalista': '🌎'}

REGLAS = [
    # Los expedientes de investigación se leen como Inspector (16-11-2026).
    ('inspector', r'^expediente-|^expedientes-investigacion'),
    ('ambientalista', r'ambient|recursos-naturales|basura|profepa|Medio ambiente|Justicia ambiental|Costo Ambiental'),
    ('periodista', r'^noticias|^periodismo|^derecho-de-replica|^auditoria-|^pilares|Noticias'),
    ('ciudadano', r'^glosario|^diccionario|^marco-legal|^preguntas-frecuentes|^fuentes-oficiales|^aprende|^garantias|'
                  r'^estado-de-cuenta|Calculadora Cívica|Tu estado de cuenta|Baja al territorio|Biblioteca del Erario'),
]


def modo_pagina(archivo, migas=''):
    """El modo de una página: por su archivo y por sus migas."""
    for m, rx in REGLAS:
        if re.search(rx, archivo) or re.search(rx, migas):
            return m
    return 'inspector'


# Paginas de la Enciclopedia que no muestran «Enciclopedia» en sus migas
# porque cuelgan de otra pestaña, pero que las tarjetas de Aprende ofrecen.
ENCICLOPEDIA_EXTRA = {'noticias-relevantes.html', 'noticias-auditavision.html', 'noticias-verifica.html', 'noticias-seguimiento.html',
                      'periodismo-en-riesgo.html', 'derecho-de-replica.html', 'pilares.html',
                      'garantias.html', 'garantias-brujula.html', 'estado-de-cuenta.html'}


def es_enciclopedia(archivo, migas):
    """Si la pagina es de la Enciclopedia: lo dicen sus migas («Inicio ›
    Comunidad › Enciclopedia › …» desde el 02-11-2026; antes, «Inicio ›
    Enciclopedia › …») o esta en ENCICLOPEDIA_EXTRA. Lo leen asistente.py y
    cobertura_auditor.py: una sola regla, para que la prueba y el chat no se
    separen (11-11-2026: al mudarse a Comunidad, los dos dejaron de verla y
    la prueba pasaba revisando 10 paginas)."""
    # Ronda 7 (22-11-2026): la Enciclopedia se volvió Planisferio (traslado.py); sus páginas siguen siendo la base
    # física del Auditor: las que el traslado manda al Planisferio o a la Biblioteca del Erario, sin las portadas privadas.
    import traslado
    if traslado.dim_de(archivo) or traslado.pestana(archivo) == 'Comunidad':
        return True
    return 'Enciclopedia' in migas.split(' › ')[1:3] or archivo in ENCICLOPEDIA_EXTRA


# La pregunta del boton es el titulo de la pagina, salvo cuando el titulo no
# basta para que el chat la encuentre: una sola palabra que dice mucho
# («Datos») o mayusculas que el chat lee como nombre propio.
PREGUNTA = {'descarga-los-datos.html': 'Descarga los datos',
            # Ronda 99C: el único botón al Auditor del Noticiero lleva una pregunta del banco.
            'noticias-relevantes.html': 'Noticias de hoy',
            # Ronda 98B: el portal de riesgo penal abre el Auditor con su pregunta de despacho (está en el banco).
            'penal-riesgo-economico.html': '¿Pueden sancionar penalmente a mi empresa en México si no tengo compliance?',
            # Ronda 103: el analizador patrimonial abre el Auditor con su pregunta del banco.
            'herramienta-inspector-patrimonial.html': '¿Cómo reviso la evolución patrimonial de un servidor público?',
            # Ronda 83: el Observatorio conserva la pregunta de su herramienta (está en el banco).
            'herramienta-megaobras.html': 'Inversión y Megaobras',
            # Ronda 84: igual el Observatorio Ambiental.
            'herramienta-ambiente.html': 'Costo ambiental',
            # Ronda 85: la Estación conserva la pregunta de la Calculadora Cívica (está en el banco).
            'herramienta-calculadora.html': 'Abre la calculadora cívica',
            # Ronda 99E: el Planisferio abre el Auditor en el modo Ambientalista (MODO_FIJO), con una pregunta del banco que el
            # chat contesta con el propio mapa, en su dimensión ambiental.
            'planisferio.html': '¿Dónde están los acuíferos en déficit en el mapa?',
            'preguntas-frecuentes.html': 'Preguntas frecuentes',
            # Ronda 83: «Simulador» a secas llevaba a otra página; esta pregunta sí abre el simulador del Paquete (está en el banco).
            'numeros-paquete-2027-simulador.html': '¿A dónde va el déficit si fallan los supuestos del Paquete 2027?'}


# Ronda 99E (decisión del autor, 15-12-2026): el Planisferio se vincula al modo Ambientalista, su eje rector («si no hay
# medio ambiente, no hay cómo se desenvuelva todo lo demás»), como el Noticiero al Periodista. Solo la portada del mapa:
# cada página de una dimensión conserva el modo que le da REGLAS. El modo cambia la forma, nunca los datos.
MODO_FIJO = {'planisferio.html': 'ambientalista'}


def enlace(archivo, migas, titulo):
    """«Pregúntale al Auditor · Modo X» para la cabecera de una pagina de la
    Enciclopedia: abre el chat en su modo con la pregunta escrita y lista para confirmar (Ronda 48, `&listo=1`: no se
    envía ni gasta tokens hasta que el lector la confirma)."""
    from urllib.parse import quote
    m = MODO_FIJO.get(archivo) or modo_pagina(archivo, migas)
    titulo = PREGUNTA.get(archivo, titulo)
    return ('<a class="apartado-auditor" href="herramienta-inspector-pregunta.html?modo=%s&amp;q=%s&amp;listo=1" data-modo="%s">'
            '<span aria-hidden="true">%s</span><span>Pregúntale al Auditor · <b>Modo %s</b></span></a>' % (m, quote(titulo), m, MODOS_ICONO[m], MODOS_NOMBRE[m]))
