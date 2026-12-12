/* Auditavisión · «Volver al Auditor» (24-10-2026, pedido del autor).
   Cuando el lector sale del chat por un enlace de una respuesta («Saber
   más», un expediente, una página de la plataforma), la página a la que
   llega le ofrece regresar: un botón flotante abajo a la izquierda. La
   plática lo espera tal como la dejó (asistente.js la guarda en la pestaña).
   La seña vive en sessionStorage y se borra al volver al chat o con la equis. Desde la Ronda 26C sale en toda página
   fuera del Auditor (ver pon()). */
(function () {
  'use strict';
  var CHAT = 'herramienta-inspector-pregunta.html', SENA = 'av-volver';
  var aqui = location.pathname.split('/').pop();
  /* Dentro del chat (24-10-2026, pedido del autor): el Auditor abre las seis
     aplicaciones del Modo Inspector en un marco de su respuesta. La página se
     muestra sola, sin cabecera, menú ni pie, y sus enlaces a otras páginas
     salen a la pestaña entera (con la seña para volver). El marco se llama
     «av-en-chat»: el nombre sobrevive a las navegaciones dentro de él. */
  var enChat = false;
  try { enChat = window.self !== window.top && window.top.location.origin === location.origin && window.name === 'av-en-chat'; } catch (e) { enChat = false; }
  if (enChat) {
    document.documentElement.classList.add('av-en-chat');
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('a[href]') : null;
      if (!a || ev.defaultPrevented || a.target) return;
      if (a.origin === location.origin && a.pathname === location.pathname) return;
      a.target = '_top';
      try { sessionStorage.setItem(SENA, '1'); } catch (e) { /* nada */ }
    });
    return;
  }
  /* Todo pasa por el Auditor (decisión del autor, 19-11-2026: «entre pestañas no se
     vinculan: todo es a través del Auditor»). Las ligas de las páginas ya llegan
     mudadas al chat (servicios_fichas.por_auditor_html); esta es la red para las que
     arma el navegador (la ficha del Planisferio, por ejemplo): al tocar una liga a
     otra pestaña, se cambia por la del chat con la pregunta y ?abre=. La regla de
     cada pestaña es la de pestana_de() en servicios_fichas.py. */
  var EXC = { 'periodismo-en-riesgo.html': 'Noticiero', 'indice.html': 'Auditor', 'pendientes.html': 'Auditor', 'base-al-dia.html': 'Auditor', 'mis-respuestas.html': 'Auditor', 'mi-cuenta.html': 'Auditor', 'administracion-codigos.html': 'Administración' };
  /* traslado */
  /* La Enciclopedia se volvió Planisferio (Ronda 7, 22-11-2026): la regla gemela de
     herramientas/traslado.py (la prueba con `traslado.py --prueba`). */
  var TR_PRIV = ["enciclopedia-auditavision.html", "sigue-el-dinero.html", "descarga-los-datos.html", "aprende.html"], TR_BIB = /^(diccionario|biblioteca-(?:colecciones|base|terminos|encargo)|glosario|fuentes-oficiales|marco-legal|preguntas-frecuentes|expedientes-investigacion|expediente-[a-z0-9-]+)\.html$/, TR_NOT = /^garantias(-[a-z0-9-]+)?\.html$/, TR_AUD = ["herramienta-inspector-pregunta.html", "herramienta-inspector-dictamen.html"];
  var TR_REGLAS = [
    [/^(numeros-egreso-(adefas|costo-financiero)|numeros-la-deuda)\.html$/, 'deuda'],
    [/^(herramienta-megaobras(-[a-z0-9-]+)?|contratos-publicos)\.html$/, 'inversion'],
    [/^(herramienta-ambiente(-[a-z0-9-]+)?|datos-(medio-ambiente|ambiente-[a-z0-9-]+|justicia-ambiental(-[a-z0-9-]+)?)|aprende-recursos-naturales|contexto-dimensional-ambiental)\.html$/, 'ambiental'],
    [/^(datos-(poder-legislativo|legislativo-[a-z0-9-]+)|marco-legal-tres-niveles)\.html$/, 'legislativa'],
    [/^datos-(poder-judicial|judicial-[a-z0-9-]+)\.html$/, 'judicial'],
    [/^datos-salud(-[a-z0-9-]+)?\.html$/, 'salud'],
    [/^contexto-dimensional-social\.html$/, 'social'],
    [/^aprende-fraude-en-numeros\.html$/, 'penal'],
    [/^(herramienta-inspector(-[a-z0-9-]+)?|expedientes|informes-[a-z0-9-]+|datos-administracion-publica(-[a-z0-9-]+)?|aprende-auditoria|numeros-herramientas-del-auditor)\.html$/, 'administracion'],
    [/^fiscal-[a-z0-9-]+\.html$/, 'financiera'],
    [/^pld-[a-z0-9-]+\.html$/, 'financiera'],
    [/^(numeros-[a-z0-9-]+|datos-[a-z0-9-]+|radar-[a-z0-9-]+|contexto-dimensional-[a-z0-9-]+|herramienta-calculadora(-[a-z0-9-]+)?|simulador-presupuesto)\.html$/, 'financiera']
  ];
  function traslado(f) {
    if (TR_PRIV.indexOf(f) >= 0) return 'Administración';
    if (TR_BIB.test(f)) return 'Comunidad';
    if (TR_NOT.test(f)) return 'Noticiero';
    if (TR_AUD.indexOf(f) >= 0) return null;
    for (var i = 0; i < TR_REGLAS.length; i++) if (TR_REGLAS[i][0].test(f)) return 'Planisferio';
    return null;
  }
  /* fin traslado */
  function pestana(f) {
    if (EXC[f]) return EXC[f];
    if (f === CHAT || f === 'herramienta-inspector-dictamen.html') return 'Auditor';
    if (!f || f === 'index.html') return null;
    if (traslado(f)) return traslado(f);
    if (/^servicios?(-|\.html)/.test(f)) return 'Servicios';
    if (f.indexOf('planisferio') === 0) return 'Planisferio';
    if (f.indexOf('noticias') === 0) return 'Noticiero';
    return 'Comunidad';
  }
  var mia = pestana(aqui || 'index.html');
  if (mia && mia !== 'Auditor') {
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('a[href]') : null;
      if (!a || a.origin !== location.origin || !a.closest('main') || a.closest('.pt-cajon, .apartado-migas, .site-top-nav')) return;
      var f = a.pathname.split('/').pop(), t = pestana(f);
      if (!/\.html$/.test(f) || !t || t === mia || t === 'Auditor' || a.hasAttribute('data-directa')) return;
      /* Una página propia del Planisferio que liga a su original se queda en ella
         (planisferio_espejo.py, 19-11-2026). */
      if (aqui === 'planisferio-ficha-' + f) { a.href = aqui + a.search + a.hash; return; }
      var b = a.querySelector('b'), q = ((b || a).textContent || '').replace(/\s+/g, ' ').replace(/[➔→›»]/g, '').trim();
      if (q.length < 4 || q.length > 140) q = f.replace(/\.html$/, '').replace(/-/g, ' ');
      a.href = CHAT + '?q=' + encodeURIComponent(q) + '&abre=' + encodeURIComponent(f + a.search + a.hash);
    }, true);
  }
  /* Ronda 26C (26-11-2026): el botón flotante sale en toda página fuera del Auditor, no solo al llegar desde una
     respuesta. Si la pestaña guarda una plática (av-chat), invita a volver a ella; si no, es un acceso discreto para
     preguntar. Se oculta con la equis por lo que dure la pestaña (av-volver-oculto). Nunca en la entrada, el dictamen,
     el panel de la administración ni dentro de un marco. */
  var SIN_VOLVER = ['canjea-tu-codigo.html', 'herramienta-inspector-dictamen.html', 'administracion-codigos.html'];
  var platica = false;
  try {
    if (aqui === CHAT || aqui === '' ) { sessionStorage.removeItem(SENA); return; }
    if (SIN_VOLVER.indexOf(aqui) >= 0 || window.self !== window.top) return;
    if (sessionStorage.getItem('av-volver-oculto')) return;
    platica = !!sessionStorage.getItem('av-chat') || !!sessionStorage.getItem(SENA);
  } catch (e) { return; }
  var SVG = '<svg viewBox="0 0 24 24" width="%s" height="%s" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">';
  function svg(n, d) { return SVG.replace(/%s/g, String(n)) + d + '</svg>'; }
  var ICO_VUELVE = svg(22, '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M12 9l-3 3 3 3"/><path d="M9 12h6"/>');
  var ICO_PREGUNTA = svg(22, '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M10 9.5a2 2 0 1 1 2.8 1.8c-.5.3-.8.7-.8 1.2"/><path d="M12 15.5h.01"/>');
  var ICO_X = svg(18, '<path d="M6 6l12 12"/><path d="M18 6L6 18"/>');
  function pon() {
    if (document.querySelector('.av-volver')) return;
    var caja = document.createElement('div');
    caja.className = 'av-volver' + (platica ? '' : ' av-volver-sutil');
    caja.innerHTML = '<a class="av-volver-ir" href="' + CHAT + '">' +
      '<span class="av-volver-ico">' + (platica ? ICO_VUELVE : ICO_PREGUNTA) + '</span>' +
      (platica ? '<span><b>Volver a tu plática en el Auditor</b><small>Sigue tal como la dejaste</small></span>'
               : '<span><b>Preguntar al Auditor</b></span>') + '</a>' +
      '<button type="button" class="av-volver-x" aria-label="Ocultar este botón">' + ICO_X + '</button>';
    caja.querySelector('.av-volver-ir').addEventListener('click', function (ev) {
      /* Si se llegó directo del chat, «atrás» lo recupera con todo y su lugar. */
      if (document.referrer && document.referrer.split('?')[0].split('#')[0].slice(-CHAT.length) === CHAT && history.length > 1) {
        ev.preventDefault();
        history.back();
      }
    });
    caja.querySelector('.av-volver-x').addEventListener('click', function () {
      try { sessionStorage.removeItem(SENA); sessionStorage.setItem('av-volver-oculto', '1'); } catch (e) { /* nada */ }
      caja.parentNode.removeChild(caja);
    });
    document.body.appendChild(caja);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pon);
  else pon();
})();

/* La carcasa unificada (Ronda 26B, 26-11-2026): la barra lateral de todas las páginas (auditor_bento.lado). En el
   celular se pliega bajo «Menú»; fuera del Auditor, «Tu portafolio» lista los tres últimos de av-portafolio (en el
   Auditor lo hace auditor-bento.js). Nada sale del navegador. */
(function () {
  'use strict';
  function pon() {
    var lado = document.getElementById('avbLado');
    if (!lado) return;
    var btn = document.getElementById('avbLadoMenu');
    /* Ronda 44: en celular el menú abierto cubre el resto de la pantalla y la página de atrás no se desplaza
       (civico.css solo lo aplica hasta 980 px). Se cierra con «Cerrar», con Escape y al tocar un destino o un botón. */
    var cuerpo = document.getElementById('avbLadoCuerpo'), raiz = document.documentElement;
    function menu(abre) {
      if (abre) raiz.style.setProperty('--avb-lado-top', Math.max(0, Math.floor(lado.getBoundingClientRect().bottom) - 1) + 'px');
      lado.classList.toggle('avb-lado-abierto', abre);
      raiz.classList.toggle('avb-sin-scroll', abre);
      btn.setAttribute('aria-expanded', abre ? 'true' : 'false');
      btn.querySelector('span').textContent = abre ? 'Cerrar' : 'Menú';
      if (abre && cuerpo) cuerpo.scrollTop = 0;
    }
    if (btn) {
      btn.addEventListener('click', function () { menu(!lado.classList.contains('avb-lado-abierto')); });
      if (cuerpo) cuerpo.addEventListener('click', function (ev) {
        var t = ev.target && ev.target.closest ? ev.target.closest('a[href], button') : null;
        if (t && lado.classList.contains('avb-lado-abierto')) menu(false);
      });
      document.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape' && lado.classList.contains('avb-lado-abierto')) { menu(false); try { btn.focus({ preventScroll: true }); } catch (e) { /* nada */ } }
      });
      window.addEventListener('pageshow', function (ev) { if (ev.persisted && lado.classList.contains('avb-lado-abierto')) menu(false); });
    }
    /* Ronda 73: la barra compacta (72 px, solo logo e íconos) y la abierta (268 px), desde 981 px. acceso.js ya dejó
       puesta la clase antes de pintar; aquí vive el botón que la cambia y recuerda la elección (av-lado-abierto). */
    var plega = document.getElementById('avbLadoPlega');
    function ladoPinta() {
      var min = raiz.classList.contains('avb-lado-min'), tx = min ? 'Expandir la barra lateral' : 'Contraer la barra lateral';
      if (plega) { plega.setAttribute('aria-expanded', min ? 'false' : 'true'); plega.title = tx; plega.setAttribute('aria-label', tx); }
    }
    function ladoPon(min) {
      raiz.classList.toggle('avb-lado-min', min);
      /* Ronda 81: en el Auditor la barra abre siempre compacta; ahí el botón no deja recuerdo. */
      if (!/(^|\/)herramienta-inspector-pregunta\.html$/.test(location.pathname)) {
        try { localStorage.setItem('av-lado-abierto', min ? '0' : '1'); } catch (e) { /* sin almacenamiento */ }
      }
      ladoPinta();
    }
    ladoPinta();
    if (plega) plega.addEventListener('click', function () { ladoPon(!raiz.classList.contains('avb-lado-min')); });
    var miniPort = document.getElementById('avbMiniPort');
    if (miniPort) miniPort.addEventListener('click', function () {
      /* Ronda 91: en el Auditor, el marcador abre el panel derecho en «Mi portafolio» (auditor-bento.js). */
      if (document.getElementById('avbPanP')) { try { document.dispatchEvent(new CustomEvent('avb-portafolio')); return; } catch (e) { /* sigue como antes */ } }
      ladoPon(false);
      var d = document.getElementById('avbPort');
      if (d) { d.open = true; var su = d.querySelector('summary'); if (su) try { su.focus(); } catch (e) { /* nada */ } }
    });
    var angosta = window.matchMedia && window.matchMedia('(max-width: 980px)').matches;
    var pd = document.getElementById('avbPort');
    if (pd && angosta) pd.open = false;
    if (document.getElementById('avb')) return;
    var lista = document.getElementById('avbPortLista'), vacio = document.getElementById('avbPortVacio');
    if (!lista || !vacio) return;
    function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
    var DOC = '<svg class="avb-i" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" ' +
      'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>';
    function port() {
      var l = [];
      try { l = JSON.parse(localStorage.getItem('av-portafolio') || '[]'); } catch (e) { l = []; }
      if (!Array.isArray(l)) l = [];
      l = l.filter(function (x) { return x && x.q; }).slice(0, 3);
      lista.hidden = !l.length;
      vacio.hidden = !!l.length;
      lista.innerHTML = l.map(function (x) {
        /* Ronda 93: una respuesta del Auditor se reabre en su modo y lista para confirmar (no gasta tokens sola). */
        var u = x.u ? x.u : x.o === 'auditor' ? 'herramienta-inspector-pregunta.html?q=' + encodeURIComponent(x.q) +
          (/^(inspector|ciudadano|periodista|ambientalista)$/.test(x.m || '') ? '&modo=' + x.m : '') + '&listo=1'
          : 'servicios-revisa.html?s=' + encodeURIComponent(x.s || '') + '&q=' + encodeURIComponent(x.q);
        return '<li><a href="' + esc(u) + '" title="' + esc((x.t || x.q) + (x.f ? ' · ' + x.f : '')) + '">' + DOC + '<span>' + esc(x.t || x.q) + '</span></a></li>';
      }).join('');
    }
    port();
    window.addEventListener('storage', function (ev) { if (ev.key === 'av-portafolio') port(); guardas(); });
    /* Ronda 26E: «Guardar en mi portafolio» de una página (las Auditorías en imágenes: [data-av-guarda] con su título y su
       dirección). Guarda solo el título, la fecha y la dirección; la barra se pone al día al instante. */
    var MARCA = '<svg class="avb-i" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" ' +
      'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-6-4-6 4z"%s/></svg>';
    function lee() { try { var l = JSON.parse(localStorage.getItem('av-portafolio') || '[]'); return Array.isArray(l) ? l : []; } catch (e) { return []; } }
    function pinta(b, si) {
      b.disabled = si;
      b.setAttribute('aria-pressed', si ? 'true' : 'false');
      b.innerHTML = MARCA.replace('%s', si ? ' fill="currentColor"' : '') + '<span>' + (si ? 'Guardado' : 'Guardar en mi portafolio') + '</span>';
    }
    function guardas() {
      var l = lee();
      Array.prototype.forEach.call(document.querySelectorAll('[data-av-guarda]'), function (b) {
        var u = b.getAttribute('data-u');
        pinta(b, l.some(function (x) { return x && x.u === u; }));
      });
    }
    guardas();
    document.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('[data-av-guarda]') : null;
      if (!b || b.disabled) return;
      var u = b.getAttribute('data-u'), q = b.getAttribute('data-q') || document.title;
      var l = lee().filter(function (x) { return !(x && x.u === u); });
      l.unshift({ s: '', o: b.getAttribute('data-o') || 'auditoria', q: q, t: q, u: u, dic: '', f: new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'short', year: 'numeric' }) });
      try { localStorage.setItem('av-portafolio', JSON.stringify(l.slice(0, 60))); guardas(); }
      catch (e) { b.querySelector('span').textContent = 'Tu navegador no deja guardar aquí'; }
      port();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pon);
  else pon();
})();
