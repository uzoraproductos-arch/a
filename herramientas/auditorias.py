#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera una pagina por cada diapositiva de «Auditoria en imagenes».

Desde el 09-10-2026 la portada ya no despliega nada debajo de si misma:
cada clic lleva a una pagina propia (decision del autor, ver AGENTS.md).
Las nueve diapositivas del carrusel abren auditoria-<id>.html, que pinta
assets/auditor/js/auditoria-imagen.js con las cifras de window.AUDIT_DB.
Aqui no se escribe ni un monto: solo el marco de cada pagina.

Lo llama apartados.generar(), asi que sello.py las regenera con el sello.
"""
import html
import seguridad
import seo
import json
import os
import re

from apartados import RAIZ, FAVICON, cabecera, esc_attr, sociales

# id, imagen, nota de la imagen, texto alternativo, etiqueta, titulo, pregunta
AUDITORIAS = [
    ('tren-maya', 'assets/img/showcase_tren_maya.jpg', 'Ilustración generada con IA',
     'Ilustración generada con IA de un tren sobre vías en la selva',
     '🚅 Megaobra ferroviaria · FONATUR y Tren Maya', 'Tren Maya',
     '¿Cuánto dinero del Tren Maya dejó la ASF por aclarar, y en qué tramos?'),
    ('dos-bocas', 'assets/img/showcase_dos_bocas.jpg', 'Ilustración generada con IA',
     'Ilustración generada con IA de una refinería junto al mar',
     '🏭 Refinación · Pemex, Paraíso, Tabasco', 'Refinería Olmeca (Dos Bocas)',
     '¿Qué encontró la ASF al revisar la refinería paquete por paquete?'),
    ('deuda-soberana', 'assets/img/showcase_deuda_soberana.jpg', 'Ilustración generada con IA',
     'Ilustración generada con IA de un edificio de gobierno',
     '🏛️ Costo financiero de la deuda · PEF 2026', 'Los intereses de la deuda pública',
     '¿Cuánto cuesta al año pagar sólo los intereses de la deuda pública?'),
    ('aifa', 'assets/img/showcase_aifa.jpg', 'Ilustración generada con IA',
     'Ilustración generada con IA de una terminal aérea',
     '✈️ Infraestructura aeroportuaria · Defensa', 'Aeropuerto Internacional Felipe Ángeles (AIFA)',
     '¿Qué revisó la ASF en la construcción y la operación del AIFA?'),
    ('ramo-33', 'assets/img/showcase_ramo33.jpg', 'Ilustración generada con IA',
     'Ilustración generada con IA de un centro de salud',
     '🏥 Gasto federalizado · Ramo 33', 'Ramo 33: el dinero para estados y municipios',
     '¿Cuánto dinero del Ramo 33 llega a estados y municipios, y cuánto quedó por aclarar?'),
    ('lego-cienega', 'assets/img/showcase_lego_expansion.jpg', 'Imagen ilustrativa',
     'Imagen ilustrativa de una planta industrial',
     '🧱 Inversión privada y obra pública · Nuevo León', 'Ciénega de Flores: el dinero público alrededor de LEGO',
     '¿Qué dinero público rodea a la planta de LEGO en Ciénega de Flores?'),
    ('tren-toluca', 'assets/img/showcase_tren_toluca.jpg', 'Imagen ilustrativa',
     'Imagen ilustrativa de un tren sobre un viaducto elevado',
     '🚄 Transporte ferroviario · SICT', 'Tren Interurbano México-Toluca «El Insurgente»',
     '¿Qué dejó por aclarar la ASF en la obra que faltaba para terminar el Tren Interurbano?'),
    ('megafarmacia', 'assets/img/showcase_megafarmacia.jpg', 'Imagen ilustrativa',
     'Imagen ilustrativa de un almacén de medicamentos',
     '💊 Almacén de medicamentos · Birmex, Huehuetoca', 'Megafarmacia del Bienestar (Huehuetoca)',
     '¿Cuánto costó el almacén de Huehuetoca y qué encontró la ASF en Birmex?'),
    ('huachicol-fiscal', 'assets/auditor/img/showcase_huachicol.jpg', 'Ilustración provisional',
     'Ilustración de pipas de combustible frente a una aduana portuaria al atardecer',
     '⛽ Evasión en combustibles · IEPS, aduanas y SAT', 'Huachicol fiscal: el impuesto que no entra',
     '¿Cuánto IEPS de gasolinas y diésel está en juego, y qué se sabe de lo que se evade?'),
    ('ine-contratos', 'assets/auditor/img/showcase_ine_contratos.jpg', 'Ilustración provisional',
     'Ilustración del edificio del Instituto Nacional Electoral, urnas y carpetas de licitación bajo revisión',
     '🗳️ Órgano autónomo · Ramo 22, ASF y licitaciones', 'El INE: su presupuesto, lo auditado y los contratos en revisión',
     '¿Cuánto presupuesto maneja el INE, qué le observó la ASF y qué consta de los contratos bajo revisión?'),
    ('guaymas-gas', 'assets/auditor/img/showcase_guaymas_gas.jpg', 'Ilustración provisional',
     'Ilustración de tanques de gas y un buque metanero frente a la costa de Guaymas y la Gaceta Parlamentaria de Sonora',
     '🚢 Energía y medio ambiente · Guaymas, Sonora y Golfo de California', 'Guaymas y la Gaceta Parlamentaria: el proyecto de gas y su revisión ambiental',
     '¿Qué consta en la Gaceta Parlamentaria y en documentos oficiales sobre el proyecto de gas en Guaymas y su impacto ambiental?'),
    ('medicamentos-imss', 'assets/auditor/img/showcase_medicamentos_imss.jpg', 'Ilustración provisional',
     'Ilustración de un almacén de medicamentos y expedientes de contratos de salud bajo revisión',
     '💊 Contratos de salud · IMSS, IMSS-Bienestar y Birmex', 'Compras de medicamentos y contratos del sector salud',
     '¿Cuánto contratan en medicinas e insumos el IMSS, IMSS-Bienestar y Birmex, y qué parte se da por adjudicación directa?'),
    ('deuda-congreso-2027', 'assets/auditor/img/showcase_deuda_2027.jpg', 'Ilustración provisional',
     'Ilustración del tablero de votación en el Congreso con el techo de deuda 2027 y la nota soberana BBB',
     '🧾 Paquete Económico 2027 · Congreso, deuda y calificación BBB', 'Diputados aprobó la deuda de 2027: Ley de Ingresos y nota soberana',
     '¿Cuánta deuda autorizó la Cámara de Diputados para 2027, qué cambió en las multas fiscales y qué dijo Hacienda sobre la nota BBB?'),
    ('inversion-megaobras', 'assets/auditor/img/showcase_inversion_megaobras.jpg', 'Ilustración provisional',
     'Ilustración panorámica de grandes obras de infraestructura, trenes, refinerías y el balance financiero de seis sexenios',
     '🏗️ Inversión pública y rescates · 1988–2024', 'Inversión en megaobras y rescates: 11 obras, 2 rescates y 6 sexenios',
     '¿Cuánto costaron las 11 megaobras y los 2 rescates de seis sexenios, cuánto pierden al año y dónde se consulta cada obra?'),
    ('agronitrogenados', 'assets/auditor/img/showcase_agronitrogenados.jpg', 'Ilustración provisional',
     'Ilustración de la planta petroquímica de fertilizantes Agronitrogenados en Pajaritos, Coatzacoalcos, con torres oxidadas y carpetas de auditoría',
     '🏭 Megaobras y compras de Pemex · Coatzacoalcos, Veracruz', 'Plantas de fertilizantes Agronitrogenados',
     '¿Cuánto costó comprar y rehabilitar las plantas de Agronitrogenados en Pajaritos y qué observó la ASF?'),
    ('fertinal', 'assets/auditor/img/showcase_fertinal.jpg', 'Ilustración provisional',
     'Ilustración de la mina de roca fosfórica y planta industrial de Grupo Fertinal junto al mar con documentos de deuda y pérdidas',
     '⛏️ Megaobras y compras de Pemex · Baja California Sur y Michoacán', 'Compra de Grupo Fertinal',
     '¿Cuánto financió Pemex para comprar Grupo Fertinal y cuánto sigue perdiendo al año su filial de fertilizantes?'),
    ('estela-luz', 'assets/auditor/img/showcase_estela_luz.jpg', 'Ilustración provisional',
     'Ilustración de la torre de cuarzo y acero inoxidable de la Estela de Luz en Paseo de la Reforma al atardecer',
     '🗼 Obras conmemorativas · Paseo de la Reforma, CDMX', 'Estela de Luz (Bicentenario)',
     '¿Por qué la Estela de Luz costó más del triple de su contrato original y cuántos pagos improcedentes detectó la ASF?'),
    ('bunker-garcia-luna', 'assets/auditor/img/showcase_bunker.jpg', 'Ilustración provisional',
     'Ilustración del edificio subterráneo de inteligencia de Plataforma México en Constituyentes con pantallas y carpetas reservadas',
     '📡 Seguridad e inteligencia · Plataforma México, CDMX', 'El Búnker de Seguridad de García Luna (SSPC)',
     '¿Cuánto costó el edificio del Búnker de Seguridad en Constituyentes y por qué sigue pendiente el costo de sus sistemas?'),
    ('refineria-tula', 'assets/auditor/img/showcase_refineria_tula.jpg', 'Ilustración provisional',
     'Ilustración de la barda perimetral solitaria en el terreno semiárido de Tula, Hidalgo, donde se proyectó la Refinería Bicentenario',
     '🧱 Proyectos cancelados · Atitalaquia y Tula, Hidalgo', 'Refinería Bicentenario en Tula (Barda Perimetral)',
     '¿En qué se gastaron los $1,127.6 millones de la Refinería Bicentenario en Tula antes de cancelarse en 2014?'),
    ('enciclomedia', 'assets/auditor/img/showcase_enciclomedia.jpg', 'Ilustración provisional',
     'Ilustración de un salón de primaria en México con pizarrón electrónico interactivo, proyector y expedientes de auditoría',
     '💻 Equipamiento educativo · SEP, 2001–2011', 'Programa Enciclomedia',
     '¿Cuánto ejerció la SEP en el programa Enciclomedia a lo largo de once años y qué revisó la ASF en siete Cuentas Públicas?'),
    ('fobaproa', 'assets/auditor/img/showcase_fobaproa.jpg', 'Ilustración provisional',
     'Ilustración de bóvedas bancarias de los años noventa y bonos de deuda del rescate bancario FOBAPROA-IPAB',
     '🏦 Rescate financiero · FOBAPROA-IPAB y Ramo 34 (1998–2025)', 'FOBAPROA / IPAB (Rescate Bancario de 1998)',
     '¿Cuánto se ha pagado con impuestos por el rescate bancario FOBAPROA-IPAB y cuánto se sigue debiendo al cierre de 2025?'),
    ('farac-carretero', 'assets/auditor/img/showcase_farac.jpg', 'Ilustración provisional',
     'Ilustración de una autopista de cuota y caseta de peaje en México con carpetas del rescate carretero FARAC-FONADIN',
     '🛣️ Rescate financiero · FARAC y FONADIN en Banobras (1997–2025)', 'FARAC (Rescate Carretero de 1997)',
     '¿Cuánto costó rescatar las 23 autopistas privadas del FARAC en 1997 y qué deuda sigue vigente hoy en el FONADIN?'),
    ('seguro-popular', 'assets/auditor/img/showcase_seguro_popular.jpg', 'Ilustración provisional',
     'Ilustración de un centro de salud con personas en la sala de espera, una póliza de afiliación y una gráfica de la gente sin acceso a la salud de 2016 a 2024',
     '🏥 Salud pública · Seguro Popular, INSABI e IMSS-Bienestar (2004–2024)', 'Seguro Popular: 53.5 millones de afiliados y lo que pasó después',
     '¿A cuántas personas llegó a cubrir el Seguro Popular, cuántas se quedaron sin acceso a la salud después y qué le observó la ASF?'),
    # Ronda 62B (03-12-2026): tres investigaciones armadas con la base ya verificada (auditorias_base.py). Sus títulos no
    # llevan años ni cifras: los años y los números salen de la base cada vez que se genera.
    ('antilavado-inmobiliario', 'assets/auditor/img/showcase_antilavado_inmobiliario.jpg', 'Ilustración generada con IA',
     'Ilustración de edificios de departamentos junto a planos, un contrato, unas llaves, una lupa y una balanza sobre una mesa',
     '🔍 Prevención de lavado · LFPIORPI y Diario Oficial', 'Ley antilavado en inmuebles: umbrales, calendario y multas',
     '¿Desde qué montos alcanza la ley antilavado a quien renta, vende o desarrolla inmuebles, y qué fechas fija el Diario Oficial?'),
    ('fraude-mexico', 'assets/auditor/img/showcase_fraude_mexico.jpg', 'Ilustración generada con IA',
     'Ilustración de un témpano: sobre el agua, un expediente sellado; bajo el agua, tarjetas, teléfonos, sobres y candados',
     '🔎 Seguridad y justicia · INEGI y SESNSP', 'El fraude en México: víctimas y carpetas',
     '¿Cuántos fraudes estima el INEGI, cuántos llegan a una carpeta de investigación y por qué esas dos cifras no se restan?'),
    ('contratos-69b', 'assets/auditor/img/showcase_contratos_69b.jpg', 'Ilustración generada con IA',
     'Ilustración de un archivo con expedientes unidos por hilos sobre una mesa, maquetas de obra pública y una fachada de utilería bajo una lámpara',
     '📄 Contratos públicos · CompraNet, ComprasMX y SAT', 'Contratos públicos y la lista 69-B del SAT',
     '¿Cuántos contratos públicos tienen las empresas que el SAT publicó en la lista 69-B, y cuáles son una señal para revisar?'),
    # Ronda 67 (05-12-2026): el segundo lote armado con la base (auditorias_base.py). Las ilustraciones son del autor.
    ('reforma-fiscal-2027', 'assets/auditor/img/showcase_reforma_fiscal_2027.jpg', 'Ilustración generada con IA',
     'Ilustración de una balanza en un patio con columnas: en un platillo, libros de leyes, una calculadora y recibos; en el otro, monedas y una gráfica de barras',
     '🧾 Impuestos y Paquete Económico · Diario Oficial y leyes fiscales', 'Reforma fiscal y Paquete Económico 2027',
     '¿Qué cambia con la reforma fiscal de 2027, cuánto prevé recaudar la Ley de Ingresos y qué falta por publicar?'),
    ('publicidad-oficial', 'assets/auditor/img/showcase_publicidad_oficial.jpg', 'Ilustración generada con IA',
     'Ilustración de una fila de expedientes sellados que sale de un edificio público hasta un escritorio con un megáfono, un periódico y un televisor',
     '📄 Contratos públicos · CompraNet y ComprasMX', 'Publicidad oficial en los contratos públicos',
     '¿Cuánto suman los contratos de publicidad oficial de Televisa, La Jornada y Multimedios en el catálogo, y qué parte de lo que circuló sigue sin documento?'),
    ('crisis-ambiental', 'assets/auditor/img/showcase_crisis_ambiental.jpg', 'Ilustración generada con IA',
     'Ilustración de un valle en corte: de un lado, bosque y un río sobre un acuífero lleno; del otro, tierra seca, un cerro que se quema y el subsuelo vacío',
     '🌎 Ambiente · CONAGUA, CONAFOR e INEGI', 'Agua, fuego y presupuesto ambiental',
     '¿Cuántos acuíferos ya no tienen agua disponible, cuánto se quemó y cuánto se gasta en proteger el ambiente frente a lo que cuesta el daño?'),
    # Ronda 75 (09-12-2026): el tercer lote armado con la base (auditorias_base.py). Las ilustraciones son del autor.
    ('imss-bienestar-proveedores', 'assets/auditor/img/showcase_imss_bienestar.jpg', 'Ilustración generada con IA',
     'Ilustración de un hospital público con personas en fila a la entrada, junto a una mesa con contratos, facturas y una calculadora',
     '🏥 Salud y contratos · Presupuesto de Egresos, CompraNet y ComprasMX', 'El IMSS-Bienestar y sus proveedores',
     '¿Cuánto le aprobaron al IMSS-Bienestar, cuánto ha contratado según el catálogo y qué parte del adeudo que reclaman sus proveedores sigue sin documento?'),
    ('salario-recaudacion', 'assets/auditor/img/showcase_salario_recaudacion.jpg', 'Ilustración generada con IA',
     'Ilustración de una balanza: en un platillo, un sobre de nómina y monedas; en el otro, recibos, una calculadora y un edificio público al fondo',
     '💵 Salario e impuestos · CONASAMI y Ley de Ingresos', 'Salario mínimo y quién paga los impuestos',
     '¿Cuánto sube el salario mínimo según la CONASAMI, cuánto espera recaudar la Ley de Ingresos de cada impuesto y qué parte de lo que dijo Oxfam sigue sin documento?'),
    # Ronda 90 (12-12-2026): la viabilidad del IMSS, armada con las citas ya cotejadas de su comunicado y de su Informe. Ilustración del autor.
    ('imss-viabilidad-2035', 'assets/auditor/img/showcase_imss_viabilidad_2035.jpg', 'Ilustración generada con IA',
     'Ilustración de un hospital público junto a una balanza: en un platillo, un reloj de arena y una caja fuerte con monedas; en el otro, una pila de expedientes',
     '🏥 Salud y pensiones · Comunicado e Informe del IMSS', 'El IMSS y su viabilidad: lo guardado frente al pasivo laboral',
     '¿Hasta cuándo alcanza el dinero del IMSS, qué parte de lo guardado ya tiene destino y cuánto debe a su propio personal?'),
    # Ronda 99D (16-12-2026): la Oleada 1, seis investigaciones armadas con la base (auditorias_base.py). Ilustraciones del autor.
    ('riesgo-penal-compliance', 'assets/auditor/img/showcase_riesgo_penal_compliance.jpg', 'Ilustración generada con IA',
     'Ilustración de una balanza frente a una ciudad de oficinas: en un platillo, expedientes atados y un escudo; en el otro, la maqueta de un edificio',
     '🔎 Riesgo penal económico · Códigos y leyes federales', 'Empresas ante la ley penal: EFOS/EDOS, lavado y compliance',
     '¿Por qué delitos puede responder penalmente una empresa, qué penas escribe la ley y qué cambia tener un programa de cumplimiento?'),
    ('congreso-remuneraciones', 'assets/auditor/img/showcase_congreso_remuneraciones.jpg', 'Ilustración generada con IA',
     'Ilustración de un salón de sesiones vacío, con curules en semicírculo, y al frente un libro de cuentas abierto, un sobre y una lupa',
     '🏛️ Cámara de Diputados · Manual de remuneraciones y Presupuesto', 'Dietas, aguinaldo y bonos en la Cámara de Diputados',
     '¿Cuánto recibe una diputación de dieta y de aguinaldo según los documentos, y qué parte del «bono» que circuló sigue sin documento?'),
    ('poder-judicial-cuentas', 'assets/auditor/img/showcase_poder_judicial_cuentas.jpg', 'Ilustración generada con IA',
     'Ilustración de un patio de columnas de piedra con una mesa de mármol: un mazo, expedientes atados y una balanza',
     '⚖️ Poder Judicial · Presupuesto, Diario Oficial e INEGI', 'El Poder Judicial: presupuesto, fideicomisos y cuentas',
     '¿Cuánto dinero tiene el Poder Judicial, qué resuelve con él y qué falta por documentar de sus fideicomisos?'),
    ('semaforo-deuda-estados', 'assets/auditor/img/showcase_semaforo_deuda_estados.jpg', 'Ilustración generada con IA',
     'Ilustración de un mapa de México en relieve sobre una mesa de planos, con alfileres de colores, compases y pilas de expedientes',
     '🗺️ Deuda local · Sistema de Alertas de la SHCP', 'Semáforo de deuda en estados y municipios',
     '¿Qué mide el semáforo de deuda de Hacienda, con qué límites se pinta cada color y cuántos estados y municipios están en cada uno?'),
    ('impuesto-predial-mexico', 'assets/auditor/img/showcase_impuesto_predial_mexico.jpg', 'Ilustración generada con IA',
     'Ilustración de tres fachadas juntas, una casa colonial, un edificio de departamentos y una casa moderna, sobre un plano con una lupa y una regla',
     '🧾 Impuesto predial · Leyes de ingresos municipales', 'El impuesto predial en México: municipios frente a frente',
     '¿Por qué el predial no se cobra igual en todos los municipios, y qué descuentos y recargos escribe cada Ley de Ingresos?'),
    ('obras-alerta-ambiental', 'assets/auditor/img/showcase_obras_alerta_ambiental.jpg', 'Ilustración generada con IA',
     'Ilustración partida en dos: de un lado, un viaducto en obra con grúas y planos; del otro, un manglar con garzas; una lupa sobre la línea que los separa',
     '🌎 Ambiente y obra pública · SEMARNAT, PROFEPA y ASF', 'Obras con alerta ambiental: quién las paga y quién vigila',
     '¿Qué obras tienen una alerta ambiental, se hacen con dinero público o privado y qué vigila la PROFEPA?'),
    # Ronda 99E: la Oleada 2.
    ('elecciones-2027-dinero', 'assets/auditor/img/showcase_elecciones_2027_dinero.jpg', 'Ilustración generada con IA',
     'Ilustración de un salón de columnas con una urna de cristal sobre una mesa de mármol, legajos atados con listón y una balanza dorada',
     '🗳️ Elecciones · Constitución, LGIPE y Presupuesto del INE', 'El dinero de las elecciones: el INE, los partidos y las reglas',
     '¿Cuánto dinero público cuesta organizar la elección, con qué reglas se financia a los partidos y qué falta por documentar?'),
    ('programas-sociales-2027', 'assets/auditor/img/showcase_programas_sociales_2027.jpg', 'Ilustración generada con IA',
     'Ilustración de un fichero largo abierto que se prolonga hacia una plaza con arcos y gente caminando, junto a una lupa y un libro abierto',
     '🤝 Programas sociales · Cuenta Pública, Presupuesto y Criterios', 'Programas sociales: lo gastado, lo aprobado y lo propuesto',
     '¿Cuánto se gastó, cuánto se aprobó y cuánto se propone para los programas sociales, y qué falta saber de sus padrones?'),
    ('nomina-aguinaldo-isr', 'assets/auditor/img/showcase_nomina_aguinaldo_isr.jpg', 'Ilustración generada con IA',
     'Ilustración de un escritorio frente a una ventana que da a un edificio público: un sobre, monedas apiladas, un recibo y una calculadora antigua',
     '🧮 Nómina · Ley del ISR, Ley Federal del Trabajo y CONASAMI', 'Tu nómina, el aguinaldo y el ISR: la cuenta pieza por pieza',
     '¿Cómo se calcula el ISR de mi sueldo, qué parte del aguinaldo no paga impuesto y qué pasa con el salario mínimo?'),
    ('agua-sequia-estados', 'assets/auditor/img/showcase_agua_sequia_estados.jpg', 'Ilustración generada con IA',
     'Ilustración en corte de una presa con el embalse bajo y la tierra agrietada, tuberías hacia una ciudad al fondo y el agua del subsuelo a la vista',
     '💧 Agua · Acuerdo de disponibilidad de la CONAGUA', 'El agua del subsuelo y la sequía, estado por estado',
     '¿En qué estados ya no hay agua subterránea que concesionar, cuánto falta y qué no dice todavía la base sobre la sequía?'),
    ('pemex-cfe-erario', 'assets/auditor/img/showcase_pemex_cfe_erario.jpg', 'Ilustración generada con IA',
     'Ilustración de una bóveda de piedra con puerta de caja fuerte, de la que salen ductos hacia una plataforma petrolera y cables hacia torres de electricidad, al atardecer',
     '🛢️ Empresas del Estado · Presupuesto y Ley de Ingresos', 'Pemex y la CFE frente al erario: presupuesto, deuda y apoyos',
     '¿Cuánto dinero tienen aprobado Pemex y la CFE, cuánto se va en intereses de su deuda y qué falta por documentar?'),
    ('multas-recargos-fiscales-2027', 'assets/auditor/img/showcase_multas_recargos_fiscales_2027.jpg', 'Ilustración generada con IA',
     'Ilustración de un escritorio azul con un reloj de arena, un libro abierto, un sello, legajos atados con listón y un calendario de mesa',
     '⏳ Fiscalización · Código Fiscal, Ley de Ingresos y cotejos', 'Multas, recargos y mitos fiscales: lo que dice el texto oficial',
     '¿Qué multas y recargos escribe la ley, y qué es cierto de lo que circula sobre los depósitos, las plataformas, el estímulo y el buzón tributario?'),
    # Ronda 99G: la Oleada 3 (50 investigaciones).
    ('fraudes-financieros-condusef', 'assets/auditor/img/showcase_fraudes_financieros_condusef.jpg', 'Ilustración generada con IA',
     'Ilustración de un mostrador azul frente a las ventanillas de un banco de arcos de mármol: legajos atados con listón, dos tarjetas, un teléfono con un candado y una balanza dorada',
     '💳 Fraude financiero · INEGI (ENVIPE) y CONDUSEF', 'Fraudes financieros y bancarios: lo que estima el INEGI y lo que falta de la CONDUSEF',
     '¿Cuántos fraudes bancarios y al consumidor estima el INEGI, qué reclamaciones reporta la CONDUSEF y qué falta por publicar?'),
    ('seguridad-guardia-nacional', 'assets/auditor/img/showcase_seguridad_guardia_nacional.jpg', 'Ilustración generada con IA',
     'Ilustración de una sala de piedra con un ventanal hacia un valle con carreteras al anochecer; sobre la mesa, un libro de cuentas abierto, dos tomos y un compás',
     '🛡️ Seguridad · Presupuesto, Cuenta Pública, INEGI y SESNSP', 'El presupuesto de seguridad y la Guardia Nacional frente a la incidencia delictiva',
     '¿Cuánto dinero tienen aprobado la Defensa, la Marina y Seguridad, qué se sabe de la Guardia Nacional y qué se mide del delito?'),
    ('universidades-becas-asf', 'assets/auditor/img/showcase_universidades_becas_asf.jpg', 'Ilustración generada con IA',
     'Ilustración de un campus con una biblioteca de mural de grecas y jacarandas; en primer plano, libros apilados, un diploma enrollado y una lupa sobre una carpeta',
     '🎓 Educación · Presupuesto, Cuenta Pública y ASF', 'Universidades públicas, becas y lo que observó la ASF',
     '¿Cuánto se aprobó para la educación pública, cuánto se gastó en becas y qué observó la ASF en los convenios con universidades?'),
    ('compras-municipales-ramo33', 'assets/auditor/img/showcase_compras_municipales_ramo33.jpg', 'Ilustración generada con IA',
     'Ilustración de una plaza municipal con portales y jacarandas, cortada para mostrar las tuberías bajo la calle; en primer plano, carpetas, un plano enrollado y dos compases',
     '🏘️ Municipios · Ramo 33, contratos reportados y ASF', 'Compras municipales y obra con los fondos del Ramo 33',
     '¿Cuánto les llega a los municipios por el FISMDF y el FORTAMUN, qué contratos reportan y quién puede auditar ese dinero?'),
    ('aire-emisiones-transicion', 'assets/auditor/img/showcase_aire_emisiones_transicion.jpg', 'Ilustración generada con IA',
     'Ilustración partida en dos: a la izquierda, una zona industrial con chimeneas y cielo ocre; a la derecha, un valle verde con aerogeneradores y paneles solares',
     '🌫️ Aire y energía · INEGI y Presupuesto', 'El aire, las emisiones y el gasto en energía y ambiente',
     '¿Cuánto cuestan las emisiones al aire según el INEGI, cuánto se gasta en ambiente y en energía y qué falta por medir?'),
    ('nepotismo-conflictos-interes', 'assets/auditor/img/showcase_nepotismo_conflictos_interes.jpg', 'Ilustración generada con IA',
     'Ilustración de un escritorio azul bajo una lámpara: fichas en blanco unidas por hilos rojos con alfileres, carpetas y una lupa dorada al centro',
     '🧬 Responsabilidades · LGRA, Código Penal Federal y Constitución', 'Nepotismo y conflictos de interés: qué prohíbe la ley y qué revisa la ASF',
     '¿Qué parentescos alcanza la ley de nepotismo, cuándo es delito darle un contrato a un familiar y qué no se publica de las sanciones?'),
    # Ronda 99L: el empleo formal (51 investigaciones). La ilustración es del autor (rama assets/exp-051-empleo-formal).
    ('empleo-formal-costo-patronal', 'assets/auditor/img/showcase_empleo_formal_costo_imss.jpg', 'Ilustración generada con IA',
     'Ilustración de una mesa azul con una balanza dorada, tres pilas de monedas y legajos atados con listón, frente a un puente por el que camina gente con casco y portafolio hacia una ciudad',
     '👷 Empleo formal · IMSS, Ley del Seguro Social y Ley Federal del Trabajo', 'Empleo formal en México: costo patronal, bolsillo y puestos del IMSS',
     '¿Cuánto le cuesta a una empresa una plaza formal, cuánto llega al bolsillo de quien trabaja y cuántos puestos reporta el IMSS?'),
]


# Investigaciones agrupadas por tema (entrega 2 de Astra, 10-10-2026). Las
# usan el indice general (apartados.py) y el pie de cada investigacion.
TEMAS = [
    ('🏗️', 'Megaobras e infraestructura', ['inversion-megaobras', 'tren-maya', 'dos-bocas', 'aifa', 'tren-toluca', 'megafarmacia', 'agronitrogenados', 'fertinal', 'estela-luz', 'bunker-garcia-luna', 'refineria-tula', 'enciclomedia', 'fobaproa', 'farac-carretero', 'guaymas-gas']),
    ('🗺️', 'Dinero para estados y municipios', ['ramo-33', 'lego-cienega']),
    ('💸', 'Deuda e ingresos del gobierno', ['deuda-soberana', 'huachicol-fiscal', 'deuda-congreso-2027']),
    ('🔍', 'Contratos, salud y órganos autónomos', ['ine-contratos', 'medicamentos-imss', 'seguro-popular']),
    ('🔎', 'Antilavado, fraude y contratos con la lista 69-B', ['antilavado-inmobiliario', 'fraude-mexico', 'contratos-69b']),
    ('🧾', 'Reforma fiscal, publicidad oficial y ambiente', ['reforma-fiscal-2027', 'publicidad-oficial', 'crisis-ambiental']),
    ('🏥', 'Salud, salario, empleo e impuestos', ['imss-bienestar-proveedores', 'salario-recaudacion', 'imss-viabilidad-2035', 'empleo-formal-costo-patronal']),
    ('🏛️', 'Poderes, deuda local, predial y riesgo penal', ['riesgo-penal-compliance', 'congreso-remuneraciones', 'poder-judicial-cuentas',
                                                           'semaforo-deuda-estados', 'impuesto-predial-mexico', 'obras-alerta-ambiental']),
    ('🗳️', 'Elecciones, programas sociales, nómina, agua, energía y reglas fiscales', ['elecciones-2027-dinero', 'programas-sociales-2027', 'nomina-aguinaldo-isr',
                                                                                     'agua-sequia-estados', 'pemex-cfe-erario', 'multas-recargos-fiscales-2027']),
    ('🧭', 'Fraude financiero, seguridad, educación, municipios, aire y nepotismo', ['fraudes-financieros-condusef', 'seguridad-guardia-nacional', 'universidades-becas-asf',
                                                                                  'compras-municipales-ramo33', 'aire-emisiones-transicion', 'nepotismo-conflictos-interes']),
]

# Ronda 62B: el lote nuevo se listaba solo al pie de sus propias páginas (candado del autor: en las 23 anteriores solo
# cambiaba el sello). Ronda 67 (05-12-2026, aprobado por el autor): el conjunto queda vacío y todas las Auditorías en
# imágenes se enlazan entre sí en su pie; en las anteriores cambia ese pie y nada de su cuerpo. Una investigación que
# deba quedar fuera del pie de las demás vuelve a entrar aquí, con decisión del autor.
SOLO_EN_NUEVAS = set()


def _se_lista(i, actual):
    return i not in SOLO_EN_NUEVAS or actual in SOLO_EN_NUEVAS


# Ronda 61 (03-12-2026): el mapa único del Centro de Investigaciones. Cada investigación pertenece a UN canal temático;
# de aquí leen el canal la Auditoría en imágenes, su expediente y el Centro (expedientes_inv.py). El título, la imagen y
# la pregunta siguen saliendo de AUDITORIAS y el expediente, de expedientes_inv: aquí no se repite ninguno.
# (id del canal, nombre, ícono de trazo de auditor_bento, investigaciones). Una investigación nueva necesita aquí su canal.
CANALES = [
    ('megaobras', 'Megaobras y seguimiento', 'edificio',
     ['inversion-megaobras', 'tren-maya', 'dos-bocas', 'aifa', 'tren-toluca', 'megafarmacia', 'agronitrogenados', 'fertinal',
      'estela-luz', 'refineria-tula', 'enciclomedia', 'pemex-cfe-erario']),
    ('seguridad', 'Seguridad, Defensa y Justicia', 'escudo', ['bunker-garcia-luna', 'poder-judicial-cuentas', 'seguridad-guardia-nacional']),
    ('ambiente', 'Ecocidios, Agua y Ambiente', 'hoja', ['guaymas-gas', 'crisis-ambiental', 'obras-alerta-ambiental', 'agua-sequia-estados', 'aire-emisiones-transicion']),
    ('contratos', 'Contratos, 69-B y Compras públicas', 'factura', ['ine-contratos', 'medicamentos-imss', 'contratos-69b', 'publicidad-oficial', 'compras-municipales-ramo33',
      'nepotismo-conflictos-interes']),
    ('deuda', 'Deuda, Presupuesto y Salud', 'panel',
     ['deuda-soberana', 'deuda-congreso-2027', 'ramo-33', 'lego-cienega', 'fobaproa', 'farac-carretero', 'seguro-popular', 'imss-bienestar-proveedores', 'imss-viabilidad-2035',
      'congreso-remuneraciones', 'semaforo-deuda-estados', 'elecciones-2027-dinero', 'programas-sociales-2027', 'universidades-becas-asf']),
    ('antilavado', 'Antilavado (LFPIORPI), Fiscal y Fraude', 'lupa', ['huachicol-fiscal', 'antilavado-inmobiliario', 'fraude-mexico', 'reforma-fiscal-2027', 'salario-recaudacion',
      'riesgo-penal-compliance', 'impuesto-predial-mexico', 'nomina-aguinaldo-isr', 'multas-recargos-fiscales-2027', 'fraudes-financieros-condusef', 'empleo-formal-costo-patronal']),
]
CENTRO = 'expedientes-investigacion.html'

# Ronda 99D (16-12-2026): el modo principal del Auditor de cada investigación, para el filtro del Noticiero y el catálogo
# del agente lector. Las de la Oleada 1 lo traen dicho por el autor (MODO_PRINCIPAL); las demás toman el de su canal
# (MODO_CANAL), que es lectura nuestra. El modo cambia la forma de leerla, nunca sus datos.
MODO_CANAL = {'megaobras': 'inspector', 'seguridad': 'periodista', 'ambiente': 'ambientalista', 'contratos': 'inspector',
              'deuda': 'ciudadano', 'antilavado': 'inspector'}
MODO_PRINCIPAL = {'riesgo-penal-compliance': 'inspector', 'congreso-remuneraciones': 'periodista', 'poder-judicial-cuentas': 'periodista',
                  'semaforo-deuda-estados': 'inspector', 'impuesto-predial-mexico': 'ciudadano', 'obras-alerta-ambiental': 'ambientalista',
                  # Ronda 99E: la Oleada 2, dicho por el autor.
                  'elecciones-2027-dinero': 'periodista', 'programas-sociales-2027': 'ciudadano', 'nomina-aguinaldo-isr': 'ciudadano',
                  'agua-sequia-estados': 'ambientalista', 'pemex-cfe-erario': 'inspector', 'multas-recargos-fiscales-2027': 'inspector',
                  # Ronda 99G: la Oleada 3, dicho por el autor.
                  'fraudes-financieros-condusef': 'ciudadano', 'seguridad-guardia-nacional': 'periodista', 'universidades-becas-asf': 'ciudadano',
                  'compras-municipales-ramo33': 'inspector', 'aire-emisiones-transicion': 'ambientalista', 'nepotismo-conflictos-interes': 'inspector',
                  # Ronda 99L: dicho por el autor.
                  'empleo-formal-costo-patronal': 'ciudadano'}


def modo_de(id_):
    """El modo principal del Auditor para una investigación."""
    return MODO_PRINCIPAL.get(id_) or MODO_CANAL[canal_de(id_)[0]]



def _valida_canales():
    ids = [a[0] for a in AUDITORIAS]
    en = [i for c in CANALES for i in c[3]]
    if sorted(en) != sorted(ids):
        raise SystemExit('auditorias.py: cada investigación va en un canal de CANALES, y solo en uno. Revisa: %s' % ', '.join(
            sorted(set(ids) ^ set(en)) or sorted(i for i in set(en) if en.count(i) > 1)))


def canal_de(id_):
    """(id, nombre, ícono) del canal temático de una investigación."""
    return next(c[:3] for c in CANALES if id_ in c[3])


def centro_liga(canal='', pestana='auditorias'):
    """La liga al Centro de Investigaciones, con el canal ya filtrado si se pide."""
    return '%s%s#%s' % (CENTRO, ('?canal=' + canal) if canal else '', pestana)


def vinculo(id_):
    """El renglón del mapa único: la investigación, su expediente y su canal, cada dato leído de su módulo."""
    import expedientes_inv
    a = next(x for x in AUDITORIAS if x[0] == id_)
    b = expedientes_inv.para_bot(id_)
    return {'id': id_, 'tit': html.unescape(re.sub('<[^>]+>', '', a[5])).strip(), 'au': archivo(id_), 'img': a[1],
            'canal': canal_de(id_), 'ex': b['ex'], 'exn': b['exn'], 'ab': b['ab'], 'nd': b['nd'], 'nb': b['nb'], 'np': b['np']}


# Recorrido de cada investigacion (propuesta de Astra, entrega 1, 10-10-2026):
# entender el caso aqui, explorar sus numeros en «Numeros» y revisar la
# evidencia en el Inspector. id: (tarjeta de Numeros, que la abre, modulo del
# Inspector, que revisa).
RUTAS = {
    'tren-maya': ('eb-cuenta-federal', 'La Cuenta Pública federal y el peritaje del Tren Maya',
                  'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'dos-bocas': ('eb-egresos', 'Cuánto recibe cada ramo, Pemex incluido',
                  'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'deuda-soberana': ('eb-ccreloj', 'El reloj del costo de la deuda',
                       'radar-tablero.html', 'El radar hacendario: la deuda de cada administración'),
    'aifa': ('eb-egresos', 'Cuánto recibe cada ramo, Defensa incluida',
             'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'ramo-33': ('eb-mapa', 'El mapa de lo que baja a cada estado',
                'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'lego-cienega': ('eb-mapa', 'El mapa de lo que baja a cada estado',
                     'herramienta-inspector-entes.html', 'El auditor de entes públicos'),
    'tren-toluca': ('eb-egresos', 'Cuánto recibe cada ramo, la SICT incluida',
                    'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'megafarmacia': ('eb-salud', 'El gasto en salud, institución por institución',
                     'herramienta-inspector-asf.html', 'Lo que auditó la ASF, ente por ente'),
    'huachicol-fiscal': ('eb-ingresos', 'De dónde sale el dinero: el IEPS en la Ley de Ingresos',
                         'herramienta-inspector-efos.html', 'La lista negra del SAT'),
    'ine-contratos': ('eb-egresos', 'Cuánto recibe cada ramo, el INE incluido (Ramo 22)',
                      'herramienta-inspector-entes.html#ente=federal:ine', 'La ficha técnica del INE en el Auditor de entes públicos'),
    'guaymas-gas': ('eb-egresos', 'Cuánto recibe cada ramo, Medio Ambiente y Energía incluidos',
                    'herramienta-ambiente-crisis.html', 'Crisis ambientales y el presupuesto de la ASEA'),
    'medicamentos-imss': ('eb-egresos', 'Cuánto recibe cada ramo, el IMSS y Salud incluidos',
                          'contratos-publicos.html?i=050GYR', 'Los contratos del IMSS en ComprasMX 2025 y 2026'),
    'deuda-congreso-2027': ('proyeccion2027', 'El Paquete Económico 2027 y la Ley de Ingresos',
                            'noticias-auditavision.html#col-lif-2027-deuda-y-multas', 'El cotejo documento por documento en Verificamos'),
    'inversion-megaobras': ('eb-egresos', 'Cuánto se destina a inversión y desarrollo económico en el PEF',
                            'herramienta-megaobras.html', 'Las 5 aplicaciones de Inversión y Megaobras: simuladores, sexenios y estados de resultados'),
    'agronitrogenados': ('eb-egresos', 'Cuánto recibe cada ramo, Pemex incluido',
                         'herramienta-megaobras-sector.html#obra-agronitrogenados', 'La ficha y los informes de la ASF sobre Agronitrogenados'),
    'fertinal': ('eb-egresos', 'Cuánto recibe cada ramo, Pemex incluido',
                 'herramienta-megaobras-sector.html#obra-fertinal', 'La ficha, el estado de resultados y las auditorías de Grupo Fertinal'),
    'estela-luz': ('eb-egresos', 'El gasto del Gobierno Federal por ramo',
                   'herramienta-megaobras-sector.html#obra-estela-luz', 'La ficha y la revisión de situación excepcional de la ASF sobre la Estela de Luz'),
    'bunker-garcia-luna': ('eb-egresos', 'Cuánto recibe cada ramo, Seguridad incluida',
                           'herramienta-megaobras-sector.html#obra-bunker-garcia-luna', 'La ficha del Búnker de Seguridad y las auditorías de Plataforma México'),
    'refineria-tula': ('eb-egresos', 'Cuánto recibe cada ramo, Pemex incluido',
                       'herramienta-megaobras-sector.html#obra-refineria-tula', 'La ficha y la auditoría de la ASF sobre la Refinería Bicentenario en Tula'),
    'enciclomedia': ('eb-egresos', 'Cuánto recibe cada ramo, Educación Pública (Ramo 11) incluida',
                     'herramienta-megaobras-sector.html#obra-enciclomedia', 'La ficha y las siete auditorías de la ASF al Programa Enciclomedia'),
    'fobaproa': ('eb-ccreloj', 'El reloj del costo financiero de la deuda y el Ramo 34',
                 'herramienta-megaobras-sector.html#obra-fobaproa', 'La ficha del rescate bancario FOBAPROA-IPAB y su estado de resultados'),
    'farac-carretero': ('eb-ccreloj', 'El costo financiero y los pasivos del sector público',
                        'herramienta-megaobras-sector.html#obra-farac-carretero', 'La ficha del rescate carretero FARAC-FONADIN y las auditorías de la ASF'),
    'seguro-popular': ('eb-salud', 'El gasto en salud, institución por institución',
                       'datos-salud-sistema.html#sal-transicion', 'Del Seguro Popular al IMSS-Bienestar en Datos · Salud pública, con su tablero y sus fuentes'),
}


def ruta(id_):
    import auditorias_base
    if id_ in auditorias_base.IDS:
        # Ronda 62B: el recorrido lleva a la herramienta donde se revisa el caso (el simulador, las cifras, el catálogo).
        (h2, t2, d2, b2), (h3, t3, d3, b3) = auditorias_base.ruta(id_)
        pasos = [('📖', 'Entiende el caso', 'Qué dice la base, qué mide cada cifra, quién interviene y qué falta saber.', '#auLectura', 'Leer el caso', ' aqui'),
                 ('💰', t2, d2 + '.', h2, b2, ''), ('🔍', t3, d3 + '.', h3, b3, '')]
    else:
        ancla, num_txt, insp, insp_txt = RUTAS[id_]
        pasos = [
            ('📖', 'Entiende el caso', 'Qué pasó, cuánto dinero involucra, quién interviene y qué falta saber.',
             '#auLectura', 'Leer el caso', ' aqui'),
            ('💰', 'Explora los números', num_txt + ', con su fuente oficial.',
             'sigue-el-dinero.html?abrir=' + ancla, 'Ir a Números', ''),
            ('🔍', 'Revisa la evidencia', insp_txt + ': los documentos que sostienen el caso.',
             insp, 'Abrir el Inspector', ''),
        ]
    return ('      <section class="camino au-ruta" aria-labelledby="auRutaTit">\n'
            '        <h2 class="camino-tit" id="auRutaTit">El recorrido de esta investigación</h2>\n'
            '        <p class="camino-txt">Tres pasos: entender el caso, comprobar sus números y revisar los documentos que lo sostienen.</p>\n'
            '        <ol class="camino-pasos camino-tres">\n%s\n        </ol>\n      </section>') % '\n'.join(
        '          <li class="camino-paso%s"><span class="camino-num" aria-hidden="true">%d</span>'
        '<span class="camino-ico" aria-hidden="true">%s</span><b class="camino-que">%s</b>'
        '<span class="camino-det">%s</span><a class="camino-ir" href="%s">%s ➔</a></li>'
        % (aqui, n, ico, que, det, href, ir) for n, (ico, que, det, href, ir, aqui) in enumerate(pasos, 1))


def archivo(id_):
    return 'auditoria-%s.html' % id_


# --- Lectura breve (propuesta de Astra, puntos 3 y 8; entrega 5, 10-10-2026)
# La lectura ampliada la pinta auditoria-imagen.js; esta va escrita en el
# HTML para que un buscador la lea sin JavaScript. Responde cinco preguntas
# con los mismos datos de window.AUDIT_DB: nada se teclea aqui.
EXPEDIENTE = {'tren-maya': 'tren-maya', 'dos-bocas': 'dos-bocas', 'aifa': 'aifa', 'tren-toluca': 'tren-toluca',
              'megafarmacia': 'birmex', 'lego-cienega': 'cuchillo-ii'}
_DB = None


def db():
    global _DB
    if _DB is None:
        s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'audit-database.js'), encoding='utf-8').read()
        _DB = json.loads(s[s.index('{'):s.rindex('}') + 1])
    return _DB


def _mdp(v):
    return '$%s mdp' % format(round(v, 1), ',.1f')


def _chip(e, pend=None):
    e = e if e in ('oficial', 'pendiente') else 'derivado'
    return '<span class="est-chip est-%s"%s>%s</span>' % (e, ' data-pend="%s"' % pend if pend else '', 'auditada' if e == 'derivado' else e)


def _doc(texto, url):
    return '<a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a>' % (esc_attr(url), html.escape(texto))


def _ref(clave):
    return next((r['url'] for r in db().get('referencias_legales', []) if r.get('id') == clave), None)


def _datos(id_):
    import auditorias_base
    if id_ in auditorias_base.IDS:
        return auditorias_base.datos(id_)   # Ronda 62B: se arma con la base cada vez; no vive en window.AUDIT_DB
    D = db()
    if id_ in EXPEDIENTE:
        f = next(x for x in D['expedientes']['fichas'] if x['id'] == EXPEDIENTE[id_])
        docs = [_doc('Cuenta Pública %s, auditoría %s: %s' % (a['cp'], a['num'], a['titulo']), a['url']) for a in f['auditorias'] if a.get('url')]
        falta = f['alcance'] + (' Un monto «por aclarar» no es un daño probado: es dinero que el ente no comprobó al cierre de la auditoría y que sigue en proceso.'
                                if any(a.get('porAclarar') for a in f['auditorias']) else '')
        que = f['hallazgo']
        if id_ == 'lego-cienega':
            falta += (' La ampliación de la planta de LEGO que se ha anunciado no tiene todavía un documento oficial en esta plataforma: '
                      'su monto no se suma a ninguna cifra.')
        return {'que': que, 'cuanto': [(c['valor'], c['etq'], c['estado'], None) for c in f['cifras']],
                'quien': f['ente'] + '. Revisó la Auditoría Superior de la Federación.',
                'docs': [html.escape(f['fuente']) + '.'] + docs, 'falta': falta}
    P = D['panoramaErario']
    if id_ == 'deuda-soberana':
        e = next(x for x in P['egresos'] if x['id'] == 'egr-costofin')
        return {'que': e['queCubre'] + ' La Ley Federal de Presupuesto (art. 2º, fracc. XXV) deja fuera del gasto neto total las amortizaciones: este renglón paga el precio de lo prestado, no devuelve el capital.',
                'cuanto': [(_mdp(e['montoMdp']), 'al año en el Presupuesto de Egresos 2026 (%s)' % e['clave'], e['estado'], None),
                           (_mdp(e['montoMdp'] / 365), 'cada día: el monto anual entre 365', 'derivado', None),
                           ('%.1f %%' % (e['montoMdp'] / P['totalPEF'] * 100), 'del Presupuesto de Egresos 2026 (%s)' % _mdp(P['totalPEF']), 'derivado', None)],
                'quien': 'Lo aprueba la Cámara de Diputados en el Presupuesto de Egresos y lo paga el Gobierno Federal. Fundamento: ' + e['ley'] + '.',
                'docs': [_doc('Presupuesto de Egresos de la Federación 2026, ' + e['clave'], _ref('ref-pef2026'))],
                'falta': 'Esta es la cifra aprobada para 2026. Lo que de verdad se pague se sabrá en la Cuenta Pública 2026, que Hacienda entrega a la Cámara de Diputados al año siguiente.'}
    if id_ == 'ramo-33':
        r = next(x for x in P['federalizado']['componentes'] if x['id'] == 'fed-r33')
        cp = D['cuenta_publica_asf']['cp2024']
        mdb = D['cuenta_publica_asf']['fuentes']['MDB2024']
        return {'que': r['queEs'],
                'cuanto': [(_mdp(r['montoMdp']), 'Ramo 33 aprobado para 2026 (%s)' % r['clave'], r['estado'], None),
                           (format(cp['federalizado']['auditorias'], ','), 'auditorías de la ASF al gasto federalizado de la Cuenta Pública 2024', cp['estado'], None),
                           (_mdp(cp['federalizado']['porAclarar'] / 1e6), 'quedó por aclarar en esas auditorías (Cuenta Pública 2024)', cp['estado'], None)],
                'quien': 'La Federación transfiere; los estados y municipios gastan; la Auditoría Superior de la Federación revisa (Ley de Coordinación Fiscal, art. 49).',
                'docs': [_doc('Presupuesto de Egresos de la Federación 2026, ' + r['clave'], _ref('ref-pef2026')),
                         _doc(mdb['corto'], mdb['url']), _doc('Ley de Coordinación Fiscal', _ref('ref-lcf'))],
                'falta': 'Las cifras de la ASF son de la Cuenta Pública 2024, la última revisada completa; las del presupuesto, de 2026. Son años distintos y se muestran juntas solo para dar escala.'}
    if id_ == 'huachicol-fiscal':
        H = D['huachicol_fiscal']
        J, R = H['en_juego'], H['reconocimiento']
        il = H['fuentes']['ilif27']
        return {'que': 'El Gobierno lo reconoce por escrito: en la exposición de motivos de la Ley de Ingresos 2027 dice que «%s». Las prácticas que nombra: %s.' % (R['cita'], R['practicas']),
                'cuanto': [(_mdp(J['ieps_combustibles_2027_mdp']), 'de IEPS de gasolinas y diésel que se espera cobrar en 2027 (Ley de Ingresos 2027, p. %s)' % re.sub(r' \((.*)\)$', r': \1', J['pagina']), J['estado'], None),
                           (_mdp(J['uno_por_ciento_mdp']), 'cada 1 % que se evada: el monto anterior entre 100', 'derivado', None),
                           ('Sin cifra', 'cuánto se evade de verdad', 'pendiente', 'huachicol-evasion')],
                'quien': 'El SAT cobra el IEPS y la Agencia Nacional de Aduanas revisa lo que entra al país; Hacienda propone la Ley de Ingresos y la Cámara de Diputados la aprueba.',
                'docs': [_doc(il['doc'], il['url'])],
                'falta': 'Ni el SAT ni Hacienda han publicado cuánto se pierde: el dato sigue pendiente por falta de transparencia de esas dependencias. ' + H['estudios']['texto']}
    A = D.get('auditorias_actuales') or {}
    if id_ in A:
        x = A[id_]
        c = x.get('cifras') or {}
        docs = [_doc(f['doc'], f['url']) for f in x['fuentes']]
        if id_ == 'ine-contratos':
            cuanto = [
                (_mdp(c['ejercido_2025_mdp']), 'ejercidos por el INE en la Cuenta Pública 2025 (Ramo 22)', 'oficial', None),
                (_mdp(c['aprobado_2026_mdp']), 'aprobados para el INE en el Presupuesto de Egresos 2026', 'oficial', None),
                (_mdp(c['asf_cp2024_por_aclarar_mdp']), 'quedaron por aclarar en %d auditorías de la ASF (Cuenta Pública 2024)' % c['asf_cp2024_auditorias'], 'oficial', None),
                ('En revisión', 'contratos de Cajas Graf señalados en prensa (INE e IEE Sonora)', 'pendiente', x['pendiente_id']),
            ]
        elif id_ == 'guaymas-gas':
            cuanto = [
                ('%s ha' % c['superficie_sener_ha'], 'superficie del proyecto en Guaymas según la Secretaría de Energía (21-10-2026)', 'oficial', None),
                ('%s ha' % c['diferencia_ha'], 'diferencia frente a las %s ha señaladas en tribuna (%s − %s)' % (int(c['superficie_tribuna_ha']), int(c['superficie_tribuna_ha']), c['superficie_sener_ha']), 'derivado', None),
                ('%s buques al año' % c['buques_anuales'], 'máximo de buques metaneros (4 %% del tránsito de la zona) y %s mil m³ de almacenamiento' % c['almacenamiento_mil_m3'], 'oficial', None),
                (_mdp(c['asea_2026_mdp']), 'presupuesto 2026 de la ASEA (Ramo 16, unidad G00), la agencia que revisa el impacto ambiental', 'oficial', None),
                ('Sin publicar', 'contrato de comodato sobre el predio en Guaymas y resolutivo ambiental', 'pendiente', x['pendiente_id']),
            ]
        elif id_ == 'medicamentos-imss':
            cuanto = [
                (_mdp(c['imss_monto_mdp']), 'en %s contratos del IMSS registrados en ComprasMX (2025 y 2026)' % format(c['imss_contratos'], ','), 'oficial', None),
                ('%s %% (%s)' % (c['imss_adj_directa_pct'], _mdp(c['imss_adj_directa_mdp'])), 'del monto del IMSS asignado por adjudicación directa (%s ÷ %s)' % (_mdp(c['imss_adj_directa_mdp']), _mdp(c['imss_monto_mdp'])), 'derivado', None),
                (_mdp(c['imss_bienestar_monto_mdp']), 'en %s contratos de IMSS-Bienestar (%s %% por adjudicación directa)' % (format(c['imss_bienestar_contratos'], ','), c['imss_bienestar_adj_directa_pct']), 'oficial', None),
                (_mdp(c['birmex_monto_mdp']), 'en %s contratos de Birmex (%s %% por adjudicación directa)' % (format(c['birmex_contratos'], ','), c['birmex_adj_directa_pct']), 'oficial', None),
                ('Sin contrato oficial', 'señalamientos en prensa por más de $800 mdp en medicinas (2023-2024)', 'pendiente', x['pendiente_id']),
            ]
        elif id_ == 'deuda-congreso-2027':
            cuanto = [
                (_mdp(c['ingresos_totales_2027_mdp']), 'ingresos totales estimados en la Ley de Ingresos 2027 (DOF 13-11-2026), aprobada por Diputados y Senado', 'oficial', None),
                (_mdp(c['techo_deuda_interna_2027_mdp']), 'techo de endeudamiento interno neto autorizado para 2027 (%d votos a favor y %d en contra en Diputados)' % (c['votos_diputados_favor'], c['votos_diputados_contra']), 'oficial', None),
                (_mdp(c['costo_financiero_2027_mdp']), 'costo financiero de la deuda propuesto para 2027 en el Paquete Económico', 'oficial', None),
                ('BBB+ → BBB (déficit 4.61 % del PIB en 2026; deuda 61.17 % en 2030)', 'ajuste y proyecciones del reporte soberano de HR Ratings (15-10-2026)', 'oficial', None),
                ('DOF 13-11-2026', 'publicación de la Ley de Ingresos 2027; rige desde el 1 de enero de 2027', 'oficial', None),
            ]
        elif id_ == 'inversion-megaobras':
            cuanto = [
                (_mdp(c['obras_presu_mdp']), 'presupuesto inicial documentado de las %d obras (1988–2024)' % c['obras_n'], 'derivado', None),
                ('%s (+%s %%)' % (_mdp(c['obras_real_mdp']), c['obras_sobrecosto_pct']), 'costo real documentado de las %d obras (%s por encima de lo previsto)' % (c['obras_n'], _mdp(c['obras_brecha_mdp'])), 'derivado', None),
                (_mdp(c['rescates_real_mdp']), 'costo comprometido aparte en los %d rescates (FOBAPROA-IPAB y FARAC carretero)' % c['rescates_n'], 'derivado', None),
                ('−%s al año' % _mdp(c['balance_neto_anual_mdp']), 'pérdida neta anual en los %d proyectos con dato publicado (%d pierden %s y %d gana %s)' % (c['n_con_dato_anual'], 5, _mdp(c['balance_pierde_mdp']), 1, _mdp(c['balance_gana_mdp'])), 'derivado', None),
                ('4 obras sin dato', 'operación anual no publicada por separado (Megafarmacia, Tren Interurbano, Agronitrogenados y Búnker)', 'pendiente', x['pendiente_id']),
            ]
        else:
            cuanto = [
                (_mdp(p['v']) if 'v' in p else p['txt'], p['tit'] + ': ' + p['etq'], p['est'], p.get('pend'))
                for p in x.get('cont') or []
            ]
        return {'que': x['que'], 'cuanto': cuanto, 'quien': x['quien'], 'docs': docs, 'falta': x['falta']}
    raise SystemExit('Sin lectura breve para %s' % id_)


def lectura(id_):
    d = _datos(id_)
    cuanto = '\n'.join('            <li><b>%s</b> %s %s</li>' % (html.escape(v), html.escape(etq), _chip(e, pend)) for v, etq, e, pend in d['cuanto'])
    docs = '\n'.join('            <li>%s</li>' % x for x in d['docs'])
    r_que, r_cuanto = d.get('rotulos') or ('Qué pasó', 'Cuánto dinero')   # Ronda 62B: una ley o una encuesta no son «dinero»
    filas = [('🔎', r_que, '<p>%s</p>' % html.escape(d['que'])),
             ('💰', r_cuanto, '<ul>\n%s\n          </ul>' % cuanto),
             ('🏛️', 'Quién interviene', '<p>%s</p>' % html.escape(d['quien'])),
             ('📄', 'Qué documento lo acredita', '<ul>\n%s\n          </ul>' % docs),
             ('❓', 'Qué falta saber', '<p>%s</p>' % html.escape(d['falta']))]
    return ('      <section class="au-lectura" id="auLectura" aria-labelledby="auLecTit">\n'
            '        <h2 class="au-sec-tit" id="auLecTit">📝 Lectura breve</h2>\n'
            '        <p class="au-sec-txt">El caso en cinco preguntas, con sus documentos. Más abajo, la lectura ampliada: las cuentas paso a paso.</p>\n'
            '        <dl class="au-lec">\n%s\n        </dl>\n      </section>') % '\n'.join(
        '          <div class="au-lec-fila"><dt><span aria-hidden="true">%s</span> %s</dt><dd>%s</dd></div>' % f for f in filas)


def tema_de(id_):
    return [t for t in TEMAS if id_ in t[2]][0]


def temas(actual):
    """Las investigaciones por tema y la nota de como verificamos. Vivian en
    la portada («Por donde empezar»); el 10-10-2026 el autor las saco de
    ahi y viven al pie de cada investigacion."""
    au = {a[0]: a for a in AUDITORIAS}
    grupos = '\n'.join(
        '          <div class="au-tema%s"><span class="au-tema-tit">%s %s%s</span>%s</div>' % (
            ' au-tema-actual' if actual in ids else '', ico, tit,
            ' <small>· el tema de esta investigación</small>' if actual in ids else '',
            ''.join(('<span aria-current="page">%s</span>' if i == actual else '<a href="%s">%%s</a>' % archivo(i)) % au[i][5]
                    for i in ids))
        for ico, tit, ids in sorted(TEMAS, key=lambda t: actual not in t[2]) if any(_se_lista(i, actual) for i in ids))
    return ('        <div class="au-temas">\n%s\n        </div>\n'
            '        <p class="au-metodo"><span aria-hidden="true">🔎</span> <b>Cómo verificamos:</b> cada cifra lleva su fuente oficial y su estado: '
            '<span class="est-chip est-oficial">oficial</span> <span class="est-chip est-derivado">auditada</span> '
            '<span class="est-chip est-pendiente">pendiente</span>. Las imágenes son ilustraciones, no evidencia. '
            '<a href="indice.html#metodologia">Lee la metodología y las novedades ➔</a></p>') % grupos


def otras(actual):
    filas = []
    mismo = tema_de(actual)[2]
    for a in sorted(AUDITORIAS, key=lambda a: a[0] not in mismo):
        if a[0] == actual or not _se_lista(a[0], actual):
            continue
        filas.append('          <a class="au-otra" href="%s"><img src="%s" alt="" loading="lazy">'
                     '<span class="au-otra-txt"><span class="au-otra-badge">%s</span>%s</span></a>'
                     % (archivo(a[0]), a[1], a[4], a[5]))
    return '\n'.join(filas)


def _canal():
    """Ronda 72: el botón del Canal de WhatsApp al pie de cada investigación; nada mientras no haya canal."""
    import apartados
    b = getattr(__import__('sys').modules.get('__main__'), 'canal_whatsapp', apartados.canal_whatsapp)('av-wa-pie')
    return ('\n      <p class="av-wa-fila">%s</p>' % b) if b else ''


def pagina(a, sello):
    id_, img, nota_img, alt, badge, titulo, pregunta = a
    # LEGO necesita el padron municipal del INEGI; las demas no lo cargan.
    extra = ('\n  <script src="assets/auditor/js/municipios-efipem.js?v=%s"></script>' % sello
             if id_ == 'lego-cienega' else '')
    import auditorias_base
    if id_ in auditorias_base.IDS:
        extra = '\n  <script type="application/json" id="auBase">%s</script>' % auditorias_base.para_pagina(id_)
    return '''<!DOCTYPE html>
<!-- Página generada por herramientas/auditorias.py: no la edites a mano. -->
<html lang="es" data-theme="light">
<head>
  <meta charset="UTF-8">
  {csp}
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{titulo_doc}</title>
  <meta name="description" content="{pregunta_attr}">
{sociales}
  {articulo}
  <meta name="theme-color" content="#0b2a63">
  <meta name="color-scheme" content="light">
  {favicon}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400&family=Source+Serif+4:ital,wght@0,400;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/auditor/css/auditavision.css?v={sello}">
  <script src="assets/auditor/js/iconos.js?v={sello}"></script>
  <script src="assets/auditor/js/acceso.js?v={sello}"></script>
  <script src="assets/auditor/js/tokens.js?v={sello}"></script>
  <script src="assets/auditor/js/volver-auditor.js?v={sello}" defer></script>
  <link rel="stylesheet" href="assets/auditor/css/civico.css?v={sello}">
  <link rel="stylesheet" href="assets/auditor/css/apartados.css?v={sello}">
  <link rel="stylesheet" href="assets/auditor/css/puerta.css?v={sello}">
  <link rel="stylesheet" href="assets/auditor/css/auditoria-imagen.css?v={sello}">
</head>
<body data-pagina="apartado">
{cabecera}

  <main class="apartado au-pagina" id="contenido">
    <header class="au-hero">
      <img class="au-hero-img" src="{img}" alt="{alt}">
      <span class="au-hero-ia">{nota_img}</span>
      <div class="au-hero-velo"></div>
      <div class="apartado-ancho au-hero-txt">
        <nav class="apartado-migas" aria-label="Estás en"><a href="index.html">Inicio</a> <span aria-hidden="true">›</span> <a href="index.html#auditoria-en-imagenes">Auditoría en imágenes</a> <span aria-hidden="true">›</span> <span>{titulo}</span></nav>
        <span class="au-hero-badge">{badge}</span>
        <h1 class="au-hero-tit">{titulo}</h1>
        <p class="au-hero-preg">{pregunta}</p>
{guarda}
      </div>
    </header>

    <div class="apartado-ancho apartado-cuerpo">
{ruta}

{lectura}

      <div id="auImg" class="au-raiz" data-id="{id}">
        <noscript><p>Esta página arma sus cuentas con JavaScript a partir de la base de datos de la plataforma. Actívalo para verlas.</p></noscript>
      </div>

{servicio}

      <section class="au-otras-sec" aria-labelledby="auOtrasTit">
        <h2 class="au-sec-tit" id="auOtrasTit">🖼️ Otras auditorías en imágenes</h2>
{temas}
        <div class="au-otras">
{otras}
        </div>
      </section>
    </div>
  </main>

  <footer class="apartado-pie">
    <div class="apartado-ancho">
      <a class="apartado-volver" href="index.html#auditoria-en-imagenes">← Volver a Auditoría en imágenes</a>
      <a class="apartado-volver apartado-indice" href="indice.html">🗂️ Índice general</a>
      <a class="apartado-volver" href="aviso-de-privacidad.html">🔒 Aviso de privacidad</a>
      <a class="apartado-volver" href="derecho-de-replica.html">✉️ Derecho de réplica</a>
      <span class="apartado-pie-txt">Auditavisión · Toda cifra lleva su fuente oficial. Versión publicada: <b>{sello}</b></span>
    </div>
  </footer>

  <script src="assets/auditor/js/audit-database.js?v={sello}"></script>{extra}
  <script src="assets/auditor/js/apartados.js?v={sello}"></script>
  <script src="assets/auditor/js/comunidad.js?v={sello}"></script>
  <script src="assets/auditor/js/auditoria-imagen.js?v={sello}"></script>
</body>
</html>
'''.format(csp=seguridad.meta(), titulo_doc=seo.titulo_auditoria(titulo), articulo=seo.articulo(archivo(id_), titulo, pregunta, img), pregunta_attr=esc_attr(pregunta), favicon=FAVICON,
           sello=sello, cabecera=cabecera(archivo(id_), sello, archivo(id_)), img=img, alt=esc_attr(alt), nota_img=nota_img,
           titulo=titulo, badge=badge, pregunta=pregunta, id=id_, otras=otras(id_), temas=temas(id_), extra=extra, ruta=ruta(id_), lectura=lectura(id_), guarda=unido(id_, titulo), servicio=expediente_puerta(id_, titulo) + '\n' + servicio(titulo, id_) + _canal(),
           sociales=sociales(archivo(id_), re.sub('<[^>]+>', '', titulo) + ' · Auditavisión', pregunta, img))



def guarda(id_, titulo, clase='au-guarda'):
    """Ronda 26E: «Guardar en mi portafolio» de cada investigación. Lo mueve volver-auditor.js: guarda en av-portafolio
    (solo en el navegador) el título, la fecha y la dirección de la investigación; nunca una cifra. Ícono SVG de trazo."""
    from auditor_bento import ico
    t = html.unescape(re.sub('<[^>]+>', '', titulo)).strip()
    return ('<button type="button" class="%s" data-av-guarda data-q="%s" data-u="%s" aria-pressed="false">'
            '%s<span>Guardar en mi portafolio</span></button>') % (clase, esc_attr(t), esc_attr(archivo(id_)), ico('marcador', 18))


def unido(id_, titulo):
    """Ronda 61: el bloque unificado de la cabecera de cada investigación: la liga a su expediente y «Guardar en mi
    portafolio». Es lo único que cambia en estas páginas; no trae cifras."""
    from auditor_bento import ico
    v = vinculo(id_)
    return ('        <div class="au-unido">'
            '<a class="au-unido-ex" href="%s">%s<span>Expediente %s · %s</span></a>'
            '%s</div>') % (v['ex'], ico('carpeta', 18), 'abierto' if v['ab'] else 'documentado', v['exn'], guarda(id_, titulo))


def expediente_puerta(id_, titulo=''):
    """La puerta de cada investigación a su expediente de control interno
    (pedido del autor, 17-11-2026: «que quede vinculado»). No repite cifras.
    Ronda 61: es el mismo bloque unificado del encabezado, al pie: el expediente, «Guardar en mi portafolio» y su
    canal en el Centro de Investigaciones."""
    from auditor_bento import ico
    v = vinculo(id_)
    det = ['%d documento%s' % (v['nd'], '' if v['nd'] == 1 else 's')]
    if v['nb']:
        det.append('%d en su bitácora' % v['nb'])
    if v['np']:
        det.append('%d pendiente%s' % (v['np'], '' if v['np'] == 1 else 's'))
    return ('      <aside class="au-servicio au-expediente" aria-label="Expediente de control interno">\n'
            '        <p><b>🗂️ Su expediente de control interno: %s.</b> Junta este caso con su bitácora del Noticiero, lo que sigue, '
            'lo que falta y sus dictámenes (%s). Se pone al día cada día y %s.</p>\n'
            '        <div class="au-unido au-unido-pie">'
            '<a class="camino-ir" href="%s">Abrir el expediente ➔</a>'
            '%s'
            '<a class="au-unido-canal" href="%s">%s<span>Centro de Investigaciones · %s</span></a></div>\n'
            '      </aside>') % (v['exn'], ', '.join(det),
                                 'sigue abierto' if v['ab'] else 'está documentado', v['ex'],
                                 guarda(id_, titulo or v['tit'], 'au-guarda au-guarda-claro'),
                                 centro_liga(v['canal'][0]), ico(v['canal'][2], 18), v['canal'][1])


# Ronda 88: de la lectura a la acción. El mapa único de cada investigación al servicio que le toca:
# id: (servicio de SERVICIOS, frase de acción, pregunta del banco del Auditor, ¿lleva el aviso de «señal, no acusación»?).
# La pregunta debe estar en preguntas_auditor.json y abrir una herramienta de ESE servicio (o su ficha): así la respuesta
# trae la tarjeta de su portal y, en el Modo Inspector, la herramienta va incluida (Ronda 57). Aquí no va ni un número:
# lo que gasta cada acción se lee de monetizacion.consumo(). Leer la investigación nunca gasta.
_ESC = 'Arma tu propio escenario con las obras y los rescates de la base: es un escenario, nunca un pronóstico.'
_PROV = 'Revisa a una empresa en el catálogo de contratos y en las listas oficiales, con su documento.'
_LUGAR = 'Revisa lo que le entra, lo que gasta y lo que debe tu estado o tu municipio.'
_EXP = 'Conoce qué entrega un expediente de investigación antes de pedir el tuyo.'
AUDITORIA_SERVICIO = {
    'tren-maya': ('escenarios', 'Compara lo que costó esta obra con lo aprobado y con las demás megaobras.', '¿Cuánto costó el Tren Maya?', False),
    'dos-bocas': ('escenarios', 'Compara lo que costó esta obra con lo aprobado y con las demás megaobras.', '¿Cuánto costó Dos Bocas?', False),
    'aifa': ('escenarios', 'Compara lo que costó esta obra con lo aprobado y con las demás megaobras.', '¿Cuánto costó el AIFA?', False),
    'tren-toluca': ('escenarios', 'Compara lo que costó esta obra con lo aprobado y con las demás megaobras.', '¿Cuánto cuesta el Tren Interurbano México-Toluca?', False),
    'fobaproa': ('escenarios', 'Mira lo que cuesta este rescate junto a las obras y los demás rescates de la base.', '¿Cuánto nos cuesta el FOBAPROA?', False),
    'farac-carretero': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'megafarmacia': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'agronitrogenados': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'fertinal': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'estela-luz': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'refineria-tula': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'enciclomedia': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'inversion-megaobras': ('escenarios', _ESC, 'Haz tu propia investigación', False),
    'crisis-ambiental': ('escenarios', 'Revisa las crisis ambientales de tu entidad y lo que se gasta frente a lo que cuesta el daño.', 'Crisis ambientales', False),
    'guaymas-gas': ('escenarios', 'Revisa los proyectos con alerta ambiental y de dónde sale su dinero.', 'Auditor ambiental', False),
    'deuda-soberana': ('radiografia', _LUGAR, '¿Cuánto debe Jalisco?', False),
    'deuda-congreso-2027': ('radiografia', _LUGAR, '¿Cuánto debe Jalisco?', False),
    'lego-cienega': ('radiografia', _LUGAR, '¿Cuánto debe Nuevo León?', False),
    'ramo-33': ('radiografia', _LUGAR, '¿Cuánto le llega a Oaxaca de la Federación?', False),
    'seguro-popular': ('radiografia', _LUGAR, '¿Cuánto le llega a Oaxaca de la Federación?', False),
    'ine-contratos': ('diligencia', _PROV, 'Catálogo histórico de contratistas', True),
    'medicamentos-imss': ('diligencia', _PROV, 'Catálogo histórico de contratistas', True),
    'publicidad-oficial': ('diligencia', _PROV, 'Catálogo histórico de contratistas', True),
    'contratos-69b': ('diligencia', 'Revisa si tu proveedor está en la lista del SAT y qué contratos públicos tiene.', '¿Mi proveedor está en la lista negra del SAT?', True),
    'bunker-garcia-luna': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', False),
    'huachicol-fiscal': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', True),
    'imss-bienestar-proveedores': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', True),
    'antilavado-inmobiliario': ('gobernanza', 'Simula tu operación y mira la estructura de cumplimiento que te pide la ley antilavado.',
                                '¿Qué estructura de cumplimiento antilavado necesita una inmobiliaria?', False),
    'fraude-mexico': ('simulacion', 'Antes de firmar por una casa, revisa con quién firmas, su predial y el contexto del lugar.',
                      'Voy a comprar casa en Zapopan, ¿qué reviso?', True),
    'reforma-fiscal-2027': ('simulacion', 'Simula tu caso con las reglas de hoy y con las que rigen desde el año que viene.',
                            '¿Me conviene el RESICO o actividad empresarial?', False),
    'salario-recaudacion': ('simulacion', 'Haz la cuenta de tu sueldo: lo que te retienen y a dónde va.', 'Dame mi estado de cuenta cívico', False),
    'imss-viabilidad-2035': ('simulacion', 'Haz la cuenta de tu nómina: lo que tú y tu patrón aportan al IMSS.', 'Dame mi estado de cuenta cívico', False),
    # Ronda 99D: la Oleada 1.
    'riesgo-penal-compliance': ('diligencia', 'Revisa si tu proveedor está en la lista del SAT antes de recibirle una factura.', '¿Mi proveedor está en la lista negra del SAT?', True),
    'congreso-remuneraciones': ('simulacion', 'Haz la cuenta de tu sueldo y ponla junto a la de un cargo público.', 'Dame mi estado de cuenta cívico', False),
    'poder-judicial-cuentas': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', False),
    'semaforo-deuda-estados': ('radiografia', _LUGAR, '¿Cuánto debe Jalisco?', False),
    'impuesto-predial-mexico': ('simulacion', 'Haz la cuenta de tu predial con la ley de tu municipio, si ya está cotejada.', 'Simulador del impuesto predial', False),
    'obras-alerta-ambiental': ('escenarios', 'Revisa los proyectos con alerta ambiental y de dónde sale su dinero.', 'Auditor ambiental', False),
    # Ronda 99E: la Oleada 2.
    'elecciones-2027-dinero': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', False),
    'programas-sociales-2027': ('radiografia', _LUGAR, '¿Cuánto debe Jalisco?', False),
    'nomina-aguinaldo-isr': ('simulacion', 'Haz la cuenta de tu sueldo: lo que te retienen y lo que pone tu patrón.', 'Dame mi estado de cuenta cívico', False),
    'agua-sequia-estados': ('escenarios', 'Revisa las crisis ambientales de tu entidad y lo que se gasta frente a lo que cuesta el daño.', 'Crisis ambientales', False),
    'pemex-cfe-erario': ('escenarios', 'Compara lo que costaron las obras de energía con lo aprobado y con las demás megaobras.', '¿Cuánto costó Dos Bocas?', False),
    'multas-recargos-fiscales-2027': ('simulacion', 'Simula tu caso con las reglas de hoy y con las que rigen desde el año que viene.',
                                      '¿Me conviene el RESICO o actividad empresarial?', False),
    # Ronda 99G: la Oleada 3.
    'fraudes-financieros-condusef': ('diligencia', 'Revisa a tu contraparte en las listas del SAT antes de pagarle o de recibirle una factura.',
                                     '¿Mi proveedor está en la lista negra del SAT?', True),
    'seguridad-guardia-nacional': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', False),
    'universidades-becas-asf': ('expediente', _EXP, '¿Qué me entregan si contrato el expediente de investigación?', False),
    'compras-municipales-ramo33': ('radiografia', _LUGAR, '¿Cuánto le llega a Oaxaca de la Federación?', False),
    'aire-emisiones-transicion': ('escenarios', 'Revisa las crisis ambientales de tu entidad y lo que se gasta frente a lo que cuesta el daño.', 'Crisis ambientales', False),
    'nepotismo-conflictos-interes': ('expediente', 'Revisa qué ley alcanza a un parentesco antes de señalar un cargo, con su artículo.',
                                     '¿Hasta qué grado de parentesco es nepotismo?', False),
    # Ronda 99L.
    'empleo-formal-costo-patronal': ('simulacion', 'Haz la cuenta de una plaza: lo que desembolsa la empresa y lo que recibe la persona.',
                                     '¿Cuánto le cuesta a una empresa contratar a una persona?', False),
}
AVISO_SENAL = ('Una coincidencia en una lista oficial es una señal para revisar, nunca una acusación ni una sentencia; '
               'tener contratos con el gobierno no es una irregularidad.')
CIERRE_TIT = '¿Quieres revisar tu propio caso?'
_VENTA = re.compile(r'\b(compra(r|s|lo)?|paga(r|s|lo)?|pago|precio|vende(r|mos)?|venta)\b', re.I)


def _banco():
    return {p['q']: p for p in json.load(open(os.path.join(RAIZ, 'herramientas', 'preguntas_auditor.json'), encoding='utf-8'))['preguntas']}


def _valida_cierre():
    """Detiene la generación si el mapa no cubre a las investigaciones, si un servicio no existe, si la pregunta no está en
    el banco o no abre una herramienta de ese servicio, o si alguien escribió un número o una palabra de venta."""
    import apartados
    import servicios_planes as sp
    ids = [a[0] for a in AUDITORIAS]
    if sorted(AUDITORIA_SERVICIO) != sorted(ids):
        raise SystemExit('auditorias.py: AUDITORIA_SERVICIO no trae a las mismas investigaciones. Revisa: %s' % ', '.join(sorted(set(ids) ^ set(AUDITORIA_SERVICIO))))
    srv = {x[0] for x in apartados.SERVICIOS}
    banco = _banco()
    for i, (sid, frase, q, senal) in sorted(AUDITORIA_SERVICIO.items()):
        if sid not in srv:
            raise SystemExit('auditorias.py: el servicio «%s» de %s no existe en SERVICIOS' % (sid, i))
        if q not in banco:
            raise SystemExit('auditorias.py: la pregunta de %s no está en preguntas_auditor.json: %s' % (i, q))
        ir = banco[q].get('ir')
        ir = ir[0] if isinstance(ir, list) else (ir or '')
        pg = re.split('[#?]', ir)[0]
        toca = (sp.PORTAL.get(pg, ('',))[0] == sid or pg == 'servicio-%s.html' % sid
                or (pg == sp.SV_REVISA and re.search(r'[?&]s=%s\b' % sid, ir)))
        if not toca:
            raise SystemExit('auditorias.py: la pregunta de %s abre %s, que no es del servicio «%s»' % (i, ir, sid))
        for t in (frase, q):
            if re.search(r'\d', t):
                raise SystemExit('auditorias.py: el cierre de %s trae un número escrito a mano: %s' % (i, t))
        if _VENTA.search(frase):
            raise SystemExit('auditorias.py: la frase de %s habla de comprar o pagar: %s' % (i, frase))
    if re.search(r'\d', AVISO_SENAL + CIERRE_TIT):
        raise SystemExit('auditorias.py: el aviso del cierre trae un número')


def _tk(n):
    return '%d token%s' % (n, '' if n == 1 else 's')


def servicio(titulo, id_=None):
    """Ronda 88: el bloque de cierre «¿Quieres revisar tu propio caso?», al pie de cada investigación. Tres salidas:
    el servicio que le toca, por el Auditor en Modo Inspector y con la pregunta lista para confirmar (&listo=1: nada se
    gasta hasta que el lector la envía, y la herramienta de su tarjeta va incluida); el documento sellado de esta
    investigación; y la investigación por encargo, que se cotiza (la liga de siempre). Ningún número se escribe:
    lo que gasta cada acción sale de monetizacion.consumo(). Leer la investigación y sus fuentes es siempre gratis.
    Su título va sin id a propósito: el chat indexa como sección todo <h2 id>, y este bloque no es parte de la investigación."""
    from urllib.parse import quote
    from auditor_bento import ico
    import apartados
    import monetizacion as mo
    tema = re.sub('<[^>]+>', '', titulo)
    a = next(x for x in AUDITORIAS if x[0] == id_)
    sid, frase, q, senal = AUDITORIA_SERVICIO[id_]
    nom = next(x[2] for x in apartados.SERVICIOS if x[0] == sid)
    doc = next(t for k, t, _n in mo.PRECIO_FUNDADOR['consumo'] if k == 'dictamen')
    insp = '%s?modo=inspector&amp;q=%s&amp;listo=1' % (CHAT, quote(q))
    sello = '%s?modo=%s&amp;q=%s&amp;listo=1' % (CHAT, MODO_PORTADA, quote(html.unescape(a[6])))
    aviso = ('\n            <p class="au-cierre-aviso">%s<span>%s</span></p>' % (ico('info', 16), html.escape(AVISO_SENAL))) if senal else ''
    return ('      <section class="au-cierre" data-servicio="{sid}" aria-label="{tit}">\n'
            '        <h2 class="au-cierre-tit">{tit}</h2>\n'
            '        <p class="au-cierre-libre">Leer esta investigación y sus fuentes oficiales es siempre abierto y gratuito. '
            'Los tokens corresponden al trabajo de revisar tu caso o de sellar un documento, nunca al dato público.</p>\n'
            '        <div class="au-cierre-ops">\n'
            '          <article class="au-cierre-op au-cierre-uno">\n'
            '            <h3>{i1}<span>{nom}</span></h3>\n'
            '            <p>{frase}</p>\n'
            '            <a class="au-cierre-ir" href="{insp}">Revisarlo en el Modo Inspector</a>\n'
            '            <p class="au-cierre-tk"><b>{tk_i}</b> · incluye la herramienta de su tarjeta, sin gastar otra vez</p>\n'
            '            <p class="au-cierre-nota">La pregunta llega escrita como ejemplo y no se envía sola: cámbiala por tu caso; nada se gasta hasta que la confirmas.</p>{aviso}\n'
            '          </article>\n'
            '          <article class="au-cierre-op">\n'
            '            <h3>{i2}<span>{doc}</span></h3>\n'
            '            <p>Lleva esta investigación al Auditor y genera su documento con folio y huella, para citarlo. No es un documento oficial.</p>\n'
            '            <a class="au-cierre-ir au-cierre-ir2" href="{sello}">Llevarla al Auditor</a>\n'
            '            <p class="au-cierre-tk"><b>{tk_d}</b> por el documento · {tk_p} por la pregunta</p>\n'
            '          </article>\n'
            '          <article class="au-cierre-op">\n'
            '            <h3>{i3}<span>Investigación a la medida</span></h3>\n'
            '            <p>Una investigación documental por encargo, con la misma regla de esta página: cada cifra con su documento.</p>\n'
            '            <a class="au-cierre-ir au-cierre-ir2" href="servicios-cotiza.html?tema={tema}#solicitud">Solicitar una investigación</a>\n'
            '            <p class="au-cierre-tk">Se cotiza por escrito antes de empezar</p>\n'
            '          </article>\n'
            '        </div>\n'
            '      </section>').format(sid=sid, tit=CIERRE_TIT, i1=ico('lupa', 20), nom=html.escape(nom), frase=html.escape(frase), insp=insp,
                                      tk_i=_tk(mo.consumo('inspector')), aviso=aviso, i2=ico('documento', 20), doc=html.escape(doc),
                                      sello=sello, tk_d=_tk(mo.consumo('dictamen')), tk_p=_tk(mo.consumo('pregunta')),
                                      i3=ico('carpeta', 20), tema=quote(tema))


def prueba():
    """Ronda 88: el mapa cuadra y cada página generada trae su bloque de cierre una sola vez, con lo que gasta cada acción
    leído de la tabla del Precio Fundador, sin palabras de venta y sin emojis."""
    import monetizacion as mo
    from urllib.parse import quote
    _valida_cierre()
    mal = []
    emoji = re.compile('[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]')
    for a in AUDITORIAS:
        d = open(os.path.join(RAIZ, archivo(a[0])), 'rb').read().decode('utf-8')
        m = re.findall(r'<section class="au-cierre".*?</section>', d, re.S)
        if len(m) != 1:
            mal.append('%s: el bloque de cierre aparece %d veces' % (archivo(a[0]), len(m)))
            continue
        b = m[0]
        sid, _f, q, senal = AUDITORIA_SERVICIO[a[0]]
        tx = html.unescape(re.sub('<[^>]+>', ' ', b))
        nums = sorted(set(re.findall(r'\d+', tx)))
        ok = sorted({str(mo.consumo(k)) for k in ('inspector', 'dictamen', 'pregunta')} | {'256'})
        if [n for n in nums if n not in ok]:
            mal.append('%s: el cierre trae un número que no sale de la tabla: %s' % (archivo(a[0]), nums))
        for k in ('inspector', 'dictamen', 'pregunta'):
            if _tk(mo.consumo(k)) not in tx:
                mal.append('%s: el cierre no dice lo que gasta «%s»' % (archivo(a[0]), k))
        if _VENTA.search(tx) or '$' in tx:
            mal.append('%s: el cierre habla de comprar, pagar o trae un monto' % archivo(a[0]))
        if emoji.search(b):
            mal.append('%s: el cierre trae un emoji' % archivo(a[0]))
        if 'modo=inspector&amp;q=%s&amp;listo=1' % quote(q) not in b or b.count('listo=1') != 2:
            mal.append('%s: las ligas al Auditor no llevan la pregunta lista para confirmar' % archivo(a[0]))
        if 'data-servicio="%s"' % sid not in b or ('siempre abierto y gratuito' not in tx) or (senal != (AVISO_SENAL in tx)):
            mal.append('%s: el cierre no trae su servicio, su línea de lectura gratuita o su aviso' % archivo(a[0]))
    for x in mal:
        print('ERROR: ' + x)
    print('cierre de las Auditorías en imágenes: %d páginas, %d fallas' % (len(AUDITORIAS), len(mal)))
    return 1 if mal else 0


# Desde el 23-10-2026 (pedido del autor) cada imagen de la portada abre el
# chat del Auditor con la pregunta de la diapositiva escrita: el lector la
# envía y el Auditor contesta con la investigación y su «Saber más».
# Desde el 21-11-2026 (pedido del autor) las imágenes de la portada quedan
# vinculadas al modo Periodista: el chat abre en ese modo (&modo=periodista).
CHAT = 'herramienta-inspector-pregunta.html'
MODO_PORTADA = 'periodista'


def _bloques_portada(d):
    """[(id, pregunta visible)] de cada diapositiva de la portada, en orden."""
    out = []
    for blk in d.split('<a class="showcase-slide" ')[1:]:
        m = re.search(r'data-caso="auditoria-([\w-]+)\.html"', blk) or re.match(r'href="auditoria-([\w-]+)\.html"', blk)
        q = re.search(r'class="showcase-slide-q">([^<]*)<', blk)
        out.append((m.group(1), html.unescape(q.group(1)).strip()))
    return out


def preguntas_portada():
    return dict(_bloques_portada(open(os.path.join(RAIZ, 'index.html'), 'rb').read().decode('utf-8')))


def chat_url(pregunta):
    from urllib.parse import quote
    return '%s?p=%s&modo=%s' % (CHAT, quote(pregunta), MODO_PORTADA)


def _docs_planos(docs):
    """Los documentos de la lectura breve, como fuentes del bot {tx, url}."""
    out = []
    for x in docs:
        m = re.search(r'<a href="([^"]+)"[^>]*>(.*?) ↗</a>', x)
        if m:
            out.append({'tx': html.unescape(m.group(2)), 'url': html.unescape(m.group(1))})
        else:
            out.append({'tx': html.unescape(re.sub('<[^>]+>', '', x)).rstrip('.')})
    return out


# Las frases con que se nombra el tema de cada investigación (sin acentos),
# para que el chat ofrezca «Ver la investigación» cuando la plática lo toca,
# aunque la pregunta no sea la de su diapositiva (24-10-2026).
TEMA_BOT = {
    'tren-maya': ['tren maya'],
    'dos-bocas': ['dos bocas', 'refineria olmeca'],
    'deuda-soberana': ['intereses de la deuda', 'costo financiero', 'deuda soberana', 'deuda publica'],
    'aifa': ['aifa', 'felipe angeles'],
    'ramo-33': ['ramo 33', 'aportaciones federales', 'fais', 'fortamun'],
    'lego-cienega': ['lego', 'cienega de flores'],
    'tren-toluca': ['tren interurbano', 'tren a toluca', 'mexico toluca', 'el insurgente'],
    'megafarmacia': ['megafarmacia', 'huehuetoca', 'birmex'],
    'huachicol-fiscal': ['huachicol'],
    'ine-contratos': ['contratos del ine', 'investigacion de la asf al ine', 'cajas graf', 'taddei', 'presupuesto del ine'],
    'guaymas-gas': ['guaymas', 'amigo lng', 'epcilon', 'sanchez taboada', 'gas de texas', 'gaceta de sonora'],
    'medicamentos-imss': ['medicamentos del imss', 'compra de medicamentos', 'compras de medicinas', 'ventiladores del imss', 'cyber robotic'],
    'deuda-congreso-2027': ['ley de ingresos 2027', 'aprobo mas deuda', 'techo de deuda 2027', 'perdon de multas', 'hr ratings'],
    'inversion-megaobras': ['megaobras', 'megaobra', 'inversion en megaobras', 'inversiones en megaobras', 'obras de cada sexenio'],
    'agronitrogenados': ['agronitrogenados', 'pajaritos', 'pro-agroindustria', 'plantas chatarra'],
    'fertinal': ['fertinal', 'roca fosforica', 'fertilizantes pacifico'],
    'estela-luz': ['estela de luz', 'monumento del bicentenario', 'fideicomiso del bicentenario'],
    'bunker-garcia-luna': ['bunker de garcia luna', 'bunker de seguridad', 'plataforma mexico', 'constituyentes 947'],
    'refineria-tula': ['refineria bicentenario', 'refineria de tula', 'barda de tula', 'barda perimetral'],
    'enciclomedia': ['enciclomedia', 'pizarrones interactivos'],
    'fobaproa': ['fobaproa', 'ipab', 'rescate bancario', 'ramo 34'],
    'farac-carretero': ['farac', 'fonadin', 'rescate carretero', 'autopistas rescatadas'],
    'seguro-popular': ['seguro popular', 'insabi', 'proteccion social en salud', 'regimenes estatales de proteccion social'],
    'antilavado-inmobiliario': ['antilavado inmobiliario', 'ley antilavado en inmuebles', 'antilavado en inmuebles', 'prevencion de lavado'],
    'fraude-mexico': ['fraude en mexico', 'fraude en numeros', 'victimas y carpetas', 'carpetas por fraude'],
    'contratos-69b': ['contratos y la lista 69 b', 'contratos con la lista 69 b', 'cruce de contratos', 'lista 69 b'],
    'reforma-fiscal-2027': ['reforma fiscal y paquete economico', 'reforma fiscal y el paquete economico', 'reforma fiscal de 2027 y la ley de ingresos'],
    'publicidad-oficial': ['publicidad oficial en los contratos', 'contratos de publicidad oficial', 'publicidad oficial en comprasmx'],
    'crisis-ambiental': ['crisis ambiental', 'agua fuego y presupuesto ambiental', 'acuiferos e incendios'],
    'imss-bienestar-proveedores': ['imss bienestar y sus proveedores', 'proveedores del imss bienestar', 'contratos del imss bienestar'],
    'salario-recaudacion': ['salario minimo y quien paga los impuestos', 'salario minimo y recaudacion', 'salario minimo y los impuestos'],
    'imss-viabilidad-2035': ['viabilidad del imss', 'viabilidad financiera del imss', 'suficiencia financiera del imss', 'pasivo laboral del imss', 'reservas del imss y el fondo laboral'],
    'riesgo-penal-compliance': ['empresas ante la ley penal', 'riesgo penal de las empresas', 'efos edos lavado y compliance'],
    'congreso-remuneraciones': ['dietas aguinaldo y bonos', 'dietas y bonos de los diputados', 'remuneraciones de la camara de diputados'],
    'poder-judicial-cuentas': ['presupuesto fideicomisos y cuentas del poder judicial', 'cuentas del poder judicial', 'fideicomisos y cuentas del poder judicial'],
    'semaforo-deuda-estados': ['semaforo de deuda en estados y municipios', 'semaforo de deuda de estados y municipios'],
    'impuesto-predial-mexico': ['impuesto predial en mexico', 'predial municipios frente a frente', 'predial municipio por municipio'],
    'obras-alerta-ambiental': ['obras con alerta ambiental', 'obras y concesiones con alerta ambiental', 'proyectos con alerta ambiental y la profepa'],
    'elecciones-2027-dinero': ['dinero de las elecciones', 'el ine los partidos y las reglas', 'cuanto cuesta organizar la eleccion'],
    'programas-sociales-2027': ['programas sociales lo gastado lo aprobado y lo propuesto', 'cuentas de los programas sociales', 'padrones de los programas sociales'],
    'nomina-aguinaldo-isr': ['nomina el aguinaldo y el isr', 'isr del aguinaldo', 'aguinaldo y el isr'],
    'agua-sequia-estados': ['agua del subsuelo y la sequia', 'agua y sequia estado por estado', 'sequia estado por estado'],
    'pemex-cfe-erario': ['pemex y la cfe frente al erario', 'pemex y cfe frente al erario', 'apoyos a pemex y la cfe'],
    'multas-recargos-fiscales-2027': ['multas recargos y mitos fiscales', 'mitos fiscales', 'mitos del sat'],
    # Ronda 99G: la Oleada 3.
    'fraudes-financieros-condusef': ['fraudes financieros y bancarios', 'fraude bancario y al consumidor', 'fraudes financieros y la condusef'],
    'seguridad-guardia-nacional': ['presupuesto de seguridad y la guardia nacional', 'presupuesto de la guardia nacional', 'seguridad frente a la incidencia delictiva'],
    'universidades-becas-asf': ['universidades publicas becas y la asf', 'universidades publicas y becas', 'convenios con universidades y la asf'],
    'compras-municipales-ramo33': ['compras municipales y obra con el ramo 33', 'compras publicas municipales', 'fismdf y fortamun en los municipios'],
    'aire-emisiones-transicion': ['aire las emisiones y el gasto en energia', 'calidad del aire y emisiones', 'emisiones al aire y transicion energetica'],
    'nepotismo-conflictos-interes': ['nepotismo y conflictos de interes', 'nepotismo y conflicto de interes en el servicio publico'],
    # Ronda 99L.
    'empleo-formal-costo-patronal': ['empleo formal en mexico', 'empleo formal y costo patronal', 'puestos de trabajo del imss'],
}


def bot_fichas():
    """Una ficha por investigación para «Pregúntale al Auditor» (23-10-2026):
    la contesta cuando le llega la pregunta de su diapositiva. Las cifras
    son las mismas de la lectura breve (window.AUDIT_DB), con su estado."""
    pq = preguntas_portada()
    out = []
    for a in AUDITORIAS:
        id_ = a[0]
        if not TEMA_BOT.get(id_):
            raise SystemExit('auditorias.py: la investigacion %s no tiene sus frases en TEMA_BOT' % id_)
        d = _datos(id_)
        import expedientes_inv
        out.append(dict(expedientes_inv.para_bot(id_), **{'t': 'investigacion', 'tit': re.sub('<[^>]+>', '', a[5]), 'txt': d['que'],
                    'ci': [dict({'v': v, 'etq': etq, 'e': e}, **({'p': pend} if pend else {})) for v, etq, e, pend in d['cuanto']],
                    'fu': _docs_planos(d['docs']), 'qs': [q for q in (pq.get(id_), a[6]) if q],
                    'ir': [archivo(id_), 'la investigación en imágenes'],
                    'exp': ('expedientes.html#exp-' + EXPEDIENTE[id_]) if id_ in EXPEDIENTE else '',
                    'k': TEMA_BOT.get(id_, [])}))
    return out


def capitulo_inspector():
    """El capítulo «Auditoría en imágenes» del Modo Inspector, aplicación 1
    (pedido del autor, 23-10-2026). No repite cifras: es la puerta a cada
    investigación, a su expediente de la ASF, si lo tiene, y al chat."""
    pq = preguntas_portada()
    filas = []
    for a in AUDITORIAS:
        id_, img, nota_img, alt, etq, tit, preg = a
        q = pq.get(id_) or preg
        acc = ['<a class="ia-boton ia-boton-pri" href="%s">📖 Ver la investigación</a>' % archivo(id_)]
        if id_ in EXPEDIENTE:
            acc.append('<a class="ia-boton" href="expedientes.html#exp-%s">📂 Su expediente de la ASF</a>' % EXPEDIENTE[id_])
        acc.append('<a class="ia-boton" href="%s">📰 Pregúntale al Periodista</a>' % esc_attr(chat_url(q)))
        filas.append('<li class="ia-au"><a class="ia-au-img" href="%s"><img src="%s" alt="%s" loading="lazy" width="480" height="270">'
                     '<span class="ia-au-nota">%s</span></a><div class="ia-au-tx"><span class="ia-au-etq">%s</span>'
                     '<h3><a href="%s">%s</a></h3><p>%s</p><p class="ia-au-acc">%s</p></div></li>'
                     % (archivo(id_), img, esc_attr(alt), html.escape(nota_img), html.escape(etq), archivo(id_), tit,
                        html.escape(q), ' '.join(acc)))
    n_exp = sum(1 for a in AUDITORIAS if a[0] in EXPEDIENTE)
    return ('<p class="ia-txt">Las %d investigaciones de la portada, cada una con su página: el dinero paso a paso, quién interviene '
            'y qué falta saber, con cada cifra y su documento. %d de ellas tienen expediente de la Auditoría Superior en el capítulo anterior; '
            'las otras se arman con el Presupuesto, la Ley de Ingresos y la Cuenta Pública.</p>\n        <ul class="ia-aus">%s</ul>'
            % (len(AUDITORIAS), n_exp, ''.join(filas)))


def portada():
    """Escribe en index.html lo que la portada toma de aqui: los enlaces de
    las tres acciones de cada diapositiva (data-*). La lista de
    investigaciones por tema ya no va ahi: vive al pie de cada investigacion
    (temas()) y en el indice general. index.html se edita en binario para no tocar
    sus CRLF ni sus CR sueltos."""
    ruta_idx = os.path.join(RAIZ, 'index.html')
    d = open(ruta_idx, 'rb').read().decode('utf-8')
    au = {a[0]: a for a in AUDITORIAS}

    orden = iter(_bloques_portada(d))

    def attrs(m):
        id_, q = next(orden)
        import auditorias_base
        if id_ in auditorias_base.IDS:
            (numeros, _, _, _), (insp, _, _, _) = auditorias_base.ruta(id_)
        else:
            ancla, _, insp, _ = RUTAS[id_]
            numeros = 'sigue-el-dinero.html?abrir=' + ancla
        nom = esc_attr(re.sub('<[^>]+>', '', au[id_][5]))
        return ('<a class="showcase-slide" href="%s" data-caso="%s" data-nombre="%s" data-numeros="%s" '
                'data-evidencia="%s" title="Pregúntale al Periodista: %s"') % (esc_attr(chat_url(q)), archivo(id_), nom, esc_attr(numeros), esc_attr(insp), nom)
    d, n = re.subn(r'<a class="showcase-slide" href="[^"]*"(?: data-caso="[^"]*")?(?: data-nombre="[^"]*" data-numeros="[^"]*" data-evidencia="[^"]*")?(?: title="[^"]*")?',
                   attrs, d)
    if n != len(AUDITORIAS):
        print('ERROR: la portada no tiene las %d diapositivas (%d)' % (len(AUDITORIAS), n))
        return 1
    d = __import__('traslado').sin_privadas(d)  # Ronda 7: ninguna liga pública a las portadas de la Enciclopedia
    open(ruta_idx, 'wb').write(d.encode('utf-8'))
    return 0


def generar(sello):
    _valida_canales()
    _valida_cierre()
    for a in AUDITORIAS:
        texto = pagina(a, sello).replace('\r\n', '\n').replace('\n', '\r\n')
        texto = __import__('traslado').sin_privadas(texto)
        open(os.path.join(RAIZ, archivo(a[0])), 'wb').write(texto.encode('utf-8'))
    print('auditorías en imágenes: %d páginas generadas con el sello %s' % (len(AUDITORIAS), sello))
    return portada()


if __name__ == '__main__':
    import sys
    sys.exit(prueba() if '--prueba' in sys.argv else 0)
