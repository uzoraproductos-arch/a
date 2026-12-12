/* Auditavisión · Inversión y Megaobras › el Observatorio (Ronda 83, 11-12-2026; herramientas/mo_observatorio.py).
   Las cuatro pestañas de un Observatorio (una a la vez; el guion del <head> ya dejó elegida la de la dirección en
   <html data-mob>). Los filtros son de filtros3.js. Una liga con #ancla abre la pestaña donde vive esa ancla. Aquí no se calcula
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
  function abre(id) {
    raiz.setAttribute('data-mob', id);
    tabs.forEach(function (t, i) {
      var si = paneles[i].id === id;
      t.setAttribute('aria-selected', String(si));
      t.tabIndex = si ? 0 : -1;
      paneles[i].hidden = !si;
    });
  }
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
    abre(id);
    var el = document.getElementById(h);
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
