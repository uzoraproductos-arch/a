#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Registro publico de pendientes (decision del autor, 10-10-2026).

Todo lo que la plataforma marca como «pendiente» se explica aqui, en una
sola pagina, pendientes.html: que falta, por que, a quien le toca
publicarlo y el enlace oficial donde deberia estar. Es la prueba de
transparencia civica: lo que no sabemos tambien se dice, con nombre.

Se arma solo con window.AUDIT_DB (los registros con estado «pendiente») mas
la lista PROPIOS de este archivo, para los pendientes que el motor escribe
en su codigo. Si un pendiente no trae su porque, su enlace o su
responsable, la generacion se detiene: ninguno se publica sin explicacion.

Regla del responsable (AGENTS.md, §2): se nombra a la dependencia solo si
de verdad debia publicarlo. Si el documento existe y la plataforma aun no
lo integra, se dice «falta de la plataforma». Si el dato es historico y no
hay dependencia que responda, se dice asi.

Lo llama apartados.generar(), asi que sello.py la regenera con el sello.
"""
import json
import os
import re

from apartados import RAIZ, pagina

ARCHIVO = 'pendientes.html'
PLATAFORMA = 'Falta de la plataforma: el documento existe y aún no lo integramos'
HISTORICO = 'Dato histórico: no hay dependencia que deba publicarlo hoy'
CP2024 = 'https://www.cuentapublica.hacienda.gob.mx/es/CP/2024'
TP = 'https://www.transparenciapresupuestaria.gob.mx/'


def db():
    s = open(os.path.join(RAIZ, 'assets', 'auditor', 'js', 'audit-database.js'), encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def limpio(t):
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', str(t))).strip()


def e(id_, tema, que, porque, responsable, enlace, enlace_txt, aparece):
    return {'id': id_, 'tema': tema, 'que': que, 'porque': limpio(porque), 'responsable': responsable,
            'enlace': enlace, 'enlace_txt': enlace_txt, 'aparece': aparece}


# Las otras aplicaciones de Megaobras que muestran los pendientes de cada obra
# y del reloj (13-10-2026: cada una en pagina propia; desde el 21-10-2026
# son cuatro aplicaciones, mo_capitulos.py).
MEGAOBRAS_PAGS = [('herramienta-megaobras-tabla.html', 'Megaobras · En qué invirtió cada presidente'),
                  ('herramienta-megaobras-cero.html', 'Megaobras · Las cuatro cifras y los rescates'),
                  ('herramienta-megaobras-pulso-cuenta.html', 'Megaobras · La cuenta de cada obra y el ritmo de la pérdida'),
                  ('auditoria-inversion-megaobras.html', 'Auditoría en imágenes · Inversión en megaobras y rescates')]


# Pendientes que el motor escribe en su codigo (no viven como registro en la
# base). Cada uno: id, tema, que falta, por que, responsable, enlace oficial,
# texto del enlace, donde aparece.
PROPIOS = [
    ('fracc-escalon', 'Contratos públicos', 'En qué escalón del Anexo 9 está cada dependencia (su tope de adjudicación directa)',
     'El tope de la adjudicación directa depende del presupuesto de adquisiciones de cada dependencia: son 14 escalones en el Anexo 9 del PEF. '
     'El Comité de Adquisiciones de cada una aprueba su escalón en su primera sesión del año, y no hay un documento que los reúna. '
     'Sin ese dato, los grupos de contratos que rebasan el tope más bajo pero no el más alto no se pueden calificar como señal.',
     'Ninguna dependencia está obligada a publicarlo en un solo lugar: cada Comité de Adquisiciones aprueba su escalón (Reglamento de la LAASSP, art. 41, apartado A)',
     'https://www.diputados.gob.mx/LeyesBiblio/regley/Reg_LAASSP_orig_18dic25.doc',
     'Reglamento de la LAASSP (DOF 18-12-2025)', [('contratos-publicos.html#fraccionamiento', 'Contratos públicos · Señales de fraccionamiento')]),
    # Contratos × lista 69-B × ASF (04-11-2026, herramientas/cruce_contratos.py).
    ('cnet-historico', 'Contratos públicos', 'Los contratos de CompraNet, de 2002 a 2017, para cruzarlos con la lista 69-B',
     'La plataforma ya integró los contratos de 2018 a 2026 de los Datos Abiertos de CompraNet y ComprasMX (28-11-2026). '
     'Los archivos de 2010 a 2017 («Contratos de Compranet 5») y los de 2002 a 2011 («Contratos de Compranet 3.0») están publicados en la misma página, '
     'pero todavía no los integramos: los más viejos vienen en otro formato y muchos no traen RFC. Mientras tanto, esos años no tienen contratos en el cruce.',
     PLATAFORMA, 'https://comprasmx.buengobierno.gob.mx/datos-abiertos', 'Datos Abiertos de ComprasMX y CompraNet (Secretaría Anticorrupción y Buen Gobierno)',
     [('herramienta-inspector-cruce.html#por-anio', 'Modo Inspector · Contratos, lista 69-B y ASF')]),
    ('cmx-recursos-propios', 'Contratos públicos', 'Los contratos que estados y municipios pagan con recursos propios',
     'CompraNet y ComprasMX reúnen las compras federales y las de estados y municipios que llevan recursos federales. Lo que un gobierno local compra solo con sus ingresos '
     'propios se publica en su portal y en las obligaciones de transparencia de cada estado (Plataforma Nacional de Transparencia), en 32 formatos distintos. '
     'La plataforma no los ha integrado: por eso un estado o un municipio puede tener muchos más contratos de los que aquí se ven.',
     PLATAFORMA, 'https://consultapublicamx.plataformadetransparencia.org.mx/vut-web/faces/view/consultaPublica.xhtml', 'Plataforma Nacional de Transparencia, consulta pública (contratos de cada estado y municipio)',
     [('contratos-publicos.html#cubre', 'Contratos públicos · Qué cubre')]),
    ('asf-cp-2000-2001', 'Fiscalización', 'Auditorías y acciones de la ASF de las Cuentas Públicas 2000 y 2001',
     'La serie estadística oficial de la Auditoría Superior («Estadísticas de la Fiscalización Superior de la Cuenta Pública en México», corte al 31-03-2026) empieza en la Cuenta Pública 2002. '
     'Las cifras de 2000 y 2001 hay que buscarlas en los informes de esos años, que la plataforma aún no ha revisado.',
     PLATAFORMA, 'https://www.asf.gob.mx/Section/58_Informes_de_auditoria', 'Informes de auditoría de la ASF',
     [('herramienta-inspector-cruce.html#por-anio', 'Modo Inspector · Contratos, lista 69-B y ASF')]),
    ('cruce-fecha-firma', 'Contratos públicos', 'La fecha de firma de los contratos que su institución reportó sin ella',
     'El cruce ya usa la fecha de firma de cada contrato (28-11-2026). Pero en parte de los renglones de los Datos Abiertos la institución dejó vacía esa columna: '
     'en esos contratos el cruce compara la fecha de publicación contra la del DOF, y lo marca. La fecha de firma está en el contrato mismo, que la institución debe publicar.',
     'La institución que reportó el contrato sin su fecha de firma (cada renglón dice cuál)', 'https://comprasmx.buengobierno.gob.mx/datos-abiertos', 'Datos Abiertos de ComprasMX',
     [('herramienta-inspector-cruce.html#hallazgos', 'Modo Inspector · Contratos, lista 69-B y ASF')]),
    ('cruce-fecha-presunto', 'Contratos públicos', 'La fecha en que entraron como presuntas las empresas que ya salieron de la lista 69-B',
     'El listado completo del SAT trae, por contribuyente, la fecha de cada etapa (presunto, desvirtuado, definitivo, sentencia favorable). '
     'La plataforma solo guardaba la de su situación actual. Ya se corrigió el programa (actualizar_69b.py); falta volver a correrlo con el archivo del SAT, '
     'que no abrió desde el servidor de la plataforma el 04-11-2026. Sin esa fecha no se sabe si un contrato anterior a la salida fue mientras la empresa era presunta.',
     PLATAFORMA, 'https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336',
     'SAT, listados del artículo 69-B', [('herramienta-inspector-cruce.html#metodo', 'Modo Inspector · Contratos, lista 69-B y ASF')]),
    ('cruce-asf-empresa', 'Fiscalización', 'Qué empresas de la lista 69-B aparecen en los informes individuales de la ASF',
     'Las estadísticas de la ASF son por año, tipo de acción y sector, no por proveedor. Para saber si la ASF observó a una empresa de la lista hay que leer los informes individuales '
     'de cada Cuenta Pública, que están publicados y la plataforma aún no cruza.',
     PLATAFORMA, 'https://www.asf.gob.mx/Section/58_Informes_de_auditoria', 'Informes de auditoría de la ASF',
     [('herramienta-inspector-cruce.html#por-anio', 'Modo Inspector · Contratos, lista 69-B y ASF')]),
    ('asf-matriz-2018', 'Fiscalización', 'Matriz de Datos Básicos de la Cuenta Pública 2018',
     'La ASF no publicó en su portal la matriz de la Cuenta Pública 2018, como sí lo hizo con las demás. Sin ella, la serie de montos por aclarar tiene un hueco en ese año.',
     'Auditoría Superior de la Federación (ASF)', 'https://www.asf.gob.mx/Section/58_Informes_de_auditoria',
     'Informes de auditoría de la ASF', [('herramienta-inspector-asf.html', 'Expedientes de casos de la ASF')]),
    ('productividad-entes', 'Productividad', 'Auditoría de productividad de cada ente público',
     'La ficha técnica de cada ente lleva dos auditorías: la de finanzas públicas y la de productividad (qué hizo con su dinero). '
     'La de productividad solo está integrada para la Suprema Corte, los juzgados y tribunales federales, el Tribunal Electoral y los 32 poderes judiciales estatales, con el censo del INEGI; para el IMSS, con su Memoria Estadística; para la PROFEPA (en la ficha de la Semarnat), con su Informe de Actividades; y para los 32 congresos locales (sus iniciativas), con el censo del INEGI. '
     'Para los demás entes federales, Hacienda publica los indicadores de desempeño de sus programas y la ASF sus auditorías de desempeño: el documento existe y la plataforma aún no lo integra. '
     'Para los gobiernos estatales y los municipios, la plataforma todavía no localiza un documento oficial que reúna sus resultados; mientras no lo haya, no se rellena.',
     'Auditavisión: falta de la plataforma, que aún no integra los indicadores de desempeño',
     'https://www.transparenciapresupuestaria.gob.mx/', 'Transparencia Presupuestaria (Hacienda)',
     [('herramienta-inspector-entes.html', 'Auditor de entes públicos')]),
    ('productividad-administraciones', 'Productividad', 'Productividad de cada administración presidencial',
     'El estado de cuenta de una administración lleva dos funciones: finanzas públicas y productividad (qué hizo con ese dinero). '
     'La de productividad se lee por las dimensiones del Planisferio y por tres indicadores (decisión del autor, 12-11-2026): las metas del Plan Nacional de Desarrollo que se cumplieron, '
     'los indicadores de desempeño de los programas presupuestarios y lo que concluyeron las auditorías de desempeño de la ASF. Las dimensiones ya llevan a su mapa y a su página federal, '
     'pero muestran el país de hoy, no lo que dejó cada sexenio; los tres indicadores siguen pendientes: cada gobierno rinde su Informe de Gobierno y sus informes de ejecución del Plan, '
     'Hacienda publica los indicadores y la ASF sus auditorías. Los documentos existen y la plataforma aún no los integra.',
     'Auditavisión: falta de la plataforma, que aún no integra los informes de ejecución ni los indicadores de desempeño',
     'https://www.transparenciapresupuestaria.gob.mx/', 'Transparencia Presupuestaria (Hacienda)',
     [('radar-estado-de-cuenta.html', 'Estado de cuenta administrativo')]),
    ('productividad-legislativo', 'Productividad', 'Productividad de las Cámaras federales y de los congresos locales',
     'El estado de cuenta de una diputación o una senaduría lleva dos funciones: finanzas públicas y productividad. '
     'De los 32 congresos locales ya están integradas las iniciativas presentadas y dictaminadas (INEGI, censo de poderes legislativos estatales 2025, tabla 20); faltan sus sesiones y su asistencia, que el mismo censo levanta. '
     'De las dos Cámaras federales falta todo (iniciativas presentadas, dictaminadas y aprobadas, sesiones y asistencia): cada Cámara lo publica en su Gaceta Parlamentaria y '
     'Gobernación lo reúne en el Sistema de Información Legislativa. Los documentos existen y la plataforma aún no los integra.',
     'Auditavisión: falta de la plataforma, que aún no integra el trabajo legislativo',
     'https://sil.gobernacion.gob.mx/', 'Sistema de Información Legislativa (Gobernación)',
     [('radar-estado-de-cuenta.html', 'Estado de cuenta administrativo')]),
    ('municipios-sin-cuenta', 'Estados y municipios', 'Cuenta pública 2024 de los municipios que no la entregaron al INEGI',
     'De los 2,479 municipios del catálogo, 83 no reportaron sus finanzas de 2024 a la estadística del INEGI, y las 16 demarcaciones de la Ciudad de México no rinden cuenta municipal. Sin ese reporte no se sabe cuánto ingresaron ni en qué gastaron.',
     'Los ayuntamientos que no reportaron', 'https://www.inegi.org.mx/programas/finanzas/',
     'Estadística de finanzas públicas estatales y municipales (INEGI)',
     [('numeros-los-municipios.html', 'Números · Los 2,479 municipios')]),
    ('alcaldes-inafed', 'Estados y municipios', 'Alcaldes sin registro en el padrón del INAFED',
     'Algunos municipios no tienen a su presidente municipal registrado en el padrón del Instituto Nacional para el Federalismo y el Desarrollo Municipal, o lo tienen sin partido.',
     'Instituto Nacional para el Federalismo y el Desarrollo Municipal (INAFED)', 'https://www.gob.mx/inafed',
     'INAFED', [('herramienta-inspector-entes.html', 'Auditor de entes públicos')]),
    ('huachicol-evasion', 'Ingresos', 'Cuánto se evade por huachicol fiscal',
     'Ni el SAT ni Hacienda han publicado una estimación oficial, con metodología, de cuánto IEPS y IVA se deja de cobrar por el contrabando de combustibles. Las cifras que circulan son de organismos civiles o se dijeron en tribuna sin documento.',
     'Servicio de Administración Tributaria (SAT) y Secretaría de Hacienda', 'https://www.sat.gob.mx/minisitio/DatosAbiertos/index.html',
     'Datos abiertos del SAT', [('auditoria-huachicol-fiscal.html', 'Huachicol fiscal'),
                               ('numeros-a-que-equivale.html', 'Números · ¿A qué equivale?')]),
    ('costo-unitario-megaobras', 'Megaobras', 'Costo por usuario de cada megaobra (por pasajero, por barril, por usuario)',
     'Ningún documento oficial publica el subsidio por usuario de las obras. La plataforma lo marca como pendiente hasta que la dependencia que opera cada obra publique su costo de operación y su número de usuarios.',
     'Las dependencias que operan cada obra (Sedena, Pemex, Fonatur, SICT)', 'https://www.transparenciapresupuestaria.gob.mx/Obra-Publica-Abierta',
     'Obra Pública Abierta (Hacienda)', [('herramienta-megaobras-sector.html', 'Megaobras · Obra por obra, por industria')]),
    ('radar-1989', 'Historia', 'Ingresos, gasto, inversión y costo financiero de 1989, el primer año de Salinas',
     'Las Estadísticas Oportunas de Hacienda, que usa el Radar, empiezan en 1990, y el Anexo Estadístico del 5.º Informe en 1995. '
     'La Cuenta Pública de 1989 existe, pero la plataforma aún no la integra. Mientras tanto, Salinas se mide con cinco de sus seis años '
     '(1990 a 1994) en % del PIB, y sus sumas en pesos quedan pendientes.',
     PLATAFORMA, 'https://www.cuentapublica.hacienda.gob.mx/', 'Cuenta Pública (Hacienda)', [('radar-tablero.html', 'Radar · El tablero'), ('radar-reloj.html', 'Radar · El reloj'), ('radar-duelo.html', 'Radar · Duelo de administraciones')]),
    ('asesores-congresos-locales', 'Remuneraciones', 'Remuneración de los asesores y del personal de apoyo de los 32 congresos locales',
     'Cada congreso debe publicar la remuneración bruta y la neta de todo su personal (Ley General de Transparencia, art. 65, fr. VII). '
     'La plataforma aún no integra esos tabuladores, así que el estado de cuenta de la diputación local no dice cuánto cobran sus asesores.',
     PLATAFORMA, 'https://www.plataformadetransparencia.org.mx/', 'Plataforma Nacional de Transparencia',
     [('radar-estado-de-cuenta.html#expide', 'Radar · Estado de cuenta de la diputación local')]),
    # Crisis ambientales, quinta aplicacion de Costo Ambiental (11-10-2026).
    ('otis-diferencia', 'Desastres', 'Qué pasó con los $26,296 mdp anunciados para Otis que no aparecen como gastados',
     'Hacienda anunció el 1 de noviembre de 2023 un plan de $61,313 mdp para Acapulco y Coyuca de Benítez; la secretaria de Bienestar informó el 13 de septiembre de 2024 '
     'que se gastaron $35,017 mdp. Ni Hacienda ni Bienestar han publicado un cierre del plan que explique la diferencia: falta de transparencia de esas dependencias.',
     'Secretaría de Hacienda y Crédito Público y Secretaría de Bienestar', TP, 'Transparencia Presupuestaria (Hacienda)', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('otis-financiamiento', 'Desastres', 'De qué ramo salió cada peso de la atención al huracán Otis',
     'Hacienda no ha publicado cuánto se pagó con el Fondo de Desastres Naturales del Ramo 23 y cuánto con el presupuesto de cada dependencia. '
     'La Auditoría Superior solo deja ver que las compras de enseres de la Defensa salieron de su propio ramo: falta de transparencia de Hacienda.',
     'Secretaría de Hacienda y Crédito Público', CP2024, 'Cuenta Pública 2024 (Hacienda)', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('simon-danos', 'Desastres', 'Declaratorias y daños del huracán Simón (octubre de 2026)',
     'Aún es pronto: al 11 de octubre de 2026 no hay declaratoria en el Diario Oficial. La Coordinación Nacional de Protección Civil las emite cuando el estado la solicita, '
     'y CENAPRED publica su estimación de daños alrededor de un año después. Esta ficha se revisará cuando se publiquen.',
     'Coordinación Nacional de Protección Civil y CENAPRED', 'https://dof.gob.mx/', 'Diario Oficial de la Federación', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('gdl-plan-costos', 'Agua', 'Costo de cada acción del Plan Hídrico de Jalisco',
     'El plan se entregó al Congreso el 14 de julio de 2026 sin decir cómo se financiaría. La prensa citó un total de $42,101 mdp tomado de anexos que el Gobierno de Jalisco '
     'no ha publicado en su portal: falta de transparencia del Gobierno de Jalisco.',
     'Gobierno del Estado de Jalisco', 'https://www.jalisco.gob.mx/prensa/noticias/entrega-gobierno-de-jalisco-al-congreso-del-estad-47313',
     'Comunicado del Plan Hídrico (Gobierno de Jalisco)', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('gdl-zapotillo', 'Agua', 'Cuánto cuesta terminar El Zapotillo y cuánto pondrá la Federación',
     'El gobernador dijo que la obra será «ejecutada y pagada por la Federación», pero sus comunicados dan montos distintos (alrededor de 5 mil y de 7 mil millones de pesos) '
     'y la Federación no ha publicado su parte: falta de transparencia de la Comisión Nacional del Agua y del Gobierno de Jalisco.',
     'Comisión Nacional del Agua (Conagua) y Gobierno del Estado de Jalisco', 'https://www.gob.mx/conagua', 'Conagua (gob.mx)', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('gdl-colonias', 'Agua', 'Número de colonias de Guadalajara con agua de mala calidad y en la rotación del servicio',
     'Las cifras que circulan (342, más de 400) vienen de la prensa. El SIAPA, que opera el servicio, no ha publicado la lista ni el número: falta de transparencia del SIAPA.',
     'Sistema Intermunicipal de los Servicios de Agua Potable y Alcantarillado (SIAPA)', 'https://www.siapa.gob.mx/', 'SIAPA', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('gdl-calidad', 'Agua', 'Resultados de laboratorio de la calidad del agua en Guadalajara',
     'Salud Jalisco explicó cómo muestrea la Comisión para la Protección contra Riesgos Sanitarios de Jalisco (normas 127, 179 y 230), pero no ha publicado los resultados: '
     'falta de transparencia de la Secretaría de Salud de Jalisco.',
     'Secretaría de Salud de Jalisco (COPRISJAL)', 'https://www.jalisco.gob.mx/prensa/noticias/47232', 'Comunicado de Salud Jalisco', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    ('cenapred-serie', 'Desastres', 'Serie anual 2000-2024 de daños y pérdidas por desastres, en cuadro',
     'CENAPRED publica la serie solo como gráfica (figura 1.1 de su resumen de 2024), sin el cuadro con la cifra de cada año: la plataforma no puede leerla sin estimar. '
     'Falta de transparencia de CENAPRED.',
     'Centro Nacional de Prevención de Desastres (CENAPRED)', 'https://www.cenapred.gob.mx/es/Publicaciones/archivos/521-RESUMENEJECUTIVOIMPACTO2024.PDF',
     'Impacto socioeconómico 2024 (CENAPRED)', [('herramienta-ambiente-crisis.html', 'Costo Ambiental · Crisis ambientales')]),
    # El Poder Judicial en el bot y en Datos (23-10-2026).
    ('judicial-2025-costo', 'Elecciones', 'Cuánto costó al final la elección judicial de 2025 (cierre ejercido en Cuenta Pública 2025)',
     'La plataforma ya integra el presupuesto aprobado para el Proceso Electoral Extraordinario ($6,219,213,262 según Numeralia del INE, tras el presupuesto precautorio inicial de $13,205.1 millones). '
     'El informe del gasto ejercido definitivo se audita en la Cuenta Pública 2025 y la plataforma aún no lo integra.',
     PLATAFORMA, 'https://www.transparenciapresupuestaria.gob.mx/', 'Transparencia Presupuestaria (Cuenta Pública 2025)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-eleccion.html', 'Datos · Poder Judicial · La elección judicial')]),
    ('judicial-fideicomisos-monto', 'Poderes', 'Cierre definitivo de liquidación de los fideicomisos del extinto Consejo de la Judicatura Federal',
     'La Suprema Corte ya publicó en el Diario Oficial (15-07-2025) que el 2 de abril de 2025 Nacional Financiera concentró en la Tesorería de la Federación $6,654.1 millones '
     'de sus cinco fideicomisos, que quedaron extinguidos y en ceros. Del antiguo Consejo de la Judicatura Federal, en cambio, las entregas se frenaron por suspensiones '
     'judiciales y el Órgano de Administración Judicial no ha publicado un informe equivalente con el entero final de liquidación en el Diario Oficial.',
     'Órgano de Administración Judicial (antes Consejo de la Judicatura Federal) y Tesorería de la Federación', 'https://www.gob.mx/tesofe', 'Tesorería de la Federación',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-presupuesto.html', 'Datos · Poder Judicial · El presupuesto')]),
    # La auditoría de gestión del Poder Judicial (27-10-2026).
    ('judicial-tiempos-juzgados', 'Poderes', 'Cuánto tardan los juzgados de los estados en resolver un asunto, y cuánto se espera una audiencia',
     'El censo del INEGI (CNIJF-E 2025) publica cuánto tardan la Suprema Corte, el Tribunal Electoral y, en sus tabulados básicos (cuadro 13), los juzgados y tribunales '
     'federales; eso ya está en la plataforma. De los juzgados de los poderes judiciales de los estados, que es donde llega casi todo, ni el reporte de resultados ni los '
     'tabulados traen cuánto tardan en resolver, y de ningún juzgado, federal o estatal, cuánto se espera una audiencia. Sin esa cifra nadie puede comprobar si se cumplen '
     'los plazos del art. 20 de la Constitución. Los datos abiertos del censo no aparecen en su página, así que no se sabe si el INEGI los levanta.',
     'INEGI: su censo judicial estatal no la publica', 'https://www.inegi.org.mx/programas/cnije/2025/', 'Censo Nacional de Impartición de Justicia Estatal 2025 (INEGI)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-gestion.html', 'Datos · Poder Judicial · Lo que cuesta y lo que resuelve')]),
    ('judicial-rezago-civil', 'Poderes', 'Cuántos expedientes civiles y familiares (y en algunos, mercantiles) tenían pendientes al cierre de 2024 seis poderes judiciales de los estados',
     'El cuadro 16 de los tabulados del censo del INEGI (CNIJE 2025) da los expedientes civiles, familiares y mercantiles pendientes de concluir de cada estado, y ya está en la '
     'plataforma. Pero seis poderes judiciales le respondieron al INEGI que no lo saben: Baja California y Morelos, de lo civil y lo familiar; Baja California Sur, Chihuahua, '
     'Durango y Puebla, de las tres materias. Por eso el total del país suma solo a los que sí lo dijeron. La cifra la deben esos seis poderes judiciales.',
     'Poderes judiciales de Baja California, Baja California Sur, Chihuahua, Durango, Morelos y Puebla', 'https://www.inegi.org.mx/contenidos/programas/cnije/2025/tabulados/cnije2025_imp_just.xlsx',
     'INEGI, CNIJE 2025, tabulados básicos (cuadro 16)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-gestion.html', 'Datos · Poder Judicial · Lo que cuesta y lo que resuelve'),
      ('planisferio.html', 'Planisferio · dimensión judicial')]),
    # Antes y después de la reforma judicial (01-11-2026).
    ('judicial-electos-por-organo', 'Poderes', 'Cómo resuelven las personas juzgadoras electas en 2025 frente a las que siguieron en el cargo, órgano por órgano',
     'Los Anexos Estadísticos de la DGEJ dan el movimiento nacional y por tipo de órgano, y el año 2025 partido al 30 de junio, así que sí se ve el antes y el después '
     'del conjunto. Los indicadores órgano por órgano (2021 a 2025) ya están en la plataforma, en las páginas «órgano por órgano» de cada circuito. '
     'Para separar a las personas electas de las que siguieron falta cruzarlos con la lista de personas electas y el órgano al que quedó adscrita cada una '
     '(INE y Órgano de Administración Judicial), y la DGEJ no parte 2025 en antes y después de su llegada. Ese cruce la plataforma aún no lo hace. '
     'Una comparación justa además debe ser del mismo órgano y la misma materia, porque cada persona electa heredó el rezago de su juzgado.',
     PLATAFORMA, 'https://www.dgej.cjf.gob.mx/paginas/informacionRelevante.htm?pageName=informacion%2FanexoEstadisticoWeb.htm',
     'Anexos Estadísticos de la DGEJ (tabulados por órgano)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-reforma.html', 'Datos · Poder Judicial · Antes y después de la reforma')]),
    ('scjn-estadistica-nueva-corte', 'Poderes', 'Cuántos asuntos resuelve la nueva Suprema Corte y cuánto tarda, comparado con la Corte anterior',
     'Desde el 1 de septiembre de 2025 la Corte resuelve todo en Pleno, sin las dos Salas. Su estadística y sus comunicados con cifras de productividad viven en '
     'sitios de la Corte que la plataforma todavía no pudo consultar, y una comparación «por sesión» del Pleno nuevo contra el Pleno anterior deja fuera lo que '
     'resolvían las Salas: hay que comparar el total de asuntos resueltos por la Corte entera, con el mismo tipo de asunto y periodo.',
     PLATAFORMA, 'https://www.scjn.gob.mx/', 'Suprema Corte de Justicia de la Nación',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-reforma.html', 'Datos · Poder Judicial · Antes y después de la reforma')]),
    # Indicadores por circuito de la DGEJ (01-11-2026).
    ('judicial-indicadores-vacios', 'Poderes', 'Plantilla, perfil, acceso tecnológico e incidencia de los juzgados y tribunales federales, circuito por circuito',
     'El sistema de Indicadores Estadísticos Judiciales anuncia, para cada tipo de órgano, cuántas juezas, jueces y magistraturas hay, su edad, nivel de estudios y '
     'antigüedad, cuánto personal de apoyo tienen, sus computadoras y conexión, y de qué materia, delito o acto reclamado son sus asuntos. De 2021 a 2025 todos esos '
     'cuadros salen vacíos, por circuito y en el total nacional (en los juzgados de distrito, también en 2008, 2011, 2015 y 2018 a 2020). '
     'Falta de transparencia del Órgano de Administración Judicial, que administra la estadística desde el 1 de septiembre de 2025 (antes, del Consejo de la Judicatura Federal).',
     'Órgano de Administración Judicial (Dirección General de Estadística Judicial)', 'https://www.dgej.cjf.gob.mx/Indicadores/acuerd_nal_ini.asp',
     'Indicadores Estadísticos Judiciales de la DGEJ',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-circuitos-distrito.html', 'Datos · Poder Judicial · Juzgados de distrito por circuito'),
      ('datos-judicial-circuitos-colegiados.html', 'Datos · Poder Judicial · Tribunales colegiados por circuito'),
      ('datos-judicial-circuitos-apelacion.html', 'Datos · Poder Judicial · Tribunales de apelación por circuito')]),
    ('judicial-apelacion-tiempos', 'Poderes', 'Cuánto tardan los tribunales colegiados de apelación, circuito por circuito',
     'El sistema de Indicadores Estadísticos Judiciales tiene el indicador de duración (del ingreso a la sentencia) para los tribunales colegiados de apelación, '
     'pero de 2023 a 2025 sale vacío; de los tribunales unitarios, que se transformaron en ellos, sí lo publicó hasta 2023. '
     'Falta de transparencia del Órgano de Administración Judicial, que administra la estadística desde el 1 de septiembre de 2025.',
     'Órgano de Administración Judicial (Dirección General de Estadística Judicial)', 'https://www.dgej.cjf.gob.mx/Indicadores/acuerd_nal_ini.asp',
     'Indicadores Estadísticos Judiciales de la DGEJ',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-judicial-circuitos-apelacion.html', 'Datos · Poder Judicial · Tribunales de apelación por circuito')]),
    # La auditoría de gestión de salud pública (27-10-2026).
    ('salud-tiempos-espera', 'Salud', 'Cuánto espera una persona una consulta de especialidad o una cirugía en el IMSS',
     'La Memoria Estadística 2025 del IMSS trae cuántas consultas y cirugías se dieron, pero no cuánto tiempo se esperó por ellas. En su boletín 023/2026 el IMSS dijo que la '
     'espera bajó 12 días en cataratas y 10 en vesícula, sin decir cuánto se esperaba antes ni cuánto se espera ahora, así que no se puede comprobar. El IMSS tiene el registro; '
     'la plataforma no encontró dónde lo publica.',
     'Instituto Mexicano del Seguro Social (IMSS): tiene el registro y no lo encontramos publicado', 'https://www.imss.gob.mx/conoce-al-imss/memoria-estadistica-2025',
     'Memoria Estadística 2025 (IMSS)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-salud-imss.html', 'Datos · Salud pública · El IMSS')]),
    ('salud-imss-bienestar', 'Salud', 'Consultas y gasto completo del IMSS-Bienestar en 2025',
     'Sus egresos hospitalarios y sus cirugías de 2025 ya están en la plataforma desde el 18-11-2026, con la base de egresos de la Secretaría de Salud (DGIS), hospital por hospital. '
     'Lo que falta son sus consultas y su gasto completo: en conferencias se han dado cifras de las consultas de 2025, pero la plataforma no encontró un informe oficial que las traiga, '
     'y la base de servicios otorgados de la DGIS llega solo a 2023. El capítulo del IMSS-Bienestar de la Memoria Estadística 2025 del IMSS no se pudo descargar: su enlace '
     'devuelve una página web en lugar del archivo. Hasta tener el documento, no se publican las cifras de las conferencias.',
     PLATAFORMA, 'https://www.imss.gob.mx/conoce-al-imss/memoria-estadistica-2025', 'Memoria Estadística 2025 (IMSS), capítulo XIV',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-salud-sistema.html', 'Datos · Salud pública · Seguro Popular, INSABI, IMSS-Bienestar e ISSSTE'),
      ('planisferio.html', 'Planisferio · Salud pública')]),
    # La auditoría de gestión de la PROFEPA (28-10-2026).
    ('ambiente-denuncias-causa', 'Medio ambiente', 'Cuántas denuncias populares investigadas concluyó la PROFEPA, por qué causa y en cuánto tiempo',
     'Sus Informes de Actividades dan cuántas denuncias recibió, cuántas admitió y cuántas «concluyó», pero no separan las que concluyó por turnarlas a otra autoridad '
     '(art. 199, fr. I de la LGEEPA) de las que investigó y resolvió, ni dicen por qué causa del art. 199 se cerró cada una ni cuánto tardó. La plataforma deriva la '
     'parte investigada con la resta concluidas − no admitidas, que solo vale si las turnadas cuentan como concluidas. La PROFEPA lleva cada expediente en su sistema '
     'de atención a denuncias y no lo publica.',
     'Procuraduría Federal de Protección al Ambiente (PROFEPA): tiene el registro y no lo publica', 'https://www.gob.mx/profepa/articulos/informes-de-actividades-360477', 'Informes de Actividades (PROFEPA)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-justicia-ambiental-denuncias.html', 'Datos · Justicia ambiental · Tus denuncias ante la PROFEPA')]),
    ('ambiente-profepa-rezago', 'Medio ambiente', 'Cuántos procedimientos de inspección de la PROFEPA quedaron sin resolver al cierre de 2024',
     'El Informe 2023 dio el rezago: 11,179 procedimientos de 2019 a 2023 sin resolver. El Informe 2024 solo da los que concluyó (6,957: 2,011 de ese año y 4,946 de '
     'años anteriores), no cuántos quedaron pendientes. Con los dos informes se deriva una cota mínima de los de años anteriores; la cifra exacta, con los de 2024, la debe la PROFEPA.',
     'Procuraduría Federal de Protección al Ambiente (PROFEPA): tiene el registro y no lo publica', 'https://www.gob.mx/profepa/articulos/informes-de-actividades-360477', 'Informes de Actividades (PROFEPA)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-justicia-ambiental-rezago.html', 'Datos · Justicia ambiental · Expedientes, multas y la Fiscalía')]),
    ('ambiente-multas-cobradas', 'Medio ambiente', 'Cuánto se cobró de las multas que impuso la PROFEPA',
     'El Informe 2024 dice que en la inspección industrial se impusieron 325 multas por $925.88 millones, pero no cuánto se pagó, cuánto se impugnó ni cuánto se conmutó '
     'por inversión ambiental (art. 173 de la LGEEPA). Solo da una ampliación de $291.77 millones por ingresos excedentes de multas y derechos juntos. Falta de transparencia de la PROFEPA.',
     'Procuraduría Federal de Protección al Ambiente (PROFEPA): tiene el registro y no lo publica', 'https://www.gob.mx/profepa/articulos/informes-de-actividades-360477', 'Informes de Actividades (PROFEPA)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-justicia-ambiental-rezago.html', 'Datos · Justicia ambiental · Expedientes, multas y la Fiscalía')]),
    ('ambiente-profepa-fgr', 'Medio ambiente', 'En qué terminaron las denuncias de la PROFEPA ante la Fiscalía General de la República',
     'La PROFEPA presentó 814 denuncias, querellas y coadyuvancias ante la FGR en 2023 y 709 en 2024. Sus informes no dicen cuántas se judicializaron ni cuántas terminaron '
     'en sentencia, y la plataforma no encontró un documento de la FGR que lo diga. La PROFEPA, como víctima u ofendida en esos casos, conoce su avance.',
     'PROFEPA: es parte en esos casos y no publica su resultado', 'https://www.gob.mx/profepa/articulos/informes-de-actividades-360477', 'Informes de Actividades (PROFEPA)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-justicia-ambiental-rezago.html', 'Datos · Justicia ambiental · Expedientes, multas y la Fiscalía')]),
    ('ambiente-profepa-informe-2025', 'Medio ambiente', 'El Informe de Actividades 2025 de la PROFEPA',
     'El archivo del Informe 2024 se generó en agosto de 2025. Al 28-10-2026, la página de gob.mx titulada «Informe de Actividades 2025» de la PROFEPA trae el informe anual de su Comité '
     'de Ética, no el de la Procuraduría, así que las cifras de la plataforma llegan a 2024.',
     'Procuraduría Federal de Protección al Ambiente (PROFEPA): no lo encontramos publicado', 'https://www.gob.mx/profepa/articulos/informes-de-actividades-360477', 'Informes de Actividades (PROFEPA)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('datos-justicia-ambiental-denuncias.html', 'Datos · Justicia ambiental · Tus denuncias ante la PROFEPA')]),
    # «Documentar para sancionar», el informe especial de la ASF (27-10-2026).
    ('asf-sanciones-efectividad', 'Fiscalización', 'Cuántas observaciones de la ASF terminan en una sanción firme',
     'El artículo 38 de la Ley de Fiscalización y Rendición de Cuentas de la Federación manda que el informe semestral de la ASF dé «las sanciones que al efecto hayan '
     'procedido», la pena de las denuncias penales y todo en datos abiertos. El de corte al 30 de septiembre de 2026, que ya integra la plataforma, no lo hace: de sus 2,576 '
     'procedimientos de responsabilidad, los 2,494 que mandó al Tribunal Federal de Justicia Administrativa solo dicen «Remitido al TFJA», sin resolución ni sanción; de sus '
     '1,225 denuncias, 32 dicen «Sentencia» sin decir si fue condenatoria ni la pena, y de las 11,070 promociones a los órganos internos de control no se sabe qué resultó. '
     'Solo está en PDF. Falta de transparencia de la ASF, que es la obligada a informarlo.',
     'Auditoría Superior de la Federación (ASF)', 'https://www.asf.gob.mx/Section/59_Informes_especiales_de_auditoria',
     'Informes semestrales a la Cámara de Diputados (ASF, art. 38 LFRCF)',
     [('herramienta-inspector-pregunta.html', 'Pregúntale al Auditor'), ('informes-documentar-para-sancionar.html', 'Datos · Informes oficiales · Informe especial'),
      ('informes-semestral-asf.html', 'Datos · Informes oficiales · Informe semestral')]),
]


PRESIDENTES = {'salinas': 'Salinas', 'zedillo': 'Zedillo', 'fox': 'Fox', 'calderon': 'Calderón', 'epn': 'Peña Nieto', 'amlo': 'López Obrador'}


def recolectar():
    d = db()
    out = []
    # 1. Cuenta Publica 2024 (Tomo II), agrupada.
    cf = d['cuentaFederal2024']
    pend = [c for c in cf['cifras'] if c['estado'] == 'pendiente']
    if pend:
        out.append(e('cp2024-tomo2', 'Cuenta Pública 2024', 'Estados financieros del Gobierno Federal 2024: ' +
                     ', '.join(c['concepto'].lower() for c in pend) + ' y la conciliación presupuestaria-contable',
                     pend[0]['motivo'], PLATAFORMA, pend[0]['url'], 'Cuenta Pública 2024, Tomo II (Hacienda)',
                     [('numeros-estado-de-resultados.html', 'Números · Estado de resultados'),
                      ('estado-de-cuenta.html', 'Contexto dimensional')]))
    # 2. Programas sociales.
    for m in cf['evaluacion_social_mir']:
        if m['estado_montos'] == 'pendiente':
            out.append(e('prog-montos-' + ('imss-bienestar' if 'IMSS' in m['programa'] else m['clave'].lower()), 'Programas sociales', 'Aprobado y devengado 2024: ' + m['programa'],
                         m['motivo_montos'], PLATAFORMA, m.get('url'), 'Cuenta Pública 2024 (Hacienda)',
                         [('numeros-estado-de-resultados.html', 'Números · Resultados sociales'),
                          ('contexto-dimensional-social.html', 'Contexto dimensional · Social')]))
    out.append(e('prog-resultados', 'Programas sociales', 'Propósito, cobertura e impacto de los programas sociales: ' +
                 '; '.join(m['programa'] for m in cf['evaluacion_social_mir']),
                 cf['evaluacion_social_mir'][0]['motivo_resultados'], PLATAFORMA,
                 cf['evaluacion_social_mir'][0].get('url_resultados'), 'Transparencia Presupuestaria (Hacienda)',
                 [('contexto-dimensional-social.html', 'Contexto dimensional · Social')]))
    # 3. Huachicol fiscal: estimaciones sin documento de la autoridad.
    hf = d['huachicol_fiscal']
    for i, x in enumerate(hf.get('estimaciones', [])):
        if x.get('estado') == 'pendiente':
            f = hf['fuentes'].get(x.get('fuente'), {})
            out.append(e('huachicol-est-%d' % i, 'Ingresos', 'Cifra de %s mdp que circula sobre el huachicol fiscal: %s' % (
                format(x.get('total_mdp', 0), ','), f.get('doc', x.get('fuente')).split(',')[0]),
                x['por_que_pendiente'], 'Servicio de Administración Tributaria (SAT) y Secretaría de Hacienda',
                'https://www.sat.gob.mx/minisitio/DatosAbiertos/index.html', 'Datos abiertos del SAT',
                [('auditoria-huachicol-fiscal.html', 'Huachicol fiscal')]))
    # 4. Megaobras: campos sin documento, obra por obra.
    sim = d['simulador_megaobras']
    ver = sim['verificacion']
    nombres = {o['id']: o['nombre'] for o in sim['obras']}
    # Un campo con rango (AGENTS.md, §2) sigue debiendo la cifra exacta: su
    # ficha se queda, con la nota de que ya hay rango (17-10-2026).
    rangos = {o['id']: o.get('rangos_campos') or {} for o in sim['obras']}
    for oid, o in ver['obras'].items():
        campos = [k for k, v in (o.get('campos') or {}).items() if v == 'pendiente' or k in rangos.get(oid, {})]
        if not campos:
            continue
        defs = o.get('definiciones') or {}
        porque = ' '.join(('Ya hay un rango derivado; la cifra exacta se sigue debiendo. ' if k in rangos.get(oid, {}) else '')
                          + defs.get(k, '') for k in campos if defs.get(k)) or (
            'Ningún documento oficial publica el presupuesto original ni el costo total de la obra. ' + limpio(o.get('hallazgo', ''))[:300])
        quien = {'aifa-texcoco': 'Grupo Aeroportuario de la Ciudad de México (GACM) y Secretaría de Hacienda, por el costo exacto de cancelar el NAIM',
                 'dos-bocas': 'Pemex y su filial PTI Infraestructura de Desarrollo',
                 'bunker-garcia-luna': 'Secretaría de Seguridad y Protección Ciudadana (SSPC), heredera de la SSP'}.get(oid, HISTORICO)
        fu = (o.get('fuentes') or ['opa'])[0]
        aud_pag = 'auditoria-aifa.html' if oid == 'aifa-texcoco' else ('auditoria-%s.html' % oid)
        out.append(e('obra-' + oid, 'Megaobras', '%s: %s' % (nombres.get(oid, oid), ', '.join(
            {'inversion_presupuestada_mdp': 'presupuesto original', 'inversion_real_mdp': 'costo total',
             'sobrecosto_pct': 'sobrecosto'}[k] for k in campos)),
            porque, quien, ver['fuentes'].get(fu, {}).get('url'), ver['fuentes'].get(fu, {}).get('doc', 'Documento')[:80],
            [('herramienta-megaobras-sector.html#obra-' + oid, 'Megaobras · Obra por obra, por industria'),
             (aud_pag, 'Auditoría en imágenes · ' + nombres.get(oid, oid))] + MEGAOBRAS_PAGS))
    # 4 bis. La cuenta de cada obra (17-10-2026): los renglones que siguen
    # sin cifra, una ficha por obra.
    for oid, filas in ((sim.get('cuenta') or {}).get('obras') or {}).items():
        pend = [f for f in filas if f['e'] == 'pendiente']
        if not pend:
            continue
        aud_pag = 'auditoria-aifa.html' if oid == 'aifa-texcoco' else ('auditoria-%s.html' % oid)
        url = next((x['url'] for f in pend for x in f.get('f') or []), None) or next(
            (x['url'] for f in filas for x in f.get('f') or []), None)
        out.append(e('cuenta-' + oid, 'Megaobras', '%s: %s' % (nombres.get(oid, oid), ', '.join(f['et'].lower() for f in pend)),
                     ' '.join('%s: %s' % (f['et'], f['resp']) for f in pend),
                     '; '.join(sorted({f['resp'].split(':')[0] for f in pend})), url, 'Documento oficial más cercano',
                     [('herramienta-megaobras-pulso-cuenta.html#cuenta-' + oid, 'Megaobras · La cuenta de cada obra'),
                      (aud_pag, 'Auditoría en imágenes · ' + nombres.get(oid, oid))]))
    # 5. Reloj de perdidas de las megaobras.
    for r in d['calculadora_civica']['relojes']['fuentes']:
        if r.get('estado') == 'pendiente':
            out.append(e('reloj-' + r['id'], 'Megaobras', r['nombre'], r.get('motivo', r.get('fuente')),
                         'Las dependencias que operan cada obra (Sedena, Pemex, Fonatur)', r.get('url'),
                         'Obra Pública Abierta (Hacienda)', [('herramienta-calculadora-reloj.html', 'El reloj de la deuda')]
                         + ([('herramienta-megaobras-sector.html', 'Megaobras · Obra por obra, por industria')] + MEGAOBRAS_PAGS if r['id'] == 'megaobras' else [])))
    # 6. Evaluacion sexenal: series historicas que no llegan tan atras.
    ev = d['evaluacion_sexenal']
    vistos = {}
    for fila in ev['filas']:
        for campo, v in fila.items():
            if isinstance(v, dict) and v.get('estado') == 'pendiente':
                vistos.setdefault((campo, v.get('motivo')), []).append(PRESIDENTES.get(fila.get('id'), fila.get('id')))
    urls = {'empleo': ev['fuentes'].get('PRES_5IG', {}).get('url'), 'recuperaciones': ev['fuentes'].get('ASF_IGE2022', {}).get('url'),
            'porAclarar': ev['fuentes'].get('ASF_MDB', {}).get('url')}
    nomb = {'empleo': 'Empleo formal (asegurados al IMSS)', 'recuperaciones': 'Recuperaciones de la ASF',
            'porAclarar': 'Monto por aclarar ante la ASF'}
    for (campo, motivo), quienes in vistos.items():
        out.append(e('sexenal-' + campo, 'Historia', '%s en los sexenios de %s' % (nomb.get(campo, campo), ', '.join(map(str, quienes))),
                     motivo, HISTORICO, urls.get(campo), 'Documento de la serie', [('herramienta-megaobras-tabla.html#mxLinea', 'Megaobras · Los seis sexenios')]))
    # 7. Remuneraciones netas no publicadas.
    cs = d['comparador_salarial']
    COLS = {c['id']: c['nombre'] for c in cs['prestaciones'].get('columnas', [])}
    for c in cs['cargos']:
        for en in c.get('entidades', []):
            if en.get('netoEstado') == 'pendiente':
                f = cs['fuentes'].get(en.get('fuente'), {})
                out.append(e('neto-%s-%s' % (c['id'], en['nombre'].lower().replace(' ', '-')), 'Remuneraciones',
                             'Remuneración neta de los diputados locales de %s' % en['nombre'],
                             'El documento oficial publica la remuneración bruta (%s) pero no la neta. La ley general de transparencia obliga a cada sujeto obligado a publicar la remuneración bruta y la neta.' % limpio(en.get('concepto', ''))[:220],
                             'Congreso del estado de %s' % en['nombre'], f.get('url'), f.get('corto', 'Documento del congreso'),
                             [('herramienta-calculadora-compara.html', 'Tú contra ellos')]))
    for fila in cs['prestaciones']['filas']:
        for col, cel in (fila.get('celdas') or {}).items():
            if isinstance(cel, dict) and cel.get('estado') == 'pendiente':
                f = cs['fuentes']['SEN'] if str(cel.get('ref', '')).startswith('Manual') else cs['fuentes']['PEF']
                out.append(e('prest-%s-%s' % (re.sub(r'[^a-z]+', '-', fila.get('concepto', 'f').lower()), col), 'Remuneraciones',
                             '%s de la %s (%s)' % (fila.get('concepto', 'Prestación'), COLS.get(col, col), cel.get('ref', '')),
                             cel.get('nota') or cel.get('tx'), {'sen': 'Senado de la República', 'pr': 'Presidencia de la República',
                                                                'dip': 'Cámara de Diputados', 'pjf': 'Poder Judicial de la Federación'}.get(col, 'La institución que paga la prestación'),
                             f.get('url'), f.get('corto', 'Documento'),
                             [('herramienta-calculadora-compara.html', 'Tú contra ellos')]))
    # 8. Poderes y ambiente: listas de pendientes de la base.
    pf = d['poderes']['fuentes']
    for k, url in (('judicial', pf['MANUAL']['url']), ('legislativo', pf['ASF_DIP']['url'])):
        for i, t in enumerate(d['poderes'][k].get('pendientes', [])):
            out.append(e('poderes-%s-%d' % (k, i), 'Poderes', t,
                         'No se calcula dividiendo el presupuesto entre el número de órganos o de personas: ese reparto no es un dato. '
                         'Hace falta que el poder publique el costo desglosado, o integrar el documento que lo trae.',
                         PLATAFORMA, url, 'Documento oficial del poder', [('numeros-lo-que-cuestan-los-poderes.html#' + ('pd-judicial' if k == 'judicial' else 'pd-congreso'), 'Lo que cuestan los Poderes')]))
    amb = d['ambiente']
    for i, t in enumerate(amb.get('pendientes', [])):
        quien = 'INEGI (publica cada diciembre)' if 'diciembre' in t else PLATAFORMA
        url = (amb['fuentes'].get('CNGMD') or {}).get('url') if 'Censo' in t else (
            'https://www.inegi.org.mx/temas/ee/' if 'Cuentas' in t else 'https://www.gob.mx/semarnat')
        out.append(e('ambiente-%d' % i, 'Ambiente', t.split(':')[0], t, quien, url, 'Fuente oficial',
                     [('datos-ambiente-quien-lo-mide.html', 'Medio ambiente · Quién lo mide')] +
                     ([('datos-ambiente-megaobras.html', 'Medio ambiente · La huella de las megaobras')] if i == 0 else [])))
    # 9. Entidades sin fuente (CDMX en la estadistica del INEGI).
    fe = d['fiscalEntidades']['campos']
    sin = sorted({(tuple(v['sinFuente']), v['motivo']) for v in fe.values() if isinstance(v, dict) and v.get('sinFuente')})
    for ents, motivo in sin:
        out.append(e('entidades-' + '-'.join(ents).lower(), 'Estados y municipios',
                     'Convenios, recaudación propia y dependencia federal de 2024: ' + ', '.join(ents), motivo + '.',
                     'Gobierno de la Ciudad de México' if 'CDMX' in ents else PLATAFORMA,
                     'https://www.inegi.org.mx/programas/finanzas/', 'Finanzas públicas estatales (INEGI)',
                     [('numeros-las-32-entidades.html', 'Números · Las 32 entidades'),
                      ('numeros-mapa-del-gasto-federalizado.html', 'Números · El mapa del gasto federalizado')]))
    for p in PROPIOS:
        out.append(e(*p))
    # 9 bis. Periodismo en riesgo (29-10-2026): lo que publica la FEADLE.
    import promesas
    for x in promesas.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    import periodistas
    for x in periodistas.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La dimensión penal del Planisferio (05-11-2026).
    import dimension_penal
    for x in dimension_penal.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La dimensión electoral del Planisferio (Ronda 99I).
    import dimension_electoral
    for x in dimension_electoral.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La dimensión de economía y energía del Planisferio (Ronda 102).
    import dimension_economia
    for x in dimension_economia.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La dimensión de educación del Planisferio (Ronda 101).
    import dimension_educacion
    for x in dimension_educacion.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La dimensión laboral del Planisferio (Ronda 99M).
    import dimension_laboral
    for x in dimension_laboral.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # El fraude en números (05-11-2026).
    import fraude
    for x in fraude.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Las leyes del dinero en los tres niveles y la deuda municipal (03-11-2026).
    import leyes_niveles
    for x in leyes_niveles.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Los recursos naturales y las refinerías de PEMEX (03-11-2026).
    import recursos_naturales
    for x in recursos_naturales.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # El padrón del SAT y las asociaciones religiosas (19-11-2026).
    # La base fiscal 2026-2027 (Ronda 39): cada pendiente de docs/fiscal-2027/ con su ficha.
    import fiscal_temas
    for x in fiscal_temas.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # La base antilavado (Ronda 55): lo que el simulador todavía no calcula.
    import antilavado
    for x in antilavado.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # El riesgo penal económico (Ronda 98B): lo que el portal todavía no afirma.
    import penal_riesgo
    for x in penal_riesgo.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Ronda 99L: la tasa del impuesto sobre nóminas de cada estado, que la calculadora patronal no afirma.
    import cc_patronal
    for x in cc_patronal.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Ronda 103: el corte de interconexión a la Plataforma Digital Nacional, que el analizador patrimonial no afirma.
    import evolucion_patrimonial
    for x in evolucion_patrimonial.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Ronda 99E: lo que la Oleada 2 de Auditorías en imágenes todavía no puede afirmar (auditorias_base.pendientes()).
    import auditorias_base
    for x in auditorias_base.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # Ronda 99H: lo que la Evaluación Territorial no puede afirmar (el uso de suelo de cada municipio).
    import territorial
    for x in territorial.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    import padron_sat
    for x in padron_sat.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'] or PLATAFORMA, x['enlace'], x['enlace_txt'], x['aparece']))
    # Los grupos empresariales y sus filiales (17-11-2026).
    import empresas_grupos
    for x in empresas_grupos.pendientes():
        out.append(e(x['id'], x['tema'], x['que'], x['porque'], x['responsable'], x['enlace'], x['enlace_txt'], x['aparece']))
    # 10. Lo que circula en redes y quedó pendiente en su cotejo (Noticias
    # relevantes · Verificamos, 26-10-2026).
    au_red = {
        'taddei-renuncia-ine-contratos': ('auditoria-ine-contratos.html', 'Auditoría en imágenes · El INE y contratos en revisión'),
        'ine-contratos-desde-cordova': ('auditoria-ine-contratos.html', 'Auditoría en imágenes · El INE y contratos en revisión'),
        'guaymas-comodato-amigo-gnl': ('auditoria-guaymas-gas.html', 'Auditoría en imágenes · Guaymas y la Gaceta Parlamentaria'),
        'salud-ventiladores-y-medicinas': ('auditoria-medicamentos-imss.html', 'Auditoría en imágenes · Compras de medicamentos y contratos del IMSS'),
        'hr-ratings-baja-mexico-bbb': ('auditoria-deuda-congreso-2027.html', 'Auditoría en imágenes · Ley de Ingresos 2027 y nota soberana'),
        'seguro-popular-51-millones': ('auditoria-seguro-popular.html', 'Auditoría en imágenes · Seguro Popular'),
    }
    import asistente_personajes
    for c in asistente_personajes.columnas()[0]:
        for n, x in enumerate(c.get('cotejo', []), 1):
            if x['res'] == 'pendiente':
                ap = [('noticias-auditavision.html#col-' + c['id'], 'Noticias relevantes · ' + c['titulo'])]
                if c['id'] in au_red:
                    ap.append(au_red[c['id']])
                out.append(e('red-%s-%d' % (c['id'], n), 'Lo que circula en redes', x['dice'], x['explica'],
                             x.get('quien'), x.get('donde'), x['fuente'], ap))
    # El estado de cuenta de diputados y de la Corte (Radar) los muestra.
    ec = ('radar-estado-de-cuenta.html#expide', 'Radar · Estado de cuenta')
    for x in out:
        if x['id'].startswith('neto-diputado_local-') or x['id'] in ('poderes-legislativo-0', 'poderes-judicial-1', 'prest-aguinaldo-sen'):
            x['aparece'] = x['aparece'] + [ec]
    # Ninguno sin su porque, su responsable y su enlace oficial.
    faltan = [x['id'] for x in out if not (x['porque'] and x['responsable'] and x['enlace'])]
    if faltan:
        raise SystemExit('ERROR: pendientes sin porque, responsable o enlace: %s' % ', '.join(faltan))
    ids = [x['id'] for x in out]
    if len(ids) != len(set(ids)):
        raise SystemExit('ERROR: ids repetidos en el registro de pendientes')
    return out


def construir():
    items = recolectar()
    temas = []
    for x in items:
        if x['tema'] not in temas:
            temas.append(x['tema'])
    def tarjeta(x):
        tipo = 'plataforma' if x['responsable'] == PLATAFORMA else 'historico' if x['responsable'] == HISTORICO else 'dependencia'
        return ('<article class="pe-item pe-%s" id="%s">\n'
                '            <h3 class="pe-que"><span class="est-chip est-pendiente">pendiente</span> %s</h3>\n'
                '            <p class="pe-porque"><b>Por qué:</b> %s</p>\n'
                '            <p class="pe-quien"><b>%s</b> %s</p>\n'
                '            <p class="pe-donde"><a href="%s" target="_blank" rel="noopener">🔗 Dónde debería estar: %s ↗</a></p>\n'
                '            <p class="pe-aparece">Aparece en: %s · <a class="pe-ancla" href="#%s" aria-label="Enlace a este pendiente">#</a></p>\n'
                '          </article>') % (
            tipo, x['id'], x['que'], x['porque'],
            {'plataforma': '🧰 Responsable:', 'historico': '📜 Responsable:', 'dependencia': '🏛️ Debe publicarlo:'}[tipo],
            x['responsable'], x['enlace'], x['enlace_txt'],
            ' · '.join('<a href="%s">%s</a>' % a for a in x['aparece']), x['id'])
    resumen = {k: sum(1 for x in items if (x['responsable'] == PLATAFORMA) == (k == 'p') and (x['responsable'] == HISTORICO) == (k == 'h'))
               for k in ('p', 'h', 'd')}
    cab = ('<div class="pe-resumen">\n'
           '          <div><b>%d</b><span>pendientes registrados</span></div>\n'
           '          <div class="pe-r-d"><b>%d</b><span>🏛️ los debe publicar una dependencia</span></div>\n'
           '          <div class="pe-r-p"><b>%d</b><span>🧰 los debemos integrar nosotros</span></div>\n'
           '          <div class="pe-r-h"><b>%d</b><span>📜 son históricos, sin quien responda hoy</span></div>\n'
           '        </div>\n'
           '        <p class="pe-regla">Un dato pendiente no se estima ni se rellena: se dice que falta, por qué falta y dónde debería estar. '
           'Si la falta es de una dependencia obligada, la nombramos. Si el documento existe y aún no lo integramos, lo decimos: la falta es nuestra. '
           '¿Tienes el documento? <a href="comunidad-error.html" data-puerta="error">Cuéntanos y lo integramos</a>.</p>') % (
        len(items), resumen['d'], resumen['p'], resumen['h'])
    secciones = [{'id': 'resumen', 'titulo': 'Lo que falta, en números', 'texto': '', 'sin_cab': True, 'bloque': cab, 'tarjetas': []}]
    for t in temas:
        sid = 'tema-' + re.sub(r'[^a-z0-9]+', '-', t.lower().replace('ó', 'o').replace('í', 'i').replace('ú', 'u').replace('á', 'a').replace('é', 'e')).strip('-')
        secciones.append({'id': sid, 'titulo': t, 'texto': '', 'tarjetas': [],
                          'bloque': '<div class="pe-lista">\n          ' + '\n          '.join(tarjeta(x) for x in items if x['tema'] == t) + '\n        </div>'})
    return {
        'archivo': ARCHIVO, 'menu': 'Registro de pendientes', 'menu_archivo': 'indice.html',
        'padre': ('indice.html', 'Índice general'), 'icono': '⏳', 'titulo': 'Registro de pendientes',
        'lema': 'Lo que no sabemos también se dice',
        'entrada': ('Cada dato que la plataforma marca como <span class="est-chip est-pendiente">pendiente</span> está aquí, con su '
                    'explicación: qué falta, por qué falta, a quién le toca publicarlo y el enlace oficial donde debería estar. '
                    'Es nuestra rendición de cuentas: así puedes ir tú mismo a la fuente y exigirla.'),
        'secciones': secciones,
    }, items


def generar(sello):
    pag, items = construir()
    texto = pagina(pag, sello).replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(RAIZ, ARCHIVO), 'wb').write(texto.encode('utf-8'))
    print('registro de pendientes: %s con %d pendientes, todos con porqué, responsable y enlace' % (ARCHIVO, len(items)))
    return 0
