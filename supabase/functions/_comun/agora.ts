// El Ágora en vivo (Ronda 63): lo que la función «agora» revisa antes de tocar la base, sin red, para poder
// probarlo (supabase/pruebas/agora_casos.ts). Es el segundo candado contra datos personales: el primero es el
// aviso del navegador (assets/auditor/js/agora.js) y el tercero, la restricción de las tablas
// (agora_sin_datos de la migración 20261204000001).
//
// Toda publicación sale de aquí lista para entrar «pendiente»: este módulo nunca decide un estado. Publicar es
// solo de la administración, con dos factores, desde el panel (agora_modera).
import { sinIdentidad } from "./anonimo.ts";

/** Las etiquetas del compositor (AGORA_COMPONE de apartados.py; «aporte» viaja como «dato_doc»). */
export const POSTURAS = ["dato_doc", "pregunta", "replica", "alerta"];
/** Los temas del muro (AGORA_TEMAS de apartados.py). */
export const TEMAS = ["presupuesto", "megaobras", "deuda", "municipios", "salud", "ambiente", "antilavado", "fiscal", "fraude",
  "legislativo", "judicial", "politicos", "general"];
/** Los tipos de réplica. */
export const TIPOS = ["contrapunto", "coincidencia", "dato", "pregunta"];
/** Los motivos de un reporte ciudadano. «retiro» es de quien publicó y quiere que se quite. */
export const MOTIVOS = ["datos_personales", "odio", "suplantacion", "spam", "retiro", "otro"];
/** Los topes de cada texto, los mismos de las tablas. */
export const TOPES = { tesis: [8, 160], contenido: [8, 1200], replica: [4, 800], detalle: [0, 300], fuente: [0, 400] };

const LIGA = /https:\/\/[^\s<>"']+/g;
const MARCA = "";
const SEUDONIMO = /^@[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_.-]{2,30}$/;
/** Seudónimo sí, suplantación no: nadie firma como la plataforma ni como su administración. */
const RESERVADO = /auditavisi[oó]n|^@admin|administra|moderador|soporte/i;

/**
 * El texto sin correo, CURP, RFC ni teléfono (sinIdentidad), renglón por renglón para conservar los párrafos.
 * Las ligas https se apartan antes: una dirección del DOF puede traer muchos dígitos y no es un teléfono.
 */
export function limpia(t: string): string {
  return t.replace(/\r\n?/g, "\n").split(MARCA).join("").split("\n").map((linea) => {
    const ligas: string[] = [];
    const sin = linea.replace(LIGA, (m) => { ligas.push(m); return " " + MARCA + " "; });
    let i = 0;
    return sinIdentidad(sin).replace(new RegExp(MARCA, "g"), () => ligas[i++] ?? "");
  }).join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

/** Lo que la tabla rechazaría (agora_sin_datos): un correo, diez dígitos seguidos, una CURP, un RFC o un teléfono. */
export function traeIdentidad(t: string): boolean {
  const s = t.replace(LIGA, " ");
  return /[^\s@]+@[^\s@]+\.[^\s@]+/.test(s) || /\d{10,}/.test(s) ||
    /(^|[^A-Za-z0-9])[A-Za-zÑñ]{4}\d{6}[HMhm][A-Za-zÑñ]{5}[A-Za-z0-9]\d($|[^A-Za-z0-9])/.test(s) ||
    /(^|[^A-Za-z0-9])[A-Za-zÑñ&]{3,4}-?\d{6}-?[A-Za-z0-9]{3}($|[^A-Za-z0-9])/.test(s) ||
    /(^|[^0-9$,.])\(?\d{2,3}\)?[ .-]\d{3,4}[ .-]\d{4}($|[^0-9,.])/.test(s);
}

function corta(v: unknown, [min, max]: number[]): string | null {
  if (typeof v !== "string" || v.length > max * 4) return null;
  const t = limpia(v);
  return t.length >= min && t.length <= max ? t : null;
}

/** El seudónimo: con arroba, de 2 a 30 letras, números, punto, guion o guion bajo, y que no suplante a la plataforma. */
export function seudonimo(v: unknown): string | null {
  if (typeof v !== "string") return null;
  const t = v.trim();
  return SEUDONIMO.test(t) && !RESERVADO.test(t) && !traeIdentidad(t) ? t : null;
}

/** La fuente es opcional; si viene, solo https, sin arroba y de 400 caracteres como mucho. null = sin fuente; false = mal. */
export function fuente(v: unknown): string | null | false {
  if (v === undefined || v === null || v === "") return null;
  if (typeof v !== "string") return false;
  const t = v.trim();
  if (!t) return null;
  return t.length <= TOPES.fuente[1] && /^https:\/\/[^\s<>"'@]+\.[^\s<>"'@]+$/.test(t) ? t : false;
}

function color(v: unknown): string {
  return typeof v === "string" && /^#[0-9a-f]{6}$/.test(v) ? v : "#334155";
}

type Mal = { ok: false; error: string };
const mal = (error: string): Mal => ({ ok: false, error });
const DATOS = "Tu texto parece traer un correo, un RFC, una CURP o un teléfono. En el Ágora no se publican datos personales: quítalos e inténtalo de nuevo.";
const FIRMA = "Tu seudónimo debe empezar con @ y llevar de 2 a 30 letras, números, punto, guion o guion bajo. No puede hacerse pasar por la plataforma.";
const LIGA_MAL = "La fuente debe ser un enlace que empiece con https://";

export type Hilo = { postura: string; tema_id: string; seudonimo: string; color: string; tesis: string; contenido: string; fuente_url: string | null };
/** Un hilo listo para la cola de revisión, o por qué no. */
export function revisaHilo(j: Record<string, unknown>): { ok: true; hilo: Hilo } | Mal {
  const s = seudonimo(j.seudonimo);
  if (!s) return mal(FIRMA);
  const tesis = corta(typeof j.tesis === "string" ? j.tesis.replace(/\s+/g, " ") : j.tesis, TOPES.tesis);
  const contenido = corta(j.contenido, TOPES.contenido);
  if (!tesis) return mal("Tu tesis debe tener de 8 a 160 caracteres.");
  if (!contenido) return mal("Tu argumento debe tener de 8 a 1,200 caracteres.");
  const f = fuente(j.fuente_url);
  if (f === false) return mal(LIGA_MAL);
  if (traeIdentidad(tesis) || traeIdentidad(contenido)) return mal(DATOS);
  const postura = typeof j.postura === "string" && POSTURAS.includes(j.postura) ? j.postura : null;
  if (!postura) return mal("Elige qué publicas: dato con documento, pregunta, réplica o alerta ciudadana.");
  const tema_id = typeof j.tema_id === "string" && TEMAS.includes(j.tema_id) ? j.tema_id : "general";
  return { ok: true, hilo: { postura, tema_id, seudonimo: s, color: color(j.color), tesis, contenido, fuente_url: f } };
}

export type Replica = { hilo_id: number; tipo: string; seudonimo: string; color: string; contenido: string; fuente_url: string | null };
/** Una réplica lista para la cola de revisión, o por qué no. */
export function revisaReplica(j: Record<string, unknown>): { ok: true; replica: Replica } | Mal {
  const hilo_id = entero(j.hilo_id);
  if (!hilo_id) return mal("Falta el hilo al que respondes.");
  const s = seudonimo(j.seudonimo);
  if (!s) return mal(FIRMA);
  const contenido = corta(j.contenido, TOPES.replica);
  if (!contenido) return mal("Tu réplica debe tener de 4 a 800 caracteres.");
  const f = fuente(j.fuente_url);
  if (f === false) return mal(LIGA_MAL);
  if (traeIdentidad(contenido)) return mal(DATOS);
  const tipo = typeof j.tipo === "string" && TIPOS.includes(j.tipo) ? j.tipo : "contrapunto";
  return { ok: true, replica: { hilo_id, tipo, seudonimo: s, color: color(j.color), contenido, fuente_url: f } };
}

export type Reporte = { tipo: "hilo" | "replica"; id: number; motivo: string; detalle: string | null };
/** Un reporte ciudadano listo para guardar, o por qué no. El detalle es opcional y también pasa por limpia(). */
export function revisaReporte(j: Record<string, unknown>): { ok: true; reporte: Reporte } | Mal {
  const tipo = j.tipo === "hilo" || j.tipo === "replica" ? j.tipo : null;
  const id = entero(j.id);
  if (!tipo || !id) return mal("Falta la publicación que reportas.");
  const motivo = typeof j.motivo === "string" && MOTIVOS.includes(j.motivo) ? j.motivo : null;
  if (!motivo) return mal("Elige el motivo del reporte.");
  let detalle: string | null = null;
  if (typeof j.detalle === "string" && j.detalle.trim()) {
    detalle = corta(j.detalle.replace(/\s+/g, " "), [1, TOPES.detalle[1]]);
    if (!detalle) return mal("El detalle del reporte pasa de 300 caracteres.");
    if (traeIdentidad(detalle)) return mal("No escribas datos personales en el reporte: basta con el motivo.");
  }
  return { ok: true, reporte: { tipo, id, motivo, detalle } };
}

/** Un id de la base: entero positivo. */
export function entero(v: unknown): number | null {
  return typeof v === "number" && Number.isSafeInteger(v) && v > 0 ? v : null;
}

/** Hasta 40 ids, para preguntar en qué va lo que alguien envió. */
export function ids(v: unknown): number[] {
  return Array.isArray(v) ? [...new Set(v.map(entero).filter((x): x is number => x !== null))].slice(0, 40) : [];
}

/** El identificador al azar del navegador con el que se deduplican los respaldos y los reportes. */
export function sesion(v: unknown): string | null {
  return typeof v === "string" && /^[a-z0-9]{16,40}$/.test(v) ? v : null;
}
