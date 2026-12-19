#!/usr/bin/env python3
"""Agrega al glosario el Salario Base de Cotización y el Impuesto Sobre Nóminas
(Ronda 99L: la calculadora de costo patronal los usa y el lector debe poder
leerlos en el Diccionario).

Uso:
    python3 herramientas/integrar_glosario_laboral.py

Cada definición sale de su ley, citada en «ley»: la Ley del Seguro Social
(texto vigente de la Cámara de Diputados, última reforma DOF 15-01-2026,
arts. 27 a 30) y la Constitución (arts. 31, fr. IV, y 124). El impuesto sobre
nóminas no tiene ley federal: su tasa y su base las fija el congreso de cada
entidad, y la plataforma todavía no las coteja (pendiente
«isn-tasas-estatales»): por eso la definición no escribe ninguna tasa. Usa las
mismas funciones de integrar_glosario_fiscalizacion.py: es idempotente.
"""
import integrar_glosario_fiscalizacion as g

g.FIS = '👷 Trabajo y Salario'

g.TERMINOS = [
    {'termino': 'Salario Base de Cotización (SBC)',
     'definicion': 'El salario con el que se calculan las cuotas al IMSS y las aportaciones al INFONAVIT. No es solo el sueldo: la ley lo integra con '
                   'los pagos en efectivo por cuota diaria, las gratificaciones, percepciones, alimentación, habitación, primas, comisiones, '
                   'prestaciones en especie y cualquier otra cantidad que se entregue a quien trabaja por su trabajo, salvo lo que la propia ley '
                   'excluye. Por eso suele ser mayor que el salario diario: lleva dentro la parte proporcional del aguinaldo y de la prima '
                   'vacacional. Tiene un límite inferior, el salario mínimo del área, y uno superior, de veinticinco veces, que la ley escribe en '
                   'salarios mínimos y hoy se lee en UMA por la desindexación. Cotizar con un salario menor al real baja la pensión, la incapacidad '
                   'y el crédito de vivienda de quien trabaja.',
     'ley': 'Arts. 27 a 30 Ley del Seguro Social (última reforma DOF 15-01-2026) · Art. 29, fr. II Ley del INFONAVIT (última reforma DOF 21-02-2025)'},
    {'termino': 'Impuesto Sobre Nóminas (ISN)',
     'definicion': 'El impuesto local que paga el patrón sobre los sueldos y demás remuneraciones al trabajo personal subordinado. No lo cobra la '
                   'Federación ni se le descuenta a quien trabaja: lo establece el congreso de cada entidad en su ley de hacienda o en su código '
                   'fiscal, así que la tasa, la base y las exenciones cambian de un estado a otro. Es parte del costo de una plaza formal, junto '
                   'con las cuotas al IMSS y la aportación al INFONAVIT. Auditavisión todavía no tiene cotejadas las tasas de cada entidad: en sus '
                   'calculadoras la tasa la eliges tú, con la ley de tu estado en la mano.',
     'ley': 'Arts. 31, fr. IV, y 124 Constitución (facultad de las entidades) · ley de hacienda o código fiscal de cada entidad (por cotejar)'},
    # Ronda 99M: dos tasas de la Encuesta Nacional de Ocupación y Empleo, con la definición del propio boletín del INEGI
    # (Boletín de Indicador 703/26, notas 9 y 10 de su cuadro de tasas complementarias; el PDF va en investigaciones/laboral/).
    {'termino': 'Tasa de Informalidad Laboral (TIL1)',
     'definicion': 'El porcentaje de la población ocupada que trabaja en la informalidad. El INEGI suma, sin duplicar, a quienes son laboralmente '
                   'vulnerables por la naturaleza de la unidad económica para la que trabajan y a quienes tienen un vínculo laboral que su fuente de '
                   'trabajo no reconoce. Incluye a quien trabaja en micronegocios no registrados (el sector informal), a quien trabaja por cuenta '
                   'propia en la agricultura de subsistencia y a quien labora sin la protección de la seguridad social aunque la empresa o la '
                   'institución que lo ocupa esté registrada. Por eso es mayor que la tasa de ocupación en el sector informal, que es solo una de '
                   'sus partes. Sale de una encuesta en los hogares, con su margen de error.',
     'ley': 'INEGI · Encuesta Nacional de Ocupación y Empleo (ENOE), Boletín de Indicador 703/26, tercer trimestre de 2026'},
    {'termino': 'Tasa de Condiciones Críticas de Ocupación (TCCO)',
     'definicion': 'El porcentaje de la población ocupada que trabaja en condiciones críticas. El INEGI incluye a quienes trabajan menos de 35 horas '
                   'a la semana por razones ajenas a su decisión, a quienes trabajan más de 35 horas con ingresos mensuales inferiores al salario '
                   'mínimo y a quienes laboran más de 48 horas semanales y ganan hasta dos salarios mínimos. Como se mide contra el salario mínimo, '
                   'cambia cuando el salario mínimo cambia: para compararla en el tiempo, el INEGI publica una serie con salarios mínimos '
                   'equivalentes. Su cuadro por entidad federativa usa salarios mínimos nominales.',
     'ley': 'INEGI · Encuesta Nacional de Ocupación y Empleo (ENOE), Boletín de Indicador 703/26, tercer trimestre de 2026'},
]
g.CORRECCIONES_GLOSARIO = []
g.REF_NUEVAS = []
g.CORRECCIONES_REF = []

if __name__ == '__main__':
    g.main()
