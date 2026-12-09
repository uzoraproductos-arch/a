/* Ronda 72: el recuadro de las alertas por correo (herramientas/alertas.py) y las ligas del correo.
   - Suscribirse: manda el correo y los temas a la función «alertas», que guarda la suscripción inactiva y envía el
     correo de confirmación. La respuesta es la misma haya o no una suscripción con ese correo.
   - ?confirma=<llave> y ?baja=<llave> (las ligas del correo): confirman o borran la suscripción y se quitan de la
     dirección. Nada se guarda en el navegador y todo se pinta como texto. */
(function () {
  'use strict';
  var C = window.AvAcceso && window.AvAcceso.config;
  var caja = document.getElementById('alertas');
  if (!caja || !C || !C.funciones) return;
  var forma = document.getElementById('avAlForm'), est = document.getElementById('avAlEst'), campo = document.getElementById('avAlCorreo');
  var LLAVE = /^[0-9a-f]{48}$/, CORREO = /^[^\s@,<>]+@[^\s@,<>]+\.[a-z]{2,24}$/i;

  function dice(texto, clase) {
    est.textContent = texto;
    est.className = 'av-al-est' + (clase ? ' ' + clase : '');
  }
  function pide(cuerpo) {
    return fetch(C.funciones + '/alertas', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j.estado = r.status; return j; }); });
  }

  // Las ligas del correo.
  var p = new URLSearchParams(location.search), que = p.get('confirma') ? 'confirma' : p.get('baja') ? 'baja' : '';
  if (que) {
    var llave = p.get(que);
    p.delete('confirma'); p.delete('baja');
    try { history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : '') + '#alertas'); } catch (e) { /* sin historial */ }
    caja.scrollIntoView();
    if (!LLAVE.test(llave)) dice('La liga no es válida. Revisa que esté completa.', 'av-al-mal');
    else {
      dice(que === 'baja' ? 'Dándote de baja…' : 'Confirmando tu suscripción…');
      pide({ accion: que, token: llave }).then(function (j) {
        if (que === 'baja') dice(j.ok ? 'Listo: te dimos de baja y borramos tu correo de la lista.' : (j.error || 'No pudimos darte de baja; intenta de nuevo.'), j.ok ? 'av-al-bien' : 'av-al-mal');
        else dice(j.ok ? 'Suscripción confirmada. Puedes darte de baja cuando quieras con la liga de tu correo.' : (j.error || 'Esa liga ya no sirve: venció o ya se usó para darse de baja. Vuelve a suscribirte.'), j.ok ? 'av-al-bien' : 'av-al-mal');
      }).catch(function () { dice('No hay conexión con el servidor; abre la liga de nuevo en un momento.', 'av-al-mal'); });
    }
  }

  forma.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var correo = (campo.value || '').trim(), temas = [];
    forma.querySelectorAll('input[name="tema"]:checked').forEach(function (x) { temas.push(x.value); });
    if (!CORREO.test(correo)) { dice('Revisa tu correo: no tiene forma de correo.', 'av-al-mal'); campo.focus(); return; }
    if (!temas.length) { dice('Elige al menos un tema.', 'av-al-mal'); return; }
    var boton = forma.querySelector('button[type="submit"]');
    boton.disabled = true;
    dice('Enviando…');
    pide({ accion: 'alta', correo: correo, temas: temas }).then(function (j) {
      if (j.ok) { dice('Revisa tu correo: te mandamos una liga para confirmar. Si no llega en unos minutos, busca en correo no deseado.', 'av-al-bien'); campo.value = ''; }
      else dice(j.error || 'No pudimos anotarte; intenta de nuevo.', 'av-al-mal');
    }).catch(function () { dice('No hay conexión con el servidor; intenta de nuevo en un momento.', 'av-al-mal'); })
      .then(function () { boton.disabled = false; });
  });
})();
