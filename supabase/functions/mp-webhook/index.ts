// mp-webhook: recibe las notificaciones de Mercado Pago (Ronda 86). No la llama el navegador.
//   1. Valida la firma (x-signature + x-request-id, HMAC-SHA256 con MP_WEBHOOK_SECRET): sin ella, 401 y nada más.
//   2. Le pregunta a Mercado Pago el pago o la suscripción de verdad (la notificación solo trae un id).
//   3. Acredita solo si está aprobado, en MXN y por el monto exacto del catálogo, y una sola vez por pago
//      (billetera_acredita_pago es idempotente).
// La lógica vive en _comun/pagos_mp.ts (procesa), que se prueba sin red. Aquí no se escribe en la bitácora la firma,
// la llave ni un correo.
import { base } from "../_comun/comun.ts";
import { esPrueba, procesa } from "../_comun/pagos_mp.ts";

const API = "https://api.mercadopago.com";
const RUTA = { payment: "/v1/payments/", preapproval: "/preapproval/", authorized_payment: "/authorized_payments/" };
const json = (cuerpo: unknown, estado: number) =>
  new Response(JSON.stringify(cuerpo), { status: estado, headers: { "Content-Type": "application/json; charset=utf-8" } });

Deno.serve(async (req) => {
  if (req.method !== "POST") return json({ ok: false }, 405);
  const token = Deno.env.get("MP_ACCESS_TOKEN") ?? "", secreto = Deno.env.get("MP_WEBHOOK_SECRET") ?? "";
  if (!token || secreto.length < 16) return json({ ok: false, pendiente: true }, 503);
  try {
    const u = new URL(req.url);
    let cuerpo: Record<string, unknown> = {};
    try {
      const t = await req.text();
      if (t.length <= 20000) cuerpo = JSON.parse(t || "{}");
    } catch { /* sin cuerpo: bastan los parámetros */ }
    const dato = cuerpo.data as Record<string, unknown> | undefined;
    const dataId = u.searchParams.get("data.id") ?? (dato?.id != null ? String(dato.id) : null);
    const tipo = u.searchParams.get("type") ?? cuerpo.type;
    const db = base();
    const r = await procesa({ firma: req.headers.get("x-signature"), requestId: req.headers.get("x-request-id"), dataId, tipo }, {
      secreto,
      modoPrueba: esPrueba(token),
      consulta: async (que, id) => {
        if (!/^[\w-]{1,64}$/.test(id)) return null;
        const x = await fetch(API + RUTA[que] + id, { headers: { Authorization: "Bearer " + token }, signal: AbortSignal.timeout(9000) });
        if (x.status === 404) { await x.body?.cancel(); return null; }
        if (!x.ok) { await x.body?.cancel(); throw new Error("Mercado Pago HTTP " + x.status); }
        return await x.json();
      },
      acredita: async (intento, pago, tokens, estado) => {
        const { error } = await db.rpc("billetera_acredita_pago", { p_intento: intento, p_pago_mp: pago, p_tokens: tokens, p_estado: estado });
        if (error) throw error;
      },
      anota: async (intento, estado, mpId) => {
        const { error } = await db.rpc("pago_mp_estado", { p_intento: intento, p_estado: estado, p_mp_id: mpId ?? null });
        if (error) throw error;
      },
    });
    return json({ ok: r.estado === 200, hizo: r.hizo }, r.estado);
  } catch (e) {
    console.error("mp-webhook: " + (e instanceof Error ? e.message : "error"));
    return json({ ok: false }, 500);
  }
});
