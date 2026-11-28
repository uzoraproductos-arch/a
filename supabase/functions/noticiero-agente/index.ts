// noticiero-agente: la Mesa de Redacción Verificada del Noticiero (Ronda 50).
// Cuatro modos, ninguno abierto al público:
//   radar    lee los feeds RSS públicos de los seis medios (titular, liga, fecha
//            y extracto corto), se queda con lo que toca al dinero público,
//            quita lo que ya se vio y arma de 3 a 5 BORRADORES verificados con
//            el agente lector. Lo llama el flujo diario (con RADAR_TOKEN) o el
//            botón del panel (administración con dos factores).
//   feeds    solo lee los feeds y dice cuáles contestaron: sin IA y sin guardar.
//   manual   la administración pega un medio, una liga y una afirmación, y sale
//            su borrador verificado.
//   guardar  la administración edita un borrador: el candado de cifras se vuelve
//            a pasar contra las cifras guardadas con la nota.
// Tres reglas (AGENTS.md, Ronda 50):
//   1. Legal: solo el feed RSS público. Nunca se abre la página de la nota, nunca
//      se copia el artículo ni se salta un muro de pago; el medio y su liga van
//      siempre con la nota.
//   2. Visto bueno humano: aquí todo nace «borrador». Publicar es de
//      noticiero_estado() en la base, con es_admin().
//   3. Cero cifras sin documento: las mismas herramientas y el mismo candado de
//      auditor-ia (_comun/agente.ts y sinDocumento). Una cifra que no salió de la
//      base publicada de Auditavisión (o, fuera de «qué dicen los documentos»,
//      del titular del medio) deja la nota sin poder publicarse.
// Las llaves (ANTHROPIC_API_KEY, RADAR_TOKEN) viven solo en los secretos de Supabase.
import Anthropic from "npm:@anthropic-ai/sdk@0.132.0";
import { createClient } from "npm:@supabase/supabase-js@2.117.3";
import { agente, ARCHIVOS_FISCALES, contexto, type Contexto, type Ficha, type FuenteFiscal, type Pedido, type Vuelta } from "../_comun/agente.ts";
import { sinIdentidad } from "../_comun/anonimo.ts";
import { base, dentroDelLimite, leeJson, responde, sello, SITIO, sirve, texto } from "../_comun/comun.ts";
import {
  bloqueNota, candado, cifrasDe, elige, ESQUEMA_NOTA, extracto, INSTRUCCIONES_NOTA, leeFeed, ligaDe, MAX_BORRADORES, type Medio, MEDIOS,
  type Nota, sinRepetir, slugDe, temaDe, TEMAS, textos,
} from "../_comun/noticiero.ts";

const MODELO = Deno.env.get("MODELO_IA") ?? "claude-opus-5-5";
/** Pasado este tiempo un agente ya no abre otra ronda: redacta con lo que tiene. */
const PLAZO_NOTA_MS = 70000;
const AGENTE_RSS = "AuditavisionRadar/1.0 (+https://auditavision.com.mx/noticias-relevantes.html; lector de RSS)";

type Base = ReturnType<typeof base>;

// ---------------------------------------------------------------- quién llama

function igual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

/** «radar» si trae la llave del flujo diario; el correo si es la administración con dos factores; null si no. */
async function quienLlama(req: Request, j: Record<string, unknown>): Promise<{ radar: boolean; correo: string | null } | null> {
  const llave = Deno.env.get("RADAR_TOKEN") ?? "";
  if (typeof j.llave === "string" && llave.length >= 32 && igual(j.llave, llave)) return { radar: true, correo: null };
  const h = req.headers.get("authorization") ?? "";
  const url = Deno.env.get("SUPABASE_URL"), anon = Deno.env.get("SUPABASE_ANON_KEY");
  if (!/^Bearer \S+\.\S+\.\S+$/.test(h) || !url || !anon) return null;
  const u = createClient(url, anon, { auth: { persistSession: false }, global: { headers: { Authorization: h } } });
  const { data, error } = await u.rpc("es_admin");
  if (error || data !== true) return null;
  const { data: yo } = await u.auth.getUser(h.slice(7));
  return { radar: false, correo: yo?.user?.email ?? "administración" };
}

// ---------------------------------------------------------------- lo que lee el agente

const contextos = new Map<string, Contexto>();
async function contextoDe(version: string): Promise<Contexto> {
  const ya = contextos.get(version);
  if (ya) return ya;
  const r = await fetch(SITIO + "assets/auditor/js/asistente-base.js?v=" + version, { signal: AbortSignal.timeout(20000) });
  if (!r.ok) throw new Error("no se pudo leer la base publicada: " + r.status);
  const s = await r.text();
  const i = s.indexOf("window.AUDITOR_BASE = "), k = s.lastIndexOf("};");
  if (i < 0 || k < i) throw new Error("la base publicada cambió de formato");
  const fichas = (JSON.parse(s.slice(i + "window.AUDITOR_BASE = ".length, k + 1)) as { fichas: Ficha[] }).fichas;
  const lee = async (n: string) => {
    const x = await fetch(SITIO + "docs/fiscal-2027/" + n + ".json?v=" + version, { signal: AbortSignal.timeout(10000) });
    if (!x.ok) throw new Error("no se pudo leer " + n + ": " + x.status);
    return await x.json();
  };
  try {
    const [fu, ...js] = await Promise.all([lee("fuentes"), ...ARCHIVOS_FISCALES.map(lee)]);
    const ctx = contexto(fichas, Object.fromEntries(ARCHIVOS_FISCALES.map((n, m) => [n, js[m]])), ((fu as { fuentes?: Record<string, FuenteFiscal> }).fuentes) ?? {});
    contextos.set(version, ctx);
    return ctx;
  } catch (e) {
    console.error(e);
    return contexto(fichas, null);
  }
}

/** La versión publicada del sitio, leída de su portada (el flujo diario no la conoce). */
async function versionPublicada(): Promise<string | null> {
  try {
    const r = await fetch(SITIO + "index.html", { signal: AbortSignal.timeout(10000) });
    return sello((await r.text()).match(/\?v=(\d{8}[a-z]{0,2})/)?.[1]);
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------- los feeds

type Lectura = { medio: string; ok: boolean; feed: string | null; notas: number; del_tema: number; error?: string };

async function leeMedio(m: Medio): Promise<{ lectura: Lectura; notas: Nota[] }> {
  let error = "sin respuesta";
  for (const feed of m.feeds) {
    try {
      const r = await fetch(feed, {
        headers: { "User-Agent": AGENTE_RSS, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml" },
        signal: AbortSignal.timeout(12000),
      });
      if (!r.ok) {
        error = "respondió " + r.status;
        continue;
      }
      const notas = leeFeed((await r.text()).slice(0, 1500000), m);
      if (!notas.length) {
        error = "sin notas legibles";
        continue;
      }
      const tema = notas.filter((n) => temaDe(n));
      return { lectura: { medio: m.nombre, ok: true, feed, notas: notas.length, del_tema: tema.length }, notas: tema };
    } catch (e) {
      error = e instanceof Error && e.name === "TimeoutError" ? "no contestó a tiempo" : "no se pudo leer";
    }
  }
  return { lectura: { medio: m.nombre, ok: false, feed: null, notas: 0, del_tema: 0, error }, notas: [] };
}

// ---------------------------------------------------------------- una nota

type Origen = { medio: string; titulo: string; url: string | null; fecha: string | null; extracto: string; origen: "radar" | "manual" };
type Hecha = { id: number | null; estado: "borrador" | "descartada" | "repetida" | "fallida"; rechazo?: string; titulo: string; medio: string; cifras_ok?: boolean };

async function verifica(cliente: Anthropic, db: Base, ctx: Contexto, o: Origen, quien: string | null): Promise<Hecha> {
  const crea = (p: Pedido) =>
    cliente.beta.messages.create({
      model: MODELO,
      max_tokens: 4000,
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      output_config: { effort: "low", format: { type: "json_schema", schema: ESQUEMA_NOTA } },
      system: [{ type: "text", text: p.system, cache_control: { type: "ephemeral" } }],
      tools: p.tools as unknown as Anthropic.Beta.BetaToolUnion[],
      tool_choice: p.tool_choice,
      // deno-lint-ignore no-explicit-any
      messages: p.messages as any,
    }, { timeout: 45000, maxRetries: 1 }) as unknown as Promise<Vuelta>;

  const bloque = bloqueNota({ medio: o.medio, titulo: o.titulo, fecha: o.fecha, extracto: o.extracto });
  const hecha: Hecha = { id: null, estado: "fallida", titulo: o.titulo, medio: o.medio };
  let c;
  try {
    c = await agente(crea, {
      pregunta: sinIdentidad(bloque), ctx, limite: Date.now() + PLAZO_NOTA_MS, instrucciones: INSTRUCCIONES_NOTA,
      // La revisión de la nota va abajo, campo por campo: aquí solo se filtran las citas contra lo que de verdad se leyó.
      revisa: (sal, _ev, fichas, datos) => ({
        rechazo: null, sueltas: [],
        usadas: [...new Set((sal.fichas_usadas ?? []).filter((n) => fichas.includes(n)))],
        datosUsados: [...new Set((sal.datos_usados ?? []).filter((d) => datos.includes(d)))],
      }),
    });
  } catch (e) {
    console.error(e);
    return { ...hecha, rechazo: "error_api" };
  }
  if (c.rechazo || !c.sal) return { ...hecha, rechazo: c.rechazo ?? "formato" };
  const sal = c.sal as unknown as Record<string, unknown>;
  const sufijo = Date.now().toString(36) + Math.floor(Math.random() * 1296).toString(36);

  // Lo que no es de dinero público se guarda como descartado, solo para no volver a leerlo mañana.
  if (sal.relevante === false) {
    if (!o.url) return { ...hecha, estado: "descartada" };
    const { data, error } = await db.rpc("noticiero_anota", {
      p: { slug: slugDe(o.titulo, sufijo), estado: "descartada", titulo: o.titulo.slice(0, 200), medio_origen: o.medio, url_origen: o.url, fecha_origen: o.fecha, extracto_origen: o.extracto, origen: o.origen, modelo: c.modelo },
    });
    if (error) console.error(error);
    return { ...hecha, id: (data as number | null) ?? null, estado: data == null ? "repetida" : "descartada" };
  }
  const tx = textos(sal, ["titulo"]);
  if (!tx) return { ...hecha, rechazo: "formato" };

  // El candado: las cifras de «qué dicen los documentos», solo de la base; las demás, de la base o del medio.
  const evidencia = cifrasDe(c.evidencia), origen = cifrasDe(bloque);
  const sueltas = candado(tx, evidencia, origen);
  const conDocumento = c.usadas.length + c.datosUsados.length > 0 && sal.sin_respuesta !== true;
  const porId = new Map((ctx.datos ?? []).map((d) => [d.id, d]));
  const fuentes = [
    ...c.usadas.map((n) => ({ tit: ctx.fichas[n].tit, ir: ctx.fichas[n].ir?.[0] ?? null, url: (ctx.fichas[n].fu ?? []).find((x) => x.url)?.url ?? null })),
    ...c.datosUsados.map((id) => {
      const d = porId.get(id)!;
      return { tit: d.concepto, ir: d.estado === "pendiente" ? "pendientes.html#fiscal-" + id : "fiscal-reforma-2027.html", url: d.estado === "pendiente" ? d.url ?? null : null };
    }),
  ].slice(0, 8);
  const { data, error } = await db.rpc("noticiero_anota", {
    p: {
      slug: slugDe(tx.titulo!, sufijo), ...tx, medio_origen: o.medio, url_origen: o.url, fecha_origen: o.fecha,
      tema: (TEMAS as readonly string[]).includes(String(sal.tema)) ? sal.tema : null,
      fuentes, verificada: conDocumento, cifras_ok: !sueltas.length, cifras_sueltas: sueltas.slice(0, 30),
      evidencia_cifras: evidencia.slice(0, 4000), origen_cifras: origen.slice(0, 200), extracto_origen: o.extracto, origen: o.origen, modelo: c.modelo,
    },
    p_quien: quien,
  });
  if (error) {
    console.error(error);
    return { ...hecha, rechazo: "no_se_guardo" };
  }
  return { ...hecha, id: (data as number | null) ?? null, estado: data == null ? "repetida" : "borrador", titulo: tx.titulo!, cifras_ok: !sueltas.length };
}

// ---------------------------------------------------------------- la función

sirve(async (req) => {
  const j = await leeJson(req, 16000);
  const modo = j && typeof j.modo === "string" ? j.modo : "";
  if (!j || !["radar", "feeds", "manual", "guardar"].includes(modo)) return responde(req, { ok: false, error: "Falta el modo." }, 400);
  const quien = await quienLlama(req, j);
  if (!quien || (quien.radar && modo !== "radar" && modo !== "feeds")) return responde(req, { ok: false, error: "Solo la administración usa la mesa de redacción." }, 401);
  const db = base();

  if (modo === "guardar") {
    const id = Number.isInteger(j.id) ? j.id as number : 0, tx = textos(j.campos);
    if (id < 1 || !tx || !Object.keys(tx).length) return responde(req, { ok: false, error: "Falta la nota, o un texto pasa de su tope." }, 400);
    const { data: n, error } = await db.from("noticiero_notas").select("titulo,resumen,que_circulo,que_dicen_docs,que_falta,pregunta_auditor,evidencia_cifras,origen_cifras").eq("id", id).maybeSingle();
    if (error) throw error;
    if (!n) return responde(req, { ok: false, error: "Esa nota no existe." }, 404);
    const tema = typeof (j.campos as Record<string, unknown>).tema === "string" && (TEMAS as readonly string[]).includes((j.campos as Record<string, string>).tema) ? { tema: (j.campos as Record<string, string>).tema } : {};
    // El candado se pasa sobre la nota como quedaría: lo editado encima de lo guardado.
    const sueltas = candado({ ...n, ...tx }, n.evidencia_cifras as string[], n.origen_cifras as string[]);
    const { data, error: e2 } = await db.rpc("noticiero_guarda", { p_id: id, p: { ...tx, ...tema }, p_cifras_ok: !sueltas.length, p_sueltas: sueltas.slice(0, 30), p_quien: quien.correo });
    if (e2) throw e2;
    return responde(req, { ok: true, nota: data, cifras_sin_documento: sueltas });
  }

  if (modo === "feeds") {
    const ls = await Promise.all(MEDIOS.map(leeMedio));
    return responde(req, { ok: true, medios: ls.map((x) => x.lectura) });
  }

  if (!Deno.env.get("ANTHROPIC_API_KEY")) return responde(req, { ok: false, pendiente: true, error: "La capa de IA aún no está configurada." }, 503);
  const version = sello(j.version) ?? await versionPublicada();
  if (!version) return responde(req, { ok: false, error: "No se pudo leer la versión publicada del sitio." }, 502);
  const cliente = new Anthropic();

  if (modo === "manual") {
    const medio = texto(j.medio, 2, 60), afirmacion = texto(j.texto, 20, 3000);
    const cruda = typeof j.url === "string" && j.url.trim() ? j.url.trim() : null;
    let url: string | null = null;
    if (cruda) {
      try {
        const u = new URL(cruda);
        url = ligaDe(cruda, u.hostname.toLowerCase());
      } catch { /* se queda en null */ }
      if (!url) return responde(req, { ok: false, error: "La liga debe empezar con https://" }, 400);
    }
    if (!medio || !afirmacion) return responde(req, { ok: false, error: "Faltan el medio y el texto (de 20 a 3,000 caracteres)." }, 400);
    // Sesenta notas a mano por día: cada una son hasta cuatro llamadas al modelo.
    if (!(await dentroDelLimite(db, "administracion", "noticiero-manual", 60, 86400))) return responde(req, { ok: false, error: "Llegaste al tope de notas verificadas a mano por hoy." }, 429);
    const lineas = afirmacion.split(/(?<=[.!?])\s+/);
    const h = await verifica(cliente, db, await contextoDe(version), {
      medio, url, fecha: null, origen: "manual",
      titulo: (lineas[0] ?? afirmacion).slice(0, 200),
      // A mano, la administración pega la afirmación que quiere cotejar: se guarda solo su arranque.
      extracto: extracto(afirmacion, 1200),
    }, quien.correo);
    if (h.estado === "repetida") return responde(req, { ok: false, error: "Esa liga ya está en la mesa de redacción." });
    if (h.estado === "fallida") return responde(req, { ok: false, rechazo: h.rechazo, error: "El agente no pudo armar el borrador (" + (h.rechazo ?? "sin respuesta") + ")." });
    return responde(req, { ok: true, nota: h });
  }

  // El radar. Seis corridas por día como mucho, las pida quien las pida: es el tope de costo.
  if (!(await dentroDelLimite(db, "radar", "noticiero-radar", 6, 86400))) return responde(req, { ok: false, error: "El radar ya corrió seis veces hoy; vuelve mañana." }, 429);
  const ls = await Promise.all(MEDIOS.map(leeMedio));
  const todas = ls.flatMap((x) => x.notas);
  let vistas: string[] = [];
  if (todas.length) {
    const { data, error } = await db.from("noticiero_notas").select("url_origen").in("url_origen", todas.map((n) => n.url));
    if (error) throw error;
    vistas = (data ?? []).map((x) => x.url_origen as string);
  }
  const nuevas = sinRepetir(todas, vistas), hoy = elige(nuevas, MAX_BORRADORES);
  let hechas: Hecha[] = [];
  if (hoy.length) {
    const ctx = await contextoDe(version);
    hechas = await Promise.all(hoy.map((n) => verifica(cliente, db, ctx, { ...n, origen: "radar" }, quien.correo)));
  }
  return responde(req, {
    ok: true,
    medios: ls.map((x) => x.lectura),
    del_tema: todas.length, nuevas: nuevas.length, verificadas: hoy.length,
    borradores: hechas.filter((h) => h.estado === "borrador").length,
    descartadas: hechas.filter((h) => h.estado === "descartada").length,
    fallidas: hechas.filter((h) => h.estado === "fallida").length,
    notas: hechas,
  });
});
