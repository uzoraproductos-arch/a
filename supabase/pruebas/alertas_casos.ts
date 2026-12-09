// Los casos de las alertas por correo (Ronda 72), sin red y sin nada propio de Deno ni de Node.
//   deno test --allow-read supabase/pruebas/alertas_test.ts
//   python3 herramientas/prueba_alertas.py      (con Node; corre en revision.py)
// Los correos de ejemplo son inventados (dominio ejemplo.mx): ninguno es de alguien.
import { correo, correoConfirma, correoResumen, igual, ligas, PAGINA, PANEL, TEMA_NOMBRE, TEMAS, temas, token } from "../functions/_comun/alertas.ts";

function igualQue(a: unknown, b: unknown, que: string) {
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(que + ": " + JSON.stringify(a) + " ≠ " + JSON.stringify(b));
}
function cierto(x: unknown, que: string) {
  if (!x) throw new Error(que);
}

const TOK = "0123456789abcdef".repeat(3);
const SITIO = "https://auditavision.com.mx/";

export function casos(): [string, () => void | Promise<void>][] {
  return [
    ["un correo se guarda en minúsculas y sin espacios", () => {
      igualQue(correo("  Ana.Perez@Ejemplo.MX "), "ana.perez@ejemplo.mx", "correo");
    }],
    ["lo que no tiene forma de correo no entra", () => {
      for (const malo of ["", "ana", "ana@", "@ejemplo.mx", "ana@ejemplo", "ana perez@ejemplo.mx", "ana@ejemplo..mx", "ana@ejemplo.m", "ana@ejemplo.123", 7, null, "a@b.c"]) {
        igualQue(correo(malo), null, "correo " + JSON.stringify(malo));
      }
      igualQue(correo("a".repeat(250) + "@ejemplo.mx"), null, "un correo demasiado largo");
    }],
    ["un correo no puede traer saltos de línea ni dos destinatarios", () => {
      igualQue(correo("ana@ejemplo.mx\nbcc: otro@ejemplo.mx"), null, "salto de línea");
      igualQue(correo("ana@ejemplo.mx,otro@ejemplo.mx"), null, "dos destinatarios");
      igualQue(correo("Ana <ana@ejemplo.mx>"), null, "con nombre");
    }],
    ["los temas salen sin repetir y en su orden", () => {
      igualQue(temas(["fiscal", "noticiero", "fiscal"]), ["noticiero", "fiscal"], "temas");
      igualQue(temas(TEMAS), TEMAS, "todos");
    }],
    ["un tema que no existe, o ninguno, no entra", () => {
      for (const malo of [[], ["deportes"], ["fiscal", "deportes"], "fiscal", null, [1], new Array(9).fill("fiscal")]) igualQue(temas(malo), null, "temas " + JSON.stringify(malo));
    }],
    ["cada tema tiene su nombre para el correo", () => {
      for (const t of TEMAS) cierto(TEMA_NOMBRE[t] && TEMA_NOMBRE[t].length > 4, "falta el nombre de " + t);
      igualQue(Object.keys(TEMA_NOMBRE).sort(), [...TEMAS].sort(), "sobran o faltan nombres");
    }],
    ["la llave de una liga son 48 caracteres hexadecimales", () => {
      igualQue(token(TOK), TOK, "llave");
      for (const malo of ["", TOK.slice(1), TOK + "0", TOK.toUpperCase(), TOK.replace("0", "g"), null, 5, "' or 1=1 --"]) igualQue(token(malo), null, "llave " + JSON.stringify(malo));
    }],
    ["las ligas llegan a la página del recuadro, con su llave", () => {
      const l = ligas(SITIO, TOK), l2 = ligas("https://auditavision.com.mx", TOK);
      igualQue(l.confirma, SITIO + PAGINA + "?confirma=" + TOK + "#alertas", "confirmar");
      igualQue(l.baja, SITIO + PAGINA + "?baja=" + TOK + "#alertas", "baja");
      igualQue(l2, l, "con o sin diagonal al final");
    }],
    ["el correo de confirmación trae las dos ligas, los temas y nada más", () => {
      const m = correoConfirma(SITIO, TOK, ["noticiero", "fiscal"]), l = ligas(SITIO, TOK);
      cierto(m.text.includes(l.confirma) && m.text.includes(l.baja), "faltan las ligas");
      cierto(m.text.includes(TEMA_NOMBRE.noticiero) && m.text.includes(TEMA_NOMBRE.fiscal), "faltan los temas");
      cierto(!m.text.includes(TEMA_NOMBRE.antilavado), "trae un tema que no se eligió");
      cierto(!/@/.test(m.text) && !/@/.test(m.subject), "el correo no repite la dirección de nadie");
      cierto(/7 días/.test(m.text) && /un clic/.test(m.text), "no dice el plazo o la baja");
      cierto(!/\n/.test(m.subject), "el asunto va en una línea");
    }],
    ["el resumen diario no sale si no hay pendientes", () => {
      for (const [r, a] of [[0, 0], [-1, 0], [NaN, 0], [0, NaN]]) igualQue(correoResumen(SITIO, r, a), null, "resumen " + r + "/" + a);
    }],
    ["el resumen diario dice solo los dos conteos y la liga al panel", () => {
      const m = correoResumen(SITIO, 3, 1)!;
      cierto(m.subject.includes("3 en Redacción") && m.subject.includes("1 en Ágora"), "asunto");
      cierto(m.text.includes("Redacción: 3 borradores") && m.text.includes("Ágora: 1 publicación pendiente"), "cuerpo");
      cierto(m.text.includes(SITIO + PANEL), "falta la liga al panel");
      igualQue(m.text.match(/\d+/g), ["3", "1"], "trae un número que no es un conteo");
      const u = correoResumen(SITIO, 1, 0)!;
      cierto(u.text.includes("Redacción: 1 borrador\n") && u.text.includes("Ágora: 0 publicaciones pendientes"), "singular y cero");
    }],
    ["las llaves se comparan completas", () => {
      cierto(igual(TOK, TOK), "iguales");
      cierto(!igual(TOK, TOK.slice(0, -1) + "0") && !igual(TOK, TOK.slice(1)) && !igual("", TOK), "distintas");
    }],
  ];
}
