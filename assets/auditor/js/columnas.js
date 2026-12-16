/* Auditavisión · Aprende › Noticias relevantes (09-10-2026; página propia,
   noticias-relevantes.html, desde el 11-10-2026).
   Columnas editoriales con datos curiosos de personajes y hechos del dinero
   público, en formato de periódico. Reúnen lo que fueron las secciones 5.2
   («Personajes relevantes») y 5.3 («Datos curiosos») de la Enciclopedia,
   retiradas el 27-09-2026 porque no citaban fuentes: aquí solo entra lo que
   se pudo verificar contra un documento oficial, y cada columna lista los
   suyos. Lo que no se pudo sostener se quedó fuera (ver CONTEXT.md).
   Regla editorial (AGENTS.md §2): presunción de inocencia, nada de
   adjetivos; un proceso no es una condena y una observación de la ASF «por
   aclarar» no es un robo probado. */
(function () {
  'use strict';

  var SEC_N = [['todas', 'Todas'], ['Al momento', 'Al momento'], ['Verificado', 'Verificamos']];
  var SEC_O = [['todas', 'Toda la Columna'], ['Personajes', 'Personajes'], ['Hechos', 'Hechos'], ['Historia', 'Historia']];
  /* Ilustración de cada sección cuando la columna no trae retrato. */
  var ILUS = { Personajes: ['🧑‍⚖️', 'tinta'], Hechos: ['🗂️', 'sepia'], Historia: ['📜', 'oliva'], Verificado: ['🔍', 'sepia'], 'Al momento': ['⏱️', 'tinta'] };

  /* Cada columna: {id, seccion, titulo, balazo, cuerpo[], dato_curioso,
     cifras[{valor, etq, estado, fuente, url}], fuentes[{nombre, url}],
     actualizado, icono?, imagen?{src, alt, credito}}.
     La sección «Verificado» (26-10-2026) coteja lo que circula en redes y
     trae además circula{red, cuenta, fecha, texto} y cotejo[{dice, res,
     explica, fuente, url, quien?, donde?}] y sigue[{que, url}] (qué falta
     revisar para seguir el dinero), con res: consta, matiz,
     no consta o pendiente. Un cotejo pendiente lleva quien y donde, y
     herramientas/pendientes.py lo anota en el Registro de pendientes
     (id red-<columna>-<n>).
     Derecho de réplica (Bloque 4, 27-10-2026): si una persona o empresa aludida
     pide aclarar un dato y procede, su texto va en replica[{quien, fecha, texto}]
     y se publica íntegro, sin comentarios ni apostillas (Ley de réplica, art. 6).
     Todas las columnas llevan al pie la liga para pedirla (derecho-de-replica.html).
     La postura (28-10-2026) es lo que la parte aludida dijo en su propio documento:
     postura[{quien, fecha, texto, url}], en sus palabras y sin calificarla.
     «Al momento» (pedido del autor, 28-10-2026): notas breves de lo que está pasando,
     con el mismo cotejo de Verificamos y además fecha, nota{medio, titulo, fecha, url},
     ejemplo{tit, txt, filas, nota}, datos[{ico, tx, url, de}] (lo que dice la
     plataforma: estado de resultados, salud financiera), glosario[{t, url}] y red (la
     búsqueda que se arma en buscadores y redes, rotulada «sin verificar»). Las escribe
     herramientas/integrar_al_momento.py; no se editan a mano.
     Hemeroteca (pedido del autor, 31-10-2026: «seguimiento como Animal Político, La Jornada…»):
     una nota puede traer medios[{medio, titulo, fecha, url}], cómo lo contaron otros medios.
     Solo titular, medio, fecha y liga, rotulados «sin verificar»; nunca el texto de la nota.
     #noticiasHemeroteca (Verifica una noticia) las junta por medio con su cotejo, y el chat
     reconoce sus ligas cuando el lector las pega (asistente_personajes.hemeroteca). */
  var RES = { 'consta': ['✅', 'Consta'], 'matiz': ['⚠️', 'Consta, con matices'], 'no consta': ['❌', 'Sin documento oficial'], 'pendiente': ['⏳', 'Pendiente'] };
  var COLUMNAS = [
 {
  "id": "diputados-bono-aguinaldo-diciembre-2026",
  "seccion": "Al momento",
  "icono": "🏛️",
  "temas": [
   "bono navideño",
   "bono navideno",
   "bono de los diputados",
   "bono a diputados",
   "bono de 30 mil",
   "bono extra de los diputados",
   "monederos electronicos",
   "330 mil",
   "331 mil"
  ],
  "fecha": "14-12-2026",
  "titulo": "El «bono navideño» de los diputados: los 330 mil pesos no son un bono y los 15 millones no son su costo; el bono de 30 mil no aparece en el Manual ni en el Presupuesto",
  "balazo": "Circula que los diputados se aprobaron «un bono de más de 330 mil pesos» que costará 15 millones. Son dos cuentas mezcladas: la dieta de $79,846.35 y el aguinaldo de 40 días ya estaban en el Manual y en el Presupuesto 2026; los 15 millones salen solo de un bono de $30,000 por curul que reporta la prensa y que no aparece en esos documentos.",
  "nota": {
   "medio": "MVS Noticias",
   "titulo": "Reciben diputados bono extra de 30 mil pesos al cierre del año",
   "fecha": "14-12-2026",
   "url": "https://mvsnoticias.com/nacional/2026/12/14/reciben-diputados-bono-de-30-mil-pesos-suman-331-mil-en-diciembre-756812.html"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@derechadiariomx",
   "fecha": "14-12-2026",
   "texto": "Diputados se aprobaron un bono navideño de más de 330 mil pesos entre salario, extras y aguinaldo, que costará un total de 15 millones de pesos al erario. Se aprobó en el último día de sesiones."
  },
  "cuerpo": [
   "Lo que sí está en un documento: la dieta y el aguinaldo. El Manual de remuneraciones 2026 de la Cámara de Diputados (Diario Oficial, 27 de febrero de 2026) fija la «Dieta Neta Mensual $79,846.35» y, en su Anexo 1, el «Aguinaldo de fin de año: 40 días de la dieta bruta». El Presupuesto 2026 (Anexo 23.3.4, publicado el 21 de noviembre de 2025) pone ese aguinaldo en $147,438 por curul y agrega $67,785 más como «Prestación I.S.R. de aguinaldo»: el impuesto del aguinaldo lo cubre la Cámara, no el diputado. El propio anexo avisa que son las percepciones de 2025. Nada de eso se aprobó en diciembre.",
   "Primer punto ciego: no es «un bono de 330 mil». La prensa llega a unos 331 mil pesos por diputado sumando todo lo de diciembre: la dieta, el aguinaldo, los apoyos de asistencia legislativa y de atención ciudadana y un bono extra de $30,000. Con documentos solo se sostienen los dos primeros: $79,846.35 de dieta neta más $147,438 de aguinaldo son $227,284.35 (cuenta nuestra, con el aguinaldo bruto del anexo). Los apoyos no están en el Manual, que deja fuera de la remuneración «los apoyos y los gastos sujetos a comprobación que sean propios del desarrollo del trabajo»; su monto de 2026 sigue pendiente.",
   "Segundo punto ciego: los 15 millones no cuadran con los 330 mil. $30,000 × 500 curules da exactamente $15 millones: es el costo del bono extra que reporta la prensa, no el de todo lo que la misma nota le atribuye a cada diputado. Si cada curul recibiera los 331 mil pesos, serían unos $165.5 millones (cuenta nuestra sobre una cifra de prensa). Quien junta las dos cifras en una frase hace ver más chico el gasto de diciembre y más grande el bono.",
   "Lo que no está en ningún documento que hayamos podido abrir: el bono de $30,000. No aparece en el Manual ni en el Presupuesto: el Anexo 23.3.4 trae en cero las percepciones extraordinarias, la gratificación de fin de año y la ayuda para despensa del puesto de diputado. Solo lo reporta la prensa, que habla de monederos electrónicos de una empresa privada. No decimos que sea ilegal: decimos que falta el acuerdo que lo autorizó y el contrato.",
   "Por qué importa que conste. La Constitución cuenta como remuneración «toda percepción en efectivo o en especie», bonos incluidos (art. 127, fracción I), y ordena que «Las remuneraciones y sus tabuladores serán públicos, y deberán especificar y diferenciar la totalidad de sus elementos fijos y variables tanto en efectivo como en especie» (fracción V). Un bono en monederos es una percepción en especie: si se pagó, debe poder leerse en un documento público. Sobre el «último día de sesiones»: el primer periodo ordinario termina a más tardar el 15 de diciembre (art. 66); que el bono se haya autorizado ese día no consta."
  ],
  "ejemplo": {
   "tit": "Cuatro cuentas que no son la misma",
   "txt": "Con las 500 curules de la Constitución (art. 52). Las dos primeras salen de documentos; la tercera y la cuarta, de cifras de prensa, y así se rotulan.",
   "filas": [
    [
     "El aguinaldo de las 500 curules (documento)",
     "$73.7 millones",
     "$147,438 × 500"
    ],
    [
     "El impuesto de ese aguinaldo, que cubre la Cámara (documento)",
     "$33.9 millones",
     "$67,785 × 500"
    ],
    [
     "El bono extra que reporta la prensa",
     "$15 millones",
     "$30,000 × 500"
    ],
    [
     "Todo diciembre, según la suma de la prensa",
     "$165.5 millones",
     "$331 mil × 500"
    ]
   ],
   "nota": "Las cifras del anexo son las percepciones de 2025, como él mismo aclara; el aguinaldo es bruto. Las dos últimas filas no son datos de la plataforma: son cuentas sobre lo que circuló."
  },
  "cotejo": [
   {
    "dice": "Los diputados se aprobaron un bono de más de 330 mil pesos entre salario, extras y aguinaldo",
    "res": "matiz",
    "explica": "No es un bono: es la suma de lo que un diputado cobra en diciembre. La dieta neta de $79,846.35 y el aguinaldo de 40 días de dieta bruta ($147,438 en el Presupuesto) ya estaban fijados; los apoyos y el bono extra de $30,000 que completan la suma no están en el Manual ni en el Presupuesto.",
    "fuente": "Manual de remuneraciones de la Cámara de Diputados 2026 (DOF 27-02-2026), p. 144 y Anexo 1",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/marjur/marco/Dip_manual_remun_27feb26.pdf"
   },
   {
    "dice": "Costará un total de 15 millones de pesos al erario",
    "res": "matiz",
    "explica": "Los 15 millones son $30,000 × 500 curules: solo el bono extra que reporta la prensa. Solo el aguinaldo que sí está en el Presupuesto suma $73.7 millones, más $33.9 millones del impuesto que cubre la Cámara (cuentas nuestras).",
    "fuente": "PEF 2026, Anexo 23.3.4 (DOF 21-11-2025, p. 68)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/ref/pef_2026/PEF_2026_orig_21nov25.pdf"
   },
   {
    "dice": "El bono se aprobó en el último día de sesiones",
    "res": "pendiente",
    "explica": "La dieta y el aguinaldo no se aprobaron ese día: vienen del Presupuesto y del Manual 2026. Del bono extra de $30,000 no hay acuerdo, acta ni contrato a la vista: solo notas de prensa.",
    "fuente": "Cámara de Diputados, Gaceta Parlamentaria",
    "url": "https://gaceta.diputados.gob.mx/",
    "quien": "A la Cámara de Diputados le toca publicar el acuerdo de su órgano de gobierno o de su Comité de Administración que autorizó el bono y el contrato de los monederos electrónicos. Además, falta de la plataforma: la Gaceta Parlamentaria no abre desde nuestra sesión.",
    "donde": "https://gaceta.diputados.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (lo que circula)",
    "titulo": "Publicación de @derechadiariomx sobre el «bono navideño» de los diputados",
    "fecha": "14-12-2026",
    "url": "https://www.instagram.com/p/Dg8b3Yshi9Q/"
   },
   {
    "medio": "MVS Noticias",
    "titulo": "Reciben diputados bono extra de 30 mil pesos al cierre del año",
    "fecha": "14-12-2026",
    "url": "https://mvsnoticias.com/nacional/2026/12/14/reciben-diputados-bono-de-30-mil-pesos-suman-331-mil-en-diciembre-756812.html"
   },
   {
    "medio": "El Mañana",
    "titulo": "Se autorizan en San Lázaro bono extra de 30 mil pesos",
    "fecha": "",
    "url": "https://www.elmanana.com/noticias/nacional/legisladores-reciben-bono-navideno-de-30-mil/6219656"
   },
   {
    "medio": "Sopitas",
    "titulo": "Diputados se dan bono navideño de 30 mil pesos y cierran el año con más de 331 mil pesos",
    "fecha": "",
    "url": "https://www.sopitas.com/noticias/diputados-bono-navideno-cierran-el-ano-331-mil-pesos/"
   }
  ],
  "datos": [
   {
    "ico": "⚖️",
    "tx": "Tú contra ellos: tu sueldo frente al de un diputado",
    "url": "herramienta-calculadora-compara.html",
    "de": "Con la dieta del Manual 2026 y el anexo del Presupuesto, cada cifra con su página."
   },
   {
    "ico": "🏛️",
    "tx": "El Poder Legislativo en datos",
    "url": "datos-poder-legislativo.html",
    "de": "Cuántos son, cómo se eligen y cuánto cuesta el Congreso."
   }
  ],
  "glosario": [
   {
    "t": "Dieta Legislativa",
    "url": "glosario.html#Dieta-Legislativa"
   },
   {
    "t": "Aguinaldo",
    "url": "glosario.html#Aguinaldo"
   },
   {
    "t": "Remuneración Total Anual Neta",
    "url": "glosario.html#Remuneracion-Total-Anual-Neta"
   }
  ],
  "red": "diputados bono navideño 30 mil pesos monederos electrónicos 331 mil diciembre",
  "sigue": [
   {
    "que": "El acuerdo que autorizó el bono extra y el contrato de los monederos electrónicos",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "Cuánto reciben en 2026 por asistencia legislativa y atención ciudadana: la Cámara no lo publica en su Manual",
    "url": "https://www.diputados.gob.mx/"
   },
   {
    "que": "El Manual de remuneraciones 2027 y el anexo del Presupuesto 2027: si traen el bono",
    "url": "https://dof.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Manual de remuneraciones de la Cámara de Diputados 2026 (DOF 27-02-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/marjur/marco/Dip_manual_remun_27feb26.pdf"
   },
   {
    "nombre": "PEF 2026, Anexo 23.3.4, remuneración total anual del puesto de diputado federal (DOF 21-11-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/ref/pef_2026/PEF_2026_orig_21nov25.pdf"
   },
   {
    "nombre": "Constitución, arts. 52, 66 y 127, fracciones I y V",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Punto de partida: MVS Noticias (14-12-2026)",
    "url": "https://mvsnoticias.com/nacional/2026/12/14/reciben-diputados-bono-de-30-mil-pesos-suman-331-mil-en-diciembre-756812.html"
   }
  ],
  "actualizado": "14-12-2026"
 },
 {
  "id": "imss-viabilidad-2035-reservas-pasivo-laboral",
  "seccion": "Al momento",
  "icono": "🏥",
  "temas": [
   "viabilidad financiera del imss",
   "suficiencia financiera del imss",
   "reservas del imss",
   "fondo laboral",
   "pasivo laboral del imss",
   "asamblea general del imss",
   "imss hasta 2035",
   "imss 2035"
  ],
  "fecha": "10-12-2026",
  "titulo": "IMSS «viable hasta 2035»: consta, pero su horizonte se acortó y las reservas incluyen el fondo de pensiones de su personal",
  "balazo": "El director del IMSS dijo en su 117 Asamblea General que la suficiencia financiera llega hasta 2035 y que hay 635 mil millones de pesos. Las dos cifras están en su comunicado. Lo que casi nadie contó está en el Informe del propio Instituto: el horizonte venía de más de 13 años y hoy es de 10, la cifra suma el Fondo Laboral y del otro lado hay un pasivo laboral de 2.51 billones.",
  "nota": {
   "medio": "La Jornada",
   "titulo": "El IMSS aseguró que mantiene su viabilidad financiera hasta 2035, con reservas superiores a 635 mil millones de pesos",
   "fecha": "10-12-2026",
   "url": "https://www.instagram.com/lajornadaonline/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@lajornadaonline",
   "fecha": "10-12-2026",
   "texto": "«El IMSS aseguró que mantiene su viabilidad financiera hasta 2035, con reservas superiores a 635 mil millones de pesos, informó su director, Zoé Robledo, durante la 117 Asamblea General Ordinaria. Reconoció que este año hubo protestas, errores y casos que generaron indignación. Destacó que se han entregado 660 millones de piezas de medicamentos y se avanza en la basificación de más de 10 mil trabajadores de la salud, además de la compra de equipo médico de alta especialidad. Claudia Sheinbaum defendió el fortalecimiento del instituto y la recuperación de los servicios públicos de salud.»"
  },
  "cuerpo": [
   "Lo que se dijo. El 9 de diciembre de 2026 el IMSS celebró su 117 Asamblea General Ordinaria en Palacio Nacional. Su Comunicado 631/2026 recoge la frase del director general: «En 2012, la suficiencia financiera del IMSS alcanzaba para tres años; hoy llega hasta 2035». Y sobre el dinero guardado: «hace siete años recibió un Instituto con reservas por 268 mil millones de pesos; en 2026, entre reservas y Fondo Laboral, suman 635 mil millones».",
   "Primer punto ciego: el horizonte se acortó. La comparación con 2012 es cierta, pero no es la más cercana. El Informe que el propio IMSS manda al Ejecutivo y al Congreso (2025-2026, capítulo X) dice que en los últimos años sus horizontes de suficiencia, «en promedio, superaron los 13 años», y que hoy «el horizonte de suficiencia financiera estimado en 10 años ya considera el impacto de la inversión estratégica que se encuentra en marcha». El Instituto lo explica por lo que decidió invertir en hospitales, equipo y personal. «Viable hasta 2035» quiere decir que, con su propio modelo, hasta ese año los ingresos y las reservas alcanzan para el gasto; no es una garantía ni dice qué pasa después.",
   "Segundo punto ciego: no todo son reservas. La nota dice «reservas superiores a 635 mil millones»; el comunicado dice que «entre reservas y Fondo Laboral» suman esa cifra, aunque su propio balazo la resume como «cuenta con reservas por 635 mil millones de pesos». El Fondo Laboral es el dinero apartado para las jubilaciones y pensiones de las y los trabajadores del propio IMSS: su Subcuenta 1 «es una reserva constituida por el IMSS para financiar el plan de pensiones del Régimen de Jubilaciones y Pensiones» y los recursos de su Subcuenta 2, al cierre de 2025, «incrementaron a 173,498 millones de pesos» (Informe, capítulo VIII). Ese dinero ya tiene destino.",
   "Tercer punto ciego: el otro lado de la balanza. El mismo capítulo VIII dice que el valor presente de las obligaciones laborales del IMSS como patrón «pasó de 2.06 billones de pesos en diciembre de 2024 a 2.51 billones de pesos al 31 de diciembre de 2025, lo que significa un aumento del 45 %»; de ese total, 2.36 billones son del Régimen de Jubilaciones y Pensiones. Dos precisiones. Una: con esas dos cifras el aumento es de 21.8 % (cuenta nuestra); el 45 % que imprime el Informe no sale de ellas. Dos: el Informe aclara que el salto se debe a la tasa con la que se trae a valor de hoy la obligación, y que «esto no implica que el pago anual futuro que realizará el IMSS correspondiente al pasivo laboral disminuya o aumente en función de la tasa». Lo que sí crece es el pago de cada año: el Informe estima que «en 2040 se alcanzará un gasto anual máximo de 182,607 millones de pesos de 2025».",
   "Lo que el Informe pone como riesgo. Entre los riesgos de financiamiento, el capítulo X destaca el «déficit estructural del Seguro de Enfermedades y Maternidad», que es el seguro que paga la atención médica.",
   "Medicamentos, plazas y equipo: constan como anuncio. El comunicado dice que «en lo que va del año se han entregado 660 millones de piezas de medicamentos» y que «diariamente se surten 615 mil recetas en mil 527 farmacias», sin fecha de corte y sin decir cuántas recetas se surtieron completas: piezas entregadas no es abasto. Sobre las plazas, la nota dice que «se avanza»; el comunicado lo da por hecho: «se ha basificado a 10 mil 939 trabajadoras y trabajadores adicionales a los 8 mil 200 que recibieron su plaza este año». Y del equipo da la lista de 2026 (68 tomógrafos, 12 resonancias magnéticas, 3 aceleradores lineales, 17 angiógrafos, 67 mastógrafos), sin montos.",
   "Lo que reconoció. El comunicado dice que el director reconoció que el IMSS estuvo en las noticias por «marchas, protestas, errores que se corrigieron y casos que indignaron», sin detallar cuáles. Del mensaje de la Presidenta, el comunicado solo dice que la Asamblea fue «encabezada por la Presidenta de México, Claudia Sheinbaum Pardo, en Palacio Nacional»; su discurso no lo hemos cotejado."
  ],
  "ejemplo": {
   "tit": "Lo guardado frente a lo que el IMSS debe a su personal",
   "txt": "Con las dos cifras que da el propio IMSS: la del comunicado y la del capítulo VIII de su Informe 2025-2026.",
   "filas": [
    [
     "Reservas más Fondo Laboral (comunicado, 2026)",
     "635 mil millones de pesos",
     "Cifra del Comunicado 631/2026"
    ],
    [
     "Obligaciones laborales a valor de hoy (cierre de 2025)",
     "2.51 billones de pesos",
     "Cifra del Informe, capítulo VIII"
    ],
    [
     "Por cada peso de esas obligaciones hay guardados",
     "25 centavos",
     "635 ÷ 2,510 × 100"
    ],
    [
     "Aumento del pasivo de 2024 a 2025",
     "21.8 %",
     "(2.51 ÷ 2.06 − 1) × 100"
    ]
   ],
   "nota": "Es una cuenta derivada y mezcla dos fechas (2026 y cierre de 2025). No quiere decir que hoy falte el resto: esas obligaciones se pagan año con año, durante décadas, sobre todo con las cuotas; y de los 635 mil millones, una parte son reservas de los seguros, que tienen otro destino."
  },
  "cotejo": [
   {
    "dice": "El IMSS mantiene su viabilidad financiera hasta 2035",
    "res": "matiz",
    "explica": "Consta en el comunicado y en el Informe 2025-2026 (horizonte de 10 años). El matiz: el propio Informe dice que en los últimos años el horizonte superó en promedio los 13 años; hoy es menor, por la inversión en marcha.",
    "fuente": "IMSS, Comunicado 631/2026 e Informe al Ejecutivo y al Congreso 2025-2026, capítulo X",
    "url": "https://www.imss.gob.mx/sites/all/statics/pdf/informes/20252026/14-Cap10.pdf"
   },
   {
    "dice": "Tiene reservas superiores a 635 mil millones de pesos",
    "res": "matiz",
    "explica": "El comunicado dice que «entre reservas y Fondo Laboral, suman 635 mil millones»: no son solo reservas ni dice «superiores». El Fondo Laboral respalda las pensiones del personal del propio IMSS.",
    "fuente": "IMSS, Comunicado 631/2026",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631"
   },
   {
    "dice": "Cuánto de los 635 mil millones es cada reserva y cuánto el Fondo Laboral",
    "res": "pendiente",
    "explica": "El comunicado da solo la suma. El capítulo VIII del Informe da la Subcuenta 2 del Fondo Laboral al cierre de 2025: 173,498 millones de pesos.",
    "fuente": "IMSS, informes y estadísticas",
    "url": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas",
    "quien": "Falta de la plataforma: el IMSS publica el detalle de sus reservas y del Fondo Laboral en su Informe al Ejecutivo y al Congreso y en sus informes de inversiones, pero todavía no cotejamos ese desglose contra los 635 mil millones.",
    "donde": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas"
   },
   {
    "dice": "Se han entregado 660 millones de piezas de medicamentos",
    "res": "pendiente",
    "explica": "Consta que el IMSS lo dijo («en lo que va del año»). No hay todavía una estadística publicada para comprobarlo, ni el porcentaje de recetas surtidas completas.",
    "fuente": "IMSS, Comunicado 631/2026",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631",
    "quien": "El IMSS no acompañó la cifra con su fecha de corte ni con el porcentaje de recetas surtidas completas; su Memoria Estadística de 2026 todavía no se publica.",
    "donde": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas"
   },
   {
    "dice": "Se avanza en la basificación de más de 10 mil trabajadores de la salud",
    "res": "matiz",
    "explica": "El comunicado lo da como hecho y con otra cuenta: 10 mil 939 basificados, adicionales a los 8 mil 200 que recibieron su plaza este año.",
    "fuente": "IMSS, Comunicado 631/2026",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631"
   },
   {
    "dice": "Se compró equipo médico de alta especialidad",
    "res": "consta",
    "explica": "El comunicado da la lista de lo adquirido en 2026 (tomógrafos, resonancias, aceleradores lineales, angiógrafos y mastógrafos), sin montos.",
    "fuente": "IMSS, Comunicado 631/2026",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631"
   },
   {
    "dice": "El director reconoció protestas, errores y casos que generaron indignación",
    "res": "consta",
    "explica": "El comunicado lo dice casi con esas palabras, sin detallar cuáles errores ni cuáles casos.",
    "fuente": "IMSS, Comunicado 631/2026",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631"
   },
   {
    "dice": "Claudia Sheinbaum defendió el fortalecimiento del instituto",
    "res": "pendiente",
    "explica": "El comunicado del IMSS solo dice que la Presidenta encabezó la Asamblea en Palacio Nacional; no recoge su mensaje.",
    "fuente": "Presidencia de la República",
    "url": "https://www.gob.mx/presidencia",
    "quien": "Falta de la plataforma: la versión estenográfica del mensaje de la Presidenta la publica la Presidencia, y su página no abre desde nuestra sesión.",
    "donde": "https://www.gob.mx/presidencia"
   }
  ],
  "medios": [
   {
    "medio": "Milenio",
    "titulo": "IMSS proyecta suficiencia financiera para 2035; Sheinbaum da respaldo",
    "fecha": "",
    "url": "https://www.milenio.com/politica/imss-proyecta-suficiencia-financiera-2035-sheinbaum-da-respaldo"
   },
   {
    "medio": "La Crónica de Hoy",
    "titulo": "CSP: el IMSS es la institución de salud más importante del continente americano",
    "fecha": "09-12-2026",
    "url": "https://www.cronica.com.mx/nacional/2026/12/09/csp-el-imss-es-la-institucion-de-salud-mas-importante-del-continente-americano/"
   }
  ],
  "datos": [
   {
    "ico": "🩺",
    "tx": "El IMSS: lo que cuesta y lo que resuelve",
    "url": "datos-salud-imss.html",
    "de": "Su gasto en salud, sus consultas y cirugías, y lo que anuncia contra lo que registra su propia estadística."
   },
   {
    "ico": "📖",
    "tx": "Auditoría en imágenes: el IMSS y su viabilidad",
    "url": "auditoria-imss-viabilidad-2035.html",
    "de": "Este cotejo en imágenes: lo guardado frente al pasivo laboral, con cada cifra y su documento."
   },
   {
    "ico": "📖",
    "tx": "Auditoría en imágenes: los medicamentos del IMSS",
    "url": "auditoria-medicamentos-imss.html",
    "de": "La investigación de la plataforma sobre la compra y el abasto de medicamentos."
   },
   {
    "ico": "📖",
    "tx": "Auditoría en imágenes: el IMSS-Bienestar y sus proveedores",
    "url": "auditoria-imss-bienestar-proveedores.html",
    "de": "Lo que reclaman los proveedores, rotulado como lo que circuló, junto a su presupuesto y sus contratos."
   }
  ],
  "glosario": [
   {
    "t": "Instituto Mexicano del Seguro Social",
    "url": "glosario.html#Instituto-Mexicano-del-Seguro-Social"
   },
   {
    "t": "Pasivo Contingente",
    "url": "glosario.html#Pasivo-Contingente"
   }
  ],
  "red": "IMSS suficiencia financiera 2035 reservas Fondo Laboral pasivo laboral Asamblea General",
  "sigue": [
   {
    "que": "El desglose de los 635 mil millones: cada reserva y cada subcuenta del Fondo Laboral",
    "url": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas"
   },
   {
    "que": "La Memoria Estadística 2026 del IMSS, para comprobar las piezas de medicamentos y las recetas surtidas",
    "url": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas"
   },
   {
    "que": "El horizonte de suficiencia del Informe 2026-2027 (se entrega al Congreso a mitad de año): si sigue en 2035 o se mueve",
    "url": "https://www.imss.gob.mx/conoce-al-imss/informes-estadisticas"
   }
  ],
  "fuentes": [
   {
    "nombre": "IMSS, Comunicado 631/2026 (09-12-2026)",
    "url": "https://www.imss.gob.mx/prensa/archivo/202612/631"
   },
   {
    "nombre": "IMSS, Informe al Ejecutivo Federal y al Congreso de la Unión 2025-2026, capítulo X: Principales riesgos identificados y conclusiones",
    "url": "https://www.imss.gob.mx/sites/all/statics/pdf/informes/20252026/14-Cap10.pdf"
   },
   {
    "nombre": "IMSS, Informe al Ejecutivo Federal y al Congreso de la Unión 2025-2026, capítulo VIII: Pasivos laborales y otros pasivos contingentes",
    "url": "https://www.imss.gob.mx/sites/all/statics/pdf/informes/20252026/12-Cap08.pdf"
   },
   {
    "nombre": "Punto de partida: publicación de La Jornada en Instagram (10-12-2026)",
    "url": "https://www.instagram.com/lajornadaonline/"
   }
  ],
  "actualizado": "10-12-2026"
 },
 {
  "id": "ley-catastral-predial-valor-catastral",
  "seccion": "Al momento",
  "icono": "🏠",
  "temas": [
   "ley catastral",
   "ley de catastro",
   "ley general de catastro",
   "armonizacion catastral",
   "clave unica catastral",
   "cedula unica catastral",
   "plataforma catastral"
  ],
  "fecha": "10-12-2026",
  "titulo": "Ley catastral: no toca la tasa del predial ni la fórmula del valor catastral, pero sí manda poner al día el catastro",
  "balazo": "Circula que la nueva ley catastral «no modifica la forma del cálculo del valor catastral» ni «la tasa o tarifas del impuesto predial». Es cierto: la ley ni siquiera trae esas palabras. El punto ciego es otro: ordena mantener al día la cartografía y la información de cada predio, y de esos datos sale la base sobre la que tu municipio cobra.",
  "nota": {
   "medio": "Telediario",
   "titulo": "¿Subirá el predial? Esto dice la nueva Ley Catastral; aquí TODOS los cambios que implica",
   "fecha": "",
   "url": "https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026"
  },
  "circula": {
   "red": "Video en redes sociales",
   "cuenta": "Video en redes sociales (nos llegó su texto, sin la liga)",
   "fecha": "diciembre de 2026",
   "texto": "«El valor catastral se determina partiendo de lo que es la superficie del suelo y las construcciones adheridas a él. Es importante señalar que esta nueva ley no propone modificar la forma del cálculo del valor catastral, ni siquiera modifica la tasa o tarifas del impuesto predial. […] su objetivo es modernizar las plataformas digitales para que se permitan homologar todos los registros y tener bases consistentes de los valores de los inmuebles.»"
  },
  "cuerpo": [
   "De qué ley se habla. La Ley General para el Fortalecimiento y Armonización Catastral y Registral se publicó en el Diario Oficial el 23 de octubre de 2026 y entró en vigor al día siguiente. Su objeto, en sus palabras, es «fortalecer, modernizar, homologar, actualizar e interoperar los catastros y los registros públicos de la propiedad» (art. 1). Crea dos plataformas digitales, una Clave Única Catastral para cada predio y una cédula que la une con su folio del Registro Público.",
   "Lo que el video dice bien. La ley no fija tasas, tarifas ni cuotas, y no dice cómo se calcula el valor de un inmueble: esas palabras no aparecen en su texto. Además manda aplicar su plan «con pleno respeto al ámbito competencial de los municipios en términos del artículo 115 de la Constitución» (art. 12). Ese artículo de la Constitución deja a cada ayuntamiento proponer a su congreso local las cuotas, las tarifas y las tablas de valores de suelo y construcción con las que se cobra el predial. Por eso cada municipio tiene su propia cuenta, y esta ley no la cambia.",
   "El punto ciego: la tasa no es todo el recibo. El predial sale de aplicar la tarifa de tu municipio al valor que el catastro tiene anotado de tu predio. La ley no mueve la tarifa, pero sí obliga a las autoridades catastrales a «Mantener actualizada su cartografía catastral» (art. 8), encarga a una agencia federal «Supervisar que las Autoridades Catastrales mantengan actualizada su cartografía catastral» (art. 7) y pone entre sus metas «Impulsar la actualización permanente de la información catastral» (art. 11). Si el catastro tenía tu terreno con menos metros o sin una construcción que sí existe, al ponerse al día cambia la base, y con la misma tarifa el recibo puede subir. La ley no lo ordena ni dice cuánto: lo abre.",
   "El predial sí está en la ley. Decir que solo «moderniza plataformas» se queda corto: la plataforma de los municipios trae un «Módulo de gestión del impuesto predial» (art. 17) y otro de pagos digitales, y el primer principio de la ley habla de «medidas recaudatorias» (art. 3). Los trámites se harán con Llave MX, la identificación digital ligada a la CURP (art. 18).",
   "Lo que tampoco consta: que vaya a subir al doble. Algunos medios lo publicaron así. En el texto de la ley no hay un aumento, un porcentaje ni una orden de igualar el valor catastral al comercial. Cuánto cambie un recibo, si cambia, lo decidirán el catastro de cada municipio y las tablas de valores que apruebe su congreso.",
   "Lo que falta por verse. Las plataformas deben adoptarse «a más tardar el 31 de diciembre de 2026, a fin de que entren en operación el 1 de enero de 2027», pero «conforme al calendario que dé a conocer la Agencia» (transitorio Quinto); los lineamientos de la clave única tenían treinta días hábiles para salir (transitorio Tercero) y los congresos locales, ciento ochenta días para adecuar sus leyes (transitorio Sexto). Todo, sin dinero federal nuevo: «no se autorizarán recursos adicionales» (transitorio Octavo). Y una advertencia de la propia ley: la clave única «no constituirá, por sí misma, prueba plena de propiedad, posesión, superficie o colindancias» (art. 28).",
   "Qué puedes hacer tú. Revisa en tu recibo o en tu catastro qué superficie de terreno y de construcción tienen anotada: si coincide con la realidad, la puesta al día no debería moverte la base. La cuenta de tu municipio, con su ley de este año, está en el simulador del predial de la plataforma. Esto no es una asesoría."
  ],
  "cotejo": [
   {
    "dice": "La nueva ley no modifica la forma del cálculo del valor catastral",
    "res": "consta",
    "explica": "La ley no define el valor catastral ni cómo se calcula: la palabra «valor» no aparece en su texto. Eso sigue en las leyes locales y en las tablas de valores de cada municipio (Constitución, art. 115, fracción IV).",
    "fuente": "Ley General para el Fortalecimiento y Armonización Catastral y Registral (DOF 23-10-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf"
   },
   {
    "dice": "Ni siquiera modifica la tasa o tarifas del impuesto predial",
    "res": "consta",
    "explica": "No trae tasas, tarifas ni cuotas, y su art. 12 manda respetar la competencia de los municipios conforme al art. 115 de la Constitución. Pero la tasa no es todo el recibo: también cuenta la base, que sale de los datos del catastro.",
    "fuente": "Ley General para el Fortalecimiento y Armonización Catastral y Registral, art. 12",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf"
   },
   {
    "dice": "Su objetivo es modernizar las plataformas digitales para homologar los registros",
    "res": "matiz",
    "explica": "Es parte de su objeto, no todo: el art. 1 también dice «actualizar» los catastros; los arts. 7, 8 y 11 mandan mantener al día la cartografía y la información catastral, y la plataforma municipal incluye un módulo de gestión del impuesto predial (art. 17).",
    "fuente": "Ley General para el Fortalecimiento y Armonización Catastral y Registral, arts. 1, 7, 8, 11 y 17",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf"
   },
   {
    "dice": "Con la nueva ley el predial puede subir al doble (lo que también circula)",
    "res": "no consta",
    "explica": "La ley no trae un aumento, un porcentaje ni la orden de igualar el valor catastral al comercial. Que un recibo cambie depende de lo que el catastro de cada municipio actualice y de sus tablas de valores.",
    "fuente": "Ley General para el Fortalecimiento y Armonización Catastral y Registral",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf"
   },
   {
    "dice": "Las plataformas y la clave única operan desde el 1 de enero de 2027",
    "res": "pendiente",
    "explica": "La ley lo ordena (transitorio Quinto), pero conforme a un calendario que debe publicar la Agencia de Transformación Digital y Telecomunicaciones, y con lineamientos que tenían treinta días hábiles para salir (transitorio Tercero).",
    "fuente": "Diario Oficial de la Federación",
    "url": "https://dof.gob.mx/",
    "quien": "Falta de la plataforma: todavía no cotejamos en el Diario Oficial si ya salieron los lineamientos y el calendario. A quien le toca publicarlos es a la Agencia de Transformación Digital y Telecomunicaciones, y los de la clave única, junto con la SEDATU.",
    "donde": "https://dof.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Telediario",
    "titulo": "¿Subirá el predial? Esto dice la nueva Ley Catastral; aquí TODOS los cambios que implica",
    "fecha": "",
    "url": "https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026"
   },
   {
    "medio": "Xataka México",
    "titulo": "Es oficial: México tiene una nueva Ley Catastral. Esto sucederá con las casas y terrenos en 2027",
    "fecha": "",
    "url": "https://www.xataka.com.mx/legislacion-y-derechos/oficial-mexico-tiene-nueva-ley-catastral-esto-sucedera-casas-terrenos-2027"
   },
   {
    "medio": "IDC Online",
    "titulo": "Nueva Ley Catastral: Trámites digitales y Clave Única",
    "fecha": "26-10-2026",
    "url": "https://idconline.mx/corporativo/2026/10/26/nueva-ley-catastral-tramites-digitales-y-clave-unica"
   },
   {
    "medio": "Ruptura 360",
    "titulo": "Nueva Ley Catastral en México: por qué tu pago de predial podría subir al doble",
    "fecha": "",
    "url": "https://ruptura360.mx/periodismo-de-servicio/ley-armonizacion-catastral-registral-mexico-predial/"
   }
  ],
  "datos": [
   {
    "ico": "🏠",
    "tx": "Simulador del predial",
    "url": "herramienta-calculadora-predial.html",
    "de": "La cuenta de tu municipio con su Ley de Ingresos de este año, artículo por artículo."
   },
   {
    "ico": "⚖️",
    "tx": "Las leyes del dinero en los tres niveles",
    "url": "marco-legal-tres-niveles.html",
    "de": "Qué ley rige el dinero federal, el estatal y el municipal, y quién la aprueba."
   }
  ],
  "glosario": [
   {
    "t": "Impuesto Predial",
    "url": "glosario.html#Impuesto-Predial"
   }
  ],
  "red": "Ley General Fortalecimiento Armonización Catastral Registral predial valor catastral Clave Única",
  "sigue": [
   {
    "que": "Los lineamientos de la Clave Única Catastral y de los planes nacionales (treinta días hábiles desde el 24-10-2026)",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "El calendario de la Agencia para que cada catastro adopte las plataformas",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Las reformas de cada congreso local (ciento ochenta días) y las tablas de valores de 2027 de cada municipio",
    "url": "marco-legal-tres-niveles.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley General para el Fortalecimiento y Armonización Catastral y Registral (DOF 23-10-2026; texto vigente, Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGFACR.pdf"
   },
   {
    "nombre": "Constitución, art. 115, fracción IV (texto vigente, Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Pendiente: lineamientos y calendario de la Agencia de Transformación Digital y Telecomunicaciones (Diario Oficial)",
    "url": "https://dof.gob.mx/"
   },
   {
    "nombre": "Punto de partida: el texto de un video que circula en redes, y Telediario",
    "url": "https://www.telediario.mx/comunidad/subira-el-predial-por-la-ley-catastral-2026"
   }
  ],
  "actualizado": "10-12-2026"
 },
 {
  "id": "veracruz-dano-moral-juicio-civil-14-millones",
  "seccion": "Al momento",
  "icono": "⚖️",
  "temas": [
   "dano moral",
   "exhibir una mansion",
   "embargo de cuentas",
   "embargaron las cuentas",
   "juicio de nahle",
   "demanda de nahle",
   "nahle y el empresario",
   "1365 2024"
  ],
  "fecha": "09-12-2026",
  "titulo": "Veracruz: la condena de 14 millones no es por un «delito»; es un juicio civil por daño moral, y su sentencia no es pública",
  "balazo": "Circula que un empresario fue «condenado por el delito de exhibir una mansión» de la gobernadora Rocío Nahle. Según la prensa, es un juicio civil por daño moral (expediente 1365/2024): se paga con dinero, no con cárcel. El monto, el embargo y cómo se notificó la demanda solo los cuentan las partes y los medios: la sentencia no está en un portal público.",
  "nota": {
   "medio": "AM",
   "titulo": "Juicio por daño moral congela cuentas de empresario tras caso Nahle",
   "fecha": "09-12-2026",
   "url": "https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "publicaciones que mencionan a @rocionahle",
   "fecha": "diciembre de 2026",
   "texto": "Condenan a un empresario por el «delito» de exhibir una mansión de la gobernadora de Veracruz: deberá pagar 14 millones de pesos y le embargaron sus cuentas."
  },
  "cuerpo": [
   "Lo que pasó, según la prensa. La gobernadora de Veracruz, Rocío Nahle, demandó en 2024 por daño moral a un empresario que durante la campaña publicó señalamientos sobre propiedades que le atribuye. Los medios reportan que el juicio es el ordinario civil 1365/2024, que la sentencia de marzo de 2025 lo condenó a pagar cerca de 14 millones de pesos y que en diciembre de 2026 el empresario dijo que sus cuentas bancarias quedaron inmovilizadas. La gobernadora confirmó el embargo, según esas notas.",
   "El primer punto ciego: no es un delito. Un juicio civil por daño moral no lo lleva una fiscalía ni termina en cárcel: lo promueve quien se dice afectado y, si gana, se le paga una indemnización. La Constitución separa los juicios «del orden criminal» de los «del orden civil» (art. 14) y dice que «nadie puede ser aprisionado por deudas de carácter puramente civil» (art. 17). Decir «condenado por el delito de» confunde las dos vías.",
   "El segundo: nadie ha enseñado la sentencia. El monto, la fecha, el juzgado y el embargo vienen de lo que dicen las partes y de lo que publican los medios. Mientras el Poder Judicial de Veracruz no ponga a la vista la versión pública, van como pendientes; tampoco consta si hay una apelación o un amparo en trámite.",
   "Las dos posturas, en sus términos. El empresario sostiene que no fue notificado para defenderse, que no se retracta y que mantiene denuncias ante la Fiscalía General de la República; medios de 2025 reportaron que el juzgado lo declaró en rebeldía por no contestar. La gobernadora sostiene que el juicio siguió su curso, que las publicaciones la difamaron, y dijo que el dinero se destinará a la sierra de Huayacocotla. Ninguna de las dos cosas está probada aquí: una denuncia no es una condena, y una sentencia civil no prueba ni desmiente lo que se denunció por la vía penal.",
   "A quién no nombramos. El demandado es un particular: no es servidor público ni buscó un cargo, y ningún documento oficial que hayamos abierto lo nombra. La prensa sí lo hace; aquí no, por regla de la plataforma."
  ],
  "cotejo": [
   {
    "dice": "Lo condenaron por el «delito» de exhibir una mansión",
    "res": "matiz",
    "explica": "Según todas las notas, es un juicio civil por daño moral, no un proceso penal: no hay delito ni pena de cárcel, sino una indemnización. La Constitución distingue los juicios del orden criminal de los del orden civil y prohíbe la prisión por deudas puramente civiles. La sentencia misma sigue sin versión pública.",
    "fuente": "Constitución, arts. 14 y 17",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "dice": "Deberá pagar 14 millones de pesos",
    "res": "pendiente",
    "explica": "Lo reportan varios medios como «cerca de 14 millones», con la sentencia de marzo de 2025 del expediente 1365/2024. La versión pública de la sentencia no está a la vista, ni si está firme o impugnada.",
    "fuente": "Poder Judicial del Estado de Veracruz",
    "url": "https://www.pjeveracruz.gob.mx/",
    "quien": "Falta de transparencia del Poder Judicial del Estado de Veracruz: la versión pública de la sentencia y de lo actuado para cobrarla no está en un portal que hayamos podido abrir.",
    "donde": "https://www.pjeveracruz.gob.mx/"
   },
   {
    "dice": "Le embargaron sus cuentas bancarias",
    "res": "pendiente",
    "explica": "Lo dijo el empresario y, según la prensa, lo confirmó la gobernadora como parte del cobro de la sentencia. El acuerdo del juzgado que lo ordena no es público.",
    "fuente": "Poder Judicial del Estado de Veracruz",
    "url": "https://www.pjeveracruz.gob.mx/",
    "quien": "Falta de transparencia del Poder Judicial del Estado de Veracruz: la versión pública de la sentencia y de lo actuado para cobrarla no está en un portal que hayamos podido abrir.",
    "donde": "https://www.pjeveracruz.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (lo que circula)",
    "titulo": "Publicaciones sobre la sentencia y el embargo, con mención a @rocionahle",
    "fecha": "",
    "url": "https://www.instagram.com/rocionahle/"
   },
   {
    "medio": "AM",
    "titulo": "Juicio por daño moral congela cuentas de empresario tras caso Nahle",
    "fecha": "09-12-2026",
    "url": "https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html"
   },
   {
    "medio": "Cinco Radio",
    "titulo": "Empresario acusa inmovilización de sus cuentas tras sentencia por daño moral a Rocío Nahle",
    "fecha": "",
    "url": "https://cincoradio.com.mx/empresario-acusa-inmovilizaci-n-de-sus-cuentas-tras-sentencia-por-da-o-moral-a-roc-o-nahle-cr-0e87eae25ea1296daf87d4fb9af3a7df/"
   }
  ],
  "datos": [
   {
    "ico": "🗺️",
    "tx": "Veracruz en el Planisferio",
    "url": "planisferio-ver.html",
    "de": "Su dinero, su deuda y sus municipios, con los documentos de cada cifra."
   },
   {
    "ico": "⚖️",
    "tx": "Derecho de réplica",
    "url": "derecho-de-replica.html",
    "de": "Por qué no nombramos a particulares y cómo se publica una réplica."
   }
  ],
  "glosario": [],
  "red": "Nahle juicio daño moral 1365/2024 sentencia 14 millones embargo",
  "sigue": [
   {
    "que": "La versión pública de la sentencia del expediente 1365/2024 y si está firme",
    "url": "https://www.pjeveracruz.gob.mx/"
   },
   {
    "que": "Si hay apelación o amparo, y qué resuelven",
    "url": "https://www.pjeveracruz.gob.mx/"
   },
   {
    "que": "A dónde va el dinero si se cobra: la gobernadora dijo que a la sierra de Huayacocotla; falta el documento",
    "url": "planisferio-ver.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "Constitución, arts. 14 y 17 (texto vigente, Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Pendiente: versión pública de la sentencia (Poder Judicial del Estado de Veracruz)",
    "url": "https://www.pjeveracruz.gob.mx/"
   },
   {
    "nombre": "Punto de partida: AM y Cinco Radio (diciembre de 2026)",
    "url": "https://www.am.com.mx/nacional/2026/12/09/exhibe-empresario-bienes-de-rocio-nahle-lo-demandan-y-ahora-le-exigen-14-mdp-1875461.html"
   }
  ],
  "actualizado": "09-12-2026"
 },
 {
  "id": "veracruz-cuentas-nomina-sofomes",
  "seccion": "Al momento",
  "icono": "🏦",
  "temas": [
   "cuentas congeladas",
   "congelaron cuentas",
   "congelan cuentas",
   "congelamiento de cuentas",
   "bloqueo de cuentas",
   "cuentas de nomina",
   "sofom",
   "sofomes",
   "cuentas de trabajadores",
   "descuento via nomina",
   "descuentos via nomina"
  ],
  "fecha": "09-12-2026",
  "titulo": "Veracruz: las cuentas congeladas de trabajadores del estado vienen de un pleito con una financiera; el expediente y el número de afectados siguen sin documento",
  "balazo": "Circula que un juez congeló las cuentas de la Secretaría de Finanzas de Veracruz y de miles de trabajadores. Según la gobernadora, lo ordenó un juez de la Ciudad de México por la demanda de una financiera, tras cancelarse los convenios de descuento por nómina. Ni el expediente ni la cifra de cuentas son públicos. La ley protege el salario contra embargos.",
  "nota": {
   "medio": "Proceso",
   "titulo": "Congelan cuentas de la Secretaría de Finanzas y de miles de trabajadores del gobierno de Veracruz",
   "fecha": "07-12-2026",
   "url": "https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@mientrastantoenmexico",
   "fecha": "diciembre de 2026",
   "texto": "Un juez congeló las cuentas de la Secretaría de Finanzas de Veracruz y de miles de trabajadores del gobierno estatal."
  },
  "cuerpo": [
   "Lo que pasó, según la prensa. El 7 de diciembre, trabajadores del gobierno de Veracruz encontraron inmovilizadas sus cuentas de nómina. La gobernadora Rocío Nahle dijo que lo ordenó un juez de la Ciudad de México, por medio de la Comisión Nacional Bancaria y de Valores, a pedido de una sociedad financiera (SOFOM): su gobierno canceló los convenios con los que esas financieras cobraban sus préstamos con descuentos directos a la nómina, y dijo que no los restablecerá. También dijo que los sueldos y aguinaldos se pagarían por otra vía y, el 8 de diciembre, que la resolución ya había sido revocada, según un medio.",
   "El punto ciego: hay otra versión. Trabajadores citados por un medio local dicen que la Secretaría sí les descontó, pero no entregó a tiempo ese dinero a quien se le debía. Las dos versiones no se excluyen y ninguna tiene documento a la vista: el expediente mercantil no es público.",
   "Lo que sí consta en la ley. «Los salarios de los trabajadores no podrán ser embargados, salvo el caso de pensiones alimenticias» (Ley Federal del Trabajo, art. 112), y la Constitución exceptúa al salario mínimo «de embargo, compensación o descuento» (art. 123, A, fr. VIII). Ojo: a quienes trabajan para un estado los rige la ley burocrática de ese estado (Constitución, art. 116, fr. VI), que aquí no hemos cotejado. Y una cosa es embargar el salario y otra inmovilizar una cuenta donde se deposita: si la orden alcanzó salarios ya pagados es justo lo que habría que leer en el expediente.",
   "Lo que falta. El número de expediente y el juzgado, el nombre de la financiera, cuántas cuentas se inmovilizaron y el oficio que las libera. «Miles» es una palabra de la prensa, no una cifra con documento."
  ],
  "cotejo": [
   {
    "dice": "Un juez congeló las cuentas de la Secretaría de Finanzas y de miles de trabajadores estatales",
    "res": "pendiente",
    "explica": "Lo reportan varios medios y lo explicó la gobernadora: un juez de la Ciudad de México, por la demanda de una financiera. El expediente, la orden y el número de cuentas no están en ningún documento público.",
    "fuente": "Comisión Nacional Bancaria y de Valores",
    "url": "https://www.gob.mx/cnbv",
    "quien": "El expediente mercantil y la orden del juez no son públicos, y ni la Secretaría de Finanzas y Planeación de Veracruz ni la Comisión Nacional Bancaria y de Valores han publicado un documento con el número de cuentas inmovilizadas.",
    "donde": "https://www.gob.mx/cnbv"
   },
   {
    "dice": "El salario no se puede embargar",
    "res": "matiz",
    "explica": "La Ley Federal del Trabajo lo dice así, salvo por pensiones alimenticias (art. 112). A los trabajadores de un estado los rige su ley burocrática local, que no hemos cotejado, y la orden no es pública: no consta si tocó salarios o cuentas de la dependencia.",
    "fuente": "Ley Federal del Trabajo, art. 112; Constitución, arts. 116, fr. VI, y 123",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf"
   },
   {
    "dice": "La resolución ya fue revocada y las cuentas se liberan",
    "res": "pendiente",
    "explica": "Lo dijo la gobernadora el 8 de diciembre, según un medio. Falta el oficio de desbloqueo.",
    "fuente": "Secretaría de Finanzas y Planeación de Veracruz",
    "url": "https://www.veracruz.gob.mx/finanzas/",
    "quien": "El expediente mercantil y la orden del juez no son públicos, y ni la Secretaría de Finanzas y Planeación de Veracruz ni la Comisión Nacional Bancaria y de Valores han publicado un documento con el número de cuentas inmovilizadas.",
    "donde": "https://www.veracruz.gob.mx/finanzas/"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (lo que circula)",
    "titulo": "Publicación de @mientrastantoenmexico sobre el bloqueo de cuentas",
    "fecha": "",
    "url": "https://www.instagram.com/mientrastantoenmexico/"
   },
   {
    "medio": "Proceso",
    "titulo": "Congelan cuentas de la Secretaría de Finanzas y de miles de trabajadores del gobierno de Veracruz",
    "fecha": "07-12-2026",
    "url": "https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html"
   },
   {
    "medio": "La Silla Rota",
    "titulo": "Las 5 claves del bloqueo de cuentas a trabajadores del estado de Veracruz",
    "fecha": "08-12-2026",
    "url": "https://lasillarota.com/veracruz/estado/2026/12/8/las-5-claves-del-bloqueo-de-cuentas-a-trabajadores-del-estado-de-veracruz-540917.html"
   },
   {
    "medio": "Excélsior",
    "titulo": "Orden judicial bloquea cuentas de nómina de miles de trabajadores en Veracruz",
    "fecha": "",
    "url": "https://www.excelsior.com.mx/nacional/bloqueo-cuentas-nomina-veracruz"
   },
   {
    "medio": "Imagen del Golfo",
    "titulo": "Veracruz pagará salarios y aguinaldos pese a bloqueo de cuentas bancarias: Rocío Nahle",
    "fecha": "07-12-2026",
    "url": "https://imagendelgolfo.mx/estado/veracruz-pagara-salarios-y-aguinaldos-pese-a-bloqueo-de-cuentas-bancarias-rocio-nahle-20261207-0031.html"
   },
   {
    "medio": "Plumas Libres",
    "titulo": "Afectados denuncian que SEFIPLAN aplicó descuentos a sus salarios, pero no pagó a las aseguradoras y juez ordenó bloquear cuentas",
    "fecha": "07-12-2026",
    "url": "https://plumaslibres.com.mx/2026/12/07/afectados-denuncian-que-sefiplan-aplico-descuentos-a-sus-salarios-pero-no-pago-a-las-aseguradoras-y-juez-ordeno-bloquear-cuentas-a-cientos-de-empleados-de-salud-seguridad-y-sev/"
   }
  ],
  "datos": [
   {
    "ico": "🗺️",
    "tx": "Veracruz en el Planisferio",
    "url": "planisferio-ver.html",
    "de": "Lo que le entra al estado, lo que debe y a quién se lo debe."
   },
   {
    "ico": "🧮",
    "tx": "Simulador laboral",
    "url": "herramienta-calculadora-laboral.html",
    "de": "Lo que la Ley Federal del Trabajo da en cada caso, artículo por artículo."
   }
  ],
  "glosario": [],
  "red": "Veracruz cuentas congeladas trabajadores SEFIPLAN SOFOM juez CNBV",
  "sigue": [
   {
    "que": "El oficio de la CNBV que libera las cuentas, y cuántas eran",
    "url": "https://www.gob.mx/cnbv"
   },
   {
    "que": "El expediente mercantil: qué juzgado, qué financiera y qué se reclama",
    "url": "https://www.veracruz.gob.mx/finanzas/"
   },
   {
    "que": "Si la Secretaría entregó a tiempo lo que descontó de la nómina: lo que diga la auditoría del estado",
    "url": "planisferio-ver.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley Federal del Trabajo, art. 112 (texto vigente, Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf"
   },
   {
    "nombre": "Constitución, arts. 116, fr. VI, y 123 (texto vigente)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Pendiente: orden judicial y oficio de la CNBV",
    "url": "https://www.gob.mx/cnbv"
   },
   {
    "nombre": "Punto de partida: Proceso, La Silla Rota y Excélsior (07 y 08-12-2026)",
    "url": "https://www.proceso.com.mx/nacional/estados/2026/12/7/congelan-cuentas-de-la-secretaria-de-finanzas-y-de-miles-de-trabajadores-del-gobierno-de-veracruz-385011.html"
   }
  ],
  "actualizado": "09-12-2026"
 },
 {
  "id": "oxfam-salario-minimo-recaudacion",
  "seccion": "Al momento",
  "icono": "💵",
  "temas": [
   "oxfam",
   "milmillonarios",
   "21 centavos",
   "65 de cada 100",
   "quien paga los impuestos",
   "quien paga mas impuestos",
   "recuperacion del poder adquisitivo",
   "173 por ciento"
  ],
  "fecha": "09-12-2026",
  "titulo": "Oxfam, el salario mínimo y quién paga los impuestos: el 173 % y los 6.6 millones son cifras de la CONASAMI; el «65 de cada 100 pesos» es una estimación sin documento a la vista",
  "balazo": "Circula que el salario mínimo recuperó 173 % «entre 2018 y 2024», que sacó de la pobreza a 6.6 millones y que de cada 100 pesos de impuestos, 65 salen del consumo y el trabajo y 21 centavos de los milmillonarios. El 173 % es de la CONASAMI, pero de 2018 a 2027; los 6.6 millones son su estimación para 2018-2024; lo de los milmillonarios no se puede cotejar: el SAT no publica lo que paga cada contribuyente.",
  "nota": {
   "medio": "La Jornada",
   "titulo": "Celebra Oxfam avances recientes del minisalario, pero pide gravar riqueza",
   "fecha": "09-12-2026",
   "url": "https://www.jornada.com.mx/2026/12/09/economia/019n1eco"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@lajornadaonline",
   "fecha": "diciembre de 2026",
   "texto": "Oxfam México: los aumentos permitieron al salario mínimo recuperar 173 por ciento de su valor entre 2018 y 2024 y contribuyeron a que 6.6 millones de personas salieran de la pobreza. De cada 100 pesos que recauda el gobierno federal, el consumo y el trabajo de la mayoría aportan 65; los milmillonarios, 21 centavos."
  },
  "cuerpo": [
   "Lo que sí está en un documento: el 173 %. La Comisión Nacional de los Salarios Mínimos lo dice en su Boletín 09/2026, del 7 de diciembre: «Con este incremento se acumulará una recuperación del poder adquisitivo de 173% de 2018 a la fecha». Es decir, cuenta el aumento de 10.5 % que rige desde el 1 de enero de 2027, con el que el salario mínimo general pasa de $315.04 a $348.12 diarios. El periodo es 2018-2027, no «2018-2024»: quien lo cite con esas fechas mezcla dos cosas.",
   "Lo que también: los 6.6 millones. No es un cálculo de Oxfam ni un conteo del censo: es una estimación de la propia CONASAMI (29 de agosto de 2025), con un modelo estadístico: «de las 13.4 millones de personas que salieron de la pobreza en el periodo, 6.6 millones se pueden atribuir exclusivamente a los incrementos del salario mínimo». Es una estimación oficial, con su método; no una medición directa.",
   "Lo que no se puede cotejar: los 65 pesos y los 21 centavos. Es una estimación de Oxfam México; su nota metodológica no abre desde la plataforma. Lo que dice la ley: para 2027, la Ley de Ingresos estima $9,156,528.9 millones de ingresos presupuestarios; de ellos, $3,288,975.3 millones son del impuesto sobre la renta, $1,768,017.3 millones del IVA y $828,256.0 millones del IEPS. De cada 100 pesos, el IVA y el IEPS (el consumo) ponen 28.4; el ISR, 35.9; los tres juntos, 64.3 (cuenta nuestra). Pero la ley no separa el ISR de los sueldos del de las empresas, así que con ella no se puede decir cuánto viene «del trabajo de la mayoría».",
   "Por qué nadie puede comprobar lo de los milmillonarios. El Código Fiscal obliga a la autoridad a «guardar absoluta reserva en lo concerniente a las declaraciones y datos suministrados por los contribuyentes» (art. 69). El SAT no publica cuánto paga cada persona ni un grupo de fortunas: cualquier cifra así es una estimación de quien la hace, y vale lo que valga su método."
  ],
  "ejemplo": {
   "tit": "De cada 100 pesos que la Ley de Ingresos 2027 espera recibir",
   "txt": "Con el artículo 1o. de la Ley de Ingresos 2027 (rige desde el 1 de enero de 2027). No es la cuenta de Oxfam: es la que se puede hacer con la ley.",
   "filas": [
    [
     "Impuesto sobre la renta (sueldos y empresas, sin separar)",
     "$35.9",
     "$3,288,975.3 millones ÷ $9,156,528.9 millones × 100"
    ],
    [
     "IVA e IEPS (consumo)",
     "$28.4",
     "($1,768,017.3 millones + $828,256.0 millones) ÷ $9,156,528.9 millones × 100"
    ],
    [
     "Los tres juntos",
     "$64.3",
     "Suma de los dos renglones"
    ]
   ],
   "nota": "Son estimaciones de la ley para 2027, no lo recaudado. Los ingresos presupuestarios incluyen también cuotas, derechos y los ingresos de organismos y empresas públicas."
  },
  "cotejo": [
   {
    "dice": "El salario mínimo recuperó 173 % de su poder adquisitivo entre 2018 y 2024",
    "res": "matiz",
    "explica": "La cifra es de la CONASAMI, pero «de 2018 a la fecha» y contando el aumento de 10.5 % de 2027 (a $348.12 diarios). No es la recuperación a 2024.",
    "fuente": "CONASAMI, Boletín 09/2026 (07-12-2026)",
    "url": "https://www.gob.mx/conasami/prensa/salario-minimo-aumenta-10-5-en-2027-y-alcanza-10-588-pesos-mensuales-avanza-la-recuperacion-del-poder-adquisitivo-442558"
   },
   {
    "dice": "6.6 millones de personas salieron de la pobreza por los aumentos al salario mínimo",
    "res": "matiz",
    "explica": "Es una estimación de la CONASAMI para 2018-2024, hecha con un modelo: 6.6 de los 13.4 millones que salieron de la pobreza en el periodo. No es un conteo directo.",
    "fuente": "CONASAMI, «El impacto del salario mínimo en la pobreza 2018-2024» (29-08-2025)",
    "url": "https://www.gob.mx/conasami/es/articulos/el-impacto-del-salario-minimo-en-la-pobreza-durante-el-periodo-2018-2024"
   },
   {
    "dice": "De cada 100 pesos que recauda el gobierno federal, 65 vienen del consumo y el trabajo de la mayoría",
    "res": "pendiente",
    "explica": "Es una estimación de Oxfam México. Con la Ley de Ingresos 2027, el ISR, el IVA y el IEPS suman 64.3 de cada 100 pesos de ingresos presupuestarios, pero ahí el ISR incluye el de las empresas: no es la misma cuenta.",
    "fuente": "Oxfam México (posicionamiento y nota metodológica)",
    "url": "https://oxfammexico.org/",
    "quien": "Falta de la plataforma: el posicionamiento de Oxfam México y su nota metodológica están en su sitio, que no abre desde nuestra sesión.",
    "donde": "https://oxfammexico.org/"
   },
   {
    "dice": "Los milmillonarios aportan 21 centavos de cada 100 pesos",
    "res": "no consta",
    "explica": "No hay documento oficial que lo diga ni puede haberlo: el SAT está obligado a reservar los datos de cada contribuyente (CFF, art. 69). Es una estimación de Oxfam México, con su propio método.",
    "fuente": "Código Fiscal de la Federación, art. 69",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (lo que circula)",
    "titulo": "Publicación de @lajornadaonline sobre el posicionamiento de Oxfam México",
    "fecha": "",
    "url": "https://www.instagram.com/lajornadaonline/"
   },
   {
    "medio": "La Jornada",
    "titulo": "Celebra Oxfam avances recientes del minisalario, pero pide gravar riqueza",
    "fecha": "09-12-2026",
    "url": "https://www.jornada.com.mx/2026/12/09/economia/019n1eco"
   },
   {
    "medio": "Proceso",
    "titulo": "Oxfam respalda política salarial de Sheinbaum pero pide gravar más a ultrarricos",
    "fecha": "08-12-2026",
    "url": "https://www.proceso.com.mx/economia/2026/12/8/oxfam-respalda-politica-salarial-pero-pide-gravar-mas-a-ultrarricos-385128.html"
   },
   {
    "medio": "La Jornada San Luis",
    "titulo": "Salarios suben 173%, pero milmillonarios pagan solo 21 centavos de cada 100 pesos recaudados: Oxfam",
    "fecha": "",
    "url": "https://lajornadasanluis.com.mx/salarios-suben-173-pero-milmillonarios-pagan-solo-21-centavos-de-cada-100-pesos-recaudados-oxfam/"
   }
  ],
  "datos": [
   {
    "ico": "🧾",
    "tx": "Reforma fiscal 2027: lo que cambia y lo que sigue pendiente",
    "url": "fiscal-reforma-2027.html",
    "de": "Las tasas, los topes y las fechas, cada una con su cita del Diario Oficial."
   },
   {
    "ico": "🧮",
    "tx": "Simulador laboral",
    "url": "herramienta-calculadora-laboral.html",
    "de": "Con el salario mínimo vigente y la ley, artículo por artículo."
   }
  ],
  "glosario": [
   {
    "t": "Salario Mínimo",
    "url": "glosario.html#Salario-Minimo"
   },
   {
    "t": "Pobreza Multidimensional",
    "url": "glosario.html#Pobreza-Multidimensional"
   }
  ],
  "red": "Oxfam México salario mínimo 173 milmillonarios 21 centavos 65 de cada 100 pesos",
  "sigue": [
   {
    "que": "La nota metodológica de Oxfam México: de dónde salen los 65 pesos y los 21 centavos",
    "url": "https://oxfammexico.org/"
   },
   {
    "que": "Los salarios mínimos de 2027 publicados en el Diario Oficial",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Cuánto del ISR viene de sueldos y cuánto de empresas: los informes trimestrales de Hacienda",
    "url": "https://www.finanzaspublicas.hacienda.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "CONASAMI, Boletín 09/2026 (07-12-2026)",
    "url": "https://www.gob.mx/conasami/prensa/salario-minimo-aumenta-10-5-en-2027-y-alcanza-10-588-pesos-mensuales-avanza-la-recuperacion-del-poder-adquisitivo-442558"
   },
   {
    "nombre": "CONASAMI, «El impacto del salario mínimo en la pobreza 2018-2024» (29-08-2025)",
    "url": "https://www.gob.mx/conasami/es/articulos/el-impacto-del-salario-minimo-en-la-pobreza-durante-el-periodo-2018-2024"
   },
   {
    "nombre": "Ley de Ingresos de la Federación 2027, art. 1o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "nombre": "Código Fiscal de la Federación, art. 69",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   },
   {
    "nombre": "Punto de partida: La Jornada y Proceso (08 y 09-12-2026)",
    "url": "https://www.jornada.com.mx/2026/12/09/economia/019n1eco"
   }
  ],
  "actualizado": "09-12-2026"
 },
 {
  "id": "imss-bienestar-proveedores-adeudos",
  "seccion": "Al momento",
  "icono": "🏥",
  "temas": [
   "proveedores del imss bienestar",
   "contratistas del imss bienestar",
   "adeudo del imss bienestar",
   "adeudos del imss bienestar",
   "deuda del imss bienestar",
   "imss bienestar debe",
   "imss bienestar les debe",
   "debe mas de 800 millones",
   "impermeabilizacion",
   "le debe a proveedores",
   "les debe a sus proveedores"
  ],
  "fecha": "09-12-2026",
  "titulo": "IMSS-Bienestar: la protesta de contratistas es un hecho; los «más de 800 millones» son lo que ellos reclaman, y el organismo no ha publicado cuánto debe",
  "balazo": "Circula que el IMSS-Bienestar debe más de 800 millones de pesos a contratistas que impermeabilizaron y dieron mantenimiento a más de 200 hospitales. La protesta del 8 de diciembre en la Ciudad de México la reportan varios medios; el monto es el que dicen los manifestantes. Para 2026, al organismo le aprobaron $172,492.4 millones: lo que no existe es un corte público de lo que debe.",
  "nota": {
   "medio": "La Revista Peninsular",
   "titulo": "Contratistas del IMSS-Bienestar protestan por adeudos superiores a 800 millones de pesos",
   "fecha": "08-12-2026",
   "url": "https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@derechadiariomx",
   "fecha": "diciembre de 2026",
   "texto": "Proveedores del IMSS-Bienestar denunciaron falta de pagos por más de 800 millones de pesos por trabajos de impermeabilización y mantenimiento en más de 200 hospitales."
  },
  "cuerpo": [
   "Lo que pasó, según la prensa. El 8 de diciembre, contratistas y proveedores del IMSS-Bienestar se manifestaron en la Ciudad de México para exigir pagos que, dicen, suman más de 800 millones de pesos. Lo que circula agrega que son unas 30 empresas, que los trabajos fueron de impermeabilización y mantenimiento en más de 200 hospitales y que se hicieron desde 2025: esos detalles solo los dan los manifestantes. En noviembre hubo protestas parecidas de otros proveedores en Puebla, según medios locales.",
   "El primer punto ciego: reclamar no es lo mismo que constar. Los 800 millones son la cuenta de quien cobra. Para que sea una deuda con documento hace falta el contrato, el trabajo recibido y la factura sin pagar: eso está en la contabilidad del organismo, que no ha publicado un corte ni un calendario de pagos. Un proveedor dijo a la prensa que le explicaron que Hacienda no había liberado el dinero: es su dicho, no una postura oficial.",
   "El segundo: el tamaño. Al IMSS-Bienestar le aprobaron $172,492.4 millones para 2026 (Presupuesto de Egresos de la Federación 2026, Anexo 1, pp. 33-34). Los 800 millones reclamados serían menos del 1 % de ese presupuesto, si se confirman (cuenta con la cifra de quien reclama, sin chip). Una investigación periodística habla de un adeudo total con proveedores mucho mayor; tampoco tiene documento oficial a la vista, y por eso no repetimos su cifra.",
   "Dónde se podrá comprobar. En los contratos (los que el organismo reportó están en el catálogo de contratos de la plataforma: importe contratado no es pagado), en su Cuenta Pública 2026, que llega en abril de 2027, y en lo que revise la Auditoría Superior. A las empresas que protestaron no se les nombra: ningún documento oficial las liga todavía a este reclamo."
  ],
  "cotejo": [
   {
    "dice": "Contratistas del IMSS-Bienestar protestaron en la Ciudad de México por falta de pago",
    "res": "pendiente",
    "explica": "Lo reportan varios medios con fecha del 8 de diciembre de 2026. El organismo no ha publicado una postura ni un calendario de pagos que hayamos podido abrir.",
    "fuente": "IMSS-Bienestar",
    "url": "https://www.imssbienestar.gob.mx/",
    "quien": "El IMSS-Bienestar no ha publicado un corte de lo que debe a sus proveedores ni un calendario de pagos; sus estados financieros de 2026 llegan con la Cuenta Pública.",
    "donde": "https://www.imssbienestar.gob.mx/"
   },
   {
    "dice": "El adeudo es de más de 800 millones de pesos, por obras en más de 200 hospitales",
    "res": "no consta",
    "explica": "Es la cifra de los manifestantes. No hay un corte oficial de contratos recibidos y no pagados; importe contratado no es pagado, y una factura reclamada no es todavía un adeudo reconocido.",
    "fuente": "IMSS-Bienestar (estados financieros y Cuenta Pública 2026)",
    "url": "https://www.imssbienestar.gob.mx/"
   },
   {
    "dice": "El IMSS-Bienestar tiene presupuesto para pagar",
    "res": "matiz",
    "explica": "Le aprobaron $172,492.4 millones para 2026. Tener presupuesto aprobado no dice cuánto se ha ejercido ni cuándo se paga: eso se sabrá con la Cuenta Pública.",
    "fuente": "Presupuesto de Egresos de la Federación 2026, Anexo 1, pp. 33-34",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (lo que circula)",
    "titulo": "Publicación de @derechadiariomx sobre la denuncia de proveedores del IMSS-Bienestar",
    "fecha": "",
    "url": "https://www.instagram.com/derechadiariomx/"
   },
   {
    "medio": "La Revista Peninsular",
    "titulo": "Contratistas del IMSS-Bienestar protestan por adeudos superiores a 800 millones de pesos",
    "fecha": "08-12-2026",
    "url": "https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857"
   },
   {
    "medio": "En Blanco y Negro",
    "titulo": "Contratistas del IMSS-Bienestar salen a protestar en CDMX por adeudo que supera los 800 millones de pesos",
    "fecha": "08-12-2026",
    "url": "https://enblancoynegro.com.mx/2026/12/08/contratistas-del-imss-bienestar-salen-a-protestar-en-cdmx-por-adeudo-que-supera-los-800-millones-de-pesos/"
   },
   {
    "medio": "Intolerancia Diario",
    "titulo": "Reclaman pagos al IMSS-Bienestar; bloquean calles en Puebla",
    "fecha": "03-11-2026",
    "url": "https://intoleranciadiario.com/articles/salud/2026/11/03/1059942-reclaman-pagos-al-imss-bienestar-bloquean-calles-en-puebla.html"
   }
  ],
  "datos": [
   {
    "ico": "🏥",
    "tx": "Salud pública: el dinero junto a lo que se atendió",
    "url": "datos-salud-publica.html",
    "de": "IMSS, ISSSTE e IMSS-Bienestar, cada uno con su documento."
   },
   {
    "ico": "📑",
    "tx": "Catálogo de contratos públicos",
    "url": "contratos-publicos.html",
    "de": "Busca una institución o una empresa: importe contratado, antes de impuestos."
   },
   {
    "ico": "💊",
    "tx": "Auditoría en imágenes: los medicamentos del IMSS",
    "url": "auditoria-medicamentos-imss.html",
    "de": "Otra revisión del gasto en salud, con sus documentos."
   }
  ],
  "glosario": [],
  "red": "IMSS-Bienestar contratistas protesta adeudo 800 millones hospitales impermeabilización",
  "sigue": [
   {
    "que": "La postura del IMSS-Bienestar: cuánto reconoce que debe y cuándo paga",
    "url": "https://www.imssbienestar.gob.mx/"
   },
   {
    "que": "Sus estados financieros en la Cuenta Pública 2026 (abril de 2027): el pasivo con proveedores",
    "url": "https://www.cuentapublica.hacienda.gob.mx/"
   },
   {
    "que": "Lo que revise la Auditoría Superior de la Federación",
    "url": "https://www.asf.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Presupuesto de Egresos de la Federación 2026, Anexo 1, pp. 33-34",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "nombre": "Pendiente: corte de adeudos y calendario de pagos (IMSS-Bienestar)",
    "url": "https://www.imssbienestar.gob.mx/"
   },
   {
    "nombre": "Punto de partida: La Revista Peninsular y En Blanco y Negro (08-12-2026)",
    "url": "https://larevista.com.mx/nota/contratistas-del-imss-bienestar-protestan-por-adeudos-superiores-a-800-millones--1796745147857"
   }
  ],
  "actualizado": "09-12-2026"
 },
 {
  "id": "antilavado-inmobiliario-umbrales-calendario",
  "seccion": "Al momento",
  "icono": "🏠",
  "temas": [
   "ley antilavado",
   "reforma antilavado",
   "antilavado inmobiliarias",
   "antilavado arrendadores",
   "aviso antilavado",
   "reglas de caracter general"
  ],
  "fecha": "28-11-2026",
  "titulo": "¿Rentas en $15,000 al mes y ya debes dar aviso por la ley antilavado? No: el umbral es mensual y empieza en $188,282.55",
  "balazo": "Circula en videos y publicaciones que el 30 de noviembre de 2026 «entra la reforma antilavado» para inmobiliarias, desarrolladores y arrendadores. La fecha consta: ese día entra en vigor el Acuerdo que modifica las Reglas de la ley. Pero una renta de $15,000 no se multiplica por 12 meses: el umbral del arrendamiento es mensual, de 1,605 veces el valor diario de la UMA ($188,282.55) para identificar al cliente y de 3,210 veces ($376,565.10) para dar aviso. Aquí están los umbrales y el calendario, cada uno con su cita.",
  "circula": {
   "red": "Videos y publicaciones en redes sociales",
   "cuenta": "Videos y publicaciones en redes sociales",
   "fecha": "noviembre de 2026",
   "texto": "Desde el 30 de noviembre de 2026, quien renta, vende o desarrolla inmuebles queda bajo la «nueva ley antilavado»; el ejemplo que más se repite multiplica una renta de $15,000 por 12 meses para decir que rebasa el umbral. No cotejamos un video en particular: cotejamos las afirmaciones que más se repiten."
  },
  "cuerpo": [
   "De dónde sale. En noviembre de 2026 circulan videos y publicaciones que anuncian para el 30 de noviembre de 2026 una «nueva ley antilavado» para inmobiliarias, desarrolladores y arrendadores, con umbrales en UMA y un calendario de obligaciones hasta 2028. No tomamos ninguna cifra de esas publicaciones: fuimos a la ley vigente y al Diario Oficial de la Federación, y guardamos cada documento con su huella.",
   "Qué es real. Son tres piezas distintas. La ley (LFPIORPI) se reformó por última vez con el decreto publicado en el DOF el 16 de julio de 2025: ahí están los umbrales, que no cambian el 30 de noviembre de 2026. Lo que entra en vigor ese día es el Acuerdo 115/2026 de la SHCP (DOF 07-08-2026), que modifica las Reglas de carácter general de la ley. Y dos Resoluciones de la Unidad de Inteligencia Financiera (DOF 24-09-2026) cambian los formatos: el de alta y registro y los de avisos e informes.",
   "Los umbrales, en pesos de hoy. La ley los fija en veces el valor diario de la UMA, que en la base de la plataforma es de $117.31 (rige del 1 de febrero de 2026 al 31 de enero de 2027). Rentar un inmueble es Actividad Vulnerable cuando la renta mensual es superior a 1,605 veces: $188,282.55. Se presenta Aviso cuando la renta mensual es igual o superior a 3,210 veces: $376,565.10. En la construcción, el desarrollo y la intermediación en la compraventa de inmuebles, y al recibir recursos para un desarrollo inmobiliario, el Aviso va desde 8,025 veces: $941,412.75 por acto u operación. Los pesos son una cuenta nuestra (veces por UMA diaria) y cambian cuando cambia la UMA.",
   "El error de multiplicar por 12. El ejemplo que circula toma una renta de $15,000 y la multiplica por 12 meses: $180,000. La ley no mide la renta del año: dice «valor mensual» y «monto del acto u operación mensual». Una renta de $15,000 queda muy por debajo de los $188,282.55 mensuales; de hecho, ni la suma de sus 12 meses alcanza ese umbral de un solo mes.",
   "La acumulación de 6 meses, tal como está escrita. La ley dice que lo que queda por debajo de los umbrales «no dará lugar a obligación alguna», pero que una suma acumulada en 6 meses que supere el monto de Aviso «podrá ser considerada» sujeta a presentarlo. Las Reglas mandan acumular, en periodos de hasta 6 meses, las operaciones «por montos iguales o superiores a los señalados en los supuestos de identificación». En el ejemplo, 6 meses de una renta de $15,000 suman $90,000, lejos de los $376,565.10 del Aviso. No interpretamos más allá de las citas: si tu caso está cerca de un umbral, revísalo con el texto en la mano.",
   "El calendario, con su transitorio. 30 de noviembre de 2026: entra en vigor el Acuerdo. 1 de febrero de 2027: nuevo formato de alta y registro. 1 de marzo de 2027: la evaluación con enfoque basado en riesgo y el Manual de Políticas Internas deben estar a disposición de la autoridad, y las nuevas reglas de identificación aplican a las operaciones desde ese día. Del 1 de enero de 2027 al 31 de diciembre de 2027: primer periodo anual de capacitación. 1 de junio de 2027: fecha límite para contar con los mecanismos automatizados, y entrada en vigor de los nuevos formatos de avisos e informes. Del 1 de enero de 2028 al 31 de diciembre de 2028: primer periodo de revisión de auditoría.",
   "Lo que esta nota no hace. No es una asesoría ni dice si tú cumples: dice lo que está escrito en la ley y en el DOF. Dos matices que suelen perderse: en un inmueble en copropiedad cuenta «el monto total de la renta mensual pactada», y los umbrales en pesos cambian cada año con la UMA."
  ],
  "ejemplo": {
   "tit": "La cuenta, con la UMA de la base",
   "txt": "Cada umbral son las veces que fija la ley por el valor diario de la UMA ($117.31):",
   "filas": [
    [
     "Renta mensual: desde aquí es Actividad Vulnerable (identificar)",
     "$188,282.55",
     "1,605 × $117.31; superior a"
    ],
    [
     "Renta mensual: desde aquí se presenta Aviso",
     "$376,565.10",
     "3,210 × $117.31; igual o superior a"
    ],
    [
     "Compraventa, construcción, desarrollo e intermediación: Aviso",
     "$941,412.75",
     "8,025 × $117.31; por acto u operación"
    ],
    [
     "El ejemplo que circula: renta de $15,000 por 12 meses",
     "$180,000",
     "No es la medida de la ley, que es mensual"
    ],
    [
     "El mismo ejemplo, acumulado en 6 meses",
     "$90,000",
     "Por debajo del monto de Aviso"
    ]
   ],
   "nota": "Las veces de la UMA son de la ley (oficial); los pesos, veces por UMA diaria (derivado). Rige del 1 de febrero de 2026 al 31 de enero de 2027."
  },
  "cotejo": [
   {
    "dice": "La reforma antilavado para inmobiliarias entra en vigor el 30 de noviembre de 2026",
    "res": "matiz",
    "explica": "La fecha consta, pero no es una ley nueva: ese día entra en vigor el Acuerdo que modifica las Reglas de carácter general. Los umbrales están en la ley desde su reforma publicada el 16 de julio de 2025.",
    "fuente": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026), transitorio Primero",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   },
   {
    "dice": "Una renta de $15,000 al mes rebasa el umbral porque en 12 meses suma $180,000",
    "res": "no consta",
    "explica": "La ley mide la renta de cada mes, no la del año: es Actividad Vulnerable cuando el valor mensual es superior a 1,605 veces el valor diario de la UMA ($188,282.55). Una renta de $15,000 no llega.",
    "fuente": "Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (última reforma DOF 16-07-2025), art. 17, fracción XV, primer párrafo",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf"
   },
   {
    "dice": "En arrendamiento se identifica al cliente desde 1,605 UMA y se da aviso desde 3,210 UMA",
    "res": "consta",
    "explica": "Así está en la ley, con dos precisiones: son veces el valor diario de la UMA y se miden sobre la renta mensual. Hoy son $188,282.55 y $376,565.10.",
    "fuente": "Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (última reforma DOF 16-07-2025), art. 17, fracción XV, segundo párrafo",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf"
   },
   {
    "dice": "En la compraventa y la intermediación inmobiliaria el aviso va desde 8,025 UMA",
    "res": "consta",
    "explica": "Son 8,025 veces el valor diario de la UMA por acto u operación ($941,412.75), y el mismo monto vale para quien recibe recursos para un desarrollo inmobiliario (fracción V Bis).",
    "fuente": "Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (última reforma DOF 16-07-2025), art. 17, fracción V",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf"
   },
   {
    "dice": "Los montos se acumulan en 6 meses",
    "res": "matiz",
    "explica": "La ley dice que una suma acumulada en 6 meses que supere el monto de Aviso «podrá ser considerada» sujeta a presentarlo; las Reglas mandan acumular las operaciones que alcanzan el supuesto de identificación. Ninguna de las dos dice que toda renta se sume por año.",
    "fuente": "Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (última reforma DOF 16-07-2025), art. 17, penúltimo párrafo",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf"
   },
   {
    "dice": "Los nuevos formatos aplican desde el 1 de febrero de 2027",
    "res": "matiz",
    "explica": "Esa fecha es la del formato de alta y registro. Los formatos de avisos e informes entran en vigor el 1 de junio de 2027, según su propia Resolución.",
    "fuente": "Resolución que modifica la diversa por la que se expide el formato oficial para el alta y registro de quienes realicen actividades vulnerables (Unidad de Inteligencia Financiera) (DOF 24-09-2026), transitorio Primero",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5799444&fecha=24/09/2026"
   },
   {
    "dice": "El manual y la evaluación de riesgos deben estar listos el 1 de marzo de 2027",
    "res": "consta",
    "explica": "Desde esa fecha deben estar a disposición de la autoridad, previo requerimiento: la evaluación con enfoque basado en riesgo (transitorio Segundo) y el Manual de Políticas Internas con su metodología (transitorio Tercero).",
    "fuente": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026), transitorio Tercero",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   },
   {
    "dice": "La capacitación es obligatoria en 2027",
    "res": "consta",
    "explica": "El primer periodo anual de capacitación comprende del 1 de enero de 2027 al 31 de diciembre de 2027.",
    "fuente": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026), transitorio Séptimo",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   },
   {
    "dice": "El sistema automatizado debe estar en junio de 2027",
    "res": "consta",
    "explica": "A más tardar el 1 de junio de 2027, con la información de las operaciones realizadas a partir de esa fecha.",
    "fuente": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026), transitorio Noveno",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   },
   {
    "dice": "Las auditorías empiezan en 2028",
    "res": "consta",
    "explica": "El primer periodo de revisión de auditoría va del 1 de enero de 2028 al 31 de diciembre de 2028.",
    "fuente": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026), transitorio Octavo",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   }
  ],
  "datos": [
   {
    "ico": "🛡️",
    "tx": "Revisa a tu contraparte (69-B, OFAC y ONU)",
    "url": "herramienta-inspector-padron.html",
    "de": "Antes de firmar: busca el RFC de la empresa con la que rentas, vendes o construyes en las listas del SAT, la OFAC y la ONU."
   },
   {
    "ico": "🧮",
    "tx": "Simulador y Proyector de Cumplimiento Antilavado",
    "url": "pld-simulador-antilavado.html",
    "de": "Tu monto contra los umbrales, tu organigrama de cumplimiento, los rangos de multa de la ley y tu lista de blindaje. Todo en tu navegador."
   },
   {
    "ico": "📋",
    "tx": "¿Cumples con tus papeles?",
    "url": "herramienta-inspector-cumplimiento.html",
    "de": "El autodiagnóstico de cumplimiento: una pregunta por obligación, con su artículo. Cuenta tus respuestas; no certifica."
   },
   {
    "ico": "🧰",
    "tx": "Plan Pro y Plan PyME / Despacho",
    "url": "servicios.html#precio-fundador",
    "de": "Para quien revisa muchas contrapartes o expedientes: lo que incluye cada plan."
   },
   {
    "ico": "📰",
    "tx": "Pregúntaselo al Auditor",
    "url": "herramienta-inspector-pregunta.html?modo=periodista&q=%C2%BFDesde%20qu%C3%A9%20renta%20mensual%20aplica%20la%20ley%20antilavado%20a%20quien%20arrienda%20un%20inmueble%3F&listo=1",
    "de": "La pregunta queda escrita y sin enviar: revísala y confírmala."
   }
  ],
  "glosario": [
   {
    "t": "Actividad Vulnerable",
    "url": "glosario.html#Actividad-Vulnerable"
   },
   {
    "t": "UMA",
    "url": "glosario.html#UMA"
   },
   {
    "t": "Beneficiario Controlador",
    "url": "glosario.html#Beneficiario-Controlador"
   }
  ],
  "red": "reforma ley antilavado inmobiliarias arrendadores 30 de noviembre 2026 UMA",
  "sigue": [
   {
    "que": "El valor de la UMA para 2027, que el INEGI publica en enero: con él cambian los umbrales en pesos",
    "url": "https://www.inegi.org.mx/temas/uma/"
   },
   {
    "que": "Los nuevos formatos de avisos e informes, que entran en vigor el 1 de junio de 2027",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5799445&fecha=24/09/2026"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita (última reforma DOF 16-07-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf"
   },
   {
    "nombre": "Acuerdo 115/2026 por el que se modifican las Reglas de carácter general a que se refiere la LFPIORPI (Secretaría de Hacienda y Crédito Público) (DOF 07-08-2026)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5795797&fecha=07/08/2026"
   },
   {
    "nombre": "Resolución que modifica la diversa por la que se expide el formato oficial para el alta y registro de quienes realicen actividades vulnerables (Unidad de Inteligencia Financiera) (DOF 24-09-2026)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5799444&fecha=24/09/2026"
   },
   {
    "nombre": "Resolución que modifica la diversa por la que se expiden los formatos oficiales de los avisos e informes que deben presentar quienes realicen actividades vulnerables (Unidad de Inteligencia Financiera) (DOF 24-09-2026)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5799445&fecha=24/09/2026"
   },
   {
    "nombre": "INEGI, Unidad de Medida y Actualización (el valor diario con que se calculan los pesos)",
    "url": "https://www.inegi.org.mx/temas/uma/"
   }
  ],
  "actualizado": "28-11-2026"
 },
 {
  "id": "publicidad-oficial-televisa-multimedios-jornada",
  "seccion": "Al momento",
  "icono": "📑",
  "temas": [
   "publicidad oficial",
   "gasto en publicidad"
  ],
  "fecha": "28-11-2026",
  "titulo": "¿5 mil 233 millones en publicidad oficial, y 1,184 para Televisa, Multimedios y La Jornada? En los contratos de 2025 y 2026 esos tres grupos suman $1,314.0 millones, todo por adjudicación directa",
  "balazo": "Circula, a partir de una investigación de la revista Proceso, que el gobierno federal ha destinado 5 mil 233 millones de pesos a publicidad oficial y que Televisa, Grupo Multimedios y La Jornada concentran 1,184 millones. En el catálogo de contratos de la plataforma, seis razones sociales de esos tres grupos suman $1,314.0 millones en 348 contratos de 2025 y 2026, antes de impuestos y todos por adjudicación directa. Son importes contratados, no pagos. El total de 5 mil 233 millones queda pendiente: no se puede cotejar solo con contratos.",
  "nota": {
   "medio": "Índice Político (retoma a Proceso)",
   "titulo": "Sheinbaum reporta 5 mil 233 mdp en publicidad oficial; Televisa, Multimedios y La Jornada concentran 22%, según Proceso",
   "fecha": "",
   "url": "https://indicepolitico.com/sheinbaum-reporta-5-mil-233-mdp-en-publicidad-oficial-televisa-multimedios-y-la-jornada-concentran-22-segun-proceso/"
  },
  "circula": {
   "red": "Portales de noticias y redes",
   "cuenta": "Proceso, retomada por varios portales",
   "fecha": "mediados de noviembre de 2026",
   "texto": "Sheinbaum reporta 5 mil 233 mdp en publicidad oficial; Televisa, Multimedios y La Jornada concentran 22%, según Proceso."
  },
  "cuerpo": [
   "De dónde sale. A mediados de noviembre de 2026 varios portales retomaron una investigación de la revista Proceso con dos cifras: 5 mil 233 millones de pesos de publicidad oficial del gobierno federal, y 1,184 millones concentrados en Televisa, Grupo Multimedios y La Jornada. Desde la plataforma no pudimos abrir la investigación original: citamos el titular de quien la retoma, como punto de partida, y cotejamos las cifras contra los contratos.",
   "Lo que dicen los contratos. En el catálogo de CompraNet y ComprasMX de la plataforma (2018 a 2026, descarga del 28-11-2026) buscamos por su RFC a seis razones sociales de esos tres grupos. En 2025 y 2026 suman 348 contratos por $1,314.0 millones, antes de impuestos (derivado): Televisa, $683.2 millones en 132 contratos; La Jornada (Demos), $418.6 millones en 120 contratos; Multimedios y Milenio, $212.2 millones en 96 contratos. La cifra que circula para los tres grupos son 1,184 millones: la del catálogo queda 11.0 % arriba. No tienen por qué coincidir: depende del corte de cada cuenta, de qué razones sociales se cuenten en cada grupo y de si el importe lleva IVA.",
   "Cómo se contrató. Los 1,513 contratos que esas seis empresas tienen en todo el catálogo (2018 a 2026) son por adjudicación directa: el 100 %, y por lo tanto también los de 2025 y 2026. Una adjudicación directa no es por sí sola una irregularidad. Entre las cinco instituciones principales de cada empresa en todo el catálogo, las que más importe les contrataron son Instituto Mexicano del Seguro Social, Lotería Nacional, Secretaría de Gobernación e Instituto del Fondo Nacional para el Consumo de los Trabajadores; el catálogo no separa ese orden por año. Tres contratos de 2025 y 2026, de los más grandes que la plataforma guarda de cada empresa: $28,017,241.38, Instituto Mexicano del Seguro Social con Milenio Diario SA de CV por «125 servicio de difusión de campañas institucionales 2026» (C-2026-00051684, 10-06-2026); $17,241,379.31, Secretaria de Seguridad y Proteccion Ciudadana con Multimedios SA de CV por «Servicio de difusión de campañas publicitarias a través de medios tradicionales» (C-2026-00057352, 24-06-2026); $8,697,846.00, Tren Maya, S.A. de C.V. con Editorial Televisa SA de CV por «Servicio de difusion de la campaña el transporte de mexico y del sur» (C-2025-00111191, 09-10-2025).",
   "El punto ciego: contratado no es pagado. CompraNet y ComprasMX reportan el importe de cada contrato antes de IVA, tal como lo capturó la institución; en un contrato abierto suele ser el máximo, y ninguno de los dos sistemas publica pagos. Por eso estos contratos no dicen cuánto se ejerció. Y el total de 5 mil 233 millones abarca a todos los medios y proveedores de comunicación social: para cotejarlo hace falta cruzar el padrón completo de comunicación social y lo ejercido en la Cuenta Pública. Mientras tanto, queda pendiente, y con él la proporción que se atribuye a los tres grupos."
  ],
  "ejemplo": {
   "tit": "La cuenta, con los contratos de 2025 y 2026",
   "txt": "Lo que el catálogo registra para cada razón social, por su RFC:",
   "filas": [
    [
     "Televisa S de RL de CV · TEL721214GK7",
     "$634,902,541.04",
     "98 contratos; 2025: $349,770,640.11 + 2026: $285,131,900.93"
    ],
    [
     "Editorial Televisa SA de CV · ETE950324R23",
     "$46,541,921.72",
     "33 contratos; 2025: $22,442,682.68 + 2026: $24,099,239.04"
    ],
    [
     "Televisa Producciones SA de CV · TPR900801JF1",
     "$1,798,901.72",
     "1 contrato; 2025: $1,798,901.72 + 2026: $0.00"
    ],
    [
     "Subtotal Televisa",
     "$683,243,364.48",
     "$634,902,541.04 + $46,541,921.72 + $1,798,901.72"
    ],
    [
     "Demos Desarrollo de Medios SA de CV · DDM840626PM2",
     "$418,589,547.16",
     "120 contratos; 2025: $237,923,784.52 + 2026: $180,665,762.64"
    ],
    [
     "Multimedios SA de CV · MUL0711147NA",
     "$81,053,595.68",
     "36 contratos; 2025: $44,922,614.91 + 2026: $36,130,980.77"
    ],
    [
     "Milenio Diario SA de CV · MDI991214A74",
     "$131,145,592.08",
     "60 contratos; 2025: $69,586,146.93 + 2026: $61,559,445.15"
    ],
    [
     "Subtotal Multimedios y Milenio",
     "$212,199,187.76",
     "$81,053,595.68 + $131,145,592.08"
    ],
    [
     "Total de las seis razones sociales",
     "$1,314,032,099.40",
     "$683,243,364.48 + $418,589,547.16 + $212,199,187.76"
    ]
   ],
   "nota": "Importe antes de impuestos tal como lo reportó cada institución; en un contrato abierto suele ser el máximo, no lo pagado. Las sumas son derivadas. Corte del catálogo: 28-11-2026."
  },
  "cotejo": [
   {
    "dice": "El gobierno federal reporta 5 mil 233 millones de pesos en publicidad oficial",
    "res": "pendiente",
    "explica": "No se puede cotejar solo con contratos: CompraNet y ComprasMX dan importes contratados antes de IVA, no pagos, y el total abarca a todos los medios. Hace falta el padrón completo de comunicación social y lo ejercido en la Cuenta Pública.",
    "fuente": "Cuenta Pública (Secretaría de Hacienda)",
    "url": "https://www.cuentapublica.hacienda.gob.mx/",
    "quien": "Falta de la plataforma: tenemos los contratos de CompraNet y ComprasMX (importes contratados, antes de impuestos), pero no hemos cruzado el padrón completo de comunicación social ni lo ejercido en la Cuenta Pública.",
    "donde": "https://www.cuentapublica.hacienda.gob.mx/"
   },
   {
    "dice": "Televisa, Grupo Multimedios y La Jornada concentran 1,184 millones de pesos",
    "res": "matiz",
    "explica": "El orden de magnitud consta en los contratos, con otra cifra: seis razones sociales de esos tres grupos suman $1,314.0 millones en 348 contratos de 2025 y 2026, antes de impuestos y todos por adjudicación directa (11.0 % arriba de lo que circula). Es lo contratado, no lo pagado.",
    "fuente": "CompraNet y ComprasMX, Datos Abiertos 2018 a 2026 (Secretaría Anticorrupción y Buen Gobierno), en la base de la plataforma",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "dice": "Esos tres grupos concentran 22 % de la publicidad oficial",
    "res": "pendiente",
    "explica": "Es la división de las dos cifras que circulan (1,184 entre 5,233 da 22.6 %). Mientras el total no se pueda cotejar, la proporción tampoco.",
    "fuente": "Cuenta Pública (Secretaría de Hacienda)",
    "url": "https://www.cuentapublica.hacienda.gob.mx/",
    "quien": "Falta de la plataforma: tenemos los contratos de CompraNet y ComprasMX (importes contratados, antes de impuestos), pero no hemos cruzado el padrón completo de comunicación social ni lo ejercido en la Cuenta Pública.",
    "donde": "https://www.cuentapublica.hacienda.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Índice Político",
    "titulo": "Sheinbaum reporta 5 mil 233 mdp en publicidad oficial; Televisa, Multimedios y La Jornada concentran 22%, según Proceso",
    "fecha": "",
    "url": "https://indicepolitico.com/sheinbaum-reporta-5-mil-233-mdp-en-publicidad-oficial-televisa-multimedios-y-la-jornada-concentran-22-segun-proceso/"
   },
   {
    "medio": "Dossier Político",
    "titulo": "Sheinbaum ha gastado 5 mil 233 mdp en comunicación social; la mayor parte para medios afines",
    "fecha": "15-11-2026",
    "url": "https://dossierpolitico.com/2026/11/15/sheinbaum-ha-gastado-5-mil-233-mdp-en-comunicacion-social-la-mayor-parte-para-medios-afines/"
   },
   {
    "medio": "Al Contacto",
    "titulo": "Sheinbaum ha gastado 5 mil 233 mdp en comunicación social; la mayor parte para medios afines",
    "fecha": "16-11-2026",
    "url": "https://www.alcontacto.com.mx/2026/11/16/sheinbaum-ha-gastado-5-mil-233-mdp-en-comunicacion-social-la-mayor-parte-para-medios-afines/"
   },
   {
    "medio": "Maya Comunicación",
    "titulo": "Proceso: el gobierno federal concentró su publicidad en medios afines",
    "fecha": "",
    "url": "https://mayacomunicacion.com.mx/proceso-el-gobierno-federal-concentro-su-publicidad-en-medios-afines/"
   }
  ],
  "datos": [
   {
    "ico": "📑",
    "tx": "Contratos públicos (CompraNet y ComprasMX)",
    "url": "contratos-publicos.html",
    "de": "Busca a cualquiera de estas empresas por su nombre o su RFC: sus contratos, quién se los dio y cómo."
   },
   {
    "ico": "📰",
    "tx": "Contrástalo con el Auditor, modo Periodista",
    "url": "herramienta-inspector-pregunta.html?modo=periodista&q=%C2%BFCu%C3%A1nto%20le%20ha%20contratado%20el%20gobierno%20federal%20en%20publicidad%20oficial%20a%20Televisa%2C%20Multimedios%20y%20La%20Jornada%3F&listo=1",
    "de": "La pregunta queda escrita y sin enviar: revísala y confírmala."
   }
  ],
  "glosario": [
   {
    "t": "Adjudicación Directa",
    "url": "glosario.html#Adjudicacion-Directa"
   }
  ],
  "red": "publicidad oficial Proceso Televisa Multimedios La Jornada 5,233 millones",
  "sigue": [
   {
    "que": "Lo ejercido en comunicación social en la Cuenta Pública, para cotejar el total",
    "url": "https://www.cuentapublica.hacienda.gob.mx/"
   },
   {
    "que": "Los contratos de 2026 que todavía se publiquen en ComprasMX: el año no ha cerrado",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   }
  ],
  "fuentes": [
   {
    "nombre": "CompraNet y ComprasMX, Datos Abiertos: datos relevantes de los contratos de 2018 a 2026 (descarga del 28-11-2026), en la base de la plataforma",
    "url": "contratos-publicos.html"
   },
   {
    "nombre": "ComprasMX, Datos Abiertos (Secretaría Anticorrupción y Buen Gobierno)",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "nombre": "Instituto Mexicano del Seguro Social, contrato C-2026-00051684 (2026): «125 servicio de difusión de campañas institucionales 2026», Milenio Diario SA de CV, $28,017,241.38 antes de impuestos",
    "url": "https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/d620901eead348e0a574024832479c75/procedimiento"
   },
   {
    "nombre": "Secretaria de Seguridad y Proteccion Ciudadana, contrato C-2026-00057352 (2026): «Servicio de difusión de campañas publicitarias a través de medios tradicionales», Multimedios SA de CV, $17,241,379.31 antes de impuestos",
    "url": "https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/58dd4dd2fdee4190860d20380608b727/procedimiento"
   },
   {
    "nombre": "Tren Maya, S.A. de C.V., contrato C-2025-00111191 (2025): «Servicio de difusion de la campaña el transporte de mexico y del sur», Editorial Televisa SA de CV, $8,697,846.00 antes de impuestos",
    "url": "https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/5d0d7e6423eb4a28b0e5fe3171c5145f/procedimiento"
   },
   {
    "nombre": "Punto de partida: Índice Político, que retoma la investigación de Proceso",
    "url": "https://indicepolitico.com/sheinbaum-reporta-5-mil-233-mdp-en-publicidad-oficial-televisa-multimedios-y-la-jornada-concentran-22-segun-proceso/"
   }
  ],
  "actualizado": "28-11-2026"
 },
 {
  "id": "pef-2027-comision-agua-jalisco-6500",
  "seccion": "Al momento",
  "icono": "🚰",
  "temas": [
   "obras hidricas en jalisco",
   "obras hidricas de jalisco",
   "infraestructura hidrica",
   "reasignar 6 mil 500",
   "6 mil 500 millones",
   "6 mil 500 mdp",
   "reasignacion para jalisco"
  ],
  "fecha": "07-11-2026",
  "titulo": "Los 6,500 millones para el agua de Jalisco: es menos de la mitad de lo prometido, va en un dictamen de comisión y todavía no es el Presupuesto aprobado",
  "balazo": "Circula que la Cámara de Diputados «aprueba reasignar» 6,500 millones a obras hídricas en Jalisco. Lo que aprobó, según la prensa, fue la Comisión de Presupuesto, en lo general, el 5 de noviembre: falta lo particular, el Pleno (a más tardar el 15 de noviembre) y el Diario Oficial. Y la cifra es el 44.8 % de los $14,500 millones que el Gobierno de México prometió el 28 de octubre.",
  "nota": {
   "medio": "Político MX",
   "titulo": "Aprueban reasignar 6 mil 500 mdp a obras hídricas en Jalisco",
   "fecha": "06-11-2026",
   "url": "https://politico.mx/2026/11/06/aprueban-reasignar-6-mil-500-mdp-a-obras-hidricas-en-jalisco/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "publicación con liga (mismo titular que Político MX)",
   "fecha": "6 de noviembre de 2026",
   "texto": "Aprueban reasignar 6 mil 500 mdp a obras hídricas en Jalisco. La Comisión de Presupuesto y Cuenta Pública de la Cámara de Diputados, presidida por la morenista @merypozos, aprobó en lo general el dictamen del Presupuesto de Egresos de la Federación 2027. El documento incluye la reasignación de 6 mil 500 millones de pesos destinados al inicio de obras de infraestructura hídrica para el estado de Jalisco."
  },
  "cuerpo": [
   "Lo que pasó. El 5 de noviembre, la Comisión de Presupuesto y Cuenta Pública, que preside la diputada Merilyn Gómez Pozos, aprobó en lo general el dictamen del Presupuesto de Egresos 2027, según varios medios. Según la diputada, el dictamen trae 6,500 millones para iniciar dos acueductos: Calderón–San Gaspar y Chapala–Guadalajara. El dictamen está en la Gaceta Parlamentaria, que no abre desde la plataforma: la cifra va como pendiente.",
   "El primer punto ciego: «aprueban» todavía no es el Presupuesto. Lo aprobó una comisión, y en lo general. Falta votar lo particular, que lo apruebe el Pleno de la Cámara a más tardar el 15 de noviembre (Constitución, art. 74, fr. IV) y que se publique en el Diario Oficial. Hasta entonces, la cifra puede cambiar.",
   "El segundo, el que casi nadie cuenta: es menos de la mitad de lo prometido. El 28 de octubre, el Gobierno de México dijo que «invertirá» $14,500 millones en el agua de Guadalajara. Los $6,500 millones del dictamen son el 44.8 %; faltarían $8,000 millones, y nadie ha dicho si llegan en otro año o por otra vía (cuenta con la cifra de la prensa, sin chip derivado). La seguimos en la memoria de promesas.",
   "El tercero: «reasignar» quiere decir quitar de un lado para poner en otro. Una nota dice que el dinero sale de la propia Conagua, pero no lo confirma ningún documento que hayamos abierto: de qué programa sale cada peso es lo que hay que buscar en el dictamen."
  ],
  "cotejo": [
   {
    "dice": "Aprueban reasignar 6 mil 500 mdp a obras hídricas en Jalisco",
    "res": "matiz",
    "explica": "Lo aprobó la Comisión de Presupuesto, en lo general, no la Cámara: falta lo particular, el Pleno (a más tardar el 15 de noviembre) y la publicación en el Diario Oficial.",
    "fuente": "Constitución, art. 74, fr. IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "dice": "La Comisión de Presupuesto aprobó en lo general el dictamen del PEF 2027",
    "res": "pendiente",
    "explica": "Lo reportan varios medios con la fecha del 5 de noviembre. El dictamen y la votación están en la Gaceta Parlamentaria.",
    "fuente": "Gaceta Parlamentaria (Cámara de Diputados)",
    "url": "https://gaceta.diputados.gob.mx/",
    "quien": "Falta de la plataforma: el dictamen del Presupuesto 2027 está en la Gaceta Parlamentaria de la Cámara de Diputados, que no abre desde nuestra sesión.",
    "donde": "https://gaceta.diputados.gob.mx/"
   },
   {
    "dice": "El documento incluye la reasignación de 6 mil 500 millones para el inicio de obras de infraestructura hídrica en Jalisco",
    "res": "pendiente",
    "explica": "Es lo que dijo la presidenta de la comisión, según la prensa: para los acueductos Calderón–San Gaspar y Chapala–Guadalajara. Falta abrir el dictamen para ver el ramo, el programa y de dónde sale el dinero. Equivale al 44.8 % de los $14,500 millones prometidos.",
    "fuente": "Gaceta Parlamentaria (Cámara de Diputados)",
    "url": "https://gaceta.diputados.gob.mx/",
    "quien": "Falta de la plataforma: el dictamen del Presupuesto 2027 está en la Gaceta Parlamentaria de la Cámara de Diputados, que no abre desde nuestra sesión.",
    "donde": "https://gaceta.diputados.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (la publicación que circula)",
    "titulo": "Aprueban reasignar 6 mil 500 mdp a obras hídricas en Jalisco",
    "fecha": "06-11-2026",
    "url": "https://www.instagram.com/p/DfYty0lDZKs/"
   },
   {
    "medio": "Político MX",
    "titulo": "Aprueban reasignar 6 mil 500 mdp a obras hídricas en Jalisco",
    "fecha": "06-11-2026",
    "url": "https://politico.mx/2026/11/06/aprueban-reasignar-6-mil-500-mdp-a-obras-hidricas-en-jalisco/"
   },
   {
    "medio": "El Informador",
    "titulo": "Comisión de presupuesto, que preside Mery Pozos, reasigna 6 mil 500 millones de pesos para obras hídricas de Jalisco",
    "fecha": "05-11-2026",
    "url": "https://www.informador.mx/jalisco/guadalajara-comision-de-presupuesto-que-preside-mery-pozos-reasigna-6-mil-500-millones-de-pesos-para-obras-hidricas-de-jalisco-20261105-0198.html"
   },
   {
    "medio": "El Informador",
    "titulo": "Mery Pozos impulsa la reasignación de 6 mil 500 millones del PEF 2027 para obras hídricas en Jalisco",
    "fecha": "30-10-2026",
    "url": "https://www.informador.mx/jalisco/mery-pozos-impulsa-la-reasignacion-de-6-mil-500-millones-del-pef-2027-para-obras-hidricas-en-jalisco-20261030-0167.html"
   },
   {
    "medio": "Notisistema",
    "titulo": "Avanzan en San Lázaro los recursos para obras hídricas en ZMG",
    "fecha": "",
    "url": "https://www.notisistema.com/noticias/comision-en-san-lazaro-aprueba-reasignar-recursos-para-obras-hidricas-en-zmg/"
   },
   {
    "medio": "La Jornada",
    "titulo": "Comisión de Presupuesto de San Lázaro aprueba en lo general el Presupuesto de Egresos 2027",
    "fecha": "05-11-2026",
    "url": "https://www.jornada.com.mx/noticia/2026/11/05/politica/comision-de-presupuesto-de-san-lazaro-aprueba-en-lo-general-el-presupuesto-de-egresos-2027"
   },
   {
    "medio": "La Política Online",
    "titulo": "MC respaldó el Presupuesto 2027 en Diputados, que incluye fondos para obras en Jalisco y Nuevo León",
    "fecha": "",
    "url": "https://www.lapoliticaonline.com/mexico/congreso-mx/mc-respaldo-el-presupuesto-2027-en-diputados-que-incluye-fondos-para-obras-en-jalisco-y-nuevo-leon/"
   },
   {
    "medio": "Conciencia Pública",
    "titulo": "Comisión de Presupuesto, presidida por Mery Pozos, avala reasignación de 6 mil 500 mdp para obras hídricas en Jalisco",
    "fecha": "05-11-2026",
    "url": "https://concienciapublica.com.mx/2026/11/05/comision-presupuesto/"
   }
  ],
  "datos": [
   {
    "ico": "📣",
    "tx": "Memoria de promesas: el agua de Guadalajara",
    "url": "noticias-seguimiento.html#promesa-agua-guadalajara",
    "de": "Lo prometido, lo que llega al Presupuesto, lo que se gasta y lo que revisa la Auditoría."
   },
   {
    "ico": "🚰",
    "tx": "El agua de Guadalajara: los 14,500 millones «sin deuda»",
    "url": "noticias-al-momento-agua-guadalajara-14500-federal.html",
    "de": "La nota del anuncio federal y sus puntos ciegos."
   },
   {
    "ico": "🗓️",
    "tx": "Agenda del erario",
    "url": "noticias-seguimiento.html#agenda",
    "de": "Cuándo se aprueba el Presupuesto y cuándo se sabe lo que de verdad se gastó."
   }
  ],
  "glosario": [
   {
    "t": "Paquete Económico",
    "url": "glosario.html#Paquete-Economico"
   }
  ],
  "red": "PEF 2027 comisión de presupuesto 6 mil 500 millones obras hídricas Jalisco",
  "sigue": [
   {
    "que": "La votación en el Pleno del Presupuesto 2027 (a más tardar el 15 de noviembre): si los 6,500 millones siguen ahí",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "El dictamen: en qué ramo y programa van, y de dónde se reasignan",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "El Presupuesto 2027 publicado en el Diario Oficial",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Quién pone los $8,000 millones que faltan de lo prometido",
    "url": "noticias-seguimiento.html#promesa-agua-guadalajara"
   }
  ],
  "fuentes": [
   {
    "nombre": "Memoria de promesas: Presidencia, comunicado del 28-10-2026 (14,500 millones)",
    "url": "https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum"
   },
   {
    "nombre": "Pendiente: dictamen del Presupuesto 2027 en la Gaceta Parlamentaria",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "nombre": "Punto de partida: Político MX, El Informador y La Jornada (05 y 06-11-2026)",
    "url": "https://politico.mx/2026/11/06/aprueban-reasignar-6-mil-500-mdp-a-obras-hidricas-en-jalisco/"
   },
   {
    "nombre": "Lo que circula: publicación en Instagram (06-11-2026)",
    "url": "https://www.instagram.com/p/DfYty0lDZKs/"
   }
  ],
  "actualizado": "07-11-2026"
 },
 {
  "id": "huawei-gobierno-codigo-magenta",
  "seccion": "Al momento",
  "icono": "📡",
  "temas": [
   "huawei",
   "codigo magenta",
   "operacion huawei"
  ],
  "fecha": "01-11-2026",
  "titulo": "¿Huawei «digitaliza» al gobierno con acceso total al IMSS, al SAT y a Aduanas? En los contratos federales de 2025 y 2026, Huawei no aparece como proveedor",
  "balazo": "Circula que Morena «recurre a Huawei» y que sus ejecutivos «tendrían total acceso» a los sistemas más sensibles del gobierno, según audios que publicó Código Magenta. Los audios son de un ejecutivo comercial que presume clientes: no son un contrato. En los 221,176 contratos federales de ComprasMX de 2025 y 2026, ningún proveedor se llama Huawei; lo que sí hay son dos compras de equipo de esa marca a otras empresas, las dos del Hospital Juárez de México. Entre los proveedores con RFC del catálogo de 2018 a 2026 tampoco hay uno con ese nombre, pero sí dos contratos del Instituto Mexicano del Seguro Social, de 2022 y 2024, por licencias y soporte de la marca con otra empresa. Lo de antes de 2018 sigue pendiente.",
  "nota": {
   "medio": "Código Magenta",
   "titulo": "Operación Huawei: Grabaciones secretas",
   "fecha": "",
   "url": "https://codigomagenta.com.mx/operacion-huawei-grabaciones-secretas/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@derechadiariomx",
   "fecha": "30 de octubre de 2026 (dos días antes del 1 de noviembre)",
   "texto": "MORENA RECURRE A HUAWEI PARA DIGITALIZAR AL GOBIERNO: Según grabaciones obtenidas por el medio Código Magenta, ejecutivos chinos de alto nivel de Huawei tendrían total acceso para digitalizar los sistemas más sensibles del gobierno mexicano. Desde IMSS, SAT, ISSSTE, Aduanas y hasta aeropuertos, el control que la multinacional china tendría en México sería peligroso para la relación con Estados Unidos, cuyo gobierno ya calificó a Huawei como una amenaza para la seguridad nacional."
  },
  "cuerpo": [
   "De dónde sale. Código Magenta publicó una serie, «Operación Huawei», con grabaciones que atribuye a un ejecutivo comercial de Huawei en México. Según las notas que la retoman, en ellas el ejecutivo dice que su empresa es el mayor proveedor tecnológico del IMSS, del SAT, de la Agencia Nacional de Aduanas y de la Conagua, que construyó centros de datos para el IMSS y que su gente ayudó a redactar un contrato marco de servicios tecnológicos. Es lo que dice un vendedor de sus clientes: no es un contrato, y no conocemos una autenticación de los audios. La serie no abre desde la plataforma.",
   "Lo que dicen los contratos. Cruzamos la base de ComprasMX que tiene la plataforma: los 221,176 contratos que las dependencias federales reportaron en 2025 y 2026 (descarga del 2026-11-21). Ningún proveedor se llama Huawei. Lo que sí aparece son dos compras de equipo de la marca a otras empresas, las dos del Hospital Juárez de México: $36,108,967.10 por «Servicio de infraestructura tecnológica de la marca Huawei 2026 - 2027» (IKUSI MEXICO SA DE CV, licitación pública) y $5,051,932.24 por «Licenciamiento, póliza de servicio y soporte técnico para equipos Huawei» (GLOBAL TELECOMUNICATION GROUP SA DE CV, invitación a cuando menos tres personas). En total, $41,160,899.34 antes de impuestos (derivado). Tener contratos no es una irregularidad.",
   "El primer punto ciego: el condicional. «Tendrían total acceso», «el control que tendría», «sería peligroso»: la publicación no afirma un hecho, lo supone. Y «total acceso» no es lo que se cita de los audios, que hablan de ser proveedor. Vender equipo o construir un centro de datos no es lo mismo que controlar un sistema: eso depende de quién lo opera y de qué dice el contrato.",
   "El segundo: «Morena recurre». Un partido no contrata servicios del gobierno; contratan las dependencias, y cada contrato queda en ComprasMX con su número. Los audios hablan de dependencias y de funcionarios, no de una decisión del partido.",
   "El tercero: lo que dice el Contrato Marco de Nube Pública de 2024 y lo que todavía no vemos. En el Contrato Marco para la Prestación de Servicios de Nube Pública firmado el 18 de abril de 2024 por la Secretaría de la Función Pública y la Coordinación de Estrategia Digital Nacional (pág. 36, sha256 ad5a29d1044e…), los 11 posibles proveedores firmantes son Amazon Web Services, Axtel, B-Drive IT, Bufete de Soluciones Integrales, E-Ngenium Infraestructura, Google LLC, Insaite, Intellilabs, Hola Innovación, Sitinformación y Triara.com: Huawei no figura con su razón social entre los 11 firmantes iniciales. Sin embargo, nuestra búsqueda de la marca en los títulos solo cubre los cinco contratos más grandes de cada proveedor que guarda la plataforma, y no tenemos los convenios de adhesión posteriores: ahí podría estar lo que dice el ejecutivo, o una compra por medio de un integrador. Una acusación no es una condena.",
   "Actualización del 28-11-2026: lo que dice el catálogo de 2018 a 2026. La plataforma ya integró los contratos de CompraNet y ComprasMX de 2018 a 2026 (1,491,009 contratos, descarga del 28-11-2026). Entre los proveedores con RFC que publicamos sigue sin haber uno llamado Huawei. Lo que sí aparece, con la marca en el título, son dos contratos del Instituto Mexicano del Seguro Social con ARSA ASESORIA INTEGRAL PROFESIONAL S DE RL DE CV, los dos por adjudicación directa: $79,591,206.90 por «019e26022-001 aa-050gyr019-e260-2022 licenciamiento y soporte Huawei 2022» (2917245, publicado el 29-11-2022) y $82,064,542.38 por «Uso de licenciamiento y soporte tecnico  y software (Huawei)» (C-2024-00071332, publicado el 30-05-2024). Juntos, $161,655,749.28 antes de impuestos (derivado). Es decir: el Instituto Mexicano del Seguro Social sí contrató licencias y soporte de esa marca, por medio de otra empresa. Eso no prueba un «acceso total» ni dice quién opera los sistemas, y tener contratos no es una irregularidad. Sigue pendiente lo que el catálogo no deja ver: los contratos de 2002 a 2017, los renglones de CompraNet que no traen RFC (no se publican) y las compras de la marca que no la nombran en el título o que no están entre los cinco contratos más grandes de su proveedor."
  ],
  "ejemplo": {
   "tit": "La cuenta, con los contratos que sí aparecen",
   "txt": "Lo que el catálogo de contratos registra con la marca Huawei en el título (2025 y 2026, y los dos anteriores del Instituto Mexicano del Seguro Social):",
   "filas": [
    [
     "Hospital Juárez de México · C-2026-00071123",
     "$36,108,967.10",
     "IKUSI MEXICO SA DE CV, licitación pública, 2026-07-02"
    ],
    [
     "Hospital Juárez de México · C-2025-00039909",
     "$5,051,932.24",
     "GLOBAL TELECOMUNICATION GROUP SA DE CV, invitación a cuando menos tres personas, 2025-04-17"
    ],
    [
     "Subtotal 2025 y 2026",
     "$41,160,899.34",
     "$36,108,967.10 + $5,051,932.24"
    ],
    [
     "Instituto Mexicano del Seguro Social · 2917245",
     "$79,591,206.90",
     "ARSA ASESORIA INTEGRAL PROFESIONAL S DE RL DE CV, adjudicación directa, 2022-11-29"
    ],
    [
     "Instituto Mexicano del Seguro Social · C-2024-00071332",
     "$82,064,542.38",
     "ARSA ASESORIA INTEGRAL PROFESIONAL S DE RL DE CV, adjudicación directa, 2024-05-30"
    ],
    [
     "Subtotal 2022 y 2024",
     "$161,655,749.28",
     "$79,591,206.90 + $82,064,542.38"
    ]
   ],
   "nota": "Importe antes de impuestos tal como lo reportó la institución; en un contrato abierto suele ser el máximo, no lo pagado. Los subtotales son derivados y no se suman entre sí: son contratos de años y de instituciones distintas."
  },
  "cotejo": [
   {
    "dice": "Morena recurre a Huawei para digitalizar al gobierno",
    "res": "no consta",
    "explica": "Ningún documento oficial muestra un contrato del gobierno, y menos de un partido, con Huawei para «digitalizar al gobierno». En los 221,176 contratos federales de ComprasMX de 2025 y 2026 no hay ningún proveedor llamado Huawei, y entre los proveedores con RFC del catálogo de 2018 a 2026, tampoco.",
    "fuente": "CompraNet y ComprasMX, Datos Abiertos 2018 a 2026 (Secretaría Anticorrupción y Buen Gobierno), en la base de la plataforma",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "dice": "Ejecutivos chinos de alto nivel de Huawei tendrían total acceso para digitalizar los sistemas más sensibles",
    "res": "pendiente",
    "explica": "Lo dice en condicional, y se apoya en audios que el medio atribuye a un ejecutivo comercial de Huawei: lo que dice de sus clientes no es un documento. No conocemos una autenticación de los audios, y eso no los vuelve falsos: falta ver los contratos de esos años.",
    "fuente": "Código Magenta, «Operación Huawei: Grabaciones secretas»",
    "url": "https://codigomagenta.com.mx/operacion-huawei-grabaciones-secretas/",
    "quien": "Falta de la plataforma: tenemos los contratos de CompraNet y ComprasMX de 2018 a 2026 y el Contrato Marco de Servicios de Nube Pública del 18-04-2024, pero la búsqueda por marca solo alcanza los cinco contratos más grandes de cada proveedor, los renglones sin RFC de CompraNet no se publican, y no tenemos los contratos de 2002 a 2017 ni los convenios de adhesión posteriores.",
    "donde": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "dice": "Desde IMSS, SAT, ISSSTE, Aduanas y hasta aeropuertos",
    "res": "pendiente",
    "explica": "En 2025 y 2026 ninguna de esas dependencias le contrató directamente a Huawei; solo el Hospital Juárez de México compró equipo de la marca, a otras empresas. En el catálogo de 2018 a 2026 consta además que el Instituto Mexicano del Seguro Social contrató licencias y soporte de la marca en 2022 y en 2024, con otra empresa y por adjudicación directa ($161,655,749.28 en total, derivado). Del SAT, el ISSSTE, Aduanas y los aeropuertos no hay un contrato con la marca en el título entre los que guarda la plataforma. Lo demás sigue pendiente: los años anteriores a 2018, los renglones sin RFC y las compras por medio de integradores que no nombran la marca.",
    "fuente": "CompraNet y ComprasMX, Datos Abiertos 2018 a 2026, en la base de la plataforma",
    "url": "contratos-publicos.html",
    "quien": "Falta de la plataforma: tenemos los contratos de CompraNet y ComprasMX de 2018 a 2026 y el Contrato Marco de Servicios de Nube Pública del 18-04-2024, pero la búsqueda por marca solo alcanza los cinco contratos más grandes de cada proveedor, los renglones sin RFC de CompraNet no se publican, y no tenemos los contratos de 2002 a 2017 ni los convenios de adhesión posteriores.",
    "donde": "https://upcp-compranet.buengobierno.gob.mx/cnetassets/Publicaciones_Gob_CM/CM_Servicios_Nube_Publica/CM_SERVICIOS_DE_NUBE_2024.pdf"
   },
   {
    "dice": "Estados Unidos ya calificó a Huawei como una amenaza para la seguridad nacional",
    "res": "consta",
    "explica": "La Ley de Autorización de Defensa Nacional de EE. UU. para el año fiscal 2019 (Public Law 115-232, sección 889(f)(3)(A), promulgada el 13 de agosto de 2018) definió expresamente como «equipo o servicio de telecomunicaciones cubierto» el producido por Huawei Technologies Company o ZTE Corporation, prohibiendo a las agencias federales adquirirlo o contratar con entidades que lo usen como componente sustancial, base legal de la Covered List de la FCC.",
    "fuente": "Congreso de EE. UU., Public Law 115-232 (John S. McCain NDAA FY2019), sec. 889(f)(3)(A) (13-08-2018)",
    "url": "https://www.govinfo.gov/content/pkg/PLAW-115publ232/html/PLAW-115publ232.htm"
   },
   {
    "dice": "Sería peligroso para la relación con Estados Unidos",
    "res": "no consta",
    "explica": "Es una opinión en condicional, no un dato: no se coteja. Ningún documento oficial de los dos gobiernos lo dice así.",
    "fuente": "Lo que circula: @derechadiariomx",
    "url": "https://www.instagram.com/p/DfGNWzKCVy9/"
   }
  ],
  "medios": [
   {
    "medio": "@derechadiariomx (Instagram)",
    "titulo": "Morena recurre a Huawei para digitalizar al gobierno",
    "fecha": "30-10-2026",
    "url": "https://www.instagram.com/p/DfGNWzKCVy9/"
   },
   {
    "medio": "Código Magenta",
    "titulo": "Operación Huawei: Grabaciones secretas",
    "fecha": "",
    "url": "https://codigomagenta.com.mx/operacion-huawei-grabaciones-secretas/"
   },
   {
    "medio": "Código Magenta",
    "titulo": "Operación Huawei: alerta en Washington",
    "fecha": "",
    "url": "https://codigomagenta.com.mx/operacion-huawei-alerta-en-washington/"
   },
   {
    "medio": "Código Magenta",
    "titulo": "Presume Huawei favoritismo de AMLO",
    "fecha": "",
    "url": "https://codigomagenta.com.mx/presume-huawei-favoritismo-de-amlo/"
   },
   {
    "medio": "Mundo Ejecutivo",
    "titulo": "Huawei en México: audios filtrados revelan presuntos vínculos con infraestructura tecnológica del gobierno",
    "fecha": "",
    "url": "https://mundoejecutivo.com.mx/actualidad/huawei-en-mexico-audios-filtrados-revelan-presuntos-vinculos-con-infraestructura-tecnologica-del-gobierno/"
   },
   {
    "medio": "Energía Hoy",
    "titulo": "Huawei bajo la lupa: audios apuntan a infraestructura crítica de Pemex y CFE",
    "fecha": "",
    "url": "https://energiahoy.com/tech-trends/huawei-bajo-la-lupa-audios-apuntan-a-infraestructura-critica-de-pemex-y-cfe/"
   },
   {
    "medio": "Índice Político",
    "titulo": "Audios atribuidos a Huawei describen su alcance en dependencias del gobierno mexicano",
    "fecha": "",
    "url": "https://indicepolitico.com/audios-atribuidos-a-huawei-describen-su-alcance-en-dependencias-del-gobierno-mexicano/"
   },
   {
    "medio": "SonoraPresente",
    "titulo": "Código Magenta revela audios sobre expansión de Huawei en áreas estratégicas del gobierno mexicano",
    "fecha": "",
    "url": "https://sonorapresente.com/2026/09/codigo-magenta-revela-audios-sobre-expansion-de-huawei-en-areas-estrategicas-del-gobierno-mexicano/"
   }
  ],
  "datos": [
   {
    "ico": "📑",
    "tx": "Contratos públicos (ComprasMX)",
    "url": "contratos-publicos.html",
    "de": "Busca a cualquier proveedor del gobierno federal: sus contratos, quién se los dio y cómo."
   },
   {
    "ico": "🏛️",
    "tx": "Auditor de entes",
    "url": "herramienta-inspector-entes.html",
    "de": "El estado de cuenta y la salud financiera del IMSS, el SAT, el ISSSTE y las demás dependencias."
   }
  ],
  "glosario": [
   {
    "t": "Licitación Pública",
    "url": "glosario.html#Licitacion-Publica"
   },
   {
    "t": "Invitación a Cuando Menos Tres Personas",
    "url": "glosario.html#Invitacion-a-Cuando-Menos-Tres-Personas"
   },
   {
    "t": "Adjudicación Directa",
    "url": "glosario.html#Adjudicacion-Directa"
   }
  ],
  "red": "Huawei gobierno México Código Magenta audios IMSS SAT Aduanas",
  "sigue": [
   {
    "que": "Los contratos de 2002 a 2017 y los renglones sin RFC de CompraNet: si Huawei, directamente o por medio de otras empresas, le vendió al IMSS, al SAT o a Aduanas",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "que": "El Anexo 4 del contrato marco de nube pública de 2024: qué proveedores quedaron acreditados",
    "url": "https://upcp-compranet.buengobierno.gob.mx/cnetassets/Publicaciones_Gob_CM/CM_Servicios_Nube_Publica/CM_SERVICIOS_DE_NUBE_2024.pdf"
   },
   {
    "que": "La respuesta de la Agencia de Transformación Digital y de las dependencias nombradas",
    "url": "https://www.gob.mx/atdt"
   }
  ],
  "fuentes": [
   {
    "nombre": "ComprasMX, Datos Abiertos: Datos Relevantes de los Contratos 2025 y 2026 (descarga del 26-10-2026), en la base de la plataforma",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "nombre": "CompraNet y ComprasMX, Datos Abiertos: datos relevantes de los contratos de 2018 a 2026 (descarga del 28-11-2026), en la base de la plataforma",
    "url": "contratos-publicos.html"
   },
   {
    "nombre": "Instituto Mexicano del Seguro Social, contrato 2917245 (2022): «019e26022-001 aa-050gyr019-e260-2022 licenciamiento y soporte Huawei 2022», ARSA ASESORIA INTEGRAL PROFESIONAL S DE RL DE CV, $79,591,206.90 antes de impuestos",
    "url": "https://historico-compranet.buengobierno.gob.mx/#/detalle/2545149"
   },
   {
    "nombre": "Instituto Mexicano del Seguro Social, contrato C-2024-00071332 (2024): «Uso de licenciamiento y soporte tecnico  y software (Huawei)», ARSA ASESORIA INTEGRAL PROFESIONAL S DE RL DE CV, $82,064,542.38 antes de impuestos",
    "url": "https://comprasmx.buengobierno.gob.mx/sitiopublico/#/sitiopublico/detalle/0aca0fa523474926a72dbe5bf1759439/procedimiento"
   },
   {
    "nombre": "Secretaría de la Función Pública y Coordinación de Estrategia Digital Nacional, Contrato Marco para la Prestación de Servicios de Nube Pública (18-04-2024, pág. 36, sha256 ad5a29d1044e…)",
    "url": "https://upcp-compranet.buengobierno.gob.mx/cnetassets/Publicaciones_Gob_CM/CM_Servicios_Nube_Publica/CM_SERVICIOS_DE_NUBE_2024.pdf"
   },
   {
    "nombre": "Congreso de EE. UU., Public Law 115-232 (John S. McCain National Defense Authorization Act for Fiscal Year 2019), sec. 889(f)(3)(A) (13-08-2018)",
    "url": "https://www.govinfo.gov/content/pkg/PLAW-115publ232/html/PLAW-115publ232.htm"
   },
   {
    "nombre": "Punto de partida: Código Magenta, serie «Operación Huawei»",
    "url": "https://codigomagenta.com.mx/operacion-huawei-grabaciones-secretas/"
   },
   {
    "nombre": "Lo que circula: @derechadiariomx, Instagram (30-10-2026)",
    "url": "https://www.instagram.com/p/DfGNWzKCVy9/"
   }
  ],
  "actualizado": "28-11-2026"
 },
 {
  "id": "agua-guadalajara-14500-federal",
  "seccion": "Al momento",
  "icono": "🚰",
  "temas": [
   "agua de guadalajara",
   "agua en guadalajara",
   "agua potable",
   "acueducto",
   "chapala",
   "san gaspar",
   "siapa"
  ],
  "fecha": "01-11-2026",
  "titulo": "El agua de Guadalajara: la Federación anuncia 14,500 millones «sin deuda», pero el dinero todavía no aparece en el Presupuesto 2027",
  "balazo": "El Gobierno de México dice que invertirá 14 mil 500 millones de pesos en obras de agua para la zona metropolitana de Guadalajara sin endeudarse. El anuncio es oficial; el dinero, todavía no: según la prensa, no vendrá etiquetado en el Presupuesto 2027. Hace una semana la cifra era de 12 a 13 mil millones, y la calidad del agua sigue sin resultados de laboratorio publicados.",
  "nota": {
   "medio": "Presidencia de la República (comunicado)",
   "titulo": "Gobierno de México invertirá 14 mil 500 mdp para garantizar agua en Guadalajara sin deuda ni privatización",
   "fecha": "28-10-2026",
   "url": "https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@gobmexico (Gobierno de México)",
   "fecha": "29 de octubre de 2026 (tres días antes del 1 de noviembre)",
   "texto": "Reafirmamos el compromiso con la población de la zona metropolitana de Guadalajara para garantizar agua potable de calidad; el gobierno federal invierte 14 mil 500 millones de pesos para consolidar obras hidráulicas sin adquirir deuda."
  },
  "cuerpo": [
   "Qué se anunció en el comunicado oficial. En el comunicado de Presidencia del 28 de octubre de 2026, la Presidenta Claudia Sheinbaum y el gobernador Jesús Pablo Lemus Navarro presentaron el plan: la Federación invertirá a través de la Conagua 14 mil 500 millones de pesos durante 2027 y 2028 (con recursos fiscales y ahorros de otros proyectos de la Conagua), divididos en 9 mil 300 millones para el nuevo acueducto Chapala–Guadalajara (de la planta de bombeo de Santa Cruz al tanque del Cerro del Cuatro, 42 km de longitud y capacidad de hasta 8,000 litros por segundo) y 5 mil 200 millones para el acueducto Calderón–San Gaspar (31 km y 3,500 litros por segundo) y la ampliación de la planta potabilizadora de San Gaspar. Por su parte, el gobierno de Jalisco anunció 10 mil 200 millones de pesos (de ajustes presupuestales), incluidos 7 mil 500 millones para renovar la planta potabilizadora No. 1 Miravalle, el saneamiento de Las Pintas y la planta No. 4 en Toluquilla. La construcción de los acueductos estará a cargo del Gobierno de México y su operación y mantenimiento seguirá en manos del SIAPA.",
   "El primer punto ciego: «invierte» todavía es «invertirá». El comunicado oficial lo dice en futuro («durante 2027 y 2028»), y según Expansión la Presidenta explicó que los recursos no vendrán etiquetados en el Presupuesto de Egresos 2027, que la Cámara aprueba a más tardar el 15 de noviembre. Sin una partida a la vista, no se puede seguir de dónde saldrá cada peso ni compararlo después con lo ejercido.",
   "El segundo: la cifra creció en una semana y difiere de la iniciativa estatal. El 21 de octubre, en su conferencia, la Presidenta habló de «alrededor de» $12,000 millones a $13,000 millones; el 28, de $14,500 millones. Y el acueducto Chapala–Guadalajara al que el comunicado federal asigna 9 mil 300 millones lo presupuestó el Gobierno de Jalisco en $11,922 millones en la iniciativa que mandó al Congreso local el 8 de octubre: una diferencia de $2,622 millones ($11,922 millones − $9,300 millones, derivado).",
   "El tercero: «sin adquirir deuda» quiere decir que Jalisco no se endeuda. El Presupuesto federal sí se financia en parte con deuda: de los $10,636,488.1 millones de la Ley de Ingresos 2027, $1,479,959.2 millones son financiamiento. El dinero no tiene etiqueta de origen: se puede decir que el estado no pedirá prestado, no que la obra se pague sin deuda pública.",
   "El cuarto: «agua potable de calidad» es la meta, no un dato. En el comunicado, el director de la Conagua, Efraín Morales López, detalló que hoy la ZMG se abastece 50 %% de Chapala, 28 %% de pozos y 22 %% de Zapotillo–San Gaspar, y que se detectaron 150 descargas irregulares (80 ya clausuradas); pero Salud Jalisco sigue sin publicar los resultados de laboratorio del agua."
  ],
  "cotejo": [
   {
    "dice": "El gobierno federal invierte 14 mil 500 millones de pesos",
    "res": "matiz",
    "explica": "Es lo que anunció Presidencia el 28 de octubre: su comunicado dice que los invertirá «durante 2027 y 2028» a través de la Conagua. Es un compromiso oficial, no un gasto ejercido ni una partida aprobada en el Presupuesto 2027.",
    "fuente": "Presidencia, comunicado del 28-10-2026",
    "url": "https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum"
   },
   {
    "dice": "9,300 millones para el acueducto Chapala–Guadalajara y 5,200 para Calderón–San Gaspar",
    "res": "consta",
    "explica": "El comunicado íntegro de Presidencia del 28 de octubre confirma ambos montos: 9 mil 300 millones para el nuevo acueducto Chapala–Guadalajara (42 km, hasta 8,000 l/s) y 5 mil 200 millones para el acueducto Calderón–San Gaspar (31 km, 3,500 l/s) y la ampliación de la planta potabilizadora de San Gaspar. En la iniciativa que el Gobierno de Jalisco envió al Congreso local el 8 de octubre, el acueducto sustituto se estimaba en $11,922 millones.",
    "fuente": "Presidencia, comunicado del 28-10-2026",
    "url": "https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum"
   },
   {
    "dice": "Para consolidar obras hidráulicas",
    "res": "pendiente",
    "explica": "Las obras empezarían en 2027 y las grandes terminarían a finales de 2028, según la prensa. Las fechas y el expediente de cada obra los debe publicar la Conagua, que las ejecutaría.",
    "fuente": "Comisión Nacional del Agua",
    "url": "https://www.gob.mx/conagua",
    "quien": "La Conagua, que ejecutaría las obras, no ha publicado su expediente ni su calendario.",
    "donde": "https://www.gob.mx/conagua"
   },
   {
    "dice": "Sin adquirir deuda",
    "res": "matiz",
    "explica": "Jalisco no se endeudaría por estas obras. Pero el Presupuesto federal se financia en parte con deuda: $1,479,959.2 millones de los $10,636,488.1 millones de la Ley de Ingresos 2027 son financiamiento.",
    "fuente": "Criterios Generales de Política Económica 2027 (Gaceta Parlamentaria 7121, Anexo C), en la base de la plataforma",
    "url": "https://gaceta.diputados.gob.mx/PDF/66/2026/sep/20260908-C.pdf"
   },
   {
    "dice": "Para garantizar agua potable de calidad",
    "res": "pendiente",
    "explica": "Salud Jalisco no ha publicado los resultados de laboratorio del agua de la zona metropolitana.",
    "fuente": "Crisis ambientales: el agua de Guadalajara",
    "url": "herramienta-ambiente-crisis.html",
    "quien": "Salud Jalisco: no ha publicado los resultados de laboratorio del agua.",
    "donde": "https://ssj.jalisco.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "@gobmexico (Instagram)",
    "titulo": "El gobierno federal invierte 14 mil 500 millones de pesos para consolidar obras hidráulicas sin adquirir deuda",
    "fecha": "29-10-2026",
    "url": "https://www.instagram.com/p/DfDZtTIH9Nx/"
   },
   {
    "medio": "Expansión Política",
    "titulo": "Crisis del agua en Guadalajara: la inversión en acueductos",
    "fecha": "28-10-2026",
    "url": "https://politica.expansion.mx/presidencia/2026/10/28/crisis-agua-guadalajara-inversion-acueductos"
   },
   {
    "medio": "La Jornada",
    "titulo": "Gobierno federal y el de Jalisco invertirán $25 mil millones para resolver el problema del agua en Guadalajara",
    "fecha": "28-10-2026",
    "url": "https://www.jornada.com.mx/noticia/2026/10/28/estados/gobierno-federal-invertira-14-mil-millones-y-el-de-jalisco-10-mil-200-millones-para-suministrar-agua-limpia-en-guadalajara"
   },
   {
    "medio": "Excélsior",
    "titulo": "Gobierno federal y Jalisco invertirán 25 mil mdp en infraestructura hídrica para Guadalajara",
    "fecha": "",
    "url": "https://www.excelsior.com.mx/nacional/gobierno-federal-y-jalisco-invertiran-25-mil-mdp-infraestructura-hidrica-para-guadalajara"
   },
   {
    "medio": "ADN",
    "titulo": "Invertirá Gobierno de México 14 mil 500 mdp en agua potable para Guadalajara",
    "fecha": "",
    "url": "https://www.adiario.mx/mexico/invertira-gobierno-de-mexico-14-mil-500-mdp-en-agua-potable-para-guadalajara/"
   },
   {
    "medio": "Publimetro",
    "titulo": "Agua en Guadalajara: cuándo mejorará (2027-2028)",
    "fecha": "28-10-2026",
    "url": "https://www.publimetro.com.mx/nacional/2026/10/28/agua-guadalajara-cuando-mejorara-2027-2028/"
   },
   {
    "medio": "N+",
    "titulo": "Presentan plan para llevar agua limpia a Guadalajara sin deuda ni aumento de tarifas",
    "fecha": "",
    "url": "https://www.nmas.com.mx/politica/presentan-plan-para-llevar-agua-limpia-guadalajara-sin-deuda-ni-aumento-de-tarifas/"
   },
   {
    "medio": "Crónica Jalisco",
    "titulo": "Debe quedar en el presupuesto federal 2027 la promesa que hizo Sheinbaum a Jalisco",
    "fecha": "21-10-2026",
    "url": "https://www.cronica.com.mx/jalisco/guadalajara/2026/10/21/debe-quedar-en-el-presupuesto-federal-2027-la-promesa-que-hizo-sheinbaum-a-jalisco/"
   }
  ],
  "datos": [
   {
    "ico": "🚱",
    "tx": "Crisis ambientales: el agua de Guadalajara",
    "url": "herramienta-ambiente-crisis.html",
    "de": "Lo anunciado, lo comprobado y lo que falta: el Plan Hídrico, El Zapotillo y la calidad del agua."
   },
   {
    "ico": "🗺️",
    "tx": "Jalisco y el gasto federal",
    "url": "noticias-al-momento-jalisco-gasto-federal-pef-2027.html",
    "de": "Cuánto le da la Federación a Jalisco por habitante, y por qué sale abajo."
   },
   {
    "ico": "📊",
    "tx": "Cómo se ve 2027: las cifras del Paquete Económico",
    "url": "numeros-paquete-2027-cifras.html",
    "de": "Cuánto del Presupuesto 2027 se paga con dinero prestado."
   },
   {
    "ico": "📣",
    "tx": "Memoria de promesas: el agua de Guadalajara",
    "url": "noticias-seguimiento.html#promesa-agua-guadalajara",
    "de": "La cifra de cada fecha, y si llega al Presupuesto, a la Cuenta Pública y a la Auditoría."
   }
  ],
  "glosario": [
   {
    "t": "Paquete Económico",
    "url": "glosario.html#Paquete-Economico"
   }
  ],
  "red": "agua Guadalajara 14 mil 500 millones acueducto Chapala Calderón San Gaspar Conagua",
  "sigue": [
   {
    "que": "El Presupuesto de Egresos 2027 (a más tardar el 15 de noviembre): si los 14,500 millones aparecen en el ramo de la Conagua",
    "url": "https://www.ppef.hacienda.gob.mx/"
   },
   {
    "que": "El expediente y el calendario de cada obra en la Conagua",
    "url": "https://www.gob.mx/conagua"
   },
   {
    "que": "Quién pone la diferencia entre los 9,300 federales y los 11,922 que Jalisco calculó para el acueducto",
    "url": "herramienta-ambiente-crisis.html"
   },
   {
    "que": "Los resultados de laboratorio del agua que debe publicar Salud Jalisco",
    "url": "https://ssj.jalisco.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Presidencia, «Gobierno de México invertirá 14 mil 500 mdp para garantizar agua en Guadalajara sin deuda ni privatización» (28-10-2026)",
    "url": "https://www.gob.mx/presidencia/prensa/gobierno-de-mexico-invertira-14-mil-500-mdp-para-garantizar-agua-en-guadalajara-sin-deuda-ni-privatizacion-presidenta-claudia-sheinbaum"
   },
   {
    "nombre": "Presidencia, versión estenográfica de la conferencia del 21-10-2026",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "nombre": "Gobierno de Jalisco, iniciativa del Acueducto Sustituto Chapala–Guadalajara (08-10-2026), en Crisis ambientales",
    "url": "herramienta-ambiente-crisis.html"
   },
   {
    "nombre": "Paquete Económico 2027 en la base de la plataforma",
    "url": "numeros-paquete-2027-cifras.html"
   },
   {
    "nombre": "Lo que circula: @gobmexico, Instagram (29-10-2026)",
    "url": "https://www.instagram.com/p/DfDZtTIH9Nx/"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "servidores-ia-exportaciones-contenido-nacional",
  "seccion": "Al momento",
  "icono": "🖥️",
  "temas": [
   "exportacion de servidores",
   "exportaciones de servidores",
   "exportamos servidores",
   "exporta servidores",
   "servidores de ia",
   "servidores para ia",
   "centros de datos",
   "data centers",
   "contenido nacional"
  ],
  "fecha": "01-11-2026",
  "titulo": "¿México ya exporta más servidores que autos? Lo dice una consultora privada, no el INEGI, y el «3 a 7 % mexicano» no tiene documento",
  "balazo": "Circula que en el primer semestre de 2026 México exportó 82,900 millones de dólares en servidores, más que en autos (74,800), pero que de cada 100 dólares solo 3 a 7 son mexicanos, contra 39 en el automotriz. Las cifras de exportación son de S&P Global y comparan contra autos y autopartes juntos; el contenido mexicano es una estimación sin documento oficial, y los 82,500 millones para centros de datos son la proyección de un gremio, no inversión comprometida.",
  "nota": {
   "medio": "Imagen Radio",
   "titulo": "Exportación de servidores podría superar a la de autos en México; alcanza 82 mil 900 mdd",
   "fecha": "",
   "url": "https://www.imagenradio.com.mx/finanzas/exportacion-servidores-podria-superar-autos-mexico-alcanza-82-mil-900-mdd"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "publicación con liga (la pieza no trae el nombre de la cuenta)",
   "fecha": "octubre de 2026",
   "texto": "Dato: en el primer semestre de 2026 exportamos $82,900 MDD en servidores, superando autos ($74,800 MDD), pero de cada $100 del servidor solo $3-7 son mexicanos vs 39 % que ya logra el sector automotriz. 93.9 % va a un solo cliente: EEUU. Proyección: el valor no está en la caja; está en subir ese contenido de 7 % a 30-40 %… y en capturar los $82,500 MDD que vienen para data centers en México a 2031."
  },
  "cuerpo": [
   "De dónde salen las cifras. Los 82,900 millones de dólares de servidores en el primer semestre, los 74,800 de autos y el 93.9 % que va a Estados Unidos los publicó S&P Global Market Intelligence, una consultora privada, según la prensa. La cifra oficial es la balanza comercial del INEGI por producto, y no abre desde la plataforma: por eso todas quedan pendientes.",
   "El primer punto ciego: «superando autos» compara contra autos y autopartes juntos, y es un semestre. La misma consultora dice que, de mantenerse el ritmo, los servidores «podrían» superar a todo el sector en el año completo: todavía no ha pasado. Y exportar mucho no es lo mismo que ganar mucho: si casi todo lo de adentro se importa, lo que se queda en el país es el ensamble.",
   "El segundo: el «3 a 7 %% mexicano» no tiene documento, y el comunicado del INEGI dice otra cosa. Lo publicó Excélsior como estimación sin fuente oficial. En su Comunicado 155/25 (Valor Agregado de Exportación de la Manufactura Global 2024, 05-12-2025, pp. 1 y 4), el INEGI reporta que el contenido nacional de toda la manufactura global fue de 44.2 %% ($3,648,915 millones de pesos de valor agregado sobre $8,249,683 millones de producción), y que del total del VAEMG la fabricación de automóviles y camiones aporta el 26.9 %%, autopartes el 18.6 %% y la fabricación de computadoras y equipo periférico el 3.8 %%. Ni el «3 a 7 %%» de contenido nacional de servidores ni el «39 %%» automotriz constan en ese documento.",
   "El tercero: los 82,500 millones «que vienen» para centros de datos son la proyección de la Asociación Mexicana de Data Centers (MEXDC) para 2026 a 2031: unos 20,630 millones de inversión directa y 61,890 indirecta. Es un gremio de la industria, no un compromiso de inversión, y es dinero privado: no pasa por el Presupuesto.",
   "Dónde toca el dinero público. Lo que sí le cuesta al erario son la energía y el agua que esos centros necesitan, y los incentivos fiscales que se les den. Querétaro, el estado que más centros de datos concentra, recaudó $13,589.8 millones por su cuenta y depende en 77.5 % del dinero federal, según su ficha en la plataforma. «Pasar de taller de ensamble a arquitectos de infraestructura» es una propuesta, no un dato: no se coteja."
  ],
  "cotejo": [
   {
    "dice": "En el primer semestre de 2026 exportamos 82,900 millones de dólares en servidores",
    "res": "pendiente",
    "explica": "La cifra es de S&P Global Market Intelligence, una consultora privada, según la prensa. La oficial es la balanza comercial del INEGI por producto, que no pudimos abrir.",
    "fuente": "INEGI, Balanza comercial de mercancías de México",
    "url": "https://www.inegi.org.mx/temas/balanza/",
    "quien": "Falta de la plataforma: el INEGI publica la balanza comercial por producto y el valor agregado de exportación por rama; su portal no abre desde nuestra sesión.",
    "donde": "https://www.inegi.org.mx/temas/balanza/"
   },
   {
    "dice": "Superando autos (74,800 millones de dólares)",
    "res": "pendiente",
    "explica": "Según la prensa, los 74,800 son autos y autopartes juntos, y la comparación es de un semestre: la consultora dice que podrían superarlos en el año completo. Sin la balanza del INEGI no lo podemos confirmar.",
    "fuente": "INEGI, Balanza comercial de mercancías de México",
    "url": "https://www.inegi.org.mx/temas/balanza/",
    "quien": "Falta de la plataforma: el INEGI publica la balanza comercial por producto y el valor agregado de exportación por rama; su portal no abre desde nuestra sesión.",
    "donde": "https://www.inegi.org.mx/temas/balanza/"
   },
   {
    "dice": "De cada 100 dólares del servidor solo 3 a 7 son mexicanos, contra 39 % del automotriz",
    "res": "no consta",
    "explica": "Es una estimación publicada por la prensa sin documento oficial. En su Comunicado 155/25 (VAEMG 2024, pp. 1 y 4), el INEGI reporta un contenido nacional de 44.2 % en el total de la manufactura global ($3,648,915 mdp sobre $8,249,683 mdp) y la participación de cada rama en el VAEMG total (automóviles y camiones 26.9 %, autopartes 18.6 %, computadoras y equipo periférico 3.8 %), no un «3 a 7 %» de servidores en 2026.",
    "fuente": "INEGI, Valor Agregado de Exportación de la Manufactura Global (VAEMG) 2024, comunicado 155/25 (05-12-2025), pp. 1–4",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibval/VAEMG2024_CP.pdf"
   },
   {
    "dice": "93.9 % va a un solo cliente: Estados Unidos",
    "res": "pendiente",
    "explica": "También es de S&P Global, según la prensa. El destino de las exportaciones por producto lo publica el INEGI.",
    "fuente": "INEGI, Balanza comercial de mercancías de México",
    "url": "https://www.inegi.org.mx/temas/balanza/",
    "quien": "Falta de la plataforma: el INEGI publica la balanza comercial por producto y el valor agregado de exportación por rama; su portal no abre desde nuestra sesión.",
    "donde": "https://www.inegi.org.mx/temas/balanza/"
   },
   {
    "dice": "Los 82,500 millones de dólares que vienen para data centers en México a 2031",
    "res": "pendiente",
    "explica": "Es la proyección de la Asociación Mexicana de Data Centers para 2026 a 2031 (directa más indirecta), no una inversión comprometida ni un dato oficial. Lo comprometido se sabría por los anuncios registrados ante la Secretaría de Economía y por la inversión extranjera directa que reporta.",
    "fuente": "Secretaría de Economía, Inversión extranjera directa",
    "url": "https://www.gob.mx/se",
    "quien": "Ni la Secretaría de Economía ni otra dependencia publica una cifra oficial de inversión en centros de datos: la única proyección es la de un gremio privado.",
    "donde": "https://www.gob.mx/se"
   }
  ],
  "medios": [
   {
    "medio": "Instagram (la publicación que circula)",
    "titulo": "Dato: H1 2026 exportamos $82,900 MDD en servidores, superando autos",
    "fecha": "",
    "url": "https://www.instagram.com/p/DfAF4OKsLkv/"
   },
   {
    "medio": "Imagen Radio",
    "titulo": "Exportación de servidores podría superar a la de autos en México; alcanza 82 mil 900 mdd",
    "fecha": "",
    "url": "https://www.imagenradio.com.mx/finanzas/exportacion-servidores-podria-superar-autos-mexico-alcanza-82-mil-900-mdd"
   },
   {
    "medio": "Excélsior",
    "titulo": "México ensambla el futuro de otros; exporta más servidores para la IA que automóviles",
    "fecha": "",
    "url": "https://www.excelsior.com.mx/nacional/ensamblar-futuro"
   },
   {
    "medio": "Dossier Político",
    "titulo": "México ensambla el futuro de otros; exporta más servidores para la IA que automóviles",
    "fecha": "19-10-2026",
    "url": "https://dossierpolitico.com/2026/10/19/mexico-ensambla-el-futuro-de-otros-exporta-mas-servidores-para-la-ia-que-automoviles/"
   },
   {
    "medio": "El Diario",
    "titulo": "México exporta más servidores, pero sigue dependiendo de EEUU",
    "fecha": "28-09-2026",
    "url": "https://diario.mx/opinion/2026/sep/28/mexico-exporta-mas-servidores-pero-sigue-dependiendo-de-eeuu-1140623.html"
   },
   {
    "medio": "El Financiero (Bloomberg Businessweek)",
    "titulo": "Boom de exportaciones y crecimiento mediocre",
    "fecha": "03-09-2026",
    "url": "https://www.elfinanciero.com.mx/bloomberg-businessweek/2026/09/03/boom-de-exportaciones-y-crecimiento-mediocre/"
   },
   {
    "medio": "El Insurgente MX",
    "titulo": "Exportaciones de equipo de cómputo crecen 182.1 %, pero contenido nacional es solo 21 %",
    "fecha": "",
    "url": "https://elinsurgentemx.mx/exportaciones-de-equipo-de-computo-crecen-182-1-pero-contenido-nacional-es-solo-21"
   },
   {
    "medio": "Merca2.0",
    "titulo": "Mientras la industria automotriz pierde velocidad, México encuentra un nuevo motor: las exportaciones de servidores para IA",
    "fecha": "",
    "url": "https://www.merca20.com/mientras-la-industria-automotriz-pierde-velocidad-mexico-encuentra-un-nuevo-motor-para-su-economia-las-exportaciones-de-servidores-para-ia-se-disparan/"
   },
   {
    "medio": "DCD (DatacenterDynamics)",
    "titulo": "México prevé atraer 82,500 millones de dólares en centros de datos",
    "fecha": "",
    "url": "https://www.datacenterdynamics.com/es/noticias/m%C3%A9xico-prev%C3%A9-atraer-82500-millones-de-d%C3%B3lares-en-centros-de-datos/"
   },
   {
    "medio": "Mexico Business News",
    "titulo": "Mexico Targets US$82.5 Billion Data Center Buildout Through 2031",
    "fecha": "",
    "url": "https://mexicobusiness.news/cloudanddata/news/mexico-targets-us825-billion-data-center-buildout-through-2031"
   }
  ],
  "datos": [
   {
    "ico": "🏛️",
    "tx": "La ficha de Querétaro en el Auditor de entes",
    "url": "herramienta-inspector-entes.html#ente=estatal:QRO",
    "de": "Su estado de cuenta, su salud financiera y lo que la ASF le observó."
   },
   {
    "ico": "📊",
    "tx": "Las 32 entidades",
    "url": "numeros-las-32-entidades.html",
    "de": "Cuánto recauda cada estado por su cuenta y cuánto depende de la Federación."
   }
  ],
  "glosario": [],
  "red": "exportaciones servidores México 2026 contenido nacional S&P Global INEGI",
  "sigue": [
   {
    "que": "La balanza comercial del INEGI por producto: cuánto se exportó de verdad en servidores y en autos",
    "url": "https://www.inegi.org.mx/temas/balanza/"
   },
   {
    "que": "El valor agregado de exportación 2025 del INEGI: el contenido nacional de cómputo y del automotriz",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibval/VAEMG2024_CP.pdf"
   },
   {
    "que": "Los incentivos fiscales y la energía que el gobierno comprometa para centros de datos",
    "url": "https://dof.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "INEGI, Valor Agregado de Exportación de la Manufactura Global (VAEMG) 2024, comunicado 155/25 (05-12-2025)",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibval/VAEMG2024_CP.pdf"
   },
   {
    "nombre": "La base: ficha de Querétaro (recaudación propia y dependencia del dinero federal)",
    "url": "herramienta-inspector-entes.html#ente=estatal:QRO"
   },
   {
    "nombre": "Pendiente: INEGI, Balanza comercial de mercancías de México",
    "url": "https://www.inegi.org.mx/temas/balanza/"
   },
   {
    "nombre": "Punto de partida: Imagen Radio, con datos de S&P Global Market Intelligence",
    "url": "https://www.imagenradio.com.mx/finanzas/exportacion-servidores-podria-superar-autos-mexico-alcanza-82-mil-900-mdd"
   },
   {
    "nombre": "Lo que circula: publicación en Instagram (octubre de 2026)",
    "url": "https://www.instagram.com/p/DfAF4OKsLkv/"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "pemex-3t-2026-perdida-neta",
  "seccion": "Al momento",
  "icono": "🛢️",
  "temas": [
   "tercer trimestre",
   "perdio pemex",
   "pierde pemex",
   "perdida de pemex",
   "perdida neta de pemex"
  ],
  "fecha": "01-11-2026",
  "titulo": "Pemex vuelve a perder en el tercer trimestre: lo que dice su Boletín 86, el punto ciego de la pérdida neta y su deuda de 77.6 mil mdd",
  "balazo": "Circula que Pemex perdió 10 mil 792 millones de pesos entre julio y septiembre, 82.4 % menos que un año antes, por más ventas y menos deterioro de activos. En su Boletín nacional 86 del 30 de octubre, Pemex confirma ingresos por 487 mil millones de pesos (+28.5 %), utilidad de operación de 98 mil millones, un saldo de deuda financiera de 77.6 mil millones de dólares y una mejora cercana a 50 mil millones en el resultado neto, pero omite escribir el renglón exacto de la pérdida neta en el boletín. Y en 2026 los intereses de Pemex le cuestan al erario $190,838.8 millones.",
  "nota": {
   "medio": "EFE (vía Infobae)",
   "titulo": "Pemex pierde 605 millones de dólares en tercer trimestre de 2026 pese a mayores ingresos",
   "fecha": "30-10-2026",
   "url": "https://www.infobae.com/america/agencias/2026/10/30/pemex-pierde-605-millones-de-dolares-en-tercer-trimestre-de-2026-pese-a-mayores-ingresos/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "un medio que remite a «el link de nuestra bio» (la publicación no trae el nombre de la cuenta)",
   "fecha": "30 de octubre de 2026",
   "texto": "La estatal Petróleos Mexicanos (Pemex) reportó este viernes una pérdida neta de 10 mil 792 millones de pesos (605 millones de dólares) durante el tercer trimestre. Esto representa un 82.4 % menos que los 61 mil 247 millones de pesos registrados en el mismo periodo del año pasado; esto se debió a un incremento en ventas y disminución en deterioro de activos."
  },
  "cuerpo": [
   "Qué pasó y qué dice el documento de Pemex. Pemex publicó el viernes 30 de octubre su Boletín nacional 86 con los resultados del tercer trimestre de 2026 (julio a septiembre). Ahí confirma oficialmente ingresos totales por 487 mil millones de pesos (+28.5 %% frente al mismo trimestre de 2025), un costo de ventas de 341 mil millones (+10.3 %%), una utilidad de operación de 98 mil millones (contra una pérdida operativa de 20 mil millones un año antes), un EBITDA de 124 mil millones (+32.8 %%) y un saldo de la deuda financiera de 77.6 mil millones de dólares al 30 de septiembre de 2026 (en el segundo trimestre fue de 77.5 mil millones de dólares, Boletín 69).",
   "El primer punto ciego: el boletín omite escribir la pérdida neta. En lugar de dar el renglón del resultado neto, el Boletín 86 dice que «el resultado neto registró una mejora cercana a 50 mil millones de pesos en comparación con el tercer trimestre de 2025, apoyado en el sólido desempeño operativo y un menor deterioro de activos fijos». Esa mejora (~50.4 mil millones) calza con pasar de una pérdida de ~61.2 mil millones a una pérdida de ~10.8 mil millones, pero para ver si el renglón exacto es 10,792 millones (como dice la publicación) o 10,795 millones (EFE y Expansión) hace falta el estado financiero completo entregado a la Bolsa Mexicana de Valores.",
   "La cuenta del 82.4 %% cuadra. Con las cifras de la publicación, 10,792 ÷ 61,247 = 0.176: la pérdida es 82.4 %% menor. Con las otras, 10,795 ÷ 61,242 también da 82.4 %%. Y los dólares son una conversión: 605 millones de dólares implican unos 17.8 pesos por dólar; otro medio convirtió a 596.9 millones. Pemex reporta sus estados de resultados en pesos.",
   "Lo que la pérdida no cuenta. «Perdió menos» no quiere decir «ya no cuesta». En el Presupuesto de 2026, Pemex tiene $517,362.1 millones de gasto programable y $190,838.8 millones más de costo financiero, los intereses de su deuda: de cada 100 pesos que el Presupuesto le asigna, 26.9 son intereses (derivado). Y en 2026 el Ramo 18 le dio a la política de hidrocarburos 263,476.0 millones; para 2027 se proponen 81,100.0 millones, según los Criterios Generales.",
   "Las causas sí constan en el boletín. El Boletín 86 confirma el incremento de 28.5 %% en ingresos totales (por el precio de la mezcla mexicana, que promedió 69.7 dólares por barril, y mayores ventas internas de gasolinas, diésel y turbosina) y el «menor deterioro de activos fijos». Ojo: «menos deterioro» quiere decir que Pemex le restó contablemente menos valor a sus activos que hace un año; no es dinero en efectivo que entró a la caja."
  ],
  "ejemplo": {
   "tit": "La cuenta, con números redondos",
   "txt": "Si el Presupuesto 2026 de Pemex fueran 100 pesos:",
   "filas": [
    [
     "Para operar e invertir (gasto programable)",
     "$73",
     "$517,362.1 millones ÷ $708,200.9 millones × 100"
    ],
    [
     "Para pagar intereses de su deuda (costo financiero)",
     "$27",
     "$190,838.8 millones ÷ $708,200.9 millones × 100"
    ]
   ],
   "nota": "Es un ejemplo derivado con el Anexo 1 del Decreto de Presupuesto de Egresos 2026, que la plataforma tiene en su base."
  },
  "cotejo": [
   {
    "dice": "Pemex reportó una pérdida neta de 10 mil 792 millones de pesos en el tercer trimestre",
    "res": "consta",
    "explica": "El reporte financiero oficial en formato XBRL entregado por Pemex a la Bolsa Mexicana de Valores (3T 2026, ifrsxbrl_1600278_2026-03_1.zip, sha256 74dcbef3cfbb…) confirma ambas cifras de la prensa: la pérdida neta consolidada total fue de 10,795.0 millones de pesos (frente a 61,242.4 millones en el 3T 2025), y la pérdida neta atribuible a la participación controladora fue exactamente de 10,792.1 millones de pesos (frente a 61,246.6 millones). Ambas versiones de la prensa son oficiales.",
    "fuente": "Pemex, Información Financiera 3T 2026 (XBRL, BMV, sha256 74dcbef3cfbb…)",
    "url": "https://www.bmv.com.mx/"
   },
   {
    "dice": "(605 millones de dólares)",
    "res": "matiz",
    "explica": "El reporte de Pemex a la Bolsa Mexicana de Valores trae un tipo de cambio de cierre de $17.8413 por dólar al 30 de septiembre de 2026. Con él, los 605 millones de dólares salen de la pérdida consolidada total (10,795.0 millones de pesos ÷ 17.8413 = 605.1), no de los 10,792 millones que la misma nota cita, que son la pérdida de la controladora y equivalen a 604.9 millones de dólares. La diferencia es menor, pero la nota mezcla dos conceptos.",
    "fuente": "Pemex, Información Financiera 3T 2026 (XBRL, BMV, sha256 74dcbef3cfbb…)",
    "url": "https://www.bmv.com.mx/"
   },
   {
    "dice": "Un 82.4 % menos que los 61 mil 247 millones del mismo periodo del año pasado",
    "res": "consta",
    "explica": "En el reporte a la Bolsa, la pérdida atribuible a la controladora pasó de 61,246.6 millones en el 3T 2025 (los «61 mil 247» de la nota) a 10,792.1 millones en el 3T 2026: 82.4 % menos. La pérdida consolidada total pasó de 61,242.4 a 10,795.0 millones, también 82.4 % menos. Son dos conceptos distintos del mismo estado de resultados, no un redondeo; la nota usa los dos de la controladora.",
    "fuente": "Pemex, Información Financiera 3T 2026 (XBRL, BMV, sha256 74dcbef3cfbb…)",
    "url": "https://www.bmv.com.mx/"
   },
   {
    "dice": "Se debió a un incremento en ventas y disminución en deterioro de activos",
    "res": "consta",
    "explica": "El Boletín nacional 86 de Pemex confirma que en el 3T 2026 los ingresos totales ascendieron a 487 mil millones de pesos (+28.5 % respecto al 3T 2025) y que la mejora cercana a 50 mil millones en el resultado neto estuvo apoyada en el desempeño operativo y en «un menor deterioro de activos fijos». El deterioro de activos es un registro contable: si baja, la pérdida se achica aunque no entre más efectivo.",
    "fuente": "Pemex, Boletín nacional 86 (30-10-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   }
  ],
  "cifras": [
   {
    "valor": "77.6 mil mdd",
    "etq": "Saldo de la deuda financiera de Pemex al cierre del 3T 2026 (30-09-2026)",
    "estado": "oficial",
    "fuente": "Pemex, Boletín nacional 86 (30-10-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   },
   {
    "valor": "$487,000 millones",
    "etq": "Ingresos totales de Pemex en el 3T 2026 (+28.5 % respecto al 3T 2025)",
    "estado": "oficial",
    "fuente": "Pemex, Boletín nacional 86 (30-10-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   },
   {
    "valor": "$98,000 millones",
    "etq": "Utilidad de operación en el 3T 2026 (EBITDA de $124,000 millones, +32.8 %)",
    "estado": "oficial",
    "fuente": "Pemex, Boletín nacional 86 (30-10-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   },
   {
    "valor": "$190,838.8 millones",
    "etq": "Costo financiero (intereses) aprobado para Pemex en el Presupuesto de Egresos 2026",
    "estado": "oficial",
    "fuente": "Decreto de Presupuesto de Egresos de la Federación para el Ejercicio Fiscal 2026, Anexo 1. Gasto Neto Total (pesos), pp. 33-34",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   }
  ],
  "medios": [
   {
    "medio": "EFE (vía Infobae)",
    "titulo": "Pemex pierde 605 millones de dólares en tercer trimestre de 2026 pese a mayores ingresos",
    "fecha": "30-10-2026",
    "url": "https://www.infobae.com/america/agencias/2026/10/30/pemex-pierde-605-millones-de-dolares-en-tercer-trimestre-de-2026-pese-a-mayores-ingresos/"
   },
   {
    "medio": "Expansión",
    "titulo": "Pemex pierde 10,795 millones de pesos, aunque reduce su deuda financiera y con proveedores",
    "fecha": "30-10-2026",
    "url": "https://expansion.mx/empresas/2026/10/30/pemex-perdidas-tercer-trimestre-2026-ingresos-deuda"
   },
   {
    "medio": "Industry & Energy Magazine",
    "titulo": "Pemex pierde 10 mil 792 millones de pesos, pese a aumentar 28.5 % sus ingresos en el 3T",
    "fecha": "",
    "url": "https://energymagazine.mx/2026/10/pemex-pierde-10-mil-792-millones-de-pesos-pese-a-aumentar-28-5-sus-ingresos/"
   },
   {
    "medio": "MVS Noticias",
    "titulo": "Pierde Pemex 605 millones de dólares en tercer trimestre de 2026",
    "fecha": "30-10-2026",
    "url": "https://mvsnoticias.com/economia/2026/10/30/pierde-pemex-605-millones-de-dolares-en-tercer-trimestre-de-2026-751799.html"
   },
   {
    "medio": "Energy21",
    "titulo": "Pierde Pemex 10.8 mil mdp en el tercer trimestre de 2026",
    "fecha": "",
    "url": "https://energy21.com.mx/pierde-pemex-10-mil-mdp-en-el-tercer-trimestre-de-2026/"
   },
   {
    "medio": "Uniradio Informa",
    "titulo": "Pemex reporta pérdida neta de 10 mil 800 mdp en tercer trimestre",
    "fecha": "",
    "url": "https://www.uniradioinforma.com/negocios/pemex-reporta-perdida-neta-10-mil-800-mdp-tercer-trimestre-n911631"
   },
   {
    "medio": "ABC Noticias",
    "titulo": "Pierde Pemex más de 10 mil mdp en tercer trimestre de 2026",
    "fecha": "30-10-2026",
    "url": "https://abcnoticias.mx/nacional/2026/10/30/pierde-pemex-mas-de-10-mil-mdp-en-tercer-trimestre-de-2026-294001.html"
   },
   {
    "medio": "Energía a Debate",
    "titulo": "Vuelve Pemex a resultados negativos en el 3T",
    "fecha": "",
    "url": "https://energiaadebate.com/vuelve-pemex-a-resultados-negativos-en-el-3t"
   }
  ],
  "datos": [
   {
    "ico": "💸",
    "tx": "El costo financiero: lo que se paga de intereses",
    "url": "numeros-egreso-costo-financiero.html",
    "de": "Cuánto se va en intereses de la deuda del país, de Pemex y de la CFE."
   },
   {
    "ico": "🔦",
    "tx": "Los puntos ciegos del Paquete 2027",
    "url": "numeros-paquete-2027-puntos-ciegos.html",
    "de": "Entre ellos, por qué los 81 mil millones para Pemex no son un apoyo nuevo."
   },
   {
    "ico": "🏭",
    "tx": "Auditoría en imágenes: Dos Bocas",
    "url": "auditoria-dos-bocas.html",
    "de": "La refinería de Pemex: lo que costó, lo que pagó su filial y lo que observó la ASF."
   },
   {
    "ico": "⛽",
    "tx": "Auditoría en imágenes: el huachicol fiscal",
    "url": "auditoria-huachicol-fiscal.html",
    "de": "El combustible que entra sin pagar lo que debe: dinero que deja de llegar al erario."
   }
  ],
  "glosario": [
   {
    "t": "Pérdida Neta",
    "url": "glosario.html#Perdida-Neta"
   },
   {
    "t": "Deterioro de Activos",
    "url": "glosario.html#Deterioro-de-Activos"
   },
   {
    "t": "Costo Financiero de la Deuda",
    "url": "glosario.html#Costo-Financiero-de-la-Deuda"
   },
   {
    "t": "Empresas Públicas del Estado",
    "url": "glosario.html#Empresas-Publicas-del-Estado"
   }
  ],
  "red": "Pemex pérdida neta tercer trimestre 2026 reporte de resultados",
  "sigue": [
   {
    "que": "El estado financiero completo del tercer trimestre en la Bolsa: el renglón exacto de la pérdida neta y de la pérdida cambiaria",
    "url": "https://www.bmv.com.mx/"
   },
   {
    "que": "La evolución del saldo de la deuda financiera de Pemex (77.6 mil mdd al 3T 2026) al cierre del ejercicio",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   },
   {
    "que": "El Presupuesto de Egresos 2027 (a más tardar el 15 de noviembre): cuánto queda del apoyo del Ramo 18",
    "url": "https://www.ppef.hacienda.gob.mx/"
   },
   {
    "que": "La Cuenta Pública 2026: lo que Pemex ejerció y lo que pagó de intereses",
    "url": "https://www.cuentapublica.hacienda.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Pemex, Boletín nacional 86: «En el tercer trimestre de 2026, PEMEX incrementa su producción de petrolíferos…» (30-10-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_86_nacional.aspx"
   },
   {
    "nombre": "Pemex, Boletín nacional 69: resultados del segundo trimestre de 2026 (31-07-2026)",
    "url": "https://www.pemex.com/saladeprensa/boletines_nacionales/Paginas/2026_69_nacional.aspx"
   },
   {
    "nombre": "Decreto de Presupuesto de Egresos de la Federación para el Ejercicio Fiscal 2026, Anexo 1. Gasto Neto Total (pesos), pp. 33-34, en la base de la plataforma",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "nombre": "Criterios Generales de Política Económica 2027 (Ramo 18), en la base de la plataforma",
    "url": "numeros-paquete-2027-puntos-ciegos.html"
   },
   {
    "nombre": "Pendiente: Pemex, estado financiero completo al 30 de septiembre de 2026 en la Bolsa Mexicana de Valores",
    "url": "https://www.bmv.com.mx/"
   },
   {
    "nombre": "Punto de partida: EFE, «Pemex pierde 605 millones de dólares en tercer trimestre de 2026…» (30-10-2026)",
    "url": "https://www.infobae.com/america/agencias/2026/10/30/pemex-pierde-605-millones-de-dolares-en-tercer-trimestre-de-2026-pese-a-mayores-ingresos/"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "lfd-2027-dnr-defensa-tren-maya-aifa",
  "seccion": "Al momento",
  "icono": "✈️",
  "temas": [
   "tren maya y el aifa",
   "tren maya y al aifa",
   "tren maya y aifa",
   "no residente"
  ],
  "fecha": "01-11-2026",
  "titulo": "¿18 mil millones «en subsidios» para el Tren Maya y el AIFA? Es el cobro a los turistas extranjeros, y el 57 % es la parte de la Defensa, no un aumento",
  "balazo": "Circula que Morena aprobó en dos horas más de 18 mil millones de pesos en subsidios para el Tren Maya y el AIFA, «un aumento del 57 %». Lo que se votó fue la Ley Federal de Derechos 2027: lo que pagan los turistas extranjeros al entrar sube a 1,158 pesos, y de lo que se junte, el 57 % irá a la Defensa, que opera los dos proyectos. El 57 % es una parte, no un aumento, y los 18 mil millones son un cálculo de prensa que ningún documento abierto confirma.",
  "nota": {
   "medio": "Latinus",
   "titulo": "En dos horas, diputados de la 4T asignan 18 mil millones de pesos más para Tren Maya y AIFA en 2027",
   "fecha": "12-10-2026",
   "url": "https://latinus.us/mexico/2026/10/12/en-dos-horas-diputados-de-la-4t-asignan-18-mil-millones-de-pesos-mas-para-tren-maya-aifa-en-2027-186856.html"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@derechadiariomx",
   "fecha": "octubre de 2026 (unas dos semanas antes del 1 de noviembre)",
   "texto": "DESPILFARRO EXPRÉS: Los diputados de Morena aprobaron, en solo dos horas, más de 18 mil millones de pesos en subsidios para los proyectos más fracasados de AMLO: el Tren Maya y el AIFA. El gasto sería a partir del 2027 y representa un aumento del 57 % para intentar levantar las obras faraónicas."
  },
  "cuerpo": [
   "Qué se votó. No fue el Presupuesto de Egresos: fue la Ley Federal de Derechos para 2027, la que fija lo que el Estado cobra por un servicio o por usar un bien público. La Cámara de Diputados la aprobó en el pleno el 14 de octubre, según el Canal del Congreso. Entre sus cambios, el Derecho de No Residente (lo que paga el extranjero que entra a México sin permiso para trabajar, el turista) sube 17.8 % y queda en 1,158 pesos, y lo que se recaude se reparte 57 % para la Defensa, 15 % para el Instituto Nacional de Migración y 28 % para la Tesorería.",
   "Las «dos horas». Lo rápido fue la sesión de la Comisión de Hacienda del 12 de octubre: ahí, según la prensa, una reserva de Morena subió la parte de la Defensa de 50 % a 57 %. Luego votó el pleno, y la prensa reporta 339 votos a favor, más de los que tiene Morena sola, y que el Senado la aprobó el 27 de octubre. La versión del pleno y la del Senado todavía no las pudimos abrir.",
   "El punto ciego: el 57 % no es un aumento. Es la parte de la recaudación que le toca a la Defensa. Si antes era el 50 %, como dicen los medios, subió 7 puntos: con el mismo dinero recaudado, la Defensa recibiría 14 % más (7 ÷ 50), no 57 % más. Esa cuenta usa un dato de prensa, así que no la damos como derivado. Y no es un subsidio aprobado en el Presupuesto: es dinero que pagan los turistas extranjeros y que la ley manda a una dependencia. Cuánto llega depende de cuántos visitantes entren en 2027.",
   "Los 18 mil millones. Es una estimación de Latinus, y la prensa no dice si son todo lo que recibiría la Defensa o solo lo adicional. Ni la Ley de Ingresos ni la nota oficial del Congreso que pudimos leer traen cuánto se espera juntar con este derecho. Ojo con otro «18 mil»: la prensa también reporta unos 18 mil millones en transferencias federales para el Tren Maya en el proyecto de Presupuesto 2027, que es otra bolsa y otra ley. En la base tenemos lo que ese proyecto prevé invertir en el Tren Maya: $17,158.8 millones, según los Criterios Generales 2027.",
   "«Los proyectos más fracasados». Es un adjetivo. Con sus propios estados de la Cuenta Pública 2024, el Tren Maya cobró $275.8 millones por operar y gastó $2,837.2 millones: sin lo que le transfirió el gobierno ($13,335.4 millones), perdía $2,561.4 millones. El AIFA, en cambio, cobró $2,578.2 millones y gastó $2,288.1 millones: sus ingresos por operar le alcanzaron, y aun así recibió $1,510.2 millones de transferencias, con las que pagó nómina y servicios. Esos números no cuentan lo que costó construirlos."
  ],
  "ejemplo": {
   "tit": "La cuenta, con un turista",
   "txt": "De cada pago de 1,158 pesos de un turista extranjero en 2027:",
   "filas": [
    [
     "Defensa (opera el Tren Maya y el AIFA)",
     "$660.06",
     "1,158 × 57 %"
    ],
    [
     "Instituto Nacional de Migración",
     "$173.70",
     "1,158 × 15 %"
    ],
    [
     "Tesorería de la Federación",
     "$324.24",
     "1,158 × 28 %"
    ]
   ],
   "nota": "Es un ejemplo derivado con la cuota y el reparto que reportó el Canal del Congreso. Cuánto suma en el año depende de cuántos visitantes entren, y ese pronóstico no viene en ningún documento que pudimos abrir."
  },
  "cotejo": [
   {
    "dice": "Los diputados de Morena aprobaron",
    "res": "matiz",
    "explica": "La reserva que subió la parte de la Defensa fue de Morena, según la prensa, pero quien aprobó la ley fue el pleno de la Cámara de Diputados el 14 de octubre, y la prensa reporta 339 votos a favor, con los de sus aliados.",
    "fuente": "Canal del Congreso, «Cámara de Diputados aprueba Ley Federal de Derechos 2027» (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "dice": "En solo dos horas",
    "res": "pendiente",
    "explica": "La prensa lo dice de la sesión de la Comisión de Hacienda del 12 de octubre. La duración consta en su versión estenográfica, que no pudimos abrir. Y no fue la única votación: después votaron el pleno y el Senado.",
    "fuente": "Latinus (12-10-2026), punto de partida, no fuente",
    "url": "https://latinus.us/mexico/2026/10/12/en-dos-horas-diputados-de-la-4t-asignan-18-mil-millones-de-pesos-mas-para-tren-maya-aifa-en-2027-186856.html",
    "quien": "Falta de la plataforma: el dictamen de la Ley Federal de Derechos 2027 y su reserva están en la Gaceta Parlamentaria, que no abre desde nuestra sesión.",
    "donde": "https://gaceta.diputados.gob.mx/"
   },
   {
    "dice": "Más de 18 mil millones de pesos",
    "res": "pendiente",
    "explica": "Es un cálculo de prensa sobre lo que se recaudaría con este derecho. Ningún documento que pudimos abrir dice cuánto se espera juntar en 2027, ni si los 18 mil millones son todo lo de la Defensa o solo lo adicional.",
    "fuente": "Iniciativa de reforma a la Ley Federal de Derechos 2027 (Gaceta Parlamentaria 7121, Anexo D)",
    "url": "https://gaceta.diputados.gob.mx/PDF/66/2026/sep/20260908-D.pdf",
    "quien": "Falta de la plataforma: el dictamen de la Ley Federal de Derechos 2027 y su reserva están en la Gaceta Parlamentaria, que no abre desde nuestra sesión.",
    "donde": "https://gaceta.diputados.gob.mx/"
   },
   {
    "dice": "En subsidios para el Tren Maya y el AIFA",
    "res": "matiz",
    "explica": "No es un subsidio del Presupuesto: es la parte de un derecho que pagan los turistas extranjeros y que la ley manda a la Defensa (57 %), dependencia que opera los dos proyectos. Si el texto de la ley obliga a gastarlo en ellos lo dirá el decreto publicado.",
    "fuente": "Canal del Congreso (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "dice": "Representa un aumento del 57 %",
    "res": "no consta",
    "explica": "El 57 % es la parte de la recaudación que va a la Defensa, no un aumento. Si antes era el 50 %, como dice la prensa, subió 7 puntos, que son 14 % más; esa cuenta usa el dato de prensa. La cuota misma sube 17.8 %.",
    "fuente": "Canal del Congreso (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "dice": "El gasto sería a partir del 2027",
    "res": "consta",
    "explica": "Es la Ley Federal de Derechos del ejercicio 2027: rige desde el 1 de enero, una vez publicada en el Diario Oficial.",
    "fuente": "Canal del Congreso (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "dice": "Los proyectos más fracasados de AMLO… obras faraónicas",
    "res": "matiz",
    "explica": "Son adjetivos. Los números de 2024: el Tren Maya gastó $2,837.2 millones y cobró $275.8 millones por operar; el AIFA cobró $2,578.2 millones y gastó $2,288.1 millones. Uno pierde al operar y el otro no, y ninguno de esos números incluye lo que costó construirlo.",
    "fuente": "SHCP, Cuenta Pública 2024, Tomo VII, Defensa Nacional, Tren Maya, S.A. de C.V. (H0M): Estado de Actividades del 1 de enero al 31 de diciembre de 2024",
    "url": "https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VII/7H0M.02.01.xls"
   }
  ],
  "medios": [
   {
    "medio": "Latinus",
    "titulo": "En dos horas, diputados de la 4T asignan 18 mil millones de pesos más para Tren Maya y AIFA en 2027",
    "fecha": "12-10-2026",
    "url": "https://latinus.us/mexico/2026/10/12/en-dos-horas-diputados-de-la-4t-asignan-18-mil-millones-de-pesos-mas-para-tren-maya-aifa-en-2027-186856.html"
   },
   {
    "medio": "Noticaribe",
    "titulo": "Aprueban en comisiones Ley Federal de Derechos: diputados reducen alza al Derecho de No Residente, pero aún así lo elevan a mil 158 pesos para 2027",
    "fecha": "12-10-2026",
    "url": "https://noticaribe.com.mx/2026/10/12/aprueban-en-comisiones-ley-federal-de-derechos-diputados-reducen-alza-al-derecho-de-no-residente-pero-aun-asi-lo-elevan-a-mil-158-pesos-para-2027/"
   },
   {
    "medio": "Expansión",
    "titulo": "Diputados: alzas a derechos de extranjeros y vía ferroviaria",
    "fecha": "12-10-2026",
    "url": "https://expansion.mx/economia/2026/10/12/diputados-alzas-derechos-extranjeros-via-ferroviaria"
   },
   {
    "medio": "Expansión",
    "titulo": "Alzas en cuotas para turistas, aeronaves y trenes, y medidores de agua obligatorios avanzan en Ley de Derechos 2027",
    "fecha": "13-10-2026",
    "url": "https://expansion.mx/economia/2026/10/13/ley-derechos-2027-alzas-cuotas-turistas-aereo-vias-ferreas"
   },
   {
    "medio": "Quadratín Chihuahua",
    "titulo": "Destinarían 18 mil millones de pesos en subsidios al Tren Maya y al AIFA durante 2027",
    "fecha": "",
    "url": "https://chihuahua.quadratin.com.mx/nacionales/destinarian-18-mil-millones-de-pesos-en-subsidios-al-tren-maya-y-al-aifa-durante-2027/"
   },
   {
    "medio": "La Onda Oaxaca",
    "titulo": "Morena aprueba aumentar recursos para la Sedena; estiman 18 mil millones de pesos adicionales para proyectos como el Tren Maya y el AIFA",
    "fecha": "",
    "url": "https://www.laondaoaxaca.com.mx/2026/10/morena-aprueba-aumentar-recursos-para-la-sedena-estiman-18-mil-millones-de-pesos-adicionales-para-proyectos-como-el-tren-maya-y-el-aifa"
   },
   {
    "medio": "Entorno Político",
    "titulo": "Diputados reducen cuota a turistas extranjeros y elevan recursos para Tren Maya y AIFA",
    "fecha": "",
    "url": "https://www.entornopolitico.com/nota.php?id=240128"
   },
   {
    "medio": "Semanario ZETA",
    "titulo": "Cámara de Diputados aprueba la Ley Federal de Derechos 2027 con alzas en salud, turismo y aviación",
    "fecha": "",
    "url": "https://zetatijuana.com/2026/10/camara-de-diputados-aprueba-la-ley-federal-de-derechos-2027-con-alzas-en-salud-turismo-y-aviacion/"
   },
   {
    "medio": "Expansión",
    "titulo": "Senado aprueba Ley de Ingresos y Ley de Derechos",
    "fecha": "27-10-2026",
    "url": "https://expansion.mx/economia/2026/10/27/senado-aprueba-ley-ingresos-derechos"
   },
   {
    "medio": "Crónica",
    "titulo": "Aprueba Senado Ley de Derechos para 2027; alerta oposición endeudamiento para el país",
    "fecha": "27-10-2026",
    "url": "https://www.cronica.com.mx/nacional/2026/10/27/aprueba-senado-ley-de-derechos-para-2027-alerta-oposicion-endeudamiento-para-el-pais/"
   }
  ],
  "datos": [
   {
    "ico": "🚆",
    "tx": "Auditoría en imágenes: el Tren Maya",
    "url": "auditoria-tren-maya.html",
    "de": "Lo que costó, lo que observó la ASF y lo que pierde al operar."
   },
   {
    "ico": "🛫",
    "tx": "Auditoría en imágenes: el AIFA",
    "url": "auditoria-aifa.html",
    "de": "Su costo, sus pasajeros y lo que el gobierno le transfiere por cada uno."
   },
   {
    "ico": "📊",
    "tx": "Inversión y Megaobras: el estado de resultados de cada obra",
    "url": "herramienta-megaobras-sector.html#obra-tren-maya",
    "de": "Verde lo que entra, rojo lo que sale, en pesos de su año y de hoy."
   },
   {
    "ico": "🏗️",
    "tx": "El gasto del Paquete 2027",
    "url": "numeros-paquete-2027-gasto.html",
    "de": "Las prioridades de inversión de 2027, con el Tren Maya entre los trenes."
   },
   {
    "ico": "🔍",
    "tx": "La Ley de Ingresos 2027 en el Senado",
    "url": "noticias-auditavision.html#col-senado-ley-de-ingresos-2027",
    "de": "La otra mitad del paquete: cuánto entra, cuánto es deuda y la cuota del turista."
   }
  ],
  "glosario": [
   {
    "t": "Derechos",
    "url": "glosario.html#Derechos"
   },
   {
    "t": "Empresas Públicas del Estado",
    "url": "glosario.html#Empresas-Publicas-del-Estado"
   },
   {
    "t": "Paquete Económico",
    "url": "glosario.html#Paquete-Economico"
   }
  ],
  "red": "Derecho de No Residente 2027 57 por ciento Defensa Tren Maya AIFA",
  "sigue": [
   {
    "que": "El decreto de la Ley Federal de Derechos 2027 en el Diario Oficial: si obliga a gastar el 57 % en el Tren Maya y el AIFA",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "El dictamen y la versión estenográfica de la Comisión de Hacienda del 12 de octubre: la reserva y su duración",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "El Presupuesto de Egresos 2027 (a más tardar el 15 de noviembre): las transferencias al Tren Maya y al AIFA",
    "url": "https://www.ppef.hacienda.gob.mx/"
   },
   {
    "que": "La Cuenta Pública 2027: cuánto juntó de verdad este derecho y cuánto recibió la Defensa",
    "url": "https://www.cuentapublica.hacienda.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Canal del Congreso: Cámara de Diputados aprueba Ley Federal de Derechos 2027 (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "nombre": "Iniciativa de reforma a la Ley Federal de Derechos 2027, Gaceta Parlamentaria 7121, Anexo D (08-09-2026)",
    "url": "https://gaceta.diputados.gob.mx/PDF/66/2026/sep/20260908-D.pdf"
   },
   {
    "nombre": "SHCP, Cuenta Pública 2024, Tomo VII, Defensa Nacional, Tren Maya, S.A. de C.V. (H0M): Estado de Actividades del 1 de enero al 31 de diciembre de 2024",
    "url": "https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VII/7H0M.02.01.xls"
   },
   {
    "nombre": "SHCP, Cuenta Pública 2024, Tomo VII, Defensa Nacional, Aeropuerto Internacional Felipe Ángeles, S.A. de C.V. (HZI): Estado de Actividades del 1 de enero al 31 de diciembre de 2024",
    "url": "https://www.cuentapublica.hacienda.gob.mx/work/models/CP/2024/tomo/VII/7HZI.02.01.xls"
   },
   {
    "nombre": "Criterios Generales de Política Económica 2027, p. 33 (prioridades de inversión), en la base de la plataforma",
    "url": "numeros-paquete-2027-gasto.html"
   },
   {
    "nombre": "Punto de partida: Latinus, «En dos horas, diputados de la 4T asignan 18 mil millones…» (12-10-2026)",
    "url": "https://latinus.us/mexico/2026/10/12/en-dos-horas-diputados-de-la-4t-asignan-18-mil-millones-de-pesos-mas-para-tren-maya-aifa-en-2027-186856.html"
   },
   {
    "nombre": "Lo que circula: @derechadiariomx, Instagram (octubre de 2026)",
    "url": "https://www.instagram.com/derechadiariomx/"
   }
  ],
  "actualizado": "01-11-2026"
 },
 {
  "id": "asf-nuevo-leon-triangulacion-cp2025",
  "seccion": "Al momento",
  "icono": "🔎",
  "fecha": "31-10-2026",
  "temas": [
   "samuel garcia",
   "triangulacion"
  ],
  "titulo": "La ASF denuncia una presunta triangulación de 7 mil 200 millones en Nuevo León: lo que dice la Matriz oficial, lo que falta y por qué «desvió» todavía no es un hecho",
  "balazo": "Según la prensa, la Auditoría Superior presentó ante la Fiscalía una denuncia por una presunta triangulación de más de 7 mil millones de pesos desde el gobierno de Nuevo León. En la Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025, Nuevo León registra $487.3 millones por aclarar ($36.1 millones en el Gobierno del Estado y $451.2 millones en 6 municipios), mientras que la denuncia penal que reportan los medios corresponde a carpetas de investigación reservadas. Una denuncia no es una condena.",
  "nota": {
   "medio": "La Jornada",
   "titulo": "Samuel García desvió 7 mil 200 mdp, denuncia la ASF",
   "fecha": "31-10-2026",
   "url": "https://www.jornada.com.mx/2026/10/31/estados/021n1est"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@lajornadaonline (La Jornada)",
   "fecha": "31 de octubre de 2026",
   "texto": "Samuel García desvió 7 mil 200 millones de pesos, denuncia la Auditoría Superior de la Federación. La administración del gobernador de Nuevo León transfirió 5 mil 851 millones de pesos a una constructora. García compró una propiedad de mil millones de pesos. Reporte de cuenta pública 2025 incluye investigación contra Rubén Rocha."
  },
  "cuerpo": [
   "Qué pasó. Con la segunda entrega de la revisión de la Cuenta Pública 2025 (30 de octubre), varios medios reportaron que la ASF presentó una denuncia penal por una presunta triangulación desde el gobierno de Nuevo León: el dinero habría pasado del gobierno a una constructora, de ahí a otra empresa y, en parte, a un despacho jurídico que la prensa liga a la familia del gobernador Samuel García. Es la misma entrega de la nota sobre los 9 mil millones por aclarar.",
   "Lo que sí consta en la Matriz de la ASF. En la Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 (p. 15), la ASF practicó 16 auditorías en Nuevo León y dejó $487.3 millones por aclarar: $36.1 millones en 9 auditorías al Gobierno del Estado (con 1 pliego de observaciones y 3 avisos al SAT, PEFCF) y $451.2 millones en 6 municipios (Monterrey, Guadalupe, General Escobedo, García, Cadereyta Jiménez y Juárez, p. 26). Los 7,200 millones que cita la prensa no son el monto por aclarar de esta entrega, sino el monto de operaciones señalado en una denuncia de hechos ante la Fiscalía a partir de auditorías forenses de ejercicios anteriores.",
   "Las cifras de prensa no coinciden. Todos los medios dicen «7 mil 200 millones» y «5 mil 851 millones a una constructora», pero lo que habría llegado al despacho cambia según la nota: 385.3 millones en unas, 928.13 millones en otras. Hasta tener el informe individual forense o la denuncia pública, esas cifras son lo que reporta la prensa.",
   "«Desvió» es una conclusión que todavía no existe. La ASF denuncia; quien investiga es la Fiscalía y quien decide es un juez. Mientras tanto, rige la presunción de inocencia (Constitución, art. 20). Y hay un paso más que casi nadie explica: para proceder penalmente contra un gobernador en funciones por un delito federal, la Cámara de Diputados tiene que hacer una declaración de procedencia, que se comunica al Congreso del estado (Constitución, art. 111).",
   "La propiedad de mil millones. Que el gobernador comprara una propiedad de ese valor con este dinero lo dice la prensa; no encontramos un documento oficial abierto que lo sostenga.",
   "Sinaloa. En la Matriz de Datos Básicos de la segunda entrega 2025 (p. 16), el Gobierno del Estado de Sinaloa registra $0.00 por aclarar en sus 9 auditorías ($2.8 millones recuperados y 11 avisos al SAT, PEFCF), mientras que el Municipio de Angostura tiene $194.2 millones por aclarar (p. 27). Lo que la prensa reporta sobre operaciones de la constructora ligadas a Sinaloa corresponde a la denuncia ante la Fiscalía.",
   "Para darte la escala, con datos oficiales: en 2026 la Federación le reparte a Nuevo León $76,530.0 millones de participaciones (Ramo 28) y $35,809.5 millones de aportaciones (Ramo 33), según los acuerdos de distribución publicados en el Diario Oficial."
  ],
  "ejemplo": {
   "tit": "Lo que la Federación le reparte a Nuevo León y a Sinaloa en 2026",
   "txt": "Participaciones y aportaciones de 2026, de los acuerdos de distribución del Diario Oficial que ya están en la plataforma.",
   "filas": [
    [
     "Nuevo León: participaciones (Ramo 28)",
     "$76,530.0 millones",
     "DOF, acuerdo de distribución 2026"
    ],
    [
     "Nuevo León: aportaciones (Ramo 33)",
     "$35,809.5 millones",
     "DOF, acuerdo de distribución 2026"
    ],
    [
     "Sinaloa: participaciones (Ramo 28)",
     "$33,662.4 millones",
     "DOF, acuerdo de distribución 2026"
    ],
    [
     "Sinaloa: aportaciones (Ramo 33)",
     "$24,662.5 millones",
     "DOF, acuerdo de distribución 2026"
    ]
   ],
   "nota": "Millones de pesos de 2026. No es lo que se auditó: la ASF revisa el gasto de 2025."
  },
  "cotejo": [
   {
    "dice": "La ASF denuncia 7 mil 200 millones de pesos",
    "res": "pendiente",
    "explica": "Varios medios coinciden en que la ASF presentó una denuncia ante la Fiscalía por una presunta triangulación de esa cantidad. El informe individual que lo sostiene es de la segunda entrega de la Cuenta Pública 2025 y todavía no lo integramos.",
    "fuente": "ASF, informe individual de la Cuenta Pública 2025 (Nuevo León)",
    "url": "https://informe.asf.gob.mx/",
    "quien": "Falta de la plataforma: la Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 ya está integrada, pero el informe individual específico y el texto de las denuncias ante la Fiscalía aún no se integran.",
    "donde": "https://informe.asf.gob.mx/"
   },
   {
    "dice": "Samuel García desvió…",
    "res": "no consta",
    "explica": "Es la conclusión del titular, no de la ASF: lo que hay, según la prensa, es una denuncia. Una denuncia no es una condena (Constitución, art. 20), y contra un gobernador en funciones se necesita además una declaración de procedencia de la Cámara de Diputados (art. 111).",
    "fuente": "Constitución Política, arts. 20 y 111",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "dice": "Transfirió 5 mil 851 millones de pesos a una constructora",
    "res": "pendiente",
    "explica": "Lo dicen todos los medios que lo citan; el detalle de las transferencias está en el informe de la ASF, que no podemos abrir.",
    "fuente": "ASF, informe individual de la Cuenta Pública 2025 (Nuevo León)",
    "url": "https://informe.asf.gob.mx/",
    "quien": "Falta de la plataforma: la Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 ya está integrada, pero el informe individual específico y el texto de las denuncias ante la Fiscalía aún no se integran.",
    "donde": "https://informe.asf.gob.mx/"
   },
   {
    "dice": "García compró una propiedad de mil millones de pesos",
    "res": "no consta",
    "explica": "Solo lo dice la prensa. No encontramos un documento oficial abierto (informe, denuncia publicada o registro) que lo sostenga.",
    "fuente": "La Jornada, 31-10-2026 (punto de partida, no fuente)",
    "url": "https://www.jornada.com.mx/2026/10/31/estados/021n1est"
   },
   {
    "dice": "Reporte de cuenta pública 2025 incluye investigación contra Rubén Rocha",
    "res": "pendiente",
    "explica": "Según la prensa, la misma revisión encontró operaciones ligadas al gobierno de Sinaloa. No sabemos si la ASF lo presenta como investigación contra el gobernador o sobre recursos de su gobierno: eso lo dice el informe.",
    "fuente": "ASF, informes individuales de la Cuenta Pública 2025 (Sinaloa)",
    "url": "https://informe.asf.gob.mx/",
    "quien": "Falta de la plataforma: la Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 ya está integrada, pero el informe individual específico y el texto de las denuncias ante la Fiscalía aún no se integran.",
    "donde": "https://informe.asf.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "Norte Digital",
    "titulo": "Denuncia ASF a Samuel García por presunta triangulación de 7.2 mmdp",
    "fecha": "",
    "url": "https://nortedigital.mx/denuncia-asf-a-samuel-garcia-por-presunta-triangulacion-de-7-2-mmdp/"
   },
   {
    "medio": "Eje Central",
    "titulo": "ASF denuncia a Samuel García por presunto desvío de 7 mil 200 millones de pesos en Nuevo León; esto se sabe",
    "fecha": "",
    "url": "https://www.ejecentral.com.mx/nuestro-eje/asf-denuncia-a-samuel-garcia-por-presunto-desvio-de-7-mil-200-millones-de-pesos-en-nuevo-leon-esto-se-sabe"
   },
   {
    "medio": "La Jornada de Oriente",
    "titulo": "Samuel García, gobernador de Nuevo León, desvió 7 mil 200 mdp, denuncia la ASF",
    "fecha": "",
    "url": "https://www.lajornadadeoriente.com.mx/puebla/asf-denuncia-triangulacion-7200-millones-samuel-garcia/"
   },
   {
    "medio": "SDP Noticias",
    "titulo": "ASF denuncia presunta triangulación de 7 mil 200 mdp en gobierno de Samuel García",
    "fecha": "",
    "url": "https://www.sdpnoticias.com/estados/nuevo-leon/asf-denuncia-presunta-triangulacion-de-7-mil-200-mdp-en-gobierno-de-samuel-garcia/"
   },
   {
    "medio": "Proyecto Puente",
    "titulo": "Acusan a Samuel García por presunto desvío de 7 mil 200 mdp",
    "fecha": "31-10-2026",
    "url": "https://proyectopuente.com.mx/2026/10/31/acusan-a-samuel-garcia-por-presunto-desvio-de-7-mil-200-mdp"
   },
   {
    "medio": "Platino News",
    "titulo": "Samuel García habría desviado 7 mil 200 MDP según la ASF",
    "fecha": "",
    "url": "https://platino.news/samuel-garcia-habria-desviado-7-mil-200-mdp-segun-la-asf/"
   },
   {
    "medio": "Cadena Política",
    "titulo": "Samuel García, gobernador de Nuevo León, bajo investigación por la ASF",
    "fecha": "31-10-2026",
    "url": "https://cadenapolitica.com/2026/10/31/samuel-garcia-gobernador-de-nuevo-leon-denuncia-asf-desvios/"
   }
  ],
  "datos": [
   {
    "ico": "🔎",
    "tx": "La segunda entrega de la ASF: los 9 mil millones por aclarar",
    "url": "noticias-al-momento-asf-segunda-entrega-cp2025.html",
    "de": "La misma entrega, con los municipios, los plazos para aclarar y las denuncias."
   },
   {
    "ico": "🗺️",
    "tx": "Nuevo León en el Auditor de entes",
    "url": "herramienta-inspector-entes.html#ente=estatal:NL",
    "de": "Su estado de cuenta, su salud financiera y lo que la ASF le ha observado."
   },
   {
    "ico": "🗺️",
    "tx": "Sinaloa en el Auditor de entes",
    "url": "herramienta-inspector-entes.html#ente=estatal:SIN",
    "de": "Lo mismo, para Sinaloa."
   }
  ],
  "glosario": [
   {
    "t": "Denuncia de Hechos",
    "url": "glosario.html#Denuncia-de-Hechos"
   },
   {
    "t": "Informe Individual de Auditoría",
    "url": "glosario.html#Informe-Individual-de-Auditoria"
   },
   {
    "t": "Auditoría Superior de la Federación",
    "url": "glosario.html#Auditoria-Superior-de-la-Federacion"
   },
   {
    "t": "Ramo 28",
    "url": "glosario.html#Ramo-28"
   },
   {
    "t": "Ramo 33",
    "url": "glosario.html#Ramo-33"
   }
  ],
  "red": "ASF denuncia Nuevo León triangulación Samuel García Cuenta Pública 2025",
  "sigue": [
   {
    "que": "El informe individual de la ASF sobre Nuevo León: montos, empresas y el camino del dinero",
    "url": "https://informe.asf.gob.mx/"
   },
   {
    "que": "Si la FGR pide a la Cámara de Diputados la declaración de procedencia (Constitución, art. 111)",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "El informe individual sobre Sinaloa",
    "url": "https://informe.asf.gob.mx/"
   },
   {
    "que": "La respuesta del gobierno de Nuevo León a las observaciones (30 días hábiles, LFRCF art. 39)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFRCF.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Matriz de Datos Básicos de la Cuenta Pública 2025, segunda entrega (octubre de 2026), pp. 15, 16, 26 y 27",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "nombre": "Constitución Política de los Estados Unidos Mexicanos, arts. 20 y 111",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Acuerdos de distribución de participaciones y aportaciones 2026 (DOF), en la base de la plataforma",
    "url": "numeros-mapa-del-gasto-federalizado.html"
   },
   {
    "nombre": "Ley de Fiscalización y Rendición de Cuentas de la Federación, art. 39",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFRCF.pdf"
   },
   {
    "nombre": "Punto de partida: La Jornada, «Samuel García desvió 7 mil 200 mdp, denuncia la ASF» (31-10-2026)",
    "url": "https://www.jornada.com.mx/2026/10/31/estados/021n1est"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "carnaval-ensenada-2026-imcudhe",
  "temas": [
   "carnaval"
  ],
  "seccion": "Al momento",
  "icono": "🎭",
  "fecha": "30-10-2026",
  "titulo": "El Carnaval de Ensenada costó más de 22 millones y recuperó 1.2: lo que se dijo ante el Cabildo y lo que falta publicar",
  "balazo": "Una regidora cuestionó al Instituto de Cultura de Ensenada por gastar más de 22 millones de pesos en un Carnaval de seis días que, dice, dejó 1.2 millones de «ganancia». Las cifras salieron de viva voz ante el Cabildo y todavía no tienen un documento público que las desglose. El punto ciego: 1.2 millones no es ganancia sino lo que se recuperó, y en los 22 millones no están los artistas estelares, que pagó un patrocinador a cambio de publicidad.",
  "nota": {
   "medio": "Ana Daniela García Salgado, regidora de Ensenada (@danielasalgadoens, Instagram)",
   "titulo": "Más de 22 millones de pesos en un Carnaval de seis días. ¿Y la cultura de Ensenada?",
   "fecha": "30-10-2026",
   "url": "https://www.instagram.com/reel/DfI6V7Ltsgh/"
  },
  "circula": {
   "red": "Instagram (reel)",
   "cuenta": "@danielasalgadoens (Ana Daniela García Salgado, regidora del Ayuntamiento de Ensenada)",
   "fecha": "30 de octubre de 2026",
   "texto": "Durante la glosa del IMCUDHE, cuestionamos al director por el gasto de más de 22 millones de pesos en el Carnaval, un evento que dejó apenas 1.2 millones de pesos de ganancia. Si el objetivo es impulsar la cultura, también hay que hablar de prioridades. ¿Cuántos espacios culturales pudieron mejorarse? ¿Cuánto talento local pudo recibir apoyo?"
  },
  "cuerpo": [
   "Qué pasó. En la glosa del informe del Instituto Municipal de Cultura y Desarrollo Humano de Ensenada (IMCUDHE) ante el Cabildo, la regidora Ana Daniela García Salgado cuestionó a su director, Rodrigo Ventura de la Cabada, por lo que costó el Carnaval 2026. Según la prensa local, el Instituto reportó alrededor de 22.7 millones de pesos de gasto; otra nota da 22.3 millones. La diferencia, de unos 400 mil pesos, no se ha explicado.",
   "El punto ciego de la «ganancia». Si se gastaron 22 millones y entraron 1.2, el Carnaval no dejó una ganancia: recuperó una parte pequeña de lo que costó, y el resto lo pagó el presupuesto público. La palabra importa: un evento cultural puede justificarse aunque no gane dinero, pero entonces hay que medirlo por lo que logró, y eso es lo que pide la regidora.",
   "Lo que no está en los 22 millones. Los artistas estelares, según el director, los pagó una empresa privada con un esquema de patrocinio, a cambio de exponer sus marcas. Cuánto valió ese patrocinio no se ha dicho, y según la regidora el procedimiento del donativo no pasó por el Cabildo. Un patrocinio con contraprestación tampoco es un regalo: es un trato que debería constar por escrito.",
   "El presupuesto. Según la prensa, el Presupuesto 2026 le asignó 16 millones al Carnaval y después hubo una ampliación de 11 millones, que la regidora dice haber votado porque se le informó que habría recaudación y donaciones formales. Cuando el Ayuntamiento publique su información financiera, se podrá ver cuánto se aprobó, cuánto se amplió y cuánto se gastó en realidad.",
   "Para darte la escala, con datos oficiales: Ensenada ingresó $3,147.2 millones en 2024, de los cuales $1,453.7 millones fueron ingresos propios (lo que cobra el municipio por su cuenta) y $446.1 millones, predial (INEGI, finanzas municipales 2024, cifras definitivas)."
  ],
  "ejemplo": {
   "tit": "Así se compone el dinero de Ensenada (2024)",
   "txt": "Lo que ingresó el municipio en un año, según el INEGI. El Carnaval se paga de esta bolsa.",
   "filas": [
    [
     "Ingresos totales",
     "$3,147.2 millones",
     "INEGI, EFIPEM 2024"
    ],
    [
     "Ingresos propios",
     "$1,453.7 millones",
     "INEGI, EFIPEM 2024"
    ],
    [
     "Participaciones federales",
     "$1,018.2 millones",
     "INEGI, EFIPEM 2024"
    ],
    [
     "Aportaciones federales (Ramo 33)",
     "$594.7 millones",
     "INEGI, EFIPEM 2024"
    ],
    [
     "Predial",
     "$446.1 millones",
     "INEGI, EFIPEM 2024"
    ]
   ],
   "nota": "Pesos de 2024 redondeados a millones. Las cifras del Carnaval no entran aquí porque todavía no tienen documento."
  },
  "cotejo": [
   {
    "dice": "El gasto de más de 22 millones de pesos en el Carnaval",
    "res": "pendiente",
    "explica": "Lo informó el IMCUDHE ante el Cabildo, según la prensa, que da dos cifras: 22.7 y 22.3 millones. Ninguna incluye a los artistas estelares, pagados por un patrocinador.",
    "fuente": "IMCUDHE, información financiera del Carnaval 2026",
    "url": "https://www.ensenada.gob.mx/",
    "quien": "Falta de la plataforma: las cifras se dieron en la glosa del IMCUDHE ante el Cabildo; su desglose debe estar en la información financiera del Instituto y del Ayuntamiento (Ley General de Contabilidad Gubernamental), que no abre desde nuestro servidor.",
    "donde": "https://www.ensenada.gob.mx/"
   },
   {
    "dice": "Un evento que dejó apenas 1.2 millones de pesos de ganancia",
    "res": "matiz",
    "explica": "Aunque la cifra se confirme, no es una ganancia: es lo que se recuperó (taquilla, permisos, patrocinios) frente a lo que se gastó. Una ganancia sería lo que queda después de cubrir todo el gasto, y aquí faltaron más de 20 millones. La cifra misma la reporta una sola nota y sigue pendiente de documento.",
    "fuente": "Ley General de Contabilidad Gubernamental (ingresos y egresos se registran por separado)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGCG.pdf"
   },
   {
    "dice": "Un Carnaval de seis días",
    "res": "pendiente",
    "explica": "Las fechas del programa oficial del Carnaval 2026 no abren desde nuestro servidor.",
    "fuente": "Ayuntamiento de Ensenada, programa del Carnaval 2026",
    "url": "https://www.ensenada.gob.mx/",
    "quien": "Falta de la plataforma: el portal del Ayuntamiento de Ensenada no abre desde nuestro servidor.",
    "donde": "https://www.ensenada.gob.mx/"
   }
  ],
  "medios": [
   {
    "medio": "El Imparcial",
    "titulo": "Ayuntamiento de Ensenada cambia versión sobre patrocinio de artistas del Carnaval 2026",
    "fecha": "30-10-2026",
    "url": "https://www.elimparcial.com/tij/ensenada/2026/10/30/ayuntamiento-de-ensenada-cambia-version-sobre-patrocinio-de-artistas-del-carnaval-2026/"
   },
   {
    "medio": "El Vigía",
    "titulo": "Pagan artistas del Carnaval con un «donativo» privado",
    "fecha": "30-10-2026",
    "url": "https://www.elvigia.net/general/2026/10/30/pagan-artistas-del-carnaval-con-un-donativo-privado-477929.html"
   },
   {
    "medio": "CNR Noticias",
    "titulo": "Reportan gasto de 22.7 millones en el Carnaval, pero no aclaran cuánto costaron los artistas estelares",
    "fecha": "",
    "url": "https://www.cnrnoticias.tv/noticiacnr/reportan-gasto-de-22-7-millones-en-el-carnaval-pero-no-aclaran-cu%C3%A1nto-costaron-los-artistas-estelar"
   },
   {
    "medio": "El Imparcial",
    "titulo": "Critican presunta opacidad en 2 años de Carnaval de Ensenada",
    "fecha": "07-10-2026",
    "url": "https://www.elimparcial.com/tij/ensenada/2026/10/07/critican-presunta-opacidad-de-claudia-agaton-en-2-anos-de-carnaval-de-ensenada/"
   },
   {
    "medio": "El Vigía",
    "titulo": "Anuncian oficialmente Carnaval de Ensenada",
    "fecha": "14-02-2026",
    "url": "https://www.elvigia.net/general/2026/2/14/anuncian-oficialmentecarnaval-de-ensenada-494893.html"
   },
   {
    "medio": "El Imparcial (columna)",
    "titulo": "Carnaval de gastos",
    "fecha": "12-03-2026",
    "url": "https://www.elimparcial.com/tij/columnas/2026/03/12/carnaval-de-gastos/"
   },
   {
    "medio": "AFN Tijuana (editorial)",
    "titulo": "Carnaval de dudas",
    "fecha": "",
    "url": "https://afntijuana.info/editoriales/173388_carnaval_de_dudas"
   }
  ],
  "datos": [
   {
    "ico": "🏙️",
    "tx": "Ensenada en el Auditor de entes",
    "url": "herramienta-inspector-entes.html#ente=municipal:02001",
    "de": "Su estado de cuenta, su salud financiera y lo que la ASF le ha observado."
   },
   {
    "ico": "🏘️",
    "tx": "Baja al territorio: los 2,479 municipios",
    "url": "numeros-baja-al-territorio.html",
    "de": "Cuánto le llega a tu municipio y cuánto cobra por su cuenta."
   }
  ],
  "glosario": [
   {
    "t": "Hacienda Municipal",
    "url": "glosario.html#Hacienda-Municipal"
   },
   {
    "t": "Adecuación Presupuestaria",
    "url": "glosario.html#Adecuacion-Presupuestaria"
   },
   {
    "t": "Impuesto Predial",
    "url": "glosario.html#Impuesto-Predial"
   },
   {
    "t": "Solicitud de Acceso a la Información",
    "url": "glosario.html#Solicitud-de-Acceso-a-la-Informacion"
   }
  ],
  "red": "Carnaval Ensenada 2026 gasto IMCUDHE",
  "sigue": [
   {
    "que": "El estado del ejercicio del presupuesto del IMCUDHE con el gasto del Carnaval 2026, partida por partida",
    "url": "https://www.ensenada.gob.mx/"
   },
   {
    "que": "El convenio de patrocinio con la empresa que pagó a los artistas: qué dio y qué recibió a cambio",
    "url": "https://www.ensenada.gob.mx/"
   },
   {
    "que": "El acta de Cabildo de la ampliación presupuestal del Carnaval",
    "url": "https://www.ensenada.gob.mx/"
   },
   {
    "que": "La cuenta pública 2026 de Ensenada y su revisión por la Auditoría Superior de Baja California",
    "url": "https://www.asebc.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "INEGI, Estadística de Finanzas Públicas Estatales y Municipales 2024, cifras definitivas (Ensenada)",
    "url": "https://www.inegi.org.mx/programas/finanzas/"
   },
   {
    "nombre": "Ley General de Contabilidad Gubernamental",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGCG.pdf"
   },
   {
    "nombre": "Punto de partida: Ana Daniela García Salgado (@danielasalgadoens), Instagram, 30-10-2026",
    "url": "https://www.instagram.com/reel/DfI6V7Ltsgh/"
   }
  ],
  "actualizado": "01-11-2026"
 },
 {
  "id": "portacelis-permiso-diesel-sener",
  "seccion": "Al momento",
  "icono": "🛢️",
  "fecha": "31-10-2026",
  "titulo": "Portacelis y el permiso para importar 52 millones de litros de diésel: lo que dice MCCI, lo que consta y lo que es puro adjetivo",
  "balazo": "Circula que el gobierno anterior dio un «permiso exprés» a una empresa «fantasma» ligada a Amílcar Olán para importar 52 millones de litros de diésel. La historia viene de una investigación de MCCI del 5 de octubre. Lo que podemos decir hoy: el sexenio sí terminaba tres días después de la fecha del permiso; Portacelis no está en la lista de empresas fantasma del SAT; el permiso y los litros siguen sin un documento que podamos abrir, y «narcoexpresidente» no lo sostiene ninguna acusación.",
  "nota": {
   "medio": "Mexicanos contra la Corrupción y la Impunidad (MCCI)",
   "titulo": "Gobierno de AMLO favoreció a huachicolera ligada a Amílcar Olán",
   "fecha": "05-10-2026",
   "url": "https://contralacorrupcion.mx/gobierno-de-amlo-favorecio-a-huachicolera-ligada-a-amilcar-olan/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@derechadiariomx",
   "fecha": "octubre de 2026 (unas tres semanas antes del 1 de noviembre)",
   "texto": "URGENTE — REGALO DE DESPEDIDA: A solo días de dejar el poder, el narcoexpresidente AMLO le otorgó un permiso exprés a la empresa «fantasma» Portacelis, ligada al amigo íntimo de «El Andy», Amílcar Olán, para importar 52 millones de litros de presunto diésel contrabandeado, según una investigación de MCCI."
  },
  "cuerpo": [
   "De dónde viene. La publicación de la cuenta @derechadiariomx en Instagram retoma una investigación de Mexicanos contra la Corrupción y la Impunidad (MCCI) del 5 de octubre. Según MCCI, la Secretaría de Energía autorizó el 27 de septiembre de 2024 a Portacelis Gas and Oil a importar hasta 52 millones de litros de diésel, nueve días después de endurecer sus reglas para esos permisos y cuando la empresa tenía unas semanas de creada. MCCI es una organización de periodismo de investigación: su trabajo es el punto de partida, no la fuente; el documento que manda es el permiso.",
   "Lo que sí consta. El sexenio terminó el 30 de septiembre de 2024: la Constitución fija que la nueva presidencia empieza el 1 de octubre (art. 83). Si el permiso es del 27, como dice MCCI, se dio a tres días del cambio. Y Portacelis no aparece en la lista del artículo 69-B del Código Fiscal, la de las empresas que el SAT considera que facturan operaciones simuladas (las llamadas «fantasma»), en nuestra copia con corte al 31 de octubre de 2026.",
   "Lo que no podemos sostener todavía. El permiso mismo, su fecha, quién lo firmó y los 52 millones de litros: la copia la tiene MCCI y no abre desde nuestro servidor, ni el registro de la Sener. Tampoco los litros que la empresa habría dejado de declarar: la prensa habla de 80, 83 o 90 millones, según la nota, a partir de una declaratoria del SAT ante la Fiscalía que no es pública.",
   "Lo que es adjetivo. «Narcoexpresidente» y «regalo de despedida» no son datos: no hay acusación, proceso ni sentencia que los sostenga, y una acusación tampoco sería una condena (Constitución, art. 20). «Fantasma», en el sentido del SAT, no consta. Y que una empresa esté «ligada» a una persona porque la administra alguien de su confianza es un vínculo que reporta MCCI, no una resolución de autoridad: según la prensa, Amílcar Olán no figura como acusado.",
   "Por qué importa. El llamado huachicol fiscal (meter combustible declarándolo como otra cosa, o por menos litros, para no pagar el IEPS) es dinero que deja de entrar a la hacienda pública. Si una autoridad confirma que este permiso se usó para eso, la pregunta de fondo es quién lo autorizó y con qué requisitos: eso es lo que hay que seguir."
  ],
  "cotejo": [
   {
    "dice": "A solo días de dejar el poder… le otorgó un permiso exprés",
    "res": "matiz",
    "explica": "El sexenio terminó el 30-09-2024 (Constitución, art. 83), así que una fecha del 27 de septiembre sí queda a tres días. Pero el permiso, según MCCI, lo dio la Secretaría de Energía, firmado por un director de área, no el Presidente en persona, y la fecha misma sale de un documento que todavía no podemos abrir.",
    "fuente": "Constitución Política, art. 83",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "dice": "Para importar 52 millones de litros de diésel",
    "res": "pendiente",
    "explica": "Es la cifra que MCCI atribuye al permiso. Sin el permiso a la vista no la podemos confirmar ni negar.",
    "fuente": "Secretaría de Energía, permiso previo de importación de petrolíferos",
    "url": "https://contralacorrupcion.mx/gobierno-de-amlo-favorecio-a-huachicolera-ligada-a-amilcar-olan/",
    "quien": "Falta de la plataforma: MCCI dice tener copia del permiso de la Secretaría de Energía; ni esa copia ni el registro de permisos de la Sener abren desde nuestro servidor.",
    "donde": "https://www.gob.mx/sener"
   },
   {
    "dice": "La empresa «fantasma» Portacelis",
    "res": "no consta",
    "explica": "Portacelis no aparece en la lista 69-B del SAT (empresas que facturan operaciones simuladas) en nuestra copia con corte al 31 de octubre de 2026, que revisa 15,126 contribuyentes. Que una empresa sea nueva o no tenga historial de importaciones no la vuelve «fantasma» en el sentido de la ley.",
    "fuente": "SAT, Listado completo de contribuyentes (Artículo 69-B del CFF)",
    "url": "https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336"
   },
   {
    "dice": "Ligada al amigo íntimo de «El Andy», Amílcar Olán",
    "res": "no consta",
    "explica": "Es el vínculo que reporta MCCI: la empresa la administraba una persona de confianza de Olán. No encontramos un documento oficial (acta en el Registro Público de Comercio, resolución o acusación) que lo establezca, y según la prensa Olán no figura como acusado.",
    "fuente": "MCCI, investigación del 05-10-2026 (punto de partida, no fuente)",
    "url": "https://contralacorrupcion.mx/gobierno-de-amlo-favorecio-a-huachicolera-ligada-a-amilcar-olan/"
   },
   {
    "dice": "Presunto diésel contrabandeado",
    "res": "pendiente",
    "explica": "La prensa reporta una declaratoria de perjuicio del SAT ante la FGR por litros no declarados (80, 83 o 90 millones, según el medio). Una denuncia no es una condena. La carpeta es reservada por ley, así que nadie está obligado a publicarla todavía: el dato público llegará con una acusación formal o una sentencia.",
    "fuente": "Código Nacional de Procedimientos Penales, art. 218 (reserva de la investigación)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CNPP.pdf",
    "quien": "Nadie está obligado a publicarlo aún: las carpetas de investigación son reservadas (CNPP, art. 218). Lo hará público la FGR si presenta una acusación formal.",
    "donde": "https://www.gob.mx/fgr"
   },
   {
    "dice": "El narcoexpresidente AMLO",
    "res": "no consta",
    "explica": "Es un calificativo de quien publica. No existe una acusación, un proceso ni una sentencia por narcotráfico contra el expresidente, y aun si existiera una acusación, no sería una condena (Constitución, art. 20, B, fr. I).",
    "fuente": "Constitución Política, art. 20, apartado B, fr. I (presunción de inocencia)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   }
  ],
  "medios": [
   {
    "medio": "La Silla Rota",
    "titulo": "Gobierno de AMLO autorizó a firma ligada a Olán importar diesel: MCCI",
    "fecha": "05-10-2026",
    "url": "https://lasillarota.com/nacion/2026/10/5/gobierno-de-amlo-autorizo-a-firma-ligada-a-olan-importar-diesel-mcci-531479.html"
   },
   {
    "medio": "Político MX",
    "titulo": "Gobierno de AMLO dio permiso a empresa ligada a Amílcar Olán para importar diésel",
    "fecha": "05-10-2026",
    "url": "https://politico.mx/2026/10/05/gobierno-de-amlo-dio-permiso-a-empresa-ligada-a-amilcar-olan-para-importar-diesel/"
   },
   {
    "medio": "Aristegui Noticias",
    "titulo": "Gobierno de AMLO favoreció a presunta huachicolera ligada a Amílcar Olán",
    "fecha": "05-10-2026",
    "url": "https://aristeguinoticias.com/0510/investigaciones-especiales/gobierno-de-amlo-favorecio-a-presunta-huachicolera-ligada-a-amilcar-olan-mcci/"
   },
   {
    "medio": "Noticaribe",
    "titulo": "Gobierno de AMLO autorizó importación de diésel a empresa ligada a Amílcar Olán pese a nuevas reglas: MCCI",
    "fecha": "05-10-2026",
    "url": "https://noticaribe.com.mx/2026/10/05/gobierno-de-amlo-autorizo-importacion-de-diesel-a-empresa-ligada-a-amilcar-olan-pese-a-nuevas-reglas-mcci/"
   },
   {
    "medio": "Revista República",
    "titulo": "Gobierno de AMLO favoreció a presunta huachicolera ligada a Amílcar Olán",
    "fecha": "06-10-2026",
    "url": "https://revistarepublica.com/2026/10/06/gobierno-de-amlo-favorecio-a-presunta-huachicolera-ligada-a-amilcar-olan-mcci/"
   },
   {
    "medio": "TV Azteca",
    "titulo": "A 3 días de acabar el sexenio de AMLO, la empresa ligada a Amílcar Olán obtuvo permiso irregular",
    "fecha": "",
    "url": "https://www.tvazteca.com/aztecanoticias/video-a-3-dias-acabar-el-sexenio-amlo-la-empresa-ligada-a-amilcar-olan-obtuvo-permiso-irregular"
   },
   {
    "medio": "Forbes México",
    "titulo": "MCCI revela que empresa ligada a Amílcar Olán no declaró 80 millones de litros de diésel",
    "fecha": "",
    "url": "https://forbes.com.mx/mcci-revela-que-empresa-ligada-a-amilcar-olan-amigo-de-andy-lopez-beltran-no-declaro-80-millones-de-litros-de-diesel/"
   },
   {
    "medio": "Político MX",
    "titulo": "Empresa ligada a Amílcar Olán, amigo de «Andy», omitió declarar 83 millones de litros de diésel",
    "fecha": "07-09-2026",
    "url": "https://politico.mx/2026/09/07/empresa-ligada-a-amilcar-olan-amigo-de-andy-omitio-declarar-83-millones-de-litros-de-diesel-sat/"
   },
   {
    "medio": "Expreso de Tamaulipas",
    "titulo": "Destapan otro fraude millonario en las aduanas",
    "fecha": "09-09-2026",
    "url": "https://expreso.press/2026/09/09/destapan-otro-fraude-millonario-en-las-aduanas/"
   },
   {
    "medio": "Canal 44",
    "titulo": "Señalan presuntos beneficios a huachicolera ligada a Amílcar Olán durante sexenio anterior",
    "fecha": "",
    "url": "https://canal44.com/gobierno-amlo-portacelis-presunta-huachicolera-amilcar-olan/"
   }
  ],
  "datos": [
   {
    "ico": "⛽",
    "tx": "Auditoría en imágenes: el huachicol fiscal",
    "url": "auditoria-huachicol-fiscal.html",
    "de": "Cómo funciona el contrabando de combustible declarado como otra cosa, y lo que dicen los documentos."
   },
   {
    "ico": "🚫",
    "tx": "La lista negra del SAT",
    "url": "herramienta-inspector-efos.html",
    "de": "Busca cualquier empresa por nombre o RFC entre los contribuyentes del artículo 69-B."
   },
   {
    "ico": "📑",
    "tx": "Contratos públicos",
    "url": "contratos-publicos.html",
    "de": "Si una empresa le vendió al gobierno, ahí aparecen sus contratos de ComprasMX."
   }
  ],
  "glosario": [
   {
    "t": "Huachicol Fiscal",
    "url": "glosario.html#Huachicol-Fiscal"
   },
   {
    "t": "Empresa Fantasma",
    "url": "glosario.html#Empresa-Fantasma"
   },
   {
    "t": "Contrabando",
    "url": "glosario.html#Contrabando"
   },
   {
    "t": "IEPS",
    "url": "glosario.html#IEPS"
   }
  ],
  "red": "Portacelis permiso Sener diésel Amílcar Olán MCCI",
  "sigue": [
   {
    "que": "El permiso previo de importación de la Sener a Portacelis: fecha, firma, volumen y requisitos",
    "url": "https://www.gob.mx/sener"
   },
   {
    "que": "El acuerdo de la Sener publicado en el DOF el 18-09-2024 que endureció los requisitos",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Si la FGR presenta una acusación formal por contrabando, y contra quién",
    "url": "https://www.gob.mx/fgr"
   },
   {
    "que": "La próxima actualización de la lista 69-B del SAT",
    "url": "https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336"
   }
  ],
  "fuentes": [
   {
    "nombre": "Constitución Política de los Estados Unidos Mexicanos, arts. 20 y 83",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "SAT, Listado completo de contribuyentes (Artículo 69-B del CFF), corte al 31 de octubre de 2026, en la base de la plataforma",
    "url": "https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336"
   },
   {
    "nombre": "Código Nacional de Procedimientos Penales, art. 218",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CNPP.pdf"
   },
   {
    "nombre": "Punto de partida: MCCI, «Gobierno de AMLO favoreció a huachicolera ligada a Amílcar Olán» (05-10-2026)",
    "url": "https://contralacorrupcion.mx/gobierno-de-amlo-favorecio-a-huachicolera-ligada-a-amilcar-olan/"
   },
   {
    "nombre": "Lo que circula: @derechadiariomx, Instagram (octubre de 2026)",
    "url": "https://www.instagram.com/derechadiariomx/"
   }
  ],
  "actualizado": "01-11-2026"
 },
 {
  "id": "asf-segunda-entrega-cp2025",
  "seccion": "Al momento",
  "icono": "🔎",
  "fecha": "30-10-2026",
  "titulo": "La ASF y los 9 mil millones «por aclarar» de 2025: lo que dice la Matriz oficial, lo que falta y lo que nadie te explica",
  "balazo": "La Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 confirma $9,008.6 millones por aclarar en 374 auditorías, y $5,243.3 millones (el 58.2 %) corresponden a 42 municipios. Antes de compartirlo: «por aclarar» no es un robo probado, 42 municipios son el 1.7 % de los del país y las 40 denuncias no salieron todas de este informe.",
  "nota": {
   "medio": "Animal Político (@pajaropolitico, Instagram)",
   "titulo": "La ASF reportó más de 9 mil mdp pendientes de aclarar: 5 mil 200 mdp corresponden a 42 municipios",
   "fecha": "31-10-2026",
   "url": "https://www.instagram.com/pajaropolitico/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@pajaropolitico (Animal Político)",
   "fecha": "31 de octubre de 2026",
   "texto": "La ASF reportó más de 9 mil mdp pendientes de aclarar: 5 mil 200 mdp corresponden a 42 municipios que no acreditaron el destino del gasto. Hay 40 denuncias por obras no hechas y equipo extraviado."
  },
  "cuerpo": [
   "Qué pasó. El 30 de octubre, último día hábil del mes, la Auditoría Superior de la Federación (ASF) entregó a la Cámara de Diputados la segunda tanda de informes individuales de su revisión de la Cuenta Pública 2025. No es una fecha que eligió: la Ley de Fiscalización la fija así (art. 35), y la tercera tanda, con el Informe General, llega el 20 de febrero de 2027.",
   "Lo que dice el documento oficial. En su Matriz de Datos Básicos (corte octubre de 2026, p. 11), la ASF practicó 374 auditorías sobre una muestra de $1.04 billones (96.75 % del universo seleccionado), promovió 660 acciones (391 pliegos de observaciones y 153 promociones de responsabilidad administrativa), operó recuperaciones por $1,527.2 millones y dejó $9,008.6 millones por aclarar ($1,655.8 millones en 36 auditorías del ámbito federal y $7,352.8 millones en 338 de gasto federalizado). En los 42 municipios auditados (pp. 12 y 25–27), el monto por aclarar es de $5,243.3 millones en 128 pliegos de observaciones: el 99.6 % de la muestra revisada en esos municipios.",
   "Lo que casi nadie explica. «Por aclarar» quiere decir que, al cierre de la auditoría, el gobierno no presentó los papeles que prueban en qué se gastó ese dinero. No es un daño comprobado: la ley le da 30 días hábiles para responder después de recibir su informe, y a la ASF 120 días hábiles para decidir si lo aclarado basta (arts. 39 y 41). Lo que no se aclare puede volverse un pliego de observaciones y, después, una investigación.",
   "El tamaño de la muestra. 42 municipios son el 1.7 % de los 2,479 que tiene el país. Que en esos 42 aparezca más de la mitad del monto dice mucho de esos 42, pero no permite decir cuánto «falta» en todos los municipios: la ASF revisa una muestra cada año.",
   "Las denuncias. Las «40 denuncias» que circulan son, según la prensa, las que la ASF presentó en los seis meses de su actual titular, no las que salieron de este informe. Su estado oficial debe venir en el informe semestral de la ASF, que la ley le da hasta el 1 de noviembre (art. 38).",
   "El cruce con la primera entrega. De la primera entrega de la Cuenta Pública 2025 (junio de 2026: 33 auditorías a la distribución de las participaciones federales), la Matriz de la ASF registra 1.4 millones de pesos por aclarar y 20.7 millones de recuperaciones. Sumada a los $9,008.6 millones de la segunda entrega da $9,010.1 millones por aclarar, no los «9,600 millones» que calculó una de las notas."
  ],
  "ejemplo": {
   "tit": "Del informe a la respuesta: el reloj que corre desde el 30 de octubre",
   "txt": "Así corren los plazos de la ley para un municipio con dinero por aclarar. Son días hábiles: sin sábados, domingos ni festivos, así que en el calendario son bastante más.",
   "filas": [
    [
     "La ASF le manda su informe",
     "10 días hábiles",
     "LFRCF, art. 39"
    ],
    [
     "El municipio responde y aporta papeles",
     "30 días hábiles",
     "LFRCF, art. 39"
    ],
    [
     "La ASF decide si lo aclarado basta",
     "120 días hábiles",
     "LFRCF, art. 41"
    ],
    [
     "En total, cuando mucho",
     "160 días hábiles",
     "10 + 30 + 120"
    ]
   ],
   "nota": "Es una cuenta derivada con los plazos máximos de la ley; la ASF puede resolver antes."
  },
  "cotejo": [
   {
    "dice": "La ASF reportó más de 9 mil mdp pendientes de aclarar",
    "res": "consta",
    "explica": "La Matriz de Datos Básicos de la segunda entrega de la Cuenta Pública 2025 (corte octubre de 2026, p. 11) registra $9,008,649,917.27 por aclarar en 374 auditorías ($1,655.8 millones en el ámbito federal y $7,352.8 millones en el gasto federalizado), además de $1,527.2 millones recuperados durante las auditorías.",
    "fuente": "ASF, Matriz de Datos Básicos de la Cuenta Pública 2025, segunda entrega (oct. 2026), p. 11",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "dice": "5 mil 200 mdp corresponden a 42 municipios que no acreditaron el destino del gasto",
    "res": "consta",
    "explica": "En los 42 municipios auditados (pp. 12 y 25–27 de la Matriz), la ASF revisó $5,262.7 millones y dejó $5,243,303,554.32 por aclarar en 128 pliegos de observaciones. Dos matices: «no acreditaron» significa que al corte no presentaron documentación y todavía tienen 30 días hábiles para hacerlo; y 42 municipios son el 1.7 % de los 2,479 del país (derivado: 42 ÷ 2,479 × 100).",
    "fuente": "ASF, Matriz de Datos Básicos CP 2025, 2.ª entrega (oct. 2026), pp. 12 y 25–27; LFRCF, arts. 39 y 41",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "dice": "Hay 40 denuncias por obras no hechas y equipo extraviado",
    "res": "pendiente",
    "explica": "Según la prensa, son las denuncias que la ASF presentó en seis meses ante la Fiscalía Anticorrupción, más tres penales: no todas salieron de este informe. Las obras no hechas y el equipo extraviado son ejemplos que dio el auditor. El estado oficial de las denuncias va en el informe semestral de la ASF (LFRCF, art. 38).",
    "fuente": "ASF, informe semestral sobre la solventación de observaciones y acciones",
    "url": "informes-semestral-asf.html",
    "quien": "Falta de la plataforma: la ASF debe publicar su informe semestral a más tardar el 1-11-2026 (LFRCF, art. 38) y todavía no lo integramos.",
    "donde": "https://informe.asf.gob.mx/"
   },
   {
    "dice": "Sumados a los 600 millones de su primer paquete de informes de junio, son 9,600 millones (El Financiero)",
    "res": "matiz",
    "explica": "La Matriz de Datos Básicos de la primera entrega 2025 (p. 11) registra 1.4 millones por aclarar y 20.7 millones de recuperaciones en sus 33 auditorías: sumados a los $9,008.6 millones de la segunda entrega dan $9,010.1 millones por aclarar, no 9,600 millones. Además, el titular indexado decía «9,600 mmdp», que serían miles de millones: mil veces más de lo que dice la propia nota.",
    "fuente": "ASF, Matrices de Datos Básicos de la Cuenta Pública 2025, 1.ª y 2.ª entregas, p. 11",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   }
  ],
  "cifras": [
   {
    "valor": "$9,008.6 millones",
    "etq": "Monto por aclarar en la 2.ª entrega de la Cuenta Pública 2025 (374 auditorías)",
    "estado": "oficial",
    "fuente": "ASF, Matriz de Datos Básicos CP 2025, 2.ª entrega (oct. 2026), p. 11",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "valor": "$5,243.3 millones",
    "etq": "Monto por aclarar en los 42 municipios auditados (128 pliegos de observaciones)",
    "estado": "oficial",
    "fuente": "ASF, Matriz de Datos Básicos CP 2025, 2.ª entrega, pp. 12 y 25–27",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "valor": "$1,527.2 millones",
    "etq": "Recuperaciones operadas durante las auditorías de la 2.ª entrega",
    "estado": "oficial",
    "fuente": "ASF, Matriz de Datos Básicos CP 2025, 2.ª entrega, p. 11",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "valor": "660 acciones",
    "etq": "391 pliegos de observaciones, 153 PRAS, 55 avisos al SAT (PEFCF), 45 recomendaciones, 15 al desempeño y 1 solicitud de aclaración",
    "estado": "oficial",
    "fuente": "ASF, Matriz de Datos Básicos CP 2025, 2.ª entrega, p. 11",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   }
  ],
  "medios": [
   {
    "medio": "La Jornada",
    "titulo": "Sin aclarar, 9 mil mdp de la cuenta pública 2025: ASF",
    "fecha": "31-10-2026",
    "url": "https://www.jornada.com.mx/2026/10/31/politica/006n3pol"
   },
   {
    "medio": "El Financiero",
    "titulo": "ASF reporta gastos irregulares por 9,600 mmdp en 2025 de recursos federales; ya hay 40 denuncias",
    "fecha": "30-10-2026",
    "url": "https://www.elfinanciero.com.mx/nacional/2026/10/30/asf-reporta-gastos-irregulares-por-9600-mmdp-en-2025-de-recursos-federales-ya-hay-40-denuncias/"
   },
   {
    "medio": "La Razón",
    "titulo": "Municipios concentran seis de cada 10 pesos pendientes de aclarar ante la ASF",
    "fecha": "30-10-2026",
    "url": "https://www.razon.com.mx/mexico/2026/10/30/municipios-concentran-seis-de-cada-10-pesos-pendientes-de-aclarar-ante-la-asf/"
   },
   {
    "medio": "La Razón",
    "titulo": "En Cuenta Pública 2025, 9 mil mdp por aclarar; municipios, con más observaciones de ASF",
    "fecha": "31-10-2026",
    "url": "https://www.razon.com.mx/mexico/2026/10/31/en-cuenta-publica-2025-9-mil-mdp-por-aclarar-municipios-con-mas-observaciones-de-asf/"
   },
   {
    "medio": "Excélsior",
    "titulo": "Detectan más de 5 mil 200 mdp sin comprobar en 42 municipios",
    "fecha": "",
    "url": "https://www.excelsior.com.mx/nacional/detectan-mas-5-mil-200-mdp-sin-comprobar-42-municipios"
   },
   {
    "medio": "El Universal",
    "titulo": "Auditoría Superior identifica simulación de operaciones en gobiernos de Nuevo León y Sinaloa",
    "fecha": "",
    "url": "https://www.eluniversal.com.mx/nacion/auditoria-superior-identifica-simulacion-de-operaciones-en-nuevo-leon-y-sinaloa-funcionarios-entregan-recursos-a-familiares/"
   },
   {
    "medio": "Infobae",
    "titulo": "Aureliano Hernández reporta 40 denuncias penales en seis meses al frente de la ASF",
    "fecha": "31-10-2026",
    "url": "https://www.infobae.com/mexico/2026/10/31/aureliano-hernandez-reporta-40-denuncias-penales-en-seis-meses-al-frente-de-la-asf-destaca-el-caso-de-nuevo-leon-y-sinaloa/"
   },
   {
    "medio": "El Heraldo de México",
    "titulo": "La ASF ha presentado 40 denuncias en combate a la corrupción y otras tres penales en 6 meses",
    "fecha": "30-10-2026",
    "url": "https://heraldodemexico.com.mx/nacional/2026/10/30/la-asf-ha-presentado-40-denuncias-en-combate-la-corrupcion-otras-tres-penales-en-meses-919679.html"
   },
   {
    "medio": "Político MX",
    "titulo": "ASF presenta 40 denuncias penales e indaga casos de INE y la UNAM",
    "fecha": "30-10-2026",
    "url": "https://politico.mx/2026/10/30/asf-presenta-40-denuncias-penales-e-indaga-casos-de-ine-y-la-unam/"
   },
   {
    "medio": "MVS Noticias",
    "titulo": "ASF detecta más de 9 mil mdp por aclarar en segunda revisión de la Cuenta Pública 2025",
    "fecha": "30-10-2026",
    "url": "https://mvsnoticias.com/nacional/2026/10/30/asf-detecta-mas-de-9-mil-mdp-por-aclarar-en-segunda-revision-de-la-cuenta-publica-2025-751861.html"
   },
   {
    "medio": "El Imparcial",
    "titulo": "La ASF detectó más de 9 mil millones de pesos pendientes de aclarar en el gasto público de 2025",
    "fecha": "30-10-2026",
    "url": "https://www.elimparcial.com/dinero/2026/10/30/la-auditoria-superior-de-la-federacion-asf-detecto-mas-de-9-mil-millones-de-pesos-pendientes-de-aclarar-en-el-gasto-publico-de-2025-el-hallazgo-mas-relevante-esta-en-los-municipios-ninguno-de-los-42-ayuntamientos-revisados-pudo-acreditar-documentalmente-el-destino-de-la-totalidad-de-los-recursos-federales-fiscalizados/"
   },
   {
    "medio": "UnoTV",
    "titulo": "ASF detecta más de 9 mil mdp por aclarar en ejercicio 2025; investiga irregularidades en INE y OPLEs",
    "fecha": "",
    "url": "https://www.unotv.com/nacional/asf-detecta-mas-de-9-mil-mdp-por-aclarar-en-2025-investiga-irregularidades-ine-y-oples/"
   },
   {
    "medio": "24 Horas",
    "titulo": "ASF detecta más de 9 mil millones de pesos sin aclarar en los tres órdenes de gobierno",
    "fecha": "",
    "url": "https://24-horas.mx/mexico/asf-detecta-mas-de-9-mil-millones-de-pesos-sin-aclarar-en-los-tres-ordenes-de-gobierno/"
   },
   {
    "medio": "Capital México",
    "titulo": "Detectan anomalías en el gasto público de 2025",
    "fecha": "",
    "url": "https://www.capitalmexico.com.mx/politica/detectan-anomalias-en-el-gasto-publico-de-2025/"
   }
  ],
  "datos": [
   {
    "ico": "🔎",
    "tx": "Las cifras de la ASF, entrega por entrega",
    "url": "herramienta-inspector-asf-cifras.html",
    "de": "Auditorías, acciones, recuperaciones y montos por aclarar de la Cuenta Pública 2024 completa y la primera entrega de 2025."
   },
   {
    "ico": "🗺️",
    "tx": "Lo que la ASF encontró en tu estado",
    "url": "herramienta-inspector-asf-estado.html",
    "de": "El monto por aclarar de tu entidad y sus municipios, con su documento."
   },
   {
    "ico": "📊",
    "tx": "El informe semestral de la ASF",
    "url": "informes-semestral-asf.html",
    "de": "Cómo van las observaciones y las denuncias: el que viene se publica a más tardar el 1 de noviembre."
   },
   {
    "ico": "📦",
    "tx": "Auditoría en imágenes: el Ramo 33",
    "url": "auditoria-ramo-33.html",
    "de": "El dinero federal que llega a los municipios y lo que la ASF suele encontrar."
   },
   {
    "ico": "🏘️",
    "tx": "Baja al territorio: los 2,479 municipios",
    "url": "numeros-baja-al-territorio.html",
    "de": "Cuánto le llega a tu municipio y de qué fondos."
   }
  ],
  "glosario": [
   {
    "t": "Monto por Aclarar",
    "url": "glosario.html#Monto-por-Aclarar"
   },
   {
    "t": "Informe Individual de Auditoría",
    "url": "glosario.html#Informe-Individual-de-Auditoria"
   },
   {
    "t": "Pliego de Observaciones",
    "url": "glosario.html#Pliego-de-Observaciones"
   },
   {
    "t": "Denuncia de Hechos",
    "url": "glosario.html#Denuncia-de-Hechos"
   },
   {
    "t": "Auditoría Superior de la Federación",
    "url": "glosario.html#Auditoria-Superior-de-la-Federacion"
   },
   {
    "t": "Cuenta Pública",
    "url": "glosario.html#Cuenta-Publica"
   }
  ],
  "red": "ASF segunda entrega Cuenta Pública 2025 monto por aclarar municipios",
  "sigue": [
   {
    "que": "La Matriz de Datos Básicos de la segunda entrega 2025: el monto por aclarar exacto, por entidad y por municipio",
    "url": "https://informe.asf.gob.mx/"
   },
   {
    "que": "El informe semestral de la ASF (a más tardar el 1-11-2026): el estado de las denuncias",
    "url": "https://informe.asf.gob.mx/"
   },
   {
    "que": "Las respuestas de los 42 municipios: lo que se aclare en los 30 días hábiles que les da la ley",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFRCF.pdf"
   },
   {
    "que": "La tercera entrega y el Informe General de la Cuenta Pública 2025 (20-02-2027)",
    "url": "https://informe.asf.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Matriz de Datos Básicos de la Cuenta Pública 2025, segunda entrega (octubre de 2026), pp. 11, 12 y 25–27",
    "url": "https://informe.asf.gob.mx/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "nombre": "Ley de Fiscalización y Rendición de Cuentas de la Federación, arts. 35, 38, 39 y 41",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFRCF.pdf"
   },
   {
    "nombre": "ASF, Matriz de Datos Básicos de la Cuenta Pública 2025, primera entrega (junio de 2026), p. 11",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2025a/Documentos/Matriz/IR2025_Entrega_a.pdf"
   },
   {
    "nombre": "INEGI, padrón de 2,479 municipios (EFIPEM 2024), en la base de la plataforma",
    "url": "numeros-baja-al-territorio.html"
   },
   {
    "nombre": "ASF, portal del Informe del Resultado de la Cuenta Pública 2025",
    "url": "https://informe.asf.gob.mx/"
   },
   {
    "nombre": "Punto de partida: @pajaropolitico (Animal Político), Instagram, 31-10-2026",
    "url": "https://www.instagram.com/pajaropolitico/"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "jalisco-gasto-federal-pef-2027",
  "seccion": "Al momento",
  "icono": "🗺️",
  "fecha": "28-10-2026",
  "titulo": "Jalisco y el gasto federal: aporta el 7.5 % del PIB y recibe el 6.1 % de lo que la Federación reparte a los estados",
  "balazo": "El PRI Jalisco dice que el estado es el lugar 24 de 32 en gasto federal por habitante y pide reasignarle 30 mil millones en el Presupuesto 2027. Con las participaciones y aportaciones de 2026 que tiene la plataforma, Jalisco sale todavía más abajo: lugar 30 de 32. El punto ciego es por qué: el Ramo 33 se reparte por necesidad, y ahí Jalisco cae al lugar 29. El 83 % de caída de la inversión es un cálculo del partido que aún no podemos cotejar.",
  "nota": {
   "medio": "Crónica Jalisco",
   "titulo": "Lamenta Laura Haro abandono de Jalisco en presupuesto federal, pide reasignar 30 mil mdp para 2027",
   "fecha": "27-10-2026",
   "url": "https://www.cronica.com.mx/jalisco/guadalajara/2026/10/27/lamenta-laura-haro-abandono-de-jalisco-en-presupuesto-federal-pide-reasignar-30-mil-mdp-para-2027/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@radioformulajalisco (Radio Fórmula Jalisco)",
   "fecha": "28 de octubre de 2026",
   "texto": "Aunque Jalisco es de los estados que más aporta a la economía nacional, ocupa el lugar 24 de 32 en gasto federal por habitante. El PRI Jalisco reveló que la inversión pública cayó un 83 % en los últimos años, con tijeretazos críticos en carreteras y agua. La dirigente Laura Haro exigió reasignar 30 mil millones de pesos en el PEF 2027."
  },
  "cuerpo": [
   "Qué pasó. La dirigente del PRI en Jalisco, Laura Haro, presentó un análisis de su partido sobre lo que el Presupuesto federal le da al estado y pidió que la Cámara de Diputados le reasigne 30 mil millones de pesos en el Presupuesto de Egresos 2027, que la Cámara aprueba a más tardar el 15 de noviembre (Constitución, art. 74, fr. IV). Un análisis de partido es lo que se coteja, no una fuente: aquí va cada afirmación contra el documento.",
   "Lo que sí consta. Jalisco produce el 7.5 % del PIB del país, el cuarto lugar después de la Ciudad de México, el Estado de México y Nuevo León (INEGI, PIB por entidad 2024). Y en 2026 recibe $147,379.7 millones de participaciones y aportaciones, $16,408 por habitante, contra $18,057 del promedio nacional: el lugar 30 de 32. Tiene el 6.7 % de la población y recibe el 6.1 % de ese dinero.",
   "El punto ciego: no es una sola bolsa. Las participaciones (Ramo 28) se reparten con la fórmula de la Ley de Coordinación Fiscal, que pesa la población y la actividad económica: ahí Jalisco recibe el 6.7 % y queda en el lugar 12 por habitante, a la par de su población. Las aportaciones (Ramo 33) se reparten por necesidad (la pobreza, los maestros y las escuelas que paga la Federación): ahí recibe el 5.1 % y cae al lugar 29. Repartir por necesidad es lo que manda la ley; si la fórmula es justa con un estado que produce mucho es la discusión de fondo del pacto fiscal, y es política, no aritmética.",
   "Lo que dice el lugar 24. Según la prensa, el PRI no midió esto, sino todo el gasto que el Proyecto de Presupuesto 2027 ubica en cada estado, una medida más amplia que lo que recibe el gobierno del estado. Es otra medida, y su documento todavía no lo pudimos abrir: va como pendiente. Con las dos medidas Jalisco queda en la parte baja de la tabla; el lugar exacto depende de qué se cuenta.",
   "El agua. El 21 de octubre la Presidenta dijo que el Gobierno Federal pondrá «todo» lo que falta para el agua de Guadalajara, «alrededor de 12 mil millones, 13 mil millones», mientras Jalisco paga una planta potabilizadora de unos $7,500.0 millones. Es un anuncio: el dinero todavía no aparece en un presupuesto aprobado, y eso es lo que hay que seguir en el PEF 2027. Los 30 mil millones que pide el PRI equivalen al 20.4 % de lo que Jalisco recibe en un año de participaciones y aportaciones."
  ],
  "ejemplo": {
   "tit": "La cuenta, con números redondos",
   "txt": "De cada 100 pesos, o de cada 100 personas, del país:",
   "filas": [
    [
     "Lo que produce Jalisco del PIB nacional (2024)",
     "$7.5",
     "INEGI, PIB por entidad 2024, p. 1"
    ],
    [
     "Las personas que viven en Jalisco (2026)",
     "6.7",
     "8,982,027 ÷ 134,407,258 × 100"
    ],
    [
     "Lo que le llega de participaciones (Ramo 28)",
     "$6.7",
     "$96,672.2 millones ÷ $1,438,766.8 millones × 100"
    ],
    [
     "Lo que le llega de aportaciones (Ramo 33)",
     "$5.1",
     "$50,707.5 millones ÷ $988,254.7 millones × 100"
    ]
   ],
   "nota": "Es un ejemplo derivado con los anexos de distribución 2026 (DOF) y la población a mitad de 2026 del CONAPO. No incluye convenios ni el Ramo 25."
  },
  "cotejo": [
   {
    "dice": "Jalisco es de los estados que más aporta a la economía nacional",
    "res": "consta",
    "explica": "Aporta el 7.5 % del PIB nacional de 2024, el cuarto lugar entre las 32 entidades.",
    "fuente": "INEGI, Producto Interno Bruto por Entidad Federativa 2024, comunicado 156/25 (05-12-2025), p. 1",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibent/PIBE2024_CP.pdf"
   },
   {
    "dice": "Ocupa el lugar 24 de 32 en gasto federal por habitante",
    "res": "matiz",
    "explica": "Depende de qué se cuente. En participaciones y aportaciones 2026, lo que la Federación le entrega al gobierno del estado y a sus municipios, Jalisco recibe $16,408 por habitante y queda en el lugar 30 de 32 (derivado), más abajo todavía. El lugar 24 sale, según la prensa, del gasto que el Proyecto 2027 ubica por entidad, que aún no integramos.",
    "fuente": "DOF 12-12-2025, acuerdo de distribución de participaciones 2026 (Anexo 15); aportaciones en el Anexo 16 modificado (DOF 09-07-2026) y población del CONAPO, en la base de la plataforma",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5776006&fecha=12/12/2025"
   },
   {
    "dice": "La inversión pública cayó un 83 % en los últimos años",
    "res": "pendiente",
    "explica": "Es un cálculo del PRI Jalisco que la prensa atribuye a comparar promedios de años distintos. No encontramos el documento del cálculo, y la serie oficial de inversión federal por estado de cada año está en la Cuenta Pública, que la plataforma todavía no integra por entidad.",
    "fuente": "Notisistema (prensa), «Acusa PRI recorte de 83% en inversión federal para Jalisco»",
    "url": "https://www.notisistema.com/noticias/acusa-pri-recorte-de-83-en-inversion-federal-para-jalisco/",
    "quien": "Falta de la plataforma: la inversión federal por entidad de cada año viene en la Cuenta Pública y aún no la integramos",
    "donde": "https://www.cuentapublica.hacienda.gob.mx/"
   },
   {
    "dice": "Con tijeretazos críticos en carreteras y agua",
    "res": "pendiente",
    "explica": "La publicación no da montos ni programas. En agua, la Presidenta anunció el 21 de octubre que la Federación pondrá alrededor de 12 a 13 mil millones para Guadalajara, pero todavía no está en un presupuesto aprobado. Las carreteras por estado vienen en el Proyecto de Presupuesto 2027, que aún no pudimos abrir.",
    "fuente": "Presidencia, versión estenográfica de la conferencia del 21-10-2026",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026",
    "quien": "Falta de la plataforma: el Proyecto de Presupuesto 2027 por entidad y por programa no abre desde nuestra sesión",
    "donde": "https://www.ppef.hacienda.gob.mx/"
   }
  ],
  "cifras": [
   {
    "valor": "7.5 %",
    "etq": "Lo que aporta Jalisco al PIB nacional (2024), cuarto lugar",
    "estado": "oficial",
    "fuente": "INEGI, PIB por entidad 2024, p. 1",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibent/PIBE2024_CP.pdf"
   },
   {
    "valor": "$147,379.7 millones",
    "etq": "Participaciones y aportaciones de Jalisco en 2026 (Ramo 28 + Ramo 33)",
    "estado": "derivado",
    "fuente": "Anexos 15 y 16 del acuerdo de distribución 2026 (DOF)",
    "url": "numeros-mapa-del-gasto-federalizado.html?e=JAL"
   },
   {
    "valor": "$16,408",
    "etq": "Por habitante en Jalisco: lugar 30 de 32",
    "estado": "derivado",
    "fuente": "Ramos 28 y 33 de 2026 entre la población a mitad de 2026 del CONAPO",
    "url": "numeros-mapa-del-gasto-federalizado.html?e=JAL"
   },
   {
    "valor": "$18,057",
    "etq": "Por habitante, promedio nacional (suma de los 32 ÷ población del país)",
    "estado": "derivado",
    "fuente": "Misma base",
    "url": "numeros-mapa-del-gasto-federalizado.html"
   },
   {
    "valor": "Lugar 12 y lugar 29",
    "etq": "Por habitante: en participaciones (Ramo 28) y en aportaciones (Ramo 33)",
    "estado": "derivado",
    "fuente": "Misma base",
    "url": "numeros-mapa-del-gasto-federalizado.html?e=JAL"
   },
   {
    "valor": "$12,000 a $13,000 millones",
    "etq": "Lo que la Federación anunció para el agua de Guadalajara (anuncio, no presupuesto aprobado)",
    "estado": "oficial",
    "fuente": "Presidencia, conferencia del 21-10-2026",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "valor": "20.4 %",
    "etq": "Los 30 mil millones que pide el PRI, frente a las participaciones y aportaciones 2026 de Jalisco",
    "estado": "derivado",
    "fuente": "$30,000 millones ÷ $147,379.7 millones × 100",
    "url": "numeros-mapa-del-gasto-federalizado.html?e=JAL"
   }
  ],
  "datos": [
   {
    "ico": "🗺️",
    "tx": "El mapa del gasto federalizado, en Jalisco",
    "url": "numeros-mapa-del-gasto-federalizado.html?e=JAL",
    "de": "Participaciones, aportaciones y convenios de cada estado, por habitante."
   },
   {
    "ico": "🧾",
    "tx": "El estado de cuenta y la salud financiera de Jalisco",
    "url": "herramienta-inspector-entes.html#ente=estatal:JAL",
    "de": "Cuánto recauda por su cuenta, cuánto depende de la Federación, su deuda y lo que la ASF dejó por aclarar."
   },
   {
    "ico": "🚱",
    "tx": "Crisis ambientales: el agua de Guadalajara",
    "url": "herramienta-ambiente-crisis.html",
    "de": "El Acueducto, la planta potabilizadora, El Zapotillo y lo que nadie ha publicado."
   },
   {
    "ico": "📦",
    "tx": "Auditoría en imágenes: el Ramo 33",
    "url": "auditoria-ramo-33.html",
    "de": "Cómo se reparten las aportaciones y qué encuentra la ASF."
   },
   {
    "ico": "🗓️",
    "tx": "El itinerario del Paquete 2027",
    "url": "numeros-paquete-2027-itinerario.html",
    "de": "El Presupuesto de Egresos se aprueba a más tardar el 15 de noviembre."
   }
  ],
  "glosario": [
   {
    "t": "Gasto federalizado",
    "url": "glosario.html#Gasto-Federalizado"
   },
   {
    "t": "Ramo 28 (participaciones)",
    "url": "glosario.html#Ramo-28"
   },
   {
    "t": "Ramo 33 (aportaciones)",
    "url": "glosario.html#Ramo-33"
   },
   {
    "t": "PEF (Presupuesto de Egresos de la Federación)",
    "url": "glosario.html#PEF"
   },
   {
    "t": "PIB (Producto Interno Bruto)",
    "url": "glosario.html#PIB"
   }
  ],
  "red": "Jalisco gasto federal por habitante PEF 2027 PRI 30 mil millones",
  "sigue": [
   {
    "que": "Novedad del 28-10-2026: la Federación ya habla de 14,500 millones para el agua (ver la nota «El agua de Guadalajara»)",
    "url": "noticias-al-momento-agua-guadalajara-14500-federal.html"
   },
   {
    "que": "El Presupuesto de Egresos 2027 aprobado (a más tardar el 15 de noviembre): si trae reasignaciones para Jalisco y cuánto",
    "url": "https://gaceta.diputados.gob.mx/"
   },
   {
    "que": "Que el dinero federal anunciado para el agua de Guadalajara aparezca en el Presupuesto 2027 con su programa y su monto",
    "url": "https://www.ppef.hacienda.gob.mx/"
   },
   {
    "que": "El gasto del Proyecto 2027 por entidad, para cotejar el lugar 24 de 32",
    "url": "https://www.ppef.hacienda.gob.mx/"
   },
   {
    "que": "La inversión federal en Jalisco año por año en la Cuenta Pública, para cotejar el 83 %",
    "url": "https://www.cuentapublica.hacienda.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "INEGI: Producto Interno Bruto por Entidad Federativa 2024, comunicado 156/25 (05-12-2025)",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pibent/PIBE2024_CP.pdf"
   },
   {
    "nombre": "Acuerdos de distribución de participaciones y aportaciones 2026 (DOF) y población del CONAPO, en la base de la plataforma",
    "url": "numeros-mapa-del-gasto-federalizado.html"
   },
   {
    "nombre": "Presidencia: versión estenográfica de la conferencia del 21-10-2026",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "nombre": "Punto de partida: Crónica Jalisco, «Lamenta Laura Haro abandono de Jalisco en presupuesto federal, pide reasignar 30 mil mdp para 2027» (27-10-2026)",
    "url": "https://www.cronica.com.mx/jalisco/guadalajara/2026/10/27/lamenta-laura-haro-abandono-de-jalisco-en-presupuesto-federal-pide-reasignar-30-mil-mdp-para-2027/"
   },
   {
    "nombre": "Prensa: Notisistema, «Acusa PRI recorte de 83% en inversión federal para Jalisco»",
    "url": "https://www.notisistema.com/noticias/acusa-pri-recorte-de-83-en-inversion-federal-para-jalisco/"
   }
  ],
  "actualizado": "01-11-2026"
 },
 {
  "id": "senado-ley-de-ingresos-2027",
  "seccion": "Al momento",
  "icono": "🏛️",
  "fecha": "28-10-2026",
  "titulo": "El Senado aprueba la Ley de Ingresos 2027: de sus 10.6 billones, casi 1.5 son dinero prestado",
  "balazo": "El pleno del Senado la aprobó 75 a 34 y sin cambios, y el Diario Oficial la publicó el 13 de noviembre. De los 10.6 billones de pesos que «prevé obtener», 9.2 billones son ingresos y el resto es dinero prestado. Lo que pagan los turistas extranjeros por entrar a México sube a 1,158 pesos, y el cambio al ISR para gasolineras y armadoras consta en la ley publicada, aunque no alcanza a toda la industria automotriz.",
  "nota": {
   "medio": "El Financiero",
   "titulo": "Senado aprueba cambios al ISR y aumentos en cuotas de servicios y trámites para 2027",
   "fecha": "28-10-2026",
   "url": "https://www.elfinanciero.com.mx/nacional/2026/10/28/senado-aprueba-cambios-al-isr-y-aumentos-en-cuotas-de-servicios-y-tramites-para-2027/"
  },
  "circula": {
   "red": "Instagram",
   "cuenta": "@elfinanciero_mx (El Financiero)",
   "fecha": "28 de octubre de 2026",
   "texto": "El Senado aprobó la Ley de Ingresos y la Ley Federal de Derechos para 2027, que contemplan una recaudación de más de 10.6 billones de pesos… el pago de visitantes extranjeros pasará de 983 a mil 158 pesos… cambios al ISR para excluir a determinadas empresas automotrices y gasolineras de las restricciones a las deducciones… más de 6.2 billones provendrían de impuestos… endeudamiento de hasta 1.7 billones."
  },
  "cuerpo": [
   "Actualización del 18 de noviembre. El 13 de noviembre el Diario Oficial publicó las tres leyes: la Ley de Ingresos de la Federación para 2027, la reforma a la Ley Federal de Derechos y la reforma a la Ley del ISR; todas rigen desde el 1 de enero de 2027. Con el texto publicado cotejamos lo que faltaba: las cifras de la ley son las que aquí se dicen, salvo el IVA, que en tribuna se dijo como $1,768,717.3 millones y la ley publicada fija en $1,768,017.3 millones (lo corregimos en la fe de erratas). El Senado sí aprobó la Ley de Derechos (su decreto lo firman las dos Cámaras el 27 de octubre), y la excepción del ISR para automotrices y gasolineras consta en el nuevo artículo 78-E.",
   "Qué pasó. Según el Canal del Congreso (28 de octubre), el pleno del Senado aprobó la Ley de Ingresos de la Federación para 2027 con 75 votos a favor y 34 en contra en lo general, y 73 a 33 en lo particular. Quedó «en sus términos», como la mandó la Cámara de Diputados el 15 de octubre, y se envió al Ejecutivo. La ley manda publicarla en el Diario Oficial a más tardar 20 días naturales después de aprobada (LFPRH, art. 42, fr. VI).",
   "El punto ciego: no son 10.6 billones de «recaudación». La ley estima $10,636,488.1 millones en total, pero esa suma incluye el dinero que el gobierno pedirá prestado. Los ingresos que entran sin endeudarse, los presupuestarios, son $9,156,528.9 millones; la diferencia, $1,479,959.2 millones, son los ingresos por financiamiento, que la ley suma en su total. Y los 1.7 billones de deuda interna son un techo: lo máximo que puede contratar en el año, no deuda ya contratada.",
   "De dónde sale el dinero. Los impuestos aportan $6,263,886.8 millones, el 58.9 % del total: $3,288,975.3 millones del ISR, $1,768,017.3 millones del IVA y $828,256.0 millones del IEPS, según el artículo 1o. de la ley publicada. Pemex y la CFE tienen sus propios techos de deuda.",
   "Los derechos. La Cámara de Diputados aprobó el 14 de octubre la Ley Federal de Derechos: la cuota que paga quien visita México sin trabajar aquí (el turista extranjero) sube 17.8 % y queda en 1,158 pesos, y lo que se recaude se reparte 57 % para la Defensa, 15 % para el Instituto Nacional de Migración y 28 % para la Tesorería. Que el Senado también la aprobó lo dicen los medios; el documento del Senado no lo pudimos abrir, pero el decreto publicado el 13 de noviembre lo confirma: la cuota del art. 8o., fr. I, es de $1,158.00.",
   "Lo que ya se probó. Los medios dijeron que el Senado cambió la reforma al ISR para que la industria automotriz y quienes venden gasolina y diésel no tengan el nuevo límite a las deducciones de quien ingresa más de 50 millones de pesos. La ley publicada lo confirma, con un matiz: el nuevo Capítulo X (arts. 78-A a 78-F) no se aplica a quien expende, distribuye o comercializa gasolinas y diésel con su permiso (art. 78-E, fr. IX), ni a quien ensambla o fabrica vehículos en depósito fiscal (fr. III), salvo por lo que venda en el país. No es a «toda la industria automotriz». El decreto lo firman las dos Cámaras el 3 de noviembre."
  ],
  "ejemplo": {
   "tit": "La cuenta, con números redondos",
   "txt": "Si la Ley de Ingresos 2027 fueran 100 pesos:",
   "filas": [
    [
     "Impuestos",
     "$59",
     "$6,263,886.8 millones ÷ $10,636,488.1 millones × 100"
    ],
    [
     "Otros ingresos (petroleros, cuotas, derechos, organismos…)",
     "$27",
     "($9,156,528.9 millones − $6,263,886.8 millones) ÷ $10,636,488.1 millones × 100"
    ],
    [
     "Dinero prestado (financiamiento)",
     "$14",
     "($10,636,488.1 millones − $9,156,528.9 millones) ÷ $10,636,488.1 millones × 100"
    ]
   ],
   "nota": "Es un ejemplo derivado con las cifras del Paquete Económico 2027 que la Ley de Ingresos aprobó sin cambios."
  },
  "cotejo": [
   {
    "dice": "El Senado aprobó la Ley de Ingresos para 2027",
    "res": "consta",
    "explica": "75 a 34 en lo general y 73 a 33 en lo particular; quedó en sus términos y se envió al Ejecutivo. Se publicó en el Diario Oficial el 13 de noviembre de 2026 y rige desde el 1 de enero de 2027.",
    "fuente": "Canal del Congreso (28-10-2026) y DOF 13-11-2026, Ley de Ingresos de la Federación para 2027",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803757&fecha=13/11/2026"
   },
   {
    "dice": "Contemplan una recaudación de más de 10.6 billones de pesos",
    "res": "matiz",
    "explica": "La cifra, $10,636,488.1 millones, consta, pero no es recaudación: es el total de la ley e incluye $1,479,959.2 millones de financiamiento. Lo que entra sin endeudarse son $9,156,528.9 millones.",
    "fuente": "Ley de Ingresos de la Federación para 2027, art. 1o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "Más de 6.2 billones provendrían del cobro de impuestos",
    "res": "consta",
    "explica": "Son $6,263,886.8 millones, el 58.9 % de los ingresos estimados.",
    "fuente": "Ley de Ingresos de la Federación para 2027, art. 1o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "El endeudamiento previsto podría alcanzar hasta 1.7 billones de pesos",
    "res": "consta",
    "explica": "La ley autoriza deuda interna neta hasta por 1 billón 700 mil millones de pesos. Es un techo, no deuda contratada; Pemex y la CFE tienen techos aparte.",
    "fuente": "Ley de Ingresos de la Federación para 2027, art. 2o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "El pago de visitantes extranjeros al ingresar a México pasará de 983 a 1,158 pesos",
    "res": "matiz",
    "explica": "Constan los 1,158 pesos y la subida de 17.8 %, en la versión que aprobó la Cámara de Diputados; es la cuota de quien entra sin permiso para trabajar, el turista. Los 983 pesos de hoy no vienen en la nota oficial, aunque cuadran con esa subida (1,158 ÷ 1.178 ≈ 983, derivado).",
    "fuente": "Canal del Congreso, «Cámara de Diputados aprueba Ley Federal de Derechos 2027» (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "dice": "El Senado aprobó también la Ley Federal de Derechos",
    "res": "consta",
    "explica": "El decreto que la reforma lo firman los presidentes de las dos Cámaras el 27 de octubre de 2026, y se publicó en el Diario Oficial el 13 de noviembre; la cuota del turista extranjero queda en $1,158.00 (art. 8o., fr. I). El voto del Senado, número por número, sigue en su Gaceta.",
    "fuente": "DOF 13-11-2026, decreto que reforma la Ley Federal de Derechos",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803759&fecha=13/11/2026"
   },
   {
    "dice": "Se excluye a automotrices y gasolineras de las restricciones a las deducciones de quien ingresa más de 50 millones, y la ley del ISR regresa a Diputados",
    "res": "matiz",
    "explica": "La ley publicada exceptúa del nuevo límite a las deducciones (Capítulo X, arts. 78-A a 78-F) a quien expende, distribuye o comercializa gasolinas y diésel con permiso (art. 78-E, fr. IX) y a quien ensambla o fabrica vehículos en depósito fiscal, salvo por lo que venda en el país (fr. III). No es a toda la industria automotriz. El decreto lo firman las dos Cámaras el 3 de noviembre de 2026; rige desde el 1 de enero de 2027.",
    "fuente": "DOF 13-11-2026, decreto que reforma la Ley del Impuesto sobre la Renta, art. 78-E",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803758&fecha=13/11/2026"
   }
  ],
  "cifras": [
   {
    "valor": "$10,636,488.1 millones",
    "etq": "Ley de Ingresos 2027: el total, con financiamiento",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para 2027, art. 1o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "$9,156,528.9 millones",
    "etq": "Ingresos presupuestarios 2027: lo que entra sin endeudarse",
    "estado": "oficial",
    "fuente": "Criterios Generales de Política Económica 2027; es la misma suma de los rubros 1 a 9 del art. 1o. de la Ley de Ingresos 2027 (DOF 13-11-2026), sin el 0 de financiamientos",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "$1,479,959.2 millones",
    "etq": "Financiamiento dentro del total (total − ingresos presupuestarios)",
    "estado": "derivado",
    "fuente": "Operación con las dos cifras anteriores",
    "url": "numeros-paquete-2027-cifras.html"
   },
   {
    "valor": "$6,263,886.8 millones",
    "etq": "Impuestos estimados para 2027",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para 2027, art. 1o. (DOF 13-11-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "75 a 34",
    "etq": "Votación en lo general en el pleno del Senado (73 a 33 en lo particular)",
    "estado": "oficial",
    "fuente": "Canal del Congreso (28-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10338"
   },
   {
    "valor": "$1,158",
    "etq": "Cuota del visitante extranjero sin actividad remunerada en 2027 (+17.8 %)",
    "estado": "oficial",
    "fuente": "DOF 13-11-2026, Ley Federal de Derechos, art. 8o., fr. I",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803759&fecha=13/11/2026"
   }
  ],
  "datos": [
   {
    "ico": "📊",
    "tx": "Cómo se ve 2027: las cifras del Paquete Económico",
    "url": "numeros-paquete-2027-cifras.html",
    "de": "Ingresos, gasto, déficit y deuda de 2027 junto a 2026, con los Criterios Generales."
   },
   {
    "ico": "🧾",
    "tx": "Los impuestos del Paquete 2027",
    "url": "numeros-paquete-2027-impuestos.html",
    "de": "Qué impuestos cambian y cuánto se espera de cada uno."
   },
   {
    "ico": "🗓️",
    "tx": "El itinerario que manda la ley",
    "url": "numeros-paquete-2027-itinerario.html",
    "de": "Diputados a más tardar el 20 de octubre, el Senado el 31 y la publicación 20 días después."
   },
   {
    "ico": "📉",
    "tx": "La deuda",
    "url": "numeros-la-deuda.html",
    "de": "Cuánto debe el país y quién autoriza cada peso prestado."
   },
   {
    "ico": "🔍",
    "tx": "El cotejo de la Ley de Ingresos en Diputados: el techo de deuda y el perdón de multas",
    "url": "noticias-auditavision.html#col-lif-2027-deuda-y-multas",
    "de": "Lo que circuló el 15 de octubre, afirmación por afirmación."
   }
  ],
  "glosario": [
   {
    "t": "LIF (Ley de Ingresos de la Federación)",
    "url": "glosario.html#LIF"
   },
   {
    "t": "Ingresos presupuestarios",
    "url": "glosario.html#Ingresos-Presupuestarios"
   },
   {
    "t": "Techo de endeudamiento neto",
    "url": "glosario.html#Techo-de-Endeudamiento-Neto"
   },
   {
    "t": "ISR",
    "url": "glosario.html#ISR"
   },
   {
    "t": "Derechos (contribución)",
    "url": "glosario.html#Derechos"
   }
  ],
  "red": "Senado Ley de Ingresos 2027 ISR automotrices gasolineras",
  "sigue": [
   {
    "que": "Cómo recauda en 2027 lo que la ley estima: los informes trimestrales de Hacienda comparan lo cobrado con el art. 1o.",
    "url": "https://www.finanzaspublicas.hacienda.gob.mx/"
   },
   {
    "que": "Las reglas del SAT para el nuevo límite a las deducciones (art. 78-F de la Ley del ISR)",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "El Presupuesto de Egresos 2027, que la Cámara de Diputados debe aprobar a más tardar el 15 de noviembre",
    "url": "https://gaceta.diputados.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "DOF 13-11-2026: Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803757&fecha=13/11/2026"
   },
   {
    "nombre": "DOF 13-11-2026: decreto que reforma la Ley del Impuesto sobre la Renta",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803758&fecha=13/11/2026"
   },
   {
    "nombre": "DOF 13-11-2026: decreto que reforma la Ley Federal de Derechos",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5803759&fecha=13/11/2026"
   },
   {
    "nombre": "Canal del Congreso: Senado aprueba Ley de Ingresos 2027 por 10.6 billones de pesos (28-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10338"
   },
   {
    "nombre": "Canal del Congreso: Cámara de Diputados aprueba Ley Federal de Derechos 2027 (14-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10318"
   },
   {
    "nombre": "Canal del Congreso: Aprueban en San Lázaro Ley de Ingresos 2027 (15-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "nombre": "Paquete Económico 2027: Criterios Generales de Política Económica (en la base de la plataforma)",
    "url": "numeros-paquete-2027-cifras.html"
   },
   {
    "nombre": "Punto de partida: El Financiero, «Senado aprueba cambios al ISR y aumentos en cuotas de servicios y trámites para 2027» (28-10-2026)",
    "url": "https://www.elfinanciero.com.mx/nacional/2026/10/28/senado-aprueba-cambios-al-isr-y-aumentos-en-cuotas-de-servicios-y-tramites-para-2027/"
   }
  ],
  "actualizado": "18-11-2026"
 },
 {
  "id": "imss-modalidad-40-gestores",
  "seccion": "Al momento",
  "icono": "⏱️",
  "fecha": "28-10-2026",
  "titulo": "El IMSS acota la Modalidad 40: lo que dice el Diario Oficial y lo que falta probar",
  "balazo": "Desde el 22 de octubre, quien entre a la Modalidad 40 cotiza con su último salario o, cuando mucho, con una UMA más. El esquema de gestores y empresas fantasma que describió el director del IMSS todavía no tiene un documento público.",
  "nota": {
   "medio": "La Jornada",
   "titulo": "Cambios a la modalidad 40, para frenar «abusos y fraudes»: Robledo",
   "fecha": "28-10-2026",
   "url": "https://www.jornada.com.mx/2026/10/28/politica/012n2pol"
  },
  "circula": {
   "red": "La Jornada (prensa)",
   "cuenta": "Zoé Robledo, director general del IMSS, citado por La Jornada",
   "fecha": "28 de octubre de 2026",
   "texto": "La Modalidad 40 del IMSS se acotó tras detectarse un esquema fraudulento de gestores que financiaban a los asegurados para pagar sus cotizaciones. En realidad se trataba de créditos que terminaba pagando el Estado mexicano, con pensiones que llegaban a incrementarse hasta mil por ciento. En otros casos, se les inscribía a empresas fantasma para seguir cotizando y cubrir las semanas requeridas, para luego incorporarse a la Modalidad 40."
  },
  "cuerpo": [
   "Qué pasó. El 10 de octubre, el Consejo Técnico del IMSS aprobó un acuerdo que se publicó en el Diario Oficial el 21 de octubre y rige desde el día hábil siguiente, el 22. La Modalidad 40 (la ley la llama «continuación voluntaria en el régimen obligatorio») no desaparece: quien ya estaba inscrito sigue en las mismas condiciones hasta que termine el periodo que contrató, y conserva las semanas y los salarios que efectivamente pagó.",
   "Qué cambió para quien se inscriba ahora. La ley dice que te inscribes «con el último salario o superior al que tenía en el momento de la baja» (art. 218), hasta el tope general de 25 veces (art. 28). El acuerdo pone, como medida temporal, un techo mucho más bajo: tu último salario registrado o hasta ese salario más una UMA ($3,566.22 al mes en 2026), nunca menos de un salario mínimo. Además, ya no se puede pagar hacia atrás, porque el aseguramiento cuenta desde la fecha de la solicitud; la inscripción será solo digital, y quien se asegura por su cuenta como trabajador independiente (art. 13, fracción I) ya no puede contratarla.",
   "Por qué es dinero público. Las pensiones de quienes eligen el régimen de la ley de 1973 las paga el Gobierno Federal, no un fondo propio de cada trabajador (Ley del Seguro Social, transitorio duodécimo). Por eso una pensión más alta, lograda con cotizaciones altas en los últimos años, la termina pagando el erario. En el Presupuesto 2026 ese gasto pasa por el Ramo 19, Aportaciones a Seguridad Social, con $1,541,518.7 millones; el presupuesto no separa cuánto de eso corresponde a la Modalidad 40.",
   "Lo que falta probar. El acuerdo no habla de fraudes, gestores ni empresas fantasma: dice que el Consejo «tomó conocimiento» de los informes de tres direcciones del IMSS, que no se han publicado. Los casos, el «mil por ciento» y las denuncias de las que habló el director general del IMSS, Zoé Robledo, son, por ahora, declaraciones. Una acusación no es una condena, y quien pagó su Modalidad 40 con su propio dinero no hizo nada indebido.",
   "El punto ciego. La ley dice «último salario o superior» y el acuerdo le pone techo. Si un acuerdo del Consejo Técnico puede acotar lo que dice una ley del Congreso lo decidiría, en su caso, un tribunal. Mientras tanto, la medida vale hasta que el IMSS tenga su análisis financiero, que el propio acuerdo pide a más tardar seis meses después de emitido."
  ],
  "ejemplo": {
   "tit": "La cuenta, con números redondos",
   "txt": "Si tu último salario registrado ante el IMSS era de $10,000.00 al mes, esto es lo más alto con lo que podrías cotizar en la Modalidad 40:",
   "filas": [
    [
     "Antes: la ley (arts. 218 y 28)",
     "$89,155.50",
     "25 × $3,566.22 (UMA mensual 2026)"
    ],
    [
     "Desde el 22-10-2026: el acuerdo",
     "$13,566.22",
     "$10,000.00 + $3,566.22"
    ]
   ],
   "nota": "Es un ejemplo derivado con la UMA mensual de 2026. Tu caso depende de tu historial de semanas y salarios."
  },
  "cotejo": [
   {
    "dice": "La Modalidad 40 del IMSS se acotó",
    "res": "consta",
    "explica": "El punto cuarto del acuerdo limita a los nuevos inscritos a su último salario registrado o hasta ese salario más una UMA, sin pagos hacia atrás. Es una medida temporal: dura hasta que el IMSS tenga su análisis financiero. Quien ya estaba inscrito conserva sus condiciones.",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, puntos cuarto y séptimo",
    "url": "https://sidof.segob.gob.mx/notas/5801708"
   },
   {
    "dice": "Se acotó tras detectarse un esquema fraudulento de gestores que financiaban a los asegurados para pagar sus cotizaciones",
    "res": "pendiente",
    "explica": "El acuerdo solo dice que el Consejo tomó conocimiento de los informes de las direcciones de Incorporación y Recaudación, de Prestaciones Económicas y Sociales y Jurídica; no los publica ni menciona a gestores. La ley pide que el asegurado pague sus cuotas por mes adelantado (art. 218), pero no dice de dónde debe salir el dinero: si un préstamo así fue fraude, lo tiene que probar una investigación.",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, punto primero",
    "url": "https://sidof.segob.gob.mx/notas/5801708",
    "quien": "IMSS: su H. Consejo Técnico y su Dirección Jurídica (los informes de la sesión del 10-10-2026 y las denuncias)",
    "donde": "https://www.imss.gob.mx/transparencia"
   },
   {
    "dice": "En realidad se trataba de créditos que terminaba pagando el Estado mexicano",
    "res": "matiz",
    "explica": "Consta que el Gobierno Federal paga las pensiones de quienes eligen el régimen de 1973: por eso una pensión más alta la paga el erario. Que esas cotizaciones se pagaran con préstamos de gestores no tiene, por ahora, documento público.",
    "fuente": "Ley del Seguro Social, transitorio duodécimo (texto vigente, última reforma DOF 15-01-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf"
   },
   {
    "dice": "Pensiones que llegaban a incrementarse hasta mil por ciento",
    "res": "pendiente",
    "explica": "Ningún documento público trae los casos ni cómo se calculó ese porcentaje. Sin los casos no se puede comprobar ni descartar. El acuerdo ordena que la Dirección de Finanzas analice el efecto de la Modalidad 40 en la situación financiera del IMSS a más tardar seis meses después de emitido: ahí debería estar.",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, punto segundo",
    "url": "https://sidof.segob.gob.mx/notas/5801708",
    "quien": "IMSS: Dirección de Finanzas, Unidad de Riesgos Financieros y Actuariales (el análisis financiero, a más tardar el 10-04-2027)",
    "donde": "https://www.imss.gob.mx/transparencia"
   },
   {
    "dice": "Se les inscribía a empresas fantasma para seguir cotizando y cubrir las semanas requeridas",
    "res": "pendiente",
    "explica": "El IMSS no ha dicho qué empresas ni cuántos casos. Una empresa que factura operaciones simuladas aparece en la lista 69-B del SAT, que puedes consultar en nuestra Lista negra del SAT; dar de alta trabajadores que no existen se ve en los registros del propio IMSS, que no son públicos.",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, puntos primero y quinto",
    "url": "https://sidof.segob.gob.mx/notas/5801708",
    "quien": "IMSS: Dirección de Incorporación y Recaudación (qué patrones y cuántos casos)",
    "donde": "https://www.imss.gob.mx/transparencia"
   }
  ],
  "cifras": [
   {
    "valor": "+1 UMA",
    "etq": "lo más que puede subir tu salario de cotización al entrar a la Modalidad 40 desde el 22-10-2026",
    "estado": "oficial",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, punto cuarto",
    "url": "https://sidof.segob.gob.mx/notas/5801708"
   },
   {
    "valor": "25 veces",
    "etq": "el tope general de cotización de la ley, al que antes podía llegar la Modalidad 40 (desde 2016 se mide en UMA)",
    "estado": "oficial",
    "fuente": "Ley del Seguro Social, arts. 28 y 218",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf"
   },
   {
    "valor": "$3,566.22",
    "etq": "una UMA al mes en 2026",
    "estado": "oficial",
    "fuente": "INEGI, UMA 2026 (DOF 09-01-2026)",
    "url": "https://www.inegi.org.mx/temas/uma/"
   },
   {
    "valor": "$1,541,518.7 millones",
    "etq": "Ramo 19, Aportaciones a Seguridad Social, en 2026: por ahí pasan las pensiones que paga el Gobierno Federal",
    "estado": "oficial",
    "fuente": "PEF 2026, Anexo 1, pp. 33-34",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "valor": "10-04-2027",
    "etq": "a más tardar, el análisis financiero del IMSS (10-10-2026 + 6 meses)",
    "estado": "derivado",
    "fuente": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS, punto segundo",
    "url": "https://sidof.segob.gob.mx/notas/5801708"
   }
  ],
  "datos": [
   {
    "ico": "📊",
    "tx": "El estado de resultados del IMSS en 2025",
    "url": "datos-salud-imss.html#sal-imss_dinero",
    "de": "El seguro de Invalidez y Vida, uno de los dos a los que cotiza la Modalidad 40, cerró con un excedente de $108,197.4 millones; el de Enfermedad y Maternidad gastó $151,126.8 millones más de lo que ingresó, y todo el IMSS cerró con un faltante de $4,398.4 millones (Memoria Estadística 2025, cuadro XIII.45)."
   },
   {
    "ico": "🏛️",
    "tx": "La salud financiera del IMSS",
    "url": "herramienta-inspector-entes.html#ente=federal:imss",
    "de": "Su gasto en la Cuenta Pública 2025 y su ficha en el Auditor de entes, con sus documentos."
   },
   {
    "ico": "🧾",
    "tx": "Busca una empresa en la lista negra del SAT",
    "url": "herramienta-inspector-efos.html",
    "de": "Por RFC o por nombre: las empresas que el SAT presume que facturan operaciones simuladas (art. 69-B del Código Fiscal)."
   },
   {
    "ico": "🔍",
    "tx": "Contrasta otra nota de este tema",
    "url": "herramienta-inspector-nota.html",
    "de": "Pega la liga de una nota y la cotejamos contra los documentos oficiales."
   }
  ],
  "glosario": [
   {
    "t": "Continuación voluntaria (Modalidad 40)",
    "url": "glosario.html#Continuacion-Voluntaria"
   },
   {
    "t": "UMA",
    "url": "glosario.html#UMA"
   },
   {
    "t": "Cuota obrera del IMSS",
    "url": "glosario.html#Cuota-Obrera-del-IMSS"
   },
   {
    "t": "Empresa fantasma",
    "url": "glosario.html#Empresa-Fantasma"
   },
   {
    "t": "IMSS",
    "url": "glosario.html#Instituto-Mexicano-del-Seguro-Social"
   }
  ],
  "red": "Modalidad 40 IMSS",
  "sigue": [
   {
    "que": "El análisis financiero de la Modalidad 40 que el acuerdo pide al IMSS (a más tardar el 10-04-2027)",
    "url": "https://www.imss.gob.mx/transparencia"
   },
   {
    "que": "La propuesta de cambio a las reglas que la Dirección Jurídica debe llevar al Consejo Técnico (hasta 6 meses después del análisis)",
    "url": "https://sidof.segob.gob.mx/notas/5801708"
   },
   {
    "que": "Las denuncias que el IMSS dice haber presentado: en qué fiscalía y en qué etapa van",
    "url": "https://www.gob.mx/fgr"
   },
   {
    "que": "Si un tribunal revisa si un acuerdo del Consejo Técnico puede acotar el art. 218 de la ley",
    "url": "https://www.scjn.gob.mx"
   }
  ],
  "fuentes": [
   {
    "nombre": "DOF 21-10-2026, Acuerdo ACDO.AS2.HCT.101026/302.P.DG del Consejo Técnico del IMSS (texto íntegro en SIDOF)",
    "url": "https://sidof.segob.gob.mx/notas/5801708"
   },
   {
    "nombre": "Ley del Seguro Social, texto vigente (última reforma DOF 15-01-2026): arts. 28, 218 y transitorio duodécimo",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf"
   },
   {
    "nombre": "Presupuesto de Egresos de la Federación 2026, Anexo 1, pp. 33-34 (Ramo 19)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "nombre": "INEGI, Unidad de Medida y Actualización 2026",
    "url": "https://www.inegi.org.mx/temas/uma/"
   },
   {
    "nombre": "IMSS, Memoria Estadística 2025, cap. XIII, cuadro XIII.45",
    "url": "https://www.imss.gob.mx/sites/all/statics/pdf/estadisticas/memoria/2025/13-RecursosHumanosMaterialesFinancieros.xlsx"
   },
   {
    "nombre": "Punto de partida: La Jornada, «Cambios a la modalidad 40, para frenar “abusos y fraudes”: Robledo» (28-10-2026)",
    "url": "https://www.jornada.com.mx/2026/10/28/politica/012n2pol"
   }
  ],
  "actualizado": "28-10-2026"
 },
 {
  "id": "fiscal-depositos-15-mil",
  "seccion": "Verificado",
  "icono": "🏦",
  "titulo": "No existe un impuesto a los depósitos de $15,000 ni a las transferencias",
  "balazo": "Lo que la ley manda es que el banco informe al SAT de los depósitos en efectivo que en el mes pasen de $15,000. No es un impuesto ni una retención, y la regla no habla de transferencias.",
  "circula": {
   "red": "Redes sociales y cadenas de mensajes",
   "cuenta": "Lo que suele decirse (no es una publicación en particular)",
   "fecha": "cotejado al 28 de noviembre de 2026",
   "texto": "El SAT te va a cobrar impuesto por cada depósito o transferencia de más de $15,000."
  },
  "cuerpo": [
   "La cifra es real, pero la regla es otra. La Ley del ISR obliga a las instituciones del sistema financiero a informar al SAT de los depósitos en efectivo cuando el acumulado del mes, en todas las cuentas que una persona tiene en una misma institución, pasa de $15,000.",
   "La ley lo dice así: «… de los depósitos en efectivo que se realicen en las cuentas abiertas a nombre de los contribuyentes en las instituciones del sistema financiero, cuando el monto mensual acumulado por los depósitos en efectivo que se realicen en todas las cuentas de las que el contribuyente sea titular en una misma institución del sistema financiero exceda de $15,000.00, así como respecto de todas las adquisiciones en efectivo de cheques …» (LISR, art. 55, fracción IV).",
   "Es un aviso del banco, no un cobro: nadie te descuenta nada por depositar. Y el artículo habla de depósitos en efectivo y de la compra en efectivo de cheques de caja; una transferencia electrónica no es un depósito en efectivo.",
   "Lo que sí puede pasar: si en un año gastas más de lo que declaraste, el SAT puede abrir un procedimiento de discrepancia fiscal (LISR, art. 91). Y a quien no está inscrito en el RFC, los depósitos se le presumen ingresos cuando en un ejercicio pasan de $2,028,610 (RMF 2026, anexo 5, art. 59, fracción III del CFF).",
   "Nota de método: es una verificación de servicio público sobre un mito frecuente, no sobre una publicación en particular. Las cifras se leen de la base fiscal de la plataforma, con corte al 28 de noviembre de 2026."
  ],
  "dato_curioso": "El umbral es por institución: el banco suma los depósitos en efectivo de todas tus cuentas con él, no los de otros bancos.",
  "cifras": [
   {
    "valor": "$15,000",
    "etq": "Depósitos en efectivo al mes, por institución: desde ahí el banco informa al SAT",
    "estado": "oficial",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 55, fracción IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "valor": "$2,028,610",
    "etq": "Depósitos en un ejercicio de quien no está en el RFC: se presumen ingresos",
    "estado": "oficial",
    "fuente": "Anexos 4, 5, 6, 8, 15 y 25 de la Resolución Miscelánea Fiscal para 2026, Anexo 5, art. 59, fracción III del CFF",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777219&fecha=28/12/2025"
   }
  ],
  "cotejo": [
   {
    "dice": "El SAT cobra un impuesto por los depósitos de más de $15,000.",
    "res": "no consta",
    "explica": "El artículo establece una obligación de informar para los bancos. No fija tasa, cuota ni retención alguna.",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 55, fracción IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "dice": "Los bancos reportan al SAT los depósitos en efectivo de más de $15,000 al mes.",
    "res": "consta",
    "explica": "Es el acumulado mensual de depósitos en efectivo en todas las cuentas de una misma institución.",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 55, fracción IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "dice": "También aplica a las transferencias entre cuentas.",
    "res": "no consta",
    "explica": "El artículo solo nombra los depósitos en efectivo y las adquisiciones en efectivo de cheques de caja.",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 55, fracción IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "dice": "Si gastas más de lo que declaras, el SAT puede revisarte.",
    "res": "consta",
    "explica": "Es el procedimiento de discrepancia fiscal: un procedimiento, no un impuesto ni una multa automática.",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 91",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   }
  ],
  "sigue": [
   {
    "que": "La tabla de fiscalización, con cada plazo y su artículo",
    "url": "fiscal-reforma-2027.html#fiscalizacion"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley del Impuesto sobre la Renta (última reforma DOF 01-04-2024 (no incluye el Decreto del 13-11-2026, que rige desde el 1 de enero de 2027))",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "nombre": "Anexos 4, 5, 6, 8, 15 y 25 de la Resolución Miscelánea Fiscal para 2026 (DOF 28-12-2025)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777219&fecha=28/12/2025"
   }
  ],
  "actualizado": "28 de noviembre de 2026"
 },
 {
  "id": "fiscal-plataformas-2-5",
  "seccion": "Verificado",
  "icono": "📱",
  "titulo": "La retención de 2.5 % en plataformas digitales no es nueva en 2027: ya estaba en la Ley de Ingresos de 2026",
  "balazo": "La Ley del ISR dice 1 % para quien vende bienes o presta servicios por plataformas; la Ley de Ingresos sustituye esa tasa por 2.5 % desde 2026, y la de 2027 lo repite.",
  "circula": {
   "red": "Redes sociales y cadenas de mensajes",
   "cuenta": "Lo que suele decirse (no es una publicación en particular)",
   "fecha": "cotejado al 28 de noviembre de 2026",
   "texto": "En 2027 el SAT va a empezar a cobrar un nuevo impuesto de 2.5 % a quienes venden por internet o por aplicaciones."
  },
  "cuerpo": [
   "No es un impuesto nuevo y no empieza en 2027. Es una retención del ISR que hace la plataforma, y la tasa de 2.5 % para enajenación de bienes y prestación de servicios ya estaba en la Ley de Ingresos de 2026 (LIF 2026, art. 25).",
   "La Ley de Ingresos de 2027 la repite. Lo dice así: «… en el extranjero con o sin establecimiento permanente en el país, así como las entidades o figuras jurídicas extranjeras que proporcionen, de manera directa o indirecta, el uso de plataformas tecnológicas, aplicaciones informáticas y similares, en sustitución de la tasa de retención a que se refiere el artículo 113-A, párrafo tercero, fracción III, de la Ley del Impuesto sobre la Renta, aplicarán la tasa del 2.5 por ciento. Las personas morales que obtengan ingresos …» (LIF 2027, art. 25).",
   "La confusión viene de que la Ley del ISR, en su texto, sigue diciendo 1 % para esa actividad (LISR, art. 113-A): la Ley de Ingresos de cada año la sustituye. Las otras dos tasas de la Ley del ISR no cambian: 2.1 % en transporte de pasajeros y entrega de bienes, y 4 % en hospedaje.",
   "Quien no le da su RFC a la plataforma sí paga más: la retención es de 20 % (LISR, art. 113-C, fracción IV).",
   "Nota de método: es una verificación de servicio público sobre un mito frecuente, no sobre una publicación en particular. Corte: 28 de noviembre de 2026."
  ],
  "dato_curioso": "La Ley de Ingresos vale un año: por eso la tasa de 2.5 % tiene que repetirse en cada una para seguir aplicando.",
  "cifras": [
   {
    "valor": "2.5 %",
    "etq": "Retención en plataformas por enajenación y servicios, en 2026",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2026, Art. 25",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf"
   },
   {
    "valor": "2.5 %",
    "etq": "La misma retención en 2027",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Art. 25",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "1 %",
    "etq": "Lo que dice el texto de la Ley del ISR para esa actividad",
    "estado": "oficial",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 113-A",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   },
   {
    "valor": "20 %",
    "etq": "Retención a quien no da su RFC",
    "estado": "oficial",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 113-C, fracción IV",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   }
  ],
  "cotejo": [
   {
    "dice": "La retención de 2.5 % en plataformas es nueva en 2027.",
    "res": "no consta",
    "explica": "Ya estaba en el artículo 25 de la Ley de Ingresos de 2026. La de 2027 la repite.",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2026, Art. 25",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf"
   },
   {
    "dice": "En 2027 la retención por enajenación y servicios en plataformas es de 2.5 %.",
    "res": "consta",
    "explica": "La Ley de Ingresos de 2027 sustituye la tasa de la fracción III del artículo 113-A de la Ley del ISR.",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Art. 25",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "Es un impuesto nuevo.",
    "res": "matiz",
    "explica": "Es una retención del ISR que ya existía: lo que la Ley de Ingresos cambia es su tasa para una de las tres actividades.",
    "fuente": "Ley del Impuesto sobre la Renta, Art. 113-A",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   }
  ],
  "sigue": [
   {
    "que": "Todas las retenciones vigentes, con su artículo",
    "url": "fiscal-reforma-2027.html#tarifas"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2026 (DOF 07-11-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf"
   },
   {
    "nombre": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027 (DOF 13-11-2026; rige del 1 de enero al 31 de diciembre de 2027)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "nombre": "Ley del Impuesto sobre la Renta (última reforma DOF 01-04-2024 (no incluye el Decreto del 13-11-2026, que rige desde el 1 de enero de 2027))",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf"
   }
  ],
  "actualizado": "28 de noviembre de 2026"
 },
 {
  "id": "fiscal-estimulo-2027",
  "seccion": "Verificado",
  "icono": "🧾",
  "titulo": "El estímulo del 100 % en 2027 perdona multas y recargos, no el impuesto",
  "balazo": "La Ley de Ingresos de 2027 da un estímulo sobre multas, recargos y gastos de ejecución de adeudos de 2025 o anteriores. El impuesto se paga completo, y hay fechas y exclusiones.",
  "circula": {
   "red": "Redes sociales y cadenas de mensajes",
   "cuenta": "Lo que suele decirse (no es una publicación en particular)",
   "fecha": "cotejado al 28 de noviembre de 2026",
   "texto": "En 2027 el SAT va a perdonar el 100 % de las deudas fiscales."
  },
  "cuerpo": [
   "El 100 % es real, pero no es de la deuda completa. El estímulo es sobre lo accesorio: multas, recargos y gastos de ejecución. La contribución que se dejó de pagar se cubre entera.",
   "La ley lo dice así: «El estímulo fiscal será del 100 por ciento de las multas, recargos y gastos de ejecución, a las personas contribuyentes que: I. Tengan a su cargo adeudos correspondientes al ejercicio fiscal 2025 o anteriores, siempre que presenten las declaraciones respectivas y realicen el pago de estos en una sola exhibición a más tardar el 31 de diciembre de 2027; II. Se encuentren sujetas a …» (LIF 2027, transitorio Vigésimo Primero).",
   "Tiene condiciones: los adeudos deben ser del ejercicio 2025 o anteriores, hay que presentar las declaraciones y pagar en una sola exhibición a más tardar el 31 de diciembre de 2027. Quien tiene créditos fiscales firmes debe presentar su solicitud a más tardar el 31 de octubre de 2027.",
   "Cuando el crédito firme es solo de multas por obligaciones distintas de las de pago, el estímulo es de 90 % (LIF 2027, transitorio Vigésimo Primero). Y no aplica a quien no desvirtuó los procedimientos de los artículos 49 Bis, 69-B y 69-B Bis del CFF.",
   "Lo que falta: las reglas del SAT con el formato y el trámite. Vienen en la Resolución Miscelánea Fiscal para 2027, que todavía no se publica.",
   "Nota de método: es una verificación de servicio público sobre un mito frecuente, no sobre una publicación en particular. Corte: 28 de noviembre de 2026."
  ],
  "dato_curioso": "El estímulo rige desde el 1 de enero de 2027: no se puede pedir antes.",
  "cifras": [
   {
    "valor": "100 %",
    "etq": "De multas, recargos y gastos de ejecución; no del impuesto",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "90 %",
    "etq": "Cuando el crédito firme es solo de multas formales",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "31 de octubre de 2027",
    "etq": "Solicitud de quien tiene créditos fiscales firmes",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero, fracción III",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "valor": "31 de diciembre de 2027",
    "etq": "Pago en una sola exhibición, a más tardar",
    "estado": "oficial",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   }
  ],
  "cotejo": [
   {
    "dice": "El SAT perdonará el 100 % de las deudas fiscales en 2027.",
    "res": "matiz",
    "explica": "El estímulo es del total de multas, recargos y gastos de ejecución. El impuesto omitido no entra.",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "Aplica a adeudos de 2025 o anteriores.",
    "res": "consta",
    "explica": "Con las declaraciones presentadas y el pago en una sola exhibición dentro del plazo.",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "Cualquier contribuyente puede acogerse.",
    "res": "matiz",
    "explica": "Quedan fuera quienes no desvirtuaron los procedimientos de los artículos 49 Bis, 69-B y 69-B Bis del CFF.",
    "fuente": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027, Transitorio Vigésimo Primero",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "dice": "Ya se conoce el trámite para pedirlo.",
    "res": "pendiente",
    "explica": "El formato y los requisitos los fijará el SAT en reglas de carácter general.",
    "fuente": "Aún sin publicar",
    "url": "https://dof.gob.mx/",
    "quien": "SAT: Aún no se publica en el DOF (suele salir a finales de diciembre). De ella dependen el formato y el plazo del aviso del IVA opcional de 7 %, su combinación con la retención de dos terceras partes del IVA, y las reglas del art. 78-F de la LISR.",
    "donde": "https://dof.gob.mx/"
   }
  ],
  "sigue": [
   {
    "que": "La Resolución Miscelánea Fiscal para 2027, con el trámite del estímulo",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Las fechas del estímulo en el calendario fiscal de 2027",
    "url": "fiscal-reforma-2027.html#calendario"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley de Ingresos de la Federación para el Ejercicio Fiscal de 2027 (DOF 13-11-2026; rige del 1 de enero al 31 de diciembre de 2027)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2027.pdf"
   },
   {
    "nombre": "Código Fiscal de la Federación (última reforma DOF 09-04-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   }
  ],
  "actualizado": "28 de noviembre de 2026"
 },
 {
  "id": "fiscal-multa-buzon-2027",
  "seccion": "Verificado",
  "icono": "🔔",
  "titulo": "Multa del buzón tributario desde el 1 de enero de 2027: de $3,850 a $11,540, y quién puede optar por no habilitarlo",
  "balazo": "La multa por no habilitar el buzón o no actualizar los medios de contacto está en el CFF; la Resolución Miscelánea de 2026 la aplica desde el 1 de enero de 2027. Los asalariados de menos de $400,000 al año pueden optar por no habilitarlo.",
  "circula": {
   "red": "Redes sociales y cadenas de mensajes",
   "cuenta": "Lo que suele decirse (no es una publicación en particular)",
   "fecha": "cotejado al 28 de noviembre de 2026",
   "texto": "Desde enero de 2027 el SAT va a multar a todos los que no tengan activo su buzón tributario."
  },
  "cuerpo": [
   "La multa existe y tiene fecha. El CFF la fija así: «Artículo 86-D. A quien cometa la infracción relacionada con la no habilitación del buzón tributario, el no registro o actualización de los medios de contacto conforme a lo previsto en el artículo 86-C, se impondrá una multa de $3,850.00 a $11,540.00.» (CFF, art. 86-D).",
   "La Resolución Miscelánea Fiscal para 2026 dice desde cuándo se aplica: el 1 de enero de 2027 (RMF 2026, transitorio Cuarto).",
   "Pero no es para todos. La misma Resolución da una opción: «Asimismo, para los efectos de los artículos 17-K, tercer párrafo y 86-C del CFF, los contribuyentes comprendidos en el Título IV, Capítulo I de la Ley del ISR a que se refiere el artículo 94 de dicha Ley, que hayan obtenido ingresos en el ejercicio inmediato anterior menores a $400,000.00 (cuatrocientos mil pesos 00/100 M.N.), podrán optar por no habilitar el buzón tributario. CFF 17-K, 27, 29, …» (RMF 2026, regla 2.2.22).",
   "El buzón es el sistema electrónico del Portal del SAT por el que la autoridad notifica sus actos (CFF, art. 17-K). Habilitarlo y mantener al día los medios de contacto es lo que evita la multa.",
   "Lo que no afirmamos: que exista un plazo de gracia para el RESICO. No localizamos la regla que lo diga, así que queda pendiente. Y las reglas de 2027 vendrán en su propia Resolución Miscelánea, aún sin publicar.",
   "Nota de método: es una verificación de servicio público, no sobre una publicación en particular. Corte: 28 de noviembre de 2026."
  ],
  "dato_curioso": "El umbral de la opción para asalariados ($400,000) es el mismo monto desde el que un asalariado debe presentar declaración anual (LISR, art. 98, fracción III).",
  "cifras": [
   {
    "valor": "$3,850",
    "etq": "Multa mínima",
    "estado": "oficial",
    "fuente": "Código Fiscal de la Federación, Art. 86-D",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   },
   {
    "valor": "$11,540",
    "etq": "Multa máxima",
    "estado": "oficial",
    "fuente": "Código Fiscal de la Federación, Art. 86-D",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   },
   {
    "valor": "1 de enero de 2027",
    "etq": "Desde cuándo se aplica",
    "estado": "oficial",
    "fuente": "Resolución Miscelánea Fiscal para 2026, Transitorio Cuarto",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   },
   {
    "valor": "$400,000",
    "etq": "Asalariados con ingresos menores a esta cifra pueden optar por no habilitarlo",
    "estado": "oficial",
    "fuente": "Resolución Miscelánea Fiscal para 2026, Regla 2.2.22",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   }
  ],
  "cotejo": [
   {
    "dice": "La multa por no habilitar el buzón tributario va de $3,850 a $11,540.",
    "res": "consta",
    "explica": "Es el artículo 86-D del CFF.",
    "fuente": "Código Fiscal de la Federación, Art. 86-D",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   },
   {
    "dice": "Se aplica desde el 1 de enero de 2027.",
    "res": "consta",
    "explica": "Lo dice un transitorio de la Resolución Miscelánea Fiscal para 2026.",
    "fuente": "Resolución Miscelánea Fiscal para 2026, Transitorio Cuarto",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   },
   {
    "dice": "Multarán a todos los contribuyentes sin buzón.",
    "res": "matiz",
    "explica": "Los asalariados con ingresos menores a $400,000 en el ejercicio anterior pueden optar por no habilitarlo.",
    "fuente": "Resolución Miscelánea Fiscal para 2026, Regla 2.2.22",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   },
   {
    "dice": "El RESICO tiene un plazo de gracia para habilitarlo.",
    "res": "pendiente",
    "explica": "No se localizó la regla que lo establezca: no se afirma sin su regla.",
    "fuente": "Aún sin publicar",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025",
    "quien": "Auditavisión: No se localizó en la RMF 2026 la regla que lo establece: no se afirma sin su regla. Falta de integración de la plataforma.",
    "donde": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   }
  ],
  "sigue": [
   {
    "que": "La Resolución Miscelánea Fiscal para 2027: si mantiene la opción de los asalariados",
    "url": "https://dof.gob.mx/"
   },
   {
    "que": "Los demás plazos de fiscalización, con su artículo",
    "url": "fiscal-reforma-2027.html#fiscalizacion"
   }
  ],
  "fuentes": [
   {
    "nombre": "Código Fiscal de la Federación (última reforma DOF 09-04-2026)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf"
   },
   {
    "nombre": "Resolución Miscelánea Fiscal para 2026 (DOF 28-12-2025)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5777217&fecha=28/12/2025"
   }
  ],
  "actualizado": "28 de noviembre de 2026"
 },
 {
  "id": "seguro-popular-51-millones",
  "seccion": "Verificado",
  "icono": "🔎",
  "titulo": "«Con el Seguro Popular se atendieron más de 51 millones; ahorita nada». Lo que dicen el INEGI y la ASF",
  "balazo": "El Seguro Popular llegó a 53.5 millones de afiliados (ASF, Cuenta Pública 2018). Estar afiliado no es lo mismo que haber sido atendido, pero el golpe que se describe sí se ve en los números: las personas sin acceso a servicios de salud pasaron de 20.1 millones en 2018 a 50.4 millones en 2022, y en 2024 eran 44.5 millones (INEGI).",
  "circula": {
   "red": "Instagram (audio de un reel)",
   "cuenta": "Testimonio de una persona que dice trabajar en los servicios de salud «toda la vida»; es una persona privada y no se le nombra. Llegó como audio, sin liga",
   "fecha": "28 de octubre de 2026 (día en que llegó al Auditor)",
   "texto": "—¿Cuántos años tiene trabajando usted aquí? —Toda la vida, gracias a Dios. Siempre, siempre, pero nunca como hoy. Pregúntale a la gente, la gente les va a decir. No digo que esto es nuevo. La corrupción no termina, pero esta ha sido la peor de toda la época en México. La peor. Cuando hicieron el Seguro Popular, yo pensé que estaba mal y resulta que fue lo mejor que se pudo haber instalado en México. Se atendieron más de 51 millones de mexicanos. Ahorita nada. Le dieron en la torre a la salud. ¿Por qué lo quitaron? No es un bienestar, es malestar. Malestar en todos los sentidos. Te voy a decir algo muy importante. Es muy feo llegar a viejo y no servir. Así es que nosotros vamos a servir con lo que podamos y como estemos."
  },
  "cuerpo": [
   "Lo que dice este testimonio es serio, y por eso se coteja como cualquier cifra: con el documento oficial. Habla de tres cosas que sí se pueden medir: cuánta gente tenía el Seguro Popular, cuánta se quedó sin acceso a la salud después, y cuándo y cómo se quitó. Lo demás («la peor corrupción», «es malestar») es la opinión de quien lo vive, y se respeta como tal: no se coteja.",
   "Cuánta gente tenía. El Seguro Popular era el brazo del Sistema de Protección Social en Salud para quien no tenía IMSS ni ISSSTE. Según la Auditoría Superior de la Federación, pasó de 5.3 millones de afiliados en 2004 a 53.5 millones en 2017, y para 2018 las 32 entidades acordaron mantener esa cobertura (auditoría MR-Seguro Popular, Cuenta Pública 2018, con datos de la Comisión Nacional de Protección Social en Salud). Así que «más de 51 millones» se queda corto, pero es la cifra de afiliados: una persona afiliada tenía derecho a atenderse, no necesariamente se atendió. Cuántas consultas dio en realidad está en los informes de resultados del propio sistema, que aún no integramos.",
   "Cuánta gente se quedó sin acceso. El INEGI, que ahora mide la pobreza con la metodología del CONEVAL, cuenta a las personas con «carencia por acceso a los servicios de salud»: en 2018 eran 20.1 millones (16.2 %); en 2020, 35.7 millones (28.2 %); en 2022, 50.4 millones (39.1 %), y en 2024, 44.5 millones (34.2 %). Son 24.4 millones más que en 2018, aunque 5.9 millones menos que en el peor momento, 2022 (comunicado 118/25 del INEGI, cuadro 1). «Ahorita nada» no es literal: en 2024, 4.6 millones de personas dijeron estar afiliadas al IMSS-Bienestar y 13.7 millones se atienden en un centro de salud, hospital o instituto público. Pero el retroceso frente a 2018 es real y está medido.",
   "¿Por qué lo quitaron? El cuándo y el cómo constan en la Ley General de Salud: el decreto del 29 de noviembre de 2019 sustituyó el Seguro Popular por el INSABI desde el 1 de enero de 2020, y el decreto del 29 de mayo de 2023 extinguió el INSABI y pasó sus recursos al IMSS-Bienestar. Tres instituciones en seis años. El porqué es una decisión política del Ejecutivo y del Congreso que aprobó las reformas; la plataforma no la juzga, la mide.",
   "Ojo con la comparación. La medición cuenta si la persona está afiliada o tiene derecho a una institución, no si la atendieron bien ni si había medicinas. Y como las instituciones cambiaron, las series del sistema de salud se rompen en 2020 y en 2023. Quien diga «hoy se atiende más» o «hoy se atiende menos» tiene que decir de qué documento sale cada año.",
   "Una nota de método: lo que circula es el audio de un reel de Instagram, y lo que se cotejó es su transcripción. A quien da el testimonio no se le nombra. Los dos documentos del INEGI y la auditoría de la ASF se leyeron completos. Las restas (24.4 y 5.9 millones) son nuestras: van como derivadas."
  ],
  "dato_curioso": "En 2022, 50.4 millones de personas no tenían acceso a servicios de salud: casi tantas como las que llegó a tener afiliadas el Seguro Popular en su mejor momento (53.5 millones).",
  "cifras": [
   {
    "valor": "53.5 millones",
    "etq": "Afiliados al Seguro Popular en 2017, cobertura que las 32 entidades acordaron mantener en 2018",
    "estado": "oficial",
    "fuente": "ASF, auditoría MR-Seguro Popular, Cuenta Pública 2018 (datos de la CNPSS)",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018b/Documentos/Auditorias/2018_MR-SEGURO%20POPULAR_a.pdf"
   },
   {
    "valor": "20.1 → 44.5 millones",
    "etq": "Personas con carencia por acceso a los servicios de salud, 2018 y 2024 (16.2 % y 34.2 % de la población)",
    "estado": "oficial",
    "fuente": "INEGI, comunicado 118/25, Pobreza multidimensional 2024, cuadro 1",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   },
   {
    "valor": "50.4 millones",
    "etq": "Personas sin acceso a servicios de salud en 2022, el punto más alto de la serie (39.1 %)",
    "estado": "oficial",
    "fuente": "INEGI, comunicado 118/25, cuadro 1",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   },
   {
    "valor": "24.4 millones",
    "etq": "Personas sin acceso a servicios de salud de más en 2024 que en 2018. Operación: 44.5 − 20.1",
    "estado": "derivado",
    "fuente": "Cálculo con el cuadro 1 del comunicado 118/25 del INEGI",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   }
  ],
  "cotejo": [
   {
    "dice": "Con el Seguro Popular se atendieron más de 51 millones de mexicanos.",
    "res": "matiz",
    "explica": "El padrón llegó a 53.5 millones de afiliados (2017), así que la cifra se queda corta. El matiz: son afiliados, personas con derecho a atenderse, no personas atendidas. Cuántas se atendieron de verdad no lo tenemos todavía.",
    "fuente": "ASF, auditoría MR-Seguro Popular, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018b/Documentos/Auditorias/2018_MR-SEGURO%20POPULAR_a.pdf"
   },
   {
    "dice": "Cuántas personas afiliadas al Seguro Popular recibieron atención.",
    "res": "pendiente",
    "explica": "Las consultas y servicios que dio el sistema venían en sus informes anuales de resultados, que la plataforma aún no ha integrado.",
    "fuente": "ASF, auditoría MR-Seguro Popular, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018b/Documentos/Auditorias/2018_MR-SEGURO%20POPULAR_a.pdf",
    "quien": "Falta de la plataforma: la Comisión Nacional de Protección Social en Salud (Secretaría de Salud) publicaba cada año su Informe de Resultados del Sistema de Protección Social en Salud, con las consultas y los servicios dados a los afiliados; aún no lo integramos",
    "donde": "https://www.gob.mx/salud"
   },
   {
    "dice": "Ahorita nada. Le dieron en la torre a la salud.",
    "res": "matiz",
    "explica": "El retroceso consta: sin acceso a servicios de salud había 20.1 millones en 2018, 50.4 millones en 2022 y 44.5 millones en 2024. «Nada» no es literal: en 2024, 4.6 millones dijeron estar afiliados al IMSS-Bienestar y 13.7 millones se atienden en centros de salud u hospitales públicos.",
    "fuente": "INEGI, comunicado 118/25 (cuadro 1) y presentación de resultados de Pobreza multidimensional 2024",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   },
   {
    "dice": "¿Por qué lo quitaron?",
    "res": "consta",
    "explica": "Que se quitó, cuándo y por qué ley consta: decreto del DOF del 29-11-2019 (Seguro Popular → INSABI desde el 1-01-2020) y decreto del 29-05-2023 (se extingue el INSABI y pasa al IMSS-Bienestar). El porqué de fondo es una decisión política: no se coteja.",
    "fuente": "Ley General de Salud, transitorios de los decretos del 29-11-2019 y del 29-05-2023",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGS.pdf"
   },
   {
    "dice": "La corrupción no termina, pero esta ha sido la peor de toda la época en México.",
    "res": "matiz",
    "explica": "Es una opinión, no una cifra: no hay un documento oficial que compare la corrupción de un sexenio con la de otro. Lo que sí se puede revisar son las auditorías de la ASF de cada año, y el Seguro Popular también tuvo las suyas.",
    "fuente": "ASF, auditoría MR-Seguro Popular, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018b/Documentos/Auditorias/2018_MR-SEGURO%20POPULAR_a.pdf"
   },
   {
    "dice": "No es un bienestar, es malestar.",
    "res": "matiz",
    "explica": "Es la opinión de quien lo vive, y se respeta: no se coteja. Lo medible está arriba: cuánta gente se quedó sin acceso y cuándo cambió el sistema.",
    "fuente": "INEGI, comunicado 118/25",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   }
  ],
  "sigue": [
   {
    "que": "Los informes de resultados del Sistema de Protección Social en Salud (2012 a 2019): consultas y servicios reales a los afiliados, para compararlos con los del IMSS-Bienestar",
    "url": "https://www.gob.mx/salud"
   },
   {
    "que": "Los servicios y el gasto del IMSS-Bienestar en 2025, que la plataforma aún no encuentra publicados",
    "url": "datos-salud-sistema.html#sal-transicion"
   },
   {
    "que": "Las auditorías de la ASF al INSABI (2020 a 2023) y al IMSS-Bienestar: qué pasó con el dinero que heredaron del Seguro Popular",
    "url": "https://www.asf.gob.mx/"
   },
   {
    "que": "La medición de pobreza 2026 del INEGI, para ver si la carencia de acceso a la salud sigue bajando",
    "url": "https://www.inegi.org.mx/desarrollosocial/pm/"
   }
  ],
  "fuentes": [
   {
    "nombre": "INEGI, Comunicado de prensa 118/25, Pobreza multidimensional 2024 (13-08-2025)",
    "url": "https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/pm/pm2025_08.pdf"
   },
   {
    "nombre": "INEGI, Pobreza multidimensional 2024, presentación de resultados",
    "url": "https://www.inegi.org.mx/contenidos/desarrollosocial/pm/doc/pm_presentacion_2024.pdf"
   },
   {
    "nombre": "ASF, Recursos federales transferidos a través del Acuerdo de Coordinación, MR-Seguro Popular, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018b/Documentos/Auditorias/2018_MR-SEGURO%20POPULAR_a.pdf"
   },
   {
    "nombre": "Ley General de Salud, texto vigente (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGS.pdf"
   },
   {
    "nombre": "Auditavisión, Datos · Salud pública: del Seguro Popular al IMSS-Bienestar",
    "url": "datos-salud-sistema.html#sal-transicion"
   }
  ],
  "actualizado": "28 de octubre de 2026"
 },
 {
  "id": "isssteson-oxigeno-pensiones-fallecidos",
  "seccion": "Verificado",
  "icono": "🔎",
  "titulo": "ISSSTESON: oxígeno pagado a un paciente fallecido y pensiones a personas muertas. ¿Dónde está el dinero?",
  "balazo": "Las cifras de la nota constan en la auditoría del ISAF al ISSSTESON del primer semestre de 2025. Pero el mismo informe responde dónde está el dinero: de los $2,990,499 en pensiones, $2,458,447 eran cheques que se cancelaron sin cobrarse, $158,619 ya se recuperaron y faltan $373,438 por devolver. Del oxígeno, los $158,400 siguen sin comprobarse.",
  "circula": {
   "red": "Instagram (audio de un reel)",
   "cuenta": "Audio de un reel que nos compartiste sin liga; lo que se coteja es su transcripción, abajo",
   "fecha": "28 de octubre de 2026 (día en que llegó al Auditor)",
   "texto": "¿Dónde está todo este dinero? No hallan si los beneficiados, como bien comentaban, por segundo año consecutivo en la compra de oxígeno a domicilio, pues no pudieron acreditarse la entrega a pacientes por más de 150,000 pesos y volvieron a pagar el oxígeno de un paciente que ya había fallecido el 9 de mayo de 2024. Además, pagaron 2,990,499 pesos en pensiones y jubilaciones a personas que ya estaban muertas según las actas de defunción por el Registro Civil. Morena nos lleva a la justicia social hasta la tumba."
  },
  "cuerpo": [
   "La nota no habla de la Auditoría Superior de la Federación: sus cifras vienen del Instituto Superior de Auditoría y Fiscalización de Sonora (ISAF), que revisa las cuentas del gobierno del estado. El informe es el 2025AE0109010005, la auditoría integral al segundo trimestre de 2025 (lo acumulado de enero a junio) del Instituto de Seguridad y Servicios Sociales de los Trabajadores del Estado de Sonora (ISSSTESON), que da salud y pensiones a la burocracia estatal. Se notificó en marzo de 2026. En ese semestre el Instituto gastó (devengó) $6,322.4 millones, y el ISAF revisó el 86 %.",
   "El oxígeno. En diciembre de 2024 el ISSSTESON compró oxígeno a domicilio para 121 pacientes a Biosistemas y Seguridad Privada, S.A. de C.V., y lo pagó el 14 de marzo de 2025: $173,792. Solo $15,392 tenían el vale con que el Departamento de Servicios Generales autoriza cada entrega, así que $158,400 no se pudieron comprobar. En esa factura venía un paciente que murió el 9 de mayo de 2024, siete meses antes. Además, el gasto de 2024 se cargó al presupuesto de 2025 y se respaldó con un contrato que empezó a valer el 1 de enero de 2025 (observación 2025AE005FN0072, pp. 26 a 30 del informe).",
   "Sí es la segunda vez. En la auditoría del mismo semestre de 2024 (informe 2024AE0109010012), el ISAF ya había encontrado $358,643 de oxígeno de enero a abril de 2024 sin vale y tres pacientes cobrados después de morir. El proveedor ofreció entonces una nota de crédito, y el ISSSTESON prometió revisar cada mes la lista de defunciones. El ISAF la llama falla «recurrente».",
   "Las pensiones. El ISAF cruzó la nómina con la plataforma del Registro Civil de Sonora y encontró 138 pagos, de enero a junio de 2025, a 129 pensiones de personas que ya habían muerto: $2,990,499 (observación 2025AE005FN0145, pp. 67 a 74). La mayoría fueron del mes siguiente a la muerte (126 de los 138 pagos), cuando la baja todavía no llegaba a la nómina. Pero no todos: una pensión se siguió pagando seis meses de 2025 a una persona que murió en abril de 2020.",
   "¿Dónde está el dinero? El propio informe lo cuenta. 114 de esos pagos eran cheques que nunca se cobraron y se cancelaron: $2,458,447. El banco revirtió 4 depósitos ($79,086) y 4 más se descontaron de los gastos de funeral o del pago póstumo a la familia ($79,533). Faltan $373,438, de 18 pagos, que el ISSSTESON debe devolver a su cuenta. Ni esto ni lo del oxígeno se ha solventado: si no se aclara, el ISAF lo turna a la autoridad que determina responsabilidades. Una observación no es una condena (Constitución, art. 20, apartado B, fr. I).",
   "Una nota de método: lo que circula es el audio de un reel de Instagram, y lo que se cotejó es su transcripción; sin liga, no citamos a la cuenta que lo publicó. Un reel nunca es fuente: lo que vale es el informe. Los dos informes del ISAF se leyeron completos. Las cuentas «126 de 138» y la de la pensión de 2020 son nuestras, de la tabla del informe: van como derivadas. Los números de pensión y de afiliación no se publican."
  ],
  "dato_curioso": "Una pensión del ISSSTESON se pagó seis veces en 2025 (de enero a junio, $83,435 en total) a una persona que, según el Registro Civil, murió el 22 de abril de 2020.",
  "cifras": [
   {
    "valor": "$2,990,499",
    "etq": "Pensiones y jubilaciones pagadas de enero a junio de 2025 después de la fecha de defunción (138 pagos)",
    "estado": "oficial",
    "fuente": "ISAF, informe 2025AE0109010005, observación 2025AE005FN0145",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "valor": "$373,438",
    "etq": "Lo que el ISSSTESON aún debe devolver de esos pagos (18 pagos); el resto eran cheques cancelados ($2,458,447) o ya se recuperó ($158,619)",
    "estado": "oficial",
    "fuente": "ISAF, informe 2025AE0109010005, pp. 70 a 74",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "valor": "$158,400",
    "etq": "Oxígeno a domicilio de diciembre de 2024 pagado sin vale que compruebe la entrega (de $173,792 facturados)",
    "estado": "oficial",
    "fuente": "ISAF, informe 2025AE0109010005, observación 2025AE005FN0072",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "valor": "126 de 138",
    "etq": "Pagos de pensión que fueron del mes siguiente a la muerte. Operación: mes del pago menos mes de la defunción, renglón por renglón de la tabla del ISAF",
    "estado": "derivado",
    "fuente": "Cálculo con la tabla de la observación 2025AE005FN0145",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   }
  ],
  "cotejo": [
   {
    "dice": "Por segundo año consecutivo, en la compra de oxígeno a domicilio no pudieron acreditar la entrega a pacientes por más de 150,000 pesos.",
    "res": "consta",
    "explica": "$158,400 sin vale de autorización en la factura de diciembre de 2024 (pagada en marzo de 2025). El ISAF lo marca como recurrente: en 2024 fueron $358,643 de enero a abril.",
    "fuente": "ISAF, informes 2025AE0109010005 (pp. 26 a 30) y 2024AE0109010012 (pp. 33 a 40)",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "dice": "Volvieron a pagar el oxígeno de un paciente que ya había fallecido el 9 de mayo de 2024.",
    "res": "consta",
    "explica": "El ISAF lo dice así: se pagó el oxígeno de diciembre de 2024 a un paciente que murió el 9 de mayo de 2024. «Volvieron» también consta: en 2024 fueron tres pacientes.",
    "fuente": "ISAF, informe 2025AE0109010005, observación 2025AE005FN0072, inciso b",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "dice": "Pagaron 2,990,499 pesos en pensiones y jubilaciones a personas que ya estaban muertas según las actas del Registro Civil.",
    "res": "matiz",
    "explica": "La cifra consta, cotejada contra la plataforma del Registro Civil de Sonora. El matiz: $2,458,447 eran cheques que nunca se cobraron y se cancelaron, y $158,619 ya se recuperaron. Lo que salió y no ha vuelto son $373,438. Y 126 de los 138 pagos fueron del mes siguiente a la muerte: falla de control, no necesariamente un desvío.",
    "fuente": "ISAF, informe 2025AE0109010005, observación 2025AE005FN0145, pp. 67 a 74",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "dice": "¿Dónde está todo este dinero?",
    "res": "matiz",
    "explica": "El informe responde casi todo: $2,458,447 no salieron (cheques cancelados), $79,086 los devolvió el banco y $79,533 se descontaron de gastos de funeral y pagos póstumos. Lo que falta: $373,438 de pensiones y los $158,400 del oxígeno, que el ISAF pide devolver con intereses si no se comprueban.",
    "fuente": "ISAF, informe 2025AE0109010005",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "dice": "Ya se devolvieron los $373,438 de pensiones y los $158,400 del oxígeno.",
    "res": "pendiente",
    "explica": "Al cierre del informe (marzo de 2026) las dos observaciones seguían sin solventar. No hemos encontrado el seguimiento publicado.",
    "fuente": "ISAF, informes de Cuenta Pública",
    "url": "https://isaf.gob.mx/informes/cuenta-publica",
    "quien": "Le toca al ISSSTESON acreditar ante el ISAF el reintegro y la cancelación del gasto (Ley de Fiscalización Superior para el Estado de Sonora, art. 50). Falta de la plataforma: no hemos encontrado publicado el seguimiento posterior al informe de marzo de 2026",
    "donde": "https://isaf.gob.mx/informes/cuenta-publica"
   },
   {
    "dice": "Morena nos lleva a la justicia social hasta la tumba.",
    "res": "matiz",
    "explica": "Es una opinión política, no una cifra: no se coteja. El informe no habla de partidos: observa a una institución, el ISSSTESON, y si hay responsables los determina la autoridad, persona por persona.",
    "fuente": "ISAF, informe 2025AE0109010005",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   }
  ],
  "sigue": [
   {
    "que": "El seguimiento del ISAF: si el ISSSTESON devolvió los $373,438 de pensiones y los $158,400 del oxígeno, o si se turnó a la autoridad",
    "url": "https://isaf.gob.mx/informes/cuenta-publica"
   },
   {
    "que": "La auditoría del ISAF a la Cuenta Pública 2025 completa del ISSSTESON (el segundo semestre)",
    "url": "https://isaf.gob.mx/informes/cuenta-publica"
   },
   {
    "que": "Si se aplicó la nota de crédito que ofreció el proveedor en 2025 por los pacientes fallecidos de 2024",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/22455"
   },
   {
    "que": "Los contratos federales de Biosistemas y Seguridad Privada en ComprasMX (31 en 2025, sobre todo con el IMSS y el IMSS-Bienestar)",
    "url": "contratos-publicos.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "ISAF, Informe individual de la auditoría integral 2025AE0109010005 al ISSSTESON, segundo trimestre de 2025 (notificado en marzo de 2026)",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/24290"
   },
   {
    "nombre": "ISAF, Informe individual de la auditoría integral 2024AE0109010012 al ISSSTESON, segundo trimestre de 2024 (notificado en marzo de 2025)",
    "url": "https://sigas.isaf.gob.mx/api/File/Informe/22455"
   },
   {
    "nombre": "ISAF, informes de Cuenta Pública",
    "url": "https://isaf.gob.mx/informes/cuenta-publica"
   }
  ],
  "actualizado": "28 de octubre de 2026"
 },
 {
  "id": "ine-oic-auditorias-consejerias",
  "seccion": "Verificado",
  "icono": "🔎",
  "titulo": "¿Auditarán también las oficinas de los consejeros del INE? Lo que permite la ley y lo que se denunció en conferencia",
  "balazo": "Sí: la ley del INE dice que los consejeros son servidores públicos del Instituto y que ninguna área puede negarse a una revisión de su Órgano Interno de Control. Pero ese Órgano depende, en lo administrativo, de la presidencia que tendría que revisar, y lo que se dijo de sueldos, plazas y cuentas bancarias todavía no tiene un solo documento.",
  "circula": {
   "red": "Conferencia de prensa de las consejerías del INE",
   "cuenta": "Pregunta de una persona reportera (versión estenográfica de Central Electoral)",
   "fecha": "27 de octubre de 2026",
   "texto": "Y me voy a permitir dar un mensaje a la estructura, porque se tienen que quitar el miedo, el miedo a denunciar y el miedo a decir las cosas como tienen que ser. Por años escuchamos a trabajadores que nos decían lo que estaba pasando y hasta ahora, gracias a Dios, con bien documentado, un periódico logró tener las pruebas para decir lo que estaba pasando en este instituto. Así que yo les digo a los trabajadores que nos pueden estar escuchando que por favor se armen de valor y que si no tienen confianza en las instituciones o en la gente a la que tienen que denunciar aquí en el INE, que se acerquen con nosotros los reporteros, porque vamos a seguir haciendo nuestro trabajo y vamos a seguir denunciando lo que está mal dentro del instituto. Y pregunta concreta para ustedes, consejeros, dicen que se necesitan hacer más auditorías, que el órgano interno de control tiene que deslindar responsabilidades y todo eso. ¿Eso incluye someter a sus oficinas a estas auditorías? Porque sabemos de trabajadores que nos han dicho que les descuentan de su sueldo para quedarse con el dinero, porque nos han dado también ya las cuentas bancarias del órgano interno de control en donde también les rentan las plazas. Y donde hay vocales ejecutivos, vocales distritales y locales, también candidatos a los que han recibido amenazas o que les piden dinero para poder tener audiencias o para poder estar en una lista de candidatos. ¿Hasta ahí le van a entrar? ¿Hasta ahí van a meter a sus oficinas también a las auditorías? Porque si ya se destapó la cloaca, creo que tiene que salir toda la cochinada, porque queremos un INE fuerte y confiable, como hasta hace unos años confiábamos muchos mexicanos en este instituto."
  },
  "cuerpo": [
   "Tras la renuncia anunciada de Guadalupe Taddei, las consejerías del INE dieron una conferencia de prensa. Ahí se preguntó si las auditorías que ellas mismas piden alcanzarán a sus propias oficinas, y se denunciaron descuentos de sueldo, renta de plazas, amenazas y cobros a quienes buscan una audiencia o un lugar en una lista. Tanto la pregunta (formulada por la reportera Aurora) como la respuesta (a cargo de la consejera Blanca Yassahara Cruz García, a nombre de las diez consejerías) constan íntegras en la versión estenográfica que publicó el INE en Central Electoral.",
   "¿Pueden auditarse las oficinas de los consejeros? La ley dice que sí. El artículo 478 de la LGIPE cuenta como servidores públicos del Instituto al consejero presidente, a los consejeros del Consejo General, de los consejos locales y distritales, a los vocales ejecutivos y a toda persona con empleo o cargo en el INE. El Órgano Interno de Control fiscaliza los ingresos y egresos del Instituto (art. 487), revisa los recursos «a cargo de las áreas y órganos del Instituto», puede visitar sus sedes y recibe denuncias contra cualquiera de sus servidores públicos (art. 490, incisos a, e, l y m). Y todos los órganos están obligados a permitirle la revisión (art. 492). Lo único que no puede tocar son las decisiones electorales (art. 478, numeral 2).",
   "Lo que pocas veces se dice: la Constitución adscribe ese Órgano, en lo administrativo, a la presidencia del Consejo General (art. 41, base V, apartado A), la misma oficina que tendría que revisar, y su estructura, personal y recursos los aprueba el Consejo General a propuesta de su titular (LGIPE, art. 487, numeral 5). Su contrapeso es externo: el titular lo designa la Cámara de Diputados con dos terceras partes de los votos y se coordina con la Auditoría Superior de la Federación. El actual, Víctor Hugo Carvente Contreras, fue designado el 10 de diciembre de 2024 (decreto del DOF del 13 de diciembre de 2024) por seis años.",
   "Lo que se denunció (descuentos de sueldo, plazas rentadas, cuentas bancarias del Órgano, cobros a aspirantes) no tiene todavía ningún documento oficial: es la palabra de quien pregunta, que dice tener testimonios y estados de cuenta. Una acusación no es una condena (Constitución, art. 20, apartado B, fr. I). Si alguien quiere denunciar, la ley le da dos caminos: el propio Órgano Interno de Control (art. 490, inciso l) y, si hay delito, la Fiscalía Especializada en Combate a la Corrupción (art. 487).",
   "Qué respondieron las consejerías en la conferencia. En la versión estenográfica oficial del 27 de octubre de 2026, la consejera Blanca Yassahara Cruz García contestó: «El Órgano Interno de Control audita todo, todas las oficinas de las consejerías, de las representaciones de partido, todas las estructuras están auditadas. Creo que no me equivoco si digo con toda firmeza que estamos abiertos y dispuestos a cualquier tipo de investigación y que se tengan que delimitar las responsabilidades que deban ser para que el INE recupere su confianza en la propia estructura y en el cómo se llevan las cosas internamente», y pidió que cualquier irregularidad se denuncie por los canales institucionales."
  ],
  "dato_curioso": "La confianza en los institutos electorales bajó de 54.7 % en 2023 a 48.1 % en 2025, según la encuesta de calidad gubernamental del INEGI: en 2025, menos de la mitad dijo confiar en ellos.",
  "cifras": [
   {
    "valor": "48.1 %",
    "etq": "Personas que confían en los institutos electorales (INE y los de los estados) en 2025; 54.7 % en 2023 y 53.1 % en 2021",
    "estado": "oficial",
    "fuente": "INEGI, ENCIG 2025 (p. 50) y ENCIG 2023 (p. 212), principales resultados",
    "url": "https://www.inegi.org.mx/contenidos/programas/encig/2025/doc/encig2025_principales_resultados.pdf"
   },
   {
    "valor": "59.9 %",
    "etq": "Personas que creen que en los institutos electorales la corrupción es muy frecuente o frecuente (2025)",
    "estado": "oficial",
    "fuente": "INEGI, ENCIG 2025, principales resultados, p. 50",
    "url": "https://www.inegi.org.mx/contenidos/programas/encig/2025/doc/encig2025_principales_resultados.pdf"
   },
   {
    "valor": "10/12/2024",
    "etq": "Día en que la Cámara de Diputados designó al titular del Órgano Interno de Control del INE, por seis años",
    "estado": "oficial",
    "fuente": "Decreto de la Cámara de Diputados, DOF 13-12-2024",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/marjur/marco/Dip_decreto_OIC_INE_13dic24.pdf"
   },
   {
    "valor": "$28,288.0 millones",
    "etq": "Gasto ejercido del INE en 2025, el dinero que su Órgano Interno de Control debe fiscalizar",
    "estado": "oficial",
    "fuente": "SHCP, Cuenta Pública 2025, datos abiertos",
    "url": "https://www.transparenciapresupuestaria.gob.mx/work/models/PTP/DatosAbiertos/BD_Cuenta_Publica/CSV/cuenta_publica_2025_gf_ecd_epe.csv"
   }
  ],
  "cotejo": [
   {
    "dice": "Un periódico logró tener las pruebas para decir lo que estaba pasando en este instituto.",
    "res": "matiz",
    "explica": "Hubo reportajes de prensa, y el INE publicó el 24 de octubre de 2026 que la Auditoría Superior abrió una investigación de oficio. Pero lo que publica un medio es punto de partida: ninguna autoridad ha resuelto todavía que haya falta o delito. Lo que consta y lo que no está en la columna sobre la renuncia de Guadalupe Taddei.",
    "fuente": "INE, Central Electoral, 24-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/24/la-presidencia-del-ine-respalda-la-investigacion-de-la-asf-y-reafirma-su-compromiso-con-el-estado-de-derecho/"
   },
   {
    "dice": "Los consejeros dicen que se necesitan más auditorías y que el Órgano Interno de Control tiene que deslindar responsabilidades.",
    "res": "consta",
    "explica": "El 27 de octubre de 2026 las consejerías anunciaron una transición «basada en la colegialidad, la transparencia y la continuidad» y, según el texto que muestra el buscador, acordaron impulsar a través del Órgano Interno de Control la cooperación con las investigaciones.",
    "fuente": "INE, Central Electoral, 27-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/27/inician-consejerias-electorales-una-transicion-institucional-basada-en-la-colegialidad-la-transparencia-y-la-continuidad-del-ine/"
   },
   {
    "dice": "¿Eso incluye someter a sus oficinas a estas auditorías?",
    "res": "consta",
    "explica": "La ley lo permite: los consejeros son servidores públicos del Instituto (LGIPE, art. 478), el Órgano revisa los recursos de todas las áreas y órganos y puede visitar sus sedes (art. 490), y ningún órgano puede negarse (art. 492). No puede revisar decisiones electorales (art. 478, numeral 2). Por juicio político responden ante el Congreso (Constitución, art. 110).",
    "fuente": "LGIPE, texto vigente (última reforma DOF 02-06-2026), arts. 478, 487, 490 y 492",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGIPE.pdf"
   },
   {
    "dice": "Respuesta de las consejeras y los consejeros a esta pregunta",
    "res": "consta",
    "explica": "En la versión estenográfica oficial del 27 de octubre de 2026, la consejera Blanca Yassahara Cruz García respondió a nombre de las consejerías: «El Órgano Interno de Control audita todo, todas las oficinas de las consejerías, de las representaciones de partido, todas las estructuras están auditadas… estamos abiertos y dispuestos a cualquier tipo de investigación y que se tengan que delimitar las responsabilidades que deban ser», e invitó al personal a presentar las denuncias correspondientes.",
    "fuente": "INE, Central Electoral, versión estenográfica de la conferencia del 27-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/27/version-estenografica-de-la-conferencia-de-prensa-que-ofrecieron-consejeras-y-consejeros-electorales-a-diversos-medios-de-comunicacion-27-de-octubre-de-2026/"
   },
   {
    "dice": "A trabajadores les descuentan de su sueldo para quedarse con el dinero.",
    "res": "no consta",
    "explica": "No hay documento oficial: es lo que, según quien pregunta, le dijeron trabajadores. Una acusación no es una condena. Si ocurre, lo investiga el Órgano Interno de Control (LGIPE, art. 490, inciso l) y, si es delito, la Fiscalía Especializada en Combate a la Corrupción (art. 487).",
    "fuente": "Sin documento oficial",
    "url": ""
   },
   {
    "dice": "Nos han dado las cuentas bancarias del Órgano Interno de Control en donde también les rentan las plazas.",
    "res": "no consta",
    "explica": "Las cuentas no se han publicado ni las ha revisado ninguna autoridad que lo haya informado. El Órgano Interno de Control es justo el señalado, así que su investigación no bastaría: su titular responde por la Ley General de Responsabilidades Administrativas (LGIPE, art. 489) y lo designó la Cámara de Diputados.",
    "fuente": "Sin documento oficial",
    "url": ""
   },
   {
    "dice": "Vocales ejecutivos, distritales y locales; candidatos amenazados o a los que les piden dinero para tener audiencias o para estar en una lista.",
    "res": "no consta",
    "explica": "Sin documento oficial. Según la prensa, se refería a aspirantes a consejerías de los institutos electorales de los estados, que designa el Consejo General del INE (Constitución, art. 116, fr. IV, inciso c, 2o.): de ahí las listas.",
    "fuente": "Sin documento oficial",
    "url": ""
   },
   {
    "dice": "Queremos un INE fuerte y confiable, como hasta hace unos años confiábamos muchos mexicanos en este instituto.",
    "res": "matiz",
    "explica": "La confianza sí bajó: 53.1 % en 2021, 54.7 % en 2023 y 48.1 % en 2025, según el INEGI. El matiz: la encuesta mide «institutos electorales», el INE junto con los de los estados, no el INE solo.",
    "fuente": "INEGI, ENCIG 2025, principales resultados, p. 50",
    "url": "https://www.inegi.org.mx/contenidos/programas/encig/2025/doc/encig2025_principales_resultados.pdf"
   }
  ],
  "sigue": [
   {
    "que": "La respuesta completa de las consejerías en la versión estenográfica del 27 de octubre de 2026",
    "url": "https://centralelectoral.ine.mx/2026/10/27/version-estenografica-de-la-conferencia-de-prensa-que-ofrecieron-consejeras-y-consejeros-electorales-a-diversos-medios-de-comunicacion-27-de-octubre-de-2026/"
   },
   {
    "que": "Los informes semestral y anual del Órgano Interno de Control al Consejo General (LGIPE, art. 489), con lo que investigó y sancionó",
    "url": "https://www.ine.mx/"
   },
   {
    "que": "Cuánto presupuesto y cuánto personal tiene el Órgano Interno de Control del INE en 2026 (lo aprueba el Consejo General, art. 487)",
    "url": "https://www.ine.mx/"
   },
   {
    "que": "Los resultados de la Auditoría Superior sobre las contrataciones del INE",
    "url": "https://www.asf.gob.mx/"
   },
   {
    "que": "El caso que lo originó: la renuncia de Guadalupe Taddei y lo que consta de Cajas Graf",
    "url": "noticias-auditavision.html#col-taddei-renuncia-ine-contratos"
   }
  ],
  "fuentes": [
   {
    "nombre": "INE, Central Electoral: versión estenográfica de la conferencia de prensa de las consejerías (27-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/27/version-estenografica-de-la-conferencia-de-prensa-que-ofrecieron-consejeras-y-consejeros-electorales-a-diversos-medios-de-comunicacion-27-de-octubre-de-2026/"
   },
   {
    "nombre": "INE, Central Electoral: Inician consejerías electorales una transición institucional (27-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/27/inician-consejerias-electorales-una-transicion-institucional-basada-en-la-colegialidad-la-transparencia-y-la-continuidad-del-ine/"
   },
   {
    "nombre": "Ley General de Instituciones y Procedimientos Electorales, texto vigente (última reforma DOF 02-06-2026), arts. 478 a 493",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LGIPE.pdf"
   },
   {
    "nombre": "Constitución Política, texto vigente (última reforma DOF 07-10-2026), arts. 20, 41, 110 y 116",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   },
   {
    "nombre": "Decreto por el que la Cámara de Diputados designa al titular del Órgano Interno de Control del INE (DOF 13-12-2024)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/marjur/marco/Dip_decreto_OIC_INE_13dic24.pdf"
   },
   {
    "nombre": "INEGI, Encuesta Nacional de Calidad e Impacto Gubernamental 2025, principales resultados",
    "url": "https://www.inegi.org.mx/contenidos/programas/encig/2025/doc/encig2025_principales_resultados.pdf"
   },
   {
    "nombre": "INEGI, Encuesta Nacional de Calidad e Impacto Gubernamental 2023, principales resultados",
    "url": "https://www.inegi.org.mx/contenidos/programas/encig/2023/doc/encig2023_principales_resultados.pdf"
   }
  ],
  "actualizado": "28 de octubre de 2026"
 },
 {
  "id": "ine-contratos-desde-cordova",
  "seccion": "Verificado",
  "icono": "🗳️",
  "titulo": "¿Investigarán a Lorenzo Córdova? Lo que pidió la Presidenta sobre los contratos del INE y lo que dijo de la UIF",
  "balazo": "La Presidenta pidió que la Auditoría Superior revise los contratos del INE, según la prensa también los de antes de Guadalupe Taddei. Pedir que se revise un periodo no es acusar a nadie: ninguna autoridad ha señalado a Lorenzo Córdova. Del congelamiento de cuentas de la UIF y su amparo solo consta lo que ella dijo.",
  "circula": {
   "red": "Redes sociales",
   "cuenta": "politicomx",
   "fecha": "27 de octubre de 2026",
   "texto": "¿Investigarán a Lorenzo Córdova? La presidenta Claudia Sheinbaum pidió a la ASF revisar todos los contratos del INE, no solamente los correspondientes a la administración de Guadalupe Taddei, sino también los de periodos anteriores, incluido el de Lorenzo Córdova. Sheinbaum señaló que es necesario conocer desde cuándo operan las empresas contratistas del INE y recordó que la UIF, encabezada entonces por Pablo Gómez, congeló cuentas de algunas de estas compañías, medida que posteriormente fue levantada mediante un amparo."
  },
  "cuerpo": [
   "En su conferencia del 26 de octubre de 2026, cuando le preguntaron por la renuncia de Guadalupe Taddei, la Presidenta pidió una auditoría: «que la Auditoría Superior de la Federación haga su auditoría y señale si es que, en efecto, ella está involucrada o no». Consta en la versión estenográfica que publicó la Presidencia. Ese día habló de la gestión de Taddei; no mencionó a Lorenzo Córdova.",
   "En la misma conferencia le preguntaron por la UIF. Dijo que en 2023 la UIF congeló las cuentas de «este proveedor que ha estado saliendo»: «Cuando estaba Pablo Gómez al frente de la UIF hay un congelamiento de cuentas de uno de los proveedores». Agregó que después un amparo obligó a liberarlas y que otras líneas de investigación «tendrá que informarlo la UIF, en su momento». No dijo el nombre de la empresa ni el mes. Habló de un proveedor, no de «algunas de estas compañías».",
   "Lo de Córdova es del día siguiente. Según Informador, El Imparcial y El Financiero, el 27 de octubre pidió que la revisión no se quede en la gestión de Taddei, que alcance periodos anteriores, incluido el de Lorenzo Córdova Vianello, y que se informe desde cuándo tiene el INE contratos con esos contratistas. Cuando lo consultamos, la Presidencia todavía no publicaba la versión estenográfica de ese día. En cuanto salga, se coteja palabra por palabra.",
   "Un dato que la publicación no dice: Córdova presidió el INE del 3 de abril de 2014 al 3 de abril de 2023, y Taddei entró ese mismo mes. El congelamiento fue «en 2023», según la Presidenta, así que pudo haber sido con cualquiera de los dos. Sin el mes, no se sabe. Pedir que se revisen los contratos de un periodo no es una acusación contra quien lo presidió: ninguna autoridad ha abierto un procedimiento contra Lorenzo Córdova, y toda persona se presume inocente mientras no se declare su responsabilidad (Constitución, art. 20, apartado B, fr. I).",
   "Una nota de método: las notas de prensa no abrieron desde la plataforma; se citan por su medio y su liga, como punto de partida y no como fuente. La versión estenográfica del 26 de octubre se consultó en gob.mx."
  ],
  "dato_curioso": "El congelamiento que mencionó la Presidenta fue en 2023, el año en que el INE cambió de presidencia: Lorenzo Córdova salió el 3 de abril y Guadalupe Taddei entró ese mismo mes. Sin el mes, no se puede saber con cuál de los dos ocurrió.",
  "cifras": [
   {
    "valor": "3/04/2014 – 3/04/2023",
    "etq": "Periodo de Lorenzo Córdova como consejero presidente del INE",
    "estado": "oficial",
    "fuente": "INE, Central Electoral, 31-03-2023",
    "url": "https://centralelectoral.ine.mx/2023/03/31/lorenzo-cordova-adriana-favela-ciro-murayama-y-jose-roberto-ruiz-se-despiden-de-la-herradura-de-la-democracia/"
   },
   {
    "valor": "2023",
    "etq": "Año en que, según la Presidenta, la UIF congeló las cuentas de un proveedor del INE",
    "estado": "oficial",
    "fuente": "Presidencia, versión estenográfica del 26-10-2026",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-26-de-octubre-de-2026"
   }
  ],
  "cotejo": [
   {
    "dice": "La presidenta Claudia Sheinbaum pidió a la ASF revisar los contratos del INE.",
    "res": "consta",
    "explica": "El 26 de octubre de 2026 pidió «que la Auditoría Superior de la Federación haga su auditoría». La ASF ya había abierto una investigación de oficio, según el INE (24-10-2026).",
    "fuente": "Presidencia, versión estenográfica del 26-10-2026",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-26-de-octubre-de-2026"
   },
   {
    "dice": "No solamente los contratos de la administración de Guadalupe Taddei, sino también los de periodos anteriores, incluido el de Lorenzo Córdova.",
    "res": "pendiente",
    "explica": "Lo publican Informador, El Imparcial y El Financiero sobre la conferencia del 27 de octubre de 2026. La versión estenográfica de ese día aún no estaba publicada cuando la consultamos: hasta cotejarla, solo lo dice la prensa.",
    "fuente": "Solo en prensa (Informador, 27-10-2026)",
    "url": "https://www.informador.mx/mexico/claudia-sheinbaum-exige-una-auditoria-muy-amplia-al-ine-pide-revisar-gestiones-de-guadalupe-taddei-y-lorenzo-cordova-20261027-0066.html",
    "quien": "Presidencia de la República: la versión estenográfica de la conferencia del 27 de octubre de 2026 todavía no estaba publicada cuando la consultamos; suele salir después de la conferencia",
    "donde": "https://www.gob.mx/presidencia/es/archivo/articulos"
   },
   {
    "dice": "¿Investigarán a Lorenzo Córdova?",
    "res": "no consta",
    "explica": "Ninguna autoridad ha abierto un procedimiento contra él. Revisar los contratos de su periodo es revisar al INE, no acusarlo: una revisión no es una acusación y una acusación no es una condena (Constitución, art. 20, B, fr. I).",
    "fuente": "Sin documento oficial",
    "url": ""
   },
   {
    "dice": "Sheinbaum señaló que es necesario conocer desde cuándo operan las empresas contratistas del INE.",
    "res": "pendiente",
    "explica": "También es de la conferencia del 27 de octubre y solo lo dice la prensa por ahora. Lo que sí se puede revisar ya son los contratos del INE en la Plataforma Nacional de Transparencia.",
    "fuente": "Solo en prensa (El Imparcial, 27-10-2026)",
    "url": "https://www.elimparcial.com/mexico/2026/10/27/claudia-sheinbaum-pide-investigar-los-contratos-del-ine-durante-la-gestion-de-lorenzo-cordova-tras-la-renuncia-de-guadalupe-taddei-por-presuntas-irregularidades-y-exige-revisar-a-los-proveedores-de-administraciones-anteriores/",
    "quien": "Presidencia de la República: la versión estenográfica de la conferencia del 27 de octubre de 2026 todavía no estaba publicada cuando la consultamos; suele salir después de la conferencia",
    "donde": "https://www.gob.mx/presidencia/es/archivo/articulos"
   },
   {
    "dice": "La UIF, encabezada entonces por Pablo Gómez, congeló cuentas de algunas de estas compañías.",
    "res": "matiz",
    "explica": "La Presidenta lo dijo el 26 de octubre, pero de un solo proveedor y en 2023: «hay un congelamiento de cuentas de uno de los proveedores». No dijo cuál, y la UIF no lo ha publicado.",
    "fuente": "Presidencia, versión estenográfica del 26-10-2026",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-26-de-octubre-de-2026"
   },
   {
    "dice": "La medida fue levantada posteriormente mediante un amparo.",
    "res": "pendiente",
    "explica": "Consta que la Presidenta lo dijo («el amparo hace que se las tengan que liberar»), pero no hay documento del congelamiento ni del amparo: ni qué empresa, ni qué juzgado, ni cuándo. Ella misma dijo que lo demás «tendrá que informarlo la UIF, en su momento».",
    "fuente": "Presidencia, versión estenográfica del 26-10-2026",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-26-de-octubre-de-2026",
    "quien": "La UIF (Hacienda) tiene el expediente del congelamiento y un juzgado federal resolvió el amparo. La UIF guarda reserva de sus investigaciones por ley, así que no se le culpa de no publicarlo; la Presidenta anunció que informará en su momento",
    "donde": "https://www.gob.mx/uif/prensa"
   }
  ],
  "sigue": [
   {
    "que": "La versión estenográfica de la conferencia del 27 de octubre de 2026, para cotejar palabra por palabra lo de Córdova y «desde cuándo»",
    "url": "https://www.gob.mx/presidencia/es/archivo/articulos"
   },
   {
    "que": "Lo que informe la UIF sobre el proveedor cuyas cuentas congeló en 2023 y el amparo que las liberó",
    "url": "https://www.gob.mx/uif/prensa"
   },
   {
    "que": "Los resultados de la Auditoría Superior sobre las contrataciones del INE, y si alcanzan años anteriores a 2023",
    "url": "https://www.asf.gob.mx/"
   },
   {
    "que": "El caso que lo originó: la renuncia de Guadalupe Taddei y lo que consta de Cajas Graf",
    "url": "noticias-auditavision.html#col-taddei-renuncia-ine-contratos"
   }
  ],
  "fuentes": [
   {
    "nombre": "Presidencia de la República: versión estenográfica de la conferencia de prensa del 26 de octubre de 2026",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-26-de-octubre-de-2026"
   },
   {
    "nombre": "INE, Central Electoral: Lorenzo Córdova, Adriana Favela, Ciro Murayama y José Roberto Ruiz se despiden de la herradura de la democracia (31-03-2023)",
    "url": "https://centralelectoral.ine.mx/2023/03/31/lorenzo-cordova-adriana-favela-ciro-murayama-y-jose-roberto-ruiz-se-despiden-de-la-herradura-de-la-democracia/"
   },
   {
    "nombre": "INE, Central Electoral: La Presidencia del INE respalda la investigación de la ASF (24-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/24/la-presidencia-del-ine-respalda-la-investigacion-de-la-asf-y-reafirma-su-compromiso-con-el-estado-de-derecho/"
   },
   {
    "nombre": "Punto de partida, no fuente: Informador (27-10-2026)",
    "url": "https://www.informador.mx/mexico/claudia-sheinbaum-exige-una-auditoria-muy-amplia-al-ine-pide-revisar-gestiones-de-guadalupe-taddei-y-lorenzo-cordova-20261027-0066.html"
   },
   {
    "nombre": "Punto de partida, no fuente: El Imparcial (27-10-2026)",
    "url": "https://www.elimparcial.com/mexico/2026/10/27/claudia-sheinbaum-pide-investigar-los-contratos-del-ine-durante-la-gestion-de-lorenzo-cordova-tras-la-renuncia-de-guadalupe-taddei-por-presuntas-irregularidades-y-exige-revisar-a-los-proveedores-de-administraciones-anteriores/"
   },
   {
    "nombre": "Punto de partida, no fuente: El Financiero (27-10-2026)",
    "url": "https://www.elfinanciero.com.mx/nacional/2026/10/27/claudia-sheinbaum-mananera-temas-hoy-27-de-octubre-de-2026-en-vivo/"
   }
  ],
  "actualizado": "27 de octubre de 2026"
 },
 {
  "id": "guaymas-comodato-amigo-gnl",
  "seccion": "Verificado",
  "icono": "🚢",
  "titulo": "Guaymas, 54 hectáreas y el gas de Texas: lo que consta del proyecto AMIGO",
  "balazo": "Circula que el Gobierno de Sonora prestó gratis 54 hectáreas a una empresa para licuar gas y mandarlo a Asia. La Secretaría de Energía habla de 41.7 hectáreas, el contrato no está publicado y la obra está detenida por amparos.",
  "circula": {
   "red": "Redes sociales y tribuna del Congreso de Sonora",
   "cuenta": "Publicación en redes y discurso en tribuna (la transcripción no dice quién habla)",
   "fecha": "Octubre de 2026",
   "texto": "El Gobierno del Estado le entregó a una empresa privada un contrato de comodato (el uso 100 % gratuito) de 54 hectáreas de suelo público, terrenos costeros del Parque Industrial Pesquero «Rodolfo Sánchez Taboada», en Guaymas, para procesar gas que viene de Texas y mandarlo a Asia. Las ganancias se van fuera y a Sonora le dejan la basura. En tribuna se agregó: los buques desorientarán a las ballenas, un derrame dejaría sin trabajo a pescadores, se pidió información de más de 100 millones de pesos del Puente Colorado sin respuesta, y se borró la información de la megafarmacia. «Que la verdad sea incómoda no la vuelve falsa»."
  },
  "cuerpo": [
   "El proyecto se llama AMIGO (American Mexican Integrated Gas Operations): una planta para licuar gas natural en Guaymas. Así lo nombra el Congreso de Sonora en su Gaceta, y la Presidencia lo llama «Proyecto LNG Amigo».",
   "Del lado de Estados Unidos sí hay un documento oficial. La Orden 4629 del Departamento de Energía (DOE), del 8 de diciembre de 2020, expediente 20-31-LNG, autoriza a Epcilon LNG LLC, la empresa del proyecto, a exportar gas natural a México para licuarlo y a reexportarlo ya como gas natural licuado desde México, por 20 años, a países con y sin tratado de libre comercio con EE. UU.: hasta 395 mil millones de pies cúbicos al año. La orden le exige empezar a reexportar a más tardar el 8 de diciembre de 2027. La empresa pidió en diciembre de 2025 moverlo dos años, al 8 de diciembre de 2029; en julio de 2026 seguía mandando información para esa solicitud, y no encontramos que el DOE la haya resuelto.",
   "En la conferencia del 21 de octubre de 2026, la Secretaría de Energía lo ubicó en el Parque Industrial Pesquero «General Rodolfo Sánchez Taboada», un área ya ocupada por la industria, el cabotaje y la pesca, con 41.7 hectáreas, el 0.005 % del territorio del municipio. Habló de un máximo de 5 buques al mes (60 al año), el 4 % de las embarcaciones que ya cruzan la zona, y de almacenamiento para 290 mil metros cúbicos de gas. La Presidenta dijo que parte del gas vendría de Texas, que una porción se exportaría y otra se quedaría en el mercado interno, y que hay un amparo que impide avanzar mientras se revisan otra vez los impactos ambientales: «no vamos a cometer una irresponsabilidad».",
   "El 16 de octubre, la Presidenta había dicho que «no hay ningún daño ambiental», que se hizo el estudio de impacto ambiental, que el sitio no está en el ecosistema de la vaquita marina y que la obra «se paró» por los amparos.",
   "Lo que no consta en ningún documento oficial que pudimos abrir es el contrato de comodato. Lo reportó la prensa (N+ Focus), con fecha del 30 de septiembre de 2022 y la Comisión Estatal de Bienes y Concesiones como firmante; según esa misma prensa, el Gobierno del Estado, que encabeza Alfonso Durazo, lo ha negado o lo da por «sin efectos». Un contrato así es información que debe publicarse (Ley General de Transparencia, obligaciones sobre contratos, concesiones y permisos), y no lo encontramos publicado.",
   "El Congreso ya lo había tocado: el 12 de febrero de 2026, diputados del PAN y de MC presentaron un exhorto a la ASEA, al INECC, a la Semarnat, a Turismo, al IMIPAS y al INPI para revisar el impacto ambiental de los tres proyectos de gas del Golfo de California (Saguaro, AMIGO y Vista Pacífico). No se aprobó como urgente y se turnó a comisión. Las demás afirmaciones del discurso (Puente Colorado, megafarmacia) no tienen todavía un documento oficial que podamos citar."
  ],
  "dato_curioso": "La Secretaría de Energía comparó los 60 buques al año con el tráfico que ya existe: serían el 4 % de las embarcaciones de la zona. Cuántas ballenas cruzan esa ruta y en qué meses no lo dice la conferencia; está en el estudio de impacto ambiental, que es justo lo que se litiga.",
  "cifras": [
   {
    "valor": "41.7 ha",
    "etq": "Superficie del proyecto según la Secretaría de Energía (0.005 % del municipio de Guaymas)",
    "estado": "oficial",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "valor": "60 buques al año",
    "etq": "Máximo de buques metaneros (5 al mes), el 4 % del tránsito actual de la zona",
    "estado": "oficial",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "valor": "290 mil m³",
    "etq": "Capacidad de almacenamiento de gas que presentó la Secretaría de Energía",
    "estado": "oficial",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "valor": "395 mil millones de pies³ al año",
    "etq": "Gas natural de EE. UU. que la Orden 4629 del DOE autoriza exportar a México para licuarlo y reexportarlo (20 años)",
    "estado": "oficial",
    "fuente": "Departamento de Energía de EE. UU., Orden DOE/FE 4629 (08-12-2020), expediente 20-31-LNG",
    "url": "https://www.energy.gov/sites/prod/files/2020/12/f81/ord4629.pdf"
   },
   {
    "valor": "12.3 ha",
    "etq": "Diferencia entre las 54 hectáreas que circulan y las 41.7 de la Secretaría de Energía (54 − 41.7)",
    "estado": "derivado",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   }
  ],
  "cotejo": [
   {
    "dice": "El Gobierno del Estado le entregó a una empresa privada un contrato de comodato, de uso gratuito.",
    "res": "pendiente",
    "explica": "El contrato no está en ningún documento oficial que pudimos abrir. Lo reporta la prensa (N+ Focus: firmado el 30-09-2022 por la Comisión Estatal de Bienes y Concesiones) y, según la prensa, el Gobierno de Sonora lo niega. Los contratos y concesiones sobre bienes públicos deben publicarse por ley de transparencia.",
    "fuente": "Plataforma Nacional de Transparencia",
    "url": "https://www.plataformadetransparencia.org.mx/",
    "quien": "Gobierno de Sonora (Comisión Estatal de Bienes y Concesiones): no ha transparentado el contrato ni su estado jurídico, que también le pidieron diputados del Congreso local",
    "donde": "https://www.plataformadetransparencia.org.mx/"
   },
   {
    "dice": "Son 54 hectáreas de suelo público.",
    "res": "matiz",
    "explica": "La Secretaría de Energía dio otra cifra: 41.7 hectáreas, 12.3 menos (derivado: 54 − 41.7). Las 54 hectáreas vienen de la prensa y, según la prensa, de los reportes de la empresa ante el Departamento de Energía de EE. UU., que no pudimos abrir.",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "dice": "Son terrenos costeros del Parque Industrial Pesquero «Rodolfo Sánchez Taboada», en Guaymas.",
    "res": "consta",
    "explica": "La Secretaría de Energía lo ubicó ahí, en un área ya ocupada por la industria, el cabotaje y la pesca.",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "dice": "El negocio es procesar gas que viene de Texas para mandarlo a Asia; el gas ni siquiera se queda aquí.",
    "res": "matiz",
    "explica": "La Presidenta dijo que parte del gas vendría de Texas, que una porción se exportaría y otra iría al mercado interno. En esa conferencia no se nombró a Asia como destino. La Orden 4629 del Departamento de Energía de EE. UU. sí confirma que el gas sale de Estados Unidos y que el permiso es para licuarlo en México y reexportarlo a países con y sin tratado de libre comercio con EE. UU.",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "dice": "La Presidenta habló de soberanía energética y de si tenemos o no suficiente gas.",
    "res": "consta",
    "explica": "Lo justificó por el almacenamiento: dijo que México tiene alrededor de tres días de capacidad.",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "dice": "Las ganancias se van fuera y a Sonora solo le dejan la basura y la contaminación.",
    "res": "no consta",
    "explica": "Es una valoración. Ningún documento oficial que pudimos abrir dice cuánto pagaría el proyecto en impuestos y derechos, ni cuánto dejaría en Sonora; la conferencia de la Secretaría de Energía no dio esas cifras.",
    "fuente": "Presidencia, versión estenográfica del 21-10-2026 (Secretaría de Energía)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "dice": "Los buques grandes desorientarán a las ballenas, y un derrame dejaría sin trabajo a pescadores.",
    "res": "matiz",
    "explica": "El Gobierno federal dice lo contrario: «no hay ningún daño ambiental», hasta 60 buques al año con ruta definida. Pero la obra está detenida por amparos y la propia Presidenta dijo que se revisan otra vez los impactos. El riesgo no está probado ni descartado: se decide en el estudio de impacto ambiental, que se litiga.",
    "fuente": "Presidencia, versión estenográfica del 16-10-2026",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-16-de-octubre-de-2026"
   },
   {
    "dice": "El proyecto ya tiene su autorización de impacto ambiental.",
    "res": "pendiente",
    "explica": "La Presidenta dijo que se hizo el estudio; la prensa reporta fechas y versiones distintas sobre la autorización de la ASEA, y hay suspensiones judiciales. El resolutivo no lo pudimos abrir: falta de la plataforma.",
    "fuente": "Agencia de Seguridad, Energía y Ambiente (ASEA)",
    "url": "https://www.gob.mx/asea",
    "quien": "Falta de la plataforma: el expediente de impacto ambiental está en la ASEA y aún no lo integramos",
    "donde": "https://www.gob.mx/asea"
   },
   {
    "dice": "Pedimos información sobre más de 100 millones de pesos gastados en el Puente Colorado y no han contestado.",
    "res": "no consta",
    "explica": "No encontramos el monto ni las solicitudes en un documento oficial. El puente está en San Luis Río Colorado; según la prensa, la renovación de su concesión la revisa la SICT.",
    "fuente": "Plataforma Nacional de Transparencia",
    "url": "https://www.plataformadetransparencia.org.mx/"
   },
   {
    "dice": "Ya borraron toda la información de la megafarmacia, y este gobierno ha reservado mucha información.",
    "res": "no consta",
    "explica": "Son afirmaciones generales que no pudimos cotejar con un índice de información reservada ni con una página retirada.",
    "fuente": "Plataforma Nacional de Transparencia",
    "url": "https://www.plataformadetransparencia.org.mx/"
   }
  ],
  "sigue": [
   {
    "que": "Pedir el contrato de comodato y su estado jurídico a la Comisión Estatal de Bienes y Concesiones de Sonora",
    "url": "https://www.plataformadetransparencia.org.mx/"
   },
   {
    "que": "El dictamen del exhorto del 12-02-2026 sobre los tres proyectos de gas, turnado a comisión en el Congreso de Sonora",
    "url": "https://congresoson.gob.mx/"
   },
   {
    "que": "El resolutivo de impacto ambiental y lo que diga la ASEA en la nueva revisión",
    "url": "https://www.gob.mx/asea"
   },
   {
    "que": "La resolución de los amparos que detienen la obra",
    "url": "https://www.pjf.gob.mx/"
   },
   {
    "que": "Lo que resuelva el Departamento de Energía de EE. UU. sobre la prórroga al 08-12-2029 (expediente 20-31-LNG)",
    "url": "https://public-inspection.federalregister.gov/2025-23764.pdf"
   },
   {
    "que": "Cuánto pagaría el proyecto en impuestos y derechos, y cuánto se queda en Sonora: no lo ha presentado la Secretaría de Energía",
    "url": "https://www.gob.mx/sener"
   },
   {
    "que": "La ficha del caso en Crisis ambientales (Costo Ambiental), con el presupuesto de la ASEA en el Auditor ambiental",
    "url": "herramienta-ambiente-crisis.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "Departamento de Energía de EE. UU.: Orden DOE/FE 4629, del 8 de diciembre de 2020, expediente 20-31-LNG (Epcilon LNG LLC, exportación de gas a México y reexportación como gas natural licuado)",
    "url": "https://www.energy.gov/sites/prod/files/2020/12/f81/ord4629.pdf"
   },
   {
    "nombre": "Federal Register: aviso de la solicitud de Epcilon LNG para prorrogar al 08-12-2029 el inicio de la reexportación (documento 2025-23764)",
    "url": "https://public-inspection.federalregister.gov/2025-23764.pdf"
   },
   {
    "nombre": "Presidencia: versión estenográfica de la conferencia del 21 de octubre de 2026 (Secretaría de Energía, proyecto en Guaymas)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-21-de-octubre-de-2026"
   },
   {
    "nombre": "Presidencia: versión estenográfica de la conferencia del 16 de octubre de 2026 (amparo e impacto ambiental)",
    "url": "https://www.gob.mx/presidencia/es/articulos/version-estenografica-conferencia-de-prensa-de-la-presidenta-claudia-sheinbaum-pardo-del-16-de-octubre-de-2026"
   },
   {
    "nombre": "Congreso del Estado de Sonora: Gaceta Parlamentaria No. 2104, acta de la sesión del 12 de febrero de 2026 (exhorto sobre los proyectos Saguaro, AMIGO y Vista Pacífico)",
    "url": "https://gestion.api.congresoson.gob.mx/publico/descarga?uuid=f8cf663d-4257-4f5d-8b08-b05b80a83e72"
   }
  ],
  "actualizado": "26 de octubre de 2026"
 },
 {
  "id": "salud-ventiladores-y-medicinas",
  "seccion": "Verificado",
  "icono": "💊",
  "titulo": "Medicinas y ventiladores del IMSS: lo que consta del robo, de los ventiladores de 2020 y de los contratos que circulan",
  "balazo": "Los ventiladores que el IMSS compró en Hidalgo en 2020 no cumplieron el contrato, se devolvieron sin pagarse y la empresa quedó inhabilitada 27 meses, según el IMSS y el Diario Oficial. Los 800 millones en medicinas que se atribuyen a Amílcar Olán todavía no tienen un contrato oficial detrás.",
  "circula": {
   "red": "Transcripción de un video",
   "cuenta": "Comentario en redes (autor no indicado)",
   "fecha": "Octubre de 2026",
   "texto": "Cuando hablan del robo de medicamentos en los almacenes y las farmacias de los hospitales, me da la sensación de que el gobierno le quiere echar la culpa al personal del IMSS (…). En 2020, a una empresa de un hijo de Bartlett le asignaron mediante adjudicación directa un contrato de 31 millones de pesos para comprar ventiladores respiratorios que ni siquiera cumplían con las especificaciones técnicas. Amílcar Olán (…) tiene contratos de adjudicación directa de medicamentos a sobreprecio por más de 800 millones de pesos en IMSS-Bienestar de Tabasco y Quintana Roo y en el IMSS."
  },
  "cuerpo": [
   "Los ventiladores. El 4 de mayo de 2020 la Secretaría de la Función Pública informó que, desde el 1 de mayo, su Órgano Interno de Control en el IMSS investigaba la compra de ventiladores de la delegación de Hidalgo; después habló de 20 equipos. El 13 de mayo el IMSS informó que, tras la revisión técnica, los equipos «no reúnen los requerimientos y características técnicas-funcionales acordadas en el contrato», que el 8 de mayo levantó el acta para devolverlos al proveedor y que «al momento no se ha erogado ningún recurso por este contrato».",
   "La sanción. El 6 de julio de 2020 el Diario Oficial publicó la circular 11/2020 de la Función Pública: dependencias, entidades, estados y municipios debían abstenerse de contratar con Cyber Robotic Solutions, S.A. de C.V. durante 27 meses (expediente SAN/032/2020, resolución del 2 de julio de 2020), plazo que se alarga si la empresa no paga la multa. La circular no dice el monto de la multa ni menciona al IMSS. La empresa impugnó la sanción ante el Tribunal Federal de Justicia Administrativa, y el Diario Oficial publicó después una medida cautelar.",
   "Lo que no dicen esos documentos: que el contrato fuera por 31 millones de pesos, que se diera por adjudicación directa y que la empresa sea de un hijo de Manuel Bartlett. Eso viene de la investigación periodística de 2020; la circular solo nombra a la empresa.",
   "Los contratos de medicinas. Lo que se dice de Amílcar Olán y de las compras de medicinas a sobreprecio viene de Latinus y de otros medios. La plataforma ya lo había buscado y no encontró un contrato, un informe de la Auditoría Superior ni una resolución que lo nombre: está en «Lo que dejamos fuera y por qué». La cifra nueva de más de 800 millones de pesos tampoco tiene un contrato que la sostenga. Los contratos del IMSS y de IMSS-Bienestar son públicos en ComprasMX; cuando los integremos, esta columna se actualiza.",
   "El robo hormiga. No encontramos un documento oficial reciente en el que el gobierno atribuya el desabasto al robo del personal. Lo que sí hay es un comunicado del IMSS de mayo de 2019 que denunció el robo de medicamentos controlados de una farmacia y aseguró que el abasto estaba garantizado."
  ],
  "dato_curioso": "El IMSS nunca pagó esos ventiladores: los devolvió el 8 de mayo de 2020. Aun así, la empresa quedó inhabilitada, porque la sanción castiga lo que se ofreció y no cumplió, no solo el dinero que salió.",
  "cifras": [
   {
    "valor": "20",
    "etq": "Ventiladores de la compra del IMSS en Hidalgo que investigó la Función Pública",
    "estado": "oficial",
    "fuente": "SFP, comunicado sobre los procedimientos sancionatorios (2020)",
    "url": "https://www.gob.mx/sfp/articulos/funcion-publica-avanza-con-los-procedimientos-sancionatorios-por-la-compra-de-20-ventiladores-del-imss-en-hidalgo-242591"
   },
   {
    "valor": "$0",
    "etq": "Lo que el IMSS había pagado por ese contrato al devolver los equipos",
    "estado": "oficial",
    "fuente": "IMSS, comunicado del 13-05-2020",
    "url": "https://www.gob.mx/imss/prensa/respecto-a-la-informacion-sobre-la-compra-de-ventiladores-por-el-organo-de-operacion-administrativa-desconcentrada-hidalgo-el-imss-informa"
   },
   {
    "valor": "27 meses",
    "etq": "Inhabilitación de Cyber Robotic Solutions para contratar con el gobierno (circular 11/2020)",
    "estado": "oficial",
    "fuente": "DOF, 06-07-2020",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5596199&fecha=06/07/2020"
   }
  ],
  "cotejo": [
   {
    "dice": "El gobierno le quiere echar la culpa del desabasto al robo hormiga del personal del IMSS.",
    "res": "no consta",
    "explica": "Es una impresión de quien habla. No encontramos un documento oficial reciente que culpe del desabasto al personal. El IMSS sí denunció en 2019 el robo de medicamentos controlados en una farmacia y dijo que el abasto estaba garantizado.",
    "fuente": "IMSS, comunicado 106 (mayo de 2019)",
    "url": "https://www.gob.mx/imss/prensa/com-106-imss-denuncia-robo-de-medicamentos-controlados"
   },
   {
    "dice": "En 2020 le asignaron a una empresa de un hijo de Bartlett, por adjudicación directa, un contrato de 31 millones de pesos para ventiladores.",
    "res": "matiz",
    "explica": "Consta que el IMSS en Hidalgo compró ventiladores, que no los pagó y que la Función Pública inhabilitó a Cyber Robotic Solutions. El monto de 31 millones, la adjudicación directa y quién es el dueño solo están en la prensa.",
    "fuente": "DOF, circular 11/2020 (06-07-2020)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5596199&fecha=06/07/2020"
   },
   {
    "dice": "Los ventiladores ni siquiera cumplían las especificaciones técnicas.",
    "res": "consta",
    "explica": "El IMSS lo dijo: no reunían los requerimientos y características técnico-funcionales del contrato, y los devolvió.",
    "fuente": "IMSS, comunicado del 13-05-2020",
    "url": "https://www.gob.mx/imss/prensa/respecto-a-la-informacion-sobre-la-compra-de-ventiladores-por-el-organo-de-operacion-administrativa-desconcentrada-hidalgo-el-imss-informa"
   },
   {
    "dice": "Amílcar Olán tiene contratos de adjudicación directa de medicinas a sobreprecio por más de 800 millones de pesos en IMSS-Bienestar de Tabasco y Quintana Roo y en el IMSS.",
    "res": "pendiente",
    "explica": "Es la suma de un medio. Los contratos de 2025 y 2026 del IMSS y de IMSS-Bienestar ya están en Contratos públicos, pero ningún documento oficial dice qué empresas serían de Olán, y sin eso no se le puede atribuir un monto. Los de 2023 y 2024 están en el CompraNet histórico, que aún no integramos.",
    "fuente": "ComprasMX, Datos Abiertos",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos",
    "quien": "Falta de la plataforma: los contratos de 2023 y 2024 del CompraNet histórico aún no los integramos, y ningún documento oficial abierto liga a Olán con una empresa contratista",
    "donde": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "dice": "Es amigo de Andy López Beltrán y socio de una marca de camisas de moda.",
    "res": "no consta",
    "explica": "Solo está en la prensa y en redes; ningún documento oficial lo dice. Una amistad o una sociedad privada no es, por sí sola, un delito.",
    "fuente": "Solo en prensa",
    "url": ""
   }
  ],
  "sigue": [
   {
    "que": "Los contratos del IMSS en ComprasMX (2025 y 2026), ya integrados: sus proveedores mayores y cuánto fue por adjudicación directa",
    "url": "contratos-publicos.html?i=050GYR"
   },
   {
    "que": "Integrar los contratos de 2023 y 2024 del CompraNet histórico y cotejar los que se atribuyen a empresas ligadas a Olán, cuando un documento oficial las nombre",
    "url": "https://comprasmx.buengobierno.gob.mx/datos-abiertos"
   },
   {
    "que": "Buscar la sentencia del Tribunal Federal de Justicia Administrativa sobre la sanción a Cyber Robotic Solutions",
    "url": "https://www.tfja.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "IMSS: Respecto a la compra de ventiladores por el Órgano de Operación Administrativa Desconcentrada Hidalgo (13-05-2020)",
    "url": "https://www.gob.mx/imss/prensa/respecto-a-la-informacion-sobre-la-compra-de-ventiladores-por-el-organo-de-operacion-administrativa-desconcentrada-hidalgo-el-imss-informa"
   },
   {
    "nombre": "SFP: Función Pública investiga desde el 1 de mayo la adquisición de ventiladores en el IMSS (04-05-2020)",
    "url": "https://www.gob.mx/sfp/prensa/funcion-publica-investiga-desde-el-1-de-mayo-adquisicion-de-ventiladores-en-el-imss-secretaria-sandoval-ballesteros"
   },
   {
    "nombre": "SFP: Avanzan los procedimientos sancionatorios por la compra de 20 ventiladores del IMSS en Hidalgo (2020)",
    "url": "https://www.gob.mx/sfp/articulos/funcion-publica-avanza-con-los-procedimientos-sancionatorios-por-la-compra-de-20-ventiladores-del-imss-en-hidalgo-242591"
   },
   {
    "nombre": "DOF: Circular 11/2020 sobre Cyber Robotic Solutions, S.A. de C.V. (06-07-2020)",
    "url": "https://dof.gob.mx/nota_detalle.php?codigo=5596199&fecha=06/07/2020"
   },
   {
    "nombre": "IMSS, comunicado 106: IMSS denuncia robo de medicamentos controlados (mayo de 2019)",
    "url": "https://www.gob.mx/imss/prensa/com-106-imss-denuncia-robo-de-medicamentos-controlados"
   }
  ],
  "actualizado": "26 de octubre de 2026"
 },
 {
  "id": "taddei-renuncia-ine-contratos",
  "seccion": "Verificado",
  "icono": "🗳️",
  "titulo": "La renuncia de Guadalupe Taddei al INE: lo que consta en documentos y lo que solo dice la prensa",
  "balazo": "El INE publicó que su consejera presidenta entregaría su renuncia el 26 de octubre y que respalda la investigación de la Auditoría Superior. El video, los montos y las frases que circulan vienen de medios y aún no tienen documento oficial.",
  "circula": {
   "red": "Redes sociales",
   "cuenta": "Publicación que resume un reportaje de Latinus",
   "fecha": "25 y 26 de octubre de 2026",
   "texto": "Renuncia la presidenta del INE tras salir un video de su hijo brindando en París con un contratista, apoderado de Cajas Graf, proveedora de material electoral del instituto. Latinus suma al menos 245 millones de pesos en contratos para Cajas Graf bajo Taddei en Sonora y en el INE. La ASF abrió una investigación al instituto y a sus proveedores. Taddei habría dicho «No me voy» y al día siguiente anunció su renuncia ante la Cámara de Diputados."
  },
  "cuerpo": [
   "El 25 de octubre de 2026, en un mensaje publicado en Central Electoral, el sitio oficial del INE, Guadalupe Taddei Zavala anunció que el 26 de octubre presentaría ante la Cámara de Diputados su renuncia como consejera presidenta, cargo que ocupaba desde abril de 2023. Según ese mensaje, lo hace para proteger al Instituto, y la decisión no releva a nadie del deber de esclarecer los hechos que deban investigarse.",
   "Un día antes, el 24 de octubre, la Presidencia del INE publicó que respalda la investigación que la Auditoría Superior de la Federación abrió de oficio, que colaborará con ella, que ya envió los antecedentes a su Órgano Interno de Control y que abrirá un micrositio con las contrataciones, sus montos, sus proveedores y sus documentos. El 22 de octubre, en el Consejo General, un partido le pidió separarse del cargo mientras se investigaban las contrataciones señaladas por la prensa; consta en la versión estenográfica de esa sesión.",
   "Lo que todavía no tiene documento oficial: el video de París, quién lo grabó, quién pagó el viaje, la frase «No me voy» y la suma de 245 millones de pesos en contratos. Todo eso viene de Latinus y de otros medios. Tampoco encontramos el comunicado de la propia Auditoría Superior: según los medios, lo dio a conocer el 23 de octubre, pero no lo localizamos en asf.gob.mx. El único documento del INE que nombra a Cajas Graf que pudimos consultar es el fallo de la licitación LP-INE-001/2025, de febrero de 2025, para urnas y mamparas de la elección judicial: ahí Cajas Graf, en participación conjunta con TOL Producciones, no cumplió las especificaciones técnicas. Ese fallo no dice si la empresa ganó otros contratos.",
   "Una nota de método: las páginas del INE no abrieron desde la plataforma; sus textos se tomaron de los comunicados de Central Electoral tal como los muestra el buscador. Ninguna autoridad ha resuelto que haya delito o falta administrativa: una investigación abierta no es una conclusión."
  ],
  "dato_curioso": "El único documento del INE que encontramos con el nombre de Cajas Graf la deja fuera: en febrero de 2025 su propuesta para urnas y mamparas de la elección judicial no cumplió las especificaciones técnicas.",
  "cifras": [
   {
    "valor": "26/10/2026",
    "etq": "Día en que anunció que entregaría su renuncia ante la Cámara de Diputados",
    "estado": "oficial",
    "fuente": "INE, Central Electoral, mensaje del 25-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/25/mensaje-de-la-consejera-presidenta-del-instituto-nacional-electoral-guadalupe-taddei-zavala/"
   },
   {
    "valor": "Abril de 2023",
    "etq": "Inicio de su encargo como consejera presidenta",
    "estado": "oficial",
    "fuente": "INE, Central Electoral, mensaje del 25-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/25/mensaje-de-la-consejera-presidenta-del-instituto-nacional-electoral-guadalupe-taddei-zavala/"
   }
  ],
  "cotejo": [
   {
    "dice": "Renuncia la presidenta del INE y entrega su renuncia el lunes ante la Cámara de Diputados.",
    "res": "consta",
    "explica": "El INE publicó su mensaje del 25 de octubre de 2026: presentaría su renuncia el 26 de octubre ante la Cámara de Diputados. La aceptación de la Cámara aún no la vimos en un documento.",
    "fuente": "INE, Central Electoral, 25-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/25/mensaje-de-la-consejera-presidenta-del-instituto-nacional-electoral-guadalupe-taddei-zavala/"
   },
   {
    "dice": "La Auditoría Superior de la Federación abrió una investigación al instituto y sus proveedores.",
    "res": "matiz",
    "explica": "El INE lo confirma: el 24 de octubre publicó que respalda la investigación que la ASF abrió de oficio. Según la prensa, la ASF lo anunció el 23 de octubre de 2026 y alcanza al INE, a los institutos electorales locales y a sus proveedores. El comunicado de la ASF, con su alcance exacto, no lo localizamos en asf.gob.mx: falta de la plataforma.",
    "fuente": "INE, Central Electoral, 24-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/24/la-presidencia-del-ine-respalda-la-investigacion-de-la-asf-y-reafirma-su-compromiso-con-el-estado-de-derecho/"
   },
   {
    "dice": "Cajas Graf es proveedora de material electoral del INE.",
    "res": "matiz",
    "explica": "Consta que participó en la licitación LP-INE-001/2025 (urnas y mamparas de la elección judicial) y que no cumplió las especificaciones técnicas. Que el INE le haya pagado otros contratos solo lo dice la prensa: el contrato no lo pudimos abrir.",
    "fuente": "INE, fallo de la licitación LP-INE-001/2025 (06-02-2025)",
    "url": "https://ine.mx/wp-content/uploads/2025/02/lp-ine-001-2025-fallo.pdf"
   },
   {
    "dice": "Latinus suma al menos 245 millones de pesos en contratos para Cajas Graf bajo Taddei en Sonora y en el INE.",
    "res": "pendiente",
    "explica": "Es la suma de un medio. Para sostenerla hacen falta los contratos firmados por el INE y por el Instituto Estatal Electoral de Sonora, que no pudimos abrir: falta de la plataforma. Otros medios dan cifras distintas. Una nota de método: en los contratos de ComprasMX 2025 y 2026 que integra la plataforma (215,121 contratos de 1,078 instituciones) no aparece Cajas Graf, pero tampoco el INE, que es autónomo y no contrata por ComprasMX. Que no aparezca ahí no prueba nada: los contratos hay que pedirlos al INE y al IEE Sonora.",
    "fuente": "Plataforma Nacional de Transparencia",
    "url": "https://www.plataformadetransparencia.org.mx/",
    "quien": "Falta de la plataforma: los contratos del INE y del IEE Sonora son públicos y aún no los integramos",
    "donde": "https://www.plataformadetransparencia.org.mx/"
   },
   {
    "dice": "Un video muestra al hijo de Taddei brindando en París con el apoderado de Cajas Graf («París a tus pies, chamaquito»), y lo grabó el propio empresario.",
    "res": "no consta",
    "explica": "Es un video difundido por Latinus. No hay documento oficial sobre su contenido, su autoría ni quién pagó el viaje, y un video por sí solo no prueba un acto de corrupción. No lo afirmamos ni lo negamos.",
    "fuente": "Solo en prensa (Latinus)",
    "url": ""
   },
   {
    "dice": "Un día antes, Taddei dijo a los consejeros «No me voy» y llamó «golpeteo político» a los señalamientos.",
    "res": "no consta",
    "explica": "Solo aparece en prensa. Lo que sí consta es que el 22 de octubre, en el Consejo General, un partido le pidió separarse del cargo mientras se investigaba.",
    "fuente": "INE, versión estenográfica del Consejo General, 22-10-2026",
    "url": "https://centralelectoral.ine.mx/2026/10/22/version-estenografica-de-la-sesion-extraordinaria-del-consejo-general-del-ine-22-de-octubre-de-2026"
   }
  ],
  "sigue": [
   {
    "que": "Resultados de la investigación de la Auditoría Superior sobre las contrataciones del INE y de los institutos locales",
    "url": "https://www.asf.gob.mx/"
   },
   {
    "que": "Micrositio del INE con sus contrataciones, montos, proveedores y documentos, anunciado el 24-10-2026",
    "url": "https://www.ine.mx/"
   },
   {
    "que": "Quién ocupa la presidencia del INE y cómo la nombra la Cámara de Diputados",
    "url": "https://www.diputados.gob.mx/"
   },
   {
    "que": "La revisión que pidió la Presidenta de los contratos de periodos anteriores, incluido el de Lorenzo Córdova, y lo que dijo del congelamiento de cuentas de la UIF (27-10-2026)",
    "url": "noticias-auditavision.html#col-ine-contratos-desde-cordova"
   }
  ],
  "fuentes": [
   {
    "nombre": "INE, Central Electoral: Mensaje de la Consejera Presidenta, Guadalupe Taddei Zavala (25-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/25/mensaje-de-la-consejera-presidenta-del-instituto-nacional-electoral-guadalupe-taddei-zavala/"
   },
   {
    "nombre": "INE, Central Electoral: La Presidencia del INE respalda la investigación de la ASF (24-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/24/la-presidencia-del-ine-respalda-la-investigacion-de-la-asf-y-reafirma-su-compromiso-con-el-estado-de-derecho/"
   },
   {
    "nombre": "INE, versión estenográfica de la sesión extraordinaria del Consejo General (22-10-2026)",
    "url": "https://centralelectoral.ine.mx/2026/10/22/version-estenografica-de-la-sesion-extraordinaria-del-consejo-general-del-ine-22-de-octubre-de-2026"
   },
   {
    "nombre": "INE, Dirección Ejecutiva de Administración: fallo de la licitación LP-INE-001/2025 (06-02-2025)",
    "url": "https://ine.mx/wp-content/uploads/2025/02/lp-ine-001-2025-fallo.pdf"
   }
  ],
  "actualizado": "27 de octubre de 2026"
 },
 {
  "id": "lif-2027-deuda-y-multas",
  "seccion": "Verificado",
  "icono": "🧾",
  "titulo": "Ley de Ingresos 2027: el techo de deuda y el perdón de multas, en sus documentos",
  "balazo": "La Cámara de Diputados la aprobó el 15 de octubre con un techo de deuda interna de 1.7 billones de pesos y con un cambio para que las grandes empresas también paguen sus adeudos sin multas ni recargos. El 28 de octubre el pleno del Senado la aprobó sin cambios (75 a 34) y la envió al Ejecutivo.",
  "circula": {
   "red": "Instagram",
   "cuenta": "@pajaropolitico (Animal Político)",
   "fecha": "Octubre de 2026",
   "texto": "Morena y aliados aprobaron la Ley de Ingresos 2027: avala 1.7 billones de pesos en deuda interna y elimina el 100% de multas y recargos fiscales a grandes contribuyentes tras acuerdo de Sheinbaum con el CCE."
  },
  "cuerpo": [
   "El 15 de octubre de 2026 el pleno de la Cámara de Diputados aprobó la Ley de Ingresos de la Federación para 2027: 331 votos a favor y 118 en contra en lo general, y 340 contra 109 en lo particular, según el Canal del Congreso. Estima ingresos por 10 billones 636 mil 488 millones de pesos y autoriza endeudamiento interno neto hasta por un billón 700 mil millones. Ojo: es un techo, lo máximo que el gobierno puede pedir prestado en el año, no deuda ya contratada.",
   "En la discusión, el diputado Ricardo Monreal presentó una reserva al artículo vigésimo primero transitorio, que se aprobó: amplía el programa de regularización fiscal, quita el tope de 300 millones de pesos de ingresos anuales y deja entrar a los contribuyentes que atiende la Administración General de Grandes Contribuyentes del SAT, con créditos firmes o consentidos. No es una condonación del impuesto: para obtener la reducción de multas, recargos y gastos de ejecución hay que pagar completo el adeudo.",
   "El origen está a la vista. El 13 de octubre, en el 50 aniversario del Consejo Coordinador Empresarial, la presidenta Sheinbaum dijo, según la versión estenográfica oficial: «le propuse a la Secretaría de Hacienda que el próximo año a todos, sin tener límite, quienes tengan deudas con el fisco pueden pagar sin recargos» y «sin ninguna multa, sin ningún recargo, a cualquier monto». Lo dijo como propuesta suya; la palabra «acuerdo» la usan los medios.",
   "En el Senado, el 21 de octubre las comisiones unidas de Hacienda y de Estudios Legislativos Primera aprobaron el paquete: 10 a 5 en la primera y 8 a 6 en la segunda. El pleno la aprobó en sus términos, 75 a 34 en lo general y 73 a 33 en lo particular, y la envió al Ejecutivo, según el Canal del Congreso del 28 de octubre. Falta su publicación en el Diario Oficial: hasta entonces no rige."
  ],
  "dato_curioso": "El perdón de multas no es nuevo: la Ley de Ingresos 2026 ya daba un estímulo del 100 % de multas y recargos por adeudos de 2024 y anteriores, pero dejaba fuera a quien ganara más de 300 millones de pesos al año. Lo que cambió para 2027 es ese tope.",
  "cifras": [
   {
    "valor": "$1,700,000 millones",
    "etq": "Techo de endeudamiento interno neto del Gobierno Federal para 2027 (aprobado por Diputados)",
    "estado": "oficial",
    "fuente": "Canal del Congreso, 15-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "valor": "$10,636,488 millones",
    "etq": "Ingresos totales estimados para 2027",
    "estado": "oficial",
    "fuente": "Canal del Congreso, 15-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "valor": "331 a 118",
    "etq": "Votación en lo general en la Cámara de Diputados (340 a 109 en lo particular)",
    "estado": "oficial",
    "fuente": "Canal del Congreso, 15-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "valor": "18 a 11",
    "etq": "Votos en las comisiones unidas del Senado (10 + 8 a favor; 5 + 6 en contra)",
    "estado": "derivado",
    "fuente": "Canal del Congreso, 21-10-2026; suma de las dos comisiones",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10329"
   }
  ],
  "cotejo": [
   {
    "dice": "Morena y aliados aprobaron la Ley de Ingresos 2027.",
    "res": "matiz",
    "explica": "La aprobaron la Cámara de Diputados (331 a 118 en lo general) y, el 28 de octubre, el pleno del Senado (75 a 34); falta su publicación en el DOF. El voto por partido no viene en las notas oficiales que consultamos.",
    "fuente": "Canal del Congreso, 15 y 21-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "dice": "Avala 1.7 billones de pesos en deuda interna.",
    "res": "consta",
    "explica": "Autoriza endeudamiento interno neto hasta por 1 billón 700 mil millones de pesos. Es el máximo permitido para el año, no deuda ya contratada.",
    "fuente": "Canal del Congreso, 15-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "dice": "Elimina el 100 % de multas y recargos fiscales a grandes contribuyentes.",
    "res": "matiz",
    "explica": "Es una reducción de multas, recargos y gastos de ejecución, no una condonación del impuesto: hay que pagar completo el adeudo. La reserva aprobada quita el tope de 300 millones de pesos y deja entrar a los grandes contribuyentes. El porcentaje exacto para 2027 no viene en la nota oficial; lo confirmará el texto publicado en el DOF.",
    "fuente": "Canal del Congreso, 16-10-2026",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10322"
   },
   {
    "dice": "Fue tras un acuerdo de Sheinbaum con el CCE.",
    "res": "matiz",
    "explica": "La presidenta lo anunció el 13 de octubre en el 50 aniversario del CCE como una propuesta suya a Hacienda: «sin ninguna multa, sin ningún recargo, a cualquier monto». Que sea un «acuerdo» con el CCE lo dicen los medios.",
    "fuente": "Presidencia, versión estenográfica del 50 aniversario del CCE (13-10-2026)",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-50-aniversario-del-consejo-coordinador-empresarial"
   }
  ],
  "sigue": [
   {
    "que": "Ya llegó: el pleno del Senado la aprobó 75 a 34 (Canal del Congreso, 28-10-2026). Su nota «Al momento» trae el resto",
    "url": "noticias-auditavision.html#col-senado-ley-de-ingresos-2027"
   },
   {
    "que": "Publicación de la Ley de Ingresos 2027 en el Diario Oficial: el texto final del artículo vigésimo primero transitorio y el porcentaje exacto",
    "url": "https://dof.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Canal del Congreso: Aprueban en San Lázaro Ley de Ingresos 2027 (15-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10320"
   },
   {
    "nombre": "Canal del Congreso: Modificación a Ley de Ingresos busca ampliar beneficios (16-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10322"
   },
   {
    "nombre": "Canal del Congreso: Senado aprueba Ley de Ingresos 2027 por 10.6 billones de pesos (28-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10338"
   },
   {
    "nombre": "Canal del Congreso: Comisiones del Senado aprueban Ley de Ingresos 2027 (21-10-2026)",
    "url": "https://www.canaldelcongreso.gob.mx/noticias/10329"
   },
   {
    "nombre": "Presidencia de la República: versión estenográfica del 50 aniversario del Consejo Coordinador Empresarial (13-10-2026)",
    "url": "https://www.gob.mx/presidencia/articulos/version-estenografica-50-aniversario-del-consejo-coordinador-empresarial"
   },
   {
    "nombre": "Cámara de Diputados: Ley de Ingresos de la Federación para el Ejercicio Fiscal 2026",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIF_2026.pdf"
   }
  ],
  "actualizado": "29 de octubre de 2026"
 },
 {
  "id": "hr-ratings-baja-mexico-bbb",
  "seccion": "Verificado",
  "icono": "📉",
  "titulo": "HR Ratings baja la nota de la deuda de México a BBB: lo que reconoce Hacienda",
  "balazo": "El 15 de octubre de 2026 Hacienda informó que HR Ratings bajó la calificación de largo plazo de México de BBB+ a BBB, con perspectiva estable. México sigue con grado de inversión ante las ocho agencias que lo califican.",
  "circula": {
   "red": "Redes sociales",
   "cuenta": "Publicación que menciona a @shcp_mx",
   "fecha": "Octubre de 2026",
   "texto": "HR Ratings redujo la calificación crediticia de largo plazo de la deuda soberana de México de BBB+ a BBB por deterioro fiscal, bajo crecimiento y rigidez del gasto. Estima un déficit de los RFSP de 4.6% del PIB para 2026 y prevé deuda de 61.2% del PIB en 2030. La SHCP, encabezada por Édgar Amador, destacó un ajuste fiscal previo de 1.3 puntos del PIB, la deuda en moneda nacional a tasa fija y las reservas internacionales."
  },
  "cuerpo": [
   "Según el comunicado 82 de la Secretaría de Hacienda, del 15 de octubre de 2026, HR Ratings bajó la calificación de largo plazo de la deuda soberana de México de BBB+ a BBB, mantuvo la perspectiva estable y ratificó la de corto plazo en HR3. Hacienda subraya que México conserva el grado de inversión con las ocho agencias que califican su deuda.",
   "En su respuesta, Hacienda recuerda que en 2025 hizo un ajuste fiscal de 1.3 puntos del PIB, el mayor desde 1990; que cerca del 80 % de la deuda del Gobierno Federal está en moneda nacional y a tasa fija; que las reservas internacionales superan los 256 mil millones de dólares, y que existe una Línea de Crédito Flexible del FMI por 24 mil millones de dólares.",
   "En el reporte de HR Ratings del 15 de octubre de 2026 constan tanto las razones como las proyecciones: la calificadora atribuye el ajuste de HR BBB+ (G) a HR BBB (G) al deterioro observado en los principales balances fiscales, al menor crecimiento económico esperado (1.30 % real en 2026 frente al 1.5 % estimado por Hacienda, y 1.50 % anual en 2027-2033) y a la rigidez del gasto del Gobierno Federal (cuyo costo financiero de 3.7 % del PIB en 2025 y 2026 supera las participaciones a estados y municipios). Proyecta un déficit de los RFSP de 4.61 % del PIB en 2026 (4.6 % redondeado, quinto año consecutivo por encima de 4.0 %) y estima que el Saldo Histórico de los RFSP suba de 52.63 % del PIB en 2025 a 54.51 % en 2026, 61.17 % en 2030 (61.2 % redondeado) y 65.56 % en 2033.",
   "Qué quiere decir: BBB sigue siendo grado de inversión, el escalón más bajo antes de dejar de serlo es BBB-. Una calificación más baja suele encarecer lo que paga el país por pedir prestado, pero cuánto lo encarece no lo dice ningún documento oficial."
  ],
  "dato_curioso": "En octubre de 2025, HR Ratings había ratificado a México en BBB+ y mejorado su perspectiva de negativa a estable. Un año después, mantuvo la perspectiva estable pero bajó un escalón la nota.",
  "cifras": [
   {
    "valor": "BBB+ → BBB",
    "etq": "Calificación de largo plazo de la deuda soberana, según HR Ratings (perspectiva estable)",
    "estado": "oficial",
    "fuente": "HR Ratings, reporte de calificación soberana de México (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "valor": "4.61 % del PIB",
    "etq": "Déficit de los RFSP estimado por HR Ratings para 2026 (4.6 % redondeado; -$1,711 mil mdp)",
    "estado": "oficial",
    "fuente": "HR Ratings, reporte de calificación soberana de México, pp. 1 y 5 (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "valor": "61.17 % del PIB",
    "etq": "Saldo Histórico de los RFSP proyectado por HR Ratings para 2030 (61.2 % redondeado; 65.56 % en 2033)",
    "estado": "oficial",
    "fuente": "HR Ratings, reporte de calificación soberana de México, pp. 3 y 4 (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "valor": "1.3 pp del PIB",
    "etq": "Ajuste fiscal de 2025, el mayor desde 1990, según Hacienda",
    "estado": "oficial",
    "fuente": "SHCP, comunicado 82 (15-10-2026)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-82"
   },
   {
    "valor": "≈ 80 %",
    "etq": "Deuda del Gobierno Federal en moneda nacional y a tasa fija",
    "estado": "oficial",
    "fuente": "SHCP, comunicado 82 (15-10-2026)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-82"
   },
   {
    "valor": "> 256 mil mdd",
    "etq": "Reservas internacionales",
    "estado": "oficial",
    "fuente": "SHCP, comunicado 82 (15-10-2026)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-82"
   }
  ],
  "cotejo": [
   {
    "dice": "HR Ratings redujo la calificación de largo plazo de México de BBB+ a BBB.",
    "res": "consta",
    "explica": "Consta en el reporte de HR Ratings y en el comunicado 82 de Hacienda: de HR BBB+ (G) a HR BBB (G), con perspectiva estable; la de corto plazo se ratificó en HR3 (G).",
    "fuente": "HR Ratings, reporte de calificación soberana de México (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "dice": "Fue por deterioro fiscal, bajo crecimiento económico y rigidez del gasto.",
    "res": "consta",
    "explica": "En las páginas 1 a 3 de su reporte, HR Ratings explica que la revisión a la baja obedece al deterioro observado en los principales balances fiscales, al menor crecimiento económico estimado (1.30 % en 2026 y 1.50 % anual en 2027-2033) y a la rigidez del gasto del Gobierno Federal, cuyo costo financiero (3.7 % del PIB en 2025 y 2026) supera las participaciones a estados y municipios.",
    "fuente": "HR Ratings, reporte de calificación soberana de México, pp. 1-3 (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "dice": "Estima un déficit de los RFSP de 4.6 % del PIB para 2026 y deuda de 61.2 % del PIB en 2030.",
    "res": "consta",
    "explica": "En las páginas 1, 3, 4 y 5 (Anexos 2.1 y 2.2), HR Ratings proyecta un déficit de los RFSP de 4.61 % del PIB en 2026 (4.6 % redondeado, -$1,711 mil millones de pesos) y estima que el Saldo Histórico de los RFSP llegará a 61.17 % del PIB en 2030 (61.2 % redondeado, $28,514 mil millones) y a 65.56 % en 2033.",
    "fuente": "HR Ratings, reporte de calificación soberana de México, pp. 1-5 (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "dice": "Hacienda destacó un ajuste fiscal previo de 1.3 puntos del PIB, la deuda en moneda nacional a tasa fija y las reservas internacionales.",
    "res": "consta",
    "explica": "Las tres cosas están en el comunicado: ajuste de 1.3 puntos del PIB en 2025, cerca del 80 % de la deuda federal en moneda nacional y a tasa fija, y reservas por más de 256 mil millones de dólares.",
    "fuente": "SHCP, comunicado 82 (15-10-2026)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-82"
   },
   {
    "dice": "La SHCP está encabezada por Édgar Amador.",
    "res": "consta",
    "explica": "La Cámara de Diputados ratificó el 12 de marzo de 2025 el nombramiento expedido por la titular del Poder Ejecutivo Federal a favor de Édgar Abraham Amador Zamora como Secretario de Hacienda y Crédito Público.",
    "fuente": "Gaceta Parlamentaria, Cámara de Diputados, dictamen de ratificación (12-03-2025)",
    "url": "https://gaceta.diputados.gob.mx/Gaceta/66/2025/mar/20250312.html"
   }
  ],
  "sigue": [
   {
    "que": "Revisar en los Informes sobre la Situación Económica, las Finanzas Públicas y la Deuda Pública de cierre de 2026 si el déficit de los RFSP se acerca al 4.1 % estimado por Hacienda o al 4.61 % proyectado por HR Ratings",
    "url": "https://www.finanzaspublicas.hacienda.gob.mx/"
   }
  ],
  "fuentes": [
   {
    "nombre": "HR Ratings: Comunicado de calificación soberana de México, HR BBB+ (G) a HR BBB (G) con Perspectiva Estable (15-10-2026)",
    "url": "https://www.hrratings.com/pdf/Comunicado_Soberana_MAxico_2026___Comunicado.pdf"
   },
   {
    "nombre": "SHCP, comunicado No. 82: HR Ratings ratificó la calificación soberana de corto plazo de México en HR3 (15-10-2026)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-82"
   },
   {
    "nombre": "SHCP, comunicado No. 50: HR Ratings ratificó la calificación de México en BBB+ y cambió su perspectiva a estable (28-10-2025)",
    "url": "https://www.gob.mx/shcp/prensa/comunicado-no-50-hr-ratings-ratifico-la-calificacion-crediticia-de-mexico-en-bbb-modificando-su-perspectiva-de-negativa-a-estable"
   },
   {
    "nombre": "Cámara de Diputados, Gaceta Parlamentaria del 12-03-2025: dictamen de ratificación de Édgar Abraham Amador Zamora como Secretario de Hacienda y Crédito Público",
    "url": "https://gaceta.diputados.gob.mx/Gaceta/66/2025/mar/20250312.html"
   }
  ],
  "actualizado": "02-11-2026"
 },
 {
  "id": "garcia-luna-las-dos-cortes",
  "seccion": "Personajes",
  "icono": "⚖️",
  "titulo": "García Luna: una condena penal en Nueva York y otra civil en Miami",
  "balazo": "Mientras cumple 460 meses de prisión en Estados Unidos, México le cobra en tribunales de Florida el dinero que, según la UIF, salió de contratos de seguridad pública.",
  "cuerpo": [
   "Genaro García Luna fue secretario de Seguridad Pública de 2006 a 2012. El 16 de octubre de 2024, el juez Brian M. Cogan, del Distrito Este de Nueva York, lo sentenció a 460 meses de prisión y a una multa de 2 millones de dólares. Antes, en febrero de 2023 y tras un juicio de cuatro semanas, un jurado lo había declarado culpable de cinco cargos: dirigir una empresa criminal continua, tres conspiraciones relacionadas con la cocaína y hacer declaraciones falsas. La fiscalía estadounidense sostuvo que, a cambio de sobornos, ayudó al Cártel de Sinaloa durante una década. Se trata de una sentencia de primera instancia: en Estados Unidos es la resolución del tribunal de distrito.",
   "En México el caso sigue otro camino, el del dinero. En septiembre de 2021, la Unidad de Inteligencia Financiera (UIF) de Hacienda demandó por la vía civil, en el Condado de Miami-Dade, Florida, a la red de empresas que obtuvo contratos con entes de seguridad. El 22 de mayo de 2025, el Tribunal del Undécimo Circuito Judicial de ese condado dictó sentencia final: García Luna debe pagar 748,829,676.00 dólares y su esposa, Linda Cristina Pereyra, 1,740,025,540.20 dólares. Según la UIF, la ley de Florida permite que la condena sea el triple de lo reclamado. Antes hubo siete resoluciones en contra de la pareja y de sus cinco empresas porque no se presentaron al juicio.",
   "El 19 de mayo de 2026 llegó una tercera condena civil, esta contra integrantes de la familia Weinberg y sus empresas, por unos 578.5 millones de dólares. Con datos de la UIF, la Presidencia explicó que el esquema abarcó 30 contratos con sobreprecio y unos 727.9 millones de dólares y 528 millones de pesos. Que te condenen a pagar no significa que el dinero regrese. Lo efectivamente recuperado es mucho menos: 5,805,693.50 dólares, recibidos el 25 de agosto de 2026 por una póliza de fianza y la venta de 12 propiedades en Florida. En México, la Fiscalía General de la República mantiene abiertas al menos tres investigaciones contra él, según informó la Presidencia en octubre de 2024. Ninguna tiene todavía una sentencia."
  ],
  "dato_curioso": "La Presidencia anunció que los 5.8 millones de dólares recuperados en Florida, unos 100 millones de pesos, se destinarán a escuelas de La Montaña de Guerrero.",
  "cifras": [
   {
    "valor": "460 meses de prisión",
    "etq": "Sentencia penal dictada el 16-10-2024 por el juez Brian M. Cogan (Distrito Este de Nueva York)",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., Fiscalía del Distrito Este de Nueva York",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "748,829,676.00 dólares",
    "etq": "Condena civil a García Luna, Miami-Dade, 22-05-2025",
    "estado": "oficial",
    "fuente": "UIF, Nota relativa a la sentencia",
    "url": "https://www.gob.mx/uif/prensa/nota-relativa-a-la-sentencia-emitida-r"
   },
   {
    "valor": "1,740,025,540.20 dólares",
    "etq": "Condena civil a Linda Cristina Pereyra, Miami-Dade, 22-05-2025",
    "estado": "oficial",
    "fuente": "UIF, Nota relativa a la sentencia",
    "url": "https://www.gob.mx/uif/prensa/nota-relativa-a-la-sentencia-emitida-r"
   },
   {
    "valor": "578.5 millones de dólares",
    "etq": "Condena civil a integrantes de la familia Weinberg y empresas relacionadas, Florida, 19-05-2026",
    "estado": "oficial",
    "fuente": "SHCP, Comunicado n.º 42",
    "url": "https://www.gob.mx/uif/prensa/shcp-a-traves-de-la-uif-obtiene-nueva-sentencia-a-favor-del-estado-mexicano-por-mas-de-578-millones-de-dolares-en-caso-genaro-garcia-luna?idiom=es"
   },
   {
    "valor": "5,805,693.50 dólares",
    "etq": "Lo efectivamente recuperado, recibido el 25-08-2026 (fianza y venta de 12 propiedades en Florida)",
    "estado": "oficial",
    "fuente": "Presidencia, comunicado del 28-08-2026",
    "url": "https://www.gob.mx/presidencia/prensa/presidenta-informa-que-los-5-8-mdd-recuperados-por-caso-garcia-luna-y-familia-weinberg-se-destinaran-a-escuelas-en-la-montana-de-guerrero?idiom=es"
   }
  ],
  "fuentes": [
   {
    "nombre": "Fiscalía del Distrito Este de Nueva York (DOJ): «Ex-Mexican Secretary of Public Security Genaro Garcia Luna Sentenced to Over 38 Years' Imprisonment», 16-10-2024",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "nombre": "Presidencia de la República: «Presidenta Claudia Sheinbaum informa investigaciones abiertas contra García Luna en UIF y FGR», 18-10-2024",
    "url": "https://www.gob.mx/presidencia/prensa/presidenta-claudia-sheinbaum-informa-investigaciones-abiertas-contra-garcia-luna-en-uif-y-fgr"
   },
   {
    "nombre": "UIF (SHCP): Nota relativa a la sentencia en el juicio civil contra Genaro García Luna y Linda Cristina Pereyra, 22-05-2025",
    "url": "https://www.gob.mx/uif/prensa/nota-relativa-a-la-sentencia-emitida-r"
   },
   {
    "nombre": "SHCP: Comunicado n.º 42, nueva sentencia por más de 578 millones de dólares en el caso García Luna, 20-05-2026",
    "url": "https://www.gob.mx/uif/prensa/shcp-a-traves-de-la-uif-obtiene-nueva-sentencia-a-favor-del-estado-mexicano-por-mas-de-578-millones-de-dolares-en-caso-genaro-garcia-luna?idiom=es"
   },
   {
    "nombre": "Presidencia de la República: los 5.8 mdd recuperados por el caso García Luna y familia Weinberg se destinarán a escuelas en la Montaña de Guerrero, 28-08-2026",
    "url": "https://www.gob.mx/presidencia/prensa/presidenta-informa-que-los-5-8-mdd-recuperados-por-caso-garcia-luna-y-familia-weinberg-se-destinaran-a-escuelas-en-la-montana-de-guerrero?idiom=es"
   }
  ],
  "actualizado": "28 de agosto de 2026"
 },
 {
  "id": "garcia-luna-testigos-y-la-ley-mexicana",
  "seccion": "Personajes",
  "icono": "🗣️",
  "titulo": "García Luna y los testigos colaboradores: lo que dice la ley de cada lado",
  "balazo": "Se repite que en Nueva York «no hubo pruebas, solo dichos de narcos» y que en México eso no valdría. Revisamos los documentos: el testimonio sí es prueba en ambos países, y la ley mexicana también premia y admite al delincuente que colabora. La diferencia real está en otra parte.",
  "cuerpo": [
   "Lo que consta en documento oficial: según la Fiscalía Federal del Distrito Este de Nueva York, tras un juicio de cuatro semanas en febrero de 2023, un jurado declaró a Genaro García Luna culpable de cinco cargos: empresa criminal continua, conspiración internacional para distribuir cocaína, conspiración para distribuirla y poseerla con intención de distribuirla, conspiración para importarla y declaraciones falsas. El 16 de octubre de 2024, el juez Brian M. Cogan le impuso 460 meses de prisión y una multa de 2 millones de dólares (comunicado de sentencia del Departamento de Justicia).",
   "¿Qué pruebas se presentaron? El propio comunicado del Departamento de Justicia dice que fueron «antiguos miembros del Cártel» quienes declararon sobre dónde se entregaban los sobornos: una casa de seguridad en la Ciudad de México con dinero oculto tras una pared falsa, un autolavado en Guadalajara y un restaurante francés frente a la Embajada de Estados Unidos. Es decir, el peso central de la acusación, en la versión oficial de la fiscalía, sí recayó en testigos que fueron parte del delito. Si además se exhibieron documentos, registros o declaraciones de agentes, no lo podemos afirmar ni negar: el expediente y las transcripciones del juicio no están en un sitio oficial que hayamos podido consultar, así que ese punto queda pendiente.",
   "Ahora bien, decir que «no hubo pruebas como tal» no se sostiene en ninguno de los dos sistemas. En Estados Unidos, la Regla 601 de las Reglas Federales de Evidencia establece que toda persona es competente para ser testigo salvo que las reglas digan otra cosa. En México, el Código Nacional de Procedimientos Penales dice que «cualquier hecho puede ser probado por cualquier medio, siempre y cuando sea lícito» (art. 259) y que todos los hechos pueden probarse «por cualquier medio pertinente» (art. 356); la «prueba testimonial» tiene su propia sección en el Código (arts. 360 y siguientes). El testimonio es prueba. La discusión honesta no es si existió, sino cuánto debe pesar.",
   "Tampoco es exacto que en México el dicho de un delincuente que colabora no valga. La Ley Federal contra la Delincuencia Organizada lo prevé expresamente: a quien colabore eficazmente con el Ministerio Público de la Federación se le puede reducir la pena hasta en dos terceras partes, o hasta la mitad si durante el proceso aporta pruebas suficientes para sentenciar a jefes de la organización (art. 35). Y el Código Nacional permite al Ministerio Público no ejercer la acción penal contra el imputado que «aporte información esencial y eficaz para la persecución de un delito más grave» y se comprometa a declarar en juicio (art. 256, fracción V; art. 257). La figura del testigo colaborador, con beneficio a cambio, existe en ambos lados.",
   "Donde la ley mexicana sí pone candados es en la cautela. La misma ley de delincuencia organizada ordena que el juez valore «prudentemente» la imputación que hagan los participantes en el hecho (art. 40), exige que la información del colaborador esté «sustentada en datos o medios de prueba» para que proceda el beneficio (art. 35 Bis) y, en el caso del artículo 36, que esté «corroborada por otros datos o medios de prueba». Además, el tribunal mexicano debe valorar la prueba de manera libre y lógica, explicar por escrito por qué cree o descarta cada prueba, y solo puede condenar con convicción «más allá de toda duda razonable»; la duda favorece al acusado (arts. 265, 359 y 402 del CNPP).",
   "La conclusión justa es más modesta que la consigna. Ni el Código Nacional ni la ley de delincuencia organizada prohíben condenar con base en testigos colaboradores, ni existe en su texto una regla de «testigo único, testigo nulo»: el juez valora libremente y debe motivar. Saber si un tribunal mexicano habría condenado a García Luna con el mismo material es imposible de afirmar, entre otras cosas porque no conocemos, por documento oficial, la totalidad de lo que se presentó en Brooklyn. Lo que sí se puede decir es que el testimonio de un colaborador que busca beneficio merece examen riguroso en cualquier sistema, y que la ley mexicana lo dice con todas sus letras.",
   "Una nota de presunción de inocencia y de rigor: esta columna no juzga la culpabilidad de nadie más mencionado en aquel juicio. Las afirmaciones que testigos hayan hecho sobre terceros no son, por sí solas, hechos probados, y aquí no se reproducen."
  ],
  "dato_curioso": "La Ley Federal contra la Delincuencia Organizada permite que una sentencia extranjera tenga efectos en México: la existencia de una organización delictiva se tiene por acreditada cuando la declara una sentencia judicial irrevocable de «cualquier tribunal nacional o extranjero», aunque la vinculación de cada imputado con ella se debe probar aparte (art. 41, tercer párrafo).",
  "cifras": [
   {
    "valor": "460 meses",
    "etq": "Pena de prisión impuesta a García Luna por el juez Brian M. Cogan",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., Fiscalía del Distrito Este de Nueva York, comunicado de sentencia (16-10-2024)",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "≈ 38.3 años",
    "etq": "Equivalencia en años de la pena de prisión",
    "estado": "derivado",
    "fuente": "Operación: 460 meses ÷ 12 = 38.33 años; dato base del comunicado de sentencia del Departamento de Justicia",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "2 millones de dólares",
    "etq": "Multa impuesta en la sentencia",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., comunicado de sentencia (16-10-2024)",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "5 cargos",
    "etq": "Delitos por los que el jurado lo declaró culpable tras un juicio de cuatro semanas (febrero de 2023)",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., comunicado de sentencia (16-10-2024)",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "Hasta 2/3",
    "etq": "Reducción máxima de pena al colaborador investigado que aporta antecedentes contra otros miembros de la delincuencia organizada",
    "estado": "oficial",
    "fuente": "Ley Federal contra la Delincuencia Organizada, art. 35, fracción II (texto vigente, última reforma DOF 28-11-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFCDO.pdf"
   },
   {
    "valor": "Hasta 1/2",
    "etq": "Reducción máxima de pena al imputado que, durante el proceso, aporta pruebas suficientes para sentenciar a mandos de la organización",
    "estado": "oficial",
    "fuente": "Ley Federal contra la Delincuencia Organizada, art. 35, fracción III",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFCDO.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "Departamento de Justicia de EE.UU., Fiscalía del Distrito Este de Nueva York: «Ex-Mexican Secretary of Public Security Genaro Garcia Luna Sentenced to Over 38 Years' Imprisonment» (16-10-2024). Sitio bloqueado desde nuestro entorno; texto leído en resultados de búsqueda del dominio oficial justice.gov",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "nombre": "Código Nacional de Procedimientos Penales, arts. 256, 257, 259, 265, 356, 359, 360, 372 y 402 (Cámara de Diputados, texto vigente, última reforma DOF 28-11-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CNPP.pdf"
   },
   {
    "nombre": "Ley Federal contra la Delincuencia Organizada, arts. 35, 35 Bis, 36, 40 y 41 (Cámara de Diputados, texto vigente, última reforma DOF 28-11-2025)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LFCDO.pdf"
   },
   {
    "nombre": "Federal Rules of Evidence, edición del 1 de diciembre de 2024, Regla 601 (Tribunales de EE.UU.). Sitio bloqueado desde nuestro entorno; texto leído en resultados de búsqueda del dominio oficial uscourts.gov",
    "url": "https://www.uscourts.gov/sites/default/files/2025-02/federal-rules-of-evidence-dec-1-2024_0.pdf"
   }
  ],
  "actualizado": "28 de noviembre de 2025"
 },
 {
  "id": "garcia-luna-y-garcia-harfuch",
  "seccion": "Personajes",
  "icono": "🚓",
  "titulo": "García Harfuch y la Policía Federal de García Luna: lo que dicen los documentos",
  "balazo": "El hoy secretario de Seguridad entró a la Policía Federal Preventiva en 2008, cuando Genaro García Luna mandaba en la Secretaría de Seguridad Pública. Eso es lo que consta. Ningún documento oficial que hayamos podido revisar lo acusa de nada ni prueba una amistad.",
  "cuerpo": [
   "Omar García Harfuch y Genaro García Luna coincidieron en la misma institución. Eso está documentado. Que fueran amigos o que García Harfuch tenga «vínculos con el entorno García Luna» no lo está. Esta columna separa una cosa de la otra y cuenta solo lo que dicen los documentos oficiales.",
   "Empecemos por la trayectoria. El perfil del senador Omar Hamid García Harfuch en el Sistema de Información Legislativa de la Secretaría de Gobernación (LXVI Legislatura, electo por mayoría relativa en la Ciudad de México y con licencia por tiempo indefinido desde el 30 de septiembre de 2024) registra estos cargos: en 2008, jefe de departamento de la Policía Federal Preventiva de la Secretaría de Seguridad Pública; de 2011 a 2014, coordinador de la Policía Federal en Guerrero; en 2015, titular de la División de Investigación; en 2016, director en jefe de la Agencia de Investigación Criminal de la PGR; en 2019, jefe general de la Policía de Investigación de la Procuraduría capitalina, y de 2019 a 2023, secretario de Seguridad Ciudadana de la Ciudad de México. Ten presente una advertencia que hace la propia página: la Dirección General de Información Legislativa reúne esos datos de fuentes públicas y el legislador no los ha confirmado.",
   "Hay un detalle que conviene corregir con otro documento. El SIL ubica la División de Investigación en la PGR, pero un artículo de la Policía Federal publicado en gob.mx el 28 de noviembre de 2016 dice que esa división pertenecía a la propia Policía Federal: ahí se anuncia que el comisario general José Antonio Vega Michaca «sucede en el cargo al Licenciado Omar Hamid García Harfuch», a quien se había llamado a otro puesto de la administración pública federal. La designación la hizo el comisionado general Manelich Castilla Craviotto, por instrucción del comisionado nacional de Seguridad, Renato Sales Heredia. Es decir, García Harfuch encabezó esa división ya en el sexenio de Enrique Peña Nieto, cuando García Luna ya había dejado la Secretaría de Seguridad Pública.",
   "Ahora, el otro lado. Según el comunicado de la Fiscalía Federal del Distrito Este de Nueva York sobre la sentencia (Departamento de Justicia de Estados Unidos, 16 de octubre de 2024), García Luna fue secretario de Seguridad Pública de 2006 a 2012 y, desde ese puesto, controlaba la Policía Federal. Un jurado lo declaró culpable en febrero de 2023 de cinco delitos: dirigir una empresa criminal continua, tres conspiraciones para traficar cocaína y falsedad de declaraciones. El juez Brian M. Cogan lo condenó a 460 meses de prisión y a una multa de 2 millones de dólares. Si cruzas esas fechas con el perfil del SIL, los periodos se traslapan: García Harfuch trabajó en la Policía Federal Preventiva desde 2008, y García Luna fue el titular de la Secretaría de la que dependía esa corporación hasta 2012. Es un dato derivado y solo dice que fue su subordinado institucional, igual que los miles de elementos que integraban esa policía. No prueba trato personal ni complicidad.",
   "¿Quiénes sí aparecen señalados junto a García Luna? La acusación sustitutiva que presentó el Departamento de Justicia en 2020 (causa 19-576 [S-1] [BMC]) nombra como coacusados a Luis Cárdenas Palomino y a Ramón Pequeño García: los describe como altos mandos que trabajaron a sus órdenes y que habrían recibido millones de dólares en sobornos del Cártel de Sinaloa. A ellos no los han juzgado en Estados Unidos y, mientras no haya sentencia, se presumen inocentes. En el comunicado de esa acusación ni en el de la sentencia aparece el nombre de García Harfuch, y una búsqueda de «Harfuch» en justice.gov no arroja ningún documento.",
   "En México, la Presidencia informó el 18 de octubre de 2024 que la Fiscalía General de la República tiene al menos tres investigaciones abiertas contra García Luna y que la Unidad de Inteligencia Financiera abrió otra por lavado de dinero. En ese comunicado no se menciona a García Harfuch. Te lo decimos con todas sus letras: en los documentos oficiales que pudimos abrir, ninguna autoridad de México ni de Estados Unidos lo acusa ni lo investiga por su relación con García Luna. La «amistad» y los «vínculos con su entorno» circulan en prensa y en columnas de opinión, pero no en un expediente. Mientras eso no cambie, en esta plataforma esas afirmaciones no se sostienen."
  ],
  "dato_curioso": "Aunque García Harfuch ganó un escaño en el Senado en 2024 y rindió protesta el 29 de agosto de ese año, según el SIL pidió licencia por tiempo indefinido el 30 de septiembre de 2024. Al día siguiente, el 1 de octubre, la Secretaría de Gobernación informó que había asumido la Secretaría de Seguridad y Protección Ciudadana.",
  "cifras": [
   {
    "valor": "2008",
    "etq": "Año en que García Harfuch ingresó como jefe de departamento a la Policía Federal Preventiva de la SSP",
    "estado": "oficial",
    "fuente": "Segob, Sistema de Información Legislativa, perfil del senador Omar Hamid García Harfuch (datos de fuentes públicas no confirmados por el legislador)",
    "url": "https://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228910"
   },
   {
    "valor": "2011–2014",
    "etq": "Periodo como coordinador de la Policía Federal en Guerrero",
    "estado": "oficial",
    "fuente": "Segob, Sistema de Información Legislativa, perfil del senador Omar Hamid García Harfuch",
    "url": "https://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228910"
   },
   {
    "valor": "2006–2012",
    "etq": "Años en que García Luna fue secretario de Seguridad Pública y controló la Policía Federal",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., Fiscalía del Distrito Este de Nueva York, comunicado de sentencia del 16 de octubre de 2024",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "valor": "2008–2012",
    "etq": "Años en que García Harfuch sirvió en la Policía Federal mientras García Luna encabezaba la SSP (cruce del año de ingreso según el SIL con el fin del periodo según el DOJ; precisión anual)",
    "estado": "derivado",
    "fuente": "Cálculo propio con el perfil del SIL (Segob) y el comunicado del DOJ del 16 de octubre de 2024",
    "url": "https://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228910"
   },
   {
    "valor": "460 meses",
    "etq": "Pena de prisión impuesta a García Luna, más una multa de 2 millones de dólares",
    "estado": "oficial",
    "fuente": "Departamento de Justicia de EE.UU., Fiscalía del Distrito Este de Nueva York, 16 de octubre de 2024",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   }
  ],
  "fuentes": [
   {
    "nombre": "Segob, Sistema de Información Legislativa: perfil del senador Omar Hamid García Harfuch (LXVI Legislatura)",
    "url": "https://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228910"
   },
   {
    "nombre": "Policía Federal (gob.mx), «Designan nuevo Titular de la División de Investigación de la Policía Federal», 28 de noviembre de 2016",
    "url": "https://www.gob.mx/epn%7Cpoliciafederal/articulos/designan-nuevo-titular-de-la-division-de-investigacion-de-la-policia-federal"
   },
   {
    "nombre": "DOJ, Fiscalía del Distrito Este de Nueva York: sentencia de Genaro García Luna, 16 de octubre de 2024",
    "url": "https://www.justice.gov/usao-edny/pr/ex-mexican-secretary-public-security-genaro-garcia-luna-sentenced-over-38-years"
   },
   {
    "nombre": "DOJ, Fiscalía del Distrito Este de Nueva York: acusación sustitutiva contra García Luna, Cárdenas Palomino y Pequeño García (comunicado)",
    "url": "https://www.justice.gov/usao-edny/pr/former-mexican-secretary-public-security-genaro-garcia-luna-charged-engaging-continuing"
   },
   {
    "nombre": "DOJ: acusación sustitutiva, causa 19-576 (S-1) (BMC) (PDF)",
    "url": "https://www.justice.gov/usao-edny/press-release/file/1299686/dl"
   },
   {
    "nombre": "Presidencia de la República, «Presidenta Claudia Sheinbaum informa investigaciones abiertas contra García Luna en UIF y FGR», 18 de octubre de 2024",
    "url": "https://www.gob.mx/presidencia/prensa/presidenta-claudia-sheinbaum-informa-investigaciones-abiertas-contra-garcia-luna-en-uif-y-fgr"
   },
   {
    "nombre": "Segob, «Asumen cargo titulares de Segob, SSPC y CJEF», 1 de octubre de 2024",
    "url": "https://www.gob.mx/segob/prensa/asumen-cargo-titulares-de-segob-sspc-y-cjef-inicia-segundo-piso-de-la-cuarta-transformacion"
   }
  ],
  "actualizado": "18 de octubre de 2024"
 },
 {
  "id": "abelina-lopez-lo-que-observaron-los-auditores",
  "seccion": "Personajes",
  "icono": "🔎",
  "titulo": "Acapulco bajo Abelina López: lo que observaron la ASF y la Auditoría de Guerrero",
  "balazo": "Entre 2022 y 2024, la Auditoría Superior de la Federación dejó más de 237 millones de pesos por aclarar al municipio, y la mayor parte corresponde a 2024.",
  "cuerpo": [
   "Abelina López Rodríguez ha encabezado el Ayuntamiento de Acapulco de Juárez. Aquí reunimos lo que dicen los informes oficiales de las dos auditorías que revisan sus cuentas. Antes de leer, ten presente algo: cada observación se dirige al municipio como ente fiscalizado y no a una persona. Un monto «por aclarar» o un pliego de observaciones es una presunción que el municipio todavía puede solventar con documentos. No prueba un desvío.",
   "Cuenta Pública 2022. En la auditoría 1003 (2022-D-12001-19-1003-2023), la ASF revisó el 100 % de los 763,756.5 miles de pesos del Fondo de Aportaciones para la Infraestructura Social Municipal (FISMDF). Emitió dos pliegos de observaciones. Uno es por 3,890,000.00 pesos, pagados por estudios y servicios profesionales que no corresponden a los rubros de la Ley de Coordinación Fiscal. El otro es por 23,248,143.48 pesos, pagados en dos compras de cemento, arena y grava sin proyecto, bitácora, padrón de beneficiarios ni actas de entrega. Al cierre del informe quedaban 27,138,143.48 pesos pendientes de aclaración. Las otras dos auditorías de ese año, a Participaciones (1004 y 1005), no dejaron montos por aclarar.",
   "Cuenta Pública 2023. Según los índices de informes que publicó la ASF, la única auditoría federal al municipio en ese año fue la 1103 (2023-D-12001-19-1103-2024), sobre Participaciones Federales, con un universo de 1,122,158.6 miles de pesos. Dejó una solicitud de aclaración por 3,721,419.01 pesos por falta de documentación de plazas, sueldos y prestaciones. Ese año la ASF no auditó el FAISMUN de Acapulco.",
   "Cuenta Pública 2024. La auditoría integral 1084 (2024-D-12001-19-1084-2025) revisó 1,348,595.3 miles de pesos de Participaciones, FORTAMUN y FAISMUN, y determinó 206,217,857.91 pesos pendientes por aclarar. El monto se compone de dos pliegos de observaciones y dos solicitudes de aclaración. El primer pliego, por 127,668,501.41 pesos, es por contratos sin actas de entrega-recepción ni evidencia de que se recibieron los bienes o servicios. El segundo, por 58,532,119.10 pesos, es por obras pagadas con FAISMUN y FORTAMUN sin estimaciones, fotografías ni pruebas de laboratorio. Las dos solicitudes de aclaración suman 6,250,598.82 y 13,766,638.58 pesos, por pagos de nómina por encima del tabulador. En su dictamen, la ASF concluye que el municipio «no realizó una gestión eficiente» de esos recursos. Un dato a considerar: la sentencia de la Corte sobre la queja 4/2025-CA consigna que el Congreso local autorizó a la presidenta municipal una licencia a partir del 20 de abril de 2024. El informe abarca todo el ejercicio y no separa periodos.",
   "Sobre 2021: la ASF revisó ese ejercicio completo. En la auditoría 968 (FISMDF) dejó 20,105,931.57 pesos pendientes de aclaración y en la 967 (contratos con gasto federalizado), 64,150,345.80 pesos por aclarar. Esos informes no distinguen entre la administración saliente y la entrante, así que no se pueden atribuir completos al periodo que aquí revisamos.",
   "La Auditoría Superior del Estado de Guerrero (ASE) publicó su propio resumen de las cuentas 2021 a 2023. Ahí acota sus cifras de 2021 al periodo de octubre a diciembre: 82,795,367.33 pesos observados en gestión financiera y 87,623,936.85 pesos en FAISMUN. Para 2022 observa 36,371,714.06 pesos y para 2023, 58,381,460.99 pesos, ambos en gestión financiera. La cifra mayor de ese resumen son los 898,633,453.00 pesos del FAISMUN 2023, el 100 % de lo que recibió el municipio de ese fondo. La ASE los observó porque, según dice, el municipio no entregó los expedientes de 511 obras y 2 acciones. Ese informe ya no tiene validez: la Suprema Corte lo invalidó en la controversia constitucional 174/2025, y hoy la propia ASE lo publica con esa leyenda.",
   "Todas estas cifras son las que constaban al emitirse cada informe. En la etapa de seguimiento, el municipio puede solventarlas total o parcialmente, o la ASF puede convertirlas en otras acciones."
  ],
  "dato_curioso": "En la auditoría de 2024, la ASF encontró que el municipio retuvo 83,420.5 miles de pesos a 3,359 trabajadores por cuotas al ISSSPEG, cuota sindical y cooperación mutualista, sin evidencia de haberlos entregado a esas instituciones.",
  "cifras": [
   {
    "valor": "$27,138,143.48",
    "etq": "Pendiente de aclaración, FISMDF 2022 (auditoría 1003)",
    "estado": "oficial",
    "fuente": "ASF, Informe Individual CP 2022",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2022c/Documentos/Auditorias/2022_1003_a.pdf"
   },
   {
    "valor": "$3,721,419.01",
    "etq": "Por aclarar, Participaciones 2023 (auditoría 1103)",
    "estado": "oficial",
    "fuente": "ASF, Informe Individual CP 2023",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2023c/Documentos/Auditorias/2023_1103_a.pdf"
   },
   {
    "valor": "$206,217,857.91",
    "etq": "Por aclarar, gasto federalizado 2024 (auditoría 1084)",
    "estado": "oficial",
    "fuente": "ASF, Informe Individual CP 2024",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2024c/Documentos/Auditorias/2024_1084_a.pdf"
   },
   {
    "valor": "$237,077,420.40",
    "etq": "Suma por aclarar de las cuentas 2022 a 2024 (27,138,143.48 + 3,721,419.01 + 206,217,857.91)",
    "estado": "derivado",
    "fuente": "ASF, auditorías 1003, 1103 y 1084",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2024c/Documentos/Auditorias/2024_1084_a.pdf"
   },
   {
    "valor": "$898,633,453.00",
    "etq": "Pliego de la ASE por FAISMUN 2023, invalidado por la SCJN",
    "estado": "oficial",
    "fuente": "ASE Guerrero, informe 2023-C-CIF-01-002-2024",
    "url": "https://www.auditoriaguerrero.gob.mx/PDFs/entfisc/2024/informes/cp2023/3erbloque/001_Acapulco_CIF_2023_C_CIF_01_002_2024.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Informe Individual, auditoría 1003 FISMDF, Cuenta Pública 2022",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2022c/Documentos/Auditorias/2022_1003_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría 1004 Participaciones, Cuenta Pública 2022",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2022c/Documentos/Auditorias/2022_1004_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría 1005 Participaciones (art. 3-B LCF), Cuenta Pública 2022",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2022b/Documentos/Auditorias/2022_1005_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría 1103 Participaciones, Cuenta Pública 2023",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2023c/Documentos/Auditorias/2023_1103_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría integral 1084, Cuenta Pública 2024",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2024c/Documentos/Auditorias/2024_1084_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría 968 FISMDF, Cuenta Pública 2021",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2021b/Documentos/Auditorias/2021_0968_a.pdf"
   },
   {
    "nombre": "ASF, Informe Individual, auditoría 967 Contratos con gasto federalizado, Cuenta Pública 2021",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2021c/Documentos/Auditorias/2021_0967_a.pdf"
   },
   {
    "nombre": "ASE Guerrero, Resumen de auditorías practicadas al Municipio de Acapulco de Juárez, Cuentas Públicas 2021, 2022 y 2023",
    "url": "https://www.auditoriaguerrero.gob.mx/PDFs/entfisc/2024/informes/cp2023/3erbloque/ASE_resumen_de_auditorias_practicadas_al_municipio_de_acapulco_de_juarez.pdf"
   },
   {
    "nombre": "ASE Guerrero, Informe Individual 2023-C-CIF-01-002-2024 (publicado con la leyenda de invalidez de la SCJN)",
    "url": "https://www.auditoriaguerrero.gob.mx/PDFs/entfisc/2024/informes/cp2023/3erbloque/001_Acapulco_CIF_2023_C_CIF_01_002_2024.pdf"
   }
  ],
  "actualizado": "6 de julio de 2026"
 },
 {
  "id": "abelina-lopez-corte-invalida-auditoria-estatal",
  "seccion": "Personajes",
  "icono": "⚖️",
  "titulo": "La Corte anuló la auditoría estatal de 898 millones a Acapulco: qué decidió y qué no",
  "balazo": "La Corte resolvió quién tiene facultades para auditar ese dinero; no decidió si se gastó bien o mal.",
  "cuerpo": [
   "En 2024, la Auditoría Superior del Estado de Guerrero (ASE) abrió la auditoría 2023-C-CIF-01-002-2024 para revisar cómo usó Acapulco el Fondo de Aportaciones para la Infraestructura Social Municipal (FAISMUN) de 2023. El municipio no entregó la información que se le pidió. La ASE emitió entonces un pliego de observaciones por 898,633,453.00 pesos, todo lo que el municipio recibió de ese fondo, y promovió responsabilidades administrativas. Además, abrió un procedimiento por «desacato» contra la presidenta municipal por no responder al requerimiento.",
   "El 27 de mayo de 2025, el síndico del municipio presentó ante la Suprema Corte la controversia constitucional 174/2025. Su argumento fue que el FAISMUN es dinero federal y que una auditoría estatal no tiene facultades para revisarlo. El 25 de junio de 2025, el ministro instructor concedió la suspensión: la ASE debía detener la fiscalización y cualquier acto derivado de ella.",
   "Un día después, el 26 de junio de 2025, un actuario de la ASE fijó en la puerta del Ayuntamiento la notificación del procedimiento de responsabilidad contra la presidenta municipal. El municipio presentó un recurso de queja. El 10 de marzo de 2026, el Pleno lo resolvió por unanimidad de nueve votos (queja 4/2025-CA). Declaró fundada la queja y ordenó a la ASE dejar sin efecto esa notificación y suspender lo que derivara de ella. No sancionó a la ASE ni al Congreso, porque ninguno de los dos conocía oficialmente la suspensión el día de la notificación.",
   "El 6 de julio de 2026, el Pleno resolvió el fondo por unanimidad, con el proyecto del ministro Arístides Rodrigo Guerrero García. La controversia fue parcialmente procedente y fundada, se sobreseyó en una parte, y la Corte declaró la invalidez del informe individual de auditoría y del oficio ASE-1380-2025. La razón es de competencia: conforme a los artículos 74, fracción VI, y 79 de la Constitución, la fiscalización directa de los recursos federales que ejercen los municipios corresponde solo a la Auditoría Superior de la Federación. La Corte siguió el precedente de la controversia 248/2025.",
   "Lo que la Corte no hizo también importa. El ponente dijo en la sesión que el fallo no exime al municipio de ninguna fiscalización ni se pronuncia sobre el manejo del dinero. Según la versión taquigráfica, el proyecto deja a salvo las facultades de los órganos de fiscalización y de los congresos, locales y federales, para pronunciarse sobre la cuenta pública 2023 del municipio. El ministro Irving Espinosa Betanzo añadió que la invalidez «no prejuzga sobre la existencia o inexistencia de irregularidades» y que las autoridades competentes conservan sus facultades mientras las posibles conductas no prescriban.",
   "Al momento de escribir esto, la sentencia de fondo (el engrose) no aparecía publicada en el sitio de la Corte. Esta columna se apoya en la versión taquigráfica oficial de la sesión, en la sentencia de la queja y en el propio informe de la ASE, que hoy se publica con la leyenda de su invalidez."
  ],
  "dato_curioso": "En la Cuenta Pública 2023, la ASF auditó a Acapulco solo en Participaciones (auditoría 1103), no en el FAISMUN, que es el fondo cuya auditoría estatal anuló la Corte.",
  "cifras": [
   {
    "valor": "$898,633,453.00",
    "etq": "Pliego de observaciones de la ASE sobre el FAISMUN 2023, invalidado",
    "estado": "oficial",
    "fuente": "ASE Guerrero, informe 2023-C-CIF-01-002-2024",
    "url": "https://www.auditoriaguerrero.gob.mx/PDFs/entfisc/2024/informes/cp2023/3erbloque/001_Acapulco_CIF_2023_C_CIF_01_002_2024.pdf"
   },
   {
    "valor": "Unanimidad",
    "etq": "Votación del Pleno de la SCJN en la CC 174/2025, 6 de julio de 2026",
    "estado": "oficial",
    "fuente": "SCJN, versión taquigráfica",
    "url": "https://www.scjn.gob.mx/sites/default/files/versiones-taquigraficas/documento/2026-07-07/6%20de%20julio%20de%202026%20-%20Versi%C3%B3n%20definitiva%202._0.pdf"
   },
   {
    "valor": "9 votos",
    "etq": "Unanimidad en la queja 4/2025-CA, 10 de marzo de 2026",
    "estado": "oficial",
    "fuente": "SCJN, sentencia de la queja",
    "url": "https://www2.scjn.gob.mx/juridica/engroses/3/2025/31/2_353218_7619_firmado.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "SCJN, versión taquigráfica de la sesión pública del Pleno del 6 de julio de 2026 (CC 174/2025, pp. 88-98)",
    "url": "https://www.scjn.gob.mx/sites/default/files/versiones-taquigraficas/documento/2026-07-07/6%20de%20julio%20de%202026%20-%20Versi%C3%B3n%20definitiva%202._0.pdf"
   },
   {
    "nombre": "SCJN, sentencia del recurso de queja 4/2025-CA, derivado de la CC 174/2025, 10 de marzo de 2026",
    "url": "https://www2.scjn.gob.mx/juridica/engroses/3/2025/31/2_353218_7619_firmado.pdf"
   },
   {
    "nombre": "ASE Guerrero, Informe Individual 2023-C-CIF-01-002-2024, Cuenta Pública 2023 de Acapulco de Juárez",
    "url": "https://www.auditoriaguerrero.gob.mx/PDFs/entfisc/2024/informes/cp2023/3erbloque/001_Acapulco_CIF_2023_C_CIF_01_002_2024.pdf"
   },
   {
    "nombre": "ASF, índice de informes individuales, Cuenta Pública 2023, tercera entrega",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2023c/index.html"
   }
  ],
  "actualizado": "6 de julio de 2026"
 },
 {
  "id": "santa-anna-mesilla-y-perros",
  "seccion": "Historia",
  "icono": "🐕",
  "titulo": "Santa Anna: diez millones por La Mesilla y un peso al mes por cada perro",
  "balazo": "En su último gobierno, el de la Alteza Serenísima, el erario se llenó con la venta de territorio y con impuestos a puertas, ventanas y mascotas.",
  "cuerpo": [
   "Antonio López de Santa Anna ocupó la presidencia de la República en seis ocasiones, según el Instituto Nacional de Estudios Históricos de las Revoluciones de México (INEHRM). La última fue de 1853 a 1855: desembarcó en Veracruz el 1 de abril de 1853 y tomó posesión el 20 de ese mes. El 1 de diciembre de 1853, el Consejo de Estado le otorgó el título de Alteza Serenísima, el grado de Capitán General y un sueldo de 60 000 pesos anuales.",
   "El 30 de diciembre de 1853, James Gadsden y Manuel Díez de Bonilla firmaron el Tratado de La Mesilla. Por él, México cedió ese territorio a cambio de 10 millones de pesos. El Senado de Estados Unidos lo aprobó el 26 de abril de 1854 y México lo ratificó el 31 de mayo de ese año. Si buscas la superficie exacta, verás que las fuentes oficiales no coinciden, por eso aquí no la damos.",
   "Para sostener al gobierno se cobraron contribuciones que hoy suenan insólitas. El INEHRM registra que se exigió un peso mensual por cada perro, con multas de hasta 20 pesos y la muerte del animal si no se pagaba, y que uno de los impuestos más recordados fue el que se cobraba por cada puerta o ventana. El Plan de Ayutla, proclamado el 1 de marzo de 1854, terminó con ese gobierno: Santa Anna renunció a la presidencia en Perote el 12 de agosto de 1855 y se embarcó en Veracruz el 18 de agosto.",
   "Quince años antes, otra cuenta pendiente con el extranjero le había costado una pierna. En la llamada Guerra de los Pasteles, Francia reclamaba más de seiscientos mil pesos, entre ellos los de un pastelero francés de apellido Remontel que decía que el gobierno le debía más de sesenta mil. Durante el bombardeo de Veracruz, Santa Anna perdió la pierna izquierda. El 9 de marzo de 1839 se firmó la paz, y México aceptó pagar lo que pedían los franceses, con un adelanto de doscientos mil pesos, según el material de la Secretaría de Educación Pública."
  ],
  "dato_curioso": "En 1853 y 1854, tener perro te costaba un peso al mes; si no pagabas, la multa llegaba a 20 pesos y el animal era sacrificado (INEHRM).",
  "cifras": [
   {
    "valor": "10 000 000 de pesos",
    "etq": "Precio que Estados Unidos pagó a México por La Mesilla (Tratado del 30 de diciembre de 1853)",
    "estado": "oficial",
    "fuente": "INEHRM, La Dictadura. El último gobierno de Santa Anna",
    "url": "https://www.inehrm.gob.mx/es/inehrm/La_Dictaduta_El_ultimo_Gobierno_de_Antonio_Lopez_de_Santa_Anna"
   },
   {
    "valor": "60 000 pesos anuales",
    "etq": "Sueldo que el Consejo de Estado otorgó a Santa Anna el 1 de diciembre de 1853",
    "estado": "oficial",
    "fuente": "INEHRM, La Dictadura",
    "url": "https://www.inehrm.gob.mx/es/inehrm/La_Dictaduta_El_ultimo_Gobierno_de_Antonio_Lopez_de_Santa_Anna"
   },
   {
    "valor": "1 peso al mes",
    "etq": "Impuesto por cada perro; multa de hasta 20 pesos por no pagarlo",
    "estado": "oficial",
    "fuente": "INEHRM, La Dictadura",
    "url": "https://www.inehrm.gob.mx/es/inehrm/La_Dictaduta_El_ultimo_Gobierno_de_Antonio_Lopez_de_Santa_Anna"
   },
   {
    "valor": "más de 600 000 pesos",
    "etq": "Reclamación de Francia que llevó a la Guerra de los Pasteles (1838-1839); adelanto pactado: 200 000 pesos",
    "estado": "oficial",
    "fuente": "SEP, «Por culpa de un pastelero»",
    "url": "https://nuevaescuelamexicana.sep.gob.mx/contenido/coleccion/5632-por-culpa-de-un-pastelero/"
   }
  ],
  "fuentes": [
   {
    "nombre": "Raúl González Lezama, «La Dictadura. El último gobierno de Antonio López de Santa Anna», INEHRM",
    "url": "https://www.inehrm.gob.mx/es/inehrm/La_Dictaduta_El_ultimo_Gobierno_de_Antonio_Lopez_de_Santa_Anna"
   },
   {
    "nombre": "«Por culpa de un pastelero», Nueva Escuela Mexicana Digital, Secretaría de Educación Pública",
    "url": "https://nuevaescuelamexicana.sep.gob.mx/contenido/coleccion/5632-por-culpa-de-un-pastelero/"
   }
  ],
  "actualizado": "9 de octubre de 2026"
 },
 {
  "id": "partida-secreta",
  "seccion": "Hechos",
  "icono": "🗝️",
  "titulo": "La partida secreta: 104 años en la Constitución y una reforma que la prohibió en 2021",
  "balazo": "Hasta mayo de 2021, la Constitución permitía que el Presupuesto de Egresos tuviera partidas secretas; hoy las prohíbe con una sola línea.",
  "cuerpo": [
   "El texto que estuvo vigente hasta 2021 en la fracción IV del artículo 74 decía: «No podrá haber otras partidas secretas, fuera de las que se consideren necesarias, con ese carácter, en el mismo presupuesto; las que emplearán los secretarios por acuerdo escrito del Presidente de la República». Así lo transcribe el cuadro comparativo del dictamen del Senado, que lo pone al lado del texto nuevo.",
   "Según la exposición de motivos de la iniciativa que presentó el diputado Pablo Gómez Álvarez (Gaceta Parlamentaria, 20 de noviembre de 2018), la figura entró a la Constitución el 14 de enero de 1917, en el artículo 65, y pasó a la fracción IV del artículo 74 el 6 de diciembre de 1977. La misma iniciativa afirma que en 1994, 1995 y 1996 la partida secreta se autorizó en 650 millones de pesos por año y que se canceló en el presupuesto de 1998, aprobado en diciembre de 1997.",
   "La reforma pasó sin un solo voto en contra: 437 a favor en la Cámara de Diputados (25 de abril de 2019) y 94 a favor en el Senado (11 de marzo de 2021). Luego la aprobaron 18 legislaturas locales y el decreto se publicó en el Diario Oficial de la Federación el 17 de mayo de 2021. Desde entonces, el párrafo cuarto de la fracción IV del artículo 74 dice: «No podrá haber partidas secretas en el Presupuesto de Egresos de la Federación»."
  ],
  "dato_curioso": "Entre el voto de la Cámara de Diputados y el del Senado pasaron 686 días, casi dos años, para una reforma que nadie votó en contra.",
  "cifras": [
   {
    "valor": "650 millones de pesos por año (1994, 1995 y 1996)",
    "etq": "Monto de la partida secreta según la exposición de motivos de la iniciativa (cifra citada por el legislador, no tomada del PEF de esos años)",
    "estado": "oficial",
    "fuente": "Iniciativa del Dip. Pablo Gómez Álvarez, Gaceta Parlamentaria 20-11-2018",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/proceso/docleg/64/250_DOF_17may21.pdf"
   },
   {
    "valor": "437 votos a favor, 0 en contra",
    "etq": "Votación en la Cámara de Diputados, 25 de abril de 2019",
    "estado": "oficial",
    "fuente": "Proceso legislativo del decreto DOF 17-05-2021",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/proceso/docleg/64/250_DOF_17may21.pdf"
   },
   {
    "valor": "94 votos a favor, 0 en contra",
    "etq": "Votación en el Senado, 11 de marzo de 2021",
    "estado": "oficial",
    "fuente": "Proceso legislativo del decreto DOF 17-05-2021",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/proceso/docleg/64/250_DOF_17may21.pdf"
   },
   {
    "valor": "686 días",
    "etq": "Entre la votación en Diputados (25-04-2019) y la del Senado (11-03-2021); operación: diferencia de fechas",
    "estado": "derivado",
    "fuente": "Proceso legislativo del decreto DOF 17-05-2021",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/proceso/docleg/64/250_DOF_17may21.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "Decreto que reforma el artículo 74 de la Constitución, en materia de partidas secretas, DOF 17-05-2021 (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/ref/dof/CPEUM_ref_250_17may21.pdf"
   },
   {
    "nombre": "Proceso legislativo del decreto DOF 17-05-2021: iniciativa, dictámenes, votaciones y declaratoria (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/proceso/docleg/64/250_DOF_17may21.pdf"
   },
   {
    "nombre": "Constitución Política de los Estados Unidos Mexicanos, texto vigente (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
   }
  ],
  "actualizado": "2 de junio de 2026"
 },
 {
  "id": "ovalle-segalmex-asf-fgr",
  "seccion": "Personajes",
  "icono": "🌽",
  "titulo": "Segalmex: lo que la ASF dejó por aclarar y lo que dicen la FGR y el gobierno",
  "balazo": "Dos auditorías a Segalmex suman más de 9 mil millones de pesos por aclarar; la FGR ha procesado a exfuncionarios y su exdirector no aparece en los comunicados.",
  "cuerpo": [
   "Ignacio Ovalle Fernández dirigió Seguridad Alimentaria Mexicana (Segalmex) hasta el 19 de abril de 2022. Ese día, el gobierno informó que Leonel Cota Montaño lo sustituía y que Ovalle pasaba a coordinar el INAFED, en Gobernación. Las auditorías de la ASF revisan a la institución y no nombran a su titular. Para la Cuenta Pública 2019, la ASF dejó 3,396,253,452.70 pesos pendientes por aclarar en la auditoría 283-DE a Segalmex; para la 2020, 5,640,592,176.10 pesos en la auditoría 327-DE. Entre otras cosas, en 2019 la ASF no pudo constatar la existencia física de maíz registrado por 1,496,246.2 miles de pesos.",
   "En la Cuenta Pública 2020, la ASF observó que Segalmex compró en junio de 2020 cien mil títulos de certificados bursátiles fiduciarios privados por 100,000.0 miles de pesos. También vio que Liconsa compró certificados de ese tipo por 850,000.0 miles de pesos entre 2019 y 2020, en contra de los lineamientos para el manejo de las disponibilidades financieras de las paraestatales. El 5 de septiembre de 2024, Gobernación, Hacienda y la Función Pública informaron que se recuperaron 955 millones de pesos invertidos de forma ilícita en bonos bursátiles.",
   "En ese mismo comunicado, la Función Pública precisó que de 9,500 millones de pesos observados en 2019 y 2020 se aclararon 4,700 millones y que las observaciones de auditoría no son, por sí mismas, desvío. La Procuraduría Fiscal reportó 156 denuncias, 47 personas investigadas con orden de aprehensión y 26 vinculadas a proceso. La FGR, por ejemplo, obtuvo en 2022 la vinculación a proceso de René «G», extitular de Administración y Finanzas de Liconsa. En los documentos oficiales consultados no aparece ninguna imputación contra Ovalle. Eso no prueba que no haya una investigación: solo que no se ha hecho pública."
  ],
  "dato_curioso": "En 2021, la propia Segalmex denunció ante la FGR gastos de operación sin comprobar por 29,495.7 miles de pesos, y la FGR determinó el «no ejercicio de la acción penal», según la ASF.",
  "cifras": [
   {
    "valor": "3,396,253,452.70 pesos",
    "etq": "Pendiente por aclarar, auditoría 283-DE a Segalmex, Cuenta Pública 2019",
    "estado": "oficial",
    "fuente": "ASF, auditoría 283-DE, Cuenta Pública 2019",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2019c/Documentos/Auditorias/2019_0283_a.pdf"
   },
   {
    "valor": "5,640,592,176.10 pesos",
    "etq": "Pendiente por aclarar, auditoría 327-DE a Segalmex, Cuenta Pública 2020",
    "estado": "oficial",
    "fuente": "ASF, auditoría 327-DE, Cuenta Pública 2020",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0327_a.pdf"
   },
   {
    "valor": "9,036,845,628.80 pesos",
    "etq": "Suma de lo pendiente por aclarar en las dos auditorías de gestión financiera a Segalmex (3,396,253,452.70 + 5,640,592,176.10)",
    "estado": "derivado",
    "fuente": "ASF, auditorías 283-DE (CP 2019) y 327-DE (CP 2020)",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0327_a.pdf"
   },
   {
    "valor": "1,496,246.2 miles de pesos",
    "etq": "Inventario de maíz cuya existencia física la ASF no pudo constatar (31 de diciembre de 2019)",
    "estado": "oficial",
    "fuente": "ASF, auditoría 283-DE, Cuenta Pública 2019",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2019c/Documentos/Auditorias/2019_0283_a.pdf"
   },
   {
    "valor": "950,000.0 miles de pesos",
    "etq": "Certificados bursátiles privados comprados por Segalmex (100,000.0) y Liconsa (850,000.0), según la ASF",
    "estado": "derivado",
    "fuente": "ASF, auditorías 327-DE y 330-DE, Cuenta Pública 2020",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0330_a.pdf"
   },
   {
    "valor": "955 millones de pesos",
    "etq": "Recursos recuperados de inversiones en bonos bursátiles, según el gobierno federal",
    "estado": "oficial",
    "fuente": "Segob, SHCP y SFP, comunicado del 5 de septiembre de 2024",
    "url": "https://www.gob.mx/segob/prensa/informan-segob-shcp-y-sfp-sobre-el-caso-segalmex?idiom=es"
   },
   {
    "valor": "156 denuncias, 47 investigados, 26 vinculados a proceso",
    "etq": "Saldo penal del caso Segalmex reportado por la Procuraduría Fiscal",
    "estado": "oficial",
    "fuente": "Segob, SHCP y SFP, comunicado del 5 de septiembre de 2024",
    "url": "https://www.gob.mx/segob/prensa/informan-segob-shcp-y-sfp-sobre-el-caso-segalmex?idiom=es"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Cuenta Pública 2019, auditoría de cumplimiento 2019-1-08JBP-19-0283-2020 (283-DE), Gestión Financiera de Segalmex; dictamen del 28 de enero de 2021",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2019c/Documentos/Auditorias/2019_0283_a.pdf"
   },
   {
    "nombre": "ASF, Cuenta Pública 2020, auditoría de cumplimiento 2020-1-08JBP-19-0327-2021 (327-DE), Gestión Financiera de Segalmex; dictamen del 28 de enero de 2022",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0327_a.pdf"
   },
   {
    "nombre": "ASF, Cuenta Pública 2020, auditoría de cumplimiento forense 2020-2-08VST-23-0330-2021, Gestión Financiera de Liconsa",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0330_a.pdf"
   },
   {
    "nombre": "Segalmex, «Presidente de la República designa nuevos nombramientos», 19 de abril de 2022",
    "url": "https://www.gob.mx/segalmex/articulos/presidente-de-la-republica-designa-nuevos-nombramientos-299592?idiom=es"
   },
   {
    "nombre": "Segob, SHCP y SFP, «Informan Segob, SHCP y SFP sobre el caso Segalmex», 5 de septiembre de 2024",
    "url": "https://www.gob.mx/segob/prensa/informan-segob-shcp-y-sfp-sobre-el-caso-segalmex?idiom=es"
   },
   {
    "nombre": "FGR, Comunicado 530/22, «FGR obtiene vinculación a proceso por el caso SEGALMEX», 1 de noviembre de 2022",
    "url": "https://www.gob.mx/fgr/prensa/comunicado-fgr-530-22-fgr-obtiene-vinculacion-a-proceso-por-el-caso-segalmex"
   }
  ],
  "actualizado": "5 de septiembre de 2024"
 },
 {
  "id": "juarez-suspension-de-pagos-1861",
  "seccion": "Historia",
  "icono": "⚓",
  "titulo": "1861: el año en que México dejó de pagar y Europa mandó barcos",
  "balazo": "La ley del 17 de julio de 1861 suspendió el pago de la deuda externa; tres meses después, España, Francia e Inglaterra firmaron en Londres un acuerdo para cobrar.",
  "cuerpo": [
   "En mayo de 1861 el erario estaba en bancarrota. El INEHRM relata que el 7 de mayo, mientras la Cámara de Diputados revisaba las credenciales de Sebastián Lerdo de Tejada, la sesión iba a suspenderse porque anochecía y no había dinero para alumbrar el recinto; los diputados pusieron sobre la mesa el dinero que traían en los bolsillos para poder seguir. Ese mismo mes, el Congreso aceptó suspender los pagos de la deuda interior, pero no los de la externa (decreto publicado el 29 de mayo).",
   "El 17 de julio de 1861 se promulgó un nuevo decreto: la moratoria en los pagos de la deuda externa. El representante inglés, Charles Wyke, y el francés, Alphonse Dubois de Saligny, exigieron que se derogara y fijaron como plazo el 25 de julio a las 4 de la tarde. Al no obtener respuesta, arriaron las banderas de sus legaciones, señal de que rompían relaciones.",
   "El 31 de octubre de 1861, Inglaterra, Francia y España firmaron la Convención de Londres. La Secretaría de la Defensa Nacional explica que su objetivo era ocupar las principales fortalezas de la costa mexicana para captar los ingresos de las aduanas y cobrar la deuda. Juárez buscó un arreglo por separado con Inglaterra; el Congreso rechazó el acuerdo firmado el 21 de noviembre por considerarlo demasiado oneroso, y dos días después el presidente derogó el decreto del 17 de julio. Ya era tarde: la escuadra española llegó a Veracruz el 8 de diciembre de 1861, los ingleses el 6 de enero de 1862 y los franceses al día siguiente.",
   "Lo que cada potencia pedía muestra el tamaño de la cuenta. Según el INEHRM, Inglaterra exigía 40% de los ingresos de las aduanas para una deuda de cincuenta millones de pesos, más 750 000 pesos sustraídos durante la Guerra de Reforma. Francia reclamaba doce millones de pesos por los bonos que el gobierno de Miguel Miramón había contratado con la casa Jecker, que no había entregado más de 750 000 pesos. España e Inglaterra se retiraron tras los Tratados de La Soledad (19 de febrero de 1862); Francia siguió adelante con la intervención."
  ],
  "dato_curioso": "El 7 de mayo de 1861 la Cámara de Diputados no tenía con qué pagar la luz: los diputados juntaron el dinero de sus bolsillos para seguir sesionando (INEHRM).",
  "cifras": [
   {
    "valor": "50 000 000 de pesos",
    "etq": "Deuda con los británicos según la reclamación inglesa, más 750 000 pesos sustraídos en la Guerra de Reforma",
    "estado": "oficial",
    "fuente": "INEHRM, Cinco de mayo. Las razones de la victoria",
    "url": "https://www.inehrm.gob.mx/work/models/inehrm/Resource/440/1/images/5mayo.pdf"
   },
   {
    "valor": "12 000 000 de pesos",
    "etq": "Reclamación francesa por los bonos Jecker; la casa Jecker había entregado no más de 750 000 pesos",
    "estado": "oficial",
    "fuente": "INEHRM, Cinco de mayo. Las razones de la victoria",
    "url": "https://www.inehrm.gob.mx/work/models/inehrm/Resource/440/1/images/5mayo.pdf"
   },
   {
    "valor": "40%",
    "etq": "Parte de los ingresos de las aduanas que Inglaterra exigía para cobrar su deuda",
    "estado": "oficial",
    "fuente": "INEHRM, Cinco de mayo. Las razones de la victoria",
    "url": "https://www.inehrm.gob.mx/work/models/inehrm/Resource/440/1/images/5mayo.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "Raúl González Lezama, Cinco de mayo. Las razones de la victoria, INEHRM, 2012",
    "url": "https://www.inehrm.gob.mx/work/models/inehrm/Resource/440/1/images/5mayo.pdf"
   },
   {
    "nombre": "«La Intervención Francesa», Secretaría de la Defensa Nacional",
    "url": "https://www.gob.mx/defensa/documentos/la-intervencion-francesa"
   },
   {
    "nombre": "«#AGNRecuerda el 150 aniversario del triunfo de la República liberal», Archivo General de la Nación, 19 de junio de 2017",
    "url": "https://www.gob.mx/agn/articulos/agnrecuerda-el-150-aniversario-del-triunfo-de-la-republica-liberal"
   }
  ],
  "actualizado": "9 de octubre de 2026"
 },
 {
  "id": "fobaproa-ipab",
  "seccion": "Hechos",
  "icono": "🏦",
  "titulo": "Fobaproa-IPAB: la ley de 1999 y los 35,553 millones que el PEF 2026 le reserva",
  "balazo": "La Ley de Protección al Ahorro Bancario cumple 27 años y su costo sigue apareciendo, año con año, en un ramo propio del Presupuesto de Egresos.",
  "cuerpo": [
   "La Ley de Protección al Ahorro Bancario se publicó en el Diario Oficial de la Federación el 19 de enero de 1999. Su artículo 2o. creó el Instituto para la Protección al Ahorro Bancario (IPAB), un organismo descentralizado, y su artículo 11 fija hoy el seguro de depósitos: el IPAB paga hasta 400 mil unidades de inversión (UDIS) por persona, física o moral, en una misma institución.",
   "Los artículos transitorios ordenaron extinguir el fideicomiso del artículo 122 de la Ley de Instituciones de Crédito (el Fobaproa); el IPAB asumió las operaciones de saneamiento. Pero el Octavo transitorio, fracción III, dejó dicho: «No se aprueba la solicitud de consolidar a la deuda pública las obligaciones contraídas por los Fondos señalados». Y el artículo 47 manda que la Cámara de Diputados prevea «en un ramo específico» del Presupuesto lo que el IPAB requiera.",
   "Ese ramo es el 34. En el Presupuesto de Egresos de la Federación 2026 (DOF 21 de noviembre de 2025) recibe 35,553,400,900 pesos, de los cuales 35,553,400,000 son para «obligaciones surgidas de los programas de apoyo a ahorradores» y 900 pesos para deudores. Además, el IPAB refinancia su deuda en el mercado: para octubre-diciembre de 2026 prevé colocar 64,400 millones de pesos en Bonos de Protección al Ahorro, con vencimientos por 22,205 millones, para una colocación neta de 42,195 millones. Su estrategia declarada es «mantener en términos reales el monto de sus pasivos netos»."
  ],
  "dato_curioso": "El séptimo transitorio de la ley de 1999 prevé que, si las auditorías hallaban préstamos donados a «entidades de interés público que reciban financiamiento público», esas entidades debían devolverlos con cargo a su propio financiamiento público.",
  "cifras": [
   {
    "valor": "35,553,400,900 pesos",
    "etq": "Ramo General 34, Programas de Apoyo a Ahorradores y Deudores de la Banca, PEF 2026",
    "estado": "oficial",
    "fuente": "PEF 2026, DOF 21-11-2025",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "valor": "97.4 millones de pesos por día",
    "etq": "Ramo 34 de 2026 entre 365 días; operación: 35,553,400,900 ÷ 365",
    "estado": "derivado",
    "fuente": "PEF 2026",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "valor": "400 mil UDIS",
    "etq": "Tope del seguro de depósitos por persona y por institución (art. 11 LPAB)",
    "estado": "oficial",
    "fuente": "Ley de Protección al Ahorro Bancario",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LPAB.pdf"
   },
   {
    "valor": "42,195 millones de pesos",
    "etq": "Colocación neta de Bonos de Protección al Ahorro, octubre-diciembre de 2026 (64,400 menos vencimientos por 22,205)",
    "estado": "oficial",
    "fuente": "IPAB, Boletín de Prensa 05-2026",
    "url": "https://www.gob.mx/ipab/prensa/boletin-de-prensa-05-2026"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley de Protección al Ahorro Bancario, DOF 19-01-1999, texto vigente (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LPAB.pdf"
   },
   {
    "nombre": "Presupuesto de Egresos de la Federación 2026, DOF 21-11-2025 (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "nombre": "IPAB, Boletín de Prensa 05-2026, 25 de septiembre de 2026",
    "url": "https://www.gob.mx/ipab/prensa/boletin-de-prensa-05-2026"
   }
  ],
  "actualizado": "25 de septiembre de 2026"
 },
 {
  "id": "lozoya-agronitrogenados-odebrecht",
  "seccion": "Personajes",
  "icono": "🏭",
  "titulo": "Emilio Lozoya y la planta que Pemex compró tras 14 años sin operar",
  "balazo": "La ASF revisó la compra de Agro Nitrogenados y la FGR lleva desde 2017 un expediente por Odebrecht: esto es lo que dicen los documentos.",
  "cuerpo": [
   "El 20 de diciembre de 2013, Pemex compró por medio de sus filiales los activos de Agro Nitrogenados, S.A. de C.V., en 275.0 millones de dólares (5,427,235.0 miles de pesos, según la ASF). Así lo reconstruye la Auditoría Superior de la Federación en su auditoría de desempeño 469-DE a Pemex Fertilizantes, de la Cuenta Pública 2018. Para entonces, los consejos de las filiales habían autorizado hasta 275 millones de dólares para la compra y otros 200 millones para rehabilitar la planta.",
   "Una semana antes de la compra, el 13 de diciembre de 2013, el INDAABIN fijó el valor de la empresa en 292 millones de dólares, pero advirtió que, «después de estar inactiva durante 14 años», la planta requería «una gran inversión para la rehabilitación y puesta en marcha». En septiembre de 2014, Nafin prestó hasta 390.0 millones de dólares para el proyecto. La ASF anotó que las plantas seguían sin operar al cierre de 2018 y que la empresa no había generado, con su operación, los recursos para sostenerse. Son conclusiones de una auditoría, no una sentencia.",
   "En el caso Odebrecht, la FGR informó en febrero de 2019 que la constructora y Braskem reconocieron ante un tribunal de Nueva York, en diciembre de 2016, pagos por 6 millones de dólares a «oficiales de alto nivel» de Pemex, y que Emilio Lozoya, exdirector general de Pemex, fue entrevistado como imputado en agosto de 2017 y no quiso declarar. En octubre de 2021, la FGR lo señaló como uno de los principales responsables de los casos Odebrecht y Agronitrogenados, dijo que se acogió al criterio de oportunidad y que «sigue siendo procesado». Es una acusación, no una condena: mientras no haya sentencia firme, se presume inocente.",
   "Aparte, por la vía administrativa, la Función Pública lo inhabilitó en mayo de 2019 por 10 años para el servicio público porque omitió una cuenta bancaria en su declaración patrimonial. La Sala Superior del Tribunal Federal de Justicia Administrativa confirmó la sanción en febrero de 2020. Es el primer exdirector de Pemex inhabilitado, según la propia dependencia."
  ],
  "dato_curioso": "El estudio de la consultora Booz & Co. que sirvió para valuar el proyecto advertía, según la ASF, que «la probabilidad de destruir valor económico es alta».",
  "cifras": [
   {
    "valor": "275.0 millones de dólares (5,427,235.0 miles de pesos)",
    "etq": "Precio de los activos de Agro Nitrogenados pagado el 20 de diciembre de 2013",
    "estado": "oficial",
    "fuente": "ASF, auditoría 469-DE, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018c/Documentos/Auditorias/2018_0469_a.pdf"
   },
   {
    "valor": "292 millones de dólares (3,800.0 millones de pesos)",
    "etq": "Dictamen valuatorio del INDAABIN, 13 de diciembre de 2013",
    "estado": "oficial",
    "fuente": "ASF, auditoría 469-DE, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018c/Documentos/Auditorias/2018_0469_a.pdf"
   },
   {
    "valor": "14 años",
    "etq": "Tiempo que la planta llevaba inactiva, según el INDAABIN",
    "estado": "oficial",
    "fuente": "ASF, auditoría 469-DE, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018c/Documentos/Auditorias/2018_0469_a.pdf"
   },
   {
    "valor": "390.0 millones de dólares",
    "etq": "Crédito de Nafin (septiembre de 2014) para reembolsar la compra y rehabilitar la planta",
    "estado": "oficial",
    "fuente": "ASF, auditoría 469-DE, Cuenta Pública 2018",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018c/Documentos/Auditorias/2018_0469_a.pdf"
   },
   {
    "valor": "6,000,000 de dólares",
    "etq": "Pagos que Odebrecht y Braskem reconocieron en EUA a «oficiales de alto nivel» de Pemex",
    "estado": "oficial",
    "fuente": "Comunicado FGR 46/19",
    "url": "https://www.gob.mx/fgr/prensa/comunicado-fgr-46-19-situacion-actual-del-caso-odebrecht"
   },
   {
    "valor": "10 años",
    "etq": "Inhabilitación administrativa por omitir una cuenta en su declaración patrimonial",
    "estado": "oficial",
    "fuente": "Secretaría Anticorrupción y Buen Gobierno, comunicado 014/2020",
    "url": "https://www.gob.mx/buengobierno/prensa/tribunal-confirma-validez-de-sancion-impuesta-por-funcion-publica-a-emilio-lozoya-ex-director-general-de-pemex"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Informe Individual de la Cuenta Pública 2018, auditoría de desempeño 2018-6-90T9I-07-0469-2019 (469-DE), Pemex Fertilizantes",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2018c/Documentos/Auditorias/2018_0469_a.pdf"
   },
   {
    "nombre": "FGR, Comunicado 46/19, «Situación actual del caso ODEBRECHT», 14 de febrero de 2019",
    "url": "https://www.gob.mx/fgr/prensa/comunicado-fgr-46-19-situacion-actual-del-caso-odebrecht"
   },
   {
    "nombre": "FGR, Comunicado 407/21, «FGR informa», 11 de octubre de 2021",
    "url": "https://www.gob.mx/fgr/prensa/comunicado-fgr-407-21-fgr-informa"
   },
   {
    "nombre": "Función Pública (hoy Secretaría Anticorrupción y Buen Gobierno), comunicado 014/2020: el TFJA confirma la sanción a Emilio Lozoya, febrero de 2020",
    "url": "https://www.gob.mx/buengobierno/prensa/tribunal-confirma-validez-de-sancion-impuesta-por-funcion-publica-a-emilio-lozoya-ex-director-general-de-pemex"
   }
  ],
  "actualizado": "11 de octubre de 2021; lo ocurrido en el proceso penal de 2023 a 2026 sigue pendiente de verificar en un documento oficial"
 },
 {
  "id": "limantour-superavit-y-peso-oro",
  "seccion": "Historia",
  "icono": "🪙",
  "titulo": "Limantour: el superávit, el fin de las alcabalas y un peso de 75 centigramos de oro",
  "balazo": "Entre 1895 y 1905, la Hacienda porfiriana cerró sus cuentas con sobrante, quitó los impuestos al paso de mercancías y ató el peso al oro.",
  "cuerpo": [
   "José Yves Limantour, secretario de Hacienda de Porfirio Díaz, se propuso cuatro metas: nivelar el presupuesto, reanudar el servicio de la deuda externa, modernizar el sistema de impuestos librándolo de las alcabalas y resolver el problema bancario. La Historia del Banco de México registra que para 1896 Limantour informó que las tres primeras se habían alcanzado.",
   "La cronología del Porfiriato publicada por el INEHRM consigna que el ejercicio 1894-1895 arrojó un superávit de 2.5 millones de pesos y que, desde entonces y hasta 1910-1911, el superávit se mantuvo, con una reserva acumulada de 80 millones de pesos en marzo de 1911. El 30 de mayo de 1895 Limantour presentó la iniciativa para abolir las alcabalas, los impuestos que se cobraban por mover mercancías de un lugar a otro dentro del país; desaparecieron el 1 de julio de 1896.",
   "Un estudio publicado por la Auditoría Superior de la Federación muestra de dónde venía el dinero: en el ejercicio 1903-1904 los ingresos sumaron 86.5 millones de pesos y el gasto 83.5 millones, y entre 1895 y 1910 los impuestos al comercio exterior representaron en promedio el 46% de los ingresos.",
   "Faltaba la moneda. La plata, que respaldaba al peso, venía perdiendo precio. El 16 de noviembre de 1904 Limantour presentó la iniciativa de reforma, aprobada el 25 de marzo de 1905: un patrón de cambio oro con circulación de plata, en el que el peso equivalía a 75 centigramos de oro puro y debía contener 27 gramos 73 milésimas de plata pura, una relación de 32 a 1. Un decreto del 3 de abril de 1905 creó la Comisión de Cambios y Moneda, que administró el primer acervo monetario del país: el Fondo Regulador de la Circulación Monetaria."
  ],
  "dato_curioso": "Hasta el 1 de julio de 1896, una mercancía pagaba impuesto solo por cruzar de un lugar a otro dentro de México: eran las alcabalas (INEHRM).",
  "cifras": [
   {
    "valor": "2.5 millones de pesos",
    "etq": "Superávit del ejercicio 1894-1895",
    "estado": "oficial",
    "fuente": "INEHRM, Porfirio Díaz y el Porfiriato. Cronología",
    "url": "https://inehrm.gob.mx/work/models/inehrm/Resource/437/1/images/porfirio_porfiriato.pdf"
   },
   {
    "valor": "80 millones de pesos",
    "etq": "Reserva acumulada del tesoro en marzo de 1911",
    "estado": "oficial",
    "fuente": "INEHRM, Porfirio Díaz y el Porfiriato. Cronología",
    "url": "https://inehrm.gob.mx/work/models/inehrm/Resource/437/1/images/porfirio_porfiriato.pdf"
   },
   {
    "valor": "46%",
    "etq": "Peso promedio de los impuestos al comercio exterior en los ingresos totales, 1895-1910",
    "estado": "oficial",
    "fuente": "ASF, Impuestos, democracia y transparencia",
    "url": "https://www.asf.gob.mx/uploads/63_Serie_de_Rendicion_de_Cuentas/Rc2.pdf"
   },
   {
    "valor": "75 centigramos de oro puro",
    "etq": "Equivalencia del peso según la ley monetaria aprobada el 25 de marzo de 1905 (relación oro-plata 32:1)",
    "estado": "oficial",
    "fuente": "AGN, Legajos núm. 5, 2010",
    "url": "https://bagn.archivos.gob.mx/index.php/legajos/article/download/322/315"
   }
  ],
  "fuentes": [
   {
    "nombre": "Pablo Serrano Álvarez, Porfirio Díaz y el Porfiriato. Cronología (1830-1915), INEHRM, 2012, pp. 177-178 y 214-215",
    "url": "https://inehrm.gob.mx/work/models/inehrm/Resource/437/1/images/porfirio_porfiriato.pdf"
   },
   {
    "nombre": "Eduardo Turrent Díaz, Historia del Banco de México, tomo I, cap. 1.2, Banco de México",
    "url": "https://www.banxico.org.mx/elib/hbm/1/1_2.html"
   },
   {
    "nombre": "Omar Velasco Herrera, «La Comisión de Cambios y Moneda», Legajos. Boletín del Archivo General de la Nación, núm. 5, 2010",
    "url": "https://bagn.archivos.gob.mx/index.php/legajos/article/download/322/315"
   },
   {
    "nombre": "Carlos Elizondo Mayer-Serra, Impuestos, democracia y transparencia, Serie Cultura de la Rendición de Cuentas núm. 2, Auditoría Superior de la Federación",
    "url": "https://www.asf.gob.mx/uploads/63_Serie_de_Rendicion_de_Cuentas/Rc2.pdf"
   }
  ],
  "actualizado": "9 de octubre de 2026"
 },
 {
  "id": "origen-ramo-33",
  "seccion": "Hechos",
  "icono": "🗺️",
  "titulo": "Las aportaciones del Ramo 33 nacieron en 1998 con cinco fondos; hoy son ocho",
  "balazo": "Las aportaciones federales, el dinero que la Federación manda a estados y municipios con destino obligado, tienen fecha de nacimiento: el 29 de diciembre de 1997.",
  "cuerpo": [
   "Ese día el Diario Oficial publicó el decreto que añadió a la Ley de Coordinación Fiscal un Capítulo V, «De los Fondos de Aportaciones Federales», con los artículos 25 a 42. Entró en vigor el 1o. de enero de 1998. Desde entonces el artículo 25 define las aportaciones como recursos que la Federación transfiere a estados y municipios «condicionando su gasto» a los objetivos que la ley fija para cada fondo.",
   "El mismo artículo las distingue de las participaciones: se establecen «con independencia» de lo que los capítulos I a IV dicen sobre la participación de estados y municipios en la recaudación federal. El texto vigente muestra cómo creció la lista: las fracciones VI (educación tecnológica y de adultos) y VII (seguridad pública) se adicionaron en el DOF del 31 de diciembre de 1998, y la VIII (fortalecimiento de las entidades federativas), el 27 de diciembre de 2006.",
   "En el Presupuesto de Egresos de la Federación 2026, el Ramo General 33 tiene 1,041,892,906,925 pesos; el Ramo 28, Participaciones, 1,456,045,894,280 pesos. El primer fondo del capítulo hoy se llama Fondo de Aportaciones para la Nómina Educativa y Gasto Operativo (reforma DOF 09-12-2013); los transitorios de 1997 lo llamaban Fondo de Aportaciones para la Educación Básica y Normal."
  ],
  "dato_curioso": "Uno de cada diez pesos del gasto neto total aprobado para 2026 está en el Ramo 33: 10.2 %.",
  "cifras": [
   {
    "valor": "1,041,892,906,925 pesos",
    "etq": "Ramo General 33, Aportaciones Federales, PEF 2026",
    "estado": "oficial",
    "fuente": "PEF 2026, DOF 21-11-2025",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "valor": "10.2 %",
    "etq": "Peso del Ramo 33 en el gasto neto total 2026; operación: 1,041,892,906,925 ÷ 10,193,683,700,000 × 100",
    "estado": "derivado",
    "fuente": "PEF 2026, artículo 2",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   },
   {
    "valor": "5 fondos en 1998, 8 hoy",
    "etq": "Fracciones del art. 25 LCF: VI y VII adicionadas DOF 31-12-1998; VIII, DOF 27-12-2006 (conteo sobre las notas de reforma)",
    "estado": "derivado",
    "fuente": "Ley de Coordinación Fiscal",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LCF.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "Ley de Coordinación Fiscal, texto vigente, con el decreto DOF 29-12-1997 que adicionó el Capítulo V (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/LCF.pdf"
   },
   {
    "nombre": "Presupuesto de Egresos de la Federación 2026, DOF 21-11-2025 (Cámara de Diputados)",
    "url": "https://www.diputados.gob.mx/LeyesBiblio/pdf/PEF_2026.pdf"
   }
  ],
  "actualizado": "21 de noviembre de 2025"
 },
 {
  "id": "robles-sedesol-convenios-universidades",
  "seccion": "Personajes",
  "icono": "🏫",
  "titulo": "Rosario Robles, la Sedesol y los convenios con universidades que auditó la ASF",
  "balazo": "La ASF documentó pagos de la Sedesol a la UAEM sin que se cumplieran las metas; en 2024, la Suprema Corte dejó firme una sentencia que la ASF había impugnado.",
  "cuerpo": [
   "Rosario Robles Berlanga firmó como secretaria de Desarrollo Social, entre otros documentos, las Reglas de Operación de Oportunidades publicadas en el DOF el 30 de diciembre de 2013. En esos años, la Sedesol firmó convenios con universidades públicas al amparo del artículo 1, párrafo quinto, de la Ley de Adquisiciones. Ese artículo permite contratar entre entes públicos sin licitación. En la Cuenta Pública 2014, la ASF hizo una auditoría forense (229, DS-064) al Programa de Pensión para Adultos Mayores. Revisó 24 convenios por 1,284,412.1 miles de pesos.",
   "Uno de esos convenios, con la Universidad Autónoma del Estado de México (UAEM), era para abrir ventanillas e incorporar a 1,600,000 adultos mayores. Su monto máximo pasó de 480,000.0 a 576,000.0 miles de pesos. La ASF concluyó que no se incorporó a 226,779 personas de la meta y que la Sedesol hizo «pagos injustificados» a la UAEM por 68,033.7 miles de pesos. En una revisión paralela, la ASF vio que la UAEM recibió 130,000.0 miles de pesos, pagó a dos empresas 86,770.1 miles de pesos y dejó 16,402.3 miles de pesos en sus cuentas. En total fijó recuperaciones probables por 571,780.2 miles de pesos y emitió 5 pliegos de observaciones. Son presunciones de daño que se tienen que aclarar; no son un robo probado.",
   "La propia ASF escribió en ese informe que llevaba cuatro años consecutivos observando este tipo de contratos sin licitación, que había presentado denuncias de hechos y que «no se han obtenido resultados tangibles». En el terreno penal, el 30 de octubre de 2024 la Primera Sala de la Suprema Corte desechó el amparo directo en revisión 4419/2024 que había promovido la Auditoría Superior de la Federación, y quedó firme la sentencia del tribunal colegiado. En la misma sesión declaró sin materia un recurso de reclamación de María del Rosario Robles Berlanga. La lista oficial no detalla el sentido de esa sentencia, y no localizamos una versión pública de las resoluciones previas. Mientras no exista una condena firme, a ella la ampara la presunción de inocencia."
  ],
  "dato_curioso": "Según la ASF, una de las empresas que operó las ventanillas de la UAEM cobraba 41,432.7 pesos al mes por cada ventanilla.",
  "cifras": [
   {
    "valor": "1,284,412.1 miles de pesos",
    "etq": "24 convenios de la Sedesol revisados por la ASF (Cuenta Pública 2014)",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229 (DS-064), Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "valor": "576,000.0 miles de pesos",
    "etq": "Monto máximo, ya ampliado, del convenio Sedesol–UAEM para las ventanillas de adultos mayores",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "valor": "226,779",
    "etq": "Adultos mayores de la meta que no se incorporaron",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "valor": "68,033.7 miles de pesos",
    "etq": "Pagos injustificados de la Sedesol a la UAEM por la meta no cumplida",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "valor": "571,780.2 miles de pesos",
    "etq": "Recuperaciones probables que determinó la ASF en la auditoría",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "valor": "16,402.3 miles de pesos",
    "etq": "Recursos que la UAEM dejó en sus cuentas bancarias de lo recibido en 2014",
    "estado": "oficial",
    "fuente": "ASF, auditoría forense 229, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "ASF, Informe del Resultado de la Cuenta Pública 2014, auditoría forense 14-0-20100-12-0229 (DS-064), Sedesol, Programa de Pensión para Adultos Mayores; dictamen del 28 de enero de 2016",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0229_a.pdf"
   },
   {
    "nombre": "ASF, auditoría forense 14-4-99015-12-0207 (DS-033), Universidad Autónoma del Estado de México, Cuenta Pública 2014",
    "url": "https://www.asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_0207_a.pdf"
   },
   {
    "nombre": "DOF, 30 de diciembre de 2013: Acuerdo por el que se emiten las Reglas de Operación del Programa Oportunidades 2014 (firma de María del Rosario Robles Berlanga como secretaria de Desarrollo Social)",
    "url": "https://dof.gob.mx/reglas_2014/SEDESOL_301213_13.pdf"
   },
   {
    "nombre": "SCJN, Primera Sala, lista de asuntos fallados en la sesión del 30 de octubre de 2024 (ADR 4419/2024 y recurso de reclamación 492/2024)",
    "url": "https://www.scjn.gob.mx/sites/default/files/listas/documento/2024-10-30/30%20OCTUBRE%202024%20-%20CR%20LISTAS%20SESI%C3%93N%20-%20FALLADOS%20-%20SIN%20DATOS%20SENSIBLES.pdf"
   }
  ],
  "actualizado": "30 de octubre de 2024"
 },
 {
  "id": "banco-de-mexico-1925",
  "seccion": "Historia",
  "icono": "🏦",
  "titulo": "Banco de México, 1925: un banco central pagado con el sobrante del presupuesto",
  "balazo": "El capital del banco salió de los ahorros del gobierno de Calles, y el primer billete, de cinco pesos, se lo quedó el presidente.",
  "cuerpo": [
   "La ley que creó el Banco de México se promulgó el 25 de agosto de 1925. Fijó un capital de 100 millones de pesos en dos series de acciones: la serie A, reservada al gobierno federal, cubría el 51%; la serie B podían suscribirla el propio gobierno, los particulares o los bancos asociados. A cambio, el banco recibió la facultad de crear moneda, tanto acuñando piezas metálicas como emitiendo billetes.",
   "El dinero salió de las cuentas públicas. En 1923 el erario había cerrado con un déficit de 58.7 millones de pesos, y sofocar la rebelión delahuertista costó cerca de 60 millones. Con el secretario de Hacienda Alberto J. Pani, el presupuesto ejercido en 1925 fue de 295.3 millones de pesos y los ingresos sumaron 336.8 millones: el superávit de 41.5 millones fue, según la historia oficial del banco, el cimiento para integrar su capital. La semblanza del propio Banco de México atribuye parte de esos fondos a las economías logradas en el Ejército por el general Joaquín Amaro.",
   "El banco abrió sus puertas el 1 de septiembre de 1925, en una ceremonia encabezada por el presidente Plutarco Elías Calles. Su primer director fue Alberto Mascareñas. Pani le entregó dos cheques contra la Comisión Monetaria con los fondos del capital, y en la Comisión se habían acumulado 42 millones de pesos en monedas metálicas que los empleados sacaron a mano, en sacos de lona, para llevarlas al banco. El gobierno compró el edificio de La Mutua, en 5 de Mayo, por 1.25 millones de pesos, según la Memoria de Hacienda; sigue siendo la oficina matriz del banco."
  ],
  "dato_curioso": "El billete número 1, serie A, del Banco de México fue de cinco pesos y se le regaló al presidente Calles el día de la inauguración, el 1 de septiembre de 1925.",
  "cifras": [
   {
    "valor": "100 millones de pesos",
    "etq": "Capital del Banco de México fijado por la ley del 25 de agosto de 1925",
    "estado": "oficial",
    "fuente": "Historia del Banco de México, t. I, cap. 3.3",
    "url": "https://www.banxico.org.mx/elib/hbm/1/3_3.html"
   },
   {
    "valor": "41.5 millones de pesos",
    "etq": "Superávit del gobierno federal en 1925 (ingresos 336.8 menos egresos 295.3 millones)",
    "estado": "oficial",
    "fuente": "Historia del Banco de México, t. I, cap. 3.2",
    "url": "https://www.banxico.org.mx/elib/hbm/1/3_2.html"
   },
   {
    "valor": "42 millones de pesos",
    "etq": "Monedas metálicas acumuladas en la Comisión Monetaria en agosto de 1925 para el fondo de caja del banco",
    "estado": "oficial",
    "fuente": "Historia del Banco de México, t. I, cap. 3.3",
    "url": "https://www.banxico.org.mx/elib/hbm/1/3_3.html"
   }
  ],
  "fuentes": [
   {
    "nombre": "Banco de México, «Semblanza histórica»",
    "url": "https://www.banxico.org.mx/conociendo-banxico/semblanza-historica-historia-.html"
   },
   {
    "nombre": "Eduardo Turrent Díaz, Historia del Banco de México, tomo I, cap. 3.2, Banco de México",
    "url": "https://www.banxico.org.mx/elib/hbm/1/3_2.html"
   },
   {
    "nombre": "Eduardo Turrent Díaz, Historia del Banco de México, tomo I, cap. 3.3, Banco de México",
    "url": "https://www.banxico.org.mx/elib/hbm/1/3_3.html"
   }
  ],
  "actualizado": "9 de octubre de 2026"
 },
 {
  "id": "casa-blanca-expediente",
  "seccion": "Hechos",
  "icono": "🗂️",
  "titulo": "«Casa Blanca»: el expediente que, según la Función Pública, fue sustituido por una copia",
  "balazo": "Años después de la investigación sobre la «Casa Blanca», la propia Secretaría de la Función Pública denunció la desaparición del expediente original.",
  "cuerpo": [
   "El 11 de marzo de 2021, la Secretaría de la Función Pública informó, en su comunicado 017/2021, que un juez de control vinculó a proceso a tres personas por su presunta responsabilidad en la sustracción del expediente del caso conocido como la «Casa Blanca», sobre el posible conflicto de interés del entonces presidente Enrique Peña Nieto con Grupo Higa.",
   "Según el comunicado, la denuncia se originó en una investigación del Órgano Interno de Control, después de que exfuncionarios señalaran que, antes de entregar la dependencia a la nueva administración, el expediente original se habría sustituido por una copia de la versión pública que presuntamente omitía diversas evidencias. La denuncia, presentada en 2019 ante la Fiscalía Especializada en Combate a la Corrupción, fue por el posible delito de ejercicio ilícito de servicio público.",
   "Los denunciados ocuparon, a finales de la administración anterior, los cargos de Subsecretario de Responsabilidades Administrativas y Contrataciones Públicas, Director General de Denuncias e Investigaciones y Director General Adjunto de Investigaciones. La dependencia, hoy Secretaría Anticorrupción y Buen Gobierno, informó entonces que el asunto seguía en etapa de investigación complementaria. No localizamos un documento oficial posterior con el desenlace del proceso."
  ],
  "dato_curioso": "El comunicado dice que el expediente «no fue archivado de conformidad con la ley en la materia y las normas internas» de la propia Secretaría.",
  "cifras": [
   {
    "valor": "3",
    "etq": "Personas vinculadas a proceso por la presunta sustracción del expediente",
    "estado": "oficial",
    "fuente": "SFP, Comunicado 017/2021",
    "url": "https://www.gob.mx/buengobierno/prensa/vinculan-a-proceso-a-tres-personas-denunciadas-por-la-funcion-publica-por-la-presunta-sustraccion-del-expediente-de-la-casa-blanca"
   }
  ],
  "fuentes": [
   {
    "nombre": "Secretaría de la Función Pública (hoy Anticorrupción y Buen Gobierno), Comunicado 017/2021, 11 de marzo de 2021",
    "url": "https://www.gob.mx/buengobierno/prensa/vinculan-a-proceso-a-tres-personas-denunciadas-por-la-funcion-publica-por-la-presunta-sustraccion-del-expediente-de-la-casa-blanca"
   }
  ],
  "actualizado": "11 de marzo de 2021"
 },
 {
  "id": "gordillo-la-sentencia-reservada",
  "seccion": "Personajes",
  "icono": "🔒",
  "titulo": "Elba Esther Gordillo: cinco años en proceso y una sentencia que se quiso reservar",
  "balazo": "La exdirigente magisterial salió libre en 2018 con una resolución de un tribunal federal que después se intentó guardar cinco años por «seguridad nacional».",
  "cuerpo": [
   "Elba Esther Gordillo Morales fue senadora del PRI de 1997 a 2000, por representación proporcional, y presidió la Comisión de Educación del Senado. Antes fue diputada federal en dos legislaturas y secretaria general del Comité Ejecutivo Nacional del PRI de 1989 a 1995. Así lo registra el Sistema de Información Legislativa de Gobernación. Según el dictamen de la Comisión de Justicia del Senado, el 5 de marzo de 2013 el Juez Sexto de Distrito de Procesos Penales Federales le dictó auto de formal prisión por delincuencia organizada y operaciones con recursos de procedencia ilícita. Era el primer gran paso de un proceso penal; no era una condena.",
   "El expediente dio varias vueltas. El 12 de noviembre de 2013, el Cuarto Tribunal Unitario en Materia Penal del Primer Circuito revocó otro auto de formal prisión que se le había dictado por defraudación fiscal equiparada, por el ISR de 2008, y ordenó reponer el procedimiento porque no se habían admitido las pruebas de su defensa. El 9 de mayo de 2014, para cumplir un amparo, el Juzgado Sexto de Distrito volvió a dictarle formal prisión por delincuencia organizada y por operaciones con recursos de procedencia ilícita (artículo 400 Bis del Código Penal Federal). Así lo informó el Consejo de la Judicatura Federal.",
   "El desenlace llegó en 2018. En el toca penal 156/2018, el Primer Tribunal Unitario en Materia Penal del Primer Circuito la exoneró de los dos delitos al resolver un incidente de sobreseimiento. Lo curioso vino después. Cuando alguien pidió esa sentencia por transparencia, el Comité de Transparencia del Consejo de la Judicatura Federal la reservó por cinco años por «seguridad nacional», porque el caso tocaba delincuencia organizada. El INAI ordenó entregar una versión pública. En esa versión debían quedar tachados, entre otros datos, sus cuentas bancarias, las obras de arte y los nombres de las empresas que le daban servicios personales y médicos. En septiembre de 2019 el Senado constató que la versión pública ya existía. Lo que no está en ningún documento oficial que hayamos podido abrir es el monto exacto que se le imputó."
  ],
  "dato_curioso": "Para entregar la sentencia que la exoneró, el INAI ordenó tachar, entre otros datos, «obras artísticas» y el «nombre de empresas que frecuentaba para servicios personales y médicos».",
  "cifras": [
   {
    "valor": "156/2018",
    "etq": "Toca penal en el que el Primer Tribunal Unitario en Materia Penal del Primer Circuito la exoneró",
    "estado": "oficial",
    "fuente": "Senado, Comisión de Justicia, dictamen del 19-09-2019",
    "url": "http://sil.gobernacion.gob.mx/Archivos/Documentos/2019/10/asun_3937150_20191015_1570723913.pdf"
   },
   {
    "valor": "5 años",
    "etq": "Plazo de reserva por «seguridad nacional» que fijó el Comité de Transparencia del CJF a esa sentencia",
    "estado": "oficial",
    "fuente": "Senado, Comisión de Justicia, dictamen del 19-09-2019",
    "url": "http://sil.gobernacion.gob.mx/Archivos/Documentos/2019/10/asun_3937150_20191015_1570723913.pdf"
   },
   {
    "valor": "ISR del ejercicio 2008",
    "etq": "Impuesto de la causa por defraudación fiscal equiparada, cuyo auto de formal prisión se revocó el 12-11-2013",
    "estado": "oficial",
    "fuente": "CJF, Nota informativa 50/2013",
    "url": "https://www.oaj.gob.mx/documentos/notasInformativas/docsNotasInformativas/2013/notaInformativa50.pdf"
   }
  ],
  "fuentes": [
   {
    "nombre": "Consejo de la Judicatura Federal, Nota informativa DGCS/NI 50/2013, 12-11-2013",
    "url": "https://www.oaj.gob.mx/documentos/notasInformativas/docsNotasInformativas/2013/notaInformativa50.pdf"
   },
   {
    "nombre": "Consejo de la Judicatura Federal, Nota informativa DGCS/NI 55/2014, 09-05-2014",
    "url": "https://www.oaj.gob.mx/documentos/notasInformativas/docsNotasInformativas/2014/notaInformativa55.pdf"
   },
   {
    "nombre": "Senado de la República, Comisión de Justicia (LXIV Legislatura): dictamen sobre la sentencia del toca penal 156/2018, 19-09-2019",
    "url": "http://sil.gobernacion.gob.mx/Archivos/Documentos/2019/10/asun_3937150_20191015_1570723913.pdf"
   },
   {
    "nombre": "Secretaría de Gobernación, Sistema de Información Legislativa: perfil de la senadora Elba Esther Gordillo Morales (LVII Legislatura)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=595"
   }
  ],
  "actualizado": "19 de septiembre de 2019"
 },
 {
  "id": "gomez-urrutia-de-la-casa-de-moneda-al-congreso",
  "seccion": "Personajes",
  "icono": "⛏️",
  "titulo": "Napoleón Gómez Urrutia: de la Casa de Moneda al sindicato minero y al Congreso",
  "balazo": "Antes de dirigir el sindicato minero, estuvo doce años al frente de la institución que acuña las monedas del país.",
  "cuerpo": [
   "Según el Sistema de Información Legislativa (SIL) de Gobernación, Napoleón Gómez Urrutia nació en Monterrey en 1944, estudió economía en la UNAM y se doctoró en Oxford. De 1979 a 1991 fue director general de la Casa de Moneda de México. Después fue secretario general del Sindicato Nacional de Trabajadores Mineros, Metalúrgicos, Siderúrgicos y Similares de 2002 a 2011, y presidente de esa organización de 2012 a 2024. El propio SIL advierte que su perfil se arma con fuentes públicas y que el legislador no lo ha confirmado.",
   "Llegó al Senado en 2018 por Morena, por representación proporcional, y fue senador en las legislaturas LXIV y LXV. Desde el 25 de septiembre de 2018 presidió la Comisión de Trabajo y Previsión Social. Desde ahí, el 28 de febrero de 2024, su comisión aprobó un dictamen para subir el aguinaldo de 15 a 30 días de salario (artículo 87 de la Ley Federal del Trabajo). Ojo: era la aprobación de una comisión, no una ley publicada en el DOF. El 29 de agosto de 2024 rindió protesta como diputado federal de la LXVI Legislatura. El 12 de septiembre de 2025 pidió licencia por tiempo indefinido, según el mismo registro.",
   "Te debemos una parte de la historia. Su salida a Canadá en 2006, las órdenes de aprehensión de aquellos años y el pleito por el fideicomiso que se formó con la venta de Mexicana de Cananea no aparecen en ningún documento oficial público que lo nombre y que hayamos podido abrir. Ese pleito llegó a la Segunda Sala de la Suprema Corte en 2024, en los amparos directos en revisión 4189/2023, 4190/2023 y 4191/2023, pero esas resoluciones se publican con los nombres tachados. Por eso, en esta columna no te damos cifras sobre ese litigio. Si las encontramos en un documento oficial, actualizaremos la columna."
  ],
  "dato_curioso": "El hombre que dirigió el sindicato minero desde 2002 fue, de 1979 a 1991, director general de la Casa de Moneda de México.",
  "cifras": [
   {
    "valor": "1979–1991",
    "etq": "Director general de la Casa de Moneda de México",
    "estado": "oficial",
    "fuente": "SIL-Segob, perfil de diputado (LXVI)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228830"
   },
   {
    "valor": "2002–2011 y 2012–2024",
    "etq": "Secretario general y luego presidente del sindicato minero",
    "estado": "oficial",
    "fuente": "SIL-Segob, perfil de diputado (LXVI)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228830"
   },
   {
    "valor": "12/09/2025",
    "etq": "Inicio de su licencia por tiempo indefinido como diputado federal",
    "estado": "oficial",
    "fuente": "SIL-Segob, perfil de diputado (LXVI)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228830"
   }
  ],
  "fuentes": [
   {
    "nombre": "Secretaría de Gobernación, Sistema de Información Legislativa: perfil del diputado Napoleón Gómez Urrutia (LXVI Legislatura)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9228830"
   },
   {
    "nombre": "Secretaría de Gobernación, Sistema de Información Legislativa: perfil del senador Napoleón Gómez Urrutia (LXIV Legislatura)",
    "url": "http://sil.gobernacion.gob.mx/Librerias/pp_PerfilLegislador.php?Referencia=9222044"
   },
   {
    "nombre": "Senado de la República: «Avanza en Comisión de Trabajo reforma para aumentar aguinaldo de 15 a 30 días de salario», 28-02-2024",
    "url": "https://comunicacionsocial.senado.gob.mx/informacion/comunicados/8300-avanza-en-comision-de-trabajo-reforma-para-aumentar-aguinaldo-de-15-a-30-dias-de-salario"
   },
   {
    "nombre": "SCJN, Segunda Sala: lista de asuntos para la sesión del 13-11-2024 (ADR 4189/2023 y 4191/2023)",
    "url": "https://www.scjn.gob.mx/sites/default/files/listas/documento/2024-10-31/LT%20VER%C3%81N%2013-11-2024.pdf"
   }
  ],
  "actualizado": "12 de septiembre de 2025"
 }
];

  /* Lo que se buscó y no se pudo sostener con un documento oficial. */
  var DESCARTADO = [
 {
  "tema": "Raúl Salinas de Gortari",
  "afirmacion": "Toda la columna (procesos, cuentas en Suiza, partida secreta, «La Paca»)",
  "motivo": "No se pudo abrir ningún documento oficial: los mexicanos solo aparecen en prensa y los extranjeros (GAO, Senado de EE.UU., Justicia de Suiza) están bloqueados en nuestro entorno. Falta de la plataforma: los documentos existen y aún no los integramos."
 },
 {
  "tema": "García Luna",
  "afirmacion": "Estado de la apelación en EE.UU.; empresas y montos de la ficha vieja; búnker, mansiones, yates; testimonios del juicio",
  "motivo": "Sin documento oficial abierto, o las cifras oficiales no coinciden con las de la ficha vieja. Los testimonios son dichos de testigos, no hechos probados."
 },
 {
  "tema": "Elba Esther Gordillo",
  "afirmacion": "Desvío de 2,000-2,600 mdp, compras de lujo, avión, yate, «presidenta vitalicia», crédito fiscal del SAT, devolución de bienes",
  "motivo": "Ningún monto se sostiene en documento oficial; las resoluciones del SAT/TFJA/SCJN localizadas tienen el nombre testado. La ficha vieja además decía que la absolvió la PGR: fue un tribunal."
 },
 {
  "tema": "Napoleón Gómez Urrutia",
  "afirmacion": "55 millones de dólares del fideicomiso de Cananea, exilio de lujo en Vancouver, Interpol y 11 órdenes revocadas",
  "motivo": "No hay documento oficial abierto que lo nombre; los de la SCJN tienen nombres y montos testados y mencionan otro fideicomiso."
 },
 {
  "tema": "Pemexgate",
  "afirmacion": "Multa del IFE al PRI por 1,000 millones de pesos (2003).",
  "motivo": "La resolución existe en el repositorio del INE, pero sus sitios no se pudieron abrir desde nuestro entorno: falta de la plataforma, queda pendiente hasta abrir la resolución."
 },
 {
  "tema": "Amigos de Fox",
  "afirmacion": "Multa del IFE a PAN y PVEM (2003).",
  "motivo": "No se pudo abrir la resolución del IFE ni la sentencia del TEPJF: falta de la plataforma, pendiente."
 },
 {
  "tema": "Casa Blanca",
  "afirmacion": "Resolución de la SFP en agosto de 2016.",
  "motivo": "Fecha equivocada en el material de origen y sin comunicado oficial localizado; la columna se apoya solo en el comunicado 017/2021."
 },
 {
  "tema": "Fobaproa-IPAB",
  "afirmacion": "Saldo actual de los pasivos del IPAB y total pagado desde 1999.",
  "motivo": "Hacienda y el IPAB sí lo publican, pero no se pudo abrir el informe: falta de la plataforma, pendiente."
 },
 {
  "tema": "Partida secreta",
  "afirmacion": "Montos en dólares y acumulados de 1983-2000.",
  "motivo": "Solo aparecen en discursos; no se abrieron los PEF de esos años (DOF no respondió)."
 },
 {
  "tema": "Retratos",
  "afirmacion": "Retratos de dominio público (Wikimedia Commons)",
  "motivo": "Commons no fue accesible desde nuestro entorno; no se pudo comprobar archivo ni licencia. Falta de la plataforma, pendiente."
 },
 {
  "tema": "Santa Anna",
  "afirmacion": "Ocupó la presidencia 11 veces",
  "motivo": "El INEHRM dice seis ocasiones; se usa esa cifra."
 },
 {
  "tema": "Santa Anna",
  "afirmacion": "La Mesilla: 10 millones de dólares y 76,000 km²",
  "motivo": "Las fuentes oficiales hablan de pesos, y la superficie no coincide entre ellas; no se publica."
 },
 {
  "tema": "Santa Anna",
  "afirmacion": "Entierro con honores de la pierna amputada (1842)",
  "motivo": "Sin fuente institucional consultable."
 },
 {
  "tema": "Santa Anna",
  "afirmacion": "Déficit de -4.8% del PIB",
  "motivo": "No existe estimación oficial del PIB de esa época que lo sostenga."
 },
 {
  "tema": "Juárez",
  "afirmacion": "La suspensión de pagos fue por dos años; aprobada 112 a 4; Inglaterra reclamaba casi 70 millones",
  "motivo": "No se pudo abrir la fuente institucional o solo aparece en fuentes no oficiales."
 },
 {
  "tema": "Juárez",
  "afirmacion": "Tratado McLane-Ocampo, fraude de 1871, subordinación a logias",
  "motivo": "Afirmaciones valorativas o sin documento institucional (provienen de Bulnes, 1904)."
 },
 {
  "tema": "Porfirio Díaz",
  "afirmacion": "Primer superávit desde la Independencia; reserva de 62.5 millones oro; deuda al 4%; crédito «AAA»",
  "motivo": "No lo sostiene la fuente institucional (el INEHRM da 80 millones de reserva); la calificación AAA es anacrónica."
 },
 {
  "tema": "Emilio Lozoya Austin",
  "afirmacion": "Recibió 10.5 millones de dólares en sobornos de Odebrecht",
  "motivo": "La cifra de 10.5 millones de dólares viene del acuerdo de culpabilidad de Odebrecht ante el Departamento de Justicia de EUA (diciembre de 2016) y se refiere al total pagado a funcionarios mexicanos, sin atribuirlo a una persona. Desde este entorno no se pudo abrir justice.gov porque el proxy bloquea el dominio. El documento oficial mexicano consultado (Comunicado FGR 46/19) menciona 6 millones de dólares a «oficiales de alto nivel» de Pemex, sin nombrarlos. No se puede atribuir a Lozoya ningún monto como hecho probado."
 },
 {
  "tema": "Emilio Lozoya Austin",
  "afirmacion": "Compraventa con sobreprecio de 200 millones de dólares de la planta Agronitrogenados",
  "motivo": "La auditoría 469-DE de la ASF (Cuenta Pública 2018) da un precio de 275 millones de dólares, un avalúo del INDAABIN de 292 millones de dólares y 200 millones autorizados para rehabilitar la planta. No habla de un sobreprecio de 200 millones de dólares. La prensa cita un sobrecosto de 93.1 millones de dólares de una auditoría de la Cuenta Pública 2015, pero ese informe no se abrió ni se verificó."
 },
 {
  "tema": "Emilio Lozoya Austin",
  "afirmacion": "Planta «chatarra» comprada a AHMSA",
  "motivo": "«Chatarra» es un adjetivo y la regla editorial lo excluye. La ASF habla de dos trenes de urea fuera de operación y de 14 años de inactividad. En el informe consultado, la vendedora es Agro Nitrogenados, S.A. de C.V.; su relación con AHMSA no se verificó en un documento oficial."
 },
 {
  "tema": "Emilio Lozoya Austin",
  "afirmacion": "Episodio del restaurante Hunan (octubre de 2021) y su envío al Reclusorio Norte",
  "motivo": "Solo hay fuentes de prensa. El Comunicado FGR 407/21 no menciona el episodio ni una medida de prisión preventiva."
 },
 {
  "tema": "Emilio Lozoya Austin",
  "afirmacion": "Estado procesal 2023-2026: suspensión del proceso Agronitrogenados en 2023 por la reparación de 216 millones de dólares, reactivación ordenada por un tribunal colegiado en julio de 2026 y vinculación a proceso de su hermana",
  "motivo": "Queda PENDIENTE. Solo se encontró en prensa (La Jornada, Milenio, Infobae). No se localizó la versión pública de las resoluciones ni un comunicado oficial vigente. El Comunicado FGR 242/22 sí existe, pero gob.mx respondió con error 500. La falta es de esta revisión, no se puede atribuir a una dependencia. El último documento oficial verificado es de octubre de 2021."
 },
 {
  "tema": "Rosario Robles Berlanga",
  "afirmacion": "Desvío de más de 7,600 millones de pesos en la «Estafa Maestra»",
  "motivo": "Ningún documento de la ASF consultado consolida esa cifra. Viene de una investigación periodística. Además, las observaciones de la ASF son presunciones por aclarar y no un desvío probado."
 },
 {
  "tema": "Rosario Robles Berlanga",
  "afirmacion": "Convenios con universidades de Edomex, Tabasco y Morelos",
  "motivo": "Solo se verificó en documento oficial el caso de la UAEM (auditorías 229 y 207, Cuenta Pública 2014). No se abrieron los informes de las universidades de Tabasco y Morelos."
 },
 {
  "tema": "Rosario Robles Berlanga",
  "afirmacion": "Pasó 3 años en prisión preventiva en Santa Martha Acatitla y fue absuelta en 2023",
  "motivo": "No se encontró documento oficial accesible sobre la duración ni el lugar de la prisión preventiva, ni sobre la resolución del juez de 2023. Se usó solo lo que consta en la lista oficial de la Primera Sala de la SCJN del 30 de octubre de 2024."
 },
 {
  "tema": "Rosario Robles Berlanga",
  "afirmacion": "Inhabilitación de 10 años por la Función Pública (2019) y su posterior anulación",
  "motivo": "El comunicado de la SFP de noviembre de 2020 que lo menciona no se pudo abrir: gob.mx devolvió solo el menú. Según los extractos del buscador, el comunicado no da el nombre ni deja claro a qué sanción se refiere la «nulidad lisa y llana»."
 },
 {
  "tema": "Ignacio Ovalle Fernández",
  "afirmacion": "Desfalco de más de 15,000 millones de pesos",
  "motivo": "Ningún documento oficial da esa cifra. La Función Pública habló en 2024 de 9,500 millones observados en 2019-2020, de los que aclaró 4,700 millones. Las dos auditorías de gestión financiera a Segalmex suman 9,036.8 millones por aclarar. Nada de eso es un desfalco probado ni se atribuye en lo personal a Ovalle."
 },
 {
  "tema": "Ignacio Ovalle Fernández",
  "afirmacion": "Colocó ilegalmente 950 millones de pesos en títulos bursátiles",
  "motivo": "La cifra coincide con la suma derivada de lo que observó la ASF: 100 millones de Segalmex y 850 millones de Liconsa. Pero los informes no atribuyen la decisión a Ovalle. La versión de que no recordó haber firmado la autorización viene solo de prensa."
 },
 {
  "tema": "Ignacio Ovalle Fernández",
  "afirmacion": "Sin acusación formal de la FGR",
  "motivo": "No se encontró documento oficial que lo afirme ni que lo niegue. La columna solo dice que su nombre no aparece en los comunicados consultados. Tampoco se verificó su salida del INAFED en 2024."
 },
 {
  "tema": "Carlos Romero Deschamps",
  "afirmacion": "Columna completa: Pemexgate (multa de 1,000 millones de pesos al PRI, más de 1,500 millones triangulados), Ferrari Enzo, departamentos en el Bath Club, vuelos de sus perros, muerte en octubre de 2023 y carpetas cerradas o prescritas",
  "motivo": "No se escribió la columna. La resolución del IFE de marzo de 2003 (expediente Q-CFRPAP 01/02) está en el repositorio documental del INE, pero el proxy de este entorno bloquea ese dominio (403), así que no se pudo comprobar la multa ni los montos. Esa falta es de esta revisión, no del INE. No se encontró sentencia del TEPJF accesible. Los lujos familiares, el fallecimiento y el estado de las denuncias de la UIF ante la FGR (2019) solo aparecen en prensa o redes sociales. No se localizó documento oficial que diga si las carpetas se cerraron o prescribieron."
 },
 {
  "tema": "Ignacio Ovalle Fernández",
  "afirmacion": "Director general de Segalmex, Diconsa y Liconsa de 2018 a 2022",
  "motivo": "Solo se verificó su salida, el 19 de abril de 2022, en un comunicado de Segalmex. No se localizó en documento oficial la fecha de su nombramiento ni que haya encabezado también Diconsa y Liconsa."
 },
 {
  "tema": "Hijos de Salinas de Gortari y NXIVM",
  "afirmacion": "Columna completa: Emiliano y Cecilia Salinas Occelli, NXIVM y el caso contra Keith Raniere",
  "motivo": "No se pudo abrir ningún documento oficial de EE.UU. (justice.gov, tribunales federales, PACER y govinfo están bloqueados en nuestro entorno) ni la sentencia SRE-PSC-75/2021 del TEPJF. La afirmación de que la fiscalía señaló a Emiliano Salinas como coconspirador no acusado solo aparece en prensa. Ningún documento localizado los acusa de un delito. Falta de la plataforma: pendiente hasta revisar la transcripción del juicio (EDNY 1:18-cr-00204), el comunicado del DOJ del 27-10-2020 y la sentencia del TEPJF."
 },
 {
  "tema": "Hijos de Salinas de Gortari y NXIVM",
  "afirmacion": "Cecilia Salinas Occelli codirigió ESP en México; reclutamiento de herederos; relación con DOS",
  "motivo": "Ningún documento oficial, ni siquiera un resultado en dominio oficial, lo sostiene. Ponerlos junto a DOS insinuaría un delito que nadie les atribuye."
 },
 {
  "tema": "Fallo por «más de 600 millones» que habría detectado la ASF",
  "afirmacion": "Un tribunal (la SCJN o uno administrativo) dejó sin efecto el pago o la responsabilidad por más de 600 millones de pesos detectados por la ASF.",
  "motivo": "No encontré ninguna resolución así. La que existe es de la SCJN (CC 174/2025, 6 de julio de 2026) y se refiere a 898,633,453.00 pesos observados por la ASE de Guerrero, no por la ASF. La Corte invalidó el informe por falta de competencia, sin juzgar el manejo del dinero. La única resolución sobre responsabilidad es la queja 4/2025-CA (10 de marzo de 2026), que ordenó dejar sin efecto la notificación de un procedimiento por desacato mientras se resolvía el fondo. No encontré resoluciones del TFJA ni del Tribunal de Justicia Administrativa de Guerrero."
 },
 {
  "tema": "Comunicado de prensa SCJN 101/2026",
  "afirmacion": "La Corte difundió el fallo en su comunicado 101/2026.",
  "motivo": "El buscador lo muestra en internet2.scjn.gob.mx (id=8520), pero el servidor devolvió 403 y no pude abrirlo. Por eso no lo cito. El fallo se sostiene con la versión taquigráfica oficial."
 },
 {
  "tema": "«No es exoneración» como frase de los ministros",
  "afirmacion": "Los ministros aclararon que «no es una exoneración».",
  "motivo": "Esa frase textual no aparece en la versión taquigráfica. Lo que sí consta: el ponente dijo que el fallo no exime de fiscalización ni se pronuncia sobre el manejo del dinero, y Espinosa Betanzo dijo que la invalidez no prejuzga sobre irregularidades. La columna usa esas expresiones."
 },
 {
  "tema": "Fecha «julio 2026» y ministro instructor",
  "afirmacion": "La ficha anterior no distinguía entre la resolución de la queja (10 de marzo de 2026) y la del fondo (6 de julio de 2026).",
  "motivo": "Se corrigió con los documentos. Instruyó Javier Laynez Potisek y resolvió el fondo la ponencia de Arístides Rodrigo Guerrero García."
 },
 {
  "tema": "Deudas de CAPAMA, CFE, SAT e ISSSPEG",
  "afirmacion": "El municipio y CAPAMA arrastran una deuda de más de 2,000 mdp, con más de 800 mdp con la CFE y deudas con el SAT y el ISSSPEG.",
  "motivo": "No encontré documento oficial que lo sostenga. Lo único verificado es la observación de la ASF de 2024 sobre 83,420.5 miles de pesos retenidos a trabajadores (ISSSPEG, SUSPEG, mutualista) sin evidencia de entero, y está en la columna como dato curioso."
 },
 {
  "tema": "Presupuesto «más de 4,500 mdp anuales»",
  "afirmacion": "El municipio maneja más de 4,500 mdp al año.",
  "motivo": "No está verificado. La ASE reporta universos de gestión financiera de 4,014,604,066.03 (2021), 4,869,150,735.72 (2022) y 5,071,285,743.04 (2023) pesos, que no coinciden con esa cifra."
 },
 {
  "tema": "Fondos de reconstrucción por Otis y John",
  "afirmacion": "La gestión está bajo escrutinio por fondos de reconstrucción tras Otis (2023) y John (2024).",
  "motivo": "Ningún informe de la ASF dirigido al municipio que revisé audita fondos de reconstrucción. La única mención es que la auditoría 1084 de 2024 registra avances financieros reportados durante una suspensión por huracán en el contrato MAJ/FAISMUN/299-2024/AD."
 },
 {
  "tema": "Soborno de 20,000 pesos en tribuna (13 de octubre de 2020)",
  "afirmacion": "Como diputada federal, confesó en tribuna haber pagado 20,000 pesos al Ministerio Público.",
  "motivo": "Queda fuera del tema de fiscalización y no abrí el Diario de los Debates para verificar la cita textual. No se publica sin ese documento."
 },
 {
  "tema": "Trayectoria y situación actual",
  "afirmacion": "Fue diputada local y federal de 2018 a 2021, fue reelecta para 2024-2027 y pidió licencia para buscar la gubernatura.",
  "motivo": "No lo verifiqué en documentos del INE, del IEPC ni del Congreso. Lo único que consta en documento oficial es la licencia del 20 de abril de 2024, que cita la sentencia de la queja 4/2025-CA. La prensa menciona una licencia reciente para buscar la candidatura a la gubernatura, sin documento oficial abierto. Por eso las columnas no afirman su cargo actual."
 },
 {
  "tema": "Suma de observaciones de la ASF publicada en prensa",
  "afirmacion": "Las observaciones de la ASF suman 282 millones 168 mil pesos en los ejercicios 2021, 2022 y 2024.",
  "motivo": "La cifra no cuadra con los informes. Con los documentos, 2022 + 2023 + 2024 = 237,077,420.40 pesos (derivado), y las auditorías 967 y 968 de 2021 suman 84,256,277.37 pesos, que no se pueden atribuir completos a esta administración."
 },
 {
  "tema": "Cargo partidista de López Beltrán",
  "afirmacion": "Fue secretario de Organización del Comité Ejecutivo Nacional de Morena desde septiembre de 2024 (elegido en el VII Congreso Nacional Extraordinario del 22-09-2024). Renunció el 25-05-2026 para buscar la diputación federal del distrito 6 de Tabasco, y el 15-06-2026 lo sustituyó Manuel Jesús Zavala Salazar como delegado en funciones.",
  "motivo": "Todo esto lo publicó la prensa, que coincide, pero no pude abrir ningún documento oficial que lo confirme. Los sitios del INE (ine.mx y repositoriodocumental.ine.mx) no se pudieron consultar desde este entorno (el proxy los rechaza y el DNS no los resuelve), igual que morena.org. La resolución INE/CG2363/2024, sobre los documentos básicos aprobados en ese congreso, no se pudo abrir. Las sentencias del TEPJF que sí descargué (SUP-JDC-329/2026, SUP-RAP-124/2026, SRE-PSC-261/2024) no lo mencionan. El dato es muy probablemente cierto, pero según la regla editorial queda pendiente hasta abrir el registro de integrantes del CEN de Morena ante el INE (DEPPP). Si falta, es una carencia de esta verificación, no de una dependencia."
 },
 {
  "tema": "Sentencia del TEPJF de octubre de 2026",
  "afirmacion": "La Sala Superior resolvió (según la prensa, el 7-10-2026, expediente SUP-REP-52/2026) que la queja de Movimiento Ciudadano contra López Beltrán por actos anticipados de campaña la resuelva el Consejo Distrital 6 del INE en Tabasco.",
  "motivo": "La sentencia no está publicada en te.gob.mx: probé SUP-REP-0052-2026 y otras variantes del nombre y todas dan 404. Solo se cuenta con la prensa. Además, la resolución es de competencia: no decide el fondo."
 },
 {
  "tema": "Romedic, S.A. de C.V.: contratos",
  "afirmacion": "Romedic obtuvo más de 490 millones de pesos en contratos de los gobiernos de Tabasco (2020-2021, unos 209-216 millones) y de Quintana Roo (diciembre de 2022, cifras de 219, 274 o 304.6 millones según la fuente), con recursos del INSABI (programa E023).",
  "motivo": "No encontré estos contratos en ningún documento oficial que haya podido abrir. Los históricos de CompraNet (compranet.hacienda.gob.mx y compranetinfo) no responden desde este entorno (error 502), y ComprasMX solo cubre de 2025 en adelante. Las cifras salen de MCCI y de la prensa, y no coinciden entre sí. Descargué el informe de la ASF de la Cuenta Pública 2022, auditoría 1614 (Quintana Roo, programa U013), y no nombra a Romedic: su muestra de contratos es otra (SESA-DA-055-2022 y siguientes) y no cubre recursos del E023. Los informes 2021-1547 (Quintana Roo) y 2023-1741 tampoco la mencionan."
 },
 {
  "tema": "Romedic: vínculo con Amílcar Olán",
  "afirmacion": "Romedic se constituyó el 23-01-2020 y sus socios fueron Jorge Amílcar Olán Aparicio y Jorge Luis Olán Rodríguez.",
  "motivo": "La afirmación se apoya en el acta constitutiva o en el Registro Público de Comercio, según la prensa, pero no pude consultar ningún documento oficial de ese registro (SIGER). Sin ese documento no se puede afirmar que la empresa sea de Olán."
 },
 {
  "tema": "Romedic en la lista de distribuidores irregulares de Cofepris",
  "afirmacion": "Romedic estaba boletinada en la lista de distribuidores irregulares de Cofepris desde el 21-12-2022, seis días antes del contrato con Quintana Roo.",
  "motivo": "Abrí el comunicado oficial de Cofepris 72/2022, del 21-12-2022 («Cofepris suma 11 nuevos establecimientos a lista de distribuidores irregulares de medicamentos», gob.mx/cofepris). Confirma 11 establecimientos nuevos, siete de ellos en Tabasco, pero el texto no da sus nombres. La lista está en un enlace acortado (bit.ly/3WqPEdc) que no se pudo abrir, así que no se puede confirmar que Romedic esté en ella. La versión de la lista de abril de 2024 en gob.mx da 404."
 },
 {
  "tema": "ASF sobre Romedic",
  "afirmacion": "Hay auditorías de la ASF sobre los contratos de Romedic con recursos del INSABI.",
  "motivo": "No encontré ningún informe individual de la ASF que nombre a Romedic: la búsqueda en asf.gob.mx no da resultados. Las auditorías al gasto en salud de Quintana Roo que revisé no la mencionan. Que una diputada presentara una denuncia ante la ASF no significa que haya una auditoría ni una observación."
 },
 {
  "tema": "Denuncia de la diputada Pérez-Jaén",
  "afirmacion": "La diputada María Elena Pérez-Jaén Zermeño (PAN) presentó en diciembre de 2023 denuncias ante la FGR y la ASF por la compra de medicamentos de Quintana Roo a Romedic.",
  "motivo": "La nota de Comunicación Social de la Cámara de Diputados existe según los buscadores, pero no se pudo abrir (HTTP 503 y certificado TLS incompleto). Según el extracto, sus cifras vienen de la prensa. Aunque se confirmara, solo acreditaría que se presentó una denuncia, no que haya una investigación ni un hecho probado."
 },
 {
  "tema": "Investigaciones de la FGR",
  "afirmacion": "Hay denuncias ante la Fiscalía Anticorrupción, y la FGR investiga u ordenó la aprehensión de Olán.",
  "motivo": "No encontré ningún comunicado oficial de la FGR. Según la prensa, la fiscal Ernestina Godoy dijo de viva voz el 16-09-2026 que no hay orden de aprehensión contra Olán ni contra López Beltrán. Según la misma prensa, un juez sobreseyó el 28-05-2026 un amparo de Olán porque no existía la orden reclamada, pero no localicé el expediente. La prensa también reporta un amparo de Romedic de enero de 2024 contra la negativa de acceso a una carpeta. Nada de esto se pudo verificar en documentos oficiales, y en todo caso apunta a que no hay acusación formal."
 },
 {
  "tema": "Hacienda/SAT y Portacelis Gas and Oil",
  "afirmacion": "Hacienda o el SAT pidió a la FGR ejercer acción penal contra Portacelis Gas and Oil por 834 millones de pesos de presunto contrabando de combustible (el llamado «huachicol fiscal»), y la empresa estaría ligada a Olán.",
  "motivo": "No hay ningún comunicado de SHCP, SAT, ANAM ni FGR que nombre a Portacelis. La cifra solo aparece, en un sitio oficial, en boca de una senadora del PAN durante una comparecencia (pan.senado.gob.mx), lo que es una afirmación de una legisladora y no un hallazgo de autoridad. El vínculo con Olán viene de la prensa (Reforma y Expansión) a través de un supuesto prestanombres. Según esas mismas notas, Olán no figura como acusado."
 },
 {
  "tema": "UIF",
  "afirmacion": "La UIF analiza operaciones de Romedic, Servicios de Minería Balancán y otras empresas.",
  "motivo": "Solo lo dice TV Azteca. No hay ningún documento ni comunicado de la UIF ni de la SHCP."
 },
 {
  "tema": "Balasto del Tren Maya",
  "afirmacion": "Olán (a través de Grupo Minero El Alicante u otras empresas) vendió balasto a Sedena o a contratistas para los tramos 5, 6 y 7 con un sobreprecio de cerca del 70%, sobornó a laboratoristas y presumió en audios «en seis meses nos ganamos 250 millones».",
  "motivo": "Los audios y la cotización vienen de Latinus y de columnas de opinión. No encontré ningún contrato en CompraNet ni ComprasMX, ni ningún informe de la ASF, que nombre a esas empresas o a Olán. Los informes de la ASF sobre el Tren Maya reportan observaciones generales (incluido balasto fuera de especificación, según la prensa) sin ligarlas a él. Según un punto de acuerdo legislativo, él habría sido subcontratista de otros proveedores, sin contrato directo con el gobierno. La «confirmación de Sedena» que menciona la prensa no la localicé en ningún comunicado oficial. La frase de los audios no es un dato de la plataforma: no se cita."
 },
 {
  "tema": "«El Clan»",
  "afirmacion": "Existe una red de contratismo llamada «El Clan» articulada por amigos de López Beltrán.",
  "motivo": "Es una etiqueta periodística (Latinus y MCCI). Ningún documento oficial usa ese nombre ni establece esa red. Insinuarlo violaría la presunción de inocencia y la regla editorial."
 },
 {
  "tema": "Malecón de Villahermosa (SEDATU)",
  "afirmacion": "Amigos del círculo de Olán obtuvieron contratos de SEDATU por más de 3,000 millones de pesos para el Malecón de Villahermosa.",
  "motivo": "No encontré ningún contrato ni informe de la ASF que vincule a esas empresas con Olán o con López Beltrán. La cifra viene de la ficha retirada y de la prensa."
 },
 {
  "tema": "Denuncia de padres de niños con cáncer",
  "afirmacion": "Padres de niños con cáncer denunciaron a López Beltrán y a Olán ante la FGR.",
  "motivo": "Solo hay un anuncio en la prensa (5-10-2026). No consta que la denuncia se haya presentado, y una denuncia no es una investigación ni una resolución."
 },
 {
  "tema": "Conclusión",
  "afirmacion": "Columna sobre López Beltrán, Olán y los contratos públicos.",
  "motivo": "No se escribe. No logré abrir ni un documento oficial que vincule a Olán o a su familia con contratos públicos concretos (monto, dependencia y fecha), ni ninguna investigación o resolución oficial que nombre a cualquiera de los dos. Hasta el cargo partidista de López Beltrán quedó sin confirmar en el INE, porque su portal no se pudo consultar desde este entorno. Una columna limitada a lo documentado se reduciría a un cargo sin fuente oficial abierta, y cualquier otra cosa insinuaría lo que ningún documento sostiene. Para reabrirla hacen falta: (1) el registro de integrantes del CEN de Morena ante el INE (DEPPP); (2) los contratos de Romedic en CompraNet histórico o en los portales de transparencia de los SESA de Quintana Roo y de la Secretaría de Salud de Tabasco, más el acta en SIGER; (3) la lista en PDF de Cofepris de diciembre de 2022; (4) un comunicado o expediente de FGR, SAT o UIF que nombre a las personas o a las empresas."
 },
 {
  "tema": "Pruebas no testimoniales en el juicio",
  "afirmacion": "Que en el juicio no hubo «pruebas como tal», solo dichos de delincuentes (o, en sentido contrario, que el jurado analizó bitácoras de vuelo, testimonios de agentes de la DEA y documentos patrimoniales).",
  "motivo": "Ninguna de las dos versiones se puede sostener con documento oficial consultado. El comunicado del Departamento de Justicia solo describe testimonios de antiguos miembros del cártel; el expediente 1:19-cr-00576 (EDNY) y sus transcripciones no se pudieron abrir: justice.gov, govinfo.gov y uscourts.gov están bloqueados desde el entorno de la plataforma, y CourtListener no es fuente oficial. Falta de la plataforma, no de ninguna dependencia. Además, «no hubo pruebas» es conceptualmente falso: el testimonio es medio de prueba en ambos sistemas."
 },
 {
  "tema": "Jurisprudencia de la SCJN sobre el coimputado",
  "afirmacion": "Que la Primera Sala de la SCJN prohíbe condenar únicamente con el dicho de un coimputado sin pruebas materiales corroboratorias, y que su declaración tiene «sospecha inicial de falsedad».",
  "motivo": "No se pudo abrir ninguna tesis en sjf2.scjn.gob.mx ni en bj.scjn.gob.mx (protección anti-bots que bloquea el acceso desde el entorno de la plataforma). Los resultados de búsqueda no mostraron una tesis específica sobre el coimputado en el sistema acusatorio. Queda pendiente por falta de la plataforma; no se atribuye omisión a la SCJN, que sí publica su Semanario."
 },
 {
  "tema": "«Testis unus, testis nullus»",
  "afirmacion": "Que en el derecho penal mexicano rige la regla de que un solo testigo no hace prueba y que el testimonio de un coimputado nunca es prueba plena por sí mismo.",
  "motivo": "El CNPP vigente no contiene esa regla: establece valoración libre y lógica (arts. 259, 265, 359, 402). La única regla tasada que se encontró es que nadie puede ser condenado con el solo mérito de su propia declaración (art. 402), que se refiere al acusado, no a un coimputado. La exigencia de corroboración que sí existe está en la LFDO (arts. 35 Bis y 36) y se refiere a la procedencia de beneficios para el colaborador."
 },
 {
  "tema": "Testimonios específicos y montos",
  "afirmacion": "Entregas de 3 y 2 millones de dólares en el restaurante Champs-Élysées por «El Rey» Zambada; pagos mensuales de 1 a 1.5 millones vía «El Grande»; más de 10 millones aportados por «El Lobo»; observaciones de Francisco Cañedo Zavaleta.",
  "motivo": "El comunicado de sentencia del Departamento de Justicia no nombra a los testigos ni da esos montos; solo habla de un restaurante francés frente a la Embajada de EE.UU. El comunicado de detención de 2019 menciona maletines de entre 3 y 5 millones, pero como acusación, no como hecho probado. Sin transcripción oficial accesible, no se publica (falta de la plataforma)."
 },
 {
  "tema": "Dichos sobre terceros (campaña de 2006)",
  "afirmacion": "Que «El Rey» Zambada declaró haber entregado dinero, vía Gabriel Regino, a la campaña presidencial de López Obrador en 2006.",
  "motivo": "No se encontró en documento oficial consultado. Aun si constara en la transcripción, el dicho de un testigo sobre terceros no juzgados no es un hecho probado; publicarlo sin documento sería difamatorio y contrario a la presunción de inocencia."
 },
 {
  "tema": "Frase del juez Cogan",
  "afirmacion": "Cita textual atribuida al juez («Usted tiene una doble vida…»).",
  "motivo": "No aparece en el comunicado oficial consultado y la transcripción de la audiencia de sentencia no estuvo accesible (falta de la plataforma). No se publica una cita textual sin documento."
 },
 {
  "tema": "Instrucciones al jurado sobre testigos cooperantes",
  "afirmacion": "Que en EE.UU. el jurado recibe instrucción de examinar con especial cautela el testimonio de cómplices cooperantes.",
  "motivo": "Se pretendía documentar con las instrucciones modelo del Segundo Circuito y el expediente, pero uscourts.gov, ca2.uscourts.gov y govinfo.gov están bloqueados desde el entorno de la plataforma. Queda pendiente; la columna no lo afirma."
 },
 {
  "tema": "Estado de la apelación",
  "afirmacion": "Que la condena está firme o que sigue apelada ante el Segundo Circuito.",
  "motivo": "Solo hay fuentes no oficiales (dockets de terceros y prensa) sobre la apelación 24-2949; el sitio del Segundo Circuito está bloqueado desde la plataforma. No se afirma ni se niega."
 },
 {
  "tema": "Red de empresas y contratos",
  "afirmacion": "Que empresas ligadas a García Luna obtuvieron al menos 30 contratos del CISEN y el OADPRS por 745.8 millones de dólares, y el litigio de la UIF en Miami por 600 millones.",
  "motivo": "Fuera del tema de esta columna y sin documento oficial abierto en esta investigación; requiere consultar las resoluciones judiciales de Florida y los comunicados de la UIF/FGR antes de publicarse."
 },
 {
  "tema": "Reglas de evidencia de EE.UU.",
  "afirmacion": "Que la «doctrina probatoria dominante» en EE.UU. es la Regla 403 y el plea bargaining «transaccional».",
  "motivo": "Caracterización sin fuente. El texto de la Regla 403 no se pudo abrir (uscourts.gov bloqueado desde el entorno de la plataforma), así que no se puede afirmar que sea la regla que rige la valoración de testigos colaboradores. Solo se verificó la Regla 601 (toda persona es competente para ser testigo)."
 },
 {
  "tema": "Amistad",
  "afirmacion": "García Harfuch y García Luna tienen o tuvieron una relación «estrecha, de amistad».",
  "motivo": "Solo aparece en prensa y en columnas de opinión. Ningún documento oficial que revisamos (perfil del SIL, comunicados del DOJ, Presidencia, Segob y Policía Federal) habla de un trato personal entre ellos. Lo único documentado es la coincidencia institucional: uno fue elemento de la Policía Federal Preventiva y el otro, titular de la SSP. Sin documento, afirmarlo sería un dato inventado."
 },
 {
  "tema": "Vínculos con el entorno de García Luna",
  "afirmacion": "García Harfuch tiene «posibles vínculos con el entorno García Luna».",
  "motivo": "Ningún documento oficial se lo atribuye. Los comunicados del DOJ de 2020 y 2024 nombran como coacusados solo a Luis Cárdenas Palomino y a Ramón Pequeño García, y una búsqueda de «Harfuch» en justice.gov no da resultados. Sin embargo, no pudimos abrir el PDF completo de la acusación sustitutiva porque justice.gov está bloqueado desde el entorno de la plataforma. Es una limitación nuestra, no de ninguna dependencia: lo leímos solo en los fragmentos que devuelve el buscador sobre ese dominio. Insinuar un vínculo así iría contra la presunción de inocencia."
 },
 {
  "tema": "Juicio de Nueva York",
  "afirmacion": "García Harfuch fue mencionado durante el juicio contra García Luna en Brooklyn (2023).",
  "motivo": "No encontramos ningún documento oficial que lo diga: los comunicados del DOJ no lo nombran. Las transcripciones del juicio están en el sistema judicial de Estados Unidos y la plataforma aún no las ha consultado. Queda pendiente por falta de la plataforma, no se le atribuye a ninguna dependencia."
 },
 {
  "tema": "Deslinde público",
  "afirmacion": "García Harfuch dijo que «nunca recibió instrucciones» de García Luna y que solo lo vio «tres o cuatro veces» (enero de 2024).",
  "motivo": "Solo lo encontramos en prensa (Expansión Política, 17 de enero de 2024), de cuando era aspirante, no funcionario. No hallamos versión estenográfica oficial en gob.mx, la SSC capitalina, el Senado ni la Cámara: varias páginas de la SSC y de presidente.gob.mx no respondieron o quedaron bloqueadas desde la plataforma. Es una limitación nuestra, no de ninguna dependencia. Queda pendiente hasta tener la transcripción oficial."
 },
 {
  "tema": "Nombramiento en Guerrero",
  "afirmacion": "García Luna nombró a García Harfuch coordinador de la Policía Federal en Guerrero en 2012.",
  "motivo": "Solo lo dice la prensa, y las fechas no cuadran: el SIL registra el cargo de 2011 a 2014 sin decir quién lo designó, y algunos medios lo fechan en diciembre de 2012, cuando García Luna ya había dejado la SSP. No hay oficio ni comunicado oficial del nombramiento que pudiéramos revisar."
 },
 {
  "tema": "Desvinculación presidencial",
  "afirmacion": "Claudia Sheinbaum (o antes López Obrador) desvinculó públicamente a García Harfuch de García Luna.",
  "motivo": "Solo lo encontramos en notas de prensa y columnas. No hallamos la versión estenográfica oficial: la mañanera del 25 de agosto de 2023 en presidente.gob.mx respondió 403 desde la plataforma, y en la del 9 de enero de 2026 García Harfuch no habla de García Luna. Queda pendiente por falta de la plataforma."
 },
 {
  "tema": "Detención de Cárdenas Palomino en México",
  "afirmacion": "La FGR detuvo a Luis Cárdenas Palomino en 2021 por tortura.",
  "motivo": "El comunicado FGR 253/21 (5 de julio de 2021) informa la detención en Naucalpan de un exservidor público identificado solo como «Luis \"C\"», por probable tortura en hechos de 2012. El nombre completo sale de la prensa y la FGR lo omite, como suele hacer. Por eso no se usa en la columna para identificarlo."
 }
];

  /* Desde el 28-10-2026 la pestaña es un periódico: «Al momento» y
     «Verificado» son noticia (#noticiasDiario); lo demás es la Columna del
     Erario, la opinión (#columnasDiario). La portada (#noticiasPortada) y el
     seguimiento (#noticiasSeguimiento) solo llaman a la nota. */
  var NOTICIA = { 'Al momento': 1, 'Verificado': 1 };
  /* Desde el 29-10-2026 el diario vive en tres páginas (noticias.py, PARTES):
     las columnas completas, en Auditavisión Noticias; el verificador, en
     Verifica una noticia, y los casos abiertos, en Seguimiento. COL es la
     página de las columnas, vacía cuando ya estás en ella. */
  var VERIFICA = document.getElementById('verifica') ? '#verifica' : 'noticias-verifica.html#verifica';
  var raiz = document.getElementById('columnasDiario');
  var raizN = document.getElementById('noticiasDiario');
  var raizP = document.getElementById('noticiasPortada');
  var raizS = document.getElementById('noticiasSeguimiento');
  var COL = (raiz || raizN) ? '' : 'noticias-auditavision.html';
  /* Ronda 99D: fuera del diario, una nota «Al momento» se abre en su página propia, no en el formato anterior. */
  function ligaCol(c) { return (COL && c && c.seccion === 'Al momento') ? 'noticias-al-momento-' + esc(c.id) + '.html' : COL + '#col-' + esc(c.id); }
  var raizH = document.getElementById('noticiasHemeroteca');
  if (!raiz && !raizN && !raizS && !raizH && !document.getElementById('columnasReplicas')) return;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function chip(estado) {
    return '<span class="est-chip est-' + esc(estado) + '">' + esc(estado === 'derivado' ? 'auditada' : estado) + '</span>';
  }
  function figura(c, grande) {
    if (c.imagen) {
      return '<figure class="col-fig"><img src="' + esc(c.imagen.src) + '" alt="' + esc(c.imagen.alt) + '" loading="lazy"' +
        (grande ? '' : ' width="480" height="320"') + '>' +
        '<figcaption>' + esc(c.imagen.credito) + '</figcaption></figure>';
    }
    var il = ILUS[c.seccion] || ['📰', 'tinta'];
    return '<figure class="col-fig col-ilus col-ilus-' + il[1] + '" aria-hidden="true"><span>' + (c.icono || il[0]) + '</span></figure>';
  }

  /* Seguir un caso (pedido del autor, 26-10-2026: «activar una herramienta
     de alarmas, programar cierto tipo de noticias o seguimiento»). Se guarda
     solo en este navegador (localStorage av-sigo: {id: actualizado}); no
     pide correo ni cuenta. Cuando una columna cambia su «actualizado», quien
     la sigue ve el aviso de novedades hasta que la vuelve a abrir. */
  var SIGO_K = 'av-sigo';
  var sigo = (function () { try { return JSON.parse(localStorage.getItem(SIGO_K) || '{}') || {}; } catch (e) { return {}; } })();
  function sigoGuardar() { try { localStorage.setItem(SIGO_K, JSON.stringify(sigo)); } catch (e) { /* sin almacenamiento: se olvida al cerrar */ } }
  function sigue(c) { return Object.prototype.hasOwnProperty.call(sigo, c.id); }
  function novedad(c) { return sigue(c) && sigo[c.id] !== (c.actualizado || ''); }
  function porId(id) { for (var k = 0; k < COLUMNAS.length; k++) if (COLUMNAS[k].id === id) return COLUMNAS[k]; return null; }
  function btnSeguir(c) {
    return '<button type="button" class="col-seguir" data-id="' + esc(c.id) + '" aria-pressed="' + sigue(c) + '">' +
      (sigue(c) ? '🔕 Dejar de seguir este caso' : '🔔 Seguir este caso') + '</button>';
  }
  function panelSigo() {
    var ids = Object.keys(sigo).filter(porId);
    var nuevos = ids.filter(function (id) { return novedad(porId(id)); }).length;
    return '<section class="col-sigo" id="seguimientos" aria-labelledby="colSigoTit">' +
      '<h4 class="col-sigo-tit" id="colSigoTit">🔔 Tus seguimientos' + (nuevos ? ' <span class="col-nuevo">' + nuevos + ' con novedades</span>' : '') + '</h4>' +
      (ids.length ? '<ul>' + ids.map(function (id) {
        var c = porId(id), nov = novedad(c);
        return '<li' + (nov ? ' class="col-sigo-nuevo"' : '') + '><a href="' + ligaCol(c) + '">' + esc(c.titulo) + '</a> <small>' +
          (nov ? '🆕 Actualizada al ' + esc(c.actualizado) + '; la seguías desde la versión del ' + esc(sigo[id] || 'sin fecha') : 'Sin cambios desde el ' + esc(sigo[id] || 'sin fecha')) +
          '</small></li>';
      }).join('') + '</ul>'
        : '<p>Todavía no sigues ningún caso. Abre una columna y toca «🔔 Seguir este caso»: cuando la actualicemos con un documento nuevo, aquí verás el aviso.</p>') +
      '<p class="col-sigo-nota">Se guarda solo en este navegador: no pedimos correo ni cuenta, y nadie más lo ve. Si borras los datos del navegador, se borra la lista.</p>' +
    '</section>';
  }
  function repintarSigo() {
    var viejo = document.getElementById('seguimientos');
    if (viejo) viejo.outerHTML = panelSigo();
  }

  /* «Al momento»: la cuenta con números redondos, como barras a escala. */
  function ejemploHtml(c) {
    var e = c.ejemplo;
    if (!e) return '';
    var num = function (t) { return parseFloat(String(t).replace(/[^0-9.]/g, '')) || 0; };
    var max = Math.max.apply(null, e.filas.map(function (f) { return num(f[1]); }));
    return '<div class="col-ejemplo"><b>🧮 ' + esc(e.tit) + '</b> ' + chip('derivado') + '<p>' + esc(e.txt) + '</p><ul>' +
      e.filas.map(function (f) {
        var w = max ? Math.max(2, Math.round(100 * num(f[1]) / max)) : 0;
        return '<li><span class="col-ej-etq">' + esc(f[0]) + '</span><span class="col-ej-barra"><i style="width:' + w + '%"></i></span>' +
          '<strong>' + esc(f[1]) + '</strong><small>Operación: ' + esc(f[2]) + '</small></li>';
      }).join('') + '</ul>' + (e.nota ? '<p class="col-ej-nota">' + esc(e.nota) + '</p>' : '') + '</div>';
  }
  function datosHtml(c) {
    if (!c.datos || !c.datos.length) return '';
    return '<div class="col-datos"><b>📊 Lo que dicen nuestros datos</b><ul>' + c.datos.map(function (d) {
      return '<li><a href="' + esc(d.url) + '"><span aria-hidden="true">' + d.ico + '</span> ' + esc(d.tx) + ' →</a><small>' + esc(d.de) + '</small></li>';
    }).join('') + '</ul></div>';
  }
  function glosarioHtml(c) {
    if (!c.glosario || !c.glosario.length) return '';
    return '<div class="col-glosa"><b>📖 Si una palabra no te queda clara</b><p>' + c.glosario.map(function (g) {
      return '<a href="' + esc(g.url) + '">' + esc(g.t) + '</a>';
    }).join('') + '</p></div>';
  }
  /* Lo que dice la red: búsquedas armadas, nunca un texto copiado ni redactado
     por nosotros. Se rotulan «sin verificar» y llevan a Contrasta una nota. */
  var RED = [
    ['📰', 'Noticias', function (q) { return 'https://news.google.com/search?q=' + encodeURIComponent(q) + '&hl=es-419&gl=MX&ceid=MX:es-419'; }],
    ['▶️', 'YouTube', function (q) { return 'https://www.youtube.com/results?search_query=' + encodeURIComponent(q); }],
    ['💬', 'X', function (q) { return 'https://x.com/search?q=' + encodeURIComponent(q) + '&f=live'; }],
    ['👥', 'Facebook', function (q) { return 'https://www.facebook.com/search/posts/?q=' + encodeURIComponent(q); }],
    ['📜', 'Diario Oficial', function (q) { return 'https://www.google.com/search?q=' + encodeURIComponent(q + ' site:dof.gob.mx'); }]
  ];
  function redHtml(c) {
    if (!c.red) return '';
    return '<div class="col-red"><b>📡 Lo que dice la red ahora</b>' +
      '<p>Búsquedas ya armadas con «' + esc(c.red) + '». <b>Lo que encuentres ahí no lo verificó Auditavisión</b>: una nota o un video no son un documento oficial.</p>' +
      '<p class="col-red-lista">' + RED.map(function (r) {
        return '<a href="' + esc(r[2](c.red)) + '" target="_blank" rel="noopener noreferrer"><span aria-hidden="true">' + r[0] + '</span> ' + r[1] + ' ↗</a>';
      }).join('') + '</p>' +
      '<p class="col-red-pie">¿Encontraste una nota con cifras? <a href="' + VERIFICA + '">Contrástala con los documentos oficiales →</a></p></div>';
  }
  /* Cómo lo contaron otros medios: titulares, sin verificar (la hemeroteca). */
  function mediosHtml(c) {
    if (!c.medios || !c.medios.length) return '';
    return '<div class="col-medios"><b>🗞️ Cómo lo contaron otros medios</b>' +
      '<p>Titulares tal como los publicaron, <b>sin verificar</b>: son el punto de partida, no la fuente. Lo que consta está en el cotejo de arriba.</p><ul>' +
      c.medios.map(function (m) {
        return '<li><span class="col-medio">' + esc(m.medio) + (m.fecha ? ' · ' + esc(m.fecha) : '') + '</span>' +
          '<a href="' + esc(m.url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(m.titulo) + ' ↗</a></li>';
      }).join('') + '</ul></div>';
  }
  /* La hemeroteca: todas las notas de prensa que ya cotejamos, por medio. */
  function hemeroteca() {
    if (!raizH) return;
    var vistas = {}, porMedio = {}, total = 0;
    var norm = function (u) { return String(u || '').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split(/[?#]/)[0].replace(/\/+$/, ''); };
    COLUMNAS.forEach(function (c) {
      var xs = (c.nota ? [c.nota] : []).concat(c.medios || []);
      xs.forEach(function (m) {
        var k = norm(m.url);
        if (!k || vistas[k]) return;
        vistas[k] = 1; total++;
        var md = String(m.medio).split(' (')[0];
        (porMedio[md] = porMedio[md] || []).push({ m: m, c: c });
      });
    });
    var medios = Object.keys(porMedio).sort(function (a, b) { return porMedio[b].length - porMedio[a].length || a.localeCompare(b, 'es'); });
    raizH.innerHTML = '<p class="nt-hem-resumen"><b>' + total + ' notas de ' + medios.length + ' medios</b>, cada una junto a la nota donde la cotejamos. ' +
      'Si pegas una de estas ligas en el chat del <a href="herramienta-inspector-pregunta.html?modo=periodista">Auditor</a>, te lleva directo a su cotejo.</p>' +
      medios.map(function (md) {
        return '<details class="nt-hem-medio"><summary>' + esc(md) + ' <small>' + porMedio[md].length + '</small></summary><ul>' +
          porMedio[md].map(function (x) {
            return '<li><a href="' + esc(x.m.url) + '" target="_blank" rel="noopener noreferrer nofollow">' + esc(x.m.titulo) + ' ↗</a>' +
              '<small>' + (x.m.fecha ? esc(x.m.fecha) + ' · ' : '') + 'Nuestro cotejo: <a href="' + (COL ? ligaCol(x.c) : 'noticias-auditavision.html#col-' + esc(x.c.id)) + '">' + esc(x.c.titulo) + '</a></small></li>';
          }).join('') + '</ul></details>';
      }).join('');
  }

  function articulo(c, i) {
    var cifras = (c.cifras || []).map(function (x) {
      return '<li><strong>' + esc(x.valor) + '</strong><span>' + esc(x.etq) + '</span>' +
        '<small>' + chip(x.estado) + ' ' + (x.url ? '<a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.fuente) + ' ↗</a>' : esc(x.fuente)) + '</small></li>';
    }).join('');
    var fuentes = (c.fuentes || []).map(function (f) {
      return '<li><a href="' + esc(f.url) + '" target="_blank" rel="noopener noreferrer">' + esc(f.nombre) + ' ↗</a></li>';
    }).join('');
    return '<article class="col-art' + (i === 0 ? ' col-art-portada' : '') + '" id="col-' + esc(c.id) + '" data-seccion="' + esc(c.seccion) + '">' +
      figura(c, i === 0) +
      '<div class="col-art-tx">' +
        '<span class="col-kicker">' + (NOTICIA[c.seccion] ? esc(c.seccion === 'Verificado' ? 'Verificamos' : c.seccion) : '✒️ Opinión · ' + esc(c.seccion)) + '</span>' +
        (novedad(c) ? '<span class="col-nuevo">🆕 Novedades desde que lo sigues</span>' : '') +
        '<h4 class="col-titular">' + esc(c.titulo) + '</h4>' +
        '<p class="col-balazo">' + esc(c.balazo) + '</p>' +
        '<p class="col-firma">' + (NOTICIA[c.seccion] ? 'Redacción Auditavisión' : 'La Columna del Erario') + ' · ' + (c.fecha ? esc(c.fecha) + ' · ' : '') + 'Con documentos oficiales</p>' +
        '<button type="button" class="col-leer" aria-expanded="false" aria-controls="col-cuerpo-' + esc(c.id) + '">Leer completa →</button>' +
      '</div>' +
      '<div class="col-cuerpo" id="col-cuerpo-' + esc(c.id) + '" hidden>' +
        (c.cuerpo || []).map(function (p, k) { return '<p' + (k === 0 ? ' class="col-capitular"' : '') + '>' + esc(p) + '</p>'; }).join('') +
        ejemploHtml(c) +
        (c.nota ? '<p class="col-nota">📰 <b>De dónde salió:</b> <a href="' + esc(c.nota.url) + '" target="_blank" rel="noopener noreferrer">' + esc(c.nota.medio) + ', «' + esc(c.nota.titulo) + '» ↗</a> · ' + esc(c.nota.fecha) +
          '. Es el punto de partida: lo cotejamos contra el documento oficial.</p>' : '') +
        (c.circula ? '<aside class="col-circula"><b>' + (c.nota ? '📣 Lo que se dijo' : '📣 Lo que circula') + '</b><p>«' + esc(c.circula.texto) + '»</p>' +
          '<small>' + esc(c.circula.cuenta) + ' · ' + esc(c.circula.red) + ' · ' + esc(c.circula.fecha) + '</small></aside>' : '') +
        (c.cotejo ? '<div class="col-cotejo"><b>🔍 Cotejo, afirmación por afirmación</b><ol>' + c.cotejo.map(function (x, k) {
          var r = RES[x.res] || RES.pendiente;
          return '<li class="col-res-' + esc(x.res.replace(' ', '-')) + '"><p class="col-dice">«' + esc(x.dice) + '»</p>' +
            '<p><span class="col-res' + (x.res === 'pendiente' ? ' est-chip est-pendiente" data-pend="red-' + esc(c.id) + '-' + (k + 1) + '"' : '"') + '>' + r[0] + ' ' + r[1] + '</span> ' + esc(x.explica) + '</p>' +
            '<small>' + (x.url ? '<a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.fuente) + ' ↗</a>' : esc(x.fuente)) + '</small></li>';
        }).join('') + '</ol></div>' : '') +
        mediosHtml(c) + datosHtml(c) + glosarioHtml(c) + redHtml(c) +
        (c.sigue ? '<div class="col-sigue"><b>🗓️ Lo que sigue</b><ul>' + c.sigue.map(function (x) {
          return '<li><a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.que) + ' ↗</a></li>';
        }).join('') + '</ul></div>' : '') +
        (c.dato_curioso ? '<aside class="col-dato"><b>💡 Dato curioso</b><p>' + esc(c.dato_curioso) + '</p></aside>' : '') +
        (cifras ? '<ul class="col-cifras" aria-label="Cifras de la columna">' + cifras + '</ul>' : '') +
        '<div class="col-fuentes"><b>📎 Documentos que la sostienen</b><ol>' + fuentes + '</ol>' +
          (c.actualizado ? '<p class="col-act">Verificado al ' + esc(c.actualizado) + '.</p>' : '') +
        '</div>' +
        (c.replica && c.replica.length ? '<aside class="col-replica"><b>✉️ Réplica</b>' + c.replica.map(function (r) {
          return '<p>' + esc(r.texto) + '</p><small>' + esc(r.quien) + ' · ' + esc(r.fecha) + '</small>';
        }).join('') + '</aside>' : '') +
        (c.postura && c.postura.length ? '<aside class="col-postura"><b>🗣️ Postura de la parte aludida</b>' + c.postura.map(function (r) {
          return '<p>' + esc(r.texto) + '</p><small>' + esc(r.quien) + ' · ' + esc(r.fecha) +
            (r.url ? ' · <a href="' + esc(r.url) + '" target="_blank" rel="noopener noreferrer">su documento ↗</a>' : '') + '</small>';
        }).join('') + '<small>En sus palabras: no la calificamos.</small></aside>' : '') +
        '<p class="col-replica-pie">¿Esta columna te alude con un dato inexacto o falso? <a href="derecho-de-replica.html">Ejerce tu derecho de réplica</a>: se publica gratis, íntegra y sin comentarios.</p>' +
        '<div class="col-acciones">' +
          btnSeguir(c) +
          (c.seccion === 'Al momento' ? '<a class="col-propia" href="noticias-al-momento-' + esc(c.id) + '.html">📄 Página de la nota</a>' : '') +
          '<a class="col-propia" href="herramienta-inspector-pregunta.html?modo=periodista&amp;q=' + encodeURIComponent(c.titulo) + '">📰 Pregúntale al Periodista</a>' +
          '<button type="button" class="col-copiar" data-id="' + esc(c.id) + '">🔗 Copiar enlace</button>' +
          '<button type="button" class="col-cerrar">Cerrar la columna ▴</button>' +
        '</div>' +
      '</div>' +
    '</article>';
  }

  var filtros = { n: 'todas', o: 'todas' };
  function suyas(g) { return COLUMNAS.filter(function (c) { return g === 'n' ? NOTICIA[c.seccion] : !NOTICIA[c.seccion]; }); }
  function rejilla(g) {
    var el = g === 'n' ? raizN : raiz, secs = g === 'n' ? SEC_N : SEC_O;
    if (!el) return;
    var todas = suyas(g);
    var lista = todas.filter(function (c) { return filtros[g] === 'todas' || c.seccion === filtros[g]; });
    el.innerHTML =
      '<nav class="col-secciones" aria-label="' + (g === 'n' ? 'Secciones de las noticias' : 'Secciones de la Columna') + '">' +
        secs.map(function (s) {
          var n = s[0] === 'todas' ? todas.length : todas.filter(function (c) { return c.seccion === s[0]; }).length;
          return '<button type="button" data-g="' + g + '" data-sec="' + s[0] + '" aria-pressed="' + (filtros[g] === s[0]) + '">' + s[1] + ' <small>' + n + '</small></button>';
        }).join('') +
      '</nav>' +
      (g === 'n'
        ? '<p class="col-aviso"><b>Noticia, no opinión.</b> Aquí va lo que pasó y lo que consta en el documento oficial. «Al momento» trae las notas breves del día; ' +
          '«Verificamos», el cotejo de lo que circula en redes, afirmación por afirmación. Un proceso abierto no es una condena, y una cifra «por aclarar» no es un robo probado.</p>'
        : '<p class="col-aviso"><b>Opinión, con documentos.</b> La Columna del Erario es nuestro argumento sobre el uso del dinero público, y cada argumento descansa en ' +
          'un documento oficial: una sentencia, una resolución, un informe de la Auditoría Superior o el Diario Oficial. Opinamos sobre decisiones públicas, nunca sobre la vida privada. ' +
          'Estas columnas sustituyen las fichas de personajes de la Enciclopedia, retiradas en septiembre de 2026 porque no citaban fuentes.</p>') +
      (lista.length ? '<div class="col-rejilla">' + lista.map(articulo).join('') + '</div>'
                    : '<p class="col-vacio">Todavía no hay columnas verificadas en esta sección.</p>') +
      (g === 'o' ? '<details class="col-fuera"><summary>🧺 Lo que dejamos fuera y por qué <small>(' + DESCARTADO.length + ')</small></summary>' +
        '<p>Las fichas viejas de la Enciclopedia decían mucho más. Esto es lo que buscamos y no pudimos sostener con un documento oficial. ' +
        'Cuando el documento existe pero aún no lo abrimos, la falta es nuestra y lo decimos así.</p>' +
        '<ul>' + DESCARTADO.map(function (x) {
          return '<li><b>' + esc(x.tema) + ':</b> ' + esc(x.afirmacion) + '<br><span>' + esc(x.motivo) + '</span></li>';
        }).join('') + '</ul>' +
      '</details>' : '');
  }

  /* La portada: la noticia principal, las que le siguen y, al lado, lo
     último de la Columna. Son llamadas (#col-<id>): la nota completa vive
     una sola vez, en su sección. */
  function resumenCotejo(c) {
    if (!c.cotejo) return '';
    var ok = c.cotejo.filter(function (x) { return x.res === 'consta' || x.res === 'matiz'; }).length;
    var pend = c.cotejo.filter(function (x) { return x.res === 'pendiente'; }).length;
    var no = c.cotejo.filter(function (x) { return x.res === 'no consta'; }).length;
    return '<span class="nt-cotejo-mini">' + (ok ? '✅ ' + ok + ' con documento' : '') + (no ? ' · ❌ ' + no + ' sin documento' : '') + (pend ? ' · ⏳ ' + pend + ' por probar' : '') + '</span>';
  }
  function llamada(c, clase) {
    return '<li class="' + clase + '"><a href="' + COL + '#col-' + esc(c.id) + '"><span class="col-kicker">' + esc(c.seccion === 'Verificado' ? 'Verificamos' : c.seccion) + '</span>' +
      '<b>' + esc(c.titulo) + '</b></a>' + resumenCotejo(c) + '</li>';
  }
  function portada() {
    if (!raizP) return;
    var nt = suyas('n'), op = suyas('o');
    var lead = nt[0];
    raizP.innerHTML =
      '<div class="nt-portada">' +
        (lead ? '<article class="nt-lead">' +
          '<a class="nt-lead-a" href="' + COL + '#col-' + esc(lead.id) + '">' + figura(lead, true) +
            '<span class="col-kicker">' + esc(lead.seccion) + '</span><h3 class="nt-lead-tit">' + esc(lead.titulo) + '</h3></a>' +
          '<p class="nt-lead-balazo">' + esc(lead.balazo) + '</p>' +
          '<p class="col-firma">Redacción Auditavisión · ' + (lead.fecha ? esc(lead.fecha) + ' · ' : '') + 'Con documentos oficiales</p>' + resumenCotejo(lead) +
        '</article>' : '') +
        '<div class="nt-mas"><h3 class="nt-col-tit">Más noticias</h3><ul class="nt-llamadas">' + nt.slice(1, 6).map(function (c) { return llamada(c, 'nt-llamada'); }).join('') + '</ul>' +
          '<a class="nt-ver-todo" href="#al-momento">Todas las noticias (' + nt.length + ') →</a></div>' +
        '<aside class="nt-op" aria-label="La Columna del Erario"><h3 class="nt-col-tit">✒️ Opinión</h3><p class="nt-op-lema">La Columna del Erario</p><ul class="nt-llamadas">' +
          op.slice(0, 4).map(function (c) { return llamada(c, 'nt-llamada nt-llamada-op'); }).join('') + '</ul>' +
          '<a class="nt-ver-todo" href="#columnas">Toda la Columna (' + op.length + ') →</a></aside>' +
      '</div>';
  }

  /* Seguimiento: los casos abiertos con lo que falta para cerrarlos y, al
     inicio, los que sigue el lector (solo en su navegador). */
  function seguimiento() {
    if (!raizS) return;
    var casos = COLUMNAS.filter(function (c) { return c.sigue && c.sigue.length; });
    var docs = casos.reduce(function (s, c) { return s + c.sigue.length; }, 0);
    raizS.innerHTML = panelSigo() +
      '<h3 class="nt-sub">📂 Casos abiertos: ' + casos.length + ' casos, ' + docs + ' documentos por llegar</h3>' +
      '<ol class="nt-casos">' + casos.map(function (c) {
        return '<li class="nt-caso"><div class="nt-caso-cab"><span class="col-kicker">' + esc(c.seccion === 'Verificado' ? 'Verificamos' : c.seccion) + '</span>' +
          '<a href="' + ligaCol(c) + '"><b>' + esc(c.titulo) + '</b></a>' +
          '<small>Revisado al ' + esc(c.actualizado || c.fecha || 'sin fecha') + ' · ' + c.sigue.length + (c.sigue.length === 1 ? ' documento' : ' documentos') + ' por llegar</small></div>' +
          '<details class="nt-caso-det"><summary>Qué falta para cerrarlo</summary><ul class="nt-caso-falta">' + c.sigue.slice(0, 3).map(function (x) {
            return '<li><a href="' + esc(x.url) + '" target="_blank" rel="noopener noreferrer">' + esc(x.que) + ' ↗</a></li>';
          }).join('') + (c.sigue.length > 3 ? '<li><a href="' + ligaCol(c) + '">y ' + (c.sigue.length - 3) + ' más en la nota →</a></li>' : '') + '</ul></details>' +
          btnSeguir(c) + '</li>';
      }).join('') + '</ol>';
  }

  function abrir(art, abrirla, desplazar) {
    var btn = art.querySelector('.col-leer'), cuerpo = art.querySelector('.col-cuerpo');
    btn.setAttribute('aria-expanded', abrirla ? 'true' : 'false');
    btn.textContent = abrirla ? 'Leyendo ▾' : 'Leer completa →';
    cuerpo.hidden = !abrirla;
    var c = porId(art.id.slice(4));
    if (abrirla && c && novedad(c)) {
      sigo[c.id] = c.actualizado || '';
      sigoGuardar();
      var nv = art.querySelector('.col-art-tx .col-nuevo');
      if (nv) nv.remove();
      repintarSigo();
    }
    art.classList.toggle('col-abierta', abrirla);
    if (desplazar) {
      var nav = document.querySelector('.site-top-nav');
      document.body.classList.add('cabecera-compacta');
      var alto = (nav ? nav.getBoundingClientRect().height : 0) + 56;
      window.scrollTo({ top: Math.max(0, art.getBoundingClientRect().top + window.pageYOffset - alto - 12), behavior: 'smooth' });
    }
  }

  document.addEventListener('click', function (e) {
    var sec = e.target.closest('.col-secciones button');
    if (sec) { filtros[sec.getAttribute('data-g')] = sec.getAttribute('data-sec'); rejilla(sec.getAttribute('data-g')); return; }
    var leer = e.target.closest('.col-leer');
    if (leer) {
      var art = leer.closest('.col-art');
      abrir(art, leer.getAttribute('aria-expanded') !== 'true', true);
      return;
    }
    var cerrar = e.target.closest('.col-cerrar');
    if (cerrar) { abrir(cerrar.closest('.col-art'), false, true); return; }
    var seg = e.target.closest('.col-seguir');
    if (seg) {
      var cs = porId(seg.getAttribute('data-id'));
      if (sigue(cs)) delete sigo[cs.id]; else sigo[cs.id] = cs.actualizado || '';
      sigoGuardar();
      [].forEach.call(document.querySelectorAll('.col-seguir[data-id="' + cs.id + '"]'), function (b) { b.outerHTML = btnSeguir(cs); });
      repintarSigo();
      return;
    }
    var copiar = e.target.closest('.col-copiar');
    if (copiar) {
      var url = location.href.split('#')[0] + '#col-' + copiar.getAttribute('data-id');
      var listo = function () { copiar.textContent = '✅ Enlace copiado'; setTimeout(function () { copiar.textContent = '🔗 Copiar enlace'; }, 2200); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(listo, function () { prompt('Copia este enlace:', url); });
      else prompt('Copia este enlace:', url);
    }
  });

  /* Réplicas y posturas (pedido del autor, 28-10-2026: «un apartado para
     derecho de réplica, postura»). Lista las columnas que ya traen una u otra;
     vive en la sección #replica de noticias-relevantes.html. */
  var rep = document.getElementById('columnasReplicas');
  if (rep) {
    var con = COLUMNAS.filter(function (c) { return (c.replica && c.replica.length) || (c.postura && c.postura.length); });
    rep.innerHTML = con.length
      ? '<ul class="col-rep-lista">' + con.map(function (c) {
          var n = (c.replica || []).length, m = (c.postura || []).length;
          return '<li><a href="' + ligaCol(c) + '">' + esc(c.titulo) + '</a> <small>' +
            [n ? n + (n > 1 ? ' réplicas' : ' réplica') : '', m ? m + (m > 1 ? ' posturas' : ' postura') : ''].filter(Boolean).join(' · ') + '</small></li>';
        }).join('') + '</ul>'
      : '<p class="col-rep-vacio">Hasta hoy nadie aludido en las ' + COLUMNAS.length + ' notas y columnas nos ha pedido una réplica, ' +
        'y no hemos recibido posturas en documento propio. Cuando llegue una, aparecerá aquí y en su nota, y quien sigue el caso recibirá el aviso.</p>';
  }

  rejilla('n');
  rejilla('o');
  portada();
  seguimiento();
  hemeroteca();

  /* Enlace directo a una columna (#col-<id>): abre la pestaña y la columna. */
  function irAColumna() {
    var h = (function () { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } })();
    if (h.indexOf('col-') !== 0) return;
    var art = document.getElementById(h);
    if (!art) return;
    var pest = document.getElementById('pestana-noticias');
    if (pest && pest.getAttribute('aria-selected') !== 'true') pest.click();
    setTimeout(function () { abrir(art, true, true); }, 60);
  }
  window.addEventListener('hashchange', irAColumna);
  if (location.hash.indexOf('#col-') === 0) window.addEventListener('load', function () { setTimeout(irAColumna, 420); });
})();
