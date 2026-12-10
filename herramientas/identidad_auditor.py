# -*- coding: utf-8 -*-
"""Ronda 64 (04-12-2026): el Auditor contesta sobre la propia plataforma.

Cinco temas, como respuesta de la plataforma (`plat`: sin «Ficha técnica de un ente», sin calculadora y sin dictamen):
  dif          por qué preguntarle al Auditor y no a una IA general (lo arma diferencia.py)
  privacidad   qué pasa con tus datos, tus archivos y la Contraseña del SAT
  independencia quién nos sostiene, si somos de un gobierno o de un partido, cómo saber que no inventamos y qué alcance legal tiene
  negocio      qué vendemos, cuánto cuesta, cómo funcionan los tokens y por qué se cobra
  guia         cómo usar la plataforma, paso a paso

Reglas:
  * Ningún precio, token ni conteo se escribe aquí: salen de monetizacion.PRECIO_FUNDADOR y monetizacion.contadores().
    Los montos van dentro de la marca <!--precio-fundador-->, como en las páginas.
  * Lo que se dice de la independencia y de cómo se sostiene la plataforma son las frases ya publicadas
    (INDEPENDENCIA de apartados.py; SOSTEN, NUNCA y HOY de monetizacion.py), leídas de ahí: si cambian allá, cambian aquí.
    **Nunca se dice «no recibimos dinero de gobiernos»**: la plataforma sí los atiende, con la misma regla y el mismo precio.
  * Mientras MONETIZACION siga apagado, ninguna respuesta dice «comprar» ni «pagar en línea».
  * Sin emojis, sin lookbehind en las expresiones, y cada chip debe estar en el banco del Auditor.

  python3 herramientas/identidad_auditor.py --prueba   (corre en revision.py)
"""
import html
import importlib
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NO = r'\bes cierto\b|\bdicen que\b|\bes verdad\b|https?'

# Las expresiones, en plano (sin acentos ni signos). El orden de ORDEN es el orden en que se prueban.
RX = {
    'privacidad': (
        r'\b(piden|pides|guardan|guardas|quedan|quedas|necesit\w+|doy|dar|darte|darles|usan|ocupan)\b.*\b(contrasena|ciec|e ?firma|fiel|clave del sat)\b'
        r'|\b(contrasena|ciec|e ?firma|fiel)\b.*\b(piden|pides|guardan|quedan|necesit\w+|doy|dar)\b'
        r'|\b(se quedan con|te quedas con|guardan|guardas|que hacen con|que haces con|a donde van|quien ve|venden|comparten|suben|subes) '
        r'(mi|mis|los|las) (datos|facturas|xml|archivos|informacion|contrasena|preguntas|rfc)\b'
        r'|\bes segur[oa] (usar|subir|usarte|esto|la plataforma|auditavision|darte|poner)\b|\b(mi|la) privacidad\b|\bmis datos (personales|estan)\b'),
    'independencia': (
        r'\bquien (te|los|las|lo|la) (financia|paga|patrocina|mantiene|sostiene)\b|\bquien esta detras\b|\bde quien (eres|son)\b'
        r'|\bquien es (tu|su|el) dueno\b|\bde donde sale (tu|su|el) dinero\b|\bcomo se (financian|sostienen|mantienen)\s*$'
        r'|\b(eres|son|es auditavision|es esto) (de|del) (algun |un |el |la )?(partido|gobierno|morena|pan|pri|oposicion)\b'
        r'|\b(trabajas|trabajan) para (el gobierno|un partido|algun partido|morena|la oposicion)\b'
        r'|\b(eres|son) (independientes?|imparcial(es)?|neutral(es)?)\b|\ba quien (apoyas|apoyan|le vas|le van)\b|\b(tienes|tienen) (sesgo|linea politica)\b'
        r'|\bcomo se que no (inventas|mientes|inventan|mienten|me enganas|me enganan)\b|\b(inventas|inventan|te inventas) (los |las )?(datos|cifras|cosas)\b'
        r'|\bes legal (lo que|esto|usar|auditavision|usarte)\b|\b(sustituyes|sustituyen|reemplazas|reemplazan) a (un|mi|el|los|tu) (contador|abogado|auditor|despacho)\b'
        r'|\b(eres|son|es esto|dan|das) (una )?(asesoria|un contador|un abogado)\b|\b(tiene|tienen) validez (legal|oficial)\b'
        r'|\bpor que (dices|dicen|sale|aparece) (que )?(algo |eso |esta |una cifra |un dato )?(esta |sigue )?pendiente\b'),
    'negocio': (
        r'\bmodelo de negocio\b|\bque (me )?(estas |estan )?(vendiendo|vendes|venden)\b|\bque (me )?ofrece(s|n) auditavision\b'
        r'|\bpor que (te|los) (contrataria|contrato|pagaria)\b|\bpor que (deberia |habria de |voy a )?(contratarte|contratarlos|pagarte|pagar por (esto|auditavision|la plataforma|usarte))\b'
        r'|^\s*cuanto (cuesta|cuestas|cobras|cobran)( esto| usarte| la plataforma| auditavision| el auditor| un token| una pregunta| preguntarte| un dictamen| una ficha| el plan \w+)?\s*$'
        r'|\bpor que cobran\b|^\s*(esto |la plataforma |auditavision |el auditor )?es (gratis|de paga)\s*$|\b(tiene|tienen|hay que) (costo|pagar)\b'
        r'|\b(como funcionan|que son|para que sirven|cuantos) (los |mis |tus )?tokens\b|\bque es un token\b|\bcuantos tokens\b|\bse me acabaron los tokens\b'
        r'|\b(tus|sus|los) (precios|planes|paquetes)\b|\bprecio fundador\b|\bplan (libre|pro|pyme)\b'),
    'guia': (
        r'\b(ayudame|ensename|explicame|dime) (a |como )?(usar|utilizar|usarte|manejar|navegar)\b'
        r'|\bcomo (se usa|uso|utilizo|funciona) (esto|esta (plataforma|aplicacion|app|pagina)|la (plataforma|aplicacion|app|pagina)|auditavision|el auditor)\b'
        r'|\bpor donde (empiezo|comienzo|inicio|le entro)\b|^\s*como (empiezo|comienzo)\s*$|\btutorial\b'
        r'|\b(guia|manual|instrucciones) (de uso|para usar\w*|de la plataforma|de auditavision)\b'
        r'|\bcomo (saco|genero|hago|obtengo|descargo|imprimo) (un|una|mi|el|la) (dictamen|ficha)\b'
        r'|\bcomo (guardo|se guarda)\b.*\bportafolio\b|\bpara que sirve (cada|la) pestana\b|\bque (hace|es) cada (pestana|modo)\b|\bpara que sirven los modos\b'),
}
ORDEN = ['privacidad', 'independencia', 'negocio', 'guia']
TIT = {'privacidad': 'Qué pasa con tus datos, tus archivos y tu Contraseña del SAT',
       'independencia': 'Quién sostiene a Auditavisión y hasta dónde llega lo que hace',
       'negocio': 'Qué ofrece Auditavisión, cuánto cuesta y por qué se cobra',
       'guia': 'Cómo usar Auditavisión, paso a paso'}

Q_DIF = '¿Por qué preguntarte a ti y no a ChatGPT?'
Q_NEG = 'Explica tu modelo de negocio'
Q_GUIA = 'Ayúdame a usar la aplicación'
Q_IND = '¿Quién te financia?'
Q_PRIV = '¿Se quedan con mi contraseña del SAT?'
Q_FRA = '¿Qué me puedes decir del fraude en México?'
Q_FIS = '¿Qué cambia en los impuestos en 2027?'
Q_ZAP = 'Estado de cuenta de Zapopan'
SUG = {'privacidad': [Q_IND, Q_GUIA, Q_NEG, Q_FRA],
       'independencia': [Q_DIF, Q_NEG, Q_PRIV, Q_FRA],
       'negocio': [Q_DIF, Q_GUIA, Q_IND, Q_FRA],
       'guia': [Q_FRA, Q_ZAP, Q_FIS, Q_NEG]}

# Cada pregunta con el tema que debe contestarla (None: ninguno de estos).
SI = [('explica tu modelo de negocio', 'negocio'), ('que me estas vendiendo', 'negocio'), ('por que te contrataria', 'negocio'),
      ('cuanto cuesta', 'negocio'), ('por que cobran si son transparencia', 'negocio'), ('como funcionan los tokens', 'negocio'),
      ('cuanto cuesta un dictamen', 'negocio'), ('es gratis', 'negocio'),
      ('ayudame a usar la aplicacion', 'guia'), ('ayudame a utilizar la aplicacion', 'guia'), ('como funciona esta plataforma', 'guia'),
      ('por donde empiezo', 'guia'), ('como saco un dictamen', 'guia'), ('como guardo en mi portafolio', 'guia'),
      ('quien te financia', 'independencia'), ('eres de algun partido o del gobierno', 'independencia'), ('como se que no inventas datos', 'independencia'),
      ('es legal lo que hacen', 'independencia'), ('sustituyen a un contador o abogado', 'independencia'), ('por que dices que algo esta pendiente', 'independencia'),
      ('se quedan con mi contrasena del sat', 'privacidad'), ('que hacen con mis datos', 'privacidad'), ('que hacen con mis facturas', 'privacidad'),
      ('me piden la e firma', 'privacidad'), ('es seguro subir mis xml', 'privacidad')]
NULOS = ['quien eres', 'que puedes hacer', 'hola', 'cuanto cuesta el tren maya', 'cuanto cuestan sus servicios', 'cuanto cuesta el vigia de proveedores',
         'cuanto cobra un diputado', 'que es el dictamen civico independiente', 'que es la e firma', 'quien financia a los partidos politicos',
         'cuanto cuesta el ine', 'como funciona el ramo 33', 'cuanto debe jalisco', 'que partido gobierna jalisco', 'es cierto que cobran por los datos',
         'revisa a mi proveedor en la lista 69 b', 'que es el precio de la vivienda', 'como se financia la deuda publica',
         'como reviso mis xml', 'como se sostiene auditavision', 'de que vive auditavision', 'que es el glosario']   # abre el Lector de facturas, que es mejor respuesta que la guía

MALAS = ('comprar', 'paga en línea', 'pagar en línea', 'gobiernos, partidos ni', 'ni de gobiernos', 'alucina', 'Ficha técnica de un ente', 'herramienta-calculadora')


def _e(x):
    return html.escape(str(x))


def _min(x):
    return x[0].lower() + x[1:]


def _n(v):
    return '{:,}'.format(v)


def _ap():
    """El módulo apartados que está corriendo (si es el programa principal, ese; nunca una copia recién importada)."""
    m = sys.modules.get('__main__')
    if m is not None and hasattr(m, 'INDEPENDENCIA'):
        return m
    return importlib.import_module('apartados')


def _indep():
    """Los compromisos de independencia ya publicados, por cómo empieza su título (si uno falta, la generación se detiene)."""
    pol = _ap().INDEPENDENCIA

    def de(inicio):
        for t, x in pol:
            if t.startswith(inicio):
                return '<b>%s</b> %s' % (_e(t), _e(x))
        raise SystemExit('identidad_auditor.py: INDEPENDENCIA ya no trae el compromiso «%s»' % inicio)
    return de


def _lista(xs):
    return ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else xs[0]


def _lib(n):
    return '<li>%s</li>' % n


def negocio():
    import monetizacion as mz
    P = mz.PRECIO_FUNDADOR
    a, b = mz.MARCA_PRECIO
    de = _indep()
    consumo = ''.join('<li>%s: <b>%s tokens</b>.</li>' % (_e(q), _n(t)) for _k, q, t in P['consumo'])
    paq = ''.join('<li>Paquete de <b>%s tokens</b>: %s.</li>' % (_n(p['tokens']), mz.pesos(p['precio'])) for p in P['paquetes'])
    pla = ''.join('<li><b>%s</b>: %s al mes en Precio Fundador, con %s tokens al mes. %s</li>'
                  % (_e(p['nombre']), mz.pesos(p['precio']), _n(p['tokens_mes']), _e(p['para'])) for p in P['planes'])
    med = P['medida']
    operan = _ap().SERVICIOS_OPERAN
    encargo = ('hoy, para quien tiene un código de acceso vigente' if operan == 'codigo' else 'ya operan' if operan else 'se abren con el lanzamiento')
    if mz.MONETIZACION:
        raise SystemExit('identidad_auditor.py: MONETIZACION se encendió; la respuesta del modelo de negocio dice que no hay pagos en línea y hay que cambiarla')
    return (
        '<p><b>Te ofrezco revisiones con documentos, no opiniones.</b> Leer la plataforma es gratis; usar al Auditor y sus herramientas gasta tokens, '
        'y lo que necesite a una persona investigando se cotiza por escrito. Eso es todo el modelo.</p>'
        '<div class="pd-tiempo"><p><b>Lo que es gratis, siempre</b></p><ul class="pa-lista">%s</ul>'
        '<p class="pa-chico">Plan %s: %s. Recibes <b>%s tokens</b> de bienvenida y se renuevan cada mes.</p></div>'
        '<div class="pd-tiempo"><p><b>Lo que gasta tokens, y cuántos</b></p><ul class="pa-lista">%s</ul>'
        '<p class="pa-chico">La página te dice lo que gasta cada acción antes de enviarla. Los tokens son una medida de uso en tu navegador, no dinero ni una cuenta.</p></div>'
        '<div class="pd-tiempo"><p><b>Si necesitas más</b></p>%s<ul class="pa-lista">%s%s'
        '<li><b>%s</b>: a la medida, desde %s al mes (%s).</li></ul>%s'
        '<p class="pa-chico">Hoy no hay pagos en línea: la plataforma opera con códigos piloto y promocionales, y nada se cobra en esta página. '
        'Los planes se piden en <a href="servicios.html#precio-fundador">Servicios y Planes</a>, y lo que dice «(próximamente)» ahí todavía no opera.</p>'
        '<p class="pa-chico">Un encargo (una investigación, una radiografía, un taller) se cotiza por escrito antes de empezar; %s.</p></div>'
        '<div class="pd-tiempo"><p><b>Por qué se cobra, si es transparencia</b></p><ul class="pa-lista">'
        '<li>%s</li><li>%s</li><li>%s</li></ul>'
        '<p class="pa-chico">%s</p></div>'
        '<div class="pd-tiempo"><p><b>Por qué contratarlo, y cuándo no</b></p><ul class="pa-lista">'
        '<li>Te conviene si necesitas revisar a un proveedor, una factura, un municipio o un riesgo fiscal o antilavado y quieres llevarte la respuesta con sus documentos, su folio y su huella SHA-256.</li>'
        '<li>No te conviene si buscas una asesoría legal o fiscal que firme un profesionista, o un tema que no sea dinero público, impuestos y cumplimiento en México: eso no lo hago.</li>'
        '<li>Antes de gastar un token, prueba gratis: lee una Auditoría en imágenes o abre el XML de muestra.</li></ul></div>'
        % (''.join(_lib(_e(g)) for g in P['gratis']),
           _e(P['libre']['nombre']), _e(_min(P['libre']['nota'])), _n(P['libre']['bienvenida']),
           consumo, a, paq, pla, _e(med['nombre']), mz.pesos(med['desde']), _e(_min(_lista(med['incluye']))), b,
           encargo,
           de('La consulta cívica es gratuita'), de('Lo que no está en venta'), de('Quien encarga define la pregunta'),
           _e(mz.HOY))
    )


def guia():
    import monetizacion as mz
    import asistente
    con = {k: t for k, _q, t in mz.PRECIO_FUNDADOR['consumo']}
    nom = {m[0]: m[2] for m in asistente.MODOS}
    modos = [nom[m] for m in asistente.ORDEN_AUDITOR]
    return (
        '<p><b>Se usa como una plática: eliges un modo, preguntas, revisas las fuentes y te llevas tu ficha.</b> Va paso a paso.</p>'
        '<div class="pd-tiempo"><p><b>Cuatro pasos</b></p><ul class="pa-lista">'
        '<li><b>Primero, elige el modo.</b> Arriba de la caja están %s. Si dudas, quédate en Ciudadano: contesta en corto. '
        'El Inspector es la revisión más completa y gasta más tokens (%s por pregunta, contra %s de los otros modos).</li>'
        '<li><b>Después, pregunta o adjunta.</b> Escribe como le preguntarías a un amigo: «¿cuánto debe mi estado?», «revisa este RFC». '
        'Para tus facturas usa «Adjuntar XML / CSV · Cero Contraseña»: se leen en tu navegador y nada se sube. '
        'Si no tienes una a la mano, «Probar XML de muestra» es gratis.</li>'
        '<li><b>Luego, revisa las fuentes.</b> Cada cifra trae su etiqueta (oficial, auditada o pendiente) y su documento. '
        'En las pestañas de la respuesta están «Documentos» y «Para seguir»; lo pendiente te lleva al <a href="pendientes.html">Registro de pendientes</a>, con quién lo debe.</li>'
        '<li><b>Al final, llévatela.</b> «Generar ficha» (o «Generar dictamen» en el Inspector) abre el documento con folio y huella SHA-256; gasta %s tokens. '
        '«Guardar en mi portafolio» anota la pregunta y su enlace solo en tu navegador, para volver después.</li></ul></div>'
        '<div class="pd-tiempo"><p><b>Para qué sirve cada pestaña</b></p><ul class="pa-lista">'
        '<li><b>Auditor</b>: este chat. Pregunta y te lleva al documento.</li>'
        '<li><b><a href="servicios.html">Servicios y Planes</a></b>: las revisiones del Modo Inspector, los simuladores y los planes.</li>'
        '<li><b><a href="planisferio.html">Planisferio</a></b>: el mapa de México por dimensiones, estado por estado y municipio por municipio.</li>'
        '<li><b><a href="noticias-relevantes.html">Noticiero</a></b>: las noticias del dinero público, cotejadas contra su documento.</li>'
        '<li><b><a href="participa.html">Comunidad</a></b>: el Ágora, para debatir con datos; lo que envías se revisa antes de publicarse.</li>'
        '<li><b><a href="diccionario.html">Biblioteca</a></b>: el diccionario de términos, las fuentes, el Centro de Investigaciones y la base en números.</li></ul></div>'
        '<p class="pa-chico">Si una respuesta no era lo que buscabas, dilo con «No era lo que buscaba»: ahí puedes pedir la redacción con IA o mandar tu duda al buzón, sin tus datos. '
        'No es asesoría legal ni fiscal.</p>'
        % (_e(_lista(modos)), _n(con['inspector']), _n(con['pregunta']), _n(con['dictamen']))
    )


def independencia():
    import monetizacion as mz
    de = _indep()
    C = {c[0]: c for c in mz.contadores()}
    sosten = _lista(['%s' % _e(_min(s[1])) for s in mz.SOSTEN])
    dona = ('Las donaciones todavía no se reciben: se abren con el lanzamiento, y su alcancía marcará solo lo que de verdad entre.'
            if not _ap().CANAL_DONACION else 'Las donaciones se reciben a la vista de todos, en su alcancía.')
    return (
        '<p><b>Nadie compra lo que aquí se publica, y no tienes que creerme: puedes comprobarlo.</b> Te contesto las cuatro dudas de fondo, cada una con dónde verificarla.</p>'
        '<div class="pd-tiempo"><p><b>Quién nos sostiene</b></p><ul class="pa-lista">'
        '<li>La plataforma se sostiene con %s. %s</li>'
        '<li>%s <a href="donaciones.html">%s</a></li>'
        '<li>Lo que nunca se vende: %s</li></ul></div>'
        '<div class="pd-tiempo"><p><b>¿De un partido o de un gobierno?</b></p><ul class="pa-lista">'
        '<li>De ninguno. Las mismas reglas valen para todos los gobiernos, los de antes y los de ahora; lo dicen nuestros <a href="pilares.html">pilares</a>.</li>'
        '<li>%s</li><li>%s</li><li>%s</li></ul>'
        '<p class="pa-chico">Con honestidad: gobiernos y partidos sí pueden contratar un servicio, al mismo precio que cualquiera. Lo que no pueden es cambiar lo que se publica.</p></div>'
        '<div class="pd-tiempo"><p><b>Cómo sabes que no invento</b></p><ul class="pa-lista">'
        '<li>Cada cifra trae su documento oficial y su etiqueta. Hay <b>%s</b> %s, que puedes abrir en <a href="fuentes-oficiales.html">Fuentes oficiales</a>.</li>'
        '<li>Lo que nadie ha publicado no se rellena: queda como pendiente en el <a href="pendientes.html">Registro de pendientes</a>, con el porqué, quién lo debe y dónde debería estar. '
        'Por eso a veces te digo «pendiente» o «no lo tengo».</li>'
        '<li>Si me equivoco, se corrige en público, en la <a href="comunidad-erratas.html">fe de erratas</a>; y quien es aludido tiene su <a href="derecho-de-replica.html">derecho de réplica</a>, que se publica íntegra.</li>'
        '<li>Mis respuestas las arma un buscador sobre la base, no un modelo que redacta. La redacción con IA entra solo si la pides, y cada cifra suya se coteja contra las fichas.</li></ul></div>'
        '<div class="pd-tiempo"><p><b>Es legal, y tiene un límite claro</b></p><ul class="pa-lista">'
        '<li>%s</li><li>%s</li><li>%s</li>'
        '<li><b>No sustituyo a tu contador ni a tu abogado.</b> Te doy la evidencia ordenada para que llegues con ellos mejor preparado. '
        'La ficha y el dictamen no son documentos oficiales ni peritajes, y lo dicen.</li>'
        '<li>Una coincidencia en una lista es una señal para revisar, nunca una acusación; una carpeta de investigación no es una condena.</li></ul></div>'
        '<p class="pa-chico">%s</p>'
        % (sosten, _e(mz.HOY), _e(dona), 'Ver la alcancía',
           _e(' '.join(mz.NUNCA)),
           de('Abierta a todos'), de('Lo que no está en venta'), de('En campaña'),
           _n(C['boveda'][1]), _e(C['boveda'][2]),
           de('Solo fuentes lícitas'), de('Es investigación documental'), de('De qué respondemos'),
           de('Rendimos cuentas'))
    )


def privacidad():
    return (
        '<p><b>No. Nunca te pido la Contraseña del SAT (antes CIEC) ni la e.firma, y tus archivos no se suben.</b> Si una página con nuestro nombre te las pide, no es Auditavisión.</p>'
        '<div class="pd-tiempo"><p><b>Lo que se queda en tu navegador</b></p><ul class="pa-lista">'
        '<li><b>Tus facturas XML, tus listas CSV y tus estados de resultados.</b> Las herramientas Cero Contraseña los leen ahí mismo; ningún archivo viaja a un servidor.</li>'
        '<li><b>Lo que escribes en los simuladores</b> (ingresos, gastos, montos): la cuenta se hace en tu navegador y no se envía ni se guarda.</li>'
        '<li><b>Tu portafolio, tus tokens y tu plática</b>: viven en tu navegador. El portafolio guarda la pregunta y su enlace, nunca la respuesta. Si borras los datos del sitio, se borran.</li></ul></div>'
        '<div class="pd-tiempo"><p><b>Lo que sí sale, y solo si tú lo pides</b></p><ul class="pa-lista">'
        '<li><b>La redacción con IA.</b> Solo con su botón. Antes de salir se le quitan el RFC, la CURP, el correo y el teléfono, y los montos si pedías una cuenta. '
        'Viaja a Anthropic, el proveedor de la IA; lo explica el <a href="aviso-de-privacidad.html#ia">aviso de privacidad</a>.</li>'
        '<li><b>El buzón de aprendizaje.</b> Voluntario y anónimo: ves el texto ya sin tus datos antes de enviarlo. Ojo: el filtro no reconoce nombres de personas, por eso lo revisas tú.</li>'
        '<li><b>Lo que publicas en el Ágora</b> se guarda y se revisa antes de aparecer, con un seudónimo y sin cuenta; el <a href="aviso-de-privacidad.html#agora">aviso</a> dice cómo pedir su retiro.</li>'
        '<li><b>Una solicitud de código o de servicio</b> lleva los datos de contacto que tú escribes, para poder contestarte.</li>'
        '<li><b>Una pregunta que no supe contestar</b> puede anotarse, sin tus datos, para saber qué falta en la base.</li></ul></div>'
        '<div class="pd-tiempo"><p><b>Lo que no hacemos</b></p><ul class="pa-lista">'
        '<li>No vendemos ni compartimos tus datos, y no hay publicidad.</li>'
        '<li>La medición de uso no guarda tu dirección IP, lo que escribes ni tus preguntas; respeta «No rastrear» y se apaga en el <a href="aviso-de-privacidad.html#uso">aviso de privacidad</a>.</li>'
        '<li>De las personas físicas no se publica el nombre: de las listas del SAT solo se dice si un RFC coincide.</li></ul></div>'
        '<p class="pa-chico">Puedes comprobarlo: abre las herramientas del navegador mientras revisas una factura y verás que el archivo no viaja. '
        'El detalle completo y cómo ejercer tus derechos está en el <a href="aviso-de-privacidad.html">aviso de privacidad</a>.</p>'
    )


ARMA = {'negocio': negocio, 'guia': guia, 'independencia': independencia, 'privacidad': privacidad}
PAGINA = {'dif': ('herramienta-inspector-pregunta.html', 'el Auditor'), 'negocio': ('servicios.html#precio-fundador', 'Servicios y Planes'),
          'guia': ('indice.html', 'el índice general'), 'independencia': ('servicios-por-que.html#sostenemos', 'cómo nos sostenemos'),
          'privacidad': ('aviso-de-privacidad.html', 'el aviso de privacidad')}
CLAVES = {'dif': 'por que auditavision y no chatgpt gemini claude copilot otra ia inteligencia artificial diferencia ventaja especial',
          'negocio': 'modelo de negocio que venden precios cuanto cuesta tokens planes paquetes precio fundador gratis por que cobran contratar',
          'guia': 'como usar la plataforma aplicacion ayuda guia paso a paso por donde empiezo modos pestanas xml dictamen ficha portafolio',
          'independencia': 'quien financia sostiene partido gobierno independencia imparcial inventa datos legal asesoria contador abogado pendiente',
          'privacidad': 'privacidad datos personales contrasena del sat ciec e.firma facturas xml archivos navegador cero contrasena cero ciec seguridad'}


def chat():
    """D.ide del chat: los temas en el orden en que se prueban, cada uno con su expresión, su respuesta y sus chips."""
    return [{'id': k, 'rx': RX[k], 'no': NO, 'tit': TIT[k], 'h': ARMA[k](), 'sug': SUG[k]} for k in ORDEN]


def _plano_html(h):
    h = re.sub(r'<!--.*?-->', '', h)
    h = re.sub(r'</(p|li|div|ul)>', ' ', h)
    return html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', h))).strip()


def fichas():
    """Las cinco fichas de la plataforma para la base del chat (asistente-base.js): lo que el agente lector puede citar."""
    import diferencia
    d = diferencia.chat()
    temas = [('dif', d['tit'], d['h'])] + [(k, TIT[k], ARMA[k]()) for k in ORDEN]
    return [{'t': 'faq', 'tit': tit, 'txt': _plano_html(h), 'fu': [], 'ir': list(PAGINA[k]), 'k': CLAVES[k] + ' auditavision plataforma'}
            for k, tit, h in temas]


def de_quien(q):
    """El tema que contesta una pregunta en plano, con el orden del chat (la diferencia va primero)."""
    import diferencia
    q = ' %s ' % q
    if re.search(NO, q):
        return None
    if re.search(diferencia.RX, q):
        return 'dif'
    for k in ORDEN:
        if re.search(RX[k], q.strip()) or re.search(RX[k], q):
            return k
    return None


def prueba():
    import monetizacion as mz
    temas = chat()
    P = mz.PRECIO_FUNDADOR
    base = json.dumps(P, ensure_ascii=False) + ' ' + ' '.join(_n(int(x)) for x in re.findall(r'\d+', json.dumps(P)))
    base += ' ' + ' '.join('%s %s %s' % (_n(c[1]), c[2], c[3]) for c in mz.contadores())
    nums = lambda s: set(re.findall(r'\d(?:[\d,]*\d)?(?:\.\d+)?', re.sub(r'<a [^>]*>|data-pend="[^"]*"', '', s)))
    for t in temas:
        k, h = t['id'], t['h']
        fuera = sorted(nums(h) - nums(base) - {'256'})
        if fuera:
            raise SystemExit('identidad_auditor.py --prueba: %s trae números que no salieron de la base: %s' % (k, ', '.join(fuera)))
        if mz.montos_fuera(h):
            raise SystemExit('identidad_auditor.py --prueba: %s trae un monto fuera de la marca del Precio Fundador: %s' % (k, mz.montos_fuera(h)))
        if re.search('[\U0001F000-\U0001FAFF☀-➿⬀-⯿⌀-⏿]', h):
            raise SystemExit('identidad_auditor.py --prueba: %s trae un emoji' % k)
        for mala in MALAS:
            if mala.lower() in h.lower():
                raise SystemExit('identidad_auditor.py --prueba: %s no debe decir «%s»' % (k, mala))
        if re.search(r'<li>\s*</li>|<ul[^>]*>\s*</ul>', h):
            raise SystemExit('identidad_auditor.py --prueba: %s trae una viñeta vacía' % k)
        for u in re.findall(r'href="([^"#?]+\.html)', h):
            if not os.path.exists(os.path.join(RAIZ, u)):
                raise SystemExit('identidad_auditor.py --prueba: %s liga a una página que no existe: %s' % (k, u))
        if '(?<' in t['rx'] or '(?P' in t['rx']:
            raise SystemExit('identidad_auditor.py --prueba: la expresión de %s no debe llevar lookbehind ni grupos con nombre' % k)
    H = {t['id']: t['h'] for t in temas}
    debe = {'negocio': ('Hoy no hay pagos en línea', 'tokens', 'se cotiza por escrito', 'SHA-256'),
            'guia': ('Cero Contraseña', 'Registro de pendientes', 'portafolio', 'Planisferio', 'Biblioteca'),
            'independencia': ('al mismo precio que cualquiera', 'Registro de pendientes', 'derecho de réplica', 'No sustituyo a tu contador ni a tu abogado', 'nunca una acusación'),
            'privacidad': ('Contraseña del SAT', 'e.firma', 'no se suben', 'RFC, la CURP, el correo y el teléfono', 'aviso de privacidad')}
    for k, frases in debe.items():
        for f in frases:
            if f not in H[k]:
                raise SystemExit('identidad_auditor.py --prueba: %s dejó de decir «%s»' % (k, f))
    mal = ['%s → %s (debía %s)' % (q, de_quien(q), k) for q, k in SI if de_quien(q) != k]
    mal += ['%s → %s (no debía)' % (q, de_quien(q)) for q in NULOS if de_quien(q)]
    if mal:
        raise SystemExit('identidad_auditor.py --prueba: las expresiones fallan en: %s' % '; '.join(mal))
    with open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8') as f:
        banco = {p['q'] for p in json.load(f)['preguntas']}
    sin = sorted({q for t in temas for q in t['sug'] if q not in banco})
    if sin or any(len(t['sug']) < 4 for t in temas):
        raise SystemExit('identidad_auditor.py --prueba: chips que no están en el banco del Auditor: %s' % '; '.join(sin))
    fs = fichas()
    for f in fs:
        if not os.path.exists(os.path.join(RAIZ, f['ir'][0].split('#')[0])) or len(f['txt']) < 400:
            raise SystemExit('identidad_auditor.py --prueba: la ficha «%s» quedó sin página o sin texto' % f['tit'])
    print('identidad del Auditor: %d temas sin números de fuera de la base, %d preguntas que sí y %d que no, %d fichas para el agente lector'
          % (len(temas), len(SI), len(NULOS), len(fs)))


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        prueba()
    else:
        print(json.dumps(chat(), ensure_ascii=False, indent=1))
