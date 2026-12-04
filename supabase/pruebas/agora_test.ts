// deno test --allow-read supabase/pruebas/agora_test.ts
// Los casos viven en agora_casos.ts (los corre también herramientas/prueba_agora.py, con Node).
import { casos } from "./agora_casos.ts";

for (const [nombre, fn] of casos()) Deno.test(nombre, fn);
