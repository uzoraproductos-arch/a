// deno test --allow-read supabase/pruebas/alertas_test.ts
// Los casos viven en alertas_casos.ts (los corre también herramientas/prueba_alertas.py, con Node).
import { casos } from "./alertas_casos.ts";

for (const [nombre, fn] of casos()) Deno.test(nombre, fn);
