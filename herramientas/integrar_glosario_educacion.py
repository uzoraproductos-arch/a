#!/usr/bin/env python3
"""Agrega al glosario el Índice y Grado de Rezago Social (IRS / GRS) y pone al
día la ficha del FONE (Ronda 101: la dimensión de educación del Planisferio los
usa y el lector debe poder leerlos en el Diccionario).

Uso:
    python3 herramientas/integrar_glosario_educacion.py

La definición del Rezago Social sale del Reporte de Resultados 72/26 del INEGI
(Rezago Social 2025, 14-12-2026), guardado con su huella en
investigaciones/educacion/. La del FONE, de la Ley de Coordinación Fiscal
(texto vigente de la Cámara de Diputados, última reforma DOF 03-01-2024,
arts. 25 a 27 y Tercero transitorio del decreto DOF 09-12-2013), guardada en
investigaciones/leyes/LCF.pdf: la ficha anterior decía que lo administran la
SEP y Hacienda; el art. 25 dice que lo administra Hacienda, y la SEP lleva el
sistema de nómina (art. 26-A). Ninguna de las dos escribe un monto. Usa las
mismas funciones de integrar_glosario_fiscalizacion.py: es idempotente.
"""
import integrar_glosario_fiscalizacion as g

g.FIS = '🎓 Educación y Rezago Social'

g.TERMINOS = [
    {'termino': 'Índice y Grado de Rezago Social (IRS / GRS)',
     'definicion': 'La medida con que se ordena a las entidades, los municipios y las demarcaciones territoriales por su rezago social. Resume en un '
                   'solo índice once indicadores de educación, acceso a los servicios de salud, calidad y espacios de la vivienda, servicios básicos '
                   'en la vivienda y bienes en la vivienda; tres son de educación: la población de 15 años o más analfabeta, la de 6 a 14 años que no '
                   'asiste a la escuela y la de 15 años y más con educación básica incompleta. El índice se clasifica en cinco grados: muy alto, alto, '
                   'medio, bajo y muy bajo. Se genera cada cinco años; hasta 2020 lo generó el CONEVAL y desde 2025, el INEGI. El grado mide la '
                   'posición de cada lugar frente a los demás en ese año: no es comparable de un año a otro y no mide la pobreza multidimensional. '
                   'Apoya la definición de las Zonas de Atención Prioritaria.',
     'ley': 'INEGI · Rezago Social (RS) 2025, Reporte de Resultados 72/26 (14-12-2026) · Art. 29 Ley General de Desarrollo Social'},
]
_FONE = 'FONE (Fondo de Aportaciones para la Nómina Educativa)'
g.CORRECCIONES_GLOSARIO = [
    (_FONE, 'definicion',
     'El fondo más grande del Ramo 33. Administrado centralmente por la SEP y Hacienda para pagar los sueldos y prestaciones del magisterio federalizado en las 32 entidades.',
     'Fondo de Aportaciones para la Nómina Educativa y Gasto Operativo, el primero de los fondos del Ramo 33. Con él la Federación apoya a los estados '
     'y a la Ciudad de México para la educación básica y normal: cubre el pago de servicios personales del personal que ocupa las plazas transferidas '
     'a los estados y registradas por la Secretaría de Educación Pública, e incluye recursos para gastos de operación. Lo administra la Secretaría de '
     'Hacienda; los pagos de la nómina se hacen por un sistema de administración de nómina que establece la SEP. Su monto se fija cada año en el '
     'Presupuesto de Egresos, a partir de las plazas registradas. Entró en vigor en el ejercicio fiscal 2015, en lugar del Fondo de Aportaciones para '
     'la Educación Básica y Normal.'),
    (_FONE, 'ley', 'Art. 26 y 27 Ley de Coordinación Fiscal',
     'Arts. 25, 26, 26-A y 27 Ley de Coordinación Fiscal (última reforma DOF 03-01-2024) · Tercero transitorio del decreto DOF 09-12-2013'),
]
g.REF_NUEVAS = []
g.CORRECCIONES_REF = []

if __name__ == '__main__':
    g.main()
