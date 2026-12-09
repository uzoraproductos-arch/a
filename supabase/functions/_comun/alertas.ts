// Lo que no toca la red de las alertas por correo (Ronda 72): qué correo y qué temas se aceptan, la forma de la llave
// y el texto de los dos correos (la confirmación y el resumen diario de la administración). Sin nada propio de Deno:
// lo prueban supabase/pruebas/alertas_casos.ts (con Deno) y herramientas/prueba_alertas.py (con Node).

/** Los temas a los que alguien se puede suscribir. Son los de la tabla y los del recuadro de la página. */
export const TEMAS = ["noticiero", "auditorias", "antilavado", "fiscal"];
export const TEMA_NOMBRE: Record<string, string> = {
  noticiero: "Notas verificadas del Noticiero",
  auditorias: "Nuevas investigaciones y Auditorías en imágenes",
  antilavado: "Antilavado para inmobiliarias",
  fiscal: "Fiscal y reforma",
};
/** La página donde vive el recuadro: ahí llegan las ligas de confirmar y de baja. */
export const PAGINA = "noticias-relevantes.html";
export const PANEL = "administracion-codigos.html";

const CORREO = /^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)+$/;
const TOKEN = /^[0-9a-f]{48}$/;

/** El correo en minúsculas y sin espacios, o null si no tiene forma de correo. */
export function correo(v: unknown): string | null {
  if (typeof v !== "string") return null;
  const c = v.trim().toLowerCase();
  if (c.length < 6 || c.length > 254 || !CORREO.test(c) || c.includes("..")) return null;
  const tld = c.slice(c.lastIndexOf(".") + 1);
  return /^[a-z]{2,24}$/.test(tld) ? c : null;
}

/** Los temas elegidos, sin repetir y en el orden de TEMAS; null si no hay ninguno válido o viene algo que no es un tema. */
export function temas(v: unknown): string[] | null {
  if (!Array.isArray(v) || !v.length || v.length > 8) return null;
  if (v.some((x) => typeof x !== "string" || !TEMAS.includes(x))) return null;
  return TEMAS.filter((t) => v.includes(t));
}

export function token(v: unknown): string | null {
  return typeof v === "string" && TOKEN.test(v) ? v : null;
}

/** Compara dos llaves sin cortar al primer carácter distinto. */
export function igual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

export function ligas(sitio: string, tok: string): { confirma: string; baja: string } {
  const b = sitio.replace(/\/?$/, "/") + PAGINA;
  return { confirma: b + "?confirma=" + tok + "#alertas", baja: b + "?baja=" + tok + "#alertas" };
}

/** El correo de confirmación: dice qué se pidió, cómo confirmarlo y cómo borrarse. Nada más. */
export function correoConfirma(sitio: string, tok: string, elegidos: string[]): { subject: string; text: string } {
  const l = ligas(sitio, tok);
  return {
    subject: "Confirma tus alertas de Auditavisión",
    text: [
      "Alguien pidió recibir en este correo las alertas de Auditavisión sobre:",
      "",
      ...elegidos.map((t) => "- " + (TEMA_NOMBRE[t] ?? t)),
      "",
      "Si fuiste tú, confírmalo aquí:",
      l.confirma,
      "",
      "Si no fuiste tú, no hagas nada: sin confirmar, este correo se borra solo en 7 días. Para borrarlo ahora:",
      l.baja,
      "",
      "Cada alerta traerá su liga para darte de baja en un clic. No compartimos tu correo ni mandamos publicidad.",
    ].join("\n"),
  };
}

/** El resumen diario de la administración: solo cuántos, nunca el texto de un tercero. null si no hay nada. */
export function correoResumen(sitio: string, redaccion: number, agora: number): { subject: string; text: string } | null {
  const r = Number.isFinite(redaccion) && redaccion > 0 ? Math.floor(redaccion) : 0;
  const a = Number.isFinite(agora) && agora > 0 ? Math.floor(agora) : 0;
  if (r + a === 0) return null;
  return {
    subject: "[Auditavisión] Pendientes de hoy: " + r + " en Redacción, " + a + " en Ágora",
    text: [
      "Esto espera tu revisión en el panel:",
      "",
      "- Redacción: " + r + (r === 1 ? " borrador" : " borradores"),
      "- Ágora: " + a + (a === 1 ? " publicación pendiente" : " publicaciones pendientes"),
      "",
      "Ábrelo aquí: " + sitio.replace(/\/?$/, "/") + PANEL,
      "",
      "Este aviso sale una vez al día y solo cuando hay algo pendiente.",
    ].join("\n"),
  };
}
