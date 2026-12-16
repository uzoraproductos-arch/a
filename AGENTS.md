# AGENTS.md — Auditavisión

Instrucciones permanentes para cualquier agente de código que trabaje en este
repositorio: Antigravity, Astra/Codex, Cursor, Claude Code o quien venga.

Aquí están **las reglas**. Dónde va el proyecto, en corto, está en
[ESTADO.md](ESTADO.md): empieza por ahí. Lo que está hecho, lo que falta y por
qué se decidió cada cosa está completo en [CONTEXT.md](CONTEXT.md).

---

## 0. El objetivo: la plataforma tiene dos partes

**Decisión del autor, 24-10-2026.** Todo cambio se mide contra esta estructura:

| Parte | Pestaña | Qué es |
|---|---|---|
| **La de consulta** (dogmática, teórica, de aprendizaje) | **Enciclopedia** (`enciclopedia-auditavision.html`: Números, Datos y Aprende) | La fuente de información de todo: cifras, leyes, glosario, Poderes, ambiente. |
| **La de uso** | **Auditor Virtual** (abre `herramienta-inspector-pregunta.html`) | El producto estrella. **Le resuelve al usuario todo lo que se le ofrezca**: cualquier dato, municipio, salud financiera, investigación o auditoría en imágenes. Encuentra, explica y lleva a la página de la Enciclopedia o de la herramienta donde está el detalle. |

- **El Auditor trabaja en cuatro modos** (decisión del autor, 29-10-2026:
  «las herramientas… se van a convertir como en estos modelos que contienen
  las inteligencias artificiales»): **Inspector** (la investigación más
  completa: expedientes, entes, estados de cuenta, RFC, nepotismo, contratos
  y megaobras), **Periodista** (un tema contado como nota, con las Noticias;
  se llamó «Reportero» hasta que el autor lo renombró el 29-10-2026, y
  `?modo=reportero` sigue sirviendo),
  **Ciudadano** (en corto, como un amigo, con la Calculadora Cívica; es el
  modo con el que abre) y **Ambientalista** (costo y daño ambiental). Viven
  en `MODOS` de `herramientas/asistente.py`: cada uno con su saludo, sus
  aplicaciones y sus preguntas de ejemplo (`modo_de()`); se eligen en el
  botón de la cabecera del chat, se recuerdan en el navegador (`av-modo`) y
  se piden por la dirección (`?modo=periodista`). **Periodista** (29-10-2026) suma bajo la respuesta
  «📰 La nota del Periodista» (`periodista()` de `asistente.js`): lo que casi nadie
  cuenta, sacado de la base (ASF, pendientes con quién los debe, cotejos de lo
  que circula, lo que sigue); **lo «privilegiado» es lo enterrado en documentos
  públicos, nunca un rumor**. El banco de pruebas acepta `modo`. **El modo cambia la forma de
  investigar y de contestar, nunca los datos** (§2). Por entregas: (a) el
  selector, hecho; (b) la forma de responder de cada modo, hecha (Periodista el
  29-10-2026; los otros tres el 04-11-2026: `inspectorCapa()`, «🔍 La revisión del
  Inspector»: de qué está hecha la respuesta por chip, sus documentos, lo que falta y
  por dónde seguir; `ciudadanoCapa()`, «🙋 En corto»: la respuesta en una oración, sus
  palabras difíciles con el glosario y su estado de cuenta cívico; `ambientalistaCapa()`,
  «🌎 La mirada ambiental»: los proyectos con alerta ambiental del tema o del estado
  y quién los paga, o, si no hay, el puente del tema a su lado ambiental (`AMB_PUENTE`, solo a páginas que existen);
  sin nota, el Periodista enseña los puntos ciegos que toca la respuesta y calla en las herramientas. **Ninguna capa agrega cifras**. Cada modo ofrece pasarse al que le
  toca, con `MODO_PAL` de `asistente.js`, y el banco de pruebas lee la capa de
  cualquier modo con `capaModo()`); (c) el dictamen de cada modo, hecho (04-11-2026): el
  enlace lleva `&modo=` y el dictamen suma la capa del modo como capítulo, «La lectura del
  modo X», sin botones; la página vuelve a contestar con la base y **el modo no entra a la
  huella**.
- **Las cuatro herramientas se mudaron a la Enciclopedia** (29-10-2026): su
  índice es la quinta tarjeta de Números, «Herramientas del Auditor»
  (`numeros-herramientas-del-auditor.html`, `HERR_INDICE` y `HERR_SITIO` de
  `apartados.py`), y sus páginas cuelgan de ahí en las migas.
  `herramientas.html` solo redirige.
  **El Modo Inspector es las Grandes investigaciones** («realizar grandes
  investigaciones a través de seis aplicaciones»): una sola página,
  `herramienta-inspector.html`, con sus aplicaciones (siete desde el
  28-10-2026: la sexta es Nepotismo y parentesco). Ya no presenta al
  chat como su «otra división», y `herramienta-inspector-investigaciones.html`
  solo redirige ahí. Su imagen son las cámaras con ojos (elegida por el
  autor, dibujada desde el 27-10-2026: `herr-inspector-ilustracion.svg`); el
  chat lleva el foróptero, en la ilustración del autor desde el 29-10-2026
  (`herr-auditor-foroptero.webp`, `foto_clase: 'foto-auditor'`).
- El Auditor Virtual tiene que funcionar y verse como lo mejor de la
  plataforma: un dato que la plataforma tiene y el chat no encuentra es un
  error (ver §5 ter).
- Comunidad queda aparte, como la tercera pestaña, y **Noticias** es la
  cuarta desde el 28-10-2026 (ver §5 bis).

### 0 quater. El menú de cinco pestañas y el Planisferio

**La Enciclopedia se volvió Planisferio** (decisión del autor, Ronda 7, 22-11-2026). Las pestañas quedan:
**Auditor** (tres modos: Ciudadano, Periodista y Ambientalista; sin la barra «Moverte desde aquí» bajo el chat),
**Servicios** (el Inspector y «¿Para quién es?»: cada perfil de `PERFILES` con su porqué y sus servicios, `sv_para_quien()`;
**un perfil nuevo necesita su expresión en `PAL_PERFIL`**), **Planisferio** (absorbe Números, Datos y Aprende),
**Comunidad** (desde la Ronda 26D, la red social cívica del Ágora: el muro al centro y las acciones cívicas a la derecha; Donaciones sigue viva en `donaciones.html` y la Biblioteca del Erario, `diccionario.html`, es el último destino de la barra lateral) y **Noticiero**
(arranca como portal del periódico: cabeza corta, «Lo último, verificado» y las tarjetas, con **Garantías cívicas**).
**Una sola regla, por el nombre del archivo, dice a dónde va cada página** (`herramientas/traslado.py`): `REGLAS` manda cada
página de la antigua Enciclopedia a una de las diez dimensiones, `BIBLIOTECA` a Comunidad, `NOTICIERO` a Garantías y `PRIVADAS`
(las cuatro portadas: `enciclopedia-auditavision.html`, `sigue-el-dinero.html`, `descarga-los-datos.html`, `aprende.html`) a la
administración. La leen `pestana_de()`, `_traslado_migas()` de `apartados.py` (migas «Planisferio › <Dimensión> › …» y la
pestaña marcada) y su gemela de `volver-auditor.js`; `traslado.py --prueba` compara las dos. **Una página nueva de esas
familias necesita su regla**, o se queda en Comunidad. Cada dimensión tiene su página con todo lo que trae
(`planisferio-dim-<id>.html`, `paginas_dim()`, armada de las páginas ya generadas: sin cifras propias). **Ninguna liga pública
lleva a las portadas privadas**: `sin_privadas()` las cambia por su sustituta (`SUSTITUTA`, y `ANCLAS` o el `?abrir=` de su
portada para las viejas), `acceso.js` solo las abre en el navegador de la administración y el panel las lista en su hoja
«Enciclopedia». Ningún archivo cambió de nombre y ninguna cifra se movió.

**Ronda 8 (22-11-2026): el Inspector de Servicios no se traba, «ficha» y «dictamen» se separan y hay portafolio.**
- **En el Auditor el documento se llama «ficha»; en Servicios, «dictamen»** (decisión del autor). Los tres modos del Auditor
  (Ciudadano, Periodista, Ambientalista) dicen «Generar ficha» y la página abre como «Ficha cívica independiente»; el modo
  Inspector (Servicios) dice «Generar dictamen». Es el mismo documento, con la misma base, folio y huella: lo decide `esFicha()`
  de `asistente.js` por el modo. **Un rótulo nuevo del documento pasa por `docNom()`.**
- **El panel de `servicios-revisa.html` carga el motor solo al usarlo y una sola vez** (`sv-mostrador.js`): la página sale al
  instante; al escribir, tocar un ejemplo o cambiar de servicio, el marco carga `servicios-respuesta.html?vista=1` sin pregunta, y
  cada revisión se arma ahí mismo con `AuditorBot.arma(q, abre)`, sin recargar la base. **Nunca se vuelve a poner `marco.src` por
  pregunta.** La vista del panel va sin rótulos del chat («De un vistazo», «aplicación N de M», «Verla completa», «Cerrar la
  aplicación», «Ya revisamos esto por ti», los otros modos, la Enciclopedia y las rutas a otras pestañas): arriba «Lo que encontró el
  Inspector», luego la respuesta entera con su revisión completa, su aplicación y su expediente, y al final «Generar dictamen».
- **Los servicios que reciben archivos traen su zona para soltarlos** (`SV_SUELTA` de `apartados.py`: facturas y nómina, XML al
  Lector de facturas; contrapartes, la cartera a la matriz del padrón). Los archivos pasan al campo de la aplicación en el mismo
  navegador; **nada se sube**. Si el campo no existe en la página de la aplicación, la generación se detiene.
- **El portafolio de investigaciones** (`av-portafolio`, solo en el navegador, hasta 60): «💾 Guardar en mi portafolio» en el
  panel, y la lista en el panel y en `expedientes-investigacion.html#portafolio`. Guarda servicio, pregunta, fecha, título y el
  enlace del dictamen; **nunca la respuesta ni un archivo**. Su renglón está en `_AV_NAVEGADOR`.
- **El predial suma el Estado de México, León y Saltillo: 233 municipios y alcaldías en 10 entidades.** Las tablas que la ley imprime
  con saltos van con `saltos_ley` (que la página lee) y `inverso()` no inventa valor en sus huecos; un rústico puede llevar sobretasa
  (`rustico.tipo = 'sobretasa'`); un mínimo anual va como `minimo.anual` con su sexta parte por bimestre; un tope «sobre el primer»
  tanto en veces la UMA anual va en `tope_uma_anual`. **San Luis Potosí capital está en `ESPERA`** (rango 1 con dos tasas, tabla sin
  «en adelante» y un descuento que exceptúa a todo el art. 7). Los PDF que un portal no sirve se guardan en `investigaciones/predial/`
  y `cc_predial.py` revisa su huella.

**Ronda 9 (23-11-2026): el expediente visual, el lugar elegido y los recargos de Tijuana.**
- **El expediente visual** (`assets/auditor/js/insp-visual.js`, `InspVisual.arma()`): cuando una revisión toca una entidad o un
  municipio, el panel de `servicios-revisa.html` (bajo «Lo que encontró el Inspector», `#paVisual`) y el dictamen (tras la respuesta,
  `#dicVisual`) suman la miniatura del mapa (el Marco Geoestadístico del INEGI de `docs/geo/`, el municipio resaltado) y gráficas en SVG
  sin librerías: lo que entra (Ramos 28 y 33 y lo que recaudó, con el estado y la fuente de `D.met`; en un municipio, el EFIPEM), la deuda
  y el Sistema de Alertas, la ASF, la deuda inscrita en el RPU (los tres acreedores con más saldo, suma derivada), las carpetas por fraude
  del SESNSP y las megaobras con alerta ambiental de su entidad. **No trae cifras propias; cada barra se mide contra la más grande de su
  cuadro y no se suman años distintos. No entra a la huella** (se calcula sobre la ficha: probado con y sin el módulo, misma huella).
  El lugar sale de la pregunta (`charla.lugar()`) o del selector (`lugarDe()` de `asistente.js`).
- **El selector «Entidad + Municipio»** en radiografía, temporada y entrega (`SV_LUGAR` y `sv_entidades()` de `apartados.py`,
  `#svMostLugar` de `sv-mostrador.js`): las 32 entidades con su clave del INEGI y, al elegir una, sus municipios del padrón (que se carga
  solo entonces), siempre «Municipio, Entidad · clave» para que no se confundan los homónimos. Elegir revisa al momento; la pregunta lleva
  «Municipio de…» (o «Alcaldía…») para que el dictamen, que solo recibe la pregunta, encuentre el mismo lugar. **Un servicio territorial
  nuevo va en `SV_LUGAR`.**
- **Los recargos del predial de Tijuana ya se calculan** (Paquete de Datos 7): el año vence el 31 de marzo (art. 5) y es exigible el 1 de
  abril; 2 % por mes o fracción en mora (art. 63 de su Ley de Ingresos) sobre el impuesto sin accesorios (art. 108 de la Ley de Hacienda
  Municipal de Baja California, p. 45 del PDF, con su huella); «hasta por 5 años», leído como 60 meses (derivado y dicho). Sin actualización
  (esa ley no la prevé para créditos fiscales); la multa y los gastos de ejecución siguen pendientes (art. 65 de la Ley de Ingresos contra el
  art. 175 de la LHM). `adeudoAnual()` de `cc-predial.js` y `adeudo_anual()` de `cc_predial.py` son gemelas: **un municipio que cobra por año
  lleva `recargo.anual` con su `venc` y su `max_meses`.**

**Ronda 10 (23-11-2026): Cuernavaca, paquetes piloto y auditoría UX.**
- **Cuernavaca entra al predial** (`_cuernavaca()` de `cc_predial.py`; 234 municipios y alcaldías en 11 entidades): tarifa del art. 6 por bimestre y estímulos del art. 103 **como facultad del ayuntamiento, nunca como derecho**. Lo que su ley remite a otra no cotejada (el ajuste del art. 93 ter-5 de la Ley General de Hacienda Municipal, y la actualización y los recargos del Código Fiscal para el Estado de Morelos) **no se aplica: va en `nota` y en `acc_pend`**, y la cuota mínima ambigua tampoco.
- **Los paquetes piloto** (`PAQUETES` de `apartados.py`) juntan servicios que ya existen, sin montos (decisión del autor: los precios salen de los pilotos; tabla interna en `docs/PAQUETES-PILOTO.md`). **Un paquete no agrega campos a la solicitud**: llena servicio, tema y pregunta. Un paquete con un servicio que no existe o con un monto detiene la generación.

**Ronda 11 (23-11-2026): el adeudo de Cuernavaca y la Ley de Ingresos 2027 publicada.**
- **Las leyes de ingresos valen un año** (regla del autor): la federal y las municipales se cambian cada enero por la del año nuevo, y con ellas sus tasas de recargos y descuentos. Una ley del año que viene ya publicada se dice como tal («rige desde el 1 de enero»), sin mover las cifras de «hoy», que siguen con la vigente.
- **Cuernavaca calcula su adeudo con el Código Fiscal para el Estado de Morelos** (`m.recargo.cfm`: `adeudo_cfm()` de `cc_predial.py` y `adeudoCfm()` de `cc-predial.js`, gemelas). Lo que es lectura nuestra (los recargos sobre el impuesto actualizado y el factor truncado al diezmilésimo) va dicho en la nota del municipio. **Un municipio cuya ley remite a un código estatal lleva ese código en `ley_extra`**, con su liga, su huella y sus artículos, y la página lo lista en las fuentes.
- **La LIF 2027 se lee de su JSON con huella y cuadre** (`lif27()` de `presupuesto_modulos.py`): ninguna cifra de la ley se escribe en el código. **El PEF 2027 no se da por publicado sin su decreto en el DOF**, ni con una fecha de aprobación que no tenga documento.

**Ronda 12 (23-11-2026): el portal de acceso en dos planos** (`docs/ux/REDISENO-PORTAL-ACCESO.md`, aprobado por el autor).
- **`canjea-tu-codigo.html` va en dos planos**: el hero con la imagen editorial (`FOTO_ENTRADA` de `acceso.py`, con su huella: si el archivo cambia, la generación se detiene), la identidad a la izquierda y la tarjeta de acceso (`.ac-card`) a la derecha; abajo, los cuatro ejes en 2×2 y la banda de lo último y las preguntas frecuentes. **La tarjeta tiene dos pestañas, «Tengo código» y «Solicitar código»** (`pedir()` de `acceso-paginas.js`): un botón nuevo que pida código lleva `data-pide-codigo`, no otro formulario. Las cifras de la tira del hero salen de `monetizacion.contadores()` (`TIRA_ENTRADA`), **nunca escritas a mano**.
- **La entrada no carga `auditavision.css`**: lo que necesite de ahí (como el tamaño de `svg.ico`) va en `acceso.css`, bajo `.ac-entrada-cuerpo`.

**Ronda 13 (24-11-2026): el pase de la administración se activa a la vista.**
- **El pase de la semana nunca se activa en silencio**: `activaPase()` de `acceso-paginas.js` dice en el panel si se activó, hasta cuándo, o por qué no (`MOT_PASE`), con «Reintentar». **Un motivo nuevo que devuelva el canje lleva ahí su frase.** Cambiar el código de la semana vuelve a activar el pase.
- **El candado manda al panel, no a la entrada, a quien ya tiene la sesión de la administración en esa pestaña** (`fuera()` de `acceso.js`), y el panel regresa a la página de `?volver=` (solo páginas de la plataforma, nunca la entrada ni el panel).
- **Un rango oficial que no se pudo bajar sigue pendiente con su liga**, aunque se recuerde: los umbrales del Sistema de Alertas esperan el PDF del Reglamento.

**Ronda 14 (24-11-2026): los rangos del semáforo del Sistema de Alertas.**
- **Los límites de los rangos bajo, medio y alto viven solo en `docs/deuda/sistema-alertas-umbrales.json`**, copiados de los Acuerdos de la SHCP en el DOF; `sistema_alertas.py` revisa la huella de sus tres PDF (`investigaciones/leyes/`) y la continuidad de los límites, y los leen el Planisferio, `insp-visual.js` (`D.sda`) y el chat (`D.sdaR`). **Ningún módulo escribe un límite a mano.**
- **El color lo da Hacienda; el rango de cada indicador es nuestro** (cifra oficial junto al límite: «auditada»). La regla del art. 14 va al pie de la letra y **su hueco no se rellena** (medio en el primero y solo uno de los otros en alto). `sistema_alertas.py --prueba` (corre en `revision.py`) debe reproducir el color de cada estado y municipio medido: si un corte nuevo no cuadra, se revisa si cambió el Acuerdo antes de tocar nada.

**Ronda 15 (24-11-2026): el DOF sin «www.» y el PEF 2027 en espera.**
- **El DOF se liga como `https://dof.gob.mx/`**: su certificado no vale para `www.dof.gob.mx`. `boveda.py` guarda cada dirección con su anfitrión canónico (`CANONICO`); **un anfitrión nuevo con el mismo problema va ahí**, y la ficha vieja queda «sustituida», nunca borrada.
- **El PEF 2027 entra solo con su decreto**: `pef27()` de `presupuesto_modulos.py` devuelve `None` mientras no exista `docs/paquete-2027/pef-2027-dof.json`; con él, exige la huella en `PEF27_SHA`, la fecha del DOF y los cuadres contra los totales que imprime el decreto. **Ningún total se calcula para llenar el JSON.**

**Ronda 16 (24-11-2026): la sesión de la administración abre las pestañas.**
- **Con la sesión de dos factores (aal2) de la pestaña, `acceso.js` deja entrar sin el pase de la semana** (`sesionAdmin()`): si el pase no se activa, la administración ya no vuelve al panel en cada pestaña. Una sesión sin el segundo factor sigue mandando al panel. **Lo que protege los datos es `es_admin()` en la base, no el candado del navegador.**

**Ronda 17 (24-11-2026): la entrada de la administración dura 12 horas.**
- **El panel, al confirmar la sesión aal2, deja `av-admin-hasta` en `localStorage` por 12 horas** (`marcaAdmin()` de `acceso.js`), porque `sessionStorage` es de una sola pestaña; «Salir» la borra. **Un dato nuevo del navegador va en `_AV_NAVEGADOR`** del aviso de privacidad.

**Ronda 18 (24-11-2026): el enlace del correo y el límite de intentos.**
- **Una dirección con `#access_token=` o `#error_description=` va al panel antes que cualquier regla del candado** (`acceso.js`), y el panel pide el enlace con `origin + pathname`: **nunca con parámetros**, que Supabase no reconoce como dirección permitida.
- **El panel no canjea nada al abrir**: cada canje cuenta en el límite de la entrada (`dentroDelLimite` de la función `codigo`) y el código maestro comparte ese límite. El pase de la semana se activa con su botón; **una acción automática nueva que llame a `codigo` necesita otra cuenta en el límite o no va**. Esto matiza la Ronda 13: el pase sigue sin activarse en silencio, y ahora tampoco solo.

**Ronda 19 (24-11-2026): el código maestro, sin límites** (decisión del autor). **El código maestro se revisa antes que `dentroDelLimite` y no cuenta en él**, y al entrar deja `av-admin-hasta` por 365 días (`marcaAdmin(true, 365)`): abre todas las pestañas sin el segundo factor. **El candado sigue para todos los demás, y el panel y los datos siguen pidiendo aal2**: «sin límites» es para entrar, no para saltarse `es_admin()`.

**Ronda 20 (24-11-2026): las pestañas del panel salen de sus botones.** `acceso-paginas.js` lee las hojas de `[data-hoja]`: **una hoja nueva va solo en `HOJAS` de `acceso.py`**. El panel es pestaña «Administración» (`EXCEPCIONES` y `EXC`), así que sus ligas a las portadas privadas no pasan por el chat.

**Ronda 21 (25-11-2026): el Auditor reúne sus cuatro modos, con el Inspector primero** (decisión del autor; matiza el §0 quinquies: el Inspector vive también en Servicios). Orden fijo: Inspector, Ciudadano, Periodista y Ambientalista (`ORDEN_AUDITOR` de `asistente.py`). **La página del Auditor va con barra lateral y lienzo modular** (`herramientas/auditor_bento.py`), sin franja de cabeza, con la imagen de la entrada de fondo del encabezado (se revisa por la huella de `acceso.FOTO_ENTRADA`) y la de Servicios en el hero, cuyas preguntas son `PREGUNTAS_ENTRADA`: **se cambian allá, nunca aquí**, y la entrada no se toca): **ningún número de esa página se escribe a mano** (salen de `monetizacion.contadores()`), **nunca un monto**, y el Escáner Cero CIEC **nunca sube un archivo ni pide la Contraseña del SAT**. **La única liga directa entre pestañas es la del Noticiero a una Auditoría en imágenes** (`DIRECTAS` de `servicios_fichas.py`, con `data-directa="seo"`): otra excepción necesita decisión del autor y su renglón ahí.

**Ronda 22 (25-11-2026): un solo chat, la plataforma abierta y la administración ilimitada** (decisiones del autor). **La página del Auditor tiene una sola caja de pregunta y un solo selector de modos, los del hero**: de la plática original solo se ve el hilo, y solo cuando hay una pregunta; **no se vuelve a mostrar una segunda caja** (lo que el chat escribe en la suya pasa a la del hero, `auditor-bento.js`). **El candado está apagado** (`CANDADO = False`): todo lo público abre sin código y para Google; la entrada es la página para ingresar, y las portadas privadas, el panel (`es_admin()` con aal2) y los Servicios (`SERVICIOS_OPERAN`) siguen protegidos. **La cuenta vive en `cuenta()` de `acceso.js`**: «Ingresar» o «Mi acceso» para el público, «Administración ∞ · Servicios y tokens ilimitados» para la administración; ahí irá el saldo de tokens, **nunca un monto sin pilotos**.

**Ronda 23 (25-11-2026): el Auditor, limpio y con una sola navegación** (diseño «Solo barra lateral» del autor; matiza la Ronda 21). **`herramienta-inspector-pregunta.html` no lleva la barra superior del sitio ni la franja del Modo Inspector** (`pagina()` de `apartados.py` las quita y pone el logo de favicon): su única navegación es la barra lateral (marca, «Nueva revisión», Auditor, Servicios con el número de `SERVICIOS`, Planisferio, Noticiero y Comunidad, «Tu portafolio» y, al fondo, la cuenta de `cuenta()` de `acceso.js`, que a la administración la lleva a su panel). El lienzo va en blanco, sin hero ni fotos: el encabezado, **la única caja** (modos con su pista arriba; «Adjuntar XML / CSV · Cero CIEC» y «Dictaminar» abajo: los archivos se leen en el navegador), cuatro ejemplos, la plática, el lector y **seis accesos directos a Servicios** (`ACCESOS` de `auditor_bento.py`: **un servicio que no esté en `SERVICIOS` detiene la generación; nunca un monto**). El pie trae los cinco conteos de `monetizacion.contadores()` (`pie()`). **En esa página no va ni un emoji**: íconos SVG de trazo (`TRAZOS` e `ico()`), sin librerías.

**Ronda 24 (25-11-2026): la Estación de Auditoría en tres paneles y el Precio Fundador publicado** (decisiones del autor; matiza la Ronda 23 y la Ronda 10).
- **El Auditor va en tres paneles** (`auditor_bento.py`, `auditor-bento.js`): a la izquierda la barra de la Ronda 23 (con «Cómo funciona (3 pasos)», un recorrido que **solo abre con su botón** y deja `av-tour-visto`); al centro la imagen de la entrada bajo un velo claro (**su huella es la de `acceso.FOTO_ENTRADA`**), el encabezado con el logo, «¿Quiénes somos?» y las preguntas que rotan, que son **`QUIENES_ENTRADA` y `PREGUNTAS_ENTRADA` de `acceso.py`: se cambian allá, nunca aquí**, la única caja con «Probar XML de muestra» (un CFDI ficticio, sin timbre, armado en el navegador con los RFC genéricos de prueba del SAT `EKU9003173C9` y `XAXX010101000`: **nunca un RFC real**) y la plática; a la derecha la **Mesa de Trabajo** (desde 1100 px; más angosta, un cajón): «Herramientas» (los seis `ACCESOS`, cada uno con su etiqueta **leída de la tabla del Precio Fundador**, nunca escrita) y «Expediente vivo», que **solo enseña las ligas, los chips, el dictamen y el «Saber más» que ya trae la última respuesta del chat: no agrega cifras ni documentos**. «Guardar en mi portafolio» guarda la pregunta, la fecha y el enlace del dictamen (`av-portafolio` con `o: 'auditor'`), nunca la respuesta.
- **Los únicos montos de la plataforma son los de `PRECIO_FUNDADOR` de `monetizacion.py`** (Libre, paquetes de tokens, Plan Pro, Plan PyME / Despacho y Gobierno / Corporativo, con el consumo en tokens de cada acción). Los leen `servicios.html` (`#precio-fundador`) y la Mesa de Trabajo, siempre dentro de `<!--precio-fundador-->`: **`pagina()` de `apartados.py` detiene la generación si un monto en MXN aparece fuera de esa marca**, y `revisa_fundador()` si el anual no son diez meses o el Precio Fundador no es menor al regular. **`MONETIZACION` sigue apagado: no hay pagos en línea** (entran con su pasarela, Ronda 27, solo con luz verde del autor); hoy se opera con códigos piloto y promocionales, y la página lo dice junto a sus botones. Los paquetes piloto (`PAQUETES`) y los encargos siguen sin monto.
- **La barra lateral del Auditor termina siempre en la Biblioteca** (`diccionario.html`; `NAV` y `BIBLIOTECA` de `auditor_bento.py`): Auditor, Servicios y Planes, Planisferio, Noticiero, Comunidad y Biblioteca. **Un destino nuevo entra antes que ella**, o la generación se detiene.
- **Imagen única**: el Auditor y `servicios.html` no llevan las imágenes del formato anterior (`IMAGENES_VIEJAS`: los encabezados de Servicios, el foróptero, la ilustración del Inspector y las `showcase_*` del Noticiero); `pagina()` se detiene si aparece una. La única imagen editorial del Auditor es la de la entrada, de fondo del centro. El dictamen, `insp-visual.js`, la entrada y el Noticiero no cambian.
- **`servicios.html` va en cinco bloques sin emojis** (`servicios_planes.py`): qué puedes hacer, a quién va dirigido (`GRUPOS` reúne los perfiles de `PERFILES`: **un perfil nuevo necesita ahí su grupo**), qué es gratis y los planes, el código promocional y el catálogo por objetivo (**un servicio nuevo necesita su renglón en `ACCESO`: «Gratis» o «Con tokens / Plan»**); siguen «Lo que arriesgas» y las preguntas frecuentes. Sus dos botones a la entrada son ligas directas por decisión del autor (`DIRECTAS` de `servicios_fichas.py`, `data-directa="seo"`).

**Ronda 25 (25-11-2026): el Semáforo Patrimonial Inmobiliario** (Plan Maestro del autor). **Es una respuesta del chat, no una página**: `patrimonial()` de `asistente-charla.js` (antes que el grupo empresarial, el precio de la vivienda, el padrón y el predial en `respuesta0()`), y así el panel de `servicios-revisa.html?s=simulacion`, el Auditor y el dictamen dicen lo mismo y la huella no cambia de un día a otro. Tres bloques: ¿con quién firmas? (**la revisión de la desarrolladora es la de `integral()`, solo con RFC de persona moral; de una persona física no se dice nada**), su predial (la ley de `calc.pred`; **un municipio sin ley cotejada es `pendiente` de la plataforma, nunca una tasa adivinada**) y el contexto (Índice SHF, SESNSP y Sistema de Alertas, cada uno de su módulo). **Las tres advertencias van siempre**: el Índice SHF no es un avalúo ni se compara con el valor catastral, una carpeta no es una condena y una coincidencia es una señal para revisar, nunca una acusación. Un servicio que deba armar la pregunta del semáforo va en `SV_PATRI` de `apartados.py`. La liga desde el simulador del predial va al Auditor con la pregunta puesta, no directo a Servicios (§0 quinquies).

**Ronda 26 (26-11-2026): el Escudo Cero CIEC** (Plan Maestro del autor). **Ningún servicio pide la Contraseña del SAT (CIEC) ni la e.firma, y ningún XML se sube**: el sello `cero_ciec()` de `insp_factura.py` lo dice en el Lector y en el panel de los servicios de `SV_SUELTA`. **El aviso al proveedor es un borrador que el lector copia y manda él**: la plataforma nunca envía un correo ni un mensaje a nombre de nadie; sale de las mismas señales de `revisar()` y `cruce()` (`hallazgos()` de `insp-factura.js`), con su fundamento, y no incluye lo que le toca a quien recibe la factura (la retención de IVA) ni los recibos de nómina. **El seguimiento de hallazgos (`av-hallazgos`) vive solo en el navegador**: el estado lo pone el lector y no dice nada al SAT; nunca guarda el XML. **El indicador 3 del Sistema de Alertas en el expediente visual lee la cifra de la base y el límite de `D.sda`**: un rango alto se dice como señal para revisar el plazo de pago, nunca como pronóstico de que el gobierno no pagará, y no entra a la huella.

**Ronda 26B (26-11-2026): la carcasa unificada** (decisión del autor; matiza la Ronda 23 y el §5 bis). **Toda página lleva la misma barra lateral, la del Auditor** (`auditor_bento.lado()`, puesta por `cabecera()` de `apartados.py` entre `<!--carcasa-->` y `<!--/carcasa-->`), sin la barra superior vieja; **solo el dictamen (`SIN_LADO`) la conserva, para no tocar su diseño**, y en un marco (`av-en-chat`, la vista del panel, el visor) no se ve. El destino marcado sale de `MENU`, como antes, y la barra lo dice en `data-pestana`: **una página que deba marcar otra pestaña se arregla en `MENU` o en `EXCEPCIONES`, nunca en la barra**. Bajo la Biblioteca va «Cómo clasificamos los datos» (`LEYENDA`). Un destino nuevo sigue entrando antes que la Biblioteca. **La raíz abre el Auditor**: `index.html` solo se queda con `?visor=1` o `?ir=`, y así la mide la guardia. **El Expediente vivo** dibuja el lugar de la última pregunta con `insp-visual.js` (`AuditorBot.visual`) y lista como «Portales para profundizar» las páginas de la plataforma que esa respuesta ya liga: **no agrega cifras ni ligas, y no entra a la huella**.

**Ronda 26C (26-11-2026): proporciones y regreso al Auditor** (decisión del autor; matiza la Ronda 26B). La barra lateral mide **268 px** y **su logo es el botón de «Quiénes somos»** (`#apartadoPresentacion`, que abre el cajón de `apartados.js`), sin caja blanca; el nombre liga al Auditor. **El encabezado del Auditor va sobre la imagen de la entrada bajo un velo azul marino que se desvanece a blanco donde arranca la caja**: su alto lo mide `auditor-bento.js` (`--avb-cab-h`), así que **un bloque nuevo del encabezado entra dentro de `.avb-cab`** o queda sin velo; la imagen sigue siendo solo la de `acceso.FOTO_ENTRADA`. **El botón flotante «Volver al Auditor» sale en toda página fuera del Auditor** (`volver-auditor.js`; nunca en la entrada, el dictamen, el panel ni un marco: `SIN_VOLVER`), con la plática guardada o como «Preguntar al Auditor», y se oculta por pestaña con `av-volver-oculto`.

**Ronda 26D (26-11-2026): Comunidad como red social cívica y la Biblioteca editorial** (decisión del autor; matiza el §0 quater). **Comunidad (`participa.html`) y `agora.html` llevan el mismo bloque, `agora_red()` de `apartados.py`**: al centro el compositor y el muro real del Ágora (`agora.js`, solo en el navegador: **nunca usuarios, hilos ni cifras de ejemplo**) con «Abrir en el Auditor»; a la derecha «Cuéntanos lo que viste» (el cajón `[data-puerta]`: si falta, la generación se detiene), «Derecho de réplica» y las reglas del debate. Donaciones y la Biblioteca ya no son tarjetas de Comunidad, y **`donaciones.html` no se borra**. **La Biblioteca (`diccionario.html`) es un centro de referencia editorial**: encabezado en tarjeta (`cab_extra: 'bib-cab'` y `cab_bloque`, el buscador y la barra A–Z de `bib_buscador()`), las colecciones de `BIB_COLECCIONES` (**un apartado nuevo de `BIBLIOTECA` necesita ahí su renglón** o la generación se detiene) y la rejilla de términos de `biblioteca-portada.js`, que lee `AUDIT_DB.glosario` y liga a `glosario.html#<ancla>` (la misma ancla que `glosario.js`). **Esas tres páginas van sin emojis dentro de `<main>`** (`SIN_EMOJI`). El fondo del Auditor se recorre al corredor arbolado bajo un velo más luminoso, con un velo suave solo detrás del título para que el blanco no baje de 4.5:1.

**Ronda 26E (26-11-2026): el fondo completo, la barra limpia y el portafolio a un toque** (decisión del autor; matiza las Rondas 26C y 26D). **El centro del Auditor lleva la imagen de la entrada en todo su fondo, con el degradado diagonal de `acceso.css`** (`.ac-hero-foto::after`), sin corte a blanco ni `--avb-cab-h`: lo que se lee va en tarjetas blancas (la caja, los ejemplos, la plática, el lector) o sobre los velos del encabezado. **La barra lateral arranca con la marca y los seis destinos**; «+ Nueva investigación» (`#avbNueva`) va dentro de «Tu portafolio». **«Guardar en mi portafolio» va bajo cada respuesta del hilo (`.avb-rguarda` de `auditor-bento.js`) y en cada Auditoría en imágenes (`guarda()` de `auditorias.py`, `[data-av-guarda]` que mueve `volver-auditor.js`)**: escribe en `av-portafolio` solo la pregunta o el título, la fecha, el enlace del dictamen y, de una página, su dirección (`u`); **nunca la respuesta ni una cifra**. Una entrada con `u` se reabre en esa dirección en los cuatro lectores del portafolio (la barra en el Auditor y fuera de él, el panel de Servicios y los Expedientes). **Una página nueva que se guarde lleva `data-av-guarda` con `data-q` y `data-u`**, no otro guardado.

**Ronda 27A (26-11-2026): la billetera de tokens** (decisión del autor; matiza la Ronda 24: `MONETIZACION` sigue apagado y no hay pagos en línea). **La billetera vive en `assets/auditor/js/tokens.js` (`window.AvTokens`), en el `<head>` de toda página después de `acceso.js`** (las plantillas lo traen; `acceso.js` lo carga si falta), y guarda en `av-tokens` solo el saldo, los movimientos, las huellas de lo pagado (nunca la pregunta) y los códigos canjeados. **Lo que cuesta cada acción vive solo en `PRECIO_FUNDADOR['consumo']` y lo gratis en `PRECIO_FUNDADOR['gratis']`**: `monetizacion.escribir_tokens()` los escribe en `tokens.js` al generar, y `revisa_fundador()` detiene la generación si falta una acción de la billetera, si la bienvenida no alcanza para probar el Inspector o si la pregunta no es lo más barato. **Una acción nueva que gaste tokens llama a `AvTokens.cobra(clave, huella)`** con una clave de la tabla; nunca escribe un número. Se cobra en `responde()` de `asistente.js` (por modo; `?q=&abre=` es libre y lo que no se contestó se devuelve), en el enlace al dictamen (captura de clic en `tokens.js`), en el panel de Servicios solo para los servicios «Con tokens» de `servicios_planes.ACCESO` (`pago` de `sv_mostrador()`) y en los archivos propios del Auditor y del panel (`lote`); **la lectura abierta nunca pasa por la billetera**, y la administración (o un código de tokens ilimitados) no gasta. **Los códigos dan tokens o tokens ilimitados durante su vigencia** (`tokens` y `tokens_ilimitado` de `codigos`, migración `20261126000001`); el canje los suma una vez por código en cada navegador. **La billetera es una medida de uso en el navegador, no una cuenta ni dinero**: borrar los datos del sitio la reinicia. En la Ronda 27B se sincroniza con una cuenta por correo y la pasarela, sin cambiar `AvTokens`.
**Ronda 28 (26-11-2026): el panel de la administración como cabina de control** (pedido del autor; matiza las Rondas 13 y 20). **`administracion-codigos.html` empieza en la primera pantalla**: su encabezado va compacto (`cab_extra: 'ac-cab'`) y el panel abre con una barra (`.ac-tope`: quién entró, el pase de la semana y «Salir»), las pestañas de `HOJAS` con **un trazo de `auditor_bento.TRAZOS`, nunca un emoji** (la página está en `SIN_EMOJI`), y las explicaciones largas plegadas en `<details class="ac-nota">`: **una ayuda nueva del panel va plegada, no como párrafo suelto**. En celular las pestañas son una tira que se desliza y las tablas van en tarjetas (las etiquetas de cada dato viven en `acceso.css`: **una columna nueva de `#acTabla`, `#acSol` o `#acBit` necesita ahí su etiqueta**). **El segundo factor dice su motivo real** (`segundoPaso()` de `acceso-paginas.js`): un QR en pantalla es siempre nuevo y hay que borrar la entrada anterior de la aplicación; sin QR, el factor confirmado se borra en Supabase. **Una lectura que falla al abrir (códigos, pase o código maestro) no borra la sesión**: se dice cuál en `#acAviso`; solo «no eres de la administración» cierra el panel. La lógica de la sesión, `es_admin()`, el código maestro y la Ronda 18 no cambiaron. Los tokens se dan desde el panel desde la Ronda 28B.

**Ronda 28B (26-11-2026): los tokens, calibrados y a la mano en el panel** (decisión del autor; matiza las Rondas 21, 24, 27A y 28). **Pagar siempre da más que lo gratis**: `revisa_fundador()` detiene la generación si un paquete o un plan no da más tokens que los gratis del plan Libre, si el precio por token no baja del paquete chico al grande y del Plan Pro al PyME, o si el Plan PyME no dice los dictámenes que de verdad dan sus tokens; **lo que un plan todavía no hace en el servidor va con «(próximamente)»**, nunca como si ya operara. **Los tokens gratis se renuevan cada mes calendario** (`renueva()` de `tokens.js`, con `'renueva': 'mes'` de la tabla): quien tiene menos vuelve a esa cantidad y **a nadie se le resta saldo**. **El Auditor abre en Ciudadano** (`MODO_INICIAL` de `asistente.py`), el modo de la pregunta sencilla, y **solo se recuerda el modo que el lector eligió**: el Inspector · Pro se elige a propósito. **Las preguntas de ejemplo rotan en «Pregúntale al Auditor»** (`CHIPS` de `auditor_bento.py`, después de `acceso.PREGUNTAS_ENTRADA`, que no se toca): ya no hay fila de botones bajo la caja; el lienzo llega a 1140 px y en celular «¿Quiénes somos?» abre plegado. **En el panel, los tokens tienen su columna en `#acTabla`** (con su etiqueta de celular en `acceso.css`), se eligen al generar, al editar y **al atender una solicitud** (`atender_solicitud`, migración `20261126000002`); renovar un código no cambia sus tokens. **El panel solo manda los tokens si se eligieron**, para seguir sirviendo aunque la migración no haya llegado a Supabase.

**Ronda 29 (27-11-2026): la respuesta del Auditor como hoja de resultado** (pedido del autor: mejorar la interacción y el diseño de las respuestas al dictaminar; matiza las Rondas 24, 26B y 26E). **Con una pregunta, la página cambia de estado** (`avb-hay` de `auditor-bento.js`): el encabezado se guarda, queda **un solo chat** (decisión del autor: «se ve raro que sean como dos bloques, dos chats»): la plática crece con la página, **sin ventana con barra propia**, y la caja es el pie de la misma tarjeta, pegada abajo de la pantalla (en celular, al final de la plática); **no se vuelve a separar la caja de la plática en dos tarjetas**; su barra fija (`.avb-rbar`) dice la última pregunta, lo último que gastó la billetera y «Hacer otra pregunta». **Cada respuesta con datos abre con sus hallazgos clave en mosaicos** (`claveHtml()` de `asistente.js`: las primeras cuatro cifras de su ficha, las mismas que abren el dictamen; **nunca una cifra escrita ahí**), sigue con la respuesta, su fuente y sus acciones (con «Guardar en mi portafolio» entre ellas) y reparte lo demás en pestañas (`hoja()` de `auditor-bento.js`): la lectura del modo, «En gráficas» (el expediente visual de `insp-visual.js`, **solo en la última respuesta**, que ya no va en la Mesa), «Documentos» y «Para seguir», donde **el servicio va al final**. **La hoja solo mueve lo que el chat ya pintó: no agrega cifras ni ligas y nada entra a la huella**; **un bloque nuevo de la respuesta necesita su pestaña en `hoja()`**, o se queda arriba, a la vista. Una aplicación ya abierta no se guarda en una pestaña. La espera dice sus tres pasos (`.pa-pasos`), solo en el Auditor.

**Ronda 30 (27-11-2026): Servicios y Planes como mostrador** (orden y botones decididos por el autor; matiza la Ronda 24). **`servicios.html` tiene un solo encabezado** (`sp.hero()` de `servicios_planes.py`; la cabecera de la plantilla queda en las migas, `cab_extra: 'svp-cab'`) **con la regla del cobro, una sola en toda la sección** (`sp.regla()`): revisarlo tú es gratis o gasta tokens, un plan da más tokens y el encargo se cotiza por escrito (hoy, con código vigente: lo dice `SERVICIOS_OPERAN`). **Un texto nuevo de Servicios no dice «nunca un monto» ni «solo con código» a secas: dice cuál de las tres.** Orden: encabezado y tira de secciones (`sp.nav()`), planes, banda del código, catálogo, cuatro revisiones para empezar, lo que arriesgas y preguntas; **sin rótulos «Bloque N»**. **Cada plan lleva su botón** (`sp.precios()`): Libre al Auditor, los paquetes y los planes a «Solicitar código» de la entrada con lo elegido anotado (`?pedir=1&interes=`, que `acceso-paginas.js` pone en el motivo), y Gobierno a la cotización; **mientras `MONETIZACION` siga apagado, ningún botón dice «comprar» ni «pagar»**, y la página dice que nada se cobra ahí. La tabla de consumo va plegada. **El catálogo es un mostrador** (`sp.catalogo()` y `sv-catalogo.js`): una tarjeta por servicio con dos filtros que se combinan, «Soy» (los grupos de `GRUPOS`: **un grupo nuevo necesita su nombre corto en `GRUPOS_CORTO`**) y «Busco» (las familias de `LINEAS`); reúne «¿A quién va dirigido?», y sin JavaScript se ven todos. **La etiqueta de cada tarjeta sale de `ACCESO` y de la tabla del Precio Fundador** («Gratis» o los tokens de `servicio`), nunca escrita, y su forma de cobro por encargo va aparte («Por encargo: …», de `COBRO`); cada tarjeta lleva además a su ficha (`servicio-<id>.html`). **El panel del Inspector dice lo que gasta antes de revisar** (`costoTx()` de `sv-mostrador.js`, con la tabla de `tokens.js`).

**Ronda 31 (27-11-2026): el Planisferio por dimensiones autónomas** (diseño decidido por el autor; matiza el §0 quater: el mapa sigue siendo el protagonista, pero de cada dimensión, no de la entrada). **`planisferio.html` abre con las diez dimensiones cerradas** (tarjetas con su trazo y su línea: **una dimensión nueva necesita su renglón en `DIM_TRAZO` y `DIM_CORTA` de `planisferio.py`**, o la generación se detiene) y **ninguna se abre a la fuerza**: tocar una despliega el panel único (`#plTablero`, el mismo mapa SVG, sus lentes, su ficha y su orden), y tocarla otra vez o «Cerrar dimensión» lo repliega (`abre()` y `cierra()` de `planisferio.js`). **Una dirección con `?d=` (o `?dim=`), `?l=` o `?e=` abre su vista, como siempre.** Arriba va **la barra de ubicación** (`#plUbica`): entidad y, si se quiere, municipio (el padrón se carga al elegir la entidad, siempre «Municipio, Entidad · clave»), directo al portal; con municipio, `planisferio-<clave>.html?mun=<clave municipal>#mapa-municipios` lo abre ya elegido. **Lo de cada dimensión vive al pie de su panel** (`.pl-mas`, bloques `.pl-solo-dim`): la tarjeta del dinero en la financiera y **«Todo lo de esta dimensión»**, que `apartados.generar()` llena con `planisferio.todo_dim()` desde `traslado.paginas_dim()` (los grupos de páginas con su cuenta; **sin cifras, y una marca sin llenar detiene la generación**). Ya no hay tarjeta del dinero suelta, tres pasos ni sección «Todo lo de cada dimensión»; `planisferio-dinero.html` y las `planisferio-dim-<id>.html` siguen vivas. **La página va sin emojis dentro de `<main>`** (`planisferio.limpia()`; lo que arma el motor lo pinta `iconos.js` en trazo). En celular, las lentes y los temas son una tira que se desliza. Nada de esto agrega ni mueve cifras.

**Ronda 32 (27-11-2026): la respuesta en cuatro tiempos** (criterio del autor, con su párrafo modelo de los contratos: decir qué no se encontró y dónde se buscó, qué no quiere decir eso, y «lo que no está integrado, no lo afirmamos ni lo negamos»). **Una respuesta de los servicios va en cuatro tiempos: el veredicto, lo que revisamos (con su corte), lo que la base no cubre (y dónde está) y qué sigue.** Entrega A, la ficha por RFC que comparten Diligencia, Contrapartes y Seguimiento (`html()` de `padron.js`, bloques `.pd-tiempo`): **una lista nueva del padrón sale sola en «Lo que revisamos»; lo que una fuente nueva deje de cubrir se anota en «Lo que la base no cubre»**, y el corte largo (varios RFC) sigue cortando en el párrafo «⚖️». **Una pregunta se contesta, no se describe su página**: «¿cuánto tiempo guardo…?» dice el plazo con su ley, su artículo y su cita (`plazoHtml()` de `asistente.js` con `insp_conservacion.chat()`: **una regla nueva de `REGLAS` necesita su renglón en `PAL`**, o la generación se detiene), y «¿la deuda subió o bajó?» da su veredicto con lo aprobado contra lo propuesto (`deudaTendencia()` de `asistente-charla.js`, con los renglones del Paquete: ninguna cifra escrita, la diferencia es derivada, y dice que el saldo observado no está integrado). El panel de Servicios no repite abajo lo que la versión corta ya enseñó (`sinCorto()`). Nada de esto agrega cifras. **Entrega B (Radiografía y Entrega): la respuesta de un estado o de un municipio** (`edoTiempos()` y `munTiempos()` de `asistente-charla.js`): «Lo que revisamos» sale de las fuentes de la propia respuesta (`revDe()`), nunca de una lista escrita aparte; el municipio sin métrica dice además lo que egresó y lo que debe (`sdaMunTxt()`, la misma frase de su respuesta de deuda); **una fuente nueva por estado o por municipio que cubra un renglón de «Lo que la base no cubre» obliga a quitarlo de ahí**. La versión corta del panel no toma un bloque `.pd-tiempo`. **Entrega C (Revisión, Temporada y Expediente)**: `charla.tiempos()` y `charla.preg()` se comparten con `asistente.js`. Una megaobra (`respObra()`) dice lo que revisó con las fuentes de su ficha (`moFuentes()`), que sus contratos uno por uno no están todos, y, si su MIA sigue pendiente, lleva a su ficha del Registro; **sus tiempos van fuera de la ficha, así que no entran a la huella**. La verificación de cifras (`verifica0()`) dice que solo coteja cifras, que una cifra sin documento no cuenta como falsa y lleva a la memoria de promesas. El expediente de la Biblioteca (`expInvResp()`) y el caso de la ASF (ficha `expediente` de `deFicha()`) dicen hasta dónde llegan: **un monto por aclarar no es un daño probado y «abierto» nunca es una acusación**. **Una respuesta nueva de un servicio lleva sus tiempos con `tiempos(fu, no, sig)`**, no con una lista escrita aparte. Con esto los cuatro tiempos cubren los servicios previstos.

**Ronda 33 (27-11-2026): la portada del Noticiero como diario de gran formato** (encargo del autor; matiza la Ronda 21 y el §5 bis). **`noticias-relevantes.html` va sobre papel del cabezal al colofón** (`body_clase: 'nt-papel'`; todo su estilo vive bajo `body.nt-papel` en `noticias.css`, con sus colores en variables `--ntp-*` y **un solo modo, el papel claro, también con el tema oscuro** (decisión del autor): **las otras páginas del Noticiero no se tocan desde ahí**). El cabezal (`nt.cabezal()`, por `cab_bloque`) trae la línea de edición con la fecha viva y la barra de secciones de `CABEZAL_NAV`; las tarjetas del tablero son **«Secciones y archivo del diario» en cuatro columnas** (`nt.secciones_diario()`, por `en_pagina`, con los mismos `id="pestana-ir-…"` y ligas de `tablero()`: **un grupo nuevo del tablero necesita su columna en `COLUMNAS`**, o la generación se detiene), y el cierre es el colofón (`puente(..., colofon=True)`). **La página va sin emojis dentro de `<main>`** (`SIN_EMOJI`): las flechas son `→` puestas por el estilo. Filetes en vez de cajas, esquinas rectas. Ninguna cifra, liga ni auditoría cambió.

**Ronda 34 (27-11-2026): el Auditor en celular, con la billetera a la vista** (encargo del autor; matiza las Rondas 24, 26B y 27A; **el escritorio, desde 981 px, no cambia**). **El menú del celular baja en lista**: un destino por renglón, de 44 px. **En el Auditor, la franja bajo la cabecera (`.avb-barra`) enseña en celular la billetera** (`#avbBarraTk`: el saldo que pinta `pinta()` de `tokens.js` y «Canjear / Solicitar código»; a la administración, `cuenta()` de `acceso.js` le pone «Administración ∞» y su panel), y por eso `#avbAcceso` se oculta ahí en su menú; **en las demás páginas la billetera sigue dentro del menú**. La insignia y «Mostrar mesa derecha» viven en celular al final del menú (`.avb-lado-movil` de `auditor_bento.lado()`, solo en el Auditor): el botón cierra el menú y abre la Mesa, y el punto dorado del hallazgo se repite en él y en «Menú» (`avisa()` de `auditor-bento.js`). **Un dato nuevo de la cuenta que deba verse en celular se pinta en los dos sitios**, o no se ve en el Auditor.

**Ronda 35 (27-11-2026): la base de datos, en números, vive en la Biblioteca** (encargo del autor; matiza la Ronda 26D). `diccionario.html` trae, entre las colecciones y los términos, la sección `#base` (`bib_base()` de `apartados.py`): una tarjeta por cada conteo de `monetizacion.contadores()` (los del bloque «La base, contada» que tuvo Servicios), con su cifra, su etiqueta, su operación y su fuente, y la liga a donde se revisa. **Ninguna cifra se escribe ahí: un conteo nuevo entra en `contadores()` y sale solo**; la nota dice que son conteos (auditada) salvo el ISSSTE (oficial) y lleva a `base-al-dia.html`. **La llamada de cada tarjeta es «Abrir» dentro de `<b>`**, para que la liga que pasa por el chat lleve el título de la página y no una cifra como pregunta. Una sección puede decir su nombre corto para «En esta página» con `salto`.

**Ronda 36 (27-11-2026): cada solicitud de código avisa por correo** (encargo del autor). La función `codigo`, tras guardar una solicitud (`accion: "solicitar"`), manda un aviso a la administración con Resend (`avisaSolicitud()`), con `reply_to` al solicitante. **Sus tres secretos viven solo en Supabase** (`RESEND_API_KEY`, `ADMIN_NOTIFY_EMAIL` y el opcional `RESEND_FROM`): ninguna llave ni correo se escribe en el código. **El aviso nunca detiene, retrasa ni cambia la respuesta de la solicitud**: sin secretos se omite; si Resend falla o pasa de 4 segundos, solo queda un `console.warn` sin la llave ni el correo. El aviso de privacidad dice que esos tres datos pasan por Resend: **un dato más en ese correo cambia antes el aviso**.

**Ronda 37 (27-11-2026): el pie del Auditor, plegado en celular** (encargo del autor; matiza las Rondas 23 y 34; **el escritorio, desde 981 px, no cambia**). El pie de `herramienta-inspector-pregunta.html` (`pie()` de `auditor_bento.py`) va dentro de `<details id="avbPieDet">`: hasta 980 px abre cerrado, como una barra de un renglón («Información de la base y avisos»), y al tocarla enseña los cinco conteos, La base al día, el índice, el aviso de privacidad, la réplica y la versión; `auditor-bento.js` lo abre o lo cierra al cruzar los 981 px. **Sin JavaScript queda abierto, y una liga nueva del pie entra dentro de `.avb-pie-cuerpo`**, o se queda fuera del desplegable.

**Ronda 38 (28-11-2026): la base fiscal 2026-2027, Ola 1** (encargo del autor; solo datos y validador, sin páginas nuevas). Vive en `docs/fiscal-2027/`: `tarifas-y-topes.json`, `reforma-2027.json`, `fiscalizacion-y-plazos.json` y `calendario-y-pendientes-2027.json`, con sus fuentes en `fuentes.json`. **Cada dato lleva su `cita` textual y `herramientas/fiscal_2027.py --prueba` (corre en `revision.py`) la busca palabra por palabra en el archivo de su fuente**, guardado con su huella (las notas del DOF en `investigaciones/fiscal-2027/`, las leyes en `investigaciones/leyes/`), revisa que cada valor esté dentro de su cita (o su cantidad con letra, `en_letra`) y rehace los cuadres. **Un dato nuevo entra con su cita o como `pendiente` con motivo, quién y liga oficial; ninguna cifra se toma de una guía comercial ni de memoria.** Lo de la reforma (LIF 2027 y Decreto de la LISR, DOF 13-11-2026) lleva `vigencia_desde: 2027-01-01` y **no mueve las cifras de 2026**. Donde la ley dice «salario mínimo» y se lee en UMA, el dato es `auditada` y cita la desindexación. El calendario se calcula con el art. 12 del CFF (`siguiente_habil()`), nunca a mano. Si una huella cambia, sus citas se vuelven a cotejar. Las Olas 2 y 3 (Auditor, Noticiero, Biblioteca, Planisferio y simulador) leen estos JSON: **no escriben cifras propias**.

**Ronda 39 (28-11-2026): la base fiscal en las cuatro partes, Ola 2** (encargo del autor). Todo sale de `herramientas/fiscal_temas.py`, que lee `docs/fiscal-2027/`: los temas del chat (`D.fis`, `fisResp()` de `asistente-charla.js`, que `respuesta0()` prueba antes que la columna o la aplicación del mismo tema), la página `fiscal-reforma-2027.html` (Planisferio › Financiera, con su regla en `traslado.py` y en `volver-auditor.js`), cuatro verificaciones de la sección «Verificado» (`--columnas` las escribe en `columnas.js`), ocho términos del glosario (`integrar_glosario_fiscal.py`), el bloque «Reforma 2027» del Marco legal y la ficha de cada pendiente en el Registro (`fiscal-<id>`). **Ninguna cifra, tasa, fecha ni artículo se escribe en ese módulo: se piden con `P()`, `T()`, `N()`, `F()` y `A()`**, y `fiscal_temas.py --prueba` (corre en `revision.py`) detiene la revisión si un número de lo publicado no salió de la base, o si `columnas.js` o el glosario ya no dicen lo que dice la base. **Un tema nuevo del chat entra en `temas()` y en `ORDEN`, con su expresión (sin lookbehind) y su pregunta de prueba; una frase explicativa que no esté en la cita del dato no se escribe: primero entra el dato a la base, con su cita.** Lo de 2027 lleva siempre el aviso «rige desde el 1 de enero de 2027» junto a las cifras de 2026; lo pendiente se enseña como pendiente, con quién lo debe. El predial y los cobros municipales no pasan por estos temas (`no` de `chat()`). Las verificaciones fiscales cotejan un mito frecuente, no una publicación: lo dicen en `circula`. Cuando la base cambie (RMF, UMA y salario mínimo de 2027), se corren `fiscal_temas.py --columnas` e `integrar_glosario_fiscal.py` y se regenera.

**Ronda 40 (28-11-2026): el Simulador y Blindaje Fiscal 2027 · Cero CIEC, Ola 3** (encargo del autor). `fiscal-simulador-2027.html` (Planisferio › Financiera; `herramientas/fiscal_simulador.py` y `assets/auditor/js/fiscal-simulador.js`) hace cuatro cuentas en el navegador: el decisor del RESICO, la declaración anual de quien tiene sueldo, el comparador de regímenes y la lista de blindaje con el calendario. **Ninguna cifra fiscal se escribe en el módulo ni en el JavaScript**: `datos()` arma desde `docs/fiscal-2027/` lo único que el navegador recibe (`#fsDatos`), y `fiscal_simulador.py --prueba` (corre en `revision.py`) detiene la revisión si aparece un número escrito a mano (solo se admite aritmética: 0, 1, 2, 12 y 100), si un número de la página no salió de la base o si Python y el navegador no dan lo mismo. **Las fórmulas son gemelas: una regla nueva se escribe en los dos y lleva su caso en la prueba; un dato que le falte al simulador entra primero a la base, con su cita.** Lo que el lector escribe (ingresos, gastos, montos) **nunca se envía ni se guarda**; solo la lista de blindaje vive en el navegador (`av-fiscal-blindaje`, en `_AV_NAVEGADOR`), sin montos. Las tasas y los topes son `oficial`; cada resultado es `auditada`, y se dice que no es la declaración ni una asesoría. Lo de 2027 lleva «rige desde el 1 de enero de 2027» junto a lo de 2026; lo que depende de la RMF 2027 y el RESICO en plataformas se enseñan como pendientes. La página va sin emojis (`SIN_EMOJI`), con trazos de `auditor_bento`. El chat lleva a cada módulo con los temas `sim_*` de `fiscal_temas.py` (`sim=` de `_tema`), que van primero en `ORDEN`.

**Ronda 41 (28-11-2026): el Auditor calcula al vuelo y el buzón de aprendizaje, Ola 4 · entrega A** (encargo del autor). **El chat hace la cuenta cuando la pregunta trae montos** (ISR del RESICO, IVA de 7 o 16 %, la anual, qué régimen conviene): `assets/auditor/js/fiscal-calculo.js` (`FiscalCalc`) lee los montos y su papel, y calcula con `FiscalSim` de `fiscal-simulador.js`; **no repite ninguna fórmula ni escribe una cifra fiscal**: los datos, el fundamento y las fuentes de cada cuenta llegan en `D.fis.calc`, que arma `herramientas/fiscal_calculo.py` desde `docs/fiscal-2027/`. Su prueba (`--prueba`, en `revision.py`) lee los números escritos en el JavaScript y compara cada cuenta con la de Python: **una cuenta nueva del chat lleva su caso en `CASOS`, y una pregunta que no debe calcularse (el sueldo es de la Calculadora Cívica; el predial, de su simulador), en `NULOS`**. **Los montos de la pregunta no salen del navegador**: la respuesta calculada va con `calc`, sin ficha y sin dictamen (su enlace llevaría la pregunta en la dirección), y el dictamen no carga el calculador; si esa pregunta se anota en «Lo que aún no sé», sale anonimizada. Si falta un dato indispensable, el chat dice cuál y contesta la regla. El resultado es `auditada`; las tasas, `oficial`; lo de 2027 lleva su aviso de vigencia. **El buzón de aprendizaje es voluntario y anónimo**: el botón «¿No resolvió tu duda? Envíala para investigar» enseña primero lo único que saldría, ya sin RFC, CURP, correos, teléfonos ni montos (`FiscalCalc.anonimiza`), y solo con «Enviar al buzón» llega a la función `aprendizaje`, que vuelve a anonimizar (`_comun/anonimo.ts`), limita por conexión y guarda en `preguntas_aprendizaje` (migración `20261128000001`), cuya restricción rechaza lo que traiga un correo o un monto: **tres candados, y un patrón nuevo de dato personal se escribe en los tres, con su caso en `ANONIMOS`**. No se guarda nombre, correo ni la huella junto a la pregunta. **El anonimizador no reconoce nombres de personas**: por eso el lector ve el texto antes de enviarlo, y el aviso de privacidad lo dice (`#buzon`). La administración lo lee en la hoja «Aprendizaje» del panel (`aprendizaje_lista` y `aprendizaje_marca`, con `es_admin()`; los estados viven en `ESTADOS_AP` de `acceso.py` y cada cambio queda en la Bitácora). **Una duda del buzón nunca entra sola a la base**: es una pista de qué falta, y el dato entra por su módulo, con su cita. El «Agente lector» (la IA que redacta con las fichas) es la entrega B y no está en esta ronda.

**Ronda 42 (28-11-2026): el agente lector de `auditor-ia`, Ola 4 · entrega B** (encargo del autor; sigue con Anthropic, sin proveedor nuevo). **Solo entra a pedido**: lo que el buscador o `FiscalCalc` ya contestan sigue saliendo en el navegador, sin IA; el botón **«Buscar y redactar con el Auditor IA»** (`iaHtml()` y `pideIa()` de `asistente.js`) sale cuando no hubo respuesta o tras «No era lo que buscaba», y llama a la función con `modo: "agente"`. Ahí el modelo busca él mismo con **tres herramientas de solo lectura** (`supabase/functions/_comun/agente.ts`): `buscar_fichas` (las fichas de `asistente-base.js`), `consultar_dato_fiscal` (los datos de `docs/fiscal-2027/` con su cita textual) y `consultar_pendientes` (lo que esa base debe, con quién lo debe y nunca un valor). **El candado de cifras no cambia**: la evidencia es lo que devolvieron las herramientas (más las fichas que la página adelanta, leídas en la función de lo publicado) y `sinDocumento()` tira la respuesta si trae una cifra que no esté ahí; **una herramienta nunca repite en su resultado lo que el modelo le escribió, y lo que el modelo escribe nunca entra a la evidencia**: una herramienta nueva cumple las dos, con su caso en `supabase/pruebas/agente_casos.ts`. **Tope: tres rondas de herramientas y tres llamadas por ronda**; a la cuarta vuelta se le quitan (`tool_choice: none`), y tiene su propio límite por conexión además del de la IA. **Cero CIEC**: de la pregunta salen en el navegador el RFC, la CURP, el correo y el teléfono (`FiscalCalc.identidad`), y los montos si pedía una cuenta; la función lo repite (`sinIdentidad()`) y en `consultas_ia` guarda la pregunta además sin montos, con `agente`, `herramientas` (solo sus nombres), `datos` y `rondas` (migración `20261128000002`). **Un dato más que viaje a Anthropic o se guarde cambia antes el aviso de privacidad (`#ia`).** El modo de siempre (la página manda `fichas` sin `modo`) sigue igual. Si la IA tampoco contesta, queda el buzón de aprendizaje. Las pruebas corren sin red con Node (`herramientas/prueba_agente.py`, en `revision.py`, que por eso pide Node 22.18 o posterior) y con Deno (`deno test --allow-read supabase/pruebas/`): **un archivo nuevo de `docs/fiscal-2027/` entra en `ARCHIVOS_FISCALES` y en `ARCHIVOS` de la prueba**, que exige que el agente vea los mismos datos que cuenta Python.

**Ronda 43 (28-11-2026): pulido editorial y recorte de texto** (encargo del autor; no cambia cifras, precios, tokens, ligas ni avisos). **El valor de un dato fiscal con varias claves se dice en español, no como diccionario**: `_valor_txt()` de `fiscal_temas.py` lo arma con `FORMA` («5 UMA anuales ($213,973.20) o 15 % de los ingresos»): **una clave nueva en un valor de `docs/fiscal-2027/` necesita ahí su renglón**, o la generación se detiene; `FORMA` solo ordena y rotula lo que ya está en la base. Con sujeto en plural va `RIGEN` («rigen desde el 1 de enero de 2027»), y las veces de la UMA se dicen con `veces()` («1 vez»). **En el simulador, lo que no es la cuenta va plegado**: cada módulo cierra con un solo desplegable, «Reglas, tablas y fundamento legal» (`reglas()` de `fiscal_simulador.py`), y **la leyenda de oficial y auditada va una sola vez, al pie de la página** (`oficial_auditada()` en `pie_extra`), con el aviso de que no es asesoría. **Las páginas `planisferio-dim-<id>.html` van sin emoji y sin jerga interna** (nada de «Ronda N» de cara al lector), y la línea de cada tarjeta se corta en frontera de palabra (`_corta()` de `traslado.py`). **Las tarjetas del mostrador de Servicios llevan su línea corta en `CORTA` de `servicios_planes.py`** (un servicio nuevo sin ella detiene la generación); la descripción completa sigue en su ficha. La cabecera de plantilla de `servicios.html` ya no repite el lema ni la entrada del encabezado: su descripción para buscadores va en `descripcion`. **El botón flotante «Volver al Auditor» (`.av-volver`) solo se ve desde 981 px** (matiza la Ronda 26C): hasta 980 px lo oculta `civico.css`, y las ligas `.apartado-auditor` de cada página siguen igual.

**Ronda 44 (28-11-2026): pulido móvil del Auditor, el menú y la Mesa** (encargo del autor; matiza las Rondas 24, 26B y 34; **el escritorio, desde 981 px, no cambia**). Hasta 980 px: **la portada del Auditor lleva un solo logo, el de la barra de arriba** (`.avb-cab-tit img` se oculta en `auditor-bento.css`); **el menú abierto cubre el resto de la pantalla** (`#avbLadoCuerpo` fijo bajo la barra, con el fondo marino sólido de la carcasa; `volver-auditor.js` mide dónde acaba la barra, `--avb-lado-top`, y pone `avb-sin-scroll` en `<html>` para que la página de atrás no se desplace) y se cierra con «Cerrar», con Escape y al tocar un destino o un botón; **la Mesa de Trabajo es un panel propio a pantalla completa** (`#avbMesa`, con su barra fija y el botón «Cerrar» con texto; sin velo), que al cerrar deja al lector donde estaba, con su plática. **Un bloqueo nuevo del desplazamiento usa `avb-sin-scroll`, que solo vale hasta 980 px**, y un panel nuevo a pantalla completa va por debajo del recorrido (`z-index` menor a 60). De 981 a 1099 px la Mesa sigue siendo el cajón de 360 px con su velo.

**Ronda 45 (28-11-2026): la portada del Auditor en celular, limpia** (encargo del autor; matiza las Rondas 28B y 44; **el escritorio, desde 981 px, no cambia**). Hasta 980 px: **«¿Quiénes somos?» ya no va en la portada** (`#avbQuienes` se oculta): lo abre el logo de la barra, y `abrirPresentacion()` de `apartados.js` suma a su presentación el mismo texto, leído de la página (sigue siendo `acceso.QUIENES_ENTRADA`: **se cambia allá**); **la caja abre plegada** (`#avbForm` con `avb-plegada`: solo su título y la flecha, `#avbCajaBtn` con `aria-expanded`) y se despliega al tocarlos, con una pregunta (sugerida, por la dirección o de la plática guardada), con un archivo y con el recorrido (`pliega()` de `auditor-bento.js`); con una plática va siempre abierta. **Lo que la caja lleva dentro va en `.avb-box-cuerpo`** (un control nuevo fuera de ahí se queda a la vista con la caja plegada), **y lo que deba usar la caja llama antes a `pliega(false)`**. Sin JavaScript la caja queda abierta.

**Ronda 46 (28-11-2026): `servicios.html` en cuatro pestañas autónomas** (encargo del autor; matiza la Ronda 30: ya no hay encabezado grande, regla del cobro en tarjetas ni «Cuatro revisiones para empezar»). Bajo un encabezado de dos renglones (`sp.cabeza()`) van **Planes (abierta al entrar), Servicios, Lo que arriesgas y Preguntas** (`PESTANAS` de `servicios_planes.py`): se ve un panel a la vez (`sv-pestanas.js`; el guion del `<head>`, `sp.temprano()`, deja elegida la pestaña en `<html data-svp>` antes de pintar) y sin JavaScript se ven los cuatro. **El id de cada panel es su ancla de siempre** (`#precio-fundador`, `#necesitas`, `#arriesgas`, `#preguntas-f`): una liga con ancla abre su pestaña, y **un ancla nueva que viva dentro de un panel se abre sola; una que ya no exista va en `ANCLAS`**. Planes trae las tarjetas con viñetas cortas (`ABREVIA` solo recorta el texto de `PRECIO_FUNDADOR`: **nunca quita «(próximamente)» ni cambia una cantidad**), **la tabla comparativa** (`sp.comparativa()`: ninguna cantidad escrita; los dictámenes «hasta» son tokens ÷ lo que gasta un dictamen, derivado y dicho; lo de Gobierno / Corporativo que su plan no enumera va «A medida»; **si lo que incluye un plan cambia en la tabla del Precio Fundador y la comparativa ya no coincide, la generación se detiene**), el aviso del piloto con «Canjear mi código» (`#codigo-promocional`) y la tabla de consumo, plegada. El filtro «Busco» y la etiqueta de cada tarjeta usan `LINEAS_CORTO` (**una familia nueva de `LINEAS` necesita ahí su nombre corto**). La regla del cobro queda en una línea, al pie del mostrador, con lo que diga `SERVICIOS_OPERAN`; los conteos de la base (`sp.tira()`), al pie de Servicios. Ningún precio, token ni liga cambió.

**Ronda 47 (28-11-2026): los contratos de 2018 a 2026, por año y por nivel de gobierno** (encargo del autor; matiza el §5 ter: el catálogo ya no es solo ComprasMX 2025-2026). `herramientas/actualizar_comprasmx.py` lee los dos formatos de los Datos Abiertos y los reconoce por su encabezado: «pic» (73 columnas, la Plataforma Integral: CompraNet 2020-2024 y ComprasMX) y «cnet5» (45 columnas, la carpeta «Contratos de Compranet 5», 2018 a 2023); **un archivo de otro formato detiene el programa: no se adivina una columna**, y el que no dice su año en el nombre se pasa como `AAAA=ruta`. Su prueba (`--prueba`, en `revision.py`) arma un archivo sintético de cada formato con los RFC genéricos del SAT. **El nivel de gobierno es el que rotula el archivo**: APF (federal), GE (estatal) y GM (municipal); lo demás (EPP, CI, GF) va como OT, sin interpretarlo. **De un estado o un municipio solo está lo que reportó en CompraNet o ComprasMX; sus compras con recursos propios son `pendiente` (`cmx-recursos-propios`) y toda respuesta de un gobierno local lo dice**: pocos contratos ahí nunca se leen como «compra poco». **Un renglón sin RFC (CompraNet 5 trae muchos) no se publica ni entra a la ficha de un proveedor: solo cuenta en los totales de su institución (`sr`), y un nombre nunca se usa para adivinar un RFC**; por eso la ficha de una empresa puede quedarse corta en esos años, y se dice. La institución de un renglón «cnet5» es la de los seis primeros caracteres de su unidad compradora (lectura nuestra, dicha en `meta.nota_inst`). Cada ficha trae su desglose por año (`a`, `ma`) y por nivel (`g`; **`o` sigue siendo «otras monedas» en el proveedor y el nivel en la institución**); la liga de un contrato sale de su identificador (`liga()` en Python, `ligaK()` y `cmxLiga()` en el navegador: el que empieza con `h` va al histórico de CompraNet). **El índice de nombres va partido por la inicial de cada palabra** (`i-X.js`; `indice.js` solo trae la ficha técnica): `palabras_indice()` y sus gemelas `nombres()` de `contratos.js` y `cmxNombres()` de `asistente.js` deben repartir igual, con las palabras comunes de `meta.idx`; **un lector nuevo del índice usa esas funciones, nunca `indice.js`** (en Python, los `i-*.js`, como `_idx_cmx()` de `anclar_sancionados.py`). **Ningún año, total ni rango se escribe a mano**: salen de `meta` (`anios`, `contratos`, `porAnio`, `niveles`, `sinRfc`), y así los leen la página (sección `#cubre`), el chat (`cmxRango()`), `monetizacion.contadores()` y «La base al día». `cruce69b.js` guarda todos los contratos de las empresas de la lista 69-B con su fecha de firma, y `cruce_contratos.py` lo lee: **la señal se calcula con la fecha de firma y, si el archivo no la trae, con la de publicación, marcada**; las que traen firma van primero. Al regenerar el catálogo se corre también `anclar_sancionados.py --recruza`. Los contratos de 2002 a 2017 siguen pendientes (`cnet-historico`). No se tocaron el dictamen, la entrada ni las Auditorías en imágenes: sus textos fechados sobre ComprasMX 2025-2026 siguen diciendo lo que decían el día de su corte.

**Ronda 48 (28-11-2026): las ideas para preguntar dentro de la caja, la pregunta lista para confirmar y los datos estructurados fiscales** (encargo del autor; matiza las Rondas 28B y 29 y el §5 ter). **Las «Ideas para preguntar» viven dentro de `#avbForm`, bajo el costo** (`IDEAS` y `_ideas()` de `auditor_bento.py`): doce por modo en Ciudadano, Periodista y Ambientalista, **nunca en el Inspector** (el bloque se oculta); se ven cuatro (2 × 2; una columna hasta 640 px) y «Refrescar» pasa al lote siguiente (`ideas()` de `auditor-bento.js`). Con una plática siguen ahí, compactas, como tira que se desliza; al tocar una, se pregunta directo. **Cada idea debe estar en `preguntas_auditor.json`, sin emoji, y ser doce por modo**, o la generación se detiene; las preguntas que rotan en el encabezado (`CHIPS`) no cambian. **`?q=<pregunta>&listo=1` deja la pregunta escrita y sin enviar** (como `?p=`; `asistente.js`): la caja se despliega, el aviso `#avbLista` dice «Pregunta lista: revísala y pulsa…» y **no se gasta un token hasta que el lector la confirma**. El botón «Pregúntale al Auditor · Modo X» de cada página (`modos.enlace()`) ya lleva `&listo=1`: **una liga nueva que llegue al Auditor desde una página de aterrizaje o un buscador lo lleva también; las ligas entre pestañas (`por_auditor()`, con `abre=`) siguen contestando solas**. **`fiscal-reforma-2027.html` trae «Preguntas frecuentes» y su `FAQPage`** (`FAQ`, `faq()` y `jsonld()` de `fiscal_temas.py`): cada pregunta es del banco del Auditor y su respuesta es el tema del chat que la contesta, tal cual; **lo que va en los datos estructurados es lo mismo que se ve en la página**, y `--prueba` lo compara y revisa que ningún número salga de fuera de la base. **Una pregunta frecuente nueva es un renglón de `FAQ` con su tema; nunca se escribe ahí su respuesta.** `fiscal-simulador-2027.html` lleva su `SoftwareApplication` (`jsonld()` de `fiscal_simulador.py`), armado con su título, su entrada y sus módulos, sin cifras fiscales.

**Ronda 48B (28-11-2026): la imagen del encabezado de la Biblioteca** (decisión del autor; matiza la Ronda 26D). La tarjeta del encabezado de `diccionario.html` lleva de fondo el foróptero de la auditoría (`BIB_FOTO` de `apartados.py`, con su huella: **si el archivo cambia, la generación se detiene**), bajo un velo azul marino de `biblioteca-portada.css`; lo que se lee va en blanco. **Esa imagen es solo de la Biblioteca**: el Auditor y `servicios.html` siguen sin foróptero (`IMAGENES_VIEJAS`).

**Ronda 49 (28-11-2026): la portada de la Biblioteca en cuatro tarjetas autónomas** (decisión del autor; matiza las Rondas 26D y 35). `diccionario.html` enseña cuatro tarjetas (`BIB_PARTES` de `apartados.py`) y **cada una abre su propia página**: `biblioteca-colecciones.html`, `biblioteca-base.html`, `biblioteca-terminos.html` y `biblioteca-encargo.html` (`bib_paginas()`). Cada página lleva el mismo bloque que vivía en la portada (`bib_cuerpo()`, `bib_base()`, la rejilla de `biblioteca-portada.js` y las tarjetas de `SERVICIOS`): **nada se copia ni se escribe una cifra**, y la línea de cada tarjeta cuenta lo que su página trae. Las anclas viejas (`#apartados`, `#base`, `#terminos`, `#servicios`) se mandan solas a su página. **El buscador y la barra A–Z de la portada llevan a la página de los términos** con `?q=` o `?l=` (funcionan sin JavaScript); ahí filtran en la misma página. Las cuatro van sin emojis (`SIN_EMOJI`), con el encabezado de la Biblioteca, en el modo Ciudadano (por sus migas) y con su regla en `traslado.py` y en `volver-auditor.js`. **Una sección nueva de la Biblioteca es una tarjeta de `BIB_PARTES` con su página, no un desglose en la portada.**

**Ronda 50 (28-11-2026): la Mesa de Redacción Verificada del Noticiero** (encargo del autor; matiza la Ronda 33 y el §5 bis: la Mesa de redacción de titulares «sin verificar» de `recolectar_noticias.py` sigue igual, aparte). La función `noticiero-agente` (`supabase/functions/`, con lo que no toca la red en `_comun/noticiero.ts`) arma **borradores** en la tabla `noticiero_notas`, de dos maneras: el **radar** diario (flujo «Radar del Noticiero», 13:00 UTC, y el botón del panel) y la nota que la administración pega en la hoja «Redacción» (`_redaccion()` de `acceso.py`). Tres reglas, cada una con su candado:
- **Legal: del medio solo se lee su feed RSS público** (titular, liga, fecha y un extracto de 280 caracteres como mucho). **Nunca se abre la página de la nota, nunca se copia el artículo ni se salta un muro de pago**, y la nota lleva siempre el medio y su liga. Los seis medios y sus feeds viven en `MEDIOS`: **un medio nuevo es decisión del autor y entra ahí** (y en `MEDIOS_NT` del panel: `prueba_noticiero.py` los compara); una liga que no sea https y del dominio de su medio no entra.
- **Visto bueno humano: toda nota nace `borrador` y solo `noticiero_estado()`, con `es_admin()` (dos factores), la publica.** La función nunca escribe «publicada» (la prueba lo revisa), y cada cambio de estado o edición queda en la Bitácora.
- **Cero cifras sin documento.** El borrador lo redacta el agente lector de `_comun/agente.ts` (sus mismas tres herramientas; `agente()` acepta ahora `instrucciones` y `revisa` para otro encargo). `candado()` exige que «Qué dicen los documentos» solo traiga cifras que devolvieron las herramientas (la base publicada), y los demás campos, esas o las del titular y el extracto del medio; **lo que dice el medio nunca entra a la evidencia**. Las cifras permitidas se guardan con la nota: **una edición pasa siempre por la función (modo `guardar`), que vuelve a pasar el candado**, y la tabla rechaza una nota publicada sin `cifras_ok`. Para publicar una cifra nueva, primero entra a la base por su módulo, con su documento. Lo que la base no respalda sale como «Pendiente: sin documento en la base», con lo que falta y quién lo debe.
- **Lo publicado se lee en vivo** en «Lo último, verificado» de `noticias-relevantes.html` (`noticiero-vivo.js`, sobre la lista con `data-nt-vivo`): arriba de las notas escritas en la página, que quedan de respaldo si no hay red. Cada una con la liga al medio y «Contrastar en el Auditor» (`?modo=periodista&q=…&listo=1`: no gasta un token hasta confirmar). **Todo se pinta como texto, nunca como HTML**, y el público solo puede leer las columnas de la nota publicada. Sin emojis.
- **El radar no pide un secreto nuevo**: el flujo pone en Supabase una llave al azar (`RADAR_TOKEN`) en cada corrida. Tope de costo: seis corridas y sesenta notas a mano por día. **Un tema nuevo del filtro va en `TEMAS`, en la tabla y en `TEMAS_NT`; un campo de texto nuevo de la nota, en `CAMPOS` y en la tabla** (la prueba compara los topes). El texto que se manda a Anthropic es el titular y el extracto ya públicos, o lo que pega la administración: el aviso de privacidad lo dice (`#ia`).

**Ronda 51 (28-11-2026): verificaciones con el catálogo de contratos 2018–2026 y marcado `ClaimReview`** (encargo del autor; matiza la Ronda 47 y el §5 bis). **Una nota de «Al momento» que cite contratos los lee del catálogo** (`_cmx_meta()`, `_cmx_prov()` de `integrar_al_momento.py`): ningún importe, conteo ni año se escribe en la nota, y la liga de cada contrato sale de `liga()` de `actualizar_comprasmx.py`. **Las cifras de la afirmación que se coteja (lo que circuló) van aparte, rotuladas como tales** (`CIRCULA_PUB`), nunca como dato de la plataforma. **El catálogo tiene tres límites que la nota dice siempre**: de cada proveedor solo guarda sus cinco contratos más grandes (una búsqueda por marca o por título no ve los demás), los renglones sin RFC no se publican, y el tipo de procedimiento y las instituciones de cada proveedor no vienen separados por año. Por eso el porcentaje de adjudicación directa de un periodo solo se afirma cuando todos los contratos del proveedor en el catálogo lo son (si deja de ser así, la generación se detiene), y las «principales dependencias» se dicen de todo el catálogo. **Importe contratado no es pagado**: el total ejercido de un rubro no se coteja solo con contratos y queda `pendiente`. La nota de Huawei quedó como cotejo fechado más su «Actualización» con los dos contratos del IMSS: **si el catálogo ya no da esos dos, la generación se detiene y la nota se vuelve a cotejar**. Una actualización que no corrige un error va dentro de la nota, con su fecha; la fe de erratas es solo para lo que estaba mal. **Cada `noticias-al-momento-<id>.html` lleva un `ClaimReview` por afirmación de su cotejo** (`claim_review()` de `noticias.py`): sale solo de los campos de la nota (`dice`, `res`, `explica`, `circula` o `nota`), su `url` es el ancla `#cotejo-N` de esa afirmación y **el veredicto es el rótulo que se ve en la página (`RES_TX`), sin calificación numérica**, porque «sin documento oficial» y «pendiente» no quieren decir «falso». Un resultado nuevo del cotejo entra en `RES_TX` y sale solo en el marcado. El botón al Auditor de esas páginas lleva `&listo=1`.

**Ronda 52 (28-11-2026): pulido visual del Auditor, el Planisferio y la Biblioteca** (encargo del autor; matiza las Rondas 24, 31, 26D y 48B). **La Mesa de Trabajo del Auditor abre oculta también en escritorio** (`avb-sin-mesa` viene en el HTML de `auditor_bento.py`, con `#avbMesaBtn` en `aria-expanded="false"` y «Mostrar mesa derecha»): solo aparece con su botón, y al cruzar los 1100 px vuelve a quedar oculta; **nada debe abrirla sola al cargar**. **La barra de ubicación del Planisferio (`#plUbica`) va debajo del encabezado, con margen positivo**: no se vuelve a encimar con margen negativo. **El encabezado de la Biblioteca (`bib-cab`, la portada y sus cuatro páginas) va sin la pastilla del lema** (`'lema': ''`; `pagina()` de `apartados.py` no deja la pastilla vacía de ninguna página): su nombre ya está en las migas. «Pregúntale al Auditor» va a la derecha de la fila de las migas desde 761 px y en su lugar de siempre en celular, y **el velo sobre la imagen es parejo en todo el ancho**, sin degradado; lo que se lee sigue en blanco.

**Ronda 53 (28-11-2026): todo el Noticiero en formato de periódico, el rotador de «Lo último, verificado» y la portada de la deuda** (encargo del autor; matiza las Rondas 21, 33 y 50). **Las páginas interiores del Noticiero van sobre el mismo papel y con el mismo cabezal de la portada**: `noticias-auditavision.html`, `noticias-verifica.html`, `noticias-seguimiento.html` y cada `noticias-al-momento-<id>.html` llevan `PAPEL` de `noticias.py` (`body_clase: 'nt-papel nt-papel-int'`, el encabezado `nt-portal-cab`) y `cabezal(<su página>)` por `cab_bloque`, y cierran con el colofón (`puente(..., colofon=True)`); el cabezal que vivía dentro del diario se quitó. Su estilo va bajo `body.nt-papel-int` en `noticias.css`; **lo que es solo de la portada va bajo `.nt-portal`**, para que no alcance al diario (así se arregló su portada de tres columnas). **Una página nueva del Noticiero lleva `PAPEL` y su cabezal**; en las interiores los emojis se ven como trazos (`iconos.js`) y las flechas son `→`. **El rotador** (`rotador()` de `noticias.py`, `#ntRot`): las notas «Al momento» y los cotejos de «Verificado» más nuevos (`ROTADOR`), escritos en la página con su título, su balazo cortado en palabra entera y su fecha, tal como están en `columnas.js`: **ninguna cifra se escribe ahí**. `noticiero-vivo.js` los alterna cada 7 segundos, se detiene con el cursor o el foco y con la pestaña oculta, tiene Anterior, Pausa y Siguiente (trazos SVG), **no rota solo si el lector pidió menos movimiento** y pone al frente las notas publicadas desde la mesa de redacción (`NtRot.suma()`, como texto, con liga a su lugar en la lista). Las láminas se apilan en una celda para que la lista no brinque; **la lista «Lo último, verificado» sigue completa debajo**, y sin JavaScript se lee la primera lámina y la lista. **La portada**: la imagen es la de la Auditoría en imágenes «deuda-soberana» en una copia ligera (`FOTO_PORTADA`, que revisa la huella del original: si cambia, se vuelve a sacar la copia), y el titular y la bajada (`_titular()`) leen el techo de endeudamiento y la calificación de la ficha de `DESTACADA`: **si la ficha deja de decirlos, la generación se detiene**. **El techo de 2027 no se dice «histórico»**: la propia base trae un techo mayor para 2026 (Ley de Ingresos 2026); un adjetivo así entra solo con la serie de techos cotejada. No se tocaron `auditorias.py`, las `auditoria-*.html`, el dictamen, la entrada ni `supabase/`.

**Ronda 54 (28-11-2026): la base antilavado del sector inmobiliario, cotejada contra la ley y el DOF** (encargo del autor). Vive en `docs/pld-2027/antilavado-inmobiliario.json` y la lee `herramientas/antilavado.py`: los umbrales de la LFPIORPI para quien renta, construye, desarrolla o intermedia inmuebles (art. 17, fracciones V, V Bis y XV), la acumulación de seis meses (la ley y el art. 19 de las Reglas) y el calendario del Acuerdo 115/2026 de la SHCP (DOF 07-08-2026) con las dos Resoluciones de formatos de la UIF (DOF 24-09-2026). **Cada dato lleva su cita textual, y `antilavado.py --prueba` (corre en `revision.py`) la busca palabra por palabra en el documento guardado con su huella** (`investigaciones/leyes/LFPIORPI.pdf` e `investigaciones/pld-2027/`), comprueba que el valor sea el que la cita escribe con letra (`letra()` y `fecha_letra()`) y que ningún número de la nota haya salido de fuera de la base. **Ninguna cifra, fecha ni artículo se escribe en el módulo**: se piden con `V()`, `P()`, `F()` y `A()`. **Los umbrales son veces el valor diario de la UMA; su equivalente en pesos es `derivado` (veces × la UMA de `docs/fiscal-2027/`) y cambia solo cuando entra la UMA nueva**: nunca se escribe un umbral en pesos. **La medida del arrendamiento es mensual**: una renta no se multiplica por doce, y si con una UMA nueva el ejemplo que circula dejara de quedar bajo los umbrales, la generación se detiene y la nota se vuelve a cotejar. **La acumulación se dice con las dos citas, sin interpretarla** (la ley dice «podrá ser considerada»). Lo que circuló va aparte, en `CIRCULA`, rotulado; como no hay un video único, la nota coteja las afirmaciones que más se repiten y lo dice (si el autor pasa la liga, entra en `nota` y `circula`). De ahí sale la nota «Al momento» `antilavado-inmobiliario-umbrales-calendario` (`nota()`, que `integrar_al_momento.py` escribe en `columnas.js`), con su `ClaimReview` por afirmación. **Cada página `noticias-al-momento-<id>.html` trae ahora «Revísalo con la plataforma»** (`_nota_html()` de `noticias.py`): las ligas internas del campo `datos` de la nota, que pasan por el Auditor cuando van a otra pestaña. **Un dato nuevo de esta base entra con su cita, o no entra; una fecha que no esté en el DOF no se publica.** No es asesoría, y la nota lo dice.

**Ronda 55 (30-11-2026): el Simulador y Proyector de Cumplimiento Antilavado · Cero CIEC** (encargo del autor: los simuladores y la ley antilavado son pilares de la plataforma; matiza la Ronda 54 y, solo para esta página, la regla de «nunca un monto de multa» de `SV_CONSECUENCIAS` y de la matriz de riesgos). `pld-simulador-antilavado.html` (Planisferio › Financiera; `herramientas/pld_simulador.py` y `assets/auditor/js/pld-simulador.js`) tiene cuatro módulos en el navegador: los umbrales (`GIROS`), el proyector del organigrama (`PERFILES` y `_bloques()`: un SVG por perfil, armado al generar, sin librerías), los escenarios (`ESCENARIOS`) y la lista de blindaje con el calendario (`av-pld-blindaje`, en `_AV_NAVEGADOR`, sin montos). **Ninguna cifra, fecha ni artículo se escribe en el módulo ni en el JavaScript**: `datos()` arma desde `docs/pld-2027/` y la UMA de `docs/fiscal-2027/` lo único que el navegador recibe (`#psDatos`), y `pld_simulador.py --prueba` (corre en `revision.py`) detiene la revisión si aparece un número escrito a mano, si un número de la página o del chat no salió de la base o si Python y el navegador no dan lo mismo. **Las fórmulas son gemelas (`umbral()` y `multa()`): una regla nueva se escribe en los dos y lleva su caso.** La base suma tres grupos: más umbrales del art. 17, `obligaciones` (arts. 18 a 23) y `sanciones` (arts. 32 y 52 a 62), cada dato con su cita, y `pendientes` (con motivo, quién y liga; van al Registro como `pld-<id>`). **Un giro nuevo entra en `GIROS` solo cuando sus umbrales ya están en la base con su cita; lo demás es `pendiente` (`otras-fracciones`).** A qué infracción del art. 53 aplica cada multa del art. 54 lo dice la cita de la multa (`fracciones_53`), y el validador lo comprueba. **Una multa se dice siempre como el rango de la ley, nunca como pronóstico** (la fija la autoridad), junto a lo que la reduce (art. 55); «la que resulte mayor» se enseña con los dos rangos; los días multa de un delito no se pasan a pesos. **El art. 53, fracción III, remite por el Aviso muy tardío a «el artículo 54, fracción II», aunque la omisión está en la fracción III: se enseñan las dos lecturas, tal como están escritas, sin elegir.** Donde la fracción no fija monto para identificar (V, V Bis, IV), se dice así: la actividad ya es Actividad Vulnerable. **Los documentos de cada bloque del organigrama salen de la ley (arts. 18 y 20) y del calendario del DOF; el detalle de las Reglas es `pendiente` (`reglas-detalle`) y no se rellena.** El perfil es una guía: persona física o moral lo decide la situación del lector. En el chat, `D.pld` (`chat()`, `pldResp()` de `asistente-charla.js`) contesta umbrales, multas, estructura y el simulador, después de los temas fiscales y antes de la columna; **la reforma y «desde qué renta aplica» siguen siendo de la nota del Noticiero** (`CHAT_CASOS` lo prueba). La página va sin emojis (`SIN_EMOJI`), con una sola leyenda al pie y las citas largas en «Reglas, tablas y fundamento legal». No es asesoría, y lo dice.

**Ronda 56 (01-12-2026): toda herramienta interactiva es un servicio del Modo Inspector, con su costo en tokens** (decisión del autor; matiza las Rondas 24, 27A, 30 y 46 y el §0 quinquies). **El mapa único vive en `PORTAL` de `servicios_planes.py`**: cada aplicación de las cuatro herramientas (`HERRAMIENTAS` de `apartados.py`), los dos simuladores (`pld-simulador-antilavado.html`, `fiscal-simulador-2027.html`) y el catálogo de contratistas (`contratos-publicos.html`) dicen ahí a qué servicio pertenecen y si son simulador (`sim`) o revisión (`rev`). **Una herramienta nueva no está terminada hasta que tiene ahí su renglón**: `revisa_portal()` detiene la generación si una aplicación queda sin servicio. **Ya ningún servicio es «Gratis»** (`ACCESO`, todos `tokens`): revisar un servicio o abrir una de sus herramientas en el Modo Inspector gasta lo de `servicio` de `PRECIO_FUNDADOR['consumo']`, y el plan Libre ya no promete gratis el RFC en la 69-B ni el predial. **Gratis queda la lectura**: el Planisferio, el Noticiero, la Biblioteca, las Auditorías en imágenes, el XML de muestra y **la página propia de cada herramienta, que sigue abierta** (decisión del autor: se cobra solo en el Inspector, no hay candado en las páginas). **Ningún número de tokens se escribe**: Python lo lee con `sp.tokens_de()` y `sp.etiqueta_de()`, y el navegador, de `AvTokens.costo('servicio')`. **El portal de una herramienta es `servicios-revisa.html?s=<servicio>&h=<página>`** (`sp.portal_liga()`): llega con la herramienta marcada y sin abrir; cada herramienta del servicio es un botón con lo que gasta (`pintaHerr()` y `abreHerr()` de `sv-mostrador.js`), y la misma no se cobra dos veces (huella `servicio|herr:página`). **Los dos pilares van al frente** (`PILARES`: Prevención Antilavado y Cumplimiento, y Simuladores Fiscales y Patrimoniales): abren el mostrador de `servicios.html` (`sp.pilares()`), su familia y su servicio van primero en el catálogo, y son los dos primeros accesos de la Mesa de Trabajo (`ACCESOS` de `auditor_bento.py`, que ya son ocho y ninguno gratis: si no abren con los pilares, la generación se detiene). Cada tarjeta del catálogo lista sus herramientas, plegadas. **Cada página de herramienta lleva su etiqueta de servicio** (`herr_servicio()` de `apartados.py`, `.apartado-servicio`): el servicio y lo que gasta, con liga al Auditor en modo Inspector y `&listo=1`. **En el chat, la respuesta que toca una herramienta o un servicio lleva la tarjeta del portal** (`portDe()` y `portalHtml()` de `asistente.js`, con `D.port` que escribe `_portal_chat()` de `asistente.py`): «Sí puedo hacer esta revisión contigo en el Modo Inspector» o «Sí: puedes simular tu caso ahora mismo», la liga directa al portal y los tokens antes de correrlo. Va arriba, bajo la respuesta, y **no entra al dictamen ni a la huella**. El banco de pruebas la revisa con el campo `portal`. **Las tres páginas nuevas son aplicaciones visibles del Modo Inspector** (en `HERRAMIENTAS`; `INSP_AJENAS` les deja su propia navegación), y «catálogo histórico de contratistas» abre la página en vez de buscarse como empresa (`catalogoApp()`). **El nombre del catálogo no lleva años escritos**: los años salen de su `meta` (Ronda 47). **Pendiente dicho al autor**: una pregunta en modo Inspector y abrir después la herramienta en el portal son dos cobros distintos.

**Ronda 57 (01-12-2026): la respuesta completa sobre el fraude, el molde «de despacho» y el Inspector sin doble cobro** (encargo del autor; matiza las Rondas 29, 32 y 56). **Una pregunta general de un tema troncal no se contesta con una ficha de un renglón.** El molde es el del fraude (`chat()` de `fraude.py`, `D.fra`, `fraResp()` de `asistente-charla.js`, antes que la columna y la ficha suelta): cuatro cifras clave (las cuatro primeras de `ci`, que son los mosaicos), las mediciones que no se mezclan (**la encuesta del INEGI y las carpetas del SESNSP: una carpeta es una investigación, no una víctima ni una condena**), los otros planos con su página, la ley, qué hacer y lo pendiente con su chip. **Ninguna cifra se escribe en `chat()`: todas salen de `cifras()`**, y `fraude.py --prueba` (corre en `revision.py`) detiene la revisión si aparece un número de fuera de la base, si la expresión de la pregunta general (`CHAT_RX`, `CHAT_NO`; sin lookbehind, y nunca con un estado o un municipio en la pregunta) atrapa una pregunta que tiene su ficha (`CHAT_NULOS`) o si la respuesta trae una viñeta vacía. La respuesta va entera, sin plegar (`entera`). **El tipo penal es el art. 386 del Código Penal Federal, solo su definición**, anclada palabra por palabra por `anclar_cpf_fraude.py` desde `investigaciones/leyes/CPF.pdf` (con su huella: si el PDF cambia, la generación se detiene); **las penas están escritas en «veces el salario» y no se pasan a pesos ni a UMA**, y se dice que cada estado tiene su código, que no está integrado. **Una ruta de denuncia entra solo con su documento oficial abierto y cotejado** (el 088, con la cita del comunicado de la Guardia Nacional; la CONDUSEF, con su página del portal del Gobierno); la que no respondió es `pendiente` con su liga (`fraude-rutas-condusef`: el SIPRES y el Portal de Fraudes), nunca una liga de memoria. No es asesoría legal, y lo dice. **«Ficha técnica de un ente» es solo de los entes** (su liga lleva `#ente=`): las fichas de un tema se rotulan «Ficha de datos» (`cabResp()`), y el banco de pruebas lo revisa en todas las preguntas, junto con las viñetas vacías (`rotulo` y `vacias` de `prueba_auditor.py`). **«En corto» no repite el primer renglón**: usa la síntesis de la respuesta (`corto`, armada con la base) o la primera cifra de la ficha con lo que mide. **El cierre del modo Ciudadano va con el tema** (`tocaHtml()`): la calculadora de impuestos solo sale en preguntas de impuestos, sueldo o dinero público; una respuesta de fraude cierra con prevención y revisión (`D.fra.toca`). **Una pregunta pagada en el Modo Inspector incluye la herramienta de su tarjeta**: `portalHtml()` la deja pagada en la billetera sin descontar saldo (`AvTokens.incluye()`, que solo guarda la huella `servicio|herr:página`) y la tarjeta y el portal dicen «Incluido en tu consulta del Modo Inspector» (`&de=inspector` solo cambia el rótulo: **lo que incluye es la huella, nunca la dirección**); desde otro modo, o entrando directo a Servicios, abrirla gasta lo de `servicio`. Lo prueba `prueba_tokens.py` (en `revision.py`), sin números escritos. **Los textos de los servicios ya no dicen «gratis, en tu navegador»**: dicen que la herramienta corre en tu navegador, que leer su página es gratis y que el Modo Inspector dice lo que gasta antes de empezar; las etiquetas «Gratis» de las tarjetas que llevan a la página propia de una herramienta se quedan, porque esa página sigue abierta. No se tocó `supabase/`.

**Ronda 58 (02-12-2026): el agente lector lee la base antilavado, contesta con forma ejecutiva y según el modo, y el chat cubre las dudas de contadores e inmobiliarias** (encargo del autor; matiza las Rondas 42, 55 y 57). **El agente de `auditor-ia` tiene una cuarta herramienta de solo lectura, `consultar_dato_antilavado`** (`_comun/agente.ts`): lee `docs/pld-2027/antilavado-inmobiliario.json` tal como está publicado (umbrales, reglas, calendario, obligaciones, sanciones y pendientes), cada dato con su cita textual, y `consultar_pendientes` suma los pendientes de esa base. **El id de un dato antilavado lleva el prefijo `pld-`, el mismo de su ficha del Registro.** Cumple las dos reglas de la Ronda 42 (no repite la consulta; lo que escribe el modelo nunca es evidencia), con sus casos en `agente_casos.ts`. **Los pesos de un umbral o de una multa los calcula la herramienta, nunca el modelo**: veces × la UMA diaria de la base fiscal (`pesosPld()`, con el redondeo de `r2()`), dichos como cuenta auditada que cambia con la UMA; `prueba_agente.py` exige que den lo mismo que `antilavado.py` y que usen la misma UMA (`UMA_PLD`): **cuando Python pase a la UMA nueva, se cambia ahí en el mismo commit**. Cada base se lee por su lado: si la antilavado no carga, su herramienta no se ofrece (`herramientasDe()`) y el agente sigue con lo demás; el Noticiero no la usa. **La respuesta de la IA va en cuatro bloques con rótulo** («Respuesta directa», «Cifras y fundamento», «Advertencia», «Siguiente paso»: `FORMATO`, el mismo en el modo de siempre y en el agente), con viñetas de guion y **sin listas numeradas, porque el candado lee cada número como una cifra**; la página la pinta como texto (`iaTexto()` de `asistente.js`: nunca como HTML). **La página manda el modo del chat en `modo_chat`** (`modo: "agente"` sigue siendo otra cosa): la función lo revisa contra `MODOS_CHAT` (los cuatro de `MODOS` de `asistente.py`; la prueba los compara), lo demás se ignora, y solo elige un párrafo de enfoque (`VOCES`) que va al final de las instrucciones. **El modo cambia la forma, nunca los datos ni el candado, y no se guarda en `consultas_ia`**; el aviso de privacidad (`#ia`) lo dice junto con la lectura de la base antilavado. **Un modo nuevo del chat entra en `MODOS_CHAT` y en `VOCES`; un archivo nuevo de `docs/pld-2027/` necesita su lectura en `datosAntilavado()` y en la prueba.** **En el chat, `D.pld` tiene nueve temas** (`ORDEN` de `pld_simulador.py`): se suman el Aviso fuera de tiempo (`tarde`, **con las dos lecturas del art. 53, fracción III, sin elegir**), el efectivo en inmuebles, el calendario del DOF, la acumulación de seis meses (**con «podrá ser considerada», sin interpretarla**) y las obligaciones de quien renta, vende, intermedia o desarrolla; cada uno abre con sus cifras de la base, lleva la tarjeta del portal del simulador y pasa el mismo validador (ningún número de fuera de la base; `CHAT_CASOS`). **Una duda de la ley antilavado va antes que el Semáforo Patrimonial** (`patrimonial()` cede si `pldResp()` contesta). «Desde qué renta **aplica** la ley» y la reforma siguen siendo de la nota del Noticiero; pedir el monto de **Aviso** o de la compraventa abre los umbrales. **«Empresa» es un perfil solo como palabra entera** (`PAL_PERFIL`): «actividad empresarial» es un régimen y abre el comparador del simulador fiscal. Las «Ideas para preguntar» siguen sin salir en el Inspector (Ronda 48): sus ejemplos nuevos van en `EJEMPLOS` de `asistente.py`. **Integrar esta ronda despliega `auditor-ia`** (el flujo «Sube la base de datos»); no hay migración.

**Ronda 59 (02-12-2026): el molde de despacho en los demás temas troncales, la burbuja sin recuadros repetidos, el seguimiento contextual y el banco «duelo»** (encargo del autor; matiza las Rondas 29, 56 y 57). **La pregunta amplia de la deuda, del presupuesto y el Paquete Económico, de los contratistas, de la lista 69-B, de la salud y de la educación abre con su respuesta de despacho** (`herramientas/troncales.py`, `D.tro`, `troResp()` de `asistente-charla.js`, que `respuesta0()` prueba antes que la ficha suelta, el ramo o el buscador de empresas): cuatro mosaicos de cifras clave con su chip, lo que no se mezcla, lo que la base no cubre con su pendiente del Registro, y lo que sigue. **Ninguna cifra, año ni fecha se escribe en ese módulo**: se piden por su clave a la pestaña Números (`N`), al catálogo de cifras (`K`), a los conteos de la base (`C`), a la lista 69-B (`L`) y al Registro de pendientes (`P`), y `troncales.py --prueba` (corre en `revision.py`) detiene la revisión si aparece un número de fuera, si un mosaico no trae chip, si la respuesta no enseña un pendiente o si la expresión de la pregunta amplia (`RX`, cerrada de principio a fin, sin lookbehind y nunca con un estado en la pregunta) atrapa una pregunta que tiene su ficha (`NULOS`). **«¿Cuánto se gasta en salud?» ya no se contesta con el presupuesto de una sola secretaría**: van juntos el IMSS, el ISSSTE, el IMSS-Bienestar, la Secretaría de Salud y lo que baja a los estados, **sin sumarse** (la cifra de cada instituto es todo su presupuesto). En la deuda, **el saldo, el costo de un año y lo nuevo que se autoriza pedir no se mezclan; un techo es un máximo, no lo que se pedirá, y no se dice «histórico»**. En educación, si el FONE deja de ser mayor que el presupuesto de la SEP, la generación se detiene. «¿Qué es la deuda pública?» sigue siendo del glosario y «lista negra del SAT» sigue abriendo su aplicación. **Un tema troncal nuevo entra en `RX`, `ORDEN`, `SI` y su función, con su pendiente; una cifra que le falte entra primero a su módulo.** **La tarjeta del portal y «Ya revisamos esto por ti» ya no repiten el mismo servicio** (`servicioHtml(r, q, true)` de `asistente.js`): la tarjeta lo nombra y lleva en un renglón su encargo (`.pa-portal-enc`); el recuadro solo sale si hay otros servicios. **«Sigue preguntando» se adapta al tema y al modo** (`sigueCtx()`, con `D.sig` que escribe `troncales.sigue()` desde `SIGUE`): los chips propios de la respuesta (los de una empresa, un estado o una obra) van primero y los del tema completan hasta cuatro; en una respuesta de despacho mandan los del modo. **Cada chip de `SIGUE` debe estar en el banco del Auditor**, o la prueba se detiene: así ningún chip lleva a un «no lo sé». **El banco «duelo» es permanente** (`duelo` en `preguntas_auditor.json`: 20 preguntas de referencia contra una IA genérica, cinco por perfil, `DUELO` de `prueba_auditor.py`): ninguna puede ser de un renglón, todas traen cifras clave con chip o un pendiente explícito y chips de seguimiento; `mosaicos` y `sigue` son campos nuevos del banco. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 60 (03-12-2026): El Ágora con identidad propia de red social cívica** (encargo del autor; matiza la Ronda 26D). **`participa.html` y `agora.html` van sobre mármol cálido** (`AGORA_CAB` de `apartados.py`: `body_clase: 'ag-marmol'` y `cab_extra: 'ag-cab'`; todo su estilo vive bajo `body.ag-marmol` en `agora.css`, con sus colores en variables `--ag-*` y **un solo modo, el claro, también con el tema oscuro**: nada de ahí alcanza a otra página). **El encabezado es el banner editorial** (`agora_banner()`, por `cab_bloque`): el texto en su franja, nunca encima de la ilustración, que es `AGORA_FOTO` (`assets/auditor/img/agora-portada.webp`): **si el archivo existe se pinta, y si no, queda el dibujo de trazo; para ponerla basta guardar el archivo y regenerar**. Sus dos contadores no se escriben: uno es el conteo `boveda` de `monetizacion.contadores()` y el otro lo cuenta `agora.js` en el muro del navegador. **Tres columnas desde 1280 px** (perfil con sus medallas y los accesos a Donaciones y a la Biblioteca · compositor y muro · temas en debate, acciones cívicas y reglas plegadas), dos desde 1024 px y una en celular, con el compositor y el muro primero. El muro tiene tres pestañas (Recientes, Más debatidos, Con documento; «Mis publicaciones» vive en el perfil) y **el compositor ofrece cuatro etiquetas** (`AGORA_COMPONE`: Dato con documento, Pregunta, Réplica y Alerta ciudadana); las posturas de antes siguen valiendo para los hilos ya guardados. **La etiqueta dice «Dato con documento», nunca «verificado»: el Ágora no coteja lo que publica un lector**, y una alerta ciudadana no es una denuncia (lo dice el compositor, con liga a las Garantías). **Cada publicación lleva «Verificar en el Auditor»** (su tesis con `&listo=1`: no gasta un token hasta confirmar), y «Abrir en el Auditor» lleva ahora también `&listo=1`. Las insignias son medallas en SVG (`medalla()` de `agora.js`). **Sigue sin usuarios, hilos ni tendencias de ejemplo**: los temas en debate salen solo de lo que hay en el navegador. Un tema nuevo del Ágora es un renglón de `AGORA_TEMAS` con su página. No se tocaron `comunidad.js`, el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 61 (03-12-2026): el Centro de Investigaciones Unificado** (encargo del autor; matiza el §5 ter, donde se llamaba «Expedientes de control interno», y las Rondas 26D y 26E). **El mapa único vive en `CANALES` de `auditorias.py`**: cada Auditoría en imágenes pertenece a un canal temático, y solo a uno, de seis (Megaobras y seguimiento; Seguridad, Defensa y Justicia; Ecocidios, Agua y Ambiente; Contratos, 69-B y Compras públicas; Deuda, Presupuesto y Salud; Antilavado, Fiscal y Fraude). **Una investigación nueva necesita ahí su canal**, o la generación se detiene (`_valida_canales()`); el título, la imagen y la pregunta siguen saliendo de `AUDITORIAS` y el expediente, de `expedientes_inv.py` (`vinculo()` junta los tres: **nada se repite a mano**). **En cada `auditoria-*.html` lo único que cambió es el bloque unificado** (`unido()` en el encabezado y `expediente_puerta()` al pie): la liga a su expediente, «Guardar en mi portafolio» y su canal en el Centro; **ninguna cifra, cita ni imagen de esas páginas se toca**. Cada `expediente-*.html` abre su carátula con la liga destacada a su Auditoría en imágenes (`_origen()`), su canal y su propio «Guardar» (`data-o="expediente"`). **`expedientes-investigacion.html` es el Centro** (`indice()` de `expedientes_inv.py`; en la Biblioteca se llama «Centro de Investigaciones» y la portada lo enseña en una banda, `.bib-centro`; la Biblioteca sigue al final de la barra lateral): el mando (`_mando()`, por `en_pagina`) con el buscador, los seis canales y tres pestañas, **Auditorías en imágenes** (`#auditorias`), **Expedientes abiertos** (`#expedientes`: los abiertos primero y los documentados al final, con su filtro por estado) y **Mi portafolio** (`#portafolio`); sin JavaScript las tres secciones se ven una tras otra y las pestañas son ligas. `?canal=<id>` abre el Centro ya filtrado (`centro_liga()`). **Mi portafolio lee `av-portafolio` solo en el navegador**, en tres grupos (Auditorías guardadas, expedientes guardados y revisiones del Inspector y del Auditor), cada entrada con «Quitar»; sigue sin guardar respuestas ni cifras, y el aviso de privacidad lo dice. **Las miniaturas del Centro son copias ligeras** (`herramientas/miniaturas.py` → `assets/auditor/img/mini/<id>.webp`, con la huella del original en `huellas.json`): **la ilustración original no se toca**, y si cambia o entra una investigación nueva, la generación se detiene hasta volver a correr `python3 herramientas/miniaturas.py` (a mano, con Pillow). Los conteos de las pestañas y de los canales se cuentan al generar; **ningún número se escribe**. Lo nuevo va sin emojis, con trazos de `auditor_bento`. No se tocaron el dictamen, la entrada ni `supabase/`.

**Ronda 62A (03-12-2026): la paleta «Laurel Cívico y Salvia» del Ágora** (encargo del autor; matiza la Ronda 60). Las variables `--ag-*` de `body.ag-marmol` pasan del mármol cálido y la terracota a salvia mineral, verde laurel y tinta bosque, para que Comunidad no se confunda con el papel del Noticiero; **los nombres de las variables no cambian** (`--ag-marmol`, `--ag-terra`). **Las etiquetas «Alerta ciudadana» y «Dato / aporte» conservan su color propio, escrito en su regla**, para que no se confundan con el verde del acento. En celular la ilustración del banner va en 16:9 (hasta 240 px), sin recorte fijo. La ilustración del autor (los cinco personajes en la mesa del ágora, 1600 × 900) ya está en `AGORA_FOTO`; en escritorio su caja va en 16:9 hasta 340 px, para no recortar a los personajes: **una imagen nueva conserva esa proporción**.

**Ronda 62B (03-12-2026): tres Auditorías en imágenes armadas con la base** (encargo del autor; matiza la Ronda 61 y el §5 ter). `antilavado-inmobiliario`, `fraude-mexico` y `contratos-69b` **no viven en `audit-database.js`**: `herramientas/auditorias_base.py` arma cada una, en cada generación, con `antilavado.py` y `pld_simulador.py`, `fraude.py`, y `cruce_contratos.py` con el catálogo de contratos; la página la lleva en `#auBase` y `auditoria-imagen.js` la pinta con `desdeBase()`. **Ninguna cifra, fecha ni artículo se escribe en ese módulo**: todo texto de la base pasa por `b()`, y `auditorias_base.py --prueba` (corre en `revision.py`) detiene la revisión si aparece un número de fuera. Por eso sus cifras cambian solas cuando cambia la base (la UMA nueva, otro corte del SESNSP, otro corte de la lista 69-B). **Una investigación nueva de este tipo necesita su función en `_ARMA` y su id en `IDS`**, además de lo de siempre: `AUDITORIAS`, `TEMAS`, `CANALES` y `TEMA_BOT` de `auditorias.py`, su diapositiva (`auditorias_base.py --portada`, que cuida los CRLF de `index.html`), su miniatura (`miniaturas.py`) y sus preguntas en el banco. **Las 23 investigaciones anteriores no listan al lote nuevo en su pie** (`SOLO_EN_NUEVAS` y `_se_lista()`: candado del autor, en ellas solo cambia el sello); vaciar ese conjunto las liga desde todas, y es decisión del autor. En el fraude, **la encuesta y las carpetas van siempre separadas**; en los contratos, **lo que declaró la autoridad va aparte de la señal, que es nuestra y nunca una acusación**; en antilavado, las multas van como el rango de la ley y el art. 53, fracción III, con sus dos lecturas. **En el chat, quien pide «la auditoría en imágenes de…» o escribe la pregunta de una diapositiva casi tal cual recibe esa investigación antes que la respuesta de despacho, la nota o la aplicación del mismo tema** (`invPide()` de `asistente.js`), y en «expediente de…» las palabras del propio caso no cuentan como pedir el servicio (`expInvResp()`). **Generar con `python3 herramientas/apartados.py` y con `sello.py` debe dar lo mismo**: `_resuelve()` de `traslado.py` lee los mapas del programa que está corriendo (`__main__`), no de una copia recién importada, que venía sin llenar y cambiaba una liga en 19 Auditorías.

**Ronda 63 (04-12-2026): El Ágora en vivo, con moderación previa** (encargo del autor; matiza las Rondas 26D y 60: el muro ya no vive «solo en el navegador»). **El muro de `participa.html` y `agora.html` es compartido y vive en Supabase** (migración `20261204000001`: `agora_hilos`, `agora_replicas`, `agora_apoyos` y `agora_reportes`). **Nada de un tercero aparece en público sin aprobación**: todo hilo y toda réplica nacen `pendiente`; **la función `agora` nunca escribe un estado ni toca una tabla directo** (solo llama a las funciones de la base), y solo `agora_modera()` y `agora_fija()`, con `es_admin()` (dos factores), publican, rechazan, ocultan y fijan (tres debates fijados como mucho), desde la hoja «Ágora» del panel (`_agora()` de `acceso.py`). Cada decisión queda en la Bitácora, **sin el texto de la publicación**; el texto no se edita en el panel: se aprueba o no. El público lee solo lo `publicado` (y una réplica, solo si su hilo lo está), nunca la nota de la administración, los respaldos ni los reportes. **Identidad: un seudónimo, sin cuenta**; no se guarda nombre, correo, teléfono ni la huella de la conexión junto a una publicación, y un seudónimo no se reserva ni acredita a nadie (no puede hacerse pasar por la plataforma: `RESERVADO` de `_comun/agora.ts`). **Tres candados contra datos personales, y un patrón nuevo se escribe en los tres, con su caso**: el aviso del navegador (`traeDatos()` de `agora.js`), la función (`limpia()`, que usa `sinIdentidad()` renglón por renglón y aparta las ligas https, y `traeIdentidad()`) y la tabla (`agora_sin_datos()`). **Las cifras del debate sí se guardan** (no es el buzón de aprendizaje). Los filtros no reconocen nombres ni domicilios: por eso hay una persona que revisa, y el compositor y el aviso lo dicen. **Un respaldo se cuenta una vez por huella** (un resumen de la conexión con sal y de un identificador al azar del navegador, `auditavision_agora_sesion`); **un reporte nunca oculta nada solo**, y pedir el retiro de lo propio es un reporte con el motivo `retiro`. Lo rechazado, lo oculto y los reportes atendidos se borran a los 6 meses. **Las etiquetas, los temas, los tipos de réplica, los motivos y los topes viven en cuatro sitios que deben decir lo mismo** (las tablas, `_comun/agora.ts`, `AGORA_*` de `apartados.py` y `ESTADOS_AG` y `MOTIVOS_AG` de `acceso.py`): `herramientas/prueba_agora.py` (corre en `revision.py`, con Node) los compara, corre los casos de `supabase/pruebas/agora_casos.ts` y se detiene si la función nombra un estado, si la página vuelve a decir «Versión de prueba» o si el aviso de privacidad deja de explicar qué se guarda y cómo pedir el retiro (`#agora`). **Un tema nuevo de `AGORA_TEMAS` entra también a la tabla (con su migración) y a `TEMAS`.** En el navegador: quien envía ve su publicación marcada «En revisión» (`auditavision_agora_enviados`; la base solo le dice el estado de cada id, `agora_estados()`), el mensaje es siempre «Recibido: pasa a revisión antes de publicarse en el muro», y **si la función no responde se enseña la última copia del muro guardada en ese navegador, y se dice**; los hilos de la versión de prueba quedan como «Borrador local» en «Mis publicaciones», para enviarlos a revisión o borrarlos. **Todo lo que llega de la base se pinta escapado.** Aprobar no es verificar: sigue siendo «Dato con documento», nunca «verificado». **Integrar esta ronda sube la migración y despliega `agora`** (el flujo «Sube la base de datos»); hasta entonces la página enseña el muro vacío con su aviso de conexión. No hay captcha: frenan el abuso los límites por conexión (5 hilos, 15 réplicas, 60 respaldos y 10 reportes por hora), el tope de la cola y la revisión humana.

**Ronda 64 (04-12-2026): por qué preguntarle al Auditor y no a una IA general** (encargo del autor). «¿Por qué preguntarte a ti y no a ChatGPT, Gemini, Claude o Copilot?», «¿en qué te diferencias de otras inteligencias artificiales?», «¿qué tienes de especial?» y «¿por qué usar Auditavisión si ChatGPT es gratis?» las contesta el motor del chat, sin IA, como respuesta de la plataforma (`plat`: sin ficha, sin «Ficha técnica de un ente», sin calculadora de impuestos y sin dictamen): `herramientas/diferencia.py` arma `D.dif` y `platica()` de `asistente-charla.js` la prueba antes que «¿quién eres?». **Ningún conteo se escribe ahí**: salen de `monetizacion.contadores()` (`CUENTA`), y lo que se pone de ejemplo como pendiente (la RMF y el PEF del año que viene) se lee de su módulo: cuando se publiquen, el renglón cambia solo. Cuatro diferencias (cada cifra con su documento y su estado; los archivos no salen del navegador, Cero CIEC; ficha o dictamen con folio y huella SHA-256; no se mezclan mediciones ni se convierte una señal en acusación) y **la línea de honestidad va siempre: para tareas generales, una IA general es mejor; no se habla mal de ninguna**, y se dice que la redacción con IA de la plataforma entra solo a pedido. `diferencia.py --prueba` (corre en `revision.py`) se detiene si aparece un número de fuera de la base, un emoji, una descalificación, un chip que no esté en el banco del Auditor o si la expresión (`RX`, `NO`; sin lookbehind) atrapa una pregunta que tiene su ficha (`NULOS`). **Una IA nueva que la gente nombre entra en `_IA`.** **Cuatro temas más sobre la propia plataforma** (`herramientas/identidad_auditor.py`, `D.ide`, `ideResp()` de `asistente-charla.js`; `charla.plataforma()` los prueba en `respuesta0()` antes que la aplicación del mismo tema): la privacidad y el Cero CIEC, la independencia y el alcance legal, el modelo de negocio con sus tokens y precios, y la guía de uso en cuatro pasos. **Ningún precio, token ni conteo se escribe ahí**: salen de `PRECIO_FUNDADOR` y de `contadores()`, y los montos van dentro de la marca `<!--precio-fundador-->`, también en el chat. **Lo que se dice de la independencia y de cómo se sostiene la plataforma son las frases ya publicadas** (`INDEPENDENCIA` de `apartados.py`; `SOSTEN`, `NUNCA` y `HOY` de `monetizacion.py`), leídas de ahí. **Nunca se dice «no recibimos dinero de gobiernos ni de partidos»**: la plataforma sí los atiende, con la misma regla y el mismo precio; lo que no se vende es lo que se publica. Mientras `MONETIZACION` siga apagado la respuesta dice que no hay pagos en línea (si se enciende, la generación se detiene hasta cambiarla), y la de privacidad dice también lo que sí sale del navegador y cuándo. «¿Cómo reviso mis XML?» sigue abriendo el Lector de facturas, y «¿Cómo se sostiene Auditavisión?», su página de siempre (`servicios-por-que.html#sostenemos`). Las cinco respuestas entran además como fichas a `asistente-base.js` (`fichas()`), para que el agente lector las cite sin inventar precios. `identidad_auditor.py --prueba` (corre en `revision.py`) revisa números, montos fuera de la marca, emojis, ligas, chips del banco y que cada pregunta llegue a su tema (`SI`, `NULOS`). **Un tema nuevo entra en `RX`, `ORDEN`, `TIT`, `SUG`, `ARMA`, `PAGINA` y `CLAVES`, con sus preguntas.** No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 65 (04-12-2026): las tarjetas de las dimensiones del Planisferio, solo con su nombre** (encargo del autor; matiza la Ronda 31). En `planisferio.html` cada tarjeta lleva su trazo y su nombre, nada más: la línea de `DIM_CORTA` queda como ayuda al pasar el cursor (`title`), y «Elige una dimensión» va sin subtítulo. **La descripción y el número de lentes se leen dentro, en el encabezado del panel** (`#plDimQ`, la misma descripción de `DIMENSIONES` que abre su `planisferio-dim-<id>.html`, y `#plDimLen`): **el número de lentes nunca se escribe**: lo cuentan `len_txt()` de `planisferio.py` y su gemela en `ponDim()` de `planisferio.js`, de las lentes de la dimensión. Ninguna cifra, lente ni orden cambió.

**Ronda 66 (05-12-2026): el Inspector de Servicios sin «Volver» trabado, sin restos del servicio anterior y ligado al resto de la plataforma** (encargo del autor; matiza la Ronda 8). **El marco de `servicios-revisa.html` nunca escribe en el historial del navegador**: `va()` de `sv-mostrador.js` carga el motor y cada herramienta con `location.replace()` (y, si el navegador no deja tocar el marco, lo cambia por uno nuevo); **ahí no se vuelve a asignar `marco.src` a un marco ya cargado**. Al cambiar de servicio, `limpia()` oculta el resultado y el guardado, reinicia la entidad, el municipio, el RFC y los archivos, y retira la herramienta abierta; el lugar dice que está cargando (`#svMostLugarEst`) y el mismo lugar no se revisa dos veces seguidas. **La barra «Explora este tema en la plataforma» sale de un solo mapa, `EXPLORA` de `servicios_planes.py`**: cada servicio con su dimensión del Planisferio (o el mapa entero) y su modo del Auditor; la liga al Planisferio pasa por el chat de Servicios (§0 quinquies), la del Auditor lleva el modo, el primer ejemplo de `SV_ENTRADA` y `&listo=1`, y van además la ficha del servicio y el catálogo. **Un servicio nuevo necesita su renglón en `EXPLORA`**, o la generación se detiene (`revisa_explora()`). `herramientas/prueba_mostrador.py` (corre en `revision.py`, en navegador) va de la Mesa de Trabajo al Inspector, abre herramientas, cambia de servicio y exige que el historial no crezca y que un solo «Volver» regrese al Auditor. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 67 (05-12-2026): tres Auditorías en imágenes más, armadas con la base, y el pie unificado** (encargo del autor; matiza la Ronda 62B). `reforma-fiscal-2027`, `publicidad-oficial` y `crisis-ambiental` salen de `auditorias_base.py` como el primer lote (29 investigaciones en total): la primera lee `fiscal_temas.py` y `lif27()` de `presupuesto_modulos.py` (**el Presupuesto de Egresos se dice con `pef27_estado()`: mientras no tenga decreto, sigue siendo proyecto**); la segunda, `_pub_cmx()` de `integrar_al_momento.py`, la misma cuenta de la nota «Al momento» (**las dos cifras que circularon van rotuladas como lo que circuló y como `pendiente`, nunca como dato; importe contratado no es pagado, y los tres límites del catálogo se dicen siempre**); la tercera, los temas del agua y de los incendios de `recursos_naturales.py`, las cuentas ecológicas del INEGI y el Ramo 16 de la base (**«sin disponibilidad» no se dice «sobreexplotado», la superficie afectada no es bosque perdido y el costo del daño no se resta del gasto en protección**). Ninguna cifra, año ni fecha se escribe en esas funciones; sus títulos van sin cifras. **`SOLO_EN_NUEVAS` queda vacío (aprobado por el autor): todas las Auditorías en imágenes se enlazan entre sí en su pie**; en las 23 anteriores cambió ese pie y nada de su cuerpo. Sus ilustraciones son del autor (`showcase_*.jpg`, 1600 × 900), con su miniatura y su huella. No se tocaron el dictamen, la entrada ni `supabase/`.

**Ronda 68 (05-12-2026): menos texto en la caja del Auditor y la portada de la Biblioteca sin buscador** (encargo del autor; matiza las Rondas 27A, 49 y 52). **La caja del Auditor lleva de guía solo «Escribe tu pregunta»**: los ejemplos ya rotan arriba («Pregúntale al Auditor») y abajo («Ideas para preguntar»). **Con tokens ilimitados, el renglón del costo (`#avbCosto`) se oculta**: la cuenta ya lo dice en la barra lateral; para los demás sigue diciendo lo que gasta la pregunta antes de enviarla. **El buscador y la barra A–Z son del Diccionario y viven solo en `biblioteca-terminos.html`** (`bib_buscador()`): la portada (`diccionario.html`) ya no los lleva. **Las cuatro tarjetas de la portada llevan solo su nombre y su lema; su descripción es la entrada de la página que abren** (el primer texto de cada parte en `bib_paginas()`): una tarjeta nueva escribe ahí su descripción, no en la portada. Ninguna cifra ni liga cambió.

**Ronda 69 (07-12-2026): la identidad en buscadores y redes** (encargo del autor). **Los íconos y la tarjeta al compartir salen del logo, que no se toca** (`herramientas/marca_google.py`): la moneda centrada sobre azul marino (`AZUL`), dentro del círculo inscrito porque Google recorta el favicon en círculo: `favicon.ico` en la raíz, `favicon-azul.svg`, los PNG de 48, 192 y 512 px, `apple-touch-icon.png` y la tarjeta `og-auditavision.png` (1200 × 630, **sin cifras**: el nombre y el lema). Se sacan a mano (`python3 herramientas/marca_google.py`, con Playwright y Pillow) y su huella queda en `marca-huellas.json`: **si el logo cambia o un archivo falta, la generación se detiene** (`revisa()`). **Los renglones de los íconos de toda página son `apartados.FAVICON` (`enlaces()`)**: un generador nuevo los pone con `{favicon}`, nunca escritos; `index.html` lleva su copia a mano. **La página sin imagen propia se comparte con la tarjeta de la marca** (`sociales()`); las Auditorías en imágenes y la entrada conservan la suya, y el dictamen sigue sin tarjeta (`SIN_TARJETA`). El Auditor, a donde lleva la raíz, y `index.html` llevan la verificación de Google (`VERIFICA`) y la organización con su logo (`ld()`, sin cifras). `marca_google.py --prueba` (corre en `revision.py`) revisa medidas, huellas y que ninguna página quede sin sus íconos. En el dictamen y en la entrada solo cambiaron los íconos. No se tocó `supabase/`.

**Ronda 70 (09-12-2026): filtros en el Inspector de Servicios, la Mesa de Trabajo y el catálogo de contratistas** (encargo del autor; matiza las Rondas 56 y 66). **El selector del Inspector (`#svMostSrv`) va por familia con los dos pilares al frente** (`familias()` de `servicios_planes.py`, el mismo orden del catálogo: `orden_familias()`), y arriba lleva **los filtros rápidos por perfil** (`RAPIDOS` y `rapidos()`: Todos, Inmobiliarias, Contadores, Periodistas y Ciudadanos). Los tres últimos leen sus servicios de `GRUPOS`, como el filtro «Soy» del catálogo; **«Inmobiliarias» no es un perfil de `PERFILES`: sus servicios van escritos en `RAPIDOS`, como lectura nuestra**, y un servicio que no exista detiene la generación. Elegir un perfil rehace el selector (`ponPerfil()` de `sv-mostrador.js`; **nunca con `hidden` en cada opción**, que iOS ignora), deja elegido el primero si el abierto no es suyo y limpia el resultado, el lugar y los archivos, sin tocar el historial. **Las dos vías van separadas**: «Haz una consulta» (la caja, los ejemplos y el lugar, sobre el azul) y «Abre una herramienta interactiva» (`#svMostViaH`, en tarjeta blanca: las herramientas con lo que gastan, la aplicación del servicio y la zona de archivos; la que llega por `?h=` va marcada «Elegida»): **un control nuevo del panel entra en la vía que le toca**. **Cada acceso de la Mesa dice qué abre** (`tipo()` de `auditor_bento.py`, de su destino y de `PORTAL`: nunca escrito). **`contratos-publicos.html` trae filtros rápidos** (`#cmxRapidos`, `resultados()` de `contratos.js`): el nivel de gobierno filtra las instituciones y «En la lista 69-B del SAT», las empresas, con lo que ya carga `inst.js`; sin nada escrito recorren el catálogo entero; `?niv=` y `?sat=1` los abren ya puestos. **El conteo se cuenta de las listas que se pintan, nunca se escribe**, y la advertencia va siempre: estar en una lista es una señal para revisar, nunca una acusación ni una condena. **El nivel de una empresa no se filtra desde la lista** (el índice de nombres no lo trae): se ve en su ficha. `prueba_mostrador.py` revisa los perfiles, el historial y los filtros de contratos a 1440 y 390 px.

**Ronda 71 (09-12-2026): lo que cada página pilar le dice a los buscadores** (encargo del autor; matiza las Rondas 48, 55 y 69). **El título y la descripción de las páginas pilar viven en `meta()` de `herramientas/seo.py`** (`pld-simulador-antilavado.html`, `fiscal-simulador-2027.html`, `fiscal-reforma-2027.html`, `contratos-publicos.html` y `herramienta-calculadora-predial.html`): título de hasta 65 caracteres y descripción de 135 a 160, o la generación se detiene; `pagina()` de `apartados.py` los pone también en la tarjeta social. **Ningún número se escribe ahí**: el año sale del título o del módulo de cada página, y las entidades del predial, de `MUNICIPIOS` (las que tienen más municipios cotejados, las que quepan). **Una página pilar nueva entra en `PILARES` y en `TIPOS`.** **Las preguntas frecuentes van al pie de la página (`.seo-faq`) y son las mismas de su `FAQPage`** (`bloques()`): las del simulador antilavado son del banco del Auditor y su respuesta es el tema del chat que las contesta, tal cual (`FAQ_PLD`: si una pregunta deja de llegar a su tema, la generación se detiene); las de contratos y del predial (`FAQ_CMX`, `FAQ_PRED`) se escriben sin cifras, y un número en ellas solo vale si la página ya lo dice en otro lado. Siguen las advertencias de siempre: estar en la lista 69-B es una señal para revisar, importe contratado no es pagado, y la cuenta del predial no es un recibo ni un avalúo. **Cada Auditoría en imágenes lleva su `Article` en el encabezado** (`articulo()`, puesto por `auditorias.pagina()`): título, pregunta, su propia ilustración, quién publica con el logo de 512 px y su canónica; **sin fecha (ninguna está cotejada) y sin tocar su cuerpo**. Su título de pestaña deja el rótulo «Auditoría en imágenes» cuando no cabe en 65 caracteres (`titulo_auditoria()`). `herramientas/prueba_seo.py` (corre en `revision.py`, sin navegador) revisa que todo `ld+json` del sitio sea JSON válido, las canónicas, los largos, que lo estructurado sea lo que se lee y que ningún número venga de fuera. No se tocaron el dictamen, la entrada ni `supabase/`.

**Ronda 72 (09-12-2026): alertas por correo, resumen diario de la administración y el Canal de WhatsApp** (encargo del autor; matiza las Rondas 36, 50 y 63). **La suscripción es voluntaria, con doble confirmación y baja en un clic.** El recuadro (`recuadro()` de `herramientas/alertas.py`, `assets/auditor/js/alertas.js`) vive en `noticias-relevantes.html` y al pie de `expedientes-investigacion.html`; la función `alertas` guarda en `suscriptores_alertas` (migración `20261209000001`) **solo el correo, los temas, una llave al azar, si ya confirmó y la fecha**: sin nombre, sin la huella de la conexión junto al correo y sin historial de lectura. Nace inactiva y se activa solo con la liga que llega al correo (así nadie suscribe a otra persona); lo que no se confirma en 7 días se borra, **la baja borra el renglón entero**, y si el correo de confirmación no puede salir, la suscripción no se guarda. La respuesta del alta es la misma exista o no ese correo. **Nadie lee la tabla desde la página** (sin políticas ni permisos para `anon` ni `authenticated`): la administración solo ve conteos con `alertas_conteo()` (`es_admin()`), nunca los correos. **Los temas viven en tres sitios que deben decir lo mismo** (`TEMAS` de `alertas.py`, la tabla y `_comun/alertas.ts`): un tema nuevo entra en los tres, con su migración. **`ENVIOS = False` de `alertas.py`: las alertas todavía no se envían y el recuadro y el aviso lo dicen**; se cambia a `True` solo cuando exista el envío, y **cada alerta que se mande llevará su liga de baja**. **Un dato más en esa tabla, o un uso distinto de la lista, cambia antes el aviso de privacidad (`#alertas`).** **El resumen diario**: al terminar el radar, el flujo llama a `alertas` con `accion: "resumen"` y la llave de esa corrida (`RADAR_TOKEN`: ningún secreto nuevo); `pendientes_admin()` cuenta los borradores de «Redacción» y lo pendiente de «Ágora», y sale **un solo correo al día, solo si hay algo, con los dos conteos y la liga al panel: nunca el texto de un tercero**. Usa los secretos de la Ronda 36 (`RESEND_API_KEY`, `ADMIN_NOTIFY_EMAIL`, `RESEND_FROM`); sin ellos, no sale y el flujo solo avisa. **Para escribirle a los suscriptores, `RESEND_FROM` debe ser de un dominio verificado en Resend**: el remitente de prueba solo entrega al dueño de la cuenta. **El Canal de WhatsApp es una sola constante, `CANAL_WHATSAPP` de `apartados.py`**: con una liga `https://whatsapp.com/channel/…`, `canal_whatsapp()` pinta «Seguir Canal de WhatsApp» (trazo SVG) en el encabezado del Noticiero, en el banner de Comunidad y al pie de cada Auditoría en imágenes; vacía, no se pinta nada, y cualquier otra liga detiene la generación. `herramientas/prueba_alertas.py` (corre en `revision.py`, con Node) corre los casos de `supabase/pruebas/alertas_casos.ts` y revisa la tabla, la función, las páginas, el aviso, los flujos y el botón; los permisos se prueban en `supabase/pruebas/permisos.sql`. **Integrar esta ronda sube la migración y despliega `alertas`** (el flujo «Sube la base de datos»). No se tocaron el dictamen ni la entrada.

**Ronda 73 (09-12-2026): la barra lateral compacta, la Mesa con todos los servicios y Servicios y Planes al día** (encargo del autor; matiza las Rondas 24, 26B, 26C, 46 y 56; **el celular, hasta 980 px, no cambia**). **Desde 981 px la barra lateral tiene dos estados** en toda página que la lleva: abierta (268 px) y compacta (72 px: el logo, que sigue abriendo «Quiénes somos», los seis destinos como íconos con su `title` y su `aria-label`, y al fondo el portafolio y la cuenta con el saldo que pinta `tokens.js` en `[data-av-saldo]`: **nunca un número escrito**). **La primera vez abre compacta en el Auditor y abierta en las demás páginas**; lo que el lector elige con `#avbLadoPlega` se recuerda en `av-lado-abierto` («1» o «0», en `_AV_NAVEGADOR`). **La clase `avb-lado-min` la pone `acceso.js` en `<html>` antes de pintar** (para que la página no brinque) y el botón vive en `volver-auditor.js`; todo su estilo va en `civico.css` bajo `html.avb-lado-min`, dentro de `@media (min-width: 981px)`: **un bloque nuevo de la barra dice ahí si se ve o se oculta en compacto**, y la Biblioteca sigue al final. El lienzo del Auditor llega a 1240 px. **La Mesa de Trabajo trae todos los servicios** (`_todos()` de `auditor_bento.py`: las familias de `servicios_planes.familias()`, con los pilares al frente, cada servicio con su línea de `CORTA`, su etiqueta de `etiqueta_de()` y su liga a `servicios-revisa.html?s=<id>`; el buscador filtra en el navegador y sin JavaScript se ven todos): **un servicio nuevo sale ahí solo, y si la lista no trae los mismos de `SERVICIOS` la generación se detiene**. Ya no hay «Ver los servicios» hacia `servicios.html`; el resumen de planes conserva su liga a los precios. **`servicios.html` dice lo que hoy es de lectura abierta**: la tabla comparativa suma el Centro de Investigaciones, el Ágora, las alertas por correo (con «envíos próximamente» mientras `alertas.ENVIOS` sea falso), los dos pilares por su nombre de `PILARES` y el catálogo de contratistas; la pestaña Servicios trae la franja `ABIERTO` (`sp.abierto()`: **una página o un ancla que no exista detiene la generación**; sus ligas a otra pestaña pasan por el Auditor), y Preguntas distingue **las alertas por correo (gratuitas, por tema) de los «Avisos del Vigía por correo» (por RFC, de los planes, «próximamente»)**. **La respuesta del chat se lee mejor** (`asistente.css`, solo bajo `#paHilo`: el dictamen no cambia): mosaicos con cifras tabulares, párrafos y viñetas a 72 caracteres de ancho (**nunca las tablas ni los mosaicos**) y advertencias con filete. Nada de esto agrega cifras ni entra a la huella. No se tocaron el dictamen, la entrada ni `supabase/`; en las Auditorías en imágenes solo cambió la barra lateral.

**Ronda 74 (09-12-2026): cuatro notas «Al momento» de diciembre** (encargo del autor; matiza la Ronda 51 y el §5 bis). Viven en `herramientas/notas_diciembre.py` (`NOTAS`, que `integrar_al_momento.py` suma a las suyas): **una nota nueva puede vivir en su propio módulo, pero se registra ahí**. **Un comunicado o un estudio oficial que respalde una nota se guarda como texto en `investigaciones/noticias/`, con su huella y sus citas en `_DOC`**: si el archivo cambia o una cita ya no está, la generación se detiene. **La cifra que circula se coteja primero contra quien la publicó**: el 173 % del salario mínimo y los 6.6 millones que salieron de la pobreza son de la CONASAMI, no de quien los repite, y el matiz es su periodo. **Lo que solo dicen las partes o la prensa (un expediente, un embargo, un adeudo reclamado) va `pendiente` con quién debe el documento; un monto reclamado no es un adeudo reconocido.** **Al particular demandado en un juicio no se le nombra aunque la prensa lo haga** (§2 bis): tampoco en el nombre de la página ni en `temas`, y de la hemeroteca se eligen titulares que no lo nombren. Una ley federal del trabajo se cita para trabajadores de un estado con la advertencia de que los rige su ley burocrática local. Cada nota nueva lleva su evidencia en la bóveda (`python3 herramientas/boveda.py`), o el inventario se detiene. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 75 (09-12-2026): dos Auditorías en imágenes más, armadas con la base** (encargo del autor; matiza las Rondas 62B, 67 y 74). `imss-bienestar-proveedores` y `salario-recaudacion` salen de `auditorias_base.py` como los dos lotes anteriores (31 investigaciones en total). La primera lee el presupuesto de la respuesta de salud del chat (`troncales.Base`) y la ficha del IMSS-Bienestar en el catálogo de contratos (`_cmx_inst()`, por sus siglas: si deja de haber una sola, la generación se detiene); la segunda, `lif27()`, el salario mínimo de la base fiscal y los dos documentos de la CONASAMI con sus citas (`notas_diciembre._doc()`). **Lo que circuló vive en constantes de `notas_diciembre.py` (`RECLAMO_IMSSB`, `OXFAM_CONSUMO`, `OXFAM_RICOS`) y va siempre rotulado como lo que circuló y como `pendiente`, nunca como dato**: un monto reclamado no es un adeudo reconocido, importe contratado no es pagado ni adeudado, y a las empresas que protestaron no se les nombra. **El salario mínimo del año que viene se dice «anunciado» por el boletín de la CONASAMI mientras su resolución no esté en el Diario Oficial** (`fiscal-salario-minimo-2027` sigue pendiente), y la recuperación acumulada se cita con el periodo de la CONASAMI, palabra por palabra. Los porcentajes «de cada cien pesos» son cuenta nuestra (`derivado`) sobre lo que la ley estima, no sobre lo recaudado, y **el ISR no se reparte entre sueldos y empresas**: la ley no lo separa. Una liga de una entrada al Auditor se arma con `_chat()` (lleva `&listo=1`) y su pregunta debe estar en el banco. En las 29 anteriores cambió solo el pie unificado y el sello. No se tocaron el dictamen, la entrada ni `supabase/`.

**Ronda 76 (10-12-2026): la nota «Al momento» de la ley catastral y el predial** (encargo del autor; matiza la Ronda 74). `ley_catastral_predial()` de `notas_diciembre.py` coteja lo que circula contra la Ley General para el Fortalecimiento y Armonización Catastral y Registral (DOF 23-10-2026), guardada en `investigaciones/leyes/LGFACR.pdf` y, como texto con su huella y sus citas, en `investigaciones/noticias/` (`_cat()`). **Lo que una ley no dice también se comprueba**: la nota afirma que la ley no trae tasas, tarifas, cuotas ni la palabra «valor», y `CAT_AUSENTES` detiene la generación si una reforma las mete. **«No cambia la tasa» nunca se dice como «no cambia el recibo»**: la base sale de los datos del catastro, que la ley manda poner al día; tampoco se dice que el predial subirá, ni cuánto. Los lineamientos y el calendario de la Agencia de Transformación Digital van `pendiente` como falta de la plataforma hasta cotejarlos en el DOF. Del video solo llegó su texto, sin liga: se rotula así. La ley entra a `LEYES` del vigía legislativo. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 77 (10-12-2026): el Auditor sin la insignia de la franja** (encargo del autor; matiza las Rondas 23, 24 y 34). La leyenda «Plataforma abierta · Cero CIEC · Datos oficiales» ya no va en la franja del Auditor (`_barra()` de `auditor_bento.py`) ni en su menú del celular (`.avb-lado-movil`): **no se vuelve a poner**. La franja lleva en escritorio solo «Mostrar mesa derecha», a la derecha, y en celular, la billetera. El aviso «Cero CIEC» sigue junto a «Adjuntar XML / CSV», donde hace falta. Nada más cambió.

**Ronda 78 (10-12-2026): las «Ideas para preguntar», plegadas tras su vínculo** (encargo del autor, «para ir limpiando el chat»; matiza la Ronda 48). El título «Ideas para preguntar» es un vínculo (`#avbIdeasBtn`, con `aria-expanded`): **al entrar, la caja enseña solo ese renglón**; al tocarlo se despliegan abajo las cuatro preguntas del modo junto con «Refrescar», y al elegir una se vuelve a plegar. Vale igual con una plática (la tira que se desliza) y en celular. `auditor-bento.js` pone `avb-ideas-cerrada` al cargar: **sin JavaScript la lista queda a la vista**. Las preguntas, sus doce por modo y su validación contra el banco no cambian, y en el Inspector el bloque sigue oculto.

**Ronda 79 (10-12-2026): la nota «Al momento» de la viabilidad del IMSS «hasta 2035»** (encargo del autor; matiza la Ronda 74). `imss_viabilidad_2035()` de `notas_diciembre.py` coteja lo que se dijo en la 117 Asamblea General contra el Comunicado 631/2026 y los capítulos VIII y X del Informe al Ejecutivo y al Congreso 2025-2026, guardados como texto con su huella y sus citas (`_imss_2035()`). **Lo que una institución anuncia se coteja contra su propio informe**: el horizonte de suficiencia se dice junto al que tenía antes; **«reservas» no se dice de una suma que incluye el Fondo Laboral**, y el pasivo laboral va siempre con la aclaración del propio Informe (el salto es por la tasa de descuento, no por pagos mayores). **Si un documento oficial se contradice, se dice y no se elige en silencio**: el Informe imprime un aumento de 45 % que no sale de sus dos cifras; la cuenta nuestra va como `derivado`. Piezas de medicamentos entregadas no es abasto: sin estadística publicada, va `pendiente`. Cada año, con el Informe nuevo, la nota se vuelve a cotejar.

**Ronda 80 (10-12-2026): la Contraseña del SAT ya no se llama CIEC** (encargo del autor; matiza las Rondas 26 y 39). La base fiscal suma la Contraseña (regla 2.2.1 de la Resolución Miscelánea Fiscal), la e.firma (CFF, art. 17-D) y los montos de la devolución automática de la declaración anual (regla 2.3.2), cada dato con su cita; de ahí salen el tema `contrasena` del chat y dos términos del glosario («Contraseña del SAT (antes CIEC)» y «e.firma (antes FIEL)»). **Al SAT se le nombra como lo nombra la regla, «Contraseña»; «CIEC» se dice solo como el nombre anterior**, porque así la sigue buscando la gente. **Una guía que circula no es fuente**: la Contraseña sí vence (su vigencia está en la regla) y la regla no la trata como una clave menor; lo que la regla no dice (más devolución con la Contraseña por tener la CLABE precargada) no se repite. Los caracteres y el plazo de SAT ID son de la ficha 12/CFF del Anexo 2, que no está cotejado: van `pendiente` (`contrasena-ficha-12-cff`). **El sello de la plataforma se llama «Cero Contraseña»** (decisión del autor; antes «Cero CIEC»): así se escribe en todo texto de cara al lector, y donde las rondas anteriores de este documento dicen «Cero CIEC», léase así. Los nombres internos (`cero_ciec()`, `.cero-ciec`, `svMostCiec`) no cambian, y «cero ciec» sigue entre las palabras con que el chat encuentra la respuesta de privacidad. Con la RMF del año nuevo se vuelven a cotejar las citas.

**Ronda 81 (10-12-2026): el Auditor abre siempre limpio** (encargo del autor; matiza las Rondas 73 y 78). **En el Auditor la barra lateral abre siempre compacta (solo íconos) desde 981 px, sin importar lo que el lector haya elegido antes**: `acceso.js` pone `avb-lado-min` ahí en cada carga; el lector la expande con su botón y eso vale para esa visita, **sin dejar recuerdo** (`volver-auditor.js` no escribe `av-lado-abierto` en el Auditor). En las demás páginas sigue como en la Ronda 73: abierta la primera vez y luego como el lector la dejó. Las «Ideas para preguntar» siguen abriendo plegadas en cada carga (Ronda 78). **Nada del Auditor debe abrir desplegado solo**: la barra, las ideas y la Mesa los abre el lector.

**Ronda 82 (10-12-2026): el botón de la Mesa dice «Mostrar mesa de trabajo»** (encargo del autor; matiza las Rondas 24, 34 y 52). El botón que abre la Mesa de Trabajo del Auditor (`#avbMesaBtn` y su gemelo del menú del celular) dice «Mostrar mesa de trabajo» y «Ocultar mesa de trabajo»; donde las rondas anteriores dicen «Mostrar mesa derecha», léase así.

**Ronda 83 (11-12-2026): ni una salida a la portada antigua, y Megaobras, Costo Ambiental y los simuladores del presupuesto en la línea limpia** (encargo del autor; matiza la Ronda 26B y el §5 bis). **Quien entra directo a `index.html?ir=…` (una liga vieja, un resultado de buscador) ya no ve la portada de pestañas**: fuera del marco del visor, el guion del `<head>` de `index.html` lo manda a la página de hoy con el mapa `/*ir-mapa*/`, y lo que no esté ahí abre el Auditor; `revisa_ir_portada()` de `apartados.py` detiene la generación si una página del mapa no existe o es una portada privada. **`index.html` solo se queda dentro de un marco (`?ir=…&visor=1`) o con `?visor=1` a secas, que es como la mide la guardia. Ninguna página ni guion vuelve a escribir una liga `index.html?ir=`**: un destino nuevo liga a su página, y un destino viejo que falte entra al mapa. La nota de las finanzas se abre por `data-finanzas`. `robots.txt` cierra `/investigaciones/` y `/brand/`. **Las herramientas de `CAB_LIMPIA` de `apartados.py` (Megaobras y Costo Ambiental) llevan el encabezado limpio de los simuladores recientes**: sin ilustración ni insignia, con un filete del color de su rubro (`.herr-limpia`); la Calculadora Cívica y el Modo Inspector conservan su foto hasta su ronda, y **una familia que se modernice entra a `CAB_LIMPIA`, no con un estilo aparte**. La navegación del pie de toda aplicación dice el nombre sin su emoji (`_sin_emoji()`). En los simuladores del presupuesto y del Paquete y en Crisis ambientales, lo que se toca mide 44 px y lo que se escribe va a 16 px. **La pregunta del botón «Pregúntale al Auditor» de cada herramienta de esas familias está en el banco** (`preguntas_auditor.json`) y abre su página; la del simulador del Paquete va en `PREGUNTA` de `modos.py`, porque «Simulador» a secas llevaba a otra. Ninguna cifra, fórmula, fuente ni estado cambió. No se tocaron el dictamen, la entrada ni `supabase/`; de las Auditorías en imágenes cambiaron solo siete ligas de `auditoria-imagen.js`.

**Ronda 83B (12-12-2026): la portada de Inversión y Megaobras es el Observatorio de Megaobras y Rescates** (encargo del autor; primera ola de los portales insignia; matiza la Ronda 83 y el §5 ter). `herramienta-megaobras.html` deja de ser la lista de «las 5 aplicaciones» y es **una estación en cuatro pestañas** (`PESTANAS` de `herramientas/mo_observatorio.py`: `#pulso`, `#sexenios`, `#simulador` y `#ambiental`; `mo-observatorio.js` y `.css`; el guion del `<head>`, `temprano()`, deja elegida la de la dirección, un ancla de adentro abre su pestaña y sin JavaScript se ven las cuatro). **No trae cifras propias ni copia una cuenta**: cada pestaña se arma con los mismos bloques de `mo_tabla`, `mo_pulso`, `mo_investiga` y `am_basura.OBRAS_MAPA`, recortados por sus marcas (si una marca cambia, la generación se detiene), bajo una sola raíz `#mtRaiz`; **un bloque nuevo del Observatorio se pide a la función de su aplicación, nunca se escribe ahí**. Las cinco aplicaciones siguen vivas y cada pestaña lleva a las suyas en «A fondo»; las tres mesas de cálculo y la comparativa por industria se quedan en su página (pesan demasiado para repetirlas). Los filtros de la tabla (presidente, sector y resultado) leen `data-sector` y `data-res` de cada renglón, y **su conteo se cuenta de lo que queda a la vista**. La pestaña ambiental enseña solo las obras de construcción, con el estado de su permiso tal como está en la base, y **cada entidad lleva a su portal del Planisferio**: una alerta ambiental es una señal para revisar, no una sanción. **El nombre no dice «deuda»**: los rescates son deuda que el Estado asumió, y la deuda pública se lee en su dimensión del Planisferio, a donde lleva la pestaña del pulso. La página va sin emojis dentro de `<main>` (`SIN_EMOJI`), con dos botones al Auditor (Inspector y Ambientalista, con `&listo=1` y preguntas del banco). **El Observatorio es una herramienta del portal** (`PORTAL` de `servicios_planes.py` y `herr_titulos()`): sale en la Mesa de Trabajo, en el Inspector de Servicios y en la tarjeta del chat. **El destino insignia de una dimensión vive en `INSIGNIA` de `traslado.py`** y sale primero en su `planisferio-dim-<id>.html`: un observatorio nuevo (el ambiental es la ola siguiente) entra ahí, con su `mo_observatorio` propio, no con otro estilo. Ninguna cifra, fórmula, fuente ni estado cambió. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 84 (12-12-2026): el Observatorio Ambiental, el filtro en 3 vías y las Auditorías en imágenes relacionadas** (encargo del autor; segunda ola de los portales insignia; matiza las Rondas 70 y 83B). **`herramienta-ambiente.html` es el Observatorio Ambiental**, con el molde del de Megaobras (`herramientas/am_observatorio.py`, que usa las piezas de `mo_observatorio.py`: `tabs()`, `panel()`, `temprano_de()`, `filtro3()`, `relacionadas()` y `puente()`): cuatro pestañas (`#pulso`, `#factura`, `#presupuesto` y `#mapa`), cada una con **el bloque entero de su aplicación** (el mismo `construir()` de `am_reloj`, `am_ticket`, `am_pib`, `am_inversion`, `am_auditor` y `crisis_ambientales.pagina()`, que siguen vivas en su página) y, en la cuarta, los proyectos del mapa ambiental (`am_basura.OBRAS_MAPA`). **Ninguna cifra se escribe ahí**; `revisa()` detiene la generación si dos aplicaciones repiten un id, y un ancla que arma una aplicación de adentro (`#aa-…`, `#g=…`) abre su pestaña por `temprano_de()`. **Una aplicación que viva dentro de un Observatorio no cambia la dirección al cargar, solo cuando el lector elige** (así quedó `am-auditor.js`). Es el destino insignia de la dimensión ambiental (`INSIGNIA`) y herramienta del portal (`PORTAL`); va sin emojis, con el botón del modo Ambientalista primero. **El filtro en 3 vías es un solo componente** (`filtro3()` y `assets/auditor/js/filtros3.js`): vistas listas a un toque, selección múltiple que se combina (dentro de un grupo suma; entre grupos cruza) y búsqueda libre, con «Limpiar filtros»; cada renglón lleva `data-f3-item`, sus grupos (`data-<clave>`) y las vistas que cumple (`data-p`), y **el conteo se cuenta de lo que queda a la vista**. **Una lista nueva que se filtre usa `filtro3()`, no otro filtro.** En Megaobras sustituye a los tres desplegables de la Ronda 83B; **«Sobrecosto mayor a N %» es un corte nuestro para explorar (`UMBRAL_SOBRE`), y la página lo dice**: el sobrecosto de cada obra sale de la base, sin los rescates. En el Inspector de Servicios, junto a las consultas listas de `SV_ENTRADA` va «Otro (escribir caso propio)», que limpia la caja y le pone el cursor. **La banda «Auditorías en imágenes relacionadas»** (`relacionadas()`) sale del catálogo único (`auditorias.vinculo()`, la miniatura de `miniaturas.py` y el botón de `auditorias.guarda()`): en Megaobras, las de sus obras y rescates más el panorama (`auditorias_obras()`); en el Ambiental, las del canal `ambiente` de `CANALES`. **Ni un título, cifra o ruta se escribe ahí**; una investigación sin miniatura detiene la generación. Como los Observatorios son páginas del Planisferio, sus ligas a una Auditoría o a un expediente pasan solas a su página propia (`planisferio-ficha-…`, §0 quinquies): por eso nacieron los reflejos de los expedientes. «Guardar en mi portafolio» guarda la dirección de la investigación original. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 85 (12-12-2026): la portada de la Calculadora Cívica es la Estación Ciudadana y Patrimonial** (encargo del autor; tercera ola de los portales insignia; matiza las Rondas 83, 83B y 84). `herramienta-calculadora.html` deja de ser la lista de «las 9 aplicaciones» y es **una estación en cuatro pestañas** con el molde de los Observatorios (`herramientas/cc_estacion.py`, con las piezas de `mo_observatorio.py`): `#sueldo` (el estado de cuenta cívico entero y el finiquito), `#patrimonio` (el predial, la venta de un inmueble y la bolsa), `#deuda` (el reloj de la deuda) y `#presupuesto` («Reparte el presupuesto»). Cada pestaña lleva **el bloque entero de su aplicación**, que sigue viva en su página: **ninguna cifra se escribe ahí**, y `am_observatorio.revisa()` detiene la generación si dos aplicaciones repiten un id. **Dos no van embebidas, y lo dice el módulo**: «Tú contra ellos» (escribe `#cargo=` en la dirección y repite ids dentro de su bloque) y el Estado de cuenta administrativo (pesa más que toda la Estación) son tarjetas a su página. **Los escenarios de un toque del ticket quedan, en la Estación, solo con las cifras oficiales de la base** (el salario mínimo de la CONASAMI y el tope del subsidio al empleo: `_solo_oficiales()`); los ingresos de ejemplo siguen en la página del ticket. Cada pestaña larga abre con «En esta pestaña» (`_indice()`), y `mo-observatorio.js` vuelve a llegar una vez al ancla de adentro cuando las aplicaciones de arriba terminan de pintarse. **En la Estación (`.mob-cc-raiz`) el color de liga del molde no alcanza a las aplicaciones embebidas**: cada una conserva el suyo (sus bandas oscuras); un bloque nuevo del molde que lleve ligas entra en esa regla de `mo-observatorio.css`. **No existe la dimensión «presupuestos»**: el presupuesto vive en la financiera, y por eso la Estación es el destino insignia de la dimensión financiera y, por su pestaña `#deuda`, de la de deuda (`INSIGNIA` de `traslado.py`). Es herramienta del portal (`PORTAL`, servicio `simulacion`), lleva el encabezado limpio (`CAB_LIMPIA`, con las aplicaciones de su familia), va sin emojis dentro de `<main>` (`SIN_EMOJI`) y cierra con la banda de Auditorías en imágenes (`AUDITORIAS` de `cc_estacion.py`: solo sus ids) y dos botones al Auditor: Ciudadano primero e Inspector, con preguntas del banco y `&listo=1`. Ninguna cifra, fórmula, fuente ni prueba de las aplicaciones cambió. No se tocaron el dictamen, la entrada, las Auditorías en imágenes ni `supabase/`.

**Ronda 86 (12-12-2026): cuentas por correo, la billetera en la nube y Mercado Pago México en modo pruebas** (decisión del autor; matiza las Rondas 24, 27A y 28B: **`MONETIZACION` sigue apagado y nadie paga todavía**). **La cuenta es opcional**: quien no inicia sesión sigue con su billetera del navegador (`tokens.js`), igual que siempre. Quien quiere que su saldo lo siga entra en `mi-cuenta.html` (`herramientas/cuenta.py`) con su correo, sin contraseña (un enlace de Supabase Auth); `assets/auditor/js/cuenta.js` solo se baja ahí o cuando el navegador ya tiene sesión (`av-cuenta`, en `_AV_NAVEGADOR`). **No es la sesión de la administración**: el enlace de una cuenta llega a `mi-cuenta.html` solo si ese navegador lo pidió hace menos de una hora (`av-cuenta-espera`); si no, va al panel, como en la Ronda 18. **El saldo de una cuenta vive en la base y solo lo mueven sus funciones** (migración `20261212000001`: `cuentas_billetera`, `movimientos_tokens`, que es un libro que solo se agrega, `pagos_mp` y `canjes_acreditados`): ni `anon` ni `authenticated` escriben en esas tablas; cada quien lee lo suyo y la administración (`es_admin()`, dos factores) ve conteos en `pagos_resumen()`, nunca un correo. **Lo que da y lo que gasta cada acción está en `billetera_tabla`, espejo de `PRECIO_FUNDADOR`: si la tabla del Precio Fundador cambia, entra una migración nueva que la actualice**, o `prueba_pagos_mp.py` detiene la revisión. **La conciliación es una sola vez y con tope comprobado** (`billetera_abre()`): la cuenta nace con la bienvenida y toma `GREATEST(bienvenida, saldo local)` hasta la bienvenida más los tokens de los códigos que de verdad canjeó ese navegador (su pase) y que no han pasado a otra cuenta; **el saldo que dice el navegador nunca se cree solo**, y cada canje se acredita una vez (`canjes_acreditados`). Con sesión, `AvTokens.cobra()` descuenta al momento su reflejo y `billetera_cobra()` hace el descuento de verdad, con el costo de la tabla (`fija()` refleja lo que diga la base); al cerrar sesión el navegador vuelve a su billetera Libre (`suelta()`). **Una acción nueva que gaste tokens entra en `PRECIO_FUNDADOR['consumo']` y en `billetera_tabla`.** **Los pagos** (`supabase/functions/mp-checkout` y `mp-webhook`, con lo que no toca la red en `_comun/pagos_mp.ts`): **el servidor nunca acepta un monto del navegador**, solo el id del producto, y toma el precio y los tokens de `_comun/catalogo_mp.ts`, que **no se edita a mano** (lo escribe `monetizacion.escribir_catalogo_mp()` al generar, con el interruptor). Los paquetes van por Checkout Pro (Preference, sin excluir tarjeta, saldo ni efectivo) y los planes por suscripción mensual (Preapproval). **La notificación solo avisa**: sin la firma de Mercado Pago (`x-signature` y `x-request-id`, HMAC-SHA256 con `MP_WEBHOOK_SECRET`) se contesta 401; con ella, se le pregunta a Mercado Pago el pago y solo se acredita si está aprobado, en MXN y por el monto exacto del catálogo, **una vez por pago** (`billetera_acredita_pago()`, con la referencia única `mp:<id>`). **Mientras `MONETIZACION` sea falso, solo la administración crea un pago, y solo con llaves de prueba (`TEST-`)**: la hoja «Pagos» del panel (`_pagos()` de `acceso.py`) dice si están las llaves, enseña el resumen y prueba cada producto; ninguna página pública dice «comprar» ni «pagar» ni llama a `mp-checkout`. Los secretos (`MP_ACCESS_TOKEN`, `MP_WEBHOOK_SECRET` y, para probar suscripciones, `MP_TEST_PAYER_EMAIL`) viven solo en Supabase. **La plataforma nunca ve ni guarda un número de tarjeta, y el CFDI entra al abrir los cobros: no se promete antes.** El aviso de privacidad lo dice en `#cuentas-pagos` (`cuenta.privacidad()`): **un dato más de la cuenta, o un dato más que viaje a Mercado Pago, cambia antes el aviso**. `herramientas/prueba_pagos_mp.py` (corre en `revision.py`, con Node) corre los casos de `supabase/pruebas/pagos_mp_casos.ts` (firma válida e inválida, monto alterado, otra moneda, duplicados) y la paridad con `PRECIO_FUNDADOR`; el aislamiento entre cuentas, la conciliación única y la idempotencia se prueban en `supabase/pruebas/permisos.sql`. **Integrar esta ronda sube la migración y despliega `mp-checkout` y `mp-webhook`** (el flujo «Sube la base de datos»); sin llaves contestan «pendiente». **Para encender los cobros hace falta, además del «ya» del autor**: las llaves de producción, cambiar `MONETIZACION` (que detiene la generación hasta reescribir `mi-cuenta.html` y la respuesta del modelo de negocio), permitir el registro por correo y la dirección de `mi-cuenta.html` en Supabase Auth, un remitente propio para los enlaces y el CFDI. Lo que falta por probar contra Mercado Pago de verdad (el cobro recurrente de un plan) se prueba en Sandbox antes de abrir. No se tocaron el dictamen, la entrada ni las Auditorías en imágenes.

**Ronda 87 (12-12-2026): las diez dimensiones con destino insignia, los servicios con todas sus dimensiones y el Modo Inspector como estación** (encargo del autor; cierra la ola de los portales insignia; matiza las Rondas 66, 83, 83B y 85). **Ninguna dimensión del Planisferio se queda sin destino insignia**: `INSIGNIA` de `traslado.py` cubre las diez de `planisferio.DIMENSIONES` (donde no hay un observatorio, es el portal ya cotejado de la dimensión), y `revisa_insignia()` (al generar y en `traslado.py --prueba`, que corre en `revision.py`) se detiene si a una dimensión le falta su renglón, si su página no existe o no es de una dimensión del Planisferio, o si su frase trae una cifra. El grupo de páginas que solo trae el destino insignia no se repite debajo de «Empieza por aquí». **Cada servicio declara todas las dimensiones que toca**: `EXPLORA` de `servicios_planes.py` es `((dimensiones…), modo)`, con la principal primero y `()` solo para lo de verdad transversal (los talleres y la licencia); `revisa_explora()` se detiene si una dimensión no existe o se repite. La barra «Explora este tema en la plataforma» de `servicios-revisa.html` y la sección `#explora` de cada `servicio-<id>.html` enseñan una liga por dimensión (`explora_dims()`) y la del Auditor (`explora_auditor()`, con `&listo=1`). **Esas ligas al Planisferio van directas, en un clic (`planisferio.html?d=<dim>`), por decisión del autor**: son la tercera excepción de `DIRECTAS` de `servicios_fichas.py` y llevan `data-directa="seo"` (que `volver-auditor.js` respeta); **cualquier otra liga de Servicios al Planisferio sigue pasando por el chat** (§0 quinquies). **Las diez dimensiones quedan cubiertas por algún servicio que ya existe** (`revisa_explora()` se detiene si una se queda sin servicio): salud y social, por la radiografía (lo que baja del Ramo 33) y por los expedientes de investigación; **no se declara una dimensión que el servicio no revisa**. **Cada `planisferio-dim-<id>.html` cierra con la banda de Auditorías en imágenes relacionadas** (`DIM_AUDITORIAS` de `traslado.py`: solo sus ids; lo demás sale del catálogo con `mo_observatorio.relacionadas()`); una dimensión sin investigaciones que le toquen de verdad (la judicial) se queda sin banda. **El ticket de la Calculadora Cívica ya no trae ingresos de ejemplo**: sus botones de un toque son solo las dos cifras oficiales de la base, en su página y en la Estación (matiza la Ronda 85: `_solo_oficiales()` se quitó). **El chat abre los Observatorios y la Estación por su nombre de hoy** (`tit` de `_apps_de()` de `asistente.py`, leído de `herr_titulos()`), con sus preguntas en el banco. **`herramienta-inspector.html` es la estación del Modo Inspector** (`herramientas/insp_estacion.py`): sus herramientas agrupadas por la familia de su servicio (`PORTAL` y `orden_familias()`), con el filtro en 3 vías (`filtro3()`: las vistas por perfil de `rapidos()`, la familia y lo que abre, más la búsqueda) y, en cada tarjeta, su página, su portal en el Inspector de Servicios (`portal_liga()`) y la pregunta lista en el Auditor (modo Inspector, `&listo=1`). **Nada se escribe ahí**: el nombre y la descripción son los de `HERRAMIENTAS`; el servicio, el tipo y lo que gasta, de `servicios_planes`; **una herramienta nueva del Modo Inspector sale sola, y si no tiene servicio en `PORTAL` la generación se detiene**. **`numeros-herramientas-del-auditor.html` presenta las puertas de hoy** (`PUERTAS` de `insp_estacion.py`: los dos Observatorios, la Estación Ciudadana y Patrimonial, el Modo Inspector y los dos simuladores pilares), con el título de cada página y sin la guía ni las tarjetas con foto: **una puerta nueva es un renglón de `PUERTAS`**. Las dos páginas van sin emojis dentro de `<main>` (`SIN_EMOJI`). **Toda la familia del Modo Inspector lleva el encabezado limpio** (`'inspector'` en `CAB_LIMPIA`); **el dictamen conserva el suyo** (una página con `foto_clase` no entra al encabezado limpio). Ninguna cifra, fórmula ni fuente cambió. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/`.

**Ronda 88 (12-12-2026): el bloque de cierre «¿Quieres revisar tu propio caso?» en las Auditorías en imágenes** (encargo del autor, que autorizó cambiar solo su pie; matiza las Rondas 61 y 67). **Leer una Auditoría en imágenes y sus fuentes es siempre gratis; lo que gasta tokens es el trabajo de revisar un caso o de sellar un documento, nunca el dato público, y nunca se ofrecen datos crudos en venta.** El recuadro «¿Necesitas ir más a fondo?» se sustituyó por el bloque `.au-cierre` (`servicio()` de `auditorias.py`), con tres salidas: el servicio que le toca a la investigación, por el Auditor en Modo Inspector con la pregunta lista para confirmar (`&listo=1`: nada se gasta hasta enviarla, y la herramienta de su tarjeta va incluida, Ronda 57); el documento sellado de esa investigación (su propia pregunta, en el modo Periodista, también con `&listo=1`); y la investigación por encargo, que se cotiza (la liga de siempre). **El mapa único es `AUDITORIA_SERVICIO`**: cada investigación con su servicio de `SERVICIOS`, su frase, su pregunta y si lleva el aviso de «señal, no acusación» (`AVISO_SENAL`: va en lo de proveedores, la lista 69-B y el fraude). **Una investigación nueva necesita ahí su renglón**, y `_valida_cierre()` detiene la generación si falta una, si el servicio no existe, si la pregunta no está en el banco del Auditor **o no abre una herramienta de ese mismo servicio** (así la respuesta trae la tarjeta de su portal), o si la frase trae un número o habla de comprar o pagar. **Ningún número de tokens se escribe**: salen de `monetizacion.consumo()` (`inspector`, `dictamen` y `pregunta`), y `auditorias.py --prueba` (corre en `revision.py`) revisa en las páginas generadas que el bloque esté una vez, que sus números sean los de la tabla, que no traiga montos, palabras de venta ni emojis y que sus ligas al Auditor lleven `&listo=1`. Ninguna liga nueva va directa a Servicios: no hubo excepción nueva en `DIRECTAS`. En las Auditorías en imágenes cambió solo ese bloque y el sello; no se tocaron su cuerpo, el dictamen, la entrada, `servicios.html` ni `supabase/`.

**Ronda 89 (12-12-2026): el botón de la Mesa dice «Herramientas»** (encargo del autor; matiza la Ronda 82). El botón que abre la Mesa de Trabajo del Auditor (`#avbMesaBtn` y su gemelo del menú del celular) dice «Herramientas» y, con el panel abierto, «Ocultar herramientas»; donde las rondas anteriores dicen «Mostrar mesa de trabajo», léase así. El panel se sigue llamando Mesa de Trabajo; nada más cambió.

**Ronda 90 (12-12-2026): la Auditoría en imágenes de la viabilidad del IMSS y la Mesa sin «Expediente vivo»** (encargo del autor; matiza las Rondas 24, 26B, 29, 75 y 79). `imss-viabilidad-2035` sale de `auditorias_base.py` como los lotes anteriores (32 investigaciones en total). **Sus cifras no se escriben: `imss_cifras()` de `notas_diciembre.py` las lee de las mismas citas que `_imss_2035()` comprueba en el Comunicado y en los capítulos del Informe guardados con su huella**; si una cita cambia, deja de leerse y la generación se detiene. Valen las reglas de la Ronda 79: el horizonte se dice junto al que tenía antes, «reservas» no se dice de una suma que incluye el Fondo Laboral, el salto del pasivo laboral va con la aclaración del propio Informe (es por la tasa de descuento), y el aumento que imprime el Informe se dice junto a la cuenta nuestra, sin elegir. **Lo guardado y el pasivo no se restan** (son de fechas distintas) y los medicamentos, las plazas y el equipo van como anuncio o `pendiente`. Sus pendientes son los del cotejo de la nota, encontrados por quién debe el documento (`FALTA_IMSS_RES`, `FALTA_IMSS_MED`), no por su número. Su título va sin cifras. **La Mesa de Trabajo del Auditor es una sola vista y su encabezado dice «Herramientas»**: se retiraron la pestaña «Expediente vivo», la barra de pestañas y el punto dorado de aviso; **no se vuelven a poner**. Las fuentes, el documento sellado y «Guardar en mi portafolio» viven bajo cada respuesta del chat (Ronda 29 y 26E). De aquel código queda solo `leeRespuesta()` de `auditor-bento.js`, que avisa a la pestaña «En gráficas» cuando llega una respuesta nueva. Donde las rondas anteriores dicen «Expediente vivo», ya no aplica. No se tocaron el dictamen, la entrada, `servicios.html` ni `supabase/`; en las 31 Auditorías anteriores cambió solo el pie unificado y el sello.

**Ronda 91 (12-12-2026): «Mi portafolio» como segunda pestaña del panel del Auditor y el pie en una línea** (encargo del autor; matiza las Rondas 23, 37, 73 y 90). **El panel derecho del Auditor (`#avbMesa`) tiene dos pestañas, «Herramientas» y «Mi portafolio»** (`_mesa()` de `auditor_bento.py`, `tabMesa()` de `auditor-bento.js`): siguen sin volver «Expediente vivo» ni el punto dorado. «Mi portafolio» lleva su contador (lo cuenta el navegador de `av-portafolio`, nunca escrito), «+ Nueva investigación» (`#avbNuevaP`: limpia la plática y deja el cursor en la caja; lo guardado no se toca) y la lista entera con **Abrir**, el documento sellado («Generar ficha» o «Generar dictamen», según el modo de su enlace) y **Quitar**; **solo lee y borra lo que ya está en el navegador: no guarda respuestas ni cifras**, y una dirección guardada que no sea una página de la plataforma no se liga (`propia()`). La línea de la cuenta solo sale sin sesión (`av-cuenta`) y **no dice «comprar» ni «pagar»**. «Guardar en mi portafolio» bajo cada respuesta pone al día la pestaña y su contador al instante, y **el marcador de la barra compacta abre, en el Auditor, el panel en «Mi portafolio»** (`volver-auditor.js` avisa con `avb-portafolio`); en las demás páginas sigue abriendo «Tu portafolio» de la barra. Sin JavaScript se ven las dos pestañas, una tras otra. **El pie del Auditor va en una línea** (`pie()`): aviso de privacidad, réplica, índice, La base al día y la versión; **los cinco conteos ya no van ahí**: salen de `auditor_bento.conteos()` (las claves de `CONTEOS`, de `monetizacion.contadores()`: ninguno escrito) dentro de «Cómo clasificamos los datos» de la barra lateral, **solo en el Auditor** (las demás páginas no cambian su barra), y destacados al inicio de `base-al-dia.html` (`#conteos`, `construir()` de `fuentes.py`). No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 92 (12-12-2026): la imagen de fondo del Auditor llega hasta el pie** (encargo del autor; matiza las Rondas 26E, 37 y 91). **El pie del Auditor va dentro de `.avb-centro`** (`auditor_bento.bloque()` deja la marca `<!--avb-pie-->` y `pagina()` de `apartados.py` pone ahí `pie()`; si falta la marca o el pie de la plantilla, la generación se detiene), con `role="contentinfo"` porque queda dentro de `<main>`. El centro es una columna (`display: flex`) y el pie lleva `margin-top: auto`: con el chat vacío queda pegado abajo y baja con la plática. **Va sobre la imagen con un velo marino y texto blanco, en un solo modo** (también con el tema oscuro); el velo es más denso que el de la barra superior para que el blanco no baje de 4.5:1 sobre la parte clara de la foto. **Bajo el centro no queda relleno ni margen de la plantilla** (`.avb-pagina .apartado-cuerpo`): un bloque nuevo al pie de esa página entra dentro de `.avb-centro`, o deja una franja blanca. Todo vive bajo `.avb-pagina` y `.avb-pie`: ninguna otra página cambia. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 93 (12-12-2026): el portafolio en un solo lugar del Auditor y el cero del salario mínimo, explicado** (encargo del autor; matiza las Rondas 26E, 87 y 91). **En el Auditor, «Mi portafolio» vive solo en la segunda pestaña del panel derecho**: su barra lateral ya no lleva «Tu portafolio» (`lado()` de `auditor_bento.py` lo pone con `PORT` solo fuera del Auditor, donde sigue igual, con su «+ Nueva investigación»); en el menú del celular va el botón «Mi portafolio» (`#avbPortBtnM`) junto a «Herramientas». **Una respuesta ya guardada lleva al lado «Ver en Mi portafolio»** (`.avb-rver`, que pone y quita `pintaGuarda()` de `auditor-bento.js`), que abre el panel en esa pestaña. **Al guardar una respuesta se anota su modo** (`m`, uno de los cuatro; el aviso de privacidad lo dice en su renglón de `_AV_NAVEGADOR`) **y «Abrir» la reabre en ese modo con `&listo=1`**: la pregunta queda escrita y no gasta tokens hasta confirmarla (`dirDe()`, y su gemela de la barra en `volver-auditor.js`); una entrada vieja sin modo se abre en el que esté. **En la Calculadora Cívica, el cero de un salario mínimo se explica donde se ve** (`cc-ticket.js`, sin tocar ninguna fórmula): la tarjeta del ISR dice «Sin retención por percibir un salario mínimo (art. 96, último párrafo, LISR)», la del Seguro Social, que la cuota la paga íntegra el patrón (art. 36 LSS; **solo en el IMSS: la Ley del ISSSTE no tiene esa regla y sus cuotas se siguen descontando**), y la operación de la tarifa cierra con la misma razón; bajo los dos botones oficiales va una línea que lo adelanta (`cc_ticket.py`). **No se dice «exento»**: la ley no exenta el ingreso, manda no retener; así lo decían ya el renglón y el aviso de la propia página. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 94 (12-12-2026): los dos simuladores pilar, «primero actúas, luego lees la teoría»** (encargo del autor; matiza las Rondas 40, 43, 55 y 56; ninguna fórmula, cifra, cita ni dato estructurado cambió). `pld-simulador-antilavado.html` y `fiscal-simulador-2027.html` llevan `body_clase: 'sim-pag'` (su estilo vive bajo `body.sim-pag` en `fiscal-simulador.css`: nada alcanza a otra página). **El encabezado es una sola frase de hasta 22 palabras** (`entrada`), sin pastilla de lema; **la descripción completa sigue en su `SoftwareApplication` y, plegada, al pie** («Qué hace este simulador y de dónde salen sus cifras»): lo estructurado sigue siendo lo que se lee. El aviso legal va en una línea (`linea_aviso()` de `fiscal_simulador.py`) y el texto entero de «Cero Contraseña», en ese plegable del pie. Las pestañas van compactas y, hasta 760 px, son una tira que se desliza: **el primer control se ve sin desplazar la página, a 1440 y a 390 px; un bloque nuevo del encabezado no debe empujarlo fuera**. **El botón «Pregúntale al Auditor · Modo X» de esas páginas va al pie** (`'auditor_pie': True`, que `pagina()` de `apartados.py` pone en la marca `<!--auditor-pie-->`: si falta, la generación se detiene); la etiqueta de servicio sigue arriba. **En cada módulo va primero lo que se usa**: el escenario de un toque (`rapido()`), los campos y el resultado en tarjetas; **lo que no es la cuenta va plegado y cerrado al entrar** (`mas()`): el paso a paso y las citas de cada resultado, los siete bloques de cada organigrama (`abreBloque()` de `pld-simulador.js` abre el que se toca en el dibujo), las citas de cada escenario, el detalle de cada punto del blindaje, los calendarios completos y lo pendiente. **Lo que protege al lector sigue a la vista**: «es el rango de la ley, no un pronóstico», las dos lecturas del art. 53, fracción III, la renta medida por mes, «podrá ser considerada» en la acumulación, la vigencia de 2027 y cada pendiente que toca el resultado. Elegir un escenario antilavado ya enseña su rango, sin otro botón. **Cada módulo cierra con «Profundizar este tema en el Auditor · Modo X»** (`puente()` de `fiscal_simulador.py`; `PUENTE` ahí y `PUENTE_*` en `pld_simulador.py`): **la liga lleva solo una pregunta del banco del Auditor, el modo y `&listo=1`: nunca un monto ni un dato de lo que el lector escribió**; viene escrita en la página y el navegador solo la coloca bajo el resultado. **Un módulo, un giro o un escenario nuevo necesita ahí su pregunta, y una que no esté en `preguntas_auditor.json` detiene la generación.** No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 95 (13-12-2026): la Estación Ciudadana y los dos Observatorios, «primero actúas, luego lees la teoría»** (encargo del autor; matiza las Rondas 83B, 84, 85 y 87; ninguna fórmula, cifra, fuente ni subpágina cambió). `herramienta-calculadora.html`, `herramienta-megaobras.html` y `herramienta-ambiente.html` llevan `body_clase: 'est-pag'` (su estilo vive bajo `.est-pag` y `.mob` en `mo-observatorio.css`). **El encabezado es una sola frase de hasta 22 palabras**, sin pastilla de lema; la descripción larga queda en `descripcion`, para los buscadores. **Una pestaña que traía varios motores enseña uno a la vez** (`ob.vistas()` de `mo_observatorio.py`, las píldoras `.mob-pil` de `mo-observatorio.js`; ya no hay índice «En esta pestaña»): el sueldo (estado de cuenta cívico | finiquito), el patrimonio (predial | vender inmueble | bolsa), los sexenios de Megaobras (obra por obra, con su filtro, | tabla general | línea del tiempo) y, en el Ambiental, el presupuesto (PIB verde | inversión | crisis) y el mapa (auditor | proyectos con alerta). **El ancla de cada píldora es el id por el que ya se llegaba a ese motor** (`#cpRaiz`, `#clRaiz`, `#aaRaiz`…): cualquier ancla de adentro abre su pestaña, su sub-vista y el desplegable que la guarda; sin JavaScript se ven todas, una tras otra. **Un motor nuevo dentro de una pestaña que ya tiene otro entra como sub-vista de `vistas()`, no apilado.** **Lo que no es la cuenta va plegado y cerrado al entrar**, solo en la estación (el bloque no cambia, se envuelve: `ob.pliega()` y `ob.arranque()`; si el bloque deja de existir, la generación se detiene): la presentación de cada motor («Qué hace y de dónde salen sus cifras»), «Cómo se calcula», las tablas de consulta del predial, la nota de método de Megaobras y los documentos del reloj ambiental. **Siguen a la vista** los contadores, los campos, los resultados, los avisos de privacidad y las advertencias que evitan malas lecturas («Lo que esta herramienta no hace», «Cómo leer el costo», «una alerta ambiental es una señal»). **«A fondo» es un renglón de ligas** (`ob._fondo()`) y cada motor embebido lleva a su página con «Abrir esta herramienta en su propia página» (`ob.propia()`): ya no hay tarjetas grandes «en su página». **Hay un solo puente al Auditor, al pie, con dos botones** (`ob.puente(botones, ctx, propio)`): el botón de la página misma ya no va en el encabezado sino ahí (`'auditor_bloque': True`, que `pagina()` de `apartados.py` pone en la marca `<!--auditor-pie-->` del bloque; si falta, la generación se detiene), y **el botón del modo que toca cambia con lo que está a la vista** («Profundizar este tema en el Auditor · Modo X», `PUENTE_CTX` de cada módulo: por pestaña o por sub-vista). Una obra, un rescate o un proyecto con pregunta propia en el banco la lleva en su renglón (`PUENTE_OBRA` y `PUENTE_AMB`); **la que no la tiene se queda con el puente de su pestaña: no se inventa una**. **Toda liga de esos puentes lleva solo una pregunta del banco del Auditor (`ob.en_banco()` detiene la generación si no está), su modo y `&listo=1`: nunca un monto ni un dato de lo que el lector escribió.** La etiqueta de servicio sigue arriba. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 96 (13-12-2026): la barra lateral sin «Tu portafolio» en todo el sitio y el simulador del predial listo para la temporada** (encargo del autor; matiza las Rondas 26E, 71, 73 y 93). **Ninguna página lleva ya el desplegable «Tu portafolio» en la barra lateral** (`lado()` de `auditor_bento.py`; se quitaron `PORT`, `#avbPort` y su lista de `volver-auditor.js`): **no se vuelve a poner**. El portafolio se abre así: en el Auditor, la pestaña «Mi portafolio» del panel derecho (el marcador `#avbMiniPort` de la barra compacta la abre); en las demás páginas, el marcador y un renglón discreto «Mi portafolio» (`.avb-port-liga`) son ligas a `PORTAFOLIO` (`expedientes-investigacion.html#portafolio`, la tercera pestaña del Centro de Investigaciones), que funcionan sin JavaScript. «Guardar en mi portafolio» de cada página sigue igual. En `servicios.html` y en las Auditorías en imágenes cambió solo la carcasa y el sello. **`herramienta-calculadora-predial.html` dice a los buscadores lo que hace en la temporada del predial** (`meta()`, `_predial_desc()` y `FAQ_PRED` de `seo.py`): el título y la descripción llevan el año de las leyes integradas (`cc_predial.ANIO`) y los conteos de municipios y entidades contados de `MUNICIPIOS`, nunca escritos; **no se promete el predial del año que viene antes de cotejar su Ley de Ingresos** (la pregunta de la vigencia lo dice sin escribir un año), **ni un descuento o un recargo como regla general**: cada uno es de la ley de su municipio y se lee dentro de la calculadora. Las ocho preguntas frecuentes siguen siendo las mismas en la página y en su `FAQPage`. **La banda de cierre** (`cierre_predial()` de `seo.py`, `.cp-cierre`, antes de las preguntas frecuentes): dos botones al Auditor (`CIERRE_PRED`: modo, rótulo y pregunta del banco, con `&listo=1`; una pregunta que no esté en `preguntas_auditor.json` detiene la generación) y dos ligas (`CIERRE_LIGAS`: el Simulador Antilavado y la pestaña `#patrimonio` de la Estación Ciudadana; una página que no exista detiene la generación). **Sus tokens salen de `monetizacion.consumo()`, no dice «comprar» ni «pagar», y ninguna liga lleva un dato de lo que el lector escribió.** La banda vive solo en la página del predial, no dentro de la Estación. No se tocaron el dictamen, la entrada ni `supabase/` (solo su sello).

**Ronda 97 (13-12-2026): el chat sin marcos incrustados, el vocabulario «Herramientas», el artículo 17 completo, el compliance en humano y el buscador de artículos** (encargo del autor; matiza el §5 ter y las Rondas 55, 56, 57 y 58). **Ninguna respuesta del Auditor incrusta ya una herramienta en un marco** (`appHtml()` de `asistente.js`): la respuesta va limpia y abajo lleva una tarjeta (`.pa-app-liga`) con dos ligas, a la página propia de la herramienta (con lo que el lector trae en su dirección, como antes) y a su dimensión del Planisferio (`dim` de cada herramienta en `asistente.py`, de `traslado.dim_de()`; `D.dims`). **No se vuelve a montar un `iframe` ni un contenedor con barra propia dentro de `#paHilo`.** El marco queda solo donde el encargo lo dejó: en `servicios-respuesta.html` (la vista del panel de Servicios), sin «Verla completa» y con «Cerrar la herramienta»; el lector de archivos del Auditor y el marco de `servicios-revisa.html` no cambian. **De cara al lector se dice «herramienta», nunca «aplicación»** (el chat, sus saludos y la franja «N herramientas»); **el dictamen conserva sus textos**, porque no se toca. **La base antilavado cubre todas las fracciones del artículo 17 de la LFPIORPI**, cada dato con su cita cotejada palabra por palabra por `antilavado.py --prueba`: los umbrales que la ley escribe van en `umbrales`, con su `fraccion`; lo que la fracción define sin monto, en `reglas`. **El mapa único es `MAPA_17` de `pld_simulador.py`** (`mapa17()` se detiene si un dato con `fraccion` no está en el mapa o no coincide): de ahí sale el tema `sectores` del chat («¿cuáles son los sectores más vulnerables…?», en los cuatro modos), con las veces de la UMA de la ley y sus pesos como cuenta derivada. **«Vulnerable» se dice como lo dice la ley (Actividad Vulnerable): no es un ranking de riesgo, y la respuesta lo dice.** El simulador sigue calculando sus siete giros: lo demás se lee en el mapa, y el pendiente `otras-fracciones` queda por eso. **El compliance y los requisitos fiscales viven en `herramientas/fundamentos.py`** (`D.fun`, `charla.fundamento()`): explican en corto y citan artículo y fracción de la base; **ninguna obligación se escribe ahí sin su dato**. **El buscador de artículos** (`charla.articulo()`, que `respuesta()` prueba antes que nada): «¿qué dice el artículo N de…?» y «¿qué artículo fundamenta…?» contestan con la explicación en corto, la ley con su artículo y fracción, la cita textual de la base y la liga al documento oficial y a la herramienta. **El índice (`indice()`) se arma solo con los artículos que la base ya cita** (antilavado, fiscal, conservación, cumplimiento y el art. 386 del CPF); **un artículo que no esté se contesta «todavía no está cotejado», nunca de memoria**, y una ley nueva entra en `ALIAS` cuando su módulo ya la cita. **«¿Cuál es el fraude más visto?»** es el tema `frecuente` de `fraude.py`: los dos tipos que la ENVIPE mide por separado, sin mezclarlos con las carpetas del SESNSP; **las modalidades (clonación, llamadas, compras en línea) no están en un documento cotejado y van `pendiente`**. `fundamentos.py --prueba` corre en `revision.py`. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello): **el agente `auditor-ia` lee la misma base, pero su prueba y sus herramientas no cambiaron**.

**Ronda 98 (13-12-2026): el agente lector recomienda la página que toca, lee el artículo 17 completo y habla en humano** (encargo del autor; matiza las Rondas 42, 58 y 97). **El agente de `auditor-ia` tiene una quinta herramienta de solo lectura, `recomendar_herramienta`** (`_comun/agente.ts`): busca en un catálogo de Herramientas, portales insignia y Auditorías en imágenes con su expediente, cada una con su página propia, su dimensión del Planisferio y el modo del Auditor que le toca. **El catálogo no se edita a mano**: lo arma `herramientas/catalogo_agente.py` (los nombres y frases de `apartados.HERRAMIENTAS`, las puertas de `insp_estacion.PUERTAS`, los destinos de `traslado.INSIGNIA`, cada investigación de `auditorias.vinculo()`, la dimensión de `traslado.py` y el modo de `modos.py`) y lo escribe en `_comun/catalogo_herramientas.ts` cada vez que se genera el sitio; **una Herramienta, una puerta o una investigación nueva entra sola**, y `prueba_agente.py` detiene la revisión si el archivo no dice lo mismo que Python. Lo único escrito ahí es `COMO_SE_DICE`, las palabras para encontrar una puerta, que el lector nunca ve. **Recomendar no relaja el candado, lo aprieta**: el resultado de esa herramienta **no entra a la evidencia de las cifras** (el año del nombre de una página no respalda nada: una respuesta que lo escriba se descarta), no trae un solo dígito (`sinNumeros()`; los id del catálogo tampoco) ni repite el tema que escribió el modelo; **el modelo nunca escribe una liga**: devuelve id en `herramientas_recomendadas`, solo cuentan los que el catálogo le devolvió en esa consulta (tres como mucho) y la función los cambia por su página, su expediente y su dimensión (`recomendadasDe()`); la página los pinta como texto, en la tarjeta de las herramientas del chat (`iaRecomienda()` de `asistente.js`), y solo arma una liga si es una página de la plataforma. Recomendar no sustituye a la fuente: sin ficha ni dato leído, la respuesta sigue sin pasar. El Noticiero no la usa (sin catálogo en su contexto, no se ofrece). **`consultar_dato_antilavado` devuelve el mapa completo del artículo 17 cuando se le piden «los sectores» o «las Actividades Vulnerables»** (`pideMapa17()` y `mapa17Tx()`: todas las fracciones en el orden de la ley, con sus veces, sus pesos como cuenta auditada y el aviso de que «vulnerable» no es un ranking de riesgo), y cada dato dice su fracción. **Los temas de despacho que el chat contesta sin ficha (el compliance, los requisitos fiscales, la ley antilavado tema por tema y el fraude) llegan al agente como fichas propias** (`fundamentos.fichas_agente()`, en `AUDITOR_BASE.agente`, al final para no mover el número de ninguna: `fichasPublicadas()`): **el buscador de la página no las lee, así que ninguna respuesta del chat cambia**; un tema nuevo de esos módulos entra solo. **El tono**: las instrucciones piden hablar como una persona que sabe y quiere ayudar, decir por qué se afirma cada cosa (ley, artículo y fracción, documento) y decir con honestidad lo pendiente; `VOCES` afina cada modo (Ciudadano en corto y práctico; Inspector con artículo, fracción, requisito y sanción; Periodista con el cotejo y quién debe lo pendiente; Ambientalista con el costo y los proyectos con alerta) y **se dice siempre «Herramientas», nunca «aplicaciones»** (la prueba lo revisa en las instrucciones y en las dos funciones). No cambian `sinDocumento()`, el tope de tres rondas y tres llamadas, la anonimización ni lo que se guarda en `consultas_ia`; el aviso de privacidad (`#ia`) dice que la IA puede recomendar una página de un catálogo de la plataforma. **Integrar esta ronda despliega `auditor-ia`** (el flujo «Sube la base de datos»); no hay migración. No se tocaron el dictamen, la entrada, `servicios.html` ni las Auditorías en imágenes (solo su sello).

**Ronda 98B (13-12-2026): el portal de riesgo penal económico, fiscal y de compliance** (encargo del autor; matiza las Rondas 57, 87 y 97 y la décima dimensión del §0 quater). **La dimensión penal mira el riesgo penal económico de empresas, inversionistas, despachos y áreas de cumplimiento, sin nota roja**: su destino insignia es `penal-riesgo-economico.html` (`INSIGNIA['penal']`; `herramientas/penal_riesgo.py`), y «El fraude en números» sigue viva como puerta de las cifras (`OTRAS_PUERTAS` de `catalogo_agente.py`). Cinco pilares: la empresa como responsable penal (CNPP, arts. 421 y 422; CPF, art. 11 Bis), el lavado de dinero (CPF, art. 400 Bis; LFPIORPI, arts. 62 a 65), las facturas falsas y los delitos fiscales (CFF, arts. 113 Bis, 108 y 109), el fraude (CPF, arts. 386 y 388) y la corrupción en contratos públicos (CPF, arts. 214, 222, 222 bis y 223; LGRA, arts. 24, 25, 66 a 72 y 81). **Ninguna pena, multa, plazo ni artículo se escribe en el módulo**: todo sale de `docs/penal/riesgo-penal-economico.json`, que escribe `anclar_penal_riesgo.py` (a mano, con `pdftotext`) **recortando cada cita del PDF vigente de la Cámara de Diputados guardado con su huella en `investigaciones/leyes/`: una cita nunca se teclea**. `penal_riesgo.py --prueba` (corre en `revision.py`) vuelve a buscar cada cita palabra por palabra, comprueba que cada cantidad esté escrita con letra dentro de su propia cita y detiene la revisión si la página o el chat dicen un número de fuera. **Un dato nuevo entra en `anclar_penal_riesgo.py` con su artículo y su recorte, y se usa en un pilar, o la prueba se detiene.** Reglas de lectura que van siempre: **una pena se dice como el rango de la ley, nunca como pronóstico** (la fija un juez); **los días multa no se pasan a pesos**, y las penas del fraude, escritas en «veces el salario», tampoco (`penal-fraude-penas`, pendiente); **el compliance atenúa, no exime** (lo único que la ley federal escribe es la atenuación del art. 11 Bis por un órgano de control previo, y la política de integridad del art. 25 de la LGRA: nunca se dice que libra de una pena); **el catálogo del art. 11 Bis nombra al fraude con el artículo 388, no con el 386: se dice como está escrito, sin interpretarlo**; el peculado y el ejercicio ilícito de servicio público no están en ese catálogo; el catálogo de cada entidad federativa es `pendiente` (`penal-codigos-estatales`), y no se afirma cuántas empresas han sido procesadas (`penal-sentencias-personas-juridicas`). Estar en el listado del artículo 69-B sigue siendo una señal para revisar, y una acusación no es una condena. **En el chat son seis temas más de `D.fun`** (`penal_riesgo.temas()`, que `fundamentos.temas()` suma y que van antes que el compliance genérico en `ORDEN`): la empresa, las facturas falsas, la defraudación fiscal, el lavado, el cohecho y el peculado, y las faltas graves de particulares; cada uno con sus cifras clave, sus citas, lo que cambia el compliance y sus herramientas. **Un tema nuevo entra en `temas()`, `ORDEN`, `SI` y, si es pregunta frecuente, en `FAQ`**, con su pregunta en el banco. El buscador de artículos suma esas cinco leyes (`filas_indice()`; el CNPP y la LGRA entraron a `ALIAS`), y **si una pregunta nombra un artículo junto a un tema («la pena por lavado de dinero, art. 400 Bis») contesta el tema, no «ese artículo no está en la ley»** (`artResp()` cede si `funTema()` contesta). Los seis temas llegan solos al agente lector (`fichas_agente()`) y la página a su catálogo (`COMO_SE_DICE`). La página va sin emojis (`SIN_EMOJI`), con el molde de los simuladores (`sim-pag`; sus cajas en `penal-riesgo.css`, bajo `body.pr-pag`), las citas completas plegadas, su `FAQPage` (`seo.py`: las seis preguntas son del banco y su respuesta es su tema del chat, tal cual) y un puente al Auditor por pilar con `&listo=1`. **Sus ligas a herramientas de otra pestaña pasan por el Auditor, como toda liga del Planisferio** (§0 quinquies): no hubo excepción nueva en `DIRECTAS`. No es asesoría ni defensa penal, y lo dice. No se tocaron el dictamen, la entrada, `servicios.html` ni las Auditorías en imágenes (solo su sello); de `supabase/` cambió solo el catálogo generado del agente: **integrar esta ronda despliega `auditor-ia`**; no hay migración.

**Ronda 98C (13-12-2026): la barra lateral abierta mide 296 px** (encargo del autor; matiza las Rondas 26C y 73; **el celular, hasta 980 px, y la barra compacta de 72 px no cambian**). Donde las rondas anteriores dicen 268 px, léase 296 px. En `civico.css`, el ancho de `.avb-lado`, el `padding-left` de la página y el `left` de `.av-volver` (el ancho más 16 px) **se cambian juntos**. **La barra abierta reserva siempre el canal de su barra de desplazamiento** (`scrollbar-gutter: stable`), para que nada brinque ni se encime al desplegar «Cómo clasificamos los datos»; la compacta lo deja en `auto`, porque sus íconos no caben con el canal reservado. Un bloque nuevo de la cabecera de la barra (`.avb-lado-cab`) debe caber en 296 px menos ese canal.

**Ronda 99 (13-12-2026): el Canal de WhatsApp encendido y «Copiar para Canal de WhatsApp» en la Redacción** (encargo del autor; matiza las Rondas 50 y 72). `CANAL_WHATSAPP` de `apartados.py` ya trae la liga del canal del autor: «Seguir Canal de WhatsApp» sale en el encabezado del Noticiero, en el banner de Comunidad y al pie de cada Auditoría en imágenes (en ellas cambió solo ese botón y el sello). **En la hoja «Redacción» del panel, la nota publicada y el borrador que ya pasa el candado de cifras llevan «Copiar para Canal de WhatsApp»** (`paraWa()` y `mensajeWa()` de `acceso-paginas.js`): el mensaje se arma **solo con lo ya guardado de la nota** (el titular en negritas, su resumen o, si falta, lo que dicen los documentos, y «Pendiente: sin documento en la base» cuando no está verificada), nunca con lo que está a medio editar, y cierra con la liga pública del Noticiero (`NOTICIERO_WA` de `acceso.py` con `apartados.SITIO`, en `data-nt-sitio`; la publicada, con su ancla `#nota-<slug>`). **La plataforma no envía nada a WhatsApp: solo copia al portapapeles, y quien lo pega es la administración**; un borrador copiado avisa que falta publicarlo. Un campo más en ese mensaje sale de la nota guardada, nunca escrito en el guion. No se tocaron el dictamen (solo su sello), la entrada, `servicios.html` ni `supabase/`.

**Ronda 99B (14-12-2026): la nota «Al momento» del «bono navideño» de los diputados** (encargo del autor; matiza la Ronda 74). `diputados_bono_diciembre()` de `notas_diciembre.py` coteja lo que circula contra el Manual de remuneraciones 2026 de la Cámara, el Anexo 23.3.4 del PEF 2026 y la Constitución (arts. 52, 66 y 127), guardados como texto con su huella y sus citas (`_dip_txt()`; la Constitución, en `investigaciones/noticias/cpeum-arts-52-66-127.txt`). **La dieta, el aguinaldo y el impuesto que cubre la Cámara se leen de la base y cada cifra se comprueba en el texto de su documento** (`_dip_base()`); el número de curules sale del art. 52. **Lo que circuló vive en constantes (`BONO_DIP`, `DIC_PRENSA_MIL`, `DIC_RED_MIL`, `COSTO_RED_MILL`) y va rotulado como cifra de prensa, nunca como dato**: una cuenta sobre una cifra de prensa se dice así. **Una suma que mezcla remuneración, apoyos y un bono no se repite como «un bono»**, y el costo total se coteja contra la cifra por persona multiplicada por las curules. **Lo que un documento no dice también se comprueba**: `M_AUSENTES` detiene la generación si el Manual llega a nombrar los monederos, los vales o los apoyos, y el anexo debe seguir trayendo en cero las percepciones extraordinarias. El bono extra va `pendiente` (falta el acuerdo y el contrato), **sin decir que es ilegal**; los apoyos de asistencia legislativa y atención ciudadana no están en el Manual y su monto no se toma de la prensa ni de un registro sin estado. **A la empresa de los monederos no se le nombra** (§2 bis), tampoco en los titulares de la hemeroteca. Con el Manual y el anexo del año nuevo, la nota se vuelve a cotejar. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 99C (16-12-2026): el Noticiero, fusionado, con el Verificador al frente** (decisión del autor; matiza las Rondas 21, 33 y 53 y el §5 bis; sigue el diario sobre papel). **El cabezal de todo el Noticiero tiene tres destinos** (`CABEZAL_NAV` de `noticias.py`): Portada e investigaciones, Verifica y da seguimiento (que también marca Seguimiento, `CABEZAL_DE`) y Archivo y Mi portafolio (el Centro de Investigaciones). **En la portada hay un solo botón al Auditor, el del cabezal** (su pregunta, del banco, va en `PREGUNTA` de `modos.py`), y un solo «Seguir Canal de WhatsApp»: **no se vuelve a poner otro botón «Pregúntale al Auditor» en la investigación destacada ni en el colofón de la portada**. **Arriba de todo va la banda del Verificador** (`prime()`): lleva a `noticias-verifica.html#verifica` y ofrece el modo Periodista con las preguntas de `PRIME`, que deben estar en el banco y llevan `&listo=1`. **Las Auditorías en imágenes son el cuerpo de investigaciones del diario, no un suplemento** (`_galeria()`): cada una con su miniatura ligera (`_mini()`; si falta, la generación se detiene), su liga directa, su expediente y «Guardar en mi portafolio» (`auditorias.guarda()`); el conteo se cuenta, y **van sin fecha, porque ninguna está cotejada** (Ronda 71). El rotador alterna las verificaciones con las últimas investigaciones del catálogo (`ROTADOR_INV`). **Las secciones van en dos bloques** (`BLOQUES`: «Verifica y da seguimiento» y «Archivo e investigaciones»): **una sección nueva de `SECCIONES` necesita ahí su renglón**, o la generación se detiene; los id `pestana-ir-<sección>` y las ligas son los de `tablero()`. **Garantías cívicas y Periodismo en riesgo ya no son tarjetas ni destinos del cabezal: son ligas discretas del colofón** (`COLOFON_LIGAS`, en toda página del Noticiero); sus páginas no cambian. **La cuarta excepción de `DIRECTAS`**: del Noticiero al Centro de Investigaciones y a «Mi portafolio» (`expedientes-investigacion.html`, con `data-directa="seo"`); **la liga al expediente de cada investigación sigue pasando por el chat**. Ninguna página cambió de nombre ni se borró, y ninguna cifra se movió. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Ronda 99D (16-12-2026): el Noticiero sin doble barra, «Nueva auditoría» y la Oleada 1 de Auditorías en imágenes** (decisión del autor; matiza las Rondas 53, 61, 87, 91 y 99C y el §5 bis). **Toda investigación grande es una «Auditoría en imágenes» con su expediente**: de cara al lector se dice «Nueva auditoría» (el botón de «Mi portafolio» del Auditor y del Centro), nunca «Nueva investigación». **La portada del Noticiero lleva, bajo la banda del Verificador, solo dos bloques** (`portada()` de `noticias.py`): «Al momento · Verificaciones recientes» (`ultimas()`: una lista limpia de las notas «Al momento», cada una a su página propia) y «Auditorías en imágenes · Expedientes abiertos» (`_galeria()`, con el filtro en 3 vías de la plataforma, `filtro3()`: por modo, por tema y por palabra). **Ya no hay investigación destacada, foto de portada ni rotador, y no se vuelven a poner**; donde las rondas anteriores los nombran, ya no aplica. **El modo principal de cada investigación vive en `MODO_PRINCIPAL` de `auditorias.py`** (lo dice el autor) o, si no está ahí, en el de su canal (`MODO_CANAL`, lectura nuestra): `modo_de()`. **«Verifica» y «Seguimiento» comparten una sola barra de dos vistas** (`VISTAS` y `.nt-vistas`: «Verificador de notas» y «Seguimiento y puntos ciegos»), sin emojis; **la barra `nt-barra` de siete pestañas se quitó y no vuelve**. Cada sección dice su vista (`data-nt-vista`): las de una vista se ven juntas, y la que no está en una (hemeroteca, cómo trabajamos, réplica y postura) se abre sola, por su ancla, desde las ligas discretas del colofón (`COLOFON_LIGAS`); **la mesa de redacción queda como herramienta interna, sin liga pública**. **Réplica y postura vive ahora en `noticias-verifica.html#replica` y los puntos ciegos, en `noticias-seguimiento.html#puntos-ciegos`**: un ancla vieja se manda sola a su página (`mudadas()` y `noticias.js`). **`noticias-auditavision.html` sigue viva por sus ligas viejas y por los buscadores, pero ninguna liga pública del Noticiero lleva a ella** (`SIN_LIGA`): una nota «Al momento» se abre en su página propia (`ligaCol()` de `columnas.js`), que ya no lleva el botón «La nota completa». **Punto ciego dicho al autor**: las columnas de opinión y los cotejos de «Verificado» solo viven en ese formato; hoy se llega a ellos por el Auditor y los buscadores, y mudarlos a página propia es otra ronda. **La Oleada 1** suma seis investigaciones armadas con la base (`auditorias_base.py`; 38 en total): `riesgo-penal-compliance` (las penas son el rango de la ley, el compliance atenúa y no exime, y estar en la lista 69-B es una señal), `congreso-remuneraciones` (lo que circuló va rotulado y `pendiente`; el bono no se dice ilegal), `poder-judicial-cuentas` (**de los fideicomisos solo consta lo de la Suprema Corte; lo demás es `pendiente`**, y el dinero por asunto no es lo que cuesta un juicio), `semaforo-deuda-estados` (los límites se leen de los Acuerdos; el color lo da Hacienda y el rango es nuestro), `impuesto-predial-mexico` (los conteos se cuentan de `MUNICIPIOS`; un descuento o un recargo es de la ley de su municipio) y `obras-alerta-ambiental` (solo el gasto público se suma; una alerta es una señal, y **la base no trae concesiones: el proyecto privado es un comodato**). **La dimensión judicial ya tiene su banda** (`DIM_AUDITORIAS`). No se tocaron el dictamen, la entrada, `servicios.html` ni `supabase/` (solo su sello y, en las 32 Auditorías anteriores, su pie unificado).

**Ronda 99E (16-12-2026): el Auditor más limpio, el Planisferio con el Modo Ambientalista como eje, Seguimiento en píldoras y la Oleada 2 de Auditorías en imágenes** (encargo del autor; matiza las Rondas 45, 48, 65, 78, 99C y 99D). **Principio editorial del autor: el Noticiero se vincula al Modo Periodista y el Planisferio al Modo Ambientalista, eje rector** («si no hay medio ambiente, no hay cómo se desenvuelva todo lo demás»). **En el Auditor ya no se pinta «¿Quiénes somos?»** (`#avbQuienes` queda oculto en la página solo para que `abrirPresentacion()` de `apartados.js` lea su texto, que sigue siendo `acceso.QUIENES_ENTRADA`): lo abre el logo, en escritorio y en celular; **no se vuelve a poner el recuadro**. **Las preguntas sugeridas viven en un solo bloque, dentro de la caja y bajo su título** (`_ideas()` de `auditor_bento.py`, `#avbIdeas`): el renglón «Ideas para preguntar» lleva la pregunta que rota (`#avbRota`, de `acceso.PREGUNTAS_ENTRADA` y `CHIPS`) y, al tocarlo, despliega las cuatro del modo; con la lista abierta o con una plática, la que rota se oculta. **En el Inspector el bloque ya no desaparece: queda solo la pregunta que rota** (`avb-ideas-solo`), porque sus ideas siguen sin existir. **No se vuelve a poner una lista de preguntas arriba y otra abajo de la caja.** **El botón «Pregúntale al Auditor» de `planisferio.html` abre el Modo Ambientalista** (`MODO_FIJO` de `modos.py`: una página que deba abrir un modo distinto al de su clasificación entra ahí, con su pregunta del banco en `PREGUNTA`), y el botón flotante de las páginas `planisferio*.html` también (`volver-auditor.js`). **La dimensión ambiental va primero y rotulada «Eje rector»** (`EJE` de `planisferio.py`); las diez dimensiones, sus lentes y sus cifras no cambian, y ninguna se abre sola. **`noticias-seguimiento.html` enseña una sección a la vez** (píldoras `.nt-pils` de `noticias.py`; `activa()` de `noticias.js`): casos abiertos, puntos ciegos, promesas y agenda; un ancla de adentro (`#puntos-ciegos`, `#promesa-<id>`, `#ciego-<id>`) abre su sección, y sin JavaScript se ven todas. **Una sección nueva de una vista sale sola como píldora.** **La Oleada 2** suma seis investigaciones armadas con la base (`auditorias_base.py`; 44 en total): `elecciones-2027-dinero` (**el presupuesto del INE no es «lo que cuesta la democracia» ni se compara un año con otro sin decir qué elecciones hubo; el financiamiento de los partidos se dice con su regla constitucional y su monto va `pendiente` hasta archivar el acuerdo del INE**), `programas-sociales-2027` (**lo gastado, lo aprobado y lo propuesto son tres cuentas que no se mezclan; los padrones van `pendiente`**), `nomina-aguinaldo-isr` (la tarifa y el subsidio de la base fiscal; **cada cuenta es `derivado` y no es el recibo de nadie**; el cero del salario mínimo se dice con la frase de la Calculadora Cívica, nunca «exento»), `agua-sequia-estados` (**«sin disponibilidad» no es «sobreexplotado» ni «sequía»: el Monitor de Sequía no está en la base y va `pendiente`**), `pemex-cfe-erario` (lo aprobado y lo estimado, sin sumarlo al resto del gasto; **la deuda financiera de la CFE va `pendiente`**) y `multas-recargos-fiscales-2027` (los cuatro cotejos fiscales de «Verificado» y las reglas con su artículo: **lo que circuló va rotulado como lo que circuló; una multa es el rango de la ley; si esos cotejos dejan de ser cuatro, la generación se detiene**). **Nada de 2027 se adelanta**: el Presupuesto de Egresos sigue como proyecto mientras `pef27()` no tenga decreto (el día que lo tenga, `auditorias_base.pendientes()` detiene la generación para volver a leer estas entradas), y la UMA, la RMF y el salario mínimo del año nuevo siguen con su pendiente. **Los pendientes que estas entradas agregan al Registro viven en `auditorias_base.pendientes()`** (lo lee `pendientes.recolectar()`): un pendiente nuevo de una Auditoría armada con la base entra ahí, con su responsable y su liga oficial ya comprobada. **Una pregunta del banco que una entrada cite pasa por `_banco()`**, que detiene la generación si no está. No se tocaron el dictamen, la entrada, `servicios.html` ni `supabase/` (solo su sello, el catálogo generado del agente y su prueba: **integrar esta ronda despliega `auditor-ia`**; no hay migración); en las 38 Auditorías anteriores cambió solo su pie unificado.

**Ronda 99E-bis (16-12-2026): el panel derecho del Auditor mide hasta 372 px** (encargo del autor; matiza las Rondas 24, 44 y 98C; **el celular, hasta 980 px, no cambia**). Desde 1100 px la columna de la Mesa de Trabajo (`#avbMesa`) va de 316 a 372 px según el ancho de la ventana (`clamp(316px, 26vw, 372px)` en la rejilla de `.avb`, en `auditor-bento.css`), para que el centro no se apriete en pantallas justas; de 981 a 1099 px su cajón mide 372 px. Donde las rondas anteriores dicen 360 px para ese cajón, léase 372 px.

**Ronda 99F (16-12-2026): el Planisferio limpio, con el derecho ambiental como eje también en cada entidad, y la Biblioteca con su portada editorial** (encargo del autor; matiza las Rondas 31, 43, 48B, 52, 68, 87 y 99E y el §0 quater). **Principio del autor: la dimensión ambiental es el eje rector habilitante** («sin un ambiente sano garantizado por el derecho ambiental, no pueden ejercerse ni sostenerse las demás ramas del derecho ni las finanzas públicas»). **Cada `planisferio-dim-<id>.html` enseña arriba solo tres bloques** (`paginas_dim()` de `traslado.py`): el destino insignia, las Auditorías en imágenes de la dimensión (cada una con su expediente y su número, `exn` de `auditorias.vinculo()`: nunca escrito) y «Explorar esta dimensión por estado» (el mapa en `planisferio.html?d=<id>`); **las páginas de consulta siguen vivas, pero plegadas al pie en un solo `<details>` cerrado, «Archivo de consulta detallada · N páginas»** (el conteo se cuenta de lo que se lista; `#archivo` lo abre, `apartados.js`). **No se vuelven a volcar esas páginas como tarjetas sueltas**, y una dimensión sin investigaciones se queda sin el segundo bloque. «Todo lo de esta dimensión» del mapa (`todo_dim()` de `planisferio.py`) lleva a esos mismos bloques. **En los 32 portales, el tema ambiental va primero y rotulado «Eje rector · Derecho ambiental»** (`TEMAS`, `EJE_ROTULO` y `nav_ent()` de `planisferio.py`; `TEMAS` de `planisferio.js` debe decir el mismo orden): el portal enseña sus temas en una rejilla limpia y **cada `planisferio-<ent>-<tema>.html` lleva arriba una barra compacta para cambiar de tema en un clic, sin emojis** (el trazo de su dimensión, `DIM_TRAZO`, o `TEMA_TRAZO`); **la rejilla de once tarjetas al pie se quitó y no vuelve. Un tema nuevo necesita su nombre corto en `TEMA_CORTO`**, o la generación se detiene. **El vínculo al estado de resultados del Gobierno y al estado de cuenta de la entidad va solo en los temas que hablan de dinero** (`CTX_FINANCIERAS`: presupuestos, deuda e inversión); en los demás queda su Contexto dimensional (matiza la decisión del 04-11-2026). **La Biblioteca lleva la portada editorial de la sala de lectura** (`BIB_FOTO`, la copia ligera, y `BIB_FOTO_ORIGEN`, la ilustración del autor, cada una con su huella: si una cambia, la generación se detiene; el foróptero no se borra), bajo un velo más denso a la izquierda, donde va el título (en celular, parejo). **La portada recupera un buscador rápido, arriba de las cuatro puertas** (`bib_busca_portada()`: un formulario que lleva a `biblioteca-terminos.html?q=`, sin JavaScript; al lado, el Marco Legal Hacendario y el buscador de artículos del Auditor con una pregunta del banco, `BIB_ARTICULO`, y `&listo=1`); la barra A–Z sigue solo en la página de los términos. **«Historia del dinero público»** (`BIB_HISTORIA` y `bib_historia()`): las piezas de la sección Historia de `columnas.js` tienen su casa en la Biblioteca; **solo sus ids**: el título se lee de `columnas.js`, y como viven en una página del Noticiero, su liga pasa sola por el Auditor. La banda del Centro dice «Auditorías en imágenes y expedientes». Ninguna cifra, lente ni página cambió de nombre. No se tocaron el dictamen, la entrada, `servicios.html`, las Auditorías en imágenes ni `supabase/` (solo su sello).

**Decisión del autor, 02-11-2026.** El menú (`MENU` de `apartados.py` y su
copia a mano en `index.html`) queda: **Auditor** (antes «Auditor Virtual»),
**Servicios** (segunda desde el 21-11-2026, pedido del autor), **Planisferio**, **Comunidad** (con la Enciclopedia como cuarta tarjeta, tras
Ágora, Garantías y Donaciones) y **Noticiero** (antes «Noticias»); **Servicios** es `servicios.html`, que fue módulo del Modo Inspector. **Desde el 21-11-2026 su portada va como una página de producto** (rediseño del autor con getfinos.com de referencia: «muy esquematizado, muy concreto»): una idea por sección y en este orden: portada, **la base al día** (sube antes de «Cómo funciona» desde el 21-11-2026, pedido del autor; la imagen del autor va de fondo del recuadro de la portada, del lado donde estaba el ejemplo de la empresa y sus hallazgos, `sv-hero-foto`, desde el 21-11-2026), cómo funciona (tres pasos: elige tu servicio, la revisión y tu dictamen, y pedir más solo si hace falta; **sin caja de preguntas ni botón «Elige tu servicio» desde el 22-11-2026**), **los servicios: qué necesitas, lo nuevo y cómo operan** (fusionadas el 21-11-2026, pedido del autor: una pestaña por familia y cada servicio con su cobro y sus novedades, `sv_servicios_y_nuevo()`; **desde el 22-11-2026 la tarjeta no dice «Nuevo» ni esconde sus novedades en un desplegable** (decisión del autor): sus vínculos van a la vista, en una lista corta (`sv_vinculos()`), y la página de cada servicio tampoco pone el chip «Nuevo» en sus tarjetas; **sin botones**: el nombre del servicio y cada novedad son ligas a la respuesta completa del Inspector, `resp_liga()` de `servicios_fichas.py`; **el Inspector de cada servicio vive en su propia página** (pedido del autor, 22-11-2026: «cada vínculo nos va a dirigir… a una página autónoma independiente dentro de la plataforma donde va a estar nuestro inspector»): `servicios-revisa.html?s=<id>` (`revisa_liga()` de `servicios_fichas.py`; **nunca `?servicio=`, que es de la cotización**), con el recuadro de `sv_mostrador()` y `sv-mostrador.js`; el nombre de cada servicio, su «Revísalo con el Inspector», cada novedad (`&q=&abre=`) y cada consecuencia de «Lo que arriesgas» llevan ahí, con el servicio ya elegido y que se puede cambiar; `#revisa-<id>` de `servicios.html` se manda solo allá; **el documento que se descarga es el dictamen**; pide lo que cada servicio recibe (`SV_ENTRADA`: **un servicio nuevo necesita ahí su renglón**, con ejemplos que el chat contesta y sin personas físicas, o la generación se detiene), abre la aplicación del servicio para los archivos (se leen en el navegador, nada se sube) y contesta ahí mismo con la respuesta completa en vista «De un vistazo» (`servicios-respuesta.html?vista=1`, `vistazoHtml()` de `asistente.js`: la respuesta en corto, lo que encontró cada capítulo de «La revisión completa», el dictamen a un toque y lo demás desplegable; mismos datos, nada nuevo a la huella); **«Cómo operan» y «Compara los servicios de…» se quitaron el 22-11-2026** (el autor: «ya quedó superado»): las páginas de `SV_PAGINAS` siguen vivas, sin tablero en la portada), **lo que arriesgas si no revisas** (`SV_CONSECUENCIAS`: cada consecuencia con su artículo, su cita textual y la huella de su ley; **nunca un monto de multa** y nunca se dice que revisar libra de nada) y **las preguntas frecuentes, completas** (`PREGUNTAS`, las mismas de `servicios-preguntas.html`; desde el 21-11-2026 «¿Cuánto cuesta?» y «¿Es seguro?» dejaron de ser secciones y son preguntas: **una duda nueva va como pregunta, no como sección**). **No se repite una sección**: el catálogo completo vive en su página. Desde el 11-11-2026 va en cuatro familias (`LINEAS` de `apartados.py`), cada servicio con su forma de cobro en `COBRO` (**nunca un monto sin pilotos**), y sus argumentos y cuentas viven en `servicios-por-que.html`: **un servicio nuevo necesita su renglón en `COBRO`**, o la generación se detiene. **Cada servicio tiene su página** (`servicio-<id>.html`, 18-11-2026) **y su ficha en `FICHAS` de `herramientas/servicios_fichas.py`**: lo que la plataforma ya hace gratis, sus preguntas al Auditor, su fundamento en la Biblioteca del Erario (términos del Diccionario y fichas de Referencias, tal como están en la base) y en la Enciclopedia, y sus palabras para el chat (`srv_<id>`). **Un servicio nuevo sin ficha, o una ficha con una liga, un término o una referencia que no existan, detienen la generación**; **una herramienta nueva de la plataforma entra a la ficha del servicio que la aprovecha** (etiqueta «Nuevo»), y así llega al tablero y al chat; desde el 21-11-2026 «Lo nuevo» de `servicios.html` va dentro de «¿Qué necesitas?», por familia y por servicio (`sv_servicios_y_nuevo()`), y cada página de servicio la trae en su sección `#nuevo`. **Los Servicios operan para quien tiene un código de acceso vigente** (decisión del autor, 19-11-2026): lo manda `SERVICIOS_OPERAN` de `apartados.py`, que cambia todos los avisos a la vez, y `servicios.js` no envía la solicitud sin pase vigente; **el servidor lo revisa también** (`SERVICIOS_CON_CODIGO` de `supabase/functions/recibir-formulario`, con `pase_hasta`): si los dos no dicen lo mismo, la generación se detiene. En el chat, la respuesta de cada servicio dice quién puede pedirlo y cada modo le suma su capa (`svCapa()` de `asistente.js`, con lo que agrega `herramientas/asistente_servicios.py`): **ninguna capa da montos ni dice que un servicio mide lo que no mide**. Las familias y los perfiles se ven por pestañas (`data-sv-tabs` de `servicios.js`; **un perfil nuevo necesita su nombre corto en `PERFILES_CORTO`**), y el argumento de fraude y lavado vive en `RIESGOS` (`#riesgo`): **nunca dice que la plataforma evita el fraude ni que cumple por el cliente**. Desde el 12-11-2026 `servicios.html` es un **tablero de tarjetas**: cada sección vive en su página (`SV_PAGINAS` de `apartados.py`) y las ligas viejas a sus anclas se mandan solas allá (`SV_ANCLAS`); **una sección nueva de Servicios es una tarjeta con su página, no un desglose en el tablero**. **Toda tarjeta de Servicios sale de `sv_card()`** (19-11-2026: una sola tarjeta, `.sv-card`), y la de un servicio lleva sus cuatro puertas (`sv_acciones()`: el servicio, el Auditor, su dictamen con «servicio de <nombre>» y su cotización) y sus aplicaciones (`sv_apps()`); el dictamen cierra con el servicio que toca (`svDicHtml()`), y la cotización monta la pregunta en el chat con la aplicación principal del servicio (`sv_monta()`): **nunca un monto, y nada de eso entra a la huella**. **Los simuladores son servicios** (20-11-2026, familia `simuladores`: `simulacion` y `escenarios`; el simulador laboral, `cc_laboral.py`, cita la LFT renglón por renglón y **nunca se dice como asesoría ni como convenio**; los salarios vencidos y el reparto de utilidades van aparte del total, como escenario, y en el apartado B solo sale lo que la LFTSE ya da: lo demás lo fija el laudo; el contrato eventual y la plataforma digital siguen su fracción del art. 50, y lo que la ley no dice claro va «en espera», sin sumarse): la cuenta la hace el simulador, con su artículo; **un simulador nuevo entra a la ficha del servicio que lo aprovecha**, y el encargo nunca se dice como declaración ni un escenario como pronóstico. **La cotización se llena con opciones a un toque** (pedido del autor, 16-11-2026): el servicio, el ámbito, el periodo, el plazo y el uso son botones (`.sv-ops` de `servicios.js`), y cada servicio trae ejemplos de tema y pregunta que se tocan y se cambian (`SV_EJEMPLOS` de `apartados.py`: **un servicio nuevo necesita ahí sus ejemplos**, sin cifras ni nombres, o la generación se detiene); todo campo sigue siendo libre. Ningún
archivo cambió de nombre. Las páginas de Números, Datos y Aprende marcan
Comunidad (`ENCICLO_MARCAN`) y sus migas empiezan «Comunidad › Enciclopedia».
Donde §0 y §5 bis dicen «pestaña Enciclopedia» o «Noticias», léase así.

- **El Planisferio es la segunda herramienta en funcionalidad**, después del
  Auditor: un mapa grande de México por **dimensiones** (`DIMENSIONES` de
  `herramientas/planisferio.py`): financiera, deuda, inversión, ambiental,
  legislativa y judicial. Toca una entidad y lleva a su **portal**
  (`planisferio-<clave>.html`, clave sin acentos: `mex`), con sus municipios.
  **El portal va por tarjetas** (decisión del autor, 04-11-2026): arriba solo el mapa de sus
  municipios y sus municipios uno por uno; cada tema vive en su página,
  `planisferio-<clave>-<tema>.html` (`TEMAS` y `subpagina()` de `planisferio.py`, con su copia en
  `planisferio.js`). **Un tema nuevo del portal necesita su renglón en `TEMAS`**, o la generación se
  detiene; una liga a un tema apunta a su página, nunca a `#tema` del portal.
- **La página del mapa va por pestañas y cajones** (decisión del autor, 03-11-2026:
  «hay mucho contenido de narración»). Las dimensiones son una tira de pestañas;
  lo que cada una pinta («📏 Cómo leer esta dimensión») y sus puntos ciegos («👁️ Lo
  que este mapa no dice») abren en la ventana lateral (`button[data-cajon]` de
  `apartados.js`), y en la página solo queda una línea. **Una dimensión nueva que se
  pinte necesita su texto en `leer` de `pagina_mapa()`**, o la generación se detiene.
  Cada contador trae «Ver su desglose» y abajo va «La cuenta completa», que es
  `numeros_tres()` de la Enciclopedia (la misma función, nunca una copia). Junto a
  ella van «💰 Cuánto dinero es» (`presupuesto_modulos.cuanto()`) y «🧾 Los 16
  orígenes del ingreso» (`numeros_renglones(..., lleno=True)`: ya contabilizados,
  porque en el Planisferio no corre `numeros.js`).
  **El mapa es lo principal** (rediseño del autor, 03-11-2026): la página es una sola
  sección, sin «En esta página»; tras la entrada vienen las dimensiones y su mapa.
  Los contadores, «Cuánto dinero es» y «Los 16 orígenes» fueron integrados debajo del
  mapa en la dimensión financiera hasta el 16-11-2026; **desde ese día viven en su página**,
  `planisferio-dinero.html` (`DINERO` de `planisferio.py`; pedido del autor: «que quede como una
  tarjeta… que nos dirija a una nueva página»), y en el Planisferio queda su tarjeta (`.pl-dinero`),
  arriba de «Juega con el mapa». **Lo financiero nuevo va a esa página, no bajo el mapa.** Las 32
  entidades abren en la ventana lateral con el botón «📍 Las 32 entidades».
  **El mapa es el protagonista** (reestructura del autor, 04-11-2026: «lo que le llama al
  usuario a jugar con él»): encabezado con la foto del paisaje y la persona en sombra
  (`planisferio-paisaje.webp`, en su sentido original, con su versión `-movil`), «cómo se juega» en
  tres pasos, las nueve dimensiones como mosaico de color (`--dim` de `planisferio.css`)
  y el mapa en su tablero (`#plTablero`), que toma el color, el nombre y la descripción de
  la dimensión; «Para leerla bien» (los cajones) va al pie del tablero y lo financiero en
  tres pestañas (`.pl-hoja-b`). **Una dimensión nueva necesita su color en `planisferio.css`**,
  o su mosaico sale azul. Se reordenó; no se quitó contenido.
- **El tablero ordena y recuerda** (11-11-2026): cada lente trae su orden (`rank()` de `planisferio.js`: las cinco
  cifras más altas y las cinco más bajas, y el lugar de la entidad en su ficha), **que nunca se dice como
  calificación** y se esconde si hay empate en el corte; la dirección guarda la vista (`?d=&l=&e=`); hay buscador de
  estado, y el pie lleva a Servicios (`#plPuente`: una franja de venta con su botón, y el servicio también en la ficha
  de la entidad elegida, `.pl-ficha-serv`; **nunca un monto**). El encabezado es bajo para que el mapa suba. Nada de eso agrega cifras.
- **La ficha va esquematizada y las lentes, por tema** (reestructura del autor, 16-11-2026: «muestra mucha información
  que no es tan fácil de comprender»). Al tocar una entidad, la ficha abre con la cifra de la lente y su lugar entre las 32
  (`esquema()` y `tira()` de `planisferio.js`), sigue con cada tema en un acordeón (abre solo el de la lente) y cierra con sus
  puertas; **una fila que es lente (`dt[data-l]`) se toca y el mapa cambia a ella**. Las dimensiones con muchas lentes las
  ordenan por tema (`TEMAS_LENTES` de `planisferio.py`): **una lente nueva de esas dimensiones necesita ahí su tema**, o la
  generación se detiene. La advertencia general de una dimensión lleva `pl-ficha-gen` para quedar siempre a la vista. Nada de eso agrega cifras.
- **El Planisferio es la matriz de los mapas** (pedido del autor, 04-11-2026: «las cuestiones que
  tienen que ver con los mapas quedan vinculadas con el planisferio… va a ser nuestra matriz, que se
  vincula y se alimenta al mismo tiempo con la información de la Enciclopedia»). Cada lente del mapa de
  la Enciclopedia (`numeros-mapa-del-gasto-federalizado.html`) que ya se pinta en el Planisferio dice en
  `PLANISFERIO` de `territorio_modulos.py` en qué dimensión y lente vive allá; ese mapa lleva ahí con
  «Ábrelo en el Planisferio» (y cada ficha, a su portal), y `matriz()` de `planisferio.py` detiene la
  generación si una apunta a una dimensión o lente que no existe. **En el chat, los mapas que viven en el
  Planisferio salen en un solo renglón** («Ver en el Planisferio», con las otras dimensiones al lado:
  `lineaPl()` de `asistente.js`, con el `pl` que escribe `asistente_recursos.py`), nunca como tarjetas
  sueltas que repiten el mismo mapa, y «el mapa de…» se abre allá. **Una lente nueva del mapa de la
  Enciclopedia con par en el Planisferio necesita su renglón en `PLANISFERIO`.**
  «No cuadra» y «Obras con alerta ambiental» viven además en el Planisferio como lentes `cua`
  (financiera) y `obr` (ambiental), con la misma cuenta y el mismo texto (`cuadre_obras()`,
  `QUE_CUADRE`, `QUE_OBRAS` de `territorio_modulos.py`), y el mapa ambiental de megaobras tiene su
  par en `OTROS_MAPAS`. El chat reconoce por su archivo y su `?l=` cualquier tarjeta que lleve a un
  mapa con par (`conPl()`), aunque la haya armado otra respuesta.
  La página de presupuestos de cada portal trae «No cuadra» como cuarto piso, con la misma cuenta.
  La administración pública va en **gris pizarra** (`#4a5a6a`, elegido por el autor el 04-11-2026).
- **No trae datos propios:** ordena en el territorio lo que la Enciclopedia
  ya cotejó (`AUDIT_DB`, `municipios-efipem.js`). Una cifra nueva entra
  primero a su módulo de la Enciclopedia y de ahí la lee el Planisferio.
- **Por entregas.** Primera (02-11-2026): la dimensión financiera, los tres
  presupuestos de cada entidad (lo que baja de la Federación, lo que cobra el
  estado, lo que ingresan sus municipios) y los contadores de la Enciclopedia
  (ritmo por segundo = cifra anual ÷ 31,536,000 s, `derivado`). Las demás
  dimensiones salen «Próximamente» y llevan a donde ya viven; un enlace roto
  detiene la generación.
- **El mapa de los municipios de las 32 entidades** (03-11-2026: Jalisco
  primero y, el mismo día, las otras 31; 2,478 municipios y alcaldías). Sus
  límites salen del **Marco Geoestadístico 2024 del INEGI**: `herramientas/integrar_mg_municipios.py <ent>_<nombre>.zip` (se
  corre a mano con `pyshp`) escribe `docs/geo/mg2024-mun-<cve>.json`, con la
  huella SHA-256 del archivo de origen, y `planisferio.py` lo pinta en el
  portal (`#mapa-municipios`) si existe. **Si sus claves no coinciden con las
  del padrón municipal, la generación se detiene** (salvo las claves 990 y
  más, «No especificado», que no son territorio). La simplificación baja de
  400 m a 80 m en las entidades chicas. Las alcaldías de la Ciudad de México
  van en gris, porque no rinden cuenta municipal. La página repite el aviso
  del INEGI: esos límites son geoestadísticos, no la fuente oficial de la
  división político-administrativa. El chat lleva ahí con
  `planisferio.html?e=JAL&m=1` (renglón `mapa-mun` de `RECURSOS`).
- **La deuda, segunda dimensión pintada** (03-11-2026). Cada dimensión de
  `DIMENSIONES` dice si se pinta, y sus lentes viven en `LENTES` con su
  `dim` y su formato. La deuda lee del Sistema de Alertas (`deuda`,
  `deudaIld`, `deudaSd`, `deudaOcp`, `ildMdp` de `DB.estados`, que escribe
  `integrar_expedientes.py`); **el mapa colorea por cifra, no por semáforo**,
  porque el semáforo junta en verde a estados muy distintos, y lo dice. Lo
  que no se mide por ley va en gris como «no se mide», no como pendiente. Se
  abre con `planisferio.html?d=deuda` y cada portal la trae en `#deuda`.
  **La de los municipios** (03-11-2026) sale de su propia cuenta al INEGI
  (`municipios-deuda.js`, que escribe `herramientas/anclar_deuda_municipios.py`):
  **lo que pagaron y pidieron prestado en el año, nunca lo que deben** (el saldo es
  del Sistema de Alertas y sigue pendiente), los ADEFAS no se dicen como crédito y
  el capítulo «Financiamiento» del INEGI no se dice como deuda nueva: casi todo es
  «Déficit», su renglón de cuadre.
  **A quién le debe** (17-11-2026, pedido del autor: «las deudas»): el Registro Público Único de Hacienda, crédito por
  crédito (`herramientas/anclar_rpu.py <registro_deuda.xlsx>` → `assets/auditor/data/deuda-rpu.js`, con huella; el servidor pide el
  intermedio YR1 en `--cacert`). Va en la página de deuda de cada portal (cuarto piso) y en el chat (`deudaRpu()` de `asistente.js`:
  «¿a quién le debe Nuevo León?», «¿cuánto le deben a Banobras?»). **Cada crédito es oficial y las sumas, derivado; su saldo (corte
  trimestral) no se suma ni se compara con el del Sistema de Alertas; en una emisión bursátil el acreedor anotado es el fiduciario, una APP
  no es préstamo de banco y «refinanciamiento sin autorización» no quiere decir ilegal (LDF, art. 23).** Un acreedor que no sea
  institución ni empresa detiene el script (§2 bis).
- **La inversión, tercera dimensión pintada** (03-11-2026). Lee `invPub`,
  `invInfra` y `egr2024` de `DB.estados` (los escribe
  `herramientas/anclar_egresos_entidades.py` desde la estadística estatal del
  INEGI, con su tabla dentro del script y `--csv` para cotejarla contra el
  archivo) y lo que dejó la ASF. **La obra directa y lo que pasa a los
  organismos de obra nunca se suman**: con eso también se paga nómina. Se
  abre con `planisferio.html?d=inversion` y cada portal la trae en
  `#inversion`; en la Enciclopedia son las lentes `inv` e `invt` del mapa del
  gasto federalizado. **La de cada municipio vive en su propio archivo**
  (`municipios-inversion.js`, que escribe
  `herramientas/anclar_inversion_municipios.py <zip municipal del INEGI>`),
  nunca como columna nueva del padrón, que se lee por posición; si no trae a
  los mismos municipios con cuenta que el padrón, la generación se detiene.
  El «egreso total» del INEGI incluye lo que quedó en caja: se dice «de cada
  $100 de su egreso», no «de lo que gastó».
- **La legislativa, cuarta dimensión pintada** (03-11-2026). Los 32 congresos
  locales: lo que gastó cada uno en 2024 (CNPLE 2025), cuántos lo integran, el
  gasto por curul y el gasto frente al egreso del estado. Todo sale de
  `congresos_estados()` de `asistente_legislativo.py`, que leen el Planisferio,
  la Enciclopedia y el chat. **El tope del 0.70 % (art. 116, fr. II) se dice como
  referencia, nunca como incumplimiento** mientras se compare gasto de 2024 contra
  el egreso del INEGI: la prueba es el presupuesto aprobado del congreso contra el
  presupuesto de egresos del estado. El gasto por curul no es lo que gana nadie.
  Se abre con `planisferio.html?d=legislativa` y cada portal la trae en
  `#legislativa`; en el chat, `congLocal()` va antes que las Cámaras federales.
- **La judicial, quinta dimensión pintada** (03-11-2026). Los 32 poderes judiciales
  de los estados: lo que ejerció cada uno en 2024 junto a lo que le entró y lo que
  concluyó en primera instancia, el dinero por asunto concluido, las causas penales
  pendientes y sus personas juzgadoras (CNIJF-E 2025). Todo sale de
  `judiciales_estados()` de `gestion_judicial.py`, que leen el Planisferio y el chat.
  **«Concluyó de cada 100» no es el rezago y el dinero por asunto no es lo que cuesta
  un juicio**: se dice junto a la cifra. Se abre con `planisferio.html?d=judicial` y
  cada portal la trae en `#judicial`; en el chat, `judLocal()` va antes que la ficha
  del estado.
- **La ambiental, sexta dimensión pintada** (03-11-2026). Empieza por los recursos
  no renovables: las siete refinerías de PEMEX, el crudo que procesa cada una
  (Segundo Informe) y el valor que ganó o perdió en los libros de PEMEX. Todo sale
  de `herramientas/recursos_naturales.py`, que es además la metodología del
  capítulo 6 del libro del autor (`docs/libro/derecho-economico/`): **el libro es
  guía de temas, no fuente**, y cada regla se coteja contra la ley vigente, porque
  describe el marco de 1993-1994. **Una entidad sin refinería va en gris como «sin
  refinería», nunca como «sin problema»**, y el deterioro se dice como estimación
  contable, no como dinero que salió de la caja. Se abre con
  `planisferio.html?d=ambiental` y cada portal la trae en `#ambiental`; en el chat,
  los temas `rn_*` van en `mapaResp()`, antes que las megaobras. **Las concesiones
  mineras** (03-11-2026) salen del cuadro por entidad de la Dirección General de Minas
  (`MINAS`, con su total: si no cuadra, se detiene) y **una concesión no se dice como mina
  trabajando ni como irregularidad**; la capacidad de cada refinería, del Anuario
  Estadístico de PEMEX. `&l=` abre el mapa en una lente.
  **El agua del subsuelo** (03-11-2026) sale del Acuerdo de disponibilidad de los 653
  acuíferos de la CONAGUA (DOF 09-11-2023), copiado a un CSV con huella: `acuiferos()` recalcula
  las sumas de cada entidad y se detiene si no cuadran. **La disponibilidad se dice como el agua
  que aún se puede concesionar, nunca como el agua que queda, y «sin disponibilidad» no se dice
  «sobreexplotado»**: son dos mediciones distintas de la CONAGUA.
  **Los incendios forestales** (03-11-2026) salen del cierre estadístico anual de la CONAFOR
  (`INC25`, `INC24`, con huella; si las filas no suman el cierre, se detiene). **La superficie afectada
  no se dice como bosque perdido**: casi toda es pasto y matorral. **La superficie forestal** (03-11-2026) sale del
  «Estado que guarda el sector forestal en México 2023» de la CONAFOR (`SF`, con huella; si una fila o una columna
  no cuadran, se detiene): **«forestal» no se dice como «bosque»** (incluye el matorral), y lo que el fuego tocó
  frente a ella es una proporción con años distintos, nunca la parte que se perdió.
  **La pesca y la acuacultura** (03-11-2026) salen de las series del Anuario Estadístico de Acuacultura y Pesca de la
  CONAPESCA (`PESCA`, con huella; si una fila o una columna no cuadran, se detiene): **lo registrado se dice como lo declarado
  en los avisos de arribo y de cosecha, nunca como todo lo pescado ni como salud de la especie**, y una entidad sin registro va
  en gris como «no registró», no como «sin pesca». Si el Anuario se contradice entre cuadros, se dice y se toman sus series.
- **La salud pública, séptima dimensión pintada** (03-11-2026, pedido del autor: «sería
  IMSS e ISSSTE»). Del **IMSS**, su Memoria Estadística 2025 por OOAD; del **ISSSTE**, el
  registro «Recursos en Salud Sectorial» de la DGIS (Secretaría de Salud), porque su anuario
  no responde. `herramientas/anclar_salud_estados.py <Excel de la Memoria> <ZIP de la DGIS>`
  escribe `docs/salud/imss-issste-estados-2025.json` con las huellas; si las OOAD no suman el
  total de su cuadro o la DGIS no trae los establecimientos de su nota de cierre, se detiene.
  `salud_estados()` de `gestion_salud.py` lo leen el Planisferio, la Enciclopedia (tema
  `estados`) y el chat (`salEdo()`, antes que las columnas). **Las dos fuentes no se mezclan**
  (desde 2025 el IMSS de la DGIS incluye el antiguo IMSS-Bienestar programa), **los hospitales
  de alta especialidad se cuentan donde están** y lo que el ISSSTE no publica por estado
  (derechohabientes, consultas, cirugías) sigue con su ficha. Se abre con
  `planisferio.html?d=salud` y cada portal la trae en `#salud`.
- **La administración pública, octava dimensión pintada** (03-11-2026, pedido del autor: «qué funciones tiene… sus auditorías… en los tres niveles»). El gobierno que ejecuta: la federal, las 32 estatales y las municipales. Todo sale de `herramientas/administracion_publica.py`, con los censos de gobierno del INEGI (CNGF-E 2025 y CNGMD 2025, con huella; si una tabla no suma el total que el reporte dice en su texto, se detiene) y la Matriz de la ASF que ya está en la base. Lo leen la Enciclopedia (Datos › Administración pública), el Planisferio (`?d=administracion`, `#administracion` en cada portal) y el chat (`D.apu`, `apuEdo()` antes que las columnas). **Lo del censo se dice como lo que cada gobierno reportó, nunca como auditoría**, y el personal de dos estados no se compara sin decir que el censo no dice qué organismos incluyó cada uno; **la adjudicación directa cuenta contratos, no pesos, y no se dice como irregularidad**; y lo que dejó la ASF es solo del dinero federal.
- **La social, novena dimensión pintada** (04-11-2026). La pobreza de cada estado, de las
  infografías del INEGI, Pobreza multidimensional 2024 (`anclar_pobreza_estados.py` →
  `docs/social/pobreza-entidades-2024.json`, con huellas; si moderada + extrema no da la pobreza
  publicada o los 32 no suman el país, se detiene), y las aportaciones 2026 por persona en pobreza.
  Todo sale de `herramientas/dimension_social.py`, que leen el Planisferio (`?d=social`, `#social`) y
  el chat (`socEdo()`). **La pobreza no se dice como calificación de un gobierno, y las aportaciones
  por persona en pobreza no son lo que le llega a cada persona.**
  **Su gente** (04-11-2026, pedido del autor tras revisar mapasdemexico.com.mx, que es guía de temas y
  nunca fuente): la población de cada municipio del **Censo de Población y Vivienda 2020** del INEGI
  (ITER), en su propio archivo, `municipios-poblacion.js` (`window.AUDIT_MUN_POB`), que escribe
  `herramientas/anclar_poblacion_municipios.py <iter_00_cpv2020_csv.zip>` con su huella; si los
  municipios no suman su estado o los estados el país, se detiene. La leen la dimensión social (lente
  `soT` de cada estado y el piso «Su gente, municipio por municipio» de cada portal, `_gente_portal()`),
  el mapa de municipios (lentes `pob` e `iph`) y el chat (`MET_MUN` de `asistente-charla.js`). **Hay tres
  poblaciones y no se mezclan** (Censo 2020, la de la medición de la pobreza 2024 y la proyección del
  CONAPO), **el ingreso por habitante mezcla 2024 con 2020 y se dice así**, y los nueve municipios
  creados después del Censo van como «no existía en el Censo 2020», nunca en cero. El sitio del INEGI no
  manda su certificado intermedio; `en.www.inegi.org.mx` sirve los mismos archivos con conexión verificada.
- **La penal, décima dimensión pintada** (07-11-2026, pedido del autor: «una dimensión de penal»).
  La ENVIPE 2026 del INEGI por entidad (datos de 2025): la tasa de fraude por cada 100 mil habitantes
  y la cifra oculta, del texto de cada ficha estatal (`anclar_envipe_estados.py` →
  `docs/seguridad/envipe-2026-entidades.json`, con huellas; se corre a mano con `pdftotext`). Todo sale
  de `herramientas/dimension_penal.py` (`?d=penal`, `#penal` y su página en cada portal). **Más fraude
  registrado no se dice como peor gobierno** (lo cometen particulares y es una encuesta en los hogares),
  y **la cifra oculta no se dice como la eficacia de la fiscalía**. Las cinco entidades cuya ficha da
  la tasa de fraude solo en gráfica (Chiapas, Guerrero, Estado de México, Oaxaca y Puebla) **nunca se leen
  a ojo**: desde el 07-11-2026 su tasa sale del tabulado básico del INEGI, cuadro 1.13 (con su huella), y el
  script se detiene si el cuadro no da lo mismo que las otras 27 fichas y que el país (8,290). Cada entidad
  dice de dónde salió su tasa (`fraude_de`); si una ENVIPE nueva deja alguna sin ella, vuelve a gris con
  su pendiente (`penal-fraude-graficas`). **Las carpetas por fraude del SESNSP** (07-11-2026, pedido del autor)
  salen de sus datos abiertos estatales (`anclar_sesnsp_fraude.py <ZIP>` → `docs/seguridad/sesnsp-fraude-estatal.json`,
  con huella; el ZIP se baja de su SharePoint, `sspcgob-my.sharepoint.com`), y van como lentes `pnN` (oficial) y
  `pnC` (por cada 100 mil, derivado, con la población del CONAPO a mitad de 2026) y en «El fraude en números».
  **Una carpeta no se dice como una víctima ni como un fraude, más carpetas no se dice como más fraude, y las
  carpetas no se restan de la ENVIPE**: la proporción del país (carpetas por cada 100 fraudes estimados, cuadro
  1.20 del tabulado) es derivada y no es «la cifra oculta del fraude». Cuando el SESNSP publique otro corte, se
  vuelve a correr el script con el ZIP nuevo.
- **Cada dimensión va vinculada al Contexto dimensional y al estado de resultados** (04-11-2026,
  pedido del autor). `CONTEXTO` de `dimension_social.py` dice qué página del Contexto dimensional mira
  cada dimensión a nivel federal: **una dimensión nueva necesita ahí su renglón**, o la generación se
  detiene. El mapa, cada portal y cada ficha llevan además el estado de resultados del Gobierno y el
  estado de cuenta del estado; el Contexto dimensional y el estado de resultados llevan de vuelta.
- **Las leyes del dinero en los tres niveles** (03-11-2026,
  `herramientas/leyes_niveles.py`, página `marco-legal-tres-niveles.html`):
  cuál ley rige, quién la aprueba y dónde se publica, federal, estatal y
  municipal. **No copia leyes ni pone una liga que no respondió al cotejo**:
  una dirección sin verificar va con su nombre y «liga por cotejar». Las
  fechas federales salen del índice de la Cámara de Diputados; si una ley se
  reforma, se cambia su renglón en `FEDERALES`. Cada portal del Planisferio
  la lee en `#leyes` y en «Las reglas de su deuda». El chat la abre con
  `leyNivel()` de `asistente.js` antes que la ficha del estado.
- **Vive en el Auditor:** «Ver en el Planisferio» es un renglón de
  `RECURSOS` (`asistente_recursos.py`, con `?e=` para abrir el mapa con la
  entidad elegida) y «planisferio» cuenta como pedir un mapa (`TIPOS_REC` de
  `asistente.js`). Una dimensión nueva que se pinte necesita su pregunta en
  `preguntas_auditor.json`.

### 0 quinquies. Todo pasa por el Auditor

**Dos chats, reflejo uno del otro** (decisión del autor, 21-11-2026: «crear dos chats… ambos se
alimentan de lo mismo… aquí únicamente va a ser todo el modo Inspector»). El chat del Auditor
(`herramienta-inspector-pregunta.html`) trabaja en **tres modos**: Periodista, Ciudadano y
Ambientalista. **El modo Inspector, con todas sus aplicaciones, vive en Servicios**: `servicios-inspector.html`
(`asistente.pagina(..., solo='inspector')`, `data-solo` en la página). Los dos cargan el mismo
`asistente.js` y la misma base: **el modo cambia la forma, nunca los datos**. El de Servicios **contesta en
corto** (`corto()` y `accionesSv()`), y la respuesta completa abre en su propia página,
`servicios-respuesta.html?q=…` (`armaRespuesta()`): la respuesta, la revisión del Inspector, su aplicación,
el expediente, el servicio que toca, las demás partes de la plataforma (Planisferio, Enciclopedia…) y, al
final, **«Generar dictamen»**. Como el dictamen, esa página vuelve a contestar con la base: nada viaja en el
enlace. Toda liga de Servicios a un chat va al Inspector de Servicios (`chat_liga()`, `por_auditor(...,
origen='Servicios')`), y una liga vieja al Auditor con `?modo=inspector` se muda sola allá. Entre los dos
chats, la remisión de modo es una liga al otro, con la misma pregunta (`remiteHtml()`). Cada chat guarda su
plática aparte (`av-chat` y `av-chat-sv`).

**Decisión del autor, 19-11-2026, y es el pilar de la plataforma:** «el chat se alimenta y
vincula de todas las pestañas y tarjetas y subtarjetas dentro de ellas, pero entre pestañas no se
vinculan: todo es a través del Auditor», y «las aplicaciones del chat se convierten en servicios».
La Enciclopedia es el respaldo de la base de datos, ordenada en tarjetas; **la puerta es el chat**:
respuesta rápida, «Generar dictamen», «Saber más» (la página a fondo) y el servicio que toca.

- **La plataforma es una estrella.** El Auditor (`herramienta-inspector-pregunta.html` y el
  dictamen) es el centro; Planisferio, Comunidad (con la Enciclopedia), Noticiero y Servicios son
  puntas. Dentro de una pestaña las páginas se ligan entre sí; **una liga a otra pestaña pasa por el
  chat**: `herramienta-inspector-pregunta.html?q=<pregunta>&modo=<modo>&abre=<página>`
  (`servicios_fichas.por_auditor()`). El chat contesta con esa página o abre la aplicación en su
  marco (`abre()` de `asistente.js`), y el dictamen lleva el mismo `&abre=`.
- **Las aplicaciones del chat son servicios, y lo que revisan ya va en la respuesta** (el autor,
  22-11-2026: «en el mismo dictamen le resolvemos todo lo que tiene nuestra base de datos… ya ni
  siquiera tiene que cotizar»). Si una respuesta lleva a una página que un servicio aprovecha (su
  `hace` en `FICHAS` de `servicios_fichas.py`), abajo sale «✅ Ya revisamos esto por ti» (`resueltoHtml()`
  de `asistente.js`, que lee `srv` de la base: `mapa_chat()`), y el encargo queda solo para lo que la base
  no hace sola, con la solicitud ya llena (`pideLiga()`: servicio, tema y pregunta). **Con un RFC de
  persona moral, una empresa o un grupo, la respuesta completa y el dictamen traen «La revisión completa»**
  (`integral()`): las listas del SAT, Sancionados, la OFAC y la ONU, sus contratos de ComprasMX y su grupo,
  aunque se haya preguntado solo una parte; son las mismas respuestas del chat, y en el dictamen sus cifras
  y fuentes **entran a la huella**. **Nunca un monto de servicio, y nunca una persona física.**
- **Las cuatro pestañas ya están mudadas** (19-11-2026: Servicios, y el mismo día, a pedido del
  autor, «todas las demás pestañas al chat»). `pagina()` de `apartados.py` pasa cada página de
  Planisferio, Comunidad, Noticiero y Servicios por `por_auditor_html()`: una liga nueva a otra
  pestaña se muda sola, con el modo del servicio o el de la página a la que va (`modos.py`). Las
  ligas que arma el navegador (la ficha del Planisferio) las muda al tocarlas `volver-auditor.js`,
  con la misma regla. La pestaña de cada página sale de su nombre (`pestana_de()`); si una página
  marca otra, va en `EXCEPCIONES` (y en `EXC` de `volver-auditor.js`) o la revisión se detiene.
- **Ni una liga directa entre pestañas.** `herramientas/vinculos_auditor.py` (corre en `revision.py`)
  las cuenta, sin la cabecera, el menú, las migas, el cajón «Cuéntanos lo que viste» ni el pie: **si
  aparece una, la revisión se detiene**. La portada (`index.html`) no es pestaña y liga a todas.
- **Cada liga `abre=` del sitio se prueba** en `prueba_auditor.py` (587 al 19-11-2026): la página debe
  existir y el chat debe abrirla. Una página sin ficha propia (un mapa, un tablero) se abre igual, sin cifras.
- **La Enciclopedia es el espejo de la base de datos** (el autor, 19-11-2026): de ahí toma el
  Auditor y lo desarrolla. **Lo que el Planisferio enseña abre en páginas del propio Planisferio**
  («que se abran en su propia página automatizada… no dentro de la enciclopedia»): sus portales y
  sus temas (`TEMAS` de `planisferio.py`) y, para lo que antes mandaba a la Enciclopedia (las fuentes,
  el estado de cuenta y de resultados de cada estado, el Contexto dimensional, las leyes en sus tres
  niveles, los Datos de cada dimensión), **sus páginas propias** `planisferio-ficha-<página>.html`
  (`herramientas/planisferio_espejo.py`). `a_espejo()` cambia cada liga del Planisferio a la Comunidad
  por la de su página propia y `generar()` la escribe al final, desde la página ya generada de la
  Enciclopedia: **la misma página, nunca una copia a mano ni una cifra distinta**, marcada Planisferio,
  con sus migas, el aviso «Lo ves desde el Planisferio» y su canónica en la original (`sitemap.py` no la
  lista y el chat no la indexa: contesta con la original). Dentro, a otra página propia va directo y a
  otra pestaña, por el Auditor. **Nadie la edita**: una nueva sale sola cuando el Planisferio liga a otra
  página de la Enciclopedia, y la que ya no se pide se borra. `planisferio.js` liga a ellas por su nombre
  (si liga a una que ninguna página pide, la generación se detiene), y `volver-auditor.js` deja en su
  página propia la liga que una aplicación reflejada arma a sí misma.
- **El índice general cuelga del Auditor** (el autor, 19-11-2026: «se va a integrar nuestro índice
  general… y todo esto queda vinculado con nuestro auditor»). `indice.html` marca la pestaña Auditor
  (con el Registro de pendientes y la base al día, que cuelgan de él: `EXCEPCIONES`), lleva a todas
  las pestañas, Planisferio y Servicios incluidos, y el chat lo abre con «el índice», «¿qué tiene la
  plataforma?» o «mapa del sitio» (`INDICE_RE` de `asistente.js`) y con su botón «🗂️ Índice general».
- **La página automatizada de tus respuestas** (el autor, 19-11-2026: «la página… automatizada de las respuestas o de los servicios a los
  problemas, peticiones, solicitudes de lo que hayan hecho los usuarios»). `mis-respuestas.html` (pestaña Auditor; `herramientas/mis_respuestas.py`
  y `mis-respuestas.js`). El chat anota cada pregunta que contesta **solo en el navegador** (`av-caso`, hasta 60; `caso()` de `asistente.js`):
  la pregunta, la fecha, el modo, la respuesta en corto (el texto que ya dio), «Saber más», el enlace de su dictamen y los servicios de `srv`
  para su página; lo que no supo contestar queda como solicitud y se pide como investigación (servicio `expediente`). La página lo junta con
  los dictámenes (`av-dics`) y Mi Auditavisión (`av-mia`), ordena los servicios de más a menos preguntas que los piden y llena la cotización
  con esas preguntas (`?servicio=&tema=&pregunta=`). **Nada sale del navegador, nunca un monto, no es un documento oficial**; se imprime, se
  descarga en texto y se borra ahí. El chat la abre con «mis respuestas» o «mi caso» (`MIS_RE`) y con su botón «📋 Tus respuestas». **Un
  dato nuevo que el chat guarde en el navegador necesita su renglón en `_AV_NAVEGADOR` del aviso de privacidad.**

### 0 bis. Una sola plataforma: la Enciclopedia antigua se retiró

**Decisión del autor, 24-10-2026.** Antes había dos «Enciclopedias». La
**plataforma antigua** (`enciclopedia.html`, de 9 pestañas, con su propio
`assets/css`, `assets/js` y `assets/data`) se fusionó con Auditavisión: lo que
servía ya vivía aquí con su fuente, y lo demás se depuró. Se retiró del sitio
y del repositorio; su dirección redirige a la pestaña, y el código queda en el
historial (último commit que la trae: `490233d`) por si un día se retoma.

| Ahora | Archivo |
|---|---|
| **La Enciclopedia** = la pestaña de Auditavisión (Números, Datos y Aprende) | `enciclopedia-auditavision.html` y las páginas de sus tres tarjetas |
| `enciclopedia.html` | Solo redirige a la pestaña (`REDIRECCIONES` de `apartados.py`) |

Si se rescata algo de la antigua, se trata como dato nuevo: se coteja contra
el documento oficial (§2) y entra a su página de Auditavisión y al bot
(§5 ter). La antigua nunca es fuente de cifras.

### 0 ter. Los pilares: el periodista virtual del gasto público

**Decisión del autor, 26-10-2026.** Auditavisión es el periodista virtual que
sigue el gasto público. Sus doce pilares están dichos al lector en
`pilares.html` (`PILARES_LISTA` de `herramientas/apartados.py`) y valen para
todo cambio: que la verdad sea incómoda no la vuelve falsa; evidencia con
folio; contrapeso, no propaganda (las mismas reglas para todos los gobiernos);
se reconoce a quienes hacen periodismo, pero su nota es punto de partida, no
fuente de cifras; lo que falta se señala con nombre; que se entienda de un
vistazo; el ambiente también es gasto público; y el caso no se olvida (cada
columna de Verificamos trae «Lo que sigue» y se puede seguir: al cambiar su
`actualizado`, quien la sigue ve el aviso). Un pilar nuevo se agrega ahí.

**La base de datos es el pilar de transparencia** (decisión del autor,
03-11-2026: «la construcción de nuestra base de datos debe convertirse en ese
pilar de transparencia», tras «no podemos contar o confiar con la plataforma de
transparencia»). Es el duodécimo pilar, y la página lo explica en seis pasos
(`BASE_PASOS` de `apartados.py`, sección `#base` de `pilares.html`). **Ninguna
cifra se apoya en una respuesta a una solicitud de acceso** (la Plataforma
Nacional de Transparencia, sin órgano autónomo desde la Ley General de
Transparencia, DOF 20-03-2025): solo entra lo que la dependencia publica para
todos, con la huella SHA-256 del archivo, su cuadre (si no cuadra, se detiene),
su chip y su enlace. **Un pendiente no se resuelve proponiendo una solicitud**:
su enlace es el portal donde la dependencia debía publicarlo, y si no lo
publica, se queda con su nombre. Lo que diga una solicitud ajena, si alguna vez
llega, es punto de partida, como una nota de prensa.

**Competimos siendo el mejor auditor, no el más rápido** (decisión del autor,
01-11-2026: «podríamos ser considerados competidores de todos estos medios
informativos, pero debemos ser los mejores, y eso consiste en armar una buena
base de datos»). Es el segundo pilar. Los medios dan la noticia; Auditavisión
la coteja, la cruza con su base y no la olvida. Lo «privilegiado» es lo que ya
es público pero está enterrado en documentos que casi nadie cruza: **nunca una
filtración, un dato personal ni un rumor**. Se construye en entregas:

1. **El detector de puntos ciegos** (hecho, 01-11-2026): lo que las notas
   suelen esconder, en reglas (`REGLAS` de `herramientas/puntos_ciegos.py`)
   que el verificador de notas y el chat («¿es cierto que…?») aplican solos
   (`ciegos()` de `verificador.js`). Se explican al lector en
   `noticias-verifica.html#puntos-ciegos`. **Un punto ciego no califica la
   nota ni entra al veredicto**: es una pregunta que conviene hacer, y se
   encuentra por las palabras. Cada regla nace de una nota «Al momento» y la
   cita en `de`; **cuando una nota nueva enseñe un punto ciego nuevo, se
   agrega su regla y su caso en `prueba_puntos_ciegos.py`** (corre en
   `revision.py`). Las expresiones valen igual en Python y en JavaScript: sin
   lookbehind ni grupos con nombre.
2. **La memoria de promesas** (hecha, 01-11-2026): cada cifra que anuncia un
   gobierno, con su fecha, seguida por promesa → Presupuesto → Cuenta Pública
   → ASF, para ver cuándo cambia o nunca llega (`PROMESAS` de
   `herramientas/promesas.py`; se lee en `noticias-seguimiento.html#promesas` y
   el chat la contesta con `D.prom`). **Ninguna cifra se escribe ahí**: se lee
   del módulo que ya la coteja, y si cambia allá la generación se detiene. Una
   promesa es «oficial» porque consta que se dijo, no porque se gastó; una
   etapa sin documento es «pendiente» con su ficha (`pendientes()`), y la que
   todavía no toca dice su fecha legal. **Una nota «Al momento» que anuncie
   una cifra de gasto agrega su promesa ahí**, con su pregunta de prueba.
   **Una nota pegada se lee, no se empata** (07-11-2026): `lectura()` de
   `asistente-charla.js` (y `promHtml()` del verificador) dice lo que afirma,
   si ya la cotejamos, qué promesa toca y cuánto de lo prometido trae, en qué
   etapa va, sus puntos ciegos y lo que sigue. Un ejemplo que pase el autor
   entra con su texto tal cual a `preguntas_auditor.json`.
3. **Abrir la red** (del autor): los portales de `docs/RED-PENDIENTE.md`.

---

## 1. Se trabaja en la rama, `main` es la versión entregada

**Todo el trabajo se hace en la rama `claude/funny-turing-imtm54`.**
**`main` es su espejo y se actualiza sola** (decisión del autor, 19-11-2026: «solo quiero
modificar uno y que se actualice [el otro]»): el flujo «Espejo de main»
(`.github/workflows/espejo-main.yml`) la adelanta a la rama en cada envío, al terminar cada flujo
programado, cada día y a mano, solo por avance directo. **Nunca se escribe directo en `main`**: si
alguien lo hace, el flujo se detiene sin pisar nada, y se arregla integrando `main` en la rama. Para
ver si están iguales: `git rev-list --count origin/main..origin/claude/funny-turing-imtm54` (0 = iguales).

```bash
git clone --branch claude/funny-turing-imtm54 \
  https://github.com/uzoraproductos-arch/a.git
cd a
```

El ciclo, sin excepciones:

```bash
git pull origin claude/funny-turing-imtm54   # ANTES de empezar
# ...cambios...
git add -A && git commit -m "Describe el cambio"
git push origin claude/funny-turing-imtm54   # AL TERMINAR, aunque quede a medias
```

Un commit imperfecto vale más que un avance perdido: si se cae la sesión o se
acaban los créditos, lo único que se pierde es lo que no se empujó.

**Nunca empujes a `main` a mano**: la iguala el flujo «Espejo de main».

**Hay una sola plataforma** (§0 bis). La Enciclopedia antigua
(`enciclopedia.html` con `assets/css`, `assets/js` y `assets/data`) se retiró
el 24-10-2026; `enciclopedia.html` solo redirige a la pestaña Enciclopedia.
Todo el código vive en `assets/auditor/`, y las fotografías en `assets/img/`.

Para saber si una copia está al día:

```bash
git fetch origin && git status
# "up to date with 'origin/claude/funny-turing-imtm54'" = esta copia es la buena
```

**Excepción: rediseño de legibilidad (`docs/ux/PLAN.md`).** Las fases con
cambio visible se trabajan en ramas cortas (`ux/fase-1a`, `ux/fase-1b`…).
Se rebasan cada día sobre `claude/funny-turing-imtm54`, se revisan en una
vista previa y se integran solo con visto bueno del autor. GitHub Pages
publica desde `claude/funny-turing-imtm54`: lo que llega ahí es público.

---

## 2. Regla editorial, por encima de cualquier otra

Esto es una plataforma de fiscalización del gasto público:
**un dato inventado la desacredita entera.**

- Toda cifra debe poder rastrearse a una fuente oficial: DOF, SHCP,
  Transparencia Presupuestaria, ASF, Banxico, INEGI, CONASAMI, INE, SCJN,
  Gaceta Parlamentaria.
- Si un dato no se puede verificar, **se etiqueta como pendiente**, con el
  chip `pendiente`. Nunca se estima, nunca se rellena, nunca se redondea a
  ojo de buen cubero La única aproximación permitida es el rango
  derivado de cotas oficiales (ver más abajo).
- Los estados de un dato son tres: `oficial` (tomado de su documento),
  `derivado` (calculado a partir de datos oficiales, con la operación dicha)
  y `pendiente`. La función `chipEstado(estado)` los pinta. El recuadro de
  `derivado` se lee **«auditada»** (decisión del autor, 09-11-2026,
  confirmada el 11-11-2026: ese día dijo «calculada» por unas horas y el
  autor pidió regresarla): la clave interna y la clase `.est-derivado` no
  cambian.
- Las estructuras derogadas se marcan con su vigencia en lugar de borrarse.
- **Un `pendiente` dice por qué y señala a quién** (decisión del autor,
  09-10-2026). No basta con «no hay documento oficial»: casi siempre falta
  porque la dependencia obligada no lo ha transparentado, y eso se dice con
  su nombre. Ejemplo: «Ni el SAT ni Hacienda han publicado cuánto se evade:
  falta de transparencia de esas dependencias». Solo se nombra a la
  dependencia que de verdad debía publicarlo. Si la falta es de la
  plataforma (el documento existe y aún no lo integramos) o el dato es
  histórico sin dependencia que responda, se dice así, sin culpar a nadie:
  atribuir una omisión que no se puede sostener también es un dato
  inventado.

- **Todo pendiente da la cara** (decisión del autor, 10-10-2026). Además de
  su chip y su porqué, lleva el **enlace oficial donde debería estar** el
  dato y queda en el **Registro de pendientes** (`pendientes.html`, lo
  genera `herramientas/pendientes.py`). Ahí se anota qué falta, por qué
  falta, a quién le toca publicarlo y en qué páginas aparece. Toda
  etiqueta «pendiente» de la plataforma lleva a ese registro al hacerle
  clic, y con `data-pend="<id>"` lleva directo a su ficha. Un registro de
  la base con estado `pendiente` necesita `motivo` y `url`. Si no los
  trae, `pendientes.py` detiene la generación, y `inventario.py` reporta
  como roto cualquier `data-pend` que no tenga ficha.

- **Cuando solo hay aproximación, se da un rango: mínimo, máximo y punto
  medio** (decisión del autor, 10-10-2026). Si la cifra exacta no está
  publicada pero sí se puede acotar, no se escribe «~$380» con chip
  `pendiente`: se escribe «entre X y Y; punto medio Z» con chip
  `derivado`. Condiciones, sin excepción:
  - **El mínimo y el máximo salen cada uno de un documento oficial** (o se
    calculan a partir de cifras oficiales), y cada cota lleva su fuente.
    Una cota que no se puede sostener no es cota: si falta una, el dato
    sigue `pendiente`.
  - **El punto medio es la media aritmética:** Z = (X + Y) ÷ 2. Se dice la
    operación, como todo `derivado`.
  - **Se dice de qué está hecho el rango**, por ejemplo «mínimo con el
    subsidio PEF 2024 ÷ pasajeros AFAC 2024; máximo con el subsidio PEF
    2025 ÷ pasajeros AFAC 2024».
  - **La cifra exacta sigue debiéndose:** el rango no la sustituye, así que
    su ficha del Registro de pendientes se queda, con la nota de que ya
    hay un rango derivado y de quién debe la cifra exacta.

Si te piden una cifra que no puedes sostener, dilo y déjala pendiente. Es la
respuesta correcta en este proyecto.

### 2 bis. Prensa, personas privadas y derecho de réplica

**Bloque 4 del plan v2, 27-10-2026.** Cotejado contra la Ley Reglamentaria del
artículo 6o. constitucional en materia del Derecho de Réplica (DOF 04-11-2015,
última reforma DOF 14-11-2025). Lo explica al lector `derecho-de-replica.html`
(`REPLICA` de `herramientas/apartados.py`), y es el undécimo pilar.

- **La nota de prensa es punto de partida, no fuente.** Se cita a la persona
  que la firma y a su medio, con enlace; cada afirmación se coteja contra el
  documento oficial (`docs/VERIFICAMOS.md`). No se copian notas enteras.
- **A las personas privadas no se les nombra**: familiares, apoderados,
  empleados, testigos. Solo servidores públicos, quienes buscan un cargo,
  quienes una autoridad ya hizo públicos en un documento oficial y las
  empresas que un documento oficial nombra. Las personas físicas con
  contratos no se publican.
- **Una acusación no es una condena** (Constitución, art. 20, B, fr. I): se
  dice junto a cada acusación.
- **La réplica se publica** en la misma columna, en su campo `replica`
  (`columnas.js`), íntegra y sin comentarios (art. 6), y se cambia su
  `actualizado` para que quien sigue el caso reciba el aviso. Plazos: 3 días
  hábiles para resolver y 3 para notificar (arts. 11 y 12); si se niega, por
  escrito y con una causa del art. 19. Si la réplica prueba un error nuestro,
  además va a la fe de erratas.
- **El responsable** que pide el art. 7 (nombre, domicilio, código postal,
  entidad, correo y teléfono, siempre a la vista) lo designó el autor el
  02-11-2026. Vive en `RESPONSABLE` de `herramientas/apartados.py`, que leen
  el aviso de privacidad y `derecho-de-replica.html`: si cambia, cambia ahí.

---

## 3. Cómo está construido

Sitio estático. **Sin framework, sin compilación, sin `npm install`.** Se abre
y funciona.

```
index.html                       Estructura, 9 pestañas, contenido editorial
assets/auditor/css/auditavision.css      Diseño: temas claro y oscuro
assets/auditor/js/mexico-states-geo.js   Geometría de las 32 entidades
assets/auditor/js/audit-database.js      Datos fiscales           → window.AUDIT_DB
assets/auditor/js/municipios-efipem.js   Padrón municipal INEGI
assets/auditor/js/audit-engine.js        Motor y controlador      → window.AuditEngine
herramientas/sello.py            Sube el sello de versión (ver §4)
```

**El orden de carga importa:** geometría y datos **antes** que el motor. El
motor lee `window.AUDIT_DB` y `window.MEXICO_GEOJSON` al arrancar y aborta si
no los encuentra.

Dependencias externas por CDN: Leaflet 1.9.4 y Google Fonts.

Para ejecutarlo hace falta un servidor HTTP. Abrirlo con doble clic (`file://`)
deja la página en blanco: el navegador bloquea los scripts locales.

```bash
python3 -m http.server 8000    # y abrir http://localhost:8000
```

---

## 4. Convenciones que rompen el archivo si se ignoran

- **Saltos de línea CRLF** en `index.html`, los cuatro `.js` y el `.css`.
  Al editar con scripts, ábrelos en binario y preserva los CRLF, o el diff se
  llena de ruido y se pierde la trazabilidad del cambio.
  Cuentas de CR sueltos que deben conservarse (copias de `assets/auditor/`):
  `index.html` 56, `audit-engine.js` 2, `audit-database.js` 2,
  `auditavision.css` 1.
  El `.gitattributes` fija `* -text` para que Git no los convierta al clonar
  ni al commitear, en Windows tampoco. **No lo quites.**
- **El texto va con acentos.** Es contenido de cara al público mexicano.
  Ojo: `audit-engine.js` mezcla acentos reales y secuencias `á`. Al
  anclar un reemplazo, usa fragmentos cortos y sin acentos.
- **La base de datos se llama `window.AUDIT_DB`**, no `AuditDB`.
- `audit-engine.js` es un IIFE que expone su API en `window.AuditEngine` al
  final del archivo. **Todo método invocado desde un `onclick` del HTML tiene
  que estar exportado ahí**, o el botón no hace nada y la consola calla.
- **El sello de versión se sube a mano en todo cambio que toque `assets/`.**
  GitHub Pages sirve con `cache-control: max-age=600` y sin sello el lector
  sigue viendo la copia vieja. Formato `AAAAMMDD` más letra:

  ```bash
  python3 herramientas/sello.py 20260923a
  python3 herramientas/sello.py --siguiente   # el que sigue al publicado
  ```

  Rechaza un sello igual o anterior al publicado (26-10-2026: un plan de otro
  agente propuso uno ya rebasado). Si falla, `git pull` y `--siguiente`.

  Cambia las referencias `?v=` y el sello visible al pie de `index.html` (solo ahí). Si no tocaste
  `assets/`, no lo subas.
- **Cada página lleva la política de seguridad de contenido (CSP)** de
  `herramientas/seguridad.py` (19-11-2026, LFPDPPP art. 18): la ponen los
  generadores y la portada a mano, y `revision.py` se detiene si una página no
  la trae igual. **Un servicio externo nuevo (API, CDN, antispam) necesita ahí su
  anfitrión**, o el navegador lo bloquea en silencio. **El panel de la
  administración pide dos factores**: `es_admin()` solo responde con la sesión
  aal2 (migración `20261119000001_doble_factor.sql`).
- La navegación usa `data-tab` en las pestañas y `data-sub` en las
  subpestañas; los paneles, `data-subpanel`.
- **Reglas de lectura** (condición del dueño: fácil de leer en celular):
  - Sin `font-size` en línea (`style="font-size:…"` ni en cadenas del
    motor). El tamaño se da solo con clases de la escala de DESIGN.md §4.1.
  - El texto corrido nunca baja de 16 px en celular.
  - Todo lo que se toca mide al menos 44 × 44 px.
  - Al lector se le habla de tú, también en los textos del motor.
  - **Los emojis se ven como íconos de trazo** (decisión del autor,
    20-10-2026, que reemplaza la del 12-10-2026). Los textos se siguen
    escribiendo con emojis; `assets/auditor/js/iconos.js`, que se carga en el
    `<head>` de todas las páginas, los cambia al pintar por íconos Lucide de
    un solo color. Un emoji nuevo necesita su renglón en
    `herramientas/iconos.py` (ícono y nombre en español), y luego se corre
    el script; si no, se queda como emoji. No compares textos de la página
    que lleven emoji (`textContent === '🔒 …'`): al pintarse ya no lo traen.

---

## 5. Criterios de terminado

Un cambio **no está hecho** hasta que las siete líneas se cumplen:

1. `node --check assets/auditor/js/audit-engine.js` pasa sin error.
2. La página levanta en `http://localhost:8000` y **la consola del navegador
   no arroja ni un error**.
3. La pestaña tocada renderiza, y las demás siguen renderizando: cambiar de
   pestaña y volver no debe romper nada.
4. Toda cifra nueva lleva su fuente y su chip de estado (§2).
5. Está commiteado y **empujado a `claude/funny-turing-imtm54`** (§1). Si
   tocaste `assets/`, con el sello subido (§4).
6. `python3 herramientas/guardia_legibilidad.py --fase N` pasa, con N la
   fase vigente de `docs/ux/PLAN.md`. Para corregir una cifra con urgencia:
   `GUARDIA_OMITIR="motivo"`, y el motivo se anota en el commit.
7. `python3 herramientas/prueba_auditor.py` pasa: las preguntas de prueba
   del Auditor (`herramientas/preguntas_auditor.json`) siguen llevando a
   donde deben. Un dato nuevo del bot lleva su pregunta ahí, y si un cambio
   mueve una respuesta a propósito, su renglón se corrige en el mismo commit.

El detector de puntos ciegos tiene su prueba (`prueba_puntos_ciegos.py`, sin
navegador), que `revision.py` corre junto con el inventario.

Las siete se corren de una vez con
`python3 herramientas/revision.py --base origin/claude/funny-turing-imtm54`,
y GitHub las corre solas en cada envío (`.github/workflows/revision.yml`). El
estado corto del proyecto vive en [ESTADO.md](ESTADO.md): se actualiza en el
mismo commit que cambia lo que dice.

Al terminar, di explícitamente qué quedó pendiente y por qué. La lista de
pendientes vive en CONTEXT.md y se mantiene al día: es parte del entregable.

---

## 5 bis. La portada ya no despliega nada: cada clic abre una página

**Decisión del autor, 09-10-2026.** La página principal (`index.html`) queda
como está. **Ningún contenido nuevo se desglosa debajo de ella**, ni en
cuadros que se abren encima: todo clic lleva a una página propia de la
plataforma, bien estructurada (como los apartados `*.html` y las páginas
`auditoria-*.html`). Lo que todavía se despliega en la portada se irá
mudando a su página; no se agregan desgloses nuevos.

- Las páginas se generan con Python desde `herramientas/` (no se editan a
  mano) y comparten cabecera, sello y estilos: `apartados.py` para los
  apartados, `auditorias.py` para Auditoría en imágenes y `expedientes.py`
  para los Expedientes de casos. `sello.py` las
  regenera.
- Si una página necesita abrir un módulo que sigue en la portada, enlaza a
  `index.html?ir=destino&ancla=...` (ver `IR_MODULOS` e `IR_DESTINOS` en el
  motor).
- Hecho así: Auditoría en imágenes (`auditoria-*.html`) y el radar
  hacendario, que dejó de ser menú de la portada y vive en
  `descarga-los-datos.html#radar` (menú «Datos»),
  y los Expedientes de casos por aclarar, que eran el bloque 3 del Modo
  Inspector y viven en `expedientes.html#exp-<id>`
  (`herramientas/expedientes.py` + `assets/auditor/js/expedientes.js`).
- Lo único que se agregó a la portada después (entrega 2 de la propuesta de
  Astra, 10-10-2026, a pedido del autor) son **enlaces**: las tres acciones
  bajo el carrusel. Sus datos los escribe `herramientas/auditorias.py`; no
  se editan a mano. El bloque «Por dónde empezar» se quitó el mismo día por
  decisión del autor («la plataforma queda intacta»): sus temas y su nota de
  verificación viven al pie de cada investigación, y sus accesos, en el
  índice general.
- El menú «Busca y verifica» se fusionó con el Modo Inspector (09-10-2026):
  es su parte B, y `busca-y-verifica.html` solo redirige ahí.
- **El menú tiene cuatro pestañas** (decisión del autor, 28-10-2026: «darle
  más protagonismo a las noticias relevantes… como una cuarta pestaña», que
  amplía la de tres del 23-10-2026, que a su vez reemplazó la de cinco del
  09-10-2026): **Auditor
  Virtual** (abre `herramienta-inspector-pregunta.html`, «Pregúntale al
  Auditor»; desde el 29-10-2026 su botón de la cabecera elige uno de los
  cuatro modos, §0, y las herramientas viven en la Enciclopedia, en Números
  › Herramientas del Auditor; `herramientas.html` redirige ahí), **Enciclopedia**
  (`enciclopedia-auditavision.html`, con tres tarjetas: Números, Datos y
  Aprende, que conservan sus páginas) y **Comunidad** (`participa.html`, la
  antigua Participa, con tres tarjetas desde el 24-10-2026: Ágora cívica,
  Garantías cívicas y Donaciones. `comunidad.html`, que antes se llamó
  «Comunidad» y luego «Participa», ya no es tarjeta: se fundió con el botón
  «Cuéntanos lo que viste» de la cabecera, su única puerta: ese botón abre
  el cajón con las cinco rutas (algo raro con el dinero público, un dato mal,
  un tema para investigar, compartir el Estado de Cuenta y fe de erratas); el Pase del Auditor Cívico se retiró y
  `pase-del-auditor.html` redirige a Donaciones) y **Noticias**
  (`noticias-relevantes.html`, que antes colgaba de Aprende; Aprende conserva
  su tarjeta hacia ahí). Ningún archivo cambió de nombre, para no romper
  enlaces. Las pestañas viven en `MENU` de `herramientas/apartados.py`, y
  la portada (`index.html`) tiene su copia a mano. Lo que cuelga de
  Números, Datos o Aprende muestra «Enciclopedia» en sus migas.
  **Ojo:** la página de la pestaña Enciclopedia es
  `enciclopedia-auditavision.html`; `enciclopedia.html` solo redirige ahí (§0 bis).
  «Números» es la antigua «Sigue el dinero»; su archivo sigue siendo
  `sigue-el-dinero.html`.
- **«Al momento»: las noticias del día, verificadas** (pedido del autor,
  28-10-2026: «notas más pequeñas… fechado con nuestros datos, verificado,
  nuestra salud financiera, estado de resultados… y el glosario»). Es la
  sección `Al momento` de `columnas.js` y la franja al inicio del diario.
  Cada nota la escribe `herramientas/integrar_al_momento.py` (no se edita a
  mano) con el molde de Verificamos (la nota de prensa es lo que se coteja,
  con su medio y su liga) y además `fecha`, `nota`, `ejemplo` (la cuenta con
  números redondos, siempre `derivado`), `datos` (lo que dice la plataforma:
  estado de resultados, salud financiera, herramientas), `glosario` (cada
  concepto con su ficha: si falta, se agrega al glosario en el mismo cambio)
  y `red`: las búsquedas armadas en noticias, YouTube, X, Facebook y el DOF,
  **rotuladas «sin verificar»; nunca se copia ni se resume lo que dice la
  red**. Las cifras que la plataforma ya tiene se leen de su módulo, no se
  copian. El chat la encuentra sola, y «noticias de hoy» lista las más nuevas.
  **Hemeroteca y buscadores** (pedido del autor, 31-10-2026): una nota puede
  traer `medios` (cómo lo contaron otros medios: medio, titular, fecha y liga,
  sin verificar, nunca el texto); se juntan en `noticias-verifica.html#hemeroteca`
  y el chat reconoce esas ligas. Cada nota tiene su página
  `noticias-al-momento-<id>.html`, escrita en el HTML con su NewsArticle, para
  que Google la encuentre (`paginas_al_momento()` de `herramientas/noticias.py`).
  Si la pregunta natural de una nota nombra un municipio o un estado («¿cuánto
  costó el Carnaval de Ensenada?»), la nota lleva `temas` (sus palabras propias)
  para que el chat la abra antes que la ficha del lugar (`temaColumna()`).
- **Noticias reúne todo lo de noticias** (pedido del autor, 28-10-2026: «que
  todo quede debidamente vinculado»). Además de «Al momento» y la Columna del
  Erario, `noticias-relevantes.html` trae dentro la aplicación **Contrasta una
  nota** (sección `#verifica`: es `insp_nota.construir()`, la misma de
  Herramientas y del chat, nunca una copia), **Propón una nota** (`#propon`,
  que abre la ruta «tema» del cajón) y **Réplica y postura** (`#replica`, que
  `columnas.js` llena con las columnas que traen `replica` o `postura`). La
  **postura** (`postura[{quien, fecha, texto, url}]`) es lo que la parte
  aludida dijo en su propio documento: se publica en sus palabras, con su liga,
  y no se califica. La página es la función `noticias(base, ref)` de
  `apartados.py`.
- **El Noticiero es un tablero y sus páginas van por pestañas** (reestructura del autor, 16-11-2026: «teniendo en
  cuenta las novedades de los servicios… y el objetivo… del modo Periodista»). `noticias-relevantes.html` trae una
  tarjeta por sección, en tres grupos (Lee, Verifica, Sigue; `TARJETA` y `tablero()` de `noticias.py`: **una sección
  nueva necesita ahí su línea de tarjeta**, o la generación se detiene), «Lo último, verificado» (`ultimas()`) y el
  puente. En las tres páginas **la barra son pestañas: se ve una sección a la vez** (`irA()` de `noticias.js`); las
  direcciones no cambian, y un ancla de adentro (`#col-<id>`, `#propon`, `#ciego-<id>`, `#promesa-<id>`) abre su
  sección. Los puntos ciegos y lo que falta de cada caso abierto van plegados. **El puente** (`PUENTE` y `puente()`)
  cierra cada página con el modo Periodista (preguntas que el chat ya contesta) y los servicios que vienen al caso,
  leídos de `SERVICIOS` y `COBRO`: **nunca un monto**. Cada nota trae «📰 Pregúntale al Periodista». El cabezal del
  periódico va solo en el diario. Se reordenó; no se quitó contenido.
- **Noticias es un periódico: «Auditavisión Noticias»** (pedido del autor,
  28-10-2026: «una nueva reestructuración tanto de diseño como de la
  información… partiendo de una metodología u objetivo»). **Objetivo: que
  ninguna noticia sobre el dinero público se quede sin cotejar.** Nueve
  secciones con su barra: Portada, Verifica (`#verifica`), **Noticias**
  (`#al-momento`: «Al momento» y «Verificado»; aquí no se opina), **Opinión**
  (`#columnas`: la Columna del Erario, Personajes, Hechos e Historia: nuestro
  argumento, siempre parado en un documento y nunca sobre la vida privada),
  Réplica y postura (`#replica`), Seguimiento (`#seguir`: los casos con
  `sigue` y «Pedir un seguimiento»), Mesa de redacción (`#mesa`), Agenda del
  erario (`#agenda`) y Cómo trabajamos (`#metodo`, con `#propon`): el método
  de siete pasos, del rumor al documento. **Desde el 29-10-2026 la pestaña es
  un índice de tres tarjetas** (pedido del autor), y el diario se reparte en tres
  páginas (`PARTES` de `herramientas/noticias.py`): **Auditavisión Noticias**
  (`noticias-auditavision.html`: Portada, Noticias, Opinión y Réplica; ahí viven
  las columnas, `#col-<id>`), **Verifica una noticia** (`noticias-verifica.html`:
  el verificador, la Mesa de redacción y Cómo trabajamos, con `#propon`) y
  **Seguimiento: el caso no se olvida** (`noticias-seguimiento.html`: los casos
  abiertos, `#seguimientos` y la Agenda). Las anclas viejas de
  `noticias-relevantes.html` se mandan solas a su página (`ANCLAS`); un enlace
  nuevo apunta directo a la página donde vive la sección. **La noticia y la opinión no se
  mezclan:** `columnas.js` reparte por `seccion` (`NOTICIA`), y una columna
  nueva va en la que le toca. El armazón, el método, la agenda y las búsquedas
  de la mesa viven en `herramientas/noticias.py`; la página la pinta
  `noticias.js`. **La mesa de redacción** trae titulares de Bing Noticias y
  Google Noticias al pedirlos (en el navegador) y los junta
  `herramientas/recolectar_noticias.py` en `docs/noticias/bandeja.json`
  (flujo «Mesa de redacción», cada día a las 8:23 de la Ciudad de México y a mano): **solo titular, medio, fecha y liga,
  rotulados «sin verificar»; nunca el texto de la nota**. Un titular entra a
  la plataforma solo después de pasar por el método. **La agenda** son plazos
  de la ley, cada uno con su artículo; las fechas que la ley da como «30 días
  después del trimestre» o «último día hábil» se dicen como cuenta nuestra
  (`derivado`). El verificador dice además **quién aparece en la nota**
  (`insp_nota.ENTE_PAL` y `ESTADO_PAL`) y lleva a su ficha del Auditor de
  entes, con su estado de cuenta y su salud financiera.

---

## 5 ter. El bot es el auditor de la plataforma

**Decisión del autor, 23-10-2026.** «Pregúntale al Auditor»
(`herramienta-inspector-pregunta.html`) no es una herramienta más: es **el
auditor** de Auditavisión. Su encargo es **localizar, interpretar, verificar
y mostrar** al lector, en sencillo, todo lo que la plataforma sabe: datos,
estadísticas, estados de cuenta, sueldos, márgenes, porcentajes,
presupuestos, impuestos, glosario, leyes, referencias y las herramientas
mismas. La plataforma es extensa; el bot es la puerta corta a todo.

- **La Enciclopedia es la base de datos física del Auditor** (decisión del autor,
  29-10-2026). Cada página de la Enciclopedia tiene su modo (`herramientas/modos.py`),
  lleva «Pregúntale al Auditor · Modo X» en su cabecera y sale en el chat, en
  «Saber más» o en «📚 En la Enciclopedia». **Una página nueva de la Enciclopedia
  no está terminada hasta que `python3 herramientas/cobertura_auditor.py` pasa**
  (corre en `revision.py`); si su título solo no basta para encontrarla, su
  pregunta va en `PREGUNTA` de `modos.py`. La bodega de Supabase es el respaldo
  y la navegación en internet solo da búsquedas «sin verificar».
- **Todo lo nuevo entra al bot.** Una cifra, página o herramienta que se
  agrega a la plataforma no está terminada hasta que el bot la encuentra:
  las páginas y secciones se indexan solas al regenerar; las cifras
  estructuradas entran al bloque `dat` de `herramientas/asistente.py`
  (`_charla()`) o al catálogo de cifras (`insp_nota.catalogo()`), y se prueba
  con una pregunta en el chat. Las cifras de la pestaña Números entran por
  `herramientas/asistente_numeros.py`: un renglón por cifra, con su estado,
  su documento y la página donde se lee (y debe leerse igual ahí). Las de la
  pestaña Datos, por `herramientas/asistente_datos.py`, igual; las que no
  son millones de pesos llevan su unidad (`un`) y su frase (`fr`). El Poder Legislativo
  y las elecciones, por `herramientas/asistente_legislativo.py`, cotejado
  contra la Constitución, la LGIPE, el INE y el INEGI (nunca contra la
  Enciclopedia, que solo sirve de guía de temas). El Poder Judicial, por
  `herramientas/asistente_judicial.py`, cotejado contra la Constitución, los
  acuerdos del INE (INE/CG563/2025 e INE/CG564/2025), el Manual de
  remuneraciones del PJF y el PEF 2026. Lo que resuelve con su dinero (la auditoría
  de gestión: asuntos, rezago y tiempos), por `herramientas/gestion_judicial.py`,
  con el censo del INEGI; **el dinero va siempre junto a lo que se resolvió con
  él, y el «dinero por asunto» se dice como derivado, nunca como costo de un juicio**. La salud pública
  (IMSS, ISSSTE, IMSS-Bienestar), con el mismo molde, por `herramientas/gestion_salud.py`
  (tarjeta «Salud pública» de Datos y `D.sal` del chat); **lo que una institución anuncia se
  coteja contra lo que registra su propio documento estadístico**. La justicia ambiental (PROFEPA:
  denuncias, rezago, multas y la Fiscalía), igual, por `herramientas/gestion_ambiental.py` (tarjeta
  «Justicia ambiental» de Datos y `D.amg` del chat), cotejada con sus Informes de Actividades y la LGEEPA. Los dos Poderes viven además en la
  pestaña Datos (`datos-poder-legislativo.html`, `datos-poder-judicial.html`),
  una página por grupo de temas, armadas con el mismo texto del bot
  (`PAGINAS` de cada módulo).
  El nepotismo y el parentesco en los cargos públicos, por
  `herramientas/nepotismo.py` (28-10-2026; aplicación del Modo Inspector,
  `herramienta-inspector-nepotismo.html`, con su tarjeta en Aprende, y
  `D.nep` del chat; la página que tuvo en Aprende redirige ahí), cotejado con la
  LGRA (art. 63 Bis), el Código Penal Federal (art. 220), el Código Civil
  Federal (arts. 292 a 300) y la Constitución (nepotismo electoral, desde
  2030): **qué ley alcanza a cada parentesco vive en una sola tabla
  (`ALCANCE`/`alcance()`), que leen la calculadora, la página y el chat**, y
  cómo se dice cada parentesco en la calle va en `ALIAS`. **Un apellido igual
  nunca es prueba de parentesco**: un vínculo entra a la plataforma solo si lo
  dice un documento oficial, y a los familiares que no son servidores públicos
  no se les nombra.
  **Los deudores alimentarios y las candidaturas** (17-11-2026, pedido del autor «por el momento electoral»): tema `deudores` de
  `asistente_legislativo.py`, cotejado con el art. 38, fr. VII de la Constitución y los arts. 135 Bis a 135 Septies de la LGDNNA.
  **El Registro Nacional de Obligaciones Alimentarias no se copia ni se publica un solo nombre** (son particulares y sus acreedores,
  menores; decisión del autor, que además descartó cobrar por consultarlo): se explica, se da su liga y se cita solo lo que una
  autoridad electoral haga público en un documento. El **RUG** (garantías mobiliarias, Código de Comercio) va en el glosario: **no es
  una lista de fianzas ni de sancionados**, y su consulta pide cuenta de usuario.
  El cruce de contratos × lista 69-B × ASF, por `herramientas/cruce_contratos.py`
  (04-11-2026, integrado el 22-11-2026 desde el PR #137; aplicación del Modo Inspector,
  `herramienta-inspector-cruce.html`, y `D.cru` del chat): **lo que declaró la autoridad va
  `oficial` y la señal es nuestra (`derivado`, «señal para revisar»)**; una empresa desvirtuada
  o con sentencia favorable nunca es señal. El chat solo menciona el hallazgo, o el antecedente
  si no hay, y lleva a su sección. Contratos de CompraNet por `actualizar_compranet.py`; serie de
  la ASF por `extraer_estadisticas_asf.py`. Mientras `actualizar_69b.py` y `actualizar_comprasmx.py`
  no guarden la fecha de presunto y la de firma, el cruce usa la de publicación y lo dice.
  Las agresiones a la prensa, por `herramientas/periodistas.py` (29-10-2026;
  `periodismo-en-riesgo.html`, del modo Periodista), con el informe mensual del
  Mecanismo de Protección (Gobernación); **los homicidios y las sentencias son de
  la FEADLE y, mientras no se coteje su documento, siguen pendientes: no se
  rellenan con cifras de organizaciones civiles**, y no se nombra a las personas.
  Los informes especiales de la ASF, por `herramientas/informe_sancion.py`
  (27-10-2026: «Documentar para sancionar», cotejado contra la LGRA y la
  LFRCF vigentes): su página es la tarjeta «Informe especial» de Informes
  oficiales (`informes-documentar-para-sancionar.html`) y el chat lo lee como
  `D.san`. Sus 20 matrices viven en `docs/informes/documentar-para-sancionar.json`;
  **un tipo de irregularidad que la gente diga de otro modo necesita su frase
  en `FAMILIAS`**. El informe semestral de la ASF (art. 38 de la LFRCF), por
  `herramientas/informe_semestral.py`: cuarta tarjeta de Informes oficiales
  (`informes-semestral-asf.html`), y el chat lo lee dentro de `D.san` (claves
  `sem_*`). **Cada semestre (1 de mayo y 1 de noviembre) se cambian sus cifras
  y su `DOC` por las del informe nuevo**, con el anterior en `ANT` para el
  cambio del semestre. Un documento de doctrina o una guía oficial es metodología:
  se explica en sencillo con su página, no se copia entero. La metodología de auditoría (control interno, riesgos, fraude, prueba y lavado) vive en `aprende-auditoria.html`, por
  `herramientas/metodologia_auditoria.py`, cotejada contra el Marco Integrado de Control Interno de la ASF, la LFPIORPI y el
  CNPP: **un temario o un folleto de curso nunca es fuente**, solo guía de temas.
- **Responde como chat:** claro, corto y contundente, con la cifra, qué
  quiere decir y su fuente a la vista. Cada respuesta con datos lleva
  **«Saber más»**, que abre la página de la plataforma donde está la
  información (el campo `ir` de la respuesta: una respuesta nueva sin `ir`
  no está terminada), y **«Generar dictamen»**, que abre en otra pestaña el
  «Dictamen cívico independiente» sellado (`herramienta-inspector-dictamen.html`). El
  enlace del dictamen solo lleva la pregunta (`?q=`, las previas en `&c=` y el modo en `&modo=`):
  la página vuelve a contestarla con la misma base, así que no se puede
  fabricar un dictamen con cifras ajenas. El dictamen dice que no es un
  documento oficial ni un peritaje con validez ante autoridad.
- **Los Expedientes de investigación** (pedido del autor, 16-11-2026: «grandes investigaciones que se irán dando seguimiento de forma
  autónoma, automatizada e independiente, alimentándose de nuestra base de datos y al día», y «que el usuario también nos puede solicitar»).
  Son la quinta tarjeta de la Biblioteca del Erario Público, **con el nombre «Expedientes de control interno»** (decisión del autor, 17-11-2026; los archivos no cambian de nombre): `expedientes-investigacion.html` y un `expediente-<id>.html` por cada
  investigación de Auditoría en imágenes. Los arma `herramientas/expedientes_inv.py` y **nadie los escribe a mano ni traen cifras propias**:
  cruzan por las frases de `TEMA_BOT` la lectura breve, las notas del Noticiero y la memoria de promesas (la bitácora), los «Lo que sigue» y
  el Registro de pendientes. «En el radar» lee en el navegador la bandeja de la Mesa de redacción: **solo titular, medio, fecha y liga,
  «sin verificar»; un titular nunca entra como dato**. **Una investigación nueva tiene su expediente sola**; «abierto» quiere decir que hay
  pendientes o un «lo que sigue», nunca una acusación. Se piden con el servicio `expediente` (se cotiza, **nunca un monto**) o proponiendo un
  caso. `expedientes.html` sigue siendo los casos de la ASF: «expediente de Segalmex» abre esa aplicación; «expediente del Tren Maya», el de
  la Biblioteca (`expInvResp()` de `asistente.js`).
  **Son el archivero digital** (17-11-2026): las investigaciones propias y las pedidas pasan por las mismas etapas (`ETAPAS`); un pedido aceptado va en
  `SOLICITADOS`, **sin decir quién lo pidió y sin cifras** (las cifras entran por su módulo), y la lista no se rellena con solicitudes inventadas.
  **El expediente es una gran investigación hecha de dictámenes**: lista los dictámenes de su caso y lleva su sello, con folio y huella SHA-256 de su
  contenido (`_huella()`), que cambia cuando cambia una cifra, un documento, la bitácora o un pendiente. No es un documento oficial, y lo dice.
  **El registro por modo vive en Supabase** (`preguntas_bot.modo` y `modo_toca`, vista `preguntas_por_modo`): solo de las preguntas sin respuesta.
  **Todo queda vinculado al expediente** (17-11-2026): cada investigación de Auditoría en imágenes lleva a su expediente (`expediente_puerta()` de
  `auditorias.py`); una nota o columna entra a la bitácora si nombra el caso (título, `temas` o su clave), si ella misma cita la investigación con su
  liga (`auditoria-<id>.html`) o si está en `VINCULOS` (`_cita()`): **el cuerpo no se lee por palabras, porque mencionar de paso no es pertenecer al caso**.
  Los dictámenes que el lector genera en el chat y tocan una investigación se listan en su expediente, «Tus dictámenes de este caso», **guardados solo en su
  navegador** (`av-dics`, `guardaDic()` de `asistente.js`): nunca van a un servidor ni entran a la huella.
  **Se arman cada día** (17-11-2026, flujo «Expedientes al día», `.github/workflows/expedientes.yml`, 8:53 de la Ciudad de México y a mano): vuelve a correr
  `apartados.py` y publica solo si algo cambió; su reporte (`resumen()`) cuenta los titulares por cotejar de cada caso, que **nunca entran solos**. Por eso
  **la generación debe dar lo mismo dos veces seguidas**: un orden que salga de un `set` se desempata (`key=lambda x: (-len(x), x)`), o el flujo publicaría ruido.
- **La respuesta va esquematizada y los modos remiten** (pedido del autor, 16-11-2026). Cada respuesta abre con su cabecera (`cabResp()`: tipo de
  ficha, modo al que pertenece y chips), pliega el detalle largo (`esquema()`), trae la tarjeta de su expediente (`expInvHtml()`) y guarda
  «Explóralo a fondo» y «En la Enciclopedia» en paneles (`panel()`). **Si la pregunta le toca a otro modo, la respuesta lo dice arriba y ofrece
  pasar** (`modoToca()` y `remiteHtml()`: por las palabras de `MODO_PAL` o por el modo con que `modos.py` clasificó la página); la contesta igual,
  con los mismos datos. El dictamen abre con «De un vistazo», trae las cifras en tabla y el capítulo «Expediente relacionado». **Nada de esto
  agrega cifras ni entra a la huella.**
- **Se ve y se usa como el mejor producto** (rediseño del 24-10-2026): un
  solo logo (el de la cabecera del chat; las burbujas no llevan avatar), cada
  respuesta en cuatro capas (texto, panel de fuente, acciones, «Sigue
  preguntando»), preguntas de ejemplo quietas que solo cambian con «Otras
  preguntas», y «↩️ Regresar» y «🗑️ Limpiar» bajo la caja. La plática se
  guarda en la pestaña (`sessionStorage`, clave `av-chat`); un enlace de una
  respuesta deja la seña `av-volver`, y la página a la que llega muestra
  «Volver al Auditor» (`assets/auditor/js/volver-auditor.js`, cargado en
  todas las páginas junto a `iconos.js`; su estilo vive en `civico.css`).
- **Abre los estados de cuenta y los recursos de la Enciclopedia**
  (24-10-2026). «Estado de cuenta de…» lleva directo al documento (cívico,
  ambiental, cada presidente, diputación federal y local, senaduría, Corte,
  estado, municipio), y al pie de cada respuesta van, en «Explóralo a fondo»,
  los mapas, relojes, tableros, simuladores y páginas de fiscalización que
  vienen al caso («Ver mapa», «Ver fiscalización»…), con el estado ya
  elegido. Los dos catálogos viven en `herramientas/asistente_recursos.py`:
  **un mapa, reloj, contador o simulador nuevo no está terminado hasta que
  tiene ahí su renglón**, y si un enlace o un ancla deja de existir, la
  generación se detiene. Así la Enciclopedia alimenta al Auditor.
- **Cada estado y cada municipio tiene sus cuatro documentos** (24-10-2026):
  estado de cuenta, salud financiera, dictamen y ritmo en vivo, en su ficha
  del Auditor de entes. El contador «en vivo» es la cifra anual oficial
  repartida entre los 31,536,000 segundos del año: va como `derivado`, con
  su operación y con lo que no dice; nunca se presenta como dinero que se
  mueve en tiempo real.
- **El Modo Inspector vive también en el chat** (24-10-2026): sus seis
  aplicaciones se usan desde la plática. La lista negra del SAT la contesta
  el chat (RFC o nombre); un folio, una liga, un ente federal, un expediente
  o «quiero pedir una investigación» abren la aplicación en un marco de la
  respuesta (`iframe` `av-en-chat`, que `volver-auditor.js` muestra sin
  cabecera ni pie). Las aplicaciones no se copian: **una aplicación nueva
  del Modo Inspector entra sola** al catálogo (`_inspector()` de
  `asistente.py`), pero su página debe aceptar lo que el lector trae por la
  dirección (`?q=`, `?liga=`, `?verifica=`, `#ente=`) y su intención se
  agrega en `inspector()` de `asistente.js`.
- **El mapa ambiental separa quién paga** (Bloque 4, 27-10-2026):
  cada proyecto de `OBRAS_MAPA` (`herramientas/am_basura.py`) lleva `paga`
  (`publico` o `privado`) y su porqué en `pagaTxt`; **solo el gasto público
  se suma** en los contadores del mapa y del chat, y la inversión privada se
  dice con su nombre, sin monto si no hay documento. Los montos «por aclarar»
  ante la ASF **no se escriben a mano**: salen de los expedientes
  (`EXPEDIENTE` del mismo módulo) como suma derivada. Un proyecto privado que
  la gente nombra de otro modo lleva sus frases en `al`.
- **Inversión y Megaobras vive también en el chat** (24-10-2026): cada obra,
  cada presidente, los rankings y las cuatro cifras los contesta
  `megaobras()` de `asistente.js` con lo que escribe
  `herramientas/asistente_megaobras.py` (las mismas funciones que pintan la
  herramienta). **Una obra nueva necesita su renglón en `ALIAS`** (cómo se
  dice en la calle) y, si tiene dependencia a cargo en el Auditor de entes,
  en `ENTE`; sus cinco aplicaciones se abren en el marco del chat como las
  del Modo Inspector. Su salud financiera es su **estado de resultados**
  básico (verde suma, rojo resta), en pesos de su año y de hoy con el INPC
  de la máquina del tiempo del peso; y donde la plataforma no tiene mapa,
  el chat lleva al **simulador** de la herramienta, ya filtrado.
- **Las cuatro herramientas viven en el chat** (24-10-2026): además del Modo
  Inspector y de Inversión y Megaobras, las seis aplicaciones de **Costo
  Ambiental** y las cinco de la **Calculadora Cívica** se reconocen por su
  nombre o por cómo se dicen en la calle (`ALIAS_APPS` de
  `herramientas/asistente.py`) y se abren en el marco del chat
  (`herramienta()` de `asistente.js`). «Gano 15 mil al mes, ¿cuánto me
  retienen?» abre la Calculadora con el ingreso ya puesto (`?m=&p=&n=`): la
  cuenta la hace la calculadora, nunca el chat. **Una aplicación nueva de
  esas dos herramientas entra sola** al catálogo, y si la gente la llama de
  otro modo, su frase va en `ALIAS_APPS`.
  El régimen también se lee («manejo Uber», «rento mi depa», RESICO: `&r=&pl=`).
  Toda aplicación abierta en el chat trae **«Generar dictamen»** (`conApp()`):
  respalda qué hace y de qué documentos salen sus datos (`_fuentes_app()`
  los toma de su página), con el enlace que repite la cuenta; nunca copia el
  resultado.
- **Las investigaciones de Auditoría en imágenes salen al frente**
  (24-10-2026): cuando la plática toca su tema (Tren Maya, Dos Bocas,
  huachicol, Ramo 33…), «Explóralo a fondo» abre con «📖 Ver la
  investigación». **Una investigación nueva necesita sus frases en
  `TEMA_BOT`** de `herramientas/auditorias.py`, o la generación se detiene.
  **Las imágenes de la portada abren el modo Periodista** (decisión del autor,
  21-11-2026): cada diapositiva lleva `&modo=periodista` (`MODO_PORTADA` y
  `chat_url()` de `auditorias.py`) y dice «📰 Pregúntale al Periodista».
- **Noticias relevantes vive también en el chat** (24-10-2026): el nombre
  de un personaje abre sus columnas (con sus cifras y documentos) y lo que
  circula sin pruebas, con el motivo (`DESCARTADO` de `columnas.js`). Lo
  escribe `herramientas/asistente_personajes.py`: **una columna nueva entra
  sola**; **un personaje nuevo necesita su renglón en `PERSONAJES`**, y si su
  nombre no aparece en ninguna columna ni en lo descartado, la generación se
  detiene. De internet el chat **solo ofrece búsquedas armadas** en portales
  oficiales y noticias, rotuladas «sin verificar», y lleva a Contrasta una
  nota; la función `buscar-web` devuelve solo enlaces, nunca un texto
  redactado por la IA sobre una persona.
- **Verificamos: lo que circula en redes entra a la Enciclopedia**
  (decisión del autor, 26-10-2026: «que el auditor tenga ese contenido en la
  enciclopedia y que al momento de preguntar cuente con esa información y sus
  fuentes para interpretarla y plasmarla en nuestro dictamen»). Cuando el
  autor pasa un video, una publicación o una nota de redes, se vuelve una
  columna de la sección **Verificado** de `columnas.js`, con `circula` (qué
  dice, quién, dónde y cuándo) y `cotejo`: cada afirmación con su resultado
  (`consta`, `matiz`, `no consta`, `pendiente`), su explicación y su
  documento. **Un video o una nota nunca es fuente**: es lo que se coteja.
  Un `pendiente` del cotejo lleva `quien` y `donde`, y entra solo al
  Registro de pendientes (`red-<columna>-<n>`). El chat lo contesta, el
  dictamen lo trae en su capítulo «Cotejo de lo que circula», y si nombra a
  una persona de la vida pública se le agrega su renglón en `PERSONAJES`. A
  los particulares (familiares, empleados de una empresa) no se les nombra.
  Cada columna trae además `sigue`: lo que falta revisar para **seguir el
  dinero** (un voto, el DOF, un informe de la ASF, contratos por integrar).
  **Las empresas contratistas** que nombra un documento oficial van en
  `EMPRESAS` (mismo módulo): el chat las contesta por su nombre, con
  búsquedas armadas en ComprasMX, el directorio de sancionados, el DOF, la
  ASF, la UIF y la OFAC, y la lista negra del SAT avisa si la plataforma ya
  las tiene. El protocolo completo, con dónde buscar cada cosa, está en
  [docs/VERIFICAMOS.md](docs/VERIFICAMOS.md): **quien retome el proyecto
  empieza por los «Lo que sigue»**.
- **Contratos públicos de ComprasMX** (decisión del autor, 26-10-2026: «integra
  los contratos de ComprasMX»). `herramientas/actualizar_comprasmx.py` lee los
  archivos de Datos Abiertos de ComprasMX (se bajan con su botón en
  `comprasmx.buengobierno.gob.mx/datos-abiertos`; el servidor no los sirve a
  una descarga directa) y escribe `assets/auditor/data/comprasmx/`: índice de
  proveedores, una ficha por proveedor (por las dos primeras letras del RFC),
  las instituciones y el cruce con la lista 69-B del SAT. El chat lo contesta
  (`contratosCmx()` y `cruceSat()` de `asistente.js`, que cargan los
  catálogos solo al preguntar) y `contratos-publicos.html` es su buscador. El
  importe de cada contrato es `oficial` (antes de impuestos, como lo reportó la
  institución); las sumas, `derivado`; no se convierten monedas, y en un
  contrato abierto el importe suele ser el máximo, no lo pagado. **Las personas
  físicas no se publican** (su RFC es un dato personal), y tener contratos no
  es una irregularidad: así se dice en cada respuesta.
  **El padrón de contrapartes** (18-11-2026, pedido del autor: «que nuestra base de datos quede muy bien integrada… para el compliance de prevención de
  lavado de dinero»). Una sola ficha por RFC (`assets/auditor/js/padron.js`, que leen la aplicación «Revisa a tu contraparte»,
  `herramienta-inspector-padron.html` de `herramientas/insp_padron.py`, y el chat, `padronResp()` de `asistente.js`) con las listas del SAT del art. 69,
  17-H Bis y 69-B Bis (`herramientas/anclar_listas.py` → `assets/auditor/data/padron/`, con huella y cuadre; flujo semanal «Base al día»), la 69-B,
  el Directorio de Sancionados, la OFAC y la ONU (`sanciones-int.js`) y ComprasMX. **No trae datos propios**: lee los archivos que ya escriben esos
  scripts. **Las personas físicas no se publican** (decisión del autor, 18-11-2026): las listas del SAT las guardan por la huella SHA-256 de su RFC
  (sal `av-padron:`), y de ellas solo se dice si el RFC coincide, nunca el nombre. **Una coincidencia es una señal para revisar, nunca una acusación
  ni una calificación**; coincidir en un nombre no es ser la misma persona, y lo que no es público (la Lista de Personas Bloqueadas de la UIF) se dice
  con su nombre. **Una lista nueva entra en `anclar_listas.py`, con sus columnas fijas y su cuadre**, o no entra. **El lote, la cadena de terceros y la matriz** (18-11-2026, `insp-padron-lote.js`, sección `#lote`): hasta 2,000 RFC de un CSV, un TXT o lo pegado de Excel, o las facturas XML (emisor, receptor y los RFC «a cuenta de terceros» del CFDI 4.0, con el papel de cada uno), en una matriz de una fila por RFC y una columna por lista que se descarga en CSV, **todo en el navegador**; **la columna «Revisar» ordena por la señal más seria, nunca suma ni califica**.
  **La nómina** (18-11-2026, pedido del autor: «calcular la nómina… y tener las distinciones entre trabajadores del gobierno, ISSSTE, y trabajadores para empresas, IMSS»). La Calculadora Cívica (`cc_ticket.py`, `cc-ticket.js`) pregunta quién paga (`&pt=issste`) y suma «Tu nómina completa»: lo que pone el patrón y el costo de la plaza; las tasas viven en `calculadora_civica.imss_patronal` e `issste` de la base, cada una con su artículo y la huella de la ley. **La cesantía y vejez patronal sube cada 1 de enero hasta 2030**: en enero se cambia `cesantia_2026` por el renglón del año (decreto DOF 16-12-2020, Segundo transitorio). El Lector de facturas revisa recibos de nómina (`revisar_nomina()` de `lector_cfdi.py` y `revisarNomina()` de `insp-factura.js`, gemelos); **el ISR del recibo es una cuenta aproximada nuestra**, y una diferencia chica es solo nota. **Nunca se muestra el nombre, la CURP ni el número de seguridad social de quien trabaja**, y la señal del art. 127 es una comparación de cifras, no una acusación. **Revisamos la nómina; no la calculamos ni la timbramos por nadie.**
  **Los grupos y sus filiales** (17-11-2026, `herramientas/empresas_grupos.py`, sección `#grupos` y `grupoEmp()` del chat; pedido del
  autor: «le pregunté al chat por Grupo Prodi y no salió información»). Muchos grupos no contratan con su nombre: `GRUPOS` dice con qué
  empresas (por RFC) aparece cada uno en ComprasMX. **Ninguna cifra se escribe ahí**; **el vínculo entre el grupo y la filial es `pendiente`
  mientras solo lo diga la prensa**; lo que falta cotejar va sin montos y con el portal donde debe estar; **contrato, concesión y permiso
  no se confunden** (`FIGURAS`: ComprasMX trae contratos, una concesión se acredita con su título), y **nunca se dice el partido de un
  gobierno**. Una empresa por su nombre, sin la palabra «contratos», se busca en ComprasMX (`empresaNombre()` y `quizaEmpresa()`); si no
  está, se dice, y no se contesta con lo que se le parece. **Un grupo nuevo necesita su renglón en `GRUPOS`** y su pregunta de prueba.
  **El padrón del SAT y las donatarias** (19-11-2026, `herramientas/padron_sat.py`, tarjeta «Padrón del SAT» de Datos, `D.pad` del chat y las lentes `sat`, `satH` y `don` del Planisferio). **Ninguna cifra se escribe en el módulo**: el padrón sale de `docs/sat/padron-sat.json` (`anclar_padron_sat.py`, los datos abiertos del SAT, con su cuadre; semanal en «Base al día») y las donatarias de `docs/sat/donatarias.json` (`anclar_donatarias.py`, a mano cada enero). **Los regímenes no se suman** (una persona puede estar en varios), **el estado es el del domicilio fiscal** (por habitante puede pasar de 100 y no califica a nadie) y **un RFC activo no es un pago**. Las asociaciones religiosas son de Gobernación y siguen pendientes: **no se toman de la prensa**. **El simulador de venta de un inmueble** (`cc_inmueble.py`, sexta aplicación de la Calculadora Cívica) cita su artículo en cada paso; su tarifa es la de 2026, y **su año sale de la tarifa de la base** (`RMF AAAA` de `tarifa_mensual.ley`): cuando entre la del año nuevo, cambia solo; su UDI la pone al día `anclar_udi.py`. **«Inviertes en la bolsa»** (`cc_bolsa.py`, séptima aplicación) saca el 10 % de los arts. 129 y 140 y **dice lo que no calcula** (10 % o más de la emisora, fuera de bolsa, antes de 2014). Los dos usan la lectura usual del factor del INPC (mes anterior a la venta ÷ mes de compra) y lo dicen junto a la del art. 17-A al pie de la letra.
  **El simulador del predial** (19-11-2026, `herramientas/cc_predial.py`, octava aplicación de la Calculadora Cívica): **cada municipio cobra con su propia Ley de Ingresos, así que cada uno es un renglón de `MUNICIPIOS`** con su ley, su huella y el artículo de cada cifra; `revisa()` detiene la generación si una tabla no está en orden o no es continua. **Un municipio nuevo solo entra cotejado con su ley**; los demás dicen su recaudación del INEGI y «pendiente» como falta de la plataforma. **El mercado de la vivienda va junto al valor fiscal, nunca en su lugar** (21-11-2026): la escala del Índice SHF (`shf()` y `cuartil()`, gemela de la de `cc-predial.js`) lee `docs/vivienda/shf-precios-vivienda.json`, que escribe `anclar_shf_vivienda.py` con huella y cuadre; **no se dice como avalúo, como el valor de un predio ni como error del catastro**, y las estimaciones de portales privados no son fuente. **El mismo índice vive en el Planisferio** (lentes `shfI`, `shfV` y `shfM` de la dimensión financiera) **y en el chat** (`vivEdo()` de `asistente-charla.js`, con `chat_shf()`): una cifra, tres puertas. **El informe del simulador** (21-11-2026, `docInforme()` de `cc-predial.js`) se pinta, se imprime y se descarga del mismo modelo, con folio y huella SHA-256 de los datos y las cifras (sin la fecha), y su liga repite la cuenta: **no agrega cifras, no es documento oficial ni avalúo y nada sale del navegador**. Las lecturas nuestras («sobre el primer $X», la sobretasa de baldíos, cuál beneficio se suma) van como `derivado` y la página las dice. **Nunca se publican los datos de la persona de un mandamiento**: el ejemplo de Zapopan va sin nombre, domicilio ni cuenta, y es la prueba de `--prueba`. Cada enero se cambian las tablas por las de la ley nueva. **Una ley ambigua no se interpreta para sacar una tasa**: se lee, se anota en `ESPERA` con su huella y su porqué (Acatlán de Juárez, Chapala y Tala escriben «%» bajo «tasa al millar»; Poncitlán da a sus gastos de ejecución un mínimo mayor que su tope) y la ficha del municipio lo dice. La cobranza de cada ley se describe con sus campos (`req`, `emb`, `pesos`, `min_pesos`, `max_pesos` y su `nota`), y la prueba compara la tarifa de cada tipo de predio en Python y en el navegador. En el chat, «predial» con «cuánto pago», «debo»… abre el simulador antes que la ficha del municipio y con `?mun=` si su ley está cotejada (`predialResp()` de `asistente.js`, con la lista `pred` que escribe `asistente.py` desde `MUNICIPIOS`); «¿cuánto recaudó X de predial?» sigue yendo a la ficha.
  **El calendario de conservación** (19-11-2026, `herramientas/insp_conservacion.py`, aplicación del Modo Inspector y entrega 1 del servicio `gobernanza`): cada plazo es un renglón de `REGLAS` con su ley (`LEYES`, con la huella del PDF), su artículo y su cita textual. **Las reglas son `oficial` y las fechas, `derivado`**; la cuenta del navegador (`insp-conservacion.js`) y `vence()` son gemelas y `--prueba` las compara: **una regla nueva se escribe en los dos**. **Manda el plazo más largo, y al vencer los datos personales se bloquean y se suprimen (LFPDPPP, art. 10): nunca se dice «guárdalo por si acaso»**. Si una ley cambia, se vuelve a bajar su PDF y se cambian su huella y su cita.
  **El autodiagnóstico de cumplimiento** (19-11-2026, `herramientas/insp_cumplimiento.py`, entrega 2 del mismo servicio): una pregunta por obligación en `PREGUNTAS`, con su ley de `LEYES` y su cita textual; **las preguntas son `oficial` y el resultado, `derivado`: cuenta las respuestas, nunca califica, certifica ni dice que alguien cumple ante una autoridad**, y nada sale del navegador. `resumen()` y el de `insp-cumplimiento.js` son gemelos (`--prueba`). **La matriz de riesgos** (19-11-2026, `herramientas/insp_riesgos.py`, entrega 3): lee esas mismas `PREGUNTAS` (una obligación nueva necesita su renglón en `RIESGOS`, o `--prueba` se detiene); la probabilidad sale de la respuesta y **la gravedad la pone el lector, nunca se rellena**; cada consecuencia cita su artículo y **nunca un monto de multa**. `matriz()` y la de `insp-riesgos.js` son gemelas.
  **Las señales de fraccionamiento** (04-11-2026, `herramientas/fraccionamiento.py`, sección
  `#fraccionamiento` y `fraccCmx()` del chat): adjudicaciones directas por monto de la misma unidad,
  empresa y partida que en 90 días rebasan el tope del Anexo 9 del PEF (LAASSP art. 55; Reglamento
  art. 111). **Se dicen siempre como señal para revisar, nunca como irregularidad**, sin nombrar a la
  empresa; los topes de cada año van en `ANEXO9` y se cotejan contra el DOF; lo que depende del escalón
  de cada dependencia queda pendiente (`fracc-escalon`).
- **El vigía legislativo y el lector de facturas** (05-11-2026,
  `docs/ENCARGO-VIGIA-Y-CFDI.md`). `herramientas/vigia_legislativo.py` lee el
  DOF y el índice de Diputados y deja en `docs/legislativo/bandeja.json` lo
  que hay **por cotejar** y los módulos que citan una reforma vieja: **detecta
  y propone, nunca escribe en la base**. Una ley nueva que la plataforma cite
  va en su `LEYES` (con cómo la nombramos), o su cita no se revisa. El
  **Lector de facturas CFDI** (`insp_factura.py`, `insp-factura.js`, y su
  gemelo `lector_cfdi.py`) lee el XML **en el navegador, sin subirlo**: lo que
  dice la 69-B es `oficial`; comparar fechas o rehacer la cuenta es `derivado`
  y se dice «señal para revisar», nunca «irregularidad». Con dos o más facturas
  (hasta 500) suma el resumen **por proveedor** (`proveedores()` de `insp-factura.js` y
  `por_proveedor()` de `lector_cfdi.py`, con las mismas reglas). **El Vigía 69-B** (`herramientas/vigia_69b.py`,
  flujo semanal) compara la lista del SAT contra `sat-69b.js` por RFC y deja en
  `docs/sat69b/bandeja.json` altas, cambios de situación, bajas y cambios de razón
  social, con las personas físicas con el RFC recortado y sin nombre. **Desde el 18-11-2026
  se actualiza sola** (decisión del autor): si el SAT publicó otro archivo, el flujo «Base al día» corre
  `actualizar_69b.py` con ese mismo archivo, sube el sello y publica; se detiene si cambian
  las columnas o si la lista se encoge más de 10 %. **El historial del Vigía** (22-11-2026, `vigia_historial.py` → `docs/vigia/historial-69b.json`, en el mismo flujo)
  guarda cada situación de cada RFC con el día de descarga del corte en que se vio: **lo que ya estaba al empezar va como «semilla» y de
  eso no se presume aviso previo**; las personas físicas, por la huella de su RFC; la ventana presunto → definitivo es `derivado` de las fechas del SAT. **`sat-69b.js` conserva los nombres
  tal como los publica el SAT** (decisión del autor, 18-11-2026: la 69-B es una lista que la
  ley manda publicar en el DOF), a diferencia de las otras listas del padrón. **Revisa tu estado de resultados** (05-11-2026,
  `insp_resultados.py`, `insp-resultados.js` y su gemelo `lector_resultados.py`, con
  la prueba en `revision.py`) lee un CSV o lo pegado de Excel **en el navegador**, sin
  subirlo, y lo revisa en seis dimensiones (cuadre, estructura, rentabilidad, tendencia
  a 3 y 5 años, impuestos y deuda): todo es `derivado` y «señal para revisar». **Los
  patrones de los renglones viven en `CONCEPTOS` de `lector_resultados.py`** y la página
  se los pasa al JavaScript: una regla nueva se escribe en los dos y se prueba allá.
  **Mi Auditavisión** (05-11-2026, `insp_mia.py`, `insp-mia.js`) es el tablero: «Mis
  proveedores» contra la 69-B y «Mis revisiones», **guardado solo en el navegador**
  (localStorage `av-mia`; los dos lectores escriben ahí con `miaGuardar()`, solo el
  resumen y nunca el archivo; las personas físicas no entran a la lista).
- **La base al día** (18-11-2026, pedido del autor: «que nuestra base de datos quede bien integrada… únicamente para
  alimentarla o actualizarla con las novedades»). **Cada fuente de la base tiene su renglón en `FUENTES` de
  `herramientas/fuentes.py`**: quién la publica, cada cuándo, cómo entra (🤖 sola, 🔔 avisa o ✋ a mano), su script, su
  archivo y, si es a mano, la fecha `revisar` en que conviene ir a buscar la siguiente; se lee en `base-al-dia.html` y
  `revision.py` lo prueba. **Una fuente nueva no está terminada hasta que tiene ahí su renglón.** Lo que se actualiza solo
  corre en un flujo semanal, «Base al día» (`.github/workflows/base-al-dia.yml`, miércoles 9:41: la 69-B, las listas del
  padrón y el Directorio de sancionados): cada fuente por su lado, y la que no contesta o no cuadra se deshace sin tocar a las
  demás; al final escribe la agenda (`docs/base/agenda.json`) con las fuentes a mano que ya toca revisar. **Al integrar una
  fuente a mano se cambian su `corte` y su `revisar`.** La página no depende del día (la regenera cada mañana «Expedientes al
  día»): el «ya toca» solo vive en la agenda. **GitHub programa los flujos desde `main`**: un flujo nuevo o cambiado solo corre
  solo cuando su archivo llega ahí, con permiso del autor.
- **Verifica:** ante «¿es cierto que…?», «dicen que…» o la liga de una nota,
  compara contra el documento oficial con el mismo criterio de «Contrasta
  una nota» (`assets/auditor/js/verificador.js`, compartido por los dos).
  Un redondeo solo coincide si no se aleja más de 10 % del documento.
- **La regla editorial (§2) también lo manda.** No escribe cifras propias;
  todo cálculo va como `derivado` con su operación; lo que no tiene lo dice
  y lo anota en «Lo que aún no sé».
- **Hacia dónde va:** consultar portales externos y tener una capa de
  inteligencia artificial que aprenda de las preguntas. **La base de datos y
  sus funciones ya están construidas** (24-10-2026, `supabase/`, explicadas en
  `docs/BASE-DE-DATOS.md`). **La IA está encendida desde el 02-11-2026**, a
  pedido del lector y con botón: «📝 Redáctalo con las fichas» cuando la base
  no contesta o el lector pulsa «No era lo que buscaba» (`pideIa()` de `asistente.js`, que le pasa las fichas más
  cercanas) y «🔎 Buscar ahora» en «Búscalo en internet» (`pideWeb()`). El
  flujo «Sube la base de datos» sube las dos funciones y prueba la IA con una
  pregunta real; el aviso de privacidad dice qué se manda a Anthropic. La IA (`auditor-ia`) solo redacta con lo que le entregan las
  fichas, y cada cifra de su respuesta se coteja contra ellas: si una no
  aparece, se tira; `buscar-web` solo devuelve enlaces de sitios oficiales y
  de una lista editorial de prensa. **Ninguna cifra fiscal vive en la base.**
  **Los códigos de acceso** (29-10-2026) abren la versión de prueba: `herramientas/acceso.py` arma el canje
  y el panel, y su candado (`acceso.js`, en el `<head>` de todas las páginas) solo se enciende con
  `CANDADO = True`; una página que deba abrir sin código va en `LIBRES`.
  **La portada de acceso** (`canjea-tu-codigo.html`, rediseño del autor, 22-11-2026; en la Ronda 7, sus cuatro ejes: fraudes, prevención de lavado, desvío de recursos y deuda pública, `EJES_ENTRADA`, **con números que se cuentan de la base al generar**, `monetizacion.contadores()`, y el botón «Solicita tu código» a la vista) conserva la acuarela y va limpia: «¿Quiénes somos?» (`QUIENES_ENTRADA`), las preguntas que aparecen una a una (`PREGUNTAS_ENTRADA`, todas en el HTML y quietas si el lector apagó la animación: **invitan a ver los documentos, nunca afirman una cifra ni culpan a un gobierno o a un partido**), el código al centro y las preguntas frecuentes (`FAQ_ENTRADA`), **iguales en la página y en su FAQPage** (JSON-LD con `WebSite` y `Organization`, más su canónica y Open Graph).
  **El control interno** (18-11-2026): el panel (`administracion-codigos.html`) va en pestañas (`HOJAS` de `acceso.py`): tablero de uso con
  gráficas, códigos (con Renovar), solicitudes, bitácora y mi acceso. La bitácora la escriben disparadores de la base: **una acción nueva de la
  administración sobre los códigos queda anotada sola; una tabla nueva de la administración necesita su disparador**. La medición de uso
  (`acceso.js`, `uso_eventos`) **nunca guarda la IP, lo que se escribe ni las preguntas al chat**, respeta «No rastrear» y GPC, no mide a la
  administración y se apaga en el aviso de privacidad (`#uso`): **si algún día mide algo más, el aviso cambia antes**. Todo cambio a
  `supabase/` pasa `python3 herramientas/prueba_base_datos.py` y, si toca
  las funciones, `deno check` y `deno test supabase/pruebas/`.

---

## 6. Tono al escribir de cara al lector

Formal, cálido y llano, sin renunciar al rigor técnico. El lector no es
especialista pero no es tonto: se le explica, no se le simplifica. Cada
afirmación fuerte va acompañada del artículo, el ramo o el documento que la
sostiene.

**Al lector se le habla de tú** (decisión del autor, 27-09-2026): la
plataforma le habla a una persona, no a un trámite. Las citas textuales de
leyes y documentos se dejan como están. En el motor, que comparte la
Enciclopedia, los textos van en `tuUd('versión usted', 'versión tú')`: el
auditor muestra la de tú. (Heredado de cuando compartía motor con la
Enciclopedia antigua, ya retirada.)
