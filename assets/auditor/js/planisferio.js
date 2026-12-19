/* Auditavisión · Planisferio (02-11-2026, pedido del autor).
   Las páginas llegan escritas por herramientas/planisferio.py, con sus
   cifras en JSON dentro de la página: aquí no se escribe ninguna cifra.
   Este archivo solo las mueve:
   1. los contadores (cifra anual ÷ 31,536,000 s: derivado, no dinero en
      tiempo real),
   2. el mapa: dimensiones, los tres presupuestos, colores, ficha y portal,
   3. en cada portal, el buscador y el orden de sus municipios. */
(function () {
  'use strict';

  var SEG = 31536000;
  // Cada tema del portal vive en su página (04-11-2026): planisferio-<clave>-<tema>.html.
  var TEMAS = ['ambiental', 'presupuestos', 'deuda', 'inversion', 'legislativa', 'judicial', 'salud', 'social', 'administracion', 'penal', 'electoral', 'vivienda', 'laboral', 'educacion', 'economia', 'leyes', 'dimensiones'];
  function sub(e, d) { return e.p.replace(/\.html$/, '-' + (d === 'financiera' ? 'presupuestos' : d) + '.html'); }
  (function () {
    // Una liga vieja a un tema del portal (planisferio-jal.html#deuda) lleva a su página.
    var h = location.hash.slice(1), m = location.pathname.match(/planisferio-([a-z]+)\.html$/);
    if (h === 'ritmo') h = 'presupuestos';
    if (m && TEMAS.indexOf(h) >= 0) location.replace('planisferio-' + m[1] + '-' + h + '.html');
  })();
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function num(v, d) { return v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  function mdp(v) { return v == null ? '—' : '$' + num(v, 1) + ' mdp'; }
  function chip(e, pend) {
    return '<span class="est-chip est-' + e + '"' + (pend ? ' data-pend="' + esc(pend) + '"' : '') + '>' + (e === 'derivado' ? 'auditada' : e) + '</span>';
  }
  function plano(t) { return String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }

  /* 1 · Los contadores ------------------------------------------------ */
  (function () {
    var cs = document.querySelectorAll('.pl-cont[data-anual]');
    if (!cs.length) return;
    var t0 = Date.now(), quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var items = Array.prototype.map.call(cs, function (c) {
      return { s: parseFloat(c.getAttribute('data-anual')) * 1e6 / SEG, n: c.querySelector('.pl-vivo') };
    });
    function paso() {
      var seg = (Date.now() - t0) / 1000;
      items.forEach(function (x) { if (x.n) x.n.textContent = '$' + num(Math.round(x.s * seg), 0); });
    }
    paso();
    setInterval(paso, quieto ? 1000 : 200);
  })();

  /* 2 · El mapa -------------------------------------------------------- */
  /* La barra de ubicación (Ronda 31): entidad y, si se quiere, municipio, directo a su portal. El padrón del INEGI se
     carga solo al elegir la entidad; el municipio va siempre «Municipio, Entidad · clave», para no confundir homónimos. */
  (function () {
    var f = document.getElementById('plUbica');
    if (!f) return;
    var selE = document.getElementById('plUbEnt'), selM = document.getElementById('plUbMun'), ir = document.getElementById('plUbIr'), padron = null;
    var TODOS = '<option value="">Todo el estado</option>';
    function trae() {
      if (window.AUDIT_MUNICIPIOS) return Promise.resolve(window.AUDIT_MUNICIPIOS);
      if (!padron) padron = new Promise(function (ok, mal) {
        var s = document.createElement('script'), v = /\?v=\w+/.exec((document.querySelector('script[src*="planisferio.js"]') || {}).src || '');
        s.src = 'assets/auditor/js/municipios-efipem.js' + (v ? v[0] : '');
        s.onload = function () { ok(window.AUDIT_MUNICIPIOS); };
        s.onerror = function () { padron = null; mal(); };
        document.head.appendChild(s);
      });
      return padron;
    }
    selE.addEventListener('change', function () {
      var a = selE.value, o = selE.options[selE.selectedIndex];
      selM.innerHTML = TODOS;
      selM.disabled = true;
      ir.disabled = !a;
      if (!a || o.getAttribute('data-mm') !== '1') return;
      trae().then(function (MU) {
        if (selE.value !== a) return;
        var E = MU && MU.ent[a], L = E ? E.lista : [];
        selM.innerHTML = TODOS + L.map(function (r) {
          return '<option value="' + esc(r[0]) + '">' + esc(r[1] + ', ' + o.textContent + ' · ' + E.cve + r[0]) + '</option>';
        }).join('');
        selM.disabled = !L.length;
      }, function () { selM.disabled = true; });
    });
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var o = selE.options[selE.selectedIndex], p = o && o.getAttribute('data-p');
      if (!selE.value || !p) { selE.focus(); return; }
      location.href = p + (selM.value ? '?mun=' + encodeURIComponent(selM.value) + '#mapa-municipios' : '');
    });
  })();
  (function () {
    var nodo = document.getElementById('plDatos');
    if (!nodo) return;
    /* Los datos del mapa viven en su propio archivo (assets/auditor/data/planisferio-datos.json,
       versionado por su huella): el HTML queda ligero y el navegador los guarda aparte. */
    var src = nodo.getAttribute('data-src');
    if (src) {
      fetch(src).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(arranca, function () {
        var f = document.getElementById('plFicha');
        if (f) f.innerHTML = '<p class="pl-ficha-vacia"><b>No se pudieron cargar las cifras del mapa.</b> Revisa tu conexión y vuelve a abrir la página; cada entidad se abre también desde «Las 32 entidades».</p>';
      });
    } else {
      var D0;
      try { D0 = JSON.parse(nodo.textContent); } catch (e) { return; }
      arranca(D0);
    }
    function arranca(D) {
    var PAL = {
      oro: ['#fbf3dc', '#f0d98f', '#d9b34f', '#a8801f', '#6b4f0c'],
      azul: ['#e3ecf8', '#b4c9ea', '#6f95d2', '#2f5fa8', '#0b2a63'],
      verde: ['#e4f3e8', '#b3dcbd', '#6dba82', '#2e8a4c', '#0f5128'],
      rojo: ['#fbe5e2', '#f2b3aa', '#e06f60', '#b3261e', '#6e1510'],
      cafe: ['#f5ecdc', '#e3c99b', '#c49a5c', '#8f6334', '#4e3318'],
      naranja: ['#fdeedd', '#fbc995', '#f39a4a', '#d2661a', '#8a3a0a'],
      rosa: ['#fbe8f3', '#f3b9db', '#e07bb5', '#b8327f', '#6e0f47']
    };
    var porA = {}, lente = D.lentes[0], sel = null, dimP = lente.dim, ultima = {};
    function fmt(v, l) {
      l = l || lente;
      if (v == null) return '—';
      if (l.fmt === 'pct') return num(v, 1) + '%';
      if (l.fmt === 'pct2') return num(v, 2) + '%';
      if (l.fmt === 'pesos') return '$' + num(v, 0);
      if (l.fmt === 'n') return num(v, 0);
      if (l.fmt === 'mbd') return num(v, 0) + ' mil b/d';
      if (l.fmt === 'mbd1') return num(v, 1) + ' mil b/d';
      if (l.fmt === 'ha') return num(v, 0) + ' ha';
      if (l.fmt === 'hm3') return num(v, 1) + ' hm³';
      if (l.fmt === 't') return num(v, 0) + ' t';
      if (l.fmt === 'dec2') return num(v, 2);
      if (l.fmt === 'dec3') return num(v, 3);
      if (l.fmt === 'dec1') return num(v, 1);
      return mdp(v);
    }
    D.e.forEach(function (e) { porA[e.a] = e; });
    var paths = document.querySelectorAll('.pl-edo');
    var ficha = document.getElementById('plFicha'), aviso = document.getElementById('plDimAviso');

    function cortes() {
      /* Un conteo chico (las obras con alerta ambiental, de 0 a 3) va por número, no por quintiles. */
      if (lente.cortes) return lente.cortes;
      var v = D.e.map(function (e) { return e[lente.id]; }).filter(function (x) { return x != null; }).sort(function (a, b) { return a - b; });
      return [1, 2, 3, 4].map(function (k) { return v[Math.round(k * v.length / 5)]; });
    }
    function clase(v, c) {
      if (v == null) return -1;
      var i = 0;
      while (i < 4 && v >= c[i]) i++;
      return i;
    }
    /* Las refinerías se marcan con un punto en el centro de su entidad (no en
       el sitio exacto); el punto se toca igual que la entidad. */
    var svg = document.querySelector('.pl-svg'), marcas = null;
    function marca() {
      if (!svg) return;
      if (!marcas) {
        marcas = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        marcas.setAttribute('class', 'pl-marcas');
        Array.prototype.forEach.call(paths, function (p) {
          var e = porA[p.getAttribute('data-a')];
          if (!e || !e.ref) return;
          /* El centro del recuadro puede caer fuera de una entidad curva
             (Veracruz): se busca el punto más cercano a él que sí esté dentro. */
          var b = p.getBBox(), c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
          var cx = b.x + b.width / 2, cy = b.y + b.height / 2, mejor = null;
          if (p.isPointInFill && svg.createSVGPoint) {
            var pt = svg.createSVGPoint();
            for (var i = 0; i <= 20; i++) for (var j = 0; j <= 20; j++) {
              pt.x = b.x + b.width * i / 20; pt.y = b.y + b.height * j / 20;
              var dd = (pt.x - cx) * (pt.x - cx) + (pt.y - cy) * (pt.y - cy);
              if ((!mejor || dd < mejor[2]) && p.isPointInFill(pt)) mejor = [pt.x, pt.y, dd];
            }
          }
          if (mejor) { cx = mejor[0]; cy = mejor[1]; }
          c.setAttribute('cx', cx.toFixed(1));
          c.setAttribute('cy', cy.toFixed(1));
          c.setAttribute('r', '7');
          c.setAttribute('class', 'pl-ind');
          c.setAttribute('tabindex', '0');
          c.setAttribute('role', 'button');
          c.setAttribute('aria-label', e.ref.n + ', ' + e.n + ': ' + num(e.ref.jun, 0) + ' mil barriles diarios en junio de 2026');
          var t = document.createElementNS('http://www.w3.org/2000/svg', 'title');
          t.textContent = e.ref.n + ' · ' + e.ref.sede;
          c.appendChild(t);
          c.addEventListener('click', function () { elige(e.a, true); });
          c.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); elige(e.a, true); } });
          marcas.appendChild(c);
        });
        svg.appendChild(marcas);
      }
      marcas.style.display = dimP === 'ambiental' && /^ref/.test(lente.id) ? '' : 'none';
    }
    function pinta() {
      marca();
      var c = cortes(), pal = PAL[lente.pal];
      Array.prototype.forEach.call(paths, function (p) {
        var e = porA[p.getAttribute('data-a')], k = e ? clase(e[lente.id], c) : -1;
        p.style.fill = k < 0 ? '#d5dae3' : pal[k];
        p.classList.toggle('sel', !!sel && sel.a === p.getAttribute('data-a'));
        if (e) p.setAttribute('aria-label', e.n + ': ' + (e[lente.id] == null ? (lente.falta ? lente.falta.gris : 'sin cifra') : fmt(e[lente.id])) + '. Toca para ver su ficha.');
      });
      var lim = [null].concat(c).concat([null]);
      document.getElementById('plLeyenda').innerHTML = '<span class="pl-ley-tit">' + esc(lente.nom) + ' (' + lente.anio + ')</span><span class="pl-ley-cls">' +
        pal.map(function (col, i) {
          /* Con cortes fijos de uno en uno (un conteo), cada color es un número. */
          var uno = lente.cortes && lim[2] - lim[1] === 1;
          var t = i === 0 ? (uno ? 'ninguna' : 'menos de ' + fmt(lim[1])) : i === 4 ? fmt(lim[4]) + ' o más' : uno ? fmt(lim[i]) : fmt(lim[i]) + ' a ' + fmt(lim[i + 1]);
          return '<span><i style="background:' + col + '"></i>' + t + '</span>';
        }).join('') + (lente.falta && lente.falta.a.length ? '<span><i style="background:#d5dae3"></i>' + esc(lente.falta.gris) + '</span>' : '') + '</span>';
      document.getElementById('plQue').textContent = lente.que;
      document.getElementById('plFuente').innerHTML = lente.fuente;
      var f = lente.falta;
      document.getElementById('plFalta').innerHTML = f && f.a.length ? (f.pend ? 'Sin cifra: ' + f.a.map(function (a) { return esc(porA[a].n); }).join(', ') + ' ' + chip('pendiente', f.pend) + '. ' : '') + esc(f.txt) : '';
      /* «Cómo leerla» y «Lo que este mapa no dice» abren en la ventana lateral
         (apartados.js, button[data-cajon]): solo se ven los de la dimensión elegida. */
      /* Lo de una sola dimensión (los contadores, «Cuánto dinero es» y «Los 16 orígenes» son de la financiera) se ve solo en ella. */
      Array.prototype.forEach.call(document.querySelectorAll('.pl-cajones [data-dim], .pl-solo-dim[data-dim]'), function (b) { b.hidden = b.getAttribute('data-dim') !== dimP; });
      rank();
      puente();
      guarda();
    }
    /* Mejoras del 11-11-2026: el orden de la lente (los cinco de arriba y los cinco de abajo, con la mediana),
       el lugar de la entidad elegida, la dirección que guarda la vista y el puente a Servicios.
       El orden es el de la cifra de la lente: nunca se dice como calificación. No agrega cifras. */
    function orden() {
      return D.e.filter(function (e) { return e[lente.id] != null; }).sort(function (a, b) { return b[lente.id] - a[lente.id]; });
    }
    function lugar(e) {
      var v = e[lente.id];
      if (v == null) return null;
      var o = orden(), may = 0, ig = 0;
      o.forEach(function (x) { if (x[lente.id] > v) may++; else if (x[lente.id] === v) ig++; });
      return { n: may + 1, de: o.length, emp: ig - 1 };
    }
    function rank() {
      var c = document.getElementById('plRank');
      if (!c) return;
      var o = orden(), n = o.length, id = lente.id;
      /* Con menos de tres cifras, o con un empate justo en el corte de los cinco, no hay orden que sostener. */
      if (n < 3 || (n > 10 && (o[4][id] === o[5][id] || o[n - 5][id] === o[n - 6][id]))) { c.hidden = true; c.innerHTML = ''; return; }
      var item = function (e, i) {
        return '<li><button type="button" class="pl-rank-b' + (sel && sel.a === e.a ? ' sel' : '') + '" data-a="' + esc(e.a) + '" aria-label="' + esc(e.n) + ', lugar ' + (i + 1) + ': ' + esc(fmt(e[id])) + '">' +
          '<span class="pl-rank-n">' + (i + 1) + '</span><span class="pl-rank-e">' + esc(e.n) + '</span><b class="num-tabular">' + esc(fmt(e[id])) + '</b></button></li>';
      };
      var lista = function (tit, xs, desde) {
        return '<div class="pl-rank-col"><h4>' + tit + '</h4><ol>' + xs.map(function (e, i) { return item(e, desde + i); }).join('') + '</ol></div>';
      };
      var med = n % 2 ? 'La de en medio de las ' + n + ' entidades con cifra: <b class="num-tabular">' + esc(fmt(o[(n - 1) / 2][id])) + '</b>'
        : 'Las dos de en medio de las ' + n + ' entidades con cifra: <b class="num-tabular">' + esc(fmt(o[n / 2][id])) + '</b> y <b class="num-tabular">' + esc(fmt(o[n / 2 - 1][id])) + '</b>';
      c.innerHTML = '<h3 class="pl-rank-tit">📊 El orden de esta lente: ' + esc(lente.nom) + ' (' + esc(lente.anio) + ')</h3><div class="pl-rank-rej">' +
        (n <= 10 ? lista('Las ' + n + ' entidades con cifra, de la más alta a la más baja', o, 0)
          : lista('Las 5 con la cifra más alta', o.slice(0, 5), 0) + lista('Las 5 con la cifra más baja', o.slice(n - 5), n - 5)) +
        '</div><p class="pl-rank-nota">' + med + '. El orden es el de la cifra de esta lente, no una calificación: lee «Cómo leer esta dimensión» antes de comparar.</p>';
      c.hidden = false;
    }
    function puente() {
      var p = document.getElementById('plPuente');
      if (!p) return;
      var pen = dimP === 'penal';
      p.innerHTML = '<div class="pl-puente-t"><p class="pl-puente-e">Servicio de Auditavisión</p>' + (pen
        ? '<p class="pl-puente-h">🛡️ ¿Vas a pagarle o a firmarle a un proveedor o a un cliente?</p><p class="pl-puente-d">Revísalo antes contra los documentos públicos. Recibes señales para revisar, cada una con su fuente; la decisión sigue siendo tuya.</p></div>' +
          '<div class="pl-puente-a"><a class="pl-puente-b" href="servicios-fraude-y-lavado.html#riesgo">Prevención de fraude y de lavado ➔</a>'
        : '<p class="pl-puente-h">🧾 ¿Necesitas lo de ' + (sel ? esc(sel.n) : 'tu estado o tu municipio') + ' en un solo documento?</p><p class="pl-puente-d">La Radiografía reúne lo que los documentos públicos dicen de su gobierno: cada cifra con su documento y su etiqueta, y lo que falta, con el nombre de quien lo debe.</p></div>' +
          '<div class="pl-puente-a"><a class="pl-puente-b" href="servicios-catalogo.html#sv-radiografia">Ver la Radiografía ➔</a>') +
        '<a class="pl-puente-o" href="servicios.html">Todos los servicios</a></div>';
    }
    var listo = false;
    function guarda() {
      if (!listo || !abierta || !history.replaceState) return;
      try { history.replaceState(null, '', location.pathname + '?d=' + dimP + '&l=' + lente.id + (sel ? '&e=' + encodeURIComponent(sel.a) : '') + location.hash); } catch (err) { /* sin historial, la vista sigue igual */ }
    }
    function suelta() {
      sel = null;
      pinta();
      ficha.innerHTML = VACIA;
    }
    var VACIA = '<p class="pl-ficha-vacia"><b>Toca una entidad.</b> Verás sus cifras de la dimensión que elegiste y la puerta a su portal, con sus municipios.</p>';
    function fila(nom, v, est, anio, pend, id) {
      return '<dt' + (id ? ' data-l="' + id + '"' : '') + '>' + nom + ' · ' + anio + '</dt><dd>' + (v == null ? 'Sin cifra ' + chip('pendiente', pend) : '<b class="num-tabular">' + mdp(v) + '</b> ' + chip(est)) + '</dd>';
    }
    function lenteDe(id) { return D.lentes.filter(function (l) { return l.id === id; })[0]; }
    function deuda(e, fijo) {
      var med = e.ild != null, d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd>' + (e[id] == null ? esc(l.falta.gris) : '<b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est)) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Su deuda al cierre de 2025 · Sistema de Alertas</p>' +
        '<dl class="pl-ficha-dl">' + d('deuda', 'Lo que debe') + d('dpc', 'Por habitante') + d('ild', 'Deuda ÷ ingresos libres') +
        d('sd', 'Lo que se va en pagarla') + d('ocp', 'Deudas de corto plazo') +
        '<dt>Semáforo de Hacienda</dt><dd>' + esc(e.sem) + ' ' + chip('oficial') + '</dd></dl>' +
        (med ? '' : '<p class="pl-ficha-mun">' + esc(lenteDe('ild').falta.txt) + '</p>') +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'deuda')) + '">Ver su deuda en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* La inversión: la obra directa y lo de sus organismos van separadas
       (no se suman), y lo que dejó la ASF. */
    function inversion(e, fijo) {
      var d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd>' + (e[id] == null ? 'Sin cifra ' + chip('pendiente', l.falta && l.falta.pend) : '<b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est)) + '</dd>';
      };
      var mas = e.inv != null && e.invt > e.inv;
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">La obra de su gobierno en 2024 · INEGI y ASF</p>' +
        '<dl class="pl-ficha-dl">' + d('inv', 'Obra que hizo el estado') + d('invp', 'De cada $100 de su egreso') + d('invt', 'A sus organismos de obra') +
        '<dt>Por aclarar ante la ASF</dt><dd><b class="num-tabular">' + mdp(e.asf) + '</b> · ' + e.aud + ' auditorías ' + chip('oficial') + '</dd></dl>' +
        (mas ? '<p class="pl-ficha-mun">Les pasó a sus organismos más que la obra que hizo él mismo: las dos cifras no se suman.</p>' : '') +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'inversion')) + '">Ver su inversión en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su congreso: lo que gastó, cuántos lo integran, por curul y la
       referencia contra el tope del 0.70 % (art. 116, fr. II). */
    function legislativa(e, fijo) {
      var d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd>' + (e[id] == null ? 'Sin cifra ' + chip('pendiente', l.falta && l.falta.pend) : '<b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est)) + '</dd>';
      };
      ficha.innerHTML = '<h3>Congreso de ' + esc(e.n) + '</h3><p class="pl-ficha-sub">Su gasto de 2024 · censo de los congresos del INEGI</p>' +
        '<dl class="pl-ficha-dl">' + d('leg', 'Lo que gastó') + d('legn', 'Personas legisladoras') + d('legx', 'Por curul') + d('legp', 'Frente al tope del 0.70 %') + '</dl>' +
        (e.legp != null && e.legp > 0.70 ? '<p class="pl-ficha-mun">Arriba del 0.70 % como referencia: el tope es de 2026 y su gasto, de 2024; no es un incumplimiento.</p>' : '') +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'legislativa')) + '">Ver su congreso en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su Poder Judicial: dos sectores evaluados (productividad local y federal +
       presupuesto, ritmo por segundo y gasto por asunto; CNIJF-E 2025 y DGEJ 2025). */
    function judicial(e, fijo) {
      var d = function (id, nom, extra) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + (extra || '') + '</dd>';
      };
      var seg = Math.round(e.jud * 1e6 / SEG), c = e.jdfC || {};
      var prod = '<p class="pl-ficha-sub">📊 Productividad · Poder Judicial estatal (2024)</p><dl class="pl-ficha-dl">' +
        '<dt>Le entraron · concluyó</dt><dd><b class="num-tabular">' + num(e.judi, 0) + ' · ' + num(e.judk, 0) + '</b> ' + chip('oficial') + '</dd>' +
        d('judc', 'Concluyó de cada 100') +
        d('judx', 'Concluidos por juzgador(a)', ' · ' + num(e.judj, 0) + ' juzgadores') +
        d('judr', 'Causas penales pendientes') + '</dl>';
      var fed = '<p class="pl-ficha-sub">⚖️ Justicia federal · ' + esc(c.ord || '') + ' Circuito (2025)</p><dl class="pl-ficha-dl">' +
        d('jdfL', 'Litigiosidad (por 100 mil hab.)') +
        d('jdfD', 'Duración amparo indirecto', c.tcd != null ? ' · directo ' + num(c.tcd, 1) + ' d' : '') +
        (c.jdt != null ? '<dt>Salen por cada 100 · JD y TCC</dt><dd><b class="num-tabular">' + num(c.jdt * 100, 1) + '% · ' + num(c.tct * 100, 1) + '%</b> ' + chip('derivado') + '</dd>' : '') + '</dl>';
      var pres = '<p class="pl-ficha-sub">⏱️ Presupuesto, ritmo y gasto por asunto</p><dl class="pl-ficha-dl">' +
        d('jud', 'Presupuesto ejercido (2024)', ' · <b class="num-tabular">$' + num(seg, 0) + '/s</b> ' + chip('derivado')) +
        d('juda', 'Presupuesto ÷ asunto concluido') +
        (c.pag != null ? '<dt>Pagos en su Circuito Federal (2T 2026)</dt><dd><b class="num-tabular">' + mdp(c.pag) + '</b> ' + chip('oficial') + '</dd>' : '') + '</dl>';
      ficha.innerHTML = '<h3>Poder Judicial · ' + esc(e.n) + '</h3>' +
        (/^jdf/.test(lente.id) ? fed + prod + pres : /^jud(a)?$/.test(lente.id) ? pres + prod + fed : prod + fed + pres) +
        '<p class="pl-ficha-mun pl-ficha-gen">Concluir de cada 100 no es el rezago, y el dinero por asunto no es lo que cuesta un juicio.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'judicial')) + '">Ver los dos sectores y su reloj en vivo en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su salud pública: el IMSS con su Memoria Estadística 2025 (por OOAD) y el
       ISSSTE con su Anuario Estadístico 2025 y el registro de la DGIS; las fuentes no se mezclan. */
    function salud(e, fijo) {
      var s = e.sal, d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + '</dd>';
      };
      var imss = '<p class="pl-ficha-sub">🩺 El IMSS · Memoria Estadística 2025</p><dl class="pl-ficha-dl">' + d('imA', 'Personas adscritas') +
        '<dt>Consultas</dt><dd><b class="num-tabular">' + num(s.con, 0) + '</b> ' + chip('oficial') + '</dd>' +
        d('imX', 'Por persona adscrita') + d('imQ', 'Cirugías') + d('imK', 'Camas por cada mil adscritos') + '</dl>' +
        (s.oo.length ? '<p class="pl-ficha-mun">Suma de sus dos OOAD: ' + esc(s.oo.join(' y ')) + '.</p>' : '');
      var iss = '<p class="pl-ficha-sub">📋 El ISSSTE · Anuario Estadístico 2025</p><dl class="pl-ficha-dl">' + d('iaD', 'Derechohabientes') +
        '<dt>Consultas externas</dt><dd><b class="num-tabular">' + num(s.ic2, 0) + '</b> ' + chip('oficial') + '</dd>' +
        d('iaX', 'Por derechohabiente') + d('iaQ', 'Cirugías') +
        '<dt>Urgencias</dt><dd><b class="num-tabular">' + num(s.iur, 0) + '</b> ' + chip('oficial') + '</dd></dl>' +
        '<p class="pl-ficha-sub">🏥 El ISSSTE · registro de la DGIS 2025</p><dl class="pl-ficha-dl">' + d('isM', 'Médicos') + d('isK', 'Camas de hospital') + d('isU', 'Unidades') +
        '<dt>Médicos del IMSS, mismo registro</dt><dd><b class="num-tabular">' + num(e.imM, 0) + '</b> ' + chip('oficial') + '</dd></dl>';
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3>' + (/^i[sa]/.test(lente.id) ? iss + imss : imss + iss) +
        '<p class="pl-ficha-mun pl-ficha-gen">Cuentan cuánto se hizo y con qué, no cuánto se esperó ni si alcanzó.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'salud')) + '">Ver su salud pública en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su administración pública (administracion_publica.py): lo que su gobierno reportó al censo del INEGI, lo que ejercieron sus municipios y lo que la ASF dejó por aclarar. */
    function administracion(e, fijo) {
      var u = e.apu, d = function (id, nom, extra) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + (extra || '') + '</dd>';
      };
      var est = '<p class="pl-ficha-sub">🏢 Su gobierno · censo del INEGI 2025</p><dl class="pl-ficha-dl">' + d('apP', 'Personal') + d('apK', 'Por cada mil habitantes') +
        '<dt>Personas titulares</dt><dd><b class="num-tabular">' + num(u.tit, 0) + '</b> ' + chip('oficial') + '</dd>' + d('apX', 'Lo que ejerció en 2024') +
        d('apD', 'Contratos por adjudicación directa', ' · de ' + num(u.con, 0)) +
        d('apG', 'ASF · por aclarar', ' · ' + num(u.ga, 0) + ' auditorías') + '</dl>';
      var mun = '<p class="pl-ficha-sub">🏘️ Sus ' + (e.a === 'CDMX' ? 'alcaldías' : 'municipios') + '</p><dl class="pl-ficha-dl">' + d('apM', 'Lo que ejercieron en 2024') +
        d('apA', 'ASF · por aclarar', ' · ' + num(u.ma, 0) + ' auditorías') + '</dl>';
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3>' + (/^ap[MA]$/.test(lente.id) ? mun + est : est + mun) +
        '<p class="pl-ficha-mun pl-ficha-gen">Lo del INEGI es lo que cada gobierno contestó a su censo; un monto por aclarar no es un desfalco comprobado.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'administracion')) + '">Ver su administración pública en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Sus recursos naturales: sus acuíferos (CONAGUA, DOF 09-11-2023, corte 2022), sus incendios (CONAFOR, cierre 2025), sus concesiones mineras (DGM, marzo de 2024) y su
       refinería de PEMEX, si tiene (Segundo Informe 2026, Anuario 2024 y estados
       financieros de PEMEX 2025). */
    function mdps(v) { return v == null ? 'no figura en la nota' : '<b class="num-tabular">' + (v < 0 ? '−' : '+') + '$' + num(Math.abs(v), 1) + ' mdp</b> ' + chip('oficial'); }
    var PROD = { mayor: 'Una de las diez que dan el 94.9 % de la producción minera', menor: 'Entre las 17 que dan el 5.2 % de la producción minera' };
    function ambiental(e, fijo) {
      var obrL = lente.id === 'obr', obra = '<p class="pl-ficha-sub">🚧 Obras con alerta ambiental · conteo nuestro</p><dl class="pl-ficha-dl">' +
        '<dt data-l="obr">Proyectos del mapa ambiental que la tocan</dt><dd><b class="num-tabular">' + num(e.obr, 0) + '</b> ' + chip('derivado') +
        (e.obr ? ' · ' + e.obp + ' con dinero público, ' + e.obv + (e.obv === 1 ? ' privado' : ' privados') : '') + '</dd></dl>' +
        (e.obr ? '<a class="pl-ficha-ir" href="datos-ambiente-megaobras.html?e=' + encodeURIComponent(e.a) + '#abMapaObras">Verlas en el mapa ambiental de megaobras ➔</a>' : '') +
        '<p class="pl-ficha-mun">Es un conteo, no un monto ni una calificación: una obra que cruza cinco estados cuenta en los cinco.</p>';
      var r = e.ref, m = e.min, w = e.acu, z = e.inc, b = e.sf, refL = /^ref/.test(lente.id), minL = /^min/.test(lente.id), incL = /^inc|^sf/.test(lente.id), q = e.pe, peL = /^pe/.test(lente.id);
      var sg = function (v) { return (v > 0 ? '+' : v < 0 ? '−' : '') + num(Math.abs(v), 1) + '%'; };
      var pesc = q ? (e.peT != null ?
        '<p class="pl-ficha-sub">🐟 Su pesca y su acuacultura · 2025</p><dl class="pl-ficha-dl">' +
        '<dt data-l="peT">Toneladas en peso vivo</dt><dd><b class="num-tabular">' + num(e.peT, 0) + ' t</b> ' + chip('oficial') + ' · lugar ' + q.lt + '</dd>' +
        '<dt data-l="peV">Su valor, a precio de playa</dt><dd><b class="num-tabular">' + mdp(e.peV) + '</b> ' + chip('oficial') + ' · lugar ' + q.lv + '</dd>' +
        '<dt>De cultivo, de cada 100 t</dt><dd><b class="num-tabular">' + num(q.pacu, 1) + '</b> ' + chip('derivado') + '</dd>' +
        '<dt>Contra 2024</dt><dd>toneladas ' + sg(q.ct) + ' · valor ' + sg(q.cv) + ' ' + chip('derivado') + '</dd></dl>' +
        '<p class="pl-ficha-mun">Es lo que se declaró en los avisos de arribo y de cosecha, no todo lo que se pescó, y no dice si las especies aguantan.</p>' :
        '<p class="pl-ficha-sub">🐟 No registró pesca ni acuacultura en 2025</p><p class="pl-ficha-mun">En 2024 registró ' + num(q.t24, 0) + ' t. No registrar no es lo mismo que no tener pesca.</p>') : '';
      var agua = w ?
        '<p class="pl-ficha-sub">💧 Sus acuíferos · corte dic 2022</p><dl class="pl-ficha-dl">' +
        '<dt data-l="acuP">Sin agua para concesionar</dt><dd><b class="num-tabular">' + w.sin + ' de ' + w.n + '</b> ' + chip('oficial') + ' · ' + num(e.acuP, 1) + '% ' + chip('derivado') + '</dd>' +
        '<dt data-l="acuD">Suma de sus déficits</dt><dd>' + (e.acuD > 0 ? '<b class="num-tabular">' + num(e.acuD, 1) + ' hm³</b> al año ' + chip('derivado') + ' · lugar ' + w.lug : 'ninguno en déficit') + '</dd>' +
        (w.s27.length ? '<dt>Sobreexplotados medidos con pozos</dt><dd>' + esc(w.s27.join(', ')) + ' ' + chip('oficial') + '</dd>' : '') + '</dl>' +
        '<p class="pl-ficha-mun">La disponibilidad es el agua que aún se puede concesionar, no la que queda, y no mide su calidad.</p>' : '';
      var fuego = z ?
        '<p class="pl-ficha-sub">' + (/^sf/.test(lente.id) ? '🌲 Sus bosques y sus incendios forestales' : '🔥 Sus incendios forestales · 2025') + '</p><dl class="pl-ficha-dl">' +
        '<dt data-l="incH">Superficie afectada</dt><dd><b class="num-tabular">' + num(e.incH, 0) + ' ha</b> ' + chip('oficial') + ' · lugar ' + z.lh + ' de 32</dd>' +
        '<dt data-l="incN">Incendios</dt><dd><b class="num-tabular">' + num(e.incN, 0) + '</b> ' + chip('oficial') + ' · lugar ' + z.ln + ' de 32</dd>' +
        '<dt>De árboles, de cada 100 ha</dt><dd><b class="num-tabular">' + num(z.parb, 1) + '</b> ' + chip('derivado') + '</dd>' +
        '<dt>Contra 2024</dt><dd>' + (z.cam > 0 ? '+' : z.cam < 0 ? '−' : '') + num(Math.abs(z.cam), 1) + '% ' + chip('derivado') + '</dd>' +
        (b ? '<dt data-l="sfT">Su superficie forestal · mapa de 2018</dt><dd><b class="num-tabular">' + num(e.sfT, 0) + ' ha</b> ' + chip('oficial') + ' · lugar ' + b.lug + ' de 32</dd>' +
        '<dt data-l="incP">Lo afectado, de cada 100 ha forestales</dt><dd><b class="num-tabular">' + (e.incP >= 0.05 ? num(e.incP, 1) : 'menos de 0.1') + '</b> ' + chip('derivado') + ' · lugar ' + b.lq + ' de 32</dd>' : '') + '</dl>' +
        '<p class="pl-ficha-mun">Superficie afectada no es bosque perdido: la mayor parte del fuego corre por pasto y matorral, y «forestal» incluye el matorral.</p>' : '';
      var minas = m ?
        '<p class="pl-ficha-sub">⛏️ Concesiones mineras · marzo 2024</p><dl class="pl-ficha-dl">' +
        '<dt data-l="minT">Títulos vigentes</dt><dd><b class="num-tabular">' + num(e.minT, 0) + '</b> ' + chip('oficial') + ' · lugar ' + m.lug + ' de 30</dd>' +
        '<dt data-l="minH">Hectáreas que amparan</dt><dd><b class="num-tabular">' + num(e.minH, 0) + ' ha</b> ' + chip('oficial') + '</dd>' +
        (m.t26 != null ? '<dt>Al 30 de junio de 2026</dt><dd><b class="num-tabular">' + num(m.t26, 0) + '</b> ' + chip('oficial') + '</dd>' : '') + '</dl>' +
        '<p class="pl-ficha-mun">' + (PROD[m.prod] || 'No aparece entre las entidades con producción minera: tener concesiones no es tener minas trabajando') + '.</p>' :
        '<p class="pl-ficha-sub">⛏️ No figura en el cuadro de concesiones mineras</p>';
      var refi = r ?
        '<p class="pl-ficha-sub">🛢️ ' + esc(r.n) + ' · ' + esc(r.sede) + '</p><dl class="pl-ficha-dl">' +
        '<dt data-l="refj">Crudo procesado · junio 2026</dt><dd><b class="num-tabular">' + num(r.jun, 0) + ' mil b/d</b> ' + chip('oficial') + ' · lugar ' + r.lug + ' de 7</dd>' +
        '<dt data-l="refp">Promedio sep-25 a jun-26</dt><dd><b class="num-tabular">' + num(r.prom, 1) + ' mil b/d</b> ' + chip('derivado') + '</dd>' +
        '<dt data-l="refu">Capacidad · uso promedio</dt><dd><b class="num-tabular">' + num(r.cap, 0) + ' mil b/d · ' + num(r.uso, 1) + '%</b> ' + chip('derivado') + '</dd>' +
        '<dt>Valor ganado o perdido en libros · 2025</dt><dd>' + (r.id === 'olmeca' ? 'es de una filial y PEMEX la arrienda' : mdps(r.d25)) + '</dd></dl>' +
        '<p class="pl-ficha-mun">Procesar no es producir gasolina, y el valor en libros es una estimación, no dinero que salió de la caja.</p>' :
        '<p class="pl-ficha-sub">🛢️ Sin refinería de PEMEX</p>';
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3>' + (obrL ? obra + agua + fuego + pesc + minas + refi : refL ? refi + agua + fuego + pesc + minas : minL ? minas + agua + fuego + pesc + refi : incL ? fuego + agua + pesc + minas + refi : peL ? pesc + agua + fuego + minas + refi : agua + fuego + pesc + minas + refi) +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'ambiental')) + '">Ver sus recursos naturales en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su pobreza (dimension_social.py): la medición del INEGI 2024 y lo que le
       aporta la Federación por persona en pobreza. */
    function social(e, fijo) {
      var s = e.soc, d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">🫂 Pobreza multidimensional 2024 · INEGI</p><dl class="pl-ficha-dl">' +
        d('soP', 'Población en pobreza') + d('soN', 'Personas en pobreza') +
        d('soT', 'Población (Censo 2020)') +
        '<dt>Moderada · extrema</dt><dd><b class="num-tabular">' + num(s.m, 1) + '% · ' + num(e.soX, 1) + '%</b> ' + chip('oficial') + '</dd>' +
        d('soI', 'Ingreso bajo la línea de pobreza') + d('soS', 'Sin seguridad social') + d('soA', 'Sin acceso a servicios de salud') + d('soR', 'Rezago educativo') +
        '<dt>Vivienda · servicios · alimentación</dt><dd><b class="num-tabular">' + num(s.v, 1) + '% · ' + num(s.b, 1) + '% · ' + num(s.al, 1) + '%</b> ' + chip('oficial') + '</dd>' +
        d('soQ', 'Aportaciones 2026 por persona en pobreza') + '</dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">La pobreza la mide el INEGI en los hogares: no es la calificación de un gobierno.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'social')) + '">Ver su pobreza en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Su fraude y su cifra oculta (dimension_penal.py): la ENVIPE 2026 del INEGI. */
    function penal(e, fijo) {
      var p = e.pen, lf = lenteDe('pnF'), lo = lenteDe('pnO');
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">🚨 Encuesta de victimización 2026 · INEGI · datos de 2025</p><dl class="pl-ficha-dl">' +
        '<dt data-l="pnF">Fraudes por cada 100 mil habitantes</dt><dd>' + (e.pnF == null ? esc(lf.falta.gris) + ' ' + chip('pendiente', lf.falta.pend) : '<b class="num-tabular">' + fmt(e.pnF, lf) + '</b> ' + chip('oficial')) + '</dd>' +
        '<dt data-l="pnO">Cifra oculta</dt><dd><b class="num-tabular">' + fmt(e.pnO, lo) + '</b> ' + chip('oficial') + '</dd>' +
        '<dt data-l="pnN">Carpetas por fraude en su fiscalía</dt><dd><b class="num-tabular">' + fmt(e.pnN, lenteDe('pnN')) + '</b> ' + chip('oficial') +
          ' <small>' + fmt(e.pnC, lenteDe('pnC')) + ' por cada 100 mil habitantes</small> ' + chip('derivado') + '</dd>' +
        (p.d ? '<dt>El delito que destaca su ficha</dt><dd>' + esc(p.d) + '</dd>' : '') + '</dl>' +
        (p.t ? '<p class="pl-ficha-mun">Su ficha da la tasa de fraude solo en gráfica: la tomamos del tabulado del INEGI (cuadro 1.13), no a ojo.</p>' : '') +
        '<p class="pl-ficha-mun pl-ficha-gen">El fraude y la cifra oculta son lo que la gente dice haber sufrido; las carpetas, lo que llegó a la fiscalía (SESNSP). Más fraude no es peor gobierno: lo cometen particulares.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'penal')) + '">Ver su fraude y su cifra oculta en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Ronda 99I · Sus elecciones (dimension_electoral.py): los cargos locales que se eligen, de la página oficial del INE. */
    function electoral(e, fijo) {
      var c = e.ele, d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd>' + (e[id] == null ? esc(l.falta.gris) : '<b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est)) + '</dd>';
      }, r = function (v, nom) { return v ? '<dt>' + nom + '</dt><dd><b class="num-tabular">' + num(v, 0) + '</b> ' + chip('oficial') + '</dd>' : ''; };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Lo que se elige · INE, Elecciones ' + lenteDe('elT').anio + '</p><dl class="pl-ficha-dl">' +
        '<dt>Gubernatura</dt><dd>' + (c.gub ? 'Sí se renueva' : 'No se renueva en esta elección') + ' ' + chip('oficial') + '</dd>' +
        d('elT', 'Cargos locales en juego') + d('elD', 'Diputaciones locales') +
        (e.elD == null ? '' : '<dt>Mayoría relativa · representación proporcional</dt><dd><b class="num-tabular">' + num(c.mr, 0) + ' · ' + num(c.rp, 0) + '</b> ' + chip('oficial') + '</dd>') +
        d('elA', c.alc ? 'Alcaldías' : 'Presidencias municipales') +
        r(c.sind, 'Sindicaturas') + r(c.reg, 'Regidurías') + r(c.conc, 'Concejalías') + r(c.cuarto, 'Cuarto orden de gobierno') + '</dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">Son cargos, no dinero ni votos. Más cargos no es una elección más importante: depende de cuántos municipios tiene el estado.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'electoral')) + '">Ver sus elecciones en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Ronda 99I · Su vivienda y su predial (dimension_vivienda.py): el Índice SHF y el predial de sus municipios. */
    function vivienda(e, fijo) {
      var v = e.viv, d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd>' + (e[id] == null ? esc(l.falta.gris) : '<b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est)) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Vivienda y predial · SHF e INEGI</p><dl class="pl-ficha-dl">' +
        d('shfI', 'Índice SHF de precios') + d('shfV', 'Subió en un año') + d('shfM', 'Precio mediano') +
        '<dt>La cuarta parte más barata · la más cara</dt><dd><b class="num-tabular">$' + num(v.p25, 0) + ' · $' + num(v.p75, 0) + '</b> ' + chip('oficial') + '</dd>' +
        d('prT', 'Predial que cobraron sus municipios') + d('prI', 'El predial en su ingreso municipal') +
        '<dt>Con su ley del predial cotejada</dt><dd>' + (v.cot ? '<b class="num-tabular">' + num(v.cot, 0) + '</b> de ' + num(v.nm, 0) + ' ' + chip('derivado') : 'Todavía ninguno ' + chip('pendiente', 'leyes-municipales')) + '</dd></dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">El Índice SHF no es un avalúo ni se compara con el valor catastral, y el predial cobrado no dice si la tasa es alta.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'vivienda')) + '">Ver su vivienda y su predial en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Ronda 99M · Su empleo y su informalidad (dimension_laboral.py): la ENOE del INEGI por entidad. */
    function laboral(e, fijo) {
      var d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Empleo e informalidad · INEGI, ENOE</p><dl class="pl-ficha-dl">' +
        d('labInf', 'Informalidad laboral') + d('labSi', 'Ocupación en el sector informal') + d('labTc', 'Condiciones críticas de ocupación') + d('labSub', 'Subocupación') +
        d('labDes', 'Desocupación') + d('labPar', 'Participación económica') + d('labAsa', 'Trabajo asalariado') + d('labOcu', 'Población ocupada') +
        '<dt>Población desocupada</dt><dd><b class="num-tabular">' + num(e.lab.des, 0) + '</b> ' + chip('oficial') + '</dd></dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">Es una encuesta, con su margen de error. Las tasas no se suman, y una desocupación baja no quiere decir buenos empleos.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'laboral')) + '">Ver su empleo y su informalidad en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Ronda 101 · Su educación y su rezago social (dimension_educacion.py): dos mediciones del INEGI que no se mezclan. */
    function educacion(e, fijo) {
      var d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Educación y rezago social · INEGI</p><dl class="pl-ficha-dl">' +
        d('eduRez', 'Carencia por rezago educativo · 2024') +
        '<dt>Grado de Rezago Social · 2025</dt><dd><b>' + esc(e.edu.grs) + '</b> ' + chip('oficial') + '</dd>' +
        '<dt>Lugar entre las 32 (1 = mayor rezago)</dt><dd><b class="num-tabular">' + num(e.edu.lug, 0) + '</b> ' + chip('oficial') + '</dd>' +
        d('eduIrs', 'Índice de Rezago Social · 2025') + '</dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">Son dos mediciones distintas y no se mezclan. El Rezago Social resume once indicadores (tres de educación): no mide la escuela ni la pobreza, y no califica a ningún gobierno.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'educacion')) + '">Ver su educación y su rezago social en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Ronda 102 · Su economía y su energía (dimension_economia.py): el ITAEE del INEGI por entidad. */
    function economia(e, fijo) {
      var d = function (id, nom) {
        var l = lenteDe(id);
        return '<dt data-l="' + id + '">' + nom + '</dt><dd><b class="num-tabular">' + fmt(e[id], l) + '</b> ' + chip(l.est) + '</dd>';
      };
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Actividad económica · INEGI, ITAEE</p><dl class="pl-ficha-dl">' +
        d('ecoAn', 'Variación anual (desestacionalizada)') + d('ecoTr', 'Variación trimestral (desestacionalizada)') +
        d('ecoOr', 'Variación anual (cifras originales)') + d('ecoCt', 'Contribución a la variación nacional (puntos)') +
        d('ecoPri', 'Actividades primarias') + d('ecoSec', 'Actividades secundarias') + d('ecoTer', 'Actividades terciarias') + '</dl>' +
        '<p class="pl-ficha-mun pl-ficha-gen">Cifras preliminares de tendencia: no dicen el tamaño de la economía ni califican a un gobierno. La energía va dentro de las actividades secundarias. No es una recomendación de inversión.</p>' +
        '<a class="pl-ficha-ir" href="' + esc(sub(e, 'economia')) + '">Ver su economía y su energía en su portal ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    /* Todas las fichas llevan su estado de cuenta y de resultados (04-11-2026). */
    function cuentas(e) {
      ficha.insertAdjacentHTML('beforeend', '<a class="pl-ficha-ir" href="herramienta-inspector-entes.html#ente=estatal:' + esc(e.a) + '">🏢 Su estado de cuenta y de resultados ➔</a>');
    }
    /* La ficha, esquematizada (reestructura del 16-11-2026, pedido del autor:
       «muestra mucha información que no es tan fácil de comprender»). Las
       funciones de arriba siguen armando el contenido; aquí se ordena: arriba
       la cifra de la lente y su lugar entre las 32, luego cada tema en un
       acordeón (abre solo el de la lente) y al pie las puertas. Una fila que
       es lente se toca y el mapa cambia a ella. No agrega cifras. */
    function tira(e) {
      var o = orden(), lg = lugar(e);
      if (!lg || o.length < 2) return '';
      var pos = (lg.n - 1) / (o.length - 1) * 100;
      return '<div class="pl-tira" role="img" aria-label="Lugar ' + lg.n + ' de ' + lg.de + '"><span class="pl-tira-l">más alta</span>' +
        '<span class="pl-tira-b"><i style="left:' + pos.toFixed(1) + '%"></i></span><span class="pl-tira-l">más baja</span></div>' +
        '<p class="pl-ficha-lugar">Lugar <b>' + lg.n + '</b> de ' + lg.de + (lg.emp > 0 ? ' (lo comparte con ' + lg.emp + (lg.emp === 1 ? ' entidad' : ' entidades') + ')' : '') +
        ' ' + chip('derivado') + ' <span class="pl-lugar-n">Es el orden de la cifra, no una calificación.</span></p>';
    }
    function esquema(e, fijo) {
      var h = ficha.querySelector('h3'), nodos = Array.prototype.slice.call(ficha.children), secs = [], acc = [], gen = [], cur = null, k;
      for (k = 0; k < nodos.length; k++) {
        var n = nodos[k], c = n.classList;
        if (n === h) continue;
        if (c.contains('pl-ficha-sub')) { cur = { t: n.innerHTML, c: [] }; secs.push(cur); continue; }
        if (c.contains('pl-ficha-pista')) continue;
        if (c.contains('pl-ficha-gen')) { gen.push(n); continue; }
        if (n.tagName === 'A') {
          var sigue = nodos.slice(k + 1).some(function (x) { return x.classList.contains('pl-ficha-sub'); });
          if (!sigue) { acc.push(n); continue; }
        }
        if (!cur) { cur = { t: '', c: [] }; secs.push(cur); }
        cur.c.push(n);
      }
      /* Las filas que son lente se vuelven botones: tocarlas cambia el mapa. */
      Array.prototype.forEach.call(ficha.querySelectorAll('dt[data-l]'), function (dt) {
        var id = dt.getAttribute('data-l'), es = id === lente.id;
        dt.innerHTML = '<button type="button" class="pl-fila-b" data-ver="' + id + '" aria-pressed="' + es + '" title="Pintar el mapa con esta cifra">' + dt.innerHTML + '</button>';
        if (es) { dt.classList.add('es'); if (dt.nextElementSibling) dt.nextElementSibling.classList.add('es'); }
      });
      var v = e[lente.id], cab = '<div class="pl-ficha-cab"><h3>' + h.innerHTML + '</h3>' +
        (fijo ? '<button type="button" class="pl-ficha-x" data-suelta aria-label="Soltar esta entidad" title="Soltar esta entidad">✕</button>' : '') + '</div>' +
        '<div class="pl-heroe"><p class="pl-heroe-l">' + esc(lente.nom) + (lente.anio ? ' · ' + lente.anio : '') + '</p>' +
        '<p class="pl-heroe-v">' + (v == null ? '<span class="pl-heroe-s">' + esc((lente.falta && lente.falta.gris) || 'Sin cifra') + '</span>' : '<b class="num-tabular">' + fmt(v, lente) + '</b> ' + chip(lente.est)) + '</p>' +
        tira(e) + '</div>';
      var caja = document.createElement('div');
      caja.className = 'pl-secs';
      secs.forEach(function (s, i) {
        var uno = secs.length < 2, el = document.createElement(uno ? 'div' : 'details');
        el.className = 'pl-sec';
        if (!uno) {
          if (i === 0) el.open = true;
          el.setAttribute('name', 'plSec');
          var prev = '';
          s.c.some(function (x) { var b = x.querySelector && x.querySelector('dd b'); if (b) prev = b.textContent; return !!b; });
          var sm = document.createElement('summary');
          sm.innerHTML = '<span class="pl-sec-t">' + s.t + '</span>' + (prev ? '<span class="pl-sec-p num-tabular">' + esc(prev) + '</span>' : '');
          el.appendChild(sm);
        } else if (s.t) {
          var p = document.createElement('p'); p.className = 'pl-ficha-sub'; p.innerHTML = s.t; el.appendChild(p);
        }
        s.c.forEach(function (x) { el.appendChild(x); });
        caja.appendChild(el);
      });
      ficha.innerHTML = cab;
      ficha.appendChild(caja);
      gen.forEach(function (x) { ficha.appendChild(x); });
      var pie = document.createElement('div');
      pie.className = 'pl-ficha-pie';
      if (acc[0]) pie.appendChild(acc[0]);
      var mas = '<a class="pl-ficha-o" href="herramienta-inspector-entes.html#ente=estatal:' + esc(e.a) + '">🏢 Su estado de cuenta y de resultados</a>';
      if (fijo) mas += '<a class="pl-ficha-o pl-ficha-serv" href="' + (dimP === 'penal' ? 'servicios-fraude-y-lavado.html#riesgo">🛡️ Servicio: revisa a un proveedor antes de pagar' : 'servicios-catalogo.html#sv-radiografia">🧾 Servicio: la Radiografía de ' + esc(e.n)) + '</a>';
      pie.insertAdjacentHTML('beforeend', '<div class="pl-ficha-mas">' + mas + '</div>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>'));
      ficha.appendChild(pie);
    }
    function muestra(e, fijo) {
      if (!e) return;
      muestra1(e, fijo);
      esquema(e, fijo);
    }
    ficha.addEventListener('click', function (ev) {
      if (!ev.target.closest) return;
      if (ev.target.closest('[data-suelta]')) { suelta(); guarda(); return; }
      var b = ev.target.closest('[data-ver]');
      if (b && lenteDe(b.getAttribute('data-ver'))) { ponLente(b.getAttribute('data-ver')); guarda(); }
    });
    var rk = document.getElementById('plRank');
    if (rk) rk.addEventListener('click', function (ev) {
      var b = ev.target.closest && ev.target.closest('.pl-rank-b');
      if (b) { elige(b.getAttribute('data-a'), false); ficha.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }
    });
    function muestra1(e, fijo) {
      if (!e) return;
      if (dimP === 'social') { social(e, fijo); return; }
      if (dimP === 'penal') { penal(e, fijo); return; }
      if (dimP === 'electoral') { electoral(e, fijo); return; }
      if (dimP === 'vivienda') { vivienda(e, fijo); return; }
      if (dimP === 'laboral') { laboral(e, fijo); return; }
      if (dimP === 'educacion') { educacion(e, fijo); return; }
      if (dimP === 'economia') { economia(e, fijo); return; }
      if (dimP === 'ambiental') { ambiental(e, fijo); return; }
      if (dimP === 'judicial') { judicial(e, fijo); return; }
      if (dimP === 'salud') { salud(e, fijo); return; }
      if (dimP === 'administracion') { administracion(e, fijo); return; }
      if (dimP === 'deuda') { deuda(e, fijo); return; }
      if (dimP === 'inversion') { inversion(e, fijo); return; }
      if (dimP === 'legislativa') { legislativa(e, fijo); return; }
      ficha.innerHTML = '<h3>' + esc(e.n) + '</h3><p class="pl-ficha-sub">Capital: ' + esc(e.cap) + ' · ' + num(e.pob, 0) + ' habitantes</p>' +
        '<dl class="pl-ficha-dl">' +
        fila('Le baja de la Federación', e.fed, 'derivado', 2026, null, 'fed') +
        fila('Cobra el estado por su cuenta', e.est, 'derivado', 2024, lenteDe('est').falta.pend, 'est') +
        fila('Ingresan sus municipios', e.mun, 'derivado', 2024, lenteDe('mun').falta.pend, 'mun') +
        '<dt data-l="cua">No cuadra · 2024</dt><dd>' + (e.cua == null ? 'Sin cifra ' + chip('pendiente', lenteDe('cua').falta.pend) : '<b class="num-tabular">' + fmt(e.cua, lenteDe('cua')) + '</b> ' + chip('derivado')) + '</dd>' +
        '</dl>' + (lente.id === 'cua' ? '<p class="pl-ficha-mun">Lo que el estado dice que recibió contra lo que la Federación dice que le pagó. Una diferencia puede tener explicación, pero esa explicación tiene que darla el gobierno.</p>' : '') + '<p class="pl-ficha-mun">' + e.mn + (e.a === 'CDMX' ? ' demarcaciones' : ' municipios') + (e.mc ? ', ' + e.mc + ' con cuenta de 2024' : ', sin cuenta municipal') + '.</p>' +
        (e.mm ? '<p class="pl-ficha-mun">🗺️ Su portal ya trae el mapa de sus municipios.</p>' : '') +
        '<a class="pl-ficha-ir" href="' + esc(e.p) + '">Entrar al portal de ' + esc(e.n) + ' ➔</a>' +
        (fijo ? '' : '<p class="pl-ficha-pista">Toca la entidad para fijarla; tócala otra vez para entrar.</p>');
    }
    function elige(a, abrir) {
      var e = porA[a];
      if (!e) return;
      if (abrir && sel && sel.a === a) { location.href = dimP === 'financiera' ? e.p : sub(e, dimP); return; }
      sel = e;
      pinta();
      muestra(e, true);
      avisa();
    }
    Array.prototype.forEach.call(paths, function (p) {
      var a = p.getAttribute('data-a');
      p.addEventListener('click', function () { elige(a, true); });
      p.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); elige(a, true); } });
      p.addEventListener('mouseenter', function () { if (!sel) muestra(porA[a], false); });
      p.addEventListener('focus', function () { if (!sel) muestra(porA[a], false); });
    });
    var botones = document.querySelectorAll('.pl-lentes .pl-lente[data-dim]');
    var temasC = document.getElementById('plTemas'), temasB = document.querySelectorAll('.pl-temas .pl-tema'), ultimaT = {};
    function ponLente(id) {
      lente = lenteDe(id) || lente;
      ultima[lente.dim] = lente.id;
      /* En celular las lentes son una tira: la elegida queda a la vista (Ronda 31). */
      var vista = document.querySelector('#plTablero .pl-lente[data-l="' + lente.id + '"]'), tira = vista && vista.parentNode;
      if (tira && tira.scrollWidth > tira.clientWidth) setTimeout(function () { tira.scrollLeft = Math.max(0, vista.offsetLeft - tira.offsetLeft - 12); }, 0);
      /* Los temas (16-11-2026): una dimensión con muchas lentes enseña solo
         las del tema elegido. */
      var g = '';
      Array.prototype.forEach.call(botones, function (x) { if (x.getAttribute('data-l') === lente.id) g = x.getAttribute('data-g') || ''; });
      Array.prototype.forEach.call(botones, function (x) {
        x.setAttribute('aria-checked', x.getAttribute('data-l') === lente.id ? 'true' : 'false');
        x.hidden = x.getAttribute('data-dim') !== lente.dim || (x.getAttribute('data-g') || '') !== g;
      });
      var hayT = false;
      Array.prototype.forEach.call(temasB, function (x) {
        x.hidden = x.getAttribute('data-dim') !== lente.dim;
        if (!x.hidden) hayT = true;
        x.setAttribute('aria-pressed', x.getAttribute('data-g') === g ? 'true' : 'false');
      });
      if (temasC) temasC.hidden = !hayT;
      if (g) ultimaT[lente.dim + ':' + g] = lente.id;
      pinta();
      if (sel) muestra(sel, true);
    }
    Array.prototype.forEach.call(temasB, function (b) {
      b.addEventListener('click', function () {
        var d = b.getAttribute('data-dim'), g = b.getAttribute('data-g'), id = ultimaT[d + ':' + g];
        if (!id) Array.prototype.forEach.call(botones, function (x) { if (!id && x.getAttribute('data-dim') === d && x.getAttribute('data-g') === g) id = x.getAttribute('data-l'); });
        if (id) { ponLente(id); guarda(); }
      });
    });
    Array.prototype.forEach.call(botones, function (b) {
      b.addEventListener('click', function () { ponLente(b.getAttribute('data-l')); });
    });
    /* Una dimensión que ya se pinta cambia el mapa con su primera lente (o
       la última que se eligió en ella). */
    var tablero = document.getElementById('plTablero'), dTit = document.getElementById('plDimTit'), dQ = document.getElementById('plDimQ');
    function ponDim(id) {
      dimP = id;
      /* El tablero toma el color y el nombre de la dimensión (rediseño del 04-11-2026). */
      if (tablero) tablero.setAttribute('data-dim', id);
      if (dTit) dTit.textContent = 'Dimensión ' + D.dims[id].n.toLowerCase();
      if (dQ) dQ.textContent = D.dims[id].q || '';
      /* Ronda 65: el número de lentes se lee dentro, contado de las lentes de la dimensión (gemela de len_txt() de planisferio.py). */
      var dLen = document.getElementById('plDimLen'), nLen = D.lentes.filter(function (l) { return l.dim === id; }).length;
      if (dLen) dLen.textContent = nLen + (nLen === 1 ? ' lente' : ' lentes') + ' para ver en el mapa';
      ponLente(ultima[id] || D.lentes.filter(function (l) { return l.dim === id; })[0].id);
      if (!sel) ficha.innerHTML = VACIA;
    }
    /* Las dimensiones que todavía no se pintan llevan a donde ya viven. */
    /* Ronda 31 (27-11-2026): las dimensiones abren cerradas. Tocar una despliega el panel (el mismo tablero, con su mapa);
       tocarla otra vez o «Cerrar dimensión» lo repliega. Una dirección con ?d=, ?l= o ?e= abre su vista, como antes. */
    var abierta = false, dimsC = document.getElementById('plDims'), invita = document.getElementById('plInvita'), cerrarB = document.getElementById('plCerrar');
    function abre(mueve) {
      abierta = true;
      if (tablero) tablero.hidden = false;
      if (dimsC) dimsC.classList.add('pl-abierta');
      if (invita) invita.hidden = true;
      if (mueve && tablero) {
        var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        (dimsC || tablero).scrollIntoView({ behavior: quieto ? 'auto' : 'smooth', block: 'start' });
      }
    }
    function cierra() {
      abierta = false;
      if (tablero) tablero.hidden = true;
      if (dimsC) dimsC.classList.remove('pl-abierta');
      if (invita) invita.hidden = false;
      Array.prototype.forEach.call(document.querySelectorAll('.pl-dim'), function (x) { x.setAttribute('aria-expanded', 'false'); });
      try { history.replaceState(null, '', location.pathname + location.hash); } catch (err) { /* la vista sigue igual */ }
    }
    /* En el panel no va ni un emoji: lo que el motor arma con flecha o con cruz se deja en signos de texto. */
    if (tablero && window.MutationObserver) {
      var signos = function (n) {
        var w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT, null), t;
        while ((t = w.nextNode())) if (/[\u2794\u2715]/.test(t.nodeValue)) t.nodeValue = t.nodeValue.replace(/\u2794/g, '\u2192').replace(/\u2715/g, '\u00d7');
      };
      signos(tablero);
      new MutationObserver(function (ms) { ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) signos(n); else if (n.nodeType === 3 && n.parentNode) signos(n.parentNode); }); }); }).observe(tablero, { childList: true, subtree: true });
    }
    if (cerrarB) cerrarB.addEventListener('click', function () {
      var b = document.querySelector('.pl-dim[data-dim="' + dimP + '"]');
      cierra();
      if (b) b.focus();
    });
    var dim = null;
    function avisa() {
      if (!dim || !aviso) return;
      var d = D.dims[dim], liga = d.ire && sel && d.ire.indexOf('%s') >= 0 && dim !== 'legislativa' ? d.ire.replace('%s', encodeURIComponent(sel.a)) : d.ir;
      aviso.innerHTML = '<b>La dimensión ' + esc(d.n.toLowerCase()) + ' llega al Planisferio en una próxima entrega.</b> Mientras, ya está en la Enciclopedia' +
        (sel && liga !== d.ir ? ', con ' + esc(sel.n) + ' elegido' : '') + ': <a href="' + esc(liga) + '">ábrela ➔</a>. El mapa de abajo sigue en la dimensión ' + esc(D.dims[dimP].n.toLowerCase()) + '.';
      aviso.hidden = false;
    }
    Array.prototype.forEach.call(document.querySelectorAll('.pl-dim'), function (b) {
      b.addEventListener('click', function () {
        if (abierta && b.getAttribute('aria-expanded') === 'true') { cierra(); return; }
        eligeDim(b.getAttribute('data-dim'), true);
      });
    });
    function eligeDim(id, mueve) {
      if (!D.dims[id]) return;
      Array.prototype.forEach.call(document.querySelectorAll('.pl-dim'), function (x) { x.setAttribute('aria-expanded', x.getAttribute('data-dim') === id ? 'true' : 'false'); });
      abre(mueve);
      var elegida = document.querySelector('.pl-dim[data-dim="' + id + '"]');
      if (dimsC && elegida && dimsC.scrollWidth > dimsC.clientWidth) dimsC.scrollLeft = Math.max(0, elegida.offsetLeft - dimsC.offsetLeft - 12);
      if (D.dims[id].pinta) { dim = null; if (aviso) aviso.hidden = true; ponDim(id); return; }
      dim = id;
      avisa();
    }
    var m = /[?&]e=([^&#]+)/.exec(location.search), pedida = null;
    try { pedida = m ? decodeURIComponent(m[1]) : null; } catch (err) { pedida = null; }
    /* ?d=deuda, ?d=inversion, ?d=ambiental, ?d=legislativa o ?d=judicial (desde el Auditor): abre el mapa en esa dimensión (y &l=, en esa lente). */
    var md = /[?&]d(?:im)?=([a-z]+)/.exec(location.search);
    /* &l=minT (desde el Auditor o la Enciclopedia): la lente con que abre esa dimensión. */
    var ml = /[?&]l=([A-Za-z]+)/.exec(location.search), lp = ml && lenteDe(ml[1]);
    if (lp) ultima[lp.dim] = lp.id;
    /* Sin dimensión, lente ni entidad en la dirección, no se abre ninguna a la fuerza. */
    if (md && D.dims[md[1]]) eligeDim(md[1]);
    else if (lp) eligeDim(lp.dim);
    else if (pedida) eligeDim(dimP);
    /* ?e=JAL&m=1 (desde el Auditor): si la entidad ya tiene el mapa de sus
       municipios, se va directo a él; si no, se queda con su ficha. */
    if (pedida && porA[pedida] && porA[pedida].mm && /[?&]m=1/.test(location.search)) { location.replace(porA[pedida].p + '#mapa-municipios'); return; }
    if (pedida && porA[pedida]) elige(pedida, false);
    else if (pedida) {
      var p = plano(pedida);
      D.e.forEach(function (e) { if (plano(e.n) === p) elige(e.a, false); });
    }
    listo = true;
    var busca = document.getElementById('plBusca');
    if (busca) {
      var buscaYa = function (exacto) {
        var q = plano(busca.value).trim();
        if (!q) return;
        var hay = D.e.filter(function (e) { return plano(e.n) === q; });
        if (!hay.length && !exacto) hay = D.e.filter(function (e) { return plano(e.n).indexOf(q) >= 0; });
        if (hay.length !== 1) return;
        elige(hay[0].a, false);
        busca.value = hay[0].n;
        ficha.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      };
      busca.addEventListener('input', function () { buscaYa(true); });
      busca.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); buscaYa(false); } });
    }
    var copia = document.getElementById('plCopia'), copiaT = document.getElementById('plCopiaT');
    if (copia && copiaT && navigator.clipboard && navigator.clipboard.writeText) {
      copia.hidden = false;
      copia.addEventListener('click', function () {
        listo = true; guarda();
        navigator.clipboard.writeText(location.href).then(function () {
          copiaT.textContent = 'Enlace copiado: abre el mapa tal como lo ves';
          setTimeout(function () { copiaT.textContent = 'Copiar el enlace de esta vista'; }, 2600);
        }, function () { copiaT.textContent = 'No se pudo copiar: usa la dirección del navegador'; });
      });
    }
    }
  })();

  /* 3 · El mapa de los municipios (Marco Geoestadístico 2024 del INEGI) */
  (function () {
    var nodo = document.getElementById('plMunDatos');
    if (!nodo) return;
    var D;
    try { D = JSON.parse(nodo.textContent); } catch (e) { return; }
    var PAL = {
      verde: ['#e4f3e8', '#b3dcbd', '#6dba82', '#2e8a4c', '#0f5128'],
      azul: ['#e3ecf8', '#b4c9ea', '#6f95d2', '#2f5fa8', '#0b2a63'],
      rojo: ['#fbe5e2', '#f2b3aa', '#e06f60', '#b3261e', '#6e1510'],
      cafe: ['#f5ecdc', '#e3c99b', '#c49a5c', '#8f6334', '#4e3318'],
      naranja: ['#fdeedd', '#fbc995', '#f39a4a', '#d2661a', '#8a3a0a'],
      rosa: ['#fbe8f3', '#f3b9db', '#e07bb5', '#b8327f', '#6e0f47']
    };
    var porC = {}, lente = D.lentes[0], sel = null, ficha = document.getElementById('plMunFicha'), CERO = '#eeede6';
    D.m.forEach(function (x) { porC[x.c] = x; });
    var paths = document.querySelectorAll('.pl-mun');
    function fmt(v) {
      return v == null ? '—' : lente.u === 'pct' ? num(v, 1) + '%' : lente.u === 'per' ? num(v, 0) + ' personas' :
        lente.u === 'pes' ? '$' + num(v, 0) : lente.u === 'car' ? num(v, 0) + ' carpetas' : lente.u === 'tasa' ? num(v, 1) + ' por cada 100 mil' : mdp(v);
    }
    /* La población es del Censo 2020: el gris de esa lente son los municipios creados después. */
    function gris() { return D.sin ? 'sin cuenta municipal' : lente.u === 'per' ? 'no existía en el Censo 2020' : lente.u === 'pes' ? 'sin cuenta o sin Censo 2020' : lente.u === 'car' ? 'sin dato del SESNSP' : lente.u === 'tasa' ? 'sin dato del SESNSP o sin Censo 2020' : 'sin cuenta'; }
    /* El fraude en el municipio (SESNSP, carpetas de investigación): lo tienen también los que no rindieron cuenta al INEGI. */
    function fraude(x) {
      if (x.fra == null) return '';
      return '<dt>Carpetas por fraude · 2025 (SESNSP)</dt><dd><b class="num-tabular">' + num(x.fra, 0) + '</b> ' + chip('oficial') +
        (x.fraC == null ? '' : ' <small>(' + num(x.fraC, 1) + ' por cada 100 mil habitantes del Censo 2020 ' + chip('derivado') + ')</small>') + '</dd>' +
        '<dt>Carpetas por fraude · ' + esc(D.fra ? D.fra.corte26 : '2026') + '</dt><dd>' + num(x.fra26, 0) + ' ' + chip('oficial') + '</dd>';
    }
    function persona(x) {
      return x.pob == null ? '<dt>Población (Censo 2020)</dt><dd>No existía en el Censo 2020: sus habitantes se contaron en el municipio del que se separó.</dd>' :
        '<dt>Población (Censo 2020)</dt><dd><b class="num-tabular">' + num(x.pob, 0) + '</b> personas ' + chip('oficial') + '</dd>';
    }
    /* ?ml=inv abre el mapa con esa lente (el portal lleva así desde «Su inversión»). */
    var pedidaL = new URLSearchParams(location.search).get('ml');
    D.lentes.forEach(function (l) { if (l.id === pedidaL) lente = l; });
    Array.prototype.forEach.call(document.querySelectorAll('#mapa-municipios .pl-lente'), function (b) { b.setAttribute('aria-checked', b.getAttribute('data-l') === lente.id ? 'true' : 'false'); });
    function cortes() {
      /* En las lentes donde el $0 es lo común, los cortes salen de los que sí reportaron algo. */
      var v = D.m.map(function (x) { return x[lente.id]; }).filter(function (x) { return x != null && (!lente.cero || x > 0); }).sort(function (a, b) { return a - b; });
      return [1, 2, 3, 4].map(function (k) { return v[Math.round(k * v.length / 5)]; });
    }
    function pinta() {
      var c = cortes(), pal = PAL[lente.pal];
      Array.prototype.forEach.call(paths, function (p) {
        var x = porC[p.getAttribute('data-c')], v = x ? x[lente.id] : null, k = -1;
        if (v != null) { k = 0; while (k < 4 && v >= c[k]) k++; }
        p.style.fill = k < 0 ? '#d5dae3' : (lente.cero && v === 0) ? CERO : pal[k];
        p.classList.toggle('sel', !!sel && sel.c === p.getAttribute('data-c'));
        if (x) p.setAttribute('aria-label', x.n + ': ' + (v == null ? gris() : fmt(v)));
      });
      var lim = [null].concat(c);
      if (D.sin) {
        document.getElementById('plMunLeyenda').innerHTML = '<span class="pl-ley-cls"><span><i style="background:#d5dae3"></i>sin cuenta municipal</span></span>';
        document.getElementById('plMunQue').textContent = '';
        return;
      }
      document.getElementById('plMunLeyenda').innerHTML = '<span class="pl-ley-tit">' + esc(lente.nom) + ' (' + (lente.anio || D.anio) + ')</span><span class="pl-ley-cls">' +
        (lente.cero ? '<span><i style="background:' + CERO + '"></i>' + (lente.u === 'car' || lente.u === 'tasa' ? 'ninguna carpeta' : '$0 reportado') + '</span>' : '') +
        pal.map(function (col, i) {
          var t = i === 0 ? (lente.cero ? (lente.u === 'car' || lente.u === 'tasa' ? 'más de 0 y ' : 'más de $0 y ') : '') + 'menos de ' + fmt(lim[1]) : i === 4 ? fmt(lim[4]) + ' o más' : fmt(lim[i]) + ' a ' + fmt(lim[i + 1]);
          return '<span><i style="background:' + col + '"></i>' + t + '</span>';
        }).join('') + '<span><i style="background:#d5dae3"></i>' + gris() + '</span></span>';
      document.getElementById('plMunQue').textContent = lente.que;
    }
    function muestra(x) {
      var ente = 'herramienta-inspector-entes.html#ente=municipal:' + D.cve + x.c;
      /* Homónimos (Ronda 6): el municipio siempre con su entidad, «Puebla, Puebla» o «Benito Juárez, Ciudad de México». */
      var tit = '<h3>' + esc(x.n + (D.enN ? ', ' + D.enN : '')) + '</h3>';
      if (x.ing == null) {
        ficha.innerHTML = tit + '<dl class="pl-ficha-dl">' + persona(x) + fraude(x) + '</dl><p>' + (D.sin ? esc(D.sin) + ' ' + chip('pendiente', D.pend) :
          'No rindió su cuenta de ' + D.anio + ' al INEGI ' + chip('pendiente', D.pend) + ': sigue en el padrón, sin cifra.') + ' Ponerle cero falsearía la cifra.</p><a class="pl-ficha-ir" href="' + ente + '">Su ficha en el Auditor de entes ➔</a>';
        return;
      }
      ficha.innerHTML = tit + '<p class="pl-ficha-sub">Clave INEGI ' + D.cve + x.c + ' · cuentas de ' + D.anio + '</p><dl class="pl-ficha-dl">' + persona(x) +
        '<dt>Ingreso total</dt><dd><b class="num-tabular">' + mdp(x.ing) + '</b> ' + chip('oficial') + '</dd>' +
        (x.iph == null ? '' : '<dt>Ingreso por habitante (2024 ÷ Censo 2020)</dt><dd>$' + num(x.iph, 0) + ' ' + chip('derivado') + '</dd>') +
        '<dt>Participaciones</dt><dd>' + mdp(x.part) + ' ' + chip('oficial') + '</dd>' +
        '<dt>Aportaciones (FORTAMUN ' + mdp(x.fort) + ' · FISMDF ' + mdp(x.fis) + ')</dt><dd>' + mdp(x.aport) + ' ' + chip('oficial') + '</dd>' +
        '<dt>Predial cobrado</dt><dd>' + mdp(x.predial) + ' ' + chip('oficial') + '</dd>' +
        '<dt>Dependencia de transferencias</dt><dd>' + (x.dep == null ? '—' : num(x.dep, 1) + '%') + ' ' + chip('derivado') + '</dd>' +
        (x.inv == null ? '' : '<dt>Inversión pública' + (x.invp == null ? '' : ' ($' + num(x.invp, 1) + ' de cada $100 de su egreso ' + chip('derivado') + ')') + '</dt><dd>' + mdp(x.inv) + ' ' + chip('oficial') + '</dd>') +
        (x.dpag == null ? '' : '<dt>Pagó por sus créditos en 2024 (capital, intereses y comisiones)</dt><dd>' + mdp(x.dpag) + ' ' + chip('derivado') + '</dd>' +
          '<dt>Pidió prestado en 2024</dt><dd>' + mdp(x.emp) + ' ' + chip('oficial') + '</dd>' +
          '<dt>Adeudos de años anteriores (ADEFAS 2024)</dt><dd>' + mdp(x.adef) + ' ' + chip('oficial') + '</dd>') +
        (x.sda ? (x.sda[0] > 0 ?
          '<dt>Saldo de deuda y obligaciones · cierre 2025 (SHCP)</dt><dd><b class="num-tabular">' + mdp(x.sda[1]) + '</b> ' + chip('oficial') +
          ' <small>(' + ['', 'Sostenible (verde)', 'En observación (amarillo)', 'Elevado (rojo)'][x.sda[0]] + ' · ' + num(x.sda[3], 1) + '% de sus ingresos libres)</small></dd>' :
          '<dt>Saldo al cierre de 2025 (SHCP)</dt><dd>No entregó información suficiente a Hacienda ' + chip('pendiente', 'deuda-municipios') + '</dd>') :
          '<dt>Saldo en el Sistema de Alertas · 2025 (SHCP)</dt><dd>Sin deuda inscrita en el RPU (no se mide, LDF art. 43) ' + chip('oficial') + '</dd>') + fraude(x) + '</dl>' +
        '<a class="pl-ficha-ir" href="' + ente + '">Su estado de cuenta y salud financiera ➔</a>';
    }
    function elige(c) {
      var x = porC[c];
      if (!x) return;
      sel = x;
      pinta();
      // El seleccionado se dibuja al final, para que sus vecinos no le tapen el borde.
      var p = document.querySelector('.pl-mun[data-c="' + c + '"]');
      if (p) { var foco = document.activeElement === p; p.parentNode.appendChild(p); if (foco) p.focus(); }
      muestra(x);
      Array.prototype.forEach.call(document.querySelectorAll('#plMun tr[data-c]'), function (r) { r.classList.toggle('sel', r.getAttribute('data-c') === c); });
    }
    Array.prototype.forEach.call(paths, function (p) {
      var c = p.getAttribute('data-c');
      p.addEventListener('click', function () { elige(c); });
      p.addEventListener('keydown', function (ev) { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); elige(c); } });
      p.addEventListener('mouseenter', function () { if (!sel) muestra(porC[c]); });
    });
    Array.prototype.forEach.call(document.querySelectorAll('#mapa-municipios .pl-lente'), function (b) {
      b.addEventListener('click', function () {
        lente = D.lentes.filter(function (l) { return l.id === b.getAttribute('data-l'); })[0] || lente;
        Array.prototype.forEach.call(document.querySelectorAll('#mapa-municipios .pl-lente'), function (x) { x.setAttribute('aria-checked', x === b ? 'true' : 'false'); });
        pinta();
      });
    });
    /* Desde la tabla: tocar el nombre de un municipio lo ilumina en el mapa. */
    Array.prototype.forEach.call(document.querySelectorAll('#plMun tr[data-c] th'), function (th) {
      th.classList.add('pl-th-ir');
      th.setAttribute('tabindex', '0');
      th.addEventListener('click', function () {
        elige(th.parentNode.getAttribute('data-c'));
        document.getElementById('plMunMapa').scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
    pinta();
    /* ?mun=039 (desde la barra de ubicación del Planisferio, Ronda 31): abre el portal con ese municipio ya elegido. */
    var pm = new URLSearchParams(location.search).get('mun');
    if (pm && porC[pm]) elige(pm);
  })();

  /* 4 · Los municipios de cada portal ---------------------------------- */
  (function () {
    var t = document.getElementById('plMun');
    if (!t) return;
    var tb = t.tBodies[0], filas = Array.prototype.slice.call(tb.rows);
    var busca = document.getElementById('plMunBusca'), orden = document.getElementById('plMunOrden');
    function aplica() {
      var q = plano(busca.value).trim(), o = orden.value;
      filas.forEach(function (r) { r.hidden = !!q && plano(r.getAttribute('data-n')).indexOf(q) < 0; });
      var ord = filas.slice().sort(function (a, b) {
        if (o === 'n') return plano(a.getAttribute('data-n')).localeCompare(plano(b.getAttribute('data-n')));
        var x = parseFloat(a.getAttribute('data-' + o)), y = parseFloat(b.getAttribute('data-' + o));
        if (isNaN(x)) x = -Infinity;
        if (isNaN(y)) y = -Infinity;
        return y - x;
      });
      ord.forEach(function (r) { tb.appendChild(r); });
    }
    busca.addEventListener('input', aplica);
    orden.addEventListener('change', aplica);
  })();
})();

/* Cada cuaderno de pestañas bajo el mapa (financiera y judicial): una hoja a
   la vez dentro de su propio contenedor. Sin JavaScript se ven todas. */
(function () {
  Array.prototype.forEach.call(document.querySelectorAll('.pl-cuaderno'), function (cuad) {
    var bs = cuad.querySelectorAll('.pl-hoja-b');
    if (!bs.length) return;
    function pon(b) {
      Array.prototype.forEach.call(bs, function (x) {
        var on = x === b, h = document.getElementById(x.getAttribute('aria-controls'));
        x.setAttribute('aria-selected', on ? 'true' : 'false');
        x.tabIndex = on ? 0 : -1;
        if (h) h.hidden = !on;
      });
    }
    Array.prototype.forEach.call(bs, function (b, k) {
      b.addEventListener('click', function () { pon(b); });
      b.addEventListener('keydown', function (ev) {
        var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        var n = bs[(k + d + bs.length) % bs.length];
        pon(n); n.focus(); ev.preventDefault();
      });
    });
    pon(cuad.querySelector('.pl-hoja-b[aria-selected="true"]') || bs[0]);
  });
})();
