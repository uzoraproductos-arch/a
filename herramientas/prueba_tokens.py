#!/usr/bin/env python3
"""El flujo de tokens entre el Auditor y el portal del Modo Inspector (Ronda 57).

Una pregunta en el Modo Inspector ya se pagó: abrir la herramienta de su tarjeta
(servicios-revisa.html?s=&h=) no vuelve a gastar, y la página lo dice («Incluido
en tu consulta del Modo Inspector»). Desde otro modo, o entrando directo al
portal, abrirla sí gasta lo de `servicio`. Tres casos, en un navegador de verdad
y con la billetera recién estrenada en cada uno:

1. Inspector → tarjeta → herramienta: gasta solo la pregunta.
2. Ciudadano → tarjeta → herramienta: gasta la pregunta y la herramienta.
3. Directo al portal, aunque la dirección diga `&de=inspector`: gasta la
   herramienta (lo que la incluye es la huella de la billetera, no la dirección).

Ningún número se escribe aquí: los costos se leen de la tabla de tokens.js.

Uso:
    python3 herramientas/prueba_tokens.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prueba_auditor import PAGINA, servidor  # noqa: E402

PREGUNTA = 'simulador antilavado'
INCLUIDO = 'Incluido en tu consulta del Modo Inspector'
SALDO = '() => window.AvTokens.saldo()'


def pregunta(pag, base, modo):
    pag.goto('%s/%s?modo=%s' % (base, PAGINA, modo))
    pag.wait_for_function('() => !!(window.AuditorBot && window.AuditorBot.respuesta && window.AvTokens)')
    pag.evaluate('''q => { const c = document.getElementById('avbQ'); c.value = q; c.dispatchEvent(new Event('input', { bubbles: true })); c.form.requestSubmit(); }''', PREGUNTA)
    pag.wait_for_selector('.pa-portal .pa-portal-ir')
    return pag.evaluate('''() => { const p = document.querySelector('.pa-portal'); return { href: p.querySelector('.pa-portal-ir').getAttribute('href'), tk: (p.querySelector('.pa-portal-tk') || {}).textContent || '' }; }''')


def abre(pag, base, href):
    pag.goto('%s/%s' % (base, href))
    pag.wait_for_selector('#svMostHerrL button[aria-current="true"]')
    antes = pag.evaluate('''() => document.querySelector('#svMostHerrL button[aria-current="true"] small').textContent''')
    pag.click('#svMostHerrL button[aria-current="true"]')
    pag.wait_for_timeout(300)
    return antes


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

        def caso(nombre, modo, directo=None):
            ctx = nav.new_context()
            pag = ctx.new_page()
            errores = []
            pag.on('pageerror', lambda e: errores.append(str(e)))
            pag.goto('%s/%s' % (base, PAGINA))
            pag.wait_for_function('() => !!window.AvTokens')
            T = pag.evaluate('() => window.AvTokens.tabla')
            s0 = pag.evaluate(SALDO)
            c_ins, c_pre, c_srv = T['costo']['inspector'], T['costo']['pregunta'], T['costo']['servicio']
            if directo:
                rot = abre(pag, base, directo)
                esperado, tk = s0 - c_srv, ''
                if INCLUIDO in rot:
                    mal.append('%s: el portal dice «%s» sin que la billetera lo tenga pagado' % (nombre, INCLUIDO))
            else:
                t = pregunta(pag, base, modo)
                tk = t['tk']
                s1 = pag.evaluate(SALDO)
                pago = c_ins if modo == 'inspector' else c_pre
                if s1 != s0 - pago:
                    mal.append('%s: la pregunta debía gastar %d y gastó %d' % (nombre, pago, s0 - s1))
                rot = abre(pag, base, t['href'])
                if modo == 'inspector':
                    esperado = s0 - c_ins
                    if INCLUIDO not in tk or INCLUIDO not in rot or 'de=inspector' not in t['href']:
                        mal.append('%s: la tarjeta («%s») o el portal («%s») no dicen «%s»' % (nombre, tk, rot, INCLUIDO))
                else:
                    esperado = s0 - c_pre - c_srv
                    if INCLUIDO in tk or INCLUIDO in rot or str(c_srv) not in tk:
                        mal.append('%s: la tarjeta («%s») debía decir lo que gasta la herramienta' % (nombre, tk))
            s2 = pag.evaluate(SALDO)
            if s2 != esperado:
                mal.append('%s: el saldo quedó en %d y debía quedar en %d' % (nombre, s2, esperado))
            mal.extend('%s: error de página: %s' % (nombre, e) for e in errores)
            print('%s %s: saldo %d → %d' % ('✗' if s2 != esperado else '✓', nombre, s0, s2))
            href = None if directo else t['href']
            ctx.close()
            return href

        h = caso('Inspector → herramienta de su tarjeta (incluida)', 'inspector')
        caso('Ciudadano → herramienta de su tarjeta (gasta)', 'ciudadano')
        caso('Directo al portal con &de=inspector (gasta)', '', directo=h)
        nav.close()
    srv.shutdown()
    for m in mal:
        print('✗ ' + m)
    print('prueba de tokens: 3 casos, %d fallas' % len(mal))
    sys.exit(1 if mal else 0)


if __name__ == '__main__':
    main()
