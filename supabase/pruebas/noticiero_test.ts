// deno test --allow-read supabase/pruebas/noticiero_test.ts
// Los casos viven en noticiero_casos.ts; aquí solo se leen las fichas
// publicadas del repositorio (asistente-base.js), sin red.
import { casos } from "./noticiero_casos.ts";

const s = Deno.readTextFileSync(new URL("../../assets/auditor/js/asistente-base.js", import.meta.url));
const i = s.indexOf("window.AUDITOR_BASE = "), j = s.lastIndexOf("};");
for (const [nombre, fn] of casos({ fichas: JSON.parse(s.slice(i + "window.AUDITOR_BASE = ".length, j + 1)).fichas })) Deno.test(nombre, fn);
