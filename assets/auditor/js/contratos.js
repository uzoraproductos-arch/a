/* Contratos públicos (contratos-publicos.html, 26-10-2026).
   Buscador de los contratos de CompraNet y ComprasMX por empresa, RFC o
   institución, y el cruce de sus proveedores con la lista 69-B del SAT. Los
   catálogos los escribe herramientas/actualizar_comprasmx.py y se cargan aquí
   bajo demanda. Ronda 47 (28-11-2026): la serie desde 2018, por año y por
   nivel de gobierno; el índice de nombres va partido por letra (meta.idx) y
   ningún año ni total se escribe aquí: salen de meta.
   Cada importe es «oficial» (lo reportó la institución, antes de impuestos);
   las sumas y porcentajes, «derivado». Las personas físicas no se publican. */
(function () {
  'use strict';
  var raiz = document.getElementById('cmxApp');
  if (!raiz) return;
  var DIR = 'assets/auditor/data/comprasmx/';
  var yo = document.querySelector('script[src*="contratos.js"]');
  var V = (yo && /\?v=[\w.-]+/.exec(yo.getAttribute('src')) || [''])[0];
  var cargas = {};
  var TIPO = { AD: 'adjudicación directa', LP: 'licitación pública', I3: 'invitación a cuando menos tres', OT: 'otro procedimiento' };
  var SIT = { P: ['⚠️', 'Presunto', 'El SAT presume que facturó operaciones inexistentes; el proceso sigue abierto.'],
              F: ['⛔', 'Definitivo', 'El SAT determinó en definitiva que facturó operaciones inexistentes.'],
              D: ['ℹ️', 'Desvirtuado', 'Desvirtuó la presunción ante el SAT.'],
              S: ['ℹ️', 'Sentencia favorable', 'Un tribunal le dio la razón frente al SAT.'] };

  function carga(ruta, listo) {
    var ya = listo();
    if (ya) return Promise.resolve(ya);
    if (cargas[ruta]) return cargas[ruta];
    cargas[ruta] = new Promise(function (ok, mal) {
      var s = document.createElement('script');
      s.src = DIR + ruta + V;
      s.onload = function () { var d = listo(); if (d) ok(d); else mal(); };
      s.onerror = function () { cargas[ruta] = null; mal(); };
      document.head.appendChild(s);
    });
    return cargas[ruta];
  }
  function idx() { return carga('indice.js', function () { return window.CMX_IDX; }); }
  /* El índice de nombres, partido por la inicial de cada palabra (gemela de palabras_indice() de actualizar_comprasmx.py):
     se baja solo la letra de la palabra más larga de la búsqueda; si todas son cortas o muy comunes, todas las letras. */
  function inicial(w) { var c = w.charAt(0); return c >= 'A' && c <= 'Z' ? c : '0'; }
  function parte(l) { return carga('i-' + l + '.js', function () { return window.CMX_I && window.CMX_I[l]; }); }
  function nombres(ws, M) {
    var X = M.idx, util = ws.filter(function (w) { return w.length >= 3 && X.comunes.indexOf(w) < 0; }).sort(function (a, b) { return b.length - a.length; });
    var ls = (util.length ? [inicial(util[0])] : X.letras).filter(function (l) { return X.letras.indexOf(l) >= 0; });
    return Promise.all(ls.map(parte)).then(function (P) {
      var vistos = {}, out = [];
      P.forEach(function (filas) {
        filas.forEach(function (r) {
          if (vistos[r[0]]) return;
          var nn = ' ' + norm(r[1]) + ' ';
          if (ws.every(function (w) { return nn.indexOf(' ' + w + ' ') >= 0; })) { vistos[r[0]] = 1; out.push(r); }
        });
      });
      return out.sort(function (a, b) { return a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0; });
    });
  }
  var NIV = { APF: 'Federal · APF', GE: 'Estatal · GE', GM: 'Municipal · GM', OT: 'Otros organismos' };
  function rango(M) { var a = (M && M.anios) || []; return a.length > 1 ? 'de ' + a[0] + ' a ' + a[a.length - 1] : a.length ? 'de ' + a[0] : 'integrados'; }
  function ligaK(M, id) {
    if (!id) return '';
    var h = /^h\d+$/.test(id);
    return ' <a href="' + esc((h ? M.detalleH : M.detalle).replace('%s', h ? id.slice(1) : id)) + '" target="_blank" rel="noopener">' + (h ? 'Ver en el histórico de CompraNet' : 'Ver en ComprasMX') + ' ↗</a>';
  }
  function tabla(tit, cab, filas) {
    return '<div class="cmx-tabla" tabindex="0" role="region" aria-label="' + esc(tit) + '"><table><caption>' + tit + '</caption><thead><tr>' +
      cab.map(function (c) { return '<th scope="col">' + c + '</th>'; }).join('') + '</tr></thead><tbody>' +
      filas.map(function (f) { return '<tr><th scope="row">' + f[0] + '</th>' + f.slice(1).map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  }
  function porAnio(cuenta, monto) {
    var as = Object.keys(cuenta).sort();
    if (!as.length) return '';
    return tabla('Por año del expediente ' + chip('derivado'), ['Año', 'Contratos', 'Importe en pesos'], as.map(function (a) { return [esc(a), n(cuenta[a]), pesos(monto[a] || 0)]; }));
  }
  function porNivel(g) {
    var ks = ['APF', 'GE', 'GM', 'OT'].filter(function (k) { return g && g[k]; });
    if (!ks.length) return '';
    return tabla('Por nivel de gobierno que le compró ' + chip('derivado'), ['Nivel', 'Contratos', 'Importe en pesos'], ks.map(function (k) { return [NIV[k], n(g[k][0]), pesos(g[k][1])]; }));
  }
  function inst() { return carga('inst.js', function () { return window.CMX_INST; }); }
  function sanc() { return carga('../sancionados.js', function () { return window.AUDIT_SANCIONADOS; }).catch(function () { return null; }); }
  function prov(rfc) {
    var pre = rfc.slice(0, 2);
    return carga('p-' + pre.replace(/[^A-Z0-9]/g, '_') + '.js', function () { return window.CMX_P && window.CMX_P[pre]; })
      .then(function (L) { return L[rfc] || null; });
  }
  function sancHtml(rfc, S) {
    var exps = S && S.r && S.r[rfc];
    if (!exps || !exps.length) return '';
    return '<div class="cmx-sat"><p>⛔ <b>En el Directorio de Proveedores y Contratistas Sancionados</b> (' + n(exps.length) + ' expediente' + (exps.length === 1 ? '' : 's') + ' al corte del ' + esc(S.corte) + ') ' + chip('oficial') + ':</p>' +
      '<ul class="cmx-lista">' + exps.map(function (x) {
        return '<li><b>' + esc(x[0]) + '</b> · ' + esc(x[1] || 'Órgano Interno de Control') + ' (' + esc(x[2]) + ')' +
          (x[5] ? ' · inhabilitación: <b>' + esc(x[5]) + '</b> (' + esc(x[3]) + ' a ' + esc(x[4]) + ')' : (x[3] || x[4] ? ' · vigencia: ' + esc(x[3]) + ' a ' + esc(x[4]) : '')) +
          (x[6] ? ' · multa: <b>' + pesos(x[6]) + '</b>' : '') + (x[7] ? ' · DOF ' + esc(x[7]) : '') + '</li>';
      }).join('') + '</ul><p class="cmx-nota">Aparecer en el Directorio y tener contratos en ComprasMX no prueba que se haya contratado durante la inhabilitación: hay que comparar la fecha del contrato con la vigencia de la sanción o si hubo suspensión judicial.</p></div>';
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toUpperCase().replace(/[^A-Z0-9& ]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function pesos(v) {
    if (Math.abs(v) >= 1e6) return '$' + (v / 1e6).toLocaleString('es-MX', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' mdp';
    return '$' + Math.round(v).toLocaleString('es-MX');
  }
  function chip(e) { return '<span class="est-chip est-' + e + '">' + (e === 'derivado' ? 'auditada' : e) + '</span>'; }
  function n(v) { return Number(v).toLocaleString('es-MX'); }
  function pct(a, b) { return b ? (Math.round(a / b * 1000) / 10).toLocaleString('es-MX') : '0'; }
  var RFC = /^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$/;

  var caja = raiz.querySelector('#cmxQ'), sal = raiz.querySelector('#cmxSal');
  function pinta(h) { sal.innerHTML = h; }
  function aviso() {
    return '<p class="cmx-nota">⚖️ Tener contratos con el gobierno no es una irregularidad. El importe es el que reportó cada institución, antes de impuestos; en un contrato abierto suele ser el máximo, no lo pagado.</p>';
  }

  function fichaProv(rfc, d, M, S) {
    var sh = sancHtml(rfc, S);
    if (!d) {
      if (sh && S && S.n && S.n[rfc]) {
        return '<article class="cmx-ficha"><h3>🏢 ' + esc(S.n[rfc]) + ' <small><code>' + esc(rfc) + '</code></small></h3>' +
          sh + '<p>◻️ No tiene contratos en los expedientes ' + rango(M) + ' de CompraNet y ComprasMX. Eso no certifica nada: puede tenerlos en otros años, sin RFC en el archivo o con gobiernos que no reportan ahí.</p></article>';
      }
      return '<p>◻️ El RFC <code>' + esc(rfc) + '</code> no tiene contratos en los expedientes ' + rango(M) + ' de CompraNet y ComprasMX ni aparece en el Directorio de Proveedores y Contratistas Sancionados. Eso no certifica nada: puede tenerlos en otros años, sin RFC en el archivo o con gobiernos que no reportan ahí.</p>';
    }
    var tp = d.tp || {}, mtp = d.mtp || {};
    var h = '<article class="cmx-ficha"><h3>🏢 ' + esc(d.n) + ' <small><code>' + esc(rfc) + '</code></small></h3>' +
      '<div class="cmx-cifras">' +
        '<div><b>' + n(d.c) + '</b><span>contratos, ' + rango(M) + '</span>' + chip('oficial') + '</div>' +
        '<div><b>' + pesos(d.m) + '</b><span>importe en pesos, antes de impuestos (suma)</span>' + chip('derivado') + '</div>' +
        '<div><b>' + pct(mtp.AD || 0, d.m) + ' %</b><span>del importe, por adjudicación directa</span>' + chip('derivado') + '</div>' +
        '<div><b>' + n(d.ni) + '</b><span>instituciones le compran</span>' + chip('derivado') + '</div>' +
      '</div>' +
      '<p>Por procedimiento: ' + ['AD', 'LP', 'I3', 'OT'].filter(function (k) { return tp[k]; }).map(function (k) { return '<b>' + n(tp[k]) + '</b> por ' + TIPO[k] + (mtp[k] ? ' (' + pesos(mtp[k]) + ')' : ''); }).join('; ') + '.</p>' +
      (d.o ? '<p class="cmx-nota">En otras monedas, sin convertir: ' + Object.keys(d.o).map(function (k) { return n(Math.round(d.o[k])) + ' ' + esc(k); }).join(', ') + '.</p>' : '') +
      (d.sat ? '<p class="cmx-sat">' + (SIT[d.sat[0]] || ['', d.sat[0], ''])[0] + ' <b>En la lista 69-B del SAT: ' + esc((SIT[d.sat[0]] || ['', d.sat[0]])[1]) + '</b> (oficio ' + esc(d.sat[1]) + ', ' + esc(d.sat[2]) + '). ' + esc((SIT[d.sat[0]] || ['', '', ''])[2]) + '</p>' : '') +
      sh +
      porAnio(d.a || {}, d.ma || {}) + porNivel(d.g) +
      '<h4>A quién le vende</h4><ul class="cmx-lista">' + d.i.map(function (x) {
        return '<li><button type="button" class="cmx-ir" data-i="' + esc(x[0]) + '">' + esc(x[1] || x[2]) + '</button> ' + n(x[3]) + ' contrato' + (x[3] === 1 ? '' : 's') + ', ' + pesos(x[4]) + '</li>';
      }).join('') + '</ul>' +
      '<h4>Sus contratos mayores ' + chip('oficial') + '</h4><ul class="cmx-lista cmx-contratos">' + d.k.map(function (k) {
        return '<li><b>' + pesos(k[3]) + (k[4] !== 'MXN' ? ' ' + esc(k[4]) : '') + '</b> · ' + esc(k[1]) + ' · ' + esc(TIPO[k[5]] || '') + (k[6] ? ' · ' + esc(k[6]) : '') +
          '<br><span>' + esc(k[2]) + '</span>' + ligaK(M, k[7]) + ' <small>' + esc(k[0]) + '</small></li>';
      }).join('') + '</ul>' + aviso() + '</article>';
    return h;
  }
  function fichaInst(k, d, M) {
    var as = Object.keys(d.a || {}).sort(), ca = {}, ma = {};
    as.forEach(function (a) { ca[a] = d.a[a][0]; ma[a] = d.a[a][1]; });
    return '<article class="cmx-ficha"><h3>🏛️ ' + esc(d.n) + (d.s && d.s !== d.n ? ' <small>' + esc(d.s) + '</small>' : '') + '</h3>' +
      '<p class="cmx-nivel"><span class="cmx-niv cmx-niv-' + esc(d.o) + '">' + (NIV[d.o] || esc(d.o)) + '</span>' + (d.o === 'GE' || d.o === 'GM' ? ' Solo lo que este gobierno reportó en CompraNet o ComprasMX: sus compras con recursos propios no están aquí.' : '') + '</p>' +
      '<div class="cmx-cifras">' +
        '<div><b>' + n(d.c) + '</b><span>contratos, ' + rango(M) + '</span>' + chip('oficial') + '</div>' +
        '<div><b>' + pesos(d.m) + '</b><span>importe en pesos, antes de impuestos (suma)</span>' + chip('derivado') + '</div>' +
        '<div><b>' + pct(d.ad, d.c) + ' %</b><span>de los contratos, por adjudicación directa</span>' + chip('derivado') + '</div>' +
        '<div><b>' + pct(d.mad, d.m) + ' %</b><span>del importe, por adjudicación directa</span>' + chip('derivado') + '</div>' +
      '</div>' +
      '<p>Le compró a <b>' + n(d.np) + '</b> empresas' + (d.pf ? ' y a personas físicas (' + n(d.pf) + ' contratos, ' + pesos(d.mpf) + '; no se publican sus nombres)' : '') + '.' +
        (d.sr ? ' Además, <b>' + n(d.sr) + '</b> contratos (' + pesos(d.msr) + ') vienen sin RFC en el archivo: no entran a la ficha de ningún proveedor.' : '') + '</p>' +
      porAnio(ca, ma) +
      (d.ot ? '<p class="cmx-nota">En otras monedas, sin convertir: ' + Object.keys(d.ot).map(function (x) { return n(Math.round(d.ot[x])) + ' ' + esc(x); }).join(', ') + '.</p>' : '') +
      '<h4>Sus 10 proveedores mayores</h4><ol class="cmx-lista">' + d.p.map(function (x) {
        return '<li><button type="button" class="cmx-ir" data-r="' + esc(x[0]) + '">' + esc(x[1]) + '</button> ' + pesos(x[3]) + ' · ' + n(x[2]) + ' contrato' + (x[2] === 1 ? '' : 's') + '</li>';
      }).join('') + '</ol>' + aviso() + '</article>';
  }

  function verRfc(rfc) {
    pinta('<p class="cmx-cargando">Buscando…</p>');
    if (rfc.length === 13) { pinta('<p>🔒 Es el RFC de una <b>persona física</b>. La plataforma no publica a las personas físicas que le venden al gobierno: su RFC es un dato personal.</p>'); return; }
    Promise.all([prov(rfc), idx(), sanc()]).then(function (D) { pinta(fichaProv(rfc, D[0], D[1].meta, D[2])); }, falla);
  }
  function verInst(k) {
    pinta('<p class="cmx-cargando">Buscando…</p>');
    inst().then(function (T) { pinta(T.i[k] ? fichaInst(k, T.i[k], T.meta) : '<p>No encontré esa institución.</p>'); }, falla);
  }
  function falla() { pinta('<p>No pude descargar el catálogo. Revisa tu conexión y vuelve a intentarlo.</p>'); }

  /* Ronda 70 (09-12-2026): los filtros rápidos, sobre lo que la página ya carga (inst.js: las instituciones con su
     nivel y el cruce con la lista 69-B). El nivel de gobierno filtra las instituciones; «En la lista 69-B del SAT», las
     empresas. Sin nada escrito, cada filtro recorre el catálogo entero. El conteo se cuenta de las listas que se pintan. */
  var F = { niv: '', sat: false }, ultima = null;
  var rap = raiz.querySelector('#cmxRapidos'), cuenta = raiz.querySelector('#cmxCuenta'), limpiaB = raiz.querySelector('#cmxLimpia'), satB = raiz.querySelector('#cmxFSat');
  function activo() { return !!(F.niv || F.sat); }
  function marca() {
    if (!rap) return;
    Array.prototype.forEach.call(rap.querySelectorAll('.cmx-niv-b[data-niv]'), function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-niv') === F.niv ? 'true' : 'false'); });
    if (satB) satB.setAttribute('aria-pressed', F.sat ? 'true' : 'false');
    if (limpiaB) limpiaB.hidden = !activo();
  }
  function dice(t) { if (cuenta) { cuenta.textContent = t || ''; cuenta.hidden = !t; } }
  function satDe(T) { var m = {}; T.sat.forEach(function (r) { m[r[0]] = r; }); return m; }
  function resultados() {
    var R = ultima;
    if (!R) return;
    var T = R.T, SM = satDe(T);
    var ins = R.q || F.niv ? (F.niv ? R.ins.filter(function (k) { return T.i[k].o === F.niv; }) : R.ins) : [];
    var ps = F.sat ? (R.q ? R.ps.filter(function (r) { return SM[r[0]]; }) : T.sat.map(function (r) { return [r[0], r[1]]; })) : R.ps;
    var partes = [];
    if (R.q || F.niv) partes.push(n(ins.length) + (ins.length === 1 ? ' institución' : ' instituciones') + (F.niv ? ' · ' + NIV[F.niv] : ''));
    if (R.q || F.sat) partes.push(n(ps.length) + (ps.length === 1 ? ' empresa' : ' empresas') + (F.sat ? ' en la lista 69-B del SAT' : ''));
    dice(partes.join(' y ') + (R.q ? ' para «' + R.q + '»' : ' en todo el catálogo') + (activo() ? ', con tus filtros.' : '.'));
    if (!ps.length && !ins.length) {
      pinta(activo()
        ? '<p>◻️ Nada con esos filtros' + (R.q ? ' para «' + esc(R.q) + '»' : '') + '. Quítalos con «Limpiar filtros» o escribe otro nombre.</p>'
        : '<p>◻️ No encontré «' + esc(R.q) + '» entre los ' + n(R.I.meta.proveedores) + ' proveedores ni las ' + n(R.I.meta.instituciones) + ' instituciones con contratos ' + rango(R.I.meta) + '. El nombre puede estar escrito distinto; con el RFC la búsqueda es exacta.</p>');
      return;
    }
    pinta((ins.length ? '<h4>Instituciones (' + n(ins.length) + ')</h4>' +
        (F.niv === 'GE' || F.niv === 'GM' ? '<p class="cmx-nota">De un estado o de un municipio solo está lo que reportó en CompraNet o ComprasMX: sus compras con recursos propios no están aquí.</p>' : '') +
        '<ul class="cmx-lista">' + ins.slice(0, 10).map(function (k) {
          return '<li><button type="button" class="cmx-ir" data-i="' + esc(k) + '">' + esc(T.i[k].n) + '</button> ' + (T.i[k].s ? esc(T.i[k].s) + ' · ' : '') +
            '<span class="cmx-niv cmx-niv-' + esc(T.i[k].o) + '">' + (NIV[T.i[k].o] || esc(T.i[k].o)) + '</span> · ' + n(T.i[k].c) + ' contratos</li>';
        }).join('') + '</ul>' + (ins.length > 10 ? '<p class="cmx-nota">Te muestro las 10 de mayor importe; filtra por nivel o escribe más del nombre.</p>' : '') : '') +
      (ps.length ? '<h4>Empresas (' + n(ps.length) + ')</h4><ul class="cmx-lista">' + ps.slice(0, 20).map(function (r) {
        var s = SM[r[0]], st = s && (SIT[s[2]] || ['', s[2], '']);
        return '<li><button type="button" class="cmx-ir" data-r="' + esc(r[0]) + '">' + esc(r[1]) + '</button> <code>' + esc(r[0]) + '</code>' +
          (s ? ' · <span class="cmx-niv cmx-en-sat">69-B: ' + esc(st[1]) + '</span> · ' + n(s[3]) + ' contrato' + (s[3] === 1 ? '' : 's') + ', ' + pesos(s[4]) : '') + '</li>';
      }).join('') + '</ul>' + (ps.length > 20 ? '<p class="cmx-nota">Te muestro 20; escribe más del nombre o el RFC.</p>' : '') +
        (ps.some(function (r) { return SM[r[0]]; }) ? '<p class="cmx-nota">⚖️ Estar en la lista 69-B es una señal para revisar, nunca una acusación ni una condena: «presunto» es un proceso abierto, solo «definitivo» es una determinación firme del SAT, y «desvirtuado» o «sentencia favorable» quieren decir que salió de la presunción.</p>' : '') : ''));
  }

  function buscar(q) {
    q = String(q || '').trim();
    marca();
    if (!q && !activo()) { ultima = null; dice(''); pinta(''); return; }
    var up = q.toUpperCase().replace(/\s+/g, '');
    if (RFC.test(up)) { ultima = null; dice(''); verRfc(up); return; }
    pinta('<p class="cmx-cargando">Buscando…</p>');
    var ws = q ? norm(q).split(' ') : [];
    Promise.all([idx(), inst(), sanc()]).then(function (D) {
      return (q ? nombres(ws, D[0].meta) : Promise.resolve([])).then(function (ps) { return D.concat([ps]); });
    }).then(function (D) {
      var I = D[0], T = D[1], S = D[2], ps = D[3];
      var ins = Object.keys(T.i).filter(function (k) {
        if (!q) return true;
        var s = norm(T.i[k].s).replace(/ /g, ''), nn = ' ' + norm(T.i[k].n) + ' ';
        return (s && s === ws.join('')) || ws.every(function (w) { return nn.indexOf(' ' + w + ' ') >= 0; });
      }).sort(function (a, b) { return T.i[b].m - T.i[a].m; });
      if (q && !ps.length && S && S.n) {
        ps = Object.keys(S.n).filter(function (rfc) {
          var nn = ' ' + norm(S.n[rfc]) + ' ';
          return ws.every(function (w) { return nn.indexOf(' ' + w + ' ') >= 0; });
        }).map(function (rfc) { return [rfc, S.n[rfc]]; });
      }
      ultima = { q: q, I: I, T: T, ins: ins, ps: ps };
      /* Sin filtros, una sola coincidencia abre su ficha, como siempre. */
      if (q && !activo()) {
        var exacta = ins.filter(function (k) { return T.i[k].s && norm(T.i[k].s).replace(/ /g, '') === ws.join(''); });
        if (exacta.length === 1) { dice(''); verInst(exacta[0]); return; }
        if (ps.length === 1 && !ins.length) { dice(''); verRfc(ps[0][0]); return; }
        if (ins.length === 1 && !ps.length) { dice(''); verInst(ins[0]); return; }
      }
      resultados();
    }).catch(falla);
  }
  /* Un filtro cambia: si ya hay una búsqueda con sus listas, se vuelven a filtrar; si no, se busca con lo escrito. */
  function refiltra() {
    marca();
    if (ultima && ultima.q === caja.value.trim()) {
      if (!ultima.q && !activo()) { ultima = null; dice(''); pinta(''); return; }
      resultados();
    } else buscar(caja.value);
  }
  if (rap) rap.hidden = false;

  raiz.querySelector('#cmxForma').addEventListener('submit', function (e) { e.preventDefault(); buscar(caja.value); });
  raiz.addEventListener('click', function (e) {
    if (e.target.closest('#cmxFSat')) { F.sat = !F.sat; refiltra(); return; }
    var f = e.target.closest('.cmx-niv-b[data-niv]');
    if (f) { F.niv = f.getAttribute('data-niv'); refiltra(); return; }
    if (e.target.closest('#cmxLimpia')) { F.niv = ''; F.sat = false; refiltra(); caja.focus(); return; }
    var b = e.target.closest('.cmx-ir');
    if (!b) return;
    dice('');
    if (b.getAttribute('data-r')) verRfc(b.getAttribute('data-r'));
    else verInst(b.getAttribute('data-i'));
    raiz.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  /* El cruce con la lista 69-B. */
  var cruce = document.getElementById('cmxCruce');
  if (cruce) inst().then(function (T) {
    cruce.innerHTML = '<p>De los ' + n(T.meta.proveedores) + ' proveedores (personas morales) con contratos ' + rango(T.meta) + ', <b>' + T.sat.length + '</b> aparecen en la lista 69-B del SAT, por RFC ' + chip('derivado') + '.</p>' +
      '<ul class="cmx-lista">' + T.sat.map(function (r) {
        var s = SIT[r[2]] || ['', r[2], ''];
        return '<li>' + s[0] + ' <button type="button" class="cmx-ir" data-r="' + esc(r[0]) + '">' + esc(r[1]) + '</button> <b>' + esc(s[1]) + '</b> · ' + n(r[3]) + ' contrato' + (r[3] === 1 ? '' : 's') + ', ' + pesos(r[4]) + '</li>';
      }).join('') + '</ul>' +
      '<p class="cmx-nota">«Desvirtuado» y «sentencia favorable» quieren decir que salió de la presunción; «presunto» es un proceso abierto y solo «definitivo» es una determinación firme del SAT.</p>';
    cruce.addEventListener('click', function (e) { var b = e.target.closest('.cmx-ir'); if (b) { verRfc(b.getAttribute('data-r')); raiz.scrollIntoView({ behavior: 'smooth' }); } });
  }, function () { cruce.innerHTML = '<p>No pude descargar el cruce.</p>'; });

  /* El cruce con el Directorio de Proveedores y Contratistas Sancionados. */
  var elSanc = document.getElementById('cmxSancionados');
  if (elSanc) sanc().then(function (S) {
    if (!S) { elSanc.innerHTML = '<p>No pude descargar el directorio de sancionados.</p>'; return; }
    var R = S.resumen;
    elSanc.innerHTML = '<p>El Directorio de Buen Gobierno reúne <b>' + n(R.expedientes) + '</b> expedientes de sanción (' + n(R.expedientesMorales) + ' de <b>' + n(R.empresasUnicas) + '</b> personas morales y ' + n(R.personasFisicasOcultas) + ' de personas físicas que no se nombran) por <b>$' + R.multasMdp.toLocaleString('es-MX', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + ' mdp</b> en multas ' + chip('oficial') + '. De esas empresas, <b>' + n(R.enComprasMx) + '</b> tienen contratos en ComprasMX 2025-2026 y <b>' + n(R.enSat69b) + '</b> están también en la lista 69-B del SAT ' + chip('derivado') + ':</p>' +
      '<h4>Con contratos en CompraNet o ComprasMX (' + n(S.cruceComprasMx.length) + ')</h4><ul class="cmx-lista">' + S.cruceComprasMx.map(function (r) {
        return '<li>⛔ <button type="button" class="cmx-ir" data-r="' + esc(r[0]) + '">' + esc(r[1]) + '</button> <code>' + esc(r[0]) + '</code> · ' + n(r[2]) + ' sanción' + (r[2] === 1 ? '' : 'es') + ' (' + esc(r[3]) + ', ' + esc(r[4]) + ')' +
          (r[5] || r[6] ? ' · vigencia ' + esc(r[5]) + ' a ' + esc(r[6]) : '') + (r[7] ? ' · multa ' + pesos(r[7]) : '') + '</li>';
      }).join('') + '</ul>' +
      (S.cruceSat69b.length ? '<h4>También en la lista 69-B del SAT (' + n(S.cruceSat69b.length) + ')</h4><ul class="cmx-lista">' + S.cruceSat69b.map(function (r) {
        var s = SIT[r[2]] || ['', r[2], ''];
        return '<li>' + s[0] + ' <button type="button" class="cmx-ir" data-r="' + esc(r[0]) + '">' + esc(r[1]) + '</button> <code>' + esc(r[0]) + '</code> · 69-B: <b>' + esc(s[1]) + '</b> · ' + n(r[3]) + ' sanción' + (r[3] === 1 ? '' : 'es') + '</li>';
      }).join('') + '</ul>' : '') +
      '<p class="cmx-nota">⚖️ ' + esc(S.nota) + '</p>';
    elSanc.addEventListener('click', function (e) { var b = e.target.closest('.cmx-ir'); if (b) { verRfc(b.getAttribute('data-r')); raiz.scrollIntoView({ behavior: 'smooth' }); } });
  });

  var pr = new URLSearchParams(location.search);
  if (NIV[pr.get('niv')] && pr.get('niv') !== 'OT') F.niv = pr.get('niv');
  if (pr.get('sat') === '1') F.sat = true;
  marca();
  if (pr.get('i')) verInst(pr.get('i'));
  else if (pr.get('q') || activo()) { caja.value = pr.get('q') || ''; buscar(caja.value); }
})();
