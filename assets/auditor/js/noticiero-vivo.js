/* Auditavisión · «Lo último, verificado», en vivo (Ronda 50).
   Las notas que la administración publicó desde la hoja «Redacción» del panel
   (tabla noticiero_notas de Supabase) se ponen arriba de las notas escritas en
   la página. Si no hay red, si la base no contesta o si no hay ninguna
   publicada, la lista queda como la escribió herramientas/noticias.py.
   La base solo le deja leer al público las notas publicadas y, de ellas, solo
   las columnas de la nota. Todo se pinta como texto: nada de lo que llega se
   mete como HTML, y una liga solo se usa si es https (la del medio) o una
   página de la plataforma (las fuentes). */
/* El rotador de «Lo último, verificado» (Ronda 53). Las láminas vienen escritas en la página (herramientas/noticias.py,
   rotador()): aquí solo se alternan. Cambia sola cada 7 segundos, se detiene al pasar el cursor o al entrar con el
   teclado, tiene Anterior, Pausa y Siguiente, no rota sola si el lector pidió menos movimiento y se detiene cuando la
   pestaña no se ve. Las notas publicadas desde la mesa de redacción entran al frente con NtRot.suma(). */
(function () {
  'use strict';
  var caja = document.getElementById('ntRot'), pista = document.getElementById('ntRotPista');
  if (!caja || !pista) return;
  var ctl = caja.querySelector('.nt-rot-ctl'), cuenta = document.getElementById('ntRotN');
  var bPausa = caja.querySelector('[data-rot="pausa"]');
  var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CADA = 7000, i = 0, reloj = null, pausado = quieto, encima = false;

  function lams() { return Array.prototype.slice.call(pista.children); }
  function pinta(avisa) {
    var l = lams();
    if (!l.length) return;
    i = (i % l.length + l.length) % l.length;
    l.forEach(function (li, k) {
      var act = k === i, a = li.querySelector('a');
      li.classList.toggle('nt-rot-act', act);
      if (act) li.removeAttribute('aria-hidden'); else li.setAttribute('aria-hidden', 'true');
      if (a) a.tabIndex = act ? 0 : -1;
    });
    pista.setAttribute('aria-live', avisa ? 'polite' : 'off');
    if (cuenta) cuenta.textContent = (i + 1) + ' / ' + l.length;
  }
  function para() { if (reloj) { clearInterval(reloj); reloj = null; } }
  function anda() {
    para();
    if (pausado || encima || document.hidden || lams().length < 2) return;
    reloj = setInterval(function () { i += 1; pinta(false); }, CADA);
  }
  function ir(d) { i += d; pinta(true); anda(); }
  function pausa(p) {
    pausado = p;
    if (bPausa) {
      bPausa.setAttribute('aria-pressed', p ? 'true' : 'false');
      bPausa.setAttribute('aria-label', p ? 'Reanudar la rotación' : 'Pausar la rotación');
    }
    caja.classList.toggle('nt-rot-pausado', p);
    anda();
  }

  caja.classList.add('nt-rot-js');
  if (ctl) ctl.hidden = false;
  caja.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-rot]') : null;
    if (!b) return;
    var que = b.getAttribute('data-rot');
    if (que === 'ant') ir(-1); else if (que === 'sig') ir(1); else pausa(!pausado);
  });
  caja.addEventListener('mouseenter', function () { encima = true; para(); });
  caja.addEventListener('mouseleave', function () { encima = false; anda(); });
  caja.addEventListener('focusin', function () { encima = true; para(); });
  caja.addEventListener('focusout', function (e) { if (!caja.contains(e.relatedTarget)) { encima = false; anda(); } });
  caja.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { ir(-1); } else if (e.key === 'ArrowRight') { ir(1); } else { return; }
    var a = pista.children[i] && pista.children[i].querySelector('a');
    if (a && pista.contains(document.activeElement)) a.focus();
  });
  document.addEventListener('visibilitychange', anda);

  window.NtRot = {
    // Pone láminas al frente (las notas publicadas en vivo) y vuelve a empezar por la primera.
    suma: function (nuevas) {
      for (var k = nuevas.length - 1; k >= 0; k--) pista.insertBefore(nuevas[k], pista.firstChild);
      i = 0; pinta(false); anda();
    }
  };
  pausa(pausado);
  pinta(false);
})();

(function () {
  'use strict';
  var lista = document.querySelector('[data-nt-vivo]');
  var C = window.AvAcceso && window.AvAcceso.config;
  if (!lista || !C || !C.supabase || !C.anon || !window.fetch) return;

  var TEMA = { sat: 'SAT e impuestos', deuda: 'Deuda pública', contratos: 'Contratos públicos', corrupcion: 'Presunta corrupción', inversion: 'Inversión pública', finanzas: 'Finanzas públicas' };
  var COLS = 'slug,titulo,resumen,que_circulo,que_dicen_docs,que_falta,medio_origen,url_origen,fecha_origen,tema,pregunta_auditor,fuentes,verificada,publicada_en';

  function el(tag, clase, texto) {
    var e = document.createElement(tag);
    if (clase) e.className = clase;
    if (texto != null) e.textContent = texto;
    return e;
  }
  function dia(iso) {
    var d = new Date(iso);
    if (isNaN(d)) return '';
    var p = function (n) { return (n < 10 ? '0' : '') + n; };
    return p(d.getDate()) + '-' + p(d.getMonth() + 1) + '-' + d.getFullYear();
  }
  function https(u) { return typeof u === 'string' && /^https:\/\/[^\s<>"']+$/.test(u) ? u : ''; }
  function interna(u) { return typeof u === 'string' && /^[a-z0-9-]+\.html(#[\w-]+)?$/i.test(u) ? u : ''; }
  function parrafos(caja, titulo, texto) {
    if (!texto) return;
    caja.appendChild(el('h4', 'nt-vivo-h', titulo));
    String(texto).split(/\n+/).forEach(function (t) { if (t.trim()) caja.appendChild(el('p', '', t.trim())); });
  }

  function nota(x) {
    var li = el('li', 'nt-vivo');
    if (/^[a-z0-9-]+$/.test(x.slug || '')) li.id = 'nota-' + x.slug;
    var art = el('article', 'nt-vivo-art');
    var cab = el('p', 'nt-vivo-cab');
    var t = el('time', '', dia(x.publicada_en));
    if (x.publicada_en) t.setAttribute('datetime', String(x.publicada_en).slice(0, 10));
    cab.appendChild(t);
    cab.appendChild(el('span', 'nt-vivo-chip' + (x.verificada ? ' nt-vivo-ok' : ''), x.verificada ? 'Con documento' : 'Pendiente: sin documento en la base'));
    if (TEMA[x.tema]) cab.appendChild(el('span', 'nt-vivo-chip', TEMA[x.tema]));
    art.appendChild(cab);
    art.appendChild(el('b', 'nt-vivo-tit', x.titulo));
    if (x.resumen) art.appendChild(el('small', 'nt-vivo-res', x.resumen));

    var url = https(x.url_origen), medio = x.medio_origen || 'el medio';
    var origen = el('p', 'nt-vivo-origen', 'A partir de una nota de ' + medio + (x.fecha_origen ? ' (' + dia(x.fecha_origen) + ')' : '') + '. La nota de prensa es punto de partida, no fuente de cifras.');
    art.appendChild(origen);

    if (x.que_circulo || x.que_dicen_docs || x.que_falta) {
      var d = el('details', 'nt-vivo-det');
      d.appendChild(el('summary', '', 'Qué circuló, qué dicen los documentos y qué falta'));
      parrafos(d, 'Qué circuló', x.que_circulo);
      parrafos(d, 'Qué dicen los documentos', x.que_dicen_docs);
      parrafos(d, 'Qué falta', x.que_falta);
      var fu = (Array.isArray(x.fuentes) ? x.fuentes : []).filter(function (f) { return f && interna(f.ir) && f.tit; });
      if (fu.length) {
        d.appendChild(el('h4', 'nt-vivo-h', 'De dónde sale, en la plataforma'));
        var ul = el('ul', 'nt-vivo-fu');
        fu.slice(0, 8).forEach(function (f) {
          var a = el('a', '', f.tit); a.href = interna(f.ir);
          var i = el('li'); i.appendChild(a); ul.appendChild(i);
        });
        d.appendChild(ul);
      }
      art.appendChild(d);
    }

    var acc = el('p', 'nt-vivo-acc');
    if (url) {
      var a1 = el('a', 'nt-btn nt-btn-sec', 'Leer la nota en ' + medio);
      a1.href = url; a1.target = '_blank'; a1.rel = 'noopener noreferrer nofollow';
      acc.appendChild(a1);
    }
    var q = x.pregunta_auditor || x.titulo;
    if (q) {
      var a2 = el('a', 'nt-btn', 'Contrastar en el Auditor');
      a2.href = 'herramienta-inspector-pregunta.html?modo=periodista&q=' + encodeURIComponent(q) + '&listo=1';
      acc.appendChild(a2);
    }
    art.appendChild(acc);
    li.appendChild(art);
    return li;
  }

  // La misma nota, como lámina del rotador: lleva a su lugar en la lista de abajo (#nota-<slug>), donde está completa.
  function lamina(x) {
    var li = el('li', 'nt-rot-lam'), a = el('a');
    var ok = /^[a-z0-9-]+$/.test(x.slug || '');
    a.href = ok ? '#nota-' + x.slug : '#ntUltTit';
    var k = el('span', 'nt-rot-k', 'Redacción verificada · ');
    var t = el('time', '', dia(x.publicada_en));
    if (x.publicada_en) t.setAttribute('datetime', String(x.publicada_en).slice(0, 10));
    k.appendChild(t);
    a.appendChild(k);
    a.appendChild(el('b', '', x.titulo));
    if (x.resumen) a.appendChild(el('span', 'nt-rot-tx', x.resumen));
    a.appendChild(el('small', '', (x.verificada ? 'Con documento' : 'Pendiente: sin documento en la base') + (x.medio_origen ? ' · a partir de ' + x.medio_origen : '')));
    if (ok) a.addEventListener('click', function () {
      var dest = document.getElementById('nota-' + x.slug), det = dest && dest.querySelector('details');
      if (det) det.open = true;
    });
    li.appendChild(a);
    return li;
  }

  var corta = window.AbortController ? new AbortController() : null;
  var reloj = setTimeout(function () { if (corta) corta.abort(); }, 7000);
  fetch(C.supabase + '/rest/v1/noticiero_notas?select=' + COLS + '&estado=eq.publicada&order=publicada_en.desc&limit=5', {
    headers: { apikey: C.anon, Authorization: 'Bearer ' + C.anon, Accept: 'application/json' },
    signal: corta ? corta.signal : undefined
  }).then(function (r) { clearTimeout(reloj); return r.ok ? r.json() : []; }).then(function (filas) {
    if (!Array.isArray(filas) || !filas.length) return;
    var frag = document.createDocumentFragment();
    filas.forEach(function (x) { if (x && typeof x.titulo === 'string' && x.titulo) frag.appendChild(nota(x)); });
    if (!frag.childNodes.length) return;
    lista.insertBefore(frag, lista.firstChild);
    if (window.NtRot) window.NtRot.suma(filas.filter(function (x) { return x && typeof x.titulo === 'string' && x.titulo; }).map(lamina));
    lista.classList.add('nt-ix-vivo');
    // Una liga a #nota-<slug> abre su nota.
    var h = location.hash.slice(1), dest = /^nota-[a-z0-9-]+$/.test(h) ? document.getElementById(h) : null;
    if (dest) { var det = dest.querySelector('details'); if (det) det.open = true; dest.scrollIntoView(); }
  }).catch(function () { clearTimeout(reloj); /* sin red: quedan las notas escritas en la página */ });
})();
