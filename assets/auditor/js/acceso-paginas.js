/* Las dos páginas de los códigos de acceso (pedido del autor, 29-10-2026):
   la entrada con sus ocho casillas, «¡Felicidades!» y «Obtén uno»
   (canjea-tu-codigo.html), y el panel de la administración, con las
   solicitudes y el acceso del administrador (administracion-codigos.html). La configuración y el pase
   los da acceso.js (window.AvAcceso). Lo genera herramientas/acceso.py. */
(function () {
  var A = window.AvAcceso, C = A && A.config;
  if (!C) return;
  var ALFA = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  var $ = function (id) { return document.getElementById(id); };
  function fecha(iso) {
    var d = new Date(iso);
    return isNaN(d) ? '' : d.toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }) + ', ' +
      d.toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit', hour12: false }) + ' h';
  }
  function limpia(t) { return String(t || '').toUpperCase().split('').filter(function (c) { return ALFA.indexOf(c) >= 0; }).join(''); }
  function bonito(c) { return c.slice(0, 4) + '-' + c.slice(4); }
  // Cómo se leen las duraciones de PostgreSQL. «100 years» es el ilimitado.
  var DUR = { '1 day': '1 día', '3 days': '3 días', '5 days': '5 días', '7 days': '1 semana', '14 days': '2 semanas',
              '1 mon': '1 mes', '3 mons': '3 meses', '6 mons': '6 meses', '1 year': '1 año', '100 years': 'Ilimitado' };
  function duracion(t) {
    t = String(t || '');
    if (DUR[t]) return DUR[t];
    var m = /^(\d+) days?$/.exec(t); if (m) return m[1] + ' días';
    return t.replace('mons', 'meses').replace('mon', 'mes').replace('years', 'años').replace('year', 'año').replace(':00:00', ' h');
  }
  var ILIMITADO = 50 * 365 * 864e5;  // más de 50 años por delante: ilimitado
  function esIlimitado(hasta) { return Date.parse(hasta) - Date.now() > ILIMITADO; }
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* ---------------- El canje ---------------- */
  function canje() {
    var f = $('acCanje'); if (!f) return;
    if (C.funciones && $('acSinBase')) $('acSinBase').hidden = true;
    var cajas = [].slice.call(f.querySelectorAll('.ac-casilla')), boton = f.querySelector('.ac-boton'), estado = $('acEstado');
    var volver = new URLSearchParams(location.search).get('volver') || '';
    // Solo se vuelve a una página de la plataforma, nunca a otro sitio.
    if (!/^[\w.-]+\.html([?#][^\s]*)?$/.test(volver)) volver = 'index.html';

    function codigo() { return cajas.map(function (c) { return c.value; }).join(''); }
    function revisa() {
      boton.disabled = codigo().length !== 8;
      cajas.forEach(function (c) { c.classList.toggle('llena', !!c.value); });
    }
    function reparte(desde, texto) {
      var t = limpia(texto), i = desde;
      for (var k = 0; k < t.length && i < 8; k++, i++) cajas[i].value = t[k];
      cajas[Math.min(i, 7)].focus();
      estado.textContent = '';
      revisa();
    }
    cajas.forEach(function (c, i) {
      c.addEventListener('input', function () {
        var v = c.value; c.value = '';
        if (v.length > 1) { reparte(i, v); return; }
        var t = limpia(v);
        if (!t && v) { estado.textContent = 'La «' + v + '» no se usa en los códigos.'; revisa(); return; }
        c.value = t; estado.textContent = '';
        if (t && i < 7) cajas[i + 1].focus();
        revisa();
      });
      c.addEventListener('keydown', function (e) {
        if (e.key === 'Backspace' && !c.value && i > 0) { cajas[i - 1].value = ''; cajas[i - 1].focus(); revisa(); e.preventDefault(); }
        else if (e.key === 'ArrowLeft' && i > 0) { cajas[i - 1].focus(); e.preventDefault(); }
        else if (e.key === 'ArrowRight' && i < 7) { cajas[i + 1].focus(); e.preventDefault(); }
      });
      c.addEventListener('paste', function (e) {
        var t = (e.clipboardData || window.clipboardData).getData('text');
        if (t) { e.preventDefault(); reparte(i, t); }
      });
      c.addEventListener('focus', function () { c.select(); });
    });

    var MOTIVO = {
      formato: 'Revisa el código: son ocho números o letras.',
      no_valido: 'Ese código no existe o ya no sirve. Revisa que esté bien escrito.',
      vencido: 'Ese código ya no se puede canjear: pasó su fecha límite.',
      agotado: 'Ese código ya se usó todas las veces que permite.',
      espera: 'Fueron muchos intentos. Espera unos minutos y vuelve a probar.'
    };
    function listo(p, texto) {
      var antes = A.leer() || {};
      A.guardar({ pase: p.pase, hasta: p.hasta, visto: Date.now(), admin: !!antes.admin });
      estado.textContent = '';
      felicidades(p.duracion, p.hasta, texto, recarga(p));
      muestraTuyo();
    }
    /* Ronda 27A: lo que el código suma a la billetera (tokens.js). Un mismo código no suma dos veces en este navegador. */
    function recarga(p) {
      var K = window.AvTokens;
      if (!K || !p) return '';
      if (p.ilimitado && p.hasta && K.ilimitadoHasta(p.hasta, p.codigo_id)) {
        return 'Tu código da <b>tokens ilimitados</b> hasta el <b>' + esc(fecha(p.hasta)) + '</b>.';
      }
      if (p.tokens && K.suma(p.tokens, 'codigo', p.codigo_id)) {
        return 'Tu código sumó <b>' + esc(p.tokens) + ' tokens</b>: ahora tienes <b>' + esc(K.saldo()) + '</b>' +
          (p.hasta && !esIlimitado(p.hasta) ? ', y tu acceso vence el <b>' + esc(fecha(p.hasta)) + '</b>' : '') + '.';
      }
      return '';
    }
    // «¡Felicidades! Cuentas con…» (pedido del autor, 29-10-2026).
    function felicidades(dur, hasta, nota, tokens) {
      var d = $('acFelicidades');
      var cuanto = esIlimitado(hasta) ? 'Cuentas con <b>acceso ilimitado</b> a toda la plataforma.'
        : dur ? 'Cuentas con <b>' + esc(duracion(dur).toLowerCase()) + '</b> de acceso a toda la plataforma.'
        : 'Tu código ya estaba activo en este navegador.';
      $('acFCuanto').innerHTML = cuanto + (tokens ? ' ' + tokens : '');
      $('acFHasta').innerHTML = esIlimitado(hasta) ? '' : 'Tu acceso dura hasta el <b>' + esc(fecha(hasta)) + '</b>' +
        (nota ? '. ' + esc(nota) : '') + '.';
      $('acFEntrar').setAttribute('href', volver);
      if (d && d.showModal) { d.showModal(); $('acFEntrar').focus(); } else location.replace(volver);
    }
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!C.funciones) { estado.textContent = 'El canje todavía no está encendido: por ahora la entrada es libre.'; return; }
      var actual = A.leer();
      boton.disabled = true; estado.textContent = 'Revisando tu código…';
      A.pide({ accion: 'canjear', codigo: codigo(), pase: actual && actual.pase }).then(function (j) {
        if (j && j.ok && j.admin) return maestro(j.token_hash);
        if (j && j.ok) return listo(j, (A.vigente(actual) && actual.pase === j.pase) ? 'Se sumó al tiempo que te quedaba' : '');
        if (j && j.motivo === 'ya_canjeado' && j.hasta && Date.parse(j.hasta) > Date.now()) return listo({ pase: j.pase, hasta: j.hasta }, '');
        estado.textContent = MOTIVO[j && j.motivo] || 'No pudimos revisar tu código. Intenta de nuevo.';
        revisa();
      }).catch(function () { estado.textContent = 'No hubo conexión. Intenta de nuevo.'; revisa(); });
    });

    // El código maestro (30-10-2026): la función devuelve un enlace de un solo
    // uso que aquí se cambia por la sesión de la administración, y el panel abre.
    function maestro(hash) {
      estado.textContent = 'Te reconocimos: abriendo tu panel de administración…';
      return fetch(C.supabase + '/auth/v1/verify', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': C.anon },
        body: JSON.stringify({ type: 'magiclink', token_hash: hash })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.access_token) throw j; return j; }); })
        .then(function (j) {
          try {
            sessionStorage.setItem('av-admin', JSON.stringify({ token: j.access_token, refresh: j.refresh_token,
              vence: Date.now() + (+j.expires_in || 3600) * 1000 }));
          } catch (e) {}
          // El código maestro abre las pestañas de este navegador por un año, sin
          // esperar al segundo factor (Ronda 19). El panel sigue pidiendo los dos pasos.
          if (A.marcaAdmin) A.marcaAdmin(true, 365);
          // Si la entrada te trajo desde otra página, el panel te regresa ahí al activar tu pase (Ronda 13).
          var ida = new URLSearchParams(location.search).get('volver') ? '&volver=' + encodeURIComponent(volver) : '';
          location.href = C.panel + '?maestro=1' + ida;
        });
    }

    function muestraTuyo() {
      var p = A.leer(), caja = $('acTuyo');
      if (!caja) return;
      if (!p || !p.hasta) { caja.hidden = true; return; }
      caja.hidden = false;
      if (!A.vigente(p)) {
        // Se le acabó el tiempo: que pida otro (pedido del autor).
        caja.className = 'ac-tuyo ac-tuyo-fin';
        if (p.admin) {
          // El código de la administración cambió (cada lunes): el aviso lo manda al panel por el nuevo.
          caja.innerHTML = '<p>🔑 <b>Tu código de administración cambió</b> el ' + esc(fecha(p.hasta)) + ', como cada semana. ' +
            'Escribe aquí tu código maestro, o entra al panel con tu correo: tu pase nuevo se activa solo.</p><p><a class="sz-btn sz-btn-of" href="' + 'administracion-codigos.html' + '">Ver mi código nuevo</a></p>';
          return;
        }
        caja.innerHTML = '<p>Tu acceso terminó el <b>' + esc(fecha(p.hasta)) + '</b>. ¿Quieres seguir? Pide otro código en la pestaña «Solicitar código».</p>';
        return;
      }
      caja.className = 'ac-tuyo';
      caja.innerHTML = '<p>' + (p.admin ? 'Entraste como <b>administración</b>. ' : '') +
        (esIlimitado(p.hasta) ? 'Tu acceso en este navegador es <b>ilimitado</b>.' : 'Tu acceso en este navegador vence el <b>' + esc(fecha(p.hasta)) + '</b>. Si canjeas otro código, se suma.') +
        '</p><p><a class="sz-btn sz-btn-of" href="' + esc(volver) + '">Entrar a la plataforma</a></p>';
    }
    muestraTuyo();
    var pega = new URLSearchParams(location.search).get('c');
    if (pega) reparte(0, pega);
  }

  /* ---------------- «Tengo código» / «Solicitar código» (Ronda 12) ----------------
     Dos pestañas accesibles en la tarjeta de la entrada: las flechas cambian de pestaña y
     cada botón [data-pide-codigo] lleva a la tarjeta con «Solicitar código» abierta. */
  function pedir() {
    var f = $('acPedir'); if (!f) return;
    var tabs = [$('tabTengo'), $('tabPedir')].filter(Boolean);
    function activa(tab, foco) {
      tabs.forEach(function (x) {
        var si = x === tab;
        x.setAttribute('aria-selected', String(si)); x.tabIndex = si ? 0 : -1;
        var pan = $(x.getAttribute('aria-controls')); if (pan) pan.hidden = !si;
      });
      if (foco) tab.focus();
    }
    tabs.forEach(function (x, i) {
      x.addEventListener('click', function () { activa(x, false); });
      x.addEventListener('keydown', function (e) {
        var k = { ArrowRight: 1, ArrowLeft: -1, Home: -9, End: 9 }[e.key]; if (!k) return;
        e.preventDefault();
        var j = k === -9 ? 0 : k === 9 ? tabs.length - 1 : (i + k + tabs.length) % tabs.length;
        activa(tabs[j], true);
      });
    });
    var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    Array.prototype.forEach.call(document.querySelectorAll('[data-pide-codigo]'), function (x) {
      x.addEventListener('click', function () {
        if ($('tabPedir')) activa($('tabPedir'), false);
        var t = $('acTarjeta') || f;
        t.scrollIntoView({ behavior: quieto ? 'auto' : 'smooth', block: 'center' });
        setTimeout(function () { if (f.correo) f.correo.focus({ preventScroll: true }); }, quieto ? 0 : 450);
      });
    });
    // Ronda 27A: el aviso de la billetera («Solicitar código para más tokens») llega con ?pedir=1.
    if (/[?&]pedir=1/.test(location.search) && $('tabPedir')) activa($('tabPedir'), false);
    // Ronda 30: los botones de los planes de servicios.html traen lo que el lector eligió (?interes=): se anota en el
    // motivo, que el lector puede cambiar. Solo letras, números y signos de un nombre de plan; nunca HTML.
    try {
      var inter = (new URLSearchParams(location.search).get('interes') || '').replace(/[^\wáéíóúüñÁÉÍÓÚÜÑ /·.-]/g, '').slice(0, 60).trim();
      if (inter && f.motivo && !f.motivo.value) f.motivo.value = 'Me interesa: ' + inter;
    } catch (e) { /* sin URLSearchParams */ }
    // Un acceso vencido abre de una vez «Solicitar código».
    var p = A.leer && A.leer();
    if (p && p.hasta && !p.admin && A.vigente && !A.vigente(p) && $('tabPedir')) activa($('tabPedir'), false);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var est = $('acPEstado'), correo = f.correo.value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo)) { est.textContent = 'Escribe un correo válido.'; f.correo.focus(); return; }
      if (!f.acepta.checked) { est.textContent = 'Para mandarte el código necesitamos que aceptes el aviso de privacidad.'; return; }
      if (!C.funciones) { est.textContent = 'Las solicitudes se encienden cuando la plataforma tenga su base de datos.'; return; }
      var boton = f.querySelector('button[type=submit]'); boton.disabled = true; est.textContent = 'Enviando tu solicitud…';
      A.pide({ accion: 'solicitar', correo: correo, nombre: f.nombre.value.trim() || null, motivo: f.motivo.value.trim() || null, acepta_aviso: true })
        .then(function (j) {
          if (j && j.ok) {
            f.innerHTML = '<p class="ac-pedido">✅ <b>Listo, recibimos tu solicitud</b> (folio ' + esc(j.folio) + '). Te mandaremos tu código a <b>' +
              esc(correo) + '</b>. Revisa también tu carpeta de correo no deseado.</p>';
            return;
          }
          est.textContent = j && j.motivo === 'espera' ? 'Ya recibimos varias solicitudes desde aquí. Intenta más tarde.'
            : j && j.motivo === 'correo' ? 'Escribe un correo válido.' : 'No pudimos enviar tu solicitud. Intenta de nuevo.';
          boton.disabled = false;
        }).catch(function () { est.textContent = 'No hubo conexión. Intenta de nuevo.'; boton.disabled = false; });
    });
  }

  /* ---------------- El panel de la administración ---------------- */
  function panel() {
    var raiz = $('acPanel'); if (!raiz) return;
    var CLAVE = 'av-admin', s = null, lista = [];
    var EST = { en_uso: 'En uso', sin_usar: 'Sin usar', vencido: 'Vencido', terminado: 'Terminado', revocado: 'Revocado' };
    function lee() { try { s = JSON.parse(sessionStorage.getItem(CLAVE) || 'null'); } catch (e) { s = null; } }
    function pon(x) { s = x; try { if (x) sessionStorage.setItem(CLAVE, JSON.stringify(x)); else sessionStorage.removeItem(CLAVE); } catch (e) {} }
    function auth(ruta, cuerpo, token, metodo) {
      var h = { 'Content-Type': 'application/json', 'apikey': C.anon };
      if (token) h.Authorization = 'Bearer ' + token;
      return fetch(C.supabase + ruta, { method: metodo || 'POST', headers: h, body: cuerpo ? JSON.stringify(cuerpo) : undefined })
        .then(function (r) {
          // Una función que no devuelve nada contesta sin cuerpo (204).
          return r.text().then(function (t) { var j = t ? JSON.parse(t) : null; if (!r.ok) throw j; return j; });
        });
    }
    function token() {
      if (!s) return Promise.reject({ message: 'sin sesión' });
      if (Date.now() < s.vence - 60000) return Promise.resolve(s.token);
      return auth('/auth/v1/token?grant_type=refresh_token', { refresh_token: s.refresh }).then(function (j) {
        pon({ token: j.access_token, refresh: j.refresh_token, vence: Date.now() + j.expires_in * 1000, correo: s.correo });
        return s.token;
      });
    }
    function rpc(nombre, args) {
      return token().then(function (t) { return auth('/rest/v1/rpc/' + nombre, args || {}, t); });
    }

    // Al volver del enlace mágico, la sesión llega en la dirección (#access_token=…).
    var h = new URLSearchParams(location.hash.slice(1));
    if (h.get('access_token') && !(window.AvAcceso && window.AvAcceso.paraCuenta)) {
      pon({ token: h.get('access_token'), refresh: h.get('refresh_token'), vence: Date.now() + (+h.get('expires_in') || 3600) * 1000 });
      history.replaceState(null, '', location.pathname);
    } else {
      lee();
      // Un enlace del correo vencido o ya usado llega con el error en la dirección (Ronda 18).
      if (h.get('error_description')) {
        history.replaceState(null, '', location.pathname);
        setTimeout(function () {
          var e = $('acEntrarEstado');
          if (e) e.textContent = 'Ese enlace ya no sirve (vence a la hora y se usa una sola vez). Pide otro aquí abajo y ábrelo desde este navegador.';
        }, 0);
      }
    }

    var entrar = $('acEntrar'), admin = $('acAdmin');
    if (!C.supabase || !C.anon) {
      $('acEntrarEstado').textContent = 'El panel se enciende cuando la plataforma tenga su base de datos (Supabase) y su llave pública.';
      entrar.querySelector('button').disabled = true;
      return;
    }
    entrar.addEventListener('submit', function (e) {
      e.preventDefault();
      var correo = $('acCorreo').value.trim(), est = $('acEntrarEstado');
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo)) { est.textContent = 'Escribe un correo válido.'; return; }
      est.textContent = 'Mandando el enlace…';
      // Sin «?volver=»: la dirección de regreso debe ser idéntica a la que Supabase permite (Ronda 18).
      try { localStorage.removeItem('av-cuenta-espera'); } catch (e2) { /* Ronda 86: este enlace es del panel, no de una cuenta */ }
      auth('/auth/v1/otp?redirect_to=' + encodeURIComponent(location.origin + location.pathname), { email: correo, create_user: false })
        .then(function () { est.textContent = 'Listo: revisa tu correo y abre el enlace desde este mismo navegador.'; })
        .catch(function (e) {
          // Ronda 19: el motivo a la vista. El correo de Supabase manda pocos enlaces por hora.
          var m = String((e && (e.error_code || e.code || e.msg || e.message)) || '');
          est.textContent = /rate|limit|seconds/i.test(m)
            ? 'Ya se mandaron varios enlaces y Supabase pide esperar antes de mandar otro. Mientras, entra con tu código maestro en la entrada.'
            : 'No se pudo mandar. Revisa que el correo sea el de la administración.';
        });
    });
    $('acSalir').addEventListener('click', function () { pon(null); if (A.marcaAdmin) A.marcaAdmin(false); location.reload(); });

    // El registro: activos o archivados, con buscador, y cada renglón con sus
    // acciones (editar, revocar, archivar y eliminar). El código de la semana
    // solo se copia: se cambia arriba, con «Cambiarlo ahora».
    var vista = 'activos', editando = null, uso = null;
    // Cuánto tiempo, dicho en días u horas: «3 días», «5 h».
    function lapso(ms) {
      if (ms < 36e5) return 'menos de 1 h';
      if (ms < 864e5) return Math.floor(ms / 36e5) + ' h';
      var d = Math.floor(ms / 864e5); return d + (d === 1 ? ' día' : ' días');
    }
    // El registro de uso de un código: una línea por persona que lo canjeó.
    function registro(k) {
      if (!uso || uso.id !== k.id) return '';
      var filas = uso.filas;
      var cuerpo = !filas ? '<p>Cargando el registro…</p>' : !filas.length ? '<p>Nadie lo ha canjeado todavía.</p>' :
        '<table class="ac-tabla ac-uso"><thead><tr><th>Quién</th><th>Lo canjeó</th><th>Lo lleva usando</th><th>Le queda</th><th>Última vez</th><th>Días que entró</th><th>Minutos de uso</th><th>Páginas vistas</th></tr></thead><tbody>' +
        filas.map(function (u) {
          var ahora = Date.now(), ini = Date.parse(u.canjeado), fin = u.hasta ? Date.parse(u.hasta) : ini;
          var quien = u.nombre || u.correo ? esc(u.nombre || '') + (u.correo ? ' <span class="ac-ayuda">' + esc(u.correo) + '</span>' : '') : 'Persona ' + u.persona;
          var queda = fin > ahora ? (esIlimitado(u.hasta) ? 'Ilimitado' : lapso(fin - ahora)) : 'Se le acabó el ' + fecha(u.hasta);
          return '<tr><td>' + quien + (u.renovado ? ' <span class="ac-chip ac-en_uso">renovado</span>' : '') + '</td><td>' + fecha(u.canjeado) + '</td><td>' + lapso(Math.min(ahora, fin) - ini) + '</td>' +
            '<td>' + queda + '</td><td>' + (u.ultimo ? new Date(u.ultimo + 'T12:00:00').toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }) : '—') + '</td><td>' + u.dias + '</td>' +
            '<td>' + num(u.minutos) + '</td><td>' + num(u.vistas) + '</td></tr>';
        }).join('') + '</tbody></table>';
      return '<tr class="ac-editor"><td colspan="7"><div class="ac-tabla-caja"><p class="ac-ancho"><b>Uso del ' + esc(bonito(k.codigo)) + '</b> · ' + k.usos + ' de ' + k.usos_max + ' personas</p>' + cuerpo +
        '<p class="ac-ayuda">«Días que entró» cuenta los días distintos en que abrió la plataforma. «Minutos de uso» suma el tiempo con una página a la vista y «Páginas vistas», ' +
        'las que abrió (de lo medido desde el 18-11-2026, últimos 12 meses; no cuenta si su navegador pide no ser medido). Nada dice quién es: ' +
        'el nombre y el correo solo salen si el código vino de una solicitud.</p>' +
        '<p class="ac-acciones">' + boton('Cerrar', 'data-cerraruso="1"') + '</p></div></td></tr>';
    }
    function fechaCampo(iso) {
      if (!iso) return '';
      var d = new Date(iso); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    }
    function boton(txt, datos, clase) {
      return '<button class="sz-btn ac-chico ' + (clase || 'ac-claro') + '" type="button" ' + datos + '>' + txt + '</button>';
    }
    // Ronda 27A: los tokens de un código. '' = sin tokens (solo abre); 'ilim' = ilimitados durante su vigencia.
    var TOKENS = ['35', '100', '250', '500'];
    function opcionesTokens(k) {
      var v = k && k.tokens_ilimitado ? 'ilim' : k && k.tokens ? (TOKENS.indexOf(String(k.tokens)) >= 0 ? String(k.tokens) : 'otra') : '';
      return [['', 'Sin tokens (solo abre)']].concat(TOKENS.map(function (t) { return [t, t + ' tokens']; }), [['otra', 'Otra cantidad'], ['ilim', 'Ilimitados durante su vigencia']])
        .map(function (o) { return '<option value="' + o[0] + '"' + (o[0] === v ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('');
    }
    function tokensDe(f) {
      var v = f.tokens ? f.tokens.value : '';
      if (v === 'ilim') return { n: null, ilim: true };
      if (v === 'otra') return { n: Math.max(1, Math.min(100000, Math.floor(+f.tokensN.value || 0))), ilim: false };
      return { n: v ? +v : null, ilim: false };
    }
    function tokensTxt(k) { return k.tokens_ilimitado ? 'tokens ilimitados' : k.tokens ? k.tokens + ' tokens' : ''; }
    function editor(k) {
      var ops = Object.keys(DUR).map(function (d) { return '<option value="' + d + '"' + (d === k.duracion ? ' selected' : '') + '>' + DUR[d] + '</option>'; }).join('');
      if (!DUR[k.duracion]) ops = '<option value="' + esc(k.duracion) + '" selected>' + esc(duracion(k.duracion)) + '</option>' + ops;
      return '<tr class="ac-editor"><td colspan="7"><form class="ac-fila" data-editar="' + k.id + '">' +
        '<p class="ac-ancho"><b>Editar ' + esc(bonito(k.codigo)) + '</b>' + (k.usos ? ' · ya lo usaron ' + k.usos + ': si cambias la duración, cambia también su tiempo.' : '') + '</p>' +
        '<label>Duración <select class="ac-campo" name="duracion">' + ops + '</select></label>' +
        '<label>Personas por código <input class="ac-campo" name="usos" type="number" min="' + Math.max(1, k.usos) + '" max="10000" value="' + k.usos_max + '" required></label>' +
        '<label>Canjear antes del <input class="ac-campo" name="antes" type="date" value="' + fechaCampo(k.canjear_antes) + '"></label>' +
        (k.tokens !== undefined ? '<label>Tokens que da <select class="ac-campo" name="tokens">' + opcionesTokens(k) + '</select></label>' +
          '<label class="ac-otros" ' + (TOKENS.indexOf(String(k.tokens)) >= 0 || !k.tokens ? 'hidden' : '') + '>Cuántos tokens <input class="ac-campo" name="tokensN" type="number" min="1" max="100000" value="' + (k.tokens || 35) + '"></label>' : '') +
        '<label class="ac-ancho">Nota <input class="ac-campo" name="nota" type="text" maxlength="120" value="' + esc(k.nota || '') + '"></label>' +
        '<p class="ac-acciones ac-ancho"><button class="sz-btn sz-btn-of" type="submit">Guardar</button>' +
        boton('Cancelar', 'data-cancelar="1"') + '</p></form></td></tr>';
    }
    // Renovar (18-11-2026): devuelve la vida al código y, si quieres, más tiempo a quien ya lo canjeó.
    var renovando = null;
    function renovador(k) {
      var ops = '<option value="">Sin tiempo extra</option>' + Object.keys(DUR).map(function (d) { return '<option value="' + d + '"' + (d === k.duracion ? ' selected' : '') + '>' + DUR[d] + '</option>'; }).join('');
      var antes = k.canjear_antes && Date.parse(k.canjear_antes) <= Date.now();
      return '<tr class="ac-editor"><td colspan="7"><form class="ac-fila" data-renovar="' + k.id + '">' +
        '<p class="ac-ancho"><b>Renovar ' + esc(bonito(k.codigo)) + '</b>' + (k.revocado ? ' · está revocado: al renovarlo vuelve a abrir.' : '') +
        (k.archivado ? ' · vuelve a Activos.' : '') + (antes ? ' · su fecha para canjear ya pasó: si no pones otra, queda sin fecha.' : '') + '</p>' +
        '<label>Tiempo extra para quien ya lo canjeó (' + k.usos + ') <select class="ac-campo" name="lapso">' + ops + '</select></label>' +
        '<label>Personas de más <input class="ac-campo" name="mas" type="number" min="0" max="10000" value="' + (k.usos >= k.usos_max ? 1 : 0) + '"></label>' +
        '<label>Nueva fecha para canjear <input class="ac-campo" name="antes" type="date"></label>' +
        '<p class="ac-ayuda ac-ancho">El tiempo extra se suma al final de lo que le quede a cada persona, o desde hoy si ya se le había acabado. Queda anotado en la Bitácora.' +
        (tokensTxt(k) ? ' Renovar no cambia sus tokens (' + esc(tokensTxt(k)) + '): se cambian con «Editar», y quien ya lo canjeó en su navegador no los recibe dos veces.' : '') + '</p>' +
        '<p class="ac-acciones ac-ancho"><button class="sz-btn sz-btn-of" type="submit">Renovar</button>' +
        boton('Cancelar', 'data-cancelar="1"') + '</p></form></td></tr>';
    }
    function pinta() {
      var cuenta = {}, act = 0, arc = 0;
      lista.forEach(function (k) {
        if (k.archivado) { arc++; return; }
        act++; cuenta[k.estado] = (cuenta[k.estado] || 0) + 1;
      });
      $('acResumen').innerHTML = Object.keys(EST).map(function (e) {
        return '<span class="ac-chip ac-' + e + '">' + EST[e] + ': <b>' + (cuenta[e] || 0) + '</b></span>';
      }).join(' ');
      $('acNAct').textContent = act; $('acNArc').textContent = arc;
      raiz.querySelectorAll('[data-vista]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.vista === vista)); });
      var q = limpiaBusca($('acBusca').value), qc = q.replace(/[^0-9A-Z]/g, '');
      var ver = lista.filter(function (k) {
        if (!!k.archivado !== (vista === 'archivados')) return false;
        return !q || (qc && k.codigo.indexOf(qc) >= 0) || limpiaBusca(k.nota).indexOf(q) >= 0;
      });
      $('acTabla').querySelector('tbody').innerHTML = ver.map(function (k) {
        var est = EST[k.estado] + (k.estado === 'en_uso' && k.hasta ? ' hasta el ' + fecha(k.hasta) : '') +
          (k.estado === 'sin_usar' && k.canjear_antes ? ' (canjear antes del ' + fecha(k.canjear_antes) + ')' : '');
        var acc = k.semanal ? boton('Uso' + (k.usos ? ' (' + k.usos + ')' : ''), 'data-accion="uso" data-id="' + k.id + '"') + '<span class="ac-ayuda">Código de la semana: se cambia arriba.</span>'
          : boton('Uso' + (k.usos ? ' (' + k.usos + ')' : ''), 'data-accion="uso" data-id="' + k.id + '"') +
            boton('Editar', 'data-accion="editar" data-id="' + k.id + '"') +
            boton('Renovar', 'data-accion="renovar" data-id="' + k.id + '"', k.estado === 'en_uso' || k.estado === 'sin_usar' ? 'ac-claro' : 'sz-btn-of') +
            boton(k.revocado ? 'Devolver' : 'Revocar', 'data-accion="revocar" data-id="' + k.id + '" data-revocar="' + (k.revocado ? '0' : '1') + '"') +
            boton(k.archivado ? 'Desarchivar' : 'Archivar', 'data-accion="archivar" data-id="' + k.id + '" data-archivar="' + (k.archivado ? '0' : '1') + '"') +
            boton('Eliminar', 'data-accion="eliminar" data-id="' + k.id + '"', 'ac-peligro');
        return '<tr' + (k.semanal ? ' class="ac-fila-semana"' : '') + '><td><button class="ac-cod" type="button" data-copia="' + esc(bonito(k.codigo)) + '" title="Copiar">' + esc(bonito(k.codigo)) + '</button></td>' +
          '<td>' + esc(duracion(k.duracion)) + '</td><td>' + (tokensTxt(k) ? '<span class="ac-tk">' + esc(tokensTxt(k)) + '</span>' : '<span class="ac-tk-no">Solo abre</span>') + '</td><td>' + k.usos + ' de ' + k.usos_max + '</td>' +
          '<td><span class="ac-chip ac-' + k.estado + '">' + esc(est) + '</span></td><td>' + esc(k.nota || '') + '</td>' +
          '<td><div class="ac-acciones">' + acc + '</div></td></tr>' + (editando === k.id ? editor(k) : '') + (renovando === k.id ? renovador(k) : '') + registro(k);
      }).join('') || '<tr><td colspan="7">' + (q ? 'Ningún código coincide con la búsqueda.' : vista === 'archivados' ? 'No hay códigos archivados.' : 'Todavía no hay códigos.') + '</td></tr>';
    }
    function limpiaBusca(t) { return String(t || '').toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim(); }
    var sols = [];
    var SOL = { nueva: 'Nueva', enviada: 'Enviada', descartada: 'Descartada' };
    var opciones = Object.keys(DUR).map(function (k) { return '<option value="' + k + '"' + (k === '7 days' ? ' selected' : '') + '>' + DUR[k] + '</option>'; }).join('');
    function pintaSol() {
      var nuevas = sols.filter(function (x) { return x.estado === 'nueva'; }).length;
      $('acSolCuenta').textContent = nuevas ? nuevas + (nuevas === 1 ? ' nueva' : ' nuevas') : 'sin pendientes';
      var nTab = $('acSolN'); if (nTab) { nTab.textContent = nuevas; nTab.hidden = !nuevas; nTab.title = nuevas + ' por atender'; }
      $('acSol').querySelector('tbody').innerHTML = sols.map(function (x) {
        var quien = [x.nombre, x.motivo].filter(Boolean).map(esc).join(' · ') + (x.veces > 1 ? ' <span class="ac-chip">pidió ' + x.veces + ' veces</span>' : '');
        var accion = x.estado === 'nueva'
          ? '<select class="ac-campo ac-sol-dur" data-sol="' + x.id + '" aria-label="Duración para ' + esc(x.correo) + '">' + opciones + '</select> ' +
            '<select class="ac-campo ac-sol-tk" data-sol-tk="' + x.id + '" aria-label="Tokens para ' + esc(x.correo) + '">' + opcionesTokens({ tokens: 35 }) + '</select> ' +
            '<input class="ac-campo ac-sol-tkn" data-sol-tkn="' + x.id + '" type="number" min="1" max="100000" value="35" aria-label="Cuántos tokens para ' + esc(x.correo) + '" hidden> ' +
            '<button class="sz-btn sz-btn-of ac-chico" type="button" data-asignar="' + x.id + '">Asignar código</button> ' +
            '<button class="sz-btn ac-chico ac-claro" type="button" data-descartar="' + x.id + '">Descartar</button>'
          : x.codigo ? '<a class="sz-btn ac-chico ac-claro" href="' + esc(correoA(x.correo, x.nombre, x.codigo, x.duracion, deCodigo(x.codigo))) + '">Escribirle otra vez</a>' : '';
        return '<tr><td>' + esc(x.correo) + '</td><td>' + (quien || '—') + '</td><td>' + esc(fecha(x.creado)) + '</td>' +
          '<td>' + esc(SOL[x.estado]) + (x.codigo ? ': <b>' + esc(bonito(x.codigo)) + '</b> (' + esc(duracion(x.duracion)) + (tokensTxt(deCodigo(x.codigo)) ? ', ' + esc(tokensTxt(deCodigo(x.codigo))) : '') + ')' : '') + '</td><td>' + accion + '</td></tr>';
      }).join('') || '<tr><td colspan="5">Todavía nadie ha pedido código.</td></tr>';
    }
    // El correo lo manda el autor desde el suyo: aquí solo se arma el mensaje.
    // Los tokens del código de una solicitud salen de la lista de códigos (solicitudes_lista no los trae).
    function deCodigo(cod) { return lista.filter(function (k) { return k.codigo === cod; })[0] || {}; }
    function correoA(correo, nombre, cod, dur, tk) {
      var sitio = location.href.replace(/[^/]*$/, '');
      var cuerpo = 'Hola' + (nombre ? ' ' + nombre : '') + ':\n\nGracias por querer probar Auditavisión, el gasto público a la vista.\n\n' +
        'Tu código de acceso es: ' + bonito(cod) + '\n' +
        (dur === '100 years' ? 'Tu acceso es ilimitado.' : 'Te da ' + duracion(dur).toLowerCase() + ' de acceso a toda la plataforma, contados desde que lo ingreses.') + '\n' +
        (tk && tk.tokens_ilimitado ? 'Además, no gastas tokens mientras dure tu acceso.\n' : tk && tk.tokens ? 'Además, suma ' + tk.tokens + ' tokens a tu billetera, una sola vez, en el navegador donde lo ingreses.\n' : '') + '\n' +
        'Entra aquí: ' + sitio + 'canjea-tu-codigo.html?c=' + cod + '\n\n' +
        'Cuando se te acabe el tiempo, pide otro desde la misma página. Y si ves algo que mejorar, cuéntanos: tu opinión nos ayuda mucho.\n';
      return 'mailto:' + encodeURIComponent(correo) + '?subject=' + encodeURIComponent('Tu código de acceso a Auditavisión') + '&body=' + encodeURIComponent(cuerpo);
    }
    function carga() {
      return Promise.all([
        rpc('codigos_lista').then(function (j) { lista = j || []; pinta(); estados(); }),
        rpc('solicitudes_lista').then(function (j) { sols = j || []; pintaSol(); })
      ]);
    }
    $('acSol').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.asignar) {
        var dur = $('acSol').querySelector('select[data-sol="' + b.dataset.asignar + '"]').value;
        // Ronda 28B: los tokens solo viajan si se eligieron (el panel sigue sirviendo antes de subir la migración).
        var tk = tokensDe({ tokens: $('acSol').querySelector('[data-sol-tk="' + b.dataset.asignar + '"]'), tokensN: $('acSol').querySelector('[data-sol-tkn="' + b.dataset.asignar + '"]') });
        var args = { p_id: +b.dataset.asignar, p_duracion: dur };
        if (tk.ilim) args.p_ilimitado = true; else if (tk.n) args.p_tokens = tk.n;
        b.disabled = true;
        rpc('atender_solicitud', args).then(function (r) {
          location.href = correoA(r.correo, r.nombre, r.codigo, r.duracion, { tokens: r.tokens, tokens_ilimitado: r.ilimitado });
          return carga();
        }).catch(function () { b.disabled = false; alert('No se pudo asignar el código. Intenta de nuevo.'); });
      } else if (b.dataset.descartar && confirm('¿Descartar esta solicitud?')) {
        rpc('descartar_solicitud', { p_id: +b.dataset.descartar }).then(carga);
      }
    });
    // El código de la administración (pedido del autor, 30-10-2026): solo
    // suyo, cambia cada lunes y abre la plataforma hasta ese lunes.
    var sem = null;
    function semana(cambiar) {
      return rpc('codigo_admin_semana', { p_cambiar: !!cambiar }).then(function (j) {
        sem = j;
        var b = $('acSemCod'); b.textContent = bonito(j.codigo); b.dataset.copia = bonito(j.codigo);
        $('acSemVence').innerHTML = 'Es solo tuyo y cambia solo el <b>' + esc(fecha(j.hasta)) + '</b> (hora de tu dispositivo). ' +
          'Cuando cambie, tu acceso termina y la entrada te manda aquí por el nuevo.';
        return j;
      });
    }
    $('acSemCod').addEventListener('click', function () {
      var b = $('acSemCod'); if (!b.dataset.copia || !navigator.clipboard) return;
      navigator.clipboard.writeText(b.dataset.copia).then(function () { b.classList.add('ac-copiado'); setTimeout(function () { b.classList.remove('ac-copiado'); }, 1200); });
    });
    $('acSemCambiar').addEventListener('click', function () {
      if (!confirm('¿Cambiar tu código ahora? El actual deja de abrir en todos tus dispositivos.')) return;
      var p = A.leer(); if (p && p.admin) A.guardar(null);
      semana(true).then(carga).then(activaPase).catch(function () { alert('No se pudo cambiar. Intenta de nuevo.'); });
    });
    // El pase de este navegador con el código de la semana (para el candado).
    // Ronda 13 (23-11-2026): el autor entró con su código maestro y, al pasar a
    // otra pestaña, la entrada lo regresó. Ahora el pase se activa a la vista,
    // con su motivo si falla y «Reintentar», nunca en silencio.
    var MOT_PASE = {
      espera: 'la entrada recibió muchos intentos desde tu red; espera unos minutos y reintenta',
      agotado: 'tu código de la semana ya se usó todas las veces que permite: cámbialo en «Mi acceso»',
      no_valido: 'tu código de la semana ya no abre (quizá lo cambiaste en otro dispositivo)',
      vencido: 'tu código de la semana ya pasó su lunes',
      formato: 'tu código de la semana no llegó completo',
      conexion: 'no hubo conexión con la base',
      sin_pase: 'la base no devolvió un pase vigente'
    };
    function motivoPase(j) { return MOT_PASE[j && j.motivo] || (j && j.message) || MOT_PASE.sin_pase; }
    function semanaVigente(nueva) {
      return !nueva && sem && sem.codigo && Date.parse(sem.hasta) > Date.now() ? Promise.resolve(sem) : semana();
    }
    function canjeaSem(k, pase) {
      return A.pide({ accion: 'canjear', codigo: k.codigo, pase: pase || null })
        .catch(function () { throw { motivo: 'conexion' }; });
    }
    function paseAdmin(intento) {
      var p = A.leer(), k;
      if (p && p.admin && A.vigente(p)) return Promise.resolve(p);
      return semanaVigente(intento).then(function (x) {
        if (!x || !x.codigo) throw { motivo: 'sin_pase' };
        k = x; return canjeaSem(k, p && p.pase);
      }).then(function (j) {
        // Ya canjeado en este pase: si sigue vigente, sirve; si venció (un lunes), pase nuevo.
        if (j && j.motivo === 'ya_canjeado') {
          if (j.hasta && Date.parse(j.hasta) > Date.now()) j.ok = true;
          else return canjeaSem(k, null);
        }
        return j;
      }).then(function (j) {
        // El código cambió en otro dispositivo: se pide el de ahora y se prueba una vez más.
        if (j && (j.motivo === 'no_valido' || j.motivo === 'vencido') && !intento) { sem = null; return paseAdmin(true); }
        if (!j || !j.ok || !j.pase || !(Date.parse(j.hasta) > Date.now())) throw (j && j.motivo ? j : { motivo: 'sin_pase' });
        var nuevo = { pase: j.pase, hasta: j.hasta, visto: Date.now(), admin: true };
        A.guardar(nuevo);
        return nuevo;
      });
    }
    // A dónde ibas cuando la entrada te mandó aquí (solo una página de la plataforma).
    var seguir = new URLSearchParams(location.search).get('volver') || '';
    if (!/^[\w.-]+\.html([?#][^\s]*)?$/.test(seguir) || /^(canjea-tu-codigo|administracion-codigos)\.html/.test(seguir)) seguir = '';
    function activaPase() {
      var est = $('acPaseEstado'), re = $('acPaseReintentar');
      if (!est) return paseAdmin();
      re.hidden = true; est.className = 'ac-estado ac-pase';
      est.textContent = 'Activando tu pase de esta semana en este navegador…';
      return paseAdmin().then(function (p) {
        est.className = 'ac-estado ac-pase ac-pase-ok';
        est.textContent = esIlimitado(p.hasta) ? 'Pase de administración activo en este navegador.'
          : 'Pase de administración activo en este navegador hasta el ' + fecha(p.hasta) + '.';
        if (A.pestana) A.pestana();
        if (seguir) { est.textContent += ' Te regresamos a donde ibas…'; location.replace(seguir); }
        return p;
      }).catch(function (j) {
        est.className = 'ac-estado ac-pase ac-pase-mal';
        est.textContent = 'No se activó tu pase en este navegador: ' + motivoPase(j) + '. Mientras, las otras páginas te mandan a la entrada.';
        re.hidden = false;
      });
    }
    $('acPaseReintentar').addEventListener('click', function () { activaPase(); });
    $('acComoAdmin').addEventListener('click', function () {
      var est = $('acComoAdminEstado');
      est.textContent = 'Preparando tu acceso…';
      paseAdmin().then(function () { location.href = seguir || 'index.html'; })
        .catch(function (j) { est.textContent = 'No se pudo preparar tu acceso: ' + motivoPase(j) + '.'; });
    });

    // El código maestro (pedido del autor, 30-10-2026): con él, la entrada te
    // reconoce sin correo. No cambia solo: lo cambias aquí cuando quieras.
    function maestroInfo() {
      return rpc('codigo_admin_info').then(function (j) {
        $('acMaeEstado').innerHTML = j.puesto
          ? 'Ya tienes código maestro. Lo cambiaste el <b>' + esc(fecha(j.cambiado)) + '</b>.'
          : 'Aún no pones tu código maestro: mientras, entras con tu correo.';
        var e = j.entradas || [];
        $('acMaeEntradas').innerHTML = e.length
          ? 'Últimas entradas con él: ' + e.map(function (x) { return esc(fecha(x)); }).join(' · ') + '. Si ves una que no fue tuya, cámbialo.'
          : '';
      });
    }
    $('acMaestro').addEventListener('submit', function (e) {
      e.preventDefault();
      var f = $('acMaestro'), est = $('acMaeGuardar'), a = limpia(f.nuevo.value), b = limpia(f.otra.value);
      if (a.length !== 8 || f.nuevo.value.replace(/[\s-]/g, '').length !== 8) { est.textContent = 'Son 8 caracteres: números y letras de la A a la Z.'; return; }
      if (a !== b) { est.textContent = 'Los dos no coinciden: escríbelo igual en las dos casillas.'; return; }
      est.textContent = 'Guardando…';
      rpc('fijar_codigo_admin', { p_codigo: a }).then(function () {
        f.reset(); est.textContent = 'Listo: desde ahora la entrada te reconoce con ese código. El anterior ya no abre.';
        return maestroInfo();
      }).catch(function (x) { est.textContent = (x && x.message) ? 'No se guardó: ' + x.message + '.' : 'No se pudo guardar. Intenta de nuevo.'; });
    });

    // ---------------------------------------------------------------------
    // Las pestañas del panel (18-11-2026). La elegida se recuerda en la pestaña
    // del navegador y en la dirección (#tablero, #codigos…).
    // Ronda 20: la lista sale de los botones del panel (HOJAS de acceso.py), para que
    // una pestaña nueva no rebote al tablero.
    var HOJAS = [].map.call(raiz.querySelectorAll('[data-hoja]'), function (b) { return b.dataset.hoja; }), cargado = {};
    function hoja(id, foco) {
      if (HOJAS.indexOf(id) < 0) id = 'tablero';
      raiz.querySelectorAll('[data-hoja]').forEach(function (b) {
        var si = b.dataset.hoja === id;
        b.setAttribute('aria-selected', String(si)); b.tabIndex = si ? 0 : -1;
        $('ac-hoja-' + b.dataset.hoja).hidden = !si;
        if (si && foco) b.focus();
      });
      try { sessionStorage.setItem('av-admin-hoja', id); } catch (e) {}
      if (location.hash.slice(1) !== id) history.replaceState(null, '', '#' + id);
      if (s && !admin.hidden) { if (id === 'tablero' && !cargado.tablero) tablero(); if (id === 'bitacora' && !cargado.bitacora) bitacora(); if (id === 'aprendizaje' && !cargado.aprendizaje) aprendizaje(); if (id === 'redaccion' && !cargado.redaccion) redaccion(); if (id === 'agora' && !cargado.agora) agoraHoja(); if (id === 'pagos' && !cargado.pagos) pagosHoja(); if (id === 'tesoreria' && !cargado.tesoreria) tesoreriaHoja(); }
    }
    raiz.querySelectorAll('[data-hoja]').forEach(function (b, i, todas) {
      b.addEventListener('click', function () { hoja(b.dataset.hoja); });
      b.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
        e.preventDefault(); hoja(todas[(i + d + todas.length) % todas.length].dataset.hoja, true);
      });
    });
    function hojaInicial() {
      var h0 = location.hash.slice(1); if (HOJAS.indexOf(h0) >= 0) return h0;
      try { return sessionStorage.getItem('av-admin-hoja') || 'tablero'; } catch (e) { return 'tablero'; }
    }

    // ---------------------------------------------------------------------
    // El tablero de uso: lo cuenta la base (uso_tablero) y aquí se dibuja.
    function num(n) { return (+n || 0).toLocaleString('es-MX'); }
    var periodo = 30, tab = null;
    function barras(filas, et, val, extra, vacio) {
      if (!filas || !filas.length) return '<p class="ac-ayuda">' + (vacio || 'Todavía no hay datos en este periodo.') + '</p>';
      var max = Math.max.apply(null, filas.map(function (f) { return +f[val] || 0; })) || 1;
      return '<ol class="ac-barras">' + filas.map(function (f) {
        var v = +f[val] || 0;
        return '<li><span class="ac-barra-et" title="' + esc(et(f)) + '">' + esc(et(f)) + '</span>' +
          '<span class="ac-barra-pista" aria-hidden="true"><i style="width:' + Math.max(1, Math.round(v / max * 100)) + '%"></i></span>' +
          '<b>' + num(v) + '</b>' + (extra ? '<small>' + esc(extra(f)) + '</small>' : '') + '</li>';
      }).join('') + '</ol>';
    }
    function columnas(filas, val, etiqueta, titulo, resumen) {
      if (!filas || !filas.length) return '<p class="ac-ayuda">Todavía no hay datos en este periodo.</p>';
      var n = filas.length, max = Math.max.apply(null, filas.map(function (f) { return +f[val] || 0; })) || 1;
      var w = 100 / n, h = 120;
      var rects = filas.map(function (f, i) {
        var v = +f[val] || 0, alto = v ? Math.max(1.5, v / max * (h - 6)) : 0;
        return '<rect x="' + (i * w + w * 0.12).toFixed(2) + '" y="' + (h - alto).toFixed(2) + '" width="' + (w * 0.76).toFixed(2) + '" height="' + alto.toFixed(2) + '">' +
          '<title>' + esc(titulo(f)) + '</title></rect>';
      }).join('');
      return '<svg class="ac-cols" viewBox="0 0 100 ' + h + '" preserveAspectRatio="none" role="img" aria-label="' + esc(resumen) + '">' +
        '<line x1="0" y1="' + h + '" x2="100" y2="' + h + '"></line>' + rects + '</svg>' +
        '<p class="ac-cols-eje"><span>' + esc(etiqueta(filas[0])) + '</span><span>Máximo: ' + num(max) + '</span><span>' + esc(etiqueta(filas[n - 1])) + '</span></p>';
    }
    function diaCorto(d) { return new Date(d + 'T12:00:00').toLocaleDateString('es-MX', { day: 'numeric', month: 'short' }); }
    function graf(id, html) { var g = $('acG-' + id); if (g) g.querySelector('.ac-graf-cuerpo').innerHTML = html; }
    var MODO_N = { inspector: 'Inspector', periodista: 'Periodista', ciudadano: 'Ciudadano', ambientalista: 'Ambientalista', 'sin modo': 'Sin modo' };
    function pintaTablero() {
      var t = tab; if (!t) return;
      var r = t.resumen || {}, ses = +r.sesiones || 0;
      var kp = [
        ['Personas', r.personas, 'navegadores con pase distintos'],
        ['Visitas', ses, 'sesiones (una por pestaña abierta)'],
        ['Páginas vistas', r.vistas, ses ? 'unas ' + (r.vistas / ses).toFixed(1) + ' por visita (auditada)' : ''],
        ['Minutos de uso', r.minutos, ses ? 'unos ' + (r.minutos / ses).toFixed(1) + ' por visita (auditada)' : 'con la página a la vista'],
        ['Clics', r.clics, 'ligas, botones y pestañas'],
        ['Preguntas al Auditor', r.preguntas, 'solo el modo y a dónde llevó'],
        ['Sin respuesta', t.sin_respuesta, 'preguntas que el chat no supo contestar'],
        ['Canjes', t.canjes, 'códigos canjeados en el periodo']
      ];
      $('acKpis').innerHTML = kp.map(function (k) {
        return '<div class="ac-kpi"><span>' + esc(k[0]) + '</span><b>' + num(k[1]) + '</b><small>' + esc(k[2]) + '</small></div>';
      }).join('');
      // Lo que conviene mirar: tres lecturas de las mismas cifras, sin calificar.
      var mir = [], sec = (t.secciones || []).filter(function (x) { return x.minutos > 0; });
      if (sec.length) mir.push('El tema con más tiempo es <b>' + esc(sec[0].seccion) + '</b>: ' + num(sec[0].minutos) + ' minutos' + (sec[1] ? '; le sigue ' + esc(sec[1].seccion) + ' con ' + num(sec[1].minutos) + '.' : '.'));
      var rapidas = (t.paginas || []).filter(function (p) { return p.vistas >= 10 && p.minutos / p.vistas < 0.25; });
      if (rapidas.length) mir.push('Se abren mucho y se dejan rápido (menos de 15 segundos por vista): ' + rapidas.slice(0, 3).map(function (p) { return '<a href="' + esc(p.pagina) + '">' + esc(p.pagina) + '</a>'; }).join(', ') + '. Conviene revisar si su entrada contesta lo que se busca.');
      if (+t.sin_respuesta) mir.push(num(t.sin_respuesta) + ' preguntas al chat se quedaron sin respuesta en el periodo: son las fichas que faltan en la base (tabla <code>preguntas_bot</code> de Supabase).');
      var hz = (t.horas || []).slice().sort(function (a, b) { return b.vistas - a.vistas; })[0];
      if (hz && hz.vistas) mir.push('La hora con más visitas es de las ' + hz.hora + ':00 a las ' + hz.hora + ':59.');
      $('acMirar').hidden = !mir.length;
      $('acMirar').innerHTML = '<b>Lo que conviene mirar</b><ul>' + mir.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>';
      graf('dia', columnas(t.por_dia, 'vistas', function (f) { return diaCorto(f.dia); },
        function (f) { return diaCorto(f.dia) + ': ' + num(f.vistas) + ' páginas, ' + num(f.personas) + ' personas, ' + num(f.minutos) + ' min'; },
        'Páginas vistas por día, del ' + diaCorto(t.desde) + ' a hoy'));
      graf('secciones', barras(t.secciones, function (f) { return f.seccion; }, 'minutos', function (f) { return num(f.vistas) + ' vistas'; }));
      graf('paginas', barras(t.paginas, function (f) { return f.pagina; }, 'vistas', function (f) { return num(f.minutos) + ' min · ' + f.seccion; }));
      graf('clics', barras(t.clics, function (f) { return f.destino.charAt(0) === '[' ? (f.etiqueta || f.destino) + ' (botón)' : f.etiqueta ? f.etiqueta + ' → ' + f.destino : f.destino; }, 'n'));
      graf('chat', barras(t.modos, function (f) { return MODO_N[f.modo] || f.modo; }, 'n', null, 'Nadie le ha preguntado al Auditor en este periodo.') +
        (t.destinos_chat && t.destinos_chat.length ? '<p class="ac-ayuda">A dónde llevaron las respuestas:</p>' + barras(t.destinos_chat, function (f) { return f.destino; }, 'n') : ''));
      graf('horas', columnas(t.horas, 'vistas', function (f) { return f.hora + ':00'; }, function (f) { return f.hora + ':00 a ' + f.hora + ':59: ' + num(f.vistas) + ' páginas'; },
        'Páginas vistas por hora del día'));
      graf('codigos', barras(t.codigos, function (f) { return bonito(f.codigo) + (f.nota ? ' · ' + f.nota : ''); }, 'minutos',
        function (f) { return num(f.personas) + (f.personas == 1 ? ' persona · ' : ' personas · ') + num(f.vistas) + ' vistas'; }, 'Ningún código con uso medido en este periodo.'));
      estados();
    }
    function estados() {
      var cuenta = {};
      lista.forEach(function (k) { if (!k.archivado && !k.semanal) cuenta[k.estado] = (cuenta[k.estado] || 0) + 1; });
      graf('estados', barras(Object.keys(EST).map(function (e) { return { e: EST[e], n: cuenta[e] || 0 }; }).filter(function (x) { return x.n; }),
        function (f) { return f.e; }, 'n', null, 'Todavía no hay códigos.'));
    }
    function tablero() {
      cargado.tablero = true;
      $('acTabEstado').textContent = 'Cargando el tablero…';
      return rpc('uso_tablero', { p_dias: periodo }).then(function (j) {
        tab = j; $('acTabEstado').textContent = 'Del ' + diaCorto(j.desde) + ' a hoy (' + j.dias + ' días).'; pintaTablero();
      }).catch(function (e) {
        cargado.tablero = false;
        $('acTabEstado').textContent = 'No se pudo cargar el tablero' + (e && e.message ? ': ' + e.message : '') + '. Si es la primera vez, falta subir la migración del control interno.';
      });
    }
    raiz.querySelectorAll('[data-periodo]').forEach(function (b) {
      b.addEventListener('click', function () {
        periodo = +b.dataset.periodo;
        raiz.querySelectorAll('[data-periodo]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        tablero();
      });
    });
    $('acTabRecargar').addEventListener('click', tablero);
    $('acTabCsv').addEventListener('click', function () {
      if (!tab) return;
      var f = [['parte', 'concepto', 'valor', 'detalle']], r = tab.resumen || {};
      Object.keys(r).forEach(function (k) { f.push(['resumen', k, r[k], '']); });
      f.push(['resumen', 'canjes', tab.canjes, ''], ['resumen', 'sin_respuesta', tab.sin_respuesta, '']);
      (tab.por_dia || []).forEach(function (x) { f.push(['por_dia', x.dia, x.vistas, 'personas ' + x.personas + ' · sesiones ' + x.sesiones + ' · minutos ' + x.minutos]); });
      (tab.secciones || []).forEach(function (x) { f.push(['tema', x.seccion, x.minutos, 'minutos · ' + x.vistas + ' vistas']); });
      (tab.paginas || []).forEach(function (x) { f.push(['pagina', x.pagina, x.vistas, 'vistas · ' + x.minutos + ' min']); });
      (tab.clics || []).forEach(function (x) { f.push(['clic', x.destino, x.n, x.etiqueta || '']); });
      (tab.modos || []).forEach(function (x) { f.push(['chat_modo', x.modo, x.n, '']); });
      (tab.destinos_chat || []).forEach(function (x) { f.push(['chat_destino', x.destino, x.n, '']); });
      (tab.horas || []).forEach(function (x) { f.push(['hora', x.hora, x.vistas, 'vistas']); });
      (tab.codigos || []).forEach(function (x) { f.push(['codigo', bonito(x.codigo), x.minutos, 'minutos · ' + x.personas + ' personas · ' + x.vistas + ' vistas']); });
      bajaCsv('tablero-de-uso-' + tab.dias + '-dias.csv', f);
    });

    // ---------------------------------------------------------------------
    // La bitácora: lo anota la base sola; aquí solo se lee, filtra y baja.
    var bit = [];
    var CAMPO = { duracion: 'duración', personas: 'personas', canjear_antes: 'canjear antes del', nota: 'nota', tiempo_extra: 'tiempo extra',
      tokens: 'tokens', personas_con_mas_tiempo: 'personas con más tiempo', personas_mas: 'personas de más', estaba: 'estaba', lo_habian_usado: 'lo habían usado', codigo: 'código' };
    function valor(k, v) {
      if (v == null || v === '') return '—';
      if (/^\d{4}-\d{2}-\d{2}T/.test(String(v))) return fecha(v);
      if (k === 'duracion' || k === 'tiempo_extra') return duracion(String(v));
      if (k === 'codigo') return bonito(String(v));
      return String(v);
    }
    function detalle(d) {
      return Object.keys(d || {}).map(function (k) {
        var v = d[k];
        return esc(CAMPO[k] || k) + ': ' + (Array.isArray(v) ? esc(valor(k, v[0])) + ' → <b>' + esc(valor(k, v[1])) + '</b>' : '<b>' + esc(valor(k, v)) + '</b>');
      }).join(' · ');
    }
    function objeto(o) { return o && /^[0-9A-Z]{8}$/.test(o) ? bonito(o) : (o || ''); }
    function pintaBit() {
      var que = $('acBitQue').value, q = limpiaBusca($('acBitBusca').value);
      var ver = bit.filter(function (x) {
        if (que && x.accion !== que) return false;
        return !q || limpiaBusca([x.quien, x.accion, x.objeto, JSON.stringify(x.detalle)].join(' ')).indexOf(q) >= 0;
      });
      $('acBit').querySelector('tbody').innerHTML = ver.map(function (x) {
        return '<tr><td>' + esc(fecha(x.en)) + '</td><td>' + esc(x.quien) + '</td><td><span class="ac-chip">' + esc(x.accion) + '</span></td>' +
          '<td>' + esc(objeto(x.objeto)) + '</td><td>' + detalle(x.detalle) + '</td></tr>';
      }).join('') || '<tr><td colspan="5">' + (bit.length ? 'Nada coincide con el filtro.' : 'Todavía no hay movimientos anotados.') + '</td></tr>';
    }
    function bitacora() {
      cargado.bitacora = true;
      return rpc('bitacora_lista', { p_limite: 2000 }).then(function (j) {
        bit = j || [];
        var cuenta = {};
        bit.forEach(function (x) { cuenta[x.accion] = (cuenta[x.accion] || 0) + 1; });
        var sel = $('acBitQue'), elegido = sel.value;
        sel.innerHTML = '<option value="">Todo (' + bit.length + ')</option>' + Object.keys(cuenta).sort().map(function (a) {
          return '<option value="' + esc(a) + '"' + (a === elegido ? ' selected' : '') + '>' + esc(a) + ' (' + cuenta[a] + ')</option>';
        }).join('');
        var hoy = bit.filter(function (x) { return Date.now() - Date.parse(x.en) < 864e5 * 7; }).length;
        $('acBitResumen').innerHTML = '<span class="ac-chip">Movimientos: <b>' + bit.length + '</b></span> <span class="ac-chip">En los últimos 7 días: <b>' + hoy + '</b></span>';
        pintaBit();
      }).catch(function (e) {
        cargado.bitacora = false;
        $('acBit').querySelector('tbody').innerHTML = '<tr><td colspan="5">No se pudo leer la bitácora' + (e && e.message ? ': ' + esc(e.message) : '') + '.</td></tr>';
      });
    }
    // ---------------------------------------------------------------------
    // El buzón de aprendizaje (Ronda 41): las dudas que los lectores mandan desde el chat, ya anonimizadas en su
    // navegador. Se lee al abrir la hoja (aprendizaje_lista) y cada cambio de estado o de nota va con aprendizaje_marca.
    var aps = [], AP_ET = {};
    [].forEach.call($('acApEstado').options, function (o) { if (o.value) AP_ET[o.value] = o.textContent; });
    function pintaAp() {
      var est = $('acApEstado').value, q = limpiaBusca($('acApBusca').value), orden = $('acApOrden').value;
      var nuevas = aps.filter(function (x) { return x.estado === 'nueva'; }).length;
      $('acApCuenta').textContent = nuevas ? nuevas + (nuevas === 1 ? ' nueva' : ' nuevas') : 'sin dudas nuevas';
      var ver = aps.filter(function (x) {
        if (est && x.estado !== est) return false;
        return !q || limpiaBusca(x.pregunta_anonima + ' ' + (x.nota_admin || '')).indexOf(q) >= 0;
      }).sort(function (a, b) {
        return orden === 'reciente' ? Date.parse(b.actualizada_en) - Date.parse(a.actualizada_en) : (b.veces - a.veces) || (Date.parse(b.actualizada_en) - Date.parse(a.actualizada_en));
      });
      $('acAp').querySelector('tbody').innerHTML = ver.map(function (x) {
        var ops = Object.keys(AP_ET).map(function (k) { return '<option value="' + k + '"' + (k === x.estado ? ' selected' : '') + '>' + esc(AP_ET[k]) + '</option>'; }).join('');
        return '<tr><td>' + esc(x.pregunta_anonima) + (x.modo ? ' <span class="ac-chip">' + esc(MODO_N[x.modo] || x.modo) + '</span>' : '') +
          (x.sin_respuesta ? ' <span class="ac-chip ac-sin_usar">quedó sin respuesta</span>' : '') + '</td>' +
          '<td><b>' + num(x.veces) + '</b></td><td>' + esc(fecha(x.creada_en)) + (x.actualizada_en !== x.creada_en ? '<br><small>movida: ' + esc(fecha(x.actualizada_en)) + '</small>' : '') + '</td>' +
          '<td><select class="ac-campo ac-ap-estado" data-ap-estado="' + x.id + '" aria-label="Estado de la duda">' + ops + '</select></td>' +
          '<td><textarea class="ac-campo ac-ap-nota" data-ap-nota="' + x.id + '" rows="2" maxlength="600" aria-label="Nota de investigación" placeholder="Qué documento la contesta, qué falta…">' + esc(x.nota_admin || '') + '</textarea></td>' +
          '<td><button class="sz-btn sz-btn-of ac-chico" type="button" data-ap-guardar="' + x.id + '">Guardar</button></td></tr>';
      }).join('') || '<tr><td colspan="6">' + (aps.length ? 'Ninguna duda coincide con el filtro.' : 'Todavía no llega ninguna duda al buzón.') + '</td></tr>';
    }
    function aprendizaje() {
      cargado.aprendizaje = true;
      $('acApAviso').textContent = 'Leyendo el buzón…';
      return rpc('aprendizaje_lista').then(function (j) { aps = j || []; $('acApAviso').textContent = ''; pintaAp(); }).catch(function (e) {
        cargado.aprendizaje = false;
        $('acApAviso').textContent = 'No se pudo leer el buzón' + (e && e.message ? ': ' + e.message : '') + '. Si la migración del buzón (20261128000001) todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
    }
    ['acApEstado', 'acApOrden'].forEach(function (i) { $(i).addEventListener('change', pintaAp); });
    $('acApBusca').addEventListener('input', pintaAp);
    $('acApRecargar').addEventListener('click', aprendizaje);
    $('acAp').addEventListener('click', function (e) {
      var b = e.target.closest('button[data-ap-guardar]'); if (!b) return;
      var id = +b.dataset.apGuardar, est = $('acAp').querySelector('[data-ap-estado="' + id + '"]').value, nota = $('acAp').querySelector('[data-ap-nota="' + id + '"]').value;
      b.disabled = true;
      rpc('aprendizaje_marca', { p_id: id, p_estado: est, p_nota: nota || null }).then(function (f) {
        aps = aps.map(function (x) { return x.id === id ? (Array.isArray(f) ? f[0] : f) || x : x; });
        cargado.bitacora = false;
        $('acApAviso').textContent = 'Guardado: la duda quedó como «' + (AP_ET[est] || est) + '».';
        pintaAp();
      }).catch(function (e2) { b.disabled = false; $('acApAviso').textContent = 'No se pudo guardar' + (e2 && e2.message ? ': ' + e2.message : '') + '.'; });
    });
    $('acApCsv').addEventListener('click', function () {
      bajaCsv('aprendizaje-auditavision.csv', [['id', 'duda', 'modo', 'sin_respuesta', 'veces', 'estado', 'nota', 'llego', 'movida']].concat(aps.map(function (x) {
        return [x.id, x.pregunta_anonima, x.modo || '', x.sin_respuesta ? 'sí' : 'no', x.veces, AP_ET[x.estado] || x.estado, x.nota_admin || '', x.creada_en, x.actualizada_en];
      })));
    });
    // ---------------------------------------------------------------------
    // La Mesa de Redacción Verificada del Noticiero (Ronda 50). Los borradores los arma la función «noticiero-agente»
    // (el radar diario de los seis medios o la nota que se pega aquí) y esta hoja los lista (noticiero_lista), los
    // edita (por la función, que vuelve a pasar el candado de cifras) y los publica, archiva o descarta
    // (noticiero_estado). Nada se publica solo: publicar es siempre un botón de aquí.
    var nts = [], NT_ET = {}, NT_TEMA = {};
    [].forEach.call($('acNtEstado').options, function (o) { if (o.value) NT_ET[o.value] = o.textContent; });
    [].forEach.call($('acNtTemas').options, function (o) { NT_TEMA[o.value] = o.textContent; });
    var NT_CAMPOS = [['titulo', 'Título', 200, 1], ['resumen', 'Resumen', 600, 3], ['que_circulo', 'Qué circuló', 1200, 4],
      ['que_dicen_docs', 'Qué dicen los documentos', 2000, 6], ['que_falta', 'Qué falta', 1200, 4], ['pregunta_auditor', 'Pregunta para el Auditor', 300, 1]];
    var NT_ACCION = { publicada: 'Publicar', borrador: 'Pasar a borrador', archivada: 'Archivar', descartada: 'Descartar' };
    function mesa(cuerpo) {
      return token().then(function (t) { return auth('/functions/v1/noticiero-agente', cuerpo, t); });
    }
    function motivo(e) { return e && (e.error || e.message) ? ': ' + (e.error || e.message) : ''; }
    function ligaSegura(u) { return typeof u === 'string' && /^https:\/\/[^\s<>"']+$/.test(u) ? u : ''; }
    // Ronda 99: el mensaje para el Canal de WhatsApp. Sale solo de lo ya guardado de la nota (lo que pasó el candado
    // de cifras), nunca de lo que está a medio editar: el titular en negritas, su resumen (o lo que dicen los
    // documentos), el aviso de «pendiente» si no tiene documento en la base y la liga pública del Noticiero.
    // Solo se ofrece en la nota publicada o en el borrador que ya pasa el candado. Nada se envía: se copia.
    function paraWa(x) { return !!x.titulo && (x.estado === 'publicada' || (x.estado === 'borrador' && x.cifras_ok)); }
    function unRenglon(t) { return String(t || '').replace(/\s+/g, ' ').trim(); }
    function mensajeWa(x) {
      var sitio = $('acNtLista').dataset.ntSitio || '';
      var liga = sitio + (x.estado === 'publicada' && /^[a-z0-9-]+$/.test(x.slug || '') ? '#nota-' + x.slug : '');
      var cuerpo = unRenglon(x.resumen) || unRenglon(x.que_dicen_docs);
      var p = ['*' + unRenglon(x.titulo).replace(/\*/g, '') + '*'];
      if (cuerpo) p.push(cuerpo);
      if (!x.verificada) p.push('Pendiente: sin documento en la base.');
      p.push('Lee el detalle y contrástalo con los documentos en el Noticiero de Auditavisión:\n' + liga);
      return p.join('\n\n');
    }
    function copiaTx(tx) {
      if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(tx);
      return new Promise(function (ok, no) {
        var t = document.createElement('textarea');
        t.value = tx; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
        document.body.appendChild(t); t.select();
        var bien = false; try { bien = document.execCommand('copy'); } catch (e) { bien = false; }
        document.body.removeChild(t);
        if (bien) ok(); else no(new Error('sin portapapeles'));
      });
    }
    function tarjetaNt(x) {
      var sueltas = Array.isArray(x.cifras_sueltas) ? x.cifras_sueltas : [], url = ligaSegura(x.url_origen);
      var campos = NT_CAMPOS.map(function (c) {
        var v = esc(x[c[0]] || ''), at = ' class="ac-campo ac-nt-campo" data-nt-campo="' + c[0] + '" maxlength="' + c[2] + '"';
        return '<label class="ac-nt-et">' + c[1] + (c[3] === 1 ? '<input' + at + ' value="' + v + '">' : '<textarea' + at + ' rows="' + c[3] + '">' + v + '</textarea>') + '</label>';
      }).join('');
      var temas = '<option value="">Sin tema</option>' + Object.keys(NT_TEMA).map(function (k) { return '<option value="' + k + '"' + (k === x.tema ? ' selected' : '') + '>' + esc(NT_TEMA[k]) + '</option>'; }).join('');
      var fu = (Array.isArray(x.fuentes) ? x.fuentes : []).map(function (f) {
        var ir = typeof f.ir === 'string' && /^[a-z0-9-]+\.html(#[\w-]+)?$/i.test(f.ir) ? f.ir : '';
        return '<li>' + (ir ? '<a href="' + esc(ir) + '" target="_blank" rel="noopener">' + esc(f.tit || ir) + '</a>' : esc(f.tit || '')) + '</li>';
      }).join('');
      var botones = Object.keys(NT_ACCION).filter(function (e) { return e !== x.estado; }).map(function (e) {
        return '<button class="sz-btn ac-chico ' + (e === 'publicada' ? 'sz-btn-of' : 'ac-claro') + '" type="button" data-nt-estado="' + e + '">' + NT_ACCION[e] + '</button>';
      }).join(' ');
      return '<article class="ac-nt ac-nt-' + esc(x.estado) + '" data-nt="' + x.id + '">' +
        '<p class="ac-nt-chips"><span class="ac-chip ac-nt-e">' + esc(NT_ET[x.estado] || x.estado) + '</span> ' +
        '<span class="ac-chip">' + (x.origen === 'manual' ? 'Pedida a mano' : 'Del radar') + '</span> ' +
        (x.cifras_ok ? '<span class="ac-chip ac-nt-ok">Pasa el candado de cifras</span>' : '<span class="ac-chip ac-nt-mal">Cifras sin documento</span>') + ' ' +
        (x.verificada ? '<span class="ac-chip ac-nt-ok">Con documento de la base</span>' : '<span class="ac-chip">Pendiente: sin documento en la base</span>') + '</p>' +
        '<p class="ac-nt-origen"><b>' + esc(x.medio_origen) + '</b>' + (x.fecha_origen ? ' · ' + esc(fecha(x.fecha_origen)) : '') +
        (url ? ' · <a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">Abrir la nota original</a>' : ' · sin liga') +
        ' · llegó ' + esc(fecha(x.creada_en)) + (x.publicada_en ? ' · publicada ' + esc(fecha(x.publicada_en)) : '') + '</p>' +
        (x.extracto_origen ? '<details class="ac-nota"><summary>Lo que traía el medio (extracto)</summary><p class="ac-ayuda">' + esc(x.extracto_origen) + '</p></details>' : '') +
        (sueltas.length ? '<p class="ac-ayuda ac-ojo" data-nt-sueltas>Cifras sin documento (campo: cifra): <b>' + esc(sueltas.join(' · ')) + '</b>. Quítalas o corrígelas y guarda.</p>' : '') +
        campos +
        '<label class="ac-nt-et">Tema<select class="ac-campo" data-nt-campo="tema">' + temas + '</select></label>' +
        (fu ? '<details class="ac-nota"><summary>Fichas de la base que usó</summary><ul class="ac-nt-fu">' + fu + '</ul></details>' : '') +
        '<p class="ac-acciones"><button class="sz-btn ac-chico ac-claro" type="button" data-nt-guardar>Guardar</button> ' + botones +
        (paraWa(x) ? ' <button class="sz-btn ac-chico ac-claro ac-nt-wa" type="button" data-nt-wa>Copiar para Canal de WhatsApp</button>' : '') + '</p>' +
        '<p class="ac-estado" data-nt-aviso role="status" aria-live="polite"></p></article>';
    }
    function pintaNt() {
      var est = $('acNtEstado').value, q = limpiaBusca($('acNtBusca').value);
      var bor = nts.filter(function (x) { return x.estado === 'borrador'; }).length;
      $('acNtCuenta').textContent = bor ? bor + (bor === 1 ? ' borrador por revisar' : ' borradores por revisar') : 'sin borradores';
      var ver = nts.filter(function (x) {
        if (est && x.estado !== est) return false;
        return !q || limpiaBusca([x.titulo, x.medio_origen, x.resumen, x.que_circulo, x.que_dicen_docs, x.que_falta].join(' ')).indexOf(q) >= 0;
      });
      $('acNtLista').innerHTML = ver.map(tarjetaNt).join('') ||
        '<p class="ac-ayuda">' + (nts.length ? 'Ninguna nota coincide con el filtro.' : 'Todavía no hay notas en la mesa. Corre el radar o verifica una nota tuya.') + '</p>';
    }
    function redaccion() {
      cargado.redaccion = true;
      $('acNtAviso').textContent = 'Leyendo la mesa de redacción…';
      return rpc('noticiero_lista').then(function (j) { nts = j || []; $('acNtAviso').textContent = ''; pintaNt(); }).catch(function (e) {
        cargado.redaccion = false;
        $('acNtAviso').textContent = 'No se pudo leer la mesa de redacción' + motivo(e) + '. Si la migración del Noticiero (20261128000003) todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
    }
    function ponNt(f) {
      f = Array.isArray(f) ? f[0] : f;
      if (f && f.id) nts = nts.map(function (x) { return x.id === f.id ? f : x; });
      cargado.bitacora = false;
      return f;
    }
    function camposNt(art) {
      var c = {};
      art.querySelectorAll('[data-nt-campo]').forEach(function (i) { c[i.dataset.ntCampo] = i.value; });
      return c;
    }
    function avisaNt(id, tx) {
      var a = $('acNtLista').querySelector('[data-nt="' + id + '"] [data-nt-aviso]');
      if (a) a.textContent = tx; else $('acNtAviso').textContent = tx;
    }
    function guardaNt(art) {
      var id = +art.dataset.nt;
      return mesa({ modo: 'guardar', id: id, campos: camposNt(art) }).then(function (r) { return ponNt(r.nota); });
    }
    ['acNtEstado'].forEach(function (i) { $(i).addEventListener('change', pintaNt); });
    $('acNtBusca').addEventListener('input', pintaNt);
    $('acNtRecargar').addEventListener('click', redaccion);
    $('acNtLista').addEventListener('click', function (e) {
      var w = e.target.closest('button[data-nt-wa]');
      if (w) {
        var artW = w.closest('[data-nt]'), idW = +artW.dataset.nt, x = nts.filter(function (n) { return n.id === idW; })[0];
        if (!x) return;
        var tx = mensajeWa(x);
        copiaTx(tx).then(function () {
          w.classList.add('ac-copiado'); setTimeout(function () { w.classList.remove('ac-copiado'); }, 1600);
          avisaNt(idW, 'Copiado para WhatsApp' + (x.estado === 'publicada' ? '.' : ': la nota sigue en borrador; publícala antes de compartirla.'));
        }).catch(function () { avisaNt(idW, 'No se pudo copiar solo. Copia este texto: ' + tx); });
        return;
      }
      var b = e.target.closest('button[data-nt-guardar], button[data-nt-estado]'); if (!b) return;
      var art = b.closest('[data-nt]'), id = +art.dataset.nt, a = art.querySelector('[data-nt-aviso]'), a2 = b.dataset.ntEstado;
      art.querySelectorAll('button').forEach(function (x) { x.disabled = true; });
      a.textContent = a2 ? 'Guardando y cambiando el estado…' : 'Guardando y pasando el candado de cifras…';
      var falla = function (e2) { art.querySelectorAll('button').forEach(function (x) { x.disabled = false; }); a.textContent = 'No se pudo' + motivo(e2) + '.'; };
      // Antes de cambiar el estado se guarda lo editado: así lo que se publica es lo que se ve, ya con su candado.
      var antes = a2 === 'descartada' || a2 === 'archivada' ? Promise.resolve(null) : guardaNt(art);
      antes.then(function (f) {
        if (!a2) { pintaNt(); avisaNt(id, f && f.cifras_ok ? 'Guardada: pasa el candado de cifras.' : 'Guardada, pero trae cifras sin documento: así no se puede publicar.'); return; }
        if (a2 === 'publicada' && f && !f.cifras_ok) { pintaNt(); avisaNt(id, 'No se publicó: la nota trae cifras sin documento. Corrígelas y vuelve a intentar.'); return; }
        return rpc('noticiero_estado', { p_id: id, p_estado: a2 }).then(function (g) {
          ponNt(g); pintaNt();
          $('acNtAviso').textContent = a2 === 'publicada' ? 'Publicada: ya sale en «Lo último, verificado» del Noticiero.' : 'Listo: la nota quedó como «' + (NT_ET[a2] || a2) + '».';
        });
      }).catch(falla);
    });
    $('acNtForm').addEventListener('submit', function (e) {
      e.preventDefault();
      var medio = $('acNtMedio').value.trim(), url = $('acNtUrl').value.trim(), tx = $('acNtTexto').value.trim(), est = $('acNtFormEstado'), bt = $('acNtVerificar');
      if (medio.length < 2 || tx.length < 20) { est.textContent = 'Escribe el medio y lo que afirma la nota (al menos 20 caracteres).'; return; }
      if (url && !ligaSegura(url)) { est.textContent = 'La liga debe empezar con https://'; return; }
      bt.disabled = true; est.textContent = 'El agente está buscando en la base y armando el borrador; puede tardar hasta un minuto…';
      mesa({ modo: 'manual', medio: medio, url: url || null, texto: tx }).then(function (r) {
        bt.disabled = false;
        if (!r || !r.ok) { est.textContent = 'No salió el borrador' + motivo(r) + '.'; return; }
        est.textContent = r.nota && r.nota.estado === 'descartada' ? 'El agente no la vio como nota de dinero público: no dejó borrador.'
          : 'Listo: el borrador está en la bandeja' + (r.nota && r.nota.cifras_ok === false ? ', con cifras sin documento por corregir.' : '.');
        $('acNtTexto').value = ''; $('acNtUrl').value = '';
        $('acNtEstado').value = 'borrador';
        return redaccion();
      }).catch(function (e2) { bt.disabled = false; est.textContent = 'No salió el borrador' + motivo(e2) + '.'; });
    });
    function radarNt(modo) {
      var est = $('acNtRadarEstado'), bs = [$('acNtRadar'), $('acNtFeeds')];
      bs.forEach(function (b) { b.disabled = true; });
      est.textContent = modo === 'radar' ? 'Leyendo los seis feeds y verificando; puede tardar hasta dos minutos…' : 'Leyendo los seis feeds…';
      $('acNtRadarMedios').innerHTML = '';
      mesa({ modo: modo }).then(function (r) {
        bs.forEach(function (b) { b.disabled = false; });
        $('acNtRadarMedios').innerHTML = (r.medios || []).map(function (m) {
          return '<li><b>' + esc(m.medio) + '</b>: ' + (m.ok ? num(m.notas) + ' notas en su feed, ' + num(m.del_tema) + ' de dinero público' : 'su feed no contestó (' + esc(m.error || 'sin respuesta') + ')') + '</li>';
        }).join('');
        if (modo !== 'radar') { est.textContent = 'Lectura de feeds terminada. No se guardó nada.'; return; }
        est.textContent = 'Radar terminado: ' + num(r.borradores) + (r.borradores === 1 ? ' borrador nuevo' : ' borradores nuevos') +
          ' (' + num(r.nuevas) + ' notas nuevas del tema; ' + num(r.descartadas) + ' sin tema y ' + num(r.fallidas) + ' fallidas).';
        $('acNtEstado').value = 'borrador';
        return redaccion();
      }).catch(function (e2) { bs.forEach(function (b) { b.disabled = false; }); est.textContent = 'El radar no terminó' + motivo(e2) + '.'; });
    }
    $('acNtRadar').addEventListener('click', function () { radarNt('radar'); });
    $('acNtFeeds').addEventListener('click', function () { radarNt('feeds'); });
    // ---------------------------------------------------------------------
    // La moderación previa de El Ágora (Ronda 63). Todo hilo y toda réplica que alguien envía desde Comunidad llega
    // «pendiente» (la función «agora» nunca publica). Esta hoja lee la cola (agora_cola) y aprueba, rechaza u oculta
    // (agora_modera), fija un debate (agora_fija) y atiende reportes (agora_reporte_atiende): todo con es_admin().
    // El texto de una publicación se pinta siempre escapado y no se edita aquí.
    var ags = { hilos: [], replicas: [], reportes: [] }, AG_ET = {}, AG_MOT = {};
    [].forEach.call($('acAgEstado').options, function (o) { if (o.value) AG_ET[o.value] = o.textContent; });
    [].forEach.call($('acAgMotivos').options, function (o) { AG_MOT[o.value] = o.textContent; });
    var AG_POSTURA = { dato_doc: 'Dato con documento', pregunta: 'Pregunta', replica: 'Réplica', alerta: 'Alerta ciudadana' };
    var AG_TIPO = { contrapunto: 'Contrapunto', coincidencia: 'Coincidencia', dato: 'Dato adicional', pregunta: 'Pregunta' };
    function tarjetaAg(x, tipo) {
      var url = ligaSegura(x.fuente_url), esHilo = tipo === 'hilo';
      var reps = ags.reportes.filter(function (r) { return esHilo ? r.hilo_id === x.id : r.replica_id === x.id; });
      var bot = [];
      if (x.estado !== 'publicado') bot.push('<button class="sz-btn ac-chico sz-btn-of" type="button" data-ag-estado="publicado">Aprobar</button>');
      if (x.estado === 'pendiente') bot.push('<button class="sz-btn ac-chico ac-claro" type="button" data-ag-estado="rechazado">Rechazar</button>');
      if (x.estado === 'publicado') bot.push('<button class="sz-btn ac-chico ac-claro" type="button" data-ag-estado="oculto">Ocultar del muro</button>');
      if (esHilo && x.estado === 'publicado') bot.push('<button class="sz-btn ac-chico ac-claro" type="button" data-ag-fija="' + (x.fijado ? '0' : '1') + '">' + (x.fijado ? 'Quitar el fijado' : 'Fijar arriba del muro') + '</button>');
      return '<article class="ac-nt ac-ag ac-ag-' + esc(x.estado) + '" data-ag="' + x.id + '" data-ag-tipo="' + tipo + '">' +
        '<p class="ac-nt-chips"><span class="ac-chip ac-nt-e">' + esc(AG_ET[x.estado] || x.estado) + '</span> ' +
        '<span class="ac-chip">' + (esHilo ? 'Hilo · ' + esc(AG_POSTURA[x.postura] || x.postura) : 'Réplica · ' + esc(AG_TIPO[x.tipo] || x.tipo)) + '</span> ' +
        (esHilo ? '<span class="ac-chip">Tema: ' + esc(x.tema_id) + '</span> ' : '') +
        (x.fijado ? '<span class="ac-chip ac-nt-ok">Fijado</span> ' : '') +
        (reps.length ? '<span class="ac-chip ac-nt-mal">' + num(reps.length) + (reps.length === 1 ? ' reporte' : ' reportes') + '</span>' : '') + '</p>' +
        '<p class="ac-nt-origen"><b>' + esc(x.seudonimo) + '</b> · llegó ' + esc(fecha(x.creado_en)) + (x.publicado_en ? ' · publicado ' + esc(fecha(x.publicado_en)) : '') +
        (esHilo ? ' · ' + num(x.apoyos) + (x.apoyos === 1 ? ' respaldo' : ' respaldos') + ' · ' + num(x.replicas) + (x.replicas === 1 ? ' réplica publicada' : ' réplicas publicadas') : '') + '</p>' +
        (esHilo ? '<h4>' + esc(x.tesis) + '</h4>' : '<p class="ac-ayuda">Responde al hilo «' + esc(x.hilo_tesis) + '»' + (x.hilo_estado !== 'publicado' ? ' (que ya no está publicado: la réplica no se verá aunque la apruebes)' : '') + '</p>') +
        '<p class="ac-ag-texto">' + esc(x.contenido) + '</p>' +
        '<p class="ac-nt-origen">' + (url ? 'Fuente: <a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(url) + '</a>' : 'Sin fuente enlazada') + '</p>' +
        (reps.length ? '<ul class="ac-ag-reportes">' + reps.map(function (r) {
          return '<li><b>' + esc(AG_MOT[r.motivo] || r.motivo) + '</b>' + (r.detalle ? ': ' + esc(r.detalle) : '') + ' <small>(' + esc(fecha(r.creado_en)) + ')</small> ' +
            '<button class="sz-btn ac-chico ac-claro" type="button" data-ag-reporte="' + r.id + '">Atendido, sin mover la publicación</button></li>';
        }).join('') + '</ul>' : '') +
        '<label class="ac-nt-et">Nota interna (opcional; no se publica)<input class="ac-campo" data-ag-nota maxlength="300" value="' + esc(x.nota_admin || '') + '" autocomplete="off"></label>' +
        '<p class="ac-acciones">' + bot.join(' ') + '</p>' +
        '<p class="ac-estado" data-ag-aviso role="status" aria-live="polite"></p></article>';
    }
    function pintaAg() {
      var est = $('acAgEstado').value, tipo = $('acAgTipo').value, q = limpiaBusca($('acAgBusca').value);
      var pend = ags.hilos.concat(ags.replicas).filter(function (x) { return x.estado === 'pendiente'; }).length;
      $('acAgCuenta').textContent = (pend ? pend + ' por revisar' : 'nada por revisar') +
        (ags.reportes.length ? ' · ' + ags.reportes.length + (ags.reportes.length === 1 ? ' reporte' : ' reportes') : '');
      var todo = ags.hilos.map(function (x) { return [x, 'hilo']; }).concat(ags.replicas.map(function (x) { return [x, 'replica']; }));
      var ver = todo.filter(function (p) {
        var x = p[0];
        if (est && x.estado !== est) return false;
        if (tipo === 'reportes') { if (!(+x.reportes > 0)) return false; } else if (tipo && p[1] !== tipo) return false;
        return !q || limpiaBusca([x.seudonimo, x.tesis || '', x.contenido, x.hilo_tesis || ''].join(' ')).indexOf(q) >= 0;
      }).sort(function (a, b) {
        return ((b[0].estado === 'pendiente') - (a[0].estado === 'pendiente')) || (Date.parse(b[0].creado_en) - Date.parse(a[0].creado_en));
      });
      $('acAgLista').innerHTML = ver.map(function (p) { return tarjetaAg(p[0], p[1]); }).join('') ||
        '<p class="ac-ayuda">' + (todo.length ? 'Nada coincide con el filtro.' : 'Todavía no llega ninguna publicación al Ágora.') + '</p>';
    }
    /* Ronda 86: la hoja «Pagos». Dice si están las llaves de Mercado Pago y en qué modo, enseña el resumen (conteos, sin
       correos) y deja probar cada producto en modo Sandbox. El monto nunca sale de aquí: la función solo recibe el producto. */
    function pagosHoja() {
      if (!$('acMpEstado')) return Promise.resolve();
      cargado.pagos = true;
      $('acMpEstado').textContent = 'Leyendo el estado de los pagos…';
      var uno = token().then(function (t) { return auth('/functions/v1/mp-checkout', { accion: 'estado' }, t); }).then(function (j) {
        var m = $('acMpModo');
        m.textContent = !j.llaves ? 'Sin llaves' : j.modo_prueba ? 'Modo pruebas' : 'Producción';
        $('acMpEstado').textContent = !j.llaves
          ? 'Faltan MP_ACCESS_TOKEN o MP_WEBHOOK_SECRET en los secretos de Supabase: todavía no se puede probar.'
          : (j.modo_prueba ? 'Llaves de prueba activas: puedes probar cada producto.' : 'Hay llaves de producción.') +
            (j.publico ? ' Los pagos están abiertos al público.' : ' Los pagos siguen cerrados al público.');
        raiz.querySelectorAll('[data-ac-mp]').forEach(function (b) { b.disabled = !j.llaves || (!j.modo_prueba && !j.publico); });
      }).catch(function (e) {
        cargado.pagos = false;
        raiz.querySelectorAll('[data-ac-mp]').forEach(function (b) { b.disabled = true; });
        $('acMpEstado').textContent = 'No se pudo leer el estado de los pagos' + motivo(e) + '. Si la función mp-checkout todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
      var dos = rpc('pagos_resumen').then(function (j) {
        j = j || {};
        var caja = $('acMpResumen'); caja.textContent = '';
        function renglon(a, b) { var p = document.createElement('p'); p.className = 'ac-ayuda'; var s = document.createElement('b'); s.textContent = a + ': '; p.appendChild(s); p.appendChild(document.createTextNode(b)); caja.appendChild(p); }
        renglon('Cuentas con billetera en la nube', String(j.cuentas || 0));
        renglon('Tokens en esas billeteras', String(j.tokens || 0));
        var pl = j.planes || {}; renglon('Por plan', Object.keys(pl).map(function (k) { return k + ' ' + pl[k]; }).join(' · ') || 'ninguna');
        (j.pagos || []).forEach(function (x) { renglon((x.prueba ? 'Prueba' : 'Real') + ' · ' + x.estado, x.n + ' intento' + (x.n === 1 ? '' : 's') + ', ' + (x.tokens || 0) + ' tokens acreditados'); });
        if (!(j.pagos || []).length) renglon('Pagos', 'ningún intento todavía');
      }).catch(function (e) {
        $('acMpAviso').textContent = 'No se pudo leer el resumen' + motivo(e) + '. Si la migración de cuentas y pagos (20261212000001) todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
      return Promise.all([uno, dos]);
    }
    raiz.addEventListener('click', function (ev) {
      var b = ev.target.closest && ev.target.closest('[data-ac-mp]');
      if (ev.target.id === 'acMpRecargar') { $('acMpAviso').textContent = ''; pagosHoja(); return; }
      if (!b) return;
      b.disabled = true; $('acMpAviso').textContent = 'Abriendo la prueba en Mercado Pago…';
      token().then(function (t) { return auth('/functions/v1/mp-checkout', { producto_id: b.dataset.acMp }, t); }).then(function (j) {
        if (j && j.ok && /^https:\/\/([\w-]+\.)*mercadopago\.com(\.mx)?\//.test(j.ir)) { $('acMpAviso').textContent = 'Listo: se abre Mercado Pago en modo pruebas.'; window.open(j.ir, '_blank', 'noopener'); }
        else $('acMpAviso').textContent = (j && j.error) || 'Mercado Pago no devolvió a dónde ir.';
      }).catch(function (e) { $('acMpAviso').textContent = (e && e.error) || ('No se pudo abrir la prueba' + motivo(e) + '.'); })
        .then(function () { b.disabled = false; });
    });
    /* Ronda 104: la hoja privada «Tesorería». Los movimientos se leen y se escriben directo en tesoreria_movimientos, que
       solo responde a es_admin() con dos factores; aquí no se guarda nada en el navegador. Las cuentas (CSV, sumas) son de
       tesoreria.js, y las columnas y sus valores llegan del catálogo que escribe acceso.py en el formulario. */
    var TS = window.AvTesoreria, tsForm = $('acTsForm'), tsMovs = [], tsEdita = null, tsLote = null, TC = null, TR = {};
    try { TC = JSON.parse(tsForm.dataset.ts); TR = JSON.parse(tsForm.dataset.tsRotulos); } catch (e) { TC = null; }
    var MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
    function pesos(n) { return (+n || 0).toLocaleString('es-MX', { style: 'currency', currency: 'MXN' }); }
    function tsTabla(metodo, consulta, cuerpo, prefer) {
      return token().then(function (t) {
        var h = { 'Content-Type': 'application/json', 'apikey': C.anon, 'Authorization': 'Bearer ' + t };
        if (prefer) h.Prefer = prefer;
        return fetch(C.supabase + '/rest/v1/tesoreria_movimientos' + (consulta || ''), { method: metodo, headers: h, body: cuerpo ? JSON.stringify(cuerpo) : undefined })
          .then(function (r) { return r.text().then(function (x) { var j = x ? JSON.parse(x) : null; if (!r.ok) throw j; return j; }); });
      });
    }
    function tsTodo(desde, junto) {
      junto = junto || []; desde = desde || 0;
      return tsTabla('GET', '?select=*&order=fecha.desc,creado_en.desc&limit=1000&offset=' + desde).then(function (f) {
        junto = junto.concat(f || []);
        return (f || []).length === 1000 && junto.length < 20000 ? tsTodo(desde + 1000, junto) : junto;
      });
    }
    function tsAnio() { return +$('acTsAnio').value || new Date().getFullYear(); }
    function tsAnios() {
      var hoy = new Date().getFullYear(), set = {}, sel = $('acTsAnio'), antes = +sel.value || hoy;
      set[hoy] = 1; set[hoy + 1] = 1;
      tsMovs.forEach(function (m) { set[+String(m.fecha).slice(0, 4)] = 1; });
      sel.textContent = '';
      Object.keys(set).map(Number).sort().forEach(function (a) { var o = document.createElement('option'); o.value = a; o.textContent = a; if (a === antes) o.selected = true; sel.appendChild(o); });
    }
    function tsDelAnio() { var a = tsAnio(); return tsMovs.filter(function (m) { return +String(m.fecha).slice(0, 4) === a; }); }
    function tsRenglones(caja, filas) {
      caja.textContent = '';
      filas.forEach(function (f) {
        var p = document.createElement('p'); p.className = 'ac-ts-ren' + (f[2] ? ' ' + f[2] : '');
        var a = document.createElement('span'); a.textContent = f[0]; var b = document.createElement('b'); b.textContent = f[1];
        p.appendChild(a); p.appendChild(b); caja.appendChild(p);
      });
    }
    function tsPinta() {
      if (!TS || !TC) return;
      var a = tsAnio(), R = TS.resumen(tsMovs, a), k = $('acTsKpis'), ojo = R.ojo.estimados + R.ojo.pendientes;
      $('acTsCuenta').textContent = R.n + (R.n === 1 ? ' movimiento en ' : ' movimientos en ') + a;
      k.innerHTML = [['Ingresos', pesos(R.ingresos), 'total cobrado, con IVA'], ['Gastos', pesos(R.gastos), 'total pagado, con IVA'],
        ['Flujo neto', pesos(R.neto), 'ingresos menos gastos'],
        ['Por confirmar', String(ojo), R.ojo.estimados + ' estimados · ' + R.ojo.pendientes + ' sin comprobante']].map(function (x) {
        return '<div class="ac-kpi"><span>' + esc(x[0]) + '</span><b>' + esc(x[1]) + '</b><small>' + esc(x[2]) + '</small></div>';
      }).join('');
      tsRenglones($('acTsDed'), [['Con CFDI nacional', pesos(R.ded.cfdi)], ['Con invoice del extranjero', pesos(R.ded.extranjero)],
        ['Marcado deducible, sin CFDI ni invoice', pesos(R.ded.sin_respaldo), R.ded.sin_respaldo ? 'ac-ts-ojo' : ''],
        ['Por revisar con tu contador', pesos(R.ded.revisar)], ['Marcado no deducible', pesos(R.ded.no)]]);
      tsRenglones($('acTsIva'), [['IVA trasladado (ingresos)', pesos(R.iva.trasladado)], ['IVA acreditable (gastos marcados «Sí»)', pesos(R.iva.acreditable)],
        ['Diferencia: trasladado menos acreditable', pesos(R.iva.balance), 'ac-ts-fuerte'], ['IVA de gastos no acreditable', pesos(R.iva.no_acreditable)],
        ['Recibos sin RFC', String(R.ojo.sin_rfc)], ['Movimientos donde el total no es subtotal más IVA', String(R.ojo.descuadre), R.ojo.descuadre ? 'ac-ts-ojo' : '']]);
      $('acTsMes').tBodies[0].innerHTML = R.meses.map(function (m, i) {
        return '<tr' + (m.n ? '' : ' class="ac-ts-vacio"') + '><td><b>' + MESES[i] + '</b></td><td>' + pesos(m.ingresos) + '</td><td>' + pesos(m.gastos) + '</td><td>' + pesos(m.neto) + '</td><td>' + m.n + '</td></tr>';
      }).join('') + '<tr class="ac-ts-total"><td><b>Año ' + a + '</b></td><td>' + pesos(R.ingresos) + '</td><td>' + pesos(R.gastos) + '</td><td>' + pesos(R.neto) + '</td><td>' + R.n + '</td></tr>';
      tsLista();
      [['acTsCategorias', 'categoria'], ['acTsMedios', 'medio_pago']].forEach(function (d) {
        var vistos = {}, caja = $(d[0]); caja.textContent = '';
        tsMovs.forEach(function (m) { var v = m[d[1]]; if (v && !vistos[v]) { vistos[v] = 1; var o = document.createElement('option'); o.value = v; caja.appendChild(o); } });
      });
    }
    function tsLista() {
      var f = $('acTsFiltro').value, q = limpiaBusca($('acTsBusca').value);
      var ver = tsDelAnio().filter(function (m) {
        if (f === 'ojo') { if (m.estatus !== 'ESTIMADO' && m.comprobante !== 'PENDIENTE') return false; } else if (f && m.tipo !== f) return false;
        return !q || limpiaBusca([m.proveedor_cliente, m.concepto, m.categoria, m.folio_o_archivo, m.notas].join(' ')).indexOf(q) >= 0;
      });
      $('acTsMov').tBodies[0].innerHTML = ver.map(function (m) {
        return '<tr data-ts-id="' + esc(m.id) + '"><td>' + esc(m.fecha) + '</td><td><span class="ac-chip ' + (m.tipo === 'ingreso' ? 'ac-nt-ok' : 'ac-sin_usar') + '">' + esc(TR[m.tipo] || m.tipo) + '</span></td>' +
          '<td><b>' + esc(m.proveedor_cliente || 'Sin proveedor o cliente') + '</b><br>' + esc(m.concepto) + (m.categoria ? ' <small>· ' + esc(m.categoria) + '</small>' : '') +
          (m.moneda !== 'MXN' ? '<br><small>' + esc((+m.monto_original).toFixed(2) + ' ' + m.moneda + ' × ' + m.tipo_cambio) + '</small>' : '') + '</td>' +
          '<td>' + pesos(m.total_mxn) + (+m.iva_mxn ? '<br><small>IVA ' + pesos(m.iva_mxn) + '</small>' : '') + '</td>' +
          '<td>' + esc(TR[m.comprobante] || m.comprobante) + (m.folio_o_archivo ? '<br><small>' + esc(m.folio_o_archivo) + '</small>' : '') + '</td>' +
          '<td><span class="ac-chip ' + (m.estatus === 'CONFIRMADO' ? 'ac-nt-ok' : 'ac-nt-mal') + '">' + esc(TR[m.estatus] || m.estatus) + '</span></td>' +
          '<td><button class="sz-btn ac-chico ac-claro" type="button" data-ts-editar>Editar</button> <button class="sz-btn ac-chico ac-claro" type="button" data-ts-borrar>Borrar</button></td></tr>';
      }).join('') || '<tr><td colspan="7">' + (tsDelAnio().length ? 'Nada coincide con el filtro.' : 'Todavía no hay movimientos de este año.') + '</td></tr>';
    }
    function tsCobros() {
      var av = $('acTsCobrosAviso'); av.textContent = 'Leyendo los cobros…';
      return rpc('tesoreria_cobros', { p_anio: tsAnio() }).then(function (f) {
        f = f || []; av.textContent = '';
        $('acTsCobros').tBodies[0].innerHTML = f.map(function (x) {
          return '<tr><td>' + esc(x.fecha) + '</td><td>' + esc(x.producto_id) + '</td><td>' + (x.tipo_flujo === 'preapproval' ? 'Plan mensual' : 'Pago único') + '</td><td>' + pesos(x.monto_mxn) + '</td><td>' + (x.modo_prueba ? 'Prueba (no es ingreso)' : 'Real') + '</td></tr>';
        }).join('') || '<tr><td colspan="5">Ningún cobro aprobado en este año.</td></tr>';
      }).catch(function (e) { av.textContent = 'No se pudieron leer los cobros' + motivo(e) + '.'; });
    }
    function tesoreriaHoja() {
      if (!tsForm) return Promise.resolve();
      if (!TS || !TC) { $('acTsAviso').textContent = 'No cargó el guion de la Tesorería: recarga la página.'; return Promise.resolve(); }
      cargado.tesoreria = true;
      $('acTsAviso').textContent = 'Leyendo los movimientos…';
      if (!tsForm.elements.fecha.value) tsForm.elements.fecha.value = fechaCampo(new Date().toISOString());
      return tsTodo().then(function (f) {
        tsMovs = f; $('acTsAviso').textContent = ''; tsAnios(); tsPinta(); return tsCobros();
      }).catch(function (e) {
        cargado.tesoreria = false; tsAnios();
        $('acTsAviso').textContent = 'No se pudieron leer los movimientos' + motivo(e) + '. Si la migración de la Tesorería (20261219000001) todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
    }
    function tsDelForm() {
      var o = {}, el = tsForm.elements;
      TC.cols.forEach(function (c) { if (el[c]) o[c] = el[c].value; });
      o.subtotal_mxn = ''; o.total_mxn = '';
      return TS.limpia(o, TC);
    }
    function tsCalculo() {
      if (!TS || !TC) return;
      var el = tsForm.elements, usd = el.moneda.value !== 'MXN';
      tsForm.querySelector('.ac-ts-cambio').hidden = !usd;
      var monto = TS.numero(el.monto_original.value), tc = usd ? TS.numero(el.tipo_cambio.value) : 1, pct = TS.numero(el.iva_pct.value);
      if (monto === null || tc === null) { $('acTsCalculo').textContent = 'Escribe los importes con números.'; return; }
      if (el.iva_pct.value.trim() && pct !== null && pct >= 0) el.iva_mxn.value = TS.r2(TS.calcula(el.moneda.value, monto, tc, 0).subtotal_mxn * pct / 100).toFixed(2);
      var c = TS.calcula(el.moneda.value, monto, tc, TS.numero(el.iva_mxn.value) || 0);
      $('acTsCalculo').textContent = 'Subtotal en pesos: ' + pesos(c.subtotal_mxn) + ' · IVA: ' + pesos(TS.numero(el.iva_mxn.value) || 0) + ' · Total en pesos: ' + pesos(c.total_mxn) +
        (usd ? ' · ' + (monto || 0).toFixed(2) + ' ' + el.moneda.value + ' × ' + (tc || 0) : '');
    }
    function tsLimpiaForm() {
      var f = tsForm.elements.fecha.value; tsForm.reset(); tsForm.elements.fecha.value = f; tsEdita = null;
      $('acTsFormTit').textContent = 'Alta rápida'; $('acTsGuardar').textContent = 'Guardar movimiento'; $('acTsCancelar').hidden = true; tsCalculo();
    }
    if (tsForm) {
      tsForm.addEventListener('input', tsCalculo); tsForm.addEventListener('change', tsCalculo);
      $('acTsCancelar').addEventListener('click', function () { tsLimpiaForm(); $('acTsFormEstado').textContent = ''; });
      tsForm.addEventListener('submit', function (ev) {
        ev.preventDefault();
        var est = $('acTsFormEstado'), r = tsDelForm(), b = $('acTsGuardar');
        if (r.error) { est.textContent = 'No se guardó: ' + r.error + '.'; return; }
        if (!(r.mov.monto_original > 0)) { est.textContent = 'No se guardó: falta el monto.'; return; }
        delete r.mov.id; b.disabled = true; est.textContent = 'Guardando…';
        (tsEdita ? tsTabla('PATCH', '?id=eq.' + encodeURIComponent(tsEdita), r.mov, 'return=representation') : tsTabla('POST', '', r.mov, 'return=representation')).then(function (f) {
          var m = f && f[0]; if (!m) throw { message: 'la base no devolvió el movimiento' };
          tsMovs = tsMovs.filter(function (x) { return x.id !== m.id; }); tsMovs.unshift(m);
          tsMovs.sort(function (x, y) { return x.fecha < y.fecha ? 1 : x.fecha > y.fecha ? -1 : 0; });
          var era = tsEdita; tsLimpiaForm(); cargado.bitacora = false;
          if ($('acTsAnio').value !== String(m.fecha).slice(0, 4)) { tsAnios(); $('acTsAnio').value = String(m.fecha).slice(0, 4); }
          tsPinta(); est.textContent = era ? 'Movimiento actualizado.' : 'Movimiento guardado.';
        }).catch(function (e) { est.textContent = 'No se guardó' + motivo(e) + '.'; }).then(function () { b.disabled = false; });
      });
      $('acTsAnio').addEventListener('change', function () { tsPinta(); tsCobros(); });
      $('acTsFiltro').addEventListener('change', tsLista); $('acTsBusca').addEventListener('input', tsLista);
      $('acTsRecargar').addEventListener('click', function () { tesoreriaHoja(); });
      $('acTsMov').addEventListener('click', function (ev) {
        var b = ev.target.closest('button'), tr = ev.target.closest('tr[data-ts-id]'); if (!b || !tr) return;
        var id = tr.dataset.tsId, m = tsMovs.filter(function (x) { return x.id === id; })[0]; if (!m) return;
        if (b.hasAttribute('data-ts-editar')) {
          var el = tsForm.elements; TC.cols.forEach(function (c) { if (el[c]) el[c].value = m[c] == null ? '' : m[c]; });
          el.iva_pct.value = ''; tsEdita = id;
          $('acTsFormTit').textContent = 'Editar movimiento'; $('acTsGuardar').textContent = 'Guardar los cambios'; $('acTsCancelar').hidden = false;
          $('acTsFormEstado').textContent = 'Al guardar, el subtotal y el total se vuelven a calcular con el monto, el tipo de cambio y el IVA.';
          tsCalculo(); tsForm.scrollIntoView({ block: 'start' }); el.monto_original.focus();
        } else if (b.hasAttribute('data-ts-borrar')) {
          if (!b.dataset.seguro) { b.dataset.seguro = '1'; b.textContent = 'Confirma: borrar'; setTimeout(function () { if (b.isConnected) { delete b.dataset.seguro; b.textContent = 'Borrar'; } }, 5000); return; }
          b.disabled = true;
          tsTabla('DELETE', '?id=eq.' + encodeURIComponent(id)).then(function () {
            tsMovs = tsMovs.filter(function (x) { return x.id !== id; }); if (tsEdita === id) tsLimpiaForm();
            cargado.bitacora = false; tsPinta(); $('acTsAviso').textContent = 'Movimiento borrado.';
          }).catch(function (e) { b.disabled = false; $('acTsAviso').textContent = 'No se borró' + motivo(e) + '.'; });
        }
      });
      $('acTsExportar').addEventListener('click', function () {
        var f = tsDelAnio().slice().sort(function (x, y) { return x.fecha < y.fecha ? -1 : x.fecha > y.fecha ? 1 : 0; });
        if (!f.length) { $('acTsAviso').textContent = 'No hay movimientos de ' + tsAnio() + ' que exportar.'; return; }
        var a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob(['\ufeff' + TS.escribe(f, TC)], { type: 'text/csv;charset=utf-8' }));
        a.download = 'movimientos_' + tsAnio() + '.csv'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
        $('acTsAviso').textContent = 'Se descargó movimientos_' + tsAnio() + '.csv con ' + f.length + (f.length === 1 ? ' movimiento.' : ' movimientos.') + ' Es un archivo con tus cifras: guárdalo fuera del repositorio.';
      });
      $('acTsImportar').addEventListener('click', function () { $('acTsArchivo').value = ''; $('acTsArchivo').click(); });
      $('acTsArchivo').addEventListener('change', function () {
        var arch = this.files && this.files[0]; if (!arch) return;
        var lector = new FileReader();
        lector.onload = function () {
          var txt;
          // Excel en Windows a veces guarda el CSV en su página de códigos: si no es UTF-8 válido, se lee así.
          try { txt = new TextDecoder('utf-8', { fatal: true }).decode(lector.result); } catch (e) { txt = new TextDecoder('windows-1252').decode(lector.result); }
          var L = TS.lee(txt, TC), ids = {}, claves = {}, nuevos = [], cambian = [], repetidos = 0;
          tsMovs.forEach(function (m) { ids[m.id] = 1; claves[TS.clave(m)] = 1; });
          L.movs.forEach(function (m) {
            if (m.id && ids[m.id]) cambian.push(m);
            else if (!m.id && claves[TS.clave(m)]) repetidos++;
            else { nuevos.push(m); claves[TS.clave(m)] = 1; }
          });
          tsLote = { nuevos: nuevos, cambian: cambian };
          var caja = $('acTsPrevia'); caja.hidden = false;
          caja.innerHTML = '<p><b>' + esc(arch.name) + '</b>: ' + nuevos.length + ' por dar de alta · ' + cambian.length + ' que actualizan uno que ya existe (mismo id) · ' +
            repetidos + ' repetidos que no se importan · ' + L.errores.length + ' con error.</p>' +
            (L.sobran.length ? '<p class="ac-ayuda">Columnas que no se usan: ' + esc(L.sobran.join(', ')) + '.</p>' : '') +
            (L.errores.length ? '<ul class="ac-ts-errores">' + L.errores.slice(0, 30).map(function (x) { return '<li>Línea ' + x.linea + ': ' + esc(x.motivo) + '</li>'; }).join('') +
              (L.errores.length > 30 ? '<li>… y ' + (L.errores.length - 30) + ' más.</li>' : '') + '</ul>' : '') +
            '<p class="ac-acciones">' + (nuevos.length + cambian.length ? '<button class="sz-btn sz-btn-of" type="button" data-ts-lote="si">Importar ' + (nuevos.length + cambian.length) + (nuevos.length + cambian.length === 1 ? ' movimiento' : ' movimientos') + '</button> ' : '') +
            '<button class="sz-btn ac-chico ac-claro" type="button" data-ts-lote="no">Cancelar</button></p>';
        };
        lector.readAsArrayBuffer(arch);
      });
      $('acTsPrevia').addEventListener('click', function (ev) {
        var b = ev.target.closest('[data-ts-lote]'); if (!b) return;
        var caja = $('acTsPrevia'), lote = tsLote; tsLote = null;
        if (b.dataset.tsLote !== 'si' || !lote) { caja.hidden = true; caja.textContent = ''; return; }
        b.disabled = true; $('acTsAviso').textContent = 'Importando…';
        // Los que traen su id (un archivo exportado de aquí) lo conservan: así volver a importarlo no duplica.
        var tandas = [], i, conId = lote.nuevos.filter(function (m) { return m.id; });
        var sinId = lote.nuevos.filter(function (m) { return !m.id; }), con = conId.concat(lote.cambian);
        for (i = 0; i < sinId.length; i += 200) tandas.push(['', sinId.slice(i, i + 200), 'return=minimal']);
        for (i = 0; i < con.length; i += 200) tandas.push(['?on_conflict=id', con.slice(i, i + 200), 'resolution=merge-duplicates,return=minimal']);
        tandas.reduce(function (p, t) { return p.then(function () { return tsTabla('POST', t[0], t[1], t[2]); }); }, Promise.resolve()).then(function () {
          caja.hidden = true; caja.textContent = ''; cargado.bitacora = false;
          return tesoreriaHoja().then(function () { $('acTsAviso').textContent = 'Importación terminada: ' + (sinId.length + con.length) + ' movimientos.'; });
        }).catch(function (e) {
          $('acTsAviso').textContent = 'La importación se detuvo' + motivo(e) + '. Lo que ya había entrado se queda: pulsa «Actualizar» y vuelve a importar el archivo (lo repetido no se duplica).';
          caja.hidden = true; caja.textContent = ''; tesoreriaHoja();
        });
      });
    }
    function agoraHoja() {
      cargado.agora = true;
      $('acAgAviso').textContent = 'Leyendo la cola del Ágora…';
      return rpc('agora_cola').then(function (j) {
        j = j || {};
        ags = { hilos: j.hilos || [], replicas: j.replicas || [], reportes: j.reportes || [] };
        $('acAgAviso').textContent = ''; pintaAg();
      }).catch(function (e) {
        cargado.agora = false;
        $('acAgAviso').textContent = 'No se pudo leer la cola del Ágora' + motivo(e) + '. Si la migración del Ágora (20261204000001) todavía no llega a Supabase, se sube sola con el flujo «Sube la base de datos».';
      });
    }
    ['acAgEstado', 'acAgTipo'].forEach(function (i) { $(i).addEventListener('change', pintaAg); });
    $('acAgBusca').addEventListener('input', pintaAg);
    $('acAgRecargar').addEventListener('click', agoraHoja);
    $('acAgLista').addEventListener('click', function (e) {
      var b = e.target.closest('button[data-ag-estado], button[data-ag-fija], button[data-ag-reporte]'); if (!b) return;
      var art = b.closest('[data-ag]'), id = +art.dataset.ag, tipo = art.dataset.agTipo, a = art.querySelector('[data-ag-aviso]');
      var nota = art.querySelector('[data-ag-nota]').value.trim();
      art.querySelectorAll('button').forEach(function (x) { x.disabled = true; });
      a.textContent = 'Guardando…';
      var que = b.dataset.agReporte ? rpc('agora_reporte_atiende', { p_id: +b.dataset.agReporte })
        : b.dataset.agFija ? rpc('agora_fija', { p_id: id, p_fijado: b.dataset.agFija === '1' })
        : rpc('agora_modera', { p_tipo: tipo, p_id: id, p_estado: b.dataset.agEstado, p_nota: nota || null });
      var dicho = b.dataset.agReporte ? 'Reporte atendido: la publicación no se movió.'
        : b.dataset.agFija ? (b.dataset.agFija === '1' ? 'Fijado arriba del muro.' : 'Se quitó el fijado.')
        : b.dataset.agEstado === 'publicado' ? 'Aprobado: ya sale en el muro del Ágora.' : 'Listo: quedó como «' + (AG_ET[b.dataset.agEstado] || b.dataset.agEstado) + '» y no sale en el muro.';
      que.then(function () { cargado.bitacora = false; return agoraHoja(); }).then(function () { $('acAgAviso').textContent = dicho; })
        .catch(function (e2) { art.querySelectorAll('button').forEach(function (x) { x.disabled = false; }); a.textContent = 'No se pudo' + motivo(e2) + '.'; });
    });
    $('acBitQue').addEventListener('change', pintaBit);
    $('acBitBusca').addEventListener('input', pintaBit);
    $('acBitCsv').addEventListener('click', function () {
      bajaCsv('bitacora-auditavision.csv', [['cuando', 'quien', 'accion', 'sobre', 'detalle']].concat(bit.map(function (x) {
        return [x.en, x.quien, x.accion, objeto(x.objeto), JSON.stringify(x.detalle || {})];
      })));
    });
    /* El doble factor (19-11-2026, LFPDPPP art. 18). La sesión del correo o del
       código maestro es de un paso (aal1); la base solo reconoce a la
       administración con la de dos (aal2: es_admin() de la migración
       20261119000001_doble_factor.sql). Aquí se da de alta la aplicación de
       autenticación la primera vez, o se pide su código de seis números. */
    function nivel(t) {
      try {
        var p = t.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
        return JSON.parse(atob(p + '==='.slice((p.length + 3) % 4))).aal || 'aal1';
      } catch (e) { return 'aal1'; }
    }
    function segundoPaso(t) {
      return auth('/auth/v1/user', null, t, 'GET').then(function (u) {
        s.correo = u.email; pon(s);
        var fs = (u.factors || []).filter(function (f) { return f.factor_type === 'totp'; });
        var listo = fs.filter(function (f) { return f.status === 'verified'; })[0];
        // Un alta que se quedó a medias se borra para empezar limpio.
        var sueltos = listo ? [] : fs.filter(function (f) { return f.status !== 'verified'; });
        return Promise.all(sueltos.map(function (f) { return auth('/auth/v1/factors/' + f.id, null, t, 'DELETE').catch(function () {}); }))
          .then(function () {
            if (listo) return listo;
            return auth('/auth/v1/factors', { factor_type: 'totp', friendly_name: 'Panel Auditavisión ' + Date.now() }, t)
              .catch(function () { throw { message: 'factor' }; });
          });
      }).then(function (f) {
        var caja = $('acFactor'), est = $('acFactorEstado'), cod = $('acFactorCodigo');
        entrar.hidden = true; caja.hidden = false;
        $('acFactorAlta').hidden = !f.totp;
        if (f.totp) {
          // Supabase manda el QR como SVG sin codificar («data:image/svg+xml;utf-8,<svg…>»):
          // un «#» o un salto de línea lo rompen y la imagen sale vacía. Se vuelve a codificar.
          var qr = String(f.totp.qr_code || ''), coma = qr.indexOf(','), img = $('acFactorQr');
          if (/^data:image\/svg\+xml/.test(qr) && !/;base64,/.test(qr.slice(0, coma + 1))) {
            var svg = qr.slice(coma + 1);
            try { if (/%3C/i.test(svg.slice(0, 12))) svg = decodeURIComponent(svg); } catch (e) { /* ya venía en claro */ }
            qr = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
          } else if (/^\s*<svg|^\s*<\?xml/.test(qr)) {
            qr = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(qr);
          }
          img.onerror = function () { est.textContent = 'Tu navegador no pudo dibujar el código QR: usa la clave de abajo o el botón «Ábrelo en tu aplicación».'; };
          img.src = qr;
          $('acFactorSecreto').textContent = f.totp.secret;
          var abrir = $('acFactorUri');
          if (abrir && f.totp.uri) { abrir.href = f.totp.uri; abrir.hidden = false; }
        }
        cod.focus();
        return new Promise(function (ok) {
          caja.onsubmit = function (e) {
            e.preventDefault();
            var n = cod.value.replace(/\D/g, '');
            if (n.length !== 6) { est.textContent = 'Escribe los seis números que te da tu aplicación.'; return; }
            est.textContent = 'Revisando…';
            auth('/auth/v1/factors/' + f.id + '/challenge', {}, t).then(function (ch) {
              return auth('/auth/v1/factors/' + f.id + '/verify', { challenge_id: ch.id, code: n }, t);
            }).then(function (j) {
              pon({ token: j.access_token, refresh: j.refresh_token, vence: Date.now() + j.expires_in * 1000, correo: s.correo });
              caja.hidden = true; est.textContent = ''; cod.value = '';
              ok(j.access_token);
            }).catch(function (e) {
              // Ronda 28 (26-11-2026): el motivo a la vista. El autor quedó fuera con «no coincide» cuando el factor
              // confirmado en Supabase ya no era el de su aplicación.
              var m = String((e && (e.error_code || e.code || e.msg || e.message)) || '');
              est.textContent = /rate|too_many|limit/i.test(m) ? 'Demasiados intentos seguidos: espera un minuto y escribe el código que se vea entonces.'
                : /expired|session|jwt|not_found|401|403/i.test(m) ? 'Tu sesión venció mientras escribías: recarga la página y vuelve a entrar.'
                : f.totp ? 'El código no coincide. Revisa que escaneaste el QR de esta pantalla (borra la entrada anterior de tu aplicación) y que la hora de tu celular sea la automática.'
                : 'El código no coincide o ya cambió. Si cambiaste de celular o de aplicación, el factor se borra en Supabase (Authentication, Users, «Remove MFA factors») y aquí lo das de alta otra vez.';
              cod.select();
            });
          };
        });
      });
    }
    function abre() {
      token().then(function (t) { return nivel(t) === 'aal2' ? t : segundoPaso(t); })
        .then(function (t) { return auth('/auth/v1/user', null, t, 'GET'); }).then(function (u) {
        s.correo = u.email; pon(s);
        // Sesión de dos factores confirmada: este navegador abre las pestañas 12 h (Ronda 17).
        if (A.marcaAdmin) A.marcaAdmin(true);
        if (A.pestana) A.pestana();
        $('acQuien').textContent = u.email;
        // Ronda 28: si falla una lectura (códigos, pase o código maestro) se dice cuál y el panel abre; solo «no eres
        // de la administración» sigue cerrando la puerta. Antes cualquier falla decía «Tu sesión venció» y borraba la sesión.
        var fallas = [];
        function lee(nombre, p) {
          return p.catch(function (e) { if (e && /administraci/.test(e.message || '')) throw e; fallas.push(nombre); });
        }
        return Promise.all([lee('los códigos y las solicitudes', carga()), lee('tu código de la semana', semana()), lee('tu código maestro', maestroInfo())])
          .then(function () {
            var av = $('acAviso'); if (!av) return;
            av.hidden = !fallas.length;
            av.textContent = fallas.length ? 'No se pudo leer ' + fallas.join(', ') + '. Tu sesión sigue abierta: recarga la página para reintentar.' : '';
          });
      }).then(function () {
        entrar.hidden = true; admin.hidden = false;
        hoja(hojaInicial());
        if (/[?&]maestro=1/.test(location.search)) {
          history.replaceState(null, '', location.pathname);
          $('acQuien').textContent += ' · con tu código maestro';
        }
        // Entraste a tu panel con tus dos factores: las pestañas ya abren por 12 h
        // (Ronda 17). El pase de la semana ya no se canjea solo al entrar (Ronda 18):
        // cada canje cuenta en el límite de intentos de la entrada (10 cada 10 min,
        // 40 al día por conexión) y, gastado, bloqueaba también el código maestro.
        var est = $('acPaseEstado'), re = $('acPaseReintentar');
        var p = A.leer();
        if (p && p.admin && A.vigente(p)) {
          est.className = 'ac-estado ac-pase ac-pase-ok';
          est.textContent = esIlimitado(p.hasta) ? 'Pase de administración activo en este navegador.' : 'Pase de administración activo en este navegador hasta el ' + fecha(p.hasta) + '.';
        } else {
          est.className = 'ac-estado ac-pase ac-pase-ok';
          est.textContent = 'Las pestañas ya abren en este navegador por 12 horas. Si quieres que sigan abriendo la semana entera, activa el pase de la semana.';
          re.textContent = 'Activar el pase de la semana'; re.hidden = false;
        }
        if (seguir) { est.textContent += ' Te regresamos a donde ibas…'; location.replace(seguir); }
      })
        .catch(function (e) {
          var no = e && /administraci/.test(e.message || ''), fa = e && e.message === 'factor';
          entrar.hidden = false; $('acFactor').hidden = true;
          $('acEntrarEstado').textContent = fa ? 'No se pudo dar de alta el segundo factor: revisa que la autenticación de dos pasos (TOTP) esté encendida en Supabase.'
            : no ? 'Esta cuenta no está dada de alta en la administración.' : 'Tu sesión venció: vuelve a pedir el enlace.';
          if (!no) pon(null);
          else if (A.marcaAdmin) A.marcaAdmin(false);
        });
    }
    if (s) abre();

    var g = $('acGenerar');
    g.duracion.addEventListener('change', function () { g.querySelector('.ac-otra').hidden = g.duracion.value !== 'otra'; });
    if (g.tokens) {
      g.tokens.innerHTML = opcionesTokens(null);
      g.tokens.addEventListener('change', function () { g.querySelector('.ac-otros').hidden = g.tokens.value !== 'otra'; });
    }
    // En el editor de un código, «Otra cantidad» muestra su campo.
    document.addEventListener('change', function (ev) {
      var t = ev.target;
      if (t && t.name === 'tokens' && t.form && t.form.dataset.editar) t.form.querySelector('.ac-otros').hidden = t.value !== 'otra';
      if (t && t.dataset && t.dataset.solTk) $('acSol').querySelector('[data-sol-tkn="' + t.dataset.solTk + '"]').hidden = t.value !== 'otra';
    });
    g.addEventListener('submit', function (e) {
      e.preventDefault();
      var est = $('acGenerarEstado');
      var dur = g.duracion.value === 'otra' ? (Math.max(1, Math.min(1825, +g.dias.value || 0)) + ' days') : g.duracion.value;
      var antes = g.antes.value ? new Date(g.antes.value + 'T23:59:59').toISOString() : null;
      var propio = g.propio.value.trim();
      // Ronda 27A: los tokens solo viajan si se eligieron (así el panel sigue sirviendo antes de subir la migración).
      var tk = tokensDe(g), extra = function (o) { if (tk.ilim) o.p_ilimitado = true; else if (tk.n) o.p_tokens = tk.n; return o; };
      var tkTxt = tk.ilim ? ' con tokens ilimitados' : tk.n ? ' con ' + tk.n + ' tokens' : '';
      est.textContent = 'Generando…';
      // Con código propio se crea solo ese (crear_codigo); sin él, salen al azar.
      var pide = propio
        ? rpc('crear_codigo', extra({ p_codigo: propio, p_duracion: dur, p_usos: +g.usos.value || 1, p_antes: antes, p_nota: g.nota.value || null }))
            .then(function (k) { g.propio.value = ''; return 'Listo: el código ' + bonito(k.codigo) + ' de ' + duracion(dur) + tkTxt + ' está arriba de la lista.'; })
        : rpc('generar_codigos', extra({ p_cantidad: +g.cantidad.value, p_duracion: dur, p_usos: +g.usos.value || 1, p_antes: antes, p_nota: g.nota.value || null }))
            .then(function (nuevos) { return 'Listo: ' + nuevos.length + ' códigos nuevos de ' + duracion(dur) + tkTxt + '. Están arriba de la lista.'; });
      pide.then(function (msj) {
          est.textContent = msj;
          return carga();
        }).catch(function (e2) { est.textContent = 'No se pudieron generar: ' + ((e2 && e2.message) || 'intenta de nuevo') + '.'; });
    });
    $('acRecargar').addEventListener('click', function () { carga(); });
    function falla(e2) { $('acTablaEstado').textContent = 'No se pudo: ' + ((e2 && e2.message) || 'intenta de nuevo') + '.'; }
    function hecho(txt) { return function () { $('acTablaEstado').textContent = txt; cargado.bitacora = false; return carga(); }; }
    raiz.querySelectorAll('[data-vista]').forEach(function (b) {
      b.addEventListener('click', function () { vista = b.dataset.vista; editando = null; pinta(); });
    });
    $('acBusca').addEventListener('input', function () { pinta(); });
    $('acArchInact').addEventListener('click', function () {
      if (!confirm('¿Archivar todos los códigos revocados, terminados y vencidos? No se borran: los ves en «Archivados».')) return;
      rpc('archivar_inactivos').then(function (n) { $('acTablaEstado').textContent = n ? 'Listo: ' + n + ' códigos archivados.' : 'No había códigos por archivar.'; return carga(); }).catch(falla);
    });
    $('acTabla').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.copia) {
        navigator.clipboard && navigator.clipboard.writeText(b.dataset.copia).then(function () { b.classList.add('ac-copiado'); setTimeout(function () { b.classList.remove('ac-copiado'); }, 1200); });
        return;
      }
      if (b.dataset.cancelar) { editando = null; renovando = null; pinta(); return; }
      if (b.dataset.cerraruso) { uso = null; pinta(); return; }
      var id = +b.dataset.id, a = b.dataset.accion; if (!a) return;
      var k = lista.filter(function (x) { return x.id === id; })[0]; if (!k) return;
      var nom = bonito(k.codigo);
      if (a === 'uso') {
        if (uso && uso.id === id) { uso = null; pinta(); return; }
        uso = { id: id, filas: null }; pinta();
        rpc('codigo_uso', { p_id: id }).then(function (f) { if (uso && uso.id === id) { uso.filas = f || []; pinta(); } })
          .catch(function (e2) { uso = null; pinta(); falla(e2); });
      } else if (a === 'renovar') {
        renovando = renovando === id ? null : id; editando = null; pinta();
        var fr = $('acTabla').querySelector('[data-renovar="' + id + '"]'); if (fr) fr.lapso.focus();
      } else if (a === 'editar') {
        editando = editando === id ? null : id; renovando = null; pinta();
        var f = $('acTabla').querySelector('[data-editar="' + id + '"]'); if (f) f.duracion.focus();
      } else if (a === 'revocar') {
        var revoca = b.dataset.revocar === '1';
        if (revoca && !confirm('¿Revocar el ' + nom + '? Quien lo canjeó pierde su tiempo.')) return;
        rpc('revocar_codigo', { p_id: id, p_revocado: revoca }).then(hecho(nom + (revoca ? ' revocado.' : ' devuelto.'))).catch(falla);
      } else if (a === 'archivar') {
        var archiva = b.dataset.archivar === '1';
        rpc('archivar_codigo', { p_id: id, p_archivado: archiva }).then(hecho(nom + (archiva ? ' archivado.' : ' de vuelta en Activos.'))).catch(falla);
      } else if (a === 'eliminar') {
        if (!confirm('¿Eliminar el ' + nom + ' para siempre?' + (k.usos ? ' Ya lo usaron ' + k.usos + ' y perderán su tiempo.' : '') + ' Esto no se puede deshacer.')) return;
        rpc('eliminar_codigo', { p_id: id }).then(hecho(nom + ' eliminado.')).catch(falla);
      }
    });
    $('acTabla').addEventListener('submit', function (e) {
      var fr = e.target.closest('[data-renovar]');
      if (fr) {
        e.preventDefault();
        var rid = +fr.dataset.renovar, rk = lista.filter(function (x) { return x.id === rid; })[0];
        var nomr = rk ? bonito(rk.codigo) : 'El código';
        rpc('renovar_codigo', {
          p_id: rid, p_lapso: fr.lapso.value || null, p_usos_mas: Math.max(0, +fr.mas.value || 0),
          p_antes: fr.antes.value ? new Date(fr.antes.value + 'T23:59:59').toISOString() : null
        }).then(function (n) {
          renovando = null;
          return hecho(nomr + ' renovado' + (fr.lapso.value ? ': ' + n + (n === 1 ? ' persona recibió' : ' personas recibieron') + ' ' + duracion(fr.lapso.value).toLowerCase() + ' más.' : '.'))();
        }).catch(falla);
        return;
      }
      var f = e.target.closest('[data-editar]'); if (!f) return;
      e.preventDefault();
      var id = +f.dataset.editar, k = lista.filter(function (x) { return x.id === id; })[0];
      var args = {
        p_id: id, p_nota: f.nota.value, p_usos_max: +f.usos.value || 1, p_duracion: f.duracion.value,
        p_antes: f.antes.value ? new Date(f.antes.value + 'T23:59:59').toISOString() : null
      };
      if (f.tokens) { var tk = tokensDe(f); args.p_tokens = tk.n || 0; args.p_ilimitado = tk.ilim; }
      rpc('editar_codigo', args).then(function () { editando = null; return hecho((k ? bonito(k.codigo) : 'El código') + ' guardado.')(); }).catch(falla);
    });
    function bajaCsv(nombre, filas) {
      var csv = filas.map(function (f) { return f.map(function (x) { return '"' + String(x == null ? '' : x).replace(/"/g, '""') + '"'; }).join(','); }).join('\r\n');
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' }));
      a.download = nombre; a.click();
    }
    $('acCsv').addEventListener('click', function () {
      bajaCsv('codigos-auditavision.csv', [['codigo', 'duracion', 'tokens', 'usos', 'usos_max', 'estado', 'hasta', 'canjear_antes', 'nota', 'creado', 'archivado']].concat(lista.map(function (k) {
        return [bonito(k.codigo), duracion(k.duracion), k.tokens_ilimitado ? 'ilimitados' : (k.tokens || ''), k.usos, k.usos_max, EST[k.estado], k.hasta || '', k.canjear_antes || '', k.nota || '', k.creado, k.archivado ? 'sí' : 'no'];
      })));
    });
    $('acCsvUso').addEventListener('click', function () {
      rpc('codigo_uso', { p_id: null }).then(function (f) {
        bajaCsv('uso-de-codigos-auditavision.csv', [['codigo', 'persona', 'nombre', 'correo', 'canjeado', 'hasta', 'ultimo_dia', 'dias_que_entro', 'minutos_de_uso', 'paginas_vistas', 'renovado']].concat((f || []).map(function (u) {
          return [bonito(u.codigo), u.persona, u.nombre, u.correo, u.canjeado, u.hasta, u.ultimo, u.dias, u.minutos, u.vistas, u.renovado ? 'sí' : 'no'];
        })));
      }).catch(falla);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { pedir(); canje(); panel(); });
  else { pedir(); canje(); panel(); }
})();
