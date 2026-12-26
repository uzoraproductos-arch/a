#!/usr/bin/env python3
"""Revisión automática de un cambio (Bloque 3 del plan, 27-10-2026).

Corre de una vez lo que AGENTS.md §5 pide antes de dar un cambio por hecho,
para que no dependa de que alguien se acuerde. La usa GitHub en cada envío
(.github/workflows/revision.yml) y sirve igual en tu copia:

    python3 herramientas/revision.py                 # todo
    python3 herramientas/revision.py --rapida        # sin navegador
    python3 herramientas/revision.py --base origin/main   # el sello, contra esa rama

Revisa:
  1. node --check de cada .js de assets/auditor/.
  2. Los CR sueltos que deben conservarse (AGENTS.md §4).
  3. Que el sello haya subido si el cambio tocó assets/ (con --base).
  4. El inventario: enlaces rotos y cotejos sin evidencia; las pruebas sin red
     de los puntos ciegos, del vigía legislativo y del lector de facturas.
  5. Las preguntas de prueba del Auditor (prueba_auditor.py) y que cada
     página de la Enciclopedia esté en el Auditor, en su modo
     (cobertura_auditor.py).
  6. La guardia de legibilidad, en la fase vigente (GUARDIA_FASE, 0 por omisión).
  7. La base de datos, si el cambio tocó supabase/ y hay PostgreSQL.

Se detiene con error si una sola revisión falla, y al final dice cuáles.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERR = os.path.join(RAIZ, 'herramientas')

# AGENTS.md §4: CR sueltos que deben conservarse.
CR_SUELTOS = {'index.html': 56, 'assets/auditor/js/audit-engine.js': 2,
              'assets/auditor/js/audit-database.js': 2, 'assets/auditor/css/auditavision.css': 1}


def git(*a):
    return subprocess.run(['git'] + list(a), cwd=RAIZ, capture_output=True, text=True).stdout


def sello_de(texto):
    m = re.search(r'\?v=(\d{8}[a-z]{0,2})\b', texto)
    return m.group(1) if m else None


def r_node():
    if not shutil.which('node'):
        return 'falta node'
    mal = []
    for f in sorted(glob.glob(os.path.join(RAIZ, 'assets', 'auditor', '**', '*.js'), recursive=True)):
        p = subprocess.run(['node', '--check', f], capture_output=True, text=True)
        if p.returncode:
            mal.append('%s: %s' % (os.path.relpath(f, RAIZ), p.stderr.strip().splitlines()[-1] if p.stderr.strip() else 'error'))
    return '; '.join(mal) or None


def r_cr():
    mal = []
    for f, n in CR_SUELTOS.items():
        b = open(os.path.join(RAIZ, f), 'rb').read()
        sueltos = b.count(b'\r') - b.count(b'\r\n')
        if sueltos != n:
            mal.append('%s tiene %d CR sueltos y debe tener %d' % (f, sueltos, n))
    return '; '.join(mal) or None


def r_sello(base):
    cambios = git('diff', '--name-only', base + '...HEAD').split()
    if not any(c.startswith('assets/') for c in cambios):
        return None
    antes, ahora = sello_de(git('show', base + ':index.html')), sello_de(open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read())
    if not ahora or (antes and ahora <= antes):
        return 'el cambio toca assets/ y el sello no subió (%s → %s): python3 herramientas/sello.py --siguiente' % (antes, ahora)
    return None


def corre(script, *args, env=None):
    p = subprocess.run([sys.executable, os.path.join(HERR, script)] + list(args), cwd=RAIZ, env=env,
                       capture_output=True, text=True)
    salida = (p.stdout + p.stderr).strip()
    print('   ' + '\n   '.join(salida.splitlines()[-6:]))
    return None if p.returncode == 0 else '%s terminó con error' % script


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rapida', action='store_true', help='sin navegador (no corre el Auditor ni la guardia)')
    ap.add_argument('--base', help='rama o commit contra el que se revisa el sello y si se tocó supabase/')
    a = ap.parse_args()

    revisiones = [('node --check', r_node), ('CR sueltos', r_cr)]
    if a.base:
        revisiones.append(('sello', lambda: r_sello(a.base)))
    revisiones.append(('inventario', lambda: corre('inventario.py')))
    revisiones.append(('puntos ciegos', lambda: corre('prueba_puntos_ciegos.py')))
    revisiones.append(('vínculos por el Auditor', lambda: corre('vinculos_auditor.py')))
    # Ronda 7 (22-11-2026): la regla del traslado (Enciclopedia → Planisferio), igual en Python y en volver-auditor.js.
    revisiones.append(('traslado al Planisferio', lambda: corre('traslado.py', '--prueba')))
    revisiones.append(('registro de fuentes', lambda: corre('fuentes.py')))
    revisiones.append(('política de seguridad (CSP)', lambda: corre('seguridad.py')))
    # Encargo del 05-11-2026: el vigía legislativo y el lector de facturas,
    # cada uno con su prueba sin red (ejemplos fijos y una factura ficticia).
    revisiones.append(('vigía legislativo', lambda: corre('vigia_legislativo.py', '--prueba')))
    revisiones.append(('lector de facturas CFDI', lambda: corre('lector_cfdi.py', '--prueba')))
    revisiones.append(('catálogo de contratos (dos formatos, tres niveles)', lambda: corre('actualizar_comprasmx.py', '--prueba')))
    revisiones.append(('lector de estado de resultados', lambda: corre('lector_resultados.py', '--prueba')))
    revisiones.append(('calendario de conservación', lambda: corre('insp_conservacion.py', '--prueba')))
    revisiones.append(('autodiagnóstico de cumplimiento', lambda: corre('insp_cumplimiento.py', '--prueba')))
    revisiones.append(('matriz de riesgos documentales', lambda: corre('insp_riesgos.py', '--prueba')))
    revisiones.append(('simulador del predial', lambda: corre('cc_predial.py', '--prueba')))
    revisiones.append(('simulador laboral', lambda: corre('cc_laboral.py', '--prueba')))
    revisiones.append(('calculadora de costo patronal', lambda: corre('cc_patronal.py', '--prueba')))
    revisiones.append(('analizador de evolución patrimonial', lambda: corre('evolucion_patrimonial.py', '--prueba')))
    revisiones.append(('empleo formal: boletines del IMSS y cuota del IEPS', lambda: corre('empleo_formal.py', '--prueba')))
    # Ronda 104D: el recorrido de la plataforma dice las mismas cifras que el Planisferio.
    revisiones.append(('recorrido de la plataforma', lambda: corre('recorrido.py', '--prueba')))
    # Ronda 14 (24-11-2026): la regla del art. 14 reproduce el color que Hacienda dio a cada estado y municipio.
    revisiones.append(('rangos del Sistema de Alertas', lambda: corre('sistema_alertas.py', '--prueba')))
    # Ronda 38 (28-11-2026): la base fiscal 2026-2027, cada cifra con su cita en el documento oficial.
    revisiones.append(('base fiscal 2026-2027', lambda: corre('fiscal_2027.py', '--prueba')))
    # Ronda 54: la base antilavado del sector inmobiliario (citas contra la LFPIORPI y el DOF, y la nota sin cifras de fuera).
    revisiones.append(('base antilavado inmobiliario', lambda: corre('antilavado.py', '--prueba')))
    revisiones.append(('la base fiscal en las cuatro partes', lambda: corre('fiscal_temas.py', '--prueba')))
    # Ronda 40 (28-11-2026): el simulador fiscal no escribe cifras y sus fórmulas dan lo mismo en Python y en el navegador.
    # Ronda 55: el simulador antilavado (ningún número fuera de la base; Python y JavaScript dan lo mismo).
    revisiones.append(('simulador antilavado', lambda: corre('pld_simulador.py', '--prueba')))
    revisiones.append(('simulador fiscal 2027', lambda: corre('fiscal_simulador.py', '--prueba')))
    # Ronda 57: el fraude en el chat (ningún número fuera de la base; la pregunta general y las que no lo son) y su tipo penal anclado.
    revisiones.append(('el fraude en el chat', lambda: corre('fraude.py', '--prueba')))
    revisiones.append(('art. 386 del CPF', lambda: corre('anclar_cpf_fraude.py', '--prueba')))
    # Ronda 98B: el riesgo penal económico (cada cita en el texto vigente con su huella, cada cantidad con letra, ningún número de fuera).
    revisiones.append(('riesgo penal económico', lambda: corre('penal_riesgo.py', '--prueba')))
    revisiones.append(('la Capa 1 de leyes federales, cada cita en su PDF', lambda: corre('capa1.py', '--prueba')))
    revisiones.append(('dimensión laboral: la ENOE por entidad', lambda: corre('dimension_laboral.py', '--prueba')))
    revisiones.append(('dimensión de educación: el Rezago Social por entidad', lambda: corre('dimension_educacion.py', '--prueba')))
    revisiones.append(('dimensión de economía y energía: el ITAEE por entidad', lambda: corre('dimension_economia.py', '--prueba')))
    # Ronda 59: las respuestas de despacho de los temas troncales (ningún número fuera de la base; la pregunta amplia y las que no lo son) y los chips de seguimiento.
    revisiones.append(('los temas troncales en el chat', lambda: corre('troncales.py', '--prueba')))
    revisiones.append(('el Auditor frente a una IA general', lambda: corre('diferencia.py', '--prueba')))
    revisiones.append(('la Evaluación Territorial de Inversión', lambda: corre('territorial.py', '--prueba')))
    revisiones.append(('la identidad en buscadores y redes', lambda: corre('marca_google.py', '--prueba')))
    # Ronda 71: títulos, descripciones y datos estructurados (JSON válido, sin números de fuera, canónicas y og:image en su lugar).
    revisiones.append(('lo que leen los buscadores', lambda: corre('prueba_seo.py')))
    revisiones.append(('el Auditor sobre la propia plataforma', lambda: corre('identidad_auditor.py', '--prueba')))
    revisiones.append(('el buscador de artículos y el compliance en el chat', lambda: corre('fundamentos.py', '--prueba')))
    revisiones.append(('auditorías armadas con la base', lambda: corre('auditorias_base.py', '--prueba')))
    # Ronda 88: el bloque de cierre de cada Auditoría en imágenes (su servicio, su pregunta del banco y lo que gasta, de la tabla).
    revisiones.append(('cierre de las Auditorías en imágenes', lambda: corre('auditorias.py', '--prueba')))
    # Ronda 41: el Auditor calcula al vuelo y el anonimizador del buzón (fiscal_calculo.py).
    revisiones.append(('calculador y anonimizador', lambda: corre('fiscal_calculo.py', '--prueba')))
    # Ronda 42: el agente lector de auditor-ia (sus tres herramientas, el tope de rondas y el candado de cifras), sin red.
    revisiones.append(('agente lector', lambda: corre('prueba_agente.py')))
    # Ronda 50: la mesa de redacción del Noticiero (lector de RSS, filtro de temas, repetidos y candado de cifras), sin red.
    revisiones.append(('mesa de redacción del Noticiero', lambda: corre('prueba_noticiero.py')))
    # Ronda 63: El Ágora en vivo (el candado de datos personales de la función, la moderación previa y que tablas, función, página y panel digan lo mismo), sin red.
    revisiones.append(('El Ágora en vivo', lambda: corre('prueba_agora.py')))
    # Ronda 72: las alertas por correo (doble confirmación, baja en un clic, solo conteos a la administración) y el Canal de WhatsApp.
    revisiones.append(('las alertas por correo', lambda: corre('prueba_alertas.py')))
    # Ronda 86: cuentas, billetera en la nube y pagos con Mercado Pago (firma, montos, idempotencia y paridad con el Precio Fundador).
    revisiones.append(('cuentas y pagos con Mercado Pago', lambda: corre('prueba_pagos_mp.py')))
    # Ronda 104: la hoja privada «Tesorería» (la tabla y el panel dicen lo mismo, solo es_admin(), y el CSV y las sumas en Python y en el navegador).
    revisiones.append(('la Tesorería privada', lambda: corre('prueba_tesoreria.py')))
    if not a.rapida:
        revisiones.append(('preguntas del Auditor', lambda: corre('prueba_auditor.py')))
        # Ronda 57: el Inspector no cobra dos veces la herramienta de su tarjeta; los otros modos sí la cobran.
        revisiones.append(('flujo de tokens', lambda: corre('prueba_tokens.py')))
        # Ronda 66: el Inspector de Servicios no ensucia el historial ni arrastra el servicio anterior (Mesa → servicio → otro servicio → Volver).
        revisiones.append(('el Inspector de Servicios', lambda: corre('prueba_mostrador.py')))
        revisiones.append(('la Enciclopedia en el Auditor', lambda: corre('cobertura_auditor.py')))
        revisiones.append(('guardia de legibilidad', lambda: corre('guardia_legibilidad.py', '--fase', os.environ.get('GUARDIA_FASE', '0'))))
    if a.base and any(c.startswith('supabase/') for c in git('diff', '--name-only', a.base + '...HEAD').split()):
        revisiones.append(('base de datos', lambda: corre('prueba_base_datos.py')))

    fallas = []
    for nombre, fn in revisiones:
        print('▸ %s' % nombre, flush=True)
        r = fn()
        print('   %s' % ('✗ ' + r if r else '✓'), flush=True)
        if r:
            fallas.append(nombre)
    print('revisión: %d de %d bien%s' % (len(revisiones) - len(fallas), len(revisiones),
                                         ('; fallaron: ' + ', '.join(fallas)) if fallas else ''))
    return 1 if fallas else 0


if __name__ == '__main__':
    raise SystemExit(main())
