// El catálogo de lo que se puede pagar con Mercado Pago (Ronda 86). NO SE EDITA A MANO: lo escribe
// herramientas/monetizacion.py (escribir_catalogo_mp) desde PRECIO_FUNDADOR, entre sus marcas, cada vez que se
// genera el sitio, y herramientas/prueba_pagos_mp.py detiene la revisión si difiere en un peso o en un token.
// El servidor nunca acepta un monto del navegador: solo el id del producto, y de aquí salen el precio y los tokens.
export type Producto = { tipo: "paquete" | "plan"; precio: number; tokens: number; titulo: string };

export const CATALOGO: Record<string, Producto> = /*catalogo*/{"t100":{"tipo":"paquete","precio":149,"tokens":100,"titulo":"Auditavisión · Paquete de 100 tokens"},"t400":{"tipo":"paquete","precio":499,"tokens":400,"titulo":"Auditavisión · Paquete de 400 tokens"},"pro":{"tipo":"plan","precio":149,"tokens":150,"titulo":"Auditavisión · Plan Pro (mensual)"},"pyme":{"tipo":"plan","precio":699,"tokens":1000,"titulo":"Auditavisión · Plan PyME / Despacho (mensual)"}}/*fin-catalogo*/;

/** El interruptor de monetizacion.py: mientras sea false, solo la administración prueba, y solo en modo pruebas. */
export const MONETIZACION_PUBLICA: boolean = /*monetizacion*/false/*fin-monetizacion*/;

export const MONEDA = "MXN";
