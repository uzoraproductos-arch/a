#!/usr/bin/env python3
"""Las pruebas de la Mesa de Redacción Verificada del Noticiero (Ronda 50), sin red.

Corre con Node los mismos casos que `deno test supabase/pruebas/noticiero_test.ts`
(supabase/pruebas/noticiero_casos.ts): el lector de RSS y Atom (solo titular,
liga, fecha y extracto corto), el filtro de temas de dinero público, el que
quita lo repetido, el reparto entre los seis medios y el candado de cifras de
una nota, con un modelo de guion.

Además revisa aquí, en Python, que lo que no se prueba con Node siga en su
lugar: que la función solo publique por la base (nunca escribe «publicada»),
que la tabla rechace una nota publicada sin pasar el candado y que los temas
de la tabla sean los del filtro.

    python3 herramientas/prueba_noticiero.py
"""
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GUION = r'''
import fs from 'node:fs';
const raiz = process.env.AV_RAIZ + '/';
const N = await import(raiz + 'supabase/functions/_comun/noticiero.ts');
const { casos } = await import(raiz + 'supabase/pruebas/noticiero_casos.ts');
const s = fs.readFileSync(raiz + 'assets/auditor/js/asistente-base.js', 'utf8');
const i = s.indexOf('window.AUDITOR_BASE = '), j = s.lastIndexOf('};');
const out = { casos: [], temas: N.TEMAS, medios: N.MEDIOS.map((m) => m.nombre), campos: N.CAMPOS };
for (const [nombre, fn] of casos({ fichas: JSON.parse(s.slice(i + 'window.AUDITOR_BASE = '.length, j + 1)).fichas })) {
  try { await fn(); out.casos.push([nombre, null]); } catch (e) { out.casos.push([nombre, String(e && e.message || e)]); }
}
process.stdout.write(JSON.stringify(out));
'''


def lee(*ruta):
    with open(os.path.join(RAIZ, *ruta), encoding='utf-8') as f:
        return f.read()


def prueba():
    try:
        v = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip().lstrip('v').split('.')
        if (int(v[0]), int(v[1])) < (22, 18):
            sys.exit('prueba_noticiero: hace falta Node 22.18 o posterior (lee TypeScript sin compilar); aquí hay %s' % '.'.join(v))
    except (OSError, ValueError, IndexError):
        sys.exit('prueba_noticiero: no hay Node para correr los casos')
    r = subprocess.run(['node', '--disable-warning=ExperimentalWarning', '--input-type=module', '-e', GUION],
                       capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, AV_RAIZ=RAIZ))
    if r.returncode:
        sys.exit('prueba_noticiero: Node no pudo correr los casos\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    mal = [(n, e) for n, e in out['casos'] if e]
    for n, e in out['casos']:
        print('   %s  %s' % ('OK' if not e else 'MAL', n) + ('' if not e else '\n        ' + e))

    sql = lee('supabase', 'migrations', '20261128000003_noticiero.sql')
    fn = lee('supabase', 'functions', 'noticiero-agente', 'index.ts')
    # Los temas del filtro son los de la tabla.
    m = re.search(r"tema in \(([^)]*)\)", sql)
    if not m or sorted(re.findall(r"'(\w+)'", m.group(1))) != sorted(out['temas']):
        mal.append(('temas', 'la tabla y el filtro no traen los mismos temas'))
    # Los topes de cada texto son los de la tabla.
    for campo, tope in out['campos'].items():
        if not re.search(r"char_length\(%s\) (?:between \d+ and|<=) %d\b" % (campo, tope), sql):
            mal.append(('topes', 'el tope de %s (%d) no es el de la tabla' % (campo, tope)))
    # Visto bueno humano: la función nunca publica; la tabla no deja publicar sin candado ni sin es_admin().
    if re.search(r"['\"]publicada['\"]", fn):
        mal.append(('visto bueno', 'la función noticiero-agente no debe escribir el estado «publicada»'))
    if 'noticiero_publicada_con_candado check (estado <> \'publicada\' or (cifras_ok' not in sql:
        mal.append(('candado', 'la tabla ya no rechaza una nota publicada sin candado'))
    cuerpo = sql[sql.index('function public.noticiero_estado'):]
    if 'if not public.es_admin() then' not in cuerpo[:600]:
        mal.append(('visto bueno', 'noticiero_estado() ya no pide es_admin()'))
    # Legal: la función solo lee los feeds de MEDIOS; nunca abre la liga de una nota.
    if re.search(r'fetch\(\s*(?:n|o|nota)\.url', fn) or 'fetch(o.url' in fn:
        mal.append(('legal', 'la función no debe abrir la página de una nota'))
    # El panel dice los mismos medios, temas y estados que la función y la tabla.
    sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
    import acceso
    if acceso.MEDIOS_NT != out['medios']:
        mal.append(('panel', 'los medios del panel no son los del radar'))
    if sorted(t for t, _ in acceso.TEMAS_NT) != sorted(out['temas']):
        mal.append(('panel', 'los temas del panel no son los del filtro'))
    m = re.search(r"estado in \(([^)]*)\)", sql)
    if not m or re.findall(r"'(\w+)'", m.group(1)) != [e for e, _ in acceso.ESTADOS_NT]:
        mal.append(('panel', 'los estados del panel no son los de la tabla'))
    if len(out['medios']) != 6:
        mal.append(('medios', 'el radar debe leer seis medios y trae %d' % len(out['medios'])))
    if mal:
        sys.exit('prueba_noticiero: %d fallas\n' % len(mal) + '\n'.join('  %s: %s' % x for x in mal))
    print('prueba_noticiero: %d casos bien; %d medios, %d temas, y la función no publica sola' % (len(out['casos']), len(out['medios']), len(out['temas'])))


if __name__ == '__main__':
    prueba()
