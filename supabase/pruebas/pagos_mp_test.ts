// Los casos de los pagos con Mercado Pago, con Deno: deno test --allow-read supabase/pruebas/pagos_mp_test.ts
import { casos } from "./pagos_mp_casos.ts";

for (const [nombre, fn] of casos()) Deno.test(nombre, fn);
