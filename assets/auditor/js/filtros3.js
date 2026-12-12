/* Auditavisión · el filtro en 3 vías (Ronda 84, 12-12-2026). Lo usan los Observatorios (herramientas/mo_observatorio.py
   y am_observatorio.py: filtro3()). Tres maneras de filtrar la misma lista, que se combinan:
     1. vistas listas, a un toque ([data-f3-pre]: una a la vez; «Todos» las quita);
     2. selección múltiple ([data-f3-k][data-f3-v], con aria-pressed: dentro de un grupo suma, entre grupos cruza);
     3. búsqueda libre (input[data-f3-q]).
   Cada renglón ([data-f3-item]) dice en sus atributos a qué grupo pertenece (data-<k>) y qué vistas cumple (data-p).
   Aquí no se calcula ninguna cifra: el conteo se cuenta de los renglones que quedan a la vista. No guarda nada. */
(function () {
  'use strict';
  function plano(t) {
    t = String(t || '').toLowerCase();
    try { t = t.normalize('NFD').replace(/[̀-ͯ]/g, ''); } catch (e) { /* sin normalize */ }
    return t;
  }
  Array.prototype.slice.call(document.querySelectorAll('[data-f3]')).forEach(function (caja) {
    var zona = document.getElementById(caja.getAttribute('data-f3'));
    if (!zona) return;
    var items = Array.prototype.slice.call(zona.querySelectorAll('[data-f3-item]'));
    var grupos = Array.prototype.slice.call(zona.querySelectorAll('[data-f3-grupo]'));
    var pres = Array.prototype.slice.call(caja.querySelectorAll('[data-f3-pre]'));
    var chips = Array.prototype.slice.call(caja.querySelectorAll('[data-f3-k]'));
    var q = caja.querySelector('[data-f3-q]');
    var cuenta = caja.querySelector('[data-f3-cuenta]');
    var limpiar = caja.querySelector('[data-f3-limpiar]');
    var que = caja.getAttribute('data-f3-que') || 'renglones', art = caja.getAttribute('data-f3-art') || 'los';
    if (!items.length) return;
    items.forEach(function (el) { el._tx = plano(el.textContent); el._p = ' ' + (el.getAttribute('data-p') || '') + ' '; });
    var pre = '';
    function pinta() {
      var sel = {}, hay = !!pre, n = 0, tx = q ? plano(q.value).trim() : '';
      chips.forEach(function (c) {
        if (c.getAttribute('aria-pressed') !== 'true') return;
        var k = c.getAttribute('data-f3-k');
        (sel[k] = sel[k] || []).push(c.getAttribute('data-f3-v'));
        hay = true;
      });
      if (tx) hay = true;
      items.forEach(function (el) {
        var si = !pre || el._p.indexOf(' ' + pre + ' ') >= 0;
        for (var k in sel) { if (si && sel[k].indexOf(el.getAttribute('data-' + k) || '') < 0) si = false; }
        if (si && tx && el._tx.indexOf(tx) < 0) si = false;
        el.hidden = !si;
        if (si) n += 1;
      });
      grupos.forEach(function (g) { g.hidden = hay && !g.querySelectorAll('[data-f3-item]:not([hidden])').length; });
      pres.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-f3-pre') === pre)); });
      if (limpiar) limpiar.hidden = !hay;
      if (cuenta) {
        cuenta.textContent = !hay ? 'Se muestran ' + art + ' ' + items.length + ' ' + que + '.' :
          n ? 'Se muestran ' + n + ' de ' + items.length + ' ' + que + '.' : 'Nada cumple esos filtros. Quita alguno o limpia todo.';
      }
    }
    pres.forEach(function (b) { b.addEventListener('click', function () { pre = b.getAttribute('data-f3-pre'); pinta(); }); });
    chips.forEach(function (c) {
      c.addEventListener('click', function () { c.setAttribute('aria-pressed', String(c.getAttribute('aria-pressed') !== 'true')); pinta(); });
    });
    if (q) q.addEventListener('input', pinta);
    if (limpiar) limpiar.addEventListener('click', function () {
      pre = '';
      chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false'); });
      if (q) q.value = '';
      pinta();
    });
    caja.hidden = false;
    pinta();
  });
})();
