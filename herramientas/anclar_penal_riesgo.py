#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ancla la base del riesgo penal económico (Ronda 98B, 13-12-2026, encargo del autor).

Escribe `docs/penal/riesgo-penal-economico.json`. Cada cita se RECORTA del texto del PDF vigente de la Cámara de
Diputados guardado con su huella en `investigaciones/leyes/` (de «ini» a «fin»): ninguna se teclea. Lo que se escribe
aquí es qué artículo se ancla, su explicación en corto (nuestra) y las cantidades que `penal_riesgo.py --prueba`
comprueba después, con letra, dentro de la propia cita.

    python3 herramientas/anclar_penal_riesgo.py     # a mano; pide pdftotext (poppler)

Si una ley se reforma: se vuelve a bajar su PDF de https://www.diputados.gob.mx/LeyesBiblio/, se corre esto, se
actualiza su renglón en investigaciones/leyes/README.md y se regenera el sitio. Si un artículo cambió de forma, el
programa se detiene y dice cuál.
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiscal_2027 as fb
R = fb.RAIZ
F = {
    'CNPP': ('Código Nacional de Procedimientos Penales', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CNPP.pdf'),
    'CPF': ('Código Penal Federal', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf'),
    'CFF': ('Código Fiscal de la Federación', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CFF.pdf'),
    'LFPIORPI': ('Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPIORPI.pdf'),
    'LGRA': ('Ley General de Responsabilidades Administrativas', 'https://www.diputados.gob.mx/LeyesBiblio/pdf/LGRA.pdf'),
}
T, fuentes = {}, {}
for k, (n, u) in F.items():
    ruta = os.path.join(R, 'investigaciones', 'leyes', k + '.pdf')
    crudo = subprocess.run(['pdftotext', '-layout', ruta, '-'], capture_output=True, check=True).stdout.decode()
    ref = re.search(r'Última [Rr]eforma (?:publicada )?DOF (\d{2}-\d{2}-\d{4})', crudo).group(1)
    T[k] = fb.texto(ruta)
    fuentes[k] = {'nombre': n, 'publicacion': 'texto vigente, última reforma DOF ' + ref, 'reforma': ref, 'url': u, 'archivo': 'investigaciones/leyes/%s.pdf' % k, 'sha256': fb.sha(ruta)}

datos, mal = [], []


def d(i, pilar, f, art, concepto, ini, fin, lee='', cant=(), desde=None, nota=''):
    """La cita va de la primera aparición de «ini» (después de «desde», si se da) hasta el primer «fin» que le sigue."""
    t = T[f]
    p0 = t.find(desde) if desde else 0
    a = t.find(ini, max(p0, 0))
    b = t.find(fin, a) if a >= 0 else -1
    if p0 < 0 or a < 0 or b < 0:
        mal.append('%s: no encontré %s' % (i, 'desde' if p0 < 0 else 'ini' if a < 0 else 'fin'))
        return
    cita = t[a:b + len(fin)]
    if len(cita) > 1500 or re.search(r'(reformad|adicionad|recorrid|derogad)[oa]s? DOF|Fe de erratas', cita):
        mal.append('%s: la cita trae una anotación de reforma o es muy larga (%d): …%s' % (i, len(cita), cita[-160:]))
    x = {'id': i, 'pilar': pilar, 'fuente': f, 'articulo': art, 'concepto': concepto, 'estado': 'oficial', 'cita': cita}
    if lee:
        x['lee'] = lee
    if cant:
        x['cantidades'] = list(cant)
    if nota:
        x['nota'] = nota
    datos.append(x)


# ------------------------------------------------------------------ Pilar 1: la empresa como responsable penal
A421, A422, A11 = 'Artículo 421. Ejercicio de la acción penal', 'Artículo 422. Consecuencias jurídicas', 'Artículo 11 Bis.-'
d('pj-responsabilidad', 'empresa', 'CNPP', 'Art. 421, primer párrafo', 'Cuándo responde penalmente una persona jurídica (una empresa): delitos cometidos a su nombre, por su cuenta, en su beneficio o con sus medios, si además faltó el debido control en su organización',
  'Las personas jurídicas serán penalmente responsables, de los delitos', 'administradores de hecho o de derecho.', desde=A421)
d('pj-autonoma', 'empresa', 'CNPP', 'Art. 421, segundo párrafo', 'La acción penal contra la empresa es independiente de la que se ejerza contra las personas físicas involucradas',
  'El Ministerio Público podrá ejercer la acción penal en contra de las personas jurídicas', 'en el delito cometido.', desde=A421)
d('pj-fusion', 'empresa', 'CNPP', 'Art. 421, tercer párrafo', 'La responsabilidad penal de la empresa no se extingue si se transforma, fusiona, absorbe o escinde',
  'No se extinguirá la responsabilidad penal de las personas jurídicas cuando', 'originariamente responsable del delito.', desde=A421)
d('pj-disolucion-aparente', 'empresa', 'CNPP', 'Art. 421, cuarto párrafo', 'Tampoco se extingue con una disolución aparente, si la empresa sigue operando con los mismos clientes, proveedores o empleados',
  'La responsabilidad penal de la persona jurídica tampoco se extinguirá', 'relevante de todos ellos.', desde=A421)
d('pj-solo-catalogo', 'empresa', 'CNPP', 'Art. 421, último párrafo', 'Una empresa solo responde penalmente por los delitos de un catálogo: el federal y el de cada entidad federativa',
  'Las personas jurídicas serán penalmente responsables únicamente', 'de las entidades federativas.', desde=A421)
d('pj-sanciones', 'empresa', 'CNPP', 'Art. 422, primer párrafo, fracciones I a IV', 'Sanciones a una persona jurídica con personalidad jurídica propia: multa, decomiso, publicación de la sentencia y disolución',
  'A las personas jurídicas, con personalidad jurídica propia, se les podrá aplicar', 'IV. Disolución, o', desde=A422)
d('pj-criterio-control', 'empresa', 'CNPP', 'Art. 422, inciso a)', 'Lo primero que pesa el juez al graduar la sanción: qué tanto faltó el debido control en la organización',
  'La magnitud de la inobservancia del debido control', 'conforme a la norma;', desde=A422)
d('pj-criterio-cumplimiento', 'empresa', 'CNPP', 'Art. 422, inciso e)', 'También pesa el grado de cumplimiento de las disposiciones legales y reglamentarias',
  'El grado de sujeción y cumplimiento', 'reglamentarias, y', desde=A422)
d('pj-disolucion-pondera', 'empresa', 'CNPP', 'Art. 422, disolución', 'La disolución solo se impone si es necesaria para la seguridad pública o nacional, la economía nacional o la salud pública, o para hacer cesar la comisión de delitos',
  'Para la imposición de la sanción relativa a la disolución', 'cesar la comisión de delitos.', desde=A422)
d('pj-consecuencias', 'empresa', 'CNPP', 'Art. 422, consecuencias jurídicas, fracciones I a VI', 'Consecuencias jurídicas para personas jurídicas, con o sin personalidad jurídica propia: suspensión, clausura, prohibición de actividades, inhabilitación para contratar con el sector público, intervención judicial y amonestación pública',
  'Las personas jurídicas, con o sin personalidad jurídica propia, que hayan cometido', 'VI. Amonestación pública.', desde=A422)
d('pj-catalogo', 'empresa', 'CPF', 'Art. 11 Bis, primer párrafo', 'El catálogo federal: los delitos por los que se pueden imponer consecuencias jurídicas a una persona jurídica',
  'Para los efectos de lo previsto en el Título X, Capítulo II, del Código Nacional', 'comisión de los siguientes delitos:', desde=A11)
d('pj-cat-influencia', 'empresa', 'CPF', 'Art. 11 Bis, apartado A, fracción V', 'En el catálogo: tráfico de influencia', 'Tráfico de influencia previsto en el artículo 221;', 'artículo 221;', desde=A11)
d('pj-cat-cohecho', 'empresa', 'CPF', 'Art. 11 Bis, apartado A, fracción VI', 'En el catálogo: cohecho (quien da u ofrece) y cohecho a servidores públicos extranjeros', 'Cohecho, previsto en los artículos 222, fracción II, y 222 bis;', '222 bis;', desde=A11)
d('pj-cat-fraude', 'empresa', 'CPF', 'Art. 11 Bis, apartado A, fracción XII', 'En el catálogo: fraude, con la referencia al artículo 388', 'Fraude, previsto en el artículo 388;', 'artículo 388;', desde=A11,
  nota='La fracción nombra el artículo 388 (administración fraudulenta), no el 386, que define el fraude genérico. Se dice como está escrito, sin interpretarlo.')
d('pj-cat-lavado', 'empresa', 'CPF', 'Art. 11 Bis, apartado A, fracción XIV', 'En el catálogo: operaciones con recursos de procedencia ilícita', 'Operaciones con recursos de procedencia ilícita, previsto en el artículo 400 Bis;', '400 Bis;', desde=A11)
d('pj-cat-defraudacion', 'empresa', 'CPF', 'Art. 11 Bis, apartado B, fracción VIII', 'En el catálogo: defraudación fiscal y su equiparable', 'Defraudación Fiscal y su equiparable, previstos en los artículos 108 y 109, del Código Fiscal de la Federación;', 'Fiscal de la Federación;', desde=A11)
d('pj-cat-facturas', 'empresa', 'CPF', 'Art. 11 Bis, apartado B, fracción VIII Bis', 'En el catálogo: los comprobantes fiscales de operaciones inexistentes (artículo 113 Bis del CFF)', 'Del Código Fiscal de la Federación, el delito previsto en el artículo 113 Bis;', '113 Bis;', desde=A11)
LIM = 'se estará a los siguientes límites de punibilidad'
d('pj-lim-suspension', 'empresa', 'CPF', 'Art. 11 Bis, límites de punibilidad, inciso a)', 'Suspensión de actividades de la empresa', 'Suspensión de actividades, por un plazo', 'seis años.', desde=LIM,
  lee='de {0} meses a {1} años', cant=[6, 6])
d('pj-lim-clausura', 'empresa', 'CPF', 'Art. 11 Bis, límites de punibilidad, inciso b)', 'Clausura de locales y establecimientos', 'Clausura de locales y establecimientos, por un plazo', 'seis años.', desde=LIM,
  lee='de {0} meses a {1} años', cant=[6, 6])
d('pj-lim-prohibicion', 'empresa', 'CPF', 'Art. 11 Bis, límites de punibilidad, inciso c)', 'Prohibición de realizar las actividades en cuyo ejercicio se cometió el delito', 'Prohibición de realizar en el futuro las actividades', 'diez años.', desde=LIM,
  lee='de {0} meses a {1} años', cant=[6, 10])
d('pj-lim-inhabilitacion', 'empresa', 'CPF', 'Art. 11 Bis, límites de punibilidad, inciso d)', 'Inhabilitación para participar en contrataciones del sector público (adquisiciones y obra pública)', 'Inhabilitación temporal consistente en la suspensión de derechos', 'seis años.', desde=LIM,
  lee='de {0} meses a {1} años', cant=[6, 6])
d('pj-lim-intervencion', 'empresa', 'CPF', 'Art. 11 Bis, límites de punibilidad, inciso e)', 'Intervención judicial para salvaguardar los derechos de los trabajadores o de los acreedores', 'Intervención judicial para salvaguardar', 'seis años.', desde=LIM,
  lee='de {0} meses a {1} años', cant=[6, 6])
d('pj-atenuante', 'empresa', 'CPF', 'Art. 11 Bis, último párrafo', 'Lo que el compliance cambia: la sanción puede atenuarse si antes del hecho la empresa ya tenía un órgano de control permanente que vigilara el cumplimiento legal y sus políticas de prevención del delito, y si disminuyó el daño',
  'En todos los supuestos previstos en el artículo 422 del Código Nacional de Procedimientos Penales', 'provocado por el hecho típico.', desde=LIM, lee='hasta en una cuarta parte')

# ------------------------------------------------------------------ Pilar 2: lavado de dinero
A400 = 'Artículo 400 Bis. Se impondrá'
d('orpi-pena', 'lavado', 'CPF', 'Art. 400 Bis, primer párrafo', 'La pena por operaciones con recursos de procedencia ilícita (lavado de dinero)', 'Se impondrá de cinco a quince años de prisión', 'siguientes conductas:', desde=A400,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa', cant=[5, 15, 1000, 5000])
d('orpi-conducta-i', 'lavado', 'CPF', 'Art. 400 Bis, fracción I', 'Primera conducta: mover, guardar, invertir o transferir recursos sabiendo que son producto de una actividad ilícita', 'Adquiera, enajene, administre, custodie', 'actividad ilícita, o', desde=A400)
d('orpi-conducta-ii', 'lavado', 'CPF', 'Art. 400 Bis, fracción II', 'Segunda conducta: ocultar o encubrir el origen, el destino o la propiedad de esos recursos', 'Oculte, encubra o pretenda ocultar', 'producto de una actividad ilícita.', desde=A400)
d('orpi-producto', 'lavado', 'CPF', 'Art. 400 Bis, segundo párrafo', 'Qué se entiende por producto de una actividad ilícita: indicios fundados o certeza de que viene de un delito y no se pueda acreditar su legítima procedencia',
  'Para efectos de este Capítulo, se entenderá que son producto', 'legítima procedencia.', desde=A400)
d('orpi-denuncia', 'lavado', 'CPF', 'Art. 400 Bis, tercer párrafo', 'Si se usó el sistema financiero, para ejercer la acción penal hace falta la denuncia de la Secretaría de Hacienda',
  'En caso de conductas previstas en este Capítulo, en las que se utilicen', 'víctima u ofendida.', desde=A400)
A62 = 'Artículo 62. Se sancionará'
d('pld-delito-62', 'lavado', 'LFPIORPI', 'Art. 62, primer párrafo', 'Delito de la ley antilavado: dar información falsa para un Aviso, alterarla o volverla ilegible', 'Se sancionará con prisión de dos a ocho años', 'a quien:', desde=A62,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa', cant=[2, 8, 500, 2000])
d('pld-delito-62-i', 'lavado', 'LFPIORPI', 'Art. 62, fracción I', 'Proporcionar datos, documentos o imágenes falsos a quien debe presentar un Aviso', 'Proporcione a quienes deban dar Avisos', 'deban presentarse;', desde=A62)
d('pld-delito-62-ii', 'lavado', 'LFPIORPI', 'Art. 62, fracción II', 'Modificar o alterar la información destinada a un Aviso o a un requerimiento', 'Modifique o altere información', 'avisos presentados, o', desde=A62)
d('pld-delito-62-culposa', 'lavado', 'LFPIORPI', 'Art. 62, último párrafo', 'La comisión culposa de estos delitos no se sanciona si medió un error vencible y se corrigió espontáneamente antes de que la autoridad lo conociera',
  'La comisión culposa de estos delitos, cuando medie', 'no será sancionada.', desde=A62)
d('pld-delito-63', 'lavado', 'LFPIORPI', 'Art. 63, primer párrafo', 'Delito de la ley antilavado: revelar o divulgar sin autorización información que vincule a alguien con un Aviso',
  'Se sancionará con prisión de cuatro a diez años', 'conforme al Código Penal Federal:', desde='Artículo 63. Se sancionará',
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa', cant=[4, 10, 500, 2000])
d('pld-delito-63-ii', 'lavado', 'LFPIORPI', 'Art. 63, fracción II', 'Quién comete el delito de divulgación: quien, sin autorización, revele que una persona está vinculada con un Aviso o un requerimiento, exista o no el Aviso',
  'A quien, sin contar con autorización de la autoridad competente, revele o divulgue', 'independientemente de que el Aviso exista o no.', desde='Artículo 63. Se sancionará')
d('pld-delito-64', 'lavado', 'LFPIORPI', 'Art. 64, primer párrafo', 'Las penas se duplican si quien comete el delito es, o fue en los dos años anteriores, servidor público encargado de prevenir, detectar, investigar o juzgar delitos',
  'Las penas previstas en los artículos 62 y 63, fracción II, de esta Ley se duplicarán', 'investigar o juzgar delitos.')
d('pld-delito-65', 'lavado', 'LFPIORPI', 'Art. 65, primer párrafo', 'Contra el personal de las instituciones financieras solo se procede con denuncia previa de la Secretaría de Hacienda',
  'Se requiere de la denuncia previa de la Secretaría para proceder penalmente', 'artículos 62 y 63 de esta Ley.')

# ------------------------------------------------------------------ Pilar 3: facturas falsas y delitos fiscales
A113 = 'Artículo 113 Bis.- Se impondrá'
d('efos-pena', 'fiscal', 'CFF', 'Art. 113 Bis, primer párrafo', 'La pena por expedir, enajenar, comprar o adquirir comprobantes fiscales de operaciones inexistentes, falsas o de actos jurídicos simulados',
  'Se impondrá sanción de dos a nueve años de prisión', 'actos jurídicos simulados.', desde=A113, lee='de {0} a {1} años de prisión', cant=[2, 9])
d('efos-falsos', 'fiscal', 'CFF', 'Art. 113 Bis, segundo párrafo', 'La misma pena para quien expida, venda, compre, adquiera o dé efectos fiscales a comprobantes fiscales falsos',
  'Se impondrá la sanción descrita en el párrafo que antecede', 'comprobantes fiscales falsos.', desde=A113)
d('efos-independiente', 'fiscal', 'CFF', 'Art. 113 Bis, tercer párrafo', 'El delito se persigue sin esperar al procedimiento administrativo (como el del artículo 69-B)',
  'Este delito se investigará y perseguirá independientemente', 'se haya iniciado.', desde=A113)
d('efos-plataformas', 'fiscal', 'CFF', 'Art. 113 Bis, plataformas digitales', 'Las mismas penas para las plataformas digitales, y sus titulares, que permitan anuncios de compraventa de comprobantes de operaciones inexistentes o falsos',
  'Se sancionará con las mismas penas, a las plataformas de servicios digitales', 'los citados anuncios.', desde=A113)
d('efos-querella', 'fiscal', 'CFF', 'Art. 113 Bis, querella', 'Para proceder penalmente hace falta la querella de la Secretaría de Hacienda',
  'Se requerirá querella por parte de la Secretaría de Hacienda y Crédito Público, para proceder penalmente por este delito.', 'por este delito.', desde=A113)
d('efos-simultaneo', 'fiscal', 'CFF', 'Art. 113 Bis, último párrafo', 'Este delito y el de lavado de dinero (artículo 400 Bis del Código Penal Federal) se pueden perseguir al mismo tiempo',
  'El delito previsto en este artículo, así como el dispuesto en el artículo 400 Bis', 'perseguir simultáneamente.', desde=A113)
A108 = 'Artículo 108.- Comete el delito de defraudación fiscal'
d('defraudacion-que-es', 'fiscal', 'CFF', 'Art. 108, primer párrafo', 'Qué es la defraudación fiscal: omitir el pago de una contribución, u obtener un beneficio indebido, con engaños o aprovechando errores',
  'Comete el delito de defraudación fiscal quien', 'perjuicio del fisco federal.', desde=A108)
d('defraudacion-lavado', 'fiscal', 'CFF', 'Art. 108, tercer párrafo', 'La defraudación fiscal y el lavado de dinero se pueden perseguir al mismo tiempo',
  'El delito de defraudación fiscal y el delito previsto en el artículo 400 Bis', 'recursos de procedencia ilícita.', desde=A108)
d('defraudacion-pena-i', 'fiscal', 'CFF', 'Art. 108, fracción I', 'Pena de la defraudación fiscal, primer escalón', 'Con prisión de tres meses a dos años, cuando el monto', '$2,531,920.00.', desde=A108,
  lee='de {0} meses a {1} años de prisión, si lo defraudado no pasa de ${2}', cant=[3, 2, '2,531,920.00'])
d('defraudacion-pena-ii', 'fiscal', 'CFF', 'Art. 108, fracción II', 'Pena de la defraudación fiscal, segundo escalón', 'Con prisión de dos años a cinco años cuando el monto', '$3,797,870.00.', desde=A108,
  lee='de {0} a {1} años de prisión, si lo defraudado pasa de ${2} pero no de ${3}', cant=[2, 5, '2,531,920.00', '3,797,870.00'])
d('defraudacion-pena-iii', 'fiscal', 'CFF', 'Art. 108, fracción III', 'Pena de la defraudación fiscal, tercer escalón', 'Con prisión de tres años a nueve años cuando el monto', '$3,797,870.00.', desde=A108,
  lee='de {0} a {1} años de prisión, si lo defraudado es mayor de ${2}', cant=[3, 9, '3,797,870.00'])
d('defraudacion-indeterminada', 'fiscal', 'CFF', 'Art. 108, cuantía indeterminada', 'Si no se puede determinar cuánto se defraudó', 'Cuando no se pueda determinar la cuantía', 'años de prisión.', desde=A108,
  lee='de {0} meses a {1} años de prisión', cant=[3, 6])
d('defraudacion-restitucion', 'fiscal', 'CFF', 'Art. 108, restitución', 'Si lo defraudado se restituye de inmediato y en una sola exhibición, la pena puede atenuarse', 'Si el monto de lo defraudado es restituido', 'por ciento.', desde=A108,
  lee='hasta en un {0} %', cant=[50])
d('defraudacion-calificada', 'fiscal', 'CFF', 'Art. 108, delitos calificados', 'Cuando la defraudación es calificada, la pena aumenta', 'Cuando los delitos sean calificados, la pena', 'en una mitad.', desde=A108, lee='en una mitad')
d('defraudacion-cal-falsos', 'fiscal', 'CFF', 'Art. 108, inciso a)', 'Es calificada, entre otros casos, por usar documentos falsos', 'El delito de defraudación fiscal y los previstos en el artículo 109 de este Código, serán calificados', 'Usar documentos falsos.', desde=A108)
d('defraudacion-cal-contabilidad', 'fiscal', 'CFF', 'Art. 108, inciso d)', 'Es calificada por no llevar la contabilidad a que se está obligado o asentar datos falsos en ella', 'No llevar los sistemas o registros contables', 'sistemas o registros.', desde=A108)
d('defraudacion-cal-corrupcion', 'fiscal', 'CFF', 'Art. 108, inciso k)', 'Es calificada por deducir o acreditar erogaciones hechas en violación de la legislación anticorrupción, como dar dinero a servidores públicos',
  'Deducir, acreditar, aplicar cualquier estímulo o beneficio fiscal', 'contravención a las disposiciones legales.', desde=A108)
d('defraudacion-espontaneo', 'fiscal', 'CFF', 'Art. 108, pago espontáneo', 'No se formula querella si lo omitido se paga espontáneamente, con recargos y actualización, antes de que la autoridad lo descubra o lo requiera',
  'No se formulará querella si quien hubiere omitido', 'disposiciones fiscales.', desde=A108)
A109 = 'Artículo 109.- Será sancionado'
d('equiparable-que-es', 'fiscal', 'CFF', 'Art. 109, primer párrafo y fracción I', 'La defraudación fiscal equiparable: las mismas penas para quien declare deducciones falsas o ingresos menores a los reales',
  'Será sancionado con las mismas penas del delito de defraudación fiscal, quien:', 'determinados conforme a las leyes.', desde=A109)
d('equiparable-simulacion', 'fiscal', 'CFF', 'Art. 109, fracción IV', 'También quien simule actos o contratos y obtenga un beneficio indebido en perjuicio del fisco', 'Simule uno o más actos o contratos', 'fisco federal.', desde=A109)
d('equiparable-retenciones', 'fiscal', 'CFF', 'Art. 109, fracción II', 'Y quien no entere, dentro del plazo, las contribuciones que retuvo o recaudó', 'Omita enterar a las autoridades fiscales', 'retenido o recaudado.', desde=A109)

# ------------------------------------------------------------------ Pilar 4: fraude patrimonial
d('fraude-administracion', 'fraude', 'CPF', 'Art. 388', 'Administración fraudulenta: quien administra o cuida bienes ajenos y perjudica a su titular alterando cuentas, inventando operaciones o gastos, u ocultando valores',
  'Al que por cualquier motivo teniendo a su cargo la administración o el cuidado de bienes ajenos', 'previstas para el delito de fraude.', desde='Artículo 388.- Al que')

# ------------------------------------------------------------------ Pilar 5: corrupción y contratos públicos
A222, A223, A214 = 'Artículo 222. Cometen el delito de cohecho:', 'Artículo 223.- Comete el delito de peculado:', 'Artículo 214.- Comete el delito de ejercicio ilícito'
d('cohecho-particular', 'corrupcion', 'CPF', 'Art. 222, fracción II', 'Cohecho de quien da: el que dé, prometa o entregue cualquier beneficio a un servidor público para que haga u omita un acto de sus funciones',
  'El que dé, prometa o entregue cualquier beneficio', 'cargo o comisión, y', desde=A222)
d('cohecho-pena-menor', 'corrupcion', 'CPF', 'Art. 222, sanciones, primer supuesto', 'Pena del cohecho cuando la dádiva no pasa del límite o no es valuable',
  'Cuando la cantidad o el valor de la dádiva, de los bienes o la promesa no exceda', 'treinta a cien días multa.', desde=A222,
  lee='de {0} meses a {1} años de prisión y de {2} a {3} días multa, si la dádiva no pasa de {4} veces el valor diario de la UMA o no es valuable', cant=[3, 2, 30, 100, 500])
d('cohecho-pena-mayor', 'corrupcion', 'CPF', 'Art. 222, sanciones, segundo supuesto', 'Pena del cohecho cuando la dádiva pasa de ese límite',
  'Cuando la cantidad o el valor de la dádiva, los bienes, promesa o prestación exceda', 'ciento cincuenta días multa.', desde=A222,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa, si la dádiva pasa de {4} veces el valor diario de la UMA', cant=[2, 14, 100, 150, 500])
d('cohecho-no-devuelve', 'corrupcion', 'CPF', 'Art. 222, último párrafo', 'El dinero o las dádivas entregadas no se devuelven: se aplican en beneficio del Estado',
  'En ningún caso se devolverá a los responsables del delito de cohecho', 'beneficio del Estado.', desde=A222)
d('cohecho-extranjero', 'corrupcion', 'CPF', 'Art. 222 bis, primer párrafo', 'Cohecho a servidores públicos extranjeros: las mismas penas para quien ofrezca o dé dinero o dádivas para obtener o retener ventajas indebidas en transacciones comerciales internacionales',
  'Se impondrán las penas previstas en el artículo anterior al que con el propósito de obtener o retener', 'en bienes o servicios:', desde='Artículo 222 bis.-')
d('peculado-servidor', 'corrupcion', 'CPF', 'Art. 223, fracción I', 'Peculado: el servidor público que distrae de su objeto dinero, valores o bienes que recibió por razón de su cargo',
  'Todo servidor público que para su beneficio o el de una tercera persona', 'o por otra causa;', desde=A223)
d('peculado-particular', 'corrupcion', 'CPF', 'Art. 223, fracción IV', 'Peculado de un particular: quien, sin ser servidor público federal, está obligado a custodiar, administrar o aplicar recursos públicos federales y los distrae o les da otro destino',
  'Cualquier persona que sin tener el carácter de servidor público federal', 'a la que se les destinó.', desde=A223)
d('peculado-pena-menor', 'corrupcion', 'CPF', 'Art. 223, sanciones, primer supuesto', 'Pena del peculado cuando lo distraído no pasa del límite o no es valuable',
  'Cuando el monto de lo distraído o de los fondos utilizados indebidamente no exceda', 'treinta a cien días multa.', desde=A223,
  lee='de {0} meses a {1} años de prisión y de {2} a {3} días multa, si lo distraído no pasa de {4} veces el valor diario de la UMA o no es valuable', cant=[3, 2, 30, 100, 500])
d('peculado-pena-mayor', 'corrupcion', 'CPF', 'Art. 223, sanciones, segundo supuesto', 'Pena del peculado cuando lo distraído pasa de ese límite',
  'Cuando el monto de lo distraído o de los fondos utilizados indebidamente exceda', 'ciento cincuenta días multa.', desde=A223,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa, si lo distraído pasa de {4} veces el valor diario de la UMA', cant=[2, 14, 100, 150, 500])
d('ejercicio-ilicito-que-es', 'corrupcion', 'CPF', 'Art. 214, fracción III', 'Ejercicio ilícito de servicio público: entre otros casos, el servidor público que sabe que puede resultar gravemente afectado el patrimonio de un ente público y no lo informa por escrito ni lo evita',
  'Teniendo conocimiento por razón de su empleo, cargo o comisión de que pueden resultar', 'dentro de sus facultades.', desde=A214)
d('ejercicio-ilicito-documentos', 'corrupcion', 'CPF', 'Art. 214, fracción IV', 'También el servidor público que sustrae, destruye, oculta o inutiliza ilícitamente información o documentación bajo su custodia',
  'Por sí o por interpósita persona, sustraiga, destruya, oculte', 'empleo, cargo o comisión.', desde=A214)
d('ejercicio-ilicito-pena-i', 'corrupcion', 'CPF', 'Art. 214, sanciones, fracciones I y II', 'Pena del ejercicio ilícito de servicio público, fracciones I y II', 'Al que cometa alguno de los delitos a que se refieren las fracciones I y II de este artículo', 'cien días multa.', desde=A214,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa', cant=[1, 3, 30, 100])
d('ejercicio-ilicito-pena-iii', 'corrupcion', 'CPF', 'Art. 214, sanciones, fracciones III a VI', 'Pena del ejercicio ilícito de servicio público, fracciones III a VI', 'Al infractor de las fracciones III, IV, V y VI se le impondrán', 'ciento cincuenta días multa.', desde=A214,
  lee='de {0} a {1} años de prisión y de {2} a {3} días multa', cant=[2, 7, 30, 150])
d('lgra-moral', 'corrupcion', 'LGRA', 'Art. 24', 'Una persona moral responde por las faltas administrativas graves de las personas físicas que actúan a su nombre y buscan un beneficio para ella',
  'Las personas morales serán sancionadas en los términos de esta Ley cuando', 'para dicha persona moral.', desde='Artículo 24. Las personas morales')
d('lgra-integridad', 'corrupcion', 'LGRA', 'Art. 25, primer párrafo', 'Lo que el compliance cambia en lo administrativo: al determinar la responsabilidad de la persona moral se valora si tiene una política de integridad',
  'En la determinación de la responsabilidad de las personas morales a que se refiere', 'los siguientes elementos:', desde='Artículo 25. En la determinación')
d('lgra-integridad-control', 'corrupcion', 'LGRA', 'Art. 25, fracciones II a IV', 'Elementos de la política de integridad: código de conducta, sistemas de control, vigilancia y auditoría, y sistemas de denuncia',
  'Un código de conducta debidamente publicado', 'a la legislación mexicana;', desde='Artículo 25. En la determinación')
d('lgra-soborno', 'corrupcion', 'LGRA', 'Art. 66', 'Soborno: el particular que promete, ofrece o entrega un beneficio indebido a un servidor público, aunque no se acepte ni se obtenga el resultado',
  'Incurrirá en soborno el particular que prometa, ofrezca o entregue', 'del resultado obtenido.', desde='Artículo 66. Incurrirá en soborno')
d('lgra-participacion-ilicita', 'corrupcion', 'LGRA', 'Art. 67, primer párrafo', 'Participación ilícita: participar en procedimientos administrativos estando impedido o inhabilitado',
  'Incurrirá en participación ilícita en procedimientos administrativos el particular', 'inhabilitado para ello.', desde='Artículo 67. Incurrirá')
d('lgra-influencias', 'corrupcion', 'LGRA', 'Art. 68', 'Tráfico de influencias: usar influencia, poder económico o político sobre un servidor público para obtener un beneficio o ventaja',
  'Incurrirá en tráfico de influencias para inducir a la autoridad el particular', 'o del resultado obtenido.', desde='Artículo 68. Incurrirá')
d('lgra-informacion-falsa', 'corrupcion', 'LGRA', 'Art. 69, primer párrafo', 'Utilización de información falsa: presentar documentos falsos o alterados, o simular requisitos, para lograr una autorización, un beneficio o una ventaja',
  'Será responsable de utilización de información falsa el particular', 'perjudicar a persona alguna.', desde='Artículo 69. Será responsable')
d('lgra-colusion', 'corrupcion', 'LGRA', 'Art. 70, primer párrafo', 'Colusión: ponerse de acuerdo con otros particulares para obtener un beneficio o ventaja indebidos en contrataciones públicas federales, locales o municipales',
  'Incurrirá en colusión el particular que ejecute', 'federal, local o municipal.', desde='Artículo 70. Incurrirá en colusión')
d('lgra-colusion-competidores', 'corrupcion', 'LGRA', 'Art. 70, segundo párrafo', 'También es colusión el acuerdo entre competidores para obtener un beneficio indebido u ocasionar un daño a la Hacienda Pública',
  'También se considerará colusión cuando los particulares acuerden', 'patrimonio de los entes públicos.', desde='Artículo 70. Incurrirá en colusión')
d('lgra-uso-indebido', 'corrupcion', 'LGRA', 'Art. 71, primer párrafo', 'Uso indebido de recursos públicos: el particular que se apropia, usa indebidamente o desvía recursos públicos que maneja, recibe o administra',
  'Será responsable por el uso indebido de recursos públicos el particular', 'acceso a estos recursos.', desde='Artículo 71. Será responsable')
d('lgra-exservidores', 'corrupcion', 'LGRA', 'Art. 72', 'Contratación indebida de ex servidores públicos que traen información privilegiada de su cargo',
  'Será responsable de contratación indebida de ex Servidores Públicos el particular', 'frente a sus competidores.', desde='Artículo 72. Será responsable')
A81, PM = 'Artículo 81. Las sanciones administrativas', 'Tratándose de personas morales:'
d('lgra-sancion-pf-economica', 'corrupcion', 'LGRA', 'Art. 81, fracción I, inciso a)', 'Sanción económica a una persona física por una falta grave de particulares',
  'Sanción económica que podrá alcanzar hasta dos tantos de los beneficios obtenidos o, en caso de no haberlos obtenido', 'Unidad de Medida y Actualización;', desde=A81,
  lee='hasta dos tantos de los beneficios obtenidos o, si no los hubo, de {0} a {1} veces el valor diario de la UMA', cant=[100, 150000])
d('lgra-sancion-pf-inhabilitacion', 'corrupcion', 'LGRA', 'Art. 81, fracción I, inciso b)', 'Inhabilitación de una persona física para participar en adquisiciones, arrendamientos, servicios u obras públicas',
  'Inhabilitación temporal para participar en adquisiciones, arrendamientos, servicios u obras públicas, según corresponda', 'ocho años;', desde=A81,
  lee='de {0} meses a {1} años', cant=[3, 8])
d('lgra-sancion-pm-economica', 'corrupcion', 'LGRA', 'Art. 81, fracción II, inciso a)', 'Sanción económica a una persona moral por una falta grave de particulares',
  'Sanción económica que podrá alcanzar hasta dos tantos de los beneficios obtenidos, en caso de no haberlos obtenido', 'Unidad de Medida y Actualización;', desde=PM,
  lee='hasta dos tantos de los beneficios obtenidos o, si no los hubo, de {0} a {1} veces el valor diario de la UMA', cant=[1000, 1500000])
d('lgra-sancion-pm-inhabilitacion', 'corrupcion', 'LGRA', 'Art. 81, fracción II, inciso b)', 'Inhabilitación de una persona moral para participar en adquisiciones, arrendamientos, servicios u obras públicas',
  'Inhabilitación temporal para participar en adquisiciones, arrendamientos, servicios u obras públicas, por un periodo', 'diez años;', desde=PM,
  lee='de {0} meses a {1} años', cant=[3, 10])
d('lgra-sancion-pm-suspension', 'corrupcion', 'LGRA', 'Art. 81, fracción II, inciso c)', 'Suspensión de actividades de la persona moral',
  'La suspensión de actividades, por un periodo que no será menor de tres meses', 'previstas en esta Ley;', desde=PM, lee='de {0} meses a {1} años', cant=[3, 3])
d('lgra-sancion-pm-disolucion', 'corrupcion', 'LGRA', 'Art. 81, fracción II, incisos c) y d), condición', 'La suspensión y la disolución de la sociedad solo proceden si obtuvo un beneficio económico y participaron sus órganos de administración, de vigilancia o sus socios, o si se usa de manera sistemática para faltas graves',
  'Las sanciones previstas en los incisos c) y d) de esta fracción, sólo serán procedentes', 'faltas administrativas graves.', desde=PM)
d('lgra-atenuante', 'corrupcion', 'LGRA', 'Art. 81, atenuante', 'Atenúa la sanción de la persona moral que sus órganos o socios denuncien o colaboren con la investigación y resarzan los daños',
  'Se considerará como atenuante en la imposición de sanciones a personas morales', 'se hubieren causado.', desde=PM)
d('lgra-agravante', 'corrupcion', 'LGRA', 'Art. 81, agravante', 'La agrava que sus órganos o socios conozcan presuntos actos de corrupción de su gente y no los denuncien',
  'Se considera como agravante para la imposición de sanciones a las personas morales', 'no los denuncien.', desde=PM)

pendientes = [
    {'id': 'codigos-estatales', 'estado': 'pendiente', 'concepto': 'El catálogo de delitos de las personas jurídicas en los códigos penales de las 32 entidades federativas',
     'motivo': 'El artículo 421 del Código Nacional de Procedimientos Penales remite también al catálogo de cada entidad federativa. Esos 32 códigos existen y son públicos, pero la plataforma todavía no los coteja uno por uno: aquí solo está el catálogo federal.',
     'quien': 'Auditavisión', 'url': 'https://www.diputados.gob.mx/LeyesBiblio/gobiernos.htm'},
    {'id': 'fraude-penas', 'estado': 'pendiente', 'concepto': 'Las penas del fraude (artículo 386 del Código Penal Federal) expresadas en pesos de hoy',
     'motivo': 'El artículo 386 escribe sus escalones en «veces el salario». La plataforma ancla solo la definición del delito y no pasa esas penas a pesos ni a UMA mientras no coteje el criterio oficial de conversión.',
     'quien': 'Auditavisión', 'url': 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf'},
    {'id': 'sentencias-personas-juridicas', 'estado': 'pendiente', 'concepto': 'Cuántas personas jurídicas han sido vinculadas a proceso o sentenciadas en México',
     'motivo': 'La plataforma no ha integrado una estadística oficial de procesos penales contra personas jurídicas. Mientras no se coteje un documento que la publique, no se afirma ningún número.',
     'quien': 'Auditavisión', 'url': 'https://www.inegi.org.mx/programas/cnijf/2025/'},
]
if mal:
    print('\n'.join(mal))
    sys.exit(1)
for x in datos:   # la cita está, palabra por palabra, en el texto del PDF
    assert fb.norma(x['cita']) in T[x['fuente']], x['id']
assert len({x['id'] for x in datos}) == len(datos)
sal = os.path.join(R, 'docs', 'penal', 'riesgo-penal-economico.json')
os.makedirs(os.path.dirname(sal), exist_ok=True)
json.dump({'nota': 'Base del riesgo penal económico (Ronda 98B). Cada dato lleva la cita textual de su artículo, recortada del texto vigente de la Cámara de Diputados guardado con su huella; herramientas/penal_riesgo.py --prueba la vuelve a buscar palabra por palabra y comprueba que cada cantidad esté escrita con letra en su cita.',
           'corte': '2026-12-13', 'fuentes': fuentes, 'datos': datos, 'pendientes': pendientes}, open(sal, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(sal, 'a').write('\n')
print(len(datos), 'datos')
for x in datos:
    print('-', x['id'], '|', x['articulo'], '|', len(x['cita']), '|', x['cita'][:70], '…', x['cita'][-50:])
