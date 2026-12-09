#!/usr/bin/env python3
"""Las pruebas de las alertas por correo (Ronda 72), sin red.

Corre con Node los mismos casos que `deno test supabase/pruebas/alertas_test.ts` (supabase/pruebas/alertas_casos.ts):
qué correo y qué temas se aceptan, la forma de la llave y el texto de los dos correos.

Además revisa aquí, en Python:

  * los temas son los mismos en la tabla, en la función y en el recuadro (alertas.py);
  * nadie lee la tabla desde la página: sin políticas y sin permisos para anon ni authenticated, y las funciones de
    alta, confirmación y baja son solo de la llave de servicio; el conteo pide es_admin();
  * la función nunca escribe directo en una tabla, no escribe en la bitácora un correo ni una llave, y el resumen de la
    administración solo lleva conteos;
  * el recuadro está en el Noticiero y en el Centro de Investigaciones, y el aviso de privacidad explica qué se guarda,
    la doble confirmación, Resend y la baja en un clic (#alertas);
  * el flujo «Sube la base de datos» despliega la función y el del radar pide el resumen;
  * el Canal de WhatsApp: vacío no pinta nada; con una liga que no es del canal, la generación se detiene.

    python3 herramientas/prueba_alertas.py
"""
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alertas  # noqa: E402

GUION = r'''
const raiz = process.env.AV_RAIZ + '/';
const A = await import(raiz + 'supabase/functions/_comun/alertas.ts');
const { casos } = await import(raiz + 'supabase/pruebas/alertas_casos.ts');
const out = { casos: [], temas: A.TEMAS, nombres: A.TEMA_NOMBRE, pagina: A.PAGINA };
for (const [nombre, fn] of casos()) {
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
            sys.exit('prueba_alertas: hace falta Node 22.18 o posterior; aquí hay %s' % '.'.join(v))
    except (OSError, ValueError, IndexError):
        sys.exit('prueba_alertas: no hay Node para correr los casos')
    r = subprocess.run(['node', '--disable-warning=ExperimentalWarning', '--input-type=module', '-e', GUION],
                       capture_output=True, text=True, cwd=RAIZ, env=dict(os.environ, AV_RAIZ=RAIZ))
    if r.returncode:
        sys.exit('prueba_alertas: Node no pudo correr los casos\n' + r.stderr[-3000:])
    out = json.loads(r.stdout)
    mal = [(n, e) for n, e in out['casos'] if e]
    for n, e in out['casos']:
        print('   %s  %s' % ('OK' if not e else 'MAL', n) + ('' if not e else '\n        ' + e))

    sql = lee(*alertas.MIGRACION)
    fn = lee('supabase', 'functions', 'alertas', 'index.ts')
    js = lee('assets', 'auditor', 'js', 'alertas.js')

    # Los temas, en los tres sitios.
    m = re.search(r"temas <@ array\[([^\]]*)\]", sql)
    de_tabla = re.findall(r"'(\w+)'", m.group(1)) if m else []
    de_py = [t[0] for t in alertas.TEMAS]
    if not (de_tabla == out['temas'] == de_py):
        mal.append(('temas', 'la tabla, la función y el recuadro no traen los mismos temas: %s / %s / %s' % (de_tabla, out['temas'], de_py)))
    if {t[0]: t[1] for t in alertas.TEMAS} != out['nombres']:
        mal.append(('temas', 'el nombre de un tema no es el mismo en el recuadro y en el correo'))
    if out['pagina'] != alertas.PAGINA:
        mal.append(('ligas', 'las ligas del correo no llegan a la página del recuadro'))

    # La tabla: solo los cinco datos, y nadie la lee desde la página.
    cuerpo = sql[sql.index('create table public.suscriptores_alertas'):]
    cuerpo = cuerpo[:cuerpo.index(');')]
    cols = re.findall(r'^\s{2}(\w+)\s', cuerpo, re.M)
    if cols != ['correo', 'temas', 'token_baja', 'activo', 'creado_en']:
        mal.append(('tabla', 'suscriptores_alertas debe guardar solo correo, temas, token_baja, activo y creado_en; trae %s' % cols))
    if 'enable row level security' not in sql or 'revoke all on public.suscriptores_alertas from public, anon, authenticated' not in sql:
        mal.append(('RLS', 'la tabla debe tener seguridad por renglón y ningún permiso para anon ni authenticated'))
    if re.search(r'create policy[^;]*suscriptores_alertas', sql) or re.search(r'grant (?:select|insert|update|delete)[^;]*suscriptores_alertas', sql):
        mal.append(('RLS', 'nadie lee ni escribe directo en suscriptores_alertas'))
    for f in ('alertas_alta', 'alertas_confirma', 'alertas_baja', 'pendientes_admin'):
        if not re.search(r"grant execute on function[^;]*public\.%s\([^;]*to service_role;" % f, sql):
            mal.append(('RLS', '%s() debe ser solo de la llave de servicio' % f))
    c = sql[sql.index('function public.alertas_conteo'):]
    if 'if not public.es_admin() then' not in c[:400] or 'correo' in c[:c.index('$$;')].replace('conteo', ''):
        mal.append(('RLS', 'alertas_conteo() debe pedir es_admin() y no devolver correos'))
    if "set activo = true" not in sql or 'default false' not in cuerpo:
        mal.append(('doble confirmación', 'la suscripción debe nacer inactiva y activarse solo con su llave'))
    baja = sql[sql.index('function public.alertas_baja'):]
    if 'delete from public.suscriptores_alertas where token_baja = p_token' not in baja[:baja.index('$$;')]:
        mal.append(('baja', 'la baja debe borrar el renglón entero'))
    if "interval '%d days'" % alertas.DIAS_SIN_CONFIRMAR not in sql:
        mal.append(('conservación', 'lo que no se confirma debe borrarse a los %d días, como dice el recuadro' % alertas.DIAS_SIN_CONFIRMAR))
    pend = sql[sql.index('function public.pendientes_admin'):]
    pend = pend[:pend.index('$$;')]
    if pend.count('count(*)') != 3 or re.search(r'\b(tesis|contenido|titulo|texto|seudonimo)\b', pend):
        mal.append(('resumen', 'pendientes_admin() solo cuenta: nunca devuelve el texto de un tercero'))

    # La función.
    if re.search(r"\.from\(", fn):
        mal.append(('función', 'alertas solo llama a las funciones de la base (rpc)'))
    for linea in re.findall(r'console\.\w+\(([^;]*)\);', fn):
        if re.search(r'\b(para|c|llave|tok|j)\b(?!\.)', re.sub(r'"[^"]*"', '', linea)):
            mal.append(('función', 'la bitácora no debe llevar un correo ni una llave: ' + linea[:80]))
    if 'RADAR_TOKEN' not in fn or 'igual(' not in fn:
        mal.append(('función', 'el resumen solo se atiende con la llave del flujo diario'))
    if fn.count('dentroDelLimite(') < 4:
        mal.append(('función', 'faltan límites: alta, tope diario, ligas y resumen'))
    if 'alertas_baja' not in fn[fn.index('if (!salio)'):fn.index('if (!salio)') + 400]:
        mal.append(('función', 'si el correo de confirmación no sale, la suscripción no debe quedarse guardada'))
    if 'innerHTML' in js:
        mal.append(('página', 'alertas.js pinta todo como texto'))
    if 'localStorage' in js or 'sessionStorage' in js:
        mal.append(('página', 'alertas.js no guarda nada en el navegador'))

    # Las páginas.
    for arch in (alertas.PAGINA, 'expedientes-investigacion.html'):
        t = lee(arch)
        if 'id="alertas"' not in t or 'js/%s?' % alertas.SCRIPT not in t or not re.search(r'aviso-de-privacidad\.html(#|%23)alertas', t):
            mal.append((arch, 'falta el recuadro de las alertas, su guion o la liga al aviso de privacidad'))
        if re.findall(r'name="tema" value="(\w+)"', t) != de_py:
            mal.append((arch, 'el recuadro no ofrece los temas de alertas.TEMAS'))
        if not alertas.ENVIOS and 'Los envíos todavía no empiezan' not in t:
            mal.append((arch, 'mientras no haya envíos, el recuadro debe decirlo'))
    aviso = lee('aviso-de-privacidad.html')
    for frase in ('id="alertas"', 'Resend', 'Doble confirmación', 'Baja en un clic', 'se borra entero', '%d días' % alertas.DIAS_SIN_CONFIRMAR):
        if frase not in aviso:
            mal.append(('aviso de privacidad', 'la sección de las alertas ya no dice «%s»' % frase))

    # Los flujos.
    if 'functions deploy alertas ' not in lee('.github', 'workflows', 'base-de-datos.yml'):
        mal.append(('flujos', '«Sube la base de datos» no despliega la función alertas'))
    radar = lee('.github', 'workflows', 'radar-noticiero.yml')
    if '/functions/v1/alertas' not in radar or '\\"accion\\":\\"resumen\\"' not in radar:
        mal.append(('flujos', 'el flujo del radar no pide el resumen diario'))

    # El Canal de WhatsApp.
    import apartados
    antes = apartados.CANAL_WHATSAPP
    try:
        apartados.CANAL_WHATSAPP = ''
        if apartados.canal_whatsapp('x') != '':
            mal.append(('WhatsApp', 'sin canal no se pinta nada'))
        apartados.CANAL_WHATSAPP = 'https://whatsapp.com/channel/0029VaEjemploDeCanal123'
        b = apartados.canal_whatsapp('x')
        if 'Seguir Canal de WhatsApp' not in b or 'rel="noopener noreferrer"' not in b or re.search('[\U0001F000-\U0001FAFF☀-➿]', b):
            mal.append(('WhatsApp', 'el botón debe decir su nombre, abrir aparte y no llevar emojis'))
        for mala in ('https://wa.me/5215512345678', 'http://whatsapp.com/channel/0029VaEjemploDeCanal123', 'https://whatsapp.com.malo.mx/channel/0029VaEjemploDeCanal123', 'javascript:alert(1)'):
            apartados.CANAL_WHATSAPP = mala
            try:
                apartados.canal_whatsapp()
                mal.append(('WhatsApp', 'aceptó una liga que no es del canal: ' + mala))
            except SystemExit:
                pass
    finally:
        apartados.CANAL_WHATSAPP = antes
    if not antes:
        for arch in (alertas.PAGINA, 'participa.html', 'auditoria-tren-maya.html'):
            if 'av-wa' in re.sub(r'<(script|style)\b.*?</\1>', '', lee(arch), flags=re.S):
                mal.append(('WhatsApp', '%s pinta el botón sin que haya canal' % arch))

    if mal:
        print('prueba_alertas: %d fallas' % len(mal))
        for n, e in mal:
            print('  ✗ %s: %s' % (n, e))
        return 1
    print('prueba_alertas: %d casos y los candados de la tabla, la función, las páginas, el aviso y los flujos. 0 fallas.' % len(out['casos']))
    return 0


if __name__ == '__main__':
    sys.exit(prueba())
