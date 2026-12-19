/* Ronda 104: las cuentas de la hoja privada «Tesorería» del panel de la administración.
   Aquí no hay red ni pantalla: solo leer y escribir el CSV, limpiar un renglón y sumar. Lo usa acceso-paginas.js y lo
   prueba herramientas/prueba_tesoreria.py contra una cuenta gemela en Python. Las columnas y los valores permitidos no
   se escriben aquí: llegan en el catálogo `C` que arma TESORERIA de herramientas/acceso.py (el mismo de la migración).
   Ningún movimiento se guarda en el navegador: lo que se lee viene de la base y se va al cerrar la pestaña. */
(function (raiz) {
  'use strict';
  function cent(x) { var n = Math.round((+x || 0) * 100 + (x < 0 ? -1e-7 : 1e-7)); return n === 0 ? 0 : n; }
  function r2(x) { return cent(x) / 100; }

  /* «1,234.50», «$1,234.50», « 1234.5 » o vacío. Devuelve null si no es un número. */
  function numero(t) {
    if (typeof t === 'number') return isFinite(t) ? t : null;
    var s = String(t == null ? '' : t).replace(/[\s$]|MXN|USD/gi, '');
    if (!s) return 0;
    if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) s = s.replace(/,/g, '');
    return /^-?\d+(\.\d+)?$/.test(s) ? +s : null;
  }
  /* AAAA-MM-DD o DD/MM/AAAA (como lo escribe Excel en español). Devuelve AAAA-MM-DD o ''. */
  function fecha(t) {
    var s = String(t == null ? '' : t).trim(), m = /^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(s), a, me, d;
    if (m) { a = +m[1]; me = +m[2]; d = +m[3]; }
    else if ((m = /^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{4})$/.exec(s))) { d = +m[1]; me = +m[2]; a = +m[3]; }
    else return '';
    var f = new Date(Date.UTC(a, me - 1, d));
    if (f.getUTCFullYear() !== a || f.getUTCMonth() !== me - 1 || f.getUTCDate() !== d) return '';
    return a + '-' + (me < 10 ? '0' : '') + me + '-' + (d < 10 ? '0' : '') + d;
  }

  /* El subtotal y el total en pesos: monto original (sin IVA) × tipo de cambio, más el IVA en pesos. */
  function calcula(moneda, monto, cambio, iva) {
    var tc = moneda === 'MXN' ? 1 : (+cambio || 0), sub = r2((+monto || 0) * tc);
    return { tipo_cambio: tc, subtotal_mxn: sub, total_mxn: r2(sub + (+iva || 0)) };
  }

  /* Deja un renglón listo para la base, o dice por qué no entra. `o` trae textos (del formulario o del CSV). */
  function limpia(o, C) {
    var m = {}, mal = [], k;
    function op(col, pre) {
      var v = String(o[col] == null ? '' : o[col]).trim(), lista = C.opciones[col], i;
      if (!v) { m[col] = pre; return; }
      for (i = 0; i < lista.length; i++) if (lista[i].toLowerCase() === v.toLowerCase().replace(/\s+/g, '_')) { m[col] = lista[i]; return; }
      mal.push(col + ' «' + v + '» no es ' + lista.join(', '));
    }
    m.fecha = fecha(o.fecha); if (!m.fecha) mal.push('la fecha «' + (o.fecha || '') + '» no se entiende (AAAA-MM-DD o DD/MM/AAAA)');
    op('tipo', ''); if (!m.tipo && !mal.length) mal.push('falta el tipo (gasto o ingreso)');
    op('moneda', C.defecto.moneda); op('comprobante', C.defecto.comprobante); op('deducible_isr', C.defecto.deducible_isr);
    op('acreditable_iva', C.defecto.acreditable_iva); op('estatus', C.defecto.estatus);
    for (k in C.textos) {
      m[k] = String(o[k] == null ? '' : o[k]).trim();
      if (m[k].length > C.textos[k]) mal.push(k + ' pasa de ' + C.textos[k] + ' caracteres');
    }
    var n = {};
    ['monto_original', 'tipo_cambio', 'subtotal_mxn', 'iva_mxn', 'total_mxn'].forEach(function (c) {
      n[c] = numero(o[c]);
      if (n[c] === null) mal.push(c + ' «' + o[c] + '» no es un número');
      else if (n[c] < 0) mal.push(c + ' no puede ser negativo');
    });
    if (mal.length) return { error: mal.join('; ') };
    var vacio = function (c) { return String(o[c] == null ? '' : o[c]).trim() === ''; };
    if (m.moneda !== 'MXN' && !(n.tipo_cambio > 0)) return { error: 'un movimiento en ' + m.moneda + ' necesita su tipo de cambio' };
    var c = calcula(m.moneda, n.monto_original, n.tipo_cambio, n.iva_mxn);
    m.monto_original = r2(n.monto_original); m.tipo_cambio = c.tipo_cambio; m.iva_mxn = r2(n.iva_mxn);
    // Lo que el archivo ya trae calculado se respeta; lo vacío se calcula.
    m.subtotal_mxn = vacio('subtotal_mxn') ? c.subtotal_mxn : r2(n.subtotal_mxn);
    m.total_mxn = vacio('total_mxn') ? r2(m.subtotal_mxn + m.iva_mxn) : r2(n.total_mxn);
    var id = String(o.id == null ? '' : o.id).trim().toLowerCase();
    if (/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(id)) m.id = id;
    return { mov: m };
  }

  /* Lector de CSV: comillas dobles, comas o punto y coma, saltos dentro de una celda y la marca BOM. */
  function celdas(texto) {
    var t = String(texto || '').replace(/^\ufeff/, ''), primera = t.split(/\r?\n/)[0] || '';
    var sep = (primera.split(';').length > primera.split(',').length) ? ';' : (primera.indexOf('\t') >= 0 && primera.indexOf(',') < 0 ? '\t' : ',');
    var filas = [], fila = [], v = '', dentro = false, i, ch;
    for (i = 0; i < t.length; i++) {
      ch = t[i];
      if (dentro) {
        if (ch === '"') { if (t[i + 1] === '"') { v += '"'; i++; } else dentro = false; }
        else v += ch;
      } else if (ch === '"' && v === '') dentro = true;
      else if (ch === sep) { fila.push(v); v = ''; }
      else if (ch === '\n' || ch === '\r') {
        if (ch === '\r' && t[i + 1] === '\n') i++;
        fila.push(v); v = ''; filas.push(fila); fila = [];
      } else v += ch;
    }
    if (v !== '' || fila.length) { fila.push(v); filas.push(fila); }
    return filas.filter(function (f) { return f.some(function (x) { return String(x).trim() !== ''; }); });
  }
  /* Lee el CSV entero. Devuelve los renglones que entran y, de los que no, su línea y su porqué. */
  function lee(texto, C) {
    var f = celdas(texto), sal = { movs: [], errores: [], faltan: [], sobran: [] };
    if (!f.length) { sal.errores.push({ linea: 0, motivo: 'el archivo está vacío' }); return sal; }
    var cab = f[0].map(function (x) { return String(x).trim().toLowerCase(); });
    sal.faltan = C.cols.filter(function (c) { return cab.indexOf(c) < 0 && C.opcionales.indexOf(c) < 0; });
    sal.sobran = cab.filter(function (c) { return c && C.cols.indexOf(c) < 0; });
    if (sal.faltan.length) { sal.errores.push({ linea: 1, motivo: 'faltan columnas: ' + sal.faltan.join(', ') }); return sal; }
    f.slice(1).forEach(function (fila, i) {
      var o = {}; cab.forEach(function (c, j) { if (C.cols.indexOf(c) >= 0) o[c] = fila[j]; });
      var r = limpia(o, C);
      if (r.error) sal.errores.push({ linea: i + 2, motivo: r.error }); else sal.movs.push(r.mov);
    });
    return sal;
  }
  /* El CSV para contador: las columnas en su orden, todo entre comillas y con CRLF. La marca BOM la pone quien lo baja. */
  function escribe(movs, C) {
    function celda(x) {
      var s = String(x == null ? '' : x);
      // Una celda que empieza con =, +, - o @ se abriría en Excel como fórmula: va con un apóstrofo delante.
      if (/^[=+@]/.test(s) || /^-(?!\d+(\.\d+)?$)/.test(s)) s = "'" + s;
      return '"' + s.replace(/"/g, '""') + '"';
    }
    return [C.cols.map(celda).join(',')].concat(movs.map(function (m) {
      return C.cols.map(function (c) {
        var v = m[c];
        if (c === 'tipo_cambio') v = (+v || 0).toFixed(6).replace(/0+$/, '').replace(/\.$/, '');
        else if (/^(monto_original|subtotal_mxn|iva_mxn|total_mxn)$/.test(c)) v = (+v || 0).toFixed(2);
        return celda(v);
      }).join(',');
    })).join('\r\n');
  }
  /* Para no duplicar al importar dos veces el mismo archivo sin id. */
  function clave(m) {
    return [m.fecha, m.tipo, String(m.proveedor_cliente || '').toLowerCase(), String(m.concepto || '').toLowerCase(), cent(m.total_mxn)].join('|');
  }

  /* El resumen de un año. Todo se suma en centavos. El flujo usa el total (con IVA); lo deducible, el subtotal. */
  function resumen(movs, anio) {
    var meses = [], i, R;
    for (i = 0; i < 12; i++) meses.push({ ingresos: 0, gastos: 0, n: 0 });
    R = { n: 0, ingresos: 0, gastos: 0,
      ded: { cfdi: 0, extranjero: 0, sin_respaldo: 0, revisar: 0, no: 0 },
      iva: { trasladado: 0, acreditable: 0, no_acreditable: 0 },
      ojo: { estimados: 0, pendientes: 0, sin_rfc: 0, descuadre: 0 } };
    movs.forEach(function (m) {
      if (+String(m.fecha).slice(0, 4) !== +anio) return;
      var me = meses[+String(m.fecha).slice(5, 7) - 1], tot = cent(m.total_mxn), sub = cent(m.subtotal_mxn), iva = cent(m.iva_mxn);
      if (!me) return;
      R.n++; me.n++;
      if (m.tipo === 'ingreso') { R.ingresos += tot; me.ingresos += tot; R.iva.trasladado += iva; }
      else {
        R.gastos += tot; me.gastos += tot;
        if (m.acreditable_iva === 'SI') R.iva.acreditable += iva; else R.iva.no_acreditable += iva;
        if (m.deducible_isr === 'SI') R.ded[m.comprobante === 'CFDI' ? 'cfdi' : m.comprobante === 'INVOICE_EXTRANJERO' ? 'extranjero' : 'sin_respaldo'] += sub;
        else R.ded[m.deducible_isr === 'REVISAR' ? 'revisar' : 'no'] += sub;
      }
      if (m.estatus === 'ESTIMADO') R.ojo.estimados++;
      if (m.comprobante === 'PENDIENTE') R.ojo.pendientes++;
      if (m.comprobante === 'RECIBO_SIN_RFC') R.ojo.sin_rfc++;
      if (Math.abs(tot - sub - iva) > 1) R.ojo.descuadre++;
    });
    function p(c) { return c / 100; }
    return { n: R.n, ingresos: p(R.ingresos), gastos: p(R.gastos), neto: p(R.ingresos - R.gastos),
      meses: meses.map(function (x) { return { ingresos: p(x.ingresos), gastos: p(x.gastos), neto: p(x.ingresos - x.gastos), n: x.n }; }),
      ded: { cfdi: p(R.ded.cfdi), extranjero: p(R.ded.extranjero), sin_respaldo: p(R.ded.sin_respaldo), revisar: p(R.ded.revisar), no: p(R.ded.no) },
      iva: { trasladado: p(R.iva.trasladado), acreditable: p(R.iva.acreditable), no_acreditable: p(R.iva.no_acreditable), balance: p(R.iva.trasladado - R.iva.acreditable) },
      ojo: R.ojo };
  }

  var api = { numero: numero, fecha: fecha, calcula: calcula, limpia: limpia, lee: lee, escribe: escribe, clave: clave, resumen: resumen, r2: r2 };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.AvTesoreria = api;
})(typeof window !== 'undefined' ? window : this);
