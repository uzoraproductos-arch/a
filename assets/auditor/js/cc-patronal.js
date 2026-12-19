/* Auditavisión · Calculadora de Costo Patronal Real (Ronda 99L).
   Gemela de herramientas/cc_patronal.py (base 30 días / año comercial 360).
   Corre 100 % en el navegador: nada se guarda ni se envía. */
(function () {
  'use strict';

  // Los días de vacaciones (LFT, art. 76) llegan en D.vac, de la tabla del simulador laboral.
  function vacDias(D, anios) {
    var a = Math.min(D.vac.length, Math.max(1, parseInt(anios, 10) || 1));
    return D.vac[a - 1];
  }

  function r2(n) { return Math.round(n * 100) / 100; }

  function isrMensual(D, bruto, esSm) {
    if (bruto <= 0 || esSm) return [0, 0];
    var ren = D.tarifa[D.tarifa.length - 1];
    for (var i = 0; i < D.tarifa.length; i++) {
      if (D.tarifa[i].ls === null || bruto <= D.tarifa[i].ls) { ren = D.tarifa[i]; break; }
    }
    var isr = ren.cf + Math.max(0, bruto - ren.li) * (ren.pct / 100);
    var sub = bruto <= D.sub.tope ? D.uma.mensual * (D.sub.pct / 100) : 0;
    return [Math.max(0, isr - sub), Math.min(isr, sub)];
  }

  function cvTasa(D, sbcD, esSm) {
    var cv = D.patron.cv;
    if (esSm) return [cv[0].pct, cv[0].rango];
    var umas = sbcD / D.uma.diaria;
    for (var i = 1; i < cv.length; i++) {
      if (cv[i].h === null || umas <= cv[i].h) return [cv[i].pct, cv[i].rango];
    }
    return [cv[cv.length - 1].pct, cv[cv.length - 1].rango];
  }

  function calcula(D, x) {
    var salM = Number(x.salM) || 0;
    if (salM <= 0) return { error: 'Escribe un salario mensual bruto mayor a cero.' };
    var zona = x.zona === 'fro' ? 'fro' : 'gen';
    var nEmp = Math.max(1, parseInt(x.n, 10) || 1);
    var anios = Math.max(1, parseInt(x.anios, 10) || 1);
    var agd = Math.max(15, Number(x.agd) || 15);
    var pv = Math.max(25, Number(x.pv) || 25);
    var rtPct = Number(x.rt) > 0 ? Number(x.rt) : D.patron.rt[0].pct;
    var isnPct = Math.max(0, Number(x.isn) || 0);
    var escalon = !!x.escalon;

    var d = D.baseDias;
    var sd = salM / d;
    var smD = zona === 'fro' ? D.sm.frontera_norte : D.sm.general;
    var esSm = sd <= smD + 0.01;

    var vac = vacDias(D, anios);
    var fi = 1 + (agd / D.fiDias) + ((vac * (pv / 100)) / D.fiDias);
    var topeD = D.uma.diaria * D.imss.tope;
    var sbcD = Math.min(sd * fi, topeD);
    var sbcM = sbcD * d;
    var umaD = D.uma.diaria;
    var excD = Math.max(0, sbcD - 3 * umaD);

    var fija = umaD * (D.patron.fija / 100) * d;
    var imssPItems = [['Cuota fija Enfermedades y Maternidad', r2(fija), D.patron.fijaLey]];
    var imssP = fija;
    D.patron.ramos.forEach(function (r) {
      var baseM = r.base === 'excedente_3_uma' ? excD * d : sbcM;
      var m = baseM * (r.pct / 100);
      imssP += m;
      imssPItems.push([r.ramo, r2(m), r.ley]);
    });
    var rtM = sbcM * (rtPct / 100);
    imssP += rtM;
    imssPItems.push(['Riesgos de trabajo (' + rtPct + ' %)', r2(rtM), D.patron.rtLey]);

    var cv = cvTasa(D, sbcD, esSm && !escalon);
    var cvM = sbcM * (cv[0] / 100);
    imssP += cvM;
    imssPItems.push(['Cesantía y vejez patrón (' + cv[0].toFixed(3) + ' %, ' + cv[1] + ')', r2(cvM), D.patron.cvLey]);

    var imssO = 0;
    D.imss.ramos.forEach(function (r) {
      var baseM = r.base === 'excedente_3_uma' ? excD * d : sbcM;
      imssO += baseM * (r.pct / 100);
    });
    var imssOPatron = esSm ? imssO : 0;
    var imssOTrab = esSm ? 0 : imssO;

    var infonavit = sbcM * (D.infonavitPct / 100);
    var agM = (sd * agd) / 12;
    var pvM = (sd * vac * (pv / 100)) / 12;
    var prestaM = agM + pvM;
    var isnM = (salM + prestaM) * (isnPct / 100);

    var isrRes = isrMensual(D, salM, esSm);
    var isrM = isrRes[0], subM = isrRes[1];
    var netoM = Math.max(0, salM - isrM - imssOTrab);

    var costoM = salM + imssP + imssOPatron + infonavit + isnM + prestaM;
    return {
      salM: r2(salM), sd: r2(sd), esSm: esSm, fi: Math.round(fi * 1e6) / 1e6,
      sbcD: r2(sbcD), sbcM: r2(sbcM),
      imssP: r2(imssP), imssPItems: imssPItems,
      imssO: r2(imssO), imssOPatron: r2(imssOPatron), imssOTrab: r2(imssOTrab),
      infonavit: r2(infonavit), agM: r2(agM), pvM: r2(pvM), prestaM: r2(prestaM),
      isnM: r2(isnM), isrM: r2(isrM), subM: r2(subM), netoM: r2(netoM),
      costoM: r2(costoM), costoAnual: r2(costoM * 12),
      costoPlantillaM: r2(costoM * nEmp), costoPlantillaAnual: r2(costoM * 12 * nEmp),
      n: nEmp,
      segSocial: r2(imssP + imssOPatron + imssOTrab + infonavit),
      impuestos: r2(isrM + isnM),
      sobrecostoPct: Math.round(((costoM - salM) / salM) * 1000) / 10,
      cvPct: cv[0], cvRango: cv[1]
    };
  }

  window.AuditorPatronal = { calcula: calcula };

  var RAIZ = document.getElementById('cpPatRaiz');
  var datosEl = document.getElementById('cpPatDatos');
  if (!RAIZ || !datosEl) return;
  var D = JSON.parse(datosEl.textContent);
  var $ = function (id) { return document.getElementById(id); };
  var p2 = function (n) { return '$' + Number(n || 0).toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  function pinta(e) {
    if (e) e.preventDefault();
    var r = calcula(D, {
      salM: $('cpSal').value, n: $('cpN').value, zona: $('cpZona').value,
      rt: $('cpRt').value, isn: $('cpIsn').value, anios: $('cpAnios').value,
      escalon: $('cpEscalon').checked
    });
    var isn = Number($('cpIsn').value) || 0;
    var res = $('cpPatRes');
    res.hidden = false;
    if (r.error) { res.innerHTML = '<p class="cp-err">' + esc(r.error) + '</p>'; return; }

    var segs = [
      { k: 'neto', t: 'Neto al trabajador', v: r.netoM, col: '#0f7b4f' },
      { k: 'ss', t: 'Seguridad social, vivienda y retiro (patrón y persona)', v: r.segSocial, col: '#1a56b8' },
      { k: 'pre', t: 'Aguinaldo y prima vacacional (provisión)', v: r.prestaM, col: '#b7791f' },
      { k: 'imp', t: 'Impuestos (ISR retenido e impuesto sobre nóminas)', v: r.impuestos, col: '#b85a3a' }
    ];
    var x0 = 0;
    var rects = segs.map(function (s) {
      var w = r.costoM > 0 ? Math.max(0, Math.round((s.v / r.costoM) * 600)) : 0;
      var out = w > 0 ? '<rect x="' + x0 + '" y="0" width="' + w + '" height="28" fill="' + s.col + '"/>' : '';
      x0 += w;
      return out;
    }).join('');

    var ley = segs.map(function (s) {
      var pct = r.costoM > 0 ? ((s.v / r.costoM) * 100).toFixed(1) : '0.0';
      return '<li><i class="cp-dot" style="background:' + s.col + '"></i><span>' + s.t + '</span><b>' + p2(s.v) + ' (' + pct + ' %)</b></li>';
    }).join('');

    var filas = [
      ['Salario mensual bruto', p2(r.salM), 'Mes de ' + D.baseDias + ' días'],
      ['Cuotas patronales al IMSS (salario base de cotización: ' + p2(r.sbcD) + ' diarios)', p2(r.imssP), 'Ley del Seguro Social (cesantía y vejez: ' + r.cvPct.toFixed(3) + ' %)'],
      ['Cuotas obreras al IMSS ' + (r.esSm ? '(absorbidas por el patrón)' : '(descontadas al trabajador, no se suman al costo)'), p2(r.esSm ? r.imssOPatron : r.imssOTrab), r.esSm ? 'Ley del Seguro Social, art. 36' : 'Ley del Seguro Social'],
      ['INFONAVIT (' + D.infonavitPct + ' % del salario base de cotización)', p2(r.infonavit), 'Ley del INFONAVIT, art. 29'],
      ['Impuesto sobre nóminas de tu estado', p2(r.isnM), isn > 0 ? 'La tasa que elegiste (' + isn + ' %), sobre salario y provisión' : 'Sin tasa elegida: el costo real es mayor'],
      ['Aguinaldo, provisión mensual', p2(r.agM), 'LFT, art. 87'],
      ['Prima vacacional, provisión mensual', p2(r.pvM), 'LFT, arts. 76 y 80'],
      ['Costo patronal mensual total (1 persona)', p2(r.costoM), r.sobrecostoPct + ' % más que el salario bruto', true]
    ];

    res.innerHTML =
      '<div class="cp-tarjetas">' +
        '<div class="cp-tar"><small>Costo mensual por persona</small><b>' + p2(r.costoM) + '</b><span>' + r.sobrecostoPct + ' % más que el salario bruto · ' + p2(r.costoAnual) + ' al año</span></div>' +
        '<div class="cp-tar cp-tar-neto"><small>Neto que recibe la persona</small><b>' + p2(r.netoM) + '</b><span>ISR retenido (aproximado): ' + p2(r.isrM) + ' · cuota obrera: ' + p2(r.imssOTrab) + '</span></div>' +
        '<div class="cp-tar"><small>Plantilla (' + r.n + (r.n === 1 ? ' persona' : ' personas') + ')</small><b>' + p2(r.costoPlantillaM) + ' al mes</b><span>' + p2(r.costoPlantillaAnual) + ' al año (' + D.anioDias + ' días)</span></div>' +
      '</div>' +
      '<div class="cp-graf"><p class="cp-graf-t">A dónde va cada peso del costo patronal</p>' +
        '<svg viewBox="0 0 600 28" width="600" height="28" role="img" aria-label="Distribución del costo patronal">' + rects + '</svg>' +
        '<ul class="cp-graf-ley">' + ley + '</ul></div>' +
      '<div class="cp-tabla-env"><table class="cp-tabla"><caption>Desglose mensual por persona</caption>' +
        '<thead><tr><th scope="col">Concepto</th><th scope="col">Pesos</th><th scope="col">Regla</th></tr></thead><tbody>' +
        filas.map(function (f) { return '<tr' + (f[3] ? ' class="cp-fuerte"' : '') + '><th scope="row">' + esc(f[0]) + '</th><td>' + f[1] + '</td><td>' + esc(f[2]) + '</td></tr>'; }).join('') +
        '</tbody></table></div>' +
      '<details class="cp-plega cp-det"><summary>Las cuotas patronales al Seguro Social, ramo por ramo y con su artículo</summary><div class="cp-plega-cuerpo"><ul>' +
        r.imssPItems.map(function (f) { return '<li><b>' + esc(f[0]) + ': ' + p2(f[1]) + '.</b> ' + esc(f[2]) + '</li>'; }).join('') +
        '</ul></div></details>' +
      '<p class="cp-nota">Es una cuenta nuestra con las cuotas de la ley: no es la liquidación del SUA, ni un recibo, ni asesoría.' +
        (r.esSm ? ' Con un salario mínimo no se retiene ISR y la cuota obrera la paga el patrón.' : '') + '</p>';
  }

  $('cpPatForm').addEventListener('submit', pinta);
  var rap = $('cpPatRapido');
  if (rap) rap.addEventListener('click', function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest('.cp-rap-btn') : null;
    if (!b) return;
    $('cpSal').value = b.getAttribute('data-sal');
    $('cpZona').value = b.getAttribute('data-zona');
    rap.querySelectorAll('.cp-rap-btn').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    pinta();
  });
  ['cpSal', 'cpZona'].forEach(function (id) {
    $(id).addEventListener('input', function () {
      if (rap) rap.querySelectorAll('.cp-rap-btn').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
    });
  });
  ['cpN', 'cpZona', 'cpRt', 'cpIsn', 'cpAnios', 'cpEscalon'].forEach(function (id) { $(id).addEventListener('change', function () { pinta(); }); });
  pinta();
})();
