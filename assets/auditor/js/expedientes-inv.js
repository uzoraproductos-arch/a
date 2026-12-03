/* Los Expedientes de investigación (herramientas/expedientes_inv.py).
   Dos cosas: el Centro de Investigaciones (pestañas, buscador, canales y «Mi portafolio») y «En el radar»: los
   titulares del día que tocan el caso, leídos de la bandeja de la Mesa de
   redacción (docs/noticias/bandeja.json). Solo titular, medio, fecha y liga,
   rotulados «sin verificar»: un titular nunca es fuente. */
(function () {
  'use strict';
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function plano(s) {
    return ' ' + String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9ñ]+/g, ' ').trim() + ' ';
  }

  /* El Centro de Investigaciones (Ronda 61): tres pestañas sobre las mismas investigaciones, con el buscador, los seis
     canales y, en los expedientes, el filtro por estado. Sin JavaScript las tres secciones se ven una tras otra. */
  var mando = document.getElementById('ciMando'), pintaP = null;
  if (mando) {
    mando.classList.remove('ci-sin-js');
    var busca = document.getElementById('ciBusca'), nada = document.getElementById('ciNada');
    var paneles = Array.prototype.slice.call(document.querySelectorAll('[data-ci-panel]'));
    var tabs = Array.prototype.slice.call(mando.querySelectorAll('.ci-tab'));
    var canal = '', estado = '', actual = 'auditorias';
    var filtra = function () {
      var q = plano(busca.value).trim(), hay = 0;
      Array.prototype.forEach.call(document.querySelectorAll('.ci-tarjeta, .ci-exp, .ci-p'), function (t) {
        var exp = t.classList.contains('ci-exp'), c = t.getAttribute('data-ci-canal') || '';
        var ok = (!q || (' ' + (t.getAttribute('data-ci-tx') || '') + ' ').indexOf(q) >= 0) && (!canal || c === canal) &&
          (!exp || estado === '' || t.getAttribute('data-ci-ab') === estado);
        t.hidden = !ok;
        if (ok && t.closest('#' + actual)) hay++;
      });
      Array.prototype.forEach.call(document.querySelectorAll('.ci-p-grupo'), function (g) { g.hidden = !g.querySelector('.ci-p:not([hidden])'); });
      var vacioP = document.getElementById('xiPortVacio');
      if (nada) nada.hidden = hay > 0 || (actual === 'portafolio' && vacioP && !vacioP.hidden);
    };
    var abre = function (id, mueve) {
      if (!paneles.some(function (p) { return p.id === id; })) return false;
      actual = id;
      paneles.forEach(function (p) { p.hidden = p.id !== id; });
      tabs.forEach(function (t) {
        var si = t.getAttribute('data-ci-tab') === id;
        t.classList.toggle('ci-tab-on', si);
        if (si) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current');
      });
      filtra();
      if (mueve) mando.scrollIntoView({ block: 'start' });
      return true;
    };
    tabs.forEach(function (t) {
      t.addEventListener('click', function (ev) {
        ev.preventDefault();
        var id = t.getAttribute('data-ci-tab');
        abre(id, false);
        try { history.replaceState(null, '', location.pathname + location.search + '#' + id); } catch (e) { /* nada */ }
      });
    });
    busca.addEventListener('input', filtra);
    var ponCanal = function (c) {
      canal = c;
      Array.prototype.forEach.call(mando.querySelectorAll('.ci-canal'), function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-ci-canal') === c ? 'true' : 'false'); });
      filtra();
    };
    Array.prototype.forEach.call(mando.querySelectorAll('.ci-canal'), function (b) {
      b.addEventListener('click', function () { ponCanal(b.getAttribute('data-ci-canal')); });
    });
    Array.prototype.forEach.call(document.querySelectorAll('.xi-filtro'), function (b) {
      b.addEventListener('click', function () {
        estado = b.getAttribute('data-xi-f');
        Array.prototype.forEach.call(document.querySelectorAll('.xi-filtro'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        filtra();
      });
    });
    var c0 = (/[?&]canal=([a-z-]+)/.exec(location.search) || [])[1];
    if (c0 && mando.querySelector('.ci-canal[data-ci-canal="' + c0 + '"]')) canal = c0;
    var deHash = function (mueve) { var h = (location.hash || '').slice(1); return abre(h, mueve); };
    if (!deHash(false)) abre('auditorias', false);
    ponCanal(canal);
    window.addEventListener('hashchange', function () { deHash(true); });

    /* Mi portafolio: lo que guardaste (av-portafolio), solo en este navegador, en tres grupos. De una investigación o
       un expediente guardado se enseña su miniatura y su canal, leídos de su tarjeta de esta misma página. */
    var port = document.getElementById('xiPort'), grupos = document.getElementById('ciPortGrupos'), cuenta = document.getElementById('ciPortN');
    var leeP = function () { try { var l = JSON.parse(localStorage.getItem('av-portafolio') || '[]'); return Array.isArray(l) ? l : []; } catch (e) { return []; } };
    var MARCA = '<svg class="avb-i" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" ' +
      'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-6-4-6 4z"%s/></svg>';
    var marcas = function () {
      var l = leeP();
      Array.prototype.forEach.call(document.querySelectorAll('[data-av-guarda]'), function (b) {
        var si = l.some(function (x) { return x && x.u === b.getAttribute('data-u'); });
        b.disabled = si;
        b.setAttribute('aria-pressed', si ? 'true' : 'false');
        b.innerHTML = MARCA.replace('%s', si ? ' fill="currentColor"' : '') + '<span>' + (si ? 'Guardado' : 'Guardar en mi portafolio') + '</span>';
      });
    };
    var tarjetaDe = function (u) {
      var t = null;
      Array.prototype.forEach.call(document.querySelectorAll('[data-ci-u]'), function (x) { if (x.getAttribute('data-ci-u') === u) t = x; });
      return t;
    };
    pintaP = function () {
      var todo = leeP(), l = todo.filter(function (x) { return x && x.q && (x.s || x.u || x.o === 'auditor'); });
      var G = [['au', 'Auditorías en imágenes guardadas', []], ['ex', 'Expedientes guardados', []], ['rev', 'Revisiones del Inspector y del Auditor', []]];
      l.forEach(function (x) {
        var u = x.u || '', t = u ? tarjetaDe(u) : null, k = /^expediente-/.test(u) ? 1 : /^auditoria-/.test(u) ? 0 : 2;
        var liga = u || (x.o === 'auditor' ? port.getAttribute('data-auditor') + '?q=' + encodeURIComponent(x.q)
          : port.getAttribute('data-revisa') + '?s=' + encodeURIComponent(x.s) + '&q=' + encodeURIComponent(x.q));
        var mini = t ? document.querySelector('.ci-tarjeta[data-ci-id="' + t.getAttribute('data-ci-id') + '"] img') : null;
        var chip = t ? t.querySelector('.ci-chip') : null;
        G[k][2].push('<li class="ci-p" data-ci-canal="' + esc(t ? t.getAttribute('data-ci-canal') : '') + '" data-ci-tx="' +
          esc(plano((x.t || x.q) + ' ' + (t ? t.getAttribute('data-ci-tx') : '')).trim()) + '">' +
          (mini ? '<img src="' + esc(mini.getAttribute('src')) + '" alt="" loading="lazy" width="480" height="268">' : '') +
          '<div class="ci-p-tx">' + (chip ? '<span class="ci-chip">' + chip.innerHTML + '</span>' : '') +
          '<a class="ci-p-tit" href="' + esc(liga) + '">' + esc(x.t || x.q) + '</a>' +
          '<small>' + (x.f ? 'Guardado el ' + esc(x.f) : 'Guardado') + '</small>' +
          '<div class="ci-acc">' + (x.dic ? '<a class="ci-liga" href="' + esc(x.dic) + '" target="_blank" rel="noopener"><span>Su dictamen</span></a>' : '') +
          '<button type="button" class="ci-quita" data-ci-quita="' + todo.indexOf(x) + '"><span>Quitar</span></button></div></div></li>');
      });
      document.getElementById('xiPortVacio').hidden = l.length > 0;
      grupos.innerHTML = G.filter(function (g) { return g[2].length; }).map(function (g) {
        return '<section class="ci-p-grupo"><h3>' + g[1] + ' <small>' + g[2].length + '</small></h3><ul class="ci-p-lista">' + g[2].join('') + '</ul></section>';
      }).join('');
      if (cuenta) { cuenta.hidden = !l.length; cuenta.textContent = String(l.length); }
      marcas();
      filtra();
    };
    grupos.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('[data-ci-quita]') : null;
      if (!b) return;
      var l = leeP();
      l.splice(parseInt(b.getAttribute('data-ci-quita'), 10), 1);
      try { localStorage.setItem('av-portafolio', JSON.stringify(l)); } catch (e) { /* nada */ }
      pintaP();
    });
    pintaP();
    window.addEventListener('storage', function (ev) { if (ev.key === 'av-portafolio') pintaP(); });
    /* «Guardar» lo escribe volver-auditor.js en el mismo clic: el portafolio se vuelve a pintar justo después. */
    document.addEventListener('click', function (ev) {
      if (ev.target.closest && ev.target.closest('[data-av-guarda]')) setTimeout(pintaP, 0);
    });
  }

  /* El dictamen integrado se imprime o se guarda como PDF. */
  var imp = document.getElementById('xiImprime');
  if (imp) imp.addEventListener('click', function () { window.print(); });

  /* «Tus dictámenes de este caso»: los que generaste en el chat y tocan este
     expediente. Viven solo en este navegador (av-dics, lo escribe asistente.js). */
  var mios = document.getElementById('xiMios');
  if (mios) {
    var lee = function () {
      try { var l = JSON.parse(localStorage.getItem('av-dics') || '[]'); return Array.isArray(l) ? l : []; } catch (e) { return []; }
    };
    var pintaMios = function () {
      var ex = mios.getAttribute('data-ex'), l = lee().filter(function (x) { return x && x.ex === ex && x.q && /^\?/.test(x.u || ''); });
      mios.hidden = !l.length;
      if (!l.length) { mios.innerHTML = ''; return; }
      mios.innerHTML = '<p><b>🧾 Tus dictámenes de este caso</b> · ' + l.length + '</p>' +
        '<p class="xi-chico">Los que generaste en el chat y tocan este expediente. Se guardan solo en este navegador: nadie más los ve.</p>' +
        '<ol class="xi-dics-lista">' + l.map(function (x) {
          return '<li><a href="' + esc(mios.getAttribute('data-dic') + x.u) + '" target="_blank" rel="noopener"><span class="xi-dic-de">' +
            esc((x.fo ? x.fo + ' · ' : '') + (x.f || '')) + '</span>' + esc(x.q) + ' <span aria-hidden="true">➔</span></a></li>';
        }).join('') + '</ol><button type="button" class="xi-boton xi-mios-borra" id="xiMiosBorra">🗑️ Borrar mi lista de este caso</button>';
      document.getElementById('xiMiosBorra').addEventListener('click', function () {
        try { localStorage.setItem('av-dics', JSON.stringify(lee().filter(function (x) { return x && x.ex !== ex; }))); } catch (e) { /* nada */ }
        pintaMios();
      });
    };
    pintaMios();
  }

  /* El radar de un expediente. */
  var radar = document.getElementById('xiRadar');
  if (!radar) return;
  var ks = [];
  try { ks = JSON.parse(radar.getAttribute('data-k')) || []; } catch (e) { ks = []; }
  var vacio = function (tx) { radar.innerHTML = '<p class="xi-vacio">' + tx + '</p>'; };
  if (!window.fetch) { vacio('Tu navegador no puede leer la recolección del día.'); return; }
  fetch(radar.getAttribute('data-bandeja'), { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (b) {
    var vistos = {}, notas = ((b && b.notas) || []).filter(function (x) {
      var t = plano(x.titulo), g = x.grupo || x.url;
      if (vistos[g] || !/^https?:\/\//.test(x.url || '')) return false;
      if (!ks.some(function (k) { return t.indexOf(' ' + k + ' ') >= 0; })) return false;
      vistos[g] = 1;
      return true;
    }).slice(0, 8);
    if (!notas.length) {
      vacio('La recolección' + (b && b.actualizado ? ' del ' + esc(b.actualizado) : '') + ' no trae titulares de este caso. Cuando aparezca uno, saldrá aquí solo.');
      return;
    }
    radar.innerHTML = '<span class="xi-sinver">Sin verificar · recolección del ' + esc(b.actualizado || 'día') + '</span><ol>' + notas.map(function (x) {
      return '<li><a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(x.titulo) + ' ↗</a>' +
        '<small>' + esc(x.medio || '') + (x.fecha ? ' · ' + esc(x.fecha) : '') + '</small></li>';
    }).join('') + '</ol><p class="xi-chico">Son titulares de prensa: punto de partida, no fuente. Para cotejar uno, llévalo a <a href="noticias-verifica.html#verifica">Verifica una noticia</a>.</p>';
  }, function () { vacio('No se pudo leer la recolección del día. Vuelve a intentarlo más tarde.'); });
})();
