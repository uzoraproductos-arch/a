// Los casos de los pagos con Mercado Pago (Ronda 86), sin red y sin nada propio de Deno ni de Node.
//   deno test --allow-read supabase/pruebas/pagos_mp_test.ts
//   python3 herramientas/prueba_pagos_mp.py      (con Node; corre en revision.py)
// Ningún precio ni cantidad de tokens se escribe aquí: salen del catálogo. Las llaves y los identificadores son inventados.
import { CATALOGO, MONEDA } from "../functions/_comun/catalogo_mp.ts";
import { aal, cuerpoPreapproval, cuerpoPreference, esPrueba, firmaValida, hmac, leeFirma, leeReferencia, manifiesto, procesa, producto,
  referencia, revisaPago, type Manos } from "../functions/_comun/pagos_mp.ts";

function igualQue(a: unknown, b: unknown, que: string) {
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(que + ": " + JSON.stringify(a) + " ≠ " + JSON.stringify(b));
}
function cierto(x: unknown, que: string) {
  if (!x) throw new Error(que);
}

const SECRETO = "secreto-de-prueba-0123456789abcdef";
const USER = "11111111-2222-4333-8444-555555555555", INTENTO = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee";
const REQ = "req-0001", TS = "1765500000";
const IDS = Object.keys(CATALOGO);
const PAQ = IDS.find((k) => CATALOGO[k].tipo === "paquete")!, PLAN = IDS.find((k) => CATALOGO[k].tipo === "plan")!;
const URLS = { vuelta: "https://auditavision.com.mx/mi-cuenta.html", aviso: "https://ejemplo.supabase.co/functions/v1/mp-webhook" };

async function cabecera(dataId: string, secreto = SECRETO, req = REQ, ts = TS) {
  return "ts=" + ts + ",v1=" + await hmac(secreto, manifiesto(dataId, req, ts));
}
function pagoBueno(id: string, prod = PAQ) {
  return { id: 900100, status: "approved", currency_id: MONEDA, transaction_amount: CATALOGO[prod].precio,
    external_reference: referencia(USER, prod, INTENTO), live_mode: false, _de: id };
}
/** Una base simulada con la misma regla de la tabla: la referencia del pago es única. */
function manos(pagos: Record<string, unknown>, extra: Partial<Manos> = {}) {
  const libro = new Map<string, number>(), anotado: string[] = [], consultas: string[] = [];
  const m: Manos = {
    secreto: SECRETO, modoPrueba: true,
    consulta: (que, id) => { consultas.push(que + ":" + id); return Promise.resolve(pagos[que + ":" + id] ?? null); },
    acredita: (_i, pago, tokens) => { if (!libro.has(pago)) libro.set(pago, tokens); return Promise.resolve(); },
    anota: (_i, estado) => { anotado.push(estado); return Promise.resolve(); },
    ...extra,
  };
  return { m, libro, anotado, consultas };
}

export function casos(): [string, () => void | Promise<void>][] {
  return [
    ["el catálogo trae paquetes y planes, con precio y tokens enteros y positivos", () => {
      cierto(PAQ && PLAN, "hay al menos un paquete y un plan");
      for (const k of IDS) {
        const p = CATALOGO[k];
        cierto(Number.isInteger(p.precio) && p.precio > 0 && Number.isInteger(p.tokens) && p.tokens > 0 && p.titulo.length > 5, "producto " + k);
      }
      igualQue(producto("no-existe"), null, "un producto que no existe");
      igualQue(producto("constructor"), null, "ni una propiedad heredada");
      igualQue(producto(7), null, "ni algo que no es texto");
    }],
    ["una firma válida de Mercado Pago se acepta", async () => {
      cierto(await firmaValida(SECRETO, await cabecera("900100"), REQ, "900100"), "firma válida");
      cierto(await firmaValida(SECRETO, " v1=" + (await cabecera("900100")).split("v1=")[1] + " , ts=" + TS, REQ, "900100"), "en otro orden y con espacios");
    }],
    ["el id va en minúsculas en lo que se firma", async () => {
      igualQue(manifiesto("ABC123", REQ, TS), "id:abc123;request-id:" + REQ + ";ts:" + TS + ";", "manifiesto");
      cierto(await firmaValida(SECRETO, await cabecera("abc123"), REQ, "ABC123"), "un id con mayúsculas");
    }],
    ["una firma inválida se rechaza", async () => {
      const buena = await cabecera("900100");
      const mala = buena.slice(0, -1) + (buena.endsWith("0") ? "1" : "0");
      igualQue(await firmaValida(SECRETO, mala, REQ, "900100"), false, "un carácter cambiado");
      igualQue(await firmaValida(SECRETO, await cabecera("900100", "otro-secreto-0123456789abcdef"), REQ, "900100"), false, "firmada con otro secreto");
      igualQue(await firmaValida(SECRETO, buena, REQ, "900101"), false, "la firma de otro pago");
      igualQue(await firmaValida(SECRETO, buena, "req-0002", "900100"), false, "con otro x-request-id");
      igualQue(await firmaValida(SECRETO, "ts=" + (Number(TS) + 1) + ",v1=" + buena.split("v1=")[1], REQ, "900100"), false, "con otro ts");
      for (const c of [null, undefined, "", "v1=abc", "ts=" + TS, "ts=" + TS + ",v1=" + "z".repeat(64), 7]) {
        igualQue(await firmaValida(SECRETO, c, REQ, "900100"), false, "cabecera " + JSON.stringify(c));
      }
      igualQue(await firmaValida(SECRETO, buena, null, "900100"), false, "sin x-request-id");
      igualQue(await firmaValida(SECRETO, buena, REQ, null), false, "sin id");
      igualQue(await firmaValida("", buena, REQ, "900100"), false, "sin secreto configurado");
      igualQue(await firmaValida("corto", await cabecera("900100", "corto"), REQ, "900100"), false, "con un secreto demasiado corto");
      igualQue(leeFirma("ts=" + TS + ",v1=" + "A".repeat(64))?.v1, "a".repeat(64), "la firma se compara en minúsculas");
    }],
    ["la referencia va y vuelve, y una mal formada no vale", () => {
      igualQue(leeReferencia(referencia(USER, PAQ, INTENTO)), { user: USER, producto: PAQ, intento: INTENTO }, "ida y vuelta");
      for (const m of [null, "", USER, USER + "|" + PAQ, USER + "|no-existe|" + INTENTO, "x|" + PAQ + "|" + INTENTO, USER + "|" + PAQ + "|" + INTENTO + "|1", 5]) {
        igualQue(leeReferencia(m), null, "referencia " + JSON.stringify(m));
      }
    }],
    ["un pago aprobado, en pesos y por el monto exacto acredita los tokens del catálogo", () => {
      for (const k of IDS) {
        const r = revisaPago(pagoBueno("x", k), true);
        cierto(r.ok && r.tokens === CATALOGO[k].tokens && r.pago === "900100" && r.user === USER && r.intento === INTENTO, "producto " + k);
      }
    }],
    ["un monto alterado se rechaza", () => {
      const p = CATALOGO[PAQ].precio;
      for (const monto of [p - 1, p + 1, p - 0.01, p + 0.01, p / 100, 0, -p, String(p), null, undefined]) {
        const r = revisaPago({ ...pagoBueno("x"), transaction_amount: monto }, true);
        cierto(!r.ok && r.motivo === "monto", "monto " + JSON.stringify(monto));
      }
      // Pagar el producto barato con la referencia del caro tampoco pasa.
      const caro = IDS.reduce((a, b) => (CATALOGO[a].precio >= CATALOGO[b].precio ? a : b));
      const barato = IDS.reduce((a, b) => (CATALOGO[a].precio <= CATALOGO[b].precio ? a : b));
      if (CATALOGO[caro].precio !== CATALOGO[barato].precio) {
        const r = revisaPago({ ...pagoBueno("x", caro), transaction_amount: CATALOGO[barato].precio }, true);
        cierto(!r.ok && r.motivo === "monto", "el precio de otro producto");
      }
    }],
    ["otra moneda, otro estado o un pago sin referencia no acreditan", () => {
      let r = revisaPago({ ...pagoBueno("x"), currency_id: "USD" }, true);
      cierto(!r.ok && r.motivo === "moneda", "dólares");
      for (const st of ["pending", "in_process", "rejected", "cancelled", "refunded", "charged_back", "authorized", "", null]) {
        r = revisaPago({ ...pagoBueno("x"), status: st }, true);
        cierto(!r.ok && r.motivo === "no_aprobado", "estado " + JSON.stringify(st));
      }
      r = revisaPago({ ...pagoBueno("x"), external_reference: "otra-cosa" }, true);
      cierto(!r.ok && r.motivo === "sin_referencia", "sin referencia");
      r = revisaPago({ ...pagoBueno("x"), id: "x y" }, true);
      cierto(!r.ok && r.motivo === "sin_id", "sin id");
      for (const raro of [null, undefined, "texto", 5, []]) cierto(!revisaPago(raro, true).ok, "una respuesta rara " + JSON.stringify(raro));
    }],
    ["un pago de prueba no acredita con credenciales de producción", () => {
      const r = revisaPago(pagoBueno("x"), false);
      cierto(!r.ok && r.motivo === "prueba_en_produccion", "pago de prueba en producción");
      cierto(revisaPago({ ...pagoBueno("x"), live_mode: true }, false).ok, "uno real sí");
    }],
    ["el cobro recurrente de un plan toma la referencia de su suscripción", () => {
      const r = revisaPago({ ...pagoBueno("x", PLAN), external_reference: null }, true, referencia(USER, PLAN, INTENTO));
      cierto(r.ok && r.tokens === CATALOGO[PLAN].tokens, "con la referencia de la suscripción");
    }],
    ["una notificación sin firma se rechaza con 401 y no pregunta nada", async () => {
      const { m, libro, consultas } = manos({ "payment:900100": pagoBueno("x") });
      igualQue(await procesa({ firma: null, requestId: REQ, dataId: "900100", tipo: "payment" }, m), { estado: 401, hizo: "firma" }, "sin firma");
      igualQue(await procesa({ firma: await cabecera("900100", "otro-secreto-0123456789abcdef"), requestId: REQ, dataId: "900100", tipo: "payment" }, m), { estado: 401, hizo: "firma" }, "firma ajena");
      igualQue([libro.size, consultas.length], [0, 0], "ni acredita ni consulta");
    }],
    ["un pago aprobado se acredita, y reenviado varias veces solo una", async () => {
      const { m, libro } = manos({ "payment:900100": pagoBueno("x") });
      const a = { firma: await cabecera("900100"), requestId: REQ, dataId: "900100", tipo: "payment" };
      const llamadas: string[] = [];
      const acredita = m.acredita;
      m.acredita = (i, pago, tokens, estado) => { llamadas.push(i + "|" + pago + "|" + tokens); return acredita(i, pago, tokens, estado); };
      for (let i = 0; i < 4; i++) igualQue(await procesa(a, m), { estado: 200, hizo: "acreditado" }, "vuelta " + i);
      igualQue([...libro.entries()], [["900100", CATALOGO[PAQ].tokens]], "un solo renglón en el libro");
      igualQue(new Set(llamadas).size, 1, "siempre con la misma referencia del pago");
    }],
    ["la notificación no decide nada: manda lo que contesta Mercado Pago", async () => {
      // Aunque la notificación venga bien firmada, si Mercado Pago dice otro monto u otro estado, no se acredita.
      const alterado = { ...pagoBueno("x"), transaction_amount: CATALOGO[PAQ].precio - 1 };
      let t = manos({ "payment:900100": alterado });
      igualQue(await procesa({ firma: await cabecera("900100"), requestId: REQ, dataId: "900100", tipo: "payment" }, t.m), { estado: 200, hizo: "monto" }, "monto alterado");
      igualQue([t.libro.size, t.anotado], [0, ["monto_distinto"]], "no acredita y lo anota");
      t = manos({ "payment:900100": { ...pagoBueno("x"), status: "rejected" } });
      igualQue((await procesa({ firma: await cabecera("900100"), requestId: REQ, dataId: "900100", tipo: "payment" }, t.m)).hizo, "no_aprobado", "rechazado");
      igualQue([t.libro.size, t.anotado], [0, ["rejected"]], "queda su estado");
      t = manos({});
      igualQue((await procesa({ firma: await cabecera("900100"), requestId: REQ, dataId: "900100", tipo: "payment" }, t.m)).hizo, "sin_pago", "un pago que Mercado Pago no conoce");
    }],
    ["otro tipo de notificación se contesta sin hacer nada", async () => {
      const { m, libro, consultas } = manos({});
      igualQue(await procesa({ firma: await cabecera("77"), requestId: REQ, dataId: "77", tipo: "merchant_order" }, m), { estado: 200, hizo: "otro_tipo" }, "otro tipo");
      igualQue([libro.size, consultas.length], [0, 0], "sin consultar");
    }],
    ["la suscripción anota su estado y su cobro acredita por el pago", async () => {
      const ref = referencia(USER, PLAN, INTENTO);
      const t = manos({ "preapproval:sub1": { status: "authorized", external_reference: ref },
        "authorized_payment:55": { preapproval_id: "sub1", payment: { id: 900400, status: "approved" } },
        "payment:900400": { id: 900400, status: "approved", currency_id: MONEDA, transaction_amount: CATALOGO[PLAN].precio, live_mode: false } });
      igualQue((await procesa({ firma: await cabecera("sub1"), requestId: REQ, dataId: "sub1", tipo: "subscription_preapproval" }, t.m)).hizo, "plan_anotado", "estado del plan");
      igualQue(t.anotado, ["plan_authorized"], "anotado");
      igualQue((await procesa({ firma: await cabecera("55"), requestId: REQ, dataId: "55", tipo: "subscription_authorized_payment" }, t.m)).hizo, "acreditado", "cobro del plan");
      // El mismo cobro llega también como «payment»: mismo id, una sola acreditación.
      t.m.consulta = (que, id) => Promise.resolve(que === "payment" && id === "900400" ? { id: 900400, status: "approved", currency_id: MONEDA, transaction_amount: CATALOGO[PLAN].precio, live_mode: false, external_reference: ref } : null);
      igualQue((await procesa({ firma: await cabecera("900400"), requestId: REQ, dataId: "900400", tipo: "payment" }, t.m)).hizo, "acreditado", "como payment");
      igualQue([...t.libro.entries()], [["900400", CATALOGO[PLAN].tokens]], "una sola vez");
    }],
    ["si Mercado Pago no contesta, la notificación falla para que la repita", async () => {
      const { m } = manos({}, { consulta: () => Promise.reject(new Error("sin red")) });
      let lanzo = false;
      try { await procesa({ firma: await cabecera("900100"), requestId: REQ, dataId: "900100", tipo: "payment" }, m); } catch { lanzo = true; }
      cierto(lanzo, "debe lanzar");
    }],
    ["lo que se manda a Mercado Pago sale del catálogo y no excluye medios de pago", () => {
      const ref = referencia(USER, PAQ, INTENTO);
      const c = cuerpoPreference(PAQ, CATALOGO[PAQ], ref, URLS);
      igualQue([c.items.length, c.items[0].unit_price, c.items[0].currency_id, c.items[0].quantity, c.external_reference], [1, CATALOGO[PAQ].precio, MONEDA, 1, ref], "preference");
      cierto(!("payment_methods" in c), "no se excluye tarjeta, saldo ni efectivo");
      cierto(c.notification_url === URLS.aviso && c.back_urls.success.startsWith(URLS.vuelta), "direcciones");
      const s = cuerpoPreapproval(CATALOGO[PLAN], referencia(USER, PLAN, INTENTO), "comprador@ejemplo.mx", URLS);
      igualQue([s.auto_recurring.transaction_amount, s.auto_recurring.currency_id, s.auto_recurring.frequency, s.auto_recurring.frequency_type], [CATALOGO[PLAN].precio, MONEDA, 1, "months"], "suscripción");
      cierto(!JSON.stringify([c, s]).includes(USER.replace(/-/g, "")) && !/nombre|name|phone|address/.test(JSON.stringify(c)), "sin datos personales de más");
    }],
    ["las credenciales de prueba y el nivel de la sesión se leen bien", () => {
      igualQue([esPrueba("TEST-123"), esPrueba("APP_USR-123"), esPrueba(""), esPrueba(undefined)], [true, false, false, false], "modo pruebas");
      const jwt = (o: unknown) => "x." + btoa(JSON.stringify(o)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "") + ".y";
      igualQue([aal(jwt({ aal: "aal2" })), aal(jwt({ aal: "aal1" })), aal(jwt({})), aal("no-es-un-jwt")], ["aal2", "aal1", "aal1", "aal1"], "aal");
    }],
  ];
}
