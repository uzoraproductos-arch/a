// alertas: las alertas por correo (Ronda 72).
//   alta      alguien deja su correo y sus temas en el recuadro de la página. Nace inactiva y se le manda un
//             correo para confirmar (doble confirmación): así nadie suscribe a otra persona. Si el correo no
//             puede salir, la suscripción no se queda guardada.
//   confirma  la liga del correo: activa la suscripción.
//   baja      la liga de baja en un clic: borra el renglón.
//   resumen   el flujo diario (con RADAR_TOKEN) pregunta cuántos borradores hay en «Redacción» y cuántas
//             publicaciones esperan en «Ágora», y solo si hay alguno le manda UN correo a la administración,
//             con los dos conteos y la liga al panel. Nunca el texto de un tercero.
// Los secretos (RESEND_API_KEY, ADMIN_NOTIFY_EMAIL, RESEND_FROM, RADAR_TOKEN) viven solo en Supabase. Aquí no se
// guarda la huella de la conexión junto al correo: la huella solo sirve para el límite. Esta función no manda
// todavía las alertas mismas: solo anota, confirma y da de baja.
import { correo, correoConfirma, correoResumen, igual, temas, token } from "../_comun/alertas.ts";
import { base, dentroDelLimite, huellaIp, leeJson, responde, SITIO, sirve } from "../_comun/comun.ts";

/** Manda un correo por Resend. Devuelve si salió; nunca lanza ni escribe la llave o el destinatario en la bitácora. */
async function manda(para: string, m: { subject: string; text: string }): Promise<boolean> {
  try {
    const llave = Deno.env.get("RESEND_API_KEY");
    if (!llave) return false;
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: "Bearer " + llave, "Content-Type": "application/json" },
      body: JSON.stringify({ from: Deno.env.get("RESEND_FROM") || "Auditavisión <onboarding@resend.dev>", to: [para], subject: m.subject, text: m.text }),
      signal: AbortSignal.timeout(6000),
    });
    if (!r.ok) console.warn("alertas: Resend no aceptó el correo (HTTP " + r.status + ")");
    await r.body?.cancel();
    return r.ok;
  } catch (e) {
    console.warn("alertas: no se pudo mandar el correo (" + (e instanceof Error ? e.name : "error") + ")");
    return false;
  }
}

sirve(async (req) => {
  const j = await leeJson(req, 2000);
  const accion = j && j.accion;
  const db = base();

  if (accion === "resumen") {
    const llave = Deno.env.get("RADAR_TOKEN") ?? "";
    if (typeof j!.llave !== "string" || llave.length < 32 || !igual(j!.llave, llave)) return responde(req, { ok: false, error: "solo el flujo diario" }, 401);
    const { data, error } = await db.rpc("pendientes_admin");
    if (error) throw error;
    const m = correoResumen(SITIO, Number(data?.redaccion ?? 0), Number(data?.agora ?? 0));
    if (!m) return responde(req, { ok: true, enviado: false, motivo: "sin pendientes" });
    const para = Deno.env.get("ADMIN_NOTIFY_EMAIL");
    if (!para || !Deno.env.get("RESEND_API_KEY")) return responde(req, { ok: true, enviado: false, motivo: "faltan los secretos del correo" });
    // Un resumen al día, lo pida quien lo pida.
    if (!(await dentroDelLimite(db, "flujo", "alertas-resumen", 1, 72000))) return responde(req, { ok: true, enviado: false, motivo: "ya salió hoy" });
    return responde(req, { ok: true, enviado: await manda(para, m), redaccion: data.redaccion, agora: data.agora });
  }

  const huella = await huellaIp(req);

  if (accion === "confirma" || accion === "baja") {
    const tok = token(j!.token);
    if (!tok) return responde(req, { ok: false, error: "La liga no es válida." }, 400);
    if (!(await dentroDelLimite(db, huella, "alertas-liga", 20, 3600))) return responde(req, { ok: false, error: "Demasiados intentos; prueba más tarde." }, 429);
    const { data, error } = await db.rpc(accion === "baja" ? "alertas_baja" : "alertas_confirma", { p_token: tok });
    if (error) throw error;
    // La baja contesta igual exista o no el renglón: el correo ya no está en la lista.
    return responde(req, accion === "baja" ? { ok: true, baja: true } : { ok: data === true, confirmada: data === true });
  }

  if (accion === "alta") {
    const c = correo(j!.correo), t = temas(j!.temas);
    if (!c) return responde(req, { ok: false, error: "Revisa tu correo: no tiene forma de correo." }, 400);
    if (!t) return responde(req, { ok: false, error: "Elige al menos un tema." }, 400);
    // Tres altas por hora desde la misma conexión, y un tope diario para todas: cada alta manda un correo.
    if (!(await dentroDelLimite(db, huella, "alertas-alta", 3, 3600))) return responde(req, { ok: false, error: "Demasiados intentos; prueba más tarde." }, 429);
    if (!Deno.env.get("RESEND_API_KEY") || !(await dentroDelLimite(db, "todas", "alertas-dia", 60, 86400))) {
      return responde(req, { ok: false, pendiente: true, error: "Por ahora no podemos mandar el correo de confirmación. Intenta más tarde." }, 503);
    }
    const { data, error } = await db.rpc("alertas_alta", { p_correo: c, p_temas: t });
    if (error) throw error;
    if (data && typeof data.token === "string") {
      const salio = await manda(c, correoConfirma(SITIO, data.token, t));
      if (!salio) {
        // Sin correo no hay cómo confirmar: no se queda guardado lo que nadie podrá confirmar.
        await db.rpc("alertas_baja", { p_token: data.token });
        return responde(req, { ok: false, pendiente: true, error: "No pudimos mandar el correo de confirmación. Intenta más tarde." }, 503);
      }
    }
    // La misma respuesta para una alta nueva, una repetida o una ya activa: no se dice si un correo ya estaba.
    return responde(req, { ok: true, confirma: true });
  }

  return responde(req, { ok: false, error: "Acción desconocida." }, 400);
});
