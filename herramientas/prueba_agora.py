#!/usr/bin/env python3
"""Las pruebas de El Ágora en vivo (Ronda 63), sin red.

Corre con Node los mismos casos que `deno test supabase/pruebas/agora_test.ts`
(supabase/pruebas/agora_casos.ts): el segundo candado contra datos personales
(limpia() y traeIdentidad()), el seudónimo, la fuente, los topes y lo que la
función acepta de un hilo, una réplica y un reporte.

Además revisa aquí, en Python, lo que no se prueba con Node:

  * moderación previa: la función «agora» nunca escribe un estado, las tablas
    nacen «pendiente» y solo agora_modera() y agora_fija(), con es_admin(),
    publican y fijan;
  * los tres candados dicen lo mismo: las posturas, los temas, los tipos, los
    motivos y los topes de la función son los de las tablas, los del
    compositor (apartados.py) y los del panel (acceso.py);
  * la página ya no dice «Versión de prueba» ni «solo en tu navegador», y el
    aviso de privacidad explica qué se guarda y cómo pedir el retiro.

    python3 herramientas/prueba_agora.py
"""
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIGRACION = ('supabase', 'migrations', '20261204000001_agora.sql')

GUION = r'''
const raiz = process.env.AV_RAIZ + '/';
const A = await import(raiz + 'supabase/functions/_comun/agora.ts');
const { casos } = await import(raiz + 'supabase/pruebas/agora_casos.ts');
const out = { casos: [], posturas: A.POSTURAS, temas: A.TEMAS, tipos: A.TIPOS, motivos: A.MOTIVOS, topes: A.TOPES };
for (const [nombre, fn] of casos()) {
  try { await fn(); out.casos.push([nombre, null]); } catch (e) { out.casos.push([nombre, String(e && e.message || e)]); }
}
process.stdout.write(JSON.stringify(out));
'''


def lee(*ruta):
    with open(os.path.join(RAIZ, *ruta), encoding='utf-8') as f:
        return f.read()


def lista(sql, columna):
    """Los valores que la tabla admite en una columna: «columna in ('a', 'b')»."""
    m = re.search(r"%s in \(([^)]*)\)" % columna, sql)
    return re.findall(r"'(\w+)'", m.group(1)) if m else []


def prueba():
    try:
        v = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip().lstrip('v').split('.')
        if (int(v[0]), int(v[1])) < (22, 18):
            sys.exit('prueba_agora: hace falta Node 22.18 o posterior (lee TypeScript sin compilar); aquí hay %s' % '.'.join(v))
    except (OSError, ValueError, IndexError):
        sys.exit('prueba_agora: no hay Node para correr los casos')
    r = subprocess.run(['node', '--disable-warning=ExperimentalWarning', '--input-type=module', '-e', GUION],
                       capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, AV_RAIZ=RAIZ))
    if r.returncode:
        sys.exit('prueba_agora: Node no pudo correr los casos\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    mal = [(n, e) for n, e in out['casos'] if e]
    for n, e in out['casos']:
        print('   %s  %s' % ('OK' if not e else 'MAL', n) + ('' if not e else '\n        ' + e))

    sql = lee(*MIGRACION)
    fn = lee('supabase', 'functions', 'agora', 'index.ts')
    js = lee('assets', 'auditor', 'js', 'agora.js')

    # Moderación previa. La función nunca nombra un estado de publicación: no puede aprobar nada.
    if re.search(r"['\"](?:publicado|rechazado|oculto)['\"]", fn) or re.search(r"\bfijado\b", fn):
        mal.append(('moderación previa', 'la función agora no debe escribir un estado ni fijar un debate'))
    if re.search(r"\.from\(", fn):
        mal.append(('moderación previa', 'la función agora solo llama a las funciones de la base (rpc), nunca escribe directo en una tabla'))
    for tabla in ('agora_hilos', 'agora_replicas'):
        cuerpo = sql[sql.index('create table public.%s' % tabla):]
        if "estado         text not null default 'pendiente'" not in cuerpo[:400]:
            mal.append(('moderación previa', '%s ya no nace «pendiente»' % tabla))
    for alta in ('agora_anota_hilo', 'agora_anota_replica'):
        cuerpo = sql[sql.index('function public.%s' % alta):]
        cuerpo = cuerpo[:cuerpo.index('$$;')]
        if re.search(r"insert into public\.agora_\w+ \([^)]*\b(?:estado|fijado|publicado_en|apoyos)\b", cuerpo):
            mal.append(('moderación previa', '%s() no debe poner estado, fijado ni fecha de publicación' % alta))
    for f in ('agora_cola', 'agora_modera', 'agora_fija', 'agora_reporte_atiende'):
        cuerpo = sql[sql.index('function public.%s' % f):]
        if 'if not public.es_admin() then' not in cuerpo[:500]:
            mal.append(('moderación previa', '%s() ya no pide es_admin()' % f))
    if "for select to anon, authenticated using (estado = 'publicado')" not in sql:
        mal.append(('RLS', 'el público ya no lee solo los hilos publicados'))
    m = re.search(r"grant select \(([^)]*)\)\s+on public\.agora_hilos to anon", sql)
    if not m or 'nota_admin' in m.group(1) or 'creado_en' in m.group(1):
        mal.append(('RLS', 'el público no debe leer la nota de la administración de un hilo'))
    if re.search(r"grant (?:insert|update|delete)[^;]*agora_", sql):
        mal.append(('RLS', 'nadie escribe directo en las tablas del Ágora'))
    for f in ('agora_muro', 'agora_anota_hilo', 'agora_anota_replica', 'agora_apoya', 'agora_reporta', 'agora_estados'):
        if not re.search(r"grant execute on function[^;]*public\.%s\([^;]*to service_role;" % f, sql):
            mal.append(('RLS', '%s() debe ser solo de la llave de servicio' % f))

    # Los tres candados dicen lo mismo.
    if lista(sql, 'postura') != out['posturas']:
        mal.append(('posturas', 'la tabla y la función no traen las mismas posturas'))
    if lista(sql, 'tema_id') != out['temas']:
        mal.append(('temas', 'la tabla y la función no traen los mismos temas'))
    if lista(sql, 'tipo') != out['tipos']:
        mal.append(('tipos', 'la tabla y la función no traen los mismos tipos de réplica'))
    if lista(sql, 'motivo') != out['motivos']:
        mal.append(('motivos', 'la tabla y la función no traen los mismos motivos de reporte'))
    topes = out['topes']
    for expr, (a, b) in (('char_length(tesis) between %d and %d', topes['tesis']), ('char_length(contenido) between %d and %d', topes['contenido']),
                         ('char_length(contenido) between %d and %d', topes['replica'])):
        if expr % (a, b) not in sql:
            mal.append(('topes', 'la tabla no trae «%s»' % (expr % (a, b))))
    if 'char_length(detalle) <= %d' % topes['detalle'][1] not in sql or 'char_length(fuente_url) <= %d' % topes['fuente'][1] not in sql:
        mal.append(('topes', 'el tope del detalle o de la fuente no es el de la tabla'))

    sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
    import acceso
    import apartados
    if [t[0] for t in apartados.AGORA_TEMAS] != out['temas']:
        mal.append(('temas', 'AGORA_TEMAS de apartados.py no son los temas de la función'))
    if [apartados.AGORA_SERVIDOR_POSTURA.get(p, p) for p in apartados.AGORA_COMPONE] != out['posturas']:
        mal.append(('posturas', 'AGORA_COMPONE de apartados.py no da las posturas de la función'))
    if [m[0] for m in apartados.AGORA_MOTIVOS] != out['motivos']:
        mal.append(('motivos', 'AGORA_MOTIVOS de apartados.py no son los motivos de la función'))
    if [t[0] for t in apartados.AGORA_TIPOS] != out['tipos']:
        mal.append(('tipos', 'AGORA_TIPOS de apartados.py no son los tipos de réplica de la función'))
    if [e for e, _ in acceso.ESTADOS_AG] != lista(sql, 'estado'):
        mal.append(('panel', 'los estados del panel no son los de la tabla'))
    if [m for m, _ in acceso.MOTIVOS_AG] != out['motivos']:
        mal.append(('panel', 'los motivos del panel no son los de la tabla'))
    if 'agora' not in [h[0] for h in acceso.HOJAS]:
        mal.append(('panel', 'falta la hoja «Ágora» en HOJAS'))

    # El frente: muro compartido, aviso de revisión y sin el letrero viejo.
    for pagina in ('agora.html', 'participa.html'):
        html = lee(pagina)
        if 'Versión de prueba' in html or 'solo en tu navegador</b>: nadie más lo ve' in html:
            mal.append(('frente', '%s todavía dice «Versión de prueba · solo en tu navegador»' % pagina))
        if 'moderación previa' not in html.lower() and 'revisión antes de publicarse' not in html:
            mal.append(('frente', '%s no dice que hay revisión antes de publicar' % pagina))
    if 'Recibido: pasa a revisión antes de publicarse en el muro' not in js:
        mal.append(('frente', 'agora.js no confirma «Recibido: pasa a revisión antes de publicarse en el muro»'))
    if "/agora'" not in js and '/agora"' not in js:
        mal.append(('frente', 'agora.js no llama a la función agora'))
    if 'innerHTML' in js and 'esc(' not in js:
        mal.append(('frente', 'agora.js debe escapar lo que pinta'))
    aviso = lee('aviso-de-privacidad.html')
    if 'id="agora"' not in aviso or 'seudónimo' not in aviso or 'retir' not in aviso:
        mal.append(('aviso', 'el aviso de privacidad no explica qué guarda el Ágora y cómo pedir el retiro'))
    cfg = lee('supabase', 'config.toml')
    if '[functions.agora]' not in cfg:
        mal.append(('despliegue', 'falta [functions.agora] en supabase/config.toml'))
    if 'functions deploy agora ' not in lee('.github', 'workflows', 'base-de-datos.yml'):
        mal.append(('despliegue', 'el flujo «Sube la base de datos» no sube la función agora'))
    if mal:
        sys.exit('prueba_agora: %d fallas\n' % len(mal) + '\n'.join('  %s: %s' % x for x in mal))
    print('prueba_agora: %d casos bien; %d temas, %d posturas, y la función no publica sola' % (len(out['casos']), len(out['temas']), len(out['posturas'])))


if __name__ == '__main__':
    prueba()
