// Los casos de El Ágora en vivo (Ronda 63), sin red y sin nada propio de Deno ni de Node.
//   deno test --allow-read supabase/pruebas/agora_test.ts
//   python3 herramientas/prueba_agora.py      (con Node; corre en revision.py)
// Los textos de ejemplo son inventados: ningún correo, RFC, CURP ni teléfono de aquí es de alguien
// (el RFC es el genérico de prueba del SAT).
import { entero, fuente, ids, limpia, MOTIVOS, POSTURAS, revisaHilo, revisaReplica, revisaReporte, sesion, seudonimo, TEMAS, TIPOS, TOPES, traeIdentidad } from "../functions/_comun/agora.ts";

function igual(a: unknown, b: unknown, que: string) {
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(que + ": " + JSON.stringify(a) + " ≠ " + JSON.stringify(b));
}
function cierto(x: unknown, que: string) {
  if (!x) throw new Error(que);
}

const HILO = {
  postura: "dato_doc", tema_id: "deuda", seudonimo: "@AuditoraMX_21", color: "#1a56b8",
  tesis: "El techo de deuda no es lo que se pedirá", contenido: "Un techo es un máximo autorizado.\nLa fuente lo dice así.",
  fuente_url: "https://dof.gob.mx/nota_detalle.php?codigo=5712345678901",
};

/** Lo que una publicación trae y la tabla rechazaría: cada una debe salir de limpia() ya sin el dato. */
export const CON_DATOS: [string, string][] = [
  ["Escríbeme a ana.perez@ejemplo.mx para platicar", "[CORREO]"],
  ["Mi RFC es XAXX010101000 por si sirve", "[RFC]"],
  ["Mi CURP es GOMC900101HDFRRL09 por si sirve", "[CURP]"],
  ["Llámame al 5512345678 cuando quieras", "[TELEFONO]"],
  ["Llámame al 55 1234 5678 cuando quieras", "[TELEFONO]"],
  ["Marca al (33) 1234-5678 y pregunta", "[TELEFONO]"],
];

/** Lo que un debate sobre el gasto necesita decir y no es un dato personal: debe quedar tal cual. */
export const SIN_DATOS: string[] = [
  "El Ramo 33 sumó $1,250,000 millones en 2026 según el PEF.",
  "Son 2,478 municipios y 32 entidades; la ley es de 2024.",
  "El art. 17, fracción XV, fija 1,605 veces la UMA.",
  "Lee https://dof.gob.mx/nota_detalle.php?codigo=5712345678901&fecha=13/11/2026 y dime.",
  "@AuditoraMX_21 tiene razón: falta el saldo.",
];

export function casos(): [string, () => void][] {
  return [
    ["limpia() cambia cada dato personal por su marca", () => {
      for (const [t, marca] of CON_DATOS) {
        const s = limpia(t);
        cierto(s.includes(marca), "falta " + marca + " en: " + s);
        cierto(!traeIdentidad(s), "todavía trae un dato: " + s);
      }
    }],
    ["limpia() deja las cifras, los artículos y las ligas del debate", () => {
      for (const t of SIN_DATOS) {
        igual(limpia(t), t, "cambió un texto sin datos personales");
        cierto(!traeIdentidad(t), "tomó por dato personal: " + t);
      }
    }],
    ["limpia() conserva los párrafos y no deja pasar la marca interna", () => {
      igual(limpia("Uno.\r\n\r\n\r\n\r\nDos   con   espacios.\n Tres. "), "Uno.\n\nDos con espacios.\nTres.", "párrafos");
      igual(limpia("ab https://x.mx/1 c"), "ab https://x.mx/1 c", "marca interna");
    }],
    ["traeIdentidad() ve lo mismo que la restricción de la tabla", () => {
      for (const t of ["ana@ejemplo.mx", "ñandú@correo.mx", "1234567890", "XAXX010101000", "GOMC900101HDFRRL09", "55 1234 5678", "55-1234-5678"]) cierto(traeIdentidad(t), "no vio: " + t);
      for (const t of ["https://sitio.mx/a?id=12345678901234", "$1,250,000", "2024-2025", "@VozCívica", "art. 53, fracción III"]) cierto(!traeIdentidad(t), "vio de más: " + t);
    }],
    ["un hilo bien hecho sale listo para la cola, y nunca con un estado", () => {
      const r = revisaHilo({ ...HILO, estado: "publicado", fijado: true, apoyos: 99, nota_admin: "x", id: 7 });
      cierto(r.ok, "debió pasar");
      if (r.ok) {
        igual(Object.keys(r.hilo).sort(), ["color", "contenido", "fuente_url", "postura", "seudonimo", "tema_id", "tesis"], "campos del hilo");
        igual(r.hilo.contenido, HILO.contenido, "el argumento conserva su salto de línea");
        igual(r.hilo.fuente_url, HILO.fuente_url, "la fuente no se toca");
      }
    }],
    ["un hilo con datos personales entra ya sin ellos", () => {
      const r = revisaHilo({ ...HILO, tesis: "Pregunten por el contrato al 55 1234 5678", contenido: "Mi correo es ana@ejemplo.mx y mi RFC XAXX010101000." });
      cierto(r.ok, "debió pasar, ya limpio");
      if (r.ok) {
        cierto(!/5678|ana@|XAXX/.test(r.hilo.tesis + r.hilo.contenido), "se coló un dato personal");
        cierto(r.hilo.contenido.includes("[CORREO]") && r.hilo.contenido.includes("[RFC]"), "faltan las marcas");
      }
    }],
    ["lo que sinIdentidad no cambia y la tabla rechazaría se devuelve con su aviso", () => {
      const r = revisaHilo({ ...HILO, contenido: "Depositen a la cuenta $1234567890 del banco." });
      cierto(!r.ok && /datos personales/.test(r.error), "debió avisar de datos personales");
    }],
    ["el seudónimo lleva arroba, no es un dato personal y no suplanta a la plataforma", () => {
      for (const s of ["@AuditoraMX_21", "@VozCívica", "@Bajío.Libre", "@a-b"]) igual(seudonimo(s), s, "seudónimo válido");
      for (const s of ["Sin arroba", "@", "@a", "@con espacio", "@ana@ejemplo.mx", "@Auditavisión", "@auditavision_oficial", "@Admin", "@Moderador_1", "@" + "a".repeat(31), "@<script>", 7, null]) {
        igual(seudonimo(s), null, "seudónimo que no debe pasar: " + s);
      }
      cierto(!revisaHilo({ ...HILO, seudonimo: "@Administración" }).ok, "un hilo firmado como la administración");
    }],
    ["la fuente es opcional y solo https", () => {
      igual(fuente(""), null, "vacía");
      igual(fuente(undefined), null, "sin fuente");
      igual(fuente(" https://www.asf.gob.mx/informe "), "https://www.asf.gob.mx/informe", "https");
      for (const f of ["http://dof.gob.mx/x", "javascript:alert(1)", "https://usuario@sitio.mx/x", "https://sin-punto", "dof.gob.mx", "https://a.mx/" + "x".repeat(400), 5]) igual(fuente(f), false, "fuente que no debe pasar: " + f);
      cierto(!revisaHilo({ ...HILO, fuente_url: "http://dof.gob.mx/x" }).ok, "un hilo con fuente http");
    }],
    ["la postura es una de las cuatro, y el tema desconocido va al debate general", () => {
      igual(POSTURAS, ["dato_doc", "pregunta", "replica", "alerta"], "posturas");
      for (const p of ["a_favor", "verificado", "", undefined]) cierto(!revisaHilo({ ...HILO, postura: p }).ok, "postura que no debe pasar: " + p);
      const r = revisaHilo({ ...HILO, tema_id: "chismes", color: "red" });
      cierto(r.ok && r.hilo.tema_id === "general" && r.hilo.color === "#334155", "tema y color por omisión");
      cierto(TEMAS.includes("general") && TEMAS.length === 13, "los temas del muro");
    }],
    ["los topes de cada texto se cumplen", () => {
      cierto(!revisaHilo({ ...HILO, tesis: "Corta" }).ok, "tesis corta");
      cierto(!revisaHilo({ ...HILO, tesis: "a".repeat(TOPES.tesis[1] + 1) }).ok, "tesis larga");
      cierto(!revisaHilo({ ...HILO, contenido: "a".repeat(TOPES.contenido[1] + 1) }).ok, "argumento largo");
      cierto(revisaHilo({ ...HILO, contenido: "a".repeat(TOPES.contenido[1]) }).ok, "argumento en el tope");
      cierto(!revisaHilo({ ...HILO, contenido: 5 }).ok, "argumento que no es texto");
    }],
    ["una réplica necesita su hilo, su firma y su texto", () => {
      const r = revisaReplica({ hilo_id: 3, tipo: "dato", seudonimo: "@Regio_10", contenido: "El art. 2 lo fija.", fuente_url: "", estado: "publicado" });
      cierto(r.ok, "debió pasar");
      if (r.ok) igual(Object.keys(r.replica).sort(), ["color", "contenido", "fuente_url", "hilo_id", "seudonimo", "tipo"], "campos de la réplica");
      cierto(!revisaReplica({ hilo_id: "3", seudonimo: "@Regio_10", contenido: "Sin hilo válido" }).ok, "hilo que no es número");
      cierto(!revisaReplica({ hilo_id: 3, seudonimo: "@Regio_10", contenido: "a".repeat(TOPES.replica[1] + 1) }).ok, "réplica larga");
      const t = revisaReplica({ hilo_id: 3, tipo: "insulto", seudonimo: "@Regio_10", contenido: "Tipo desconocido." });
      cierto(t.ok && t.replica.tipo === "contrapunto" && TIPOS.includes(t.replica.tipo), "tipo por omisión");
    }],
    ["un reporte lleva motivo de la lista y un detalle sin datos personales", () => {
      const r = revisaReporte({ tipo: "hilo", id: 4, motivo: "retiro", detalle: "  Es mío   y quiero retirarlo " });
      cierto(r.ok && r.reporte.detalle === "Es mío y quiero retirarlo", "detalle limpio");
      cierto(revisaReporte({ tipo: "replica", id: 4, motivo: "odio" }).ok, "sin detalle");
      cierto(!revisaReporte({ tipo: "hilo", id: 4, motivo: "me cae mal" }).ok, "motivo desconocido");
      cierto(!revisaReporte({ tipo: "muro", id: 4, motivo: "spam" }).ok, "tipo desconocido");
      cierto(!revisaReporte({ tipo: "hilo", id: 0, motivo: "spam" }).ok, "id cero");
      cierto(!revisaReporte({ tipo: "hilo", id: 4, motivo: "otro", detalle: "a".repeat(301) }).ok, "detalle largo");
      const d = revisaReporte({ tipo: "hilo", id: 4, motivo: "datos_personales", detalle: "Publicó el correo ana@ejemplo.mx" });
      cierto(d.ok && d.reporte.detalle === "Publicó el correo [CORREO]", "el reporte no repite el dato que denuncia");
      cierto(MOTIVOS.includes("retiro"), "se puede pedir el retiro");
    }],
    ["los ids y la sesión del navegador se validan", () => {
      igual(entero(5), 5, "entero"); igual(entero(-1), null, "negativo"); igual(entero(1.5), null, "decimal"); igual(entero("5"), null, "texto");
      igual(ids([1, 2, 2, "3", -4, 5.5, null]), [1, 2], "ids");
      igual(ids(Array.from({ length: 90 }, (_, i) => i + 1)).length, 40, "tope de ids");
      igual(ids("1,2"), [], "ids que no son lista");
      igual(sesion("abcdef0123456789"), "abcdef0123456789", "sesión");
      for (const s of ["corta", "CON-MAYUSCULAS-0123", "a".repeat(41), 5]) igual(sesion(s), null, "sesión que no debe pasar");
    }],
  ];
}
