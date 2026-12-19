/* Auditavisión · «Pregúntale al Auditor» › la conversación (pedido del autor,
   23-10-2026: «que funcione literalmente como un chat… que responda a
   cualquier pregunta sobre márgenes, porcentajes, estados, municipios», en
   lenguaje coloquial). Entiende la pregunta como se habla, contesta en corto
   y deja la ficha técnica para quien la pida con su botón (asistente.js).
   No escribe cifras propias: toma las de window.AUDITOR_BASE.dat (las arma
   herramientas/asistente.py) y las de window.AUDIT_MUNICIPIOS (INEGI). Lo
   que calcula (lugares, diferencias, porcentajes, sumas) lo marca como
   derivado y dice la operación. */
(function () {
  'use strict';

  window.AuditorCharla = function (B, U) {
    var D = B.dat || {}, M = D.met || {}, EDO = D.edo || [], MU = window.AUDIT_MUNICIPIOS || null;
    var esc = U.esc, norm = U.norm;

    /* ---------- Formato ---------- */
    function n(v, d) { return Number(v).toLocaleString('es-MX', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
    function mdp(v) { if (v === 0) return '$0'; return Math.abs(v) >= 1e6 ? '$' + n(v / 1e6, 2) + ' billones' : '$' + n(v, 1) + ' millones'; }
    function fmt(v, u) {
      if (v == null) return '';
      if (u === 'mdp') return mdp(v);
      if (u === 'pesos') return '$' + n(v);
      if (u === 'pesos2') return '$' + n(v, 2);
      if (u === 'pct') return n(v, 1) + ' %';
      if (u === 'pct2') return n(v, 2) + ' %';
      if (u === 'ent') return n(v);
      if (u === 'gente') return n(v) + ' personas';
      if (u === 'pib') return n(v, 1) + ' % del PIB';
      if (u === 'pp') return (v > 0 ? '+' : '') + n(v, 1) + ' puntos del PIB';
      return String(v);
    }
    /* Pesos sueltos (la calculadora y los municipios): la escala que se lee. */
    function grande(v, peso) {
      var s = peso ? '$' : '', a = Math.abs(v);
      var h = function (x) { return x.toLocaleString('es-MX', { maximumFractionDigits: 2 }); };
      if (a >= 1e12) return s + h(v / 1e12) + ' billones';
      if (a >= 1e9) return s + h(v / 1e9) + ' mil millones';
      if (a >= 1e6) return s + h(v / 1e6) + ' millones';
      return s + h(v);
    }
    function chip(e, p) { return '<span class="est-chip est-' + esc(e) + '"' + (p ? ' data-pend="' + esc(p) + '"' : '') + '>' + esc(e === 'derivado' ? 'auditada' : e) + '</span>'; }
    function liga(f) { return f && f.url ? '<a href="' + esc(f.url) + '" target="_blank" rel="noopener noreferrer">' + esc(f.tx) + ' ↗</a>' : esc(f && f.tx || ''); }
    /* «De dónde sale»: los chips a la vista y las fuentes a un toque. */
    function deDonde(lista) {
      var est = {}, vistos = {}, li = [];
      lista.forEach(function (x) {
        if (!x) return;
        est[x.e] = 1;
        var k = x.que + '|' + (x.fu && x.fu.tx);
        if (vistos[k]) return;
        vistos[k] = 1;
        li.push('<li>' + chip(x.e, x.p) + ' <b>' + esc(x.que) + '.</b> ' + (x.op ? 'Cuenta: ' + esc(x.op) + '. ' : '') + (x.fu && x.fu.tx ? liga(x.fu) : '') + '</li>');
      });
      var prim = lista.filter(function (x) { return x && x.fu && x.fu.tx; }), nf = {};
      prim.forEach(function (x) { nf[x.fu.tx] = 1; });
      var cuantas = Object.keys(nf).length, tx0 = prim.length ? prim[0].fu.tx.split(' (')[0] : '';
      if (tx0.length > 60) tx0 = tx0.slice(0, 58).replace(/[\s,;:]+\S*$/, '') + '…';
      return '<details class="pa-dedonde"><summary><span>📎 ' + (tx0 ? 'Fuente: ' + esc(tx0) + (cuantas > 1 ? ' y ' + (cuantas - 1) + ' más' : '') : 'De dónde sale') + '</span> ' +
        ['oficial', 'derivado', 'pendiente'].filter(function (e) { return est[e]; }).map(function (e) { return chip(e); }).join(' ') +
        '</summary><ul>' + li.join('') + '</ul></details>';
    }
    function texto(h) { var d = document.createElement('div'); d.innerHTML = String(h).replace(/<li[^>]*>/g, '$& • ').replace(/<\/(li|p|ol|ul|tr|td|th)>/g, '$& '); return d.textContent.replace(/\s+/g, ' ').trim(); }
    function corto(t, max) {
      t = String(t || '').trim();
      max = max || 280;
      if (t.length <= max) return t;
      var frases = t.split(/(?<=[.!?»])\s+(?=[A-ZÁÉÍÓÚÑ¿¡«(])/), out = '';
      for (var i = 0; i < frases.length; i++) {
        if ((out + ' ' + frases[i]).length > max && out) break;
        out += (out ? ' ' : '') + frases[i];
      }
      return out.length > max + 80 ? out.slice(0, max).replace(/\s\S*$/, '') + '…' : out.trim();
    }
    function plano(s) { return ' ' + norm(s).replace(/[^a-z0-9ñ]+/g, ' ').trim() + ' '; }

    /* ---------- Los estados: nombres, siglas y apodos ---------- */
    var ALIAS = [], porA = {};
    EDO.forEach(function (e) { porA[e.a] = e; if (norm(e.n) !== 'estado de mexico') ALIAS.push([plano(e.n).trim(), e.a]); });
    [['cdmx', 'CDMX'], ['df', 'CDMX'], ['d f', 'CDMX'], ['distrito federal', 'CDMX'], ['chilangolandia', 'CDMX'], ['chilango', 'CDMX'], ['chilangos', 'CDMX'], ['capitalino', 'CDMX'], ['capitalinos', 'CDMX'],
      ['estado de mexico', 'MÉX'], ['edomex', 'MÉX'], ['edo mex', 'MÉX'], ['edo de mexico', 'MÉX'], ['mexiquense', 'MÉX'],
      ['nl', 'NL'], ['bcs', 'BCS'], ['baja sur', 'BCS'], ['qroo', 'QROO'], ['q roo', 'QROO'], ['slp', 'SLP'], ['san luis', 'SLP'], ['potosi', 'SLP'],
      ['coahuila de zaragoza', 'COAH'], ['michoacan de ocampo', 'MICH'], ['veracruz de ignacio de la llave', 'VER'], ['jalisciense', 'JAL'],
      ['regio', 'NL'], ['regios', 'NL'], ['tapatio', 'JAL'], ['yucateco', 'YUC'], ['oaxaqueño', 'OAX'], ['poblano', 'PUE'], ['chiapaneco', 'CHIS'],
      ['sonorense', 'SON'], ['sinaloense', 'SIN'], ['veracruzano', 'VER'], ['guanajuatense', 'GTO'], ['queretano', 'QRO'], ['hidalguense', 'HGO'],
      ['guerrerense', 'GRO'], ['tabasqueño', 'TAB'], ['tamaulipeco', 'TAM'], ['zacatecano', 'ZAC'], ['duranguense', 'DGO'], ['chihuahuense', 'CHIH'],
      ['coahuilense', 'COAH'], ['michoacano', 'MICH'], ['campechano', 'CAM'], ['colimense', 'COL'], ['nayarita', 'NAY'], ['tlaxcalteca', 'TLAX'],
      ['morelense', 'MOR'], ['ags', 'AGS'], ['gto', 'GTO'], ['qro', 'QRO'], ['chih', 'CHIH'], ['tamps', 'TAM'], ['yuc', 'YUC'], ['zac', 'ZAC'], ['oax', 'OAX'],
      ['chis', 'CHIS'], ['mich', 'MICH'], ['hgo', 'HGO'], ['dgo', 'DGO'], ['coah', 'COAH'], ['tlax', 'TLAX'], ['jal', 'JAL'], ['pue', 'PUE'], ['nay', 'NAY']
    ].forEach(function (x) { if (porA[x[1]]) ALIAS.push([norm(x[0]), x[1]]); });
    ALIAS.sort(function (a, b) { return b[0].length - a[0].length; });
    /* Devuelve los estados en el orden en que aparecen y el texto sin ellos. */
    function estados(t) {
      var hall = [];
      ALIAS.forEach(function (x) {
        var i = t.indexOf(' ' + x[0] + ' ');
        while (i >= 0) {
          if (!hall.some(function (h) { return h.a === x[1]; })) hall.push({ a: x[1], i: i, txt: x[0] });
          t = t.slice(0, i) + ' ' + Array(x[0].length + 1).join('#') + ' ' + t.slice(i + x[0].length + 2);
          i = t.indexOf(' ' + x[0] + ' ');
        }
      });
      hall.sort(function (a, b) { return a.i - b.i; });
      return { e: hall.map(function (h) { return porA[h.a]; }), resto: t, txt: hall.map(function (h) { return h.txt; }) };
    }

    /* ---------- Los municipios (INEGI, EFIPEM 2024) ---------- */
    var MUN = [], MIDX = {}, MCAMPO = {};
    var MUN_NOM = { ing: 'ingresos totales de 2024', part: 'participaciones federales (Ramo 28)', aport: 'aportaciones federales (Ramo 33)',
      fortamun: 'FORTAMUN, la aportación para fortalecer al municipio', fismdf: 'FAIS municipal, para obras en zonas de pobreza',
      predial: 'lo que cobró de predial', propios: 'ingresos propios, lo que cobró por su cuenta', egr: 'egresos de 2024',
      dep: 'dependencia de la Federación', inv: 'inversión pública de 2024 (obra y proyectos productivos)',
      deu: 'lo que pagó por sus créditos en 2024 (capital, intereses y comisiones)',
      pob: 'población (Censo 2020)', iph: 'ingreso por habitante (2024 ÷ Censo 2020)',
      fra: 'carpetas de investigación por fraude de 2025 (SESNSP)', fraC: 'carpetas por fraude de 2025 por cada 100 mil habitantes (Censo 2020)' };
    /* Nombres de municipio que también son palabras comunes: solo cuentan si se dice «municipio». */
    var COMUN = ' centro reforma progreso victoria solidaridad libres union la union paz la paz general nacional independencia hidalgo morelos guerrero juarez allende zaragoza madero obregon mexico tabasco colima durango aguascalientes campeche chihuahua oaxaca puebla queretaro tlaxcala zacatecas tepic jalisco nuevo nombre jesus maria santiago san pedro trinidad libertad ';
    /* Nombres cortos que la gente dice sin su apellido («Tula» por Tula de Allende). */
    var MUN_CORTO = { tula: 1 };
    if (MU && MU.ent) {
      (MU.campos || []).forEach(function (c, i) { MCAMPO[c] = i - 1; });
      Object.keys(MU.ent).forEach(function (ab) {
        var est = porA[ab] || porA[ab.replace('É', 'E')] || { n: ab, a: ab };
        MU.ent[ab].lista.forEach(function (r) {
          var m = { cve: MU.ent[ab].cve + r[0], n: r[1], a: est.a, en: est.n, v: r.length > 2 ? r.slice(1) : null };
          MUN.push(m);
          var k = plano(r[1]).trim(), ks = [k];
          if (/ de /.test(k) && (k.split(' de ')[0].length >= 6 || MUN_CORTO[k.split(' de ')[0]])) ks.push(k.split(' de ')[0]);
          if (k === 'juarez' && ab === 'CHIH') ks.push('ciudad juarez');
          ks.forEach(function (x) { (MIDX[x] = MIDX[x] || []).push(m); });
        });
      });
    }
    /* La inversión de cada municipio vive en su propio archivo (municipios-inversion.js). */
    var MINV = window.AUDIT_MUN_INV || null;
    /* Y la deuda en su cuenta, también (municipios-deuda.js): lo que pagó y pidió en el año, no lo que debe. */
    var MDEU = window.AUDIT_MUN_DEUDA || null;
    /* Y su población, del Censo 2020 (municipios-poblacion.js): la tienen también los que no rindieron cuenta. */
    var MPOB = window.AUDIT_MUN_POB || null;
    function pobDe(m) { var p = MPOB && MPOB.mun[m.cve]; return p ? p[0] : null; }
    /* Y el fraude (municipios-fraude.js, SESNSP): carpetas de investigación, [2025, enero-octubre 2026]. Lo tienen también los que no rindieron cuenta. */
    var MFRA = window.AUDIT_MUN_FRAUDE || null;
    function fraDe(m) { return MFRA && MFRA.mun[m.cve] || null; }
    function mv(m, k) {
      if (k === 'pob') return pobDe(m);
      if (k === 'fra') { var f0 = fraDe(m); return f0 ? f0[0] : null; }
      if (k === 'fraC') { var f1 = fraDe(m), p1 = pobDe(m); return f1 && p1 ? f1[0] * 100000 / p1 : null; }
      if (!m.v) return null;
      if (k === 'iph') return pobDe(m) ? m.v[MCAMPO.ing] / pobDe(m) : null;
      if (k === 'inv') { var iv = MINV && MINV.mun[m.cve]; return iv ? iv[0] : null; }
      if (k === 'deu') { var dd = MDEU && MDEU.mun[m.cve]; return dd ? dd[1] + dd[2] + dd[3] : null; }
      if (k === 'dep') return m.v[MCAMPO.ing] ? (m.v[MCAMPO.part] + m.v[MCAMPO.aport]) / m.v[MCAMPO.ing] * 100 : null;
      return m.v[MCAMPO[k]];
    }
    function municipio(t, quiere, edos, orden) {
      var ws = t.trim().split(/\s+/), mejor = null;
      for (var l = Math.min(6, ws.length); l >= 1 && !mejor; l--) {
        for (var i = 0; i + l <= ws.length; i++) {
          var k = ws.slice(i, i + l).join(' ');
          if (!MIDX[k] || k.length < 4) continue;
          if (!quiere && (COMUN.indexOf(' ' + k.replace(/^(la|el|los|las|san|santa) /, '') + ' ') >= 0 || k.length < 5 && !MUN_CORTO[k])) continue;
          mejor = k;
          break;
        }
      }
      /* «municipio de Durango»: el estado se llevó la palabra; se busca el municipio que se llama como él. */
      if (!mejor && quiere && edos.length && !orden) {
        var c = MIDX[plano(edos[0].n).trim()] || MIDX[plano(edos[0].n.replace(/^Estado de /, '')).trim()];
        if (c) return { m: c.filter(function (x) { return x.a === edos[0].a; })[0] || c[0], otros: [] };
      }
      if (!mejor) return null;
      var cand = MIDX[mejor];
      var enEdo = edos.length ? cand.filter(function (x) { return edos.some(function (e) { return e.a === x.a; }); }) : [];
      /* Entre homónimos gana el de más habitantes (Censo 2020; todos lo tienen, también las alcaldías, que no rinden cuenta); luego, el de más ingreso. */
      var lista = (enEdo.length ? enEdo : cand).slice().sort(function (a, b) { return (pobDe(b) || 0) - (pobDe(a) || 0) || (mv(b, 'ing') || 0) - (mv(a, 'ing') || 0); });
      return { m: lista[0], otros: enEdo.length ? [] : cand.filter(function (x) { return x !== lista[0]; }) };
    }

    /* ---------- Qué se pregunta ---------- */
    var MET_EDO = [
      /* Los congresos locales (CNPLE 2025): van primero, porque «cuánto gasta el congreso» no es lo que recibe el estado. */
      ['congi', /(iniciativas?|dictamin[a-z]*|productividad|trabajo legislativo).*(congres|legislatura|diputad[oa]s? local)|(congres|legislatura|diputad[oa]s? local).*(iniciativas?|dictamin[a-z]*|productividad)/],
      ['congp', /(tope|limite|0 70|cero punto setenta).*(congres|legislatura)|(congres|legislatura).*(tope|limite|0 70|cero punto setenta)/],
      ['congx', /(congres|legislatura|diputad[oa]s? local|legislador(es)? local).*(por (cada )?(curul|diputad|legislador)|cada (curul|diputad|legislador))|(cuesta|cuestan|costo|gasta|gastan) (cada|por) (curul|diputad|legislador)[a-z]* local/],
      ['congn', /(cuant[oa]s|numero de|integrantes) .*(diputad[oa]s? locales|legisladores locales)|(congres|legislatura).*(cuant[oa]s (diputad|legislador|integrantes)|integrantes|integra|tamano)/],
      ['cong', /(congres|legislatura|poder legislativo).*\b(gasta|gastan|gasto|gastaron|cuesta|cuestan|costo|ejercio|ejercieron|presupuesto)\b|\b(gasta|gastan|gasto|gastaron|cuesta|cuestan|costo|ejercio|ejercieron)\b.*(congres|legislatura)/],
      ['radar', /de cada (100|cien)|radar|bandera roja|proporcion a lo auditado/],
      ['sem', /semaforo|alerta/],
      ['sd', /servicio de (la )?deuda|pagar (su |sus |la )?deudas?\b|pagos? de (su |la )?deuda/],
      ['ocp', /corto plazo|deudas? (con|a) proveedores/],
      ['ild', /libre disposicion|ingresos de libre/],
      ['aud', /cuantas auditorias|numero de auditorias|auditorias (le )?(hizo|hicieron|practic)/],
      ['asf', /aclarar|\basf\b|auditoria superior|robo|robaron|roban|transa|desfalc|desvi|chingaron|clavaron|embols|volaron|moche|corrup|irregular|observ|huec|fiscaliz|perdio|perdieron|desapareci/],
      ['invt', /organismos? de (obra|infraestructura)|juntas? (estatal )?de caminos|institutos? de (obra|infraestructura)/],
      ['inv', /invers|invierte|invirti|obra publica|obras? (que )?(hizo|hace|hicieron|construy)|cuanta obra|cuanto (gasto|gastaron|gasta) en obras?/],
      ['deuda', /deud|debe\b|deben\b|adeud|endeud|prestamo|prestado|credito|empenad/],
      ['dep', /depend|mantenid|vive de|viven de|colgad|autonom|de la federacion vive/],
      ['propia', /recaud|cobra por su cuenta|sus propios|ingresos propios|impuestos propios|cobran ellos|genera(n)? (su|sus)/],
      ['r28', /participacion|ramo 28/],
      ['r33', /aportacion|ramo 33/],
      ['pob', /poblacion|habitantes tiene|cuanta gente|cuantas personas|cuantos habitantes|cuantos viven/],
      ['gasto', /recib|le (dan|mandan|llega|llegan|toca|tocan|manda|pasan|da)|les (dan|mandan|llega|toca)|transfer|federaliz|ramos? 28 y 33|presupuesto|cuanto dinero|cuanta (lana|feria)|cuanto (varo|baro)|dinero (le|les)|lana|varo|feria|cuanto tiene/]
    ];
    var MET_MUN = [['fraC', /(fraude|estafa)\w* (por cada|por (habitante|persona))|tasa de (fraude|estafa)/], ['fra', /fraude|estafa|carpetas? (de investigacion )?por fraude/],
      ['iph', /por (habitante|persona|cabeza)|per ?capita|por cada (habitante|persona)/],
      ['pob', /poblacion|habitantes|poblad[oa]s?\b|cuanta gente|cuantas personas|cuantos viven/], ['deu', /deud|debe[ns]?\b|endeud|prestam|presto|credito|emprestito|intereses/], ['inv', /invers|invierte|invirti|obra publica|obras? (que )?(hizo|hicieron|construy)/], ['predial', /predial/], ['fortamun', /fortamun|fortalecimiento/], ['fismdf', /\bfais\b|fismdf|infraestructura social/],
      ['dep', /depend|mantenid|vive de|colgad|autonom/], ['propios', /propio|recaud|cobra por su cuenta|cobran ellos|genera/],
      ['part', /participacion|ramo 28/], ['aport', /aportacion|ramo 33/], ['egr', /gast|egres/],
      ['ing', /ingres|recib|dinero|presupuesto|lana|varo|feria|tiene|maneja|le (dan|llega|toca)/]];
    function metrica(t, tabla) { for (var i = 0; i < tabla.length; i++) if (tabla[i][1].test(t)) return tabla[i][0]; return ''; }
    var POR_HAB = /por (habitante|persona|cabeza|cabecita)|per ?capita|a cada (quien|persona|habitante|uno)|por cada (habitante|persona)|cada (habitante|persona|mexican[oa])/;
    var MUN_KW = /municipio|alcaldia|ayuntamiento|alcalde|presidente municipal|presidenta municipal|cabildo|predial|fortamun|\bfais\b|fismdf/;
    var RANK = /\b(mas|menos|mayor|menor|top|ranking|primero|primeros|peor|peores|mejor|mejores|ultimo|ultimos|lugar|lugares|maximo|minimo)\b/;
    var TOTAL = /todos los estados|los 32|las 32|en total|total de los estados|juntos|suman|en conjunto|todo el pais|a nivel nacional|nacional/;
    var COMPARA = /compar|\bvs\b|\bversus\b|contra|frente a|diferencia entre|o (el|la) |quien (debe|recibe|tiene|gana) mas|cual (debe|recibe|tiene) mas/;
    var PCT = /porcentaje|que parte|cuanto representa|proporcion|del total|tajada|rebanada|que tanto/;

    /* ---------- Las respuestas sobre estados ---------- */
    function lugar(k, e) {
      var l = EDO.filter(function (x) { return x[k] != null; }).sort(function (a, b) { return b[k] - a[k]; });
      return { l: l.indexOf(e) + 1, de: l.length };
    }
    function fuenteDe(k, e, extra) {
      var m = M[k] || {};
      return { que: extra || (m.n ? m.n.charAt(0).toUpperCase() + m.n.slice(1) : k), e: m.e, fu: m.fu, op: m.op, p: e && m.sin && m.sin.indexOf(e.a) >= 0 ? m.pend : '' };
    }
    var LUGAR = { que: 'Lugar entre los estados', e: 'derivado', op: 'ordenamos de mayor a menor los estados que tienen la cifra' };
    function pendEdo(e, k) {
      var m = M[k];
      return '<p>Ese dato de <b>' + esc(e.n) + '</b> está ' + chip('pendiente', m.pend) + ': la Ciudad de México no figura en la estadística estatal del INEGI, que es de donde sale. ' +
        'En el <a href="pendientes.html">Registro de pendientes</a> está por qué falta y dónde debería estar.</p>';
    }
    function pendFu(e, k) { var f = fuenteDe(k, e); f.e = 'pendiente'; f.op = ''; f.que += ' de ' + e.n; return f; }
    function semTxt(s) {
      var S = { verde: 'endeudamiento sostenible', amarillo: 'endeudamiento en observación', rojo: 'endeudamiento elevado' };
      return S[norm(s)] ? ' (' + S[norm(s)] + ', según la Ley de Disciplina Financiera)' : '';
    }
    function lugarTxt(k, e, palabra) {
      var L = lugar(k, e);
      return L.l ? ' Es el lugar <b>' + L.l + ' de ' + L.de + '</b> ' + palabra + '.' : '';
    }

    function edoMet(e, k, porHab) {
      var m = M[k] || {}, v = e[k], fu = [fuenteDe(k, e)], h = '';
      if (v == null && (k === 'sd' || k === 'ocp')) {
        return { html: '<p><b>' + esc(e.n) + '</b> no se mide en el Sistema de Alertas: no tiene deuda inscrita en el Registro Público Único, y el Sistema de Alertas solo evalúa a quien la tiene (Ley de Disciplina Financiera, art. 43). Por eso no tiene ese indicador.</p>',
          fu: [fuenteDe('deuda', e)], ci: [], tit: e.n + ': ' + m.n };
      }
      if (v == null && k !== 'sem') return { html: pendEdo(e, k), fu: [pendFu(e, k)], ci: [], tit: e.n + ': ' + m.n };
      if (porHab && (k === 'deuda' || k === 'asf' || k === 'propia' || k === 'r28' || k === 'r33')) {
        var ph = v * 1e6 / e.pob;
        var todos = EDO.filter(function (x) { return x[k] != null && x.pob; }).map(function (x) { return { e: x, v: x[k] * 1e6 / x.pob }; }).sort(function (a, b) { return b.v - a.v; });
        var lu = todos.map(function (x) { return x.e; }).indexOf(e) + 1;
        h = '<p>Si repartimos ' + esc(m.n) + ' de <b>' + esc(e.n) + '</b> entre sus habitantes, salen <b>$' + n(ph) + ' por persona</b>.' +
          (lu ? ' Es el lugar <b>' + lu + ' de ' + todos.length + '</b> de mayor a menor.' : '') + '</p>';
        fu.push(fuenteDe('pob', e), { que: 'Por habitante', e: 'derivado', op: m.n + ' (' + fmt(v, m.u) + ') ÷ ' + n(e.pob) + ' habitantes' }, LUGAR);
        return { html: h, fu: fu, val: { v: ph, u: 'pesos' }, ci: [{ v: '$' + n(ph), etq: m.n + ' por habitante', e: 'derivado', op: fmt(v, m.u) + ' ÷ ' + n(e.pob) + ' habitantes' }], tit: e.n + ': ' + m.n + ' por habitante' };
      }
      var V = '<b>' + fmt(v, m.u) + '</b>';
      if (k === 'deuda' && v === 0) {
        h = '<p><b>' + esc(e.n) + '</b> no tiene deuda registrada en el Sistema de Alertas de Hacienda: debe <b>$0</b>. Es el único caso así entre los 32.</p>';
        if (EDO.filter(function (x) { return x.deuda === 0; }).length > 1) h = h.replace(' Es el único caso así entre los 32.', '');
      } else if (k === 'deuda') {
        h = '<p><b>' + esc(e.n) + '</b> debe ' + V + '.' + (e.ild != null ? ' Eso es el <b>' + fmt(e.ild, 'pct') + '</b> de sus ingresos de libre disposición (el dinero que puede gastar en lo que quiera)' : '') +
          (e.sem ? (e.ild != null ? ', y' : '') + ' Hacienda lo tiene en semáforo <b>' + esc(e.sem.toLowerCase()) + '</b>' + semTxt(e.sem) : '') + '.' + lugarTxt('deuda', e, 'entre los que más deben') + '</p>';
        if (e.ild != null) fu.push(fuenteDe('ild', e));
        fu.push(LUGAR);
      } else if (k === 'ild') {
        h = '<p>La deuda de <b>' + esc(e.n) + '</b> equivale al ' + V + ' de sus ingresos de libre disposición, es decir, del dinero que puede gastar en lo que quiera. En pesos, debe <b>' + fmt(e.deuda, 'mdp') + '</b>.' + lugarTxt('ild', e, 'de mayor a menor') + '</p>';
        fu.push(fuenteDe('deuda', e), LUGAR);
      } else if (k === 'sd') {
        h = '<p>En 2025, <b>' + esc(e.n) + '</b> destinó a pagar su deuda y sus obligaciones (capital, intereses y comisiones) el equivalente al ' + V + ' de sus ingresos de libre disposición: de cada $100 de su dinero libre, <b>$' + n(v, 1) + '</b> se fueron en pagar. Es el segundo indicador del Sistema de Alertas de Hacienda.' + lugarTxt('sd', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'ocp') {
        h = '<p>Lo que <b>' + esc(e.n) + '</b> debía a corto plazo, a proveedores y a contratistas, menos lo que tenía en efectivo, bancos e inversiones temporales, equivale al ' + V + ' de sus ingresos totales de 2025.' +
          (v < 0 ? ' Sale negativo: tenía en caja más que esas deudas.' : '') + ' Es el tercer indicador del Sistema de Alertas de Hacienda.' + lugarTxt('ocp', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'sem' && !e.sem) {
        h = '<p>Hacienda no le publica semáforo a <b>' + esc(e.n) + '</b>: no tiene deuda inscrita en el Registro Público Único, y el Sistema de Alertas solo evalúa a quien la tiene (Ley de Disciplina Financiera, art. 43). No se mide; no es lo mismo que estar en verde.</p>';
        fu = [fuenteDe('deuda', e, 'Semáforo y deuda')];
      } else if (k === 'sem') {
        h = '<p>Hacienda tiene a <b>' + esc(e.n) + '</b> en semáforo <b>' + esc((e.sem || '').toLowerCase()) + '</b>' + semTxt(e.sem) + '. Debe <b>' + fmt(e.deuda, 'mdp') + '</b>' + (e.ild != null ? ', el ' + fmt(e.ild, 'pct') + ' de sus ingresos de libre disposición' : '') + '.</p>';
        fu = [fuenteDe('deuda', e, 'Semáforo y deuda')];
      } else if (k === 'asf') {
        h = '<p>La Auditoría Superior de la Federación dejó a <b>' + esc(e.n) + '</b> ' + V + ' por aclarar del dinero federal de 2024' + (e.aud != null ? ', en <b>' + n(e.aud) + ' auditorías</b>' : '') + '.' + lugarTxt('asf', e, 'entre los que más tienen por aclarar') + '</p>' +
          '<p class="pa-ojo">Ojo: no es un robo comprobado. Es dinero que, cuando cerró la auditoría, no tenía los papeles que justificaran en qué se gastó.</p>';
        if (e.radar != null) { h += '<p>En proporción: de cada $100 que revisó la ASF, quedaron <b>$' + n(e.radar, 2) + '</b> por aclarar (el promedio nacional es $' + n(M.radar.prom, 2) + ').</p>'; fu.push(fuenteDe('radar', e)); }
        fu.push(LUGAR);
      } else if (k === 'aud') {
        h = '<p>A <b>' + esc(e.n) + '</b> la ASF le practicó ' + V + ' auditorías por el dinero federal de 2024, y dejó <b>' + fmt(e.asf, 'mdp') + '</b> por aclarar.</p>';
        fu.push(fuenteDe('asf', e));
      } else if (k === 'radar') {
        h = '<p>De cada $100 que la ASF revisó en <b>' + esc(e.n) + '</b>, quedaron <b>$' + n(v, 2) + '</b> por aclarar. El promedio nacional es de $' + n(M.radar.prom, 2) + '.' + lugarTxt('radar', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'gasto') {
        h = '<p>En 2026, <b>' + esc(e.n) + '</b> recibe de la Federación ' + V + ' por las dos vías grandes: <b>' + fmt(e.r28, 'mdp') + '</b> de participaciones (Ramo 28, lo gasta en lo que decida) y <b>' + fmt(e.r33, 'mdp') + '</b> de aportaciones (Ramo 33, llega con destino fijado por ley). ' +
          'Por habitante son <b>' + fmt(e.pc, 'pesos') + '</b>.' + lugarTxt('gasto', e, 'entre los que más reciben') + '</p>';
        fu.push(fuenteDe('r28', e), fuenteDe('r33', e), fuenteDe('pc', e), LUGAR);
      } else if (k === 'r28') {
        h = '<p>Las participaciones (Ramo 28) de <b>' + esc(e.n) + '</b> para 2026 son ' + V + '. Es dinero que el estado gasta en lo que decida.' + lugarTxt('r28', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'r33') {
        h = '<p>Las aportaciones (Ramo 33) de <b>' + esc(e.n) + '</b> para 2026 son ' + V + '. Llegan con destino fijado por la Ley de Coordinación Fiscal: educación, salud, infraestructura social, seguridad y más.' + lugarTxt('r33', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'pc') {
        h = '<p>A cada habitante de <b>' + esc(e.n) + '</b> le tocan ' + V + ' de los Ramos 28 y 33 en 2026.' + lugarTxt('pc', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'dep') {
        h = '<p>De cada $100 que ingresó el gobierno de <b>' + esc(e.n) + '</b> en 2024 (sin contar deuda), <b>$' + n(v, 1) + '</b> llegaron de la Federación. Los otros $' + n(100 - v, 1) + ' salieron de lo que cobra por su cuenta y de otras fuentes, como los convenios.' + lugarTxt('dep', e, 'entre los más dependientes') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'propia') {
        h = '<p>En 2024, <b>' + esc(e.n) + '</b> recaudó por su cuenta ' + V + ': impuestos estatales, derechos, cuotas y otros cobros.' + lugarTxt('propia', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      } else if (k === 'inv' || k === 'invt') {
        var veces = e.inv ? e.invt / e.inv : null;
        h = (k === 'inv' ?
          '<p>En 2024, el gobierno de <b>' + esc(e.n) + '</b> gastó ' + V + ' en obra que contrató o hizo por su cuenta (su capítulo de inversión pública): <b>$' + n(e.inv / e.egr * 100, 1) + ' de cada $100</b> de su egreso total (que cuenta también lo que quedó en caja al cierre).' + lugarTxt('inv', e, 'de mayor a menor') + '</p>' :
          '<p>En 2024, el gobierno de <b>' + esc(e.n) + '</b> les pasó ' + V + ' a sus organismos de infraestructura (juntas de caminos, comisiones de agua, institutos de obra).' + lugarTxt('invt', e, 'de mayor a menor') + '</p>') +
          '<p class="pa-ojo">Ojo: un gobierno estatal hace obra por dos vías. ' + (k === 'inv' ? 'Además de la suya, les pasó <b>' + fmt(e.invt, 'mdp') + '</b> a sus organismos de obra' : 'Además, hizo <b>' + fmt(e.inv, 'mdp') + '</b> de obra directa') +
          (veces > 1 ? ', ' + n(veces, 1) + ' veces su obra directa' : '') + '. Las dos no se suman: con lo que reciben, esos organismos también pagan su nómina y su operación.</p>';
        fu.push(fuenteDe(k === 'inv' ? 'invt' : 'inv', e), { que: 'De cada $100 de su egreso', e: 'derivado', op: 'inversión pública ÷ total de egresos de 2024 (' + fmt(e.egr, 'mdp') + ') × 100' }, LUGAR);
      } else if (k === 'congi' || k === 'congd') {
        h = '<p>En el primer año de su legislatura actual, en el Congreso de <b>' + esc(e.n) + '</b> se presentaron <b>' + n(e.congi) + ' iniciativas</b>, según lo que reportó al censo de los congresos estatales del INEGI. ' +
          'De ellas, <b>' + n(e.congd) + '</b> se dictaminaron en el mismo periodo de sesiones en que se presentaron (el <b>' + n(e.congdp, 1) + ' %</b>), y <b>' + n(e.congia) + '</b> quedaron aprobadas o procedentes.</p>' +
          '<p class="pa-ojo">Ojo: es el estatus que tenía cada iniciativa al terminar el periodo en que se presentó; la que se dictaminó después no cuenta aquí. Más iniciativas no es mejor trabajo, y los periodos que reportó cada congreso no son los mismos.</p>';
        fu = [fuenteDe('congi', e), fuenteDe('congd', e), { que: 'Porcentaje de iniciativas dictaminadas', e: 'oficial' }];
      } else if (k === 'cong' || k === 'congx' || k === 'congp' || k === 'congn') {
        h = '<p>En 2024, el Congreso de <b>' + esc(e.n) + '</b> gastó <b>' + fmt(e.cong, 'mdp') + '</b>, según lo que reportó al censo de los congresos estatales del INEGI.' + lugarTxt('cong', e, 'entre los congresos que más gastaron') +
          ' Lo integran <b>' + n(e.congn) + ' personas legisladoras</b>, así que cuesta <b>' + fmt(e.congx, 'mdp') + ' por curul</b>.' + lugarTxt('congx', e, 'entre los que más cuestan por curul') + '</p>' +
          (e.congp != null ? '<p>Ese gasto equivale al <b>' + fmt(e.congp, 'pct2') + '</b> del egreso total del gobierno del estado en 2024' + (e.congp > M.congp.tope ? ': arriba' : ': debajo') + ' del tope del <b>0.70 %</b> que la Constitución les pone desde abril de 2026 (art. 116, fr. II).</p>' : '') +
          '<p class="pa-ojo">Ojo: el gasto por curul no es lo que gana cada quien, es lo que cuesta la institución entera por cada lugar del pleno. Y el tope ' + (e.congp != null ? 'no se le puede reclamar a 2024' : 'se mide contra el presupuesto de egresos del estado') + ': es de 2026, se mide contra el presupuesto de egresos que aprueba el estado (no contra lo que registró el INEGI) y la reducción surte efecto al iniciar la legislatura siguiente (transitorio quinto).</p>';
        fu = [fuenteDe('cong', e), fuenteDe('congn', e), fuenteDe('congx', e)];
        if (e.congp != null) fu.push(fuenteDe('congp', e));
        fu.push(LUGAR);
      } else if (k === 'pob') {
        h = '<p><b>' + esc(e.n) + '</b> tiene ' + V + ' a mitad de 2026, según el CONAPO.' + lugarTxt('pob', e, 'de mayor a menor') + '</p>';
        fu.push(LUGAR);
      }
      if (k === 'deuda') h += edoTiempos(e, fu, true);
      return { html: h, fu: fu, val: k === 'sem' ? null : { v: v, u: m.u }, ci: [{ v: fmt(v, m.u) || e.sem || 'No se mide', etq: m.n, e: m.e, op: m.op }], tit: e.n + ': ' + m.n };
    }

    /* La respuesta en cuatro tiempos de un lugar (Ronda 32, entrega B: Radiografía y Entrega). Tras el veredicto: lo que revisamos
       (sale de las fuentes de la propia respuesta), lo que la base no cubre y dónde está, y qué sigue. No agrega cifras. */
    function plClave(a) { return a.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
    function revDe(fu) {
      var g = [], por = {};
      (fu || []).forEach(function (f) {
        if (!f || !f.fu || !f.fu.tx || f.e === 'pendiente') return;
        var x = por[f.fu.tx]; if (!x) { x = por[f.fu.tx] = { fu: f.fu, q: [] }; g.push(x); }
        if (f.que && x.q.indexOf(f.que) < 0) x.q.push(f.que);
      });
      return g.map(function (x) { return '<li><b>' + esc(x.q.join(' · ')) + ':</b> ' + (x.fu.url ? '<a href="' + esc(x.fu.url) + '" target="_blank" rel="noopener">' + esc(x.fu.tx) + '</a>' : esc(x.fu.tx)) + '</li>'; });
    }
    function tiempos(fu, no, sig) {
      var rv = revDe(fu);
      return (rv.length ? '<div class="pd-tiempo"><p><b>Lo que revisamos</b> <span class="pa-chico">(cada fuente, al corte que publicó su autoridad)</span></p><ul class="pa-lista">' + rv.join('') + '</ul></div>' : '') +
        '<div class="pd-tiempo"><p><b>Lo que la base no cubre</b></p><div class="pd-cubre"><table><thead><tr><th scope="col">Qué</th><th scope="col">Por qué, y dónde está</th></tr></thead><tbody>' +
        no.map(function (x) { return '<tr><th scope="row">' + x[0] + '</th><td>' + x[1] + '</td></tr>'; }).join('') + '</tbody></table></div>' +
        '<p class="pa-chico">Lo que no está integrado, no lo afirmamos ni lo negamos.</p></div>' +
        '<div class="pd-tiempo"><p><b>Qué sigue</b></p><ul class="pa-lista">' + sig.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul></div>';
    }
    function preg(q, tx) { return '<button type="button" class="pa-enlace" data-pa-pregunta="' + esc(q) + '">' + esc(tx || q) + '</button>'; }
    var NO_ACTA = ['El acta de entrega-recepción y sus anexos', 'Inventarios, plantilla, juicios y cuentas por pagar los entrega la administración que sale: no son una fuente pública que tengamos integrada.'];
    var SIG_SERV = '<b>¿Lo vas a recibir o a gobernar?</b> El documento completo es la <a href="servicio-radiografia.html">Radiografía ➔</a>, y lo que recibes, el <a href="servicio-entrega.html">kit de entrega-recepción ➔</a>';
    function edoTiempos(e, fu, deuda) {
      var c = plClave(e.a);
      var no = deuda ? [
        ['Lo que debe después de ese corte', 'El Sistema de Alertas se mide una vez al año con la Cuenta Pública. El saldo crédito por crédito, por trimestre, está en el Registro Público Único.'],
        ['Si la deuda se usó bien', 'El semáforo mide cuánto pesa la deuda frente a los ingresos, no en qué se gastó: eso consta en el decreto que la autorizó y en la cuenta pública del estado.']] : [
        ['Lo que ingresó y gastó después de las cifras que ves', 'Cada fuente llega al año que dice. Lo más reciente está en la cuenta pública del estado y en sus informes trimestrales.'],
        ['Lo que revisó la auditoría superior del estado', 'La ASF solo audita el dinero federal. El dinero propio del estado lo revisa su órgano local de fiscalización, en su portal.'],
        ['Sus contratos con dinero estatal', 'ComprasMX trae los contratos federales; los demás están en el portal de compras del estado.']];
      no.push(['Pensiones, juicios y adeudos que no son deuda inscrita', 'El Sistema de Alertas mide la deuda inscrita y las obligaciones de corto plazo. Lo demás consta en la cuenta pública del estado.'], NO_ACTA);
      return tiempos(fu, no, [
        '<b>A quién le debe, crédito por crédito:</b> <a href="planisferio-' + c + '-deuda.html">su deuda en el Planisferio ➔</a>',
        '<b>Sus municipios, uno por uno:</b> <a href="planisferio-' + c + '.html">el portal de ' + esc(e.n) + ' ➔</a>',
        deuda ? '<b>Lo demás de su ficha:</b> ' + preg(e.n, 'la radiografía de ' + e.n) + ' · ' + preg('¿Cuánto le dejó por aclarar la ASF a ' + e.n + '?', 'lo que dejó la ASF') :
          '<b>Pregunta por partes:</b> ' + preg('¿Cuánto debe ' + e.n + '?', 'su deuda') + ' · ' + preg('¿A quién le debe ' + e.n + '?', 'sus acreedores') + ' · ' + preg('¿Cuánto invierte ' + e.n + ' en obra?', 'su obra'),
        SIG_SERV]);
    }
    function sdaMunTxt(m, nom) {
      var sdaM = MDEU && MDEU.sda && MDEU.sda.m && MDEU.sda.m[m.cve];
      return !sdaM ? 'En el Sistema de Alertas de Hacienda (Cuenta Pública 2025), <b>' + nom + '</b> no figura con financiamientos inscritos en el Registro Público Único (no se mide, LDF art. 43).' :
        (sdaM[0] > 0 ? 'Al cierre de 2025, en el Sistema de Alertas de Hacienda (Cuenta Pública 2025), <b>' + nom + '</b> registra un saldo de deuda y obligaciones de <b>$' + n(sdaM[1], 1) + ' millones</b> (deuda directa: $' + n(sdaM[2], 1) + ' millones), con semáforo en <b>' + ['', 'endeudamiento sostenible (verde)', 'endeudamiento en observación (amarillo)', 'endeudamiento elevado (rojo)'][sdaM[0]] + '</b> (' + n(sdaM[3], 1) + ' % de sus ingresos de libre disposición).' :
        'En el Sistema de Alertas de Hacienda (Cuenta Pública 2025), <b>' + nom + '</b> tiene deuda inscrita en el Registro Público Único, pero no entregó información suficiente para su evaluación ' + chip('pendiente', 'deuda-municipios') + '.');
    }
    function sdaMunFu(m) {
      var sdaM = MDEU && MDEU.sda && MDEU.sda.m && MDEU.sda.m[m.cve];
      return sdaM && sdaM[0] === 0 ? { que: 'Saldo al cierre de 2025 en el Sistema de Alertas (no entregó información)', e: 'pendiente', p: 'deuda-municipios' } :
        { que: 'Saldo y semáforo al cierre de 2025 en el Sistema de Alertas', e: 'oficial', fu: { tx: (MDEU.sda && MDEU.sda.fuente) || 'SHCP, Sistema de Alertas de los Municipios, Cuenta Pública 2025', url: (MDEU.sda && MDEU.sda.pagina) || 'https://www.disciplinafinanciera.hacienda.gob.mx/es/DISCIPLINA_FINANCIERA/Municipios_2025' } };
    }
    function munTiempos(m, fu, deuda) {
      var c = plClave(m.a), q = m.n + ', ' + m.en;
      var no = deuda ? [
        ['Lo que debe después de ese corte', 'El Sistema de Alertas se mide una vez al año con la Cuenta Pública. El saldo crédito por crédito, por trimestre, está en el Registro Público Único.'],
        ['Si la deuda se usó bien', 'El semáforo mide cuánto pesa la deuda frente a los ingresos, no en qué se gastó: eso consta en el decreto que la autorizó y en la cuenta pública del municipio.']] : [
        ['Lo que ingresó y gastó después de 2024', 'La estadística municipal del INEGI sale con más de un año de distancia. Lo más reciente está en la cuenta pública del municipio y en su tesorería.'],
        ['Lo que le observaron la ASF o la auditoría superior del estado', 'Traemos lo que dejó la ASF por estado, no municipio por municipio: búscalo en los informes individuales de la ASF y en el órgano de fiscalización de ' + esc(m.en) + '.'],
        ['Sus contratos y sus obras', 'ComprasMX trae los contratos federales; los del ayuntamiento están en su portal de transparencia.']];
      no.push(['Laudos, pensiones y adeudos con proveedores', 'No son deuda inscrita: constan en la cuenta pública del municipio.'], NO_ACTA);
      return tiempos(fu, no, [
        '<b>Míralo en su mapa:</b> <a href="planisferio-' + c + '.html?mun=' + esc(m.cve.slice(2)) + '#mapa-municipios">' + esc(m.n) + ' en el Planisferio ➔</a>',
        deuda ? '<b>Lo demás de su ficha:</b> ' + preg('Municipio de ' + q, 'la radiografía de ' + m.n) :
          '<b>Pregunta por partes:</b> ' + preg('¿Cuánto pagó de deuda el municipio de ' + q + '?', 'su deuda') + ' · ' + preg('¿Cuánto invirtió en obra el municipio de ' + q + '?', 'su obra') + ' · ' + preg('¿Cuánto recaudó de predial el municipio de ' + q + '?', 'su predial'),
        '<b>La deuda de los municipios de ' + esc(m.en) + ':</b> <a href="planisferio-' + c + '-deuda.html">en el Planisferio ➔</a>',
        SIG_SERV]);
    }

    function edoResumen(e) {
      var li = [], fu = [];
      if (e.deuda != null) { li.push('Debe <b>' + fmt(e.deuda, 'mdp') + '</b>' + (e.sem ? ', en semáforo <b>' + esc(e.sem.toLowerCase()) + '</b> de Hacienda' : '') + '.'); fu.push(fuenteDe('deuda', e)); }
      li.push('Recibe <b>' + fmt(e.gasto, 'mdp') + '</b> de la Federación en 2026 por los Ramos 28 y 33: <b>' + fmt(e.pc, 'pesos') + '</b> por habitante.'); fu.push(fuenteDe('gasto', e), fuenteDe('pc', e));
      if (e.dep != null) { li.push('De cada $100 que ingresó en 2024, <b>$' + n(e.dep, 1) + '</b> vinieron de la Federación.'); fu.push(fuenteDe('dep', e)); }
      if (e.asf != null) { li.push('La ASF le dejó <b>' + fmt(e.asf, 'mdp') + '</b> por aclarar de la Cuenta Pública 2024.'); fu.push(fuenteDe('asf', e)); }
      return { html: '<p><b>' + esc(e.n) + '</b>, en corto:</p><ul class="pa-lista">' + li.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>' + edoTiempos(e, fu), fu: fu };
    }

    /* Cómo se dice cada cifra en «el estado con más…». */
    var RK = { deuda: 'deuda', ild: 'deuda frente a sus ingresos de libre disposición', sd: 'pago de deuda frente a sus ingresos de libre disposición', ocp: 'deudas de corto plazo frente a sus ingresos', asf: 'dinero por aclarar ante la ASF', aud: 'auditorías de la ASF',
      radar: 'dinero por aclarar de cada $100 revisados', gasto: 'dinero federal en 2026 (Ramos 28 y 33)', r28: 'participaciones', r33: 'aportaciones',
      pc: 'dinero federal por habitante', dep: 'dependencia de la Federación', propia: 'recaudación propia', pob: 'población',
      inv: 'obra directa del gobierno del estado (2024)', invt: 'dinero a sus organismos de obra (2024)',
      cong: 'gasto de su congreso (2024)', congx: 'gasto de su congreso por curul (2024)', congp: 'gasto de su congreso frente al egreso del estado (2024)', congi: 'iniciativas presentadas en su congreso', congd: 'iniciativas dictaminadas en su congreso', congn: 'personas legisladoras en su congreso',
      pjg: 'gasto de su Poder Judicial (2024)', pjc: 'asuntos concluidos de cada 100 que le entraron a su Poder Judicial (2024)', pja: 'gasto de su Poder Judicial por asunto concluido (2024)',
      pjr: 'causas penales pendientes en su Poder Judicial (cierre de 2024)', pjj: 'personas juzgadoras en su Poder Judicial' };
    var RKM = { ing: 'ingresos', part: 'participaciones', aport: 'aportaciones', fortamun: 'FORTAMUN', fismdf: 'FAIS municipal', predial: 'cobro de predial',
      propios: 'ingresos propios', egr: 'egresos', dep: 'dependencia de la Federación', inv: 'inversión pública (obra y proyectos productivos)',
      deu: 'pago de deuda en 2024 (capital, intereses y comisiones)', pob: 'habitantes (Censo 2020)', iph: 'ingreso por habitante',
      fra: 'carpetas por fraude en 2025', fraC: 'carpetas por fraude por cada 100 mil habitantes' };
    function ranking(k, dir, cuantos, porHab) {
      var m = M[k], rk = RK[k] || m.n;
      var val = function (x) { return porHab && k !== 'pc' ? (x[k] != null && x.pob ? x[k] * 1e6 / x.pob : null) : x[k]; };
      var l = EDO.filter(function (x) { return val(x) != null; }).sort(function (a, b) { return dir === 'min' ? val(a) - val(b) : val(b) - val(a); });
      var top = l.slice(0, cuantos), u = porHab && k !== 'pc' ? 'pesos' : m.u;
      var tit = (dir === 'min' ? 'Los que menos' : 'Los que más') + ': ' + m.n + (porHab && k !== 'pc' ? ' por habitante' : '');
      var h = cuantos === 1 ?
        '<p>El estado con ' + (dir === 'min' ? 'menos' : 'más') + ' ' + esc(rk) + (porHab && k !== 'pc' ? ' por habitante' : '') + ' es <b>' + esc(top[0].n) + '</b>, con <b>' + fmt(val(top[0]), u) + '</b>.</p>' +
        '<p>Le siguen: ' + l.slice(1, 5).map(function (x) { return esc(x.n) + ' (' + fmt(val(x), u) + ')'; }).join(', ') + '.</p>' :
        '<p>Los ' + cuantos + ' estados con ' + (dir === 'min' ? 'menos' : 'más') + ' ' + esc(rk) + (porHab && k !== 'pc' ? ' por habitante' : '') + ':</p><ol class="pa-lista">' + top.map(function (x) { return '<li><b>' + esc(x.n) + '</b>: ' + fmt(val(x), u) + '</li>'; }).join('') + '</ol>';
      var fu = [fuenteDe(k), LUGAR];
      if (m.suma && !porHab && !(cuantos === 1 && dir === 'min')) {
        var tot = l.reduce(function (s, x) { return s + x[k]; }, 0), parte = top.reduce(function (s, x) { return s + x[k]; }, 0);
        h += '<p>Entre los ' + l.length + ' suman <b>' + fmt(tot, m.u) + '</b>; ' + (cuantos === 1 ? esc(top[0].n) + ' solo' : 'estos ' + cuantos) + ' concentra' + (cuantos === 1 ? '' : 'n') + ' el <b>' + n(parte / tot * 100, 1) + ' %</b>.</p>';
        fu.push({ que: 'Suma y porcentaje', e: 'derivado', op: 'suma de los estados con cifra; porcentaje = parte ÷ suma × 100' });
      }
      if (porHab && k !== 'pc') fu.push(fuenteDe('pob'), { que: 'Por habitante', e: 'derivado', op: 'cifra del estado ÷ su población' });
      if (m.sin && m.sin.length) h += '<p class="pa-chico">Sin ' + m.sin.map(function (a) { return porA[a] ? porA[a].n : a; }).join(', ') + ': su dato está ' + chip('pendiente', m.pend) + '.</p>';
      return { html: h, fu: fu, tit: tit, ci: top.map(function (x) { return { v: fmt(val(x), u), etq: x.n, e: porHab && k !== 'pc' ? 'derivado' : m.e }; }) };
    }

    function compara(es, k) {
      var cols = es.slice(0, 4);
      if (!k) {
        var ks = ['deuda', 'gasto', 'pc', 'dep', 'asf'];
        var h = '<p>Así se ven lado a lado:</p><div class="pa-tabla"><table><thead><tr><th></th>' + cols.map(function (e) { return '<th>' + esc(e.n) + '</th>'; }).join('') + '</tr></thead><tbody>' +
          ks.map(function (k) {
            return '<tr><th>' + esc(CORTO[k]) + '</th>' + cols.map(function (e) { return '<td>' + (e[k] == null ? chip('pendiente', M[k].pend) : fmt(e[k], M[k].u)) + '</td>'; }).join('') + '</tr>';
          }).join('') + '</tbody></table></div>';
        return { html: h, fu: ks.map(function (k) { return fuenteDe(k); }), tit: 'Comparación: ' + cols.map(function (e) { return e.n; }).join(' y '),
          ci: [].concat.apply([], cols.map(function (e) { return ks.filter(function (k) { return e[k] != null; }).map(function (k) { return { v: fmt(e[k], M[k].u), etq: e.n + ' · ' + M[k].n, e: M[k].e }; }); })) };
      }
      var m = M[k], a = cols[0], b = cols[1];
      if (a[k] == null || b[k] == null) {
        var falta = a[k] == null ? a : b;
        return { html: pendEdo(falta, k), fu: [pendFu(falta, k)], tit: m.n, ci: [] };
      }
      var mayor = a[k] >= b[k] ? a : b, menor = mayor === a ? b : a;
      var h2 = '<p><b>' + esc(a.n) + '</b>: ' + fmt(a[k], m.u) + ' · <b>' + esc(b.n) + '</b>: ' + fmt(b[k], m.u) + '.</p>';
      if (m.u === 'pct' || m.u === 'pesos2') h2 += '<p>La diferencia es de <b>' + n(mayor[k] - menor[k], m.u === 'pct' ? 1 : 2) + (m.u === 'pct' ? ' puntos' : ' pesos') + '</b> a favor de ' + esc(mayor.n) + '.</p>';
      else h2 += '<p><b>' + esc(mayor.n) + '</b> tiene <b>' + n(mayor[k] / menor[k], 1) + ' veces</b> lo de ' + esc(menor.n) + ': una diferencia de <b>' + fmt(mayor[k] - menor[k], m.u) + '</b>.</p>';
      if (cols[2]) h2 += '<p>' + cols.slice(2).map(function (e) { return '<b>' + esc(e.n) + '</b>: ' + (e[k] == null ? chip('pendiente', m.pend) : fmt(e[k], m.u)); }).join(' · ') + '.</p>';
      return { html: h2, fu: [fuenteDe(k), { que: 'Diferencia y veces', e: 'derivado', op: 'mayor − menor; mayor ÷ menor' }], tit: 'Comparación: ' + m.n,
        ci: cols.map(function (e) { return { v: fmt(e[k], m.u), etq: e.n, e: m.e }; }) };
    }
    var CORTO = { deuda: 'Deuda', gasto: 'Recibe en 2026 (Ramos 28 y 33)', pc: 'Por habitante', dep: 'Dependencia federal 2024', asf: 'Por aclarar ante la ASF' };

    function total(k) {
      var m = M[k], l = EDO.filter(function (x) { return x[k] != null; });
      var tot = l.reduce(function (s, x) { return s + x[k]; }, 0);
      return { html: '<p>Entre los ' + l.length + ' estados, ' + esc(m.n) + ' suma <b>' + fmt(tot, m.u) + '</b>.</p>', tit: 'Total: ' + m.n,
        fu: [fuenteDe(k), { que: 'Suma', e: 'derivado', op: 'suma de los ' + l.length + ' estados con cifra' }], ci: [{ v: fmt(tot, m.u), etq: m.n + ', suma de los estados', e: 'derivado' }] };
    }
    /* Los 32 congresos locales (03-11-2026, dimensión legislativa del Planisferio): lo que gastó cada uno, por curul y frente al tope del 0.70 %.
       Va antes que las Cámaras y los renglones del gasto: «congreso local» no es el Poder Legislativo federal. Cuántos lo integran lo sigue contestando legResp(). */
    var LOCAL = /congresos? (local|locales|estatal|estatales|de los estados)|diputad[oa]s? locales?|legisladores? locales?|legislaturas? (local|locales|estatal|estatales)/;
    function congLocal(t, es, dir, cuantos) {
      var k = metrica(t, MET_EDO);
      if (!/^cong/.test(k) || k === 'congn' || /union|federal|camara|senad|san lazaro/.test(t) || GANA.test(t)) return null;
      if (es.length > 1 || (!es.length && !LOCAL.test(t) && !/(congresos|legislaturas)\b/.test(t) && k !== 'congp')) return null;
      var r;
      if (es.length === 1) {
        var e = es[0];
        r = edoMet(e, k, false);
        r.ir = ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-legislativa.html', 'su congreso en el Planisferio'];
        r.sug = ['¿Qué congreso local gasta más por curul?', '¿Qué congresos pasan del tope del 0.70 %?', '¿Cuánto debe ' + e.n + '?'];
      } else {
        if (/barat|economic/.test(t)) dir = 'min';
        r = k === 'congp' && !RANK.test(t) ? sobreTope() : (TOTAL.test(t) || /\btodos\b/.test(t)) && M[k].suma && !RANK.test(t) ? total(k) : ranking(k, dir, cuantos, false);
        r.ir = ['planisferio.html?d=legislativa', 'los 32 congresos en el Planisferio'];
      }
      r.met = k;
      return r;
    }
    /* Los congresos que pasarían del tope del 0.70 % si se midiera su gasto de 2024: referencia, no incumplimiento. */
    function sobreTope() {
      var m = M.congp, l = EDO.filter(function (x) { return x.congp != null; }), arr = l.filter(function (x) { return x.congp > m.tope; }).sort(function (a, b) { return b.congp - a.congp; });
      var sin = EDO.filter(function (x) { return x.congp == null; });
      return { html: '<p>Si el gasto de 2024 de cada congreso local se midiera contra el tope del <b>0.70 %</b> del presupuesto de egresos de su estado (Constitución, art. 116, fr. II, desde el 23 de abril de 2026), <b>' + arr.length + ' de los ' + l.length + '</b> quedarían arriba:</p><ol class="pa-lista">' +
          arr.map(function (x) { return '<li><b>' + esc(x.n) + '</b>: ' + fmt(x.congp, 'pct2') + ' (' + fmt(x.cong, 'mdp') + ')</li>'; }).join('') + '</ol>' +
          '<p class="pa-ojo">Ojo: no es un incumplimiento. El tope es de 2026 y el gasto, de 2024; se divide entre el egreso que registró el INEGI, no entre el presupuesto que aprobó cada estado, y la reducción surte efecto al iniciar la legislatura siguiente (transitorio quinto). ' +
          'Al que ya está debajo, la reforma le prohíbe crecer en términos reales sobre 2026 (transitorio octavo).' + (sin.length ? ' ' + sin.map(function (x) { return esc(x.n); }).join(', ') + ' queda fuera: sin su egreso en la estadística estatal del INEGI no hay división ' + chip('pendiente', m.pend) + '.' : '') + '</p>',
        tit: 'Los congresos locales frente al tope del 0.70 %', fu: [fuenteDe('congp'), fuenteDe('cong')],
        ci: [{ v: arr.length + ' de ' + l.length, etq: 'congresos locales arriba del 0.70 % como referencia', e: 'derivado', op: m.op }],
        sug: ['¿Qué congreso local gasta más por curul?', '¿Cuánto gasta el Congreso de Jalisco?', '¿Cuántos congresos locales hay?'] };
    }
    function parte(e, k) {
      var m = M[k], l = EDO.filter(function (x) { return x[k] != null; });
      if (e[k] == null) return { html: pendEdo(e, k), fu: [pendFu(e, k)], tit: m.n, ci: [] };
      var tot = l.reduce(function (s, x) { return s + x[k]; }, 0), p = e[k] / tot * 100;
      return { html: '<p><b>' + esc(e.n) + '</b> concentra el <b>' + n(p, 1) + ' %</b> de ' + esc(m.n) + ' de los ' + l.length + ' estados: ' + fmt(e[k], m.u) + ' de ' + fmt(tot, m.u) + '.</p>',
        tit: e.n + ': su parte del total', fu: [fuenteDe(k), { que: 'Porcentaje del total', e: 'derivado', op: fmt(e[k], m.u) + ' ÷ ' + fmt(tot, m.u) + ' × 100' }],
        ci: [{ v: n(p, 1) + ' %', etq: 'parte de ' + e.n + ' en ' + m.n, e: 'derivado', op: fmt(e[k], m.u) + ' ÷ ' + fmt(tot, m.u) + ' × 100' }] };
    }

    /* ---------- Las respuestas sobre municipios ---------- */
    var MFU = MU ? { tx: 'INEGI, Estadística de Finanzas Públicas Estatales y Municipales (EFIPEM), cifras definitivas 2024', url: MU.url } : null;
    function munFu(k) { return { que: MUN_NOM[k].charAt(0).toUpperCase() + MUN_NOM[k].slice(1), e: k === 'dep' ? 'derivado' : 'oficial', fu: MFU, op: k === 'dep' ? '(participaciones + aportaciones) ÷ ingresos totales × 100' : '' }; }
    function munLugar(m, k) {
      var l = MUN.filter(function (x) { return x.a === m.a && mv(x, k) != null; }).sort(function (a, b) { return mv(b, k) - mv(a, k); });
      return { l: l.indexOf(m) + 1, de: l.length };
    }
    function munMet(m, k, otros) {
      var nom = esc(m.n) + ', ' + esc(m.en);
      var mas = otros && otros.length ? '<p class="pa-chico">Hay otro' + (otros.length > 1 ? 's' : '') + ' municipio' + (otros.length > 1 ? 's' : '') + ' con ese nombre: ' +
        otros.slice(0, 4).map(function (o) { return '<button type="button" class="pa-enlace" data-pa-pregunta="municipio ' + esc(o.n) + ' ' + esc(o.en) + '">' + esc(o.n) + ', ' + esc(o.en) + '</button>'; }).join(' · ') + '.</p>' : '';
      var MPFU = MPOB ? { tx: 'INEGI, Censo de Población y Vivienda 2020, principales resultados por localidad (ITER)', url: MPOB.pagina } : null;
      if (k === 'pob') {
        var pb = pobDe(m);
        if (pb == null) return { html: '<p><b>' + nom + '</b> no existía cuando se levantó el Censo de Población y Vivienda 2020: sus habitantes se contaron en el municipio del que se separó. El INEGI no ha publicado un conteo más reciente por municipio.</p>' + mas,
          fu: [{ que: 'Los municipios que contó el Censo 2020', e: 'oficial', fu: MPFU }], tit: m.n + ': población', ci: [] };
        var Lp = munLugar(m, 'pob');
        return { html: '<p>En <b>' + nom + '</b> vivían <b>' + n(pb, 0) + ' personas</b> según el Censo de Población y Vivienda 2020 del INEGI, el último conteo completo.' +
          (Lp.de > 1 ? ' Es el lugar <b>' + Lp.l + ' de ' + Lp.de + '</b> en población de ' + esc(m.en) + '.' : '') + '</p>' +
          '<p class="pa-chico">La cifra es de 2020, no de hoy.</p>' + mas,
          fu: [{ que: 'Población del municipio', e: 'oficial', fu: MPFU }, { que: 'Lugar en el estado', e: 'derivado', op: 'lugar entre los municipios del estado con población del Censo 2020' }],
          val: { v: pb, u: 'personas' }, tit: m.n + ', ' + m.en + ': población', ci: [{ v: n(pb, 0), etq: 'personas (Censo 2020)', e: 'oficial' }] };
      }
      if (k === 'fra' || k === 'fraC') {
        var fr = fraDe(m), MFFU = MFRA ? { tx: MFRA.fuente + ' (huellas ' + MFRA.sha256_2025.slice(0, 12) + '… y ' + MFRA.sha256_2026.slice(0, 12) + '…)', url: MFRA.pagina } : null;
        if (!fr) return { html: '<p>No tengo las carpetas por fraude de <b>' + nom + '</b>.</p>' + mas, fu: [{ que: 'Carpetas por fraude', e: 'pendiente', fu: MFFU }], tit: m.n + ': fraude', ci: [] };
        var pf = pobDe(m), tasa = pf ? fr[0] * 100000 / pf : null, Lf = munLugar(m, 'fra');
        return { html: '<p>En <b>' + nom + '</b> las fiscalías abrieron <b>' + n(fr[0], 0) + ' carpetas de investigación por fraude</b> en 2025 ' + chip('oficial') +
          ' y ' + n(fr[1], 0) + ' de enero a octubre de 2026' + (Lf.de > 1 && fr[0] > 0 ? '; es el lugar <b>' + Lf.l + ' de ' + Lf.de + '</b> en carpetas de ' + esc(m.en) : '') + '.' +
          (tasa != null ? ' Son unas <b>' + n(tasa, 1) + ' por cada 100 mil habitantes</b> ' + chip('derivado') + ' (carpetas de 2025 ÷ población del Censo 2020).' : '') + '</p>' +
          '<p class="pa-ojo">Ojo: una carpeta es una investigación, no una víctima ni un fraude comprobado, y más carpetas no quiere decir más fraude: también cuenta cuánto se denuncia y dónde se presenta la denuncia. ' +
          'La tasa mezcla dos años (carpetas de 2025, población de 2020).</p>' + mas,
          fu: [{ que: 'Carpetas por fraude del municipio', e: 'oficial', fu: MFFU }].concat(tasa != null ? [{ que: 'Por cada 100 mil habitantes', e: 'derivado', op: n(fr[0], 0) + ' × 100,000 ÷ ' + n(pf, 0) + ' habitantes (Censo 2020)' }] : []),
          val: { v: fr[0], u: 'carpetas' }, tit: m.n + ', ' + m.en + ': carpetas por fraude',
          ci: [{ v: n(fr[0], 0), etq: 'carpetas por fraude en 2025', e: 'oficial' }].concat(tasa != null ? [{ v: n(tasa, 1), etq: 'por cada 100 mil habitantes', e: 'derivado' }] : []) };
      }
      if (!m.v) return { html: '<p><b>' + nom + '</b> no reportó sus cifras de 2024 a la estadística de finanzas municipales del INEGI, así que no tengo sus números. Puedes revisar su ficha técnica en el Auditor de entes públicos.</p>' + mas,
        fu: [{ que: 'Municipios sin cifra', e: 'pendiente', fu: MFU }], tit: m.n, ci: [] };
      var ing = mv(m, 'ing'), h, fu = [munFu(k === 'iph' ? 'ing' : k || 'ing')], L;
      if (k === 'iph') {
        var pp = pobDe(m);
        if (pp == null) return { html: '<p><b>' + nom + '</b> no existía en el Censo 2020, así que no puedo dividir su ingreso entre sus habitantes. Su ingreso de 2024 fue <b>' + grande(ing, 1) + '</b>.</p>' + mas,
          fu: fu.concat([{ que: 'Los municipios que contó el Censo 2020', e: 'oficial', fu: MPFU }]), tit: m.n + ': ingreso por habitante', ci: [] };
        L = munLugar(m, 'iph');
        return { html: '<p><b>' + nom + '</b> ingresó <b>' + grande(ing, 1) + '</b> en 2024 y ahí vivían <b>' + n(pp, 0) + '</b> personas en 2020: son unos <b>$' + n(ing / pp, 0) + ' por habitante</b>.' +
          (L.de > 1 ? ' Lugar <b>' + L.l + ' de ' + L.de + '</b> en ' + esc(m.en) + '.' : '') + '</p>' +
          '<p class="pa-ojo">Ojo: mezcla el ingreso de 2024 con la población de 2020, porque el INEGI no ha publicado un conteo más reciente por municipio. Es para comparar municipios, no lo que le toca a cada persona.</p>' + mas,
          fu: fu.concat([{ que: 'Población del municipio', e: 'oficial', fu: MPFU }, { que: 'Ingreso por habitante y lugar', e: 'derivado', op: 'ingreso total 2024 ÷ población del Censo 2020; lugar entre los municipios del estado con las dos cifras' }]),
          val: { v: ing / pp, u: 'pesos' }, tit: m.n + ', ' + m.en + ': ingreso por habitante', ci: [{ v: '$' + n(ing / pp, 0), etq: 'ingreso 2024 por habitante de 2020', e: 'derivado', op: 'ingreso total 2024 ÷ población del Censo 2020' }] };
      }
      if (!k || k === 'ing') {
        L = munLugar(m, 'ing');
        h = '<p><b>' + nom + '</b> tuvo ingresos por <b>' + grande(ing, 1) + '</b> en 2024. De cada $100, <b>$' + n(mv(m, 'dep'), 1) + '</b> llegaron de la Federación (participaciones y aportaciones) y <b>$' + n(mv(m, 'propios') / ing * 100, 1) + '</b> los cobró por su cuenta.' +
          (mv(m, 'predial') ? ' Solo de predial juntó <b>' + grande(mv(m, 'predial'), 1) + '</b>.' : '') + (L.de > 1 ? ' Es el lugar <b>' + L.l + ' de ' + L.de + '</b> en ingresos de ' + esc(m.en) + '.' : '') + '</p>';
        fu.push(munFu('dep'), munFu('propios'), { que: 'Porcentajes y lugar', e: 'derivado', op: 'parte ÷ ingresos totales × 100; lugar entre los municipios del estado con cifra' });
        if (!k) {
          /* La radiografía en corto (Ronda 32, entrega B): además de lo que le entra, lo que egresó y lo que debe, y los tiempos 2 a 4. */
          var eg = mv(m, 'egr'), iv2 = mv(m, 'inv'), lr = [];
          if (eg != null) { lr.push('<b>Lo que egresó:</b> <b>' + grande(eg, 1) + '</b> en 2024 (el egreso total del INEGI cuenta también lo que quedó en caja al cierre)' + (iv2 ? '; de eso, <b>' + grande(iv2, 1) + '</b> fueron inversión pública' : '') + '.'); fu.push(munFu('egr')); }
          if (MDEU) { lr.push('<b>Lo que debe:</b> ' + sdaMunTxt(m, nom)); fu.push(sdaMunFu(m)); }
          h += (lr.length ? '<ul class="pa-lista">' + lr.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>' : '') + munTiempos(m, fu);
        }
      } else if (k === 'inv' && mv(m, 'inv') != null) {
        L = munLugar(m, 'inv');
        var mi = mv(m, 'inv'), me = mv(m, 'egr');
        h = mi === 0 ? '<p><b>' + nom + '</b> rindió su cuenta de 2024 al INEGI sin capítulo de inversión pública: reportó <b>$0</b> en obra pública y proyectos productivos.</p>' :
          '<p>En 2024, <b>' + nom + '</b> pagó <b>' + grande(mi, 1) + '</b> de inversión pública: obra pública y proyectos productivos, con su dinero y con el que le llega (el FAIS municipal incluido). ' +
          (me ? 'Son <b>$' + n(mi / me * 100, 1) + ' de cada $100</b> de su egreso total, que cuenta también lo que quedó en caja al cierre.' : '') +
          (L.de > 1 ? ' Lugar <b>' + L.l + ' de ' + L.de + '</b> en ' + esc(m.en) + '.' : '') + '</p>';
        fu.push(munFu('egr'), { que: 'De cada $100 y lugar', e: 'derivado', op: 'inversión pública ÷ egresos totales × 100; lugar entre los municipios del estado con cifra' });
      } else if (k === 'deu' && mv(m, 'deu') != null) {
        /* La deuda en su cuenta (anclar_deuda_municipios.py): lo que pagó y pidió en 2024 (INEGI) y su saldo al cierre de 2025 en el Sistema de Alertas (SHCP). */
        var dd = MDEU.mun[m.cve], md = function (x) { return grande(x, 1); };
        var txtSda = sdaMunTxt(m, nom);
        L = munLugar(m, 'deu');
        h = (mv(m, 'deu') === 0 ?
          '<p>En su cuenta de 2024 al INEGI, <b>' + nom + '</b> reportó <b>$0</b> en pagos de créditos: ni capital ni intereses.</p>' :
          '<p>En 2024, <b>' + nom + '</b> pagó <b>' + grande(mv(m, 'deu'), 1) + '</b> por sus créditos: <b>' + md(dd[1]) + '</b> de capital y <b>' + md(dd[2] + dd[3]) + '</b> de intereses y comisiones.' +
            (L.de > 1 ? ' Lugar <b>' + L.l + ' de ' + L.de + '</b> en ' + esc(m.en) + '.' : '') + '</p>') +
          '<p>' + (dd[5] ? 'Ese año pidió prestados <b>' + md(dd[5]) + '</b>.' : 'Ese año no recibió préstamos.') +
          (dd[4] ? ' Además pagó <b>' + md(dd[4]) + '</b> de adeudos de años anteriores (ADEFAS): lo que quedó a deber, sobre todo a proveedores; no es un crédito.' : '') + '</p>' +
          '<p>' + txtSda + '</p>' +
          '<p class="pa-ojo">Ojo: lo del INEGI (2024) es lo que pagó y pidió en el año; lo del Sistema de Alertas de Hacienda (cierre de 2025) mide el saldo inscrito en el Registro Público Único. ' +
          'El renglón «Financiamiento» del INEGI no es deuda nueva: casi todo es «Déficit», con que se cuadra el ingreso con el egreso.</p>';
        fu = [{ que: 'Su capítulo de deuda pública y sus empréstitos (2024)', e: 'oficial', fu: MFU },
          { que: 'Lo que pagó por sus créditos y su lugar', e: 'derivado', op: 'amortización + intereses + comisiones y gastos de la deuda; lugar entre los municipios del estado con cifra' },
          sdaMunFu(m)];
        h += munTiempos(m, fu, true);
      } else if (k === 'dep') {
        h = '<p>De cada $100 que ingresó <b>' + nom + '</b> en 2024, <b>$' + n(mv(m, 'dep'), 1) + '</b> llegaron de la Federación (participaciones y aportaciones). Lo que cobró por su cuenta fue $' + n(mv(m, 'propios') / ing * 100, 1) + ' de cada $100.</p>';
        fu.push(munFu('propios'));
      } else {
        L = munLugar(m, k);
        h = '<p>En 2024, <b>' + nom + '</b> tuvo <b>' + grande(mv(m, k), 1) + '</b> de ' + esc(MUN_NOM[k]) + '. Es el <b>' + n(mv(m, k) / ing * 100, 1) + ' %</b> de sus ingresos' + (k === 'egr' ? '' : '') + '.' +
          (L.de > 1 ? ' Lugar <b>' + L.l + ' de ' + L.de + '</b> en ' + esc(m.en) + '.' : '') + '</p>';
        fu.push({ que: 'Porcentaje y lugar', e: 'derivado', op: 'cifra ÷ ingresos totales × 100; lugar entre los municipios del estado con cifra' });
      }
      return { html: h + mas, fu: fu, val: k === 'dep' ? { v: mv(m, 'dep'), u: 'pct' } : { v: mv(m, k || 'ing'), u: 'pesos' }, tit: m.n + ', ' + m.en + ': ' + MUN_NOM[k || 'ing'], ci: [{ v: grande(mv(m, k || 'ing'), 1), etq: MUN_NOM[k || 'ing'], e: 'oficial' }] };
    }
    /* El semáforo del Sistema de Alertas de los municipios (pedido del autor, 17-11-2026: «agrega lo de municipios con deuda
       elevada»). Lo escribe anclar_deuda_municipios.py desde los libros de Hacienda (Cuenta Pública 2025); aquí solo se ordena.
       El nivel es la clasificación de Hacienda (LDF, arts. 43 y 44) y el techo, el del art. 46: no es una calificación nuestra. */
    var SEM_NOM = { 1: 'endeudamiento sostenible', 2: 'endeudamiento en observación', 3: 'endeudamiento elevado' };
    var SEM_TECHO = { 1: 'hasta el 15 %', 2: 'hasta el 5 %', 3: 'cero' };
    var MCVE = null;
    function munSemaforo(t, e) {
      var S = MDEU && MDEU.sda;
      if (!S || !S.m) return null;
      if (!MCVE) { MCVE = {}; MUN.forEach(function (x) { MCVE[x.cve] = x; }); }
      var R = S.resumen || {}, L = Object.keys(S.m).map(function (c) { return { c: c, v: S.m[c], m: MCVE[c] }; })
        .filter(function (x) { return x.m && (!e || x.m.a === e.a); });
      var de = function (s) { return L.filter(function (x) { return x.v[0] === s; }).sort(function (a, b) { return b.v[3] - a.v[3] || (a.c < b.c ? -1 : 1); }); };
      var rojo = de(3), amar = de(2), sin = de(0), verde = de(1);
      var li = function (x) {
        return '<li><b>' + esc(x.m.n) + '</b>' + (e ? '' : ', ' + esc(x.m.en)) + ': debe <b>$' + n(x.v[1], 1) + ' millones</b> en deuda y obligaciones, el <b>' + n(x.v[3], 1) +
          ' %</b> de sus ingresos de libre disposición</li>';
      };
      var donde = e ? ' de <b>' + esc(e.n) + '</b>' : '';
      var h = '<p>En el <b>Sistema de Alertas de Hacienda</b> (Cuenta Pública 2025), ' + (e ? 'de los municipios' + donde + ' con deuda inscrita, ' : 'de los <b>' + n(R.inscritos) + '</b> municipios con deuda inscrita en el Registro Público Único, ') +
        '<b>' + n(rojo.length) + '</b> ' + (rojo.length === 1 ? 'está' : 'están') + ' en <b>endeudamiento elevado</b>, <b>' + n(amar.length) + '</b> en observación y <b>' + n(verde.length) + '</b> en sostenible ' + chip('oficial') +
        '. Otros <b>' + n(sin.length) + '</b> no entregaron información suficiente para medirlos ' + chip('pendiente', 'deuda-municipios') + '.</p>';
      if (rojo.length) h += '<p>🔴 <b>Endeudamiento elevado</b> (su techo para endeudarse más es <b>cero</b>):</p><ol class="pa-lista">' + rojo.map(li).join('') + '</ol>';
      if (amar.length) h += '<p>🟡 <b>En observación</b> (solo pueden endeudarse más hasta el 5 % de sus ingresos de libre disposición)' + (amar.length > 10 ? '; los 10 con la deuda más alta frente a sus ingresos' : '') + ':</p><ol class="pa-lista">' + amar.slice(0, 10).map(li).join('') + '</ol>' +
        (amar.length > 10 ? '<p class="pa-chico">Y ' + n(amar.length - 10) + ' más. Pregúntame por uno con su nombre para ver su ficha.</p>' : '');
      if (!rojo.length && !amar.length) h += '<p>Ninguno' + donde + ' está en observación ni en endeudamiento elevado.</p>';
      h += '<p class="pa-ojo">Ojo: el semáforo es la clasificación que hace Hacienda con tres indicadores (la deuda, su pago y las obligaciones de corto plazo, frente a los ingresos); de ella sale cuánto más ' +
        'puede endeudarse cada municipio: hasta el 15 % de sus ingresos de libre disposición en sostenible, 5 % en observación y cero en elevado. No mide si la deuda se usó bien, ni califica a su gobierno. ' +
        'Los municipios sin deuda inscrita no se miden.</p>';
      var fuS = { tx: S.fuente + ' (libros de variables y resultados, sha256 ' + String(S.sha256).slice(0, 12) + '… y ' + String(S.sha256Resultados).slice(0, 12) + '…)', url: S.pagina };
      return { html: h, tit: 'Municipios con deuda elevada o en observación' + (e ? ' en ' + e.n : ''),
        fu: [{ que: 'Nivel del semáforo, deuda y obligaciones e indicador de deuda sobre ingresos de libre disposición de cada municipio', e: 'oficial', fu: fuS },
          { que: 'Techo de financiamiento neto de cada nivel (art. 46) y los tres indicadores (art. 44)', e: 'oficial', fu: { tx: 'Ley de Disciplina Financiera de las Entidades Federativas y los Municipios (última reforma DOF 10-05-2022)', url: 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LDFEFM.pdf' } },
          { que: 'Cuántos hay en cada nivel y el orden', e: 'derivado', op: 'contamos los municipios de cada nivel y los ordenamos por su indicador de deuda sobre ingresos de libre disposición, de mayor a menor' }],
        ci: rojo.concat(amar.slice(0, 10)).map(function (x) { return { v: '$' + n(x.v[1], 1) + ' millones', etq: x.m.n + ', ' + x.m.en + ' · ' + SEM_NOM[x.v[0]], e: 'oficial' }; }),
        ir: e ? ['planisferio-' + e.a.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase() + '-deuda.html', 'la deuda de sus municipios en el Planisferio'] : ['planisferio.html?d=deuda', 'la deuda en el Planisferio'],
        sug: rojo.slice(0, 2).map(function (x) { return '¿Cuánto debe el municipio de ' + x.m.n + '?'; }).concat(['¿Qué es el Sistema de Alertas?']) };
    }
    function munRanking(k, dir, cuantos, e) {
      k = k || 'ing';
      var l = MUN.filter(function (x) { return (!e || x.a === e.a) && mv(x, k) != null; }).sort(function (a, b) { return dir === 'min' ? mv(a, k) - mv(b, k) : mv(b, k) - mv(a, k); });
      /* La tasa de fraude solo entre municipios de 10 mil habitantes o más: en uno chico, pocas carpetas mueven mucho la tasa. */
      if (k === 'fraC') l = l.filter(function (x) { return pobDe(x) >= 10000; });
      var top = l.slice(0, Math.max(cuantos, 5)), u = k === 'dep' ? 'pct' : k === 'pob' ? 'per' : k === 'iph' ? 'pes' : k === 'fra' ? 'car' : k === 'fraC' ? 'tasa' : '';
      var vf = function (x) { return u === 'pct' ? n(mv(x, k), 1) + ' %' : u === 'per' ? n(mv(x, k), 0) + ' personas' : u === 'pes' ? '$' + n(mv(x, k), 0) + ' por habitante' :
        u === 'car' ? n(mv(x, k), 0) + ' carpetas' : u === 'tasa' ? n(mv(x, k), 1) + ' por cada 100 mil habitantes' : grande(mv(x, k), 1); };
      var h = '<p>' + (dir === 'min' ? 'Los municipios con menos' : 'Los municipios con más') + ' ' + esc(RKM[k]) + (e ? ' en <b>' + esc(e.n) + '</b>' : ' del país') + ':</p><ol class="pa-lista">' +
        top.map(function (x) { return '<li><b>' + esc(x.n) + '</b>' + (e ? '' : ', ' + esc(x.en)) + ': ' + vf(x) + '</li>'; }).join('') + '</ol>' +
        '<p class="pa-chico">Entre ' + n(l.length) + ' municipios con ' + (k === 'pob' ? 'población del Censo 2020' : k === 'iph' ? 'cuenta de 2024 y población del Censo 2020 (ingreso 2024 ÷ población 2020)' :
          k === 'fra' ? 'dato de carpetas por fraude del SESNSP en 2025 (con o sin carpetas)' : k === 'fraC' ? 'carpetas del SESNSP en 2025 y 10 mil habitantes o más en el Censo 2020 (carpetas × 100,000 ÷ población)' : 'cifras de 2024') + '.</p>' +
        (k === 'fra' || k === 'fraC' ? '<p class="pa-ojo">Ojo: una carpeta es una investigación, no una víctima ni un fraude comprobado, y más carpetas no quiere decir más fraude: también cuenta cuánto se denuncia y dónde se presenta la denuncia. Este orden no califica a ningún gobierno.</p>' : '') +
        (k === 'deu' ? '<p class="pa-ojo">Ojo: este orden es por lo que pagaron por sus créditos en 2024 (INEGI). El saldo al cierre de 2025 en el Sistema de Alertas de Hacienda suma $36,279.2 millones en 629 municipios medidos (41 con deuda inscrita no entregaron su información a Hacienda ' + chip('pendiente', 'deuda-municipios') + ').</p>' : '');
      var fuk = k === 'pob' || k === 'iph' ? { que: 'Población del municipio', e: 'oficial', fu: MPOB ? { tx: 'INEGI, Censo de Población y Vivienda 2020, principales resultados por localidad (ITER)', url: MPOB.pagina } : null } :
        k === 'fra' || k === 'fraC' ? { que: 'Carpetas por fraude de cada municipio', e: 'oficial', fu: MFRA ? { tx: MFRA.fuente, url: MFRA.pagina } : null } : munFu(k);
      return { html: h, fu: [fuk, { que: 'Orden', e: 'derivado', op: k === 'iph' ? 'ingreso total 2024 ÷ población del Censo 2020; ordenamos los municipios con las dos cifras' : 'ordenamos los municipios con cifra' }], tit: 'Municipios: ' + MUN_NOM[k],
        ci: top.map(function (x) { return { v: vf(x), etq: x.n + ', ' + x.en, e: k === 'dep' || k === 'iph' || k === 'fraC' ? 'derivado' : 'oficial' }; }) };
    }

    /* ---------- Sueldos de los cargos ---------- */
    var CARGO_RE = [
      ['diputado_local', /diputad[oa]s? local|diputad[oa]s? (del|de la) (congreso|estado)|congreso local/],
      ['asesor_diputados', /asesor(es)? de (los )?diputad/], ['asesor_senado', /asesor(es)? de(l| los)? senad/], ['asesor_scjn', /asesor(es)? de (la )?(corte|scjn|ministr)/],
      ['secretario_estudio', /secretari[oa]s? de estudio/], ['proyectista_tribunal', /proyectista(s)? de tribunal/], ['proyectista_juzgado', /proyectista/],
      ['subsecretario', /subsecretari/],
      ['presidencia', /presidenta de la republica|presidente de la republica|la presidenta|el presidente|\bpresi\b|presidencia|sheinbaum|claudia/],
      ['diputados', /diputad/], ['senado', /senador|senado/], ['ministro', /ministr|suprema corte|\bscjn\b/], ['magistrado', /magistrad/],
      ['juez', /\bjuez|jueza|jueces/], ['secretario', /secretari[oa]s? de estado|secretari[oa] de (hacienda|gobernacion|salud|educacion|economia|energia)|un secretario|los secretarios/]
    ];
    var GANA = /gana|ganan|sueldo|salario|cobra|cobran|percibe|perciben|le pagan|les pagan|paga|pagan|remuner|lana|varo|billete|cuanto se lleva|cuanto se llevan|ingreso/;
    var CARGO = {};
    (D.cargos || []).forEach(function (c) { CARGO[c.id] = c; });
    function cargoDe(t) {
      if (/presidente municipal|presidenta municipal|alcalde/.test(t)) return null;
      for (var i = 0; i < CARGO_RE.length; i++) if (CARGO_RE[i][1].test(t) && CARGO[CARGO_RE[i][0]]) return CARGO[CARGO_RE[i][0]];
      return null;
    }
    function cargoResp(c) {
      var sm = D.smin, mens = c.min != null && c.min !== c.max ? 'entre <b>$' + n(c.min) + ' y $' + n(c.max) + '</b>' : '<b>$' + n(c.max) + '</b>';
      var veces = sm ? c.max / sm.mes : null;
      var h = '<p>' + esc(art(c.n)) + ' gana ' + mens + ' al mes, netos (ya sin impuestos). Al año son <b>$' + n(c.anual) + '</b>.</p>' +
        (veces ? '<p>Para darte una idea: eso es <b>' + n(veces, 1) + ' veces</b> el salario mínimo general de un mes ($' + n(sm.mes, 2) + ').</p>' : '');
      var fu = [{ que: 'Sueldo mensual', e: c.e, fu: c.fu }, { que: 'Sueldo anual', e: c.ea, fu: c.fu, op: c.op }];
      if (veces) fu.push({ que: 'Salario mínimo general 2026', e: 'oficial', fu: sm.fu, op: '$' + n(sm.dia, 2) + ' diarios × 30' }, { que: 'Veces el salario mínimo', e: 'derivado', op: 'sueldo mensual neto ÷ salario mínimo mensual. El sueldo del cargo es neto y el mínimo es bruto: la comparación se queda corta' });
      return { html: h, fu: fu, val: { v: c.max, u: 'pesos', min: c.min, anual: c.anual }, tit: 'Cuánto gana: ' + c.n, ir: SUELDOS, ci: [{ v: '$' + n(c.max), etq: 'al mes, neto', e: c.e }, { v: '$' + n(c.anual), etq: 'al año, neto', e: c.ea, op: c.op }] };
    }
    function art(nom) {
      var t = nom.split(' (')[0];
      if (/^Presidenta de la Rep/.test(t)) return 'La ' + t.charAt(0).toLowerCase() + t.slice(1);
      if (/^(Presidenta|Ministra|Senadora|Diputada|Jueza|Magistrada)/.test(t)) return 'Una ' + t.charAt(0).toLowerCase() + t.slice(1).replace(/^presidenta de la república/i, 'presidenta de la República');
      return (/^(Las |Los |La |El )/.test(t) ? t : 'Un ' + t.charAt(0).toLowerCase() + t.slice(1)).replace(/^Una presidenta/, 'La presidenta');
    }
    /* «Saber más» de los sueldos: Tú contra ellos, donde están todos los cargos. */
    var SUELDOS = ['herramienta-calculadora-compara.html', 'Tú contra ellos'];
    function cargosRanking() {
      var l = (D.cargos || []).slice().sort(function (a, b) { return b.max - a.max; });
      return { html: '<p>Así quedan los sueldos mensuales netos de 2026, de mayor a menor:</p><ol class="pa-lista">' + l.map(function (c) { return '<li><b>' + esc(c.n) + '</b>: $' + n(c.max) + '</li>'; }).join('') + '</ol>',
        fu: [{ que: 'Sueldos', e: 'oficial', fu: l[0].fu }, { que: 'Orden', e: 'derivado', op: 'de mayor a menor sueldo mensual' }], tit: 'Quién gana más',
        ci: l.slice(0, 6).map(function (c) { return { v: '$' + n(c.max), etq: c.n, e: c.e }; }), ir: SUELDOS };
    }

    /* ---------- Las administraciones ---------- */
    var ADM_RE = [['salinas', /salinas/], ['zedillo', /zedillo/], ['fox', /\bfox\b|vicente fox/], ['calderon', /calderon|felipe calderon/],
      ['epn', /\bepn\b|pena nieto|enrique pena|\bpena\b/], ['amlo', /\bamlo\b|lopez obrador|andres manuel|\bobrador\b|el peje|\bpeje\b/],
      ['sheinbaum', /sheinbaum|claudia|\bcsp\b|la presidenta actual|este sexenio|sexenio actual/]];
    var ADM = {};
    (D.adm || []).forEach(function (a) { ADM[a.id] = a; });
    function admsDe(t) {
      var out = [];
      ADM_RE.forEach(function (x) { var i = t.search(x[1]); if (i >= 0 && ADM[x[0]]) out.push({ a: ADM[x[0]], i: i }); });
      return out.sort(function (a, b) { return a.i - b.i; }).map(function (x) { return x.a; });
    }
    function av(a, k) { var x = a.v[k]; return x && x.v != null ? x : null; }
    function admFu(a, k) { var x = av(a, k); return x ? { que: D.admet[k].n, e: x.e, fu: x.fu, op: x.op } : null; }
    function admResp(a, tema, sub, mon) {
      var nom = '<b>' + esc(a.n) + '</b> (' + a.a[0] + '–' + a.a[1] + ')', h = '', fu = [], ci = [];
      function v(k) { var x = av(a, k); if (!x) return null; fu.push(admFu(a, k)); ci.push({ v: fmt(x.v, D.admet[k].u), etq: D.admet[k].n, e: x.e, op: x.op }); return '<b>' + fmt(x.v, D.admet[k].u) + '</b>'; }
      if (tema === 'deuda' || !tema) {
        var i = v('deuda_ini'), f = v('deuda_fin'), c = v('deuda_cambio');
        if (i && f) h += '<p>Con ' + nom + ', la deuda pasó de ' + i + ' al recibir a ' + f + ' al entregar' + (c ? ': un cambio de ' + c : '') + '.</p>';
      }
      if (tema === 'intereses') {
        var ip = v('costo_financiero_pib'), im = v('costo_financiero_mdp');
        if (ip) h += '<p>Con ' + nom + ', en intereses de la deuda (el costo financiero) se fue en promedio ' + ip + ' al año' + (im ? '; sumados, ' + im + ' en pesos de cada año' : '') + '.</p>';
      }
      if (tema === 'gasto' || !tema) { var g = v('gasto_pib'); if (g) h += '<p>' + (tema ? 'Con ' + nom + ', el' : 'El') + ' gasto neto total promedió ' + g + ' al año.</p>'; }
      if (tema === 'ingresos') { var ig = v('ingresos_pib'); if (ig) h += '<p>Con ' + nom + ', los ingresos del sector público promediaron ' + ig + ' al año.</p>'; }
      if (tema === 'inversion') { var iv = v('inversion_pib'); if (iv) h += '<p>Con ' + nom + ', la inversión física promedió ' + iv + ' al año.</p>'; }
      /* La suma del sexenio, en pesos de cada año y en pesos de hoy (o en dólares o euros). */
      var SUMA = { gasto: 'gasto_mdp', ingresos: 'ingresos_mdp', inversion: 'inversion_mdp' }[tema];
      if (SUMA) h += admSuma(a, SUMA, mon, fu, ci);
      if (tema === 'intereses' && mon) h += admSuma(a, 'costo_financiero_mdp', mon, fu, ci, 1);
      if (tema === 'seg') h += admRitmo(a, sub, fu, ci);
      if (tema === 'peso') h += admPeso(a, fu, ci);
      if (tema === 'asf' || !tema) {
        var au = v('asf_aud'), ac = v('asf_acl'), re = tema === 'asf' ? v('asf_rec') : null;
        if (re && a.v.asf_rec.nota) fu[fu.length - 1].op += ' ' + a.v.asf_rec.nota;
        if (au || ac) h += '<p>La ASF le practicó ' + (au || 'varias') + ' auditorías' + (ac ? ' y dejó ' + ac + ' por aclarar' : '') + (re ? '; se recuperaron ' + re : '') + '.</p>' +
          (tema === 'asf' ? '<p class="pa-ojo">Ojo: «por aclarar» no es daño comprobado; es lo que, al corte, no tenía documentos que acreditaran el gasto.</p>' : '');
      }
      if (!h) h = '<p>De ' + nom + ' no tengo ese dato en su estado de cuenta.</p>';
      if (a.curso && a.aviso) h += '<p class="pa-chico">' + esc(a.aviso) + '</p>';
      return { html: h, fu: fu, ci: ci, tit: 'Estado de cuenta de ' + a.n + (tema ? ': ' + tema : '') };
    }
    /* La suma de un sexenio: pesos de cada año, de hoy, dólares o euros (el Radar). */
    function admSuma(a, k, mon, fu, ci, ya) {
      var x = a.v[k], m = D.admet[k];
      if (!x) return '';
      if (x.v == null) {
        var p = x.parcial, h = '<p class="pa-chico">' + esc(x.na) + '</p>';
        if (p) {
          h += '<p>Con los ' + (p.ys[1] - p.ys[0] + 1) + ' años con dato (' + p.ys[0] + ' a ' + p.ys[1] + ') suman <b>' + mdp(p.v) + '</b> en pesos de cada año' +
            (p.hoy ? ' (<b>' + mdp(p.hoy.v) + '</b> en pesos de ' + esc(PSO ? PSO.ref.mes : 'hoy') + ')' : '') + '.</p>';
          fu.push({ que: m.n + ' (años con dato)', e: p.e, fu: p.fu, op: p.op });
          if (p.hoy) fu.push({ que: 'En pesos de hoy', e: 'derivado', op: p.hoy.op });
        }
        return h;
      }
      var alt = mon && x[mon] ? x[mon] : x.hoy, et = alt === x.usd ? 'millones de dólares' : alt === x.eur ? 'millones de euros' : null;
      fu.push({ que: m.n, e: x.e, fu: x.fu, op: x.op });
      ci.push({ v: mdp(x.v), etq: m.n, e: x.e });
      var h2 = '<p>' + (ya ? 'En pesos de cada año suman' : 'Sumados, son') + ' <b>' + mdp(x.v) + '</b>' + (ya ? '' : ' en pesos de cada año');
      if (alt) {
        h2 += et ? ': unos <b>' + n(alt.v / 1e3, 1) + ' mil ' + et + '</b>' : ', que en pesos de ' + esc(PSO ? PSO.ref.mes : 'hoy') + ' equivalen a <b>' + mdp(alt.v) + '</b>';
        fu.push({ que: m.n + (et ? ', en ' + et.replace('millones de ', '') : ', en pesos de hoy'), e: 'derivado', op: alt.op });
      }
      return h2 + '.</p>';
    }
    /* El reloj: lo de un sexenio repartido entre sus segundos. */
    function admRitmo(a, sub, fu, ci) {
      var k = sub || 'deuda_seg', x = a.v[k], m = D.admet[k];
      if (!x) return '';
      if (x.v == null) return '<p>' + esc(x.na) + '</p>';
      var ys = [a.a[0], a.a[1]];
      var dias = 0; for (var y = ys[0]; y <= ys[1]; y++) dias += (y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0)) ? 366 : 365;
      var seg = k === 'deuda_seg' ? x.v : x.v * 1e6 / (dias * 86400);
      var que = { deuda_seg: 'la deuda creció', costo_financiero_mdp: 'se pagaron de intereses', inversion_mdp: 'se invirtieron', ingresos_mdp: 'entraron', gasto_mdp: 'se gastaron' }[k];
      fu.push({ que: m.n + ', por segundo', e: 'derivado', fu: x.fu, op: k === 'deuda_seg' ? x.op : x.op + ' Luego, entre los ' + n(dias * 86400) + ' segundos de esos años.' });
      ci.push({ v: '$' + n(seg), etq: 'Por segundo', e: 'derivado' });
      return '<p>Al ritmo de ' + esc(a.n) + ', ' + que + ' <b>$' + n(seg) + ' por segundo</b>: ' + mdp(seg * 3600 / 1e6) + ' por hora y ' + mdp(seg * 86400 / 1e6) + ' al día.</p>' +
        '<p class="pa-chico">Es una equivalencia en pesos de cada año (lo del sexenio entre sus segundos), no dinero que se mueva hoy.</p>';
    }
    /* El peso en el sexenio: inflación acumulada, dólar y euro. */
    function admPeso(a, fu, ci) {
      var x = PSO && PSO.adm[a.id];
      if (!x) return '';
      var h = '<p>Con ' + esc(a.n) + ' (' + esc(x.rec) + ' → ' + esc(x.ent) + (x.curso ? ', en curso' : '') + '), los precios subieron <b>' + n(x.infl.v, 1) + ' %</b>: $100 al recibir compraban al final lo que <b>$' + n(x.cien.v, 2) + '</b>.';
      fu.push({ que: 'Inflación acumulada', e: 'derivado', fu: PSO.fx.BX_INPC, op: x.infl.op + ' ' + x.cien.op });
      ci.push({ v: n(x.infl.v, 1) + ' %', etq: 'Inflación acumulada', e: 'derivado' });
      if (x.usd) { h += ' El dólar pasó de $' + n(x.usd.rec, 2) + ' a $' + n(x.usd.ent, 2) + ' (' + (x.usd.v > 0 ? '+' : '') + n(x.usd.v, 1) + ' %)'; fu.push({ que: 'El dólar', e: 'derivado', fu: PSO.fx.BX_USD, op: x.usd.op }); }
      if (x.eur && x.eur.rec != null) { h += ' y el euro, de $' + n(x.eur.rec, 2) + ' a $' + n(x.eur.ent, 2) + ' (' + (x.eur.v > 0 ? '+' : '') + n(x.eur.v, 1) + ' %)'; fu.push({ que: 'El euro', e: 'derivado', fu: PSO.fx.BX_EUR, op: x.eur.op }); }
      h += x.usd ? '.</p>' : '</p>';
      if (!x.eur || x.eur.rec == null) h += '<p class="pa-chico">Del euro no hay serie: ' + esc(PSO.eur_antes) + '</p>';
      return h;
    }
    function admTema(t) {
      if (/por segundo|por hora|cada segundo|ritmo|reloj|al dia|por dia/.test(t)) return 'seg';
      if (/interes|costo financiero/.test(t)) return 'intereses';
      if (/deud|debe|endeud|prest/.test(t)) return 'deuda';
      if (/inversion|\bobras?\b/.test(t)) return 'inversion';
      if (/ingres|recaud|cobr/.test(t)) return 'ingresos';
      if (/gast/.test(t)) return 'gasto';
      if (/inflacion|dolar|euro|tipo de cambio|precios|poder adquisitivo|devalu|el peso\b/.test(t)) return 'peso';
      if (/asf|aclarar|rob|auditor|corrup|desvi|transa|chingaron|clavaron|recuper/.test(t)) return 'asf';
      return '';
    }

    /* ---------- La calculadora: porcentajes y márgenes ---------- */
    var NUM = '\\$?\\s*(\\d[\\d,]*(?:\\.\\d+)?)\\s*(billones?|mil millones|millones?|mdp|mil|k)?';
    function valor(num, esc_) {
      var v = parseFloat(String(num).replace(/,/g, ''));
      var e = String(esc_ || '');
      if (/^billon/.test(e)) v *= 1e12; else if (e === 'mil millones') v *= 1e9; else if (/^millon|^mdp/.test(e)) v *= 1e6; else if (e === 'mil' || e === 'k') v *= 1e3;
      return v;
    }
    function calcula(q) {
      var t = norm(q).replace(/por ?ciento/g, '%').replace(/[¿?¡!]/g, ' ').replace(/\s+/g, ' ');
      var peso = /\$|peso|millon|mdp|billon/.test(t), m, a, b, r, op, h;
      /* Un folio o una fecha no son una división: INE/CG564/2025, 15/06/2025. */
      if (/[a-z]\d+\/\d|\b\d{1,2}\/\d{1,2}\/\d{2,4}\b/.test(t)) return null;
      if ((m = new RegExp('(\\d[\\d,]*(?:\\.\\d+)?)\\s*%\\s*(?:de|del|sobre)\\s*' + NUM).exec(t))) {
        a = parseFloat(m[1].replace(/,/g, '')); b = valor(m[2], m[3]); r = b * a / 100;
        h = '<b>El ' + n(a, a % 1 ? 2 : 0) + ' % de ' + grande(b, peso) + ' es ' + grande(r, peso) + '.</b>'; op = grande(b, peso) + ' × ' + a + ' ÷ 100';
      } else if ((m = new RegExp('(?:que|cuanto) (?:porcentaje|%|parte|por ciento)\\s*(?:es|son|representa|representan|equivale a)?\\s*' + NUM + '\\s*(?:de|del total de|sobre|respecto a|frente a)\\s*' + NUM).exec(t))) {
        a = valor(m[1], m[2]); b = valor(m[3], m[4]); r = a / b * 100;
        h = '<b>' + grande(a, peso) + ' es el ' + grande(r) + ' % de ' + grande(b, peso) + '.</b>'; op = grande(a, peso) + ' ÷ ' + grande(b, peso) + ' × 100';
      } else if ((m = new RegExp('(?:de|desde)\\s*' + NUM + '\\s*(?:a|hasta)\\s*' + NUM).exec(t)) && /aument|subi|creci|baj|cambi|variacion|diferencia|margen|cuanto (es|fue)|porcentaje|%/.test(t)) {
        a = valor(m[1], m[2]); b = valor(m[3], m[4]); r = (b - a) / a * 100;
        h = '<b>De ' + grande(a, peso) + ' a ' + grande(b, peso) + ' hay un cambio de ' + (r >= 0 ? '+' : '') + grande(r) + ' %</b> (' + (b - a >= 0 ? '+' : '−') + grande(Math.abs(b - a), peso) + ').'; op = '(' + grande(b, peso) + ' − ' + grande(a, peso) + ') ÷ ' + grande(a, peso) + ' × 100';
      } else if ((m = new RegExp(NUM + '\\s*(?:entre|dividido entre|/)\\s*' + NUM).exec(t))) {
        a = valor(m[1], m[2]); b = valor(m[3], m[4]); r = a / b;
        h = '<b>' + grande(a, peso) + ' entre ' + grande(b, false) + ' da ' + grande(r, peso) + '.</b>'; op = grande(a, peso) + ' ÷ ' + grande(b, false);
      } else if ((m = new RegExp(NUM + '\\s*(?:por|x|\\*|multiplicado por)\\s*' + NUM).exec(t))) {
        a = valor(m[1], m[2]); b = valor(m[3], m[4]); r = a * b;
        h = '<b>' + grande(a, peso) + ' por ' + grande(b, false) + ' da ' + grande(r, peso) + '.</b>'; op = grande(a, peso) + ' × ' + grande(b, false);
      } else if ((m = new RegExp(NUM + '\\s*(mas|\\+|menos|-)\\s*' + NUM).exec(t))) {
        a = valor(m[1], m[2]); b = valor(m[4], m[5]); var suma = /mas|\+/.test(m[3]); r = suma ? a + b : a - b;
        h = '<b>' + grande(a, peso) + (suma ? ' más ' : ' menos ') + grande(b, peso) + ' da ' + grande(r, peso) + '.</b>'; op = grande(a, peso) + (suma ? ' + ' : ' − ') + grande(b, peso);
      } else return null;
      if (!isFinite(r)) return { html: '<p>Esa cuenta no se puede hacer: hay una división entre cero.</p>', fu: [], tit: 'Cuenta' };
      return { html: '<p>' + h + '</p><p class="pa-chico">La cuenta: ' + esc(op) + '. Si quieres, pregúntame por una cifra de la plataforma y la uso en la cuenta.</p>', fu: [], tit: 'Cuenta', calc: 1 };
    }

    /* ---------- El país: deuda, intereses, ingresos y gasto federales ---------- */
    function cifra(tit) {
      var f = B.fichas.filter(function (x) { return x.t === 'cifra' && x.tit === tit; })[0];
      return f && f.ci && f.ci[0] ? { v: parseFloat(f.ci[0].v.replace(/[$,]/g, '')), e: f.ci[0].e, fu: (f.fu || [])[0], f: f } : null;
    }
    var NAC = /gobierno federal|del pais|el pais|de mexico|\bmexico\b|la federacion|nacional|\bpais\b|\bnacion\b|federal/;
    function nacTema(t) {
      if (/interes|costo financiero/.test(t)) return 'intereses';
      if (/deuda nueva|se endeud|nueva deuda|pide prestado|pedir prestado|endeudamiento (nuevo|neto|autorizado)/.test(t)) return 'nueva';
      if (/deud|debe\b|deben\b|adeud/.test(t)) return 'deuda';
      if (/impuesto|tributari|recaud|ingres|cobra/.test(t)) return 'ingresos';
      if (/gast|presupuesto|egres/.test(t)) return 'gasto';
      return '';
    }
    function nacional(tema) {
      var a, b, h, fu = [], dia;
      var que = function (x, q) { if (x) fu.push({ que: q, e: x.e, fu: x.fu }); return x; };
      if (tema === 'deuda') {
        a = que(cifra('Deuda pública (SHRFSP) (aprobado 2026)'), 'Deuda pública aprobada para 2026'); b = que(cifra('Deuda pública (SHRFSP) (propuesta 2027)'), 'Deuda pública propuesta para 2027');
        if (!a) return null;
        h = '<p>La deuda del país, medida en su forma más amplia (el Saldo Histórico de los Requerimientos Financieros del Sector Público, SHRFSP), es de <b>' + mdp(a.v) + '</b> en lo aprobado para 2026.' + (b ? ' Para 2027, el Paquete Económico propone <b>' + mdp(b.v) + '</b>.' : '') + '</p>';
      } else if (tema === 'intereses') {
        a = que(cifra('Costo financiero de la deuda (aprobado 2026)'), 'Costo financiero aprobado para 2026'); b = que(cifra('Costo financiero de la deuda (propuesta 2027)'), 'Costo financiero propuesto para 2027');
        if (!a) return null;
        dia = a.v / 365;
        h = '<p>Solo en intereses de la deuda (el costo financiero), en 2026 se van <b>' + mdp(a.v) + '</b>. Eso es como <b>' + mdp(dia) + ' al día</b>.' + (b ? ' Para 2027 se proponen <b>' + mdp(b.v) + '</b>.' : '') + '</p>';
        fu.push({ que: 'Al día', e: 'derivado', op: mdp(a.v) + ' ÷ 365' });
      } else if (tema === 'nueva') {
        a = que(cifra('Deuda nueva autorizada para 2026'), 'Deuda nueva autorizada para 2026');
        if (!a) return null;
        dia = a.v / 365;
        h = '<p>Para 2026, el Congreso autorizó contratar <b>' + mdp(a.v) + '</b> de deuda nueva. Repartido en el año, son <b>' + mdp(dia) + ' al día</b>.</p>';
        fu.push({ que: 'Al día', e: 'derivado', op: mdp(a.v) + ' ÷ 365' });
      } else if (tema === 'ingresos') {
        a = que(cifra('Ingresos presupuestarios (aprobado 2026)'), 'Ingresos presupuestarios aprobados para 2026'); b = que(cifra('Ingresos tributarios (aprobado 2026)'), 'Ingresos tributarios aprobados para 2026');
        var c = que(cifra('Ingresos presupuestarios (propuesta 2027)'), 'Ingresos presupuestarios propuestos para 2027');
        if (!a) return null;
        h = '<p>Para 2026 se aprobaron ingresos por <b>' + mdp(a.v) + '</b>' + (b ? '; de ellos, <b>' + mdp(b.v) + '</b> son impuestos (el ' + n(b.v / a.v * 100, 1) + ' %)' : '') + '.' + (c ? ' Para 2027 se proponen <b>' + mdp(c.v) + '</b>.' : '') + '</p>';
        if (b) fu.push({ que: 'Parte de los impuestos', e: 'derivado', op: 'ingresos tributarios ÷ ingresos presupuestarios × 100' });
      } else if (tema === 'gasto') {
        a = que(cifra('Gasto neto pagado (aprobado 2026)'), 'Gasto neto pagado aprobado para 2026'); b = que(cifra('Gasto neto pagado (propuesta 2027)'), 'Gasto neto pagado propuesto para 2027');
        if (!a) return null;
        h = '<p>Para 2026 se aprobó un gasto de <b>' + mdp(a.v) + '</b> (gasto neto pagado).' + (b ? ' Para 2027, el Paquete Económico propone <b>' + mdp(b.v) + '</b>.' : '') + '</p>';
      } else return null;
      return { html: h, fu: fu, val: { v: a.v, u: 'mdp', dia: dia }, tit: 'El país: ' + tema, ficha: a.f, ir: a.f.ir,
        sug: ['¿Cuánto se paga de intereses al día?', '¿Cuánta deuda dejó AMLO?', '¿Qué estado debe más?'] };
    }

    /* ¿La deuda del país sube o baja? (Ronda 32, pedido del autor: que «¿es cierto que la deuda bajó?» conteste eso y no
       el renglón de ingresos por financiamiento). Compara lo aprobado para 2026 con lo propuesto para 2027, en pesos y
       frente al PIB, con los renglones del Paquete (NF): ninguna cifra se escribe aquí; la diferencia es derivada. Dice
       lo que la base no cubre: el saldo observado mes a mes. */
    var DEUDA_DIR = /\b(baj[oóa]\w*|disminuy\w*|redu[jc]\w*|menor|menos|subi\w*|sube\w*|aument\w*|crec\w*|mayor|mas alta|se dispar\w*)\b/;
    function deudaTendencia(t) {
      var by = {}; NF.forEach(function (x) { by[x.id] = x; });
      var b = by['pq-f-shrfsp'], a = by['pq26-f-shrfsp'], d1 = by['pq-f-rfsp'], d0 = by['pq26-f-rfsp'];
      if (!a || !b || a.v == null || b.v == null || a.v === b.v) return null;
      var sube = b.v > a.v, dijoBaja = /\b(baj|disminuy|redu[jc]|menor|menos)/.test(t), dijoSube = /\b(subi|sube|aument|crec|mayor|mas alta|se dispar)/.test(t);
      var consta = (sube && dijoSube && !dijoBaja) || (!sube && dijoBaja && !dijoSube), dif = Math.abs(b.v - a.v);
      var h = '<p>' + (consta ? '✅ <b>Sí: en los documentos que tenemos integrados, la deuda del país ' + (sube ? 'sube' : 'baja') + '.</b>'
        : '❌ <b>No consta que ' + (sube ? 'baje' : 'suba') + ': en los documentos que tenemos integrados, la deuda del país ' + (sube ? 'sube' : 'baja') + '.</b>') +
        ' Hablamos de su medida más amplia, el Saldo Histórico de los Requerimientos Financieros del Sector Público (SHRFSP).</p><ul class="pa-lista">' +
        '<li><b>En pesos:</b> de ' + nv(a) + ' (aprobado 2026) a ' + nv(b) + ' (propuesta 2027): ' + (sube ? '+' : '−') + mdp(dif) + ' ' + chip('derivado') + '</li>' +
        (a.pib != null && b.pib != null ? '<li><b>Frente al tamaño de la economía:</b> de ' + n(a.pib, 1) + ' % a ' + n(b.pib, 1) + ' % del PIB.' + (b.d ? ' ' + esc(b.d) : '') + '</li>' : '') +
        (d0 && d1 && d0.pib != null && d1.pib != null && Math.abs(d1.pib) < Math.abs(d0.pib) && sube ? '<li><b>Lo que sí baja es el déficit</b>, no la deuda: lo que el sector público necesita financiar en el año pasa de ' +
          n(Math.abs(d0.pib), 1) + ' % a ' + n(Math.abs(d1.pib), 1) + ' % del PIB. Mientras haya déficit, la deuda sigue creciendo en pesos; solo crece más despacio.</li>' : '') + '</ul>' +
        '<p class="pa-chico"><b>Lo que esta respuesta no cubre:</b> comparo lo aprobado para 2026 con lo que el Paquete Económico propone para 2027, que el Congreso todavía puede cambiar. ' +
        'El saldo observado mes a mes lo publica Hacienda en sus informes trimestrales y aún no está integrado: de ese no afirmamos ni negamos nada. ' +
        'Si lo que leíste habla de la deuda de un estado, de Pemex o de un sexenio, pregúntame por ese: son cuentas distintas.</p>';
      return { html: h, tend: 1, tit: 'La deuda del país: ¿sube o baja?', ficha: null, ir: b.ir,
        fu: [{ que: 'Deuda pública aprobada para 2026', e: a.e, fu: a.fu }, { que: 'Deuda pública propuesta para 2027', e: b.e, fu: b.fu },
          { que: 'Diferencia', e: 'derivado', op: nv(b) + ' − ' + nv(a) }],
        ci: [{ v: nv(a), etq: 'Deuda pública (SHRFSP), aprobado 2026', e: a.e }, { v: nv(b), etq: 'Deuda pública (SHRFSP), propuesta 2027', e: b.e },
          { v: (sube ? '+' : '−') + mdp(dif), etq: 'Diferencia 2027 − 2026', e: 'derivado' }],
        val: { v: b.v, u: 'mdp' }, sug: ['¿Cuánto se paga de intereses al día?', '¿Cuánto es el déficit 2027?', '¿Qué estado debe más?'] };
    }

    /* ---------- Lo que se aprobó a cada dependencia en 2026 ---------- */
    var DEP_ALIAS = { 'sedena': 'Secretaría de la Defensa Nacional', 'defensa': 'Secretaría de la Defensa Nacional', 'ejercito': 'Secretaría de la Defensa Nacional',
      'semar': 'Secretaría de Marina', 'marina': 'Secretaría de Marina', 'sep': 'Secretaría de Educación Pública', 'educacion': 'Secretaría de Educación Pública',
      'ssa': 'Secretaría de Salud', 'salud': 'Secretaría de Salud', 'bienestar': 'Secretaría de Bienestar', 'sict': 'Secretaría de Infraestructura, Comunicaciones y Transportes',
      'sener': 'Secretaría de Energía', 'energia': 'Secretaría de Energía', 'semarnat': 'Secretaría de Medio Ambiente y Recursos Naturales',
      'shcp': 'Secretaría de Hacienda y Crédito Público', 'hacienda': 'Secretaría de Hacienda y Crédito Público', 'segob': 'Secretaría de Gobernación', 'gobernacion': 'Secretaría de Gobernación',
      'sre': 'Secretaría de Relaciones Exteriores', 'cancilleria': 'Secretaría de Relaciones Exteriores', 'sader': 'Secretaría de Agricultura y Desarrollo Rural', 'agricultura': 'Secretaría de Agricultura y Desarrollo Rural',
      'stps': 'Secretaría del Trabajo y Previsión Social', 'sedatu': 'Secretaría de Desarrollo Agrario, Territorial y Urbano', 'sectur': 'Secretaría de Turismo', 'turismo': 'Secretaría de Turismo',
      'economia': 'Secretaría de Economía', 'se': '', 'sspc': 'Secretaría de Seguridad y Protección Ciudadana', 'seguridad': 'Secretaría de Seguridad y Protección Ciudadana',
      'ine': 'Instituto Nacional Electoral', 'inegi': 'Instituto Nacional de Estadística y Geografía', 'imss': 'Instituto Mexicano del Seguro Social', 'seguro social': 'Instituto Mexicano del Seguro Social',
      'issste': 'ISSSTE', 'pemex': 'Petróleos Mexicanos', 'cfe': 'Comisión Federal de Electricidad', 'fgr': 'Fiscalía General de la República', 'fiscalia': 'Fiscalía General de la República',
      'cndh': 'Comision Nacional de los Derechos Humanos', 'secihti': 'Secretaría de Ciencia, Humanidades, Tecnología e Innovación', 'cultura': 'Secretaría de Cultura',
      'congreso': 'Poder Legislativo', 'poder legislativo': 'Poder Legislativo', 'poder judicial': 'Poder Judicial de la Federación', 'mujeres': 'Secretaría de las Mujeres',
      'anticorrupcion': 'Secretaría Anticorrupción y Buen Gobierno', 'buen gobierno': 'Secretaría Anticorrupción y Buen Gobierno', 'presidencia': 'Oficina de la Presidencia de la República' };
    var DEPS = B.fichas.filter(function (f) { return f.t === 'cifra' && /: presupuesto aprobado para 2026$/.test(f.tit); });
    function dependencia(t) {
      var hall = null, largo = 0;
      DEPS.forEach(function (f) {
        var nom = f.tit.split(':')[0], k = plano(nom).trim(), corto_ = k.replace(/^(secretaria|instituto|comision|tribunal(es)?|agencia|consejeria|fiscalia) (de (la |los |las )?|del |federal de |nacional de )?/, '');
        [k, corto_].forEach(function (x) { if (x.length >= 4 && t.indexOf(' ' + x + ' ') >= 0 && x.length > largo) { hall = f; largo = x.length; } });
      });
      Object.keys(DEP_ALIAS).forEach(function (a) {
        if (DEP_ALIAS[a] && t.indexOf(' ' + a + ' ') >= 0 && a.length > largo) {
          var f = DEPS.filter(function (x) { return plano(x.tit.split(':')[0]) === plano(DEP_ALIAS[a]); })[0];
          if (f) { hall = f; largo = a.length; }
        }
      });
      return hall;
    }
    function depResp(f) {
      var v = parseFloat(f.ci[0].v.replace(/[$,]/g, '')), nom = f.tit.split(':')[0];
      var l = DEPS.map(function (x) { return parseFloat(x.ci[0].v.replace(/[$,]/g, '')); }).sort(function (a, b) { return b - a; });
      var fed = B.fichas.filter(function (x) { return x.t === 'ficha' && plano(x.tit) === plano(nom); })[0];
      var art_ = /^(Secretar|Comisi|Fiscal|Consejer|Agencia|Oficina)/.test(nom) ? 'a la' : /^(Instituto|Poder|Tribunal |ISSSTE)/.test(nom) ? 'al' : /^Tribunales/.test(nom) ? 'a los' : 'a';
      return { html: '<p>Para 2026, ' + art_ + ' <b>' + esc(nom) + '</b> le aprobaron <b>' + mdp(v) + '</b>. Son unos <b>' + mdp(v / 365) + ' al día</b>.' +
          ' Entre las ' + l.length + ' instituciones de mi catálogo, es la <b>número ' + (l.indexOf(v) + 1) + '</b> con más presupuesto.</p>',
        fu: [{ que: 'Presupuesto aprobado 2026', e: f.ci[0].e, fu: (f.fu || [])[0] }, { que: 'Al día y lugar', e: 'derivado', op: 'aprobado ÷ 365; orden entre las instituciones del catálogo de cifras oficiales' }],
        val: { v: v, u: 'mdp' }, tit: nom + ': presupuesto 2026', ficha: f, ir: fed ? fed.ir : f.ir };
    }

    /* ---------- Cuántos municipios tiene cada estado ---------- */
    var MUNIS = ['numeros-los-municipios.html', 'Los municipios, en Números'];
    function cuentaMun(e, dir) {
      if (!MU) return null;
      var ab = e ? Object.keys(MU.ent).filter(function (x) { return (porA[x] || porA[x.replace('É', 'E')] || {}).a === e.a || x === e.a; })[0] : null;
      var fu = [{ que: 'Municipios', e: 'oficial', fu: { tx: 'INEGI, Catálogo Único de Claves de Áreas Geoestadísticas', url: MU.url } }];
      if (e && ab) return { html: '<p><b>' + esc(e.n) + '</b> tiene <b>' + n(MU.ent[ab].n) + ' municipios</b>' + (e.a === 'CDMX' ? ' (en la Ciudad de México se llaman alcaldías)' : '') + '. En todo el país hay ' + n(MU.catalogo) + '.</p>', fu: fu, tit: e.n + ': municipios', ir: MUNIS };
      var l = Object.keys(MU.ent).map(function (x) { return { n: (porA[x] || {}).n || x, c: MU.ent[x].n }; }).sort(function (a, b) { return dir === 'min' ? a.c - b.c : b.c - a.c; });
      return { html: '<p>En México hay <b>' + n(MU.catalogo) + ' municipios</b>. Los estados con ' + (dir === 'min' ? 'menos' : 'más') + ':</p><ol class="pa-lista">' + l.slice(0, 5).map(function (x) { return '<li><b>' + esc(x.n) + '</b>: ' + n(x.c) + '</li>'; }).join('') + '</ol>',
        fu: fu.concat([{ que: 'Orden', e: 'derivado', op: 'ordenamos los estados por número de municipios' }]), tit: 'Municipios por estado', ir: MUNIS };
    }

    /* ---------- La pestaña Números: ingresos, gasto, ramos, Paquete 2027 (asistente_numeros.py) ---------- */
    var NU = D.num || {}, NF = NU.filas || [], NG = NU.grupos || {}, NPAR = {};
    /* La pestaña Datos (asistente_datos.py) suma sus renglones a los mismos: ambiente, basura, Ramo 16 y la ASF. */
    var DT = D.datos || {}, PSO = DT.peso;
    var NORD = ['ing26', 'egr26', 'tres26', 'mun26', 'fed26', 'munp', 'ramo26', 'func27', 'lif27', 'pq27', 'soc27', 'inv27', 'colchon', 'cf24', 'cp25', 'r16', 'amb24', 'basura', 'asf', 'asfg', 'asfs'];
    NF.forEach(function (f) { f.alp = (f.al || []).map(function (a) { return ' ' + a + ' '; }); if (f.par) (NPAR[f.par] = NPAR[f.par] || []).push(f); });
    var NQUIERE = /cuant|monto|cifra|presupuest|recaud|cobr|gast|cuesta|cuestan|costo|asign|aprob|toca|lana|dinero|varo|porcentaje|parte|de cada|que tanto|propon|recibe|reciben|tiene|vale|suma|ingres|deja|aporta|sale|entra|billon|millon|dime|dato|ejerc|reparte|da |dan |le dan|se va|se van|va a|van a/;
    var NLISTA = /\b(cuales|lista|desglose|desglosa|reparte|se divide|se compone|en que se (gasta|va|van)|a donde va|de donde (sale|viene|vienen|entra)|renglones|rubros|todos los|todas las)\b/;
    function numFila(t) {
      var mejor = null, ml = -1e9, mo = 99;
      NF.forEach(function (f) {
        f.alp.forEach(function (a) {
          if (t.indexOf(a) < 0) return;
          var o = NORD.indexOf(f.g), L = a.length - (f.tot ? 100 : f.sut ? 50 : 0);
          if (L > ml || (L === ml && o < mo)) { mejor = f; ml = L; mo = o; }
        });
      });
      if (!mejor) return null;
      var anio = (/\b(19[89]\d|20[0-3]\d)\b/.exec(t) || [])[1];
      /* «El presupuesto de 2027» todavía es propuesta: su cifra es la del Paquete Económico. La Ley de Ingresos 2027 ya se publicó
         (DOF 13-11-2026, Ronda 11): «los ingresos de 2027» van a su total. */
      if (anio === '2027' && (mejor.id === 'egr-total' || mejor.id === 'ing-total')) return NF.filter(function (x) { return x.id === (mejor.id === 'egr-total' ? 'pq-f-gasto' : 'lif27-total'); })[0] || mejor;
      if (anio && mejor.y !== anio && mejor.par) { var otro = (NPAR[mejor.par] || []).filter(function (x) { return x.y === anio; })[0]; if (otro) mejor = otro; }
      return mejor;
    }
    function nv(f, v) {
      if (f.vt && (v == null || v === f.v)) return f.vt;
      v = v == null ? f.v : v;
      if (f.un) return n(v, f.dec || 0) + (f.un === '%' ? ' %' : ' ' + f.un);
      if (f.u === 'mdd') return '$' + n(Math.abs(v), 1) + ' millones de dólares';
      return (v < 0 ? '−' : '') + mdp(Math.abs(v));
    }
    function aDe(f) {
      var nom = f.n;
      if (/^ramo-\d/.test(f.id) && f.sg === 'Ramos generales') return 'al <b>Ramo ' + f.id.slice(5, 7) + '</b> (' + esc(nom) + ')';
      var a = /^(Secretar|Comisi|Fiscal|Consejer|Agencia|Oficina|C[aá]mara|Auditor|Suprema)/.test(nom) ? 'a la' : /^(Instituto|Poder|Tribunal |[OÓ]rgano|ISSSTE|Servicio)/.test(nom) ? 'al' :
        /^Tribunales/.test(nom) ? 'a los' : /^Entidades/.test(nom) ? 'a las' : 'a';
      return a + ' <b>' + esc(nom) + '</b>';
    }
    function del(s) { return s.replace(/^el /, 'del ').replace(/^(?!del )/, 'de '); }
    function numFrase(f, V) {
      if (f.fr) return esc(f.fr).replace('{V}', '<b>' + V + '</b>');
      var N = '<b>' + esc(f.n) + '</b>', C = '<b>' + esc(f.c || f.n) + '</b>';
      switch (f.g) {
        case 'ing26': return f.tot ? 'Para 2026, la Ley de Ingresos autoriza a la Federación a recibir <b>' + V + '</b> en total.' :
          f.sub && !f.pad ? 'Para 2026, en la Ley de Ingresos, ' + N + ' suman <b>' + V + '</b>.' : 'Para 2026, la Ley de Ingresos espera recibir <b>' + V + '</b> por ' + C + (f.c && f.c !== f.n ? ' (' + esc(f.n) + ')' : '') + (f.pad ? ', dentro del renglón ' + esc(f.pad.replace('ing-', '').toUpperCase() === 'IEPS' ? 'del IEPS' : 'de ' + (NF.filter(function (x) { return x.id === f.pad; })[0] || {}).n) : '') + '.';
        case 'egr26': return f.tot ? 'Para 2026, la Cámara de Diputados aprobó un gasto neto total de <b>' + V + '</b>.' :
          f.sub && !f.pad ? 'Para 2026, ' + (/^Gastos/.test(f.n) ? 'los ' : 'el ') + '<b>' + esc(f.n.charAt(0).toLowerCase() + f.n.slice(1)) + '</b> ' + (/^Gastos/.test(f.n) ? 'suman' : 'suma') + ' <b>' + V + '</b>.' : 'Para 2026, el Presupuesto de Egresos asigna <b>' + V + '</b> a ' + N + '.';
        case 'fed26': return f.tot ? 'Para 2026, el gasto federalizado —lo que baja a estados y municipios— es de <b>' + V + '</b>.' : 'Para 2026, por ' + N + ' se transfieren <b>' + V + '</b> a estados y municipios.';
        case 'mun26': return f.tot ? 'Para 2026, el Presupuesto etiqueta <b>' + V + '</b> como recursos de origen municipal.' : 'Para 2026, el ' + C + ' reparte <b>' + V + '</b> entre los municipios.';
        case 'ramo26': return 'Para 2026, el Presupuesto le aprobó <b>' + V + '</b> ' + aDe(f) + '.';
        case 'cp25': return 'En 2025, ' + aDe(f).replace(/^a la /, 'la ').replace(/^al /, 'el ').replace(/^a los /, 'los ').replace(/^a /, '') + ' ejerció <b>' + V + '</b>, según la Cuenta Pública.';
        case 'pq27': return (f.y === '2027' ? 'Para 2027, el Paquete Económico propone: ' : 'En lo aprobado para 2026: ') + N + ', <b>' + V + '</b>' + (f.pib != null ? ' (' + n(f.pib, 1) + ' % del PIB)' : '') + '.' + (f.v < 0 ? ' El signo menos indica faltante.' : '');
        case 'func27': return 'Para 2027, el Paquete Económico propone <b>' + V + '</b> para ' + N + '. En 2026 se aprobaron <b>' + nv(f, f.v26) + '</b>; según los Criterios, el cambio es de <b>' + (f['var'] > 0 ? '+' : '') + n(f['var'], 1) + ' % real</b>.';
        case 'soc27': case 'inv27': return 'Para 2027, el Paquete Económico propone <b>' + V + '</b> para ' + N + '.';
        case 'colchon': return N + ': <b>' + V + '</b>' + (f.pib != null ? ' (' + n(f.pib, 1) + ' % del PIB)' : '') + (f.tipo === 'contingente' ? '. Es un pasivo contingente: no cuenta como deuda pública, pero puede volverse gasto.' : '.');
        case 'munp': return 'En 2024, los municipios del país reportaron ' + C + ': <b>' + V + '</b>, según el INEGI.';
        case 'mir24': return 'En 2024, el programa ' + N + ' ejerció <b>' + V + '</b>, según la Cuenta Pública.';
        case 'cf24': return 'En 2024, según la Cuenta Pública, el Gobierno Federal registró en ' + N + ' <b>' + V + '</b>.';
      }
      return N + ': <b>' + V + '</b>.';
    }
    function numResp(f, t, porHab) {
      var PAD = f.pad ? NF.filter(function (x) { return x.id === f.pad; })[0] : null;
      var G = PAD ? { n: 'lo que deja ' + (PAD.c || PAD.n), tot: PAD.v } : NG[f.g] || {}, V = nv(f), fu = [{ que: f.n + ' (' + f.y + ')', e: f.e, fu: f.fu, op: f.op }], h = '', ops = [];
      var pide = PCT.test(t) || /de cada (peso|\$? ?100|cien)/.test(t);
      if (PAD && PAD.gn) G = { n: PAD.gn, tot: PAD.v };
      var p = !f.tot && G.tot && f.u !== 'mdd' && !f.un && !f.st && f.v > 0 && f.v <= G.tot ? f.v / G.tot * 100 : null;
      if (PAD && f.g === 'egr26') G.n = 'el ' + PAD.n.charAt(0).toLowerCase() + PAD.n.slice(1);
      if (PAD && f.g === 'fed26') G.n = 'el ' + (PAD.c || PAD.n);
      if (p != null && pide) h += '<p>De cada $100 ' + esc(del(G.n)) + ', <b>$' + n(p, 2) + '</b> son ' + esc(f.c || f.n) + '.</p>';
      h += '<p>' + numFrase(f, V);
      if (p != null && !pide) h += ' Es el <b>' + n(p, p < 1 ? 2 : 1) + ' %</b> ' + esc(del(G.n)) + ' (' + mdp(G.tot) + ').';
      if (p != null) ops.push(mdp(f.v) + ' ÷ ' + mdp(G.tot) + ' × 100');
      var dia = !f.st && !f.un && f.u !== 'mdd' && f.v > 365 ? f.v / 365 : null;
      if (dia && !porHab) { h += ' Son unos <b>' + mdp(dia) + ' al día</b>.'; ops.push(mdp(f.v) + ' ÷ 365'); }
      if (porHab && NU.pob && f.u !== 'mdd' && !f.un && f.v > 0) {
        var ph = f.v * 1e6 / NU.pob.v;
        h += ' Repartido entre los ' + n(NU.pob.v) + ' habitantes, son <b>$' + n(ph, ph < 100 ? 2 : 0) + ' por persona</b>.';
        ops.push(mdp(f.v) + ' ÷ ' + n(NU.pob.v) + ' habitantes (CONAPO)');
        fu.push({ que: 'Población a mitad de 2026', e: 'derivado', fu: NU.pob.fu });
      }
      h += '</p>';
      /* En qué se va, por capítulo de gasto, y lo pagado en lo que va de 2026. */
      var CAPS = [['1000', /sueldo|nomina|salario|personal|plaza|servicios personales/], ['2000', /material|suministro/], ['3000', /servicios generales|renta|viatic|asesori|luz|telefon/],
        ['4000', /transferencia|subsidio|ayuda/], ['5000', /bienes muebles|mueble|vehicul|equipo/], ['6000', /inversion publica|obra/]];
      if (f.caps) {
        var tc = f.caps.l.reduce(function (s, x) { return s + x[2]; }, 0), cq = CAPS.filter(function (z) { return z[1].test(t); })[0];
        var cx = cq ? f.caps.l.filter(function (x) { return x[0] === cq[0]; })[0] : null;
        if (cx) h = '<p>En ' + f.caps.y + ' (' + f.caps.et + '), ' + aDe(f).replace(/^a la /, 'la ').replace(/^al /, 'el ').replace(/^a los /, 'los ').replace(/^a /, '') + ' destina a <b>' + esc(cx[1]) + '</b> (capítulo ' + cx[0] + ') <b>' + mdp(cx[2]) + '</b>: el <b>' + n(cx[2] / tc * 100, 1) + ' %</b> de su gasto por capítulo.</p>' + h;
        else if (/capitulo|en que (gasta|se va|se le va)|desglose|en que lo gasta/.test(t)) h += '<p>Por capítulo de gasto (' + f.caps.y + ', ' + f.caps.et + '):</p><ul class="pa-lista">' + f.caps.l.map(function (x) { return '<li>' + esc(x[1]) + ': <b>' + mdp(x[2]) + '</b> (' + n(x[2] / tc * 100, 1) + ' %)</li>'; }).join('') + '</ul>';
        if (cx || /capitulo|en que (gasta|se va|se le va)|desglose|en que lo gasta/.test(t)) { fu.push({ que: 'Por capítulo de gasto (' + f.caps.y + ')', e: 'oficial', fu: f.caps.fu }); ops.push('cada capítulo ÷ ' + mdp(tc) + ' × 100'); }
      }
      if (f.av) {
        var ab = f.av.mod || f.v;
        h += '<p>Al ' + esc(f.av.corte) + ' había pagado <b>' + mdp(f.av.v) + '</b>, el ' + n(f.av.v / ab * 100, 1) + ' % de lo ' + (f.av.mod ? 'modificado (' + mdp(f.av.mod) + ')' : 'aprobado') + '.</p>';
        fu.push({ que: 'Pagado al ' + f.av.corte, e: 'oficial', fu: f.av.fu }); ops.push(mdp(f.av.v) + ' ÷ ' + mdp(ab) + ' × 100');
      }
      /* El mismo dinero en otro año: lo aprobado, lo propuesto o lo ejercido. */
      var her = f.sx ? [] : (NPAR[f.par] || []).filter(function (x) { return x !== f && x.y !== f.y && x.g !== 'func27'; });
      var fn = f.g === 'egr26' ? (NPAR[f.id] || []).filter(function (x) { return x.g === 'func27'; })[0] : null;
      her.forEach(function (x) {
        if (x.fr) { h += '<p>' + numFrase(x, nv(x)) + '</p>'; fu.push({ que: x.n + ' (' + x.y + ')', e: x.e, fu: x.fu }); if (x.op) ops.push(x.op); return; }
        h += '<p>' + (x.y === '2025' ? 'En 2025 ejerció <b>' + nv(x) + '</b> (Cuenta Pública).' : x.y === '2027' ? 'Para 2027, el Paquete Económico propone <b>' + nv(x) + '</b>' + (x.pib != null ? ' (' + n(x.pib, 1) + ' % del PIB)' : '') + '.' :
          x.y === '2026' && x.g === 'ramo26' ? 'Para 2026 le aprobaron <b>' + nv(x) + '</b>.' : 'En lo aprobado para 2026: <b>' + nv(x) + '</b>' + (x.pib != null ? ' (' + n(x.pib, 1) + ' % del PIB)' : '') + '.') + '</p>';
        fu.push({ que: x.n + ' (' + x.y + ')', e: x.e, fu: x.fu });
      });
      if (fn) { h += '<p>Para 2027, el Paquete Económico propone <b>' + nv(fn) + '</b> (' + (fn['var'] > 0 ? '+' : '') + n(fn['var'], 1) + ' % real, según los Criterios).</p>'; fu.push({ que: fn.n + ' (2027)', e: fn.e, fu: fn.fu }); }
      /* Los totales: la otra medida oficial que también circula. */
      var cg = NU.cgpe || {};
      if (f.id === 'egr-total' && cg.gasto) {
        h += '<p class="pa-chico">Ojo: Hacienda también publica el <b>gasto neto pagado</b> (lo que de verdad sale de caja): ' + mdp(cg.gasto.m26) + ' en 2026 y ' + mdp(cg.gasto.m) + ' propuestos para 2027. Son dos medidas oficiales distintas; por eso a veces leerás una u otra.</p>';
        fu.push({ que: 'Gasto neto pagado', e: 'oficial', fu: CGPE_FU() });
      }
      if (f.id === 'ing-total' && cg.ing) {
        var deu = NF.filter(function (x) { return x.id === 'ing-deuda'; })[0];
        if (deu) { h += '<p>De eso, <b>' + mdp(deu.v) + '</b> son deuda nueva (el ' + n(deu.v / f.v * 100, 1) + ' %): la Ley la cuenta como ingreso y por eso cuadra con el gasto.</p>'; ops.push(mdp(deu.v) + ' ÷ ' + mdp(f.v) + ' × 100'); }
        h += '<p class="pa-chico">Sin la deuda, los <b>ingresos presupuestarios</b> de 2026 son ' + mdp(cg.ing.m26) + '; para 2027 se proponen ' + mdp(cg.ing.m) + '.</p>';
        fu.push({ que: 'Ingresos presupuestarios', e: 'oficial', fu: CGPE_FU() });
      }
      if (f.d) h += '<p class="pa-chico">' + esc(corto(f.d, 320)) + (f.ley ? ' 📖 ' + esc(f.ley) + '.' : '') + '</p>';
      if (f.op && f.e === 'derivado') fu[0].op = f.op;
      if (ops.length) fu.push({ que: 'Porcentaje, al día o por persona', e: 'derivado', op: ops.join('; ') });
      var otros = NF.filter(function (x) { return x.g === f.g && x !== f && !x.tot && x.alp.length && (f.pad ? x.pad === f.pad : f.sub ? x.sub && !x.pad && x.d === f.d : !x.sub); }).sort(function (a, b) { return b.v - a.v; }).slice(0, 2);
      var sug = otros.map(function (x) { return '¿Y ' + (x.c || x.n).replace(/ \((Cuenta Pública )?\d{4}\)$/, '') + '?'; });
      if (f.sx && f.par) {
        var ya = (NPAR[f.par] || []).map(function (x) { return x.y; }).filter(function (y) { return y < f.y; }).sort();
        if (ya.length) sug.unshift('¿Y en ' + ya[ya.length - 1] + '?');
      }
      if ((NG[f.g] || {}).sug) sug = NG[f.g].sug.filter(function (x) { return plano(x) !== plano(t); }).slice(0, 3);
      else if (G.lista) sug.push(f.g === 'ing26' ? '¿Qué impuesto deja más?' : f.g === 'ramo26' ? '¿Qué dependencias tienen más presupuesto?' : f.g === 'egr26' ? '¿En qué se gasta el presupuesto?' : '¿Cuáles son todos?');
      return { html: h, fu: fu, ci: [{ v: V, etq: f.n + ' (' + f.y + ')', e: f.e }], val: f.u === 'mdd' || f.un || f.vt ? null : { v: f.v, u: 'mdp', dia: dia },
        tit: f.n + ' (' + f.y + ')', ir: f.ir, sug: sug };
    }
    function CGPE_FU() { var x = NF.filter(function (z) { return z.g === 'pq27'; })[0]; return x ? x.fu : null; }
    function numGrupo(t) {
      if (/ramo 16|presupuesto ambiental|sector ambiental|organos? (del sector )?ambiental|organos? de (la )?semarnat/.test(t)) return ['r16'];
      if (/costo ambiental|dano ambiental|ctada|deterioro ambiental|cuenta ambiental|costos ambientales/.test(t)) return ['amb24'];
      if (/aclarar|asf|auditoria superior/.test(t) && /renglones|dependencias|temas|diez/.test(t)) return ['asfs'];
      if (/aclarar|asf|auditoria superior/.test(t) && /concentra|grupo|sector|rubro/.test(t)) return ['asfg'];
      if (/programas? sociales?|apoyos sociales|programas del bienestar|becas y pensiones/.test(t)) return ['soc27'];
      if (/\b(obras|proyectos|inversion)\b/.test(t) && /2027|prioritari|paquete|propon/.test(t)) return ['inv27'];
      if (/tres (grandes )?presupuestos|presupuesto (social|nacional)\b.*presupuesto/.test(t)) return ['tres26'];
      if (/finalidad|funcional/.test(t)) return ['func27'];
      if (/federalizado/.test(t)) return ['fed26'];
      if (/\bimpuestos?\b/.test(t)) return ['ing26', 'Impuestos'];
      if (/\bramos?\b|secretarias?\b|dependencias?\b|instituciones\b/.test(t)) return ['ramo26'];
      if (/ingreso|origen|de donde (sale|viene|vienen|entra)|recaud|entra el dinero/.test(t)) return ['ing26'];
      if (/gast|egreso|presupuesto|en que se (gasta|va|van)|a donde va/.test(t)) return ['egr26'];
      return null;
    }
    function numLista(gr, dir, cuantos) {
      var G = NG[gr[0]] || {};
      var l = NF.filter(function (x) { return x.g === gr[0] && (G.li ? x.li : !x.sub && !x.tot) && (!gr[1] || x.sg === gr[1]); }).sort(function (a, b) { return dir === 'min' ? a.v - b.v : b.v - a.v; });
      if (!l.length) return null;
      var top = cuantos > 1 ? l.slice(0, cuantos) : l.length > 12 ? l.slice(0, 10) : l;
      var tot = G.tot || null, sumaGr = gr[1] ? l.reduce(function (s, x) { return s + x.v; }, 0) : null;
      var h = '<p>' + esc(gr[1] ? 'Los impuestos de 2026, según la Ley de Ingresos' : G.lista) + (dir === 'min' ? ', de menor a mayor' : ', de mayor a menor') + ':</p><ol class="pa-lista">' +
        top.map(function (x) { return '<li><b>' + esc(x.c || x.n) + '</b>: ' + nv(x) + (tot && !x.st ? ' <span class="pa-chico">(' + n(x.v / tot * 100, 1) + ' %)</span>' : '') + '</li>'; }).join('') + '</ol>';
      if (top.length < l.length) h += '<p class="pa-chico">Son ' + l.length + ' en total; te muestro ' + top.length + '. Pregúntame por cualquiera.</p>';
      if (sumaGr) h += '<p>Juntos suman <b>' + mdp(sumaGr) + '</b>' + (tot ? ', el ' + n(sumaGr / tot * 100, 1) + ' % ' + esc(del(G.n)) : '') + '.</p>';
      else if (tot) h += '<p>El total es <b>' + mdp(tot) + '</b>.</p>';
      var fu = [{ que: G.lista || 'Lista', e: 'oficial', fu: top[0].fu }];
      if (tot) fu.push({ que: 'Porcentajes y orden', e: 'derivado', op: 'cada renglón ÷ ' + mdp(tot) + ' × 100; ordenados por monto' });
      return { html: h, fu: fu, ci: top.slice(0, 8).map(function (x) { return { v: nv(x), etq: x.c || x.n, e: x.e }; }), tit: gr[1] ? 'Los impuestos de 2026' : G.lista, ir: G.ir,
        sug: top.slice(0, 2).map(function (x) { return '¿Cuánto es ' + (x.c || x.n) + '?'; }) };
    }
    /* El Paquete Económico 2027, en corto. */
    function pqResumen() {
      var by = {}; NF.forEach(function (x) { by[x.id] = x; });
      var ids = ['pq-f-gasto', 'pq-f-ing', 'pq-f-trib', 'pq-f-balance', 'pq-f-rfsp', 'pq-f-costofin', 'pq-f-shrfsp'], li = [], fu = [];
      ids.forEach(function (k) {
        var x = by[k], y = by[k.replace('pq-', 'pq26-')];
        if (!x) return;
        li.push('<li><b>' + esc(x.n) + ':</b> ' + nv(x) + (x.pib != null ? ' (' + n(x.pib, 1) + ' % del PIB)' : '') + (y ? '; en 2026 se aprobó ' + nv(y) : '') + '.</li>');
      });
      if (!li.length) return null;
      fu.push({ que: 'Paquete Económico 2027', e: 'oficial', fu: by['pq-f-gasto'].fu });
      return { html: '<p>El Paquete Económico 2027 llegó a la Cámara de Diputados el 8 de septiembre de 2026. <b>Todavía es propuesta</b>: los diputados pueden cambiarlo. En corto, propone:</p><ul class="pa-lista">' + li.join('') + '</ul>' +
          '<p class="pa-chico">El signo menos indica faltante (déficit).</p>', fu: fu, tit: 'El Paquete Económico 2027, en corto', ir: ['numeros-paquete-2027.html', 'El Paquete Económico 2027'],
        ci: ids.filter(function (k) { return by[k]; }).map(function (k) { return { v: nv(by[k]), etq: by[k].n + ' (2027)', e: 'oficial' }; }),
        sug: ['¿Cuáles son los programas sociales?', '¿Cuánto es el déficit 2027?', '¿A cuánto va a estar el dólar en 2027?'] };
    }
    /* Las series de 1990 a 2025 (Radar hacendario). */
    function serieResp(t, anio) {
      var S = NU.serie || {}, k = ['costo_financiero', 'inversion', 'ingresos', 'gasto'].filter(function (x) { return S[x] && new RegExp(S[x].re).test(t); })[0];
      if (!k) return null;
      var x = S[k].a[anio];
      if (!x) return null;
      return { html: '<p>En <b>' + anio + '</b>, ' + esc(S[k].n) + (k === 'ingresos' ? ' sumaron' : ' sumó') + ' <b>' + mdp(x[0]) + '</b>' + (x[1] != null ? ', el <b>' + n(x[1], 1) + ' % del PIB</b>' : '') + '.</p>' +
          '<p class="pa-chico">Son pesos de ese año (sin ajustar por inflación). Para comparar años, mira el porcentaje del PIB.</p>',
        fu: [{ que: S[k].n + ' ' + anio, e: 'oficial', fu: S[k].fu }], ci: [{ v: mdp(x[0]), etq: S[k].n + ' ' + anio, e: 'oficial' }], val: { v: x[0], u: 'mdp' },
        tit: S[k].n + ' en ' + anio, ir: ['radar-hacendario.html', 'el Radar hacendario'], serie: k,
        sug: [S[k].a[anio - 10] ? '¿Y en ' + (anio - 10) + '?' : '¿Y en ' + (+anio + 5) + '?', '¿Cuánto es el presupuesto 2026?'] };
    }
    /* El marco macroeconómico del Paquete 2027 (supuestos, no pesos). */
    function marcoResp(t) {
      var m = null, ml = 0;
      (NU.marco || []).forEach(function (x) { x.al.forEach(function (a) { if (t.indexOf(' ' + a + ' ') >= 0 && a.length > ml) { m = x; ml = a.length; } }); });
      if (!m) return null;
      return { html: '<p>Para 2027, el Paquete Económico supone: <b>' + esc(m.n) + '</b>, <b>' + esc(m.p27) + '</b> (' + esc(m.u) + '). Para 2026 se aprobó con ' + esc(m.a26) + ' y el cierre estimado es ' + esc(m.e26) + '.</p>' +
          (m.nota ? '<p class="pa-chico">' + esc(m.nota) + '</p>' : '') + '<p class="pa-chico">Es un supuesto de Hacienda para calcular el presupuesto, no un pronóstico garantizado.</p>',
        fu: [{ que: 'Marco macroeconómico 2027', e: 'oficial', fu: CGPE_FU() }], ci: [{ v: m.p27 + ' ' + m.u, etq: m.n + ' (supuesto 2027)', e: 'oficial' }],
        tit: m.n + ': supuesto 2027', ir: ['numeros-paquete-2027-cifras.html', 'Las cifras del Paquete 2027'] };
    }

    /* ---------- La pestaña Datos: el peso en el tiempo, las descargas, los plazos y la lista 69-B ---------- */
    function pesoResp(t, q) {
      if (!PSO) return null;
      var R = PSO.ref, F = PSO.fx, yrs = (t.match(/\b(19[89]\d|20[0-3]\d)\b/g) || []).map(Number);
      var pasado = yrs.filter(function (y) { return PSO.inpc[y]; })[0], futuro = yrs.filter(function (y) { return y > 2027 && y <= 2032; })[0];
      var dolar = /\b(dolar|dolares|tipo de cambio)\b/.test(t), euro = /\beuros?\b/.test(t), infl = /inflacion|carestia|suben los precios|subieron los precios/.test(t);
      var maquina = (/\b(hoy|ahora|actualmente|actuales)\b/.test(t) && /\b(valen|vale|valdrian|valdria|equivalen?|serian|seria|son|alcanzan?|alcanzaria)\b/.test(t)) || /pesos (de|del) (19[89]\d|20[0-3]\d)|de (19[89]\d|20[0-3]\d) (a|en) pesos de hoy|(valen|vale|valdrian|valdria|equivalen?|serian|seria|alcanzan?) (hoy|ahora|actualmente)|en pesos de hoy|a pesos de hoy|hoy (valen|vale|equivalen?)|poder adquisitivo/.test(t);
      if (maquina && pasado) {
        var nums = (q.replace(/\b(19[89]\d|20[0-3]\d)\b/g, ' ').match(/\$?\s*\d[\d,]*(\.\d+)?\s*(mil millones|millones|millon|mil)?/g) || []).filter(function (x) { return /\d/.test(x); });
        var m = nums.length ? valor(nums[0].replace(/[$\s]/g, '').replace(/(mil millones|millones|millon|mil)$/, ''), (/(mil millones|millones|millon|mil)\s*$/.exec(nums[0]) || [])[1]) : 100;
        var hoy = m * R.inpc / PSO.inpc[pasado], usd = PSO.usd[pasado] ? m / PSO.usd[pasado] : null;
        var mm = function (v) { return v >= 1e6 ? grande(v, true) : '$' + n(v, 2); };
        return { html: '<p><b>' + mm(m) + '</b> de ' + pasado + ' equivalen hoy a <b>' + mm(hoy) + '</b> (pesos de ' + esc(R.mes) + ').' +
            (usd ? ' En dólares de ese año eran <b>US' + mm(usd) + '</b>.' : '') + '</p><p class="pa-chico">Es la misma capacidad de compra: a la cifra se le quita la inflación con el INPC. No cuenta intereses ni rendimientos.</p>',
          fu: [{ que: 'En pesos de hoy', e: 'derivado', fu: F.BX_INPC, op: mm(m) + ' × INPC de ' + R.mes + ' (' + n(R.inpc, 3) + ') ÷ INPC promedio de ' + pasado + ' (' + n(PSO.inpc[pasado], 3) + ')' }]
            .concat(usd ? [{ que: 'En dólares de ' + pasado, e: 'derivado', fu: F.BX_USD, op: mm(m) + ' ÷ ' + n(PSO.usd[pasado], 4) + ', el dólar promedio de ' + pasado }] : []),
          ci: [{ v: mm(hoy), etq: mm(m) + ' de ' + pasado + ' en pesos de hoy', e: 'derivado' }], tit: 'El peso de ' + pasado + ' en pesos de hoy',
          ir: [PSO.ir.maquina, 'La máquina del tiempo del peso'], sug: ['¿A cuánto estaba el dólar en ' + pasado + '?', '¿Cuál es la inflación?', '¿Cuánta inflación hubo con AMLO?'] };
      }
      if (/supuesto|paquete|presupuesto/.test(t)) return null;
      if (futuro && (dolar || infl)) {
        var pr = PSO.proy.filter(function (x) { return x.y === futuro; })[0];
        if (!pr) return null;
        return { html: '<p>Para ' + futuro + ', Hacienda proyecta ' + (dolar ? 'un dólar promedio de <b>$' + n(pr.usd, 1) + '</b>' : '') + (dolar && infl ? ' y ' : '') + (infl ? 'una inflación de <b>' + n(pr.infl, 1) + ' %</b> de diciembre a diciembre' : '') + '.</p>' +
            '<p class="pa-chico">' + esc(PSO.proy_aviso) + (euro ? ' ' + esc(PSO.proy_eur) : '') + '</p>',
          fu: [{ que: 'Proyección ' + futuro, e: 'oficial', fu: F.CGPE2027_MACRO }], ci: [{ v: dolar ? '$' + n(pr.usd, 1) : n(pr.infl, 1) + ' %', etq: (dolar ? 'Dólar' : 'Inflación') + ' proyectado ' + futuro, e: 'oficial' }],
          tit: 'Proyección de Hacienda para ' + futuro, ir: [PSO.ir.monedas, 'El peso frente al dólar, el euro y la inflación'] };
      }
      if (yrs.some(function (y) { return y >= 2026; })) return null;
      if ((dolar || euro) && pasado) {
        var eu = euro && PSO.eur[pasado], du = PSO.usd[pasado];
        if (euro && !eu) return { html: '<p>De ' + pasado + ' no hay cotización del euro. ' + esc(PSO.eur_antes) + '</p>', fu: [], tit: '' };
        return { html: '<p>En ' + pasado + ', ' + (euro ? 'el euro costó en promedio <b>$' + n(eu, 4) + '</b>' : 'el dólar costó en promedio <b>$' + n(du, 4) + '</b>') + ' pesos.</p>' +
            '<p class="pa-chico">Es el promedio de los doce meses de ese año que publica el Banco de México. Hoy cuesta $' + n(euro ? PSO.hoy.eur : PSO.hoy.usd, 4) + '.</p>',
          fu: [{ que: (euro ? 'Euro' : 'Dólar') + ' promedio ' + pasado, e: 'derivado', fu: euro ? F.BX_EUR : F.BX_USD, op: 'promedio de los 12 meses de ' + pasado }], tit: (euro ? 'El euro' : 'El dólar') + ' en ' + pasado,
          ci: [{ v: '$' + n(euro ? eu : du, 4), etq: (euro ? 'Euro' : 'Dólar') + ' promedio ' + pasado, e: 'derivado' }], ir: [PSO.ir.monedas, 'El peso frente al dólar, el euro y la inflación'] };
      }
      if (infl && pasado && PSO.infl[pasado] != null) {
        return { html: '<p>En ' + pasado + ', los precios subieron <b>' + n(PSO.infl[pasado], 1) + ' %</b> de diciembre a diciembre.</p>',
          fu: [{ que: 'Inflación ' + pasado, e: 'derivado', fu: F.BX_INPC, op: 'INPC de diciembre de ' + pasado + ' ÷ INPC de diciembre de ' + (pasado - 1) + ' − 1' }], tit: 'La inflación de ' + pasado,
          ci: [{ v: n(PSO.infl[pasado], 1) + ' %', etq: 'Inflación ' + pasado, e: 'derivado' }], ir: [PSO.ir.monedas, 'El peso frente al dólar, el euro y la inflación'], sug: ['¿Cuánta inflación hubo con AMLO?', '¿Cuánto valen 100 pesos de ' + pasado + ' hoy?'] };
      }
      if ((dolar || euro) && !/2027|va a estar|estar[aá]|estimad|pronostic|proyec/.test(t)) {
        return { html: '<p>Hoy (' + esc(PSO.hoy.fecha) + ') ' + (euro && !dolar ? 'un <b>euro</b> cuesta <b>$' + n(PSO.hoy.eur, 4) + '</b> y un <b>dólar</b>, <b>$' + n(PSO.hoy.usd, 4) + '</b>.' :
            'un <b>dólar</b> cuesta <b>$' + n(PSO.hoy.usd, 4) + '</b> y un <b>euro</b>, <b>$' + n(PSO.hoy.eur, 4) + '</b>.') + '</p>' +
            '<p class="pa-chico">El del dólar es el FIX que publica el Banco de México.</p>',
          fu: [{ que: 'Dólar y euro de hoy', e: 'oficial', fu: F.BX_DIARIO }], tit: 'El dólar y el euro hoy',
          ci: [{ v: '$' + n(PSO.hoy.usd, 4), etq: 'Dólar (FIX)', e: 'oficial' }, { v: '$' + n(PSO.hoy.eur, 4), etq: 'Euro', e: 'oficial' }],
          ir: [PSO.ir.monedas, 'El peso frente al dólar, el euro y la inflación'], sug: ['¿A cuánto estaba el dólar en 2000?', '¿Cuánto subió el dólar con Peña Nieto?', '¿A cuánto va a estar el dólar en 2027?'] };
      }
      if (infl && !/2027|va a estar|estimad|esperad|pronostic|proyec|supuesto/.test(t)) {
        var p26 = PSO.proy.filter(function (x) { return x.y === 2026; })[0], p27 = PSO.proy.filter(function (x) { return x.y === 2027; })[0];
        return { html: '<p>En los últimos 12 meses (a ' + esc(R.mes) + '), los precios subieron <b>' + n(R.infl12, 1) + ' %</b>.</p>' +
            (p26 ? '<p>Para todo 2026, Hacienda estima ' + n(p26.infl, 1) + ' % de diciembre a diciembre' + (p27 ? ', y ' + n(p27.infl, 1) + ' % al año desde 2027' : '') + '.</p>' : '') +
            '<p class="pa-chico">' + esc(PSO.proy_aviso) + '</p>',
          fu: [{ que: 'Inflación de 12 meses', e: 'derivado', fu: F.BX_INPC, op: 'INPC de ' + R.mes + ' (' + n(R.inpc, 3) + ') ÷ INPC de un año antes (' + n(R.inpc12, 3) + ') − 1' },
            { que: 'Lo que proyecta Hacienda', e: 'oficial', fu: F.CGPE2027_MACRO }], tit: 'La inflación hoy',
          ci: [{ v: n(R.infl12, 1) + ' %', etq: 'Inflación de 12 meses', e: 'derivado' }], ir: [PSO.ir.monedas, 'El peso frente al dólar, el euro y la inflación'],
          sug: ['¿Cuánta inflación hubo con Zedillo?', '¿Cuánto valen 1,000 pesos de 2000 hoy?', '¿Cuánto vale hoy el dólar?'] };
      }
      return null;
    }
    function leyesAmb(t) {
      var L = DT.leyes, num = (/articulo (\d+)/.exec(t) || [])[1];
      var l = num ? L.l.filter(function (x) { return new RegExp('art[ií]culo ' + num + '\\b|art[ií]culo ' + num + 'º').test(x.n); }) : [];
      if (!l.length) l = L.l;
      return { html: (l.length === 1 ? '<p><b>' + esc(l[0].n) + ':</b> ' + esc(l[0].d) + '</p>' : '<p>Las normas que aplican al medio ambiente, con su texto vigente:</p><ul class="pa-lista">' +
          l.map(function (x) { return '<li><b>' + esc(x.n) + ':</b> ' + esc(x.d) + '</li>'; }).join('') + '</ul>'),
        fu: l.slice(0, 3).map(function (x) { return { que: x.n, e: 'oficial', fu: x.fu }; }), tit: l.length === 1 ? l[0].n : 'Las leyes que aplican al medio ambiente', ir: L.ir,
        sug: ['¿Quién recoge la basura?', '¿Cuánto cuesta el daño ambiental?'] };
    }
    function quienMide(t) {
      var M = DT.mide, cl = [[/ecolog|dano|costo ambiental|pib/, 0], [/genera|residuo|manejo/, 1], [/municipio|servicio de basura|basura/, 2], [/impacto ambiental|permiso|obra|mia\b/, 3], [/presupuesto/, 4], [/transparencia|informacion|inai/, 5], [/compras|contrataciones|compranet/, 6]];
      var k = cl.filter(function (x) { return x[0].test(t); }).map(function (x) { return x[1]; })[0];
      var l = k != null ? [M.l[k]] : M.l;
      return { html: (l.length === 1 ? '<p><b>' + esc(l[0].d) + '</b>: lo mide ' + esc(l[0].q) + (l[0].e === 'cambió' ? ' (cambió con las reformas)' : '') + '. ' + esc(l[0].n) + '</p>' :
          '<p>Quién mide cada dato del medio ambiente, tras las reformas de 2024 y 2025:</p><ul class="pa-lista">' + l.map(function (x) { return '<li><b>' + esc(x.d) + ':</b> ' + esc(x.q) + (x.n ? ' <span class="pa-chico">(' + esc(x.n) + ')</span>' : '') + '</li>'; }).join('') + '</ul>') +
          (k === 0 ? '<p class="pa-chico">' + esc(M.falta[2]) + '</p>' : ''),
        fu: [], tit: 'Quién mide cada dato del medio ambiente', ir: M.ir };
    }
    function descargas(t) {
      var mun = /municipi/.test(t), l = DT.desc || [];
      return { html: '<p>' + (mun ? 'La base de los municipios (EFIPEM del INEGI, 2024) se descarga en CSV en <a href="datos-municipios.html">Base de Datos Municipal</a>; ahí mismo puedes consultar un estado sin descargar nada. ' : '') +
          'En <a href="datos-descargas.html"><b>Datos abiertos</b></a> hay ' + l.length + ' bases que se descargan en CSV y abren directo en Excel, cada una con su fuente al final del archivo:</p><ul class="pa-lista">' +
          l.map(function (x) { return '<li><b>' + esc(x.n) + '</b> <span class="pa-chico">(' + esc(x.fu) + ')</span></li>'; }).join('') + '</ul>' +
          '<p class="pa-chico">En el <a href="informes-diccionario.html">Diccionario de Datos</a> está qué significa cada columna.</p>',
        fu: [], tit: 'Las bases que puedes descargar', ir: mun ? ['datos-municipios.html', 'la Base de Datos Municipal'] : ['datos-descargas.html', 'Descarga en CSV'] };
    }
    function plazosAsf() {
      var P = DT.plazos || { l: [] };
      return { html: '<p>Los plazos que fija la ley después de que la ASF entrega sus informes:</p><ul class="pa-lista">' +
          P.l.map(function (x) { return '<li><b>' + esc(x.p) + '</b> ' + esc(x.q) + ' <span class="pa-chico">(' + esc(x.f) + ')</span></li>'; }).join('') + '</ul>',
        fu: [{ que: 'Plazos de la fiscalización', e: 'oficial', fu: P.fu }], tit: 'Los plazos de la ASF', ir: ['informes-cuenta-publica.html', 'Informes de la Cuenta Pública (ASF)'],
        sug: ['¿Cuándo sale la siguiente entrega de la ASF?', '¿Cuántos pliegos de observaciones hubo en 2024?'] };
    }
    /* ---------- El Poder Legislativo y las elecciones (23-10-2026) ---------- */
    var LEG = D.leg || null;
    var DINERO = /gasta|gastan|cuesta|cuestan|costo|presupuesto|gana|ganan|sueldo|dieta|dinero|lana|varo|millones|pesos|aprobaron|ejerci/;
    function legTema(k, extra) {
      var x = LEG.t[k];
      return { html: x.h + (extra || ''), fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug };
    }
    /* Si hoy el Congreso está en periodo ordinario o en receso: la fecha del navegador contra los arts. 65 y 66. */
    function hoySesion() {
      var d = new Date(), m = d.getMonth() + 1, dia = d.getDate(), md = m * 100 + dia;
      var p = md >= 901 && md <= 1215 ? 'en su <b>primer periodo ordinario</b>, que termina a más tardar el 15 de diciembre' :
        md >= 201 && md <= 430 ? 'en su <b>segundo periodo ordinario</b>, que termina a más tardar el 30 de abril' :
        'en <b>receso</b>: trabaja la Comisión Permanente';
      return '<p>Hoy, ' + d.toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }) + ', el Congreso está ' + p + '.</p>';
    }
    function congresoLocal(e) {
      var v = LEG.cong[e.a], l = Object.keys(LEG.cong).sort(function (a, b) { return LEG.cong[b] - LEG.cong[a]; });
      var lu = l.filter(function (a) { return LEG.cong[a] > v; }).length + 1;
      return { html: '<p>El Congreso de <b>' + esc(e.n) + '</b> tenía <b>' + v + ' personas legisladoras en activo</b>, según el último censo del INEGI. ' +
          (lu === 1 ? 'Es el más grande del país.' : 'Es el lugar <b>' + lu + ' de 32</b> por tamaño.') + '</p>' +
          (e.a === 'CDMX' ? '<p class="pa-chico">El INEGI aclara que el Congreso de la Ciudad de México debe tener 66: una persona suplente tomó protesta después del corte.</p>' : ''),
        fu: [{ que: 'Personas legisladoras en activo (tabla 8)', e: 'oficial', fu: LEG.cnple }, { que: 'Lugar entre los 32 congresos', e: 'derivado', op: 'ordenamos los 32 congresos de mayor a menor', fu: LEG.cnple }],
        ci: [{ v: String(v), etq: 'legisladores del Congreso de ' + e.n, e: 'oficial' }], tit: 'Congreso de ' + e.n, ir: LEG.pag,
        sug: ['¿Cuánto gasta el Congreso de ' + e.n + '?', '¿Cuál es el congreso más grande?', '¿Cuántos diputados hay?'] };
    }
    function congresosLista(dir, cuantos) {
      var l = EDO.filter(function (e) { return LEG.cong[e.a] != null; }).sort(function (a, b) { return dir === 'min' ? LEG.cong[a.a] - LEG.cong[b.a] : LEG.cong[b.a] - LEG.cong[a.a]; }).slice(0, Math.max(cuantos, 5));
      return { html: '<p>Los congresos locales ' + (dir === 'min' ? 'más chicos' : 'más grandes') + ', por personas legisladoras en activo:</p><ol class="pa-lista">' +
          l.map(function (e) { return '<li><b>' + esc(e.n) + '</b>: ' + LEG.cong[e.a] + '</li>'; }).join('') + '</ol><p class="pa-chico">Entre los 32 suman ' + n(LEG.congTot) + '.</p>',
        fu: [{ que: 'Personas legisladoras en activo por congreso (tabla 8)', e: 'oficial', fu: LEG.cnple }], tit: 'El tamaño de los congresos locales', ir: LEG.pag,
        sug: [dir === 'min' ? '¿Cuál es el congreso más grande?' : '¿Cuál es el congreso más chico?', '¿Cuántos diputados hay?'] };
    }
    function legResp(t, es, dir, cuantos) {
      if (!LEG) return null;
      if (/cuando se (aprueba|vota|entrega|presenta|discute)|fecha (limite|para)|a mas tardar|calendario/.test(t) && /presupuesto|paquete|ley de ingresos|\bpef\b|\blif\b/.test(t)) return legTema('paquete');
      if (/(evaluar|evaluo|conocer|investigar|revisar|reviso|checar|checo|en que me fijo|como (escojo|elijo|saber)).*(candidat|aspirante)|(candidat|aspirante)s?.*(confiable|evaluar|puede ser|declaracion)|requisitos para ser (diputad|candidat)|(puede|pueden) ser candidat|topes? de (gasto|campana)/.test(t) && !/deudor|alimentari|pension alimenti/.test(t)) return legTema('candidatos');
      if (/deudor(es|as)? alimentari|deudora? moros|obligaciones alimentarias|\brnoa\b|no deudor alimentario|pension(es)? alimenti\w* .*(candidat|cargo|servidor|eleccion)|(candidat|cargo|servidor|eleccion)\w* .*pension(es)? alimenti/.test(t) && !/^ (que|q) (es|son|significa)\b/.test(' ' + t)) return legTema('deudores');
      if (DINERO.test(t)) return null;
      var cuenta = /cuant[oa]s|numero de|integrantes|integra|tamano|grande|chico|pequeno|\bmas (diputad|legislador)|\bmenos (diputad|legislador)/;
      var local = /congresos? (local|locales|estatal|estatales|de los estados)|diputad[oa]s? locales?|legislaturas? (local|locales|estatal|estatales)|legisladores locales/.test(t);
      if (!local && !/union|federal|camara|senado/.test(t) && /congreso|legislatura/.test(t) && /mas grande|mas chico|mas pequeno|mas diputados|menos diputados/.test(t)) local = true;
      if ((local || (es.length && /congreso|diputad|legislador|legislatura|curul/.test(t))) && cuenta.test(t)) {
        if (es.length === 1) return congresoLocal(es[0]);
        if (/grande|chico|pequeno|\bmas\b|\bmenos\b|ranking|cuales/.test(t)) return congresosLista(/chico|pequeno|\bmenos\b/.test(t) ? 'min' : dir, cuantos);
        return legTema('locales');
      }
      if (/judicial|juezas?|jueces|magistrad|ministr[oa]s? de la corte/.test(t) && /eleccion|elegir|votar|vota|eligen|elige|2027|2028|cuando/.test(t)) return legTema('judicial');
      if (/reele[cg]|reelig|reelij|nepotismo/.test(t)) return legTema('reeleccion');
      if (/comision permanente/.test(t)) return legTema('permanente');
      if (/plan b|reformas? (electoral|recientes?|a la constitucion)|que cambio en la constitucion|nacionalidad unica/.test(t)) return legTema('reformas');
      if (/regidur|regidor|sindicatura|sindic[oa]s?\b|cabildo|como se integra (un|el) ayuntamiento|integracion del ayuntamiento/.test(t)) return legTema('ayuntamientos');
      if (/periodos? (ordinario|de sesiones)|cuando sesiona|sesiones del congreso|receso|esta sesionando|en sesiones|sesiona el congreso/.test(t)) return legTema('sesiones', hoySesion());
      if (/etapas? del proceso electoral|proceso electoral (paso a paso|por etapas)|como es el proceso electoral|ruta (critica|del proceso)|computos? distrital|cuando (se cuentan|cuentan) los votos|constancia de mayoria|cuando termina el proceso electoral/.test(t)) return legTema('ruta');
      if (/elecci|votacion|votar|vota\b|votamos|votan\b|jornada electoral|comicios|proceso electoral|precampa|campanas? electoral|veda electoral|urnas/.test(t) &&
          /proxim|cuando|2027|que se (elige|vota)|que vamos a votar|cuales|fecha|siguiente|viene/.test(t)) return legTema('elecciones');
      if (/plurinominal|pluris\b|representacion proporcional|mayoria relativa|primera minoria/.test(t)) return legTema('pluris');
      if (/distritos? (electoral|electorales|uninominal|uninominales|federal|federales)|cuantos distritos/.test(t) && !/local|locales/.test(t)) return legTema('diputados');
      var fed = cuenta.test(t) || /curul|escan|como se (integra|compone|forma)|integracion|composicion/.test(t);
      if (fed && /senad|camara alta/.test(t)) return legTema('senado');
      if (fed && /diputad|camara de diputados|san lazaro|camara baja|curul/.test(t)) return legTema('diputados');
      if (fed && /congreso|legislador|legislativo/.test(t)) return legTema('congreso');
      return null;
    }

    /* ---------- Nepotismo y cargos públicos (28-10-2026) ----------
       D.nep lo escribe herramientas/nepotismo.py con la misma tabla de la
       calculadora: «¿mi cuñado puede trabajar en mi oficina?» dice el grado y
       qué ley lo alcanza, y lleva a la calculadora con el parentesco elegido. */
    var NEP = D.nep || null;
    var NEP_AL = NEP ? NEP.al.map(function (a) { return [a[0], new RegExp(a[1])]; }) : [];
    function nepTema(k) {
      var x = NEP.t[k];
      return { html: x.h, fu: x.fu, ci: [], tit: x.tit, ir: x.ir, sug: x.sug };
    }
    function nepResp(t) {
      if (!NEP) return null;
      var nepo = /nepotismo|parentesco|consanguin|afinidad|familiares? en el gobierno|(contrat|nombr|meti|mete|acomod)\w* a (su|sus|mi|mis|tu|tus) (familia|parientes)/.test(t);
      var ciego = /apellido/.test(t) && /(famili|parient|nepotismo|prueba)/.test(t);
      if (ciego) return nepTema('ciegos');
      if (/(investig|audit|averigu|descubr|como (se )?(sabe|se si|saber|compruebo|pruebo))/.test(t) && (nepo || /famili|parient/.test(t)) && /(funcionari|servidor|gobierno|cargo|contrat|nombr)/.test(t)) return nepTema('investigar');
      var rel = null;
      for (var i = 0; i < NEP_AL.length && !rel; i++) if (NEP_AL[i][1].test(t)) rel = NEP_AL[i][0];
      var elect = /nepotismo electoral|heredar (el|su) cargo|(candidat|postul|compet)\w*/.test(t);
      if (elect && (nepo || rel)) return nepTema('electoral');
      var trabajo = /cuenta como famili|es (mi |su |tu )?(famili|parient)|que parentesco|que grado|trabaj|contrat|nombr|emple|plaza|puesto|chamba|\bmeter\b|\bmetio\b|acomod|oficina|dependencia|ayuntamiento|nomina|contrato|licitacion|permiso|concesion|nepotismo/.test(t);
      if (rel && trabajo) {
        var p = null;
        for (var k = 0; k < NEP.p.length; k++) if (NEP.p[k].id === rel) p = NEP.p[k];
        if (!p) return null;
        var tipo = p.t === 'cons' ? 'pariente por consanguinidad, línea ' + p.l + ', ' + NEP.o[p.g] + ' grado'
          : p.t === 'afin' ? 'pariente por afinidad, línea ' + p.l + ', ' + NEP.o[p.g] + ' grado'
          : p.t === 'vinc' ? 'un vínculo de pareja (no es parentesco, pero la ley lo nombra)' : 'sin parentesco para la ley';
        var tuyo = p.n.replace(/^Mi /, 'tu ').replace(/ mi /g, ' tu ').replace(/ (de )?mi /g, ' $1tu ').toLowerCase();
        var M = { si: '✅ Sí lo alcanza', no: '➖ No lo alcanza', quiza: '⚠️ Depende' };
        return {
          tit: tuyo.charAt(0).toUpperCase() + tuyo.slice(1) + ' y la ley de nepotismo',
          html: '<p>Para la ley, <b>' + esc(tuyo) + '</b> es ' + esc(tipo) + '. ' + esc(p.x) + '</p>' +
            '<ul class="pa-lista">' + NEP.l.map(function (l) {
              var r = p.r[l.k];
              return '<li><b>' + esc(l.n) + ':</b> ' + M[r] + '. <small>' + esc(l.d) + (r === 'quiza' && NEP.q[l.k] ? ' ' + esc(NEP.q[l.k]) : '') + '</small></li>';
            }).join('') + '</ul>' +
            '<p class="pa-chico">Que la ley alcance a un parentesco no quiere decir que haya falta: tiene que haber un nombramiento, un contrato o una candidatura, y lo decide la autoridad.</p>',
          fu: NEP.l.map(function (l) { return { que: l.a, e: 'oficial', fu: l.u }; }).concat([{ que: 'Grados de parentesco (Código Civil Federal, arts. 292 a 300)', e: 'oficial', fu: 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CCF.pdf' }]),
          ci: [], ir: [NEP.pag[0] + '?rel=' + p.id + '#calculadora', 'Calculadora de parentesco'],
          sug: ['¿Cómo investigo si un funcionario contrató a su familia?', '¿Qué es el nepotismo electoral?', '¿Por qué un apellido igual no prueba nada?']
        };
      }
      if (/nepotismo electoral/.test(t)) return nepTema('electoral');
      if (nepo) return nepTema('general');
      return null;
    }

    /* ---------- «Documentar para sancionar», el informe especial de la ASF (27-10-2026) ---------- */
    var SAN = D.san || null;
    var SAN_FAM = SAN ? Object.keys(SAN.fam).map(function (k) { return [k, new RegExp(SAN.fam[k])]; }) : [];
    function sanTema(k) {
      var x = SAN.t[k];
      return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug };
    }
    /* El mapa del dinero y la revisión de un proveedor (02-11-2026): van antes que
       las columnas, porque «no cuadra» o «contratar» también salen en las notas. */
    function mapaResp(t) {
      if (!SAN) return null;
      if (SAN.t.map_cuadre && /\b(no )?cuadra(n)?\b|incongruen|no coincide/.test(t) && /\b(estados?|entidad(es)?)\b/.test(t) && /federacion|inegi|cuenta publica|recib/.test(t)) return sanTema('map_cuadre');
      /* Los recursos naturales, PEMEX y sus refinerías (03-11-2026, recursos_naturales.py): antes que las megaobras,
         porque «refinería» y «Pemex» también salen ahí; «¿cuánto costó Dos Bocas?» sigue yendo a la obra. */
      if (SAN.t.rn_capitulo) {
        var RN_REF = [['salina_cruz', /salina cruz/], ['cadereyta', /cadereyta/], ['madero', /madero/], ['minatitlan', /minatitlan/],
          ['salamanca', /salamanca/], ['tula', /\btula\b|miguel hidalgo/], ['olmeca', /olmeca|dos bocas/]];
        if (/refiner/.test(t) && /\bmapa\b|planisferio|donde (estan|quedan|hay)|en que estados?/.test(t)) {
          var mr = sanTema('rn_refinerias');
          mr.ir = ['planisferio.html?d=ambiental&l=refj', 'las siete refinerías en el Planisferio'];
          return mr;
        }
        if (/refiner|dos bocas|olmeca/.test(t) && /crudo|procesa|barriles|refina\b|cuanto refina|deterioro|valor (en|de) (sus )?libros|perdio (mas )?valor|perdio valor|capacidad|lugar|ranking|cual(es)? (refineria|es la refineria)|cuantas refinerias/.test(t)) {
          var un = RN_REF.filter(function (x) { return x[1].test(t); });
          if (un.length === 1 && !/cada|todas|las siete|cual(es)? (refineria|es la refineria)|mas valor|que refineria/.test(t)) return sanTema('rn_ref_' + un[0][0]);
          return sanTema('rn_refinerias');
        }
        if (/(que es|que significa|que quiere decir) (el |un )?deterioro/.test(t)) return sanTema('rn_refinerias');
        if (/pemex/.test(t) && /(quien|quienes|como) (la |lo )?(audita|vigila|fiscaliza)|consejo de administracion|director general|subsidiari|empresa publica del estado|que cambio|que es pemex|ley de pemex|que se audita|organismos? subsidiari/.test(t)) return sanTema('rn_pemex');
        if (/derecho economico|recursos? naturales?|no renovables?|recursos? renovables?/.test(t) && !/presupuesto|semarnat gast/.test(t)) {
          if (/quien (los |las )?(puede|pueden)|como se explota|concesion/.test(t)) return sanTema('rn_regimen');
          if (/subray|marcad|que (se )?audit|como (se )?audit/.test(t)) return sanTema('rn_auditar');
          if (/punto(s)? ciego/.test(t)) return sanTema('rn_ciegos');
          return sanTema('rn_capitulo');
        }
        if (/(se puede|pueden|puede|dan|otorgan) (dar |otorgar |tener )?(una )?concesion(es)? (de|del|sobre|para) (el |la )?(litio|uranio|petroleo|hidrocarburos|minerales radiactivos)/.test(t)) return sanTema('rn_regimen');
        if (/(que|cual|cuales) ley(es)? (rige|rigen|regula|regulan|aplica|aplican) (a )?(la |el |los |las |al )?(mineria|minas|pesca|forestal|bosques|agua|aguas|petroleo|hidrocarburos|electricidad|energia electrica|litio|nuclear)/.test(t) ||
            /ley (de|federal de|general de) (mineria|pesca|aguas nacionales|desarrollo forestal)/.test(t) && /que (dice|es|regula)|quien (la )?aplica/.test(t)) return sanTema('rn_ramos');
        /* La pesca y la acuacultura (CONAPESCA, Anuario 2025): la de un estado, o el país. */
        if (SAN.t.rn_pesca && /\bpesca\b|pesquer|acuacultur|acuicol|\bpescan?\b|\bpesco\b|\bpescaron\b|(toneladas|produccion) de (pescado|mariscos?|camaron)|granjas? (acuicolas?|de camaron|de peces)/.test(t) &&
            !/ley (general |federal )?de pesca|\bvedas?\b|permisos? de pesca|concesion(es)? de pesca|pesca (de|en) (aguas|rio) revuelt/.test(t)) {
          if (/punto(s)? ciego|no dice|no dicen|no cuadra|ojo con/.test(t)) return sanTema('rn_pesca_ciegos');
          var PE = Object.keys(SAN.t).filter(function (k) { return /^rn_pe_/.test(k); }).map(function (k) {
            var nm = plano(SAN.t[k].tit.split(':')[0]).trim();
            return [k, nm === 'estado de mexico' ? /estado de mexico|edomex|edo mex/ : new RegExp('\\b' + nm + '\\b'), nm.length];
          }).sort(function (a, b) { return b[2] - a[2]; });
          var tp = plano(t), hp = PE.filter(function (x) { return x[1].test(tp); })[0];
          if (hp && !/cada estado|todos los estados|que estados?|cual(es)? estados?/.test(t)) return sanTema(hp[0]);
          var pm = sanTema('rn_pesca');
          if (/\bmapa\b|planisferio|donde (se )?pesca/.test(t)) pm.ir = /valor|vale|valio|dinero|pesos/.test(t) ? ['planisferio.html?d=ambiental&l=peV', 'el valor de la pesca en el Planisferio'] :
            ['planisferio.html?d=ambiental&l=peT', 'la pesca en el Planisferio'];
          return pm;
        }
        /* Los bosques y los incendios forestales (CONAFOR, 2023 y cierres de 2025 y 2024): los de un estado, o el país. */
        var sfQ = /superficie forestal|vegetacion forestal|(cuanto|cuantas hectareas de|hectareas de|superficie de) (bosques?|selvas?)|cuanto (bosque|selva)|bosques? (de|tiene|hay en) (cada|el|la|los|que)|donde (estan|hay|quedan) (los )?bosques|bosques?.{0,40}(se quemo|quemad|ardio)/.test(t);
        if (SAN.t.rn_incendios && (sfQ || /incendios? forestal|superficie (quemada|afectada por (el fuego|los incendios))|hectareas quemadas|manejo del fuego|combate (de |a )?(los )?incendios|incendios? (en|de) (los )?(bosques?|selvas?)/.test(t) ||
            /\bincendios\b/.test(t) && /cuant|cuales|que estado|hubo|tuvo|tuvieron|quien|mapa|punto(s)? ciego|no dice/.test(t)) &&
            !/refineri|pemex|ducto|gasolin|mercado|edificio|guarderia|seguro/.test(t)) {
          if (/punto(s)? ciego|no dice|no dicen|no cuadra|ojo con/.test(t)) return sanTema('rn_incendios_ciegos');
          var IE = Object.keys(SAN.t).filter(function (k) { return /^rn_if_/.test(k); }).map(function (k) {
            var nm = plano(SAN.t[k].tit.split(':')[0]).trim();
            return [k, nm === 'estado de mexico' ? /estado de mexico|edomex|edo mex/ : new RegExp('\\b' + nm + '\\b'), nm.length];
          }).sort(function (a, b) { return b[2] - a[2]; });
          var ti = plano(t), hi = IE.filter(function (x) { return x[1].test(ti); })[0];
          if (hi && !/cada estado|todos los estados|que estados?|cual(es)? estados?/.test(t)) return sanTema(hi[0]);
          if (sfQ && SAN.t.rn_bosques && !/incendi|fuego|quem/.test(t)) {
            var bq = sanTema('rn_bosques');
            if (/\bmapa\b|planisferio|donde (estan|quedan|hay)/.test(t)) bq.ir = ['planisferio.html?d=ambiental&l=sfT', 'los bosques en el Planisferio'];
            return bq;
          }
          var im = sanTema('rn_incendios');
          if (/\bmapa\b|planisferio|donde (estan|quedan|hay)/.test(t)) im.ir = ['planisferio.html?d=ambiental&l=incH', 'los incendios forestales en el Planisferio'];
          return im;
        }
        /* El agua del subsuelo (CONAGUA, DOF 09-11-2023, corte al 30-12-2022; el Segundo Informe, 2026): la de un estado, o el país. */
        if (SAN.t.rn_agua && /acuifer|aguas? subterrane|aguas? del subsuelo|subsuelo.*\bagua|sobreexplot|disponibilidad (media anual )?del? agua|deficit (de agua|hidric)|(concesiones|titulos) de (concesion de )?agua/.test(t) &&
            !/ley de aguas|ley general de aguas|forest|bosque|pesquer|pesca\b/.test(t)) {
          if (/punto(s)? ciego|no dice|no cuadra|ojo con/.test(t)) return sanTema('rn_agua_ciegos');
          var AE = Object.keys(SAN.t).filter(function (k) { return /^rn_acu_/.test(k); }).map(function (k) {
            var nm = plano(SAN.t[k].tit.split(':')[0]).trim();
            return [k, nm === 'estado de mexico' ? /estado de mexico|edomex|edo mex/ : new RegExp('\\b' + nm + '\\b'), nm.length];
          }).sort(function (a, b) { return b[2] - a[2]; });
          var ta = plano(t), ha = AE.filter(function (x) { return x[1].test(ta); })[0];
          if (ha && !/cada estado|todos los estados|que estados?|cual(es)? estados?/.test(t)) return sanTema(ha[0]);
          var am = sanTema('rn_agua');
          if (/\bmapa\b|planisferio|donde (estan|quedan|hay)/.test(t)) am.ir = ['planisferio.html?d=ambiental&l=acuP', 'los acuíferos en el Planisferio'];
          return am;
        }
        /* Las concesiones mineras (DGM, marzo de 2024; el Segundo Informe, junio de 2026): la de un estado, o el país. */
        if (SAN.t.rn_mineria && /concesion(es)? miner|concesionad[ao]s? (a|para) (la )?miner|titulos? (de concesion )?miner|\bminas?\b|mineras?\b|mineria/.test(t) && !/ley minera|ley de mineria|fondo minero|litio|uranio|radiactiv/.test(t)) {
          if (/punto(s)? ciego|no dice|no cuadra|ojo con/.test(t)) return sanTema('rn_mineria_ciegos');
          var ME = Object.keys(SAN.t).filter(function (k) { return /^rn_min_/.test(k); }).map(function (k) {
            var nm = plano(SAN.t[k].tit.split(':')[0]).trim();
            return [k, nm === 'estado de mexico' ? /estado de mexico|edomex|edo mex/ : new RegExp('\\b' + nm + '\\b'), nm.length];
          }).sort(function (a, b) { return b[2] - a[2]; });
          var tp = plano(t), hit = ME.filter(function (x) { return x[1].test(tp); })[0];
          if (hit && !/cada estado|todos los estados|que estados?|cual(es)? estados?/.test(t)) {
            return sanTema(hit[0]);
          }
          var mm = sanTema('rn_mineria');
          if (/\bmapa\b|planisferio|donde (estan|quedan|hay)/.test(t)) mm.ir = ['planisferio.html?d=ambiental&l=minT', 'las concesiones mineras en el Planisferio'];
          return mm;
        }
      }
      if (SAN.t.serv_sosten && /\bcomo (se )?(sostiene|financia|mantiene|gana dinero|ganan dinero)\b|\bde que vive|\bquien (los|la|le) (paga|financia|sostiene)|\bmodelo de negocio de auditavision/.test(t)) return sanTema('serv_sosten');
      if (SAN.t.srv_nomina && /\b(revis\w*|audit\w*|checa\w*|verific\w*) (de )?(la |mi |nuestra |las |mis )?nominas?\b|\b(revisen|auditen|chequen) (la |mi |nuestra )?nomina|\bauditoria de (la )?nomina|\brevision de (la )?nomina/.test(t) && !/\brecibos?\b|\bxml\b|\bcfdi\b/.test(t)) return sanTema('srv_nomina');
      if (SAN.t.srv_diligencia && /debida diligencia|antes de contratar|\b(como|quiero|puedo) (reviso|revisar|checo|checar|investigo|investigar|verifico|verificar) (a )?(un|una|mi|mis) (proveedor|proveedores|empresa)\b/.test(t)) return sanTema('srv_diligencia');
      /* El Vigía de proveedores (22-11-2026, vigia_venta.py): su nombre o pedir que avisen de un proveedor, aunque no diga «servicio». */
      if (SAN.t.srv_seguimiento && /\bvigia de proveedores\b|\baviso del vigia\b|\bavis(en|an|ar|eme|enme) (cuando|si) (cambi\w+ )?(la situacion de )?(mi|mis|un|alguno de mis) proveedor/.test(t)) return sanTema('srv_seguimiento');
      /* Los servicios (18-11-2026, servicios_fichas.py): uno por su nombre, una familia o un perfil, o el catálogo.
         Solo si la pregunta habla de servicios o de contratarlos; gana el más específico (pri) y, si empatan, la frase más larga. */
      if (/servicio|cotiz|contrat|encarg|cuanto (cuesta|cobran)|como (se )?cobra|que incluye|que (me )?entregan|en que consiste|ofrecen|me sirve|me conviene|talleres?|capacitacion|revisen|licencia|radiografia|kit de entrega/.test(t)) {
        var SRV = Object.keys(SAN.t).filter(function (k) { return /^srv_/.test(k) && SAN.t[k].pal; }).map(function (k) {
          var x = SAN.t[k], m = new RegExp('\\b(' + x.pal + ')').exec(t);
          return m && (!x.req || new RegExp('\\b(' + x.req + ')').test(t)) ? [k, x.pri || 0, m[0].length] : null;
        }).filter(Boolean).sort(function (a, b) { return b[1] - a[1] || b[2] - a[2]; });
        if (SRV.length) return sanTema(SRV[0][0]);
      }
      return null;
    }
    function sanResp(t) {
      if (!SAN) return null;
      if (/documentar para sancionar|informe especial de la asf|guia de la asf/.test(t)) return sanTema('informe');
      /* «Cómo se audita»: la metodología, cotejada con el Marco de Control Interno de la ASF, la LFPIORPI y el CNPP (02-11-2026). */
      if (SAN.t.met_control) {
        if (/triangulo del fraude|factores? (de riesgo )?(del?|de) fraude|por que (alguien|la gente|un funcionario) (comete|roba|hace) (un )?fraude|racionalizacion/.test(t)) return sanTema('met_fraude');
        if (/riesgo (inherente|residual)|auditoria (basada )?(en|por) riesgos|tolerancia (al riesgo|cero)|segregacion de funciones|mapa de riesgos/.test(t)) return sanTema('met_riesgos');
        if (/control(es)? interno|\bcoso\b|marco integrado|\bmici\b|seguridad razonable|primera linea de defensa/.test(t)) return sanTema('met_control');
        if (/cadena de custodia|prueba pericial|peritaje|perito|dictamen pericial|auditoria forense.*(prueba|juicio|evidencia)|evidencia.*(juicio|tribunal)/.test(t)) return sanTema('met_forense');
        if (/lavado de dinero|lavar dinero|blanqueo|actividad(es)? vulnerables?|lfpiorpi|antilavado|beneficiario controlador|procedencia ilicita|conozca a su cliente|\bpld\b/.test(t)) return sanTema('met_lavado');
        if (/como (se )?audita|como (audita|trabaja|investiga) (auditavision|la plataforma)|metodologia (de (la )?)?auditori|metodo (de|del) auditor/.test(t)) return sanTema('met_ruta');
      }
      /* El informe semestral de la ASF (art. 38 LFRCF): lo que pasó con lo que observó. */
      var asf = /\basf\b|auditoria superior|auditoria|fiscaliz/;
      if (SAN.t.sem_informe) {
        if (/(que no dice|puntos? ciegos?|lo que (le )?falta)/.test(t) && /semestral/.test(t)) return sanTema('sem_ciegos');
        if (/informe semestral|situacion que guardan|estado que guarda la solventacion/.test(t)) return sanTema('sem_informe');
        if (/resarcitori|fincamiento/.test(t)) return sanTema('sem_resarcitorias');
        if (/(recuper|devuelt|devolvi|reintegr|regresad)/.test(t) && asf.test(t) && /cuant|dinero|monto|lana|millones/.test(t)) return sanTema('sem_recuperaciones');
        if (/denuncias?( penal\w*| de hechos)?|sentencias?|carcel|ministerio publico|fiscalia/.test(t) && asf.test(t) && /cuant|como van|como va|que paso|estado|cuales/.test(t)) return sanTema('sem_denuncias');
        if ((/cuant[oa]s?/.test(t) && /sancionad|sanciones|inhabilitad|castigad|al tribunal|tfja|destituid/.test(t) && (asf.test(t) || /funcionari|servidor/.test(t))) ||
            /procedimientos? de responsabilidad|remitid\w* al (tfja|tribunal)|casos? (en|al) (el )?tribunal/.test(t)) return sanTema('sem_procedimientos');
        if (/(cuant|como van|que paso|estado)/.test(t) && /pliegos?|acciones|observaciones|\bpras\b|promociones/.test(t) && (asf.test(t) || /pliego|pras/.test(t))) return sanTema('sem_acciones');
      }
      /* Un tipo de irregularidad, solo si se pregunta por la sanción o la prueba. */
      if (/sancion|sancionar|castig|responsab|expediente|que documentos|como (lo |la )?(pruebo|pruebas|demuestro|probar)|falta administrativa|denunci|es ilegal|es delito|que pasa si|matriz/.test(t)) {
        for (var i = 0; i < SAN_FAM.length; i++) if (SAN_FAM[i][1].test(t)) return sanTema('fam_' + SAN_FAM[i][0]);
      }
      if (/(elementos?|que (tiene|debe|deben|necesita|necesitan) (que )?probar|que se necesita para).*(sancion|sancionar|expediente|responsab|asf)|elemento (personal|conductual|circunstancial|finalidad)/.test(t)) return sanTema('elementos');
      if (/(por que|porque).*(nadie|no|pocos|casi nunca).*(sancion|castig|carcel|pisa)|impunidad/.test(t) && /asf|auditor|funcionari|servidor|corrupc|desvio|observa/.test(t)) return sanTema('diagnostico');
      if (/(que|cuales) sanciones|(lo|los|la|las|le|les) (pueden )?(sancionar|castigar|inhabilitar)|inhabilitacion|destitucion|sancion economica/.test(t)) return sanTema('sanciones');
      if ((/(que|cuanto) (pasa|sigue|tarda)|despues de/.test(t) && /asf|auditoria|observa|pliego|no solvent/.test(t)) ||
          /de la (irregularidad|auditoria|observacion) a la sancion|como se sanciona|quien sanciona|autoridad (investigadora|substanciadora|sustanciadora|resolutora)/.test(t) ||
          (/prescrib|caducidad/.test(t) && /sancion|falta|responsab/.test(t))) return sanTema('cadena');
      if (/que es (el |un |la )?(desvio de recursos|abuso de funciones|desacato|uso indebido de recursos)|(cuales|que) son las faltas (administrativas )?graves|tipos de faltas/.test(t)) return sanTema('conductas');
      if (/tipos? de irregularidad|matrices de la asf|(que|cuales) irregularidades (detecta|encuentra|revisa)/.test(t)) return sanTema('matrices');
      return null;
    }

    /* ---------- El Poder Judicial de la Federación (23-10-2026) ---------- */
    var JUD = D.jud || null;
    function judTema(k, antes) {
      var x = JUD.t[k];
      return { html: (antes || '') + x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug };
    }
    /* Lo civil, familiar y mercantil que le quedó pendiente (cuadro 16 de los tabulados del censo; null: no lo sabe). */
    function cfmNoSabe(e) {
      var c = (JUD.cfm || {})[e.a];
      return !c || c[0] === null || c[1] === null || (c[2] === null && e.a !== 'CDMX');
    }
    function cfmTxt(e) {
      var c = (JUD.cfm || {})[e.a];
      if (!c) return '';
      var nom = ['familiares', 'civiles', 'mercantiles'], partes = c.map(function (v, i) {
        if (v === null && i === 2 && e.a === 'CDMX') return 'los mercantiles van dentro de los civiles';
        return v === null ? nom[i] + ': no lo sabe' : '<b>' + n(v) + '</b> ' + nom[i];
      });
      return 'En lo civil, familiar y mercantil tenía pendientes de concluir: ' + partes.join(', ') + '.' +
        (cfmNoSabe(e) ? ' «No lo sabe» es lo que su Poder Judicial le respondió al INEGI.' : '');
    }
    /* Un poder judicial estatal: lo que entró, lo que concluyó, con cuánto dinero y lo que se le acumula (CNIJF-E 2025). */
    function judEstado(e) {
      var r = (JUD.est || []).filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var x = JUD.t.gestion_estados, tot = [0, 0];
      JUD.est.forEach(function (y) { tot[0] += y[2]; tot[1] += y[3]; });
      var p100 = 100 * r[3] / r[2], costo = r[1] * 1e6 / r[3];
      var orden = JUD.est.slice().sort(function (a, b) { return a[3] / a[2] - b[3] / b[2]; }), lugar = orden.indexOf(r) + 1;
      var h = '<p>En 2024 entraron <b>' + n(r[2]) + ' asuntos</b> a los juzgados de primera instancia del Poder Judicial de <b>' + esc(e.n) + '</b> y concluyó <b>' + n(r[3]) + '</b>: ' +
        '<b>' + n(p100, 1) + ' de cada 100</b> (en todo el país, ' + n(100 * tot[1] / tot[0], 1) + '). ' +
        (lugar <= 16 ? 'Es el lugar <b>' + lugar + ' de 32</b> entre los que menos concluyen para lo que les llega.' : 'Está entre los que más concluyen: lugar ' + (33 - lugar) + ' de 32.') + '</p>' +
        '<p>Ejerció <b>$' + n(r[1], 1) + ' millones</b>: <b>$' + n(costo) + ' por asunto concluido</b>. Tiene ' + n(r[5]) + ' personas juzgadoras, ' + n(r[3] / r[5]) + ' asuntos concluidos por cada una.</p>' +
        '<p>Al cierre del año le quedaban <b>' + n(r[4]) + ' causas penales pendientes</b> de concluir en el sistema acusatorio (el INEGI cuenta a cada persona procesada). ' +
        cfmTxt(e) + '</p>' +
        '<p class="pa-chico">El dinero por asunto no es lo que cuesta un juicio: el presupuesto paga todo el poder judicial. Y son cifras que el propio poder judicial le reporta al INEGI.</p>';
      var fc = { tx: x.fu[0].fu.tx.replace(/, p\. \d+$/, ''), url: x.fu[0].fu.url };
      var fu = [{ que: 'Asuntos ingresados y concluidos de ' + e.n + ' (tabla 23, p. 39)', e: 'oficial', fu: fc },
        { que: 'Presupuesto ejercido en 2024 (gráfica 7, p. 14)', e: 'oficial', fu: fc },
        { que: 'Causas penales pendientes y personas juzgadoras (tabla 25, p. 45, y tabla 6, p. 12)', e: 'oficial', fu: fc },
        { que: 'Concluidos por cada 100 que entraron', e: 'derivado', op: n(r[3]) + ' ÷ ' + n(r[2]) + ' × 100', fu: fc },
        { que: 'Dinero por asunto concluido', e: 'derivado', op: '$' + n(r[1], 1) + ' millones ÷ ' + n(r[3]), fu: fc },
        { que: 'Asuntos concluidos por persona juzgadora', e: 'derivado', op: n(r[3]) + ' ÷ ' + n(r[5]), fu: fc }];
      var fr = JUD.t.rezago.fu.filter(function (f) { return /cuadro 16\)$/.test(f.que); })[0];
      if (fr) fu.push({ que: 'Expedientes familiares, civiles y mercantiles pendientes de ' + e.n + ' (cuadro 16 de los tabulados)', e: 'oficial', fu: fr.fu });
      if (cfmNoSabe(e)) fu.push(JUD.t.rezago.fu[JUD.t.rezago.fu.length - 1]);
      return { html: h, fu: fu, tit: 'Lo que cuesta y lo que resuelve el Poder Judicial de ' + e.n,
        ir: ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-judicial.html', 'su Poder Judicial en el Planisferio'],
        ci: [{ v: n(p100, 1), etq: 'asuntos concluidos por cada 100 que entraron', e: 'derivado' }, { v: '$' + n(costo), etq: 'por asunto concluido', e: 'derivado' },
          { v: n(r[4]), etq: 'causas penales pendientes al cierre de 2024', e: 'oficial' }],
        sug: ['¿Cuánto rezago tienen los poderes judiciales de los estados?', '¿Cuánto rezago penal hay?', '¿Cuánto tarda la Suprema Corte en resolver?'] };
    }
    /* Los 32 poderes judiciales de los estados (03-11-2026, dimensión judicial del Planisferio): uno lleva a su ficha; sin estado, al ranking. */
    var JLOC = /poder(es)? judicial(es)?|tribunal(es)? superior(es)?|juzgados?\b|jueces|juezas?\b|magistrad|juzgador/;
    function judLocal(t, es, dir, cuantos) {
      if (!JUD || !JLOC.test(t) || GANA.test(t) || es.length > 1) return null;
      if (/federa|\bpjf\b|suprema corte|\bscjn\b|la corte\b|circuito|de distrito|colegiad|eleccion|elegir|elige|eligen|elegid|electo|votar|vota\b|candidat|reforma|electoral|disciplina|fideicomis|retiro|pension|tarda|dura\b|duracion|audiencia/.test(t)) return null;
      if (es.length === 1) return judEstado(es[0]);
      if (/familiar|civil|mercantil/.test(t) && /rezago|pendiente|acumul|atorad|sin resolver/.test(t)) return judTema('rezago');
      if (!/estatal|estatales|de los estados|locales?\b|cada estado|que estado|cual estado|en que estado/.test(t)) return null;
      var k = /rezago|pendiente|acumul|atorad/.test(t) ? 'pjr' : /(por|cada) (asunto|caso|juicio|expediente)/.test(t) ? 'pja' : /jueces|juezas|juzgador|magistrad/.test(t) ? 'pjj' :
        /concluy|resuelve|resuelven|resolvi|productiv/.test(t) ? 'pjc' : /gasta|gastan|gasto|cuesta|cuestan|costo|ejerci|presupuesto|dinero/.test(t) ? 'pjg' : null;
      if (!k || !(RANK.test(t) || /que estado|cual|quien/.test(t))) return null;
      if (/barat|economic/.test(t)) dir = 'min';
      var r = ranking(k, dir, cuantos, false);
      r.html += '<p class="pa-ojo">Ojo: ' + (k === 'pjc' ? 'concluir no es lo mismo que no deber: en lo civil, familiar y mercantil el INEGI cuenta como ingresada toda demanda, también la que se desecha; lo que quedó pendiente de esas materias se cuenta aparte. ' :
        k === 'pja' ? 'el dinero por asunto no es lo que cuesta un juicio: el presupuesto paga todo el poder judicial, y un asunto concluido puede ser una sentencia o un desechamiento. ' :
        k === 'pjr' ? 'en los estados, el INEGI cuenta a cada persona procesada, no cada expediente: una causa con tres personas cuenta tres. ' : '') +
        'Son cifras que cada poder judicial le reporta de sí mismo al INEGI.</p>';
      r.ir = ['planisferio.html?d=judicial', 'los 32 poderes judiciales en el Planisferio'];
      r.sug = ['¿Cuánto rezago tiene el Poder Judicial de Jalisco?', '¿Qué poder judicial estatal tiene más rezago penal?', '¿Cuánto rezago penal hay?'];
      r.met = k;
      return r;
    }
    /* El circuito judicial que se nombra en la pregunta: «tercer circuito», «circuito 3», «decimoquinto circuito». */
    function judCircuito(t) {
      if (!/circuito/.test(t)) return 0;
      var m = t.match(/circuito (?:numero |no\.? |num\.? )?(\d{1,2})\b/) || t.match(/\b(\d{1,2})\s?(?:o|er|ero|ro|do|to|vo|mo|no|°|º)?\.? circuito/);
      if (m) { var k = +m[1]; return k >= 1 && k <= 32 ? k : 0; }
      var u = t.replace(/decimoctavo/g, 'decimo octavo').replace(/undecimo/g, 'decimo primer').replace(/duodecimo/g, 'decimo segundo')
        .replace(/(decimo|vigesimo|trigesimo)(?=[a-z])/g, '$1 ').replace(/primero/g, 'primer').replace(/tercero/g, 'tercer');
      var d = u.match(/\b(?:(decimo|vigesimo|trigesimo) ?)?(primer|segundo|tercer|cuarto|quinto|sexto|septimo|octavo|noveno)? circuito/);
      if (!d || (!d[1] && !d[2])) return 0;
      var dec = { decimo: 10, vigesimo: 20, trigesimo: 30 }[d[1]] || 0;
      var uni = ['primer', 'segundo', 'tercer', 'cuarto', 'quinto', 'sexto', 'septimo', 'octavo', 'noveno'].indexOf(d[2]) + 1;
      var r = dec + uni;
      return r >= 1 && r <= 32 ? r : 0;
    }
    function judResp(t, es) {
      if (!JUD) return null;
      var pj = /judicial|judicatura|\bpjf\b|suprema corte|\bscjn\b|la corte\b|\bjuez|\bjueces|juezas?\b|magistrad|ministr[oa]s?\b/;
      /* La auditoría de gestión (27-10-2026): lo que resuelve con su dinero, el rezago y cuánto tarda. */
      var juzga = /judicial|judicatura|\bpjf\b|suprema corte|\bscjn\b|la corte\b|\bjuez|\bjueces|juezas?\b|juzgado|tribunal|magistrad|justicia/;
      /* Antes y después de la reforma judicial (01-11-2026): la estadística de la DGEJ. */
      if (JUD.t.reforma_antes_despues) {
        var refo = /reforma judicial|desde la reforma|despues de la reforma|antes y despues|(jueces|juezas|juzgadores|personas juzgadoras|magistrad\w*) (electos|electas|nuevos|nuevas)|nuevos jueces|eleccion judicial/;
        if (/(cuant[oa]s|porcentaje|proporcion|cuantas son) (juezas|mujeres|magistradas)|juezas (hay|son)|mujeres (juezas|titulares|juzgadoras|en los juzgados)|paridad.*(juez|judicial)|secretari\w* (en funciones|haciendo|que suplen|suplen)|(juzgados|tribunales|organos) sin (juez|titular)|quien juzga/.test(t) && juzga.test(t)) return judTema('reforma_titulares');
        if (/(como|cuanto) (ha )?(crecido|crece|aumentado|aumenta)|cada ano|por ano|historic|desde 2022|ultimos (anos|cuatro anos)|serie/.test(t) && /rezago|pendientes|acumul|asuntos/.test(t) && /federal|distrito|colegiad|juzgados/.test(t)) return judTema('reforma_serie');
        if (refo.test(t) && /resuelve|resuelven|resolvieron|productiv|desempeno|eficien|rezago|trabaj|asuntos|sentencias|funcion|mejor|peor|igual|cambi/.test(t)) return judTema('reforma_antes_despues');
      }
      /* Litigiosidad y productividad por circuito (01-11-2026): los indicadores de la DGEJ, 2021 a 2025. */
      if (JUD.t.jd_litig) {
        var cn = judCircuito(t);
        var orgc = /colegiados? de apelacion|unitari|apelacion/.test(t) ? 'apel' : (/colegiad|amparo directo|amparo en revision/.test(t) ? 'tcc' : (/distrito|amparo indirecto/.test(t) ? 'jd' : ''));
        var indc = /circuito|partidos? judicial|litigiosidad|congestion|indicadores? (estadisticos )?judicial|productividad/;
        var porOrg = /juzgado por juzgado|tribunal por tribunal|organo por organo|(cada|por|mi|que|cual|el) (juzgado|tribunal|organo)\b|juzgados? (primero|segundo|tercero|cuarto|quinto|sexto|septimo|octavo|noveno|decimo|vigesimo)|(primer|segundo|tercer|cuarto|quinto|sexto|septimo|octavo|noveno|decimo)o? tribunal|tribunal colegiado (primero|segundo|tercero|cuarto|quinto|sexto|septimo|octavo|noveno|decimo)/.test(t);
        if (!cn && es && es.length === 1 && JUD.circ && (porOrg || /circuito|litigiosidad|congestion|productividad|juzgados? de distrito|tribunal(es)? colegiad|juzgados? federal|tribunal(es)? federal/.test(t))) {
          var ic = JUD.circ.indexOf(es[0].a);
          if (ic >= 0) cn = ic + 1;
        }
        if (cn && porOrg && JUD.t['org_' + cn]) return judTema('org_' + cn);
        if (cn && JUD.t['circ_' + cn] && !orgc) return judTema('circ_' + cn);
        if (indc.test(t) || (orgc && /por circuito|cada circuito|circuitos/.test(t))) {
          var cual = /productiv|tarda|tardan|duracion|dias|por secretario|cuantas sentencias|rapid|lent/.test(t) ? 'prod' : 'litig';
          if (orgc) return judTema(orgc + '_' + cual);
          if (cn && JUD.t['circ_' + cn]) return judTema('circ_' + cn);
          if (/litigiosidad|congestion|productividad|indicadores?|por circuito|partidos? judicial/.test(t)) return judTema('jd_' + cual);
        }
      }
      if (/rezago|pendientes? de (concluir|resolver)|(asuntos|casos|juicios|expedientes|causas) (sin resolver|pendientes|acumulad|atorad)|(cuant[oa]s) (asuntos|casos|juicios|expedientes) (resuelve|resolvio|resolvieron|concluy|saca|sacan|atiende)|(cuanto|que tanto) (resuelve|resuelven|trabaja|trabajan)|(costo|cuesta|cuestan|dinero) (por|de) (cada )?(asunto|caso|juicio|expediente)|auditoria de gestion|desempeno|productividad|carga de trabajo|eficien/.test(t) && (juzga.test(t) || /rezago penal|causas penales/.test(t))) {
        if (es && es.length === 1) return judEstado(es[0]);
        if (/penal|carcel|preso|procesad/.test(t) || (/rezago|pendiente/.test(t) && !/estado|estatal|local|federal|corte|scjn/.test(t))) return judTema('rezago');
        if (/estados|estatal|locales|cada estado|los estados/.test(t)) return judTema('gestion_estados');
        return judTema('gestion');
      }
      if (/(cuanto|que tanto) (tarda|tardan|dura|duran|se tarda|se tardan)|duracion|cuanto tiempo|audiencia/.test(t) && juzga.test(t) && !/impuesto|fiscal|tributari/.test(t)) return judTema('tiempos');
      if (/fideicomis/.test(t) && pj.test(t)) return judTema('fideicomisos');
      if (/haber(es)? de retiro|pension(es)? (vitalicia|de (los )?ministr)|liquidacion(es)? de (los )?(jueces|ministr|magistrad)/.test(t)) return judTema('retiro');
      if (/eleccion|elegir|elegimos|votar|vota\b|votamos|votaron|eligen|elige|eligieron|votacion|comicios|urnas/.test(t) &&
          /judicial|juez|jueces|juezas|magistrad|ministr|la corte|suprema corte/.test(t)) {
        if (/2028|proxim|siguiente|segunda|2027|cuando (sera|es|toca|va a ser|vuelve)|falta/.test(t)) return judTema('eleccion2028');
        return judTema('eleccion2025');
      }
      if (/(cuanto|cuantos).*(lleva|ha|han|llevan) (gastado|ejercido)|avance del gasto/.test(t) && /corte|scjn/.test(t)) return judTema('scjn_gasto');
      if (/en que se (va|gasta|usa)|como se reparte|a donde va/.test(t) && /poder judicial|judicatura|ramo 03/.test(t)) return judTema('presupuesto');
      if (/(gana|ganan|sueldo|sueldos).*(mas que|arriba de|tope).*(president|127)|tope (del|de los) (sueldos|127)|articulo 127|sueldos del poder judicial|tabulador del poder judicial/.test(t)) return judTema('sueldos');
      if (DINERO.test(t)) return null;
      if (/quien(es)? (preside|encabeza|dirige)|president[ea] de la (suprema )?corte|quien es (el|la) president[ea]/.test(t) && /corte|scjn|ministr/.test(t)) return judTema('corte', JUD.t.corte.lider);
      if (/quienes son (los|las) ministr|quienes (integran|forman|estan en) la (suprema )?corte|nombres? de (los|las) ministr|ministr[oa]s (actuales|electos|electas)|quien(es)? (gano|ganaron) .*corte/.test(t)) return judTema('ministros');
      if (/requisitos?|que se necesita|como (llego|llegar|puedo ser)|para ser/.test(t) && /ministr|juez|jueza|magistrad/.test(t)) return judTema('requisitos');
      if (/cuant[oa]s (ministr|integrantes)|ministr[oa]s (tiene|hay)|como (esta|se) (integra|compone|forma) la (suprema )?corte|como funciona la (suprema )?corte|salas de la corte|cuanto dura(n)? (un|una|el|la|los|las) ministr|integracion de la (suprema )?corte/.test(t)) return judTema('corte');
      if (/cuant[oa]s circuitos|circuitos judiciales|que es un circuito judicial|mapa judicial/.test(t)) return judTema('circuitos');
      if (/tribunal de disciplina|denunci\w* a (un|una|los) (juez|jueza|jueces|magistrad|ministr)|queja contra (un|una) (juez|jueza|magistrad)|quien (castiga|sanciona) a (los )?(jueces|juezas|magistrad|ministr)/.test(t)) return judTema('disciplina');
      if (/organo de administracion judicial|\boaj\b/.test(t)) return judTema('oaj');
      if (/tribunal electoral|\btepjf\b|sala superior/.test(t)) return judTema('tepjf');
      if (/consejo de la judicatura|\bcjf\b|reforma judicial|(quien|como) .*(forma|integra|compone|estructura).*poder judicial|estructura del poder judicial|organos? del poder judicial|organigrama del poder judicial|que es el poder judicial/.test(t)) return judTema('estructura');
      if (/recursos? (de|del|en el) (juicio de )?amparo|recurso de (revision|queja|reclamacion|inconformidad)|que recursos? (hay|procede|existe)|que procede contra|\b(queja|reclamacion|inconformidad) en (el )?amparo|como (impugno|recurro|apelo) (una|la|un|el) (sentencia|resolucion|suspension)/.test(t)) return judTema('recursos');
      if (/(cuando|como) (llega|sube|llego|se llega|puedo llegar|puede llegar) .*corte|facultad de atraccion|atrae (un|el|los) caso|amparo directo en revision|contradiccion de (criterios|tesis)|que casos (ve|revisa|resuelve|atiende) la (suprema )?corte/.test(t)) return judTema('llegar_corte');
      if (/medios de control|defender la constitucion|defiende la constitucion|instrumentos (para|de) (defensa|control)|control (constitucional|de (la )?constitucionalidad)/.test(t)) return judTema('medios');
      if (/(que es|en que consiste|como funciona|como (pido|presento|promuevo)) (el |un )?(juicio de )?amparo|amparo (directo|indirecto)|juicio de amparo|ampararme|me puedo amparar/.test(t)) return judTema('amparo');
      if (/acci(on|ones) de inconstitucionalidad|controversias? constitucional/.test(t)) return judTema('controversias');
      if (/jurisprudencia|declaratoria general|obliga a (todos )?los (jueces|tribunales)/.test(t)) return judTema('jurisprudencia');
      if (/(cuanto|cuando) (tarda|dura|debe tardar)|plazo (para|de)/.test(t) && /juicio|sentencia|amparo|jueces|juez/.test(t)) return judTema('plazos');
      return null;
    }

    /* ---------- Salud pública: lo que cuesta y lo que resuelve (27-10-2026) ---------- */
    var SAL = D.sal || null;
    function salTema(k) { var x = SAL.t[k]; return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug }; }
    function salEstado(e, primero) {
      var r = SAL.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var x = SAL.t.estados, im = r[10], is = r[11];
      var tot = SAL.est.reduce(function (s, y) { return [s[0] + y[1], s[1] + y[2], s[2] + y[7], s[3] + y[11][2]]; }, [0, 0, 0, 0]);
      var ia = r[13], tia = SAL.est.reduce(function (s, y) { return [s[0] + y[13][0], s[1] + y[13][1]]; }, [0, 0]);
      var hI = '<p><b>El IMSS en ' + esc(e.n) + '</b> tenía <b>' + n(r[1]) + ' personas adscritas</b> a una clínica familiar al cierre de 2025' + (r[12].length ? ' (suma de sus dos OOAD: ' + esc(r[12].join(' y ')) + ')' : '') + '. ' +
        'Les dio <b>' + n(r[2]) + ' consultas</b>, ' + n(r[8], 2) + ' por persona (en el país, ' + n(tot[1] / tot[0], 2) + '), e hizo <b>' + n(r[6]) + ' intervenciones quirúrgicas</b>. ' +
        'Tiene ' + n(r[7]) + ' camas de hospitalización: <b>' + n(r[9], 2) + ' por cada mil personas adscritas</b> (en el país, ' + n(1000 * tot[2] / tot[0], 2) + ').</p>';
      var hS = '<p><b>El ISSSTE en ' + esc(e.n) + '</b> reporta <b>' + n(is[2]) + ' médicas y médicos</b> (' + n(100 * is[2] / tot[3], 1) + ' % de los del ISSSTE en el país), ' +
        n(is[1]) + ' camas de hospitalización, ' + n(is[3]) + ' personas de enfermería en contacto con el paciente y ' + n(is[0]) + ' unidades. En el mismo registro, el IMSS reporta ' + n(im[2]) + ' médicos en el estado. ' +
        'Su Anuario Estadístico 2025 registra ahí <b>' + n(ia[0]) + ' derechohabientes</b>, a quienes dio <b>' + n(ia[1]) + ' consultas</b> (' + n(ia[5], 2) + ' por derechohabiente; en el país, ' + n(tia[1] / tia[0], 2) + '), ' +
        n(ia[2]) + ' egresos hospitalarios, ' + n(ia[3]) + ' atenciones de urgencias y <b>' + n(ia[4]) + ' procedimientos quirúrgicos</b>.</p>';
      var h = (primero === 'is' ? hS + hI : hI + hS) + '<p class="pa-chico">Del IMSS, su Memoria Estadística 2025; del ISSSTE, su Anuario Estadístico 2025 y el registro de recursos de la Secretaría de Salud (DGIS). No se mezclan: desde 2025 el IMSS de la DGIS incluye las unidades rurales del antiguo IMSS-Bienestar. ' +
        'Y cuentan cuánto se hizo y con qué, no cuánto se esperó.</p>';
      var fu = [x.fu[0], x.fu[1], { que: 'Consultas por persona adscrita y camas por cada mil', e: 'derivado', op: n(r[2]) + ' ÷ ' + n(r[1]) + '; ' + n(r[7]) + ' ÷ ' + n(r[1]) + ' × 1,000', fu: x.fu[0].fu }, x.fu[x.fu.length - 1]];
      fu.push({ que: 'Consultas por derechohabiente del ISSSTE', e: 'derivado', op: n(ia[1]) + ' ÷ ' + n(ia[0]), fu: x.fu[x.fu.length - 1].fu });
      var ci = [{ v: n(r[1]), etq: 'personas adscritas al IMSS', e: 'oficial' }, { v: n(r[9], 2), etq: 'camas del IMSS por cada mil adscritos', e: 'derivado' }, { v: n(ia[0]), etq: 'derechohabientes del ISSSTE', e: 'oficial' }, { v: n(is[2]), etq: 'médicos del ISSSTE', e: 'oficial' }];
      if (primero === 'is') ci.reverse();
      return { html: h, fu: fu, ci: ci, tit: 'El IMSS y el ISSSTE en ' + e.n,
        ir: ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-salud.html', 'su salud pública en el Planisferio'],
        sug: ['¿Qué estado tiene menos camas del IMSS?', '¿Cuántas consultas dio el IMSS en 2025?', '¿Qué sabemos del IMSS-Bienestar?'] };
    }
    /* El IMSS-Bienestar de un estado (18-11-2026): sus egresos y cirugías de 2025, de la base de egresos de la DGIS. */
    function salBien(e) {
      var x = SAL.t.imss_bienestar, r = SAL.ib[e.a], fu = [x.fu[0], x.fu[x.fu.length - 1]];
      var tot = Object.keys(SAL.ib).reduce(function (s, k) { return [s[0] + SAL.ib[k][0], s[1] + SAL.ib[k][1]]; }, [0, 0]);
      var ir = ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-salud.html', 'su salud pública en el Planisferio'];
      var sug = ['¿Qué sabemos del IMSS-Bienestar?', '¿Cuántos médicos tiene el IMSS en ' + e.n + '?', '¿Qué pasó con el Seguro Popular?'];
      var ojo = '<p class="pa-chico">Un egreso es una salida del hospital, no una persona. No incluye al programa IMSS-Bienestar que opera el IMSS. Sus consultas y su gasto siguen ' + chip('pendiente', 'salud-imss-bienestar') + ': ningún informe oficial los publica.</p>';
      if (!r) return { html: '<p>En la base de egresos hospitalarios 2025 de la Secretaría de Salud <b>no hay ningún hospital del IMSS-Bienestar en ' + esc(e.n) + '</b>. La base lo registra en ' + Object.keys(SAL.ib).length + ' entidades.</p>' + ojo,
        fu: fu, ci: [], tit: 'El IMSS-Bienestar en ' + e.n, ir: ir, sug: sug };
      fu.splice(1, 0, { que: 'Egresos con cirugía de cada 100 y su parte del país', e: 'derivado', op: n(r[1]) + ' ÷ ' + n(r[0]) + ' × 100; ' + n(r[0]) + ' ÷ ' + n(tot[0]) + ' × 100', fu: x.fu[0].fu });
      return { html: '<p>En 2025, los hospitales del <b>IMSS-Bienestar en ' + esc(e.n) + '</b> registraron <b>' + n(r[0]) + ' egresos hospitalarios</b> (' + n(100 * r[0] / tot[0], 1) + ' % de los del IMSS-Bienestar en el país). ' +
        'En <b>' + n(r[1]) + '</b> hubo al menos una cirugía, ' + n(100 * r[1] / r[0], 1) + ' de cada 100 (en el país, ' + n(100 * tot[1] / tot[0], 1) + '), con <b>' + n(r[2]) + ' procedimientos quirúrgicos</b>.</p>' + ojo,
        fu: fu, ci: [{ v: n(r[0]), etq: 'egresos del IMSS-Bienestar', e: 'oficial' }, { v: n(r[1]), etq: 'egresos con cirugía', e: 'oficial' }],
        tit: 'El IMSS-Bienestar en ' + e.n, ir: ir, sug: sug };
    }
    /* El IMSS y el ISSSTE de un estado (03-11-2026, dimensión de salud del Planisferio): «¿cuántos médicos tiene el ISSSTE en Jalisco?».
       asistente.js la pide antes que las columnas, que también hablan del IMSS. */
    function salEdo(t) {
      if (!SAL || !SAL.est || /imss ?bienestar/.test(t)) return null;
      var imss = /\bimss\b|seguro social/.test(t), iss = /issste/.test(t);
      if (!imss && !iss) return null;
      var sEs = estados(t).e;
      if (sEs.length === 1 && /consulta|cirug|operacion|egreso|hospital|camas?\b|medicos?\b|doctor|enfermer|unidades|clinicas?\b|adscrit|derechohabientes?|afiliad|cuant|tiene|hay\b/.test(t)) return salEstado(sEs[0], iss && !imss ? 'is' : 'im');
      if (!sEs.length && /consulta|cirug|camas?\b|medicos?\b|hospital|adscrit|derechohabientes?|enfermer|unidades/.test(t) && /(que|cual|en que) estados?|cada estado|por estado|los estados|de los 32|entidad/.test(t)) return salTema('estados');
      return null;
    }
    function salResp(t) {
      if (!SAL) return null;
      if (/seguro popular|insabi|instituto de salud para el bienestar/.test(t)) return salTema('transicion');
      if (/imss ?bienestar/.test(t)) {
        var bEs = estados(t).e;
        if (bEs.length === 1 && SAL.ib) return salBien(bEs[0]);
        return salTema('imss_bienestar');
      }
      var imss = /\bimss\b|seguro social/.test(t), iss = /issste/.test(t);
      var rse = salEdo(t);
      if (rse) return rse;
      var gestion = /consulta|cirug|operacion|egreso|hospitaliz|urgencia|atendi|atiende|atienden|resuelve|resolvio|espera|tarda|derechohabientes?|afiliad|medicos?\b|doctor|especialista|camas?\b|quirofano|ocupacion|metas?\b|anunci|en salud|atencion medica|enfermedad y maternidad/;
      if (iss && gestion.test(t)) return salTema('issste');
      if (!imss || !gestion.test(t)) return null;
      if (/cirug|operacion/.test(t) && (PIDE_VER.test(t) || /1 78|millon 780|anunci|dijo|meta/.test(t))) return salTema('imss_cotejo');
      if (/anunci|dijo|metas?\b|boletin|conferencia/.test(t)) return salTema('imss_cotejo');
      if (/medicos?\b|doctor|especialistas|camas?\b|quirofano|ocupacion|consultorios/.test(t)) return salTema('imss_recursos');
      if (/gasta|gasto|cuesta|dinero|presupuesto|enfermedad y maternidad|en salud/.test(t) && !/consulta|cirug|egreso|urgencia/.test(t)) return salTema('imss_dinero');
      return salTema('imss_servicios');
    }

    /* La administración pública en los tres niveles (administracion_publica.py, 03-11-2026): quién la forma, qué hace, cuánto cuesta, cómo contrata y quién la audita.
       asistente.js pide apuEdo() antes que las columnas, que también hablan de gobiernos y contratos. */
    var APU = D.apu || null;
    function apuTema(k) { var x = APU.t[k]; return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug }; }
    function apuEstado(e) {
      var r = APU.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var x = APU.t.estados, y = APU.t.auditorias, c = APU.t.contratos;
      var tot = APU.est.reduce(function (s, z) { return [s[0] + z[2], s[1] + z[3]]; }, [0, 0]);
      var h = '<p><b>El gobierno de ' + esc(e.n) + '</b> le reportó al INEGI <b>' + n(r[2]) + ' personas</b> en su administración al cierre de 2024 (' + n(r[6], 1) +
        ' por cada mil habitantes) y <b>' + n(r[1]) + ' personas titulares</b> al frente de sus instituciones. Ejerció <b>$' + n(r[3], 1) + ' millones</b> en 2024 (' +
        n(100 * r[3] / tot[1], 1) + ' % de lo que ejercieron los 32), y sus municipios, <b>$' + n(r[7], 1) + ' millones</b>.</p>' +
        '<p>Hizo <b>' + n(r[4]) + ' contratos</b>, y <b>' + n(r[5], 1) + ' de cada 100 fueron por adjudicación directa</b>, sin concurso.</p>' +
        '<p>La Auditoría Superior de la Federación, al revisar el dinero federal de la Cuenta Pública 2024, le hizo <b>' + n(r[8]) + ' auditorías al gobierno del estado</b>, ' +
        'que dejaron <b>$' + n(r[9], 1) + ' millones por aclarar</b>, y <b>' + n(r[10]) + ' a sus municipios</b>, con <b>$' + n(r[11], 1) + ' millones por aclarar</b>.</p>' +
        '<p class="pa-chico">Lo del INEGI es lo que cada gobierno reportó a su censo, no una auditoría, y el censo no dice qué organismos incluyó cada estado. ' +
        'Un monto por aclarar no es un desfalco comprobado. El dinero propio del estado lo revisa su entidad de fiscalización local, que la plataforma aún no integra.</p>';
      var fu = [x.fu[1], x.fu[2], x.fu[3], c.fu[0], x.fu[5], { que: 'Personal por cada mil habitantes', e: 'derivado', op: n(r[2]) + ' ÷ población × 1,000', fu: x.fu[1].fu }];
      return { html: h, fu: fu, tit: 'La administración pública de ' + e.n,
        ci: [{ v: n(r[2]), etq: 'personas en su administración', e: 'oficial' }, { v: n(r[5], 1) + ' %', etq: 'de sus contratos, por adjudicación directa', e: 'oficial' },
             { v: '$' + n(r[9], 1) + ' millones', etq: 'por aclarar del gobierno ante la ASF', e: 'oficial' }],
        ir: ['planisferio-' + e.a.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase() + '-administracion.html', 'su administración pública en el Planisferio'],
        sug: ['¿Qué estado tiene más burócratas por habitante?', '¿Quién audita a la administración pública?', '¿Qué funciones tiene un municipio?'] };
    }
    /* La pobreza de cada estado (dimension_social.py, 04-11-2026): la medición del INEGI 2024 y las aportaciones 2026 por persona en pobreza. */
    var SOC = D.soc || null;
    var SOC_RX = /pobreza|pobres?\b|carencias? social|rezago educativo|sin seguridad social/;
    function socFu() { return { tx: SOC.fu.tx, url: SOC.fu.url }; }
    function socEstado(e) {
      var r = SOC.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var orden = SOC.est.slice().sort(function (a, b) { return b[1] - a[1]; }).map(function (x) { return x[0]; });
      var h = '<p><b>En ' + esc(e.n) + ', ' + n(r[1], 1) + ' de cada 100 personas viven en pobreza</b> según el INEGI (2024): unas <b>' + n(r[2]) + ' personas</b>. ' +
        'Es el lugar ' + (orden.indexOf(e.a) + 1) + ' de 32; en el país son ' + n(SOC.nac[0], 1) + ' de cada 100.</p>' +
        '<p>En pobreza extrema, ' + n(r[3], 1) + ' de cada 100. Con un ingreso que no alcanza para lo básico, ' + n(r[4], 1) + '. Sin seguridad social, ' + n(r[5], 1) +
        '; sin acceso a servicios de salud, ' + n(r[6], 1) + '; con rezago educativo, ' + n(r[7], 1) + '.</p>' +
        (r[8] ? '<p>La Federación le aporta en 2026 <b>$' + n(r[8]) + ' por cada persona en pobreza</b> (Ramo 33 ÷ personas en pobreza de 2024). No es lo que le llega a cada persona: ' +
          'el Ramo 33 paga sobre todo maestros y salud, y solo su fondo de infraestructura social va por ley a la población en pobreza.</p>' : '') +
        '<p class="pa-chico">La pobreza la mide el INEGI en los hogares y la mueven los tres niveles de gobierno, la economía y las remesas: no es la calificación de un gobierno.</p>';
      var fu = [{ que: 'Pobreza, pobreza extrema y carencias de ' + e.n + ' (2024)', e: 'oficial', fu: { tx: 'INEGI, Pobreza multidimensional 2024, infografía de ' + e.n, url: r[9] } },
        { que: 'Personas en pobreza', e: 'derivado', op: n(r[1], 1) + ' % × población de la medición', fu: socFu() },
        { que: 'Aportaciones 2026 por persona en pobreza', e: 'derivado', op: 'Ramo 33 de 2026 ÷ personas en pobreza de 2024', fu: { tx: SOC.r33, url: '' } }];
      return { html: h, fu: fu, tit: 'La pobreza en ' + e.n,
        ci: [{ v: n(r[1], 1) + ' %', etq: 'de su población en pobreza', e: 'oficial' }, { v: n(r[3], 1) + ' %', etq: 'en pobreza extrema', e: 'oficial' }],
        ir: ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-social.html', 'su pobreza en el Planisferio'],
        sug: ['¿Qué estado tiene más pobreza?', 'Estado de cuenta de ' + e.n, '¿Qué es la pobreza multidimensional?'] };
    }
    function socTodos() {
      var o = SOC.est.slice().sort(function (a, b) { return b[1] - a[1]; });
      var nom = function (a) { return porA[a] ? porA[a].n : a; };
      var top = o.slice(0, 5).map(function (x) { return esc(nom(x[0])) + ' (' + n(x[1], 1) + ' %)'; }).join(', ');
      var baj = o.slice(-3).map(function (x) { return esc(nom(x[0])) + ' (' + n(x[1], 1) + ' %)'; }).join(', ');
      var h = '<p>En el país, <b>' + n(SOC.nac[0], 1) + ' de cada 100 personas viven en pobreza</b> según el INEGI (2024), y ' + n(SOC.nac[2], 1) + ' en pobreza extrema.</p>' +
        '<p>Donde más pesa: ' + top + '. Donde menos: ' + baj + '.</p>' +
        '<p class="pa-chico">El porcentaje y el número de personas cuentan historias distintas: un estado grande puede tener más personas en pobreza con un porcentaje menor. El mapa trae las dos.</p>';
      return { html: h, fu: [{ que: 'Pobreza por entidad federativa, 2024', e: 'oficial', fu: socFu() }], tit: 'La pobreza en los 32 estados',
        ci: [{ v: n(SOC.nac[0], 1) + ' %', etq: 'de la población del país en pobreza', e: 'oficial' }],
        ir: ['planisferio.html?d=social', 'la pobreza de los 32 estados, en el Planisferio'],
        sug: ['¿Cuánta pobreza hay en Chiapas?', '¿Cuánto le aporta la Federación a cada estado?', 'Contexto dimensional: la dimensión social'] };
    }
    function socEdo(t) {
      if (!SOC || !SOC_RX.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length === 1) return socEstado(sEs[0]);
      if (!sEs.length && /(que|cual) estados?|cada estado|por estado|los estados|de los 32|entidad|mapa/.test(t)) return socTodos();
      return null;
    }
    /* El precio de la vivienda (21-11-2026): el Índice SHF de cada estado, la lente shfI del Planisferio y el mercado del simulador del predial. */
    var VIV = D.viv || null;
    var VIV_RX = /precios? de (la |las )?(vivienda|viviendas|casas?)|valor de (la |las )?(vivienda|viviendas)|indice shf|\bshf\b|sociedad hipotecaria|plusvalia|(subi\w*|sube|aument\w*)( mas| menos)? (el precio de )?(la |las )?(vivienda|viviendas|casas)/;
    function vivFu(e) { return { que: 'Índice SHF de precios de la vivienda' + (e ? ' de ' + e : ''), e: 'oficial', fu: { tx: VIV.fu.tx, url: VIV.fu.url } }; }
    function vivEstado(e) {
      var r = VIV.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var h = '<p><b>En ' + esc(e.n) + ', el precio de la vivienda subió ' + n(r[3], 1) + ' % en un año</b>, según el Índice SHF de Precios de la Vivienda (' + esc(VIV.corte) + ', cifras preliminares). ' +
        'Su índice llegó a <b>' + n(r[1], 2) + '</b> (base ' + esc(VIV.base) + '): la vivienda vale unas ' + n(r[1] / 100, 1) + ' veces lo que valía en 2017; en el país, ' + n(VIV.nac[0], 2) + '.</p>' +
        '<p>La vivienda que queda a la mitad de los avalúos del estado costó <b>$' + n(r[4]) + '</b>: la mitad costó menos y la mitad más (en el país, $' + n(VIV.nac[2]) + ').</p>' +
        '<p class="pa-chico">La SHF lo arma con los avalúos de viviendas con crédito hipotecario: no es el valor de tu casa, no es un avalúo y no se compara con el valor catastral, que es con el que se cobra el predial.</p>';
      return { html: h, fu: [vivFu(e.n), { que: 'Cuántas veces el precio de 2017', e: 'derivado', op: 'índice ' + n(r[1], 2) + ' ÷ 100', fu: { tx: VIV.fu.tx, url: VIV.fu.url } }],
        tit: 'El precio de la vivienda en ' + e.n,
        ci: [{ v: n(r[3], 1) + ' %', etq: 'subió en un año', e: 'oficial' }, { v: '$' + n(r[4]), etq: 'precio mediano', e: 'oficial' }],
        ir: ['planisferio.html?d=vivienda&l=shfI&e=' + encodeURIComponent(e.a), 'el precio de la vivienda en el Planisferio'],
        sug: ['Simulador del impuesto predial', '¿En qué estado subió más la vivienda?', 'Estado de cuenta de ' + e.n] };
    }
    function vivTodos() {
      var o = VIV.est.slice().sort(function (a, b) { return b[3] - a[3]; });
      var nom = function (a) { return porA[a] ? porA[a].n : a; };
      var top = o.slice(0, 5).map(function (x) { return esc(nom(x[0])) + ' (' + n(x[3], 1) + ' %)'; }).join(', ');
      var baj = o.slice(-3).map(function (x) { return esc(nom(x[0])) + ' (' + n(x[3], 1) + ' %)'; }).join(', ');
      var h = '<p>Según el Índice SHF de Precios de la Vivienda (' + esc(VIV.corte) + ', cifras preliminares), el índice del país llegó a <b>' + n(VIV.nac[0], 2) + '</b> (base ' + esc(VIV.base) + '), ' +
        'y la vivienda que queda a la mitad de los avalúos costó <b>$' + n(VIV.nac[2]) + '</b>.</p>' +
        '<p>Donde más subió en un año: ' + top + '. Donde menos: ' + baj + '.</p>' +
        '<p class="pa-chico">Son avalúos de viviendas con crédito hipotecario: no es el valor de ningún predio ni el valor catastral con que se cobra el predial. El orden no califica a ningún estado.</p>';
      return { html: h, fu: [vivFu('')], tit: 'El precio de la vivienda en los 32 estados',
        ci: [{ v: n(VIV.nac[0], 2), etq: 'índice SHF del país', e: 'oficial' }],
        ir: ['planisferio.html?d=vivienda&l=shfI', 'el precio de la vivienda de los 32 estados, en el Planisferio'],
        sug: ['¿Cuánto ha subido el precio de la vivienda en Jalisco?', 'Simulador del impuesto predial', '¿Cuánto pago de predial en Zapopan?'] };
    }
    /* Ronda 99M · El empleo y la informalidad de una entidad (dimension_laboral.py): la ENOE del INEGI, Cuadro 5.
       Solo con un estado en la pregunta, y nunca para una cuenta (finiquito, nómina, costo patronal) ni para los puestos del IMSS. */
    var LAB = D.lab || null;
    var LAB_RX = /informalidad|empleo informal|trabajo informal|sector informal|desocupacion|desemple|subocupa|condiciones criticas|mercado (laboral|de trabajo)|poblacion ocupada|participacion economica|tasa de ocupacion|como esta el (empleo|trabajo)|(empleo|trabajo) en\b/;
    function labEdo(t) {
      if (!LAB || !LAB_RX.test(t) || /planisferio|mapa|imss|puestos|finiquito|liquidacion|despid|aguinaldo|patronal|nomina|salario minimo|seguro de desempleo|contrat|cuanto (gano|cuesta|pago)|invertir|negocio/.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length !== 1) return null;
      var e = sEs[0], r = LAB.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var N = LAB.nac, p = function (v) { return n(v, 1) + ' %'; };
      var fila = function (nom, i) { return '<tr><td>' + nom + '</td><td class="num">' + p(r[i]) + '</td><td class="num">' + p(N[i - 1]) + '</td></tr>'; };
      var h = '<p><b>En ' + esc(e.n) + ', ' + p(r[8]) + ' de las personas ocupadas trabaja en la informalidad y la desocupación es de ' + p(r[4]) + '</b>, según la encuesta de ocupación y empleo del INEGI (' + esc(LAB.corte) + ').</p>' +
        '<div class="pa-tabla"><table><thead><tr><th>Indicador</th><th>' + esc(e.n) + '</th><th>País</th></tr></thead><tbody>' +
        fila('Informalidad laboral (TIL1)', 8) + fila('Ocupación en el sector informal', 9) + fila('Condiciones críticas de ocupación', 7) + fila('Subocupación', 6) +
        fila('Desocupación', 4) + fila('Participación económica', 3) + fila('Trabajo asalariado', 5) + '</tbody></table></div>' +
        '<p>Población ocupada: <b>' + n(r[1]) + '</b> personas; desocupada: <b>' + n(r[2]) + '</b>.</p>' +
        '<p class="pa-chico">Es una encuesta en los hogares, con su margen de error: no califica a ningún gobierno. Las tasas no se suman entre sí, y una desocupación baja no quiere decir buenos empleos: quien trabaja en la informalidad cuenta como ocupado. ' +
        'Los puestos y el salario del IMSS por entidad todavía no están integrados <span class="est-chip est-pendiente" data-pend="' + esc(LAB.pend[0]) + '">pendiente</span>.</p>';
      var clave = e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      return { html: h, fu: [{ que: 'Empleo, desocupación e informalidad en ' + e.n, e: 'oficial', fu: { tx: LAB.fu.tx, url: LAB.fu.url } }],
        tit: 'El empleo y la informalidad en ' + e.n,
        ci: [{ v: p(r[8]), etq: 'informalidad laboral', e: 'oficial' }, { v: p(r[4]), etq: 'desocupación', e: 'oficial' },
          { v: p(r[7]), etq: 'condiciones críticas de ocupación', e: 'oficial' }, { v: n(r[1]), etq: 'personas ocupadas', e: 'oficial' }],
        ir: ['planisferio-' + clave + '-laboral.html', 'el empleo y la informalidad de ' + e.n + ', en su portal del Planisferio'],
        sug: ['¿Cuánto le cuesta a una empresa contratar a una persona?', 'Me despidieron, ¿cuánto me toca de liquidación?', 'Estado de cuenta de ' + e.n] };
    }
    /* Ronda 102 · La actividad económica de una entidad (dimension_economia.py): el ITAEE del INEGI. Solo con un estado en la pregunta,
       y nunca para una decisión de inversión (eso es la Evaluación Territorial) ni para el presupuesto o la deuda. */
    var ECO = D.eco || null;
    var ECO_RX = /actividad economica|\bitaee\b|crecimiento economico|(crecio|crece|cayo|cae|va|esta|anda) (la )?economia|(la )?economia (de|en|del) |actividades (primarias|secundarias|terciarias)|sector (primario|secundario|terciario|industrial)/;
    function ecoEdo(t) {
      if (!ECO || !ECO_RX.test(t) || /planisferio|mapa|invertir|inversion|negocio|conviene|presupuesto|deuda|gasto|gasta|pib|informal|empleo|desemple|salud financiera|estado de cuenta|predial|vivienda/.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length !== 1) return null;
      var e = sEs[0], r = ECO.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var p = function (v) { return (v > 0 ? '+' : '') + n(v, 1) + ' %'; };
      var N = ECO.nac;
      var fila = function (nom, v, nac) { return '<tr><td>' + nom + '</td><td class="num">' + p(v) + '</td><td class="num">' + (nac == null ? '—' : p(nac)) + '</td></tr>'; };
      var h = '<p><b>En ' + esc(e.n) + ', la actividad económica varió ' + p(r[2]) + ' frente al año anterior y ' + p(r[1]) + ' frente al trimestre anterior</b>, con cifras desestacionalizadas, ' +
        'según el indicador trimestral del INEGI (' + esc(ECO.corte) + ').</p>' +
        '<div class="pa-tabla"><table><thead><tr><th>Con cifras originales, variación anual</th><th>' + esc(e.n) + '</th><th>País</th></tr></thead><tbody>' +
        fila('Actividad económica total', r[3], N[0]) + fila('Actividades primarias', r[5], N[1]) + fila('Actividades secundarias', r[6], N[2]) + fila('Actividades terciarias', r[7], N[3]) +
        '</tbody></table></div>' +
        '<p>A la variación del país aportó <b>' + (r[4] > 0 ? '+' : '') + n(r[4], 2) + '</b> puntos porcentuales.</p>' +
        '<p class="pa-chico">Son cifras preliminares de tendencia, que el INEGI revisa: no dicen el tamaño de la economía del estado ni califican a su gobierno, y las desestacionalizadas no se mezclan con las originales. ' +
        'La energía va dentro de las actividades secundarias, junto con la minería, la construcción y las manufacturas: el boletín no la separa. Esto no es una recomendación de inversión. ' +
        'El PIB del estado en pesos todavía no está integrado <span class="est-chip est-pendiente" data-pend="' + esc(ECO.pend[0]) + '">pendiente</span>.</p>';
      var clave = e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      return { html: h, fu: [{ que: 'Actividad económica de ' + e.n, e: 'oficial', fu: { tx: ECO.fu.tx, url: ECO.fu.url } }],
        tit: 'La actividad económica en ' + e.n,
        ci: [{ v: p(r[2]), etq: 'variación anual (desestacionalizada)', e: 'oficial' }, { v: p(r[1]), etq: 'variación trimestral (desestacionalizada)', e: 'oficial' },
          { v: p(r[6]), etq: 'actividades secundarias, anual', e: 'oficial' }, { v: (r[4] > 0 ? '+' : '') + n(r[4], 2) + ' puntos', etq: 'aportó a la variación del país', e: 'oficial' }],
        ir: ['planisferio-' + clave + '-economia.html', 'la actividad económica de ' + e.n + ', en su portal del Planisferio'],
        sug: ['¿Cuál es la informalidad laboral en ' + e.n + '?', 'Estado de cuenta de ' + e.n, 'Muéstrame la auditoría en imágenes de Pemex y la CFE frente al erario'] };
    }
    /* Ronda 101 · El rezago educativo y el Rezago Social de una entidad (dimension_educacion.py). Solo con un estado en la pregunta;
       el gasto en educación sigue siendo de la respuesta de despacho, y la pobreza, de la dimensión social. */
    var EDU = D.edu || null;
    var EDU_RX = /rezago educativo|rezago social|grado de rezago|indice de rezago|analfabet|educacion basica incompleta|como esta la educacion|situacion de la educacion|(la )?educacion (en|de) /;
    function eduEdo(t) {
      if (!EDU || !EDU_RX.test(t) || /planisferio|mapa|pobreza|pobres|presupuesto|gasto|gasta|cuanto se|cuanto cuesta|fone|sep\b|universidad|beca|nomina|invertir|negocio|judicial|juzgad|profepa/.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length !== 1) return null;
      var e = sEs[0], r = EDU.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var p = function (v) { return n(v, 1) + ' %'; };
      var h = '<p><b>En ' + esc(e.n) + ', ' + p(r[1]) + ' de la población tiene la carencia por rezago educativo</b> (INEGI, Pobreza multidimensional 2024), ' +
        'y el INEGI clasifica a la entidad con un <b>Grado de Rezago Social ' + esc(r[3].toLowerCase()) + '</b>: lugar ' + n(r[4]) + ' de 32, donde el 1 es el de mayor rezago (' + esc(EDU.corte) + ').</p>' +
        '<p>Su Índice de Rezago Social es de <b>' + n(r[2], 3) + '</b>. Ese índice resume once indicadores, de los que tres son de educación. En el país, ' +
        p(EDU.nac[0]) + ' de la población de 15 años o más era analfabeta, ' + p(EDU.nac[1]) + ' de 6 a 14 años no asistía a la escuela y ' + p(EDU.nac[2]) + ' de 15 años y más tenía la educación básica incompleta.</p>' +
        '<p class="pa-chico">Son dos mediciones distintas (otra fuente, otro año y otro método): no se mezclan. El Rezago Social ordena a las entidades entre sí en ese año: no se compara con años previos, ' +
        'no mide la pobreza ni la calidad de la escuela, y no califica a ningún gobierno. ' +
        'La matrícula, el abandono escolar y la escolaridad por entidad todavía no están integrados <span class="est-chip est-pendiente" data-pend="' + esc(EDU.pend[0]) + '">pendiente</span>.</p>';
      var clave = e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      return { html: h, fu: [{ que: 'Carencia por rezago educativo en ' + e.n, e: 'oficial', fu: { tx: EDU.pm.tx, url: EDU.pm.url } },
          { que: 'Índice y Grado de Rezago Social de ' + e.n, e: 'oficial', fu: { tx: EDU.fu.tx, url: EDU.fu.url } }],
        tit: 'La educación y el rezago social en ' + e.n,
        ci: [{ v: p(r[1]), etq: 'carencia por rezago educativo (2024)', e: 'oficial' }, { v: r[3], etq: 'Grado de Rezago Social (2025)', e: 'oficial' },
          { v: n(r[4]) + ' de 32', etq: 'lugar en rezago social (1 = mayor)', e: 'oficial' }, { v: n(r[2], 3), etq: 'Índice de Rezago Social', e: 'oficial' }],
        ir: ['planisferio-' + clave + '-educacion.html', 'la educación y el rezago social de ' + e.n + ', en su portal del Planisferio'],
        sug: ['¿Cuánto se gasta en educación?', '¿Cuánta pobreza hay en ' + e.n + '?', 'Estado de cuenta de ' + e.n] };
    }
    /* Ronda 99I · Lo que se elige en una entidad (dimension_electoral.py): los cargos locales de la página oficial del INE.
       Solo con un estado en la pregunta; sin estado, contesta el tema «elecciones» de siempre. */
    var ELE = D.ele || null;
    var ELE_RX = /(que|cuales|cuantos|cuantas) (cargos |puestos )?(se )?(elige|eligen|vota|votan|renueva|renuevan)|cargos (locales )?(en juego|a elegir|que se eligen|de eleccion)|(hay|habra) elecci|elig\w* (gobernador|gobernadora|gubernatura)|renueva\w* (la |su )?(gubernatura|congreso|ayuntamientos)|(cambia|cambian) de gobernador/;
    function eleEdo(t) {
      if (!ELE || !ELE_RX.test(t) || /planisferio|mapa|juez|jueces|judicial|magistrad/.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length !== 1) return null;
      var e = sEs[0], r = ELE.est.filter(function (x) { return x[0] === e.a; })[0];
      if (!r) return null;
      var NOM = ['', 'gubernatura', 'diputaciones locales de mayoría relativa', 'diputaciones locales de representación proporcional', 'presidencias municipales', 'alcaldías',
        'sindicaturas', 'regidurías', 'concejalías', 'cargos del cuarto orden de gobierno'];
      var li = '';
      for (var i = 2; i <= 9; i++) if (r[i]) li += '<li><b>' + n(r[i]) + '</b> ' + NOM[i] + '</li>';
      var dip = r[2] + r[3], ayu = r[4] + r[5];
      var h = '<p><b>En ' + esc(e.n) + ' se eligen ' + n(r[10]) + ' cargos locales el ' + esc(ELE.j) + '</b>, según la página oficial del INE. ' +
        (r[1] ? '<b>Sí renueva su gubernatura.</b>' : 'No renueva su gubernatura en esta elección.') + '</p><ul class="pa-lista">' + li + '</ul>' +
        (dip ? '' : '<p>No renueva su congreso en esta elección.</p>') + (ayu ? '' : '<p>No renueva sus ayuntamientos en esta elección.</p>') +
        '<p>Ese mismo día todo el país vota además la Cámara de Diputados federal. En el país están en juego ' + n(ELE.tot) + ' cargos locales.</p>' +
        '<p class="pa-chico">Son cargos, no dinero ni votos: más cargos no quiere decir una elección más importante, depende de cuántos municipios tiene el estado. ' +
        'El financiamiento público local y la Lista Nominal de la entidad todavía no están integrados <span class="est-chip est-pendiente" data-pend="' + esc(ELE.pend[0]) + '">pendiente</span>.</p>';
      var clave = e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
      var ci = [{ v: n(r[10]), etq: 'cargos locales en juego', e: 'derivado', op: 'suma de los cargos de cada renglón' }, { v: r[1] ? 'Sí' : 'No', etq: 'renueva su gubernatura', e: 'oficial' }];
      if (dip) ci.push({ v: n(dip), etq: 'diputaciones locales', e: 'derivado', op: n(r[2]) + ' + ' + n(r[3]) });
      if (ayu) ci.push({ v: n(ayu), etq: r[5] ? 'alcaldías' : 'presidencias municipales', e: 'oficial' });
      return { html: h, fu: [{ que: 'Cargos locales a elegir en ' + e.n, e: 'oficial', fu: { tx: ELE.fu.tx, url: ELE.fu.url } }],
        tit: 'Lo que se elige en ' + e.n, ci: ci,
        ir: ['planisferio-' + clave + '-electoral.html', 'las elecciones de ' + e.n + ', en su portal del Planisferio'],
        sug: ['¿Cuándo son las próximas elecciones?', '¿Se pueden reelegir los diputados?', 'Estado de cuenta de ' + e.n] };
    }
    function vivEdo(t) {
      if (!VIV || !VIV_RX.test(t) || /predial|\bisr\b|impuesto|vend[eoí]|credito infonavit/.test(t)) return null;
      var sEs = estados(t).e;
      if (sEs.length === 1) return vivEstado(sEs[0]);
      if (!sEs.length) return vivTodos();
      return null;
    }
    var APU_RX = /administracion(es)? publicas?|burocrat|servidores? public|servidoras? public|trabaja(n|dores)? (en|para|del?) (el |los )?gobiernos?|empleados? (del?|de los) gobiernos?|personal del gobierno|poder ejecutivo (estatal|local|del estado)/;
    function apuEdo(t) {
      if (!APU || !APU.est) return null;
      var sEs = estados(t).e, adj = /adjudicacion directa|sin licitar|sin licitacion|sin concurso/.test(t);
      if (sEs.length === 1 && (APU_RX.test(t) || (adj && /gobierno|estado|contrat/.test(t)))) return apuEstado(sEs[0]);
      if (!sEs.length && adj && /(que|cual) estados?|cada estado|por estado|los estados|de los 32|entidad|gobierno federal|federaci|\bapf\b/.test(t)) return apuTema('contratos');
      if (!sEs.length && APU_RX.test(t) && /(que|cual) estados?|cada estado|por estado|los estados|de los 32|por habitante/.test(t)) return apuTema('estados');
      return null;
    }
    function apuResp(t) {
      if (!APU) return null;
      var r = apuEdo(t);
      if (r) return r;
      var ap = APU_RX.test(t) || /\bapf\b|\bape\b/.test(t);
      if (/funcion(es)?|que hace|servicios publicos|para que sirve|atribucion/.test(t) && (ap || /(un|el|los|del?) municipios?\b|ayuntamiento/.test(t)) && !/funcion publica/.test(t)) return apuTema('funciones');
      if (/quien(es)? (audita|revisa|fiscaliza)|contralori|organos? internos? de control|auditorias? (internas?|a la administracion|a los municipios|a los gobiernos)/.test(t)) return apuTema('auditorias');
      if (ap && /audit|fiscaliz|por aclarar|asf/.test(t)) return apuTema('auditorias');
      if (ap && /contrat|adjudic|licita/.test(t)) return apuTema('contratos');
      if (ap) return apuTema('niveles');
      return null;
    }

    /* La PROFEPA: lo que cuesta y lo que resuelve (gestion_ambiental.py). Su presupuesto 2026 lo sigue contestando el bloque ambiental. */
    /* Los rangos del semáforo del Sistema de Alertas, con sus Acuerdos del DOF (sistema_alertas.py, Ronda 14). */
    var SDA = D.sdaR || null;
    var SDA_Q = /rangos?|umbral|limites?|criterios?|como se (calcula|clasifica|mide|lee|asigna|decide)|que significa|que quiere decir|como funciona|de que depende|cuando .{0,30}(verde|amarillo|rojo|elevad|sostenible|observacion)/;
    function sdaResp(t) {
      if (!SDA || !/semaforo|sistema de alertas/.test(t) || !SDA_Q.test(t)) return null;
      return { html: SDA.h, fu: SDA.fu, ci: SDA.ci, tit: SDA.tit, ir: SDA.ir, sug: SDA.sug };
    }
    /* ---------- El Semáforo Patrimonial Inmobiliario (Ronda 25, Plan Maestro del autor, 25-11-2026) ----------
       «Voy a comprar casa en Zapopan, ¿qué reviso?»: tres bloques con lo que la base ya tiene del lugar, sin cifras nuevas.
       a) ¿Con quién firmas? (la revisión completa de la desarrolladora la junta integral() de asistente.js con su RFC);
       b) su predial: con qué ley se cobra, si está cotejada, y la liga al simulador con el municipio puesto;
       c) el contexto: el Índice SHF, las carpetas por fraude del SESNSP y el Sistema de Alertas de Hacienda.
       Las tres advertencias van siempre: el Índice SHF no es un avalúo, una carpeta no es una condena y una coincidencia en
       una lista es una señal para revisar, nunca una acusación. Ningún color es nuestro: el del Sistema de Alertas es de Hacienda. */
    var PATRI_RX = /semaforo patrimonial|(compr|adquir|invert|invierto|apart|enganche|escritur|hipotec|credito infonavit|credito fovissste|rent(ar|o|a) )[a-z]*.{0,40}\b(casa|casas|terreno|terrenos|depa|depas|departamento|departamentos|vivienda|inmueble|inmuebles|lote|lotes|predio|predios|propiedad|condominio|local comercial|bodega)\b|\b(casa|terreno|depa|departamento|vivienda|inmueble|lote|predio)\b.{0,40}(comprar|compro|comprare|adquirir|invertir|apartar)/;
    var PRED = (B.dat && B.dat.calc) || {};
    function patrimonial(q) {
      var t = plano(q);
      if (!PATRI_RX.test(t) || /\b(vend[oeií]|vendemos|vender|venta de mi)\b/.test(t) && !/semaforo patrimonial/.test(t)) return null;
      /* Ronda 58: una duda de la ley antilavado («¿desde qué monto la compraventa es Actividad Vulnerable?») es de su tema, no del semáforo. */
      if (!/semaforo patrimonial/.test(t) && pldResp(t)) return null;
      var ES = estados(t), mm = municipio(ES.resto, /municipi|alcaldi/.test(t), ES.e), m = mm && mm.m, e = m ? porA[m.a] : (ES.e.length === 1 ? ES.e[0] : null);
      var rz = /(?:desarrolladora|inmobiliaria|constructora)\s*:\s*([^·\n]{3,80})/i.exec(String(q)), razon = rz ? rz[1].trim().replace(/[¿?¡!.]+$/, '') : '';
      var rfc = (String(q).match(/\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b/gi) || [])[0], fu = [], ci = [], h = [];
      var CAJA = function (ico, tit, cuerpo) { return '<section class="pa-patri-b"><h4><span aria-hidden="true">' + ico + '</span> ' + tit + '</h4>' + cuerpo + '</section>'; };
      var preg = function (tx, et) { return '<button type="button" class="pa-ej" data-pa-pregunta="' + esc(tx) + '">' + esc(et || tx) + '</button>'; };
      if (!e) {
        return { html: '<p>🏠 El <b>Semáforo Patrimonial</b> revisa el lugar donde vas a comprar y con quién vas a firmar. Dime el <b>municipio y su estado</b> ' +
          '(por ejemplo, «voy a comprar casa en Zapopan, Jalisco») y, si la tienes, el <b>RFC de la desarrolladora o inmobiliaria</b>.</p>' +
          '<p>Te junto tres cosas que ya están en la base: si la empresa aparece en las listas del SAT, de Sancionados, de la OFAC o de la ONU y sus contratos públicos; con qué ley se cobra el predial ahí; ' +
          'y el precio de la vivienda (Índice SHF), las carpetas por fraude del SESNSP y el semáforo de deuda de Hacienda.</p>' +
          '<p>' + preg('Voy a comprar casa en Zapopan, ¿qué reviso?') + ' ' + preg('Semáforo patrimonial en Cuernavaca') + '</p>',
          tit: 'Semáforo Patrimonial', ir: ['servicios-revisa.html?s=simulacion', 'el Semáforo Patrimonial en el Inspector'], sug: ['Voy a comprar un terreno en Tijuana', '¿Qué es la lista 69-B?'] };
      }
      var nom = m ? m.n + ', ' + m.en : e.n;
      /* a) ¿Con quién firmas? */
      var a;
      if (rfc && rfc.length === 12) {
        rfc = rfc.toUpperCase();
        a = '<p>La desarrolladora o inmobiliaria con RFC <code>' + esc(rfc) + '</code>: en la <b>respuesta completa</b> y en tu <b>dictamen</b> va su revisión entera, sola: las listas del SAT (art. 69, 17-H Bis, 69-B y 69-B Bis), el Directorio de Sancionados, la OFAC y la ONU, y sus contratos de ComprasMX. ' +
          preg('Revisa ' + rfc, 'Revísala aquí') + '</p>';
      } else if (rfc) {
        a = '<p>Ese RFC es de una <b>persona física</b>: no publicamos datos de personas. En <a href="herramienta-inspector-padron.html">Revisa a tu contraparte</a> te decimos solo si su RFC coincide con alguna lista, sin su nombre.</p>';
      } else if (razon) {
        a = '<p>Con el nombre <b>' + esc(razon) + '</b> puedo buscarla en ComprasMX y en las listas de la OFAC y la ONU; las listas del SAT se revisan por RFC, porque un nombre parecido no es la misma empresa. ' +
          preg('Contratos de ' + razon) + ' ' + preg('¿Está en la OFAC ' + razon + '?', 'Búscala en la OFAC y la ONU') + '</p>' +
          '<p class="pa-chico">Si tienes su RFC (viene en su factura o en el contrato de promesa), escríbelo y la reviso entera.</p>';
      } else {
        a = '<p>Escríbeme el <b>RFC de la desarrolladora o la inmobiliaria</b> (viene en su factura, en el contrato de promesa o en la escritura) y te digo si aparece en las listas del SAT, de Sancionados, de la OFAC o de la ONU, y si tiene contratos con el gobierno. ' +
          '<a href="herramienta-inspector-padron.html">Abre Revisa a tu contraparte</a>.</p>';
      }
      h.push(CAJA('🤝', '¿Con quién firmas?', a));
      /* b) Su predial: con qué ley, si está cotejada. */
      var b, p0 = m && (PRED.pred || []).filter(function (x) { return x.e === m.a && x.c && m.cve.slice(2) === x.c; })[0];
      var esp = m && (PRED.predEsp || []).filter(function (w) { return w.k === m.a + '-' + m.cve.slice(2); })[0];
      if (p0) {
        b = '<p>El predial de <b>' + esc(nom) + '</b> lo cobra ' + (m.a === 'CDMX' ? 'la Tesorería de la Ciudad de México' : 'el municipio') + '. La ley que lo rige: <b>' + esc(p0.ley) + '</b> (tarifa: ' + esc(p0.art) + ') ' + chip('oficial') + '. ' +
          '<a href="herramienta-calculadora-predial.html?mun=' + esc(p0.id) + '">Calcula tu predial con esa ley</a>: escribe el valor fiscal del predio y te da el impuesto del año, sus descuentos y, si hay adeudo, sus accesorios, cada uno con su artículo.</p>' +
          '<p class="pa-chico">Antes de firmar, pide el último recibo pagado del predio: si el vendedor debe bimestres, su adeudo sigue al inmueble.</p>';
        fu.push({ que: 'Ley con que ' + nom + ' cobra el predial', e: 'oficial', fu: { tx: p0.ley, url: p0.url } });
      } else if (!m) {
        b = '<p>El predial no lo cobra el estado: lo cobra cada municipio con su propia ley' + (e.a === 'CDMX' ? ' (en la Ciudad de México, la Tesorería, con el Código Fiscal)' : '') + '. Dime el municipio y te digo con qué ley se cobra ahí, si ya la cotejamos. ' +
          '<a href="herramienta-calculadora-predial.html?ent=' + encodeURIComponent(e.a) + '">Ve los municipios de ' + esc(e.n) + ' en el simulador del predial</a>.</p>';
      } else {
        var pr = m && mv(m, 'predial');
        b = '<p>' + (esp ? 'Leímos la ley de <b>' + esc(nom) + '</b>, pero quedó en espera: ' + esc(esp.m) + ' ' : 'Aún no cotejamos la ley con que <b>' + esc(nom) + '</b> cobra el predial ') + chip('pendiente') +
          ': es falta de la plataforma, no del municipio. No calculamos una tasa que no leímos.' +
          (pr != null ? ' Lo que sí está: en 2024 cobró <b>' + grande(pr, 1) + '</b> de predial ' + chip('oficial') + ' (INEGI).' : '') + '</p>' +
          '<p><a href="herramienta-calculadora-predial.html' + (m ? '?ent=' + encodeURIComponent(m.a) + '&cve=' + m.cve.slice(2) : '?ent=' + encodeURIComponent(e.a)) + '">Abre el simulador del predial</a> para ver los municipios cotejados.</p>';
        if (pr != null) fu.push(munFu('predial'));
      }
      h.push(CAJA('🧾', '¿Cuánto paga de predial ahí?', b));
      /* c) El contexto: vivienda, fraude y deuda. */
      var c = [];
      var vm = m && VIV && (VIV.mun || []).filter(function (x) { return x[0] === m.a && plano(x[1]) === plano(m.n); })[0];
      var ve = VIV && VIV.est.filter(function (x) { return x[0] === e.a; })[0];
      if (vm) {
        c.push('<li><b>Vivienda:</b> en ' + esc(nom) + ' el Índice SHF subió <b>' + n(vm[3], 1) + ' %</b> en un año ' + chip('oficial') + ' (' + esc(VIV.corte) + ', cifras preliminares).</li>');
        fu.push(vivFu(nom)); ci.push({ v: n(vm[3], 1) + ' %', etq: 'variación anual del Índice SHF en ' + nom, e: 'oficial' });
      } else if (ve) {
        c.push('<li><b>Vivienda:</b> la SHF no publica el índice de ' + (m ? esc(m.n) : 'cada municipio') + '; en ' + esc(e.n) + ' subió <b>' + n(ve[3], 1) + ' %</b> en un año ' + chip('oficial') + ' (' + esc(VIV.corte) + ').</li>');
        fu.push(vivFu(e.n)); ci.push({ v: n(ve[3], 1) + ' %', etq: 'variación anual del Índice SHF en ' + e.n, e: 'oficial' });
      }
      var fr = m ? fraDe(m) : (MFRA && MFRA.ent ? MFRA.ent[MU && MU.ent[e.a] ? MU.ent[e.a].cve : ''] : null), pb = m ? pobDe(m) : null;
      if (fr) {
        c.push('<li><b>Fraude:</b> ' + n(fr[0]) + ' carpetas de investigación por fraude en 2025 y ' + n(fr[1]) + ' de ' + esc(MFRA.corte2026) + ' ' + chip('oficial') +
          (pb ? '; son ' + n(fr[0] * 100000 / pb, 1) + ' por cada 100 mil habitantes en 2025 ' + chip('derivado') : '') + '.</li>');
        fu.push({ que: 'Carpetas por fraude en ' + nom, e: 'oficial', fu: { tx: MFRA.fuente, url: MFRA.pagina } });
        if (pb) fu.push({ que: 'Carpetas por cada 100 mil habitantes', e: 'derivado', op: 'carpetas de 2025 × 100,000 ÷ población del Censo 2020' });
        ci.push({ v: n(fr[0]), etq: 'carpetas por fraude en 2025 en ' + nom, e: 'oficial' });
      }
      var S = MDEU && MDEU.sda, sm = m && S && S.m ? S.m[m.cve] : null, L = D.sda;
      var rango = function (v, Lx) { return v <= Lx[0] ? 'bajo' : (v <= Lx[1] ? 'medio' : 'alto'); };
      if (m && sm && sm[0] > 0) {
        c.push('<li><b>Deuda del municipio:</b> semáforo <b>' + ['', 'endeudamiento sostenible (verde)', 'endeudamiento en observación (amarillo)', 'endeudamiento elevado (rojo)'][sm[0]] + '</b> en el Sistema de Alertas de Hacienda (Cuenta Pública ' + esc(S.anio || 2025) + ') ' + chip('oficial') +
          '. Su deuda es el ' + n(sm[3], 1) + ' % de sus ingresos de libre disposición' + (L && L.m ? ' (rango ' + rango(sm[3], L.m[0]) + ' del Acuerdo ' + chip('derivado') + ')' : '') + '.</li>');
        fu.push({ que: 'Semáforo del Sistema de Alertas de ' + nom, e: 'oficial', fu: { tx: S.fuente, url: S.pagina } });
        if (L && L.m) fu.push({ que: 'Rango del indicador frente al Acuerdo', e: 'derivado', op: 'cifra oficial puesta junto al límite del Acuerdo publicado en el DOF', fu: L.fm });
      } else if (m && sm && sm[0] === 0) {
        c.push('<li><b>Deuda del municipio:</b> tiene deuda inscrita, pero no entregó información suficiente para que Hacienda lo evaluara ' + chip('pendiente', 'deuda-municipios') + '.</li>');
      } else if (m) {
        c.push('<li><b>Deuda del municipio:</b> no figura en el Sistema de Alertas con financiamientos inscritos en el Registro Público Único ' + chip('oficial') + ': no se mide (LDF, art. 43), lo que no quiere decir que no deba a proveedores.</li>');
        if (S) fu.push({ que: 'Sistema de Alertas de los municipios', e: 'oficial', fu: { tx: S.fuente, url: S.pagina } });
      } else if (e.sem) {
        c.push('<li><b>Deuda del estado:</b> semáforo <b>' + esc(e.sem) + '</b> en el Sistema de Alertas de Hacienda ' + chip('oficial') + (e.ild != null ? '; su deuda es el ' + n(e.ild, 1) + ' % de sus ingresos de libre disposición' : '') + '.</li>');
        if (M.deuda && M.deuda.fu) fu.push({ que: 'Semáforo del Sistema de Alertas de ' + e.n, e: 'oficial', fu: M.deuda.fu });
      }
      h.push(CAJA('🏘️', 'El contexto de ' + esc(nom), '<ul class="pa-lista">' + c.join('') + '</ul>'));
      var homo = mm && mm.otros && mm.otros.length ? '<p class="pa-chico">Ojo con el homónimo: hay ' + (mm.otros.length === 1 ? 'otro municipio' : mm.otros.length + ' municipios más') + ' que se llama' + (mm.otros.length === 1 ? '' : 'n') + ' así (' +
        esc(mm.otros.slice(0, 4).map(function (x) { return x.en; }).join(', ')) + '). Te di <b>' + esc(nom) + '</b>, el de más habitantes; si es otro, dime su estado.</p>' : '';
      var html = '<p>🏠 <b>Semáforo Patrimonial de ' + esc(nom) + '.</b> Lo que la base ya tiene del lugar donde vas a comprar y de con quién vas a firmar, en tres bloques.</p>' + homo +
        '<div class="pa-patri">' + h.join('') + '</div>' +
        '<p class="pa-ojo">Tres advertencias: el Índice SHF sale de avalúos de vivienda con crédito y <b>no es un avalúo</b> de tu inmueble ni se compara con su valor catastral; ' +
        'una carpeta de investigación <b>no es una condena</b> ni un fraude probado; y una coincidencia en una lista es una <b>señal para revisar, nunca una acusación</b>. ' +
        'Esto no sustituye al notario, al avalúo ni al certificado de libertad de gravámenes del Registro Público de la Propiedad.</p>';
      return { html: html, fu: fu, ci: ci, tit: 'Semáforo Patrimonial: ' + nom + (rfc && rfc.length === 12 ? ' · ' + rfc : ''),
        ir: p0 ? ['herramienta-calculadora-predial.html?mun=' + p0.id, 'el simulador del predial de ' + nom] : ['servicios-revisa.html?s=simulacion', 'el Semáforo Patrimonial en el Inspector'],
        sug: [m ? '¿Cuánto debe el municipio de ' + m.n + ', ' + m.en + '?' : '¿Cuánto debe ' + e.n + '?', '¿Qué es la lista 69-B?', 'Simulador del impuesto predial'] };
    }

    /* Ronda 99H: la Evaluación Territorial de Inversión y Desarrollo (territorial.py, D.ter). «¿Conviene invertir en Zapopan?»,
       «quiero abrir un negocio en Mérida»: una ficha en tres ejes con lo que la base ya tiene del lugar. No agrega cifras: los
       acuíferos y los incendios son las cifras clave de su ficha (recursos_naturales.py); la deuda, el semáforo y la ASF, las de la
       entidad o el municipio; el umbral antilavado llega armado desde su base. Nunca dice si conviene o no invertir. Fuera del modo
       Inspector se enseña su resumen (ter.breve, o ter.amb con el eje ambiental entero) y se ofrece pasar al Inspector. */
    var TER = D.ter || null;
    var TER_SVG = function (d) { return '<svg class="pa-ter-ico" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; };
    var TER_ICO = { amb: TER_SVG('<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>'),
      fin: TER_SVG('<path d="M3 22h18"/><path d="M6 18v-7"/><path d="M10 18v-7"/><path d="M14 18v-7"/><path d="M18 18v-7"/><path d="M12 2 20 7H4z"/>'),
      fis: TER_SVG('<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/>') };
    function terTema(pref, e) {
      var k = SAN ? Object.keys(SAN.t).filter(function (x) { return x.indexOf(pref) === 0 && SAN.t[x].edo === e.a; })[0] : null;
      return k ? SAN.t[k] : null;
    }
    function terEs(t) { return !!TER && new RegExp(TER.rx).test(t) && !new RegExp(TER.no).test(t); }
    function terLugar(t) {
      var ES = estados(t), mm = municipio(ES.resto.replace(new RegExp(TER.rx, 'g'), ' '), /municipi|alcaldi/.test(t), ES.e), m = mm && mm.m;
      return { m: m, mm: mm, e: m ? porA[m.a] : (ES.e.length === 1 ? ES.e[0] : null), es: ES.e };
    }
    function territorial(q) {
      var t = plano(q);
      if (!terEs(t)) return null;
      var L = terLugar(t), m = L.m, e = L.e, mm = L.mm;
      if (!e) {
        return { html: '<p>La <b>' + esc(TER.tit) + '</b> junta, de un estado o de un municipio, lo que la base ya tiene en tres ejes: el ambiental (agua, incendios y proyectos con alerta), ' +
          'la salud financiera y la deuda de su gobierno, y el entorno fiscal, predial y patrimonial. Dime el <b>municipio y su estado</b>, o solo el estado.</p>' +
          '<p>' + preg('¿Conviene invertir en Zapopan, Jalisco?') + ' · ' + preg('Evaluación para desarrollo inmobiliario en Querétaro') + '</p>' +
          '<p class="pa-chico">No es una recomendación de inversión: son indicadores oficiales, cada uno con su documento.</p>',
          tit: TER.tit, ir: ['planisferio.html', 'el Planisferio'], sug: TER.sug };
      }
      var nom = m ? m.n + ', ' + m.en : e.n, c = plClave(e.a), fu = [], ci = [], bre = [];
      var CAJA = function (k, tit, cuerpo) { return '<section class="pa-patri-b pa-ter-b pa-ter-' + k + '"><h4>' + TER_ICO[k] + ' ' + tit + '</h4>' + cuerpo + '</section>'; };
      var li = function (x) { return '<li><b>' + esc(x.v) + '</b> ' + esc(x.etq) + ' ' + chip(x.e) + '</li>'; };
      var corto = function (x) { return esc(x.v) + ' ' + esc(x.etq); };
      /* Eje 1 · Viabilidad ambiental (el eje rector). */
      var ac = terTema('rn_acu_', e), inc = terTema('rn_if_', e), a1 = [], b1 = [];
      if (ac && ac.ci && ac.ci.length) { ac.ci.slice(0, 2).forEach(function (x) { a1.push(li(x)); }); fu = fu.concat(ac.fu || []); ci.push(ac.ci[0]); b1.push(corto(ac.ci[0])); }
      var ic = inc && inc.ci ? inc.ci.filter(function (x) { return /incendios forestales|superficie afectada/.test(x.etq); }).slice(0, 2) : [];
      if (ic.length) { ic.forEach(function (x) { a1.push(li(x)); }); fu = fu.concat(inc.fu || []); ci.push(ic[0]); b1.push(corto(ic[0])); }
      var ob = ((D.mo && D.mo.casosAmb) || []).filter(function (x) { return (x.edos || []).indexOf(e.a) >= 0; });
      if (ob.length) {
        a1.push('<li><b>Proyectos con alerta ambiental en ' + esc(e.n) + ':</b> ' + ob.slice(0, 5).map(function (x) { return esc(x.nombre); }).join('; ') + (ob.length > 5 ? ', entre otros' : '') +
          '. Una alerta es una señal para revisar, no una sanción.</li>');
        b1.push('proyectos con alerta ambiental: ' + ob.slice(0, 2).map(function (x) { return esc(x.nombre); }).join('; ') + (ob.length > 2 ? ', entre otros' : ''));
      } else a1.push('<li>El mapa ambiental de megaobras no registra proyectos con alerta en ' + esc(e.n) + ': eso no quiere decir que no haya riesgos ambientales, solo que no están en la base.</li>');
      var eje1 = CAJA('amb', 'Eje 1 · Viabilidad ambiental <small>Derecho ambiental · eje rector</small>', '<ul class="pa-lista">' + a1.join('') + '</ul>' +
        '<p class="pa-chico">' + (m ? 'Son cifras de ' + esc(e.n) + ': la base no las tiene municipio por municipio. ' : '') +
        '«Sin disponibilidad» es agua que ya no se puede concesionar, no «sobreexplotado»; superficie afectada no es bosque perdido. ' +
        '<a href="planisferio-' + c + '-ambiental.html">Sus recursos naturales en el Planisferio</a> · <a href="herramienta-ambiente.html">Observatorio Ambiental</a></p>');
      /* Eje 2 · Salud financiera y deuda. */
      var a2 = [], b2 = [], S = MDEU && MDEU.sda, sm = m && S && S.m ? S.m[m.cve] : null, SEM = ['', 'endeudamiento sostenible (verde)', 'endeudamiento en observación (amarillo)', 'endeudamiento elevado (rojo)'];
      if (m) {
        if (sm && sm[0] > 0) {
          a2.push('<li><b>Deuda del municipio:</b> semáforo <b>' + SEM[sm[0]] + '</b> en el Sistema de Alertas de Hacienda ' + chip('oficial') + '; su deuda es el ' + n(sm[3], 1) + ' % de sus ingresos de libre disposición.</li>');
          fu.push(sdaMunFu(m)); ci.push({ v: ['', 'Verde', 'Amarillo', 'Rojo'][sm[0]], etq: 'semáforo del Sistema de Alertas de ' + nom, e: 'oficial' }); b2.push('semáforo ' + SEM[sm[0]] + ' del Sistema de Alertas');
        } else if (sm && sm[0] === 0) {
          a2.push('<li><b>Deuda del municipio:</b> tiene deuda inscrita, pero no entregó información suficiente para que Hacienda lo evaluara ' + chip('pendiente', 'deuda-municipios') + '.</li>');
          fu.push(sdaMunFu(m)); b2.push('con deuda inscrita, sin evaluación de Hacienda (pendiente)');
        } else {
          a2.push('<li><b>Deuda del municipio:</b> no figura en el Sistema de Alertas con financiamientos inscritos ' + chip('oficial') + ': no se mide (LDF, art. 43), lo que no quiere decir que no deba a proveedores.</li>');
          if (S) fu.push({ que: 'Sistema de Alertas de los municipios', e: 'oficial', fu: { tx: S.fuente, url: S.pagina } });
          b2.push('sin deuda inscrita que mida el Sistema de Alertas');
        }
        var ing = mv(m, 'ing'), dep = mv(m, 'dep');
        if (ing != null) {
          a2.push('<li><b>Sus finanzas (INEGI, EFIPEM):</b> ' + grande(ing, 1) + ' de ' + esc(MUN_NOM.ing) + ' ' + chip('oficial') +
            (dep != null ? '; de cada 100 pesos, ' + n(dep, 1) + ' le llegaron de la Federación ' + chip('derivado') : '') + '.</li>');
          fu.push(munFu('ing')); if (dep != null) fu.push(munFu('dep'));
        } else a2.push('<li><b>Sus finanzas:</b> no rindió su cuenta al INEGI ' + chip('pendiente') + ': sin cifra, no en cero.</li>');
        if (e.sem) a2.push('<li><b>Su estado, ' + esc(e.n) + ':</b> semáforo <b>' + esc(e.sem) + '</b> en el Sistema de Alertas ' + chip('oficial') + '.</li>');
      } else {
        if (e.sem) {
          a2.push('<li><b>Semáforo ' + esc(e.sem) + '</b> en el Sistema de Alertas de Hacienda ' + chip('oficial') + (e.ild != null ? '; su deuda es el ' + n(e.ild, 1) + ' % de sus ingresos de libre disposición' : '') + '.</li>');
          ci.push({ v: e.sem, etq: 'semáforo del Sistema de Alertas de ' + e.n, e: 'oficial' }); b2.push('semáforo ' + esc(e.sem) + ' del Sistema de Alertas');
        }
        if (e.deuda != null) { a2.push('<li><b>Deuda pública:</b> ' + fmt(e.deuda, (M.deuda || {}).u) + ' ' + chip('oficial') + '.</li>'); fu.push(fuenteDe('deuda', e)); }
      }
      if (e.asf != null) {
        a2.push('<li><b>Auditoría Superior de la Federación' + (m ? ' (por estado)' : '') + ':</b> ' + fmt(e.asf, (M.asf || {}).u) + ' por aclarar' + (e.aud != null ? ' en ' + n(e.aud) + ' auditorías' : '') + ' ' + chip('oficial') +
          '. Por aclarar no quiere decir desviado.</li>');
        fu.push(fuenteDe('asf', e));
      }
      a2.push('<li><b>A quién le debe, crédito por crédito</b> (Registro Público Único): <a href="planisferio-' + c + '-deuda.html">la deuda de ' + esc(e.n) + ' en el Planisferio</a>. Sus principales acreedores van dibujados en la pestaña «En gráficas».</li>');
      var eje2 = CAJA('fin', 'Eje 2 · Salud financiera y deuda', '<ul class="pa-lista">' + a2.join('') + '</ul>' +
        '<p class="pa-chico">El semáforo mide cuánto pesa la deuda frente a los ingresos del gobierno, no si paga a tiempo a sus proveedores.</p>');
      /* Eje 3 · Entorno fiscal, predial y patrimonial. */
      var a3 = [], b3 = [], p0 = m && (PRED.pred || []).filter(function (x) { return x.e === m.a && x.c && m.cve.slice(2) === x.c; })[0];
      if (p0) {
        a3.push('<li><b>Predial:</b> lo rige la <b>' + esc(p0.ley) + '</b> (' + esc(p0.art) + ') ' + chip('oficial') + '. <a href="herramienta-calculadora-predial.html?mun=' + esc(p0.id) + '">Calcúlalo en el simulador</a>.</li>');
        fu.push({ que: 'Ley con que ' + nom + ' cobra el predial', e: 'oficial', fu: { tx: p0.ley, url: p0.url } }); b3.push('predial con ley cotejada (simulador)');
      } else if (m) {
        a3.push('<li><b>Predial:</b> aún no cotejamos la ley con que ' + esc(nom) + ' lo cobra ' + chip('pendiente') + ': es falta de la plataforma, no del municipio. No calculamos una tasa que no leímos. ' +
          '<a href="herramienta-calculadora-predial.html?ent=' + encodeURIComponent(m.a) + '&cve=' + m.cve.slice(2) + '">Ve los municipios cotejados</a>.</li>');
        b3.push('predial pendiente de cotejar');
      } else {
        a3.push('<li><b>Predial:</b> lo cobra cada municipio con su propia ley. <a href="herramienta-calculadora-predial.html?ent=' + encodeURIComponent(e.a) + '">Ve en el simulador los municipios de ' + esc(e.n) + ' ya cotejados</a>, o dime el municipio.</li>');
        b3.push('predial por municipio (simulador)');
      }
      var fr = m ? fraDe(m) : (MFRA && MFRA.ent ? MFRA.ent[MU && MU.ent[e.a] ? MU.ent[e.a].cve : ''] : null);
      if (fr) {
        a3.push('<li><b>Fraude:</b> ' + n(fr[0]) + ' carpetas de investigación por fraude en 2025 y ' + n(fr[1]) + ' de ' + esc(MFRA.corte2026) + ' ' + chip('oficial') + '. Una carpeta no es una condena.</li>');
        fu.push({ que: 'Carpetas por fraude en ' + nom, e: 'oficial', fu: { tx: MFRA.fuente, url: MFRA.pagina } });
        ci.push({ v: n(fr[0]), etq: 'carpetas por fraude en 2025 en ' + nom, e: 'oficial' }); b3.push(n(fr[0]) + ' carpetas por fraude en 2025');
      }
      a3.push('<li><b>Ley antilavado:</b> ' + TER.pld.h + ' <a href="' + esc(TER.pld.ir[0]) + '">' + esc(TER.pld.ir[1]) + '</a>.</li>');
      fu = fu.concat(TER.pld.fu);
      a3.push('<li><b>Con quién firmas:</b> revisa el RFC de tu socio, proveedor o desarrolladora en las listas del SAT (artículo 69-B), de Sancionados, de la OFAC y de la ONU en <a href="herramienta-inspector-padron.html">Revisa a tu contraparte</a>. ' +
        'Una coincidencia es una señal para revisar, nunca una acusación.' + (m ? ' ' + preg('Semáforo patrimonial en ' + m.n, 'El Semáforo Patrimonial de ' + m.n) : '') + '</li>');
      var eje3 = CAJA('fis', 'Eje 3 · Entorno fiscal, predial y patrimonial', '<ul class="pa-lista">' + a3.join('') + '</ul>');
      var homo = mm && mm.otros && mm.otros.length ? '<p class="pa-chico">Ojo con el homónimo: hay ' + (mm.otros.length === 1 ? 'otro municipio' : mm.otros.length + ' municipios más') + ' con ese nombre (' +
        esc(mm.otros.slice(0, 4).map(function (x) { return x.en; }).join(', ')) + '). Te di <b>' + esc(nom) + '</b>; si es otro, dime su estado.</p>' : '';
      var lead = '<p><b>' + esc(TER.tit) + ': ' + esc(nom) + '.</b> Lo que la base ya tiene del lugar, en tres ejes. Cada cifra trae su documento.</p>' + homo;
      var cierre = '<p class="pa-ojo"><b>Esto no es una recomendación de inversión.</b> La ficha no dice si conviene o no: reúne indicadores oficiales para que tú decidas, con quien te asesore.</p>' +
        '<p><b>Lo que sigue pendiente:</b> el uso de suelo, el programa de desarrollo urbano y el reglamento de construcción de ' + (m ? esc(nom) : 'cada municipio') + ' ' + chip('pendiente', TER.pend) +
        ' no están integrados: se consultan en el ayuntamiento.</p>';
      var pasos = '<p class="pa-ter-pasos"><a href="planisferio.html?e=' + encodeURIComponent(e.a) + '">Abrir ' + esc(e.n) + ' en el Planisferio</a>. Abajo puedes generar el documento sellado (folio y huella SHA-256) y guardarlo en tu portafolio.</p>';
      var UL = function (b) { return b.length ? b.join('; ') + '.' : 'sin cifras integradas.'; };
      var resto = '<ul class="pa-lista"><li><b>Salud financiera y deuda:</b> ' + UL(b2) + '</li><li><b>Entorno fiscal, predial y patrimonial:</b> ' + UL(b3) + '</li></ul>';
      return { html: lead + '<div class="pa-patri pa-ter">' + eje1 + eje2 + eje3 + '</div>' + cierre + pasos,
        ter: { breve: lead + '<ul class="pa-lista"><li><b>Ambiental (eje rector):</b> ' + UL(b1) + '</li></ul>' + resto + cierre,
          amb: lead + '<div class="pa-patri pa-ter">' + eje1 + '</div>' + resto + cierre },
        fu: fu, ci: ci, tit: TER.tit + ': ' + nom, entera: true, ir: ['planisferio.html?e=' + encodeURIComponent(e.a), e.n + ' en el Planisferio'],
        sug: [m ? '¿Cuánto debe el municipio de ' + m.n + ', ' + m.en + '?' : '¿Cuánto debe ' + e.n + '?'].concat(TER.sug) };
    }

    var AMG = D.amg || null;
    function amgTema(k) { var x = AMG.t[k]; return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug }; }
    function amgResp(t) {
      if (!AMG) return null;
      var ent = /profepa|procuraduria federal de proteccion al ambiente|denuncias? (popular|populares|ambiental|ambientales)\b|justicia ambiental|delitos? (ambiental|ambientales|contra el ambiente)/;
      if (!ent.test(t)) return null;
      if (/tarda|plazo|cuanto tiempo|dias\b|demora/.test(t)) return amgTema('plazos');
      if (/cuadra|errata|87|informe dice|recursos? de revision|legalidad|99 5/.test(t)) return amgTema('cotejo');
      if (/multa|sancion|clausur|fiscalia|fgr|querella|cobr|delito/.test(t)) return amgTema('multas');
      if (/rezago|acumul|procedimiento|pendientes? de resolver|sin resolver/.test(t)) return amgTema('rezago');
      if (/denuncia|queja|resuelv|resolvi|atiend|atendi|conclu|investig|admit|turna/.test(t)) return amgTema('denuncias');
      if (/cuesta|gasta|gasto|ejerci|sueldo|dinero en que/.test(t)) return amgTema('dinero');
      return null;
    }

    /* La base fiscal 2026-2027 (fiscal_temas.py, Ronda 39): la reforma de 2027, la anual, los topes y los mitos del SAT.
       Cada tema llega armado desde docs/fiscal-2027/, con su cita y su chip: aquí no se escribe ninguna cifra. */
    var FIS = D.fis || null;
    /* Ronda 41: si la pregunta trae montos y pide una cuenta (RESICO, IVA de 7 o 16, la anual, qué régimen conviene), la hace
       FiscalCalc con las fórmulas del simulador, aquí en el navegador. La respuesta va con `calc`: sin ficha y sin dictamen, para que
       los montos no viajen en ningún enlace. Si falta un dato indispensable, contesta la regla y dice cuál falta. */
    function fisCalc(q) {
      var FC = window.FiscalCalc, c = FIS && FIS.calc && FC ? FC.responde(FIS.calc, q) : null;
      if (!c) return null;
      if (!c.falta) return c;
      var x = FIS.t[c.tema];
      return { html: '<div class="fc-cab"><p><b>Para hacerte la cuenta me falta un dato:</b> ' + esc(c.falta) + '. Escríbemelo en tu pregunta, o ponlo en el simulador. Mientras, esto dice la regla:</p></div>' + x.h,
        fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug };
    }
    function fisResp(t) {
      if (!FIS || new RegExp(FIS.no).test(t)) return null;
      for (var i = 0; i < FIS.orden.length; i++) {
        var x = FIS.t[FIS.orden[i]];
        if (new RegExp(x.rx).test(t)) return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug };
      }
      return null;
    }

    /* La ley antilavado (pld_simulador.py, Ronda 55): umbrales, multas, estructura y el simulador. Ninguna cifra se escribe aquí. */
    var PLD = D.pld || null;
    function pldResp(t) {
      if (!PLD) return null;
      for (var i = 0; i < PLD.orden.length; i++) {
        var x = PLD.t[PLD.orden[i]];
        if (new RegExp(x.rx).test(t)) return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug, entera: x.entera };
      }
      return null;
    }

    /* El fraude, la pregunta general (fraude.py, Ronda 57): la respuesta completa llega armada desde «El fraude en números».
       Ninguna cifra se escribe aquí. Con un estado o un municipio en la pregunta no entra: eso es de la dimensión penal. */
    var FRA = D.fra || null;
    function fraResp(t) {
      var s = t.trim();
      if (!FRA || estados(t).e.length) return null;
      /* Ronda 97: «¿cuál es el fraude más visto?» pide el tipo más frecuente (los dos que separa la encuesta), no el panorama. */
      var x = FRA.rxf && FRA.t.frecuente && new RegExp(FRA.rxf).test(s) && !new RegExp(FRA.nof).test(s) ? FRA.t.frecuente : null;
      if (!x && (!new RegExp(FRA.rx).test(s) || new RegExp(FRA.no).test(s))) return null;
      x = x || FRA.t.panorama;
      return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug, corto: x.corto, entera: 1 };
    }

    /* Ronda 97 (fundamentos.py): el buscador de artículos y las respuestas de compliance y de requisitos fiscales. Cada artículo
       llega con la cita de su base (la fiscal, la antilavado, el calendario de conservación, el autodiagnóstico y el art. 386 del
       CPF), que ya se cotejó contra el documento guardado con su huella: aquí no se escribe ni una cita, ni un artículo. */
    var FUN = D.fun || null;
    function funTema(t) {
      if (!FUN) return null;
      for (var i = 0; i < FUN.orden.length; i++) {
        var x = FUN.t[FUN.orden[i]];
        if (new RegExp(x.rx).test(t) && !new RegExp(x.no).test(t)) return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug, corto: x.corto, entera: 1 };
      }
      return null;
    }
    var ART_NUM = /\b(?:articulos?|arts?) (\d+)(?: ?o\b)?(?: ([a-z])\b)?(?: (bis|ter|quater|quinquies|sexies|septies)\b)?/;
    var ART_PIDE = /\b(que (dice|establece|preve|prevee|senala|dispone|marca|menciona|contiene|regula|indica)|texto|cita|citame|dime|muestrame|leeme|explicame|de que (trata|habla))\b/;
    var ART_BUSCA = /\b(que|cual|cuales|en que) (articulos?|ley|leyes|fundamento|precepto|disposicion|norma)\b.*\b(fundament|preve|establece|regula|obliga|dice|sanciona|castiga|senala|habla|contempla|aplica)|\bdonde (se preve|se prevee|esta previst|se establece|viene|se regula|lo dice la ley|dice la ley|esta en la ley|se fundamenta|se sanciona)|\b(fundamento|sustento|base) (legal|juridic[oa]) (de|del|para)\b|\ben que (articulo|ley) (esta|viene|se)\b/;
    var ART_STOP = ' articulo articulos fundamenta fundamento fundamentan donde preve prevee previsto prevista cual cuales establece ley leyes legal juridico juridica dice para sobre tiene debe como cuando este esta estan regula obliga sanciona castiga senala habla contempla aplica precepto disposicion norma base sustento viene desde hasta entre quien cada unos unas algun alguna tengo puedo hacer '.split(' ');
    function artLey(t) {
      var hit = null, largo = 0;
      Object.keys(FUN.ley).forEach(function (sig) {
        FUN.ley[sig].al.forEach(function (a) { if (a.length > largo && t.indexOf(' ' + a + ' ') >= 0) { hit = sig; largo = a.length; } });
      });
      return hit;
    }
    function artDe(n, en) { return (/^(Ley|Constituci)/.test(n) ? (en ? 'en la ' : 'de la ') : (en ? 'en el ' : 'del ')) + n; }
    function artNom(a) { return a.replace(/^Arts\./, 'artículos').replace(/^Art\./, 'artículo'); }
    function artBloque(x) {
      var L = FUN.ley[x[0]];
      return '<div class="pd-tiempo"><p><b>' + esc(L.n) + ', ' + esc(artNom(x[1])) + '</b> <span class="est-chip est-oficial">oficial</span></p>' +
        '<p>' + esc(x[3]) + '</p><p class="fis-cita">«' + esc(x[4]) + '»</p>' +
        '<p class="pa-chico"><a href="' + esc(L.url) + '" target="_blank" rel="noopener noreferrer">Ver el documento oficial (' + esc(L.pub) + ') ↗</a> · ' +
        '<a href="' + esc(x[5][0]) + '">Abrir ' + esc(x[5][1]) + ' ➔</a></p></div>';
    }
    function artFu(lista) {
      var vistos = {};
      return lista.filter(function (x) { var k = x[0] + x[1]; if (vistos[k]) return false; vistos[k] = 1; return true; }).map(function (x) {
        var L = FUN.ley[x[0]];
        return { que: x[3], e: 'oficial', fu: { tx: L.n + ', ' + artNom(x[1]) + ' (' + L.pub + ')', url: L.url } };
      });
    }
    function artResp(t) {
      if (!FUN || !FUN.a) return null;
      var m = ART_NUM.exec(t), sig = artLey(t), TOPE = 6, lista, h;
      if (m && (sig || ART_PIDE.test(t))) {
        var k0 = m[1] + (m[2] ? '-' + m[2] : '') + (m[3] ? ' ' + m[3] : ''), k1 = m[1] + (m[3] ? ' ' + m[3] : '');
        var de = function (k) { return FUN.a.filter(function (x) { return (!sig || x[0] === sig) && x[2].indexOf(k) >= 0; }); };
        lista = de(k0);
        var k = k0;
        if (!lista.length && k1 !== k0) { lista = de(k1); k = k1; }
        /* El artículo 17 de la ley antilavado, entero, es el mapa de las Actividades Vulnerables. */
        var fr = /\bfraccion ([ivxlc]+)\b( bis\b)?/.exec(t);
        if (lista.length && lista[0][0] === 'LFPIORPI' && k === '17' && !fr && PLD && PLD.t.sectores) {
          var z = PLD.t.sectores;
          return { html: z.h, fu: z.fu, ci: z.ci || [], tit: z.tit, ir: z.ir, sug: z.sug, entera: 1 };
        }
        if (fr) {
          var rx = new RegExp('fracci[oó]n ' + fr[1].toUpperCase() + (fr[2] ? ' Bis' : '') + '(?![A-Za-z]| Bis)'), conF = lista.filter(function (x) { return rx.test(x[1]); });
          if (conF.length) lista = conF;
        }
        var kTx = k.toUpperCase().replace(/ (BIS|TER|QUATER|QUINQUIES|SEXIES|SEPTIES)$/, function (y) { return ' ' + y.charAt(1) + y.slice(2).toLowerCase(); });
        if (!lista.length) {
          if (!sig) return null;
          /* Ronda 98B: «la pena por lavado de dinero (art. 400 Bis)» nombra un tema, no esa ley: si la pregunta tiene su respuesta de despacho, contesta ella. */
          if (funTema(t)) return null;
          var L0 = FUN.ley[sig], tengo = [];
          FUN.a.forEach(function (x) { if (x[0] === sig) x[2].forEach(function (y) { if (tengo.indexOf(y) < 0) tengo.push(y); }); });
          var pag0 = FUN.a.filter(function (x) { return x[0] === sig; })[0][5];
          return { html: '<p><b>El artículo ' + esc(kTx) + ' ' + esc(artDe(L0.n)) + ' todavía no está cotejado con su cita en la base de la plataforma</b>, así que no te lo cito de memoria.</p>' +
            '<p>De esa ley sí tengo, con su cita textual, estos artículos: ' + tengo.slice(0, 24).map(function (y) { return esc(y.toUpperCase().replace(/ (BIS|TER)$/, function (w) { return ' ' + w.charAt(1) + w.slice(2).toLowerCase(); })); }).join(', ') + '.</p>' +
            '<p>El texto vigente completo está en <a href="' + esc(L0.url) + '" target="_blank" rel="noopener noreferrer">el documento oficial (' + esc(L0.pub) + ') ↗</a>.</p><p class="pa-chico">' + esc(FUN.aviso) + '</p>',
            fu: [{ que: L0.n, e: 'oficial', fu: { tx: L0.n + ' (' + L0.pub + ')', url: L0.url } }], ci: [], tit: 'Artículo ' + kTx + ' · ' + sig, ir: pag0, sug: FUN.sug || [], entera: 1 };
        }
        var leyes = lista.map(function (x) { return x[0]; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
        h = '<p><b>Artículo ' + esc(kTx) + (leyes.length === 1 ? ' ' + esc(artDe(FUN.ley[leyes[0]].n)) : '') + '.</b> Esto es lo que la plataforma tiene cotejado de ese artículo, palabra por palabra contra el documento oficial' +
          (leyes.length > 1 ? ' (aparece en más de una ley: dime cuál si buscas una sola)' : '') + ':</p>' +
          lista.slice(0, TOPE).map(artBloque).join('') +
          (lista.length > TOPE ? '<p class="pa-chico">La base trae más partes de este artículo: pregunta por su fracción (por ejemplo, «fracción IV») o ábrelas en la herramienta.</p>' : '') +
          '<p class="pa-chico">Solo se cita lo que ya está cotejado; el artículo completo se lee en el documento oficial. ' + esc(FUN.aviso) + '</p>';
        return { html: h, fu: artFu(lista.slice(0, TOPE)), ci: [], tit: 'Artículo ' + kTx + (leyes.length === 1 ? ' · ' + leyes[0] : ''), ir: lista[0][5], sug: FUN.sug || [], entera: 1 };
      }
      if (!ART_BUSCA.test(t)) return null;
      /* «¿Qué artículo fundamenta…?»: se busca por las palabras de la pregunta en lo que cada artículo regula y en su cita. */
      var pal = t.trim().split(' ').filter(function (w) { return w.length >= 4 && ART_STOP.indexOf(w) < 0; }).map(function (w) { return w.slice(0, 6); })
        .filter(function (w, i, a) { return a.indexOf(w) === i; });
      if (sig) FUN.ley[sig].al.forEach(function (a) { a.split(' ').forEach(function (w) { var j = pal.indexOf(w.slice(0, 6)); if (j >= 0) pal.splice(j, 1); }); });
      if (!pal.length) return null;
      var pts = [];
      FUN.a.forEach(function (x, i) {
        if (sig && x[0] !== sig) return;
        if (!x._q) { x._q = plano(x[3]); x._c = plano(x[4]); }
        var n = 0, p = 0;
        pal.forEach(function (w) { var enQ = x._q.indexOf(' ' + w) >= 0, enC = x._c.indexOf(' ' + w) >= 0; if (enQ || enC) n++; p += (enQ ? 2 : 0) + (enC ? 1 : 0); });
        if (n >= Math.max(pal.length > 1 ? 2 : 1, Math.ceil(pal.length * 0.6)) && p >= 2) pts.push([p, -i, x]);
      });
      if (!pts.length) return null;
      pts.sort(function (a, b) { return b[0] - a[0] || b[1] - a[1]; });
      lista = pts.slice(0, 3).map(function (y) { return y[2]; });
      h = '<p><b>El fundamento está ' + esc(artDe(FUN.ley[lista[0][0]].n, 1)) + ', ' + esc(artNom(lista[0][1])) + '.</b> ' +
        (lista.length > 1 ? 'Te pongo también lo más cercano que la plataforma tiene cotejado, cada uno con su cita:' : 'Así lo dice, palabra por palabra:') + '</p>' +
        lista.map(artBloque).join('') + '<p class="pa-chico">Busqué entre los artículos que la plataforma ya cotejó contra su documento oficial; si el que necesitas no está, no lo cito de memoria. ' + esc(FUN.aviso) + '</p>';
      return { html: h, fu: artFu(lista), ci: [], tit: 'Fundamento legal: ' + lista[0][0] + ', ' + artNom(lista[0][1]), ir: lista[0][5], sug: FUN.sug || [], entera: 1 };
    }

    /* Ronda 59: la respuesta de despacho de los temas troncales (troncales.py): la deuda, el presupuesto, los contratistas y la
       lista 69-B, la salud y la educación. La pregunta amplia abre con sus cifras clave en vez de una ficha de un renglón.
       Ninguna cifra se escribe aquí. Con un estado o un municipio en la pregunta no entra: eso tiene su ficha. */
    var TRO = D.tro || null;
    function troResp(t) {
      var s = t.trim();
      if (!TRO || new RegExp(TRO.no).test(s) || estados(t).e.length) return null;
      for (var i = 0; i < TRO.orden.length; i++) {
        var x = TRO.t[TRO.orden[i]];
        if (new RegExp(x.rx).test(s)) return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug, corto: x.corto, toca: x.toca, entera: 1 };
      }
      return null;
    }

    /* El padrón del SAT, las donatarias y las asociaciones religiosas (padron_sat.py, 19-11-2026). */
    var PAD = D.pad || null;
    function padTema(k) { var x = PAD.t[k]; return { html: x.h, fu: x.fu, ci: x.ci || [], tit: x.tit, ir: x.ir, sug: x.sug }; }
    var PAD_QUIEN = /contribuyentes?|padron (del sat|de contribuyentes|fiscal)|inscritos? en el (sat|rfc)|registrad[oa]s? (en|ante) el sat|rfc activos?|personas? (morales?|juridicas?|fisicas?)|asalariados?|empresas? (registradas|inscritas)/;
    var PAD_CUANTO = /cuant[oa]s|numero de|cantidad de|\bhay\b|registrad|inscrit|padron|crec|por regimen|por estado|por sector|cada regimen/;
    function padEstado(e) {
      var v = PAD.ent[e.a];
      if (!v) return null;
      var x = PAD.t.estados;
      var h = '<p>En ' + esc(PAD.corte) + ', <b>' + n(v[0]) + ' contribuyentes activos</b> tenían su domicilio fiscal en <b>' + esc(e.n) + '</b>' +
        (v[1] != null ? ', y en ' + PAD.danio + ' el SAT autorizó a <b>' + n(v[1]) + ' donatarias</b> con domicilio ahí' : '') + '.</p>' +
        '<p class="pa-chico">El SAT cuenta a cada contribuyente donde tiene su domicilio fiscal, no donde trabaja o vende: una empresa que opera en todo el país cuenta solo en un estado.</p>';
      var fu = [{ que: 'Contribuyentes activos por entidad federativa, ' + PAD.corte, e: 'oficial', fu: PAD.fe }];
      if (v[1] != null) fu.push({ que: 'Donatarias autorizadas por entidad federativa, ' + PAD.danio, e: 'oficial', fu: PAD.fd });
      return { html: h, fu: fu, tit: 'El padrón del SAT en ' + e.n, ir: x.ir, sug: x.sug,
        ci: [{ v: n(v[0]), etq: 'contribuyentes activos en ' + e.n, e: 'oficial' }].concat(v[1] != null ? [{ v: n(v[1]), etq: 'donatarias autorizadas', e: 'oficial' }] : []) };
    }
    function padResp(t) {
      if (!PAD) return null;
      if (/69 ?b|efos|lista negra|incumplid|no localizad|por contribuyente|cada contribuyente|reloj|cuanto (paga|pago|aporta)|me retienen/.test(t)) return null;
      var religiosas = /asociaciones? religios|iglesias? (registradas|hay)|cuantas iglesias/.test(t);
      var donat = /donatari|donativos? deducibles?|recibos? deducibles?/.test(t);
      var nolucro = /sin fines de lucro|no lucrativ|fines no lucrativos/.test(t);
      if (religiosas) return padTema('religiosas');
      var sEs = estados(t).e;
      if (donat && /cuant|hay|autorizad|registrad|revoc|pierden|tipo|padron|lista/.test(t)) return sEs.length === 1 ? padEstado(sEs[0]) : padTema('donatarias');
      if (nolucro && PAD_CUANTO.test(t)) return padTema('nolucrativas');
      if (!PAD_QUIEN.test(t) && !/\bresico\b|regimen(es)? fiscal/.test(t)) return null;
      if (!PAD_CUANTO.test(t)) return null;
      if (sEs.length === 1) return padEstado(sEs[0]);
      if (/enajenacion|enajenan|venta de bienes/.test(t)) return padTema('enajenacion');
      if (/regimen|resico|plataformas?|arrendamiento|sueldos y salarios|dividendos|intereses/.test(t)) return padTema('regimenes');
      if (/sector|actividad economica|a que se dedican/.test(t)) return padTema('sectores');
      if (/(que|cual) estados?|cada estado|por estado|por entidad|los estados/.test(t)) return padTema('estados');
      if (/crec|desde 2010|evolucion|historic|cada ano|aumento/.test(t)) return padTema('serie');
      if (/morales?|juridicas?|fisicas?|tipos?|grandes contribuyentes/.test(t)) return padTema('tipos');
      return padTema('cuantos');
    }

    /* La memoria de promesas (promesas.py, 01-11-2026): lo que se anunció, seguido hasta el Presupuesto, la Cuenta Pública y la ASF. */
    var PROM = D.prom || null;
    function promUna(p) {
      var NOM = {}, ICO = {};
      PROM.etapas.forEach(function (e) { ICO[e[0]] = e[1]; NOM[e[0]] = e[2]; });
      var fu = [], ci = [];
      var h = '<p><b>' + esc(p.tit) + '.</b> Quién lo dijo: ' + esc(p.quien) + '.</p><ul class="pa-prom">' + p.etapas.map(function (x) {
        fu.push({ que: NOM[x.et] + (x.fecha ? ' (' + x.fecha + ')' : ''), e: x.e, fu: { tx: x.fu, url: x.url } });
        if (x.e !== 'pendiente') ci.push({ v: x.cifra, etq: NOM[x.et] + (x.fecha ? ', ' + x.fecha : ''), e: x.e });
        return '<li>' + ICO[x.et] + ' <b>' + esc(NOM[x.et]) + '</b>' + (x.fecha ? ' · ' + esc(x.fecha) : '') + ': <b>' + esc(x.cifra) + '</b> ' + chip(x.e, x.pend) + '. ' + esc(x.tx) + '</li>';
      }).join('') + '</ul>';
      var c = p.cambio;
      h += '<p><b>Lo que cambió:</b> ' + esc(c.tx) + ' ' + chip(c.e) + (c.pend ? ' ' + chip('pendiente', c.pend) : '') + '</p><p class="pa-chico">Operación: ' + esc(c.op) + '. Una promesa es «oficial» porque consta que se dijo, no porque se haya gastado.</p>' +
        '<p><b>Lo que sigue:</b> ' + esc(p.sigue) + '</p>';
      fu.push({ que: 'Lo que cambió', e: c.e, op: c.op });
      return { html: h, fu: fu, ci: ci, tit: 'Memoria de promesas: ' + p.tit, ir: [PROM.pag.replace('#promesas', '#promesa-' + p.id), 'la memoria de promesas'],
        sug: ['¿Qué otras promesas sigues?', '¿Qué es un punto ciego?'] };
    }
    function promResp(t) {
      if (!PROM) return null;
      var pide = /promet|promesa|cumpli|cumplen|cumplio|llego el dinero|cambio la cifra/.test(t);
      if (!pide) return null;
      var una = PROM.p.filter(function (p) { return p.temas.some(function (w) { return t.indexOf(w) >= 0; }); })[0];
      if (una) return promUna(una);
      if (!/memoria de promesas|que (otras )?promesas|promesas (del gobierno|de gasto|que sigues|sigues)|lo que (han )?prometido|que (han )?prometido|lo que prometieron/.test(t)) return null;
      return { html: '<p>La <b>memoria de promesas</b> guarda cada cifra que anuncia un gobierno, con su fecha y su documento, y la sigue por cuatro etapas: ' +
          PROM.etapas.map(function (e) { return e[1] + ' ' + esc(e[2]); }).join(' → ') + '. Así se ve cuándo cambia o nunca llega. Por ahora sigo estas:</p><ul class="pa-prom">' +
          PROM.p.map(function (p) { return '<li>' + p.ico + ' <a href="' + esc(PROM.pag.replace('#promesas', '#promesa-' + p.id)) + '">' + esc(p.tit) + '</a>. ' + esc(p.cambio.tx) + '</li>'; }).join('') +
          '</ul><p class="pa-chico">Las mismas reglas para todos los gobiernos: lo que todavía no tiene documento va pendiente, con su ficha.</p>',
        fu: [], tit: 'La memoria de promesas', ir: [PROM.pag, 'la memoria de promesas'],
        sug: PROM.p.map(function (p) { return '¿Qué pasó con lo que prometieron de ' + p.temas[0] + '?'; }).slice(0, 3) };
    }

    /* ---------- La lectura de una nota que el usuario pega (pedido del autor, 07-11-2026) ----------
       «No agarra el sentido de la información que debe interpretar»: una nota completa (texto, con o sin liga) ya no se
       empata con la columna que comparta una palabra. Se lee: lo que afirma y sus cifras, si ya la cotejamos, si toca una
       promesa que seguimos (y cuánto de lo prometido llega), sus puntos ciegos y lo que sigue. */
    var LIGAS = /https?:\/\/[^\s<>"']+/gi;
    function sinLiga(q) { return String(q || '').replace(LIGAS, ' ').replace(/\s+/g, ' ').trim(); }
    function esNota(q) {
      var tx = sinLiga(q), con = LIGAS.test(q);
      LIGAS.lastIndex = 0;
      if (/^\s*[¿?]/.test(tx) && tx.length < 220) return false;
      var frases = tx.split(/[.!?\n]+/).filter(function (s) { return s.trim().length > 25; }).length;
      return (tx.length >= 140 && frases >= 2) || (con && tx.length >= 60);
    }
    /* El orden importa: «Comisión de Presupuesto y Cuenta Pública» no habla de lo gastado. */
    var ETAPA_PAL = [['presupuesto', /presupuesto de egresos|\bpef\b|dictamen|reasign|etiquetad|partida/],
      ['asf', /auditoria superior|\basf\b|pliego|por aclarar/], ['gasto', /cuenta publica 20\d\d|ejercid|se gasto|gastaron|pagad/]];
    var CIEGO_LEAD = { promesa: 'es un anuncio, todavía no un gasto', 'en-lo-general': 'todavía no es definitivo',
      condicional: 'lo supone, no lo afirma', juicio: 'trae adjetivos que juzgan antes de probar', quien: 'no dice qué documento lo sostiene' };
    function millones(v) { return '$' + Math.round(v).toLocaleString('es-MX') + ' millones'; }
    function promesaDe(t) {
      if (!PROM) return null;
      return PROM.p.filter(function (p) {
        return p.temas.some(function (w) { return t.indexOf(w) >= 0; }) ||
          (p.temas_y || []).some(function (par) { return par.every(function (w) { return t.indexOf(w) >= 0; }); });
      })[0] || null;
    }
    function lectura(q, col) {
      var tx = sinLiga(q), t = plano(tx), url = (String(q).match(LIGAS) || [])[0];
      LIGAS.lastIndex = 0;
      var ext = VER ? VER.analiza({ texto: tx, titulo: '' }) : { cifras: [] }, fu = [], partes = [], lead = [];
      var NOM = {}, ICO = {};
      if (PROM) PROM.etapas.forEach(function (e) { ICO[e[0]] = e[1]; NOM[e[0]] = e[2]; });
      /* 1. Lo que afirma. */
      var vistas = {}, cif = ext.cifras.filter(function (c) {
        var k = c.mdp ? 'm' + c.mdp : c.bruto;
        if (!c.bruto || vistas[k]) return false;
        vistas[k] = 1;
        return true;
      }).slice(0, 4);
      if (cif.length) partes.push('<p class="pa-rep-s">🧾 Lo que afirma, en cifras</p><ul class="pa-lista">' + cif.map(function (c) {
        var o = c.v && c.v.tipo !== 'gris' && VER.porId[c.sel];
        if (o) fu.push({ que: o.n, e: o.e, fu: { tx: o.f || 'documento', url: o.u } });
        return '<li>«' + esc(c.bruto) + '»: ' + (o ? VEMO[c.v.tipo] + ' <b>' + esc(c.v.tit) + '</b> (el documento dice ' + esc(VER.fmt(o.v)) + ', ' + esc(o.n) + ').'
          : 'todavía no tengo un documento con qué compararla; no cuenta como falsa.') + '</li>';
      }).join('') + '</ul>');
      /* 2. Lo que ya seguimos: la memoria de promesas. */
      var p = promesaDe(t);
      if (p) {
        var et = (ETAPA_PAL.filter(function (x) { return x[1].test(t); })[0] || [])[0], st = et && p.etapas.filter(function (x) { return x.et === et; })[0];
        var dicho = cif.filter(function (c) { return c.mdp && !c.dolar; })[0], h = '';
        h += '<p class="pa-rep-s">📣 Esto ya lo seguimos: la memoria de promesas</p><p><b>' + esc(p.tit) + '.</b> La última promesa: <b>' + esc(millones(p.prometido)) + '</b> ' + chip('oficial') + '.</p>';
        if (dicho && p.prometido) {
          var pct = dicho.mdp / p.prometido * 100;
          h += '<p>Lo que dice tu nota, <b>«' + esc(dicho.bruto) + '»</b>, es el <b>' + pct.toLocaleString('es-MX', { maximumFractionDigits: 1 }) + ' %</b> de lo prometido' +
            (dicho.mdp < p.prometido ? '; faltarían <b>' + esc(millones(p.prometido - dicho.mdp)) + '</b>' : '') + ' (cuenta con la cifra de la nota: ' +
            dicho.mdp.toLocaleString('es-MX') + ' ÷ ' + p.prometido.toLocaleString('es-MX') + ' × 100).</p>';
          lead.push('«' + dicho.bruto + '» es el ' + pct.toLocaleString('es-MX', { maximumFractionDigits: 1 }) + ' % de lo que se prometió');
        }
        if (st) {
          h += '<p>Para seguir el dinero, esto es la etapa <b>' + ICO[st.et] + ' ' + esc(NOM[st.et]) + '</b>' + (st.fecha ? ' (' + esc(st.fecha) + ')' : '') + ' ' + chip(st.e, st.pend) + '. ' + esc(st.tx) + '</p>';
          if (st.e === 'pendiente' && et === 'presupuesto') lead.push('todavía no es definitivo');
        }
        h += '<p><b>Lo que sigue:</b> ' + esc(p.sigue) + ' <a href="' + esc(PROM.pag.replace('#promesas', '#promesa-' + p.id)) + '">Ver la promesa completa ➔</a></p>';
        partes.push(h);
        fu.push({ que: 'Memoria de promesas: ' + p.tit, e: 'oficial', fu: { tx: p.etapas[0].fu, url: p.etapas[0].url } });
      }
      /* 3. Si ya la cotejamos. */
      if (col && col.html) partes.push('<p class="pa-rep-s">🔍 Ya la cotejamos, afirmación por afirmación</p>' + col.html.replace(/<details class="pa-dedonde">[\s\S]*$/, ''));
      /* 4. Los puntos ciegos. Si la nota no toca nada que sigamos, la frase central sale de ellos. */
      var pc = ciegosDe(tx);
      (VER && VER.ciegos ? VER.ciegos({ texto: tx }) : []).forEach(function (x) {
        var l = CIEGO_LEAD[x.r.id];
        if (l && lead.length < 2 && lead.indexOf(l) < 0) lead.push(l);
      });
      if (pc) partes.push(pc);
      var nada = !p && !(col && col.html) && !fu.length;
      if (nada) partes.push('<p>Todavía no tengo un documento con qué cotejar esta nota, ni la tengo en seguimiento. No te digo que sea falsa: te digo qué preguntarle (arriba) y cómo seguirla.</p>' +
        '<p><a class="pa-boton" href="comunidad-tema.html" data-puerta="tema">💡 Propónnosla para cotejarla</a>' +
        (url ? ' <a class="pa-boton" href="' + esc(D.nota.pagina + '?liga=' + encodeURIComponent(url)) + '">🔎 Leerla completa con el verificador</a>' : '') + '</p>');
      if (!pc && !p && !col) partes.push('<p class="pa-chico">No encontré puntos ciegos por las palabras; eso no quiere decir que no los tenga.</p>');
      var h0 = '<p>📋 <b>Leí tu nota.</b> Esto es lo que encuentro' + (lead.length ? ': <b>' + esc(lead.join(', y ')) + '</b>.' : '.') + '</p>';
      return { html: h0 + partes.join(''), fu: fu, ci: [], tit: 'Lectura de una nota: ' + tx.slice(0, 80), lect: 1, lead: lead,
        ir: col && col.ir ? col.ir : p ? [PROM.pag.replace('#promesas', '#promesa-' + p.id), 'la memoria de promesas'] : [D.nota.pagina, 'el verificador de notas'],
        sug: ['¿Qué es un punto ciego?', '¿Qué es la memoria de promesas?'] };
    }

    function lista69(t) {
      var pag = B.fichas.filter(function (f) { return f.t === 'pagina' && f.ir && f.ir[0] === 'herramienta-inspector-efos.html'; })[0];
      var d = (DT.desc || []).filter(function (x) { return /69-B/.test(x.n); })[0];
      return { html: '<p>La <b>lista 69-B</b> es el listado que publica el SAT de contribuyentes que facturaron operaciones que no existieron (las llamadas «empresas fantasma» o EFOS), según el artículo 69-B del Código Fiscal de la Federación. ' +
          'Cada uno aparece como presunto, definitivo, desvirtuado o con sentencia favorable.</p><p><b>Estar en la lista no es una condena penal.</b> Puedes buscar a un proveedor en <a href="herramienta-inspector-efos.html">Lista negra del SAT</a> y descargar la lista completa en <a href="datos-descargas.html">Datos abiertos</a>.</p>',
        fu: d ? [{ que: 'Lista 69-B', e: 'oficial', fu: { tx: d.fu } }] : [], tit: 'La lista 69-B del SAT', ficha: pag, ir: ['herramienta-inspector-efos.html', 'Lista negra del SAT'],
        sug: ['¿Dónde descargo los datos?', '¿Qué es un pliego de observaciones?'] };
    }

    /* ---------- ¿Es cierto que…? El verificador de cifras (verificador.js) ---------- */
    var VER = window.AuditorVerifica && D.nota ? window.AuditorVerifica(D.nota) : null;
    var PIDE_VER = /^\s*(es cierto|es verdad|sera cierto|sera verdad|neta que|en serio que|dicen que|verifica|verificame|verificar|checa|checame|confirma|confirmame|desmiente|lei que|vi que|escuche que|me dijeron que|me contaron que|segun|es falso|es mentira|fake)\b/;
    var LIGA = /https?:\/\/[^\s]+\.[^\s]+/i;
    var VEMO = { verde: '✅', ambar: '⚠️', rojo: '❌' };
    /* La cifra que trae una afirmación, en pesos (o en %). */
    function cifraDicha(t) {
      var re = /(\$\s*)?(\d[\d,]*(?:\.\d+)?)\s*(billones|billon|mil millones|millones|millon|mdp|mil pesos|mil|pesos|%|por ciento)?/g, m, mejor = null;
      while ((m = re.exec(t))) {
        var u = m[3] || '', num = m[2].replace(/,/g, '');
        if (!u && !m[1]) continue;
        if (/^(19|20)\d\d$/.test(num) && !m[1] && u !== 'pesos') continue;
        var f = /^billon/.test(u) ? 1e12 : u === 'mil millones' ? 1e9 : /^millon|mdp/.test(u) ? 1e6 : /^mil/.test(u) ? 1e3 : 1;
        var dec = (num.split('.')[1] || '').length, antes = t.slice(Math.max(0, m.index - 26), m.index);
        var q = /(mas|cerca|alrededor|casi|aproximadamente|unos|menos|hasta|superior a|inferior a)( de)?\s*$/.exec(antes);
        mejor = { v: parseFloat(num) * f, pct: u === '%' || u === 'por ciento', tol: 0.5 * Math.pow(10, -dec) * f, bruto: m[0].trim(), calif: q ? q[1] : '' };
        break;
      }
      return mejor;
    }
    /* El mismo criterio de «Contrasta una nota» (verificador.js, juzga). */
    function juzgaDicho(c, val) {
      var ref = val.u === 'mdp' ? val.v * 1e6 : val.v, dicho = c.v;
      if (val.u === 'pct' !== c.pct) return null;
      if (val.min != null && val.min !== val.v && dicho >= val.min * 0.99 && dicho <= val.v * 1.01) return { tipo: 'verde', tit: 'Coincide con el documento', porque: 'Está dentro del rango oficial.' };
      var dif = dicho - ref, pct = ref ? dif / ref * 100 : 0, r = ref ? dicho / ref : 0, aprox = /cerca|alrededor|casi|aproximadamente|unos/.test(c.calif);
      var pt = function (x) { return Math.abs(x).toLocaleString('es-MX', { maximumFractionDigits: 1 }) + ' %'; };
      if ((Math.abs(dif) <= c.tol && Math.abs(pct) <= 10) || Math.abs(pct) <= 1) return { tipo: 'verde', tit: 'Coincide con el documento', porque: Math.abs(pct) <= 0.05 ? 'Es la misma cifra.' : 'Es un redondeo correcto (diferencia de ' + pt(pct) + ').' };
      if (/mas|superior/.test(c.calif) && ref >= dicho && ref <= dicho * 1.5) return { tipo: 'verde', tit: 'Coincide: dices «más de»', porque: 'El dato oficial sí es mayor.' };
      if (/menos|inferior|hasta/.test(c.calif) && ref <= dicho && ref >= dicho / 1.5) return { tipo: 'verde', tit: 'Coincide: pones un tope', porque: 'El dato oficial no lo rebasa.' };
      if (aprox && Math.abs(pct) <= 10) return { tipo: 'verde', tit: 'Coincide como aproximación', porque: 'Se aleja ' + pt(pct) + ' del dato oficial.' };
      if (!c.pct && (Math.abs(r / 1000 - 1) < 0.05 || Math.abs(r * 1000 - 1) < 0.05)) return { tipo: 'rojo', tit: 'Error de unidades: mil veces ' + (r > 1 ? 'más' : 'menos'), porque: 'Parece una confusión entre millones y miles de millones (o el «billion» del inglés).' };
      if (Math.abs(dif) <= c.tol) return { tipo: 'ambar', tit: 'Redondeo demasiado grueso', porque: 'Redondear así es válido, pero se aleja ' + pt(pct) + ' del dato oficial.' };
      if (Math.abs(pct) <= 10) return { tipo: 'ambar', tit: 'Se acerca, pero no es la misma cifra', porque: 'Se aleja ' + pt(pct) + '. Suele ser otro año, otra etapa (aprobado contra ejercido) o un redondeo grueso.' };
      return { tipo: 'rojo', tit: 'No coincide con el documento', porque: 'Lo que dices es ' + pt(pct) + (dif > 0 ? ' mayor' : ' menor') + ' que el dato oficial.' };
    }
    /* Antes de calificar: ¿la cifra que dices y el dato oficial miden lo mismo? (01-11-2026)
       «3 mil millones sin deuda para hospitales» no se compara contra toda la deuda del país:
       si lo que dices niega el tema («sin deuda») o tiene un destino que el dato no trae
       («para hospitales»), no hay veredicto. Devuelve el porqué, o '' si sí se puede juzgar. */
    var NIEGA = /^(sin|no|ni|libre de|libres de|fuera de)$/;
    function otroConcepto(claim, dentro) {
      var c = plano(claim), tit = plano(dentro.tit || ''), todo = tit + ' ' + plano(String(dentro.html || '').replace(/<[^>]+>/g, ' '));
      var pal = c.split(/[^a-z0-9]+/), comp = [], neg = [];
      pal.forEach(function (w, i) {
        if (w.length < 4 || tit.indexOf(w.slice(0, 5)) < 0) return;
        comp.push(w);
        if (NIEGA.test(pal[i - 1] || '') || NIEGA.test((pal[i - 2] || '') + ' ' + (pal[i - 1] || ''))) neg.push(w);
      });
      if (neg.length && neg.length === comp.length) return 'Dices «' + neg.map(function (w) { return 'sin ' + w; })[0] + '»: tu cifra no es ' + neg[0] + ', y el dato que tengo sí lo es.';
      var m = /(^| )(para|destinad[oa]s? a|dirigid[oa]s? a|etiquetad[oa]s? (para|a))( el| la| los| las| un| una| su| sus)? ([a-z]{4,})/.exec(c);
      if (m && todo.indexOf(m[5].slice(0, 5)) < 0) return 'Tu cifra es para «' + m[5] + '», y el dato que tengo es «' + (dentro.tit || 'otro concepto') + '»: no miden lo mismo.';
      return '';
    }
    /* Los puntos ciegos de lo que dices (puntos_ciegos.py): preguntas, no veredicto. */
    function ciegosDe(claim) {
      var pc = VER && VER.ciegos ? VER.ciegos({ texto: claim }) : [];
      if (!pc.length) return '';
      return '<div class="pa-ciegos"><p><b>🔦 Puntos ciegos:</b> antes de creerlo, pregunta esto.</p><ul class="pa-lista">' +
        pc.slice(0, 4).map(function (x) { return '<li><b>' + esc(x.r.n) + '</b> («' + esc(x.frase) + '»). ' + esc(x.r.pr) + '</li>'; }).join('') +
        '</ul><p class="pa-chico">Los encuentro por las palabras y no califican lo que dices. <a href="' + esc(D.nota.ciegos_pag || 'noticias-verifica.html#puntos-ciegos') + '">Qué es un punto ciego</a>.</p></div>';
    }
    function verifica(q, t) {
      vClaim = '';
      var r0 = verifica0(q, t), pc = vClaim && r0 && r0.html ? ciegosDe(vClaim) : '';
      if (pc) r0.html = r0.html.replace(/(<details class="pa-dedonde">|$)/, function (m) { return pc + m; });
      return r0;
    }
    var vClaim = '';
    function verifica0(q, t) {
      var url = (LIGA.exec(q) || [])[0];
      if (url) return { html: '<p>Para revisar una nota completa, la leo con el verificador de notas: encuentra cada cifra en pesos, la empata con su documento oficial y te da un veredicto con semáforo.</p>' +
          '<p><a class="pa-boton pa-primario" href="' + esc(D.nota.pagina + '?liga=' + encodeURIComponent(url)) + '">🔎 Verificar esta nota</a></p>' +
          '<p class="pa-chico">Si solo quieres revisar un dato, pégame la frase: «¿es cierto que…?».</p>', fu: [], tit: '', plat: 1 };
      var claim = q.replace(/^\s*[¿¡]?\s*/, '').replace(/^(es cierto|es verdad|sera cierto|sera verdad|neta|en serio|dicen|verifica(me)?|verificar|checa(me)?|confirma(me)?|desmiente|le[ií]|vi|escuch[eé]|me dijeron|me contaron|seg[uú]n|es falso|es mentira|fake)\s*(que|si|lo de|esto|esta)?\s*[:,]?\s*/i, '').replace(/[?¿]/g, '').trim();
      vClaim = claim;
      var ext = VER ? VER.analiza({ texto: claim, titulo: '' }) : { cifras: [] }, r = VER ? VER.conjunto(ext) : null;
      var juzgadas = ext.cifras.filter(function (c) { return c.v && c.v.tipo !== 'gris'; });
      if (juzgadas.length) {
        var fu = [], ci = [];
        var h = '<p>' + (r.clase === 'in-v-verde' ? '✅' : r.clase === 'in-v-ambar' ? '⚠️' : '❌') + ' <b>' + esc(r.tit.replace('de la nota', 'de lo que dices').replace('Las cifras', 'Las cifras')) + '.</b></p><ul class="pa-lista">' +
          juzgadas.map(function (c) {
            var o = VER.porId[c.sel];
            fu.push({ que: o.n, e: o.e, fu: { tx: o.f || 'documento', url: o.u } });
            ci.push({ v: VER.fmt(o.v), etq: o.n + (o.a ? ' (' + o.a + ')' : ''), e: o.e });
            return '<li>' + VEMO[c.v.tipo] + ' <b>' + esc(c.v.tit) + '.</b> Tú dices «' + esc(c.bruto) + '»; el documento dice <b>' + esc(VER.fmt(o.v)) + '</b> (' + esc(o.n) + (o.a ? ', ' + esc(o.a) : '') + '). ' + esc(corto(c.v.porque.replace(/La nota/g, 'Tu cifra').replace(/la nota/g, 'tu cifra'), 260)) + '</li>';
          }).join('') + '</ul>';
        var sin = ext.cifras.length - juzgadas.length;
        if (sin) h += '<p class="pa-chico">' + sin + ' cifra' + (sin > 1 ? 's' : '') + ' no tuvo con qué documento contrastarse: queda sin calificar, no cuenta como falsa.</p>';
        /* Ronda 32, entrega C (Temporada): tras el veredicto, lo que se revisó, lo que un cotejo de cifras no cubre y qué sigue. */
        h += tiempos(fu, [
          ['Lo que la nota afirma sin cifra', 'Causas, intenciones y adjetivos no se cotejan: aquí solo se contrastan cifras contra su documento.'],
          ['Una cifra sin documento integrado', 'Queda sin calificar y no cuenta como falsa: puede constar en un documento que todavía no integramos.'],
          ['La nota completa', 'Pega su liga en <a href="' + esc(D.nota.pagina) + '">Contrasta una nota ➔</a>: lee cada cifra de la nota y dice sus puntos ciegos.']
        ], [
          '<b>¿Es una promesa de gasto?</b> Síguela del anuncio al Presupuesto, la Cuenta Pública y la ASF en <a href="noticias-seguimiento.html#promesas">la memoria de promesas ➔</a>',
          '<b>¿Cubres una campaña?</b> El cotejo de cada cifra para tu redacción es la <a href="servicio-temporada.html">Licencia de temporada ➔</a>'
        ]);
        fu.push({ que: 'Veredicto', e: 'derivado', op: 'diferencia entre la cifra que dices y la del documento; se acepta el redondeo' });
        return { html: h, fu: fu, ci: ci, tit: 'Verificación: ' + claim.slice(0, 80), ir: [D.nota.pagina, 'el verificador de notas'] };
      }
      /* Sin cifra que contrastar: lo que dicen los datos sobre lo mismo. */
      var dentro = claim && plano(claim) !== t ? contesta(claim, true) : null;
      var dicho = cifraDicha(norm(claim).replace(/[¿?¡!]/g, ' ')), val = dentro && dentro.val;
      if (val && val.dia && /diari|al dia|por dia|cada dia/.test(t)) val = { v: val.dia, u: 'mdp' };
      if (val && val.anual && /al ano|anual|por ano|cada ano/.test(t)) val = { v: val.anual, u: 'pesos' };
      /* Una afirmación de rumbo («la deuda bajó») ya trae su veredicto: no lleva el «no hay una cifra que contrastar». */
      if (dentro && dentro.tend && !dicho) { dentro.listo = 1; return dentro; }
      var oc = val && dicho ? otroConcepto(claim, dentro) : '';
      var jz = val && dicho && !oc ? juzgaDicho(dicho, val) : null;
      if (jz) {
        dentro.listo = 1;
        dentro.html = '<p>' + VEMO[jz.tipo] + ' <b>' + esc(jz.tit) + '.</b> Dices «' + esc(dicho.bruto) + '». ' + esc(jz.porque) + ' Esto es lo que dice el dato oficial:</p>' + dentro.html;
        dentro.html = dentro.html.replace('<details class="pa-dedonde">', '<p class="pa-chico">Veredicto ' + chip('derivado') + ': diferencia entre la cifra que dices y la oficial; se acepta el redondeo.</p><details class="pa-dedonde">');
        return dentro;
      }
      if (dentro && oc) {
        dentro.listo = 1;
        dentro.html = '<p>⚪ <b>No califico tu cifra.</b> ' + esc(oc) + ' Compararla contra este dato daría un veredicto falso, así que te dejo lo que dicen los datos oficiales del tema más cercano para que lo juzgues:</p>' + dentro.html;
        return dentro;
      }
      if (dentro) {
        dentro.listo = 1;
        dentro.html = '<p>' + (ext.cifras.length ? 'No encontré con qué documento contrastar esa cifra' : 'No hay una cifra que contrastar') + ', pero esto es lo que dicen los datos oficiales para que lo juzgues:</p>' + dentro.html;
        return dentro;
      }
      var rel = VER ? VER.relevancia({ texto: claim, titulo: '' }) : { pts: 1 };
      return { pasa: 1, claim: claim, html: '<p>Todavía no tengo un documento con qué verificar eso. No te digo que sea falso: te digo que no lo puedo comprobar.</p>' +
          (rel.pts < 2 ? '<p>Por ahora verifico cifras de finanzas públicas (presupuestos, deuda, impuestos, sueldos, auditorías) contra su documento oficial. Las noticias de otros temas entrarán cuando pueda consultar portales externos.</p>' : '') +
          '<p class="pa-chico">Lo anoté en «Lo que aún no sé» para buscar su fuente.</p>', fu: [], tit: '', sinDato: 1 };
    }

    /* ---------- Plática ---------- */
    var SUG_INICIO = ['¿Cuánto debe mi estado?', '¿Qué estado debe más?', '¿Cuánto gana un diputado?', '¿Cuánta lana le llega a Zapopan?'];
    var DIF = D.dif || null; var IDE = D.ide || [];
    function ideResp(t) {
      for (var ii = 0; ii < IDE.length; ii++)
        if (new RegExp(IDE[ii].rx).test(t) && !new RegExp(IDE[ii].no).test(t)) return { html: IDE[ii].h, tit: IDE[ii].tit, sug: IDE[ii].sug, entera: 1 };
      return null;
    }
    function platica(t) {
      /* Ronda 64: «¿por qué preguntarte a ti y no a ChatGPT?» (diferencia.py). Respuesta de la plataforma: sin ficha ni dictamen. */
      if (DIF && new RegExp(DIF.rx).test(t) && !new RegExp(DIF.no).test(t)) return { html: DIF.h, tit: DIF.tit, sug: DIF.sug, entera: 1 };
      /* Ronda 64: negocio, guía, independencia y privacidad (identidad_auditor.py), en su orden. */
      var ri = ideResp(t); if (ri) return ri;
      if (/^\s*(hola|holi|ola|buen(os|as)? (dias|tardes|noches)|buen dia|que (onda|tal|hubo|hubole|pex|pedo)|quiubo|hey|saludos|buenas)\b/.test(t) && t.trim().split(/\s+/).length <= 5)
        return { html: '<p>¡Hola! ¿Qué quieres saber del dinero público? Pregúntame como le preguntarías a un amigo: cuánto debe tu estado, cuánta lana le llega a tu municipio, cuánto gana un diputado o qué significa algún término.</p>', sug: SUG_INICIO };
      if (/^\s*(gracias|grax|muchas gracias|mil gracias|chido|perfecto|excelente|genial|ok|okay|va|vale|sale|orale|de pelos|que padre|buenisimo)\b/.test(t) && t.trim().split(/\s+/).length <= 5)
        return { html: '<p>¡Con gusto! Aquí sigo por si se te ocurre otra pregunta.</p>', sug: ['¿Qué estado recibe más por habitante?', '¿Cuánta deuda dejó AMLO?'] };
      if (/(quien eres|que eres|como te llamas|que puedes hacer|que sabes|en que me (ayudas|puedes ayudar)|como funcionas|ayuda|que te puedo preguntar|eres (un )?(bot|robot|ia|inteligencia))/.test(t))
        return { html: '<p>Soy el Auditor, el bot de Auditavisión. Contesto preguntas sobre el dinero público con los datos que la plataforma ya verificó. Por ejemplo:</p><ul class="pa-lista">' +
          '<li><b>Estados:</b> cuánto debe, cuánto recibe, cuánto por habitante, qué tanto depende de la Federación, qué le observó la ASF. También los ordeno y los comparo.</li>' +
          '<li><b>Municipios:</b> sus ingresos de 2024, predial, FORTAMUN, FAIS y qué tanto dependen de la Federación.</li>' +
          '<li><b>Sueldos:</b> cuánto ganan la presidenta, un diputado, un ministro o un juez.</li>' +
          '<li><b>Números:</b> lo que entra (ISR, IVA, IEPS…), en qué se gasta, cada ramo y dependencia, el gasto federalizado, lo que cuestan los Poderes, el Paquete 2027 y las series desde 1990.</li>' +
          '<li><b>Datos:</b> el peso frente al dólar y la inflación, cada sexenio por segundo, lo que revisó la ASF de 2019 a 2025, el daño ambiental, la basura, el presupuesto ambiental y las bases que se descargan.</li>' +
          '<li><b>El Congreso y las elecciones:</b> cuántas curules hay, los plurinominales, los periodos de sesiones, las fechas del presupuesto, las elecciones de 2027, la elección judicial, la reelección y los 32 congresos locales.</li>' +
          '<li><b>Sexenios:</b> la deuda, el gasto y las auditorías de cada administración desde 1989.</li>' +
          '<li><b>Cuentas:</b> porcentajes, diferencias y márgenes («¿cuánto es el 16 % de 2,500 millones?»).</li>' +
          '<li><b>Términos y leyes:</b> qué es un pliego de observaciones, qué es el Ramo 33, dónde encuentro algo.</li></ul>' +
          '<p>No soy una inteligencia artificial que redacta: no invento ni adivino. Si algo no lo tengo, te lo digo.</p>', sug: SUG_INICIO };
      return null;
    }

    /* ---------- La memoria de la plática ---------- */
    var ctx = {};

    /* ---------- Responder ---------- */
    var ultima = '';
    function contesta(q, crudo) {
      var t = plano(q);
      if (!crudo) ultima = q;
      var r = !crudo && platica(t);
      if (r) { r.plat = 1; return fin(r, { tipo: '' }); }
      /* «¿Es cierto que…?», una liga o un párrafo con montos: se verifica. */
      /* «¿Es cierto que el IMSS hizo 1.78 millones de cirugías?»: el cotejo de salud, antes del verificador general. */
      var rsal = salResp(t);
      if (rsal) return fin(rsal, { tipo: 'sal' });
      var ramg = amgResp(t);
      if (ramg) return fin(ramg, { tipo: 'amg' });
      var rpad = padResp(t);
      if (rpad) return fin(rpad, { tipo: 'pad' });
      var rapu = apuResp(t);
      if (rapu) return fin(rapu, { tipo: 'apu' });
      var rprom = promResp(t);
      if (rprom) return fin(rprom, { tipo: 'prom' });
      if (!crudo && (PIDE_VER.test(t) || LIGA.test(q) || (q.length > 160 && /\d/.test(q) && /peso|millon|billon|mdp/.test(t)))) {
        var vr = verifica(q, t);
        return vr.listo ? vr : fin(vr, { tipo: vr.plat || vr.sinDato || vr.pasa ? '' : 'ver' });
      }
      var sigue = /^\s*(y|e|ahora|tambien|y que tal|y en|y de|y el|y la|y los|y las|y si)\b/.test(t) || t.trim().split(/\s+/).length <= 3;

      var ES = estados(t), es = ES.e, resto = ES.resto;
      /* El semáforo de la deuda de los municipios (17-11-2026): «¿qué municipios tienen deuda elevada?». */
      if (!/^\s*(que|q) (es|son|significa)\b/.test(t) && /municipi|alcaldi|ayuntamiento/.test(t) && /deuda|endeud|sistema de alertas|semaforo/.test(t) &&
          /elevad|\brojo|\balta\b|\balto\b|observacion|amarill|semaforo|alerta|mas endeudad|riesgo|no entregaron|sin (informacion|medir)/.test(t) &&
          /\b(que|cuales|cuantos|lista|todos)\b|mas endeudad/.test(t)) {
        var smf = munSemaforo(t, es.length === 1 ? es[0] : null);
        if (smf) return fin(smf, { tipo: 'mun', met: 'deu' });
      }
      var porHab = POR_HAB.test(t);
      var dir = /\b(menos|menor|minimo|ultimo|ultimos)\b/.test(t) ? 'min' : 'max';
      var cuantos = (/\btop ?(\d+)|\blos (\d+)|\b(\d+) (estados|municipios|que)/.exec(t) || []).slice(1).filter(Boolean)[0];
      cuantos = cuantos ? Math.min(+cuantos, 32) : (/\b(los|cuales|que estados|estados que|municipios que|lista|ranking|top)\b/.test(t) ? 5 : 1);

      /* El Poder Legislativo y las elecciones: curules, sesiones, fechas y reformas. */
      /* El Poder Judicial: la Corte, los circuitos, la elección, el amparo. */
      /* «Documentar para sancionar»: de la irregularidad a la sanción. */
      var rjl = judLocal(t, es, dir, cuantos);
      if (rjl) return fin(rjl, { tipo: 'jud' });
      var rn = nepResp(t);
      if (rn) return fin(rn, { tipo: 'nep' });
      var rs = sanResp(t);
      if (rs) return fin(rs, { tipo: 'san' });
      var rj = judResp(t, es);
      if (rj) return fin(rj, { tipo: 'jud' });
      if (LEG && sigue && ctx.tipo === 'legcong' && es.length === 1 && !DINERO.test(t)) return fin(congresoLocal(es[0]), { tipo: 'legcong' });
      var rcl = congLocal(t, es, dir, cuantos);
      if (rcl) return fin(rcl, { tipo: 'edo', met: rcl.met, es: es });
      var rl = legResp(t, es, dir, cuantos);
      if (rl) return fin(rl, { tipo: rl.tit && rl.tit.indexOf('Congreso de ') === 0 ? 'legcong' : 'leg' });

      /* Los sueldos. */
      var cg = cargoDe(t);
      var gastaUnidad = /\b(gasta|gastan|destina|destinan|en sueldos|en nomina|nomina|capitulo|presupuesto)\b/.test(t) && numFila(t);
      if (gastaUnidad && !gastaUnidad.caps) gastaUnidad = null;
      /* «Secretaría de Salud» a secas es la dependencia, no lo que gana su titular (homónimos, Ronda 6): sin «gana», no es sueldo. */
      var esDepFed = cg && cg === CARGO.secretario && /\bsecretaria de [a-z]/.test(t) && !/\bsecretari[oa]s? de estado\b/.test(t);
      if (cg && !gastaUnidad && (GANA.test(t) || (sigue && !esDepFed)) && !admsDe(t.replace(/sheinbaum|claudia|la presidenta/g, '')).length) return fin(cargoResp(cg), { tipo: 'cargo', cargo: cg });
      if (/quien gana mas|quienes ganan mas|cargo (que )?gana mas|ganan mas|mejor pagad|mas ganan|sueldos mas altos/.test(t) && !es.length) return fin(cargosRanking(), { tipo: 'cargo' });

      /* Lo que la plataforma todavía no tiene: los sueldos de gobernadores y alcaldes. */
      if (/gobernador|gobernadora|alcalde|alcaldesa|presidente municipal|presidenta municipal|regidor|sindic/.test(t) && GANA.test(t)) {
        var gob = /gobernador|gobernadora/.test(t);
        return fin({ html: '<p>Todavía no tengo ' + (gob ? 'el sueldo de los gobernadores' : 'el sueldo de alcaldes, regidores y síndicos') + '. Lo fija cada ' + (gob ? 'estado en su propio presupuesto de egresos' : 'ayuntamiento en su presupuesto de egresos') + ', y la plataforma aún no integra esos documentos. Prefiero decírtelo antes que darte una cifra que no puedo respaldar.</p>' +
          '<p>Lo que sí tengo son los sueldos federales: la presidenta, las y los legisladores, la Corte y los jueces.</p>', fu: [], tit: '' }, { tipo: 'cargo' });
      }

      /* Cuántos municipios. */
      if (/cuantos municipios|mas municipios|menos municipios|numero de municipios/.test(t) && !/basura|recoleccion|servicio|agua|predial|aclarar/.test(t)) { var cm = cuentaMun(es[0], /menos/.test(t) ? 'min' : 'max'); if (cm) return fin(cm, { tipo: '' }); }

      /* Las administraciones. */
      var ads = admsDe(t);
      if (ads.length && !es.length && !(cg && GANA.test(t))) {
        var tema = admTema(t) || (sigue && ctx.tipo === 'adm' ? ctx.tema : '');
        var aSub = tema === 'seg' ? (/interes/.test(t) ? 'costo_financiero_mdp' : /invers|obra/.test(t) ? 'inversion_mdp' : /ingres|entr/.test(t) ? 'ingresos_mdp' : /gast/.test(t) ? 'gasto_mdp' : 'deuda_seg') : null;
        var aMon = /dolar/.test(t) ? 'usd' : /euro/.test(t) ? 'eur' : /pesos de hoy|de hoy|sin inflacion|reales|sumad|en total|todo el sexenio|en el sexenio|cuanto dinero/.test(t) ? 'hoy' : null;
        if (ads.length > 1) {
          var dos = ads.slice(0, 3).map(function (a) { return admResp(a, tema || 'deuda', aSub, aMon); });
          return fin({ html: dos.map(function (x) { return x.html; }).join(''), fu: [].concat.apply([], dos.map(function (x) { return x.fu; })), ci: [].concat.apply([], dos.map(function (x) { return x.ci; })),
            tit: 'Comparación de administraciones', ir: [D.expide, 'el Estado de cuenta administrativo'] }, { tipo: 'adm', tema: tema || 'deuda', adm: ads[0] });
        }
        var ra = admResp(ads[0], tema, aSub, aMon);
        ra.ir = [D.expide + '?adm=' + ads[0].id, 'su estado de cuenta completo'];
        ra.ficha = B.fichas.filter(function (f) { return f.t === 'estado' && f.tit.indexOf(ads[0].n) >= 0; })[0];
        if (tema === 'peso') ra.ir = ['radar-peso-sexenios.html', 'El peso en cada sexenio'];
        if (tema === 'seg') ra.ir = ['radar-reloj.html', 'El reloj de cada administración'];
        return fin(ra, { tipo: 'adm', tema: tema, adm: ads[0] });
      }

      /* La pestaña Datos: la lista 69-B, las descargas, los plazos de la ASF y el peso. */
      if (/\b69 ?b\b|\befos\b|lista negra del sat|empresas fantasma|factureras|operaciones (simuladas|inexistentes)/.test(t) && !/\bdonde\b/.test(t) && !/\b(cuanto|monto|montos|dinero|billones|evasion|evadieron)\b/.test(t)) { var r69 = lista69(t); if (r69) return fin(r69, { tipo: '' }); }
      if (SAN.t.base_al_dia && /\b(cada cuando|actualiza\w*|al dia|novedades?|calendario|que tan reciente|de que fecha)\b/.test(t) && /\b(base|bases|datos|fuentes?|cifras)\b/.test(t) && !es.length) return sanTema('base_al_dia');
      if (/descarg|\bcsv\b|excel|datos abiertos|bases? de datos|bajar (los )?datos/.test(t) && !/pilar/.test(t) && !es.length) return fin(descargas(t), { tipo: '' });
      if (/plazo|cuanto tiempo|cuantos dias/.test(t) && /asf|auditoria|observac|pliego|solvent|respond|aclarar|informe individual/.test(t)) return fin(plazosAsf(), { tipo: '' });
      if (!es.length) { var rp = pesoResp(t, q); if (rp) return fin(rp, { tipo: 'peso' }); }
      if (DT.leyes && /articulo|\bley\b|leyes|norma|constitucion|derecho a/.test(t) && /ambient|basura|residuo|clima|impacto ambiental|ecolog|carbono|medio ambiente/.test(t)) return fin(leyesAmb(t), { tipo: '' });
      if (DT.mide && /quien (mide|calcula|publica|lleva|cuenta)|de donde salen? (los|las|el|la) (dato|cifra)/.test(t) && /ambient|basura|residuo|ecolog|pib ecologico|presupuesto ambiental|transparencia|compras|contrataciones|impacto ambiental/.test(t)) return fin(quienMide(t), { tipo: '' });
      /* Lo que revisó la ASF en todo el país, Cuenta Pública por Cuenta Pública. */
      if (!es.length && !/\b(estados?|entidad(es)?|municipios?|alcaldias?)\b/.test(t) && !define0(t) && !municipio(resto, MUN_KW.test(t), es, false)) {
        var nfA = numFila(t);
        if (/aclarar|asf|auditoria superior/.test(t) && /donde se concentra|concentra|por grupo|por sector|en que (grupo|sector|rubro)|renglones|que dependencias|diez/.test(t)) { var gA = numGrupo(t) || ['asfg'], lA = numLista(gA, 'max', 0); if (lA) return fin(lA, { tipo: 'num', g: gA[0] }); }
        if (nfA && /^asf/.test(nfA.g) && !/^\s*(quien|como|por que|porque|para que)\b/.test(t)) return fin(numResp(nfA, t, false), { tipo: 'num', f: nfA });
      }

      /* Una dependencia federal: lo que le aprobaron. */
      var nf0 = numFila(t), dp = !es.length && !define0(t) && !/congresos? (local|locales|estatal|estatales|de los estados)|por curul|diputad[oa]s? locales?|legisladores? locales?|tope del? 0 70/.test(t) && !(nf0 && !nf0.tot && !nf0.sut && nf0.g !== 'ramo26' && nf0.g !== 'cp25') && /presupuesto|dieron|dan|aprobaron|tiene|recibe|gasta|le toca|cuanto|lana|dinero|varo/.test(t) ? dependencia(t) : null;
      if (dp) return fin(depResp(dp), { tipo: 'dep' });

      /* El país: si no se habla de un estado ni de un sexenio. La deuda y los
         intereses van primero; el gasto y los ingresos, después de Números. */
      /* Pemex o la CFE no son el país: sus intereses tienen su propio renglón (27-10-2026). */
      var nt = !es.length && !/ (pemex|cfe) /.test(t) && nacTema(t), pideParte = PCT.test(t) || /de cada (peso|\$? ?100|cien)/.test(t);
      var ntOk = nt && (NAC.test(t) || nt === 'intereses' || nt === 'nueva' || /presupuesto (de |del )?(2026|este ano|federal)|cuanto (se )?gasta el gobierno/.test(t));
      var anioH = (/\b(199\d|20[01]\d|202[0-5])\b/.exec(t) || [])[1];
      if (nt === 'deuda' && DEUDA_DIR.test(t) && !pideParte && !anioH && !/\b(estados?|entidad(es)?|municipios?|sexenio|president\w*|amlo|lopez obrador|pena nieto|calderon|fox|sheinbaum|zedillo|salinas)\b/.test(t)) {
        var dt = deudaTendencia(t); if (dt) return fin(dt, { tipo: 'nac', tema: 'deuda' });
      }
      if (ntOk && /intereses|nueva|deuda/.test(nt) && !pideParte && !anioH) { var na = nacional(nt); if (na) return fin(na, { tipo: 'nac', tema: nt }); }

      /* La pestaña Números: un renglón del ingreso, del gasto, de un ramo, del
         Paquete 2027 o de la Cuenta Pública; una lista, o un año de la serie. */
      var hayEdo = es.length || (/\b(estados?|entidad(es)?|municipios?)\b/.test(t) && RANK.test(t));
      var noCifra = /^\s*(quien|quienes|como|cuando|por que|porque|donde|para que)\b/.test(t) && !/cuant/.test(t);
      var munN = MUN_KW.test(t) && municipio(resto, true, es, false);
      if (!hayEdo && !munN && !noCifra && !/por aclarar|observac|pliego|recuper|irregular|cuantas veces/.test(t) && !define0(t)) {
        var nfila = numFila(t), anioS = (/\b(199\d|20[01]\d|202[0-5])\b/.exec(t) || [])[1], anioN = (/\b(202[4-7])\b/.exec(t) || [])[1];
        /* «¿Y en 2021?» después de una cifra con serie (la ASF, la basura). */
        var anioY = (/\b(19[89]\d|20[0-3]\d)\b/.exec(t) || [])[1], sibY = !nfila && sigue && ctx.tipo === 'num' && ctx.f && anioY ? (NPAR[ctx.f.par] || []).filter(function (x) { return x.y === anioY; })[0] : null;
        if (sibY) return fin(numResp(sibY, t, porHab), { tipo: 'num', f: sibY });
        if (!nfila && sigue && ctx.tipo === 'num' && ctx.f && (anioN || porHab || pideParte || /al dia|diario|por dia/.test(t))) {
          nfila = ctx.f;
          if (anioS && !(NPAR[nfila.par] || []).some(function (x) { return x.y === anioS; })) { var sr1 = serieResp(t + ' ' + (nfila.al || [''])[0], anioS); if (sr1) return fin(sr1, { tipo: 'num' }); }
          if (anioN && nfila.y !== anioN && nfila.par) nfila = (NPAR[nfila.par] || []).filter(function (x) { return x.y === anioN; })[0] || nfila;
          if (anioN && nfila.y !== anioN) {
            var sin = numResp(nfila, t, porHab);
            sin.html = '<p>Para ' + anioN + ' todavía no tengo esa cifra renglón por renglón' + (anioN === '2027' ? ': la iniciativa de Ley de Ingresos y el proyecto de Presupuesto 2027 aún no entran a la plataforma con ese detalle. Lo que sí tengo es el resumen del Paquete Económico (pregúntame «¿qué propone el paquete 2027?»)' : '') + '. Te doy la de ' + nfila.y + ':</p>' + sin.html;
            return fin(sin, { tipo: 'num', f: nfila });
          }
        }
        if (/paquete( economico)?( 2027)?|presupuesto (de |del )?2027|propuesta (de |del )?2027/.test(t) && /que (propone|trae|dice|contiene|hay)|resumen|en corto|de que se trata|^ *(el )?paquete( economico)?( 2027)? *$/.test(t)) { var pr = pqResumen(); if (pr) return fin(pr, { tipo: 'num' }); }
        if (!nfila && sigue && ctx.tipo === 'num' && ctx.g === 'egr26' && anioN === '2027') { var l27 = numLista(['func27'], dir, 0); if (l27) return fin(l27, { tipo: 'num', g: 'func27' }); }
        var nCuantos = +((/\btop ?(\d+)|\blos (\d+)|\blas (\d+)|\b(\d+) (impuestos|ramos|dependencias|programas|secretarias|obras|proyectos)/.exec(t) || []).slice(1).filter(Boolean)[0] || 0);
        var listaQ = NLISTA.test(t) || (RANK.test(t) && /\b(cual|cuales|que|quien|quienes)\b/.test(t)) || /\bcuant[oa]s (obras|proyectos|programas|impuestos|ramos|dependencias|secretarias)\b/.test(t) || (RANK.test(t) && (!nfila || nfila.tot || nfila.sub) && nCuantos > 0);
        if (listaQ && (!nfila || nfila.tot || nfila.sub)) { var gr = numGrupo(t); if (gr) { var nl = numLista(gr, dir, nCuantos); if (nl) return fin(nl, { tipo: 'num', g: gr[0] }); } }
        if (nfila && anioS && nfila.y !== anioS && !(NPAR[nfila.par] || []).some(function (x) { return x.y === anioS; })) { var sr0 = serieResp(t, anioS); if (sr0) return fin(sr0, { tipo: 'num' }); }
        if (nfila && !nfila.tot && (NQUIERE.test(t) || pideParte || porHab || (sigue && ctx.tipo === 'num') || (nfila.fr && /\bcual (es|fue|era)\b/.test(t)))) return fin(numResp(nfila, t, porHab), { tipo: 'num', f: nfila });
        if (anioS && !admsDe(t).length) {
          var sk = sigue && (ctx.serie || { intereses: 'interes', gasto: 'gasto', ingresos: 'ingresos' }[ctx.tema]) || '';
          var sr = serieResp(t, anioS) || (sk ? serieResp(t + ' ' + sk.replace('costo_financiero', 'interes'), anioS) : null);
          if (sr) return fin(sr, { tipo: 'num', serie: sr.serie });
        }
        var mr = /2027|supuesto|paquete|va a estar|estimad|pronostic|dolar|inflacion|petroleo|barril|cetes|crecimiento/.test(t) ? marcoResp(t) : null;
        if (mr) return fin(mr, { tipo: 'num' });
        if (nfila && nfila.tot && (/cuant|monto|cifra|billon|millon|de a cuanto|que tanto/.test(t) || pideParte || porHab)) return fin(numResp(nfila, t, porHab), { tipo: 'num', f: nfila });
      }
      if (ntOk) { var na2 = nacional(nt); if (na2) return fin(na2, { tipo: 'nac', tema: nt }); }

      /* La calculadora: solo si no se habla de un estado o un municipio. */
      if (!es.length && /\d/.test(t)) { var c = calcula(q); if (c) return fin(c, { tipo: 'calc' }); }

      /* «¿Qué es…?»: eso lo contesta el glosario (la búsqueda de asistente.js). */
      var define = /^\s*(que|q|k) (es|son|significa|significan|quiere decir)\b|que significa|definicion de|\bexplica(me)? (que|el|la|los|las|un|una)\b|a que se refiere/.test(t);
      var pideOrden = RANK.test(t) && /\b(el|la|los|las) que\b|\bcual|\bquien|que estados?\b|que municipios?\b|\b(estados|municipios) que\b|\btop\b|ranking|\blista\b|lugares|\bmunicipios con (mas|menos)\b/.test(t);

      /* Los municipios. */
      var quiereMun = MUN_KW.test(t);
      var mm = !define && (quiereMun || !es.length) ? municipio(resto, quiereMun, es, pideOrden || /cuales|que municipios/.test(t)) : null;
      if (!mm && !es.length && ctx.tipo === 'mun' && ctx.mun && sigue && !pideOrden && metrica(t, MET_MUN)) mm = { m: ctx.mun, otros: [] };
      /* «Zapopan, Jalisco»: un municipio de ese mismo estado cuenta aunque no se diga «municipio» (24-10-2026). */
      if (!mm && !define && !quiereMun && es.length === 1 && !pideOrden) { var me = municipio(resto, false, es, false); if (me && me.m.a === es[0].a) mm = me; }
      if (mm || (quiereMun && (pideOrden || /cuales|que municipios|municipios (de|del) .* (mas|menos)/.test(t)))) {
        var km = metrica(t, MET_MUN) || (sigue && ctx.tipo === 'mun' ? ctx.met : '');
        if (!mm) return fin(conLiga(munRanking(km, dir, cuantos, es[0]), 'numeros-baja-al-territorio.html', 'Baja al territorio'), { tipo: 'mun', met: km });
        var rm = munMet(mm.m, km, mm.otros);
        /* Las alcaldías de la Ciudad de México no llevan color en su mapa (no rinden cuenta municipal): su fraude vive en la página penal del portal. */
        rm.ir = (km === 'fra' || km === 'fraC') && mm.m.a === 'CDMX' && mv(mm.m, km) != null ? ['planisferio-cdmx-penal.html', 'el fraude alcaldía por alcaldía en el Planisferio']
          : (km === 'pob' || km === 'iph' || km === 'fra' || km === 'fraC') && mv(mm.m, km) != null ? ['planisferio-' + mm.m.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '.html?ml=' + km + '#mapa-municipios', 'sus municipios en el Planisferio']
          : km === 'inv' && mm.m.v ? ['planisferio-' + mm.m.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '.html?ml=inv#mapa-municipios', 'sus municipios en el Planisferio']
          : km === 'deu' && mm.m.v ? ['planisferio-' + mm.m.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-deuda.html', 'la deuda de sus municipios en el Planisferio']
          : ['herramienta-inspector-entes.html#ente=municipal:' + mm.m.cve, 'su ficha técnica en el Auditor de entes públicos'];
        rm.ficha = B.fichas.filter(function (f) { return f.t === 'municipio' && f.ir[0].slice(-5) === mm.m.cve; })[0];
        return fin(rm, { tipo: 'mun', met: km, mun: mm.m });
      }
      if (define && !es.length) return null;

      /* Los estados. */
      var k = metrica(t, MET_EDO);
      /* Los congresos locales ya los contestó congLocal(). */
      if (/^cong/.test(k)) k = '';
      var sinTema = !k, sigueY = /^\s*(y|e|ahora|tambien)\b/.test(t);
      if (!k && ctx.tipo === 'edo' && ctx.met && (sigueY || es.length)) k = ctx.met;
      if (!k && porHab) k = 'pc';
      if (k === 'gasto' && porHab) { k = 'pc'; porHab = false; }
      if (!es.length && ctx.tipo === 'edo' && sigue && !pideOrden && ctx.es && ctx.es.length && (!sinTema || porHab || sigueY)) es = ctx.es;
      if (es.length === 1 && /compar|contra|\bvs\b|frente a/.test(t) && ctx.tipo === 'edo' && ctx.es && ctx.es[0] && ctx.es[0] !== es[0]) es = [ctx.es[0], es[0]];
      if (!k && !es.length) return null;
      var MAPA = [D.mapa, 'el mapa del gasto federalizado'];
      var deContexto = /^\s*(y|e|ahora|tambien)\b|comparal[oa]s?\b|\by (con|contra)\b/.test(t);
      if (es.length >= 2) { k = sinTema && !deContexto ? '' : k; return fin(conLiga(compara(es, k), MAPA[0], MAPA[1]), { tipo: 'edo', met: k, es: es }); }
      if (k === 'sem' && !es.length) k = 'ild';
      if (!es.length) {
        if (!pideOrden && !TOTAL.test(t) && !/\b(estados?|entidad(es)?|estatal(es)?|gobiernos? de los estados)\b/.test(t)) return null;
        if (TOTAL.test(t) && M[k].suma && !RANK.test(t)) return fin(conLiga(total(k), MAPA[0], MAPA[1]), { tipo: 'edo', met: k });
        if (/peor/.test(t)) dir = M[k].peor || 'max';
        if (/mejor/.test(t)) dir = (M[k].peor || 'max') === 'max' ? 'min' : 'max';
        return fin(conLiga(ranking(k, dir, pideOrden || /\b(estados?|entidad(es)?)\b/.test(t) ? cuantos : 5, porHab), MAPA[0], MAPA[1]), { tipo: 'edo', met: k, es: [] });
      }
      var e = es[0];
      if (k && PCT.test(t) && M[k] && M[k].suma && !porHab) return fin(conLiga(parte(e, k), MAPA[0], MAPA[1]), { tipo: 'edo', met: k, es: es });
      var re2 = k ? edoMet(e, k, porHab) : edoResumen(e);
      re2.ir = ['herramienta-inspector-entes.html#ente=estatal:' + e.a, 'su ficha técnica en el Auditor de entes públicos'];
      // La inversión vive en su portal del Planisferio (planisferio.py, #inversion).
      if (k === 'inv' || k === 'invt') re2.ir = ['planisferio-' + e.a.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + '-inversion.html', 'su inversión en el Planisferio'];
      re2.ficha = B.fichas.filter(function (f) { return f.t === 'entidad' && f.tit === e.n; })[0];
      re2.tit = re2.tit || e.n;
      /* Homónimos (Ronda 6, 22-11-2026): «Puebla» es el estado y su capital; «Hidalgo» es un estado y municipios de otros. Se dice el nivel. */
      var homE = !/\b(estado|entidad|gobierno del estado|estatal)\b/.test(t) ? (MIDX[plano(e.n).trim()] || MIDX[plano(e.n.replace(/^Estado de /, '')).trim()] || []) : [];
      /* Una dependencia del estado («Secretaría de Salud de Jalisco», «Fiscalía de Puebla», «DIF de Oaxaca», «Congreso de Puebla»): no se contesta como si fuera la federal. */
      var depEdoM = /\b(secretaria|fiscalia|dif|tesoreria|contraloria|procuraduria|instituto|comision|congreso|legislatura|tribunal|poder judicial)\b/.exec(t);
      if (depEdoM && sinTema) re2.html = '<p class="pa-chico">La plataforma no tiene por separado la cuenta de esa dependencia del <b>estado de ' + esc(e.n) + '</b>: lo que sigue es del gobierno del estado completo. ' +
        (/congreso|legislatura/.test(depEdoM[1]) ? 'Lo que gastó su Congreso local sí lo tengo: <button type="button" class="pa-enlace" data-pa-pregunta="¿Cuánto gasta el Congreso de ' + esc(e.n) + '?">¿Cuánto gasta el Congreso de ' + esc(e.n) + '?</button>' :
         /tribunal|poder judicial/.test(depEdoM[1]) ? 'Lo de su Poder Judicial sí lo tengo: <button type="button" class="pa-enlace" data-pa-pregunta="¿Cuánto gasta el Poder Judicial de ' + esc(e.n) + '?">¿Cuánto gasta el Poder Judicial de ' + esc(e.n) + '?</button>' :
         'Si buscabas la dependencia federal con ese nombre, pregúntame sin el estado: es otra, con su propio presupuesto.') + '</p>' + re2.html;
      if (homE.length) re2.html += '<p class="pa-chico">Es la cifra del <b>estado de ' + esc(e.n) + '</b>, de su gobierno estatal. ' +
        (homE.length === 1 ? 'También hay un municipio con ese nombre: ' : 'También hay municipios con ese nombre: ') +
        homE.slice(0, 4).map(function (o) { return '<button type="button" class="pa-enlace" data-pa-pregunta="municipio ' + esc(o.n) + ' ' + esc(o.en) + '">' + esc(o.n) + ', ' + esc(o.en) + '</button>'; }).join(' · ') + '.</p>';
      if (!k) re2.sug = ['¿Qué lugar ocupa ' + e.n + ' en deuda?', '¿Cuánto recibe ' + e.n + ' por habitante?', 'Municipios de ' + e.n + ' que más ingresan'];
      return fin(re2, { tipo: 'edo', met: k, es: es });
    }
    function define0(t) { return /^\s*(que|q|k) (es|son|significa|significan|quiere decir)\b|que significa|definicion de/.test(t); }
    function conLiga(r, url, tx) { r.ir = [url, tx]; return r; }
    /* Cierra la respuesta: sus fuentes, su ficha (la de la plataforma o una
       armada con lo que se contestó) y la memoria para la siguiente pregunta. */
    function fin(r, nuevo) {
      if (nuevo && nuevo.tipo !== undefined && nuevo.tipo !== '') ctx = nuevo;
      var html = r.html + (r.fu && r.fu.length ? deDonde(r.fu) : '');
      var ficha = r.ficha || (r.tit && !r.calc && r.fu && r.fu.length ? {
        t: 'calculo', tit: r.tit, txt: texto(r.html), ci: r.ci || [],
        fu: r.fu.filter(function (x) { return x && x.fu && x.fu.tx; }).map(function (x) { return x.fu; }).filter(function (f, i, a) { return a.map(function (z) { return z.tx; }).indexOf(f.tx) === i; }),
        ir: r.ir || ['indice.html', 'el índice general']
      } : null);
      return { html: html, ficha: ficha, ir: r.ir, plat: r.plat, tit: r.tit, corto: r.corto, toca: r.toca, entera: r.entera, anota: r.sinDato, val: r.val, tend: r.tend, pasa: r.pasa, claim: r.claim, sug: (r.sug || sugerir(ctx)).filter(function (x) { return plano(x) !== plano(ultima); }) };
    }
    function sugerir(c) {
      if (c.tipo === 'edo' && c.es && c.es.length === 1) {
        var otro = EDO.filter(function (x) { return x !== c.es[0]; }).sort(function (a, b) { return Math.abs(a.pob - c.es[0].pob) - Math.abs(b.pob - c.es[0].pob); })[0];
        return [c.met !== 'deuda' ? '¿Y su deuda?' : '¿Y por habitante?', 'Compáralo con ' + otro.n, 'Municipios de ' + c.es[0].n + ' que más ingresan'];
      }
      if (c.tipo === 'edo' && c.met) return ['¿Y el que menos?', '¿Y por habitante?', '¿Cuánto suman todos los estados?'];
      if (c.tipo === 'mun' && c.mun) return ['¿Y su predial?', '¿Qué tanto depende de la Federación?', 'Municipios de ' + c.mun.en + ' que más ingresan'];
      if (c.tipo === 'cargo') return ['¿Quién gana más?', '¿Cuánto gana un ministro de la Corte?', '¿Cuánto gana un senador?'];
      if (c.tipo === 'adm') return ['¿Y los intereses?', '¿Y la ASF?', 'Compara AMLO con Peña Nieto'];
      if (c.tipo === 'num') return ['¿En qué se gasta el presupuesto?', '¿De dónde sale el dinero?', '¿Qué propone el Paquete 2027?'];
      return [];
    }

    /* Una respuesta con una ficha encontrada por la búsqueda: dicha en corto. */
    function deFicha(f) {
      var h, fu = [];
      if (f.t === 'glosario') {
        h = '<p><b>' + esc(f.tit) + ':</b> ' + esc(corto(f.txt, 320)) + '</p>' + (f.fu && f.fu[0] ? '<p class="pa-chico">📖 Lo dice: ' + esc(f.fu[0].tx) + '</p>' : '');
        return { html: h, ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'ley') {
        h = '<p><b>' + esc(f.tit) + '.</b> ' + esc(corto(f.txt, 380)) + '</p>' + (f.nota ? '<p class="pa-chico">' + esc(f.nota) + '</p>' : '');
        return { html: h + deDonde([{ que: 'Texto de la ley', e: 'oficial', fu: (f.fu || [])[0] }]), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'faq') {
        h = '<p>' + esc(corto(f.txt, 460)) + '</p>';
        return { html: h + (f.fu && f.fu.length ? deDonde(f.fu.map(function (x) { return { que: 'Referencia', e: 'oficial', fu: x }; })) : ''), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'pendiente') {
        h = '<p>Ese dato todavía no tiene documento oficial: <b>' + esc(f.tit) + '</b>.</p><p><b>Por qué falta:</b> ' + esc(corto(f.pend.pq, 260)) + '</p><p><b>Le toca publicarlo a:</b> ' + esc(f.pend.quien) + '. ' +
          '<a href="' + esc(f.pend.donde) + '" target="_blank" rel="noopener noreferrer">Ahí debería estar ↗</a></p>';
        return { html: h + deDonde([{ que: f.tit, e: 'pendiente', p: f.pend.id, fu: { tx: f.pend.donde_tx, url: f.pend.donde } }]), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'investigacion') {
        var cv = (f.ci || []).slice(0, 4);
        /* El caso en cuatro casillas (16-11-2026): qué pasó, cuánto dinero, quién
           interviene y qué falta saber, como la lectura breve de su página. */
        var cas = function (ico, tit, cuerpo) { return cuerpo ? '<div class="pa-cinco-f"><dt><span aria-hidden="true">' + ico + '</span> ' + tit + '</dt><dd>' + cuerpo + '</dd></div>' : ''; };
        h = '<p>Es una de las investigaciones de <b>Auditoría en imágenes</b>: <b>' + esc(f.tit) + '</b>.</p>' +
          '<dl class="pa-cinco">' +
          cas('🔎', 'Qué pasó', esc(corto(f.txt, 360))) +
          cas('💰', 'Cuánto dinero', cv.length ? '<ul class="pa-lista">' + cv.map(function (c) { return '<li><b>' + esc(c.v) + '</b> · ' + esc(c.etq) + ' ' + chip(c.e, c.p) + '</li>'; }).join('') + '</ul>' : '') +
          cas('🏛️', 'Quién interviene', f.qn ? esc(corto(f.qn, 260)) : '') +
          cas('❓', 'Qué falta saber', f.fal ? esc(corto(f.fal, 300)) : '') +
          '</dl>' +
          '<p>Toca <b>«Saber más»</b> y te llevo a su página: el dinero paso a paso, con cada cifra y su fuente.' +
          (f.exp ? ' Los documentos de la Auditoría Superior están en <a href="' + esc(f.exp) + '">su caso de la ASF</a>.' : '') + '</p>';
        cv.forEach(function (c) { fu.push({ que: c.etq, e: c.e, p: c.p, fu: (f.fu || [])[0] }); });
        return { html: h + deDonde(fu), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'columna' && f.cot && f.cot.length) {
        h = '<p>🔍 Lo verificamos en <b>Noticias relevantes</b>: <b>' + esc(f.tit) + '</b>.</p><p>' + esc(corto(f.txt, 360)) + '</p>' + cotejo(f, true) +
          (f.nota ? '<p class="pa-chico">⚖️ ' + esc(f.nota) + '</p>' : '') +
          '<p>Toca <b>«Saber más»</b> y te abro la columna completa; con <b>«Generar dictamen»</b> te llevas el cotejo con cada documento.</p>';
        f.cot.forEach(function (x) { fu.push({ que: x.d, e: x.r === 'pendiente' ? 'pendiente' : (x.r === 'no consta' ? 'pendiente' : 'oficial'), p: x.p, fu: x.fu }); });
        return { html: h + deDonde(fu.filter(function (x) { return x.fu && x.fu.url; })), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'columna') {
        var cc = (f.ci || []).slice(0, 3);
        h = '<p>📰 En <b>Noticias relevantes</b>: <b>' + esc(f.tit) + '</b>.</p><p>' + esc(corto(f.txt, 360)) + '</p>' +
          (cc.length ? '<ul class="pa-lista">' + cc.map(function (c) { return '<li><b>' + esc(c.v) + '</b> · ' + esc(c.etq) + ' ' + chip(c.e) + '</li>'; }).join('') + '</ul>' : '') +
          (f.dc ? '<p class="pa-col-dc"><b>💡 Dato curioso:</b> ' + esc(f.dc) + '</p>' : '') +
          (f.nota ? '<p class="pa-chico">⚖️ ' + esc(f.nota) + '</p>' : '') +
          '<p>Toca <b>«Saber más»</b> y te abro la columna completa, con cada documento que la sostiene.</p>';
        cc.forEach(function (c) { fu.push({ que: c.etq, e: c.e, fu: c.fu || (f.fu || [])[0] }); });
        if (!cc.length && f.fu && f.fu[0]) fu.push({ que: 'Documento', e: 'oficial', fu: f.fu[0] });
        return { html: h + (fu.length ? deDonde(fu) : ''), ficha: f, ir: f.ir, sug: [] };
      }
      if (f.t === 'pagina' || f.t === 'seccion') {
        h = '<p>Eso lo encuentras en <a href="' + esc(f.ir[0]) + '"><b>' + esc(f.tit) + '</b></a>' + (f.t === 'seccion' ? ' (en ' + esc(f.ir[1]) + ')' : '') + '.' + (f.txt ? ' ' + esc(corto(f.txt, 240)) : '') + '</p>';
        return { html: h, ficha: f, ir: f.ir, sug: [] };
      }
      var ci = (f.ci || []).slice(0, 4);
      if (f.t === 'cifra' && ci[0]) {
        var an = /\(([^)]*)\)\.?$/.exec(f.txt);
        return { html: '<p><b>' + esc(f.tit) + ':</b> <b>' + esc(ci[0].v) + '</b>' + (an ? ' (' + esc(an[1]) + ')' : '') + '.</p>' + deDonde([{ que: f.tit, e: ci[0].e, fu: (f.fu || [])[0] }]), ficha: f, ir: f.ir, sug: [] };
      }
      h = '<p><b>' + esc(f.tit) + '.</b> ' + esc(corto(f.txt, 300)) + '</p>' + (f.hom ? '<p class="pa-chico">' + esc(f.hom) + '</p>' : '') +
        (ci.length ? '<ul class="pa-lista">' + ci.map(function (c) { return '<li><b>' + esc(c.v) + '</b> · ' + esc(c.etq) + '</li>'; }).join('') + '</ul>' : '');
      ci.forEach(function (c) { fu.push({ que: c.etq, e: c.e, op: c.op, fu: (f.fu || [])[0] }); });
      if (!ci.length && f.fu && f.fu[0]) fu.push({ que: 'Fuente', e: 'oficial', fu: f.fu[0] });
      /* Ronda 32, entrega C (Expediente): el caso de la ASF dice además lo que reúne, lo que no y qué sigue. */
      if (f.t === 'expediente') h += tiempos(fu, [
        ['Auditorías que no están en el caso', 'Reúne solo los informes individuales que enlista; la ASF pudo practicar otras al mismo ente.'],
        ['Lo que se aclaró después de cada informe', 'El monto «por aclarar» es el del cierre de cada auditoría. Cómo va la solventación lo reporta la ASF cada semestre: <a href="informes-semestral-asf.html">el informe semestral ➔</a>.'],
        ['Responsabilidades de personas', 'Un monto por aclarar no es un daño probado, y una acusación no es una condena: eso lo resuelve la autoridad, no este caso.']
      ], [
        (f.ir ? '<a href="' + esc(f.ir[0]) + '">Abre el caso ➔</a>: cada informe con su número, su monto y su documento' : 'Abre el caso con «Saber más»: cada informe con su documento'),
        '<b>¿Necesitas el caso completo?</b> Cronología, documentos y relaciones verificadas son el <a href="servicio-expediente.html">Expediente de investigación ➔</a>'
      ]);
      return { html: h + (fu.length ? deDonde(fu) : ''), ficha: f, ir: f.ir, sug: [] };
    }

    /* Verificamos (26-10-2026): lo que circula en redes y su cotejo contra
       el documento oficial, afirmación por afirmación. */
    var RES = { 'consta': ['✅', 'Consta'], 'matiz': ['⚠️', 'Consta, con matices'], 'no consta': ['❌', 'Sin documento oficial'], 'pendiente': ['⏳', 'Pendiente'] };
    function cotejo(f, abierto) {
      if (!f.cot || !f.cot.length) return '';
      return (f.cir ? '<blockquote class="pa-cir"><b>📣 Lo que circula</b><p>«' + esc(f.cir.tx) + '»</p><small>' + esc(f.cir.q) + '</small></blockquote>' : '') +
        '<details class="pa-cot"' + (abierto ? ' open' : '') + '><summary>🔍 Cotejo, afirmación por afirmación <small>(' + f.cot.length + ')</small></summary><ol>' +
        f.cot.map(function (x) {
          var r = RES[x.r] || RES.pendiente;
          return '<li class="pa-cot-' + esc(x.r.replace(' ', '-')) + '"><p class="pa-cot-d">«' + esc(x.d) + '»</p>' +
            '<p>' + (x.r === 'pendiente' ? chip('pendiente', x.p) : '<span class="pa-cot-r">' + r[0] + ' ' + r[1] + '</span>') + ' ' + esc(x.x) + '</p>' +
            '<small>' + (x.fu.url ? '<a href="' + esc(x.fu.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.fu.tx) + ' ↗</a>' : esc(x.fu.tx)) + '</small></li>';
        }).join('') + '</ol></details>' +
        (f.sigue && f.sigue.length ? '<div class="pa-sigue"><p class="pa-mas-t">🗓️ Lo que sigue para seguir el dinero</p><ul>' + f.sigue.map(function (x) {
          return '<li><a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.tx) + ' ↗</a></li>';
        }).join('') + '</ul></div>' : '');
    }

    return {
      cotejo: cotejo,
      /* Los tiempos 2 a 4 de una respuesta (Ronda 32): los usan las respuestas que arma asistente.js. */
      tiempos: tiempos, preg: preg,
      contesta: function (q) { try { return contesta(q); } catch (e) { if (window.console) console.warn('AuditorCharla', e); return null; } },
      /* El veredicto de una cifra dicha contra un valor oficial (lo usa Inversión y Megaobras). */
      juzga: function (claim, val) { var d = cifraDicha(norm(claim).replace(/[¿?¡!]/g, ' ')), j = d && juzgaDicho(d, val); return j ? { dicho: d, v: j } : null; },
      /* Salud pública antes que Verificamos: «¿es cierto que el IMSS hizo 1.78 millones de cirugías?» es un cotejo de salud (27-10-2026). */
      salud: function (q) { var r = salResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'sal' }); },
      social: function (q) { var r = socEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'soc' }); },
      antilavado: function (q) { var r = pldResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'pld' }); },
      fraude: function (q) { var r = fraResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'fra' }); },
      /* Ronda 97: el artículo que se pide o el fundamento que se busca, y el compliance. */
      articulo: function (q) { var r = artResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'fun' }); },
      fundamento: function (q) { var t = plano(q), r = artResp(t) || funTema(t); if (!r) return null; ultima = q; return fin(r, { tipo: 'fun' }); },
      /* Ronda 64: las preguntas sobre la propia plataforma (identidad_auditor.py) van antes que la aplicación del mismo tema. */
      plataforma: function (q) { var r = ideResp(plano(q)); if (!r) return null; ultima = q; r.plat = 1; return fin(r, { tipo: '' }); },
      troncal: function (q) { var r = troResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'tro' }); },
      fiscal: function (q) { var r = fisCalc(q) || fisResp(plano(q)); if (!r) return null; ultima = q; var f = fin(r, { tipo: 'fis' }); if (r.calc) f.calc = true; return f; },
      sda: function (q) { var r = sdaResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'sda' }); },
      patrimonial: function (q) { var r = patrimonial(q); if (!r) return null; ultima = q; return fin(r, { tipo: 'patri' }); },
      /* Ronda 99H: la Evaluación Territorial; sus dos resúmenes (para los modos que no son el Inspector) llevan las mismas fuentes. */
      territorial: function (q) { var r = territorial(q); if (!r) return null; ultima = q; var f = fin(r, { tipo: 'ter' }); if (r.ter) f.ter = { breve: r.ter.breve + deDonde(r.fu), amb: r.ter.amb + deDonde(r.fu) }; return f; },
      vivienda: function (q) { var r = vivEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'viv' }); },
      electoral: function (q) { var r = eleEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'ele' }); },
      laboral: function (q) { var r = labEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'lab' }); },
      educacion: function (q) { var r = eduEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'edu' }); },
      economia: function (q) { var r = ecoEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'eco' }); },
      administracion: function (q) { var r = apuEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'apu' }); },
      saludEstado: function (q) { var r = salEdo(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'sal' }); },
      nepotismo: function (q) { var r = nepResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'nep' }); },
      mapa: function (q) { var r = mapaResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'san' }); },
      promesa: function (q) { var r = promResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'prom' }); },
      ambiente: function (q) { var r = amgResp(plano(q)); if (!r) return null; ultima = q; return fin(r, { tipo: 'amg' }); },
      /* El estado y el municipio que nombra una pregunta (para el Registro Publico Unico, que vive en asistente.js). */
      lugar: function (q) { var t = plano(q); if (terEs(t)) { var L = terLugar(t); return { e: L.m ? [L.e] : L.es, m: L.m }; } var ES = estados(t), m = /municipi|alcaldi|ayuntamiento/.test(t) ? municipio(ES.resto, true, ES.e) : null; return { e: ES.e, m: m && m.m }; },
      esNota: esNota, sinLiga: sinLiga,
      lectura: function (q, col) { ultima = q; var r = lectura(q, col); var f = fin(r, { tipo: 'lect' }); f.lect = 1; f.lead = r.lead; return f; },
      deFicha: deFicha, deDonde: deDonde, olvida: function () { ctx = {}; }, ctx: function () { return ctx; }

    };
  };
})();
