// agora: El Ágora en vivo, con moderación previa (Ronda 63). La red social cívica de Comunidad
// (participa.html y agora.html) lee de aquí el muro compartido y manda aquí lo que alguien quiere publicar.
//
//   * muro:     los hilos publicados con sus réplicas publicadas (agora_muro). Solo lectura.
//   * hilo:     un hilo nuevo. Entra siempre «pendiente»: no se ve en el muro hasta que la administración lo aprueba.
//   * replica:  una réplica a un hilo publicado. También entra «pendiente».
//   * apoyo:    respaldar (o dejar de respaldar) un hilo publicado: uno por huella.
//   * reporte:  avisar de contenido indebido o pedir el retiro de una publicación. No oculta nada solo.
//   * estados:  en qué va lo que este navegador envió (solo el estado de cada id, nunca el texto).
//
// Esta función nunca publica: no escribe ningún estado. Aprobar, rechazar, ocultar y fijar son de la administración,
// con dos factores, desde el panel (agora_modera y agora_fija, con es_admin()).
//
// De quien publica se guarda su seudónimo y su texto, ya sin correo, RFC, CURP ni teléfono (sinIdentidad, en
// _comun/agora.ts). No se guarda su nombre, su correo ni la huella de su conexión: la huella solo sirve para el
// límite, como en las demás funciones, y, mezclada con un identificador al azar del navegador, para no contar dos
// veces el mismo respaldo o el mismo reporte.
import { entero, ids, revisaHilo, revisaReplica, revisaReporte, sesion } from "../_comun/agora.ts";
import { base, dentroDelLimite, huellaIp, leeJson, responde, sha256, sirve } from "../_comun/comun.ts";

const RECIBIDO = "Recibido: pasa a revisión antes de publicarse en el muro.";
const DESPACIO = "Vas muy rápido. Espera un rato y vuelve a intentarlo.";
const LLENA = "La cola de revisión está llena por ahora. Inténtalo más tarde.";

sirve(async (req) => {
  const j = await leeJson(req, 8000);
  const accion = j && typeof j.accion === "string" ? j.accion : "";
  if (!j || !accion) return responde(req, { ok: false, error: "Falta la acción." }, 400);
  const db = base();

  if (accion === "muro") {
    const s = sesion(j.sesion);
    const huella = s ? await sha256((await huellaIp(req)) + "|" + s) : null;
    const { data, error } = await db.rpc("agora_muro", { p_limite: 80, p_huella: huella });
    if (error) throw error;
    return responde(req, { ok: true, hilos: data ?? [] });
  }

  if (accion === "estados") {
    const { data, error } = await db.rpc("agora_estados", { p_hilos: ids(j.hilos), p_replicas: ids(j.replicas) });
    if (error) throw error;
    return responde(req, { ok: true, ...(data as Record<string, unknown>) });
  }

  const ip = await huellaIp(req);

  if (accion === "hilo") {
    const r = revisaHilo(j);
    if (!r.ok) return responde(req, r, 400);
    // Cinco hilos por hora desde la misma conexión: es un debate, no un altavoz.
    if (!(await dentroDelLimite(db, ip, "agora-hilo", 5, 3600))) return responde(req, { ok: false, error: DESPACIO }, 429);
    const { data, error } = await db.rpc("agora_anota_hilo", { p: r.hilo });
    if (error) throw error;
    if (data === null) return responde(req, { ok: false, error: LLENA }, 503);
    return responde(req, { ok: true, id: data, pendiente: true, mensaje: RECIBIDO, hilo: r.hilo });
  }

  if (accion === "replica") {
    const r = revisaReplica(j);
    if (!r.ok) return responde(req, r, 400);
    if (!(await dentroDelLimite(db, ip, "agora-replica", 15, 3600))) return responde(req, { ok: false, error: DESPACIO }, 429);
    const { data, error } = await db.rpc("agora_anota_replica", { p: r.replica });
    if (error) {
      if (/no está publicado/.test(error.message ?? "")) return responde(req, { ok: false, error: "Ese hilo ya no está en el muro." }, 404);
      throw error;
    }
    if (data === null) return responde(req, { ok: false, error: LLENA }, 503);
    return responde(req, { ok: true, id: data, pendiente: true, mensaje: RECIBIDO, replica: r.replica });
  }

  const s = sesion(j.sesion);
  if (!s) return responde(req, { ok: false, error: "Falta el identificador del navegador." }, 400);
  const huella = await sha256(ip + "|" + s);

  if (accion === "apoyo") {
    const hilo = entero(j.hilo_id);
    if (!hilo) return responde(req, { ok: false, error: "Falta el hilo." }, 400);
    if (!(await dentroDelLimite(db, ip, "agora-apoyo", 60, 3600))) return responde(req, { ok: false, error: DESPACIO }, 429);
    const { data, error } = await db.rpc("agora_apoya", { p_hilo: hilo, p_huella: huella, p_quita: j.quita === true });
    if (error) {
      if (/no está publicado/.test(error.message ?? "")) return responde(req, { ok: false, error: "Ese hilo ya no está en el muro." }, 404);
      throw error;
    }
    return responde(req, { ok: true, ...(data as Record<string, unknown>) });
  }

  if (accion === "reporte") {
    const r = revisaReporte(j);
    if (!r.ok) return responde(req, r, 400);
    if (!(await dentroDelLimite(db, ip, "agora-reporte", 10, 3600))) return responde(req, { ok: false, error: DESPACIO }, 429);
    const { data, error } = await db.rpc("agora_reporta", {
      p_tipo: r.reporte.tipo, p_id: r.reporte.id, p_motivo: r.reporte.motivo, p_detalle: r.reporte.detalle, p_huella: huella,
    });
    if (error) {
      if (/no está en el muro/.test(error.message ?? "")) return responde(req, { ok: false, error: "Esa publicación ya no está en el muro." }, 404);
      throw error;
    }
    return responde(req, { ok: true, nuevo: data === true, mensaje: "Recibido: la administración lo revisará." });
  }

  return responde(req, { ok: false, error: "Acción desconocida." }, 400);
});
