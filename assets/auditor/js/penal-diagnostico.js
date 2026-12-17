/* Auditavisión · Autodiagnóstico de Riesgo Penal y Compliance (Ronda 99K).
   Corre 100 % en el navegador: nada se guarda ni se envía. Pinta la exposición
   en los cinco pilares del portal con una gráfica SVG limpia y enlaza a cada
   pilar y herramienta preventiva de la plataforma. */
(function () {
  'use strict';

  var RAIZ = document.getElementById('prdRaiz');
  if (!RAIZ) return;

  var PILARES = [
    { id: 'empresa', nom: 'Control organizacional', ancla: '#empresa', herr: 'herramienta-inspector-cumplimiento.html', herrNom: '¿Cumples con tus papeles?' },
    { id: 'lavado', nom: 'Lavado de dinero', ancla: '#lavado', herr: 'pld-simulador-antilavado.html', herrNom: 'Simulador Antilavado' },
    { id: 'fiscal', nom: 'Facturas y delitos fiscales', ancla: '#fiscal', herr: 'herramienta-inspector-factura.html', herrNom: 'Lector de facturas CFDI' },
    { id: 'fraude', nom: 'Fraude patrimonial', ancla: '#fraude', herr: 'herramienta-inspector-padron.html', herrNom: 'Revisa a tu contraparte' },
    { id: 'corrupcion', nom: 'Contratos públicos y corrupción', ancla: '#corrupcion', herr: 'contratos-publicos.html', herrNom: 'Catálogo de contratistas' }
  ];

  var PREGUNTAS = [
    { id: 'p1', pilar: 'empresa', inv: true, q: '¿Cuentas con un responsable u órgano permanente de cumplimiento y políticas escritas de prevención del delito?' },
    { id: 'p2', pilar: 'empresa', inv: true, q: '¿Tienes canal de denuncias interno y capacitación documentada para directivos y áreas clave?' },
    { id: 'p3', pilar: 'lavado', inv: false, q: '¿Realizas actividades vulnerables (inmuebles, vehículos, mutuo, activos virtuales, fe pública) o recibes pagos altos en efectivo?' },
    { id: 'p4', pilar: 'fiscal', inv: true, q: '¿Verificas a tus proveedores en la lista del artículo 69-B antes de pagarles y guardas prueba de materialidad?' },
    { id: 'p5', pilar: 'fiscal', inv: true, q: '¿Tus declaraciones fiscales coinciden con tus CFDI emitidos y recibidos sin diferencias sin conciliar?' },
    { id: 'p6', pilar: 'fraude', inv: true, q: '¿Exiges doble validación para transferencias bancarias, altas de proveedores y firma de contratos patrimoniales?' },
    { id: 'p7', pilar: 'corrupcion', inv: false, q: '¿Participas en licitaciones, contratos públicos, permisos o trámites ante autoridades federales, estatales o municipales?' },
    { id: 'p8', pilar: 'corrupcion', inv: true, q: '¿Exiges declaraciones de conflicto de interés y cláusulas anticorrupción a gestores, comisionistas y socios?' }
  ];

  var OPS = [
    { v: 'si', t: 'Sí' },
    { v: 'parcial', t: 'Parcial' },
    { v: 'no', t: 'No' }
  ];

  var estado = {};

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function pintaPreguntas() {
    var caja = document.getElementById('prdLista');
    if (!caja) return;
    caja.innerHTML = PREGUNTAS.map(function (p, idx) {
      var btns = OPS.map(function (o) {
        return '<button type="button" class="prd-op" data-p="' + p.id + '" data-v="' + o.v + '" aria-pressed="false">' + o.t + '</button>';
      }).join('');
      return '<fieldset class="prd-q"><legend><span class="prd-num">' + (idx + 1) + '</span><span>' + esc(p.q) + '</span></legend>' +
        '<div class="prd-ops" role="group" aria-label="Respuesta">' + btns + '</div></fieldset>';
    }).join('');
  }

  function puntaje(p, v) {
    if (v === 'parcial') return 50;
    if (p.inv) return v === 'no' ? 100 : 15;
    return v === 'si' ? 95 : 15;
  }

  function nivel(pct) {
    if (pct >= 67) return { k: 'alto', t: 'Exposición alta', col: '#9e2a2b' };
    if (pct >= 40) return { k: 'medio', t: 'Exposición media', col: '#b7791f' };
    return { k: 'bajo', t: 'Exposición baja', col: '#0f7b4f' };
  }

  function evalua() {
    var res = document.getElementById('prdRes');
    var contestadas = Object.keys(estado).length;
    var prog = document.getElementById('prdProg');
    if (prog) prog.textContent = contestadas + ' de ' + PREGUNTAS.length + ' preguntas contestadas';
    if (!res || contestadas === 0) return;

    var porPilar = {};
    PILARES.forEach(function (pl) { porPilar[pl.id] = []; });
    PREGUNTAS.forEach(function (p) {
      if (estado[p.id]) porPilar[p.pilar].push(puntaje(p, estado[p.id]));
    });

    var filas = PILARES.map(function (pl) {
      var vals = porPilar[pl.id];
      var pct = vals.length ? Math.round(vals.reduce(function (a, b) { return a + b; }, 0) / vals.length) : 0;
      return { pl: pl, pct: pct, medido: vals.length > 0, niv: nivel(pct) };
    });

    // En pantallas angostas el rótulo va arriba de su barra, para que el porcentaje no quede fuera de la vista.
    var angosto = (RAIZ.clientWidth || 650) < 520;
    var ancho = angosto ? 340 : 650, paso = angosto ? 46 : 36;
    var svgFilas = filas.map(function (f, i) {
      var y = i * paso;
      var total = angosto ? 340 : 360, x0 = angosto ? 0 : 210, yb = angosto ? 22 : 3;
      var w = f.medido ? Math.max(12, Math.round(f.pct * total / 100)) : 0;
      return '<g transform="translate(0,' + y + ')">' +
        '<text x="0" y="16" font-size="13" font-weight="600" fill="currentColor">' + esc(f.pl.nom) + '</text>' +
        '<rect x="' + x0 + '" y="' + yb + '" width="' + total + '" height="' + (angosto ? 14 : 18) + '" rx="6" fill="#e5ebf4"/>' +
        (f.medido ? '<rect x="' + x0 + '" y="' + yb + '" width="' + w + '" height="' + (angosto ? 14 : 18) + '" rx="6" fill="' + f.niv.col + '"/>' : '') +
        '<text x="' + (angosto ? 340 : 580) + '" y="16"' + (angosto ? ' text-anchor="end"' : '') + ' font-size="12.5" font-weight="700" fill="' + (f.medido ? f.niv.col : '#5a6782') + '">' +
        (f.medido ? f.pct + ' %' : 'Sin responder') + '</text></g>';
    }).join('');

    var altas = filas.filter(function (f) { return f.medido && f.pct >= 40; });
    var recs = altas.length
      ? '<ul class="pa-lista">' + altas.map(function (f) {
          return '<li><b>' + esc(f.pl.nom) + ' (' + f.niv.t + '):</b> revisa el marco legal en ' +
            '<a href="' + f.pl.ancla + '" data-prd-pilar="' + f.pl.id + '">este pilar</a> y usa ' +
            '<a href="' + f.pl.herr + '">' + esc(f.pl.herrNom) + '</a>.</li>';
        }).join('') + '</ul>'
      : '<p>Con lo contestado hasta ahora no aparecen focos altos ni medios. Aun así, mantén evidencia documental periódica: un resultado bajo no sustituye la revisión de un especialista.</p>';

    res.hidden = false;
    res.innerHTML =
      '<div class="pr-caja">' +
      '<h3>Mapa visual de exposición documental</h3>' +
      '<div class="prd-svg-env"><svg viewBox="0 0 ' + ancho + ' ' + (PILARES.length * paso) + '" width="' + ancho + '" height="' + (PILARES.length * paso) + '" role="img" aria-label="Gráfica de exposición por pilar">' + svgFilas + '</svg></div>' +
      '<h4>Por dónde empezar</h4>' + recs +
      '<p class="pa-chico">Orientación documental generada en tu navegador (ninguna respuesta se guarda ni se envía). El porcentaje es una escala nuestra sobre tus respuestas: no es una medición legal ni la probabilidad de una sanción. No es asesoría ni defensa penal, y el cumplimiento documental atenúa o previene riesgos pero no garantiza resultados ante una autoridad.</p>' +
      '<p class="prd-acc"><a class="fsim-puente-btn" href="herramienta-inspector-pregunta.html?modo=inspector&amp;q=%C2%BFQu%C3%A9%20es%20un%20compliance%20y%20por%20qu%C3%A9%20me%20conviene%3F&amp;listo=1">Profundizar en el Auditor · Modo Inspector</a> ' +
      '<button type="button" class="prd-reset" id="prdReset">Reiniciar respuestas</button></p>' +
      '</div>';
  }

  pintaPreguntas();
  var visto = (RAIZ.clientWidth || 650) < 520;
  window.addEventListener('resize', function () {
    var a = (RAIZ.clientWidth || 650) < 520;
    if (a !== visto) { visto = a; evalua(); }
  });
  RAIZ.addEventListener('click', function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest('.prd-op') : null;
    if (b) {
      var pid = b.getAttribute('data-p');
      var val = b.getAttribute('data-v');
      estado[pid] = val;
      RAIZ.querySelectorAll('.prd-op[data-p="' + pid + '"]').forEach(function (x) {
        x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
      });
      evalua();
      return;
    }
    if (ev.target && ev.target.id === 'prdReset') {
      estado = {};
      RAIZ.querySelectorAll('.prd-op').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
      var res = document.getElementById('prdRes');
      if (res) { res.hidden = true; res.innerHTML = ''; }
      var prog = document.getElementById('prdProg');
      if (prog) prog.textContent = 'Responde las preguntas para ver tu gráfica.';
    }
  });
})();
