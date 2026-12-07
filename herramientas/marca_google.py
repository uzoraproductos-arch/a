"""La identidad en buscadores y redes (Ronda 69, 07-12-2026).

Google Search pide un favicon cuadrado, múltiplo de 48 px, y las redes una
tarjeta de 1200 × 630. Los dos salen del logo de la plataforma
(`assets/auditor/img/logo-auditavision.svg`), **que no se toca**: la moneda va
centrada sobre un cuadro azul marino (`AZUL`), dentro del círculo inscrito,
porque Google recorta el favicon en círculo.

    python3 herramientas/marca_google.py            # vuelve a sacar los archivos (a mano: Playwright y Pillow)
    python3 herramientas/marca_google.py --prueba   # corre en revision.py

`revisa()` la llama `apartados.py` al generar: si el logo cambió o falta un
archivo, la generación se detiene hasta volver a correr este programa. La
tarjeta no lleva cifras: solo el nombre y el lema.
"""
import hashlib
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = 'assets/auditor/img/logo-auditavision.svg'
IMG = 'assets/auditor/img/'
HUELLAS = IMG + 'marca-huellas.json'
AZUL = '#0B2A63'
SVG = IMG + 'favicon-azul.svg'
ICO = 'favicon.ico'
OG = IMG + 'og-auditavision.png'
OG_MEDIDA = (1200, 630)
OG_ALT = 'Auditavisión: la moneda de oro inspectora sobre azul marino'
LEMA = 'Fiscalización ciudadana del gasto público en México, con documentos oficiales'
# Archivo -> lado en pixeles. Google Search exige un múltiplo de 48.
PNG = {IMG + 'favicon-48.png': 48, IMG + 'favicon-192.png': 192, IMG + 'favicon-512.png': 512,
       IMG + 'apple-touch-icon.png': 180}
ICO_LADOS = (16, 32, 48)
LOGO_512 = IMG + 'favicon-512.png'
# La moneda ocupa 96 de los 128 del cuadro: sus esquinas quedan a 61 del centro, dentro del círculo de radio 64.
LADO, ANCHO = 128, 96


def _lee(ruta, modo='rb'):
    with open(os.path.join(RAIZ, ruta), modo, **({} if 'b' in modo else {'encoding': 'utf-8'})) as f:
        return f.read()


def huella(ruta):
    return hashlib.sha256(_lee(ruta)).hexdigest()


def archivos():
    return [ICO, SVG, OG] + sorted(PNG)


def enlaces():
    """Los renglones del <head> de toda página: el .ico de la raíz (lo que Google busca primero), el SVG, los PNG y
    el ícono de Apple."""
    return '\n  '.join([
        '<link rel="icon" href="%s" sizes="48x48">' % ICO,
        '<link rel="icon" href="%s" type="image/svg+xml">' % SVG,
        '<link rel="icon" href="%sfavicon-48.png" type="image/png" sizes="48x48">' % IMG,
        '<link rel="icon" href="%sfavicon-192.png" type="image/png" sizes="192x192">' % IMG,
        '<link rel="apple-touch-icon" href="%sapple-touch-icon.png" sizes="180x180">' % IMG])


SITIO = 'https://auditavision.com.mx/'
# La verificación de Google Search Console: la misma de index.html (la prueba las compara).
VERIFICA = 'XJa6-446Q-XP9XEG1tD4fW64zEuskBF8VoTn3JnF6oE'


def ld():
    """La organización y el sitio, para buscadores: el logo es el PNG de 512 px. Sin cifras."""
    org = {'@type': 'Organization', '@id': SITIO + '#organizacion', 'name': 'Auditavisión', 'url': SITIO,
           'logo': {'@type': 'ImageObject', 'url': SITIO + LOGO_512, 'width': PNG[LOGO_512], 'height': PNG[LOGO_512]},
           'image': SITIO + OG, 'description': LEMA}
    web = {'@type': 'WebSite', '@id': SITIO + '#sitio', 'name': 'Auditavisión', 'url': SITIO, 'inLanguage': 'es-MX',
           'publisher': {'@id': SITIO + '#organizacion'}}
    return json.dumps({'@context': 'https://schema.org', '@graph': [org, web]}, ensure_ascii=False).replace('</', '<\\/')


def identidad():
    """Lo que el Auditor (a donde lleva la raíz) suma a su <head>: la verificación de Google y la organización."""
    return ('  <meta name="google-site-verification" content="%s">\n'
            '  <script type="application/ld+json" id="avMarca">%s</script>\n' % (VERIFICA, ld()))


def svg_cuadro():
    """El logo, tal cual, dentro de un cuadro azul marino."""
    logo = _lee(LOGO, 'r')
    m = re.search(r'<svg[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"[^>]*>(.*)</svg>\s*$', logo, re.S)
    if not m:
        raise SystemExit('marca_google.py: no reconozco el viewBox de %s' % LOGO)
    w, h, dentro = float(m.group(1)), float(m.group(2)), m.group(3)
    dentro = re.sub(r'\s*<title>.*?</title>', '', dentro, count=1, flags=re.S)
    alto = round(ANCHO * h / w, 2)
    x, y = (LADO - ANCHO) / 2, round((LADO - alto) / 2, 2)
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %d" role="img" '
            'aria-label="Auditavisión">\n  <title>Auditavisión</title>\n  <rect width="%d" height="%d" fill="%s"/>\n'
            '  <svg x="%g" y="%g" width="%d" height="%g" viewBox="0 0 %g %g">%s</svg>\n</svg>\n'
            % (LADO, LADO, LADO, LADO, AZUL, x, y, ANCHO, alto, w, h, dentro))


def _tarjeta_html():
    return '''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
html,body{margin:0}
body{width:%dpx;height:%dpx;background:%s;display:flex;align-items:center;gap:56px;padding:0 84px;box-sizing:border-box;
  font-family:Inter,"DejaVu Sans",sans-serif;color:#fff;position:relative;overflow:hidden}
body::before{content:"";position:absolute;inset:28px;border:2px solid rgba(247,207,69,.55)}
body::after{content:"";position:absolute;left:84px;right:84px;bottom:76px;height:1px;background:rgba(255,255,255,.22)}
img{width:330px;flex:none}
h1{font:900 96px/1 "Playfair Display","DejaVu Serif",serif;margin:0 0 26px;letter-spacing:-.5px}
p{font-size:33px;line-height:1.32;margin:0;color:#dfe7f5;max-width:640px}
small{position:absolute;left:84px;bottom:36px;font:600 22px/1 Inter,sans-serif;letter-spacing:3px;color:#f7cf45}
</style></head><body>
<img src="logo.svg" alt=""><div><h1>Auditavisión</h1><p>%s</p></div><small>AUDITAVISION.COM.MX</small>
</body></html>''' % (OG_MEDIDA[0], OG_MEDIDA[1], AZUL, LEMA)


def generar():
    import io
    import shutil
    import tempfile
    from PIL import Image
    from playwright.sync_api import sync_playwright
    cuadro = svg_cuadro()
    with open(os.path.join(RAIZ, SVG), 'w', encoding='utf-8', newline='\n') as f:
        f.write(cuadro)
    tmp = tempfile.mkdtemp()
    try:
        shutil.copy(os.path.join(RAIZ, LOGO), os.path.join(tmp, 'logo.svg'))
        open(os.path.join(tmp, 'cuadro.svg'), 'w', encoding='utf-8').write(cuadro)
        open(os.path.join(tmp, 'cuadro.html'), 'w', encoding='utf-8').write(
            '<html><body style="margin:0"><img src="cuadro.svg" style="display:block;width:1024px;height:1024px"></body></html>')
        open(os.path.join(tmp, 'tarjeta.html'), 'w', encoding='utf-8').write(_tarjeta_html())
        with sync_playwright() as p:
            nav = p.chromium.launch()
            pag = nav.new_page(viewport={'width': 1024, 'height': 1024})
            pag.goto('file://' + os.path.join(tmp, 'cuadro.html'))
            base = Image.open(io.BytesIO(pag.screenshot())).convert('RGB')
            pag = nav.new_page(viewport={'width': OG_MEDIDA[0], 'height': OG_MEDIDA[1]})
            pag.goto('file://' + os.path.join(tmp, 'tarjeta.html'), wait_until='networkidle')
            pag.evaluate('document.fonts.ready')
            tarjeta = Image.open(io.BytesIO(pag.screenshot())).convert('RGB')
            nav.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for ruta, lado in PNG.items():
        base.resize((lado, lado), Image.LANCZOS).save(os.path.join(RAIZ, ruta), 'PNG', optimize=True)
    base.resize((256, 256), Image.LANCZOS).save(os.path.join(RAIZ, ICO), 'ICO', sizes=[(n, n) for n in ICO_LADOS])
    tarjeta.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(os.path.join(RAIZ, OG), 'PNG', optimize=True)
    h = {'logo': huella(LOGO)}
    h.update((a, huella(a)) for a in archivos())
    json.dump(h, open(os.path.join(RAIZ, HUELLAS), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('marca_google.py: %d archivos, desde %s' % (len(archivos()), LOGO))


def revisa():
    """Detiene la generación si el logo cambió o si un archivo de la marca falta o ya no es el que se sacó de él."""
    try:
        h = json.loads(_lee(HUELLAS, 'r'))
    except (OSError, ValueError):
        h = {}
    if h.get('logo') != huella(LOGO):
        raise SystemExit('marca_google.py: el logo cambió (o falta %s): corre python3 herramientas/marca_google.py' % HUELLAS)
    for a in archivos():
        if not os.path.exists(os.path.join(RAIZ, a)) or h.get(a) != huella(a):
            raise SystemExit('marca_google.py: %s falta o no es el que salió del logo: corre python3 herramientas/marca_google.py' % a)
    return True


def _png_medida(ruta):
    b = _lee(ruta)
    if b[:8] != b'\x89PNG\r\n\x1a\n':
        raise SystemExit('marca_google.py: %s no es un PNG' % ruta)
    return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')


def prueba():
    revisa()
    for ruta, lado in PNG.items():
        if _png_medida(ruta) != (lado, lado):
            raise SystemExit('marca_google.py: %s no mide %d × %d' % (ruta, lado, lado))
    if PNG[IMG + 'favicon-48.png'] % 48 or PNG[IMG + 'favicon-192.png'] % 48:
        raise SystemExit('marca_google.py: Google pide un favicon múltiplo de 48 px')
    if _png_medida(OG) != OG_MEDIDA:
        raise SystemExit('marca_google.py: la tarjeta no mide %d × %d' % OG_MEDIDA)
    ico = _lee(ICO)
    lados = sorted(ico[6 + 16 * i] or 256 for i in range(int.from_bytes(ico[4:6], 'little')))
    if ico[:4] != b'\x00\x00\x01\x00' or lados != list(ICO_LADOS):
        raise SystemExit('marca_google.py: favicon.ico no trae %s' % (ICO_LADOS,))
    cuadro = _lee(SVG, 'r')
    if cuadro != svg_cuadro() or AZUL not in cuadro:
        raise SystemExit('marca_google.py: %s no es el logo sobre %s' % (SVG, AZUL))
    # El logo original va transparente y sin cuadro: no se le pinta el fondo a él.
    if AZUL.lower() in _lee(LOGO, 'r').lower():
        raise SystemExit('marca_google.py: el logo original no lleva el fondo azul')
    # Toda página enlaza los mismos íconos, y la que no tiene imagen propia, la tarjeta.
    falta, sin_og = [], []
    for n in sorted(os.listdir(RAIZ)):
        if not n.endswith('.html'):
            continue
        t = _lee(n, 'r')
        if '<head' not in t:
            continue
        if any(('href="%s"' % a) not in t for a in [ICO, SVG] + sorted(PNG) if a != LOGO_512):
            falta.append(n)
        if 'http-equiv="refresh"' not in t and 'property="og:title"' in t and 'property="og:image"' not in t and n not in SIN_TARJETA:
            sin_og.append(n)
    if falta:
        raise SystemExit('marca_google.py: %d páginas sin los íconos de la marca: %s' % (len(falta), ', '.join(falta[:8])))
    if sin_og:
        raise SystemExit('marca_google.py: %d páginas sin imagen al compartir: %s' % (len(sin_og), ', '.join(sin_og[:8])))
    for n in ('index.html', 'herramienta-inspector-pregunta.html'):
        t = _lee(n, 'r')
        if ('<script type="application/ld+json" id="avMarca">%s</script>' % ld()) not in t:
            raise SystemExit('marca_google.py: %s no dice la organización con su logo, como la arma ld()' % n)
        if ('<meta name="google-site-verification" content="%s">' % VERIFICA) not in t:
            raise SystemExit('marca_google.py: %s perdió la verificación de Google' % n)
    print('marca_google.py: %d archivos de la marca al día con el logo; íconos en todas las páginas' % len(archivos()))


# El dictamen no cambia más que sus íconos (candado del autor): se comparte sin tarjeta, como siempre.
SIN_TARJETA = {'herramienta-inspector-dictamen.html'}


if __name__ == '__main__':
    if '--prueba' in sys.argv:
        prueba()
    else:
        generar()
