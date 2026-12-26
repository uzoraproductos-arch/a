/* «Recorrer Auditavisión» (Ronda 104D). Sin librerías, sin red y sin guardar nada en el navegador.
   - El recorrido: un paso a la vez. En celular (menos de 900 px) avanza solo, y se detiene al tocar o al
     pasar el cursor; quien pidió menos movimiento (prefers-reduced-motion) lo recorre a mano.
   - El explorador: una entidad y una vista a la vez. Las cifras ya vienen escritas en la página. */
(function () {
  'use strict';
  var raiz = document.getElementById('rec');
  if (!raiz) return;
  var botones = [].slice.call(raiz.querySelectorAll('[data-rec-ir]'));
  var marcos = [].slice.call(raiz.querySelectorAll('[data-rec-paso]'));
  var ahora = document.getElementById('recAhora');
  var ctl = document.getElementById('recCtl');
  var pausa = document.getElementById('recPausa');
  var angosto = window.matchMedia('(max-width: 899px)');
  var quieto = window.matchMedia('(prefers-reduced-motion: reduce)');
  var paso = 1, detenido = false, encima = false;

  function pinta(n) {
    paso = n;
    botones.forEach(function (b) {
      var k = +b.getAttribute('data-rec-ir');
      b.setAttribute('aria-expanded', k === n ? 'true' : 'false');
      if (k < n) b.setAttribute('data-rec-hecho', ''); else b.removeAttribute('data-rec-hecho');
    });
    marcos.forEach(function (m) {
      if (+m.getAttribute('data-rec-paso') === n) m.removeAttribute('data-rec-otra'); else m.setAttribute('data-rec-otra', '');
    });
    if (ahora) {
      var b = botones[n - 1], t = b && b.querySelector('.rec-paso-tx b'), d = b && b.querySelector('.rec-paso-tx small');
      ahora.textContent = '';
      if (t) {
        var fuerte = document.createElement('b');
        fuerte.textContent = n + ' de ' + botones.length + ' · ' + t.textContent;
        ahora.appendChild(fuerte);
        if (d) ahora.appendChild(document.createTextNode(' ' + d.textContent));
      }
    }
  }
  function anda() { return angosto.matches && !quieto.matches && !detenido; }
  function estado() {
    raiz.classList.toggle('rec-anda', anda());
    raiz.classList.toggle('rec-alto', encima || document.hidden);
    if (ctl) ctl.hidden = !(angosto.matches && !quieto.matches);
    if (pausa) {
      pausa.setAttribute('aria-pressed', detenido ? 'true' : 'false');
      pausa.textContent = detenido ? 'Reanudar el recorrido' : 'Pausar el recorrido';
    }
  }
  function reinicia() {
    /* Vuelve a arrancar la animación del segmento activo. */
    var i = botones[paso - 1] && botones[paso - 1].querySelector('.rec-paso-seg i');
    if (!i) return;
    i.style.animation = 'none';
    void i.offsetWidth;
    i.style.animation = '';
  }

  raiz.classList.add('rec-js');
  if (ahora) ahora.hidden = false;
  pinta(1);
  estado();

  botones.forEach(function (b) {
    b.addEventListener('click', function () {
      detenido = true;              /* quien toca un paso manda: el recorrido deja de avanzar solo */
      pinta(+b.getAttribute('data-rec-ir'));
      estado();
    });
    /* El segmento que termina de llenarse pasa al siguiente (solo cuando avanza solo). */
    var i = b.querySelector('.rec-paso-seg i');
    if (i) i.addEventListener('animationend', function () {
      if (!anda() || +b.getAttribute('data-rec-ir') !== paso) return;
      pinta(paso >= botones.length ? 1 : paso + 1);
      reinicia();
    });
  });
  var tour = raiz.querySelector('.rec-tour');
  if (tour) {
    tour.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { encima = true; estado(); } });
    tour.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { encima = false; estado(); } });
    /* Tocar el marco (leer, deslizar, seguir una liga) también lo detiene. */
    var marcosCaja = document.getElementById('recMarcos');
    if (marcosCaja) marcosCaja.addEventListener('pointerdown', function () { if (!detenido) { detenido = true; estado(); } });
    tour.addEventListener('focusin', function (e) { if (e.target !== pausa && !detenido && e.target.closest('#recMarcos')) { detenido = true; estado(); } });
  }
  if (pausa) pausa.addEventListener('click', function () { detenido = !detenido; estado(); if (!detenido) reinicia(); });
  document.addEventListener('visibilitychange', estado);
  [angosto, quieto].forEach(function (m) {
    if (m.addEventListener) m.addEventListener('change', estado); else if (m.addListener) m.addListener(estado);
  });
  /* Una dirección con #rec-paso-N abre ese paso. */
  var h = /^#rec-paso-(\d)$/.exec(location.hash);
  if (h && +h[1] >= 1 && +h[1] <= botones.length) { detenido = true; pinta(+h[1]); estado(); }

  /* --- El explorador: una entidad y una vista ------------------------------------------------------------------ */
  var pils = [].slice.call(raiz.querySelectorAll('button[data-rec-e]'));
  var tabs = [].slice.call(raiz.querySelectorAll('button[data-rec-v]'));
  var fichas = [].slice.call(raiz.querySelectorAll('.rec-ficha'));
  var leer = [].slice.call(raiz.querySelectorAll('.rec-leer'));
  var ent = pils[0] && pils[0].getAttribute('data-rec-e'), vista = tabs[0] && tabs[0].getAttribute('data-rec-v');
  function explora() {
    pils.forEach(function (p) { p.setAttribute('aria-pressed', p.getAttribute('data-rec-e') === ent ? 'true' : 'false'); });
    tabs.forEach(function (t) { t.setAttribute('aria-pressed', t.getAttribute('data-rec-v') === vista ? 'true' : 'false'); });
    fichas.forEach(function (f) {
      if (f.getAttribute('data-rec-e') === ent && f.getAttribute('data-rec-v') === vista) f.removeAttribute('data-rec-otra'); else f.setAttribute('data-rec-otra', '');
    });
    leer.forEach(function (l) {
      if (l.getAttribute('data-rec-v') === vista) l.removeAttribute('data-rec-otra'); else { l.setAttribute('data-rec-otra', ''); l.open = false; }
    });
  }
  pils.forEach(function (p) { p.addEventListener('click', function () { ent = p.getAttribute('data-rec-e'); explora(); }); });
  tabs.forEach(function (t) { t.addEventListener('click', function () { vista = t.getAttribute('data-rec-v'); explora(); }); });
})();
