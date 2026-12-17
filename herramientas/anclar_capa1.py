#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ancla la Capa 1 de leyes y reglamentos federales (Ronda 99I, 16-12-2026, encargo del autor).

Escribe `docs/leyes/capa1-federal.json`. Cada documento es el PDF vigente de la Cámara de Diputados guardado con su
huella en `investigaciones/leyes/`; su fecha de publicación y su última reforma se LEEN de su primera página, y cada
cita se RECORTA de su texto (de «ini» a «fin»): ninguna se teclea. Lo que se escribe aquí es qué artículo se ancla, a
qué dimensión del Planisferio pertenece y su explicación en corto (nuestra).

    python3 herramientas/anclar_capa1.py     # a mano; pide pdftotext (poppler)

Si una ley se reforma: se vuelve a bajar su PDF de https://www.diputados.gob.mx/LeyesBiblio/, se corre esto, se
actualiza su renglón en investigaciones/leyes/README.md y en leyes_niveles.FEDERALES, y se regenera el sitio. Si un
artículo cambió de forma, el programa se detiene y dice cuál.
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiscal_2027 as fb
R = fb.RAIZ
LB = 'https://www.diputados.gob.mx/LeyesBiblio/'
# siglas: (archivo local, nombre, ruta en LeyesBiblio, dimensión del Planisferio, tipo)
F = {
    'CPEUM': ('CPEUM.pdf', 'Constitución Política de los Estados Unidos Mexicanos', 'pdf/CPEUM.pdf', None, 'constitucion'),
    'LGEEPA': ('LGEEPA.pdf', 'Ley General del Equilibrio Ecológico y la Protección al Ambiente', 'pdf/LGEEPA.pdf', 'ambiental', 'ley'),
    'RLGEEPA-EIA': ('RLGEEPA_MIA.pdf', 'Reglamento de la Ley General del Equilibrio Ecológico y la Protección al Ambiente en Materia de Evaluación del Impacto Ambiental',
                    'regley/Reg_LGEEPA_MEIA_311014.pdf', 'ambiental', 'reglamento'),
    'LGDFS': ('LGDFS.pdf', 'Ley General de Desarrollo Forestal Sustentable', 'pdf/LGDFS.pdf', 'ambiental', 'ley'),
    'LGVS': ('LGVS.pdf', 'Ley General de Vida Silvestre', 'pdf/LGVS.pdf', 'ambiental', 'ley'),
    'LGIPE': ('LGIPE.pdf', 'Ley General de Instituciones y Procedimientos Electorales', 'pdf/LGIPE.pdf', 'electoral', 'ley'),
    'LGPP': ('LGPP.pdf', 'Ley General de Partidos Políticos', 'pdf/LGPP.pdf', 'electoral', 'ley'),
    'LGSMIME': ('LGSMIME.pdf', 'Ley General del Sistema de Medios de Impugnación en Materia Electoral', 'pdf/LGSMIME.pdf', 'electoral', 'ley'),
    'LFT': ('LFT.pdf', 'Ley Federal del Trabajo', 'pdf/LFT.pdf', 'vivienda', 'ley'),
    'LINFONAVIT': ('LIFNVT.pdf', 'Ley del Instituto del Fondo Nacional de la Vivienda para los Trabajadores', 'pdf/LIFNVT.pdf', 'vivienda', 'ley'),
    'LViv': ('LViv.pdf', 'Ley de Vivienda', 'pdf/LViv.pdf', 'vivienda', 'ley'),
    'LGAHOTDU': ('LGAHOTDU.pdf', 'Ley General de Asentamientos Humanos, Ordenamiento Territorial y Desarrollo Urbano', 'pdf/LGAHOTDU.pdf', 'vivienda', 'ley'),
    'RCFF': ('RCFF.pdf', 'Reglamento del Código Fiscal de la Federación', 'regley/Reg_CFF.pdf', 'financiera', 'reglamento'),
    'RLISR': ('RLISR.pdf', 'Reglamento de la Ley del Impuesto sobre la Renta', 'regley/Reg_LISR_060516.pdf', 'financiera', 'reglamento'),
    'RLFPIORPI': ('RLFPIORPI.pdf', 'Reglamento de la Ley Federal para la Prevención e Identificación de Operaciones con Recursos de Procedencia Ilícita',
                  'regley/Reg_LFPIORPI.pdf', 'penal', 'reglamento'),
}
MES = {m: i + 1 for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split())}
T, fuentes, mal = {}, {}, []
for k, (arch, n, ruta_lb, dim, tipo) in F.items():
    ruta = os.path.join(R, 'investigaciones', 'leyes', arch)
    cab = re.sub(r'\s+', ' ', subprocess.run(['pdftotext', '-layout', '-l', '2', ruta, '-'], capture_output=True, check=True).stdout.decode())
    m = re.search(r'publicad[oa] en el Diario Oficial de la Federación el (\d+)º? de (\w+) de (\d{4})', cab)
    r = re.search(r'Última [Rr]eforma (?:publicada )?DOF (\d{2}-\d{2}-\d{4})', cab)
    if not m or m.group(2) not in MES:
        mal.append('%s: su primera página no dice cuándo se publicó' % k)
        continue
    pub = '%02d-%02d-%s' % (int(m.group(1)), MES[m.group(2)], m.group(3))
    ref = r.group(1) if r else None
    T[k] = fb.texto(ruta)
    fuentes[k] = {'nombre': n, 'tipo': tipo, 'dim': dim, 'publicada': pub, 'reforma': ref,
                  'publicacion': 'texto vigente, ' + ('última reforma DOF ' + ref if ref else 'sin reforma desde su publicación (DOF %s)' % pub),
                  'url': LB + ruta_lb, 'archivo': 'investigaciones/leyes/' + arch, 'sha256': fb.sha(ruta)}

datos = []


def d(i, dim, f, art, concepto, ini, fin, desde=None):
    """La cita va de la primera aparición de «ini» (después de «desde», si se da) hasta el primer «fin» que le sigue."""
    if f not in T:
        return
    t = T[f]
    p0 = t.find(desde) if desde else 0
    a = t.find(ini, max(p0, 0))
    b = t.find(fin, a) if a >= 0 else -1
    if p0 < 0 or a < 0 or b < 0:
        mal.append('%s: no encontré %s' % (i, 'desde' if p0 < 0 else 'ini' if a < 0 else 'fin'))
        return
    cita = t[a:b + len(fin)]
    if len(cita) > 1200 or re.search(r'(reformad|adicionad|recorrid|derogad)[oa]s? DOF|Fe de erratas|\[', cita):
        mal.append('%s: la cita trae una anotación de reforma, un corchete o es muy larga (%d): …%s' % (i, len(cita), cita[-160:]))
    datos.append({'id': i, 'dim': dim, 'fuente': f, 'articulo': art, 'concepto': concepto, 'estado': 'oficial', 'cita': cita})


# ------------------------------------------------------------------ Eje rector: el derecho ambiental
d('cpeum-ambiente-sano', 'ambiental', 'CPEUM', 'Art. 4 (4o. en el texto)',
  'El derecho de toda persona a un medio ambiente sano, y la responsabilidad de quien lo daña',
  'Toda persona tiene derecho a un medio ambiente sano', 'en términos de lo dispuesto por la ley.')
d('lgeepa-quien-afecta', 'ambiental', 'LGEEPA', 'Art. 15, fracción IV',
  'Quien afecta el ambiente con una obra o actividad debe prevenir, minimizar o reparar el daño y asumir su costo',
  'Quien realice obras o actividades que afecten o puedan afectar el ambiente', 'que dicha afectación implique.')
d('lgeepa-impacto-ambiental', 'ambiental', 'LGEEPA', 'Art. 28, primer párrafo',
  'Qué es la evaluación del impacto ambiental y que ciertas obras necesitan antes la autorización de la Secretaría',
  'La evaluación del impacto ambiental es el procedimiento', 'impacto ambiental de la Secretaría:')
d('rmia-autorizacion-previa', 'ambiental', 'RLGEEPA-EIA', 'Art. 5 (5o. en el texto), encabezado',
  'Las obras y actividades de su lista necesitan la autorización de impacto ambiental antes de empezar',
  'Quienes pretendan llevar a cabo alguna de las siguientes obras o actividades', 'en materia de impacto ambiental:', desde='Artículo 5o.-')
d('rmia-manifestacion', 'ambiental', 'RLGEEPA-EIA', 'Art. 9 (9o. en el texto), primer párrafo',
  'Quien promueve la obra presenta una manifestación de impacto ambiental (MIA) para que la Secretaría la evalúe',
  'Los promoventes deberán presentar ante la Secretaría una manifestación de impacto ambiental', 'se solicita autorización.')
d('lgdfs-cambio-uso-suelo', 'ambiental', 'LGDFS', 'Art. 93, primer párrafo',
  'El cambio de uso de suelo en terrenos forestales solo se autoriza por excepción y con estudios técnicos',
  'La Secretaría solo podrá autorizar el cambio de uso de suelo en terrenos forestales por excepción', 'remoción de la vegetación forestal.')
d('lgvs-deber-conservar', 'ambiental', 'LGVS', 'Art. 4 (4o. en el texto), primer párrafo',
  'Conservar la vida silvestre es deber de todos; se prohíbe destruirla, dañarla o perturbarla',
  'Es deber de todos los habitantes del país conservar la vida silvestre', 'intereses de la Nación.')

# ------------------------------------------------------------------ Electoral
d('cpeum-funcion-electoral', 'electoral', 'CPEUM', 'Art. 41, fracción V, primer párrafo',
  'Organizar las elecciones es función del Estado: la hacen el INE y los organismos públicos locales',
  'La organización de las elecciones es una función estatal', 'establece esta Constitución.')
d('lgipe-jornada', 'electoral', 'LGIPE', 'Art. 22, párrafo 1',
  'Las elecciones ordinarias son el primer domingo de junio del año que corresponda',
  'Las elecciones ordinarias deberán celebrarse el primer domingo de junio', 'Presidente de los Estados Unidos Mexicanos, cada seis años.')
d('lgipe-organismos-locales', 'electoral', 'LGIPE', 'Art. 98, párrafo 1',
  'Los organismos públicos locales electorales (OPLE): autónomos, con patrimonio propio y con sus principios rectores',
  'Los Organismos Públicos Locales están dotados de personalidad jurídica', 'máxima publicidad y objetividad.')
d('lgipe-campanas-intermedia', 'electoral', 'LGIPE', 'Art. 251, párrafo 2',
  'Cuando solo se renueva la Cámara de Diputados, las campañas duran sesenta días',
  'Las campañas electorales para diputados, en el año en que solamente se renueve la Cámara respectiva', 'sesenta días.')
d('lgpp-financiamiento-publico', 'electoral', 'LGPP', 'Art. 50',
  'Los partidos tienen derecho a financiamiento público, que debe prevalecer sobre el privado',
  'Los partidos políticos tienen derecho a recibir, para desarrollar sus actividades, financiamiento público', 'como entidades de interés público.')
d('lgsmime-sin-suspension', 'electoral', 'LGSMIME', 'Art. 6, párrafo 2',
  'Impugnar un acto electoral no lo suspende',
  'En ningún caso la interposición de los medios de impugnación previstos en esta ley', 'el acto o la resolución impugnado.')

# ------------------------------------------------------------------ Vivienda, suelo y trabajo
d('cpeum-vivienda-adecuada', 'vivienda', 'CPEUM', 'Art. 4 (4o. en el texto)',
  'El derecho de toda persona a disfrutar de vivienda adecuada',
  'Toda persona tiene derecho a disfrutar de vivienda adecuada.', 'alcanzar tal objetivo.')
d('lviv-asequibilidad', 'vivienda', 'LViv', 'Art. 2, fracción III',
  'Uno de los elementos de la vivienda adecuada: que su costo no comprometa otras necesidades básicas',
  'Asequibilidad: Es la condición en la que los costos financieros', 'otras necesidades básicas;')
d('lft-habitaciones', 'vivienda', 'LFT', 'Art. 136',
  'Las empresas aportan al Fondo Nacional de la Vivienda el cinco por ciento de los salarios',
  'Toda empresa agrícola, industrial, minera o de cualquier otra clase de trabajo', 'trabajadores a su servicio.')
d('linfonavit-aportacion', 'vivienda', 'LINFONAVIT', 'Art. 29, fracción II, primer párrafo',
  'El patrón determina y paga la aportación del cinco por ciento del salario a la subcuenta de vivienda',
  'Determinar el monto de las aportaciones del cinco por ciento sobre el salario', 'en la Ley Federal del Trabajo.')
d('lgahotdu-municipios', 'vivienda', 'LGAHOTDU', 'Art. 11, fracciones I y II',
  'El desarrollo urbano y los usos del suelo los decide y vigila cada municipio',
  'Corresponde a los municipios: I. Formular, aprobar, administrar y ejecutar', 'que se encuentren dentro del municipio;')
d('lgahotdu-zonificacion', 'vivienda', 'LGAHOTDU', 'Art. 59, primer párrafo',
  'La zonificación de cada centro de población la formula, aprueba y administra su municipio',
  'Corresponderá a los municipios formular, aprobar y administrar la Zonificación', 'ubicados en su territorio.')

# ------------------------------------------------------------------ Trabajo y reglamentos fiscales y antilavado
d('lft-aguinaldo', 'financiera', 'LFT', 'Art. 87, primer párrafo',
  'El aguinaldo: al menos quince días de salario, antes del veinte de diciembre',
  'Los trabajadores tendrán derecho a un aguinaldo anual', 'quince días de salario, por lo menos.')
d('rcff-contabilidad', 'financiera', 'RCFF', 'Art. 33, apartado A, fracción I',
  'Qué documentos integran la contabilidad para efectos fiscales (empieza por los registros, el catálogo de cuentas y las pólizas)',
  'Para los efectos del artículo 28, fracciones I y II del Código, se estará a lo siguiente:', 'pólizas de dichos registros y asientos;')
d('rlisr-registro-deducciones', 'financiera', 'RLISR', 'Art. 44',
  'Una deducción cumple con estar registrada en contabilidad también cuando se lleva en cuentas de orden',
  'Para efectos del artículo 27, fracción IV de la Ley, se entenderá que se cumple', 'cuentas de orden.')
d('rlfpiorpi-alta', 'penal', 'RLFPIORPI', 'Art. 12, primer párrafo',
  'Quien realiza una Actividad Vulnerable se da de alta ante el SAT, con RFC y firma electrónica vigente',
  'Quienes realicen las Actividades Vulnerables establecidas en el artículo 17 de la Ley, incluidos los fideicomisos', 'Actividad Vulnerable ante el SAT.')

if mal:
    sys.exit('anclar_capa1:\n  ' + '\n  '.join(mal))
if len(set(x['id'] for x in datos)) != len(datos):
    sys.exit('anclar_capa1: hay un id repetido')
sin = sorted(set(F) - set(x['fuente'] for x in datos))
if sin:
    sys.exit('anclar_capa1: sin ningún artículo anclado: ' + ', '.join(sin))
out = {
    'nota': ('Capa 1 de leyes y reglamentos federales (Ronda 99I). Cada cita está recortada del PDF vigente de la Cámara de Diputados, '
             'guardado con su huella en investigaciones/leyes/. Las explicaciones en corto («concepto») son nuestras; el texto que manda es el oficial.'),
    'fuentes': fuentes, 'datos': datos,
}
ruta = os.path.join(R, 'docs', 'leyes', 'capa1-federal.json')
os.makedirs(os.path.dirname(ruta), exist_ok=True)
with open(ruta, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('capa1: %d documentos y %d artículos anclados → docs/leyes/capa1-federal.json' % (len(fuentes), len(datos)))
