// Lo que no toca la red de los pagos con Mercado Pago (Ronda 86): la firma de las notificaciones, la referencia de
// cada intento, lo que se le manda a Mercado Pago y la revisión de lo que contesta. Así se prueba sin red
// (supabase/pruebas/pagos_mp_casos.ts, con Node en revision.py y con Deno).
//
// Tres reglas, cada una con su caso:
//   1. Una notificación sin la firma de Mercado Pago (x-signature, HMAC-SHA256 con MP_WEBHOOK_SECRET) no se atiende.
//   2. La notificación solo avisa: el estado, la moneda y el monto se le preguntan a Mercado Pago, y el monto debe ser
//      exactamente el del catálogo. Nada de lo que trae la notificación se usa para acreditar.
//   3. El mismo pago se acredita una vez: la referencia que se le pasa a la base es siempre el id del pago.
import { CATALOGO, MONEDA, type Producto } from "./catalogo_mp.ts";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export function producto(id: unknown): Producto | null {
  return typeof id === "string" && Object.prototype.hasOwnProperty.call(CATALOGO, id) ? CATALOGO[id] : null;
}

/** La referencia que viaja a Mercado Pago y vuelve en el pago: cuenta, producto e intento. Ningún dato personal. */
export function referencia(user: string, prod: string, intento: string): string {
  return [user, prod, intento].join("|");
}
export function leeReferencia(v: unknown): { user: string; producto: string; intento: string } | null {
  if (typeof v !== "string") return null;
  const p = v.split("|");
  if (p.length !== 3 || !UUID.test(p[0]) || !UUID.test(p[2]) || !producto(p[1])) return null;
  return { user: p[0], producto: p[1], intento: p[2] };
}

/** x-signature llega como «ts=1700000000,v1=abcdef…». */
export function leeFirma(cabecera: unknown): { ts: string; v1: string } | null {
  if (typeof cabecera !== "string" || cabecera.length > 400) return null;
  let ts = "", v1 = "";
  for (const parte of cabecera.split(",")) {
    const i = parte.indexOf("=");
    if (i < 0) continue;
    const k = parte.slice(0, i).trim(), v = parte.slice(i + 1).trim();
    if (k === "ts") ts = v;
    if (k === "v1") v1 = v.toLowerCase();
  }
  return /^\d{6,16}$/.test(ts) && /^[0-9a-f]{64}$/.test(v1) ? { ts, v1 } : null;
}

/** El texto que Mercado Pago firma: el id de la notificación (en minúsculas), el x-request-id y el ts. */
export function manifiesto(dataId: string, requestId: string, ts: string): string {
  return "id:" + dataId.toLowerCase() + ";request-id:" + requestId + ";ts:" + ts + ";";
}

export async function hmac(secreto: string, texto: string): Promise<string> {
  const e = new TextEncoder();
  const k = await crypto.subtle.importKey("raw", e.encode(secreto), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const f = await crypto.subtle.sign("HMAC", k, e.encode(texto));
  return [...new Uint8Array(f)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

/** Compara sin cortar al primer carácter distinto. */
export function igual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

export async function firmaValida(secreto: string, cabecera: unknown, requestId: unknown, dataId: unknown): Promise<boolean> {
  const f = leeFirma(cabecera);
  if (!f || !secreto || secreto.length < 16) return false;
  if (typeof requestId !== "string" || !/^[\w.:-]{1,120}$/.test(requestId)) return false;
  if (typeof dataId !== "string" || !/^[\w-]{1,64}$/.test(dataId)) return false;
  return igual(await hmac(secreto, manifiesto(dataId, requestId, f.ts)), f.v1);
}

/** El nivel de la sesión (aal) de un JWT que Supabase ya validó. */
export function aal(jwt: string): string {
  try {
    const b = jwt.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const j = JSON.parse(atob(b + "===".slice((b.length + 3) % 4)));
    return typeof j.aal === "string" ? j.aal : "aal1";
  } catch {
    return "aal1";
  }
}

/** Credenciales de prueba: las de Mercado Pago empiezan con TEST-. */
export function esPrueba(token: string | undefined | null): boolean {
  return typeof token === "string" && token.startsWith("TEST-");
}

type Urls = { vuelta: string; aviso: string };

/** Un paquete de tokens: Checkout Pro. No se excluye ningún medio: tarjeta, saldo de Mercado Pago y efectivo. */
export function cuerpoPreference(id: string, p: Producto, ref: string, u: Urls) {
  return {
    items: [{ id, title: p.titulo, quantity: 1, currency_id: MONEDA, unit_price: p.precio }],
    external_reference: ref,
    back_urls: { success: u.vuelta + "?pago=ok", pending: u.vuelta + "?pago=pendiente", failure: u.vuelta + "?pago=fallo" },
    auto_return: "approved",
    notification_url: u.aviso,
    statement_descriptor: "AUDITAVISION",
  };
}

/** Un plan: suscripción mensual con tarjeta (preapproval). */
export function cuerpoPreapproval(p: Producto, ref: string, correo: string, u: Urls) {
  return {
    reason: p.titulo,
    external_reference: ref,
    payer_email: correo,
    back_url: u.vuelta + "?pago=plan",
    status: "pending",
    auto_recurring: { frequency: 1, frequency_type: "months", transaction_amount: p.precio, currency_id: MONEDA },
  };
}

export type Revision =
  | { ok: true; intento: string; user: string; producto: string; tokens: number; pago: string; estado: string }
  | { ok: false; motivo: string; intento?: string; estado?: string };

/** Revisa lo que Mercado Pago contesta de un pago (GET /v1/payments/{id}) contra el catálogo. `refExtra` es la
 *  referencia de su suscripción, para los cobros recurrentes que no la repiten. */
export function revisaPago(d: unknown, modoPrueba: boolean, refExtra?: unknown): Revision {
  const x = (d && typeof d === "object" ? d : {}) as Record<string, unknown>;
  const ref = leeReferencia(x.external_reference) ?? leeReferencia(refExtra);
  if (!ref) return { ok: false, motivo: "sin_referencia" };
  const estado = typeof x.status === "string" ? x.status.slice(0, 40) : "desconocido";
  const pago = typeof x.id === "number" || typeof x.id === "string" ? String(x.id) : "";
  if (!/^[0-9A-Za-z_-]{1,64}$/.test(pago)) return { ok: false, motivo: "sin_id", intento: ref.intento, estado };
  if (estado !== "approved") return { ok: false, motivo: "no_aprobado", intento: ref.intento, estado };
  if (x.currency_id !== MONEDA) return { ok: false, motivo: "moneda", intento: ref.intento, estado: "moneda_distinta" };
  const p = producto(ref.producto)!;
  if (typeof x.transaction_amount !== "number" || x.transaction_amount !== p.precio) {
    return { ok: false, motivo: "monto", intento: ref.intento, estado: "monto_distinto" };
  }
  // Un pago de prueba no acredita con credenciales de producción.
  if (x.live_mode === false && !modoPrueba) return { ok: false, motivo: "prueba_en_produccion", intento: ref.intento, estado: "pago_de_prueba" };
  return { ok: true, intento: ref.intento, user: ref.user, producto: ref.producto, tokens: p.tokens, pago, estado };
}

export type Aviso = { firma: unknown; requestId: unknown; dataId: unknown; tipo: unknown };
export type Manos = {
  secreto: string;
  modoPrueba: boolean;
  /** Pregunta a Mercado Pago; null si no existe; lanza si no contestó. */
  consulta: (que: "payment" | "preapproval" | "authorized_payment", id: string) => Promise<unknown>;
  acredita: (intento: string, pago: string, tokens: number, estado: string) => Promise<unknown>;
  anota: (intento: string, estado: string, mpId?: string) => Promise<unknown>;
};

/** Atiende una notificación. Devuelve el código HTTP y qué hizo. 401: sin firma. 200: atendida o sin nada que hacer
 *  (Mercado Pago no la repite). Si la consulta lanza, la función contesta 500 y Mercado Pago la vuelve a mandar. */
export async function procesa(a: Aviso, m: Manos): Promise<{ estado: number; hizo: string }> {
  if (!(await firmaValida(m.secreto, a.firma, a.requestId, a.dataId))) return { estado: 401, hizo: "firma" };
  const id = String(a.dataId);
  if (a.tipo === "subscription_preapproval") {
    const s = await m.consulta("preapproval", id) as Record<string, unknown> | null;
    const ref = leeReferencia(s?.external_reference);
    if (!ref) return { estado: 200, hizo: "sin_referencia" };
    await m.anota(ref.intento, "plan_" + String(s?.status ?? "desconocido").slice(0, 30), id);
    return { estado: 200, hizo: "plan_anotado" };
  }
  let pago: unknown = null, refExtra: unknown;
  if (a.tipo === "subscription_authorized_payment") {
    const c = await m.consulta("authorized_payment", id) as Record<string, unknown> | null;
    const pid = (c?.payment as Record<string, unknown> | undefined)?.id;
    if (pid == null) return { estado: 200, hizo: "sin_pago" };
    if (typeof c?.preapproval_id === "string") refExtra = ((await m.consulta("preapproval", c.preapproval_id)) as Record<string, unknown> | null)?.external_reference;
    pago = await m.consulta("payment", String(pid));
  } else if (a.tipo === "payment") {
    pago = await m.consulta("payment", id);
  } else {
    return { estado: 200, hizo: "otro_tipo" };
  }
  if (!pago) return { estado: 200, hizo: "sin_pago" };
  const r = revisaPago(pago, m.modoPrueba, refExtra);
  if (!r.ok) {
    if (r.intento && r.estado) await m.anota(r.intento, r.estado);
    return { estado: 200, hizo: r.motivo };
  }
  await m.acredita(r.intento, r.pago, r.tokens, r.estado);
  return { estado: 200, hizo: "acreditado" };
}
