#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ancla el tipo penal del fraude (Código Penal Federal, art. 386), Ronda 57.

Lee el texto vigente de la Cámara de Diputados, guardado con su huella en
`investigaciones/leyes/CPF.pdf`, y escribe `docs/seguridad/cpf-fraude.json`: la
última reforma que dice el propio PDF, la huella del archivo y el primer párrafo
del artículo 386, palabra por palabra. Lo lee `fraude.py` (página y chat).

    python3 -I herramientas/anclar_cpf_fraude.py            # escribe el JSON
    python3 -I herramientas/anclar_cpf_fraude.py --prueba   # el JSON sigue diciendo lo que dice el PDF

Pide `pdftotext` (poppler). Si la ley se reforma: se vuelve a bajar el PDF de
https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf, se corre esto y se
actualiza su renglón en investigaciones/leyes/README.md. Solo se cita la
definición: las penas del artículo están escritas en «veces el salario» y aquí
no se pasan a pesos ni a UMA.
"""

import hashlib
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(RAIZ, 'investigaciones', 'leyes', 'CPF.pdf')
SALIDA = os.path.join(RAIZ, 'docs', 'seguridad', 'cpf-fraude.json')
URL = 'https://www.diputados.gob.mx/LeyesBiblio/pdf/CPF.pdf'
ART = '386'


def leer():
    with open(PDF, 'rb') as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    t = subprocess.run(['pdftotext', '-layout', PDF, '-'], capture_output=True, check=True).stdout.decode('utf-8')
    ref = re.search(r'Última [Rr]eforma (?:publicada )?DOF (\d{2}-\d{2}-\d{4})', t)
    m = re.search(r'Artículo %s\.-\s+(.*?)\n\s*\n' % ART, t, re.S)
    if not ref or not m:
        raise SystemExit('anclar_cpf_fraude.py: el PDF ya no trae la última reforma o el artículo %s como se esperaba' % ART)
    cita = re.sub(r'\s+', ' ', m.group(1)).strip()
    if not cita.startswith('Comete el delito de fraude') or not cita.endswith('.'):
        raise SystemExit('anclar_cpf_fraude.py: el primer párrafo del artículo %s cambió de forma: %s' % (ART, cita[:120]))
    return {'ley': 'Código Penal Federal', 'articulo': ART, 'url': URL, 'archivo': 'investigaciones/leyes/CPF.pdf',
            'sha256': sha, 'reforma': ref.group(1), 'cita': cita,
            'nota': ('Texto vigente de la Cámara de Diputados. Solo se ancla la definición (primer párrafo); las penas, escritas en '
                     '«veces el salario», no se pasan a pesos ni a UMA.')}


def main():
    import shutil
    if '--prueba' in sys.argv and not shutil.which('pdftotext'):
        # Sin pdftotext (la revisión en la nube) se revisa la huella: si el PDF es el mismo, la cita anclada sigue valiendo.
        with open(SALIDA, encoding='utf-8') as f:
            j = json.load(f)
        with open(PDF, 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != j['sha256']:
                raise SystemExit('anclar_cpf_fraude.py: investigaciones/leyes/CPF.pdf ya no es el de la huella anclada')
        print('art. %s del CPF: la huella del PDF coincide (aquí no hay pdftotext para releer la cita)' % ART)
        return
    d = leer()
    if '--prueba' in sys.argv:
        with open(SALIDA, encoding='utf-8') as f:
            if json.load(f) != d:
                raise SystemExit('anclar_cpf_fraude.py: docs/seguridad/cpf-fraude.json ya no dice lo que dice el PDF')
        print('art. %s del CPF: el JSON coincide con el PDF (reforma %s)' % (ART, d['reforma']))
        return
    with open(SALIDA, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('escrito %s' % SALIDA)


if __name__ == '__main__':
    main()
