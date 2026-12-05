#!/usr/bin/env python3
"""El Inspector de Servicios no ensucia el historial ni arrastra el servicio anterior (Ronda 66).

En un navegador de verdad:

1. Desde la Mesa de Trabajo del Auditor se abre `servicios-revisa.html` con un servicio territorial.
2. Se calienta el motor, se elige una entidad (sale su revisión) y se abre una herramienta.
3. Se cambia de servicio: el resultado anterior se oculta, el lugar se reinicia y las herramientas y la barra
   «Explora este tema en la plataforma» son las del servicio nuevo. Se abre otra herramienta.
4. El historial no creció dentro del Inspector, y un solo «Volver» regresa al Auditor.

También revisa que los accesos de la Mesa lleven a un servicio o a una herramienta que el Inspector conoce, y
que cada liga de la barra exista. Ningún costo se escribe aquí: la prueba corre con la entrada de la
administración, que no gasta tokens.

Uso:
    python3 herramientas/prueba_mostrador.py
"""

import os
import sys
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_auditor import PAGINA, servidor  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVISA = 'servicios-revisa.html'
DATOS = '() => JSON.parse(document.getElementById("svMostDatos").textContent)'
ESTADO = '''() => ({
  res: !document.getElementById('svMostRes').hidden, ent: document.getElementById('svMostEnt').value,
  mun: document.getElementById('svMostMun').disabled, guarda: !document.getElementById('svMostGuarda').hidden,
  herr: [...document.querySelectorAll('#svMostHerrL button')].map(b => b.getAttribute('data-herr')),
  exp: [...document.querySelectorAll('#svMostExpL a')].map(a => a.getAttribute('href')),
  expVisible: !document.getElementById('svMostExp').hidden, largo: history.length, titulo: document.title })'''


def existe(liga):
    """La página de una liga de la barra (y la de su `abre=`, si pasa por el chat) existe en el sitio."""
    u = urlparse(liga)
    pags = [u.path]
    abre = parse_qs(u.query).get('abre')
    if abre:
        pags.append(unquote(abre[0]).split('?')[0].split('#')[0])
    return all(os.path.exists(os.path.join(RAIZ, p)) for p in pags)


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Falta Playwright: pip install playwright && python3 -m playwright install chromium')
    srv = servidor()
    base = 'http://127.0.0.1:%d' % srv.server_address[1]
    mal = []
    with sync_playwright() as pw:
        exe = os.environ.get('GUARDIA_CHROMIUM')
        nav = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        ctx = nav.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script("try { localStorage.setItem('av-admin-hasta', String(Date.now() + 3600000)); } catch (e) {}")
        pag = ctx.new_page()
        errores = []
        pag.on('pageerror', lambda e: errores.append(str(e)))

        # 1. La Mesa de Trabajo: cada acceso lleva a un servicio o a una herramienta que el Inspector conoce.
        pag.goto('%s/%s' % (base, PAGINA))
        pag.wait_for_selector('#avbMesa a.avb-acc', state='attached')
        accesos = pag.evaluate('() => [...document.querySelectorAll("#avbMesa a.avb-acc")].map(a => a.getAttribute("href"))')
        pag.goto('%s/%s' % (base, REVISA))
        D = pag.evaluate(DATOS)
        servicios = [k for k in D if not k.startswith('_')]
        for h in accesos:
            u = urlparse(h)
            if u.path != REVISA:
                if not os.path.exists(os.path.join(RAIZ, u.path)):
                    mal.append('Mesa: el acceso %s lleva a una página que no existe' % h)
                continue
            p = parse_qs(u.query)
            s, hh = p.get('s', [''])[0], p.get('h', [''])[0]
            if s not in D or (hh and hh not in [x[0] for x in D[s].get('herr', [])]):
                mal.append('Mesa: el acceso %s no coincide con un servicio y una herramienta del Inspector' % h)
        for s in servicios:
            exp = D[s].get('exp') or []
            if len(exp) < 3 or not all(existe(x[1]) for x in exp):
                mal.append('Barra «Explora»: %s no trae sus ligas o alguna no existe' % s)
            if not any('listo=1' in x[1] and 'modo=' in x[1] for x in exp):
                mal.append('Barra «Explora»: %s no lleva al Auditor con su modo y &listo=1' % s)
        territorial = [s for s in servicios if D[s].get('lugar') and D[s].get('herr')]
        otro = [s for s in servicios if s not in territorial and D[s].get('herr')]
        if not territorial or not otro:
            sys.exit('prueba del mostrador: falta un servicio territorial o uno con herramientas')
        s1, s2 = territorial[0], otro[0]
        liga = [h for h in accesos if urlparse(h).path == REVISA and parse_qs(urlparse(h).query).get('s', [''])[0] == s1]
        if not liga:
            mal.append('Mesa: ningún acceso abre el servicio territorial %s' % s1)
            liga = ['%s?s=%s' % (REVISA, s1)]

        # 2. De la Mesa al Inspector, con un clic de verdad en su acceso.
        pag.goto('%s/%s' % (base, PAGINA))
        pag.wait_for_selector('#avbMesa a.avb-acc', state='attached')
        with pag.expect_navigation():
            pag.evaluate('h => document.querySelector(\'#avbMesa a.avb-acc[href="\' + h + \'"]\').click()', liga[0])
        pag.wait_for_selector('#svMostSrv')
        e0 = pag.evaluate(ESTADO)
        pag.hover('#svMostEj .sv-most-chip')                       # calienta el motor
        pag.select_option('#svMostEnt', index=1)                   # una entidad: sale su revisión
        pag.wait_for_function('() => !document.getElementById("svMostRes").hidden && document.getElementById("svMostCarga").hidden', timeout=60000)
        pag.wait_for_function('() => !document.getElementById("svMostMun").disabled', timeout=30000)
        pag.click('#svMostHerrL button')                           # una herramienta del servicio
        pag.wait_for_function('() => document.getElementById("svMostCarga").hidden', timeout=60000)
        e1 = pag.evaluate(ESTADO)
        if not e1['res'] or not e1['ent']:
            mal.append('%s: la revisión del lugar o la herramienta no se abrieron' % s1)

        # 3. Otro servicio: nada del anterior se queda.
        pag.select_option('#svMostSrv', s2)
        pag.wait_for_timeout(200)
        e2 = pag.evaluate(ESTADO)
        if e2['res'] or e2['guarda']:
            mal.append('Al cambiar a %s se quedó a la vista el resultado de %s' % (s2, s1))
        if e2['ent'] or not e2['mun']:
            mal.append('Al cambiar de servicio no se reinició el lugar (entidad «%s»)' % e2['ent'])
        if e2['herr'] != [x[0] for x in D[s2]['herr']] or e2['herr'] == e1['herr']:
            mal.append('Al cambiar de servicio no cambiaron sus herramientas')
        if not e2['expVisible'] or e2['exp'] != [x[1] for x in D[s2]['exp']] or e2['exp'] == e1['exp']:
            mal.append('Al cambiar de servicio no cambió la barra «Explora este tema en la plataforma»')
        if D[s2]['n'] not in e2['titulo']:
            mal.append('Al cambiar de servicio no cambió el título de la página')
        pag.click('#svMostHerrL button')
        pag.wait_for_function('() => !document.getElementById("svMostRes").hidden && document.getElementById("svMostCarga").hidden', timeout=60000)
        pag.wait_for_timeout(400)
        e3 = pag.evaluate(ESTADO)

        # 4. El historial no creció dentro del Inspector, y un solo «Volver» regresa al Auditor.
        if e3['largo'] != e0['largo']:
            mal.append('El Inspector agregó %d entradas al historial del navegador' % (e3['largo'] - e0['largo']))
        try:
            pag.go_back(timeout=15000)
        except Exception:  # «Volver» se quedó dentro del marco: la página de arriba no navegó
            pass
        pag.wait_for_timeout(400)
        if urlparse(pag.url).path.lstrip('/') != PAGINA:
            mal.append('Un solo «Volver» no regresó al Auditor: quedó en %s' % pag.url)
        mal.extend('error de página: %s' % e for e in errores)
        print('Mesa → %s → herramienta → %s → herramienta → Volver: historial %d → %d, quedó en %s' % (
            s1, s2, e0['largo'], e3['largo'], urlparse(pag.url).path.lstrip('/')))
        ctx.close()
        nav.close()
    srv.shutdown()
    for m in mal:
        print('✗ ' + m)
    print('prueba del mostrador: %d accesos de la Mesa, %d servicios, %d fallas' % (len(accesos), len(servicios), len(mal)))
    sys.exit(1 if mal else 0)


if __name__ == '__main__':
    main()
