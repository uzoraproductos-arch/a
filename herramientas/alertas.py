#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 72 (09-12-2026): el recuadro para suscribirse a las alertas por correo y su texto del aviso de privacidad.

Los temas viven en cuatro sitios que deben decir lo mismo: aquí (`TEMAS`), la tabla `suscriptores_alertas` (migración
`20261209000001`), `supabase/functions/_comun/alertas.ts` y `assets/auditor/js/alertas.js` (que los lee del recuadro).
`prueba_alertas.py` los compara. Un tema nuevo entra en los tres primeros, con su migración.

`ENVIOS` dice si las alertas ya salen. Mientras sea False, el recuadro lo dice con todas sus letras: quien se anota
queda en la lista y confirma su correo, pero todavía no recibe nada. Se cambia a True solo cuando exista el envío.
"""
import html

MIGRACION = ('supabase', 'migrations', '20261209000001_alertas.sql')
# (id, cómo se lee en el recuadro, marcado al abrir)
TEMAS = [('noticiero', 'Notas verificadas del Noticiero', True),
         ('auditorias', 'Nuevas investigaciones y Auditorías en imágenes', True),
         ('antilavado', 'Antilavado para inmobiliarias', False),
         ('fiscal', 'Fiscal y reforma', False)]
PAGINA = 'noticias-relevantes.html'       # ahí llegan las ligas de confirmar y de baja
SCRIPT = 'alertas.js'
ENVIOS = False
DIAS_SIN_CONFIRMAR = 7


def recuadro():
    """El recuadro de suscripción. Sin JavaScript no se puede enviar, y lo dice."""
    temas = ''.join('<label class="av-al-tema"><input type="checkbox" name="tema" value="%s"%s> <span>%s</span></label>'
                    % (i, ' checked' if marcado else '', html.escape(n)) for i, n, marcado in TEMAS)
    cuando = ('' if ENVIOS else
              ' <b>Los envíos todavía no empiezan</b>: al anotarte quedas en la lista para cuando salgan.')
    return ('<section class="av-alertas" id="alertas" aria-labelledby="avAlT">'
            '<h2 class="av-al-tit" id="avAlT">Recibe alertas de nuevas investigaciones y notas verificadas</h2>'
            '<p class="av-al-txt">Deja tu correo y elige tus temas. Sin publicidad, y te das de baja en un clic.%s</p>'
            '<form class="av-al-form" id="avAlForm" novalidate>'
            '<fieldset class="av-al-temas"><legend>Temas</legend>%s</fieldset>'
            '<div class="av-al-fila"><label class="av-al-et" for="avAlCorreo">Tu correo</label>'
            '<input class="av-al-in" id="avAlCorreo" name="correo" type="email" inputmode="email" autocomplete="email" maxlength="254" required>'
            '<button class="av-al-btn" type="submit">Suscribirme</button></div></form>'
            '<p class="av-al-est" id="avAlEst" role="status" aria-live="polite"></p>'
            '<p class="av-al-nota">Te llegará un correo para confirmar que eres tú; sin confirmar, tu correo se borra solo en %d días. '
            'Guardamos solo tu correo y tus temas: <a href="aviso-de-privacidad.html#alertas">aviso de privacidad</a>.</p>'
            '<noscript><p class="av-al-nota">La suscripción necesita JavaScript.</p></noscript>'
            '</section>') % (cuando, temas, DIAS_SIN_CONFIRMAR)


def privacidad():
    """La sección #alertas del aviso de privacidad."""
    temas = ', '.join(html.escape(n.lower()) for _i, n, _m in TEMAS)
    return {'id': 'alertas', 'titulo': 'Las alertas por correo: qué se guarda y cómo darte de baja',
            'texto': 'Suscribirte es voluntario, se confirma por correo y se borra con un clic (09-12-2026).', 'tarjetas': [],
            'bloque': ('<p><b>Suscribirte es voluntario.</b> En el Noticiero y en el Centro de Investigaciones hay un recuadro para recibir alertas por correo. '
                       'Nada se guarda si no escribes tu correo y pulsas «Suscribirme».</p>\n'
                       '<p><b>Qué se guarda</b> en nuestra base (Supabase): tu correo, los temas que elegiste (%s), una llave al azar que sirve para confirmar y para darte de baja, '
                       'si ya confirmaste y la fecha en que te anotaste. <b>No se guarda tu nombre, la huella de tu conexión junto a tu correo ni qué abres o lees</b>; '
                       'una huella cifrada de la conexión (no tu dirección IP) se usa solo para limitar los intentos por hora.</p>\n'
                       '<p><b>Doble confirmación.</b> Al anotarte te mandamos un correo con una liga para confirmar que eres tú: así nadie puede suscribir a otra persona. '
                       'Ese correo sale por el servicio <b>Resend</b> (en Estados Unidos), que recibe para eso tu dirección. '
                       'Si no confirmas, tu correo se borra solo a los %d días; si el correo de confirmación no puede salir, tu suscripción no se guarda.</p>\n'
                       '<p><b>Para qué:</b> solo para avisarte de las investigaciones y las notas verificadas de los temas que elegiste. No mandamos publicidad, '
                       'no compartimos ni vendemos la lista, y no la usamos para nada más.%s</p>\n'
                       '<p><b>Baja en un clic.</b> El correo de confirmación y cada alerta traen una liga de baja: al abrirla, <b>tu renglón se borra entero</b>, sin iniciar sesión y sin preguntas. '
                       'Si ya no tienes ese correo, escríbenos y lo borramos.</p>\n'
                       '<p><b>Quién lo ve:</b> nadie desde la página. La administración, con sesión de dos factores, solo puede ver cuántas suscripciones hay por tema, no los correos; '
                       'los correos solo los lee el programa que envía.</p>')
            % (temas, DIAS_SIN_CONFIRMAR, '' if ENVIOS else ' Las alertas todavía no se envían: por ahora solo se guarda tu lugar en la lista.')}
