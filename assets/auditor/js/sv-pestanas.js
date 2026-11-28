/* Las cuatro pestañas de servicios.html (Ronda 46, 28-11-2026; herramientas/servicios_planes.py: PESTANAS y cabeza()).
   Cada pestaña es la liga a su sección: aquí se vuelven pestañas de verdad (una a la vez, sin brincos). El guion del
   <head> ya dejó elegida la de la dirección en <html data-svp>; sin este archivo las ligas siguen sirviendo.
   Una liga con #ancla abre la pestaña donde vive esa ancla. No guarda nada. */
(function () {
  'use strict';
  var lista = document.getElementById('svpTabs');
  if (!lista) return;
  var raiz = document.documentElement;
  var tabs = Array.prototype.slice.call(lista.querySelectorAll('[role="tab"]'));
  var paneles = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
  if (!tabs.length || paneles.indexOf(null) >= 0) { raiz.removeAttribute('data-svp'); return; }
  function ancla() { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } }
  // El panel donde vive un id (o '' si no vive en ninguno).
  function panelDe(id) {
    var el = id ? document.getElementById(id) : null;
    while (el && !(el.hasAttribute && el.hasAttribute('data-svp-panel'))) el = el.parentNode;
    return el && el.id ? el.id : '';
  }
  function abre(id) {
    raiz.setAttribute('data-svp', id);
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
    // Si la barra quedó pegada arriba (la página iba bajada), el panel nuevo empieza a la vista, sin animación.
    if (lista.getBoundingClientRect().top <= 1 && p.getBoundingClientRect().top < 0) p.scrollIntoView();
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
  // Una liga de la página (o «atrás») que cambia el #ancla: se abre su pestaña y se llega a ella.
  window.addEventListener('hashchange', function () {
    var h = ancla(), id = panelDe(h) || (raiz.getAttribute('data-svp') === h ? h : '');
    if (!id) return;
    abre(id);
    var el = document.getElementById(h);
    if (el) el.scrollIntoView();
  });
  var h0 = ancla(), id0 = panelDe(h0) || raiz.getAttribute('data-svp') || paneles[0].id;
  if (!document.getElementById(id0) || paneles.every(function (p) { return p.id !== id0; })) id0 = paneles[0].id;
  abre(id0);
  if (h0 && h0 !== id0 && panelDe(h0)) { var e0 = document.getElementById(h0); if (e0) e0.scrollIntoView(); }
})();
