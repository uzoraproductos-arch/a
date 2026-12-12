# -*- coding: utf-8 -*-
"""Calculadora Cívica › la Estación Ciudadana y Patrimonial (Ronda 85, 12-12-2026).

La portada de la herramienta (herramienta-calculadora.html) deja de ser la
lista de «las 9 aplicaciones» y pasa a ser una estación en cuatro pestañas,
con el molde de los Observatorios (mo_observatorio.py: sus pestañas, su banda
de Auditorías en imágenes y sus botones al Auditor). **No trae cifras propias
ni copia ninguna cuenta**: cada pestaña lleva entero el bloque de su
aplicación (el mismo de cc_ticket, cc_laboral, cc_predial, cc_inmueble,
cc_bolsa, cc_reloj y del simulador «Reparte el presupuesto», que siguen vivas
en su página).

Lo que no va embebido, y por qué:
- «Tú contra ellos» (cc_compara) escribe su ancla #cargo= en la dirección y
  repite ids dentro de su propio bloque: va como tarjeta a su página.
- El Estado de cuenta administrativo pesa más que toda la Estación: tarjeta.

Cada aplicación conserva su raíz y su guion; ninguna repite un id de otra
(am_observatorio.revisa() lo comprueba: si dos chocan, la generación se detiene).
"""
import re

import cc_bolsa
import cc_inmueble
import cc_laboral
import cc_predial
import cc_reloj
import cc_ticket
import mo_observatorio as ob

ARCHIVO = 'herramienta-calculadora.html'
TITULO = 'Estación Ciudadana y Patrimonial'
ESTILOS = ['cc-ticket.css', 'cc-inmueble.css', 'cc-predial.css', 'cc-reloj.css', 'mo-observatorio.css']
SCRIPTS = ['cc-ticket.js', 'cc-laboral.js', 'municipios-efipem.js', 'cc-predial.js', 'cc-inmueble.js', 'cc-bolsa.js', 'cc-reloj.js',
           'simulador-cero.js', 'mo-observatorio.js']

# (ancla, nombre, trazo de auditor_bento.TRAZOS, frase)
PESTANAS = [
    ('sueldo', 'Tu sueldo y tus impuestos', 'factura', 'Lo que te retienen, a dónde va y lo que te toca al salir'),
    ('patrimonio', 'Tu patrimonio y tu casa', 'casa', 'El predial, la venta de un inmueble y tus inversiones'),
    ('deuda', 'El reloj de la deuda', 'moneda', 'Lo que el país debe y paga, por segundo'),
    ('presupuesto', 'Reparte el presupuesto', 'panel', 'Desde cero, o con el ejemplo oficial'),
]

# Las preguntas de los dos botones al Auditor: deben estar en el banco (preguntas_auditor.json).
PREGUNTA_CIUDADANO = 'Dame mi estado de cuenta cívico'
PREGUNTA_INSPECTOR = '¿Cuánto es la deuda pública?'

# Las Auditorías en imágenes de la banda: solo sus ids; el título, la página, el expediente y la miniatura salen del
# catálogo único (ob.relacionadas()). Una que no exista detiene la generación.
AUDITORIAS = ['salario-recaudacion', 'reforma-fiscal-2027', 'deuda-soberana', 'deuda-congreso-2027', 'antilavado-inmobiliario', 'ramo-33']

FISCAL = 'fiscal-simulador-2027.html'
PLD = 'pld-simulador-antilavado.html'
COMPARA = 'herramienta-calculadora-compara.html'
RADAR = 'radar-estado-de-cuenta.html'
PAQUETE = 'numeros-paquete-2027-simulador.html'
DINERO = 'planisferio-dinero.html'
PL_DEUDA = 'planisferio.html?d=deuda'
PL_FINANCIERA = 'planisferio.html?d=financiera'


def _solo_oficiales(h):
    """Los escenarios de un toque del ticket: en la Estación quedan solo los que son cifra oficial de la base (el
    salario mínimo de la CONASAMI y el tope del subsidio al empleo). Los ingresos de ejemplo siguen en su página."""
    h, n = re.subn(r'\n?<button type="button" class="ct-preset" data-monto="[^"]*"><b>[^<]*</b><small>[^<]*</small></button>', '', h)
    if not n or 'ct-preset-of' not in h:
        raise SystemExit('cc_estacion.py: no encontré los escenarios rápidos del ticket (cambió cc_ticket.py)')
    return h


def _tarjetas(ligas, ident=''):
    """Accesos a una página propia: (href, trazo, nombre, frase)."""
    return ('<div class="mob-mapas"%s>%s</div>'
            % (' id="%s"' % ident if ident else '', ''.join('<a class="mob-mapa" href="%s">%s<b>%s</b><span>%s</span></a>' % (h, ob.ico(t, 22), ob.esc(n), ob.esc(f))
                      for h, t, n, f in ligas)))


def _indice(ligas):
    """«En esta pestaña»: las aplicaciones que trae, para saltar a cada una. (ancla, nombre)."""
    return ('<ul class="mob-idx" aria-label="En esta pestaña"><li class="mob-idx-et">En esta pestaña</li>%s</ul>'
            % ''.join('<li><a href="#%s">%s</a></li>' % (a, ob.esc(n)) for a, n in ligas))


def temprano():
    # #ctPaso<n> es una cuenta del ticket: abre la pestaña del sueldo. Lo demás lo resuelve mo-observatorio.js.
    return ob.temprano_de(PESTANAS, {'ctPaso': 'sueldo'})


def construir(base, ref, reparte):
    """reparte: el bloque del simulador «Reparte el presupuesto» (apartados.simulador(), el mismo de su página)."""
    import am_observatorio
    ticket = _solo_oficiales(cc_ticket._completo(base, ref))
    laboral = cc_laboral.construir(base, ref)
    predial = cc_predial.construir(base, ref)
    inmueble = cc_inmueble.construir(base, ref)
    bolsa = cc_bolsa.construir(base, ref)
    reloj = cc_reloj.construir(base, ref)
    # El rótulo «Calculadora Cívica · aplicación N» es de la página de cada aplicación: aquí la pestaña ya dice dónde estás.
    sin = lambda h: re.sub(r'\s*<p class="c[a-z]-kicker">[^<]*</p>', '', h)
    ticket, laboral, predial, inmueble, bolsa, reloj = (sin(x) for x in (ticket, laboral, predial, inmueble, bolsa, reloj))
    cabeza = ob.tabs(PESTANAS) + ''.join(ob.panel(PESTANAS, p[0], '') for p in PESTANAS)
    am_observatorio.revisa([('la estación', cabeza), ('el ticket', ticket), ('el finiquito', laboral), ('el predial', predial),
                            ('el inmueble', inmueble), ('la bolsa', bolsa), ('el reloj', reloj), ('el reparto', reparte)])

    def sec(tit, h):
        return '<section class="mob-sec"><h2 class="mob-sec-tit">%s</h2>\n%s\n</section>' % (tit, h)

    p1 = (_indice([('ctRaiz', 'Tu estado de cuenta cívico'), ('clRaiz', 'Tu finiquito o tu liquidación'), ('mobMas-sueldo', 'Tú contra ellos y el Simulador Fiscal')]) +
          ticket + sec('Tu finiquito o tu liquidación', laboral) +
          _tarjetas([(COMPARA, 'personas', 'Tú contra ellos', 'Tu ingreso frente al de quienes legislan, juzgan y gobiernan, cargo por cargo'),
                     (FISCAL, 'moneda', 'Simulador y Blindaje Fiscal', 'RESICO, tu declaración anual y qué régimen te conviene')], 'mobMas-sueldo') +
          ob._fondo([(cc_ticket.PORTADA, 'Tu estado de cuenta, en su página', 'Las cuatro cuentas, cada una con su liga para repetirla'),
                     ('herramienta-calculadora-laboral.html', 'Tu finiquito o tu liquidación, en su página', 'Renglón por renglón, con su artículo'),
                     (COMPARA, 'Tú contra ellos', 'Con el documento de cada cifra')]))
    p2 = (_indice([('cpRaiz', 'Tu impuesto predial'), ('ciRaiz', 'Vendes una casa o un terreno'), ('cbRaiz', 'Inviertes en la bolsa'), ('mobMas-patrimonio', 'Simulador Antilavado')]) +
          predial + sec('Vendes una casa o un terreno', inmueble) + sec('Inviertes en la bolsa', bolsa) +
          _tarjetas([(PLD, 'escudo', 'Simulador Antilavado', 'Si rentas, vendes o intermedias inmuebles: umbrales, avisos y calendario')], 'mobMas-patrimonio') +
          ob._fondo([('herramienta-calculadora-predial.html', 'Tu impuesto predial, en su página', 'Con la liga para repetir tu cuenta y su informe'),
                     ('herramienta-calculadora-inmueble.html', 'Vendes una casa o un terreno, en su página', 'El ISR de la venta, paso por paso'),
                     ('herramienta-calculadora-bolsa.html', 'Inviertes en la bolsa, en su página', 'Acciones y dividendos')]))
    p3 = (reloj +
          _tarjetas([(RADAR, 'edificio', 'Estado de cuenta administrativo', 'Gobiernos, Congreso y Corte: lo que entra, lo que sale y lo que deben'),
                     (PL_DEUDA, 'mapa', 'La deuda en el Planisferio', 'Entidad por entidad y municipio por municipio')]) +
          ob._fondo([('herramienta-calculadora-reloj.html', 'El reloj de la deuda, en su página', 'Con su enlace para compartir cada vista')]))
    p4 = (reparte +
          _tarjetas([(PAQUETE, 'panel', 'Simulador del Paquete Económico', 'Mueve los supuestos de Hacienda y mira qué cambia'),
                     (DINERO, 'moneda', 'Cuánto dinero es', 'Los contadores del presupuesto y los orígenes del ingreso'),
                     (PL_FINANCIERA, 'mapa', 'Los presupuestos en el Planisferio', 'Lo que baja de la Federación y lo que cobra cada estado')]) +
          ob._fondo([('simulador-presupuesto.html', 'Reparte el presupuesto, en su página', 'Con sus dos escenarios y su descarga')]))
    P = PESTANAS
    return ('<div class="mob mob-cc-raiz" id="mobRaiz">\n'
            '<div class="mob-tabs" id="mobTabs" role="tablist" aria-label="Las cuatro vistas de la Estación">%s</div>\n'
            '%s\n%s\n%s\n%s\n%s\n%s\n</div>'
            % (ob.tabs(P), ob.panel(P, 'sueldo', p1), ob.panel(P, 'patrimonio', p2), ob.panel(P, 'deuda', p3), ob.panel(P, 'presupuesto', p4),
               ob.relacionadas(AUDITORIAS, 'Auditorías en imágenes relacionadas',
                               'Investigaciones sobre el salario, los impuestos, la deuda y tu patrimonio, paso a paso y con su expediente. '
                               'Guárdalas en tu portafolio para seguirlas.'),
               ob.puente([('ciudadano', 'Ciudadano', PREGUNTA_CIUDADANO, 'Tu sueldo, tus impuestos y a dónde van, en corto', 'usuario'),
                          ('inspector', 'Inspector', PREGUNTA_INSPECTOR, 'El saldo, su costo y lo que la base no cubre', 'lupa')])))
