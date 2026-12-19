/* Auditavisión · Analizador de evolución patrimonial (Ronda 103).
   Gemela de herramientas/evolucion_patrimonial.py (calcula y lee).
   Corre solo en el navegador: no guarda ni envía nada, y lo que se pega nunca se vuelve a pintar. */
(function () {
  'use strict';

  function n0(v) { var x = Number(v); return isFinite(x) && x > 0 ? x : 0; }
  function r2(x) { return Math.round(x * 100) / 100; }
  function r1(x) { return Math.round(x * 10) / 10; }
  function plano(t) { return String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }

  function calcula(D, x) {
    var a = x.a || {}, b = x.b || {}, A = {}, B = {}, sa = 0, sb = 0;
    D.rubros.forEach(function (r) { A[r[0]] = n0(a[r[0]]); B[r[0]] = n0(b[r[0]]); sa += A[r[0]]; sb += B[r[0]]; });
    var rem = n0(x.rem), otros = n0(x.otros);
    var anios = Math.min(D.aniosMax, Math.max(1, parseInt(n0(x.anios), 10) || 1));
    if (!(sa + sb)) return { error: 'Escribe al menos un rubro de las dos declaraciones.' };
    var bienA = A.inm + A.veh + A.inv, bienB = B.inm + B.veh + B.inv;
    var patA = bienA - A.ade, patB = bienB - B.ade, v = patB - patA;
    var ingCargo = rem * anios, ing = ingCargo + otros, dif = v - ing, tope = D.tope.anual;
    return {
      bienA: r2(bienA), bienB: r2(bienB), adeA: r2(A.ade), adeB: r2(B.ade),
      patA: r2(patA), patB: r2(patB), 'var': r2(v),
      rubros: D.rubros.map(function (r) { return [r[0], r2(B[r[0]] - A[r[0]])]; }),
      anios: anios, ingCargo: r2(ingCargo), otros: r2(otros), ing: r2(ing), dif: r2(dif),
      senal: ing <= 0 ? 'sin' : (dif > 0 ? 'rebasa' : 'cabe'),
      prop: ing > 0 ? r1(v / ing * 100) : null,
      rem: r2(rem), tope: tope,
      remPct: rem > 0 ? r1(rem / tope * 100) : null,
      remRebasa: rem > 0 ? rem > tope : null
    };
  }

  function lee(D, texto) {
    var out = {}, leidos = 0, sin = 0;
    D.lee.forEach(function (r) { out[r[0]] = 0; });
    String(texto || '').split('\n').forEach(function (ren) {
      var rx = new RegExp(D.monto, 'g'), m, ult = null;
      while ((m = rx.exec(ren))) { ult = m[1]; if (!m[0].length) rx.lastIndex++; }
      if (ult === null) return;
      var v = parseFloat(ult.replace(/,/g, '')), p = plano(ren), k = null;
      for (var i = 0; i < D.lee.length && k === null; i++) if (new RegExp(D.lee[i][1]).test(p)) k = D.lee[i][0];
      if (k === null) { sin++; return; }
      out[k] += v; leidos++;
    });
    Object.keys(out).forEach(function (k) { out[k] = r2(out[k]); });
    out.leidos = leidos; out.sin = sin;
    return out;
  }

  window.EvolucionPatrimonial = { calcula: calcula, lee: lee };

  var RAIZ = document.getElementById('evpRaiz'), datosEl = document.getElementById('evpDatos');
  if (!RAIZ || !datosEl) return;
  var D = JSON.parse(datosEl.textContent);
  var $ = function (id) { return document.getElementById(id); };
  var p2 = function (v) { return (v < 0 ? '−$' : '$') + Math.abs(Number(v) || 0).toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var AUD = '<span class="est-chip est-derivado">auditada</span>', OFI = '<span class="est-chip est-oficial">oficial</span>';
  var NOM = {};
  D.rubros.forEach(function (r) { NOM[r[0]] = r[1]; });

  function toma(pref) {
    var o = {};
    D.rubros.forEach(function (r) { o[r[0]] = $('evp' + pref + r[0]).value; });
    return o;
  }

  function barras(r) {
    var filas = [
      ['Patrimonio declarado al inicio', r.patA, '#5b6f8f'],
      ['Patrimonio declarado al final', r.patB, '#0b2a63'],
      ['Ingresos netos del periodo', r.ing, '#0f7b4f']
    ];
    var max = Math.max.apply(null, filas.map(function (f) { return Math.abs(f[1]); })) || 1;
    var y = 0, svg = '';
    filas.forEach(function (f) {
      var w = Math.max(2, Math.round(Math.abs(f[1]) / max * 560));
      svg += '<rect x="0" y="' + y + '" width="' + w + '" height="22" rx="4" fill="' + f[2] + '"' + (f[1] < 0 ? ' fill-opacity=".45"' : '') + '/>';
      y += 34;
    });
    var ley = filas.map(function (f) { return '<li><i class="evp-dot" style="background:' + f[2] + '"></i><span>' + f[0] + '</span><b>' + p2(f[1]) + '</b></li>'; }).join('');
    return '<div class="evp-graf"><p class="evp-graf-t">El patrimonio declarado junto a los ingresos del periodo</p>' +
      '<svg viewBox="0 0 560 90" width="560" height="90" role="img" aria-label="Barras: patrimonio declarado al inicio, al final e ingresos netos del periodo">' + svg + '</svg>' +
      '<ul class="evp-graf-ley">' + ley + '</ul><p class="evp-chico">Cada barra se mide contra la más larga de las tres. Una barra tenue es un patrimonio negativo: los adeudos rebasan a los bienes.</p></div>';
  }

  function pinta(e) {
    if (e) e.preventDefault();
    var r = calcula(D, { a: toma('A'), b: toma('B'), rem: $('evpRem').value, anios: $('evpAnios').value, otros: $('evpOtros').value });
    var res = $('evpRes');
    res.hidden = false;
    if (r.error) { res.innerHTML = '<p class="evp-err">' + esc(r.error) + '</p>'; return; }
    var sube = r['var'] >= 0;
    var senal = r.senal === 'sin'
      ? '<p class="evp-senal evp-senal-sin"><b>Falta la remuneración.</b> Sin los ingresos netos del periodo no hay con qué comparar la variación: escribe la remuneración anual neta del cargo.</p>'
      : r.senal === 'rebasa'
        ? '<p class="evp-senal evp-senal-rev"><b>Señal para revisar.</b> El patrimonio declarado aumentó ' + p2(r.dif) + ' más que los ingresos netos capturados del periodo ' + AUD + '. No es una acusación: una herencia, una donación, un crédito, la venta de un bien o un ingreso que no capturaste lo explican. Quien pide la aclaración es la Secretaría o el órgano interno de control (LGRA, art. 37).</p>'
        : '<p class="evp-senal evp-senal-ok"><b>La variación cabe en los ingresos capturados.</b> ' + (sube ? 'El aumento del patrimonio declarado equivale a ' + r.prop + ' de cada 100 pesos de ingreso neto del periodo ' + AUD + '.' : 'El patrimonio declarado no aumentó en el periodo.') + ' Esta resta no descuenta lo que la persona gastó para vivir, así que no prueba que todo esté en orden: solo que la aritmética no da una señal.</p>';
    var tope = r.remPct === null
      ? '<p class="evp-chico">Sin remuneración capturada no se compara contra el tope del artículo 127.</p>'
      : '<p>La remuneración anual neta capturada (' + p2(r.rem) + ') equivale a <b>' + r.remPct + ' %</b> de la de ' + esc(D.tope.cargo) + ' (' + p2(r.tope) + ' ' + OFI + '; ' + esc(D.tope.fuente) + ', ' + esc(D.tope.pagina) + ') ' + AUD + '. ' +
        (r.remRebasa ? '<b>La rebasa</b>: es una señal para revisar contra el Presupuesto de su año y las excepciones que prevé la propia Constitución, no una conclusión.' : 'Queda por debajo del tope.') + '</p>';
    var filas = r.rubros.map(function (x) { return '<tr><th scope="row">' + esc(NOM[x[0]]) + '</th><td>' + p2(x[1]) + '</td></tr>'; }).join('');
    res.innerHTML =
      '<div class="evp-tarjetas">' +
        '<div class="evp-tar"><small>Variación neta del patrimonio declarado</small><b>' + p2(r['var']) + '</b><span>De ' + p2(r.patA) + ' a ' + p2(r.patB) + ' ' + AUD + '</span></div>' +
        '<div class="evp-tar evp-tar-ing"><small>Ingresos netos del periodo</small><b>' + p2(r.ing) + '</b><span>' + p2(r.rem) + ' × ' + r.anios + (r.anios === 1 ? ' año' : ' años') + (r.otros ? ' + ' + p2(r.otros) + ' de otros ingresos' : '') + ' ' + AUD + '</span></div>' +
        '<div class="evp-tar evp-tar-dif"><small>Variación menos ingresos</small><b>' + p2(r.dif) + '</b><span>' + (r.senal === 'rebasa' ? 'El aumento rebasa los ingresos capturados' : r.senal === 'cabe' ? 'El aumento no rebasa los ingresos capturados' : 'Falta la remuneración') + '</span></div>' +
      '</div>' + senal + barras(r) +
      '<div class="evp-tabla-env"><table class="evp-tabla"><caption>Cuánto cambió cada rubro entre las dos declaraciones</caption><thead><tr><th scope="col">Rubro</th><th scope="col">Cambio en pesos</th></tr></thead><tbody>' + filas + '</tbody></table></div>' +
      '<div class="evp-tope"><h3>Aparte: la remuneración frente al tope del artículo 127</h3><p class="evp-chico">El tope constitucional es a la remuneración del cargo, no al patrimonio: esta cuenta no se mezcla con la de arriba.</p>' + tope + '</div>' +
      '<p class="evp-nota">Análisis aritmético orientativo con las cifras que capturaste: no es un dictamen, no sustituye a un órgano interno de control, a la ASF ni a un juez, y nada de lo que escribiste salió de tu navegador.</p>';
  }

  function suelta() { RAIZ.querySelectorAll('.evp-rap-btn').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); }

  $('evpForm').addEventListener('submit', pinta);
  $('evpForm').addEventListener('reset', function () {
    suelta(); $('evpRes').hidden = true; $('evpRes').innerHTML = ''; $('evpTexto').value = ''; $('evpLeeEst').textContent = '';
  });
  $('evpRapido').addEventListener('click', function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest('.evp-rap-btn') : null;
    if (!b) return;
    $('evpRem').value = b.getAttribute('data-rem');
    suelta(); b.setAttribute('aria-pressed', 'true');
    if (!$('evpRes').hidden) pinta();
  });
  $('evpRem').addEventListener('input', suelta);
  $('evpLee').addEventListener('click', function () {
    var r = lee(D, $('evpTexto').value), pref = $('evpCual').value, est = $('evpLeeEst');
    if (!r.leidos) { est.textContent = 'No encontré renglones con un concepto reconocible y su monto. Escribe los rubros a mano.'; return; }
    D.rubros.forEach(function (x) { if (r[x[0]]) $('evp' + pref + x[0]).value = r[x[0]]; });
    if (r.rem) { $('evpRem').value = r.rem; suelta(); }
    $('evpTexto').value = '';
    est.textContent = 'Leí ' + r.leidos + (r.leidos === 1 ? ' renglón' : ' renglones') + (r.sin ? ' y dejé fuera ' + r.sin + ' con monto que no supe a qué rubro va' : '') + '. El texto ya se borró de la caja: revisa cada cifra antes de hacer la cuenta.';
  });
  $('evpCruce').addEventListener('submit', function (ev) { if (!$('evpEmp').value.trim()) ev.preventDefault(); });
})();
