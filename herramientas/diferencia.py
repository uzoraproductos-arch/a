# -*- coding: utf-8 -*-
"""Ronda 64 (04-12-2026): por qué preguntarle al Auditor y no a una IA general.

«¿Por qué preguntarte a ti y no a ChatGPT?», «¿en qué te diferencias de otras inteligencias artificiales?», «¿qué tienes
de especial?», «¿por qué usar Auditavisión si ChatGPT es gratis?». La contesta el motor del chat, sin IA, como respuesta
de la plataforma (`plat`: sin «Ficha técnica de un ente», sin calculadora de impuestos y sin dictamen).

Reglas:
  * Ningún conteo se escribe aquí: salen de monetizacion.contadores(), con su operación y su liga.
  * Lo que se dice pendiente (el PEF y la RMF del año que viene) se lee de su módulo: si deja de estar pendiente, el
    renglón cambia solo.
  * No se habla mal de otras IA: se dice para qué sirve cada cosa, y que para tareas generales una IA general es mejor.
  * Sin emojis.

  python3 herramientas/diferencia.py --prueba   (corre en revision.py)
"""
import html
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# La pregunta, en plano (sin acentos ni signos) y sin lookbehind: vale igual en Python y en el navegador.
_IA = r'(chat ?gpt|gemini|copilot|claude|grok|deepseek|perplexity|meta ai)'
_OTRAS = (r'((otras?|demas|cualquier) (ia|ias|inteligencias? artificial(es)?|chatbots?|chats?|asistentes?|bots?)'
          r'|(ia|ias|inteligencias? artificial(es)?) (general(es)?|generic[ao]s?|comun(es)?|normal(es)?))')
RX = (r'\b%(ia)s\b|\b%(o)s\b'
      r'|\b(en que|como|que) te (diferencias|distingues|hace (diferente|distinto|especial|unico|mejor))\b'
      r'|\bque (tienes|tiene auditavision|tiene esta plataforma) de (especial|diferente|distinto|unico|nuevo)\b'
      r'|\bpor que (deberia |debo |habria de |tendria que |voy a )?(usarte|preguntarte|elegirte|confiar en ti|creerte|usar (a )?auditavision|elegir (a )?auditavision|confiar en auditavision|preguntarle a(l)? audit\w+)\b'
      r'|\bpor que auditavision\b|\b(cual es|que) (tu|la) (ventaja|diferencia)s? (tienes|de auditavision|frente|contra|con otr)'
      r'|\bque ventajas? tienes\b') % {'ia': _IA, 'o': _OTRAS}
# Lo que no es esta pregunta: un cotejo («¿es cierto que…?») o una nota pegada.
NO = r'\bes cierto\b|\bdicen que\b|\bes verdad\b|https?'
TIT = 'Por qué preguntarle al Auditor y no a una IA general'

# Los chips de seguimiento: cada uno debe estar en el banco del Auditor (la prueba lo revisa).
SUG = ['¿Qué me puedes decir del fraude en México?',
       '¿Desde qué renta mensual aplica la ley antilavado a quien arrienda un inmueble?',
       '¿Qué cambia en los impuestos en 2027?',
       'Estado de cuenta de Zapopan']

# Los conteos que se enseñan: (clave de monetizacion.contadores(), cómo se dice aquí).
CUENTA = [('boveda', 'documentos oficiales guardados con su huella'),
          ('contratos', None),
          ('69b', None),
          ('municipios', 'municipios y alcaldías con su ficha')]

SI = ['por que preguntarte a ti y no a chatgpt', 'por que preguntarte a ti y no a gemini', 'por que usar auditavision si chatgpt es gratis',
      'en que te diferencias de otras inteligencias artificiales', 'que tienes de especial', 'eres mejor que claude', 'y copilot no sirve para esto',
      'por que deberia confiar en ti', 'que te hace diferente', 'para que te uso si ya tengo una ia general', 'por que auditavision']
NULOS = ['quien eres', 'que puedes hacer', 'cuanto gana claudia sheinbaum', 'que es la lista 69 b', 'es cierto que chatgpt dice que la deuda bajo',
         'cuanto debe jalisco', 'que tiene de especial el ramo 33', 'en que se diferencia el ramo 28 del ramo 33', 'hola']


def _chip(e, p=None):
    return '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s"' % p if p else '', 'auditada' if e == 'derivado' else e)


def _n(v):
    return '{:,}'.format(v)


def _pendientes():
    """Lo que hoy sigue pendiente del año que viene, leído de su módulo: [(nombre, quién lo debe, id de su ficha o None)]."""
    import presupuesto_modulos as pm
    sale = []
    with open(os.path.join(RAIZ, 'docs', 'fiscal-2027', 'calendario-y-pendientes-2027.json'), encoding='utf-8') as f:
        fis = json.load(f)
    for p in fis['pendientes']:
        if p['id'].startswith('rmf-') and p.get('estado') == 'pendiente':
            sale.append((p['concepto'].split(' y sus ')[0], p['quien'], 'fiscal-' + p['id']))
    if pm.pef27() is None:
        anio = re.search(r'\d{4}', sale[0][0] if sale else '')   # el año sale del nombre de la RMF pendiente, no se escribe
        if anio:
            sale.append(('Presupuesto de Egresos de la Federación %s' % anio.group(0), 'Cámara de Diputados y DOF', None))
    return sale


def chat():
    """D.dif del chat: la expresión de la pregunta, la respuesta armada y sus chips de seguimiento."""
    import monetizacion
    C = {c[0]: c for c in monetizacion.contadores()}
    falta = [k for k, _ in CUENTA if k not in C]
    if falta:
        raise SystemExit('diferencia.py: monetizacion.contadores() ya no trae: %s' % ', '.join(falta))
    cuenta = ''.join('<li><b>%s</b> %s. %s <span class="pa-chico">%s.</span></li>'
                     % (_n(C[k][1]), html.escape(tx or C[k][2]), _chip('derivado'), html.escape(C[k][3][0].upper() + C[k][3][1:]))
                     for k, tx in CUENTA)
    pend = _pendientes()
    ej = ''
    if pend:
        ej = (' Hoy, por ejemplo, %s: no te damos una cifra de memoria, te decimos quién la debe y dónde va a salir.'
              % ' y '.join('la <b>%s</b> sigue %s' % (html.escape(n), _chip('pendiente', p)) if n.startswith('Resol')
                           else 'el <b>%s</b> sigue %s' % (html.escape(n), _chip('pendiente', p)) for n, _, p in pend))
    gratis = [g for g in monetizacion.PRECIO_FUNDADOR['gratis'] if re.match(r'(El|La|Las) ', g)]
    h = (
        '<p><b>Porque aquí cada cifra llega con su documento, y lo que no tiene documento se dice.</b> '
        'Una IA general (ChatGPT, Gemini, Claude o Copilot) redacta bien sobre casi cualquier tema. Yo hago una sola cosa: '
        'seguir el dinero público de México con evidencia que tú puedes comprobar.</p>'
        '<div class="pd-tiempo"><p><b>Cuatro diferencias que puedes verificar</b></p><ul class="pa-lista">'
        '<li><b>Cada cifra trae su documento y su estado.</b> %s es la que se tomó tal cual de su documento oficial; %s, la que calculamos con cifras oficiales, '
        'con la operación a la vista; %s, la que nadie ha publicado, con el nombre de quien la debe.%s</li>'
        '<li><b>Tus archivos no salen de tu navegador.</b> Las herramientas Cero Contraseña leen tus facturas XML y tus listas ahí mismo: nada se sube, '
        'y nunca te pedimos la Contraseña del SAT ni la e.firma. Si pides la redacción con IA, tu pregunta viaja sin RFC, CURP, correo ni teléfono; '
        'lo explica el <a href="aviso-de-privacidad.html#ia">aviso de privacidad</a>.</li>'
        '<li><b>Te llevas una ficha o un dictamen que se puede comprobar.</b> Cada uno lleva folio y huella SHA-256: quien abra su enlace lo vuelve a armar con la misma base, '
        'y si cambió una letra, la huella no coincide. No es un documento oficial ni un peritaje, y lo dice.</li>'
        '<li><b>No mezclo mediciones ni convierto señales en acusaciones.</b> Una encuesta del INEGI no se suma con las carpetas de investigación; '
        'lo que declaró una autoridad va aparte de lo que es solo una señal para revisar; una carpeta no es una condena y un monto por aclarar no es un daño probado.</li>'
        '</ul></div>'
        '<div class="pd-tiempo"><p><b>Lo que hay detrás, contado de la base</b></p><ul class="pa-lista">%s</ul>'
        '<p class="pa-chico">Son conteos de los archivos de la plataforma; cada uno se revisa en <a href="biblioteca-base.html">La base de datos, en números</a>.</p></div>'
        '<div class="pd-tiempo"><p><b>Con honestidad: para qué no soy la mejor opción</b></p><ul class="pa-lista">'
        '<li>Para redactar un correo, traducir, programar, resumir un libro o platicar de cualquier otro tema, <b>una IA general es mejor</b>. Puedes usar las dos.</li>'
        '<li>Una IA general con búsqueda también puede llegar a documentos oficiales. La diferencia es que aquí el cotejo ya está hecho, queda a la vista y se repite igual cada vez.</li>'
        '<li>Mis respuestas las arma un buscador sobre la base, no un modelo que redacta: por eso no invento, y por eso a veces contesto «no lo tengo». '
        'La redacción con IA entra solo si tú la pides, y cada cifra suya se coteja contra las fichas.</li>'
        '<li>No soy asesoría legal ni fiscal, y solo sé de dinero público, impuestos y cumplimiento en México.</li></ul></div>'
        '<p><b>¿Y el costo?</b> Leer %s es gratis. Una pregunta al Auditor gasta tokens, y la página te dice cuántos antes de enviarla. '
        'Lo que obtienes a cambio es una respuesta que no tienes que volver a verificar por tu cuenta, porque ya trae con qué.</p>'
        '<p class="pa-chico">Ponme a prueba con una de estas preguntas y abre los documentos que cite.</p>'
        % (_chip('oficial'), _chip('derivado'), _chip('pendiente'), ej, cuenta,
           ', '.join(html.escape(g[0].lower() + g[1:]) for g in gratis[:-1]) + ' y ' + html.escape(gratis[-1][0].lower() + gratis[-1][1:]))
    )
    return {'rx': RX, 'no': NO, 'tit': TIT, 'h': h, 'sug': SUG}


def prueba():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import monetizacion
    d = chat()
    # 1. Ningún número de fuera de la base (conteos, sus etiquetas y operaciones, y los nombres de lo pendiente).
    base = ' '.join('%s %s %s' % (_n(c[1]), c[2], c[3]) for c in monetizacion.contadores()) + ' ' + ' '.join(n for n, _, _ in _pendientes())
    nums = lambda s: set(re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'<a [^>]*>|data-pend="[^"]*"', '', s)))
    nombres = {'256'}   # SHA-256 es el nombre del algoritmo, no una cifra
    fuera = sorted(nums(d['h']) - nums(base) - nombres)
    if fuera:
        raise SystemExit('diferencia.py --prueba: números que no salieron de la base: %s' % ', '.join(fuera))
    # 2. La expresión separa la pregunta.
    rx, no = re.compile(d['rx']), re.compile(d['no'])
    es = lambda q: bool(rx.search(' %s ' % q)) and not no.search(' %s ' % q)
    mal = [q for q in SI if not es(q)] + ['(no) ' + q for q in NULOS if es(q)]
    if mal:
        raise SystemExit('diferencia.py --prueba: la expresión falla en: %s' % '; '.join(mal))
    if '(?<' in RX or '(?P' in RX:
        raise SystemExit('diferencia.py --prueba: la expresión no debe llevar lookbehind ni grupos con nombre')
    # 3. Sin emojis, sin hablar mal de nadie, sin ofrecer la calculadora de impuestos ni la ficha de un ente.
    if re.search('[\U0001F000-\U0001FAFF☀-➿⬀-⯿⌀-⏿]', d['h']):
        raise SystemExit('diferencia.py --prueba: la respuesta trae un emoji')
    for mala in ('alucina', 'miente', 'mentir', 'no sirve', 'inútil', 'peor que', 'Ficha técnica de un ente', 'herramienta-calculadora'):
        if mala.lower() in d['h'].lower():
            raise SystemExit('diferencia.py --prueba: la respuesta no debe decir «%s»' % mala)
    for debe in ('ChatGPT, Gemini, Claude o Copilot', 'una IA general es mejor', 'SHA-256', 'Cero Contraseña', 'carpetas de investigación', 'est-pendiente'):
        if debe not in d['h']:
            raise SystemExit('diferencia.py --prueba: la respuesta dejó de decir «%s»' % debe)
    # 4. Las ligas existen y los chips están en el banco.
    for u in re.findall(r'href="([^"#?]+\.html)', d['h']):
        if not os.path.exists(os.path.join(RAIZ, u)):
            raise SystemExit('diferencia.py --prueba: liga a una página que no existe: %s' % u)
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {p['q'] for p in json.load(f)['preguntas']}
    sin = [q for q in d['sug'] if q not in banco]
    if sin or len(d['sug']) < 4:
        raise SystemExit('diferencia.py --prueba: chips que no están en el banco del Auditor: %s' % '; '.join(sin))
    print('diferencia: la respuesta usa solo conteos de la base (%d números), %d preguntas que sí y %d que no, %d chips del banco'
          % (len(nums(d['h'])), len(SI), len(NULOS), len(d['sug'])))


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if '--prueba' in sys.argv:
        prueba()
    else:
        print(json.dumps(chat(), ensure_ascii=False, indent=1))
