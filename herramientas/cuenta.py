"""La página de la cuenta por correo, `mi-cuenta.html` (Ronda 86, 12-12-2026, decisión del autor).

Quien quiere llevar su billetera de tokens de un dispositivo a otro inicia sesión con su correo, sin contraseña (un
enlace de Supabase Auth). La página la pinta `assets/auditor/js/cuenta.js`, que solo se baja aquí o cuando el navegador
ya tiene sesión; quien no inicia sesión sigue con su billetera del navegador (`tokens.js`), igual que siempre.

Reglas:
  * Aquí no hay un solo botón de «comprar» ni de «pagar» mientras `monetizacion.MONETIZACION` siga apagado: `pagina()`
    detiene la generación si se enciende, para que el texto de los pagos se escriba con el interruptor ya decidido.
  * Ningún número se escribe: los tokens de la bienvenida salen de `PRECIO_FUNDADOR`.
  * Sin emojis: trazos de `auditor_bento`. Todo lo que llega de la base se pinta como texto.
  * No es la sesión de la administración (esa vive en su pestaña y pide dos factores).
"""
import auditor_bento
import monetizacion

ARCHIVO = 'mi-cuenta.html'
AVISO = 'aviso-de-privacidad.html#cuentas-pagos'


def pagina(auditor):
    if monetizacion.MONETIZACION:
        raise SystemExit('cuenta.py: MONETIZACION se encendió; mi-cuenta.html dice que los pagos en línea no están abiertos y hay que cambiarla')
    bien = monetizacion.PRECIO_FUNDADOR['libre']['bienvenida']
    ico = auditor_bento.ico
    cuerpo = '''<div class="mc" id="mcRaiz">
        <noscript><p class="mc-nota">Para iniciar sesión hace falta JavaScript. Sin él, la plataforma se lee igual y tu billetera vive en este navegador.</p></noscript>
        <p class="mc-estado" id="mcAviso" role="status" aria-live="polite"></p>
        <section class="mc-caja" id="mcEntra" aria-labelledby="mcEntraT">
          <h2 id="mcEntraT">%(i_usuario)s Entra con tu correo, sin contraseña</h2>
          <p>Te mandamos un enlace a tu correo; al abrirlo desde este mismo navegador quedas dentro. No hay contraseña que recordar ni que te puedan robar.</p>
          <form class="mc-form" id="mcForm" novalidate>
            <label for="mcCampo">Tu correo</label>
            <div class="mc-fila">
              <input class="mc-campo" id="mcCampo" type="email" inputmode="email" autocomplete="email" maxlength="254" placeholder="tu@correo.mx" required>
              <button class="sz-btn sz-btn-of" type="submit" id="mcEnviar">Enviarme el enlace</button>
            </div>
            <p class="mc-nota">Al pedir el enlace aceptas que guardemos tu correo para tu cuenta. Qué se guarda y cómo darte de baja está en el
              <a href="%(aviso)s">aviso de privacidad</a>.</p>
          </form>
          <ul class="mc-puntos">
            <li>%(i_check)s <span><b>Es opcional.</b> Sin cuenta todo sigue igual: tu billetera vive en este navegador.</span></li>
            <li>%(i_check)s <span><b>Tu saldo te sigue.</b> Con cuenta, tus tokens quedan guardados y los ves en cualquier dispositivo donde entres.</span></li>
            <li>%(i_check)s <span><b>Nadie pierde ni duplica.</b> Una cuenta nueva nace con los %(bien)d tokens del plan Libre; si este navegador ya canjeó un código, sus tokens pasan a tu cuenta una sola vez.</span></li>
          </ul>
        </section>
        <section class="mc-caja" id="mcDentro" aria-labelledby="mcDentroT" hidden>
          <h2 id="mcDentroT">%(i_usuario)s Tu cuenta</h2>
          <dl class="mc-datos">
            <div><dt>Correo</dt><dd id="mcCorreo"></dd></div>
            <div><dt>Tu saldo</dt><dd id="mcSaldo"></dd></div>
            <div><dt>Tu plan</dt><dd id="mcPlan"></dd></div>
          </dl>
          <p class="mc-acc"><a class="sz-btn sz-btn-of" href="%(auditor)s">Ir al Auditor</a>
            <button class="sz-btn" type="button" id="mcActualiza">Actualizar</button>
            <button class="sz-btn" type="button" id="mcSalir">Cerrar sesión</button></p>
          <h3>Tus últimos movimientos</h3>
          <ul class="mc-movs" id="mcMovs"></ul>
          <p class="mc-nota" id="mcSinMovs" hidden>Todavía no hay movimientos.</p>
          <p class="mc-nota">De cada gasto se guarda la acción, los tokens y la fecha; nunca la pregunta que hiciste.
            Para darte de baja y borrar tu cuenta, sigue lo que dice el <a href="%(aviso)s">aviso de privacidad</a>.</p>
        </section>
        <section class="mc-caja mc-suave" aria-labelledby="mcMasT">
          <h2 id="mcMasT">%(i_moneda)s Para tener más tokens</h2>
          <p>Los pagos en línea todavía no están abiertos: hoy los tokens extra se dan con un código. Cuando se abran, se pagará con Mercado Pago,
            y la plataforma nunca verá ni guardará el número de tu tarjeta.</p>
          <p class="mc-acc"><a class="sz-btn" href="canjea-tu-codigo.html?volver=%(yo)s">Canjear o solicitar un código</a>
            <a class="sz-btn" href="servicios.html#precio-fundador">Ver los planes</a></p>
        </section>
      </div>''' % {'i_usuario': ico('usuario', 22), 'i_check': ico('check', 18), 'i_moneda': ico('moneda', 22), 'aviso': AVISO,
                   'bien': bien, 'auditor': auditor, 'yo': ARCHIVO}
    return {
        'archivo': ARCHIVO, 'menu': 'Mi cuenta', 'menu_archivo': ARCHIVO, 'padre': (auditor, 'Auditor'),
        'icono': '🔑', 'titulo': 'Mi cuenta', 'lema': 'Tu billetera de tokens, en cualquier dispositivo',
        'entrada': 'Inicia sesión con tu correo, sin contraseña, y tu saldo de tokens te sigue a cualquier dispositivo. Es opcional: sin cuenta, la plataforma funciona igual.',
        'descripcion': 'Inicia sesión en Auditavisión con tu correo, sin contraseña, para llevar tu billetera de tokens a cualquier dispositivo.',
        'estilos': ['cuenta.css'],
        'secciones': [{'id': 'cuenta', 'titulo': 'Tu cuenta', 'sin_cab': True, 'texto': '', 'tarjetas': [], 'bloque': cuerpo}],
    }


# Lo que este navegador guarda con una cuenta (lo lee _AV_NAVEGADOR de apartados.py).
NAVEGADOR = [
    ('Tu sesión de la cuenta por correo', 'av-cuenta',
     'Solo si inicias sesión con tu correo en «Mi cuenta»: las dos llaves de tu sesión (las da nuestra base y se renuevan solas), cuándo vence y tu correo, '
     'para que no tengas que pedir el enlace en cada visita. «Cerrar sesión» las borra de este navegador.'),
    ('El enlace de tu cuenta, en camino', 'av-cuenta-espera',
     'Solo la hora en que pediste el enlace de tu cuenta, para que al abrirlo llegues a «Mi cuenta». Se borra al entrar.'),
]


def privacidad():
    """La sección del aviso de privacidad (#cuentas-pagos). Va antes de guardar un solo correo de cuenta."""
    return {'id': 'cuentas-pagos', 'titulo': 'Tu cuenta por correo, tu billetera en la nube y los pagos',
            'texto': 'La cuenta es opcional; los pagos en línea todavía no están abiertos (12-12-2026).', 'tarjetas': [],
            'bloque': (
                '<p><b>La cuenta es opcional.</b> Sin cuenta, la plataforma funciona igual y tu billetera de tokens vive solo en tu navegador. '
                'Si quieres que tu saldo te siga a otro dispositivo, en <a href="%(pag)s">Mi cuenta</a> inicias sesión con tu correo, <b>sin contraseña</b>: '
                'nuestra base (Supabase) te manda un enlace de un solo uso y, al abrirlo, quedas dentro.</p>\n'
                '<p><b>Qué se guarda de tu cuenta:</b> tu correo (para mandarte el enlace y reconocer tu cuenta), tu saldo de tokens, tu plan y hasta cuándo abre, '
                'y el historial de tus movimientos: de cada uno, su tipo (bienvenida, renovación del mes, un código, una recarga, un gasto o una devolución), '
                'los tokens, la fecha y, en un gasto, la acción y una huella (un número sacado de la pregunta o del enlace, para no cobrarte dos veces lo mismo en otro dispositivo). '
                '<b>Nunca se guarda la pregunta que hiciste ni un archivo tuyo.</b> No pedimos nombre, teléfono ni domicilio.</p>\n'
                '<p><b>Al entrar por primera vez</b>, tu navegador le dice a la base el saldo que traía y el número de tu código de acceso (si canjeaste uno), '
                'para pasar a tu cuenta, una sola vez, los tokens de ese código. Desde entonces el saldo que vale es el de tu cuenta.</p>\n'
                '<p><b>Los pagos en línea todavía no están abiertos.</b> Cuando se abran, los procesará <b>Mercado Pago</b>: el número de tu tarjeta se escribe en la página de Mercado Pago, '
                'y <b>Auditavisión nunca lo ve ni lo guarda</b>. A Mercado Pago le mandaríamos el producto que elegiste, su precio y una referencia de la operación (el número de tu cuenta, no tu nombre); '
                'en una suscripción, además tu correo, porque Mercado Pago lo pide para cobrarla. De cada operación guardaríamos esa referencia, el producto, el monto, su estado y los tokens que acreditó. '
                'Mercado Pago trata tus datos de pago con su propio aviso de privacidad. La factura (CFDI) entrará cuando se abran los cobros: hoy no se emite ni se promete.</p>\n'
                '<p><b>Quién lo ve.</b> Tú ves solo tu cuenta y tus movimientos. La administración, con sesión de dos factores, ve conteos (cuántas cuentas, cuántos tokens, cuántos pagos por estado), '
                'no tu correo junto a lo que preguntas: las preguntas no se guardan con la cuenta.</p>\n'
                # Ronda 104: la Tesorería privada del panel.
                '<p><b>La contabilidad de la plataforma.</b> Para llevar sus cuentas, la administración ve además, de cada cobro aprobado, su fecha, el producto y el monto, '
                '<b>sin tu cuenta ni tu correo</b>, y lleva un registro privado de sus propios gastos e ingresos (el proveedor o el cliente como lo dice su comprobante, el concepto, '
                'los importes y el folio). Ese registro solo abre con la sesión de dos factores de la administración y no se publica.</p>\n'
                '<p><b>Cómo darte de baja.</b> «Cerrar sesión» borra la sesión de ese navegador y deja tu cuenta guardada. Para <b>borrar la cuenta</b>, escribe al responsable desde el correo de la cuenta '
                '(abajo, en «Tus derechos»): se borran tu correo, tu saldo y tu historial de movimientos. Del registro de un pago se conserva la operación sin tu cuenta, '
                'por el plazo que piden las leyes fiscales. En tu navegador quedan las llaves de la sesión mientras esté abierta (abajo, en lo que guarda tu navegador).</p>') % {'pag': ARCHIVO}}
