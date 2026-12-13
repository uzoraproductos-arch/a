/* Auditavisión · Inversión y Megaobras › el Observatorio (Ronda 83, 11-12-2026; herramientas/mo_observatorio.py).
   Las cuatro pestañas de un Observatorio (una a la vez; el guion del <head> ya dejó elegida la de la dirección en
   <html data-mob>). Los filtros son de filtros3.js. Una liga con #ancla abre la pestaña donde vive esa ancla. Las pestañas que traían varios motores
   enseñan uno a la vez (Ronda 95: sus píldoras) y el puente al Auditor es el de lo que está a la vista. Aquí no se calcula
   ninguna cifra. No guarda nada.
   Prefijo: mob-. */
(function () {
  'use strict';
  var lista = document.getElementById('mobTabs');
  if (!lista) return;
  var raiz = document.documentElement;
  var tabs = Array.prototype.slice.call(lista.querySelectorAll('[role="tab"]'));
  var paneles = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
  if (!tabs.length || paneles.indexOf(null) >= 0) { raiz.removeAttribute('data-mob'); return; }

  function ancla() { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } }
  function panelDe(id) {
    var el = id ? document.getElementById(id) : null;
    while (el && !(el.hasAttribute && el.hasAttribute('data-mob-panel'))) el = el.parentNode;
    return el && el.id ? el.id : '';
  }
  /* Ronda 95 · un solo motor a la vez: las sub-vistas de una pestaña ([data-mob-vista]) y sus píldoras. */
  var pils = Array.prototype.slice.call(document.querySelectorAll('[data-mob-pils] [role="tab"]'));
  function vistaDe(el) {
    while (el && !(el.hasAttribute && el.hasAttribute('data-mob-vista'))) el = el.parentNode;
    return el && el.hasAttribute ? el : null;
  }
  function abreVista(v) {
    Array.prototype.forEach.call(v.parentNode.children, function (h) {
      if (h.hasAttribute('data-mob-vista')) h.classList.toggle('mob-vista-on', h === v);
    });
    pils.forEach(function (p) {
      var suya = document.getElementById(p.getAttribute('aria-controls'));
      if (!suya || suya.parentNode !== v.parentNode) return;
      p.setAttribute('aria-selected', String(suya === v));
      p.tabIndex = suya === v ? 0 : -1;
    });
  }
  /* El puente al Auditor de lo que está a la vista: la sub-vista elegida o, si no tiene el suyo, su pestaña. Las ligas
     vienen escritas en la página (una pregunta del banco, su modo y &listo=1): aquí solo se enseña la que toca. */
  function puente() {
    var caja = document.getElementById('mobPuente');
    if (!caja) return;
    var id = raiz.getAttribute('data-mob'), panel = id ? document.getElementById(id) : null;
    var v = panel ? panel.querySelector('.mob-vista-on') : null;
    var ctx = Array.prototype.slice.call(caja.querySelectorAll('[data-mob-ctx]'));
    var por = function (k) { return ctx.filter(function (a) { return a.getAttribute('data-mob-ctx') === k; })[0]; };
    var toca = (v && por(v.getAttribute('data-mob-vista'))) || por(id) || null;
    ctx.forEach(function (a) { a.hidden = a !== toca; });
    Array.prototype.forEach.call(caja.querySelectorAll('[data-mob-gen]'), function (g) {
      g.hidden = !!toca && g.getAttribute('data-mob-gen') === toca.getAttribute('data-modo');
    });
  }
  function abre(id) {
    raiz.setAttribute('data-mob', id);
    tabs.forEach(function (t, i) {
      var si = paneles[i].id === id;
      t.setAttribute('aria-selected', String(si));
      t.tabIndex = si ? 0 : -1;
      paneles[i].hidden = !si;
    });
    puente();
  }
  function eligeVista(p, foco) {
    var v = document.getElementById(p.getAttribute('aria-controls'));
    if (!v) return;
    abreVista(v);
    puente();
    try { history.replaceState(null, '', location.pathname + location.search + p.getAttribute('href')); } catch (e) { /* sin historial */ }
    if (foco) p.focus();
  }
  document.addEventListener('click', function (ev) {
    var p = ev.target.closest ? ev.target.closest('[data-mob-pils] [role="tab"]') : null;
    if (!p || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    ev.preventDefault();
    eligeVista(p, false);
  });
  document.addEventListener('keydown', function (ev) {
    var p = document.activeElement, caja = p && p.parentNode;
    if (!caja || !caja.hasAttribute || !caja.hasAttribute('data-mob-pils')) return;
    var suyas = pils.filter(function (x) { return x.parentNode === caja; }), i = suyas.indexOf(p), n = suyas.length, k = ev.key;
    if (i < 0) return;
    if (k === ' ' || k === 'Spacebar') { ev.preventDefault(); eligeVista(p, true); return; }
    var j = k === 'ArrowRight' ? (i + 1) % n : k === 'ArrowLeft' ? (i + n - 1) % n : k === 'Home' ? 0 : k === 'End' ? n - 1 : -1;
    if (j < 0) return;
    ev.preventDefault();
    eligeVista(suyas[j], true);
  });
  function elige(i, foco) {
    var p = paneles[i];
    abre(p.id);
    try { history.replaceState(null, '', location.pathname + location.search + '#' + p.id); } catch (e) { /* sin historial */ }
    if (foco) tabs[i].focus();
    if (lista.getBoundingClientRect().top < 0) lista.scrollIntoView();
  }
  lista.addEventListener('click', function (ev) {
    var t = ev.target.closest ? ev.target.closest('[role="tab"]') : null;
    if (!t || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    ev.preventDefault();
    elige(tabs.indexOf(t), false);
  });
  lista.addEventListener('keydown', function (ev) {
    var i = tabs.indexOf(document.activeElement), n = tabs.length, k = ev.key;
    if (i < 0) return;
    if (k === ' ' || k === 'Spacebar') { ev.preventDefault(); elige(i, true); return; }
    var j = k === 'ArrowRight' ? (i + 1) % n : k === 'ArrowLeft' ? (i + n - 1) % n : k === 'Home' ? 0 : k === 'End' ? n - 1 : -1;
    if (j < 0) return;
    ev.preventDefault();
    elige(j, true);
  });
  function llega(mover) {
    var h = ancla(), id = panelDe(h);
    if (!id) return false;
    var el = document.getElementById(h), v = vistaDe(el);
    if (v) abreVista(v);
    // Lo plegado (cómo se calcula, tablas de consulta) se abre si la liga lleva adentro.
    for (var d = el; d && d !== document.body; d = d.parentNode) if (d.tagName === 'DETAILS' && !d.open) d.open = true;
    abre(id);
    if (mover && el && el !== document.getElementById(id)) el.scrollIntoView();
    return true;
  }
  // Una liga de la página (o «atrás») que cambia el #ancla: se abre su pestaña y se llega a ella.
  window.addEventListener('hashchange', function () { llega(true); });
  if (!llega(true)) abre(raiz.getAttribute('data-mob') || paneles[0].id);
  /* Al entrar con un #ancla de adentro, las aplicaciones de arriba terminan de pintarse después y la empujan: se vuelve a
     llegar a ella una vez, salvo que el lector ya haya movido la página. */
  (function () {
    var h = ancla(), el = h ? document.getElementById(h) : null, movio = false;
    if (!el || el.hasAttribute('data-mob-panel')) return;
    function suyo() { movio = true; }
    ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (e) { window.addEventListener(e, suyo, { passive: true, once: true }); });
    setTimeout(function () {
      if (!movio && ancla() === h && Math.abs(el.getBoundingClientRect().top) > 220) el.scrollIntoView({ behavior: 'instant' });
    }, 1200);
  })();
})();
