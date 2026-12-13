#!/usr/bin/env python3
"""Las pruebas del agente lector de auditor-ia (Ola 4, entrega B, Ronda 42), sin red.

Corre con Node los mismos casos que `deno test supabase/pruebas/agente_test.ts`
(supabase/pruebas/agente_casos.ts) contra la base publicada del repositorio:
las fichas de asistente-base.js y los datos de docs/fiscal-2027/ y docs/pld-2027/.
Revisa las herramientas de búsqueda, el tope de rondas y el candado de cifras
(sinDocumento) sobre las salidas del modo agente, con un modelo de guion.

Además cuenta aquí, en Python, los datos de docs/fiscal-2027/ y exige que el
agente vea exactamente los mismos: ni uno menos, ni un pendiente con valor.

    python3 herramientas/prueba_agente.py
"""
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVOS = ['tarifas-y-topes', 'reforma-2027', 'fiscalizacion-y-plazos', 'calendario-y-pendientes-2027']

GUION = r'''
import fs from 'node:fs';
const raiz = process.env.AV_RAIZ + '/';
const A = await import(raiz + 'supabase/functions/_comun/agente.ts');
const { casos } = await import(raiz + 'supabase/pruebas/agente_casos.ts');
const C = await import(raiz + 'supabase/functions/_comun/catalogo_herramientas.ts');
const s = fs.readFileSync(raiz + 'assets/auditor/js/asistente-base.js', 'utf8');
const i = s.indexOf('window.AUDITOR_BASE = '), j = s.lastIndexOf('};');
const lee = (n) => JSON.parse(fs.readFileSync(raiz + 'docs/fiscal-2027/' + n + '.json', 'utf8'));
const base = {
  fichas: A.fichasPublicadas(JSON.parse(s.slice(i + 'window.AUDITOR_BASE = '.length, j + 1))),
  archivos: Object.fromEntries(A.ARCHIVOS_FISCALES.map((n) => [n, lee(n)])),
  fuentes: lee('fuentes').fuentes,
  pld: JSON.parse(fs.readFileSync(raiz + 'docs/pld-2027/' + A.ARCHIVO_PLD + '.json', 'utf8')),
};
const ctx = A.contexto(base.fichas, base.archivos, base.fuentes, base.pld);
const out = {
  casos: [], datos: A.datosFiscales(base.archivos).map((d) => [d.id, d.estado]), archivos: A.ARCHIVOS_FISCALES,
  pld: A.datosAntilavado(base.pld).map((d) => [d.id, d.estado]), archivoPld: A.ARCHIVO_PLD, grupos: A.GRUPOS_PLD, uma: [A.UMA_PLD, ctx.uma],
  pesos: A.datosAntilavado(base.pld).flatMap((d) => A.pesosPld(d, ctx.uma).map(([k, , p]) => [d.id, k, p])),
  modos: A.MODOS_CHAT, catalogo: C.CATALOGO_HERRAMIENTAS, dimensiones: C.DIMENSIONES, temas: base.fichas.filter((f) => f.t === 'tema'),
  herramientas: A.HERRAMIENTAS.map((h) => h.name),
};
for (const [nombre, fn] of casos(base)) {
  try { await fn(); out.casos.push([nombre, null]); } catch (e) { out.casos.push([nombre, String(e && e.message || e)]); }
}
process.stdout.write(JSON.stringify(out));
'''


def datos_python():
    """Los datos de la base fiscal, contados sin pasar por el agente."""
    out = []
    for n in ARCHIVOS:
        with open(os.path.join(RAIZ, 'docs', 'fiscal-2027', n + '.json'), encoding='utf-8') as f:
            j = json.load(f)
        for lista in j.values():
            if isinstance(lista, list):
                out += [[x['id'], x['estado']] for x in lista if isinstance(x, dict) and 'id' in x and 'concepto' in x]
    return out


def pld_python():
    """La base antilavado contada con antilavado.py: sus datos, la UMA que usa y cada umbral o multa en pesos."""
    sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
    import antilavado as al
    import asistente
    import pld_simulador as ps
    doc = al._base()['doc']
    grupos = list(al.GRUPOS) + ['pendientes']
    datos = [['pld-' + x['id'], x['estado']] for g in grupos for x in doc[g]]
    pesos = [['pld-' + x['id'], k, ps.r2(v * al.uma())] for g in grupos for x in doc[g]
             for k, v in (x.get('valor') or {}).items() if k.startswith('veces_') and isinstance(v, (int, float))]
    return {'archivo': os.path.splitext(os.path.basename(al.BASE))[0], 'grupos': grupos, 'datos': datos, 'pesos': pesos,
            'uma': [al._base()['uma']['id'], al.uma()], 'umbral': [['pld-' + x['id'], al.pesos(x['id'])] for x in doc['umbrales']],
            'modos': sorted(m[0] for m in asistente.MODOS)}


def prueba():
    try:
        v = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip().lstrip('v').split('.')
        if (int(v[0]), int(v[1])) < (22, 18):
            sys.exit('prueba_agente: hace falta Node 22.18 o posterior (lee TypeScript sin compilar); aquí hay %s' % '.'.join(v))
    except (OSError, ValueError, IndexError):
        sys.exit('prueba_agente: no hay Node para correr los casos')
    r = subprocess.run(['node', '--disable-warning=ExperimentalWarning', '--input-type=module', '-e', GUION],
                       capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, AV_RAIZ=RAIZ))
    if r.returncode:
        sys.exit('prueba_agente: Node no pudo correr los casos\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    mal = [(n, e) for n, e in out['casos'] if e]
    for n, e in out['casos']:
        print('   %s  %s' % ('OK' if not e else 'MAL', n) + ('' if not e else '\n        ' + e))
    if out['archivos'] != ARCHIVOS:
        mal.append(('archivos', 'el agente lee %s y la prueba %s' % (out['archivos'], ARCHIVOS)))
    py = datos_python()
    if out['datos'] != py:
        mal.append(('datos', 'el agente ve %d datos y docs/fiscal-2027/ trae %d' % (len(out['datos']), len(py))))
    pl = pld_python()
    if [out['archivoPld'], out['grupos']] != [pl['archivo'], pl['grupos']]:
        mal.append(('pld', 'el agente lee %s %s y antilavado.py %s %s' % (out['archivoPld'], out['grupos'], pl['archivo'], pl['grupos'])))
    if out['pld'] != pl['datos']:
        mal.append(('pld', 'el agente ve %d datos antilavado y docs/pld-2027/ trae %d' % (len(out['pld']), len(pl['datos']))))
    if out['uma'] != pl['uma']:
        mal.append(('uma', 'el agente pasa a pesos con %s y antilavado.py con %s' % (out['uma'], pl['uma'])))
    if out['pesos'] != pl['pesos'] or not pl['pesos']:
        mal.append(('pesos', 'los pesos del agente no son los de Python (veces × UMA)'))
    aviso = dict((i, p) for i, k, p in out['pesos'] if k == 'veces_uma_diaria')
    if any(aviso.get(i) != p for i, p in pl['umbral']):
        mal.append(('pesos', 'un umbral en pesos no coincide con antilavado.pesos()'))
    if sorted(out['modos']) != pl['modos']:
        mal.append(('modos', 'el agente acepta %s y el chat tiene %s' % (out['modos'], pl['modos'])))
    # Ronda 98: el catálogo de lo que el agente recomienda y los temas que solo lee él, iguales a los de Python.
    import catalogo_agente
    import fundamentos
    cat = catalogo_agente.prueba()
    if out['catalogo'] != cat or out['dimensiones'] != catalogo_agente.dimensiones():
        mal.append(('catalogo', 'el agente recomienda de un catálogo que no es el de catalogo_agente.py'))
    if out['temas'] != json.loads(json.dumps(fundamentos.fichas_agente())):
        mal.append(('temas', 'los temas de asistente-base.js (agente) no son los de fundamentos.fichas_agente(): regenera el sitio'))
    for arch in ('supabase/functions/_comun/agente.ts', 'supabase/functions/auditor-ia/index.ts'):
        t = open(os.path.join(RAIZ, arch), encoding='utf-8').read()
        if re.search(r'\baplicaci(ón|ones)\b', t.replace('nunca «aplicaciones»', '')):
            mal.append(('vocabulario', '%s vuelve a decir «aplicación»: de cara al lector son Herramientas' % arch))
    priv = open(os.path.join(RAIZ, 'aviso-de-privacidad.html'), encoding='utf-8').read()
    if 'recomendar' not in priv.split('id="ia"', 1)[-1][:6000]:
        mal.append(('aviso', 'el aviso de privacidad (#ia) no dice que la IA recomienda páginas de un catálogo de la plataforma'))
    if mal:
        sys.exit('prueba_agente: %d fallas\n' % len(mal) + '\n'.join('  %s: %s' % x for x in mal))
    pend = sum(1 for _, e in py if e == 'pendiente')
    print('prueba_agente: %d casos bien; el agente ve los %d datos de la base fiscal (%d pendientes) y los %d de la antilavado (%d en pesos, iguales a los de Python), '
          '%d temas de despacho y un catálogo de %d páginas para recomendar, con %d herramientas de solo lectura'
          % (len(out['casos']), len(py), pend, len(pl['datos']), len(pl['pesos']), len(out['temas']), len(cat), len(out['herramientas'])))


if __name__ == '__main__':
    prueba()
