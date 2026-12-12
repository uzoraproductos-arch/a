#!/usr/bin/env python3
"""Las pruebas de las cuentas, la billetera en la nube y los pagos con Mercado Pago (Ronda 86), sin red.

Corre con Node los mismos casos que `deno test supabase/pruebas/pagos_mp_test.ts` (supabase/pruebas/pagos_mp_casos.ts):
la firma HMAC de las notificaciones (válida e inválida), el rechazo de un monto alterado, de otra moneda y de un pago
que no está aprobado, y que el mismo pago reenviado se acredita una sola vez.

Además revisa aquí, en Python:

  * paridad exacta con `monetizacion.PRECIO_FUNDADOR`: el catálogo de la función (precio y tokens de cada paquete y
    plan), el interruptor y la tabla de costos de la base (`billetera_tabla`): un peso o un token de diferencia detiene
    la revisión;
  * el servidor nunca acepta un monto del navegador, y las funciones no escriben un saldo directo (solo llaman a las
    funciones de la base) ni escriben en la bitácora la llave, la firma o un correo;
  * nadie escribe directo en las tablas de saldos y pagos (sin políticas de escritura, permisos revocados), y las
    pruebas de aislamiento, conciliación única e idempotencia están en `supabase/pruebas/permisos.sql`, que corre
    `prueba_base_datos.py` en un PostgreSQL real;
  * con MONETIZACION apagado, ninguna página pública trae un botón de comprar o de pagar; la prueba de pagos solo está
    en el panel de la administración;
  * el aviso de privacidad explica la cuenta, la billetera y los pagos (#cuentas-pagos) y lo que queda en el navegador;
  * el flujo «Sube la base de datos» despliega las dos funciones.

    python3 herramientas/prueba_pagos_mp.py
"""
import glob
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monetizacion  # noqa: E402

GUION = r'''
const raiz = process.env.AV_RAIZ + '/';
const C = await import(raiz + 'supabase/functions/_comun/catalogo_mp.ts');
const { casos } = await import(raiz + 'supabase/pruebas/pagos_mp_casos.ts');
const out = { casos: [], catalogo: C.CATALOGO, publico: C.MONETIZACION_PUBLICA, moneda: C.MONEDA };
for (const [nombre, fn] of casos()) {
  try { await fn(); out.casos.push([nombre, null]); } catch (e) { out.casos.push([nombre, String(e && e.message || e)]); }
}
process.stdout.write(JSON.stringify(out));
'''
MIGRACION = '20261212000001_cuentas_pagos.sql'
TABLAS = ('cuentas_billetera', 'movimientos_tokens', 'pagos_mp')


def lee(*ruta):
    with open(os.path.join(RAIZ, *ruta), encoding='utf-8') as f:
        return f.read()


def prueba():
    try:
        v = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip().lstrip('v').split('.')
        if (int(v[0]), int(v[1])) < (22, 18):
            sys.exit('prueba_pagos_mp: hace falta Node 22.18 o posterior; aquí hay %s' % '.'.join(v))
    except (OSError, ValueError, IndexError):
        sys.exit('prueba_pagos_mp: no hay Node para correr los casos')
    r = subprocess.run(['node', '--disable-warning=ExperimentalWarning', '--input-type=module', '-e', GUION],
                       capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, AV_RAIZ=RAIZ))
    if r.returncode:
        sys.exit('prueba_pagos_mp: Node no pudo correr los casos\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    mal = ['caso «%s»: %s' % (n, e) for n, e in out['casos'] if e]
    if len(out['casos']) < 15:
        mal.append('hay menos casos de los esperados (%d)' % len(out['casos']))

    # 1. Paridad con la tabla del Precio Fundador.
    F = monetizacion.PRECIO_FUNDADOR
    if out['catalogo'] != monetizacion.catalogo_mp():
        mal.append('el catálogo de la función no es el de PRECIO_FUNDADOR: corre python3 herramientas/apartados.py')
    for x in F['paquetes']:
        p = out['catalogo'].get(x['id'], {})
        if (p.get('tipo'), p.get('precio'), p.get('tokens')) != ('paquete', x['precio'], x['tokens']):
            mal.append('el paquete %s no cuesta o no da lo que dice PRECIO_FUNDADOR' % x['id'])
    for x in F['planes']:
        p = out['catalogo'].get(x['id'], {})
        if (p.get('tipo'), p.get('precio'), p.get('tokens')) != ('plan', x['precio'], x['tokens_mes']):
            mal.append('el plan %s no cuesta o no da lo que dice PRECIO_FUNDADOR' % x['id'])
    if out['publico'] is not monetizacion.MONETIZACION:
        mal.append('el interruptor de la función no es el de monetizacion.MONETIZACION')
    if out['moneda'] != 'MXN':
        mal.append('la moneda del catálogo no es MXN')
    sql = lee('supabase', 'migrations', MIGRACION)
    m = re.search(r'insert into public\.billetera_tabla \(clave, valor\) values(.*?);', sql, re.S)
    tabla = {k: int(n) for k, n in re.findall(r"\('([a-z_]+)',\s*(\d+)\)", m.group(1))} if m else {}
    otras = [os.path.basename(a) for a in sorted(glob.glob(os.path.join(RAIZ, 'supabase', 'migrations', '*.sql')))
             if os.path.basename(a) != MIGRACION and 'billetera_tabla' in lee('supabase', 'migrations', os.path.basename(a))]
    if otras:
        mal.append('otra migración toca billetera_tabla (%s): esta prueba debe leer también sus valores' % ', '.join(otras))
    cfg = monetizacion.tokens_config()
    esperado = dict(cfg['costo'], bienvenida=cfg['bienvenida'])
    if tabla != esperado:
        mal.append('billetera_tabla de la base (%s) no es la tabla del Precio Fundador (%s): hace falta una migración que la actualice' % (tabla, esperado))
    planes = sorted(p['id'] for p in F['planes'])
    chk = re.search(r"plan_activo\s+text[^\n]*check \(plan_activo in \(([^)]*)\)\)", sql)
    if not chk or sorted(re.findall(r"'(\w+)'", chk.group(1))) != sorted(['libre'] + planes):
        mal.append('los planes de cuentas_billetera no son «libre» más los de PRECIO_FUNDADOR')
    if sorted(re.findall(r"'(\w+)'", re.search(r"i\.producto_id in \(([^)]*)\)", sql).group(1))) != planes:
        mal.append('billetera_acredita_pago no activa los mismos planes de PRECIO_FUNDADOR')

    # 2. Las funciones: sin montos del navegador, sin escribir saldos, sin secretos en la bitácora.
    chk_ts, hook_ts, comun = (lee('supabase', 'functions', *x) for x in (('mp-checkout', 'index.ts'), ('mp-webhook', 'index.ts'), ('_comun', 'pagos_mp.ts')))
    if re.search(r'j\??\.(monto|precio|price|amount|unit_price|tokens|transaction_amount)\b', chk_ts):
        mal.append('mp-checkout lee un monto o unos tokens de lo que manda el navegador')
    if 'producto(id)' not in chk_ts or 'p.precio' not in chk_ts:
        mal.append('mp-checkout no toma el precio del catálogo')
    for nombre, t in (('mp-checkout', chk_ts), ('mp-webhook', hook_ts)):
        tocadas = set(re.findall(r'\.from\("(\w+)"\)', t))
        if tocadas - {'pagos_mp', 'administradores'} or re.search(r'\.from\("(cuentas_billetera|movimientos_tokens)"\)', t):
            mal.append('%s toca una tabla que no debe (%s): el saldo solo lo mueven las funciones de la base' % (nombre, ', '.join(sorted(tocadas))))
        if re.search(r'\.from\("pagos_mp"\)\s*\.(update|delete|upsert)', t):
            mal.append('%s cambia o borra un pago directo' % nombre)
        for linea in re.findall(r'console\.\w+\([^\n]*', t):
            if re.search(r'\b(token|secreto|jwt|correo|email|firma)\b(?!\))', re.sub(r'"[^"]*"', '""', linea)):
                mal.append('%s escribe en la bitácora un dato que no debe: %s' % (nombre, linea[:80]))
    if 'procesa(' not in hook_ts or 'firmaValida' not in comun or "estado: 401" not in comun:
        mal.append('mp-webhook no valida la firma antes de atender')
    if comun.index('firmaValida(m.secreto') > comun.index('m.consulta('):
        mal.append('procesa() consulta a Mercado Pago antes de validar la firma')
    if 'MONETIZACION_PUBLICA' not in chk_ts or 'esPrueba' not in chk_ts:
        mal.append('mp-checkout no respeta el interruptor ni el modo pruebas')

    # 3. La base: nadie escribe directo.
    if not re.search(r'revoke all on public\.cuentas_billetera, public\.movimientos_tokens, public\.pagos_mp, public\.canjes_acreditados from anon, authenticated', sql):
        mal.append('la migración no revoca los permisos de las tablas de saldos y pagos')
    for tb in TABLAS:
        if re.search(r'create policy[^;]*on public\.%s\s+for (insert|update|delete|all)' % tb, sql):
            mal.append('%s tiene una política de escritura' % tb)
        if not re.search(r'alter table public\.%s enable row level security' % tb, sql):
            mal.append('%s no tiene seguridad por renglón' % tb)
    if re.search(r'grant (insert|update|delete|all)[^;]*public\.(%s)' % '|'.join(TABLAS), sql):
        mal.append('la migración da permiso de escritura sobre saldos o pagos')
    for fn in ('billetera_acredita_pago', 'billetera_apunta', 'pago_mp_estado'):
        if re.search(r'grant execute on function[^;]*public\.%s\([^;]*to (anon|authenticated)' % fn, sql):
            mal.append('%s se puede llamar desde la página' % fn)
    perm = lee('supabase', 'pruebas', 'permisos.sql')
    for frase in ('la conciliación llega a la bienvenida más su código, no a lo que diga el navegador', 'y es una sola vez: abrir de nuevo no suma nada',
                  'el mismo pase no da el código a una segunda cuenta', 'que una cuenta se ponga saldo', 'cada quien ve solo su billetera',
                  'el mismo pago reenviado no acredita otra vez', 'sin saldo suficiente no se cobra', 'ni la llave de servicio cambia el libro'):
        if frase not in perm:
            mal.append('falta en permisos.sql la prueba «%s»' % frase)

    # 4. Lo público: sin botones de pago mientras el interruptor esté apagado.
    if not monetizacion.MONETIZACION:
        for a in sorted(glob.glob(os.path.join(RAIZ, '*.html'))):
            n = os.path.basename(a)
            t = lee(n)
            if n != 'administracion-codigos.html' and ('data-ac-mp' in t or 'mp-checkout' in t):
                mal.append('%s trae la prueba de pagos, que es solo del panel' % n)
            if n in ('servicios.html', 'mi-cuenta.html') and re.search(r'<(a|button)\b[^>]*>\s*(?:<[^>]+>\s*)*(Comprar|Pagar)\b', t):
                mal.append('%s tiene un botón de comprar o pagar con MONETIZACION apagado' % n)
        if 'Los pagos en línea todavía no están abiertos' not in lee('mi-cuenta.html'):
            mal.append('mi-cuenta.html no dice que los pagos en línea no están abiertos')
    panel = lee('administracion-codigos.html')
    if sorted(re.findall(r'data-ac-mp="(\w+)"', panel)) != sorted(out['catalogo']) or 'ac-hoja-pagos' not in panel:
        mal.append('el panel no trae la hoja «Pagos» con la prueba de cada producto')
    if monetizacion.montos_fuera(panel) or monetizacion.montos_fuera(lee('mi-cuenta.html')):
        mal.append('el panel o mi-cuenta.html traen un monto fuera de la marca del Precio Fundador')

    # 5. El aviso de privacidad.
    aviso = lee('aviso-de-privacidad.html')
    for frase in ('id="cuentas-pagos"', 'Mercado Pago', 'nunca lo ve ni lo guarda', 'Cómo darte de baja', 'hoy no se emite ni se promete', 'av-cuenta', 'av-cuenta-espera',
                  'La cuenta es opcional'):
        if frase not in aviso:
            mal.append('el aviso de privacidad no dice «%s»' % frase)

    # 6. El despliegue.
    flujo, conf = lee('.github', 'workflows', 'base-de-datos.yml'), lee('supabase', 'config.toml')
    for fn in ('mp-checkout', 'mp-webhook'):
        if 'functions deploy %s ' % fn not in flujo:
            mal.append('el flujo «Sube la base de datos» no despliega %s' % fn)
        if '[functions.%s]' % fn not in conf:
            mal.append('supabase/config.toml no declara %s' % fn)
    js = lee('assets', 'auditor', 'js', 'tokens.js')
    if "nube('cobra', c, k)" not in js or 'cuenta.js' not in js:
        mal.append('tokens.js no refleja el gasto en la cuenta')

    if mal:
        sys.exit('prueba_pagos_mp: FALLA\n  - ' + '\n  - '.join(mal))
    print('prueba_pagos_mp: %d casos sin red; el catálogo (%d productos) y la tabla de la base son los de PRECIO_FUNDADOR; '
          'nadie escribe saldos directo y lo público sigue sin botones de pago' % (len(out['casos']), len(out['catalogo'])))


if __name__ == '__main__':
    prueba()
