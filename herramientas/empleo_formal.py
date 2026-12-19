#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 99L (19-12-2026): los documentos del empleo formal para su Auditoría en imágenes (EXP-051).

Tres documentos oficiales, guardados como texto en investigaciones/noticias/ con su huella:

  i014   IMSS, boletín 014/2026: los puestos de trabajo afiliados al 31 de diciembre de 2025
  i583   IMSS, boletín 583/2026: los puestos de trabajo afiliados al 31 de octubre de 2026
  ieps   SHCP, Acuerdo 1/2026 (DOF 09-01-2026): la cuota del IEPS de los combustibles de una semana, sin estímulo

Ninguna cifra se escribe: cifras() las lee de las citas que _docs() busca palabra por palabra. Si el archivo cambia de
huella, si una cita ya no está o si los dos boletines dejan de cuadrar entre sí (diciembre + lo creado en el año =
octubre), la generación se detiene. Lo que circuló (la proyección de una columna) vive en constantes, rotulado como
tal: nunca es dato de la plataforma.

    python3 herramientas/empleo_formal.py --prueba
"""
import hashlib
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / 'investigaciones' / 'noticias'

IMSS_014 = 'https://www.imss.gob.mx/prensa/archivo/202601/014'
IMSS_583 = 'https://www.imss.gob.mx/prensa/archivo/202611/583'
IMSS_PRENSA = 'https://www.imss.gob.mx/prensa/archivo'
DOF_IEPS = 'https://dof.gob.mx/nota_detalle.php?codigo=5778057&fecha=09/01/2026'
N_014 = 'IMSS, boletín de prensa 014/2026: puestos de trabajo afiliados al cierre del año anterior'
N_583 = 'IMSS, boletín de prensa 583/2026: puestos de trabajo afiliados al cierre de octubre'
N_IEPS = 'SHCP, Acuerdo 1/2026: estímulos y cuotas del IEPS de los combustibles automotrices (Diario Oficial de la Federación, 09-01-2026)'

_DOC = {
    'i014': ('imss-boletin-014-2026.txt', 'fbc5dbffb94c1db622fbce72b1635175d12cc1f195c96abd8064c03597cfd5fd'),
    'i583': ('imss-boletin-583-2026.txt', '0209e522099fd91143a92bc20386a13e91916f696f54d430392730fb9d46638c'),
    'ieps': ('dof-acuerdo-1-2026-ieps-combustibles.txt', '35f94eb0eabfd898a5a260a978e76bd30825c48bc280f464ca2b1af27ac144fa'),
}

# Boletín 583/2026 (corte: 31 de octubre de 2026).
C_PUESTOS = ('Al 31 de octubre de 2026, se tienen registrados ante el Instituto Mexicano del Seguro Social (IMSS) 23,088,353 (veintitrés millones '
             'ochenta y ocho mil trescientos cincuenta y tres) puestos de trabajo, la cifra más alta desde que se tiene registro')
C_PERM = 'el 86.8% (ochenta y seis punto ocho por ciento) corresponde a puestos permanentes y el 13.2% (trece punto dos por ciento) a puestos eventuales'
C_ANIO = 'la creación de empleo en lo que va del año es de 571,277 (quinientos setenta y un mil doscientos setenta y siete) puestos de trabajo'
C_12M = ('En los últimos doce meses se registró un crecimiento de 299,180 (doscientos noventa y nueve mil ciento ochenta) puestos de trabajo, '
         'equivalente a una tasa anual de 1.3%')
C_SBC = 'el salario base de cotización promedio de los puestos de trabajo afiliados al IMSS se ubicó en $664.7'
C_PAT = 'se encuentran inscritos ante el Instituto 1,008,887 (un millón ocho mil ochocientos ochenta y siete) registros patronales'
C_PAT_AN = 'En su comparación anual, la variación es negativa de 2.9%'
C_PAT_NO = 'los registros patronales no equivalen a empresas o negocios'
C_PAT_NO2 = 'su disminución no debe interpretarse automáticamente como destrucción o cierre de empresas'
C_PLAT = '229,249 (doscientos veintinueve mil doscientos cuarenta y nueve) superaron el umbral del ingreso neto mensual'
# Boletín 014/2026 (corte: 31 de diciembre de 2025).
D_PUESTOS = ('Considerando únicamente puestos de trabajo, el registro ante el IMSS es de 22,517,076 (veintidós millones quinientos diecisiete mil '
             'setenta y seis) puestos')
D_AFIL = ('Al 31 de diciembre de 2025 se tienen registrados ante el IMSS 23,895,124 (veintitrés millones ochocientos noventa y cinco mil ciento '
          'veinticuatro) afiliaciones asociadas a un patrón, que incluye a las personas beneficiarias de la reforma de plataformas digitales')
# Acuerdo 1/2026 de la SHCP.
E_PERIODO = 'correspondientes al periodo comprendido del 10 al 16 de enero de 2026'
E_CERO = 'Gasolina menor a 91 octanos 0.00%'
E_CUOTA = 'Combustible Cuota (pesos/litro) Gasolina menor a 91 octanos $6.7001'

# Lo que circuló (nunca dato de la plataforma): la proyección de una columna de opinión sobre el empleo formal. El autor
# pasó la cifra y el año, sin la liga de la columna; se rotula así y queda pendiente. Si llega la liga, se coteja su método.
PROY_COLUMNA, PROY_ANIO = '1.7 millones', '2030'
PROY_PEND = 'empleo-proyeccion-columna'


def _docs():
    """Los tres textos, con su huella y sus citas comprobadas."""
    out = {}
    for k, citas in (('i583', (C_PUESTOS, C_PERM, C_ANIO, C_12M, C_SBC, C_PAT, C_PAT_AN, C_PAT_NO, C_PAT_NO2, C_PLAT)),
                     ('i014', (D_PUESTOS, D_AFIL)), ('ieps', (E_PERIODO, E_CERO, E_CUOTA))):
        arch, sha = _DOC[k]
        t = (DOCS / arch).read_text(encoding='utf-8')
        if hashlib.sha256(t.encode('utf-8')).hexdigest() != sha:
            raise SystemExit('empleo_formal: %s cambió de huella: vuelve a cotejar sus citas' % arch)
        for c in citas:
            if c not in t:
                raise SystemExit('empleo_formal: la cita «%s» ya no está en %s' % (c[:50], arch))
        out[k] = t
    return out


def _lee(rx, cita):
    m = re.search(rx, cita)
    if not m:
        raise SystemExit('empleo_formal: la cita «%s» ya no trae la cifra que se lee de ella' % cita[:50])
    return m.groups() if len(m.groups()) > 1 else m.group(1)


def cifras():
    """Las cifras del empleo formal, como texto y tal como están en su cita; y el cuadre entre los dos boletines."""
    _docs()
    ent = lambda s: int(s.replace(',', ''))
    corte, puestos = _lee(r'Al (31 de octubre de 2026), .* ([\d,]{9,}) \(', C_PUESTOS)
    corte0, afil = _lee(r'Al (31 de diciembre de 2025) .* ([\d,]{9,}) \(', D_AFIL)
    puestos0 = _lee(r'es de ([\d,]{9,}) \(', D_PUESTOS)
    anio = _lee(r'es de ([\d,]{6,}) \(', C_ANIO)
    if ent(puestos0) + ent(anio) != ent(puestos):
        raise SystemExit('empleo_formal: los dos boletines del IMSS ya no cuadran (diciembre + lo creado en el año ≠ octubre): vuelve a cotejarlos')
    perm, even = _lee(r'el ([\d.]+)% .* y el ([\d.]+)% ', C_PERM)
    doce, tasa = _lee(r'crecimiento de ([\d,]+) \(.* tasa anual de ([\d.]+)%', C_12M)
    return {
        'corte': corte, 'puestos': puestos, 'corte0': corte0, 'puestos0': puestos0, 'afil0': afil, 'anio': anio,
        'perm': perm, 'even': even, 'doce': doce, 'tasa': tasa, 'sbc': _lee(r'\$([\d.]+)', C_SBC),
        'patrones': _lee(r'Instituto ([\d,]+) \(', C_PAT), 'pat_anual': _lee(r'negativa de ([\d.]+)%', C_PAT_AN),
        'plataformas': _lee(r'^([\d,]+) \(', C_PLAT),
        'ieps': _lee(r'\$([\d.]+)', E_CUOTA), 'ieps_semana': _lee(r'del (10 al 16 de enero de 2026)', E_PERIODO),
    }


def pendientes():
    """Lo que circuló y no tiene documento: la proyección de la columna. No trae cifra propia de la plataforma."""
    return [{'id': PROY_PEND, 'tema': 'Trabajo y nómina',
             'que': 'La proyección de «%s» a %s sobre el empleo formal que circula en columnas de opinión' % (PROY_COLUMNA, PROY_ANIO),
             'porque': ('Es una proyección de quien la escribe, no un dato del IMSS ni una meta publicada por una autoridad que la plataforma haya '
                        'podido archivar. A la plataforma llegó la cifra sin la liga de la columna, así que no puede cotejar su método ni decir de '
                        'qué documento parte. Lo que sí consta son los puestos de trabajo que el IMSS reporta cada mes.'),
             'responsable': 'Nadie debe publicarla: es una proyección de columna, no una cifra oficial. Falta de la plataforma: no tenemos la liga de la columna para cotejarla',
             'enlace': IMSS_PRENSA, 'enlace_txt': 'IMSS, boletines mensuales de puestos de trabajo',
             'aparece': [('auditoria-empleo-formal-costo-patronal.html', 'Auditoría en imágenes · Empleo formal y costo patronal')]}]


def prueba():
    c = cifras()
    print('empleo_formal: 3 documentos con su huella, %d citas en su texto y el cuadre de los dos boletines (%s + %s = %s)'
          % (len([k for k in globals() if re.match(r'[CDE]_[A-Z0-9_]+$', k)]), c['puestos0'], c['anio'], c['puestos']))
    return 0


if __name__ == '__main__':
    sys.exit(prueba() if '--prueba' in sys.argv else 0)
