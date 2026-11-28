#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integra el Directorio de Proveedores y Contratistas Sancionados de la
Secretaría Anticorrupción y Buen Gobierno en assets/auditor/data/sancionados.js
(window.AUDIT_SANCIONADOS).

Reglas (AGENTS.md §2 y §2 bis):
- Solo se publican con nombre y RFC las personas morales (RFC de 12 caracteres).
  Las personas físicas (RFC de 13 caracteres) solo cuentan en el total estadístico,
  sin nombre ni RFC.
- Aparecer en el Directorio y tener contratos en ComprasMX no prueba que la
  empresa haya sido contratada estando inhabilitada: el contrato pudo firmarse
  antes del inicio de la inhabilitación o bajo suspensión provisional/definitiva
  en juicio de nulidad o amparo. Siempre se muestra la fecha inicial y final de
  la sanción para comparar contra la fecha del contrato.

Uso:
    python3 herramientas/anclar_sancionados.py [sancionados_raw.json]
"""
import collections
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / 'assets' / 'auditor' / 'data' / 'sancionados.js'
CMX_DIR = RAIZ / 'assets' / 'auditor' / 'data' / 'comprasmx'
SAT_69B = RAIZ / 'assets' / 'auditor' / 'data' / 'sat-69b.js'

URL_PORTAL = 'https://directoriosancionados.buengobierno.gob.mx/'
URL_API = 'https://kong-servicios-estrategico.buengobierno.gob.mx/particularesSancionadosPro'
# El corte es el día de la consulta. Desde el 18-11-2026 lo pone el flujo «Base al día» cada semana; si el
# API devuelve exactamente lo mismo que ya tenemos (misma huella), no se reescribe nada.
CORTE = datetime.date.today().isoformat()
SHA_ESPERADO = '023e410ce88855490eb885b9a024a9c6bb16c63176b1c3b8dcde823933788bc9'

QUERY = {
    "query": """query {
      results(filtros: {}) {
        numero_expediente
        rfc
        nombre_razon_social
        institucion_dependencia { nombre clave_dependencia }
        fecha_notificacion
        multa { monto monto_cf }
        plazo { fecha_inicial fecha_final plazo_inha }
        leyes_infringidas
        causa_motivo_hechos
        autoridad_sancionadora
        fecha_dof
      }
    }"""
}


def _ley_corta(s):
    s = (s or '').upper()
    if 'LAASSP' in s or 'ADQUISICIONES' in s:
        return 'LAASSP'
    if 'LOPSRM' in s or 'OBRAS' in s:
        return 'LOPSRM'
    if 'ASOCIACIONES' in s or 'LAPP' in s:
        return 'LAPP'
    if 'ANTICORRUPCI' in s or 'LFAACP' in s:
        return 'LFAACP'
    if 'RESPONSABILIDADES' in s or 'LGRA' in s:
        return 'LGRA'
    return (s[:24] + '…') if len(s) > 24 else (s or '—')


def _idx_cmx():
    """RFC -> nombre de cada persona moral con contratos: el índice del catálogo, que va partido por letra (i-X.js, Ronda 47)."""
    idx = {}
    for f in sorted(CMX_DIR.glob('i-*.js')):
        t = f.read_text(encoding='utf-8')
        for r in json.loads(t[t.index('] = ') + 4:t.rindex(']') + 1]):
            idx[r[0]] = r[1]
    if not idx:
        sys.exit('anclar_sancionados: no encuentro el índice de contratos (i-*.js); corre antes actualizar_comprasmx.py')
    return idx


def _cruce_cmx(por_rfc, idx_cmx):
    out = []
    for rfc in sorted(por_rfc):
        if rfc in idx_cmx:
            exps = por_rfc[rfc]
            e0 = exps[0]
            out.append([rfc, idx_cmx[rfc], len(exps), e0[2], e0[1], e0[3], e0[4], round(sum(x[6] for x in exps), 2), e0[0]])
    return out


def recruza():
    """Vuelve a cruzar el Directorio ya guardado contra el catálogo de contratos, sin pedirlo otra vez (cuando cambia el catálogo)."""
    t = SALIDA.read_text(encoding='utf-8')
    d = json.loads(t[t.index('{'):t.rindex('}') + 1])
    d['cruceComprasMx'] = _cruce_cmx(d['r'], _idx_cmx())
    d['resumen']['enComprasMx'] = len(d['cruceComprasMx'])
    SALIDA.write_text('/* Generado por herramientas/anclar_sancionados.py. No editar a mano. */\n'
                      'window.AUDIT_SANCIONADOS = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n',
                      encoding='utf-8', newline='\n')
    print('sancionados.js: vuelto a cruzar; %d empresas sancionadas con contratos en el catálogo' % len(d['cruceComprasMx']))


def main():
    if sys.argv[1:] == ['--recruza']:
        return recruza()
    if len(sys.argv) >= 2:
        raw = pathlib.Path(sys.argv[1]).read_bytes()
    else:
        # curl.exe en Windows y curl en Linux (el flujo «Base al día» corre en Ubuntu).
        curl = shutil.which('curl.exe') or shutil.which('curl') or 'curl'
        p = subprocess.run([curl, '-sL', '--retry', '3', '-X', 'POST', URL_API,
                            '-H', 'Content-Type: application/json', '-d', json.dumps(QUERY)],
                           capture_output=True, check=True)
        raw = p.stdout
    sha = hashlib.sha256(raw).hexdigest()
    if SALIDA.exists() and ('"sha256":"%s"' % sha) in SALIDA.read_text(encoding='utf-8')[:3000]:
        print('anclar_sancionados: sin cambios (misma huella %s…)' % sha[:12])
        return
    d = json.loads(raw.decode('utf-8'))
    res = (d.get('data') or {}).get('results') or []
    if not res:
        sys.exit('anclar_sancionados: el API no devolvió registros')

    idx_cmx = _idx_cmx()

    t_sat = SAT_69B.read_text(encoding='utf-8')
    sat_rows = json.loads(t_sat[t_sat.index('"r": [') + 5:].rstrip().rstrip(';').rstrip('}').rstrip())
    sat_rfcs = {r[0]: r[2] for r in sat_rows}

    por_rfc = collections.defaultdict(list)
    nombres = {}
    pf_count = 0
    sin_rfc = 0
    multa_tot = 0.0
    multa_pm = 0.0

    for r in res:
        rfc = re.sub(r'\s+', '', (r.get('rfc') or '')).upper()
        nom = re.sub(r'\s+', ' ', (r.get('nombre_razon_social') or '')).strip()
        try:
            m = round(float((r.get('multa') or {}).get('monto') or 0.0), 2)
        except ValueError:
            m = 0.0
        multa_tot += m
        if len(rfc) == 12:
            multa_pm += m
            nombres.setdefault(rfc, nom)
            inst = ((r.get('institucion_dependencia') or {}).get('nombre') or r.get('autoridad_sancionadora') or '').strip()
            plz = r.get('plazo') or {}
            por_rfc[rfc].append([
                (r.get('numero_expediente') or '').strip(),
                inst,
                _ley_corta(r.get('leyes_infringidas')),
                (plz.get('fecha_inicial') or '').strip(),
                (plz.get('fecha_final') or '').strip(),
                (plz.get('plazo_inha') or '').strip(),
                m,
                (r.get('fecha_dof') or '').strip(),
            ])
        elif len(rfc) == 13:
            pf_count += 1
        else:
            sin_rfc += 1

    cruce_cmx = _cruce_cmx(por_rfc, idx_cmx)
    cruce_69b = [[rfc, nombres[rfc], sat_rfcs[rfc], len(por_rfc[rfc])]
                 for rfc in sorted(por_rfc) if rfc in sat_rfcs]

    salida_obj = {
        'corte': CORTE,
        'fuente': 'Secretaría Anticorrupción y Buen Gobierno, Directorio de Proveedores y Contratistas Sancionados',
        'url': URL_PORTAL,
        'api': URL_API,
        'sha256': sha,
        'nota': ('Solo incluye personas morales (RFC de 12 caracteres). Las personas físicas sancionadas '
                 'se cuentan en el resumen estadístico pero no se publican con nombre ni RFC (AGENTS.md §2 bis). '
                 'Aparecer en el Directorio y tener contratos en ComprasMX no prueba que se haya contratado '
                 'durante la inhabilitación: hay que comparar la fecha del contrato con la vigencia de la sanción.'),
        'resumen': {
            'expedientes': len(res),
            'expedientesMorales': sum(len(v) for v in por_rfc.values()),
            'empresasUnicas': len(por_rfc),
            'personasFisicasOcultas': pf_count,
            'sinRfcMoral': sin_rfc,
            'multasMdp': round(multa_tot / 1e6, 1),
            'multasMoralesMdp': round(multa_pm / 1e6, 1),
            'enComprasMx': len(cruce_cmx),
            'enSat69b': len(cruce_69b),
        },
        'campos': ['expediente', 'institucion', 'ley', 'inicio', 'fin', 'plazo', 'multa', 'dof'],
        'cruceComprasMx': cruce_cmx,
        'cruceSat69b': cruce_69b,
        'n': {rfc: nombres[rfc] for rfc in sorted(por_rfc)},
        'r': {rfc: por_rfc[rfc] for rfc in sorted(por_rfc)},
    }
    js = ('/* Generado por herramientas/anclar_sancionados.py. No editar a mano. */\n'
          'window.AUDIT_SANCIONADOS = ' + json.dumps(salida_obj, ensure_ascii=False, separators=(',', ':')) + ';\n')
    SALIDA.write_text(js, encoding='utf-8', newline='\n')
    r = salida_obj['resumen']
    print('sancionados.js: %d expedientes (%d de %d empresas morales, %d PF ocultas); multas $%s mdp; %d en ComprasMX y %d en 69-B' % (
        r['expedientes'], r['expedientesMorales'], r['empresasUnicas'], r['personasFisicasOcultas'],
        format(r['multasMdp'], ',.1f'), r['enComprasMx'], r['enSat69b']))


if __name__ == '__main__':
    main()
