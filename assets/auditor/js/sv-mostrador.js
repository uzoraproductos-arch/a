/* El Inspector de tu servicio (servicios-revisa.html; pedido del autor, 22-11-2026: «cada
   vínculo nos va a dirigir… a una página autónoma independiente dentro de la plataforma
   donde va a estar nuestro inspector… manteniendo ese filtrado del servicio que escojas»).
   El recuadro lo arma sv_mostrador() de apartados.py; ?s=<id> deja elegido el servicio y
   &q= (con &abre=) ya revisa. Contesta con la respuesta del Inspector en su panel
   (servicios-respuesta.html?vista=1), en un marco «av-en-chat»; el dictamen es el
   documento que se descarga. Nunca un monto.

   Ronda 8 (22-11-2026, decisión del autor: «que no se trabe»):
   - La página se ve al instante: el motor del Inspector (su base pesa varios MB) se carga
     solo cuando lo vas a usar (al escribir, al tocar un ejemplo o al elegir otro servicio)
     y una sola vez: las siguientes revisiones se arman en el mismo marco, sin recargarlo.
   - Los servicios que reciben archivos (SV_SUELTA) traen su zona para soltarlos: se pasan a
     la aplicación del servicio, que los lee en el navegador. Nada se sube.
   - «Guardar en mi portafolio de investigaciones»: solo en este navegador (av-portafolio),
     y se ve también en los Expedientes de control interno. */
(function () {
  'use strict';
  var caja = document.getElementById('mostrador'), datosEl = document.getElementById('svMostDatos');
  if (!caja || !datosEl) return;
  var D = {};
  try { D = JSON.parse(datosEl.textContent); } catch (e) { return; }
  var ENTS = D._ents || [], FAM = D._fam || [], PERF = D._perf || [];
  delete D._ents; delete D._fam; delete D._perf;
  var RESP = 'servicios-respuesta.html', PORT = 'av-portafolio';
  var $ = function (id) { return document.getElementById(id); };
  var sel = $('svMostSrv'), q = $('svMostQ'), ay = $('svMostAy'), ej = $('svMostEj'), app = $('svMostApp'), res = $('svMostRes'),
    marco = $('svMostMarco'), carga = $('svMostCarga'), doc = $('svMostDoc'), form = caja.querySelector('form'),
    suelta = $('svMostSuelta'), arch = $('svMostArch'), sueltaTx = $('svMostSueltaTx'), guarda = $('svMostGuarda'),
    port = $('svPort'), portL = $('svPortLista'), portB = $('svPortBorra'),
    lugar = $('svMostLugar'), selE = $('svMostEnt'), selM = $('svMostMun'), rfcCaja = $('svMostRfcCaja'), rfcIn = $('svMostRfc');
  var mide = 0, listo = false, pendiente = null, ultimo = null, archivos = null;

  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* La dirección guarda el servicio y la pregunta, para compartirla o volver a ella. */
  function anota(sid, texto) {
    try { history.replaceState(null, '', location.pathname + '?s=' + sid + (texto ? '&q=' + encodeURIComponent(texto) : '')); } catch (e) { /* sin historial */ }
  }

  function pinta(sid) {
    var d = D[sid];
    if (!d) return;
    if (!enPerfil(sid)) ponPerfil('', true);  // el servicio pedido no es del perfil elegido: se ven todos
    sel.value = sid;
    q.placeholder = d.ph;
    ay.textContent = d.ay;
    // Ronda 84: junto a las consultas listas, «Otro» deja la caja limpia y con el cursor para el caso propio.
    ej.innerHTML = d.ej.map(function (x) { return '<button type="button" class="sv-most-chip" data-q="' + esc(x) + '">' + esc(x) + '</button>'; }).join(' ') +
      ' <button type="button" class="sv-most-chip sv-most-otro" data-otro>Otro (escribir caso propio)</button>';
    if (d.app) { app.hidden = false; app.textContent = d.bt; app.setAttribute('data-app', d.app); } else app.hidden = true;
    pintaHerr(d);
    /* Ronda 70: las dos vías van separadas. La de las herramientas solo sale si el servicio trae una, su aplicación o archivos. */
    var hayH = !!((d.herr && d.herr.length) || d.app || d.suelta);
    if (viaH) viaH.hidden = !hayH;
    if (viaO) viaO.hidden = !hayH;
    if (lugar) lugar.hidden = !d.lugar;
    if (rfcCaja) rfcCaja.hidden = !d.patri;
    var ciec = $('svMostCiec');
    if (ciec) ciec.hidden = !d.suelta;  // Ronda 26: el sello «Cero Contraseña» va con los servicios que reciben archivos
    if (suelta) {
      suelta.hidden = !d.suelta;
      if (d.suelta) { sueltaTx.textContent = d.suelta.tx; arch.setAttribute('accept', d.suelta.acepta); }
    }
    document.title = 'El Inspector: ' + d.n + ' · Auditavisión';
    costoTx();
    pintaExp(d);
  }

  /* Ronda 70 (09-12-2026): los filtros rápidos por perfil (servicios_planes.rapidos()). Elegir uno rehace el selector
     con sus servicios, por familia, y deja elegido el primero; nada del servicio anterior se queda a la vista. El
     selector se rehace entero (y no con `hidden` en cada opción) porque el de iOS enseña las opciones ocultas. */
  var perfCaja = $('svMostPerf'), perfEst = $('svMostPerfEst'), viaH = $('svMostViaH'), viaO = $('svMostO'), perfil = '';
  function dePerfil(pid) {
    var p = PERF.filter(function (x) { return x[0] === pid; })[0];
    return p ? p[2] : null;
  }
  function enPerfil(sid) { var L = dePerfil(perfil); return !L || L.indexOf(sid) >= 0; }
  function ponPerfil(pid, callado) {
    var L = dePerfil(pid), antes = sel.value, n = 0;
    perfil = L ? pid : '';
    sel.innerHTML = FAM.map(function (f) {
      var ids = f[1].filter(function (s) { return D[s] && (!L || L.indexOf(s) >= 0); });
      n += ids.length;
      return ids.length ? '<optgroup label="' + esc(f[0]) + '">' + ids.map(function (s) { return '<option value="' + esc(s) + '">' + esc(D[s].n) + '</option>'; }).join('') + '</optgroup>' : '';
    }).join('');
    if (perfCaja) Array.prototype.forEach.call(perfCaja.querySelectorAll('[data-pf]'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-pf') === perfil ? 'true' : 'false');
    });
    if (perfEst) {
      var rot = L ? PERF.filter(function (x) { return x[0] === perfil; })[0][1] : '';
      perfEst.textContent = L ? n + (n === 1 ? ' servicio' : ' servicios') + ' para ' + rot : '';
    }
    if (callado) return;
    if (enPerfil(antes)) { sel.value = antes; return; }  // el servicio abierto también es de este perfil: se queda, con su resultado
    pideH = ''; inclH = '';
    limpia();
    pinta(sel.options.length ? sel.options[0].value : antes);
    anota(sel.value, '');
    q.value = '';
    calienta();
  }
  if (perfCaja && PERF.length && FAM.length) {
    perfCaja.hidden = false;
    perfCaja.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-pf]');
      if (b) ponPerfil(b.getAttribute('data-pf'));
    });
  }

  /* Ronda 66 (05-12-2026): «Explora este tema en la plataforma». Las ligas las arma servicios_planes.explora() al
     generar (el Planisferio, por el chat de Servicios; el Auditor, con su modo y &listo=1): aquí solo se pintan. */
  var expCaja = $('svMostExp'), expL = $('svMostExpL');
  function pintaExp(d) {
    if (!expCaja) return;
    var L = (d && d.exp) || [];
    expCaja.hidden = !L.length;
    /* Ronda 87 (decisión del autor): las del Planisferio abren directo, en un clic (data-directa; servicios_fichas.DIRECTAS). */
    expL.innerHTML = L.map(function (x) { return '<li><a' + (x[1].indexOf('planisferio.html') === 0 ? ' data-directa="seo"' : '') + ' href="' + esc(x[1]) + '">' + esc(x[0]) + '</a></li>'; }).join('');
  }

  /* Ronda 56 (01-12-2026): las herramientas del servicio (servicios_planes.PORTAL), cada una con lo que gasta abrirla
     aquí, leído de tokens.js. La que llega por la dirección (?h=) queda marcada, sin abrirse: no gasta hasta tocarla. */
  var herrCaja = $('svMostHerr'), herrL = $('svMostHerrL'), pideH = '', inclH = '';
  function tkTx() {
    var T = window.AvTokens;
    if (!T) return '';
    if (T.ilimitado() || T.admin()) return 'sin descontar saldo';
    var n = T.costo('servicio');
    return n + (n === 1 ? ' token' : ' tokens');
  }
  function pintaHerr(d) {
    if (!herrCaja) return;
    var L = (d && d.herr) || [];
    herrCaja.hidden = !L.length;
    var tk = tkTx();
    herrL.innerHTML = L.map(function (x) {
      /* Ronda 57: la herramienta ya pagada no vuelve a gastar, y se dice; la que llega de una pregunta del Modo Inspector va incluida en ella. */
      var T = window.AvTokens, ya = T && T.pagado && !T.ilimitado() && T.pagado('servicio', sel.value + '|herr:' + x[0]);
      var t1 = ya ? (x[0] === inclH ? 'Incluido en tu consulta del Modo Inspector' : 'ya abierta: no vuelve a gastar') : tk;
      return '<li><button type="button" data-herr="' + esc(x[0]) + '"' + (x[0] === pideH ? ' aria-current="true"' : '') + '><span>' + esc(x[1]) +
        '</span>' + (x[0] === pideH ? '<em>Elegida</em>' : '') + (t1 ? '<small>' + esc(t1) + '</small>' : '') + '</button></li>';
    }).join('');
  }
  function abreHerr(pag) {
    var sid = sel.value;
    /* Abrir una herramienta en el portal es una revisión del servicio: la misma herramienta no se cobra dos veces. */
    if (D[sid] && D[sid].pago && window.AvTokens && !window.AvTokens.cobra('servicio', sid + '|herr:' + pag)) return;
    pideH = pag;
    pintaHerr(D[sid]);
    muestra(pag);
  }
  document.addEventListener('av-tokens', function () { pintaHerr(D[sel.value]); });

  /* Ronda 30: lo que gasta la revisión se dice antes de tocar «Revisar» (la tabla es la de tokens.js; aquí no hay números). */
  function costoTx() {
    var c = $('svMostCosto'), d = D[sel.value], T = window.AvTokens;
    if (!c || !d) return;
    var lote = d.suelta && T ? ' Con tus archivos, ' + T.costo('lote') + ' tokens por lote.' : '';
    c.className = 'sv-most-costo' + (d.pago ? '' : ' sv-most-libre');
    if (!d.pago) c.textContent = 'Revisar aquí es gratis: no gasta tokens.' + lote;
    else if (!T) c.textContent = '';
    else if (T.ilimitado() || T.admin()) c.textContent = 'Tienes tokens ilimitados: esta revisión no descuenta saldo.';
    else {
      var s = T.saldo();
      c.textContent = 'Esta revisión usa ' + T.costo(d.patri ? 'semaforo' : 'servicio') + ' tokens · te ' + (s === 1 ? 'queda ' : 'quedan ') + s +
        '. La misma pregunta no se cobra dos veces.' + lote;
    }
  }
  document.addEventListener('av-tokens', costoTx);

  function alto() {
    try {
      var h = marco.contentDocument && marco.contentDocument.documentElement.scrollHeight;
      if (h && Math.abs(h - marco.offsetHeight) > 4) marco.style.height = h + 'px';
    } catch (e) { /* otro origen: se queda su alto */ }
  }
  function abreRes(baja) {
    res.hidden = false;
    if (doc) doc.hidden = false;
    clearInterval(mide);
    mide = setInterval(alto, 600);
    if (baja !== false) res.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function bot() { try { return marco.contentWindow && marco.contentWindow.AuditorBot; } catch (e) { return null; } }

  /* El motor, una sola vez: el marco carga la página de la respuesta sin pregunta y, ya lista, arma las que lleguen. */
  /* Ronda 66 (05-12-2026): el marco nunca escribe en el historial del navegador. Poner `marco.src` otra vez agrega una
     entrada por cada herramienta o cada carga del motor, y «Volver» se quedaba dando vueltas dentro del marco; con
     location.replace() la página nueva toma el lugar de la anterior. Si el navegador no deja tocar el marco, se cambia
     por uno nuevo, que estrena su primera carga sin dejar entrada. **Aquí nunca se vuelve a asignar `marco.src` a un
     marco ya cargado.** */
  function va(url) {
    var abs = url;
    try { abs = new URL(url, location.href).href; } catch (e) { /* se queda como llegó */ }
    try { marco.contentWindow.location.replace(abs); return; } catch (e) { /* sin ventana todavía, o de otro origen */ }
    var nuevo = marco.cloneNode(false);
    nuevo.removeAttribute('src');
    nuevo.addEventListener('load', alCargar);
    nuevo.src = abs;
    marco.parentNode.replaceChild(nuevo, marco);
    marco = nuevo;
  }
  function calienta() {
    if (marco.getAttribute('data-es') === 'resp') return;
    marco.setAttribute('data-es', 'resp');
    listo = false;
    va(RESP + '?vista=1');
  }
  function muestra(src, baja) {
    abreRes(baja);
    carga.hidden = false;
    marco.style.height = '';
    marco.setAttribute('data-es', 'app');
    listo = false;
    va(src);
  }
  /* Al cambiar de servicio no queda nada del anterior: ni su resultado, ni su lugar, ni sus archivos. */
  function limpia() {
    res.hidden = true;
    if (doc) doc.hidden = true;
    carga.hidden = true;
    clearInterval(mide);
    mide = 0;
    marco.style.height = '';
    ultimo = null; pendiente = null; archivos = null; ultLugar = '';
    if (guarda) guarda.hidden = true;
    if (selE) { selE.value = ''; selM.innerHTML = '<option value="">Toda la entidad</option>'; selM.disabled = true; }
    if (rfcIn) rfcIn.value = '';
    if (arch) arch.value = '';
    lugarEst('');
    /* La herramienta abierta se retira del marco (sin entrada en el historial) y el motor queda listo otra vez. */
    if (marco.getAttribute('data-es') === 'app') marco.removeAttribute('data-es');
  }

  function revisa(texto, abreL, baja, lug) {
    var sid = sel.value, t = (texto || '').trim() || (D[sid] && D[sid].q) || '';
    if (!t) return;
    /* Ronda 27A: un servicio «Con tokens» gasta lo de una revisión avanzada (tokens.js). La misma pregunta no se cobra dos
       veces, y afinar el lugar (la entidad y luego uno de sus municipios) cuenta como una sola revisión. Sin saldo, la
       pregunta se queda escrita. */
    if (D[sid] && D[sid].pago && window.AvTokens &&
        !window.AvTokens.cobra(D[sid].patri ? 'semaforo' : 'servicio', sid + '|' + (lug && lug.ent ? 'lugar:' + lug.ent + '|' + (rfcIn ? rfcIn.value.trim().toUpperCase() : '') : t))) {
      q.value = texto || '';
      return;
    }
    q.value = texto ? texto : '';
    anota(sid, texto ? t : '');
    ultimo = null;
    if (guarda) guarda.hidden = true;
    abreRes(baja);
    var b = listo && marco.getAttribute('data-es') === 'resp' && bot();
    if (b && b.arma) { carga.hidden = true; b.arma(t, abreL || '', lug || null); setTimeout(alto, 50); return; }
    carga.hidden = false;
    pendiente = [t, abreL || '', lug || null];
    calienta();
  }

  marco.addEventListener('load', alCargar);
  function alCargar() {
    alto();
    if (marco.getAttribute('data-es') === 'resp') {
      listo = true;
      var b = bot();
      if (pendiente && b && b.arma) { var p = pendiente; pendiente = null; b.arma(p[0], p[1], p[2]); }
      carga.hidden = true;
      return;
    }
    carga.hidden = true;
    if (archivos) pasaArchivos();
  }

  /* La página de la respuesta avisa qué se revisó (avisaPadre() de asistente.js). */
  window.svListo = function (info) {
    carga.hidden = true;
    lugarEst('');
    ultimo = info && info.q ? info : null;
    if (guarda) { guarda.hidden = !ultimo; guarda.textContent = '💾 Guardar en mi portafolio de investigaciones'; guarda.disabled = false; }
    setTimeout(alto, 60);
  };

  /* Los archivos que sueltas pasan al campo de la aplicación del servicio (misma página, mismo navegador). */
  function pasaArchivos() {
    var d = D[sel.value], fs = archivos;
    archivos = null;
    if (!d || !d.suelta || !fs || !fs.length) return;
    try {
      var cd = marco.contentDocument, campo = cd && cd.getElementById(d.suelta.campo);
      if (!campo) return;
      var dt = new DataTransfer();
      Array.prototype.forEach.call(fs, function (f) { dt.items.add(f); });
      campo.files = dt.files;
      campo.dispatchEvent(new Event('change', { bubbles: true }));
      setTimeout(alto, 400);
    } catch (e) { /* el navegador no deja pasar archivos: se eligen dentro de la aplicación */ }
  }
  function recibe(fs) {
    var d = D[sel.value];
    if (!d || !d.suelta || !fs || !fs.length) return;
    /* Ronda 27A: tus archivos son un lote Cero Contraseña (tokens.js); el mismo lote no se cobra dos veces. */
    var firma = Array.prototype.map.call(fs, function (f) { return f.name + ':' + (f.size || 0); }).sort().join('|');
    if (window.AvTokens && !window.AvTokens.cobra('lote', firma)) { if (arch) arch.value = ''; return; }
    archivos = fs;
    muestra(d.suelta.app);
  }
  if (suelta) {
    arch.addEventListener('change', function () { recibe(arch.files); });
    ['dragenter', 'dragover'].forEach(function (t) { suelta.addEventListener(t, function (ev) { ev.preventDefault(); suelta.classList.add('sv-most-suelta-sobre'); }); });
    ['dragleave', 'drop'].forEach(function (t) { suelta.addEventListener(t, function () { suelta.classList.remove('sv-most-suelta-sobre'); }); });
    suelta.addEventListener('drop', function (ev) { ev.preventDefault(); recibe(ev.dataTransfer && ev.dataTransfer.files); });
  }

  /* Tu portafolio de investigaciones: solo en este navegador. */
  function lee() { try { var l = JSON.parse(localStorage.getItem(PORT) || '[]'); return Array.isArray(l) ? l : []; } catch (e) { return []; } }
  function escribe(l) { try { localStorage.setItem(PORT, JSON.stringify(l.slice(0, 60))); return true; } catch (e) { return false; } }
  function pintaPort() {
    if (!port) return;
    var l = lee();
    port.hidden = !l.length;
    portL.innerHTML = l.map(function (x, i) {
      var reabre = x.u || (location.pathname.split('/').pop() + '?s=' + encodeURIComponent(x.s) + '&q=' + encodeURIComponent(x.q));
      return '<li><div><b>' + esc(x.t || x.q) + '</b><small>' + esc((x.o === 'auditoria' ? 'Auditoría en imágenes' : D[x.s] ? D[x.s].n : x.s) + ' · ' + x.f) + '</small>' +
        (x.t && x.t !== x.q ? '<small>«' + esc(x.q) + '»</small>' : '') + '</div><p>' +
        '<a href="' + esc(reabre) + '">↩️ Reabrir</a>' + (x.dic ? '<a href="' + esc(x.dic) + '" target="_blank" rel="noopener">🧾 Dictamen</a>' : '') +
        '<button type="button" data-port-borra="' + i + '">✕ Quitar</button></p></li>';
    }).join('');
  }
  if (guarda) guarda.addEventListener('click', function () {
    if (!ultimo) return;
    var l = lee().filter(function (x) { return !(x.s === sel.value && x.q === ultimo.q); });
    l.unshift({ s: sel.value, q: ultimo.q, t: ultimo.t || '', dic: ultimo.dic || '', f: new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'short', year: 'numeric' }) });
    guarda.textContent = escribe(l) ? '✅ Guardado en tu portafolio' : 'Tu navegador no deja guardar aquí';
    guarda.disabled = true;
    pintaPort();
  });
  if (portL) portL.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-port-borra]');
    if (!b) return;
    var l = lee();
    l.splice(+b.getAttribute('data-port-borra'), 1);
    escribe(l);
    pintaPort();
  });
  if (portB) portB.addEventListener('click', function () { try { localStorage.removeItem(PORT); } catch (e) { /* nada */ } pintaPort(); });
  window.addEventListener('storage', function (ev) { if (ev.key === PORT) pintaPort(); });

  /* El lugar (Ronda 9): entidad y municipio del padrón del INEGI, siempre «Municipio, Entidad» con su clave. El padrón se
     carga solo al elegir una entidad. La pregunta lleva la palabra «municipio» (o «alcaldía») para que el dictamen, que
     solo recibe la pregunta, encuentre el mismo lugar. */
  var padron = null, ultLugar = '', lugEst = $('svMostLugarEst');
  function lugarEst(t) {
    if (!lugEst) return;
    lugEst.hidden = !t;
    lugEst.textContent = t || '';
    if (lugar) lugar.setAttribute('aria-busy', t ? 'true' : 'false');
  }
  function traePadron() {
    if (window.AUDIT_MUNICIPIOS) return Promise.resolve(window.AUDIT_MUNICIPIOS);
    if (!padron) padron = new Promise(function (ok, mal) {
      var s = document.createElement('script'), v = /\?v=\w+/.exec((document.querySelector('script[src*="sv-mostrador.js"]') || {}).src || '');
      s.src = 'assets/auditor/js/municipios-efipem.js' + (v ? v[0] : '');
      s.onload = function () { ok(window.AUDIT_MUNICIPIOS); };
      s.onerror = mal;
      document.head.appendChild(s);
    });
    return padron;
  }
  function entDe(a) { return ENTS.filter(function (x) { return x[0] === a; })[0]; }
  function revisaLugar() {
    var e = entDe(selE.value);
    if (!e) return;
    var o = selM.options[selM.selectedIndex], mun = selM.value;
    var t = mun ? (e[0] === 'CDMX' ? 'Alcaldía ' : 'Municipio de ') + o.getAttribute('data-n') + ', ' + e[2] : e[2];
    /* El Semáforo Patrimonial (Ronda 25): la pregunta lo nombra y lleva el RFC o la razón social, si se escribió. */
    var d = D[sel.value];
    if (d && d.patri) {
      var rz = rfcIn ? rfcIn.value.trim() : '';
      t = 'Semáforo patrimonial: ' + t + (rz ? (/^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/i.test(rz) ? ' · RFC de la desarrolladora ' + rz.toUpperCase() : ' · desarrolladora: ' + rz) : '');
    }
    /* Ronda 66: el mismo lugar no se revisa dos veces seguidas, y mientras responde se dice. */
    var llave = sel.value + '|' + e[0] + '|' + mun + '|' + (rfcIn ? rfcIn.value.trim().toUpperCase() : '');
    if (llave === ultLugar && !res.hidden) return;
    ultLugar = llave;
    lugarEst('Revisando ' + (mun ? o.getAttribute('data-n') + ', ' : '') + e[2] + '…');
    calienta();
    revisa(t, '', true, { ent: e[0], mun: mun });
    if (res.hidden) { ultLugar = ''; lugarEst(''); }  // sin saldo, la revisión no salió
    else if (carga.hidden) setTimeout(function () { lugarEst(''); }, 900);
  }
  if (lugar) {
    selE.addEventListener('change', function () {
      var e = entDe(selE.value);
      selM.innerHTML = '<option value="">Toda la entidad</option>';
      selM.disabled = true;
      if (!e) { ultLugar = ''; lugarEst(''); return; }
      selM.innerHTML = '<option value="">Cargando los municipios de ' + esc(e[2]) + '…</option>';
      calienta();
      traePadron().then(function (MU) {
        if (entDe(selE.value) !== e) return;  // ya se eligió otra entidad
        var L = MU && MU.ent[e[0]] ? MU.ent[e[0]].lista : [];
        selM.innerHTML = '<option value="">Toda la entidad: ' + esc(e[2]) + '</option>' + L.map(function (r) {
          return '<option value="' + e[1] + r[0] + '" data-n="' + esc(r[1]) + '">' + esc(r[1] + ', ' + e[2] + ' · ' + e[1] + r[0]) + '</option>';
        }).join('');
        selM.disabled = false;
      }, function () { selM.innerHTML = '<option value="">Toda la entidad: ' + esc(e[2]) + '</option>'; selM.disabled = true; });
      revisaLugar();
    });
    selM.addEventListener('change', revisaLugar);
    if (rfcIn) rfcIn.addEventListener('change', function () { if (selE.value) revisaLugar(); });
  }

  sel.addEventListener('change', function () { pideH = ''; inclH = ''; limpia(); pinta(sel.value); anota(sel.value, ''); q.value = ''; q.focus(); calienta(); });
  /* Al mostrar intención (escribir o tocar un ejemplo), el motor empieza a cargar en segundo plano. */
  q.addEventListener('input', function () { if (q.value.length > 1) calienta(); });
  ej.addEventListener('pointerenter', calienta, true);
  form.addEventListener('submit', function (ev) { ev.preventDefault(); revisa(q.value); });
  caja.addEventListener('click', function (ev) {
    var c = ev.target.closest('.sv-most-chip');
    if (c && c.hasAttribute('data-otro')) { q.value = ''; q.focus(); return; }
    if (c) { revisa(c.getAttribute('data-q')); return; }
    var h = ev.target.closest('[data-herr]');
    if (h) { abreHerr(h.getAttribute('data-herr')); return; }
    if (ev.target.closest('.sv-most-app')) {
      /* Ronda 56: la aplicación principal del servicio también es una de sus herramientas. */
      var u = app.getAttribute('data-app'), pg = u.split('#')[0].split('?')[0];
      if (D[sel.value] && (D[sel.value].herr || []).some(function (x) { return x[0] === pg; })) {
        if (D[sel.value].pago && window.AvTokens && !window.AvTokens.cobra('servicio', sel.value + '|herr:' + pg)) return;
      }
      muestra(u);
    }
  });

  /* Al llegar: el servicio de ?s= (o el primero) y, si trae ?q=, ya revisando. */
  var ps = new URLSearchParams(location.search), pide = ps.get('s'), texto = ps.get('q') || '';
  var sid = D[pide] ? pide : (D[sel.value] ? sel.value : Object.keys(D)[0]);
  var hh = ps.get('h') || '';
  if (D[sid] && (D[sid].herr || []).some(function (x) { return x[0] === hh; })) { pideH = hh; if (ps.get('de') === 'inspector') inclH = hh; }
  pinta(sid);
  if (pideH && herrCaja) setTimeout(function () {
    var b = herrL.querySelector('[aria-current="true"]');
    if (b) { herrCaja.scrollIntoView({ block: 'center' }); try { b.focus({ preventScroll: true }); } catch (e) { b.focus(); } }
  }, 350);
  pintaPort();
  if (texto) revisa(texto, ps.get('abre') || '', false);
  else if (!pideH) setTimeout(function () { try { q.focus({ preventScroll: true }); } catch (e) { q.focus(); } }, 300);
})();
