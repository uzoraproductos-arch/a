/* Simulador y Proyector de Cumplimiento Antilavado (LFPIORPI) · Cero Contraseña (Ronda 55).
   Todo se calcula en el navegador: nada de lo que el lector escribe se envía ni se guarda.
   Aquí no hay ninguna cifra de la ley: umbrales, multas, plazos y fechas llegan en #psDatos, que
   herramientas/pld_simulador.py arma desde docs/pld-2027/ y la UMA de docs/fiscal-2027/. Las fórmulas son
   gemelas de las de ese módulo, y su prueba (--prueba, en revision.py) las compara caso por caso. */
(function (raiz) {
  'use strict';
  var CIEN = 100;

  function r2(x) { return Math.round(x * CIEN) / CIEN; }

  function umbral(K, giro, monto, acumulado) {
    var G = K.giros[giro], uma = K.uma;
    var pAviso = r2(G.aviso * uma), pIdent = G.ident === null ? null : r2(G.ident * uma), identifica;
    if (pIdent === null) identifica = monto > 0;
    else if (G.estricto) identifica = monto > pIdent;
    else identifica = monto >= pIdent;
    return { veces: r2(monto / uma), pIdent: pIdent, pAviso: pAviso, identifica: identifica, aviso: monto >= pAviso,
             faltaIdent: pIdent === null ? null : r2(Math.max(0, pIdent - monto)), faltaAviso: r2(Math.max(0, pAviso - monto)),
             acumula: acumulado > pAviso, vecesAcum: r2(acumulado / uma) };
  }

  function multa(K, clave, valor) {
    var M = K.multas[clave], uma = K.uma;
    var lo = r2(M.min * uma), hi = r2(M.max * uma);
    var out = { min: lo, max: hi, pMin: null, pMax: null, piso: lo, techo: hi };
    if (M.pct && valor > 0) {
      out.pMin = r2(valor * M.pct[0] / CIEN);
      out.pMax = r2(valor * M.pct[1] / CIEN);
      out.piso = Math.max(lo, out.pMin);
      out.techo = Math.max(hi, out.pMax);
    }
    return out;
  }

  var API = { r2: r2, umbral: umbral, multa: multa };
  if (typeof module !== 'undefined' && module.exports) module.exports = API;
  raiz.PldSim = API;
  if (typeof document === 'undefined') return;

  /* ------------------------------------------------------------ la página */
  var NOMBRES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
  var AUD = '<span class="est-chip est-derivado">auditada</span>';
  var OFI = '<span class="est-chip est-oficial">oficial</span>';

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(id) {
    var el = $(id), v = el ? parseFloat(String(el.value).replace(/[^\d.\-]/g, '')) : NaN;
    return isFinite(v) && v > 0 ? v : 0;
  }
  function pesos(n) { return n.toLocaleString('es-MX', { style: 'currency', currency: 'MXN' }); }
  function miles(n) { return n.toLocaleString('es-MX'); }
  function fecha(iso) { var p = iso.split('-'); return Number(p[2]) + ' de ' + NOMBRES[Number(p[1]) - 1] + ' de ' + p[0]; }
  function mosaico(etq, valor, nota, clase) {
    return '<div class="fsim-mos' + (clase ? ' ' + clase : '') + '"><span class="fsim-mos-etq">' + etq + '</span><b class="fsim-mos-val">' + valor + '</b>' +
      (nota ? '<span class="fsim-mos-nota">' + nota + '</span>' : '') + '</div>';
  }
  function pinta(id, h, pie) {
    var c = $(id);
    c.innerHTML = h ? '<h3 class="fsim-h3">Tu resultado ' + AUD + '</h3>' + h + (pie || '') : '';
    if (h && c.scrollIntoView) c.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  /* Ronda 94: lo que no es la cuenta (citas y notas) va plegado bajo el resultado. */
  function mas(titulo, h) {
    return h ? '<details class="fis-notas fsim-reglas"><summary>' + titulo + '</summary><div class="fsim-fund-c">' + h + '</div></details>' : '';
  }
  /* El puente al Auditor: la liga ya viene escrita en la página (una pregunta del banco, sin montos ni datos del lector). */
  function puente(id, clave) {
    var c = $(id), a = c && ((clave && c.querySelector('[data-puente="' + clave + '"]')) || c.querySelector('[data-puente=""]'));
    return a ? '<p class="fsim-puente-p">' + a.outerHTML + '</p>' : '';
  }
  function aviso(tx, clase) { return '<p class="fsim-aviso' + (clase ? ' ' + clase : '') + '">' + tx + '</p>'; }
  function cita(art, texto) { return '<p class="fis-cita">La ley lo dice así: «' + esc(texto) + '» (' + esc(art) + ') ' + OFI + '</p>'; }

  var K;
  try { K = JSON.parse($('psDatos').textContent); } catch (e) { return; }

  /* ---- Módulo 1: los umbrales */
  function etiqueta() {
    var G = K.giros[$('ps1g').value], e = $('ps1m-e');
    if (e) e.textContent = G.mensual ? 'Renta mensual pactada' : 'Monto del acto u operación';
  }
  function modulo1() {
    var g = $('ps1g').value, G = K.giros[g], m = num('ps1m'), ac = num('ps1a');
    if (!m) return pinta('psR1', aviso(G.mensual ? 'Escribe la renta de un mes para hacer la cuenta.' : 'Escribe el monto de la operación para hacer la cuenta.'));
    var x = umbral(K, g, m, ac), que = G.mensual ? 'tu renta mensual' : 'tu operación', veredicto;
    if (x.aviso) veredicto = '<b>Identificas a tu cliente y presentas Aviso.</b> Con ' + pesos(m) + ', ' + que + ' alcanza el monto de Aviso de su fracción.';
    else if (x.identifica) veredicto = '<b>Identificas a tu cliente, pero no llegas al monto de Aviso.</b> ' + (G.ident === null
      ? 'Esta fracción no fija un monto para identificar: la actividad, habitual o profesional, ya es Actividad Vulnerable.'
      : 'Con ' + pesos(m) + ', ' + que + ' pasa del umbral de identificación.');
    else veredicto = '<b>Con este monto no llegas al umbral de identificación ni al de Aviso.</b> La ley dice que lo que queda por debajo «no dará lugar a obligación alguna».';
    var h = '<div class="fsim-mosaicos">' +
      mosaico('Tu monto, en veces la UMA diaria', miles(x.veces), pesos(m) + ' entre ' + pesos(K.uma)) +
      mosaico('¿Identificas a tu cliente?', x.identifica ? 'Sí' : 'No', G.ident === null ? 'la fracción no fija monto' : (G.estricto ? 'superior a ' : 'desde ') + miles(G.ident) + ' veces: ' + pesos(x.pIdent), x.identifica ? 'fsim-mos-b' : 'fsim-mos-a') +
      mosaico('¿Presentas Aviso?', x.aviso ? 'Sí' : 'No', 'desde ' + miles(G.aviso) + ' veces: ' + pesos(x.pAviso), x.aviso ? 'fsim-mos-b' : 'fsim-mos-a') +
      mosaico(x.aviso ? 'Pasas el monto de Aviso por' : 'Te falta para el Aviso', pesos(x.aviso ? r2(m - x.pAviso) : x.faltaAviso),
        !x.identifica && x.faltaIdent !== null ? 'y ' + pesos(x.faltaIdent) + ' para identificar' : (G.mensual ? 'medido sobre la renta de un mes' : 'por acto u operación')) +
      '</div>';
    h += aviso(veredicto, 'fsim-veredicto');
    if (G.mensual) h += aviso('La medida del arrendamiento es <b>la renta de cada mes</b>: no se multiplica por los meses del año. En copropiedad cuenta el monto total de la renta mensual pactada.');
    var d = '';
    if (ac) {
      h += aviso(x.acumula
        ? '<b>Ojo con la acumulación:</b> tu suma de ' + K.meses + ' meses (' + pesos(ac) + ', ' + miles(x.vecesAcum) + ' veces la UMA) supera el monto de Aviso (' + pesos(x.pAviso) + '). La ley dice que «podrá ser considerada» sujeta a presentarlo; no dice que siempre lo sea. Revísalo con el texto en la mano.'
        : 'Tu suma de ' + K.meses + ' meses (' + pesos(ac) + ') no supera el monto de Aviso (' + pesos(x.pAviso) + ').', x.acumula ? 'fsim-alerta' : '');
      d += cita(K.acum.art, K.acum.cita);
    }
    if (x.identifica && G.ident !== null) d += cita(G.artIdent, G.citaIdent);
    d += cita(G.artAviso, G.citaAviso);
    d += aviso('Las veces de la UMA son de la ley ' + OFI + '; los pesos, veces por el valor diario de la UMA ' + AUD + '. No es una asesoría.');
    pinta('psR1', h + mas('Fundamento legal y citas textuales de este resultado', d), puente('psP1', g));
  }

  /* ---- Módulo 2: el organigrama del perfil elegido */
  function perfil() {
    var p = $('ps2p').value;
    Array.prototype.forEach.call(document.querySelectorAll('[data-pld-perfil]'), function (d) { d.hidden = d.getAttribute('data-pld-perfil') !== p; });
    var caja = $('psP2'), propio = caja && caja.querySelector('[data-puente="' + p + '"]');
    if (caja) Array.prototype.forEach.call(caja.querySelectorAll('[data-puente]'), function (a) {
      a.hidden = propio ? a !== propio : a.getAttribute('data-puente') !== '';
    });
  }
  /* Cada bloque del organigrama abre su detalle, que va plegado (Ronda 94). */
  function abreBloque(id) {
    var li = id && $(id), d = li && li.querySelector('details');
    if (d) d.open = true;
  }

  /* ---- Módulo 3: los escenarios */
  function escenario() {
    var id = $('ps3e').value, E = K.esc[id], caja = $('ps3v').closest('.fsim-campo');
    Array.prototype.forEach.call(document.querySelectorAll('[data-pld-esc]'), function (d) { d.hidden = d.getAttribute('data-pld-esc') !== id; });
    if (caja) caja.hidden = !E.valor;
    return E;
  }
  function modulo3() {
    var E = escenario(), v = E.valor ? num('ps3v') : 0;
    if (!E.multa) return pinta('psR3', aviso('Este escenario no es una multa administrativa: es un delito. Su pena está abajo, con su artículo.', 'fsim-alerta'), puente('psP3', $('ps3e').value));
    var M = K.multas[E.multa], x = multa(K, E.multa, v);
    var h = '<div class="fsim-mosaicos">' +
      mosaico('Multa mínima de la ley', pesos(x.min), miles(M.min) + ' veces la UMA diaria') +
      mosaico('Multa máxima de la ley', pesos(x.max), miles(M.max) + ' veces la UMA diaria', 'fsim-mos-b');
    if (x.pMin !== null) {
      h += mosaico('Contra el valor de la operación', pesos(x.pMin) + ' a ' + pesos(x.pMax), 'del ' + M.pct[0] + ' al ' + M.pct[1] + ' por ciento de ' + pesos(v)) +
        mosaico('La que resulte mayor', pesos(x.piso) + ' a ' + pesos(x.techo), 'el mayor de los dos pisos y el mayor de los dos techos', 'fsim-mos-b');
    }
    h += '</div>';
    if (M.pct && x.pMin === null) h += aviso('Esta multa también se mide contra el valor de la operación (del ' + M.pct[0] + ' al ' + M.pct[1] + ' por ciento), «la que resulte mayor». Escribe el valor para verlo.');
    if (E.remite) {
      var y = multa(K, E.remite, 0);
      h += aviso('Si el Aviso se presenta después del plazo que da la ley, su texto remite a otra multa: de ' + pesos(y.min) + ' a ' + pesos(y.max) + '. Lee abajo cómo está escrito.', 'fsim-pend');
    }
    h += aviso('Es el rango que fija la ley ' + OFI + ', en pesos con la UMA de la base ' + AUD + '. <b>No es un pronóstico</b>: la multa de cada caso la fija la autoridad, y la ley prevé no sancionar o reducirla a quien se regulariza por su cuenta.');
    pinta('psR3', h + mas('Cita textual de la multa', cita(M.art, M.cita)), puente('psP3', $('ps3e').value));
  }

  /* ---- Módulo 4: la lista de blindaje (solo en este navegador) y la próxima fecha */
  function leeLista() {
    try { var v = JSON.parse(localStorage.getItem(K.llave) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; }
  }
  function blindaje() {
    var puntos = document.querySelectorAll('[data-ps-punto]'), marcados = leeLista();
    if (!puntos.length) return;
    function avance() {
      var n = document.querySelectorAll('[data-ps-punto]:checked').length;
      $('psAvance').textContent = n + ' de ' + puntos.length + ' puntos resueltos';
    }
    Array.prototype.forEach.call(puntos, function (p) {
      p.checked = marcados.indexOf(p.getAttribute('data-ps-punto')) >= 0;
      p.addEventListener('change', function () {
        var ids = Array.prototype.filter.call(puntos, function (q) { return q.checked; }).map(function (q) { return q.getAttribute('data-ps-punto'); });
        try { localStorage.setItem(K.llave, JSON.stringify(ids)); } catch (e) { /* sin almacenamiento: la lista vive mientras la página esté abierta */ }
        avance();
      });
    });
    $('psBorra').addEventListener('click', function () {
      try { localStorage.removeItem(K.llave); } catch (e) { /* nada que borrar */ }
      Array.prototype.forEach.call(puntos, function (p) { p.checked = false; });
      avance();
    });
    avance();
    var d = new Date(), hoy = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    var sig = K.cal.filter(function (f) { return f[0] >= hoy; })[0];
    if (sig) $('psProx').innerHTML = 'La próxima fecha es el <b>' + fecha(sig[0]) + '</b>: ' + esc(sig[1].charAt(0).toLowerCase() + sig[1].slice(1)) + '. ' + OFI;
  }

  function formulario(id, res, calcula, alLimpiar) {
    var f = $(id);
    if (!f) return;
    f.addEventListener('submit', function (e) { e.preventDefault(); calcula(); });
    f.addEventListener('reset', function () { pinta(res, ''); if (alLimpiar) setTimeout(alLimpiar, 0); });
    var ej = f.querySelector('[data-ps-ej]');
    if (ej) ej.addEventListener('click', function () {
      var v = JSON.parse(ej.getAttribute('data-ps-ej'));
      Object.keys(v).forEach(function (k) { if ($(k)) $(k).value = v[k]; });
      if (alLimpiar) alLimpiar();
      calcula();
    });
  }
  if ($('ps1g')) {
    formulario('psF1', 'psR1', modulo1, etiqueta);
    $('ps1g').addEventListener('change', function () { etiqueta(); pinta('psR1', ''); });
    etiqueta();
  }
  if ($('ps2p')) {
    $('psF2').addEventListener('submit', function (e) { e.preventDefault(); });
    $('ps2p').addEventListener('change', perfil);
    perfil();
    $('psPerfiles').addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#pldo-"]');
      if (a) abreBloque(a.getAttribute('href').slice(1));
    });
    if (/^#pldo-/.test(location.hash)) abreBloque(location.hash.slice(1));
  }
  if ($('ps3e')) {
    formulario('psF3', 'psR3', modulo3, escenario);
    $('ps3e').addEventListener('change', modulo3);   /* Ronda 94: elegir el escenario ya enseña su rango, a un toque */
    escenario();
  }
  blindaje();
})(typeof window !== 'undefined' ? window : this);
