/* La cuenta por correo y la billetera en la nube (Ronda 86, 12-12-2026, decisión del autor). Solo se carga si este
   navegador ya inició sesión o está en mi-cuenta.html (lo decide tokens.js): quien no inicia sesión sigue con su
   billetera del navegador, igual que siempre, y este archivo ni se baja.

   - Entrar: se pide un enlace al correo (Supabase Auth, sin contraseña). Al volver del enlace, la sesión se guarda en
     este navegador (localStorage av-cuenta: las dos llaves de la sesión, cuándo vence y el correo).
   - La billetera: al entrar se abre en la base (billetera_abre). La primera vez concilia, una sola vez, el saldo que
     traía el navegador, con el tope que la base comprueba (la bienvenida más los códigos que de verdad canjeó este
     navegador). Desde entonces el saldo que manda es el de la base, y tokens.js solo lo refleja.
   - Cada gasto se descuenta en la base (billetera_cobra), con el costo de su tabla: de aquí nunca sale un número.
   - No es la sesión de la administración: aquella vive en su pestaña y pide dos factores.
   Sin emojis. Todo lo que llega de la base se pinta como texto. */
(function () {
  'use strict';
  if (window.AvCuenta) return;
  var A = window.AvAcceso, C = (A && A.config) || {};
  if (!C.supabase || !C.anon) return;
  var CLAVE = 'av-cuenta', ESPERA = 'av-cuenta-espera', PAGINA = C.cuenta || 'mi-cuenta.html';
  var s = null, estado = null;

  function lee() { try { s = JSON.parse(localStorage.getItem(CLAVE) || 'null'); } catch (e) { s = null; } if (!s || !s.a || !s.r) s = null; return s; }
  function pon(x) { s = x; try { if (x) localStorage.setItem(CLAVE, JSON.stringify(x)); else localStorage.removeItem(CLAVE); } catch (e) { /* solo en memoria */ } }
  function pide(ruta, cuerpo, token, metodo) {
    var h = { 'Content-Type': 'application/json', 'apikey': C.anon };
    if (token) h.Authorization = 'Bearer ' + token;
    return fetch(C.supabase + ruta, { method: metodo || 'POST', headers: h, body: cuerpo ? JSON.stringify(cuerpo) : undefined })
      .then(function (r) { return r.text().then(function (t) { var j = null; try { j = t ? JSON.parse(t) : null; } catch (e) { j = null; } if (!r.ok) throw (j || { status: r.status }); return j; }); });
  }
  function avisa() { try { document.dispatchEvent(new CustomEvent('av-cuenta', { detail: { sesion: !!s } })); } catch (e) { /* nada */ } }
  /* La sesión dura una hora; se renueva sola con su segunda llave. Si ya no sirve, se cierra aquí. */
  var renovando = null;
  function token() {
    if (!s) return Promise.reject({ message: 'sin sesión' });
    if (Date.now() < s.e - 60000) return Promise.resolve(s.a);
    if (!renovando) {
      renovando = pide('/auth/v1/token?grant_type=refresh_token', { refresh_token: s.r }).then(function (j) {
        pon({ a: j.access_token, r: j.refresh_token, e: Date.now() + (j.expires_in || 3600) * 1000, c: s && s.c });
        return s.a;
      }, function (e) {
        // Otra pestaña pudo renovarla antes: se vuelve a leer; si sigue vencida, la sesión terminó.
        var antes = s && s.r; lee();
        if (s && s.r !== antes && Date.now() < s.e - 60000) return s.a;
        suelta(); throw e;
      }).then(function (v) { renovando = null; return v; }, function (e) { renovando = null; throw e; });
    }
    return renovando;
  }
  function rpc(nombre, args) { return token().then(function (t) { return pide('/rest/v1/rpc/' + nombre, args || {}, t); }); }
  function refleja(j) {
    if (!j || typeof j.saldo !== 'number') return;
    if (j.plan) estado = j;
    else if (estado) estado.saldo = j.saldo;
    if (window.AvTokens && window.AvTokens.fija) window.AvTokens.fija(j.saldo);
  }
  function suelta() {
    pon(null); estado = null;
    if (window.AvTokens && window.AvTokens.suelta) window.AvTokens.suelta();
    avisa();
  }

  /* Abre (o vuelve a leer) la billetera de la base. El saldo local y el pase solo cuentan la primera vez. */
  var ultima = 0;
  function sincroniza(ya) {
    if (!s) return Promise.resolve(null);
    if (!ya && Date.now() - ultima < 20000 && estado) return Promise.resolve(estado);
    ultima = Date.now();
    var T = window.AvTokens, p = A.leer && A.leer();
    var local = T && !(T.enNube && T.enNube()) ? T.saldo() : null;
    return rpc('billetera_abre', { p_saldo_local: local, p_pase: (p && p.pase) || null }).then(function (j) { refleja(j); avisa(); return j; });
  }
  function cobra(c, k) { return rpc('billetera_cobra', { p_accion: c, p_huella: k || null }).then(refleja).catch(function () { /* la próxima lectura corrige el reflejo */ }); }
  function devuelve(c, k) { return rpc('billetera_devuelve', { p_accion: c, p_huella: k }).then(refleja).catch(function () { /* igual */ }); }

  /* Pide el enlace al correo. La respuesta es la misma exista o no la cuenta. */
  function entra(correo) {
    correo = String(correo || '').trim().toLowerCase();
    if (!/^[^\s@]{1,64}@[^\s@]{1,180}\.[a-z]{2,}$/.test(correo)) return Promise.reject({ message: 'Revisa tu correo: no tiene forma de correo.' });
    try { localStorage.setItem(ESPERA, String(Date.now())); } catch (e) { /* sin almacenamiento el enlace no sabría volver aquí */ }
    var vuelta = location.origin + location.pathname.replace(/[^/]*$/, '') + PAGINA;
    return pide('/auth/v1/otp?redirect_to=' + encodeURIComponent(vuelta), { email: correo, create_user: true });
  }
  function sale() {
    var t = s && s.a;
    suelta();
    if (t) pide('/auth/v1/logout', null, t).catch(function () { /* la sesión ya se borró de este navegador */ });
  }
  /* Abre un pago en Mercado Pago. Solo viaja el id del producto: el precio lo pone el servidor. */
  function paga(producto) {
    return token().then(function (t) { return pide('/functions/v1/mp-checkout', { producto_id: producto }, t); });
  }

  /* Al volver del enlace del correo, la sesión llega en la dirección. */
  function llega() {
    var h = new URLSearchParams(location.hash.slice(1));
    if (!(A.paraCuenta && (h.get('access_token') || h.get('error_description')))) return Promise.resolve(false);
    try { localStorage.removeItem(ESPERA); } catch (e) { /* nada */ }
    history.replaceState(null, '', location.pathname + location.search);
    if (!h.get('access_token') || !h.get('refresh_token')) return Promise.resolve('vencido');
    pon({ a: h.get('access_token'), r: h.get('refresh_token'), e: Date.now() + (+h.get('expires_in') || 3600) * 1000, c: '' });
    return pide('/auth/v1/user', null, s.a, 'GET').then(function (u) {
      if (s) { s.c = (u && u.email) || ''; pon(s); }
      return true;
    }, function () { suelta(); return 'vencido'; });
  }

  window.AvCuenta = {
    activa: function () { return !!s; }, correo: function () { return (s && s.c) || ''; }, estado: function () { return estado; },
    entra: entra, sale: sale, sincroniza: sincroniza, cobra: cobra, devuelve: devuelve, paga: paga
  };
  lee();
  var listo = llega().then(function (r) {
    if (s) return sincroniza(true).then(function () { return r; }, function () { return r; });
    return r;
  });
  window.AvCuenta.listo = listo;
  window.addEventListener('storage', function (ev) { if (ev.key === CLAVE) { lee(); if (!s) estado = null; avisa(); } });

  /* ---------------- La página «Mi cuenta» ---------------- */
  function pagina() {
    var raiz = document.getElementById('mcRaiz');
    if (!raiz) return;
    var $ = function (id) { return document.getElementById(id); };
    var NOM = { bienvenida: 'Bienvenida del plan Libre', renovacion_libre: 'Renovación mensual del plan Libre', conciliacion_local: 'Saldo que traía este navegador',
      recarga_mp: 'Paquete de tokens', suscripcion_mp: 'Tokens de tu plan', codigo_piloto: 'Código canjeado', devolucion: 'Devolución' };
    var PLAN = { libre: 'Libre', pro: 'Plan Pro', pyme: 'Plan PyME / Despacho' };
    function fecha(f) { try { return new Date(f).toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }); } catch (e) { return ''; } }
    function pinta(aviso) {
      var con = !!s;
      $('mcEntra').hidden = con; $('mcDentro').hidden = !con;
      if (aviso) $('mcAviso').textContent = aviso;
      if (!con) return;
      var e = estado || {}, T = window.AvTokens;
      $('mcCorreo').textContent = (s && s.c) || 'tu correo';
      $('mcSaldo').textContent = typeof e.saldo === 'number' ? e.saldo + (e.saldo === 1 ? ' token' : ' tokens') : 'leyendo…';
      $('mcPlan').textContent = (PLAN[e.plan] || 'Libre') + (e.plan && e.plan !== 'libre' && e.plan_vence ? ', hasta el ' + fecha(e.plan_vence) : '');
      var ul = $('mcMovs'); ul.textContent = '';
      (e.movimientos || []).forEach(function (m) {
        var li = document.createElement('li'), b = document.createElement('b'), t = document.createElement('span'), f = document.createElement('small');
        b.textContent = (m.n > 0 ? '+' : '') + m.n;
        t.textContent = NOM[m.c] || (T && T.tabla.nombre[m.c]) || 'Movimiento';
        f.textContent = fecha(m.f);
        li.appendChild(b); li.appendChild(t); li.appendChild(f); ul.appendChild(li);
      });
      $('mcSinMovs').hidden = !!(e.movimientos || []).length;
    }
    var q = new URLSearchParams(location.search).get('pago');
    var PAGO = { ok: 'Mercado Pago recibió tu pago. Los tokens aparecen aquí en cuanto lo confirma; si no los ves, actualiza en un minuto.',
      pendiente: 'Tu pago quedó pendiente en Mercado Pago. Los tokens aparecen aquí cuando se acredite.', fallo: 'El pago no se completó y no se te cobró nada.',
      plan: 'Mercado Pago recibió tu suscripción. Los tokens de tu plan aparecen aquí cuando se confirme el primer cobro.' };
    listo.then(function (r) {
      pinta(r === 'vencido' ? 'Ese enlace ya no sirve (vence a la hora y se usa una sola vez). Pide otro y ábrelo desde este navegador.' : (q && PAGO[q]) || '');
    });
    document.addEventListener('av-cuenta', function () { pinta(); });
    $('mcForm').addEventListener('submit', function (ev) {
      ev.preventDefault();
      var b = $('mcEnviar'); b.disabled = true; $('mcAviso').textContent = 'Enviando el enlace…';
      entra($('mcCampo').value).then(function () {
        $('mcAviso').textContent = 'Listo: revisa tu correo y abre el enlace desde este mismo navegador. Vence en una hora y se usa una sola vez.';
      }, function (e) {
        $('mcAviso').textContent = (e && e.message && /correo/.test(e.message)) ? e.message : 'No pudimos mandar el enlace ahora. Espera unos minutos e intenta de nuevo.';
      }).then(function () { b.disabled = false; });
    });
    $('mcSalir').addEventListener('click', function () { sale(); pinta('Cerraste tu sesión en este navegador. Tu saldo se queda guardado en tu cuenta.'); });
    $('mcActualiza').addEventListener('click', function () { $('mcAviso').textContent = 'Leyendo tu billetera…'; sincroniza(true).then(function () { pinta(' '); }, function () { pinta('No pudimos leer tu billetera ahora. Intenta de nuevo.'); }); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pagina); else pagina();
})();
