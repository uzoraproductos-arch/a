#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ronda 71: la prueba de lo que las páginas le dicen a los buscadores (corre en `revision.py`, sin navegador).

Lee las páginas ya generadas y se detiene si:
  - un bloque `application/ld+json` de cualquier página de la raíz no es JSON válido;
  - la canónica de una página no es su propia dirección;
  - una página pilar se sale de los largos (título hasta 65; descripción de 135 a 160), su tarjeta social no dice lo mismo
    que su título y su descripción, o le falta un tipo de dato estructurado de `seo.TIPOS`;
  - una pregunta frecuente de los datos estructurados no se lee igual en la página, no son de 6 a 8, o su respuesta trae un
    número que la página no dice en otro lado (las del simulador antilavado deben ser, tal cual, el tema del chat);
  - una Auditoría en imágenes no trae su `Article` con su título, su pregunta, su propia ilustración (la misma de su
    `og:image`, que debe existir), el logo de 512 px y su canónica, o si ese `Article` trae un número que no esté en su
    título o en su pregunta.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
NUM = re.compile(r'\d[\d,.]*\d|\d')


def lee(arch):
    return open(os.path.join(RAIZ, arch), encoding='utf-8').read()


def attr(t, rx):
    m = re.search(rx, t, re.S)
    return html.unescape(m.group(1)) if m else None


def cabeza(t):
    h = t[:t.find('</head>')]
    return {'title': attr(h, r'<title>(.*?)</title>'), 'desc': attr(h, r'<meta name="description" content="(.*?)"'),
            'canon': attr(h, r'<link rel="canonical" href="(.*?)"'), 'ogt': attr(h, r'property="og:title" content="(.*?)"'),
            'ogd': attr(h, r'property="og:description" content="(.*?)"'), 'ogi': attr(h, r'property="og:image" content="(.*?)"')}


def lds(t, arch, fallas):
    out = []
    for m in LD.finditer(t):
        try:
            out.append(json.loads(m.group(1).replace('<\\/', '</')))
        except ValueError as e:
            fallas.append('%s: un bloque ld+json no es JSON válido (%s)' % (arch, e))
    return out


def nums(t):
    return {x.rstrip('.,') for x in NUM.findall(t)}


def texto(h):
    h = re.sub(r'<(script|style|template)\b.*?</\1>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))


def main():
    fallas = []
    paginas = sorted(f for f in os.listdir(RAIZ) if f.endswith('.html'))
    bloques = 0
    for arch in paginas:
        t = lee(arch)
        bloques += len(lds(t, arch, fallas))
        c = attr(t[:t.find('</head>')] if '</head>' in t else t, r'<link rel="canonical" href="(.*?)"')
        # Las páginas propias del Planisferio dicen como canónica la original (Ronda del 19-11-2026): son la excepción.
        if c and c != seo.SITIO + arch and not arch.startswith('planisferio-ficha-') and arch != 'index.html':
            fallas.append('%s: su canónica es %s' % (arch, c))

    # ---- las páginas pilar
    for arch in seo.PILARES:
        t = lee(arch)
        k = cabeza(t)
        esp_t, esp_d = seo.meta(arch)
        if k['title'] != esp_t or len(k['title']) > seo.T_MAX:
            fallas.append('%s: título «%s» (%d)' % (arch, k['title'], len(k['title'] or '')))
        if k['desc'] != esp_d or not seo.D_MIN <= len(k['desc']) <= seo.D_MAX:
            fallas.append('%s: descripción de %d caracteres' % (arch, len(k['desc'] or '')))
        if k['ogt'] != k['title'] or k['ogd'] != k['desc']:
            fallas.append('%s: la tarjeta social no dice lo mismo que el título y la descripción' % arch)
        if k['canon'] != seo.SITIO + arch or not k['ogi']:
            fallas.append('%s: canónica u og:image' % arch)
        L = lds(t, arch, [])
        tipos = [x.get('@type') for x in L]
        for tp in seo.TIPOS[arch]:
            if tipos.count(tp) != 1:
                fallas.append('%s: debe traer un %s y trae %d' % (arch, tp, tipos.count(tp)))
        if arch not in (seo.PLD, seo.CMX, seo.PRED):
            continue
        faq = next((x for x in L if x.get('@type') == 'FAQPage'), None)
        if not faq:
            continue
        m = re.search(r'<section class="seo-faq".*?</section>', t, re.S)
        if not m:
            fallas.append('%s: no se ven sus preguntas frecuentes' % arch)
            continue
        vis = [(seo._plano(q), seo._plano(r)) for q, r in re.findall(r'<details class="seo-faq-p"><summary>(.*?)</summary><div class="seo-faq-r">(.*?)</div></details>', m.group(0), re.S)]
        dat = [(seo._plano(x['name']), seo._plano(x['acceptedAnswer']['text'])) for x in faq['mainEntity']]
        if not 6 <= len(dat) <= 8:
            fallas.append('%s: %d preguntas frecuentes (de 6 a 8)' % (arch, len(dat)))
        if vis != dat:
            fallas.append('%s: las preguntas de los datos estructurados no son las que se leen en la página' % arch)
        if arch == seo.PLD:
            import pld_simulador as ps
            c = ps.chat()
            for (q, k2), (dq, dr) in zip(seo.FAQ_PLD, dat):
                if dq != q or dr != seo._plano(c['t'][k2]['h']):
                    fallas.append('%s: «%s» ya no es el tema «%s» del chat, tal cual' % (arch, q, k2))
        else:
            resto = nums(texto(t.replace(m.group(0), ' ')))
            for dq, dr in dat:
                fuera = nums(dq + ' ' + dr) - resto
                if fuera:
                    fallas.append('%s: «%s» trae números que la página no dice: %s' % (arch, dq, ', '.join(sorted(fuera))))
        app = next((x for x in L if x.get('@type') == 'SoftwareApplication'), None)
        if app and arch != seo.PLD:
            fuera = nums(json.dumps(app, ensure_ascii=False).replace('"price": "0"', '')) - nums(texto(t)) - nums(k['desc'])
            if fuera:
                fallas.append('%s: su SoftwareApplication trae números de fuera: %s' % (arch, ', '.join(sorted(fuera))))

    # ---- las Auditorías en imágenes
    import auditorias as au
    en_disco = sorted(f for f in paginas if f.startswith('auditoria-'))
    if en_disco != sorted(au.archivo(a[0]) for a in au.AUDITORIAS):
        fallas.append('las auditoria-*.html del disco no son las de AUDITORIAS')
    logo = seo.SITIO + seo.LOGO
    if not os.path.exists(os.path.join(RAIZ, seo.LOGO)):
        fallas.append('falta %s' % seo.LOGO)
    for id_, img, _n, _alt, _b, titulo, pregunta in au.AUDITORIAS:
        arch = au.archivo(id_)
        t = lee(arch)
        k = cabeza(t)
        tit, preg = re.sub(r'<[^>]+>', '', titulo), re.sub(r'<[^>]+>', '', pregunta)
        if not re.search(r'/showcase_[a-z0-9_]+\.(jpg|webp|png)$', img) or not os.path.exists(os.path.join(RAIZ, img)):
            fallas.append('%s: su ilustración %s no existe o no es una showcase_*' % (arch, img))
        if k['ogi'] != seo.SITIO + img or k['canon'] != seo.SITIO + arch or k['desc'] != preg:
            fallas.append('%s: og:image, canónica o descripción cambiaron' % arch)
        if k['title'] != seo.titulo_auditoria(titulo):
            fallas.append('%s: título «%s»' % (arch, k['title']))
        arts = [x for x in lds(t, arch, []) if x.get('@type') == 'Article']
        if len(arts) != 1:
            fallas.append('%s: debe traer un Article y trae %d' % (arch, len(arts)))
            continue
        a = arts[0]
        if (a.get('headline') != tit or a.get('description') != preg or a.get('image') != [seo.SITIO + img]
                or a.get('publisher', {}).get('logo', {}).get('url') != logo or a.get('mainEntityOfPage', {}).get('@id') != seo.SITIO + arch):
            fallas.append('%s: su Article no dice su título, su pregunta, su ilustración, el logo o su canónica' % arch)
        if 'datePublished' in a or 'dateModified' in a:
            fallas.append('%s: su Article trae una fecha que nadie cotejó' % arch)
        fuera = nums(json.dumps({x: a[x] for x in a if x not in ('publisher', 'image', 'url', 'mainEntityOfPage', 'author')}, ensure_ascii=False)) - nums(tit + ' ' + preg)
        if fuera:
            fallas.append('%s: su Article trae números de fuera: %s' % (arch, ', '.join(sorted(fuera))))

    if fallas:
        print('prueba_seo: %d fallas' % len(fallas))
        for f in fallas[:60]:
            print('  ✗ ' + f)
        return 1
    print('prueba_seo: %d páginas, %d bloques ld+json válidos, %d páginas pilar y %d Auditorías en imágenes con su Article. 0 fallas.'
          % (len(paginas), bloques, len(seo.PILARES), len(au.AUDITORIAS)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
