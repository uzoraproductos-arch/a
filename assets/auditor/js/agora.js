/* Ágora cívica (agora.html y participa.html). Ronda 63 (04-12-2026): el muro es
   compartido y vive en la base (Supabase), con moderación previa.

   - El muro se lee de la función «agora» (accion «muro»): solo trae lo que la
     administración ya aprobó. Si la función no responde, se enseña la última
     copia guardada en este navegador, y se dice.
   - Un hilo o una réplica se envían a la función y entran «pendientes»: no se
     ven en el muro hasta que la administración los aprueba en su panel. Quien
     los envió los ve aquí, marcados «En revisión», porque este navegador
     recuerda lo que mandó.
   - Respaldar y reportar pasan también por la función; nadie escribe directo
     en la base.
   - Primer candado contra datos personales: antes de enviar, se avisa si el
     texto parece traer un correo, un RFC, una CURP o un teléfono. La función
     lo vuelve a limpiar y la tabla lo rechaza (los otros dos candados).

   Llaves de localStorage (todas en _AV_NAVEGADOR del aviso de privacidad):
   - auditavision_agora_perfil: seudónimo, lugar, línea y color;
   - auditavision_agora_enviados: lo que este navegador envió (su id en la
     base, su texto y en qué va), para «Mis publicaciones»;
   - auditavision_agora_respaldos: los hilos que respaldaste;
   - auditavision_agora_sesion: un identificador al azar, para no contar dos
     veces tu respaldo o tu reporte;
   - auditavision_agora_muro: la última copia del muro, por si no hay red;
   - auditavision_foro_debates: los hilos de la versión de prueba, que nunca
     salieron de este navegador. Se ven solo en «Mis publicaciones», como
     borradores locales que puedes enviar a revisión o borrar.

   No hay usuarios, hilos ni tendencias de ejemplo. Temas, posturas, tipos de
   réplica, motivos de reporte y colores llegan en #agDatos (los escribe
   herramientas/apartados.py, agora_red()). */
(function () {
  'use strict';

  var raiz = document.getElementById('agora');
  var datosEl = document.getElementById('agDatos');
  if (!raiz || !datosEl) return;
  var DATOS = JSON.parse(datosEl.textContent);
  var TEMAS = {};
  DATOS.temas.forEach(function (t) { TEMAS[t[0]] = { ico: t[1], nombre: t[2], url: t[3] }; });
  /* Ronda 26D: sin emojis. Íconos de trazo (los mismos de auditor_bento.py) y un punto de color por postura. */
  var TRAZO = {
    oficial: '<path d="M3 21h18"/><path d="M5 21V10M9.5 21V10M14.5 21V10M19 21V10"/><path d="M2 10l10-6 10 6"/>',
    liga: '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
    nota: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    voz: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    doc: '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>',
    repite: '<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>',
    personas: '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9"/><path d="M16 3.1a4 4 0 0 1 0 7.8"/>',
    lugar: '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    lupa: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
    apoyo: '<path d="M7 10v11H3V10z"/><path d="M7 10l4-8a3 3 0 0 1 3 3v4h6a2 2 0 0 1 2 2.3l-1.4 8a2 2 0 0 1-2 1.7H7"/>',
    datos: '<path d="M3 3v18h18"/><path d="M8 17v-5M13 17V8M18 17v-9"/>',
    auditor: '<path d="M12 3 4 6v6c0 5 3.4 8 8 9 4.6-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    borrar: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/>'
  };
  function ic(n, t) {
    return '<svg class="ag-ic" width="' + (t || 16) + '" height="' + (t || 16) + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
      + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + TRAZO[n] + '</svg>';
  }
  /* Ronda 60: las insignias son medallas clásicas en SVG: listón, disco con doble aro y su emblema de trazo. */
  function medalla(n, t) {
    return '<svg class="ag-medalla" width="' + (t || 40) + '" height="' + Math.round((t || 40) * 1.25) + '" viewBox="0 0 40 50" fill="none" stroke="currentColor" stroke-width="1.6" '
      + 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
      + '<path class="ag-medalla-cinta" d="M13 3h14l-3 13h-8z"/><path d="M20 3v13"/>'
      + '<circle class="ag-medalla-disco" cx="20" cy="31" r="15"/><circle cx="20" cy="31" r="11.5" stroke-dasharray="1.5 2.6"/>'
      + '<g transform="translate(12.2 23.2) scale(.65)">' + TRAZO[n] + '</g></svg>';
  }
  function punto(id) { return '<i class="ag-dot ag-dot-' + esc(id || 'matiz') + '" aria-hidden="true"></i>'; }
  var POSTURAS = {};
  DATOS.posturas.forEach(function (p) { POSTURAS[p[0]] = { ico: p[1], nombre: p[2] }; });

  TRAZO.bandera = '<path d="M4 22V4"/><path d="M4 4h13l-2 4 2 4H4"/>';
  TRAZO.reloj = '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>';
  TRAZO.fijo = '<path d="M12 17v5"/><path d="M8 3h8l-1 6 3 4H6l3-4z"/>';
  TRAZO.recarga = '<path d="M21 12a9 9 0 1 1-3-6.7"/><path d="M21 3v6h-6"/>';

  var K_PERFIL = 'auditavision_agora_perfil';
  var K_ENVIADOS = 'auditavision_agora_enviados';
  var K_RESPALDOS = 'auditavision_agora_respaldos';
  var K_SESION = 'auditavision_agora_sesion';
  var K_MURO = 'auditavision_agora_muro';
  var K_LOCALES = 'auditavision_foro_debates';
  var SEMBRADOS = ['deb-tren-maya-subsidios', 'deb-scjn-fideicomisos-art127',
    'deb-deuda-cetes-banxico', 'deb-garcia-luna-cnpp'];
  /* Dominios de las fuentes oficiales que pide la regla editorial. */
  var OFICIALES = /(^|\.)(gob\.mx|asf\.gob\.mx|dof\.gob\.mx|inegi\.org\.mx|banxico\.org\.mx|ine\.mx|scjn\.gob\.mx|diputados\.gob\.mx|senado\.gob\.mx|transparenciapresupuestaria\.gob\.mx|conasami\.gob\.mx)$/i;
  /* La postura viaja a la base con su nombre de allá («aporte» es «dato_doc»). */
  var A_BASE = DATOS.aBase || {};
  var DE_BASE = {};
  Object.keys(A_BASE).forEach(function (k) { DE_BASE[A_BASE[k]] = k; });
  var TIPOS = {};
  (DATOS.tipos || []).forEach(function (t) { TIPOS[t[0]] = t[1]; });
  var RECIBIDO = 'Recibido: pasa a revisión antes de publicarse en el muro.';
  var CFG = (window.AvAcceso && window.AvAcceso.config) || {};
  var FUNCION = CFG.funciones ? CFG.funciones + '/agora' : '';

  var orden = 'recientes';
  var filtroTema = '';
  var busqueda = '';
  var abiertos = {};
  var reportando = {};
  var muro = [];
  /* cargando · viva · copia (la última guardada) · caida (sin red y sin copia) */
  var conexion = 'cargando';
  var copiaTs = 0;
  var leidoTs = 0;

  // ------------------------------------------------------------ almacen
  function leer(k, def) {
    try {
      var v = JSON.parse(localStorage.getItem(k));
      return v === null || v === undefined ? def : v;
    } catch (e) { return def; }
  }
  function guardar(k, v) {
    try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; }
  }
  function lista(k) { var v = leer(k, []); return Array.isArray(v) ? v : []; }
  /* Los hilos de la versión de prueba: nunca salieron de este navegador. */
  function locales() {
    return lista(K_LOCALES).filter(function (d) { return d && d.id && SEMBRADOS.indexOf(d.id) === -1; });
  }
  function enviados() { return lista(K_ENVIADOS).filter(function (e) { return e && e.id && (e.t === 'hilo' || e.t === 'replica'); }); }
  function perfil() {
    var p = leer(K_PERFIL, null);
    return p && typeof p === 'object' ? p : { nick: '', lugar: '', bio: '', color: DATOS.colores[0] };
  }
  function sesion() {
    var s = leer(K_SESION, '');
    if (typeof s === 'string' && /^[a-z0-9]{16,40}$/.test(s)) return s;
    var a = new Uint8Array(12);
    try { crypto.getRandomValues(a); } catch (e) { for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256); }
    s = Array.prototype.map.call(a, function (b) { return ('0' + b.toString(16)).slice(-2); }).join('');
    guardar(K_SESION, s);
    return s;
  }

  // ------------------------------------------------------------ la base
  /* Toda llamada va a la función «agora»; nadie escribe directo en la base. */
  function llama(cuerpo) {
    if (!FUNCION || !window.fetch) return Promise.reject(new Error('sin-red'));
    var ctl = window.AbortController ? new AbortController() : null;
    var reloj = setTimeout(function () { if (ctl) ctl.abort(); }, 12000);
    return fetch(FUNCION, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo), signal: ctl ? ctl.signal : undefined })
      .then(function (r) { return r.json().then(function (j) { return { http: r.status, j: j || {} }; }, function () { return { http: r.status, j: {} }; }); })
      .then(function (x) {
        clearTimeout(reloj);
        if (x.j && x.j.ok) return x.j;
        var e = new Error((x.j && x.j.error) || 'No pudimos atenderte; intenta de nuevo.');
        e.aviso = x.http >= 400 && x.http < 500 || x.http === 503;
        throw e;
      }, function (err) { clearTimeout(reloj); throw err; });
  }
  /* Lo que llega de la base, en la forma que pinta el muro. Todo es texto: se escapa al pintar. */
  function deBase(h) {
    return {
      id: 'h' + h.id, sid: h.id, ts: Date.parse(h.publicado_en) || 0, tema_id: h.tema_id || 'general', postura: DE_BASE[h.postura] || h.postura,
      autor_nick: h.seudonimo, autor_avatar_color: h.color, tesis: h.tesis, contenido: h.contenido, fuente_url: h.fuente_url || null,
      apoyos: h.apoyos || 0, mio: !!h.mio, fijado: !!h.fijado,
      replicas: (h.replicas || []).map(function (r) {
        return { id: 'r' + r.id, sid: r.id, ts: Date.parse(r.publicado_en) || 0, tipo: r.tipo, autor_nick: r.seudonimo, autor_avatar_color: r.color,
          contenido: r.contenido, fuente_url: r.fuente_url || null };
      })
    };
  }
  function cargar() {
    return llama({ accion: 'muro', sesion: sesion() }).then(function (j) {
      var crudos = Array.isArray(j.hilos) ? j.hilos : [];
      muro = crudos.map(deBase);
      conexion = 'viva';
      leidoTs = Date.now();
      guardar(K_MURO, { ts: leidoTs, hilos: crudos });
      /* Lo que la base dice que respaldas manda sobre lo que recordaba el navegador. */
      var resp = lista(K_RESPALDOS).filter(function (id) { return !muro.some(function (d) { return d.sid === id; }); });
      muro.forEach(function (d) { if (d.mio) resp.push(d.sid); });
      guardar(K_RESPALDOS, resp);
      return estados();
    }, function () {
      var c = leer(K_MURO, null);
      if (c && Array.isArray(c.hilos)) { muro = c.hilos.map(deBase); conexion = 'copia'; copiaTs = c.ts || 0; }
      else { muro = []; conexion = 'caida'; }
    }).then(pintar);
  }
  /* En qué va lo que este navegador envió: la base solo dice el estado de cada id. */
  function estados() {
    var env = enviados();
    var pend = env.filter(function (e) { return e.estado === 'pendiente' || e.estado === 'publicado'; });
    if (!pend.length) return null;
    var hs = pend.filter(function (e) { return e.t === 'hilo'; }).map(function (e) { return e.id; }).slice(0, 40);
    var rs = pend.filter(function (e) { return e.t === 'replica'; }).map(function (e) { return e.id; }).slice(0, 40);
    return llama({ accion: 'estados', hilos: hs, replicas: rs }).then(function (j) {
      var cambio = false, salio = 0;
      env.forEach(function (e) {
        var mapa = e.t === 'hilo' ? j.hilos : j.replicas;
        var lote = e.t === 'hilo' ? hs : rs;
        if (lote.indexOf(e.id) === -1) return;
        var nuevo = (mapa && mapa[String(e.id)]) || 'retirado';
        if (nuevo !== e.estado) { if (nuevo === 'publicado') salio++; e.estado = nuevo; cambio = true; }
      });
      if (cambio) guardar(K_ENVIADOS, env);
      if (salio) estado(salio === 1 ? 'Una publicación tuya ya fue aprobada y está en el muro.' : salio + ' publicaciones tuyas ya fueron aprobadas y están en el muro.');
    }, function () {});
  }

  // ------------------------------------------------------------ utilidades
  function esc(s) {
    return String(s === undefined || s === null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function arroba(n) { n = String(n || '').trim().replace(/\s+/g, ''); return n ? (n.charAt(0) === '@' ? n : '@' + n) : ''; }
  function iniciales(n) { return (String(n || '?').replace('@', '').slice(0, 2) || '?').toUpperCase(); }
  function colorOk(c) { return /^#[0-9a-f]{6}$/i.test(c || '') ? c : '#334155'; }
  function avatar(nick, color, clase) {
    return '<span class="ag-avatar' + (clase ? ' ' + clase : '') + '" style="background:' + colorOk(color) + '" aria-hidden="true">' + esc(iniciales(nick)) + '</span>';
  }
  function momento(d) {
    if (d.ts) return d.ts;
    var m = /^(?:deb|rep)-(\d{12,})/.exec(d.id || '');
    return m ? Number(m[1]) : 0;
  }
  function hace(ts) {
    if (!ts) return 'hace tiempo';
    var s = Math.max(0, (Date.now() - ts) / 1000);
    if (s < 60) return 'hace un momento';
    if (s < 3600) return 'hace ' + Math.floor(s / 60) + ' min';
    if (s < 86400) return 'hace ' + Math.floor(s / 3600) + ' h';
    var d = Math.floor(s / 86400);
    if (d < 30) return 'hace ' + d + (d === 1 ? ' día' : ' días');
    return new Date(ts).toLocaleDateString('es-MX', { day: 'numeric', month: 'short', year: 'numeric' });
  }
  function fechaLarga(ts) { return ts ? new Date(ts).toLocaleString('es-MX') : ''; }
  function dominio(url) {
    try { return new URL(url).hostname.replace(/^www\./, ''); } catch (e) { return ''; }
  }
  /* #EstadosYMunicipios: cada palabra con mayuscula, sin espacios. */
  function etiqueta(n) {
    return '#' + String(n).split(/\s+/).map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); }).join('');
  }
  function esUrl(u) { return /^https:\/\/[^\s<>"'@]+\.[^\s<>"'@]+$/.test(u || ''); }
  function enlaces(texto) {
    return esc(texto).replace(/(https:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer nofollow">$1</a>')
      .replace(/\n/g, '<br>');
  }
  /* El primer candado: lo que parece un correo, una CURP, un RFC o un teléfono (sin contar las ligas). */
  function traeDatos(t) {
    var s = String(t || '').replace(/https:\/\/[^\s<>"']+/g, ' ');
    return /[^\s@]+@[^\s@]+\.[^\s@]+/.test(s) || /\d{10,}/.test(s) ||
      /(^|[^A-Za-z0-9])[A-Za-zÑñ]{4}\d{6}[HMhm][A-Za-zÑñ]{5}[A-Za-z0-9]\d($|[^A-Za-z0-9])/.test(s) ||
      /(^|[^A-Za-z0-9])[A-Za-zÑñ&]{3,4}-?\d{6}-?[A-Za-z0-9]{3}($|[^A-Za-z0-9])/.test(s) ||
      /(^|[^0-9$,.])\(?\d{2,3}\)?[ .-]?\d{3,4}[ .-]?\d{4}($|[^0-9,.])/.test(s);
  }
  var AVISO_DATOS = 'Tu texto parece traer un correo, un RFC, una CURP o un teléfono. En el Ágora no se publican datos personales: quítalos antes de enviar.';
  function nickOk(n) { return /^@[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_.-]{2,30}$/.test(n || ''); }
  function fuenteHtml(url) {
    if (!url) return '';
    var dom = dominio(url);
    var chip = OFICIALES.test(dom)
      ? '<span class="ag-chip ag-chip-of" title="El enlace es de un dominio oficial; aun así, revisa que diga lo que se afirma.">' + ic('oficial', 14) + ' dominio oficial</span>'
      : '<span class="ag-chip" title="El enlace no es de un dominio oficial.">' + ic('liga', 14) + ' otra fuente</span>';
    return '<div class="ag-fuente">' + chip + ' ' + (esUrl(url)
      ? '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(dom || url) + '</a>' : esc(url)) + '</div>';
  }

  // ------------------------------------------------------------ perfil
  var NICK_A = ['Auditora', 'Auditor', 'Fiscalizadora', 'Observador', 'Ciudadana', 'Analista', 'Vigilante', 'VozCívica', 'Criterio'];
  var NICK_B = ['MX', 'Norte', 'Sureste', 'Regio', 'Libre', 'Federal', 'Bajío', 'Pacífico', 'Digital', 'Cívico'];
  function nickAzar() {
    return '@' + NICK_A[Math.floor(Math.random() * NICK_A.length)] + NICK_B[Math.floor(Math.random() * NICK_B.length)] + '_' + (Math.floor(Math.random() * 90) + 10);
  }
  function asegurarPerfil() {
    var p = perfil();
    if (!nickOk(p.nick)) { p.nick = nickAzar(); guardar(K_PERFIL, p); }
    return p;
  }

  function insignias(env) {
    var pub = env.filter(function (e) { return e.estado === 'publicado'; });
    var hs = pub.filter(function (e) { return e.t === 'hilo'; });
    var reps = pub.filter(function (e) { return e.t === 'replica'; }).length;
    var conFuente = hs.filter(function (e) { return esUrl(e.fuente_url); });
    var oficial = conFuente.some(function (e) { return OFICIALES.test(dominio(e.fuente_url)); });
    var apoyos = lista(K_RESPALDOS).length;
    var enRev = env.filter(function (e) { return e.estado === 'pendiente'; }).length;
    return {
      stats: [['Hilos en el muro', hs.length], ['Réplicas', reps], ['En revisión', enRev], ['Respaldos dados', apoyos]],
      lista: [
        ['voz', 'Primera voz', 'Un hilo tuyo fue aprobado y está en el muro.', hs.length >= 1],
        ['doc', 'Cita su fuente', 'Un hilo tuyo en el muro enlaza su documento.', conFuente.length >= 1],
        ['oficial', 'Fuente oficial', 'Enlazaste un documento de un dominio oficial.', oficial],
        ['repite', 'Replicador', 'Tres réplicas tuyas están en el muro.', reps >= 3],
        ['personas', 'Escucha activa', 'Respaldaste tres argumentos.', apoyos >= 3]
      ]
    };
  }

  function pintarPerfil() {
    var p = perfil();
    var nick = p.nick || 'Sin seudónimo';
    document.getElementById('agAvatar').outerHTML = avatar(p.nick || '?', p.color, 'ag-avatar-xl').replace('<span ', '<span id="agAvatar" ');
    document.getElementById('agAvatarMini').outerHTML = avatar(p.nick || '?', p.color).replace('<span ', '<span id="agAvatarMini" ');
    document.getElementById('agPerfilNick').textContent = nick;
    document.getElementById('agPerfilLugar').textContent = p.lugar ? p.lugar : (p.nick ? 'Miembro del Ágora' : 'Elige cómo firmar');
    var bio = document.getElementById('agPerfilBio');
    bio.textContent = p.bio || '';
    bio.hidden = !p.bio;
    var ins = insignias(enviados());
    document.getElementById('agStats').innerHTML = ins.stats.map(function (s) {
      return '<div><dt>' + s[0] + '</dt><dd>' + s[1] + '</dd></div>';
    }).join('');
    document.getElementById('agInsignias').innerHTML = ins.lista.map(function (i) {
      return '<span class="ag-insignia' + (i[3] ? ' ag-ganada' : '') + '" title="' + esc(i[1] + ': ' + i[2] + (i[3] ? '' : ' (todavía no)')) + '">'
        + medalla(i[0]) + '<span class="sr-only">' + esc(i[1]) + (i[3] ? ', ganada' : ', pendiente') + '</span></span>';
    }).join('');
    /* El contador del banner cuenta lo aprobado en el muro compartido; nunca una cifra escrita. */
    var cm = document.getElementById('agCuentaMuro');
    if (cm) cm.textContent = conexion === 'viva' || conexion === 'copia' ? String(muro.length) : '–';
    var f = document.getElementById('agPerfilForm');
    f.agNick.value = p.nick || '';
    f.agLugar.value = p.lugar || '';
    f.agBio.value = p.bio || '';
    Array.prototype.forEach.call(f.querySelectorAll('input[name="agColor"]'), function (r) { r.checked = r.value === (p.color || DATOS.colores[0]); });
  }

  // ------------------------------------------------------------ muro
  function pintarTemas(h) {
    var cuenta = {};
    h.forEach(function (d) { cuenta[d.tema_id] = (cuenta[d.tema_id] || 0) + 1; });
    var chips = ['<button type="button" class="ag-chip-tema" data-tema="" aria-pressed="' + (!filtroTema) + '">Todos <b>' + h.length + '</b></button>'];
    DATOS.temas.forEach(function (t) {
      chips.push('<button type="button" class="ag-chip-tema" data-tema="' + t[0] + '" aria-pressed="' + (filtroTema === t[0]) + '">' + esc(etiqueta(t[2])) + (cuenta[t[0]] ? ' <b>' + cuenta[t[0]] + '</b>' : '') + '</button>');
    });
    document.getElementById('agTemas').innerHTML = chips.join('');
    var top = Object.keys(cuenta).filter(function (k) { return TEMAS[k]; }).sort(function (a, b) { return cuenta[b] - cuenta[a]; }).slice(0, 5);
    document.getElementById('agTendencias').innerHTML = top.length ? top.map(function (k) {
      return '<li><button type="button" class="ag-tend-btn" data-tema="' + k + '"><span>' + esc(etiqueta(TEMAS[k].nombre)) + '</span><small>' + cuenta[k] + (cuenta[k] === 1 ? ' hilo' : ' hilos') + '</small></button></li>';
    }).join('') : '<li class="ag-vacio-mini">Todavía no hay debate en el muro. Los temas aparecen aquí cuando se aprueben las primeras publicaciones.</li>';
  }

  var MARCA = {
    pendiente: ['reloj', 'En revisión', 'Solo tú la ves: aparecerá en el muro cuando la administración la apruebe.'],
    rechazado: ['bandera', 'No se publicó', 'La administración no la aprobó. Revisa las reglas del Ágora e inténtalo de nuevo.'],
    oculto: ['bandera', 'Retirada del muro', 'La administración la retiró del muro.'],
    retirado: ['bandera', 'Ya no está en la base', 'Se borró de la base.'],
    local: ['nota', 'Borrador local', 'Es de la versión de prueba: nunca salió de este navegador. Puedes enviarla a revisión.']
  };
  function marca(e) {
    var m = MARCA[e];
    return m ? ' <span class="ag-marca ag-marca-' + e + '" title="' + esc(m[2]) + '">' + ic(m[0], 14) + ' ' + m[1] + '</span>' : '';
  }
  function reporteForm(tipo, sid, mio) {
    var ops = (DATOS.motivos || []).map(function (m) {
      return '<option value="' + esc(m[0]) + '"' + ((mio ? m[0] === 'retiro' : m[0] === 'datos_personales') ? ' selected' : '') + '>' + esc(m[1]) + '</option>';
    }).join('');
    var k = tipo + '-' + sid;
    return '<form class="ag-reporte" data-tipo="' + tipo + '" data-sid="' + sid + '">'
      + '<p class="ag-reporte-tit">' + ic('bandera', 14) + ' ' + (mio ? 'Pedir el retiro de tu publicación' : 'Reportar a la administración') + '</p>'
      + '<label class="sr-only" for="rm-' + k + '">Motivo</label><select id="rm-' + k + '" name="motivo">' + ops + '</select>'
      + '<label class="sr-only" for="rd-' + k + '">Detalle (opcional)</label>'
      + '<input id="rd-' + k + '" name="detalle" type="text" maxlength="300" placeholder="Detalle (opcional). No escribas datos personales." autocomplete="off">'
      + '<div class="ag-reporte-pie"><button type="submit" class="ag-btn ag-btn-of">Enviar reporte</button>'
      + '<button type="button" class="ag-btn" data-acc="no-reportar">Cancelar</button></div>'
      + '<p class="ag-reporte-nota">Un reporte no oculta nada por sí solo: lo revisa una persona de la administración.</p></form>';
  }

  /* d: un hilo del muro (de la base), uno enviado por este navegador que aún no sale, o un borrador local. */
  function tarjeta(d, p, resp, mios) {
    var tema = TEMAS[d.tema_id] || TEMAS.general;
    var post = POSTURAS[d.postura] || { ico: '', nombre: d.postura_nombre || 'Postura' };
    var enMuro = !!d.sid && !d.marca;
    var reps = (d.replicas || []).concat(d.sid ? mios.filter(function (e) {
      return e.t === 'replica' && e.hilo_id === d.sid && e.estado !== 'publicado';
    }).map(function (e) { return { id: 'er' + e.id, ts: e.ts, tipo: e.tipo, autor_nick: e.autor_nick, autor_avatar_color: e.color, contenido: e.contenido, fuente_url: e.fuente_url, marca: e.estado, eid: e.id }; }) : []);
    var mio = !!d.propio;
    var ap = enMuro && resp.indexOf(d.sid) > -1;
    var ts = momento(d);
    var abierto = !!abiertos[d.id];
    var rep = !!reportando[d.id];
    return '<article class="ag-post ag-postura-' + esc(d.postura || 'matiz') + (d.marca ? ' ag-post-mio' : '') + (d.fijado ? ' ag-post-fijado' : '') + '" id="' + esc(d.id) + '">'
      + (d.fijado ? '<p class="ag-fijado">' + ic('fijo', 14) + ' Debate fijado por la administración</p>' : '')
      + '<header class="ag-post-cab">' + avatar(d.autor_nick, d.autor_avatar_color)
      + '<div class="ag-post-quien"><b>' + esc(d.autor_nick || '@Ciudadano') + '</b>' + (mio ? ' <span class="ag-tu">tú</span>' : '') + marca(d.marca)
      + (esUrl(d.fuente_url) ? ' <span class="ag-sello" title="Esta publicación enlaza su documento.">' + ic('doc', 14) + '<span class="sr-only">Con documento</span></span>' : '')
      + '<span class="ag-post-meta"><time datetime="' + (ts ? new Date(ts).toISOString() : '') + '" title="' + esc(fechaLarga(ts)) + '">' + hace(ts) + '</time> · '
      + '<button type="button" class="ag-link" data-acc="tema" data-tema="' + esc(d.tema_id || 'general') + '">' + esc(etiqueta(tema.nombre)) + '</button></span></div>'
      + '<span class="ag-postura-chip">' + punto(d.postura) + esc(post.nombre) + '</span></header>'
      + '<h3 class="ag-post-tesis">' + esc(d.tesis) + '</h3>'
      + '<div class="ag-post-texto">' + enlaces(d.contenido) + '</div>'
      + fuenteHtml(d.fuente_url)
      + '<footer class="ag-acciones">'
      + (enMuro
        ? '<button type="button" class="ag-acc' + (ap ? ' ag-on' : '') + '" data-acc="apoyar" aria-pressed="' + ap + '">' + ic('apoyo') + ' Respaldar <b>' + (d.apoyos || 0) + '</b></button>'
          + '<button type="button" class="ag-acc" data-acc="replicar" aria-expanded="' + abierto + '" aria-controls="hilo-' + esc(d.id) + '">' + ic('voz') + ' Responder <b>' + (d.replicas || []).length + '</b></button>'
          + '<button type="button" class="ag-acc" data-acc="compartir">' + ic('liga') + ' Compartir</button>'
        : '')
      + '<a class="ag-acc" href="' + esc(tema.url) + '">' + ic('datos') + ' Ver los datos</a>'
      /* Ronda 60: la tesis va al Auditor escrita y sin enviar (&listo=1): no gasta un token hasta que la confirmas. */
      + '<a class="ag-acc ag-verifica" href="herramienta-inspector-pregunta.html?q=' + encodeURIComponent(d.tesis || '') + '&listo=1">' + ic('auditor') + ' Verificar en el Auditor</a>'
      + (enMuro ? '<button type="button" class="ag-acc ag-reportar" data-acc="reportar" aria-expanded="' + rep + '">' + ic('bandera') + ' ' + (mio ? 'Pedir retiro' : 'Reportar') + '</button>' : '')
      + (d.marca === 'local' ? '<button type="button" class="ag-acc" data-acc="enviar-local">' + ic('nota') + ' Enviar a revisión</button>' : '')
      + (d.marca ? '<button type="button" class="ag-acc ag-borrar" data-acc="quitar" title="Quitarla de este navegador" aria-label="Quitarla de este navegador">' + ic('borrar') + '</button>' : '')
      + '</footer>'
      + (enMuro && rep ? reporteForm('hilo', d.sid, mio) : '')
      + (enMuro ? '<div class="ag-hilo" id="hilo-' + esc(d.id) + '"' + (abierto ? '' : ' hidden') + '>'
      + (reps.length ? reps.map(function (r) {
        var rmio = !!r.marca || mios.some(function (e) { return e.t === 'replica' && e.id === r.sid; });
        return '<div class="ag-rep' + (r.marca ? ' ag-rep-mia' : '') + '" id="' + esc(r.id) + '">' + avatar(r.autor_nick, r.autor_avatar_color, 'ag-avatar-sm')
          + '<div class="ag-rep-cuerpo"><div class="ag-rep-cab"><b>' + esc(r.autor_nick) + '</b>'
          + (rmio ? ' <span class="ag-tu">tú</span>' : '') + marca(r.marca)
          + ' <span class="ag-rep-tipo">' + esc(TIPOS[r.tipo] || 'Réplica') + '</span> <time>' + hace(momento(r)) + '</time>'
          + (r.sid ? ' <button type="button" class="ag-link ag-rep-reportar" data-acc="reportar-replica" data-rid="' + esc(r.id) + '">' + (rmio ? 'Pedir retiro' : 'Reportar') + '</button>' : '')
          + (r.marca ? ' <button type="button" class="ag-link" data-acc="quitar-replica" data-eid="' + esc(r.eid) + '">Quitar de mi lista</button>' : '')
          + '</div><p>' + enlaces(r.contenido) + '</p>' + fuenteHtml(r.fuente_url)
          + (r.sid && reportando[r.id] ? reporteForm('replica', r.sid, rmio) : '') + '</div></div>';
      }).join('') : '<p class="ag-vacio-mini">Aún no hay réplicas. Sé la primera persona en responder.</p>')
      + '<form class="ag-rep-form" data-hilo="' + esc(d.id) + '">'
      + avatar(p.nick || '?', p.color, 'ag-avatar-sm')
      + '<div class="ag-rep-campos"><label class="sr-only" for="rt-' + esc(d.id) + '">Tipo de réplica</label>'
      + '<select id="rt-' + esc(d.id) + '" name="tipo">' + (DATOS.tipos || []).map(function (t) { return '<option value="' + esc(t[0]) + '">' + esc(t[1]) + '</option>'; }).join('') + '</select>'
      + '<label class="sr-only" for="rx-' + esc(d.id) + '">Tu réplica</label>'
      + '<textarea id="rx-' + esc(d.id) + '" name="texto" rows="2" maxlength="800" placeholder="Replica con respeto y, si das un dato, con su fuente. Se revisa antes de publicarse." required></textarea>'
      + '<label class="sr-only" for="rf-' + esc(d.id) + '">Fuente (opcional)</label>'
      + '<input id="rf-' + esc(d.id) + '" name="fuente" type="url" maxlength="400" placeholder="Fuente (opcional): https://…">'
      + '<p class="ag-rep-estado" role="status" aria-live="polite"></p>'
      + '<button type="submit" class="ag-btn ag-btn-of">Enviar réplica a revisión</button></div></form>'
      + '</div>' : '')
      + '</article>';
  }

  /* Lo que este navegador envió y todavía no está en el muro, como tarjeta. */
  function deEnviado(e) {
    return { id: 'e' + e.id, eid: e.id, ts: e.ts, tema_id: e.tema_id, postura: DE_BASE[e.postura] || e.postura, autor_nick: e.autor_nick, autor_avatar_color: e.color,
      tesis: e.tesis, contenido: e.contenido, fuente_url: e.fuente_url, marca: e.estado, propio: true, replicas: [] };
  }
  function deLocal(d) {
    return { id: d.id, ts: momento(d), tema_id: d.tema_id || 'general', postura: d.postura, postura_nombre: d.postura_nombre, autor_nick: d.autor_nick,
      autor_avatar_color: d.autor_avatar_color, tesis: d.tesis, contenido: d.contenido, fuente_url: d.fuente_url || (esUrl(d.fuente) ? d.fuente : null),
      marca: 'local', propio: true, replicas: [] };
  }

  function pintarConexion() {
    var c = document.getElementById('agConexion');
    if (!c) return;
    var boton = ' <button type="button" class="ag-btn" data-acc="recargar">' + ic('recarga', 14) + ' Reintentar</button>';
    c.hidden = conexion === 'viva';
    c.className = 'ag-conexion ag-conexion-' + conexion;
    if (conexion === 'cargando') c.textContent = 'Leyendo el muro…';
    else if (conexion === 'copia') c.innerHTML = '<span>No pudimos conectar con el muro. Ves la última copia guardada en este navegador' + (copiaTs ? ' (' + esc(fechaLarga(copiaTs)) + ')' : '') + ': puede faltar lo más reciente.</span>' + boton;
    else if (conexion === 'caida') c.innerHTML = '<span>No pudimos conectar con el muro. Tu texto y tu perfil siguen aquí; inténtalo de nuevo en un momento.</span>' + boton;
    else c.textContent = '';
  }

  function pintarMuro() {
    var p = perfil();
    var mios = enviados();
    var resp = lista(K_RESPALDOS);
    var idsMios = {};
    mios.forEach(function (e) { if (e.t === 'hilo') idsMios[e.id] = e; });
    var h = muro.map(function (d) { d.propio = !!idsMios[d.sid]; return d; });
    pintarConexion();
    pintarTemas(h);
    /* Mis hilos que no están en el muro: en revisión arriba de «Recientes»; todos, con los borradores locales, en «Mis publicaciones». */
    var fuera = mios.filter(function (e) { return e.t === 'hilo' && !h.some(function (d) { return d.sid === e.id; }); }).map(deEnviado);
    var l;
    if (orden === 'mios') l = fuera.concat(h.filter(function (d) { return d.propio; })).concat(locales().map(deLocal));
    else l = (orden === 'recientes' ? fuera.filter(function (d) { return d.marca === 'pendiente'; }) : []).concat(h);
    if (filtroTema) l = l.filter(function (d) { return (d.tema_id || 'general') === filtroTema; });
    if (busqueda) {
      var q = busqueda.toLowerCase();
      l = l.filter(function (d) {
        return [d.tesis, d.contenido, d.autor_nick, d.fuente_url].concat((d.replicas || []).map(function (r) { return r.contenido; }))
          .join(' ').toLowerCase().indexOf(q) > -1;
      });
    }
    if (orden === 'fuente') l = l.filter(function (d) { return d.fuente_url; });
    l.sort(function (a, b) {
      /* Lo fijado por la administración va arriba; lo mío en revisión, enseguida. */
      var fa = (a.fijado ? 2 : 0) + (a.marca === 'pendiente' ? 1 : 0), fb = (b.fijado ? 2 : 0) + (b.marca === 'pendiente' ? 1 : 0);
      if (orden !== 'mios' && fa !== fb) return fb - fa;
      /* «Más debatidos»: primero por réplicas, luego por respaldos. */
      if (orden === 'debatidos') return ((b.replicas || []).length - (a.replicas || []).length) || (b.apoyos || 0) - (a.apoyos || 0) || momento(b) - momento(a);
      return momento(b) - momento(a);
    });
    /* «Abrir en el Auditor» (Ronda 26D): lleva al chat la búsqueda o el tema que tienes a la vista, para contrastarlo
       con los documentos de la base. El Auditor es el centro: no es una liga entre pestañas. */
    var aud = document.getElementById('agAuditor');
    if (aud) {
      var qa = busqueda || (filtroTema && TEMAS[filtroTema] ? TEMAS[filtroTema].nombre : '');
      aud.href = 'herramienta-inspector-pregunta.html' + (qa ? '?q=' + encodeURIComponent(qa) + '&listo=1' : '');
    }
    var feed = document.getElementById('agFeed');
    if (!l.length) {
      var hay = h.length || fuera.length;
      feed.innerHTML = conexion === 'cargando' ? ''
        : (hay || orden === 'mios' || conexion === 'caida')
        ? '<div class="ag-vacio"><div class="ag-vacio-ico">' + ic('lupa', 32) + '</div><h3>' + (conexion === 'caida' ? 'El muro no respondió' : orden === 'mios' ? 'Aún no has enviado nada' : 'Nada con ese filtro') + '</h3><p>'
          + (conexion === 'caida' ? 'Puedes escribir tu hilo y enviarlo cuando vuelva la conexión.' : orden === 'mios' ? 'Lo que envíes aparecerá aquí, con su estado de revisión.' : 'Prueba con otro tema u orden, o borra la búsqueda.') + '</p></div>'
        : '<div class="ag-vacio"><div class="ag-vacio-ico">' + ic('voz', 32) + '</div><h3>El muro está esperando la primera voz</h3>'
          + '<p>Escribe arriba qué quieres poner a debate, o elige una de las <b>preguntas para empezar</b>. '
          + 'Lo que envíes pasa a revisión antes de publicarse.</p>'
          + '<button type="button" class="ag-btn ag-btn-of" data-acc="escribir">' + ic('nota') + ' Escribir mi primer hilo</button></div>';
      return;
    }
    feed.innerHTML = l.map(function (d) { return tarjeta(d, p, resp, mios); }).join('');
  }

  function pintar() { pintarPerfil(); pintarMuro(); }

  // ------------------------------------------------------------ acciones
  function estado(msg, mal, fijo) {
    var e = document.getElementById('agEstado');
    var turno = e.dataset.turno = String(Date.now());
    e.textContent = msg;
    e.className = 'ag-estado' + (mal ? ' ag-mal' : ' ag-bien');
    // Se compara el turno y no el texto: iconos.js cambia los emojis del aviso.
    if (!mal && !fijo) setTimeout(function () { if (e.dataset.turno === turno) e.textContent = ''; }, 9000);
  }
  function fallo(e) { return e && e.aviso ? e.message : 'No pudimos conectar con el Ágora. Tu texto sigue aquí: inténtalo de nuevo en un momento.'; }

  function destacar(id) {
    var el = document.getElementById(id);
    if (!el) return;
    el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    el.classList.add('ag-destacado');
    setTimeout(function () { el.classList.remove('ag-destacado'); }, 2600);
  }

  var comp = document.getElementById('agComposer');
  var tesis = document.getElementById('agTesis');
  var texto = document.getElementById('agTexto');
  var cuenta = document.getElementById('agCuenta');
  texto.addEventListener('input', function () { cuenta.textContent = texto.value.length + ' / 1200'; });
  tesis.addEventListener('focus', function () { comp.classList.add('ag-comp-abierto'); });
  comp.addEventListener('change', function (ev) { if (ev.target.name === 'agPostura') comp.classList.add('ag-comp-abierto'); });

  function escribir(tema, frase, cuerpo, fuente, postura) {
    comp.classList.add('ag-comp-abierto');
    if (tema && TEMAS[tema]) document.getElementById('agTema').value = tema;
    if (frase) {
      tesis.value = frase;
      var r = comp.querySelector('input[name="agPostura"][value="' + (postura || 'pregunta') + '"]') || comp.querySelector('input[name="agPostura"][value="pregunta"]');
      if (r) r.checked = true;
    }
    if (cuerpo) { texto.value = cuerpo; cuenta.textContent = texto.value.length + ' / 1200'; }
    if (fuente) document.getElementById('agFuente').value = fuente;
    comp.scrollIntoView({ behavior: 'smooth', block: 'center' });
    (frase && !cuerpo ? texto : tesis).focus({ preventScroll: true });
  }

  function anota(e) {
    var env = enviados();
    env.unshift(e);
    return guardar(K_ENVIADOS, env.slice(0, 80));
  }

  var enviando = false;
  comp.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (enviando) return;
    var t = tesis.value.trim();
    var c = texto.value.trim();
    var f = document.getElementById('agFuente').value.trim();
    [tesis, texto].forEach(function (el) { if (el.value.trim()) el.removeAttribute('aria-invalid'); else el.setAttribute('aria-invalid', 'true'); });
    if (!t || !c) { estado('Falta tu tesis o tu argumento.', true); (t ? texto : tesis).focus(); return; }
    if (t.length < 8 || c.length < 8) { estado('Tu tesis y tu argumento necesitan al menos 8 caracteres cada uno.', true); (t.length < 8 ? tesis : texto).focus(); return; }
    if (f && !esUrl(f)) { estado('La fuente debe ser un enlace que empiece con https://', true); document.getElementById('agFuente').focus(); return; }
    if (traeDatos(t) || traeDatos(c)) { estado(AVISO_DATOS, true); return; }
    var p = asegurarPerfil();
    var postura = (comp.querySelector('input[name="agPostura"]:checked') || {}).value || 'pregunta';
    var tema = document.getElementById('agTema').value;
    var boton = comp.querySelector('button[type="submit"]');
    enviando = true; boton.disabled = true;
    estado('Enviando a revisión…', false, true);
    llama({ accion: 'hilo', postura: A_BASE[postura] || postura, tema_id: tema, seudonimo: p.nick, color: colorOk(p.color).toLowerCase(), tesis: t, contenido: c, fuente_url: f || null })
      .then(function (j) {
        var h = j.hilo || {};
        anota({ t: 'hilo', id: j.id, ts: Date.now(), estado: 'pendiente', postura: h.postura || A_BASE[postura] || postura, tema_id: h.tema_id || tema,
          autor_nick: h.seudonimo || p.nick, color: h.color || p.color, tesis: h.tesis || t, contenido: h.contenido || c, fuente_url: h.fuente_url || null });
        comp.reset();
        cuenta.textContent = '0 / 1200';
        comp.classList.remove('ag-comp-abierto');
        if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
        estado(j.mensaje || RECIBIDO, false, true);
        orden = 'recientes'; filtroTema = ''; busqueda = '';
        document.getElementById('agBuscar').value = '';
        marcarOrden();
        pintar();
        destacar('e' + j.id);
      }, function (e) { estado(fallo(e), true); })
      .then(function () { enviando = false; boton.disabled = false; });
  });

  function marcarOrden() {
    Array.prototype.forEach.call(document.querySelectorAll('.ag-orden-btn'), function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-orden') === orden));
    });
  }

  function quitaEnviado(t, id) {
    guardar(K_ENVIADOS, enviados().filter(function (e) { return !(e.t === t && String(e.id) === String(id)); }));
  }

  raiz.addEventListener('click', function (ev) {
    var t = ev.target.closest('button, a');
    if (!t || !raiz.contains(t)) return;
    if (t.classList.contains('ag-orden-btn')) { orden = t.getAttribute('data-orden'); marcarOrden(); pintarMuro(); return; }
    if (t.classList.contains('ag-chip-tema') || t.classList.contains('ag-tend-btn')) {
      var tm = t.getAttribute('data-tema');
      filtroTema = (filtroTema === tm && t.classList.contains('ag-tend-btn')) ? '' : tm;
      pintarMuro();
      if (t.classList.contains('ag-tend-btn')) document.getElementById('agTemas').scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (t.classList.contains('ag-preg')) { escribir(t.getAttribute('data-tema'), t.getAttribute('data-texto')); return; }
    if (t.id === 'agNickAzar') { document.getElementById('agNick').value = nickAzar(); return; }
    if (t.id === 'agDescargar') { descargar(); return; }
    var acc = t.getAttribute('data-acc');
    if (!acc) return;
    if (acc === 'escribir') { escribir(); return; }
    if (acc === 'recargar') { conexion = 'cargando'; pintarConexion(); cargar(); return; }
    if (acc === 'tema') { filtroTema = t.getAttribute('data-tema'); pintarMuro(); document.getElementById('agTemas').scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
    var art = t.closest('.ag-post');
    if (!art) return;
    var id = art.id;
    if (acc === 'quitar-replica') { quitaEnviado('replica', t.getAttribute('data-eid')); pintar(); return; }
    if (acc === 'reportar-replica') { var rid = t.getAttribute('data-rid'); reportando[rid] = !reportando[rid]; pintarMuro(); return; }
    if (acc === 'no-reportar') {
      var fr = t.closest('.ag-reporte');
      delete reportando[(fr.getAttribute('data-tipo') === 'hilo' ? 'h' : 'r') + fr.getAttribute('data-sid')];
      pintarMuro(); return;
    }
    if (acc === 'quitar') {
      if (!confirm('¿Quitarla de este navegador? Si está en revisión, la administración todavía puede verla.')) return;
      if (id.charAt(0) === 'e') quitaEnviado('hilo', id.slice(1));
      else guardar(K_LOCALES, lista(K_LOCALES).filter(function (x) { return x && x.id !== id; }));
      pintar(); return;
    }
    if (acc === 'enviar-local') {
      var loc = locales().filter(function (x) { return x.id === id; }).map(deLocal)[0];
      if (loc) escribir(loc.tema_id, loc.tesis, loc.contenido, loc.fuente_url, DATOS.compone && DATOS.compone.indexOf(loc.postura) > -1 ? loc.postura : 'pregunta');
      return;
    }
    var d = muro.filter(function (x) { return x.id === id; })[0];
    if (!d) return;
    if (acc === 'apoyar') {
      var resp = lista(K_RESPALDOS);
      var i = resp.indexOf(d.sid);
      var quita = i > -1;
      /* Se pinta de una vez y se confirma con la base; si falla, se regresa. */
      if (quita) { resp.splice(i, 1); d.apoyos = Math.max(0, (d.apoyos || 1) - 1); } else { resp.push(d.sid); d.apoyos = (d.apoyos || 0) + 1; }
      guardar(K_RESPALDOS, resp); pintar();
      llama({ accion: 'apoyo', hilo_id: d.sid, sesion: sesion(), quita: quita }).then(function (j) {
        d.apoyos = j.apoyos || 0;
        var r2 = lista(K_RESPALDOS).filter(function (x) { return x !== d.sid; });
        if (j.mio) r2.push(d.sid);
        guardar(K_RESPALDOS, r2); pintar();
      }, function (e) {
        var r3 = lista(K_RESPALDOS).filter(function (x) { return x !== d.sid; });
        if (quita) { r3.push(d.sid); d.apoyos = (d.apoyos || 0) + 1; } else d.apoyos = Math.max(0, (d.apoyos || 1) - 1);
        guardar(K_RESPALDOS, r3); pintar();
        estado(e && e.aviso ? e.message : 'No pudimos registrar tu respaldo. Inténtalo de nuevo en un momento.', true);
      });
    } else if (acc === 'replicar') {
      abiertos[id] = !abiertos[id];
      pintarMuro();
      if (abiertos[id]) { var tx = document.getElementById('rx-' + id); if (tx) tx.focus(); }
    } else if (acc === 'reportar') {
      reportando[id] = !reportando[id];
      pintarMuro();
      if (reportando[id]) { var sm = document.getElementById('rm-hilo-' + d.sid); if (sm) sm.focus(); }
    } else if (acc === 'compartir') {
      var url = location.href.split('#')[0] + '#' + id;
      if (navigator.share) {
        navigator.share({ title: d.tesis + ' · Ágora cívica', url: url }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () { t.textContent = 'Enlace copiado'; }, function () { prompt('Copia este enlace:', url); });
      } else {
        prompt('Copia este enlace:', url);
      }
    }
  });

  raiz.addEventListener('submit', function (ev) {
    var f = ev.target;
    if (f.classList.contains('ag-reporte')) {
      ev.preventDefault();
      var tipo = f.getAttribute('data-tipo'), sid = Number(f.getAttribute('data-sid'));
      var det = f.detalle.value.trim();
      var nota = f.querySelector('.ag-reporte-nota');
      if (det && traeDatos(det)) { nota.textContent = 'No escribas datos personales en el reporte: basta con el motivo.'; nota.classList.add('ag-mal'); return; }
      var bt = f.querySelector('button[type="submit"]');
      bt.disabled = true;
      llama({ accion: 'reporte', tipo: tipo, id: sid, motivo: f.motivo.value, detalle: det || null, sesion: sesion() }).then(function (j) {
        delete reportando[(tipo === 'hilo' ? 'h' : 'r') + sid];
        pintarMuro();
        estado(j.nuevo === false ? 'Ya habías reportado esta publicación: la administración la tiene en su lista.' : 'Recibido: la administración revisará tu reporte.', false, true);
        document.getElementById('agEstado').scrollIntoView({ behavior: 'smooth', block: 'center' });
      }, function (e) { bt.disabled = false; nota.textContent = fallo(e); nota.classList.add('ag-mal'); });
      return;
    }
    if (!f.classList.contains('ag-rep-form')) return;
    ev.preventDefault();
    var txt = f.texto.value.trim();
    var fu = f.fuente.value.trim();
    var aviso = f.querySelector('.ag-rep-estado');
    function di(m, mal) { aviso.textContent = m; aviso.className = 'ag-rep-estado ' + (mal ? 'ag-mal' : 'ag-bien'); }
    if (txt.length < 4) { f.texto.setAttribute('aria-invalid', 'true'); f.texto.focus(); return; }
    if (fu && !esUrl(fu)) { f.fuente.setAttribute('aria-invalid', 'true'); di('La fuente debe ser un enlace que empiece con https://', true); f.fuente.focus(); return; }
    if (traeDatos(txt)) { di(AVISO_DATOS, true); return; }
    var p = asegurarPerfil();
    var d = muro.filter(function (x) { return x.id === f.getAttribute('data-hilo'); })[0];
    if (!d) return;
    var b = f.querySelector('button[type="submit"]');
    b.disabled = true;
    di('Enviando a revisión…');
    llama({ accion: 'replica', hilo_id: d.sid, tipo: f.tipo.value, seudonimo: p.nick, color: colorOk(p.color).toLowerCase(), contenido: txt, fuente_url: fu || null })
      .then(function (j) {
        var r = j.replica || {};
        anota({ t: 'replica', id: j.id, hilo_id: d.sid, ts: Date.now(), estado: 'pendiente', tipo: r.tipo || f.tipo.value, autor_nick: r.seudonimo || p.nick,
          color: r.color || p.color, contenido: r.contenido || txt, fuente_url: r.fuente_url || null });
        abiertos[d.id] = true;
        pintar();
        var f2 = raiz.querySelector('.ag-rep-form[data-hilo="' + d.id + '"] .ag-rep-estado');
        if (f2) { f2.textContent = j.mensaje || RECIBIDO; f2.className = 'ag-rep-estado ag-bien'; }
      }, function (e) { b.disabled = false; di(fallo(e), true); });
  });

  document.getElementById('agBuscar').addEventListener('input', function (ev) { busqueda = ev.target.value.trim(); pintarMuro(); });

  document.getElementById('agPerfilForm').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var f = ev.target;
    var anterior = perfil();
    var nick = (arroba(f.agNick.value) || anterior.nick || nickAzar()).slice(0, 31);
    if (!nickOk(nick) || traeDatos(nick)) {
      f.agNick.setAttribute('aria-invalid', 'true');
      f.agNick.setCustomValidity('Usa de 2 a 30 letras, números, punto, guion o guion bajo. Sin espacios ni datos personales.');
      f.agNick.reportValidity();
      return;
    }
    f.agNick.setCustomValidity('');
    f.agNick.removeAttribute('aria-invalid');
    var color = (f.querySelector('input[name="agColor"]:checked') || {}).value || DATOS.colores[0];
    /* El seudónimo nuevo firma lo que envíes desde ahora; lo ya enviado conserva la firma con la que entró a la base. */
    guardar(K_PERFIL, { nick: nick, lugar: f.agLugar.value.trim(), bio: f.agBio.value.trim(), color: color });
    document.getElementById('agEditar').open = false;
    pintar();
  });
  document.getElementById('agNick').addEventListener('input', function (ev) { ev.target.setCustomValidity(''); });

  function descargar() {
    var blob = new Blob([JSON.stringify({ plataforma: 'Auditavisión · Ágora cívica', exportado: new Date().toISOString(), perfil: perfil(),
      enviados: enviados(), borradores_locales: locales() }, null, 2)], { type: 'application/json;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'agora-mis-hilos.json';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 0);
  }

  window.addEventListener('storage', function (e) { if (e.key && e.key.indexOf('auditavision_') === 0) pintar(); });
  /* Al volver a la pestaña después de un rato, se vuelve a leer el muro. */
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden && leidoTs && Date.now() - leidoTs > 5 * 60 * 1000) cargar();
  });
  /* Las llaves de la versión de prueba que ya no se usan (los respaldos y los «pedir fuente» locales). */
  try { localStorage.removeItem('auditavision_liked_debates'); localStorage.removeItem('auditavision_agora_fuente'); } catch (e) {}

  pintar();
  cargar().then(function () {
    if (location.hash.length > 1) {
      var h0 = (function () { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } })();
      var el = /^[her]\d+$/.test(h0) ? document.getElementById(h0) : null;
      if (el && el.classList.contains('ag-post')) setTimeout(function () { destacar(h0); }, 400);
    }
  });
})();
