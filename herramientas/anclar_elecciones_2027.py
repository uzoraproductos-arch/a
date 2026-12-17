#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ancla los cargos locales en juego el 6 de junio de 2027, entidad por entidad (Ronda 99I, 16-12-2026).

    python3 herramientas/anclar_elecciones_2027.py <pagina.html>     # a mano

La fuente es la página oficial del INE «Elecciones 2027» (https://ine.mx/voto-y-elecciones/elecciones-2027/), que
publica los cargos a elegir en cada entidad. La página cambia de un día a otro (menús, avisos), así que lo que se
guarda con su huella es el TEXTO de su sección «Elección Local», tal como se leyó, en
`investigaciones/electoral/ine-elecciones-2027.txt`; de ahí sale `docs/electoral/cargos-2027-entidades.json`.

Ninguna cifra se teclea: cada renglón «N Cargo» se lee del texto. Cuadres: deben salir 32 entidades y los totales
deben ser los que el tema «elecciones» de asistente_legislativo.py ya tiene cotejados (17 gubernaturas, las
diputaciones de mayoría y de representación, las presidencias municipales, las alcaldías, las sindicaturas, las
regidurías, las concejalías y el cuarto orden de gobierno). Si algo no cuadra, se detiene.
"""
import hashlib, html, json, os, re, sys, datetime
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
URL = 'https://ine.mx/voto-y-elecciones/elecciones-2027/'
TXT = os.path.join(RAIZ, 'investigaciones', 'electoral', 'ine-elecciones-2027.txt')
SAL = os.path.join(RAIZ, 'docs', 'electoral', 'cargos-2027-entidades.json')
# Cómo rotula el INE cada cargo → su clave.
CARGO = {'gubernatura': 'gub', 'diputaciones mr': 'mr', 'diputaciones rp': 'rp', 'presidencias m': 'pm', 'alcaldías': 'alc',
         'sindicaturas': 'sind', 'regidurías': 'reg', 'consejales': 'conc', 'cuarto orden de gobierno': 'cuarto'}
INI, FIN = 'Elección Local', 'Botón Flotante'


def seccion(pagina):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', pagina, flags=re.S)
    x = html.unescape(re.sub(r'<[^>]+>', '\n', t))
    lin = [re.sub(r'\s+', ' ', l).strip() for l in x.split('\n')]
    lin = [l for l in lin if l]
    a = max(i for i, l in enumerate(lin) if l == INI)
    b = next(i for i, l in enumerate(lin) if i > a and l.startswith(FIN))
    return '\n'.join(lin[a:b]) + '\n'


def lee(texto):
    ents, act = [], None
    lin = texto.split('\n')
    ini = next(i for i, l in enumerate(lin) if l.startswith('Presidencias M ='))
    for l in lin[ini + 1:]:
        m = re.match(r'^([\d,]+) (.+)$', l)
        if m:
            k = CARGO.get(m.group(2).strip().lower())
            if not k or act is None:
                sys.exit('anclar_elecciones_2027: no reconozco el cargo «%s»' % l)
            if k in act['c']:
                sys.exit('anclar_elecciones_2027: %s repite «%s»' % (act['n'], l))
            act['c'][k] = int(m.group(1).replace(',', ''))
        elif l:
            act = {'n': l, 'c': {}}
            ents.append(act)
    return ents


def main(ruta):
    sec = seccion(open(ruta, encoding='utf-8', errors='ignore').read())
    ents = lee(sec)
    if len(ents) != 32:
        sys.exit('anclar_elecciones_2027: salieron %d entidades, no 32' % len(ents))
    tot = {k: sum(e['c'].get(k, 0) for e in ents) for k in CARGO.values()}
    # El cuadre contra lo ya cotejado en el tema «elecciones» del chat.
    import asistente_legislativo as al
    tema = re.sub(r'<[^>]+>', '', al.legislativo()['t']['elecciones']['h'])
    for k, rx in (('gub', r'(\d+) gubernaturas'), ('mr', r'\((\d+) de mayoría relativa'), ('rp', r'y (\d+) de representación proporcional'),
                  ('pm', r'([\d,]+) presidencias municipales'), ('alc', r'(\d+) alcaldías'), ('sind', r'([\d,]+) sindicaturas'),
                  ('reg', r'([\d,]+) regidurías'), ('conc', r'(\d+) concejalías'), ('cuarto', r'(\d+) cargos auxiliares')):
        m = re.search(rx, tema)
        if not m or int(m.group(1).replace(',', '')) != tot[k]:
            sys.exit('anclar_elecciones_2027: el total de «%s» (%d) no es el del tema «elecciones» (%s)' % (k, tot[k], m.group(1) if m else 'sin dato'))
    os.makedirs(os.path.dirname(TXT), exist_ok=True)
    with open(TXT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(sec)
    out = {
        'nota': ('Cargos locales a elegir el 6 de junio de 2027 en cada entidad, tal como los publica el INE en su página «Elecciones 2027». '
                 'Lo guardado con huella es el texto de su sección «Elección Local». El INE rotula «Consejales» a las concejalías de la Ciudad de México '
                 'y «Cuarto Orden de Gobierno» a las juntas municipales de Campeche y a las presidencias de comunidad de Tlaxcala.'),
        'fuente': {'nombre': 'INE, Proceso Electoral Federal y Elecciones Locales 2026-2027: cargos a elegir por entidad federativa', 'url': URL,
                   'consultado': datetime.date.today().isoformat(), 'archivo': os.path.relpath(TXT, RAIZ),
                   'sha256': hashlib.sha256(sec.encode('utf-8')).hexdigest()},
        'totales': tot,
        'entidades': [{'nombre': e['n'], **{k: e['c'].get(k, 0) for k in CARGO.values()}} for e in ents],
    }
    os.makedirs(os.path.dirname(SAL), exist_ok=True)
    with open(SAL, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('elecciones 2027: 32 entidades, %d cargos locales → %s' % (sum(tot.values()), os.path.relpath(SAL, RAIZ)))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
