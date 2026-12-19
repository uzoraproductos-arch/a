#!/usr/bin/env python3
"""La base al día: el registro de las fuentes de la base de datos.

Pedido del autor, 18-11-2026: «que nuestra base de datos quede bien
integrada… únicamente para alimentarla o actualizarla con las novedades», porque
lo que publican las dependencias no cambia cada día. Aquí vive, en un solo
lugar, cada fuente de la base:

- qué es y quién la publica;
- cada cuándo la publica y en qué fecha conviene empezar a buscar la siguiente
  (`revisar`: es una fecha nuestra para ir a ver, nunca una fecha de la ley
  salvo que `publica` cite el artículo);
- cómo entra: 🤖 «sola» (el flujo «Base al día» la baja, la cuadra y la publica
  cada semana), 🔔 «aviso» (un vigía detecta la novedad y una persona la coteja)
  o ✋ «a mano» (el archivo se baja con un botón o de un PDF, y se corre su script);
- qué script la integra y en qué archivo queda.

Este script no cambia ninguna cifra. Hace dos cosas:

    python3 herramientas/fuentes.py            # prueba el registro (corre en revision.py)
    python3 herramientas/fuentes.py --agenda   # escribe docs/base/agenda.json y el reporte

`generar(sello)` (lo llama apartados.py) escribe la página base-al-dia.html. La
página no depende del día en que se genera (el flujo «Expedientes al día» la
regenera cada mañana y no debe publicar ruido): el «ya toca» solo va en la
agenda, que escribe el flujo semanal.

Al integrar una fuente a mano: corre su script, cambia aquí su `corte` (si no se
lee solo del archivo) y su `revisar` por la fecha del periodo que sigue.
"""
import datetime
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = 'base-al-dia.html'
AGENDA = os.path.join(RAIZ, 'docs', 'base', 'agenda.json')

MODOS = {
    'sola': ('🤖', 'Se actualiza sola', 'El flujo «Base al día» la baja cada miércoles, rehace su cuadre y la publica si cambió. '
             'Si el archivo no cuadra o cambió de formato, se detiene y no publica nada.'),
    'aviso': ('🔔', 'Avisa y se coteja', 'Un vigía detecta la novedad cada semana; una persona la coteja contra su documento y la integra.'),
    'mano': ('✋', 'Se integra a mano', 'La dependencia la publica en un PDF, un Excel o detrás de un botón: se baja, se corre su script '
             '(que guarda la huella y se detiene si no cuadra) y se publica.'),
}
CADA = {'semanal': 7, 'mensual': 31, 'trimestral': 92, 'semestral': 183, 'anual': 366, 'bienal': 731, 'quinquenal': 1827}


def _lee(ruta, patron, tope=6000):
    """Un dato del encabezado de un archivo de la base (su corte o su fecha de descarga)."""
    try:
        with open(os.path.join(RAIZ, ruta), encoding='utf-8') as f:
            t = f.read(tope)
    except OSError:
        return ''
    m = re.search(patron, t)
    return m.group(1) if m else ''


def _corte_cmx():
    """El corte del catálogo de contratos, leído de su ficha técnica (Ronda 47): los años y el día de la descarga."""
    ruta = 'assets/auditor/data/comprasmx/indice.js'
    a = re.findall(r'"(\d{4})"', _lee(ruta, r'"anios":\[([^\]]*)\]', 10 ** 6))
    return 'contratos de %s a %s, bajados el %s' % (a[0], a[-1], _fecha(_lee(ruta, r'"descarga":"([^"]+)"', 10 ** 6))) if a else ''


def _fecha(iso):
    """2026-11-18 → 18-11-2026 (como se escriben las fechas en la plataforma)."""
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})$', iso or '')
    return '%s-%s-%s' % (m.group(3), m.group(2), m.group(1)) if m else (iso or '')


# Cada fuente: id, que, quien, cada, publica, modo, script, datos, corte (texto o función),
# revisar (fecha AAAA-MM-DD para ir a buscar la siguiente), url (dónde la publica).
FUENTES = [
    # ── Se actualizan solas ────────────────────────────────────────────────
    {'id': 'sat-69b', 'que': 'Lista 69-B del SAT (operaciones presuntamente inexistentes)', 'quien': 'SAT',
     'cada': 'mensual', 'publica': 'El SAT la renueva en sus datos abiertos cuando publica oficios nuevos en el DOF (CFF, art. 69-B).',
     'modo': 'sola', 'script': 'actualizar_69b.py', 'datos': 'assets/auditor/data/sat-69b.js',
     'corte': lambda: 'al ' + _lee('assets/auditor/data/sat-69b.js', r'"corte": "([^"]+)"'),
     'url': 'https://www.gob.mx/sat/acciones-y-programas/notificacion-a-contribuyentes-con-operaciones-presuntamente-inexistentes-y-listados-definitivos-333336'},
    {'id': 'listas-sat', 'que': 'Listas del SAT de los arts. 69, 17-H Bis y 69-B Bis del CFF', 'quien': 'SAT',
     'cada': 'mensual', 'publica': 'El SAT las renueva en su portal de datos abiertos.',
     'modo': 'sola', 'script': 'anclar_listas.py', 'datos': 'assets/auditor/data/padron/',
     'corte': lambda: 'bajadas el ' + _fecha(_lee('docs/listas/listas.json', r'"descarga": "([^"]+)"')),
     'url': 'http://omawww.sat.gob.mx/cifras_sat/Paginas/DatosAbiertos/contribuyentes_publicados.html'},
    {'id': 'ofac-onu', 'que': 'Sanciones internacionales: lista SDN de la OFAC y lista consolidada de la ONU',
     'quien': 'Departamento del Tesoro de EE. UU. y Consejo de Seguridad de la ONU', 'cada': 'semanal',
     'publica': 'Las dos se actualizan varias veces al mes.',
     'modo': 'sola', 'script': 'anclar_listas.py', 'datos': 'assets/auditor/data/sanciones-int.js',
     'corte': lambda: 'bajadas el ' + _fecha(_lee('docs/listas/listas.json', r'"descarga": "([^"]+)"')),
     'url': 'https://sanctionslist.ofac.treas.gov/Home/SdnList'},
    {'id': 'sancionados', 'que': 'Directorio de Proveedores y Contratistas Sancionados',
     'quien': 'Secretaría Anticorrupción y Buen Gobierno', 'cada': 'semanal',
     'publica': 'Se actualiza con cada sanción que queda firme.',
     'modo': 'sola', 'script': 'anclar_sancionados.py', 'datos': 'assets/auditor/data/sancionados.js',
     'corte': lambda: 'consultado el ' + _fecha(_lee('assets/auditor/data/sancionados.js', r'"corte":"([^"]+)"')),
     'url': 'https://directoriosancionados.buengobierno.gob.mx/'},

    {'id': 'padron-sat', 'que': 'Padrón de contribuyentes del SAT (por tipo, situación, régimen, entidad y sector)', 'quien': 'SAT',
     'cada': 'mensual', 'publica': 'El SAT actualiza sus hojas de datos abiertos del padrón cada mes, con cifras preliminares.',
     'modo': 'sola', 'script': 'anclar_padron_sat.py', 'datos': 'docs/sat/padron-sat.json',
     'corte': lambda: _lee('docs/sat/padron-sat.json', r'"texto":"([^"]+)"'),
     'url': 'https://www.sat.gob.mx/minisitio/DatosAbiertos/padron.html'},
    {'id': 'udi', 'que': 'Valor de la UDI (para la exención de la casa habitación)', 'quien': 'Banco de México',
     'cada': 'semanal', 'publica': 'Banxico publica la UDI de cada día por adelantado (cuadro CP150); se consulta cada semana.',
     'modo': 'sola', 'script': 'anclar_udi.py', 'datos': 'docs/sat/udi.json',
     'corte': lambda: 'al ' + _fecha(_lee('docs/sat/udi.json', r'"fecha": "([^"]+)"')),
     'url': 'https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?sector=8&accion=consultarCuadro&idCuadro=CP150&locale=es'},

    # ── Avisan: un vigía las detecta y se cotejan ─────────────────────────
    {'id': 'leyes', 'que': 'Leyes y reglamentos que cita la plataforma', 'quien': 'DOF y Cámara de Diputados',
     'cada': 'semanal', 'publica': 'Cada reforma sale en el DOF y la Cámara actualiza su índice de leyes vigentes.',
     'modo': 'aviso', 'script': 'vigia_legislativo.py', 'datos': 'docs/legislativo/bandeja.json',
     'corte': 'se revisa cada día hábil',
     'url': 'https://www.diputados.gob.mx/LeyesBiblio/index.htm'},
    {'id': 'asf-semestral', 'que': 'Informe semestral de la ASF sobre observaciones y acciones', 'quien': 'ASF',
     'cada': 'semestral', 'publica': 'A más tardar el 1 de mayo y el 1 de noviembre (LFRCF, art. 38).',
     'modo': 'aviso', 'script': 'informe_semestral.py (vigía en semanal.py)', 'datos': 'herramientas/informe_semestral.py',
     'corte': 'al 30 de septiembre de 2026', 'revisar': '2027-05-01',
     'url': 'https://www.asf.gob.mx/Section/52_Informes_especiales'},
    {'id': 'fuentes-web', 'que': 'Documentos oficiales que respaldan las cifras (la bóveda de evidencias)',
     'quien': 'Cada dependencia', 'cada': 'semanal',
     'publica': 'Se revisa que cada documento siga abriendo y que su huella no haya cambiado.',
     'modo': 'aviso', 'script': 'boveda.py', 'datos': 'docs/boveda/evidencias.json',
     'corte': 'cada miércoles', 'url': 'https://dof.gob.mx/'},

    # ── A mano ────────────────────────────────────────────────────────────
    {'id': 'donatarias', 'que': 'Donatarias autorizadas (estadísticas del SAT con base en el Anexo 14 de la RMF)', 'quien': 'SAT',
     'cada': 'anual', 'publica': 'El SAT publica el Anexo 14 en el DOF en enero y sus «Estadísticos Donatarias Autorizadas» en su micrositio; el PDF se lee con pdftotext.',
     'modo': 'mano', 'script': 'anclar_donatarias.py', 'datos': 'docs/sat/donatarias.json',
     'corte': lambda: 'ejercicio ' + _lee('docs/sat/donatarias.json', r'"anio": (\d+)'), 'revisar': '2027-01-20',
     'url': 'https://www.sat.gob.mx/minisitio/DonatariasAutorizadas/index.html'},
    {'id': 'asociaciones-religiosas', 'que': 'Asociaciones religiosas con registro constitutivo', 'quien': 'Secretaría de Gobernación',
     'cada': 'mensual', 'publica': 'Gobernación publica su numeralia en el portal de Asuntos Religiosos. Al 19-11-2026 no respondió a la descarga: sigue pendiente de integrar.',
     'modo': 'mano', 'script': 'pendiente (padron_sat.py la anota en el Registro de pendientes)', 'datos': 'pendientes.html',
     'corte': 'sin integrar', 'revisar': '2026-12-01',
     'url': 'https://asociacionesreligiosas.segob.gob.mx/es/AsuntosReligiosos/Numeralia'},
    {'id': 'comprasmx', 'que': 'Contratos públicos de CompraNet y ComprasMX, en tres niveles de gobierno', 'quien': 'Secretaría Anticorrupción y Buen Gobierno',
     'cada': 'mensual', 'publica': ('Datos abiertos que se descargan con un botón (el servidor no los sirve a una descarga directa: desde una sesión, con el navegador sin pantalla). '
                                    'Los años cerrados (CompraNet 5 y la Plataforma Integral hasta 2024) ya no cambian; se vuelven a bajar los dos archivos de ComprasMX. '
                                    'Estatal y municipal: solo lo que esos gobiernos reportaron ahí; sus compras con recursos propios siguen pendientes.'),
     'modo': 'mano', 'script': 'actualizar_comprasmx.py', 'datos': 'assets/auditor/data/comprasmx/',
     'corte': lambda: _corte_cmx(), 'revisar': '2026-12-28',
     'url': 'https://comprasmx.buengobierno.gob.mx/datos-abiertos'},
    {'id': 'rpu', 'que': 'Registro Público Único de deuda de estados y municipios', 'quien': 'SHCP',
     'cada': 'trimestral', 'publica': 'Hacienda publica el registro cada día y los saldos se reportan cada trimestre. Su servidor manda incompleta la cadena de certificados, así que se baja a mano (con el intermedio YR1 de Let\'s Encrypt en --cacert). El archivo del 21-11-2026 suma tres créditos inscritos, pero los saldos siguen al 30 de junio: los de septiembre aún no salen.',
     'modo': 'mano', 'script': 'anclar_rpu.py', 'datos': 'assets/auditor/data/deuda-rpu.js',
     'corte': lambda: 'al ' + _fecha(_lee('assets/auditor/data/deuda-rpu.js', r'"corte":"([^"]+)"')), 'revisar': '2026-12-15',
     'url': 'https://www.disciplinafinanciera.hacienda.gob.mx/'},
    {'id': 'sda-rangos', 'que': 'Rangos del semáforo del Sistema de Alertas (límites bajo, medio y alto de los tres indicadores, estados y municipios)', 'quien': 'SHCP',
     'cada': 'anual', 'publica': 'La SHCP los publica en el DOF por Acuerdo (Reglamento del Sistema de Alertas, art. 13) y solo cambian con un Acuerdo nuevo; los vigentes son de 2017. Su portal no responde desde la nube: los PDF se bajan desde la red del autor y viven en investigaciones/leyes/ con su huella.',
     'modo': 'mano', 'script': 'sistema_alertas.py', 'datos': 'docs/deuda/sistema-alertas-umbrales.json',
     'corte': 'Acuerdos DOF 30-06-2017 y 31-10-2017', 'revisar': '2027-06-30',
     'url': 'https://www.disciplinafinanciera.hacienda.gob.mx/'},
    {'id': 'fiscal-2027', 'que': 'Base fiscal 2026-2027: UMA, salario mínimo, tarifas del ISR, subsidio para el empleo, RESICO, retenciones, recargos, plazos de fiscalización y la reforma que rige desde el 1 de enero de 2027', 'quien': 'DOF (SHCP, SAT, INEGI y CONASAMI) y Cámara de Diputados',
     'cada': 'anual', 'publica': 'La Ley de Ingresos y las reformas salen en noviembre; la Resolución Miscelánea y sus anexos, a finales de diciembre; la UMA, en enero. Cada cifra lleva la cita textual de su documento, que el validador busca en el archivo guardado con su huella.',
     'modo': 'mano', 'script': 'fiscal_2027.py', 'datos': 'docs/fiscal-2027/',
     'corte': 'LIF 2027 y reforma a la LISR, DOF 13-11-2026; RMF 2026, DOF 28-12-2025', 'revisar': '2027-01-04',
     'url': 'https://dof.gob.mx/'},
    {'id': 'pld-inmobiliario', 'que': 'Base antilavado: el artículo 17 completo (todas sus fracciones, con sus umbrales), obligaciones (arts. 18 a 23) y sanciones (arts. 32 y 52 a 62) de la LFPIORPI, y calendario de sus Reglas de carácter general', 'quien': 'DOF (SHCP y Unidad de Inteligencia Financiera) y Cámara de Diputados',
     'cada': 'anual', 'publica': 'Se revisa cada año, cuando el INEGI publica la UMA, y cada vez que se reforman la ley o sus Reglas. La ley, en el portal de la Cámara de Diputados; las Reglas y las Resoluciones de formatos, en el DOF. Los umbrales en pesos se calculan con la UMA, que el INEGI publica cada enero. Cada dato lleva la cita textual de su documento, que el validador busca en el archivo guardado con su huella.',
     'modo': 'mano', 'script': 'antilavado.py', 'datos': 'docs/pld-2027/antilavado-inmobiliario.json',
     'corte': 'LFPIORPI, DOF 16-07-2025; Acuerdo 115/2026, DOF 07-08-2026; Resoluciones de formatos, DOF 24-09-2026', 'revisar': '2027-02-01',
     'url': 'https://dof.gob.mx/'},
    {'id': 'shf-vivienda', 'que': 'Índice SHF de Precios de la Vivienda: precios de avalúo por entidad y variación anual por entidad y municipio', 'quien': 'Sociedad Hipotecaria Federal',
     'cada': 'trimestral', 'publica': 'La SHF publica cada trimestre su informe (PDF) y sus datos abiertos (Excel) en su página de documentos, unas seis semanas después del cierre.',
     'modo': 'mano', 'script': 'anclar_shf_vivienda.py', 'datos': 'docs/vivienda/shf-precios-vivienda.json',
     'corte': lambda: _lee('docs/vivienda/shf-precios-vivienda.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2027-02-15',
     'url': 'https://www.gob.mx/shf/documentos/indice-shf-de-precios-de-la-vivienda-en-mexico-2025-a-2026'},
    {'id': 'cpf-fraude', 'que': 'El tipo penal del fraude: Código Penal Federal, art. 386 (solo la definición)', 'quien': 'Cámara de Diputados',
     'cada': 'anual', 'publica': 'La Cámara publica el texto vigente del Código con la fecha de su última reforma. El PDF se guarda con su huella en investigaciones/leyes/ y la cita se ancla palabra por palabra.',
     'modo': 'mano', 'script': 'anclar_cpf_fraude.py', 'datos': 'docs/seguridad/cpf-fraude.json',
     'corte': lambda: 'última reforma DOF ' + _lee('docs/seguridad/cpf-fraude.json', r'"reforma": "([^"]+)"', 3000), 'revisar': '2027-06-01',
     'url': 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf'},
    {'id': 'penal-riesgo', 'que': 'El riesgo penal económico: CNPP (arts. 421 y 422), Código Penal Federal, CFF, LFPIORPI y LGRA, con la cita de cada artículo', 'quien': 'Cámara de Diputados',
     'cada': 'anual', 'publica': 'La Cámara publica el texto vigente de cada ley con la fecha de su última reforma. Los PDF se guardan con su huella en investigaciones/leyes/ y cada cita se recorta del texto, palabra por palabra.',
     'modo': 'mano', 'script': 'anclar_penal_riesgo.py', 'datos': 'docs/penal/riesgo-penal-economico.json',
     'corte': lambda: 'cotejo del ' + _lee('docs/penal/riesgo-penal-economico.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2027-06-01',
     'url': 'https://www.diputados.gob.mx/LeyesBiblio/index.htm'},
    # Ronda 103: las reglas de las declaraciones patrimoniales y de intereses.
    {'id': 'declaraciones-patrimoniales', 'que': 'Las declaraciones patrimoniales y de intereses: LGRA (arts. 26 a 37, 46 y 60) y Constitución (arts. 108 y 127), con la cita de cada artículo', 'quien': 'Cámara de Diputados',
     'cada': 'anual', 'publica': 'La Cámara publica el texto vigente de cada ley con la fecha de su última reforma. Los PDF se guardan con su huella en investigaciones/leyes/ y cada cita se recorta del texto, palabra por palabra.',
     'modo': 'mano', 'script': 'anclar_declaraciones.py', 'datos': 'docs/patrimonial/declaraciones.json',
     'corte': lambda: 'cotejo del ' + _lee('docs/patrimonial/declaraciones.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2027-06-01',
     'url': 'https://www.diputados.gob.mx/LeyesBiblio/index.htm'},
    # Ronda 99I: la Capa 1 de leyes y reglamentos federales y los cargos de la elección por entidad.
    {'id': 'capa1-leyes', 'que': 'Capa 1 de leyes y reglamentos federales: Constitución, LGEEPA y su reglamento de impacto ambiental, LGDFS, LGVS, LGIPE, LGPP, LGSMIME, LFT, Ley del INFONAVIT, Ley de Vivienda, LGAHOTDU y los reglamentos del CFF, de la LISR y de la ley antilavado', 'quien': 'Cámara de Diputados',
     'cada': 'anual', 'publica': 'La Cámara publica el texto vigente de cada ley y reglamento con la fecha de su última reforma. Los PDF se guardan con su huella en investigaciones/leyes/ y cada cita se recorta del texto, palabra por palabra.',
     'modo': 'mano', 'script': 'anclar_capa1.py', 'datos': 'docs/leyes/capa1-federal.json',
     'corte': lambda: 'CPEUM con reforma del ' + _lee('docs/leyes/capa1-federal.json', r'"reforma": "([^"]+)"', 3000), 'revisar': '2027-06-01',
     'url': 'https://www.diputados.gob.mx/LeyesBiblio/index.htm'},
    {'id': 'ine-cargos', 'que': 'Cargos locales a elegir en cada entidad en la jornada electoral', 'quien': 'INE',
     'cada': 'anual', 'publica': 'El INE publica en su página de la elección los cargos a elegir por entidad; cambia si un tribunal o un congreso local modifica una elección.',
     'modo': 'mano', 'script': 'anclar_elecciones_2027.py', 'datos': 'docs/electoral/cargos-2027-entidades.json',
     'corte': lambda: 'consultada el ' + _fecha(_lee('docs/electoral/cargos-2027-entidades.json', r'"consultado": "([^"]+)"', 3000)), 'revisar': '2027-03-01',
     'url': 'https://ine.mx/voto-y-elecciones/elecciones-2027/'},
    # Ronda 99M: la ENOE por entidad, para la dimensión laboral del Planisferio.
    {'id': 'inegi-enoe', 'que': 'Empleo, desocupación e informalidad por entidad (Encuesta Nacional de Ocupación y Empleo)', 'quien': 'INEGI',
     'cada': 'trimestral', 'publica': 'El INEGI publica el boletín trimestral de la ENOE con su cuadro por entidad federativa; el siguiente lo anuncia en la primera página del boletín.',
     'modo': 'mano', 'script': 'dimension_laboral.py', 'datos': 'docs/laboral/enoe-3t2026-entidades.json',
     'corte': lambda: _lee('docs/laboral/enoe-3t2026-entidades.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2027-02-25',
     'url': 'https://www.inegi.org.mx/programas/enoe/15ymas/'},
    # Ronda 102: el ITAEE por entidad, para la dimensión de economía y energía del Planisferio.
    {'id': 'inegi-itaee', 'que': 'Actividad económica por entidad (Indicador Trimestral de la Actividad Económica Estatal)', 'quien': 'INEGI',
     'cada': 'trimestral', 'publica': 'El INEGI publica el boletín del ITAEE cada trimestre; la fecha del siguiente va en su primera página.',
     'modo': 'mano', 'script': 'dimension_economia.py', 'datos': 'docs/economia/itaee-2t2026-entidades.json',
     'corte': lambda: _lee('docs/economia/itaee-2t2026-entidades.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2027-01-28',
     'url': 'https://www.inegi.org.mx/programas/itaee/2018/'},
    # Ronda 101: el Rezago Social por entidad, para la dimensión de educación del Planisferio.
    {'id': 'inegi-rezago-social', 'que': 'Índice y Grado de Rezago Social por entidad', 'quien': 'INEGI',
     'cada': 'quinquenal', 'publica': 'El INEGI lo genera cada cinco años, con el Censo o la Encuesta Intercensal; hasta 2020 lo generó el CONEVAL.',
     'modo': 'mano', 'script': 'dimension_educacion.py', 'datos': 'docs/educacion/rezago-social-2025-entidades.json',
     'corte': lambda: _lee('docs/educacion/rezago-social-2025-entidades.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2031-12-15',
     'url': 'https://www.inegi.org.mx/programas/rs/2025/'},
    {'id': 'sesnsp', 'que': 'Carpetas de investigación por fraude, por estado', 'quien': 'SESNSP',
     'cada': 'mensual', 'publica': 'El Secretariado publica sus datos abiertos de incidencia cada mes, alrededor del día 20.',
     'modo': 'mano', 'script': 'anclar_sesnsp_fraude.py', 'datos': 'docs/seguridad/sesnsp-fraude-estatal.json',
     'corte': lambda: 'corte ' + _lee('docs/seguridad/sesnsp-fraude-estatal.json', r'"corte": "([^"]+)"', 3000), 'revisar': '2026-12-20',
     'url': 'https://www.gob.mx/sesnsp/acciones-y-programas/datos-abiertos-de-incidencia-delictiva'},
    {'id': 'pef', 'que': 'Presupuesto de Egresos de la Federación', 'quien': 'Cámara de Diputados (DOF)',
     'cada': 'anual', 'publica': 'La Cámara lo aprueba a más tardar el 15 de noviembre (Constitución, art. 74, fr. IV) y sale en el DOF. Al 24-11-2026 el de 2027 aún no sale en el DOF ni en el índice de la Cámara (PEF_2027.pdf da 404); cuando salga, se lee con pef27() de presupuesto_modulos.py.',
     'modo': 'mano', 'script': 'módulos de la Enciclopedia (audit-database.js); pef27() de presupuesto_modulos.py para el de 2027', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'PEF 2026', 'revisar': '2026-11-25', 'url': 'https://dof.gob.mx/'},
    {'id': 'cuenta-publica', 'que': 'Cuenta Pública', 'quien': 'SHCP',
     'cada': 'anual', 'publica': 'Se entrega a la Cámara a más tardar el 30 de abril del año siguiente (Constitución, art. 74, fr. VI).',
     'modo': 'mano', 'script': 'integrar_cuenta_publica.py', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'Cuenta Pública 2024', 'revisar': '2027-04-30', 'url': 'https://www.cuentapublica.hacienda.gob.mx/'},
    {'id': 'asf-entregas', 'que': 'Informe individual y general de la Cuenta Pública', 'quien': 'ASF',
     'cada': 'anual', 'publica': 'Tres entregas: último día hábil de junio, de octubre y el 20 de febrero (LFRCF, art. 35).',
     'modo': 'mano', 'script': 'integrar_asf_estados.py y módulos de auditoría', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'Cuenta Pública 2024, segunda entrega', 'revisar': '2027-02-20', 'url': 'https://www.asf.gob.mx/'},
    {'id': 'leyes-ingresos-predial', 'que': 'Tablas del impuesto predial de las leyes de ingresos municipales (Zapopan, Guadalajara, Tlaquepaque, Tonalá y Tlajomulco)', 'quien': 'Congreso del Estado de Jalisco (Periódico Oficial «El Estado de Jalisco»)',
     'cada': 'anual', 'publica': 'Cada municipio aprueba su ley de ingresos con el Congreso del Estado; rige del 1 de enero. Se cambian los renglones de MUNICIPIOS con su huella nueva.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'herramientas/cc_predial.py',
     'corte': 'leyes de ingresos 2026', 'revisar': '2027-01-31', 'url': 'https://congresoweb.congresojal.gob.mx/BibliotecaVirtual/busquedasleyes/Listado%272.cfm'},
    {'id': 'predial-nuevo-leon', 'que': 'El predial de los 51 municipios de Nuevo León (Ley de Hacienda para los Municipios del Estado, arts. 21 bis-2 a 21 bis-12) y sus recargos (Ley de Ingresos de los Municipios del Estado)', 'quien': 'Congreso del Estado de Nuevo León',
     'cada': 'anual', 'publica': 'La Ley de Hacienda cambia solo cuando se reforma; la Ley de Ingresos de los Municipios se aprueba cada diciembre. La de 2026 aún no está en el portal: al publicarse, se integran los recargos.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/nl-ley-hacienda-2026.json',
     'corte': 'Ley de Hacienda, última reforma P.O. 25-01-2023 (consultada el 21-11-2026)', 'revisar': '2026-12-31', 'url': 'https://www.hcnl.gob.mx/trabajo_legislativo/leyes/paquete_fiscal.php'},
    {'id': 'predial-cdmx', 'que': 'El predial de las 16 alcaldías de la Ciudad de México (Código Fiscal de la Ciudad de México, arts. 130 a 132, 281 y 282) y sus recargos (art. 42 y Ley de Ingresos de la Ciudad)', 'quien': 'Congreso de la Ciudad de México (Gaceta Oficial; texto vigente de la Consejería Jurídica)',
     'cada': 'anual', 'publica': 'La tarifa del art. 130 y las cuotas de los arts. 281 y 282 se reforman cada diciembre en la Gaceta Oficial (las de 2026, el 19-12-2025). Su servidor manda incompleta la cadena de certificados, así que se baja a mano (con el intermedio YR2 de Let\'s Encrypt en --cacert). La Ley de Ingresos 2026 (recargos) y la Resolución de subsidios 2026 aún no están cotejadas.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/cdmx-codigo-fiscal-2026.json',
     'corte': 'Código Fiscal, última reforma G.O. CDMX 08-10-2026 (consultado el 22-11-2026)', 'revisar': '2026-12-31', 'url': 'https://data.consejeria.cdmx.gob.mx/index.php/leyes/codigos'},
    {'id': 'predial-puebla', 'que': 'El predial del municipio de Puebla (Ley de Ingresos del Municipio de Puebla 2026, arts. 4, 75, 90, 91 y transitorio tercero)', 'quien': 'Congreso del Estado de Puebla (Periódico Oficial del Estado)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 15-12-2025). El descuento por pago anticipado, la actualización y los gastos de ejecución van en el Código Fiscal y Presupuestario para el Municipio de Puebla, aún no cotejado.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/puebla-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (consultada el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://archivo.pueblacapital.gob.mx/media/com_dpattachments/attachments/com_content.article/8-Ley-de-Ingresos-del-Estado-de-Puebla-Ejercicio-2026.pdf'},
    {'id': 'predial-queretaro', 'que': 'El predial del municipio de Querétaro (Ley de Ingresos del Municipio de Querétaro 2026, arts. 14 y 50)', 'quien': 'Legislatura del Estado de Querétaro (La Sombra de Arteaga)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, 25-12-2025). Los recargos remiten al Código Fiscal del Estado de Querétaro, aún no cotejado.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/queretaro-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (consultada el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://portalfiscal.municipiodequeretaro.gob.mx/CONAC/dist-assets/pdf/b1/ley-de-ingresos-2026.pdf'},
    {'id': 'predial-leon', 'que': 'El predial del municipio de León, Guanajuato (Ley de Ingresos 2026, Decreto 159, arts. 5, 38, 39, 43 y 44)', 'quien': 'Congreso del Estado de Guanajuato (Periódico Oficial del Estado)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 30-12-2025). El portal de normatividad del Estado no manda su certificado intermedio (GlobalSign RSA OV SSL CA 2018): su PDF se guarda en investigaciones/predial/ y cc_predial.py revisa su huella.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/leon-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (cotejada contra su PDF el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://normatividadestatalymunicipal.guanajuato.gob.mx/archivos/687fe34a901a03abed262a62e22f90db.pdf'},
    {'id': 'predial-tijuana', 'que': 'El predial de Tijuana, Baja California (Ley de Ingresos del Municipio de Tijuana 2026, arts. 4 a 7 y 63)', 'quien': 'Congreso del Estado de Baja California (Periódico Oficial del Estado)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 30-12-2025). La actualización y los gastos de ejecución van en la Ley de Hacienda Municipal del Estado de Baja California, aún no cotejada.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/tijuana-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (cotejada el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://www.tijuana.gob.mx/Dependencias/tesoreria/cp/2026/LI-TJBC_E-2026.pdf'},
    {'id': 'predial-cuernavaca', 'que': 'El predial de Cuernavaca, Morelos (Ley de Ingresos del Municipio de Cuernavaca 2026, arts. 6, 8 y 103)', 'quien': 'Congreso del Estado de Morelos (Periódico Oficial «Tierra y Libertad»)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 6509 Extraordinaria, 30-12-2025). La actualización y los recargos remiten al Código Fiscal para el Estado de Morelos (arts. 46 y 47) y el ajuste de tarifa al art. 93 ter-5 de la Ley General de Hacienda Municipal: los dos, cotejados el 23-11-2026 (renglón leyes-fiscales-morelos). La tasa de recargos (1.13 %) se renueva con cada Ley de Ingresos.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/cuernavaca-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (cotejada contra su PDF el 23-11-2026)', 'revisar': '2027-01-31', 'url': 'https://marcojuridico.morelos.gob.mx/documentos/2911/download'},
    {'id': 'predial-merida', 'que': 'El predial de Mérida, Yucatán (Ley de Hacienda del Municipio de Mérida, arts. 47 y 48)', 'quien': 'Congreso del Estado de Yucatán (Diario Oficial del Estado)',
     'cada': 'anual', 'publica': 'La tarifa se reforma cada diciembre en la Ley de Hacienda (última, DOE 31-12-2025). Los recargos de cada año van en la Ley de Ingresos del Municipio de Mérida, aún no cotejada.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/merida-ley-hacienda-2026.json',
     'corte': 'Ley de Hacienda vigente en 2026 (cotejada el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://portalciudadano.merida.gob.mx/regulaciones_archivos/73/1793133510_LeyHacienda26.pdf'},
    {'id': 'predial-edomex', 'que': 'El predial de los 125 municipios del Estado de México (Código Financiero del Estado de México y Municipios, arts. 109 y 112)', 'quien': 'Legislatura del Estado de México (Gaceta del Gobierno)',
     'cada': 'anual', 'publica': 'La tarifa se reforma en el Código Financiero (la de 2026, Decreto 240, Gaceta del Gobierno 17-12-2025); los descuentos y recargos, en la Ley de Ingresos de los Municipios (Decreto 239). El portal de legislación del Gobierno del Estado no responde desde nuestro servidor: el PDF del Código se guarda en investigaciones/predial/ y cc_predial.py revisa su huella. La Ley de Ingresos de los Municipios 2026 aún no está cotejada.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/edomex-codigo-financiero-2026.json',
     'corte': 'Código Financiero, última reforma POGG 01-10-2026 (cotejado contra su PDF el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://legislacion.edomex.gob.mx/sites/legislacion.edomex.gob.mx/files/files/pdf/cod/vig/codvig007.pdf'},
    {'id': 'predial-saltillo', 'que': 'El predial de Saltillo, Coahuila (Ley de Ingresos del Municipio de Saltillo 2026, Decreto 369, arts. 2, 48 y 49)', 'quien': 'Congreso del Estado de Coahuila (Periódico Oficial del Estado)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 23-12-2025). La actualización y los gastos de ejecución van en el Código Financiero para los Municipios del Estado de Coahuila de Zaragoza, aún no cotejado.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/saltillo-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (cotejada contra su PDF el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://saltillo.gob.mx/wp-content/uploads/2026/01/LEY-DE-INGRESOS-SALTILLO-2026_1.pdf'},
    {'id': 'predial-slp', 'que': 'El predial de San Luis Potosí, capital (Ley de Ingresos del Municipio 2026, Decreto 0410, arts. 7 y 62): leída y en espera, por tres ambigüedades de su tarifa', 'quien': 'Congreso del Estado de San Luis Potosí (Periódico Oficial «Plan de San Luis»)',
     'cada': 'anual', 'publica': 'Se aprueba cada diciembre (la de 2026, P.O. 30-12-2025). La actualización y los recargos remiten al Código Fiscal del Estado (art. 11).',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/slp-ley-ingresos-2026.json',
     'corte': 'Ley de Ingresos 2026 (leída el 22-11-2026; en espera)', 'revisar': '2027-01-31', 'url': 'https://sitio.sanluis.gob.mx/pagAyuntamientoCMS/storage/Medios//2026/01/226-DECRETO%200410-%20Que%20expide%20la%20Ley%20de%20Ingresos%20para%20el%20Municipio%20de%20San%20Luis%20Potosi%CC%81,%20SLP,%20para%20el%20ejercicio%20fiscal%202026.pdf'},
    {'id': 'codigos-predial-pue-qro', 'que': 'Los plazos y recargos del predial en los códigos fiscales: Código Fiscal y Presupuestario para el Municipio de Puebla (arts. 43, 118 y 180) y Código Fiscal del Estado de Querétaro (art. 44)', 'quien': 'Congreso del Estado de Puebla y Legislatura del Estado de Querétaro',
     'cada': 'anual', 'publica': 'Se reforman sin fecha fija (se revisan cada año, con el paquete fiscal); Puebla publica el texto en su portal de transparencia y Querétaro en el de su Legislatura.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/puebla-queretaro-codigos-fiscales-2026.json',
     'corte': 'textos vigentes (cotejados contra su PDF el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://gobiernoabierto.pueblacapital.gob.mx/transparencia_file/tesoreria/77.fracc01/codigo_fiscal_puebla.pdf'},
    {'id': 'lhm-bc-recargos', 'que': 'Los recargos del predial de Tijuana: Ley de Hacienda Municipal del Estado de Baja California (art. 108, con el art. 63 de la Ley de Ingresos)', 'quien': 'Congreso del Estado de Baja California (Periódico Oficial del Estado)',
     'cada': 'anual', 'publica': 'Se reforma sin fecha fija (última reforma P.O. 04-11-2024); el Congreso publica el texto vigente en su portal de leyes.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/bc-ley-hacienda-recargos-2026.json',
     'corte': 'texto vigente, reforma del 04-11-2024 (cotejado contra su PDF el 22-11-2026)', 'revisar': '2027-01-31', 'url': 'https://www.congresobc.gob.mx/Documentos/ProcesoParlamentario/Leyes/TOMO_II/20241104_LEYHAMUN.PDF'},
    {'id': 'leyes-fiscales-morelos', 'que': 'El adeudo del predial de Cuernavaca: Código Fiscal para el Estado de Morelos (arts. 46, 47 y 168) y Ley General de Hacienda Municipal del Estado de Morelos (arts. 93 Ter-5 y 93 Ter-6)', 'quien': 'Congreso del Estado de Morelos (Periódico Oficial «Tierra y Libertad»)',
     'cada': 'anual', 'publica': 'Leyes permanentes: se reforman sin fecha fija (la LGHM, el 03-02-2026). La Consejería Jurídica publica el texto vigente en el Marco Jurídico del Estado; los PDF se guardan en investigaciones/predial/ y cc_predial.py revisa su huella.',
     'modo': 'mano', 'script': 'cc_predial.py', 'datos': 'docs/predial/morelos-codigo-fiscal-y-hacienda-2026.json',
     'corte': 'textos vigentes (cotejados contra su PDF el 23-11-2026)', 'revisar': '2027-01-31', 'url': 'https://marcojuridico.morelos.gob.mx/documentos/1773/download'},
    {'id': 'uma', 'que': 'Unidad de Medida y Actualización (UMA)', 'quien': 'INEGI (DOF)',
     'cada': 'anual', 'publica': 'Dentro de los primeros diez días de enero (Ley para Determinar el Valor de la UMA, art. 5).',
     'modo': 'mano', 'script': 'calculadora_civica de audit-database.js', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'UMA 2026', 'revisar': '2027-01-10', 'url': 'https://www.inegi.org.mx/temas/uma/'},
    {'id': 'salario-minimo', 'que': 'Salario mínimo general', 'quien': 'CONASAMI (DOF)',
     'cada': 'anual', 'publica': 'La resolución sale en el DOF en diciembre y rige desde el 1 de enero.',
     'modo': 'mano', 'script': 'calculadora_civica de audit-database.js', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'salario mínimo 2026', 'revisar': '2026-12-15', 'url': 'https://www.gob.mx/conasami'},
    {'id': 'tarifa-isr', 'que': 'Tarifa del ISR de sueldos (art. 96), subsidio para el empleo y tabla del RESICO', 'quien': 'SAT (Anexo 8 de la RMF)',
     'cada': 'anual', 'publica': ('Con la Resolución Miscelánea Fiscal del año. Desde el 1 de enero de 2027 el tope del RESICO sube de 3.5 a 5 millones de '
                                 'pesos (reforma a la Ley del ISR, DOF 13-11-2026, arts. 113-E y 113-F; las tasas no cambian): en enero se cambia '
                                 'tope_anual y el último renglón de resico.'),
     'modo': 'mano', 'script': 'calculadora_civica de audit-database.js', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'Anexo 8 de la RMF 2026', 'revisar': '2027-01-01', 'url': 'https://www.sat.gob.mx/normatividad/58917/resolucion-miscelanea-fiscal-(rmf)'},
    {'id': 'cesantia', 'que': 'Cuota del patrón por cesantía y vejez (IMSS)', 'quien': 'Decreto de reforma a la LSS (DOF 16-12-2020)',
     'cada': 'anual', 'publica': 'Sube cada 1 de enero hasta 2030, según la tabla del Segundo transitorio.',
     'modo': 'mano', 'script': 'cesantia_2026 de audit-database.js', 'datos': 'assets/auditor/js/audit-database.js',
     'corte': 'tabla de 2026', 'revisar': '2027-01-01', 'url': 'https://www.diputados.gob.mx/LeyesBiblio/ref/lss.htm'},
    {'id': 'efipem', 'que': 'Finanzas públicas de estados y municipios (EFIPEM)', 'quien': 'INEGI',
     'cada': 'anual', 'publica': 'El INEGI publica las cifras definitivas de cada ejercicio el año siguiente.',
     'modo': 'mano', 'script': 'anclar_egresos_entidades.py, anclar_ingresos_entidades.py, anclar_*_municipios.py',
     'datos': 'assets/auditor/js/municipios-efipem.js', 'corte': 'ejercicio 2024, cifras definitivas', 'revisar': '2026-12-01',
     'url': 'https://www.inegi.org.mx/programas/finanzas/'},
    {'id': 'censos-gobierno', 'que': 'Censos de gobierno estatal, municipal, legislativo y judicial', 'quien': 'INEGI',
     'cada': 'anual', 'publica': 'Un censo por año para cada orden y poder de gobierno.',
     'modo': 'mano', 'script': 'administracion_publica.py, gestion_judicial.py, asistente_legislativo.py',
     'datos': 'herramientas/administracion_publica.py', 'corte': 'censos 2025', 'revisar': '2027-08-01',
     'url': 'https://www.inegi.org.mx/temas/gobierno/'},
    {'id': 'envipe', 'que': 'Encuesta de victimización (ENVIPE), por estado', 'quien': 'INEGI',
     'cada': 'anual', 'publica': 'Sale cada septiembre, con datos del año anterior.',
     'modo': 'mano', 'script': 'anclar_envipe_estados.py', 'datos': 'docs/seguridad/envipe-2026-entidades.json',
     'corte': 'ENVIPE 2026 (datos de 2025)', 'revisar': '2027-09-15', 'url': 'https://www.inegi.org.mx/programas/envipe/'},
    {'id': 'pobreza', 'que': 'Pobreza multidimensional por estado', 'quien': 'INEGI',
     'cada': 'bienal', 'publica': 'Cada dos años, con la ENIGH.',
     'modo': 'mano', 'script': 'anclar_pobreza_estados.py', 'datos': 'docs/social/pobreza-entidades-2024.json',
     'corte': 'pobreza 2024', 'revisar': '2027-08-01', 'url': 'https://www.inegi.org.mx/temas/pobreza/'},
    {'id': 'salud', 'que': 'IMSS e ISSSTE por estado y egresos del IMSS-Bienestar', 'quien': 'IMSS y Secretaría de Salud (DGIS)',
     'cada': 'anual', 'publica': 'La Memoria Estadística del IMSS y los cubos de la DGIS, una vez al año.',
     'modo': 'mano', 'script': 'anclar_salud_estados.py, anclar_egresos_bienestar.py',
     'datos': 'docs/salud/', 'corte': 'Memoria Estadística 2025 y egresos 2025', 'revisar': '2027-07-01',
     'url': 'https://www.imss.gob.mx/conoce-al-imss/memoria-estadistica-2025'},
    {'id': 'issste-anuario', 'que': 'Anuario Estadístico del ISSSTE: derechohabientes, consultas, egresos, urgencias y cirugías por estado', 'quien': 'ISSSTE',
     'cada': 'anual', 'publica': 'Un anuario por año, en ZIP por capítulo. Su portal no responde a la nube: se baja desde una red local.',
     'modo': 'mano', 'script': 'anclar_issste_anuario.py', 'datos': 'docs/salud/issste-anuario-2025.json',
     'corte': 'Anuario Estadístico 2025', 'revisar': '2027-07-01',
     'url': 'http://www.issste.gob.mx/datosabiertos/anuarios/anuarios2025.html'},
    {'id': 'marco-geo', 'que': 'Límites de los municipios (Marco Geoestadístico)', 'quien': 'INEGI',
     'cada': 'anual', 'publica': 'Una edición por año.',
     'modo': 'mano', 'script': 'integrar_mg_municipios.py', 'datos': 'docs/geo/',
     'corte': 'Marco Geoestadístico 2024', 'revisar': '2026-12-15',
     'url': 'https://www.inegi.org.mx/temas/mg/'},
]


def corte(f):
    c = f.get('corte', '')
    return c() if callable(c) else c


def probar():
    """Revisa el registro: campos completos, modos y cadencias conocidas, scripts y archivos que existen.
    Corre en revision.py: una fuente mal anotada detiene la revisión."""
    errores, vistos = [], set()
    for f in FUENTES:
        for k in ('id', 'que', 'quien', 'cada', 'publica', 'modo', 'script', 'datos', 'corte', 'url'):
            if not f.get(k):
                errores.append('%s: falta %s' % (f.get('id'), k))
        if f['id'] in vistos:
            errores.append('%s: id repetido' % f['id'])
        vistos.add(f['id'])
        if f['modo'] not in MODOS:
            errores.append('%s: modo desconocido %r' % (f['id'], f['modo']))
        if f['cada'] not in CADA:
            errores.append('%s: cadencia desconocida %r' % (f['id'], f['cada']))
        if f['modo'] == 'mano' and not re.match(r'\d{4}-\d{2}-\d{2}$', f.get('revisar', '')):
            errores.append('%s: una fuente a mano necesita la fecha `revisar` (AAAA-MM-DD)' % f['id'])
        if not os.path.exists(os.path.join(RAIZ, f['datos'])):
            errores.append('%s: no existe %s' % (f['id'], f['datos']))
        s = f['script'].split()[0].rstrip(',')
        if s.endswith('.py') and '*' not in s and not os.path.exists(os.path.join(RAIZ, 'herramientas', s)):
            errores.append('%s: no existe herramientas/%s' % (f['id'], s))
        if not corte(f).strip() or corte(f).strip() in ('al', 'bajadas el', 'consultado el', 'revisado el', 'corte'):
            errores.append('%s: no se pudo leer su corte' % f['id'])
    return errores


def agenda(hoy=None):
    """Qué toca revisar hoy. Una fuente a mano «ya toca» desde su fecha `revisar`; las que se actualizan solas
    o avisan se revisan cada semana en el flujo. Solo la escribe el flujo «Base al día» (depende del día)."""
    hoy = hoy or datetime.date.today()
    filas = []
    for f in FUENTES:
        r = f.get('revisar')
        toca = bool(r) and datetime.date.fromisoformat(r) <= hoy
        filas.append({'id': f['id'], 'que': f['que'], 'quien': f['quien'], 'modo': f['modo'], 'cada': f['cada'],
                      'corte': corte(f), 'revisar': r or '', 'toca': toca, 'script': f['script'], 'url': f['url']})
    return {'que_es': 'Lo que toca revisar de la base de datos. La escribe herramientas/fuentes.py --agenda en el flujo «Base al día».',
            'revisado': hoy.isoformat(), 'toca': [x['id'] for x in filas if x['toca']], 'fuentes': filas}


def reporte(a):
    t = ['## La base al día (%s)' % _fecha(a['revisado']), '']
    toca = [x for x in a['fuentes'] if x['toca']]
    if toca:
        t.append('**Ya toca revisar %d fuente%s a mano:**' % (len(toca), '' if len(toca) == 1 else 's'))
        t.append('')
        for x in toca:
            t.append('- %s (%s): tenemos %s. Se buscaba desde el %s. Script: `%s`. [Dónde se publica](%s)'
                     % (x['que'], x['quien'], x['corte'], _fecha(x['revisar']), x['script'], x['url']))
    else:
        t.append('Ninguna fuente a mano espera revisión.')
    t.append('')
    return '\n'.join(t)


def construir():
    from apartados import pagina  # noqa: F401  (se importa aquí para que --agenda corra sin generar páginas)
    grupos = []
    for modo, (ico, nombre, expl) in MODOS.items():
        fs = [f for f in FUENTES if f['modo'] == modo]
        tarjetas = []
        for f in fs:
            tarjetas.append(
                '<article class="pe-item" id="fuente-%s">\n'
                '            <h3 class="pe-que">%s %s</h3>\n'
                '            <p class="pe-porque"><b>Tenemos:</b> %s · <b>Cada cuándo:</b> %s</p>\n'
                '            <p class="pe-quien"><b>🏛️ La publica:</b> %s. %s</p>\n'
                '            <p class="pe-donde"><a href="%s" target="_blank" rel="noopener">🔗 Dónde se publica ↗</a></p>\n'
                '          </article>' % (f['id'], ico, f['que'], corte(f), f['cada'], f['quien'], f['publica'], f['url']))
        grupos.append({'id': 'modo-' + modo, 'titulo': '%s %s' % (ico, nombre), 'texto': expl, 'tarjetas': [],
                       'bloque': '<div class="pe-lista">\n          ' + '\n          '.join(tarjetas) + '\n        </div>'})
    n = {m: sum(1 for f in FUENTES if f['modo'] == m) for m in MODOS}
    # Ronda 91: los conteos que tuvo el pie del Auditor, destacados aquí. Se cuentan de los archivos al generar
    # (auditor_bento.conteos(), de monetizacion.contadores()): ninguno se escribe.
    import auditor_bento
    cont = ('<div class="pe-conteos" id="conteos">\n%s\n        </div>\n'
            '        <p class="pe-conteos-nota">Conteos de los archivos de la plataforma al generar esta página '
            '<span class="est-chip est-derivado">auditada</span>: cada uno dice de qué documento sale.</p>\n        ') % '\n'.join(
        '          <div><b>%s</b><span>%s</span><small>%s. Fuente: %s</small></div>' % (
            v, html.escape(et[0].upper() + et[1:]), html.escape(op[0].upper() + op[1:]), html.escape(fu))
        for v, et, op, fu in auditor_bento.conteos())
    cab = (cont + '<div class="pe-resumen">\n'
           '          <div><b>%d</b><span>fuentes de la base</span></div>\n'
           '          <div class="pe-r-d"><b>%d</b><span>🤖 se actualizan solas cada semana</span></div>\n'
           '          <div class="pe-r-p"><b>%d</b><span>🔔 avisan y se cotejan</span></div>\n'
           '          <div class="pe-r-h"><b>%d</b><span>✋ se integran a mano</span></div>\n'
           '        </div>\n'
           '        <p class="pe-regla">Las dependencias no publican cada día: cada fuente tiene su calendario. La base no se rehace a diario; '
           'se alimenta con cada novedad, y cada novedad pasa por el mismo camino: su huella, su cuadre y su chip. Lo que una dependencia '
           'no publica queda en el <a href="pendientes.html">Registro de pendientes</a>.</p>') % (
        len(FUENTES), n['sola'], n['aviso'], n['mano'])
    secciones = [{'id': 'resumen', 'titulo': 'La base en números', 'texto': '', 'sin_cab': True, 'bloque': cab, 'tarjetas': []}] + grupos
    return {
        'archivo': ARCHIVO, 'menu': 'La base al día', 'menu_archivo': 'indice.html',
        'padre': ('pilares.html#base', 'Nuestros pilares'), 'icono': '🔄', 'titulo': 'La base al día',
        'lema': 'Cada fuente, su calendario y cómo se actualiza',
        'entrada': ('De dónde sale cada dato de la base de datos, quién lo publica, cada cuándo y cómo entra a la plataforma: '
                    'lo que se actualiza solo cada semana, lo que un vigía detecta y se coteja, y lo que se integra a mano. '
                    'Así sabes de qué fecha es cada cifra y cuándo esperar la siguiente.'),
        'secciones': secciones,
    }


def generar(sello):
    from apartados import pagina
    errores = probar()
    if errores:
        print('fuentes: el registro tiene errores:\n  ' + '\n  '.join(errores))
        return 1
    texto = pagina(construir(), sello).replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(RAIZ, ARCHIVO), 'wb').write(texto.encode('utf-8'))
    print('la base al día: %s con %d fuentes' % (ARCHIVO, len(FUENTES)))
    return 0


def main():
    if '--agenda' in sys.argv:
        a = agenda()
        os.makedirs(os.path.dirname(AGENDA), exist_ok=True)
        previo = None
        if os.path.exists(AGENDA):
            with open(AGENDA, encoding='utf-8') as f:
                previo = json.load(f)
        # Solo se reescribe si cambió algo más que la fecha: sin ruido en las semanas quietas.
        if not previo or {k: v for k, v in previo.items() if k != 'revisado'} != {k: v for k, v in a.items() if k != 'revisado'}:
            with open(AGENDA, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(a, f, ensure_ascii=False, indent=1)
                f.write('\n')
        print(reporte(a))
        return 0
    errores = probar()
    if errores:
        print('fuentes: el registro tiene errores:\n  ' + '\n  '.join(errores))
        return 1
    print('fuentes: %d fuentes en el registro, todas con su calendario, su script y su archivo' % len(FUENTES))
    return 0


if __name__ == '__main__':
    sys.exit(main())
