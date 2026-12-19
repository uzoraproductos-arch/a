#!/usr/bin/env python3
"""Agrega al glosario el Indicador Trimestral de la Actividad Económica Estatal
(ITAEE) (Ronda 102: la dimensión de economía y energía del Planisferio lo usa
y el lector debe poder leerlo en el Diccionario).

Uso:
    python3 herramientas/integrar_glosario_economia.py

La definición sale de la ficha metodológica y de la nota del Boletín de
Indicador 640/26 del INEGI (29-10-2026), guardado con su huella en
investigaciones/economia/. No escribe ninguna cifra. Usa las mismas funciones
de integrar_glosario_fiscalizacion.py: es idempotente.
"""
import integrar_glosario_fiscalizacion as g

g.FIS = '📈 Economía y Energía'

g.TERMINOS = [
    {'termino': 'ITAEE (Indicador Trimestral de la Actividad Económica Estatal)',
     'definicion': 'El indicador con que el INEGI da un panorama de la evolución económica de cada entidad federativa, trimestre a trimestre. '
                   'Se expresa en índices de volumen físico con base en el año 2018 y se publica, en promedio, 120 días después del trimestre. '
                   'Trae la variación frente al trimestre anterior y frente al año anterior con cifras desestacionalizadas, y con cifras originales '
                   'la variación anual, la contribución de cada estado a la variación nacional y los tres grandes grupos de actividades: primarias, '
                   'secundarias y terciarias. Incorpora información preliminar, así que debe leerse como un indicador de tendencia o dirección de la '
                   'economía de cada estado en el corto plazo, y sus cifras se revisan cuando llega información más reciente. Sigue los mismos '
                   'conceptos del PIB trimestral y del PIB por Entidad Federativa, pero no es el PIB del estado en pesos.',
     'ley': 'INEGI · Sistema de Cuentas Nacionales de México, Indicador Trimestral de la Actividad Económica Estatal (ITAEE), Boletín de Indicador 640/26 (29-10-2026), ficha metodológica'},
]
g.CORRECCIONES_GLOSARIO = []
g.REF_NUEVAS = []
g.CORRECCIONES_REF = []

if __name__ == '__main__':
    g.main()
