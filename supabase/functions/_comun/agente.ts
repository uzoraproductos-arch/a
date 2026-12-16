// El agente lector de auditor-ia (Ola 4, entrega B, Ronda 42). Cuando el
// buscador de la página y el calculador no contestan, el modelo puede BUSCAR
// él mismo en lo publicado, con cinco herramientas de solo lectura:
//   buscar_fichas              las fichas de asistente-base.js
//   consultar_dato_fiscal      los datos de docs/fiscal-2027/ con su cita textual
//   consultar_dato_antilavado  los de docs/pld-2027/ (LFPIORPI), igual (Ronda 58)
//   consultar_pendientes       lo que esas dos bases siguen debiendo, con quién lo debe
//   recomendar_herramienta     la Herramienta, el portal o la Auditoría en imágenes que toca (Ronda 98)
// recomendar_herramienta no da datos: da páginas. Por eso su resultado NO entra a la
// evidencia (ni un número de un nombre puede respaldar una cifra), no trae dígitos, y lo
// que el modelo recomienda viaja como id en herramientas_recomendadas: la liga la pone la
// función desde el catálogo, nunca el modelo.
// El candado de cifras no cambia: todo lo que devuelve una herramienta se suma
// a la evidencia de esa consulta, y sinDocumento() tira la respuesta si trae
// una cifra que no salió de ahí. Dos cuidados para que el candado no se pueda
// rodear: (1) una herramienta nunca repite en su resultado lo que el modelo le
// escribió (si lo repitiera, una cifra inventada en la consulta entraría a la
// evidencia), y (2) lo que el modelo escribe nunca entra a la evidencia.
// Tope de costo: tres rondas de herramientas, tres llamadas por ronda y, a la
// cuarta vuelta, se le quitan las herramientas (tool_choice: none).
// Va aparte y sin nada de Deno ni de la red, para probarlo sin conexión
// (supabase/pruebas/agente_casos.ts, que corre herramientas/prueba_agente.py).
import { sinDocumento } from "./cotejo.ts";
import type { Entrada } from "./catalogo_herramientas.ts";

export type Cifra = { v: string; etq: string; e: string; op?: string };
export type Fuente = { tx: string; url?: string };
export type Ficha = { t: string; tit: string; txt?: string; ci?: Cifra[]; fu?: Fuente[]; ir?: [string, string]; k?: string; nota?: string };

/** Los cuatro archivos publicados de la base fiscal y su tabla de fuentes. */
export const ARCHIVOS_FISCALES = ["tarifas-y-topes", "reforma-2027", "fiscalizacion-y-plazos", "calendario-y-pendientes-2027"] as const;
export type Cita = { fuente: string; articulo?: string; cita: string };
export type Dato = {
  id: string; concepto: string; estado: string; archivo: string; grupo: string;
  valor?: Record<string, unknown>; tabla?: Record<string, unknown>[]; unidad?: string; operacion?: string; nota?: string;
  vigencia_desde?: string; en_letra?: string[]; citas?: Cita[]; motivo?: string; quien?: string; url?: string;
  /** Solo en la base antilavado: la medida del umbral, su criterio y a qué fracción del art. 53 toca. */
  periodo?: string; criterio?: string; fraccion_53?: string; fracciones_53?: string[];
  /** Ronda 97: la fracción del artículo 17 de la LFPIORPI a la que pertenece ("" si es una regla general del artículo). */
  fraccion?: string;
};
export type FuenteFiscal = { nombre?: string; publicacion?: string; url?: string };

export const MAX_FICHAS_HERRAMIENTA = 6;
export const MAX_DATOS_HERRAMIENTA = 5;
/** La base antilavado es chica y sus grupos se leen juntos (el calendario trae nueve fechas). */
export const MAX_DATOS_PLD = 9;
/** Cuántas páginas devuelve recomendar_herramienta, y cuántas puede recomendar la respuesta. */
export const MAX_RECOMENDABLES = 4;
export const MAX_RECOMENDADAS = 3;
export const MAX_RONDAS = 3;
export const MAX_LLAMADAS_RONDA = 3;
const TOPE_TEXTO = 1500;

// ---------------------------------------------------------------- el texto

/** Minúsculas, sin acentos y sin signos: así se comparan la consulta y la base. */
export function plano(s: string): string {
  return String(s ?? "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9ñ]+/g, " ").trim();
}

const VACIAS = new Set(("a al algo ante asi aun bajo cada como con contra cual cuales cuando cuanta cuantas cuanto cuantos de del desde donde dos e el ella ellas ellos en entre era es esa ese eso esta estan estas este esto estos fue ha hace hacia hay la las le les lo los mas me mi mis muy ni no nos o otra otro para pero por porque que quien quienes se segun ser si sin sobre son su sus tambien te tiene tienen tu tus un una uno unos y ya dice dicen cierto puedo puede debo debe").split(" "));

/** Las palabras que sirven para buscar: sin las vacías, sin plural y sin repetir. */
export function terminos(consulta: string): string[] {
  const out: string[] = [];
  for (const p of plano(consulta).split(" ")) {
    if (!p || VACIAS.has(p) || (p.length < 3 && !/^\d+$/.test(p))) continue;
    const raiz = p.length > 5 && p.endsWith("es") ? p.slice(0, -2) : p.length > 4 && p.endsWith("s") ? p.slice(0, -1) : p;
    if (!out.includes(raiz)) out.push(raiz);
    if (out.length >= 12) break;
  }
  return out;
}

type Campos = { a: string; b: string; c: string };
const PESO = { a: 6, b: 3, c: 1 };

function puntos(ts: string[], idx: Campos[], pesoTipo?: (i: number) => number): { i: number; p: number }[] {
  if (!ts.length) return [];
  const n = idx.length;
  const donde = ts.map((t) => idx.map((x) => (x.a.includes(" " + t) ? PESO.a : x.b.includes(" " + t) ? PESO.b : x.c.includes(" " + t) ? PESO.c : 0)));
  const idf = donde.map((col) => Math.log(1 + n / (1 + col.filter(Boolean).length)));
  const out: { i: number; p: number }[] = [];
  for (let i = 0; i < n; i++) {
    let p = 0, hay = 0, enTitulo = 0;
    for (let k = 0; k < ts.length; k++) {
      const w = donde[k][i];
      if (w) { p += w * idf[k]; hay++; if (w === PESO.a) enTitulo++; }
    }
    if (!hay) continue;
    // Premia a la ficha que trae casi todas las palabras, y más si están en su título.
    p *= (hay / ts.length) ** 2 * (enTitulo === ts.length ? 1.5 : 1) * (pesoTipo ? pesoTipo(i) : 1);
    out.push({ i, p });
  }
  return out.sort((x, y) => y.p - x.p || x.i - y.i);
}

// ---------------------------------------------------------------- las fichas

/** La ficha tal como la lee el modelo. Sin tope (el modo de siempre) va entera. */
export function documento(n: number, f: Ficha, tope = 0): string {
  const ci = (f.ci ?? []).map((c) => "- " + c.v + " · " + c.etq + " [" + c.e + "]" + (c.op ? " (operación: " + c.op + ")" : "")).join("\n");
  const fu = (f.fu ?? []).map((x) => "- " + x.tx + (x.url ? " <" + x.url + ">" : "")).join("\n");
  const txt = f.txt && tope && f.txt.length > tope ? f.txt.slice(0, tope) + " […la ficha sigue en la plataforma]" : f.txt;
  return "<ficha numero=\"" + n + "\">\nTítulo: " + f.tit + "\n" + (txt ? "Texto: " + txt + "\n" : "") +
    (ci ? "Cifras:\n" + ci + "\n" : "") + (fu ? "Fuentes:\n" + fu + "\n" : "") + "</ficha>";
}

/**
 * Las fichas de la base publicada tal como las lee el agente: las del chat y, al final (para no mover el número de
 * ninguna), los temas que solo lee él (Ronda 98: AUDITOR_BASE.agente, que escribe fundamentos.fichas_agente()).
 */
export function fichasPublicadas(b: { fichas?: Ficha[]; agente?: Ficha[] }): Ficha[] {
  return [...(Array.isArray(b?.fichas) ? b.fichas : []), ...(Array.isArray(b?.agente) ? b.agente : [])];
}

/** El índice de las fichas de una versión: se arma una vez y se guarda con ella. */
export function indiceFichas(fichas: Ficha[]): Campos[] {
  return fichas.map((f) => ({
    a: " " + plano(f.tit),
    b: " " + plano((f.k ?? "") + " " + (f.ci ?? []).map((c) => c.etq).join(" ")),
    c: " " + plano((f.txt ?? "") + " " + (f.nota ?? "") + " " + (f.fu ?? []).map((x) => x.tx).join(" ")),
  }));
}

const PESO_TIPO: Record<string, number> = { fuente: 0.6, pagina: 0.9 };

/** Los números de las mejores fichas para una consulta (seis como mucho). */
export function buscarFichas(fichas: Ficha[], idx: Campos[], consulta: string, limite?: unknown): number[] {
  const lim = Math.min(MAX_FICHAS_HERRAMIENTA, Math.max(1, Number.isInteger(limite) ? limite as number : 4));
  return puntos(terminos(consulta), idx, (i) => PESO_TIPO[fichas[i].t] ?? 1).slice(0, lim).map((x) => x.i);
}

// ---------------------------------------------------------------- la base fiscal

/** Los datos de los archivos publicados de docs/fiscal-2027/, uno por renglón. */
export function datosFiscales(archivos: Record<string, unknown>): Dato[] {
  const out: Dato[] = [];
  for (const archivo of ARCHIVOS_FISCALES) {
    const j = archivos[archivo];
    if (!j || typeof j !== "object") continue;
    for (const [grupo, lista] of Object.entries(j as Record<string, unknown>)) {
      if (!Array.isArray(lista)) continue;
      for (const x of lista) if (x && typeof x === "object" && typeof x.id === "string" && typeof x.concepto === "string") out.push({ ...x, archivo, grupo });
    }
  }
  return out;
}

export function indiceDatos(datos: Dato[]): Campos[] {
  return datos.map((d) => ({
    a: " " + plano(d.concepto),
    b: " " + plano(d.id + " " + d.grupo + " " + (d.unidad ?? "") + " " + (d.citas ?? []).map((c) => c.fuente + " " + (c.articulo ?? "")).join(" ") + " " + (d.quien ?? "") + " " + (PALABRAS_PLD[d.grupo] && d.archivo === ARCHIVO_PLD ? PALABRAS_PLD[d.grupo] : "")),
    c: " " + plano((d.nota ?? "") + " " + (d.operacion ?? "") + " " + (d.motivo ?? "") + " " + (d.citas ?? []).map((c) => c.cita).join(" ") + " " + Object.keys(d.valor ?? {}).join(" ") + " " + (d.periodo ?? "")),
  }));
}

// ---------------------------------------------------------------- la base antilavado

/** El archivo publicado de docs/pld-2027/ y sus grupos (los de GRUPOS de antilavado.py, más los pendientes). */
export const ARCHIVO_PLD = "antilavado-inmobiliario";
export const GRUPOS_PLD = ["umbrales", "reglas", "calendario", "obligaciones", "sanciones", "pendientes"] as const;
/** El id de un dato antilavado lleva este prefijo: es el mismo de su ficha del Registro de pendientes. */
export const PREFIJO_PLD = "pld-";
/** La UMA con que antilavado.py pasa las veces a pesos (su _base()): prueba_agente.py compara los dos resultados. */
export const UMA_PLD = "uma-2026";
/** Cómo se pide cada grupo en la calle; solo sirve para encontrarlo, nunca entra al resultado. */
const PALABRAS_PLD: Record<string, string> = {
  umbrales: "umbral monto limite actividad vulnerable identificacion aviso uma articulo 17 fraccion",
  reglas: "regla acumulacion seis meses suma actividad vulnerable articulo 17 fraccion definicion",
  calendario: "calendario fecha plazo cuando entrada vigor reglas dof",
  obligaciones: "obligacion obligaciones deber estructura organigrama cumplimiento expediente responsable",
  sanciones: "sancion sanciones multa multas infraccion rango delito prision",
};

/** Los datos de docs/pld-2027/antilavado-inmobiliario.json, uno por renglón, con su id del Registro. */
export function datosAntilavado(j: unknown): Dato[] {
  const out: Dato[] = [];
  if (!j || typeof j !== "object") return out;
  for (const grupo of GRUPOS_PLD) {
    const lista = (j as Record<string, unknown>)[grupo];
    if (!Array.isArray(lista)) continue;
    for (const x of lista) if (x && typeof x === "object" && typeof x.id === "string" && typeof x.concepto === "string") out.push({ ...x, id: PREFIJO_PLD + x.id, archivo: ARCHIVO_PLD, grupo });
  }
  return out;
}

/** El redondeo a centavos de pld_simulador.py (r2). */
function r2(x: number): number {
  return Math.floor(x * 100 + 0.5) / 100;
}

/** Las veces de la UMA de un dato, en pesos: veces × UMA diaria (auditada). Sin UMA, nada. */
export function pesosPld(d: Dato, uma: number | null): [string, number, number][] {
  if (!uma || !d.valor) return [];
  return Object.entries(d.valor).filter(([k, v]) => k.startsWith("veces_") && typeof v === "number").map(([k, v]): [string, number, number] => [k, v as number, r2((v as number) * uma)]);
}

function nombreFuente(clave: string, fuentes: Record<string, FuenteFiscal>): FuenteFiscal {
  const f = fuentes[clave];
  return f ? { nombre: (f.nombre ?? clave) + (f.publicacion ? ", " + f.publicacion : ""), url: f.url } : { nombre: clave.replace(/_/g, " ") };
}

function valorTx(v: unknown): string {
  return Array.isArray(v) ? v.map(valorTx).join(", ") : v && typeof v === "object" ? Object.entries(v).map(([k, x]) => k.replace(/_/g, " ") + " " + valorTx(x)).join("; ") : String(v);
}

/** El dato tal como lo lee el modelo. Un pendiente nunca lleva valor: lleva por qué falta y quién lo debe. */
export function datoTx(d: Dato, fuentes: Record<string, FuenteFiscal>, uma: number | null = null): string {
  const r = ["<dato id=\"" + d.id + "\" estado=\"" + d.estado + "\">", "Concepto: " + d.concepto];
  if (d.estado === "pendiente") {
    r.push("Estado: PENDIENTE. La plataforma no tiene este dato; no lo afirmes ni lo estimes.");
    if (d.motivo) r.push("Por qué falta: " + d.motivo);
    if (d.quien) r.push("Quién lo debe: " + d.quien);
    if (d.url) r.push("Dónde debe publicarse: <" + d.url + ">");
  } else {
    if (d.valor) r.push("Valor: " + valorTx(d.valor));
    if (d.tabla) r.push("Tabla:\n" + d.tabla.map((x) => "- " + valorTx(x)).join("\n"));
    if (d.en_letra?.length) r.push("En letra: " + d.en_letra.join("; "));
    if (d.periodo) r.push("Medida: " + d.periodo + (d.criterio ? " (" + d.criterio + " ese valor)" : ""));
    if (d.fraccion) r.push("Fracción del artículo 17 de la LFPIORPI: " + d.fraccion);
    const fr = d.fracciones_53 ?? (d.fraccion_53 ? [d.fraccion_53] : []);
    if (fr.length) r.push("Fracciones del artículo 53 a las que toca: " + fr.join(", "));
    for (const [k, veces, pesos] of pesosPld(d, uma)) {
      r.push("Equivalente en pesos de " + k.replace(/_/g, " ") + " (auditada: " + veces + " × la UMA diaria vigente de " + uma + "; cambia cuando entra la UMA nueva): " + pesos);
    }
    if (d.unidad) r.push("Unidad: " + d.unidad);
    if (d.vigencia_desde) r.push("Vigencia desde: " + d.vigencia_desde);
    if (d.operacion) r.push("Operación (dato auditado, calculado por la plataforma): " + d.operacion);
    if (d.nota) r.push("Nota: " + d.nota);
    for (const c of d.citas ?? []) {
      const f = nombreFuente(c.fuente, fuentes);
      r.push("Cita textual (" + f.nombre + (c.articulo ? ", " + c.articulo : "") + ")" + (f.url ? " <" + f.url + ">" : "") + ": «" + c.cita + "»");
    }
  }
  return r.join("\n") + "\n</dato>";
}

// ---------------------------------------------------------------- el mapa del artículo 17

/** El orden de las fracciones del artículo 17; lo que no esté aquí (las reglas generales del artículo) va al final. */
const ORDEN_17 = ["I", "II", "III", "IV", "V", "V Bis", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI"];
/** Palabras con que se pide el mapa entero, y las que pueden acompañarlas sin volverlo una duda concreta. */
const PIDE_MAPA = new Set(["sector", "mapa", "fraccion", "catalogo", "lista", "vulnerabl", "vulnerable"]);
const GENERICAS_17 = new Set([...PIDE_MAPA, "actividad", "articulo", "17", "lfpiorpi", "ley", "lavado", "dinero", "prevencion", "antilavado", "completo", "completa", "toda", "todo", "riesgo", "rige", "federal", "identificacion", "aviso", "umbral"]);

/** ¿La consulta pide el mapa completo del artículo 17 (los sectores), y no una actividad en particular? */
export function pideMapa17(consulta: string): boolean {
  const ts = terminos(consulta);
  return (ts.some((t) => PIDE_MAPA.has(t)) || (ts.includes("17") && ts.includes("articulo"))) && ts.every((t) => GENERICAS_17.has(t));
}

/** Los datos que tienen fracción del artículo 17, en el orden de la ley. */
export function datosMapa17(pld: Dato[]): Dato[] {
  const lugar = (d: Dato) => { const k = ORDEN_17.indexOf(d.fraccion ?? ""); return k < 0 ? ORDEN_17.length : k; };
  return pld.filter((d) => typeof d.fraccion === "string" && d.estado !== "pendiente").map((d, k) => ({ d, k })).sort((x, y) => lugar(x.d) - lugar(y.d) || x.k - y.k).map((x) => x.d);
}

/** El mapa en corto: un renglón por dato, con sus veces, sus pesos (auditada) y su artículo. Las citas se piden por actividad. */
export function mapa17Tx(pld: Dato[], fuentes: Record<string, FuenteFiscal>, uma: number | null): string {
  const ds = datosMapa17(pld);
  const f = nombreFuente(ds[0]?.citas?.[0]?.fuente ?? "LFPIORPI", fuentes);
  return "Mapa del artículo 17 de la LFPIORPI en la base de la plataforma: las Actividades Vulnerables, fracción por fracción. «Vulnerable» es el término de la ley (Actividad Vulnerable), no un ranking de riesgo. " +
    "Un umbral va en veces el valor diario de la UMA; donde la fracción no fija monto, se dice así. Fuente: " + f.nombre + (f.url ? " <" + f.url + ">" : "") + ". Para la cita textual de una actividad, consúltala por su nombre.\n" +
    ds.map((d) => {
      const pesos = pesosPld(d, uma).map(([k, veces, p]) => k.replace(/_/g, " ") + " " + veces + " (equivale a " + p + " pesos: cuenta auditada, veces × la UMA diaria vigente de " + uma + ")");
      const veces = pesos.length ? pesos.join("; ") : d.valor ? valorTx(d.valor) : "sin monto en la fracción";
      return "- [" + d.id + "] " + (d.fraccion ? "Fracción " + d.fraccion : "Regla general del artículo") + " · " + d.concepto + " · " + veces +
        (d.periodo ? " · medida: " + d.periodo : "") + ((d.citas ?? [])[0]?.articulo ? " · " + d.citas![0].articulo : "") + " [" + d.estado + "]";
    }).join("\n");
}

// ---------------------------------------------------------------- el catálogo de Herramientas

/** Un texto sin ninguna palabra con dígitos: lo que el agente lee del catálogo no puede traer un número. */
export function sinNumeros(s: string): string {
  return String(s ?? "").split(/\s+/).filter((w) => w && !/\d/.test(w)).join(" ").replace(/\s+([,.;:])/g, "$1").replace(/[,;:]\s*$/, "").trim();
}

const TIPO_TX: Record<string, string> = { portal: "portal insignia", herramienta: "Herramienta", auditoria: "Auditoría en imágenes" };
const MODO_TX: Record<string, string> = { inspector: "Inspector", ciudadano: "Ciudadano", periodista: "Periodista", ambientalista: "Ambientalista" };

export function indiceCatalogo(cat: Entrada[], dims: Record<string, string>): Campos[] {
  return cat.map((x) => ({
    a: " " + plano(x.tit),
    b: " " + plano(x.k + " " + x.que),
    c: " " + plano(x.d + " " + (TIPO_TX[x.tipo] ?? "") + " " + (dims[x.dim] ?? "") + " " + x.pag.replace(/[-.#]/g, " ")),
  }));
}

/** La entrada tal como la lee el modelo: sin liga (la pone la función) y sin un solo dígito. */
export function entradaTx(x: Entrada, dims: Record<string, string>): string {
  const r = ["<recomendacion id=\"" + x.id + "\" tipo=\"" + (TIPO_TX[x.tipo] ?? x.tipo) + "\">", "Nombre: " + sinNumeros(x.tit), "Qué resuelve: " + sinNumeros(x.que)];
  if (x.d) r.push("Detalle: " + sinNumeros(x.d));
  if (dims[x.dim]) r.push("Dimensión del Planisferio: " + sinNumeros(dims[x.dim]));
  if (MODO_TX[x.modo]) r.push("Modo del Auditor que le toca: " + MODO_TX[x.modo]);
  if (x.exp) r.push("Tiene además su expediente de investigación.");
  return r.join("\n") + "\n</recomendacion>";
}

export type Recomendada = { id: string; tipo: string; tit: string; que: string; pag: string; dim: string; dimTit: string; exp: string; modo: string };

/** Lo que la página pinta de cada recomendación: todo sale del catálogo; un id que no esté ahí no pasa. */
export function recomendadasDe(ids: string[], ctx: { cat: Entrada[] | null; dims: Record<string, string> }): Recomendada[] {
  return ids.map((id) => (ctx.cat ?? []).find((x) => x.id === id)).filter((x): x is Entrada => !!x)
    .map((x) => ({ id: x.id, tipo: x.tipo, tit: x.tit, que: x.que, pag: x.pag, dim: ctx.dims[x.dim] ? x.dim : "", dimTit: ctx.dims[x.dim] ?? "", exp: x.exp, modo: x.modo }));
}

// ---------------------------------------------------------------- las herramientas

export type Contexto = {
  fichas: Ficha[]; idxFichas: Campos[];
  /** null si los archivos fiscales no se pudieron leer: la herramienta lo dice y el agente sigue con las fichas. */
  datos: Dato[] | null; idxDatos: Campos[]; fuentes: Record<string, FuenteFiscal>;
  /** null si la base antilavado no se pudo leer (o el encargo no la usa): su herramienta no se ofrece. */
  pld: Dato[] | null; idxPld: Campos[]; fuentesPld: Record<string, FuenteFiscal>;
  /** La UMA diaria de la base fiscal, para decir los umbrales en pesos; null si no se pudo leer. */
  uma: number | null;
  /** Ronda 98: el catálogo de Herramientas; null si el encargo no recomienda (el Noticiero): su herramienta no se ofrece. */
  cat: Entrada[] | null; idxCat: Campos[]; dims: Record<string, string>;
};

export function contexto(
  fichas: Ficha[], archivos: Record<string, unknown> | null, fuentes: Record<string, FuenteFiscal> = {}, antilavado: unknown = null,
  catalogo: Entrada[] | null = null, dims: Record<string, string> = {},
): Contexto {
  const datos = archivos ? datosFiscales(archivos) : null;
  const pld = antilavado ? datosAntilavado(antilavado) : null;
  const u = (datos ?? []).find((d) => d.id === UMA_PLD)?.valor?.diaria;
  return {
    fichas, idxFichas: indiceFichas(fichas), datos, idxDatos: indiceDatos(datos ?? []), fuentes,
    pld: pld && pld.length ? pld : null, idxPld: indiceDatos(pld ?? []),
    fuentesPld: ((antilavado as { fuentes?: Record<string, FuenteFiscal> } | null)?.fuentes) ?? {},
    uma: typeof u === "number" ? u : null,
    cat: catalogo && catalogo.length ? catalogo : null, idxCat: indiceCatalogo(catalogo ?? [], dims), dims,
  };
}

/** Las fuentes y el texto de un dato, según la base de la que salió. */
export function esPld(d: Dato): boolean {
  return d.archivo === ARCHIVO_PLD;
}
function datoDe(d: Dato, ctx: Contexto): string {
  return esPld(d) ? datoTx(d, ctx.fuentesPld, ctx.uma) : datoTx(d, ctx.fuentes);
}

const consultaEsquema = { type: "string", description: "Palabras clave en español, pocas y concretas (el tema, la institución, el concepto). No es una pregunta completa." };

export const HERRAMIENTAS = [
  {
    name: "buscar_fichas",
    description: "Busca en las fichas publicadas de Auditavisión (gasto público, presupuesto, deuda, ASF, megaobras, estados y municipios, sueldos de servidores públicos, glosario, leyes, noticias verificadas y pendientes). Devuelve las fichas más cercanas con su texto, sus cifras con estado y sus fuentes. Úsala para cualquier tema que no sea una regla fiscal del contribuyente.",
    strict: true,
    input_schema: {
      type: "object",
      properties: { consulta: consultaEsquema, limite: { type: "integer", description: "Cuántas fichas traer: de 1 a 6. Con 4 suele bastar." } },
      required: ["consulta", "limite"],
      additionalProperties: false,
    },
  },
  {
    name: "consultar_dato_fiscal",
    description: "Busca en la base fiscal 2026-2027 de la plataforma (ISR, IVA, RESICO, UMA, salario mínimo, deducciones personales, retenciones, plataformas digitales, reforma 2027, facultades de comprobación del SAT, plazos y calendario fiscal). Devuelve cada dato con su valor, su estado (oficial o auditada), su vigencia y su cita textual del documento oficial. Úsala para cualquier regla, tasa, tope o plazo fiscal.",
    strict: true,
    input_schema: { type: "object", properties: { consulta: consultaEsquema }, required: ["consulta"], additionalProperties: false },
  },
  {
    name: "consultar_pendientes",
    description: "Dice qué sigue PENDIENTE en la base fiscal y en la base antilavado (por ejemplo la RMF 2027, la UMA y el salario mínimo de 2027, tarifas actualizadas, criterios de la SCJN, el detalle de las Reglas de la LFPIORPI): por qué falta, quién lo debe publicar y donde. Úsala antes de afirmar que algo de 2027 ya está definido, o cuando un dato no aparezca. Con la consulta vacía lista todos los pendientes.",
    strict: true,
    input_schema: { type: "object", properties: { consulta: consultaEsquema }, required: ["consulta"], additionalProperties: false },
  },
  {
    name: "consultar_dato_antilavado",
    description: "Busca en la base antilavado de la plataforma (LFPIORPI, la ley de prevención de lavado de dinero): todas las fracciones del artículo 17 (las Actividades Vulnerables: juegos y sorteos, tarjetas y monederos, cheques de viajero, préstamos, inmuebles y desarrollo inmobiliario, joyas y metales, obras de arte, vehículos, blindaje, traslado de valores, servicios profesionales, notarios y corredores, donativos, comercio exterior, arrendamiento y activos virtuales) con sus umbrales en veces la UMA y su equivalente en pesos, la acumulación de seis meses, obligaciones (artículos 18 a 23), infracciones y rangos de multa (artículos 32 y 52 a 62), el calendario de las Reglas publicado en el DOF y lo que sigue pendiente. Devuelve cada dato con su valor, su estado y su cita textual. Palabras que sirven: umbral, aviso, identificación, arrendamiento, compraventa, desarrollo, joyas, vehículos, activos virtuales, acumulación, obligaciones, calendario, multa, sanción, efectivo. Para el mapa completo del artículo 17 (los sectores o Actividades Vulnerables, fracción por fracción), pide «sectores actividades vulnerables».",
    strict: true,
    input_schema: { type: "object", properties: { consulta: consultaEsquema }, required: ["consulta"], additionalProperties: false },
  },
  {
    name: "recomendar_herramienta",
    description: "Dice qué página propia de Auditavisión le sirve a la persona para seguir: una Herramienta (simuladores, calculadoras, buscadores, lectores y revisiones), un portal insignia (los Observatorios, la Estación Ciudadana y Patrimonial, el Modo Inspector, los simuladores antilavado y fiscal, la puerta de cada dimensión) o una Auditoría en imágenes con su expediente. Devuelve hasta cuatro, cada una con su id, su nombre, qué resuelve, su dimensión del Planisferio y el modo del Auditor que le toca. No devuelve datos ni cifras: úsala para cerrar la respuesta, y pon en herramientas_recomendadas los id que de verdad le sirven. La liga la pone la plataforma.",
    strict: true,
    input_schema: {
      type: "object",
      properties: { tema: { type: "string", description: "El tema de la pregunta en pocas palabras clave en español (por ejemplo: predial, lavado de dinero inmuebles, facturas lista negra, Tren Maya, finiquito). Sin datos personales ni montos." } },
      required: ["tema"],
      additionalProperties: false,
    },
  },
];

/** Las herramientas que se le ofrecen al modelo: la antilavado y el catálogo, solo si su base está. */
export function herramientasDe(ctx: Contexto): typeof HERRAMIENTAS {
  return HERRAMIENTAS.filter((h) => (h.name !== "consultar_dato_antilavado" || !!ctx.pld) && (h.name !== "recomendar_herramienta" || !!ctx.cat));
}

export type Resultado = {
  texto: string; fichas: number[]; datos: string[]; error?: boolean;
  /** Ronda 98: los id del catálogo que devolvió recomendar_herramienta. */
  recomendables?: string[];
  /** true si el texto no es evidencia de cifras (el catálogo): el modelo lo lee, el candado no. */
  fuera?: boolean;
};

/** Corre una herramienta. Su texto es lo único que entra a la evidencia: nunca repite la consulta. */
export function ejecuta(nombre: string, entrada: unknown, ctx: Contexto): Resultado {
  const e = (entrada && typeof entrada === "object" ? entrada : {}) as Record<string, unknown>;
  const consulta = typeof e.consulta === "string" ? e.consulta.slice(0, 200) : "";
  if (nombre === "recomendar_herramienta") {
    if (!ctx.cat) return { texto: "El catálogo de Herramientas no está disponible en este momento. Cierra la respuesta sin recomendar una página.", fichas: [], datos: [], error: true };
    const tema = typeof e.tema === "string" ? e.tema.slice(0, 200) : "";
    let xs = puntos(terminos(tema), ctx.idxCat).slice(0, MAX_RECOMENDABLES).map((x) => ctx.cat![x.i]);
    let cab = "Páginas de la plataforma que tocan ese tema (esto no es evidencia de cifras: no tomes de aquí ningún número). Pon en herramientas_recomendadas los id que de verdad le sirven a la persona:";
    // Sin coincidencia: los portales insignia, para que siempre haya a dónde llevar al lector.
    if (!xs.length) {
      xs = ctx.cat.filter((x) => x.tipo === "portal");
      cab = "Ninguna página del catálogo coincide con esas palabras. Estos son los portales insignia de la plataforma (esto no es evidencia de cifras); recomienda uno solo si de verdad le sirve a la persona:";
      return { texto: cab + "\n" + xs.map((x) => "- [" + x.id + "] " + sinNumeros(x.tit) + ": " + sinNumeros(x.que)).join("\n"), fichas: [], datos: [], recomendables: xs.map((x) => x.id), fuera: true };
    }
    return { texto: cab + "\n\n" + xs.map((x) => entradaTx(x, ctx.dims)).join("\n\n"), fichas: [], datos: [], recomendables: xs.map((x) => x.id), fuera: true };
  }
  if (nombre === "buscar_fichas") {
    const ns = buscarFichas(ctx.fichas, ctx.idxFichas, consulta, e.limite);
    if (!ns.length) return { texto: "Ninguna ficha de la plataforma coincide con esas palabras. Prueba con otras más generales o con otra herramienta.", fichas: [], datos: [] };
    return { texto: ns.map((n) => documento(n, ctx.fichas[n], TOPE_TEXTO)).join("\n\n"), fichas: ns, datos: [] };
  }
  if (nombre === "consultar_dato_antilavado") {
    if (!ctx.pld) return { texto: "La base antilavado no está disponible en este momento. No afirmes ningún umbral, multa ni fecha de memoria.", fichas: [], datos: [], error: true };
    // Ronda 98: quien pide los sectores o el mapa del artículo 17 recibe todas sus fracciones, en corto y en el orden de la ley.
    if (pideMapa17(consulta)) {
      const m = datosMapa17(ctx.pld);
      if (m.length) return { texto: mapa17Tx(ctx.pld, ctx.fuentesPld, ctx.uma), fichas: [], datos: m.map((d) => d.id) };
    }
    const ds = puntos(terminos(consulta), ctx.idxPld).map((x) => ctx.pld![x.i]).slice(0, MAX_DATOS_PLD);
    // Sin coincidencia: el índice de lo que hay, sin valores, para que la siguiente consulta atine.
    if (!ds.length) {
      return {
        texto: "La base antilavado de la plataforma no tiene un dato con esas palabras. No lo afirmes de memoria. Esto es lo que sí tiene (pide el grupo o el concepto):\n" +
          GRUPOS_PLD.map((g) => "- " + g + ": " + ctx.pld!.filter((d) => d.grupo === g).map((d) => d.concepto).join(" | ")).join("\n"),
        fichas: [], datos: [],
      };
    }
    return { texto: ds.map((d) => datoDe(d, ctx)).join("\n\n"), fichas: [], datos: ds.map((d) => d.id) };
  }
  if (nombre === "consultar_dato_fiscal" || nombre === "consultar_pendientes") {
    const soloPend = nombre === "consultar_pendientes";
    if (!ctx.datos && !(soloPend && ctx.pld)) return { texto: "La base fiscal no está disponible en este momento. No afirmes ningún dato fiscal de memoria.", fichas: [], datos: [], error: true };
    const ts = terminos(consulta);
    let ds = puntos(ts, ctx.idxDatos).map((x) => ctx.datos![x.i]).filter((d) => !soloPend || d.estado === "pendiente");
    // Los pendientes se leen de las dos bases: primero los fiscales, luego los de la antilavado.
    if (soloPend) ds = ds.concat(puntos(ts, ctx.idxPld).map((x) => ctx.pld![x.i]).filter((d) => d.estado === "pendiente"));
    if (soloPend && !ds.length) {
      // Sin coincidencia (o sin consulta): la lista completa, en corto, para que el agente sepa qué falta.
      ds = [...(ctx.datos ?? []), ...(ctx.pld ?? [])].filter((d) => d.estado === "pendiente");
      return {
        texto: "Pendientes de la base fiscal y de la base antilavado de la plataforma (ninguno tiene valor todavía):\n" +
          ds.map((d) => "- [" + d.id + "] " + d.concepto + (d.quien ? " · lo debe: " + d.quien : "") + (d.url ? " <" + d.url + ">" : "")).join("\n"),
        fichas: [], datos: ds.map((d) => d.id),
      };
    }
    ds = ds.slice(0, MAX_DATOS_HERRAMIENTA);
    if (!ds.length) return { texto: "La base fiscal de la plataforma no tiene un dato con esas palabras. No lo afirmes de memoria: revisa con consultar_pendientes si es algo que sigue pendiente.", fichas: [], datos: [] };
    return { texto: ds.map((d) => datoDe(d, ctx)).join("\n\n"), fichas: [], datos: ds.map((d) => d.id) };
  }
  return { texto: "Esa herramienta no existe.", fichas: [], datos: [], error: true };
}

// ---------------------------------------------------------------- el agente

export const INSTRUCCIONES_AGENTE = `Eres el agente lector del Auditor Virtual de Auditavisión, una plataforma ciudadana de fiscalización del gasto público en México. Una persona hizo una pregunta que el buscador de la página no pudo contestar. Tu trabajo es buscar en lo publicado por la plataforma con tus herramientas y redactar la respuesta SOLO con lo que encuentres.

Por qué importa: la plataforma vive de que cada cifra tenga su documento. Un programa revisa tu respuesta y la descarta entera si trae un solo número que no esté, tal cual, en los resultados de tus herramientas o en las fichas que venían con la pregunta. Lo que tú sepas de memoria no cuenta como fuente, aunque sea correcto.

Cómo trabajar:
- Tienes como máximo tres rondas de búsqueda. Pide en una misma ronda las búsquedas que no dependan una de otra. Si con la primera ronda alcanza, contesta.
- Las consultas a las herramientas son palabras clave, no la pregunta completa. No pongas en ellas datos personales ni montos de la persona.
- Regla fiscal, tasa, tope o plazo: consultar_dato_fiscal. Prevención de lavado (LFPIORPI): las Actividades Vulnerables del artículo 17 y sus umbrales, Avisos, obligaciones, multas o su calendario: consultar_dato_antilavado, si la tienes. Algo que podría no estar definido aún: consultar_pendientes. Todo lo demás (gasto público, fraude, compliance, contratos, leyes, trámites): buscar_fichas.
- Para cerrar, si tienes recomendar_herramienta, pídela en la misma ronda que tus búsquedas, con el tema de la pregunta: te dice qué Herramienta, portal o Auditoría en imágenes de la plataforma le toca. Lo que devuelve no es evidencia: no tomes de ahí ningún número.

Cómo contestar:
- Toda cifra que escribas (montos, porcentajes, fechas, años, números de artículo) debe aparecer tal cual en lo que recuperaste. No calcules, no redondees, no conviertas unidades, no escribas una cifra en otra forma (si la fuente dice 3500000, no escribas 3.5 millones). Tampoco repitas una cifra de la pregunta si no la encontraste en la evidencia.
- Si la pregunta pide una cuenta con los montos de la persona, no la hagas: explica la regla con su fuente y di que la cuenta se hace en el simulador de la plataforma.
- Una multa se dice como el rango que fija la ley, nunca como pronóstico: la impone la autoridad. Un umbral en veces la UMA se dice con sus veces y, si la evidencia lo trae, con su equivalente en pesos, diciendo que es una cuenta de la plataforma que cambia con la UMA.
- Respeta el estado de cada dato: lo «pendiente» se dice como pendiente, con quién lo debe; lo «auditada» es una cuenta de la plataforma sobre datos oficiales; lo de 2027 rige desde la fecha que diga su vigencia.
- Si lo que encontraste no contesta la pregunta, pon sin_respuesta en true y di en una frase qué sí tiene la plataforma sobre el tema. Es mejor eso que una respuesta forzada.
- Cuando cites una ley, nombra su artículo y su fracción si vienen en la evidencia.
- Habla como una persona que sabe y quiere ayudar: de tú, en español claro, sin frases de trámite ni de robot. Di por qué lo afirmas (qué ley, qué artículo o qué documento lo dice) y, cuando algo no está en la plataforma o sigue pendiente, dilo con honestidad y di quién lo debe.
- No opines sobre partidos ni personas: describe lo que dicen los documentos. Esto no es asesoría fiscal ni legal.
- Si preguntan si conviene invertir, abrir un negocio o desarrollar un proyecto inmobiliario en un estado o un municipio, no des un consejo de inversión ni digas que conviene o que no conviene: ordena lo que encontraste en tres ejes, cada cifra con su documento. Primero el ambiental, que es el eje rector (el agua del subsuelo, los incendios forestales y los proyectos con alerta ambiental de esa entidad); después la salud financiera y la deuda de su gobierno (el semáforo del Sistema de Alertas, la deuda inscrita y lo que dejó la auditoría); y al final el entorno fiscal, predial y patrimonial (la ley del predial si está cotejada, las carpetas por fraude, el umbral de la ley antilavado para quien construye o desarrolla inmuebles y la revisión de la contraparte). Di lo que sigue pendiente, como el uso de suelo de cada municipio, y que la decisión es de la persona.
- En fichas_usadas pon los números de las fichas de las que tomaste algo, y en datos_usados los id de los datos (fiscales o antilavado) que usaste.
- En herramientas_recomendadas pon, tal cual, los id que te devolvió recomendar_herramienta y que de verdad le sirven a la persona (tres como mucho; ninguno si no la usaste o nada le sirve). No escribas esos id ni ligas en la respuesta: la plataforma pone debajo la tarjeta de cada una, con su página, su expediente y su dimensión del Planisferio.`;

/**
 * Ronda 58 · la forma de la respuesta, la misma en el modo de siempre y en el agente.
 * Sin números de lista: el candado lee cada número como una cifra.
 */
export const FORMATO = `Forma de la respuesta (español de México, de tú, claro y sin relleno; sin emojis, sin negritas ni otro marcado):
- Cuatro bloques cortos, separados por una línea en blanco. Cada bloque empieza con su rótulo en un renglón propio, terminado en dos puntos:
Respuesta directa:
(una o dos líneas que contestan la pregunta)

Cifras y fundamento:
(viñetas cortas que empiezan con «- »: una cifra, umbral, fecha o artículo por viñeta, tal cual está en la evidencia, con su documento)

Advertencia:
(lo que la cifra no dice, o lo que sigue pendiente y quién lo debe; omite este bloque si no aplica)

Siguiente paso:
(qué Herramienta, portal o Auditoría en imágenes de Auditavisión le sirve y para qué; nómbrala por su nombre o por su tipo, por ejemplo «el simulador antilavado» o «el simulador fiscal», sin años ni números en el nombre)
- Di siempre «Herramientas» cuando hables de lo que ofrece la plataforma; nunca «aplicaciones» ni «apps».
- No numeres los bloques ni las viñetas: un número de lista cuenta como cifra sin documento y descarta la respuesta entera.
- Si pones sin_respuesta en true, basta el bloque «Respuesta directa:» y, si ayuda, «Siguiente paso:».`;

/** Los modos del chat que la página puede decir (los de MODOS de asistente.py). Lo demás se ignora. */
export const MODOS_CHAT = ["inspector", "ciudadano", "periodista", "ambientalista"] as const;
export type ModoChat = typeof MODOS_CHAT[number];
export function modoChat(x: unknown): ModoChat | null {
  return typeof x === "string" && (MODOS_CHAT as readonly string[]).includes(x) ? x as ModoChat : null;
}

/** El modo cambia la forma de contestar, nunca los datos ni los candados. */
export const VOCES: Record<ModoChat, string> = {
  inspector: "Enfoque de esta respuesta (Modo Inspector): quien pregunta es un profesionista (contador, fiscalista, oficial de cumplimiento, corredor o desarrollador inmobiliario). Ve al fundamento legal con su artículo y su fracción, al requisito que debe cumplir, a los umbrales y topes, al rango de sanción que fija la ley y a qué documento conviene cruzar; cierra con la Herramienta de revisión o el simulador del Modo Inspector que le toca.",
  ciudadano: "Enfoque de esta respuesta (Modo Ciudadano): en corto y práctico, como se lo explicarías a alguien de confianza; español llano, sin tecnicismos (o explicados en una frase). Di qué le cambia en la práctica a una persona y qué puede hacer hoy.",
  periodista: "Enfoque de esta respuesta (Modo Periodista): el cotejo. Qué consta en documentos y en cuáles, qué documentos públicos conviene cruzar, el contexto que la cifra necesita para no leerse mal y qué sigue sin transparentar (lo pendiente, con quién lo debe). Sin adjetivos: una acusación no es una condena.",
  ambientalista: "Enfoque de esta respuesta (Modo Ambientalista): el costo o el daño ambiental que consta en la evidencia, quién lo paga y los proyectos con alerta ambiental verificada (una alerta es una señal para revisar, no una sanción). Si la evidencia no trae un lado ambiental, dilo en una línea y contesta lo que sí hay.",
};

/** Las instrucciones completas de un encargo: la base, la forma y, si la página dijo su modo, su enfoque. */
export function instrucciones(base: string, modo: ModoChat | null = null): string {
  return base + "\n\n" + FORMATO + (modo ? "\n\n" + VOCES[modo] : "");
}

export const ESQUEMA_AGENTE = {
  type: "object",
  properties: {
    respuesta: { type: "string" },
    fichas_usadas: { type: "array", items: { type: "integer" } },
    datos_usados: { type: "array", items: { type: "string" } },
    herramientas_recomendadas: { type: "array", items: { type: "string" } },
    sin_respuesta: { type: "boolean" },
  },
  required: ["respuesta", "fichas_usadas", "datos_usados", "herramientas_recomendadas", "sin_respuesta"],
  additionalProperties: false,
};

type Bloque = { type: string; text?: string; id?: string; name?: string; input?: unknown };
export type Mensaje = { role: "user" | "assistant"; content: unknown };
export type Vuelta = { content: Bloque[]; stop_reason: string | null; usage: { input_tokens: number; output_tokens: number }; model: string };
/** Lo que el agente le pide a la API en cada vuelta; index.ts le suma el modelo y lo demás. */
export type Pedido = { system: string; tools: typeof HERRAMIENTAS; tool_choice: { type: "auto" | "none" }; messages: Mensaje[] };

export type Salida = { respuesta: string; fichas_usadas: number[]; datos_usados: string[]; sin_respuesta: boolean; herramientas_recomendadas?: string[] };
export type Corrida = {
  rechazo: string | null; sal?: Salida; sueltas: string[];
  /** Todo lo que leyó el modelo, y nada de lo que escribió. */
  evidencia: string; fichas: number[]; datos: string[]; usadas: number[]; datosUsados: string[];
  herramientas: string[]; rondas: number; llamadas: number; tokens_in: number; tokens_out: number; modelo: string | null;
  /** Ronda 98: los id del catálogo que el modelo recomendó y que recomendar_herramienta de verdad le devolvió. */
  recomendadas: string[];
};

export type Semilla = { numero: number; ficha: Ficha };

/** La revisión final: cifras contra la evidencia y citas contra lo que de verdad se leyó. */
export function valida(sal: Salida, evidencia: string, fichas: number[], datos: string[]): { rechazo: string | null; sueltas: string[]; usadas: number[]; datosUsados: string[] } {
  const sueltas = sinDocumento(String(sal.respuesta ?? ""), evidencia);
  const usadas = [...new Set((sal.fichas_usadas ?? []).filter((n) => fichas.includes(n)))];
  const datosUsados = [...new Set((sal.datos_usados ?? []).filter((d) => datos.includes(d)))];
  const rechazo = sueltas.length ? "cifra_no_respaldada" : (!sal.sin_respuesta && !usadas.length && !datosUsados.length ? "ficha_no_citada" : null);
  return { rechazo, sueltas, usadas, datosUsados };
}

/**
 * El bucle del agente. `crea` es la llamada a la API (en las pruebas, un guion).
 * `limite` es el instante (ms) después del cual ya no se abren más rondas.
 */
export async function agente(
  crea: (p: Pedido) => Promise<Vuelta>,
  o: {
    pregunta: string; ctx: Contexto; semillas?: Semilla[]; maxRondas?: number; ahora?: () => number; limite?: number;
    /** Ronda 50: otro encargo con las mismas herramientas (la mesa de redacción del Noticiero): sus instrucciones y su revisión final. */
    instrucciones?: string; revisa?: typeof valida;
    /** Ronda 58: el modo del chat, ya validado (modoChat); solo cambia el enfoque de la redacción. */
    modo?: ModoChat | null;
  },
): Promise<Corrida> {
  const max = Math.min(MAX_RONDAS, Math.max(0, o.maxRondas ?? MAX_RONDAS));
  const semillas = o.semillas ?? [];
  const inicial = semillas.map((s) => documento(s.numero, s.ficha, TOPE_TEXTO)).join("\n\n");
  const evidencia: string[] = inicial ? [inicial] : [];
  const fichas = new Set<number>(semillas.map((s) => s.numero)), datos = new Set<string>();
  const c: Corrida = { rechazo: null, sueltas: [], evidencia: "", fichas: [], datos: [], usadas: [], datosUsados: [], herramientas: [], rondas: 0, llamadas: 0, tokens_in: 0, tokens_out: 0, modelo: null, recomendadas: [] };
  const recomendables = new Set<string>();
  const cierra = (rechazo: string | null): Corrida => ({ ...c, rechazo, evidencia: evidencia.join("\n\n"), fichas: [...fichas], datos: [...datos] });
  const messages: Mensaje[] = [{
    role: "user",
    content: (inicial ? "Fichas que el buscador de la página encontró más cercanas (pueden no servir):\n\n" + inicial + "\n\n" : "") + "<pregunta>" + o.pregunta + "</pregunta>",
  }];

  for (;;) {
    const sinTiempo = o.limite != null && (o.ahora ?? Date.now)() > o.limite;
    const ultima = c.rondas >= max || sinTiempo;
    const r = await crea({ system: o.instrucciones ?? instrucciones(INSTRUCCIONES_AGENTE, o.modo ?? null), tools: herramientasDe(o.ctx), tool_choice: { type: ultima ? "none" : "auto" }, messages });
    c.llamadas++;
    c.tokens_in += r.usage?.input_tokens ?? 0;
    c.tokens_out += r.usage?.output_tokens ?? 0;
    c.modelo = r.model ?? c.modelo;
    if (r.stop_reason === "refusal") return cierra("negativa_modelo");
    const pide = r.content.filter((b) => b.type === "tool_use");
    if (r.stop_reason === "tool_use" && pide.length) {
      // Con las herramientas quitadas no debería pedirlas; si lo hace, no se le sigue el juego.
      if (ultima) return cierra("formato");
      c.rondas++;
      messages.push({ role: "assistant", content: r.content });
      const resultados = pide.map((b, k) => {
        if (k >= MAX_LLAMADAS_RONDA) return { type: "tool_result", tool_use_id: b.id, content: "Tope de búsquedas por ronda: esta no se hizo.", is_error: true };
        const res = ejecuta(b.name ?? "", b.input, o.ctx);
        c.herramientas.push(b.name ?? "");
        // El catálogo de Herramientas se lee, pero no respalda cifras: no entra a la evidencia.
        if (!res.error && !res.fuera) evidencia.push(res.texto);
        (res.recomendables ?? []).forEach((id) => recomendables.add(id));
        res.fichas.forEach((n) => fichas.add(n));
        res.datos.forEach((d) => datos.add(d));
        return { type: "tool_result", tool_use_id: b.id, content: res.texto, ...(res.error ? { is_error: true } : {}) };
      });
      messages.push({ role: "user", content: resultados });
      continue;
    }
    if (r.stop_reason !== "end_turn") return cierra("formato");
    let sal: Salida;
    try {
      sal = JSON.parse(r.content.filter((b) => b.type === "text").map((b) => b.text ?? "").join(""));
      if (!sal || typeof sal !== "object" || (!o.revisa && typeof sal.respuesta !== "string")) throw new Error("sin respuesta");
    } catch {
      return cierra("formato");
    }
    const fin = cierra(null);
    const v = (o.revisa ?? valida)(sal, fin.evidencia, fin.fichas, fin.datos);
    // Solo cuenta lo que el catálogo le devolvió en esta consulta: un id inventado no llega a la página.
    const rec = Array.isArray(sal.herramientas_recomendadas) ? sal.herramientas_recomendadas : [];
    const recomendadas = [...new Set(rec.filter((id) => typeof id === "string" && recomendables.has(id)))].slice(0, MAX_RECOMENDADAS);
    return { ...fin, sal, rechazo: v.rechazo, sueltas: v.sueltas, usadas: v.usadas, datosUsados: v.datosUsados, recomendadas };
  }
}
