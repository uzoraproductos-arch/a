// mp-checkout: abre un pago con Mercado Pago México (Ronda 86).
//   crear   quien tiene sesión (su correo, sin contraseña) pide un producto del catálogo por su id. Para un paquete de
//           tokens se crea una Preference de Checkout Pro; para un plan, una suscripción (preapproval). Se devuelve la
//           dirección de Mercado Pago a donde va el navegador. El monto NUNCA viene del navegador: sale del catálogo.
//   estado  la administración (dos factores) pregunta si están las llaves y en qué modo.
// Mientras monetizacion.MONETIZACION esté apagado (MONETIZACION_PUBLICA), solo la administración puede crear un pago,
// y solo con credenciales de prueba (TEST-…): nadie paga de verdad. Los secretos MP_ACCESS_TOKEN y MP_WEBHOOK_SECRET
// viven solo en Supabase. Aquí nunca pasa un número de tarjeta: eso se escribe en la página de Mercado Pago.
import { MONETIZACION_PUBLICA } from "../_comun/catalogo_mp.ts";
import { base, dentroDelLimite, leeJson, responde, sirve, SITIO } from "../_comun/comun.ts";
import { aal, cuerpoPreapproval, cuerpoPreference, esPrueba, producto, referencia } from "../_comun/pagos_mp.ts";

const API = "https://api.mercadopago.com";

sirve(async (req) => {
  const j = await leeJson(req, 2000);
  const jwt = (req.headers.get("authorization") ?? "").replace(/^Bearer\s+/i, "");
  const db = base();
  const { data: quien } = jwt.split(".").length === 3 ? await db.auth.getUser(jwt) : { data: { user: null } };
  const user = quien?.user;
  if (!user) return responde(req, { ok: false, sesion: false, error: "Inicia sesión con tu correo para continuar." }, 401);

  let admin = false;
  if (aal(jwt) === "aal2") {
    const { data } = await db.from("administradores").select("user_id").eq("user_id", user.id).maybeSingle();
    admin = !!data;
  }
  const token = Deno.env.get("MP_ACCESS_TOKEN") ?? "";
  const listo = !!token && (Deno.env.get("MP_WEBHOOK_SECRET") ?? "").length >= 16;
  const prueba = esPrueba(token);

  if (j?.accion === "estado") {
    if (!admin) return responde(req, { ok: false, error: "Solo la administración." }, 403);
    return responde(req, { ok: true, llaves: listo, modo_prueba: listo ? prueba : null, publico: MONETIZACION_PUBLICA });
  }

  const id = typeof j?.producto_id === "string" ? j.producto_id : "";
  const p = producto(id);
  if (!p) return responde(req, { ok: false, error: "Ese producto no existe." }, 400);
  if (!MONETIZACION_PUBLICA && !admin) {
    return responde(req, { ok: false, apagado: true, error: "Los pagos en línea todavía no están abiertos. Hoy se opera con códigos." });
  }
  if (!listo) return responde(req, { ok: false, pendiente: true, error: "Mercado Pago todavía no está configurado." });
  // Con los pagos cerrados al público, la administración solo prueba con credenciales de prueba.
  if (!MONETIZACION_PUBLICA && !prueba) {
    return responde(req, { ok: false, apagado: true, error: "Con los pagos cerrados solo se prueba con credenciales de prueba (TEST-)." });
  }
  if (!(await dentroDelLimite(db, user.id, "mp-checkout", 10, 3600))) {
    return responde(req, { ok: false, error: "Demasiados intentos; prueba más tarde." }, 429);
  }

  const flujo = p.tipo === "plan" ? "preapproval" : "preference";
  const { data: fila, error } = await db.from("pagos_mp")
    .insert({ user_id: user.id, producto_id: id, tipo_flujo: flujo, monto_mxn: p.precio, modo_prueba: prueba }).select("id").single();
  if (error) throw error;
  const ref = referencia(user.id, id, fila.id);
  const urls = { vuelta: SITIO + "mi-cuenta.html", aviso: Deno.env.get("SUPABASE_URL") + "/functions/v1/mp-webhook" };
  // En modo pruebas la suscripción pide el correo de un comprador de prueba de Mercado Pago (MP_TEST_PAYER_EMAIL).
  const correo = (prueba && Deno.env.get("MP_TEST_PAYER_EMAIL")) || user.email || "";
  const cuerpo = flujo === "preapproval" ? cuerpoPreapproval(p, ref, correo, urls) : cuerpoPreference(id, p, ref, urls);

  let r: Response;
  try {
    r = await fetch(API + (flujo === "preapproval" ? "/preapproval" : "/checkout/preferences"), {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json", "X-Idempotency-Key": fila.id },
      body: JSON.stringify(cuerpo),
      signal: AbortSignal.timeout(9000),
    });
  } catch (e) {
    console.warn("mp-checkout: Mercado Pago no contestó (" + (e instanceof Error ? e.name : "error") + ")");
    await db.rpc("pago_mp_estado", { p_intento: fila.id, p_estado: "sin_respuesta" });
    return responde(req, { ok: false, error: "Mercado Pago no contestó; intenta de nuevo." }, 502);
  }
  if (!r.ok) {
    console.warn("mp-checkout: Mercado Pago no aceptó la operación (HTTP " + r.status + ")");
    await r.body?.cancel();
    await db.rpc("pago_mp_estado", { p_intento: fila.id, p_estado: "rechazado_http_" + r.status });
    return responde(req, { ok: false, error: "Mercado Pago no aceptó la operación." }, 502);
  }
  const m = await r.json() as { id?: string; init_point?: string; sandbox_init_point?: string };
  await db.rpc("pago_mp_estado", { p_intento: fila.id, p_estado: "abierto", p_mp_id: m.id ? String(m.id) : null });
  const ir = (prueba && m.sandbox_init_point) || m.init_point;
  if (!ir || !/^https:\/\/([\w-]+\.)*mercadopago\.com(\.mx)?\//.test(ir)) {
    return responde(req, { ok: false, error: "Mercado Pago no devolvió a dónde ir." }, 502);
  }
  return responde(req, { ok: true, ir, modo_prueba: prueba, flujo });
});
