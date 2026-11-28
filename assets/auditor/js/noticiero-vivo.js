/* Auditavisión · «Lo último, verificado», en vivo (Ronda 50).
   Las notas que la administración publicó desde la hoja «Redacción» del panel
   (tabla noticiero_notas de Supabase) se ponen arriba de las notas escritas en
   la página. Si no hay red, si la base no contesta o si no hay ninguna
   publicada, la lista queda como la escribió herramientas/noticias.py.
   La base solo le deja leer al público las notas publicadas y, de ellas, solo
   las columnas de la nota. Todo se pinta como texto: nada de lo que llega se
   mete como HTML, y una liga solo se usa si es https (la del medio) o una
   página de la plataforma (las fuentes). */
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
    lista.classList.add('nt-ix-vivo');
    // Una liga a #nota-<slug> abre su nota.
    var h = location.hash.slice(1), dest = /^nota-[a-z0-9-]+$/.test(h) ? document.getElementById(h) : null;
    if (dest) { var det = dest.querySelector('details'); if (det) det.open = true; dest.scrollIntoView(); }
  }).catch(function () { clearTimeout(reloj); /* sin red: quedan las notas escritas en la página */ });
})();
