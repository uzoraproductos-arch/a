# -*- coding: utf-8 -*-
"""Ronda 99H (16-12-2026): la Evaluación Territorial de Inversión y Desarrollo del Modo Inspector.

«¿Conviene invertir en Zapopan, Jalisco?», «Evaluación para desarrollo inmobiliario en Querétaro», «Quiero abrir un negocio en
Mérida, Yucatán». El chat contesta con una ficha en tres ejes (territorial() de asistente-charla.js), armada con lo que la base ya
tiene de esa entidad o de ese municipio: el ambiental (eje rector), la salud financiera y la deuda, y el entorno fiscal, predial y
patrimonial. Este módulo escribe D.ter: la expresión de la pregunta, el recordatorio antilavado (leído de la base, con su cita),
el pendiente del uso de suelo y los chips de seguimiento.

Reglas:
  * Ninguna cifra, artículo ni fecha se escribe aquí: el umbral sale de antilavado.py (V, P, A) y lo demás lo lee el navegador
    de las fichas que ya publica cada módulo (recursos_naturales.py, el Sistema de Alertas, el SESNSP, el predial).
  * Nunca un consejo de inversión: la ficha no dice «conviene» ni «no conviene»; entrega indicadores con su documento.
  * Lo que la base no tiene (el uso de suelo y el reglamento de cada municipio) va como pendiente, con su ficha del Registro.
  * Sin emojis.

  python3 herramientas/territorial.py --prueba   (corre en revision.py)
"""
import html
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# La pregunta, en plano (sin acentos ni signos) y sin lookbehind: vale igual en Python y en el navegador.
_ART = r'(un |una |unos |unas |mi |mis |nuestro |nuestra |el |la )?'
_GIRO = r'(negocio|empresa|sucursal|local|restaurante|tienda|fabrica|planta|franquicia|hotel|bodega|nave|oficina|consultorio|taller)s?'
RX = (r'\b(invertir|invierto|invertiria|invertiremos|invertimos|inversionistas?'
      r'|(abrir|poner|montar|instalar|establecer|iniciar|emprender) ' + _ART + _GIRO +
      r'|desarrollos? inmobiliarios?|desarrollar ' + _ART + r'(fraccionamiento|vivienda|conjunto|plaza|parque industrial|desarrollo)s?'
      r'|construir ' + _ART + r'(fraccionamiento|desarrollo|plaza comercial|nave industrial|parque industrial|torre|hotel|edificio)s?'
      r'|terrenos? para (construir|desarrollar|invertir|' + _ART + _GIRO + r')'
      r'|evaluacion territorial|ficha (tecnica )?(territorial|de inversion))\b')
# Lo que no es esta pregunta: la inversión pública, la bolsa y el ahorro, un cotejo o una nota pegada, y la compra de una vivienda
# (que es del Semáforo Patrimonial).
NO = (r'\bes cierto\b|\bdicen que\b|\bes verdad\b|https?|inversion publica|obra publica|\bbolsa\b|\bacciones\b|\bcetes\b|fondos? de inversion'
      r'|\bafores?\b|\bpemex\b|\bcfe\b|tren maya|dos bocas|\baifa\b|criptomoneda|bitcoin|dolares|semaforo patrimonial'
      r'|\b(casa|depa|departamento|vivienda)\b.{0,30}\b(para vivir|infonavit|fovissste|hipoteca)')
TIT = 'Evaluación Territorial de Inversión y Desarrollo'
UMBRAL = 'inmueble-aviso'           # LFPIORPI, art. 17, fracción V: construcción, desarrollo e intermediación de inmuebles
PEND = 'ter-uso-suelo'

# Los chips de seguimiento que no dependen del lugar: cada uno debe estar en el banco del Auditor (la prueba lo revisa).
SUG = ['¿Cuáles son los sectores más vulnerables que rige la ley de prevención de lavado de dinero?', '¿Qué es la lista 69-B?', 'Simulador del impuesto predial']

SI = ['conviene invertir en zapopan jalisco', 'evaluacion para desarrollo inmobiliario en queretaro',
      'quiero abrir un negocio en merida yucatan deuda y ambiente', 'quiero invertir en monterrey nuevo leon',
      'evaluacion territorial de sonora', 'voy a poner una empresa en leon guanajuato', 'ficha de inversion de puebla',
      'busco un terreno para construir en tijuana', 'vamos a instalar una planta en saltillo coahuila']
NULOS = ['cuanto invierte jalisco en obra', 'inversion publica de nuevo leon', 'conviene invertir en la bolsa', 'quiero invertir en cetes',
         'voy a comprar casa en zapopan que reviso', 'semaforo patrimonial en cuernavaca', 'cuanto debe jalisco', 'es cierto que van a invertir en sonora',
         'cuanto se invirtio en el tren maya', 'que es la lista 69 b', 'estado de cuenta de zapopan', 'hola',
         'voy a comprar un terreno en tijuana', 'cuanto invirtio pemex en dos bocas']


def _chip(e, p=None):
    return '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s"' % p if p else '', 'auditada' if e == 'derivado' else e)


def _pld():
    """El recordatorio antilavado de quien construye, desarrolla o intermedia inmuebles: la fracción V, con sus veces y su cita."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import antilavado as al
    import pld_simulador as ps
    d = al.D(UMBRAL)
    if d.get('fraccion') != 'V' or d['estado'] != 'oficial':
        raise SystemExit('territorial.py: el dato %s ya no es la fracción V del artículo 17 (docs/pld-2027/)' % UMBRAL)
    h = ('Construir, desarrollar o intermediar la compraventa de inmuebles es Actividad Vulnerable: el Aviso se presenta cuando el acto u operación '
         'es %s <b>%s veces</b> el valor diario de la UMA %s (<b>%s</b> con la UMA vigente %s; cambia con la UMA) (%s). '
         'No es un ranking de riesgo: así nombra la ley a la actividad.'
         % (html.escape(d['criterio']), al.V(UMBRAL), _chip('oficial'), al.P(UMBRAL), _chip('derivado'), html.escape(al.A(UMBRAL))))
    fu = ps._fu(UMBRAL) + [{'que': 'Equivalente en pesos del umbral', 'e': 'derivado', 'op': 'veces × valor diario de la UMA (%s)' % al.UMA()}]
    return {'h': h, 'fu': fu, 'ir': [ps.ARCHIVO, ps.TITULO]}


def pendientes():
    """Lo que la ficha territorial no puede afirmar: va al Registro de pendientes (pendientes.recolectar())."""
    return [{'id': PEND, 'tema': 'Evaluación territorial',
             'que': 'El uso de suelo, el programa de desarrollo urbano y el reglamento de construcción de cada municipio',
             'porque': 'Cada ayuntamiento los aprueba y los publica por su cuenta, en su gaceta o en el periódico oficial de su estado, y no hay un archivo '
                       'nacional que los reúna. La plataforma no los ha integrado: por eso la Evaluación Territorial no dice qué se puede construir ni '
                       'qué giro se permite en un predio.',
             'responsable': 'Falta de la plataforma: los documentos existen, municipio por municipio, y aún no los integramos',
             'enlace': 'https://www.gob.mx/sedatu', 'enlace_txt': 'Secretaría de Desarrollo Agrario, Territorial y Urbano',
             'aparece': [('herramienta-inspector-pregunta.html', 'Auditor · Evaluación Territorial de Inversión y Desarrollo')]}]


def chat():
    """D.ter del chat."""
    return {'rx': RX, 'no': NO, 'tit': TIT, 'pld': _pld(), 'pend': PEND, 'sug': SUG}


def instruccion_agente():
    """El párrafo que el agente lector lleva en sus instrucciones (la prueba lo busca en _comun/agente.ts)."""
    return ('Si preguntan si conviene invertir, abrir un negocio o desarrollar un proyecto inmobiliario en un estado o un municipio, no des un consejo de '
            'inversión ni digas que conviene o que no conviene')


def prueba():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import antilavado as al
    d = chat()
    plano = lambda s: ' ' + re.sub(r'[^a-z0-9 ]', ' ', s.lower()) + ' '
    rx, no = re.compile(d['rx']), re.compile(d['no'])
    if '(?<' in d['rx'] + d['no']:
        raise SystemExit('territorial.py: la expresión usa lookbehind: no vale en todos los navegadores')
    mal = [q for q in SI if not rx.search(plano(q)) or no.search(plano(q))]
    if mal:
        raise SystemExit('territorial.py: la expresión no reconoce: %s' % '; '.join(mal))
    mal = [q for q in NULOS if rx.search(plano(q)) and not no.search(plano(q))]
    if mal:
        raise SystemExit('territorial.py: la expresión atrapa una pregunta que tiene su ficha: %s' % '; '.join(mal))
    # Ningún número de fuera de la base: solo las veces, sus pesos, la UMA y el artículo del dato.
    base = ' '.join([al.V(UMBRAL), al.P(UMBRAL), al.UMA(), al.A(UMBRAL)])
    nums = lambda s: set(re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>|data-pend="[^"]*"', '', s)))
    tx = d['pld']['h'] + ' '.join(x.get('op', '') for x in d['pld']['fu'])
    fuera = sorted(nums(tx) - nums(base))
    if fuera:
        raise SystemExit('territorial.py: números que no salieron de la base antilavado: %s' % ', '.join(fuera))
    if re.search(u'[\U0001F300-\U0001FAFF\u2600-\u27BF]', json.dumps(d, ensure_ascii=False)):
        raise SystemExit('territorial.py: la ficha no lleva emojis')
    if re.search(r'\b(te conviene|no te conviene|recomendamos invertir|es buena inversion)\b', plano(json.dumps(d, ensure_ascii=False))):
        raise SystemExit('territorial.py: la ficha no da consejos de inversión')
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {p['q'] for p in json.load(f)['preguntas']}
    falta = [s for s in SUG if s not in banco]
    if falta:
        raise SystemExit('territorial.py: chips que no están en el banco del Auditor: %s' % '; '.join(falta))
    with open(os.path.join(RAIZ, 'supabase', 'functions', '_comun', 'agente.ts'), encoding='utf-8') as f:
        if instruccion_agente() not in f.read():
            raise SystemExit('territorial.py: las instrucciones del agente lector ya no traen la regla de la evaluación territorial')
    js = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'asistente-charla.js'), encoding='utf-8').read()
    for pieza in ('function territorial(', 'TER.pld', 'TER.pend', 'no es una recomendación de inversión'):
        if pieza not in js:
            raise SystemExit('territorial.py: asistente-charla.js ya no trae «%s»' % pieza)
    print('territorial.py: %d preguntas reconocidas, %d que no le tocan, ningún número de fuera de la base ✓' % (len(SI), len(NULOS)))


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        prueba()
    else:
        print(json.dumps(chat(), ensure_ascii=False, indent=1))
